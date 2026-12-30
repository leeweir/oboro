"""Extract Blender Studio's CC0 unrigged head topology and one neutral hand.
Run once. No external objects, scripts, media or scenes enter the character file.
"""
from pathlib import Path
import bpy, sys
import numpy as np
root=Path(__file__).resolve().parents[3]
store=root/'Art'/'Studies'/'Yuki-02'
store.mkdir(parents=True,exist_ok=True)
source=Path(sys.argv[sys.argv.index('--')+1]).resolve()
with bpy.data.libraries.load(str(source)) as (available,use):
    use.objects=['GEO-body_female_realistic','Hand  - Realistic']
def crop(ob,mask,name):
    points=np.array([v.co[:] for v in ob.data.vertices])*1000
    ok=mask(points)
    polys=[list(p.vertices) for p in ob.data.polygons if all(ok[j] for j in p.vertices)]
    used=sorted({i for p in polys for i in p})
    index={v:i for i,v in enumerate(used)}
    idx=np.array([[index[j] for j in p]+[-1]*(4-len(p)) for p in polys],dtype=np.int32)
    v=points[used].astype(np.float32)
    np.savez_compressed(store/(name+'.npz'),v=v,f=idx,source=np.array(used,dtype=np.int32))
    print(name,v.shape,idx.shape,'bounds',v.min(axis=0),v.max(axis=0))
crop(use.objects[0],lambda p:(p[:,2]>1332) & (np.abs(p[:,0])<145),'Cranium')
crop(use.objects[1],lambda p:p[:,2]<43,'Palm')
