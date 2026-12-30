"""Read the edited .blend library, or verify a freshly generated library with --check.

In UE reference space the bones point down the component axes. Undo Blender's
bone roll after evaluating the pose (so constraints and IK edits also work),
then express the new transforms relative to their animated parents.
"""
from pathlib import Path
import sys,struct,json
sys.path.insert(0,str(Path(__file__).resolve().parent))
from moves import sequence,verify
from dance import *
import bpy

def sample(scene,rig,name):
    action=bpy.data.actions['Frost · '+name]
    rig.animation_data.action=action
    rig.animation_data.action_slot=action.slots[0]
    times=library[name]['frames']+1
    if action.frame_start!=1 or action.frame_end!=times:
        raise ValueError(f'{name} is required to cover frames 1..{times} (match timing)')
    refs=[rig.data.bones[b].matrix_local.to_quaternion().inverted() for b in order]
    data=np.empty((times,len(order),7),'f')
    glob=np.empty_like(data)
    for i in range(times):
        scene.frame_set(i+1)
        loc=[];rot=[]
        for k,b in enumerate(order):
            pb=rig.pose.bones[b]
            pos,q,scale=pb.matrix.decompose()
            if max(abs(v-1) for v in scale)>.0002:raise ValueError(f'{name} {i+1} {b}: unsupported bone scale')
            q=(q@refs[k]).normalized()
            pos*=1000
            loc.append(pos);rot.append(q)
            glob[i,k]=(*pos,*q)
            if k:
                n=index[parent[b]];inv=rot[n].inverted()
                pos=inv@(pos-loc[n]);q=inv@q
            elif pos.length>.02 or abs(q.w)<.999999:
                raise ValueError(f'{name} frame {i+1}: keep root in place, animate pelvis instead')
            rest=localpos(b)
            if (pos-rest).length<.002:pos=rest
            data[i,k]=(*pos,*q.normalized())
    for a in (data,glob):
        qs=a[:,:,3:]
        qs[0]*=np.where(qs[0,:,:1]<0,-1,1)
        qs[1:]*=np.cumprod(np.where((qs[1:]*qs[:-1]).sum(axis=-1,keepdims=True)<0,-1,1),axis=0)
    return data,glob

def export(check):
    source=Path(sys.argv[sys.argv.index('--file')+1]).resolve() if '--file' in sys.argv else OUT/'Yuki-Combat.blend'
    bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=False,use_scripts=False)
    sc=bpy.context.scene
    rig=next(o for o in sc.objects if o.type=='ARMATURE')
    if sc.render.fps!=60 or sc.render.fps_base!=1:raise ValueError('Keep the scene at 60 fps')
    for b in order:
        bone=rig.data.bones[b]
        if (bone.head_local*1000-coords[b]).length>.05 or (bone.parent.name if bone.parent else None)!=parent[b]:
            raise ValueError(b+' bind pose has changed; a new skin is required')
    for obj in sc.objects:
        if obj.type=='MESH' and obj.parent==rig:obj.hide_viewport=True
    original=np.load(WORK/'tracks.npz') if check else None
    path=WORK/('comparison.dances' if check else 'edited.tmp')
    report={'clips':len(library),'frames':0,'transforms':0,'max_delta_mm':0.,'min_abs_dot':1.}
    with path.open('wb') as fp:
        fp.write(struct.pack('<4sii',b'FSD1',len(library),60))
        for name in library:
            data,glob=sample(sc,rig,name)
            verify(name,data,glob)
            if check:
                src=original[name]
                r=float(np.max(np.linalg.norm(src[:,:,:3]-data[:,:,:3],axis=2)))
                d=float(np.min(np.abs((src[:,:,3:]*data[:,:,3:]).sum(axis=2))))
                if r>.05 or d<.99999:raise ValueError((name,r,d))
                report['max_delta_mm']=max(r,report['max_delta_mm'])
                report['min_abs_dot']=min(d,report['min_abs_dot'])
            sequence(name,data,fp)
            report['frames']+=len(data);report['transforms']+=len(data)*len(order)
    if check:
        (WORK/'roundtrip.json').write_text(json.dumps(report,indent=2))
        print('Blender round trip',report)
    else:
        path.replace(WORK/'frost.dances')
        print('Exported for OBORO_FROST=motion',report['clips'],report['frames'])
if __name__=='__main__':export('--check' in sys.argv)
