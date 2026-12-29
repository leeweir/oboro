import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from atelier import *
from costume import robes,sash,kusazuri,legs,sides
from armour import kote,katana
from masks import mask
from cloak import mantle
from asura import six_arms
from studio import pose_scene,light_rig,aim

init()
sword=imported('antique_katana_01')[0]
all_objects=[]
for i in range(2):
    sculpt=Model(i)
    demon=bool(i)
    robes(sculpt,demon)
    sash(sculpt,demon)
    kusazuri(sculpt,demon)
    legs(sculpt,demon)
    for side in sides:kote(sculpt,side,demon)
    mask(sculpt,demon)
    mantle(sculpt,demon)
    katana(sculpt,demon,sword)
    if demon:six_arms(sculpt)
    objects=sculpt.finish()
    if 'no-ao' not in sys.argv:
        for obj in objects:
            if len(obj.data.vertices)>140 and obj['materialIndex'] not in (LIGHT,HAIR,CRANE,BLADE,MENPO):
                bake_ao(obj,.49,.075,6)
    all_objects+=objects
save_mesh(all_objects,'Warriors')
pose_scene(all_objects)
light_rig()
# Open the standalone model file in a portrait view of Sakuya.
sc=bpy.context.scene
sc.frame_set(43)
sc.camera.location=B((-.59,1.455,2.363));aim(sc.camera,B((-1.38,1.263,4.55)));sc.camera.data.lens=35
bpy.ops.wm.save_as_mainfile(filepath=str(ART/'Sculpt/Warriors.blend'),compress=True)

