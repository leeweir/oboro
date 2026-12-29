import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from atelier import *
from studio import light_rig
from torii import shrine
init()
court=Model(2)
spots=[]
shrine(court,spots)
if 'no-garden' not in sys.argv:
    from garden import garden
    garden(court)
objects=court.finish()
if 'no-ao' not in sys.argv:
    for obj in objects:
        if len(obj.data.vertices)>120 and obj['materialIndex'] not in (LIGHT,LEAVES,BOULDERS):
            bake_ao(obj,.468,.343,5)
save_mesh(objects,'Sanctuary',spots)
light_rig()
for n,(x,y,z,s) in enumerate(spots):
    lamp=bpy.data.lights.new('Embers','POINT')
    light=bpy.data.objects.new('Torch '+str(n),lamp)
    bpy.context.scene.collection.objects.link(light)
    lamp.energy=49*s;lamp.color=(1,.22,.03);lamp.shadow_soft_size=.33*s
    light.location=B((x,y,z))
bpy.ops.mesh.primitive_plane_add(size=22.2)
floor=bpy.context.active_object
m=bpy.data.materials.new('Rain on slate')
m.use_nodes=True
nodes=m.node_tree.nodes;link=m.node_tree.links.new
bs=nodes.get('Principled BSDF');bs.inputs['Roughness'].default_value=.21;bs.inputs['Metallic'].default_value=.33
tex=nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(str(STAGE/'Slate.png'))
tex.location=(-720,140)
uv=nodes.new('ShaderNodeTexCoord');uv.location=(-1240,120)
scale=nodes.new('ShaderNodeVectorMath');scale.operation='SCALE';scale.location=(-1010,110);scale.inputs[3].default_value=3.17
link(uv.outputs['UV'],scale.inputs[0]);link(scale.outputs[0],tex.inputs[0])
link(tex.outputs['Color'],bs.inputs['Base Color'])
bump=nodes.new('ShaderNodeBump');bump.location=(-350,-130)
bump.inputs['Strength'].default_value=.51;bump.inputs['Distance'].default_value=.075
link(tex.outputs[0],bump.inputs['Height']);link(bump.outputs[0],bs.inputs['Normal'])
floor.data.materials.append(m)
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(ART/'Sculpt/Sanctuary.blend'),compress=True)

