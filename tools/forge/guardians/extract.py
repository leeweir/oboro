"""CC0 base cages. Keep just the sections needed for the new sculpts."""
from pathlib import Path
import bpy,sys,numpy as np
root=Path(__file__).resolve().parents[3]
source=root/'.tools/atelier-yuki/human.blend'
store=root/'Art'/'Studies'/'Guardians-02'
store.mkdir(parents=True,exist_ok=True)
with bpy.data.libraries.load(str(source)) as (available,use):
    use.objects=['GEO-body_male_realistic']
m=use.objects[0]
points=np.array([tuple(p.co) for p in m.data.vertices])*1000
def crop(mask,key):
    polys=[tuple(p.vertices) for p in m.data.polygons if all(mask[i] for i in p.vertices)]
    idx=sorted(set(i for f in polys for i in f))
    remap={a:i for i,a in enumerate(idx)}
    coords=points[idx].astype(np.float32)
    faces=np.array([[remap[x] for x in f]+[-1]*(4-len(f)) for f in polys],np.int32)
    np.savez_compressed(store/(key+'.npz'),v=coords,f=faces,source=np.array(idx,np.int32))
    print(key,coords.shape,faces.shape,coords.min(0),coords.max(0))
x,y,z=points.T
crop((z>1349)&(abs(x)<115),'Temple')
crop((z>914)&(z<1430),'Chest')
crop((z<216)&(x>0),'Foot')
for i in range(1380,1690,10):
    a=points[(z>i-5)&(z<=i+5)&(abs(x)<110)]
    if len(a):print(i-1556,len(a),np.round(np.max(a[:,0])),int(a[:,1].min()+50),int(a[:,1].max()+50))
