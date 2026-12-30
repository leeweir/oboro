"""Build an editable character in Blender. See night_kit.py and build.sh."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from night_kit import *

robe()
if bird:
    from tengu import build
elif snow:
    from yuki import build
else:
    from raijin import build
build()
objects=a.finish()
if 'no-ao' not in sys.argv:
    for obj in objects:
        if len(obj.data.vertices)>124 and obj['materialIndex'] not in (LIGHT,HAIR):
            bake_ao(obj,.458,.068,5)
save_mesh(objects,key)
pose_scene(objects,key)
bpy.data.collections['Akaki'].name=key
light_rig()
scene=bpy.context.scene
scene.frame_set(32)
scene.name=key+' | 百鬼夜行'
scene.camera.location=B((.12,1.696,2.589))
aim(scene.camera,B((1.13,1.32,-2.48)))
scene.camera.data.lens=42
scene.render.filepath='//../../Saved/Blender/'+key+'-'
bpy.ops.wm.save_as_mainfile(filepath=str(ART/'Sculpt'/(key+'.blend')),compress=True)
