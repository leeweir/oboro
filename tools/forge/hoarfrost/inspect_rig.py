"""Reopen the artist file and compare evaluated, skinned frames to UE input."""
import sys, json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from dance import *
import bpy
bpy.ops.wm.open_mainfile(filepath=str(OUT/'Yuki-Combat.blend'),load_ui=False,use_scripts=False)
rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
sc=bpy.context.scene
poses=np.load(WORK/'globals.npz')
assert len(poses.files)==len(library)
assert len(rig.data.bones)==len(order)
meshes=[o for o in sc.objects if o.type=='MESH']
assert all(o.parent==rig and len(o.modifiers)==1 and o.modifiers[0].object==rig for o in meshes)
assert all(len(v.groups)>0 and len(v.groups)<=4 and abs(sum(g.weight for g in v.groups)-1)<.00008 for o in meshes for v in o.data.vertices)
assert not any(o.library for o in sc.objects)
assert not any(im.source=='FILE' and not im.packed_file for im in bpy.data.images)
steps=0;maxerr=0;minrot=1
for name,take in library.items():
    action=bpy.data.actions['Frost · '+name]
    rig.animation_data.action=action
    rig.animation_data.action_slot=action.slots[0]
    samples=poses[name]
    for f in sorted(set([0,9,take['frames']//2,60,69,84,take['frames']])):
        if f>=len(samples):continue
        sc.frame_set(f+1)
        glob=samples[f]
        for k,b in enumerate(order):
            pb=rig.pose.bones[b];rest=rig.data.bones[b].matrix_local.to_quaternion()
            q=pb.matrix.to_quaternion()@rest.inverted()
            dp=(pb.head*1000-V(glob[k,:3])).length
            d=abs(q.dot(Q(glob[k,3:])))
            maxerr=max(maxerr,dp);minrot=min(minrot,d)
            if dp>.16 or d<.99998:raise ValueError((name,f,b,dp,d))
        steps+=1
    print(name,'OK',flush=True)
report=dict(actions=len(library),bones=len(order),meshes=len(meshes),triangles=sum(len(o.data.polygons) for o in meshes),
    vertices=sum(len(o.data.vertices) for o in meshes),transforms_checked=steps*len(order),max_position_error_mm=maxerr,min_abs_quaternion_dot=minrot)
print(report)
(WORK/'rig-report.json').write_text(json.dumps(report,indent=2))
