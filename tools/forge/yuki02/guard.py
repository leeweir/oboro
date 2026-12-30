"""Rotate the finished held-fan sculpt on its cracked ice base.
An alternate dark sweep makes each angle visible, including the back of the
halo. The original camera, lights, backdrop and .blend on disk stay intact.
"""
import math
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from mathutils import Vector,Matrix
from photograph import bpy,pr,open_file,param,args,still,report

PIVOT=Vector((-.127,-.052,0))
def stage(sc):
    env=next(c for c in sc.collection.children if c.name.startswith('80'))
    for part in env.children:
        if not part.name.startswith('01'):part.hide_render=True
    character=next(o for o in sc.objects if 'Origin' in o)
    floor=[ob for part in env.children if part.name.startswith('01')
           for ob in part.objects if not ob.name.startswith('Mirror ice')]
    return configure(sc,[character]+floor)

def configure(sc,actors):
    if hasattr(sc,'compositor_effects'):
        for fx in sc.compositor_effects:fx.enable_for_render=False
    else:sc.compositing_node_group=None
    cam=sc.camera
    cam.location=(-.127,-7.057,1.225)
    cam.rotation_euler=(PIVOT+Vector((0,0,.944))-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.dof.use_dof=False
    cam.data.lens=107.3
    sc.view_settings.exposure=-.476
    sc.cycles.adaptive_threshold=.021
    sc.cycles.use_animated_seed=False
    sc.cycles.seed=1274
    sc.render.image_settings.compression=8
    data=bpy.data
    cm=data.materials.new('Midnight')
    p=cm.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value=(.021,.03,.05,1.)
    p.inputs['Specular IOR Level'].default_value=.129
    p.inputs['Roughness'].default_value=.682
    p.inputs['Emission Color'].default_value=(.007,.012,.02,1.)
    p.inputs['Emission Strength'].default_value=.43
    mesh=data.meshes.new('Smoke backdrop')
    arc=[(.3,-.012),(1.59,-.012)]
    for j in range(1,35):
        a=j*math.pi/68
        arc.append((1.59+1.23*math.sin(a),1.218-1.23*math.cos(a)))
    arc.append((2.82,6))
    mesh.from_pydata([(x,y,z) for y,z in arc for x in (-6,6)],[],
                      [(j,j+1,j+3,j+2) for j in range(0,2*(len(arc)-1),2)])
    for poly in mesh.polygons:poly.use_smooth=True
    mesh.materials.append(cm)
    sc.collection.objects.link(data.objects.new(mesh.name,mesh))
    lamp=data.lights.new('Bounce','AREA')
    lamp.shape='DISK'
    lamp.size=1.56
    lamp.energy=96
    lamp.color=(.587,.704,1.)
    o=data.objects.new(lamp.name,lamp)
    sc.collection.objects.link(o)
    o.location=(.45,1.18,1.532)
    o.rotation_euler=(Vector((-.288,2.82,1.06))-o.location).to_track_quat('-Z','Y').to_euler()
    # The cracks were cut under the right foot. Turn them with her.
    base=data.objects.new('Orbit   |   ice plinth',None)
    base['OboroPivot']=True
    sc.collection.objects.link(base)
    base.location=PIVOT
    base.rotation_mode='XYZ'
    for ob in actors:
        ob.parent=base
        ob.matrix_parent_inverse=Matrix.Translation(-PIVOT)
    sc.frame_start=1
    sc.frame_end=pr.LENGTH
    sc.render.fps=pr.FPS
    for frame,value in ((1,0),(pr.LENGTH+1,-math.tau)):
        base.rotation_euler.z=value
        base.keyframe_insert(data_path='rotation_euler',index=2,frame=frame,group='Turntable')
    for layer in base.animation_data.action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for curve in bag.fcurves:
                    for key in curve.keyframe_points:key.interpolation='LINEAR'
    sc.frame_set(1)
    return base

def validate_scaffold(source,turn):
    assert source['OboroScene']=='hero' and turn['OboroScene']=='guard'
    assert source.camera!=turn.camera and source.camera.data!=turn.camera.data
    assert source.camera['Shot']=='hero' and turn.camera['Shot']=='guard'
    assert abs(source.camera.data.lens-65.49)<.001 and source.camera.data.dof.use_dof
    assert abs(turn.camera.data.lens-107.3)<.001 and not turn.camera.data.dof.use_dof
    assert source.render.resolution_x==2048 and turn.render.resolution_x==896
    assert turn.frame_end==pr.LENGTH and turn.render.fps==pr.FPS
    assert source.world==turn.world
    if hasattr(source,'compositor_effects'):
        assert any(fx.enable_for_render for fx in source.compositor_effects)
        assert not any(fx.enable_for_render for fx in turn.compositor_effects)
    instance=next(o for o in turn.objects if o.instance_type=='COLLECTION')
    root=instance.parent
    assert root.get('OboroPivot') and not root in set(source.objects)
    members=set(instance.instance_collection.all_objects)
    assert all(o in members for c in source.collection.children
               if c.name[:2].isdigit() and int(c.name[:2])<=9 for o in c.all_objects)
    assert any(o.name.startswith('Stress fractures') for o in members)
    assert any(o.name.startswith('Mirror ice') for o in turn.objects)
    assert not any(o.name.startswith('Mirror ice') for o in members)
    assert not any(o.name.startswith('Sky wall') for o in members)
    # Blender only propagates frame changes to original objects for
    # the active scene. Restore the editing workspace to the main camera.
    win=bpy.context.window
    old=win.scene
    try:
        win.scene=turn
        for marker in range(5):
            turn.frame_set(1+marker*pr.LENGTH//4)
            a=root.rotation_euler.z
            assert abs(a+math.tau*marker/4)<.00001,(turn.name,marker,a)
        turn.frame_set(1)
    finally:
        win.scene=old
    report('Shared turntable validated',len(members),'members, no duplicated character meshes')

def install(source):
    """Add a second scene, reusing the same character collections by instance.
    Edits to the hair, clothing, pose or props in the main shot propagate to
    the turntable. Only the camera and a small studio backdrop are separate.
    """
    prev=next((scene for scene in bpy.data.scenes if scene.get('OboroScene')=='guard'),None)
    if prev:
        validate_scaffold(source,prev)
        return prev
    turn=source.copy()
    turn.name='胧月   /   霜华   /   持扇转台'
    turn['OboroScene']='guard'
    turn.use_fake_user=True
    assert turn.collection!=source.collection
    for col in list(turn.collection.children):
        turn.collection.children.unlink(col)
    for ob in list(turn.collection.objects):
        turn.collection.objects.unlink(ob)
    group=bpy.data.collections.new('Ref   •   霜华与冰纹')
    for col in source.collection.children:
        if col.name[:2].isdigit() and int(col.name[:2])<=9:
            group.children.link(col)
        if col.name.startswith('91'):turn.collection.children.link(col)
        if col.name.startswith('80'):
            pond=next(c for c in col.children if c.name.startswith('01'))
            for ob in pond.objects:
                if ob.name.startswith('Mirror ice'):
                    turn.collection.objects.link(ob)
                else:group.objects.link(ob)
    instance=bpy.data.objects.new('舞   •   持扇造型   /   Linked',None)
    instance.instance_type='COLLECTION'
    instance.instance_collection=group
    turn.collection.objects.link(instance)
    cam=source.camera.copy()
    cam.data=source.camera.data.copy()
    cam.name='00   |   Frosted stage'
    cam['Shot']='guard'
    turn.collection.objects.link(cam)
    turn.camera=cam
    base=configure(turn,[instance])
    base.animation_data.action.name='舞    •    One revolution'
    turn.render.filepath='//Renders/Yuki-Guard-'
    turn.render.resolution_x=896
    turn.render.resolution_y=1120
    turn.cycles.samples=16
    for i,label in enumerate(('正面   Front','左侧   Profile','背面   Back','右侧   Reverse')):
        turn.timeline_markers.new(label,frame=1+i*pr.LENGTH//4)
    note=next(t for t in bpy.data.texts if t.name.startswith('00  •  霜华'))
    line='在右上角场景列表切换到「持扇转台」，按空格可看一圈。此场景引用主场景的同一套角色和冰纹。\n'
    source_text=note.as_string()
    if line not in source_text:
        note.clear()
        note.write(source_text.replace('80 为神社庭院',line+'80 为神社庭院'))
    assert bpy.context.scene==source
    validate_scaffold(source,turn)
    return turn

def photograph():
    sc=open_file('hero')
    shared=next((s for s in bpy.data.scenes if s.get('OboroScene')=='guard'),None)
    if 'shared' in args:
        if shared is None:shared=install(sc)
        validate_scaffold(sc,shared)
        shared.cycles.device=sc.cycles.device
        sc=shared
        bpy.context.window.scene=sc
        orbit=next(o for o in sc.objects if o.get('OboroPivot'))
    else:orbit=stage(sc)
    folder=pr.WORK/('guard-test' if 'draft' in args else 'guard')
    folder.mkdir(exist_ok=True,parents=True)
    h=int(param('h',1120))
    w=round(h*.8)
    spp=int(param('spp',16))
    sc.render.resolution_x=w
    sc.render.resolution_y=h
    sc.cycles.samples=spp
    start=int(param('start',1))
    end=int(param('end',pr.LENGTH))
    frames=range(start,end+1,int(param('step',1)))
    if 'frames' in args:frames=[int(x) for x in param('frames').split(',')]
    for f in frames:
        assert 1<=f<=pr.LENGTH
        dest=folder/f'{f:04}.png'
        if 'resume' in args and dest.is_file() and dest.stat().st_size>30000:continue
        sc.frame_set(f)
        assert abs(orbit.rotation_euler.z+math.tau*(f-1)/pr.LENGTH)<.00001
        still(sc,f,sc.camera,w,h,spp,dest)
    report('Done')
if __name__=='__main__':photograph()
