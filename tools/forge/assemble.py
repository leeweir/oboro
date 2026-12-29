"""Pack the full playable choreography as an editable Blender shot sequence."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from atelier import *
from studio import aim
from types import SimpleNamespace

art=ART/'Sculpt'
bpy.ops.wm.open_mainfile(filepath=str(art/'Sanctuary.blend'),load_ui=False)
bpy.context.preferences.filepaths.save_version=0
scene=bpy.context.scene
scene.name='Oboro | 月影神社'
scene.render.fps=30
scene.render.resolution_x=1920
scene.render.resolution_y=1080
scene.render.resolution_percentage=100
scene.render.film_transparent=False
scene.cycles.samples=32
scene.cycles.use_denoising=True
scene.cycles.max_bounces=5
scene.render.image_settings.file_format='PNG'
scene.render.filepath='//../../Saved/Blender/Oboro-'
scene.view_settings.exposure=.16
for source,names in [('Warriors.blend',('Sakuya','Akaki')),('Spirit.blend',('Yukikage',)),('Ruins.blend',('Sakasa',))]:
    for name in names:
        placeholder=bpy.data.collections.get(name)
        if placeholder is not None and not placeholder.all_objects:
            bpy.data.collections.remove(placeholder)
    with bpy.data.libraries.load(str(art/source),link=False) as (src,dst):
        dst.collections=list(names)
    for c in dst.collections:scene.collection.children.link(c)

sequence=json.loads((ROOT/'.tools/pose.json').read_text())
Stat,Spirit,Action=(SimpleNamespace(**sequence['layout'][name]) for name in ('Stat','Spirit','Action'))
for frame,label in sequence['markers']:scene.timeline_markers.new(label,frame=frame)
scene.frame_start=1
scene.frame_end=len(sequence['frames'])
scene.frame_set(1)
fox=[bpy.data.objects['Yukikage / '+str(i).zfill(2)] for i in range(Spirit.Bones)]
for obj in fox:obj.animation_data_clear()

# Linked geometry, separate pose and optical material for the delayed guardian.
reflection=bpy.data.collections.new('Kagami')
scene.collection.children.link(reflection)
glass=bpy.data.materials.new('Kagami | silvered silhouette')
glass.use_nodes=True
tree=glass.node_tree
tree.nodes.clear()
out=tree.nodes.new('ShaderNodeOutputMaterial')
transparent=tree.nodes.new('ShaderNodeBsdfTransparent')
emit=tree.nodes.new('ShaderNodeEmission')
emit.inputs[0].default_value=(.041,.733,1,1)
emit.inputs[1].default_value=2.73
fresnel=tree.nodes.new('ShaderNodeLayerWeight')
fresnel.inputs[0].default_value=.782
fade=tree.nodes.new('ShaderNodeMixShader')
tree.links.new(fresnel.outputs[0],fade.inputs[0])
tree.links.new(transparent.outputs[0],fade.inputs[1])
tree.links.new(emit.outputs[0],fade.inputs[2])
tree.links.new(fade.outputs[0],out.inputs[0])
ghost=[]
bones=sequence['layout']['Bone']
for n,parent in enumerate(sequence['parents'][:bones['Aureole']]):
    pivot=bpy.data.objects.new('Kagami / '+BONE_NAMES[n],None)
    reflection.objects.link(pivot)
    if parent>=0:pivot.parent=ghost[parent]
    pivot.rotation_mode='QUATERNION'
    ghost.append(pivot)
for src in list(bpy.data.collections['Akaki'].all_objects):
    if src.type!='MESH':continue
    n=src['boneIndex']-BONES
    if n>=len(ghost):continue
    obj=bpy.data.objects.new('Echo '+src.name,src.data);reflection.objects.link(obj)
    obj.parent=ghost[n]
    for slot in obj.material_slots:
        slot.link='OBJECT';slot.material=glass
cam=scene.camera
cam.name='Oboro | action camera'
cam.data.sensor_fit='VERTICAL'
cam.data.sensor_height=24
cam.data.clip_start=.03
cam.data.clip_end=300
cam.rotation_mode='QUATERNION'
cam.data.dof.use_dof=True
cam.data.dof.aperture_blades=8

# Recreate the angular, horizontally mirrored panorama with native shader nodes.
world=scene.world
world.use_nodes=True
nodes=world.node_tree.nodes
wire=world.node_tree.links.new
nodes.clear()
def node(kind,x,y):
    a=nodes.new('ShaderNode'+kind)
    a.location=(x,y)
    return a
def plug(value,socket):
    if isinstance(value,(float,int,tuple)):socket.default_value=value
    else:wire(value,socket)
def calc(op,x,y,*args):
    a=node('Math',x,y)
    a.operation=op
    for i,v in enumerate(args):plug(v,a.inputs[i])
    return a.outputs[0]
coord=node('TexCoord',-1640,450)
split=node('SeparateXYZ',-1420,450)
wire(coord.outputs['Generated'],split.inputs[0])
angle=calc('ARCTAN2',-1210,618,split.outputs['X'],split.outputs['Y'])
height=calc('ARCSINE',-1210,354,split.outputs['Z'])
U=calc('MULTIPLY_ADD',-978,616,angle,.516,.493)
Vcoord=calc('MULTIPLY_ADD',-978,349,height,1.548,.416)
uv=node('CombineXYZ',-761,512)
wire(U,uv.inputs[0]);wire(Vcoord,uv.inputs[1])
image=node('TexImage',-556,603)
image.extension='MIRROR'
image.image=bpy.data.images.load(str(STAGE/'Moon.png'))
wire(uv.outputs[0],image.inputs['Vector'])
palette=node('ValToRGB',-230,99)
palette.color_ramp.elements[0].color=(.009,.009,.022,1)
palette.color_ramp.elements[1].color=(1,.317,.082,1)
palette.color_ramp.elements.new(.225).color=(.413,.054,.028,1)
wire(image.outputs['Color'],palette.inputs[0])
blood=node('Value',-188,-254)
blood.label='Eclipse'
du=calc('SUBTRACT',-793,-62,U,.67)
dv=calc('SUBTRACT',-793,-229,Vcoord,.634)
distx=calc('DIVIDE',-596,-66,du,.0517)
disty=calc('DIVIDE',-596,-226,dv,.155)
shadow=calc('MULTIPLY_ADD',-121,-465,blood.outputs[0],2.137,-2.19)
shift=calc('ADD',72,-465,distx,shadow)
disc=node('CombineXYZ',262,-466);wire(shift,disc.inputs[0]);wire(disty,disc.inputs[1])
radius=node('VectorMath',460,-466);radius.operation='LENGTH';wire(disc.outputs[0],radius.inputs[0])
edge=calc('MULTIPLY_ADD',658,-482,radius.outputs['Value'],11.,-9.4)
edge.node.use_clamp=True
circle=node('CombineXYZ',55,-781)
wire(distx,circle.inputs[0]);wire(disty,circle.inputs[1])
arc=node('VectorMath',295,-776);arc.operation='LENGTH';wire(circle.outputs[0],arc.inputs[0])
outer=calc('MULTIPLY_ADD',471,-778,arc.outputs['Value'],23.,-22.24);outer.node.use_clamp=True
masked=calc('MAXIMUM',840,-624,edge,outer)
shade=node('MixRGB',997,-140)
shade.blend_type='MIX'
wire(masked,shade.inputs[0]);shade.inputs[1].default_value=(.015,.012,.021,1)
wire(palette.outputs[0],shade.inputs[2])
blend=node('MixRGB',1101,314)
wire(blood.outputs[0],blend.inputs[0]);wire(image.outputs[0],blend.inputs[1]);wire(shade.outputs[0],blend.inputs[2])
bg=node('Background',1285,302);wire(blend.outputs[0],bg.inputs[0]);bg.inputs['Strength'].default_value=1.12
output=node('OutputWorld',1503,301);wire(bg.outputs[0],output.inputs[0])
# Directional moonlight, a soft lantern key and specular rim.
moon=bpy.data.lights.new('Silver to copper','SUN')
sun=bpy.data.objects.new('Moon',moon);scene.collection.objects.link(sun)
sun.location=B((5.4,8,-5.3));aim(sun,(0,0,.71))
moon.energy=2.41;moon.angle=.114
lights=[]
for name,who,tint,x in [('Blue steel','Sakuya',(0.088,.577,1),1.22),('Fire steel','Akaki',(1,.101,.021),1.34)]:
    src=bpy.data.lights.new(name,'POINT');src.color=tint;src.shadow_soft_size=.198
    light=bpy.data.objects.new(name,src);scene.collection.objects.link(light)
    light.parent=bpy.data.objects[who+' / Sword']
    light.location=(x,0,.025)
    lights.append(src)
# Keep all post-processing in an editable compositor tree.
composite=bpy.data.node_groups.new('Oboro | Lantern scatter','CompositorNodeTree')
composite.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
scene.compositing_node_group=composite
rl=composite.nodes.new('CompositorNodeRLayers')
rl.location=(-621,0)
lens=composite.nodes.new('CompositorNodeGlare');lens.location=(-264,0)
lens.inputs['Type'].default_value='Fog Glow'
lens.inputs['Quality'].default_value='High'
lens.inputs['Strength'].default_value=.414
lens.inputs['Threshold'].default_value=1.021
lens.inputs['Size'].default_value=.37
result=composite.nodes.new('NodeGroupOutput');result.location=(120,0)
composite.links.new(rl.outputs['Image'],lens.inputs['Image'])
composite.links.new(lens.outputs['Image'],result.inputs['Image'])
for index,state in enumerate(sequence['controls']):
    frame=index+1
    camera_xyz=B(tuple(state[Stat.CameraX:Stat.CameraZ+1]))
    yaw,pitch=state[Stat.CameraYaw:Stat.CameraPitch+1]
    forward=Vector((sin(yaw)*cos(pitch),cos(yaw)*cos(pitch),-sin(pitch)))
    q=forward.to_track_quat('-Z','Y')
    if cam.rotation_quaternion.dot(q)<0:q.negate()
    cam.location=camera_xyz;cam.rotation_quaternion=q
    cam.data.lens=12/math.tan(state[Stat.CameraFov]*pi/360)
    cam.data.dof.focus_distance=state[Stat.FocusDistance]*math.sqrt(1+math.tan(pitch)**2)
    cam.data.dof.aperture_fstop=16-13.7*state[Stat.Bars]
    for prop in ('location','rotation_quaternion'):cam.keyframe_insert(data_path=prop,frame=frame)
    for prop in ('lens','dof.focus_distance','dof.aperture_fstop'):cam.data.keyframe_insert(data_path=prop,frame=frame)
    phase=state[Stat.Eclipse]*(1-state[Stat.Realm])
    image_pose=sequence['ghosts'][index]
    ghost[0].scale=(1.17 if image_pose else 0,)*3
    ghost[0].keyframe_insert(data_path='scale',frame=frame)
    if image_pose:
        for n,pivot in enumerate(ghost):
            x,y,z,rx,ry,rz=image_pose[n*6:n*6+6]
            pivot.location=(x,-z,y if n else y*1.17)
            q=Quaternion((0,0,1),ry)@Quaternion((1,0,0),rx)@Quaternion((0,-1,0),rz)
            if pivot.rotation_quaternion.dot(q)<0:q.negate()
            pivot.rotation_quaternion=q
            for prop in ('location','rotation_quaternion'):pivot.keyframe_insert(data_path=prop,frame=frame)
    lights[0].energy=(3.653+9.42*(sin(pi*state[Stat.PlayerProgress]) if state[Stat.PlayerAction]==Action.Art else 0))*state[Stat.BladeReveal]
    lights[1].energy=(6.397+14.21*(state[Stat.BossProgress] if state[Stat.BossAction]==Action.Windup else 0))*(1-state[Stat.Ash])
    for source in lights:source.keyframe_insert(data_path='energy',frame=frame)
    moon.color=tuple(lerp(a,b,phase) for a,b in zip((.41,.76,1),(1,.219,.074)))
    moon.color=tuple(lerp(a,b,state[Stat.Realm]) for a,b in zip(moon.color,(.34,1,.819)))
    moon.color=tuple(lerp(a,b,state[Stat.Dawn]) for a,b in zip(moon.color,(1,.72,.437)))
    moon.keyframe_insert(data_path='color',frame=frame)
    blood.outputs[0].default_value=phase;blood.outputs[0].keyframe_insert(data_path='default_value',frame=frame)
    spirit=sequence['companions'][index]
    fox[0].scale=(smooth(spirit[Spirit.Glow]*2.38) if spirit else 0,)*3
    fox[0].keyframe_insert(data_path='scale',frame=frame)
    if not spirit:continue
    for j,obj in enumerate(fox):
        x,y,z,rx,ry,rz=spirit[j*6:j*6+6]
        obj.location=(x,-z,y)
        q=Quaternion((0,0,1),ry)@Quaternion((1,0,0),rx)@Quaternion((0,-1,0),rz)
        if obj.rotation_quaternion.dot(q)<0:q.negate()
        obj.rotation_quaternion=q
        for prop in ('location','rotation_quaternion'):obj.keyframe_insert(data_path=prop,frame=frame)
scene.frame_set(135)
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            space=area.spaces.active
            space.overlay.show_overlays=False
            space.region_3d.view_perspective='CAMERA'
            space.shading.color_type='VERTEX'
            space.shading.show_cavity=True
            space.shading.cavity_type='WORLD'
bpy.data.orphans_purge(do_recursive=True)
bpy.ops.file.pack_all()
for lib in bpy.data.libraries:print('Library reference',lib.name,lib.users)
for group in (bpy.data.objects,bpy.data.meshes,bpy.data.materials,bpy.data.images,bpy.data.actions):
    assert all(item.library is None for item in group)
for img in bpy.data.images:
    if img.source=='FILE':assert img.packed_file,img.name
print('OBORO ASSEMBLY',len(scene.objects),'objects',scene.frame_end,'frames',len(scene.timeline_markers),'markers')
bpy.ops.wm.save_as_mainfile(filepath=str(art/'Oboro.blend'),compress=True)

