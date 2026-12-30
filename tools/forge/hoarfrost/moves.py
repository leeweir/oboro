"""Bake the keyed performance at the duel's presentation rate.
Use --take NAME to focus a diagnostic pass, or --library to save the .blend.
"""
import sys, json,struct
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from kinematics import *
import bpy
def bake(name):
    item=library[name]
    samples=item['frames']+1
    out=np.empty((samples,len(order),7),'f')
    glob=np.empty_like(out)
    for f in range(samples):
        params={};m=primary(name,f,params)
        cloth(m,params,name,f)
        for k,b in enumerate(order):
            local,q=m.local[b]
            out[f,k]=(*local,*q.normalized())
            glob[f,k]=(*m.p[b],*m.q[b].normalized())
    # Store quaternions in one hemisphere for interpolation across the seam.
    for x in (out,glob):
        q=x[:,:,3:7];d=np.sum(q[1:]*q[:-1],axis=-1)
        q[1:]*=np.cumprod(np.where(d[...,None]<0,-1,1),axis=0)
    # Low-pass world-space joints *before* converting them to relative rotations.
    # This keeps the small fan circling its pin rather than inheriting elbow snaps.
    # A symmetric filter preserves the authored attack event in time.
    names=['upperarm_R','upperarm_L','lowerarm_R','lowerarm_L','hand_R','hand_L']
    if not item['loop']:
        for b in names:
            k=index[b]
            q=glob[:,k,3:].copy()
            width=1.52 if b.startswith('lowerarm') else 1.16
            taps=np.exp(-np.arange(-5,6)**2/(2*width*width));taps/=taps.sum()
            padded=np.pad(q,((5,5),(0,0)),mode='edge')
            filtered=sum(z*padded[start:start+samples] for start,z in enumerate(taps))
            filtered[[0,-1]]=q[[0,-1]]
            glob[:,k,3:]=filtered/np.linalg.norm(filtered,axis=1,keepdims=True)
        for j in range(samples):
            for k,b in enumerate(order[1:],1):
                p=index[parent[b]]
                q=Q(glob[j,p,3:])
                glob[j,k,:3]=V(glob[j,p,:3])+q@V(out[j,k,:3])
                if b in names or parent[b] in names:
                    out[j,k,3:]=q.inverted()@Q(glob[j,k,3:])
    return out,glob

def sequence(name,data,fp):
    track=np.max(np.abs(data-np.array([[*localpos(k),1,0,0,0] for k in order])[None]),axis=(0,2))>1.e-4
    track[0]=True
    label(fp,name)
    fp.write(struct.pack('<ii',len(data),int(track.sum())))
    # Blender local translation (mm) + WXYZ -> Unreal cm + XYZW.
    for i,b in enumerate(order):
        if not track[i]:continue
        label(fp,b)
        conv=data[:,i,[1,0,2,5,4,6,3]]*[-.1,-.1,.1,1,1,-1,1]
        fp.write(conv.astype('<f4').tobytes())

def verify(name,data,glob):
    assert np.isfinite(data).all() and np.isfinite(glob).all()
    d=np.abs((data[1:,:,3:]*data[:-1,:,3:]).sum(2))
    ang=np.arccos(np.clip(d,0,1))*360/pi
    pos=np.linalg.norm(np.diff(glob[:,:,:3],axis=0),axis=2)
    i,j=np.unravel_index(np.argmax(ang),ang.shape)
    bad=[(order[k],round(float(ang[:,k].max())),int(ang[:,k].argmax())) for k in np.where(ang.max(0)>68)[0]]
    print('%-13s %4d keys   max %.1f deg / %s F%d   %.0f mm'%(name,len(data),ang[i,j],order[j],i,pos.max()),bad[:11],flush=True)
    if library[name]['loop']:
        assert np.max(np.abs(glob[0,:,:3]-glob[-1,:,:3]))<.10,name
        assert np.min(np.abs(np.sum(glob[0,:,3:]*glob[-1,:,3:],axis=1)))>.99995,name

def write():
    takes={};world={}
    names=list(library) if '--take' not in sys.argv else [sys.argv[sys.argv.index('--take')+1]]
    with open(WORK/'takes.tmp','wb') as fp:
        fp.write(struct.pack('<4sii',b'FSD1',len(names),60))
        for name in names:
            data,glob=bake(name)
            verify(name,data,glob)
            sequence(name,data,fp)
            takes[name]=data;world[name]=glob
    np.savez(WORK/'tracks.npz',**takes)
    np.savez(WORK/'globals.npz',**world)
    (WORK/'takes.tmp').replace(WORK/'frost.dances')
    return takes

if __name__=='__main__':
    takes=write()
    if '--library' in sys.argv:
        from workshop import complete
        complete(takes)
