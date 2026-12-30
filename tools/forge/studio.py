from atelier import *
from types import SimpleNamespace

def pose_scene(objects,lord=None):
    example=json.load(open(ROOT/'.tools'/((lord or 'pose')+'.json')))
    Stat=SimpleNamespace(**example['layout']['Stat'])
    Bone=SimpleNamespace(**example['layout']['Bone'])
    parents=example['parents']
    frames=example['frames']
    assert len(parents)==BONES
    scene=bpy.context.scene
    scene.render.fps=30
    scene.frame_start=1
    scene.frame_end=len(frames)
    rigs=[]
    # Keep clothing and fittings individually editable, parented to animated pivots.
    for i in range(2):
        if lord and i==0:
            rigs+=[None]*BONES
            continue
        collection=bpy.data.collections[GROUPS[i]]
        rig=[]
        for b,p in enumerate(parents):
            pivot=bpy.data.objects.new(f'{lord or GROUPS[i]} / {BONE_NAMES[b]}',None)
            collection.objects.link(pivot)
            pivot.empty_display_type='PLAIN_AXES';pivot.empty_display_size=.063
            if p!=-1:pivot.parent=rig[p]
            elif i:pivot.scale=(1.17,)*3
            pivot.rotation_mode='QUATERNION'
            rig.append(pivot)
        rigs+=rig
    for obj in objects:
        obj.parent=rigs[obj['boneIndex']]
    for frame,label in example['markers']:scene.timeline_markers.new(label,frame=frame)
    for time,pose in enumerate(frames):
        state=example['controls'][time]
        for idx,obj in enumerate(rigs):
            if obj is None:continue
            x,y,z,rx,ry,rz=pose[idx*6:idx*6+6]
            if idx==BONES:y*=1.17
            obj.location=(x,-z,y)
            # Change of basis from X,Y,Z to X,-Z,Y.
            q=Quaternion((0,0,1),ry)@Quaternion((1,0,0),rx)@Quaternion((0,-1,0),rz)
            if obj.rotation_quaternion.dot(q)<0:q.negate()
            obj.rotation_quaternion=q
            if idx==BONES or idx==BONES+Bone.Aureole:
                size=(1.17 if state[Stat.Ash]<.997 else 0) if idx==BONES else state[Stat.Halo]
                obj.scale=(size,)*3
                obj.keyframe_insert(data_path='scale',frame=time+1)
            if idx>=BONES+Bone.HighLeft and (idx-BONES-Bone.HighLeft)%3==0:
                arm=(idx-BONES-Bone.HighLeft)//3
                size=1 if lord or int(state[Stat.ArmMask])&(1<<arm) else state[Stat.SeverScale] if arm==state[Stat.SeverArm] else 0
                obj.keyframe_insert(data_path='location',frame=time+1)
                obj.scale=(size,)*3
                obj.keyframe_insert(data_path='scale',frame=time+1)
            if idx%BONES in (Bone.Root,Bone.Body,Bone.Saya,Bone.Belt,Bone.Aureole,Bone.Wheel) or (lord and idx>=BONES+Bone.HighLeft) or time==0:
                obj.keyframe_insert(data_path='location',frame=time+1)
            obj.keyframe_insert(data_path='rotation_quaternion',frame=time+1)
    scene.frame_set(1)

def aim(obj,p):obj.rotation_euler=(Vector(p)-obj.location).to_track_quat('-Z','Y').to_euler()
def light_rig():
    scene=bpy.context.scene
    scene.world=bpy.data.worlds.new('Twilight')
    scene.world.color=(.024,.059,.101)
    scene.render.resolution_x=1600;scene.render.resolution_y=1000
    scene.render.resolution_percentage=100
    cam=bpy.data.cameras.new('35mm')
    obj=bpy.data.objects.new('Hero view',cam);scene.collection.objects.link(obj)
    obj.location=B((-.08,2.18,9.08));aim(obj,B((-.08,1.523,4.50)));cam.lens=26.3
    scene.camera=obj
    for i,(pos,rgb,power,size) in enumerate([
            ((-4,4,7),(1.,.64,.35),420,3.2),((1,6,-3),(.41,.82,1),1700,2),
            ((-3,2.6,-5),(1,.14,.021),370,2),((3,5,5),(.14,.42,1.),690,4)]):
        lamp=bpy.data.lights.new('Silkbox','AREA')
        light=bpy.data.objects.new('Studio '+str(i+1),lamp)
        scene.collection.objects.link(light)
        lamp.energy=power;lamp.color=rgb;lamp.size=size
        light.location=B(pos);aim(light,B((0,.96,0)))
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                area.spaces.active.overlay.show_overlays=False
                area.spaces.active.region_3d.view_perspective='CAMERA'
                area.spaces.active.shading.color_type='VERTEX'
    # Pack the PBR maps so the artist file can be moved by itself.
    bpy.ops.file.pack_all()

