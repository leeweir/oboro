"""An armature and editable local F-curves. No embedded scripts or linked libraries."""
import sys,json,os
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from dance import *
import bpy

def track(bag,group,prop,data,all_positions=False):
    # Explicit reset keys prevent Blender carrying another take's pose into this one.
    q=prop=='rotation_quaternion'
    if not q and not all_positions and group not in ('pelvis','foot_L','foot_R','pauldron_L','moon'):return
    if q:
        d=np.sum(data[:-1]*data[1:],axis=1)
        data[1:]*=np.cumprod(np.where(d<0,-1,1))[:,None]
    for i,col in enumerate(data.T):
        fc=bag.fcurves.new('pose.bones["'+group+'"].'+prop,index=i,group_name=group)
        count=len(col)
        if np.ptp(col)<.000001:count=1
        keys=fc.keyframe_points
        keys.add(count)
        keys.foreach_set('co',np.c_[np.arange(1,count+1),col[:count]].astype('f').ravel())
        keys.foreach_set('interpolation',np.full(count,1,dtype='i'))
        fc.update()
def record(rig,name,frames,replay_marks=None):
    replay=replay_marks is not None
    act=bpy.data.actions.new(name=('UE · ' if replay else 'Frost · ')+name)
    act.use_fake_user=True;act.use_frame_range=True
    act.frame_start=1;act.frame_end=len(frames)
    act.use_cyclic=False if replay else library[name]['loop']
    act.asset_mark()
    act.asset_data.description='Oboro · 霜华   /   %s   •   %d frames at 60 fps'%(name,len(frames))
    act.asset_data.tags.new('霜华')
    act.asset_data.tags.new('Replay' if replay else 'Combat' if name not in ('Vigil','Arrival','Glide') else 'Locomotion')
    layer=act.layers.new('Choreography')
    slot=act.slots.new('OBJECT',rig.name)
    strip=layer.strips.new(type='KEYFRAME')
    bag=strip.channelbags.new(slot)
    for k,b in enumerate(order):
        rest=rig.data.bones[b].matrix_local.to_quaternion()
        inv=rest.inverted()
        # In Blender, delta translation & rotation are after the bone's rest matrix.
        t=(frames[:,k,:3]-np.array(localpos(b),float))@np.array(rest.to_matrix(),float)*.001
        q=np.array([inv@Q(row)@rest for row in frames[:,k,3:]])
        q[q[:,0]<0]*=-1
        track(bag,b,'location',t,all_positions=replay)
        track(bag,b,'rotation_quaternion',q)
    marks=replay_marks if replay else library[name]['marks']
    for frame,label in marks:act.pose_markers.new(label).frame=frame+1
    print('Action',name,len(bag.fcurves),'curves',flush=True)
    return act
def stage(sc,rig):
    lights=bpy.data.collections.new('View • portrait lights')
    sc.collection.children.link(lights)
    def point(obj,at,look):
        obj.location=V(at)
        obj.rotation_euler=(V(look)-obj.location).to_track_quat('-Z','Y').to_euler()
        lights.objects.link(obj)
        obj.hide_set(True)
    for name,at,size,power,col in (
        ('Window',(-2.7,-3.1,3.3),2.3,231,(.96,.91,.95)),
        ('Fog',(2.2,-1.6,2.3),3.2,113,(.56,.73,1)),
        ('Moon',(.94,1.34,2.42),1.31,228,(.54,.78,1)),
        ('Vermilion',(-1.5,.83,1.02),1.4,98,(1,.49,.22))):
        data=bpy.data.lights.new(name,'AREA');data.energy=power
        data.shape='DISK';data.size=size;data.color=col
        point(bpy.data.objects.new(name,data),at,(0,0,1.22))
    data=bpy.data.cameras.new('Blade rehearsal')
    data.lens=61;data.sensor_width=36;data.clip_start=.025
    sc.camera=bpy.data.objects.new('Rehearsal',data)
    point(sc.camera,(-1.28,-5.11,1.47),(-.09,0,1.10))
    world=bpy.data.worlds.new('Celadon');world.use_nodes=True
    node=world.node_tree.nodes.get('Background')
    node.inputs[0].default_value=(.069,.103,.172,1);node.inputs[1].default_value=.37
    sc.world=world
    sc.render.engine='CYCLES';sc.cycles.samples=32;sc.cycles.use_denoising=True
    sc.render.resolution_x=1200;sc.render.resolution_y=1050;sc.render.resolution_percentage=100
    sc.render.fps=60
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type!='VIEW_3D':continue
            sp=area.spaces.active
            sp.overlay.show_floor=False;sp.overlay.show_axis_x=False;sp.overlay.show_axis_y=False
            sp.overlay.show_extras=False;sp.overlay.show_relationship_lines=False;sp.overlay.show_bones=True
            sp.clip_start=.005;sp.clip_end=50
            sp.shading.type='SOLID';sp.shading.light='STUDIO';sp.shading.color_type='VERTEX'
            sp.shading.show_cavity=True;sp.shading.cavity_type='WORLD'
            rv=sp.region_3d;rv.view_distance=3.45;rv.view_location=V((-.115,0,1.02))
            rv.view_rotation=angles(86,0,-8);rv.view_perspective='ORTHO'
    rig.select_set(True);bpy.context.view_layer.objects.active=rig
def complete(takes):
    bpy.ops.wm.open_mainfile(filepath=str(WORK/'bound.blend'),use_scripts=False,load_ui=False)
    sc=bpy.context.scene;rig=next(o for o in sc.objects if o.type=='ARMATURE')
    stage(sc,rig)
    actions={name:record(rig,name,frames) for name,frames in takes.items()}
    rig.animation_data_create()
    default='Crescent' if 'Crescent' in actions else next(iter(actions))
    act=actions[default]
    rig.animation_data.action=act
    rig.animation_data.action_slot=act.slots[0]
    sc.frame_start=1;sc.frame_end=int(act.frame_end);sc.frame_set(1)
    for marker in act.pose_markers:sc.timeline_markers.new(marker.name,frame=marker.frame)
    guide=bpy.data.texts.new('README • 霜华的动作库')
    guide.write('''胧月 · 霜华   /   Frostbride
60 fps，米制，角色面向 -Y。选中骨架后，在动作编辑器里切换 Frost · 系列。
默认打开 Crescent，空格播放。选中骨架后可进姿态模式，按 Alt+Z 查看内部骨骼。
近战开始、命中、收势在 Blender 第 61、70、85 帧。扇尖上的冰刃与扇面分开蒙皮。
工程包含角色、武器和分部骨骼。实时风场、触地与转身惯性在 UE 端叠加。
脸、手底模的出处和完整复现步骤请见同目录文档。\n\n''')
    guide.write('\n'.join('%-15s  %d frames'%(n,len(v)) for n,v in takes.items()))
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'Yuki-Combat.blend'),compress=True)
if __name__=='__main__':complete(dict(np.load(WORK/'tracks.npz')))
