"""Skin the four battle cuts. FSK1 is also used by the Frostbride importer."""
import sys,struct,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from weights import *

def surface(name,metal,rough):
    if name.startswith(('Fox fire','Flame / iris','Flame / glint','Storm / iris','Kogane / eye','Lightning / hot','Kintsugi / furnace')):return 'Light'
    if name.startswith(('Lightning / current','Inazuma / polished jade','Bolt / jade heart','Hekigyoku / jade disk')):return 'Jade'
    if name.endswith(('/ undercoat','/ strands')):return 'Tress'
    if 'tattered banner' in name:return 'Banner'
    if name.startswith(('Carrion','Qidan','Rachis')):return 'Wing'
    if name.startswith(('Yaiba','Hamon','Shinogi','Mune','Kissaki','Migaki','Zogan')):return 'Edge'
    if name.startswith(('Arita / weathered','Deva / celadon')):return 'Patina'
    if name.startswith(('Gofun','Sun and ash','Deva','Warmed ivory')):return 'Skin'
    if metal>.68:return 'Metal'
    if metal>.229 or rough<.434 and not name.startswith('Akane'):return 'Lacquer'
    return 'Silk'


def label(f,k):
    b=k.encode('ascii');f.write(bytes([len(b)])+b)


def tangent(p,n,uv,f):
    q=p[f];z=uv[f]
    a,b=q[:,1]-q[:,0],q[:,2]-q[:,0]
    u,v=z[:,1]-z[:,0],z[:,2]-z[:,0]
    d=u[:,0]*v[:,1]-v[:,0]*u[:,1]
    def collect(raw):
        raw=unit(raw)*np.sign(d)[:,None]
        result=np.zeros_like(p)
        for j in range(3):np.add.at(result,f[:,j],raw)
        return result
    t=collect(a*v[:,1:]-b*u[:,1:])
    w=collect(b*u[:,:1]-a*v[:,:1])
    tangent=t-np.sum(n*t,axis=1,keepdims=True)*n
    bad=np.linalg.norm(tangent,axis=1)<.001
    tangent[bad]=np.cross(n[bad],np.eye(3)[np.argmin(np.abs(n[bad]),axis=1)])
    tangent=unit(tangent)
    s=np.where(np.sum(np.cross(n,tangent)*w,axis=1)<0,-1,1)
    return tangent,s


def repair(v,f):
    p=v[:,:3];n=v[:,3:6]
    a,b,c=p[f[:,0]],p[f[:,1]],p[f[:,2]]
    front=unit(np.cross(b-a,c-a))
    bad=norm(n)<.45
    # Tiny hammered studs and rayskin beads can collapse to two-sided
    # slivers. Use the incident face if the averaged normal vanishes.
    lookup=np.zeros(len(p),dtype='i')
    lookup[f.ravel()]=np.repeat(np.arange(len(f)),3)
    n[bad]=front[lookup[bad]]
    n[:]=unit(n)
    assert norm(n).min()>.989
    assert np.isfinite(v).all()


def cavity(v,f,paint,labels):
    # Short-range diffuse occlusion only. Ignore a near-coincident lining
    # and avoid baking the moving weapon's shadow across the body.
    from mathutils.bvhtree import BVHTree
    from mathutils import Vector
    p=v[:,:3].astype('d');n=v[:,3:6].astype('d')
    tree=BVHTree.FromPolygons(p.tolist(),f.tolist(),all_triangles=True)
    axis=unit(np.cross(n,np.eye(3)[np.argmin(np.abs(n),axis=1)]));perp=np.cross(n,axis)
    ao=np.zeros(len(v));count=9
    for k in range(count):
        theta=2.39996*k
        u=(k+.5)/count
        ray=n*math.sqrt(1-u)+(axis*math.cos(theta)+perp*math.sin(theta))*math.sqrt(u)
        dist=[tree.ray_cast(a,b,91.)[-1] for a,b in zip((p+2.25*n).tolist(),ray.tolist())]
        ao+=np.array([0 if x is None else ((1-x/91.)**1.27) for x in dist])
    ao=clip(ao/count)
    for i in range(2):
        j=f.ravel()
        neighbors=np.bincount(j,ao[f[:,[1,2,0]]].ravel())+np.bincount(j,ao[f[:,[2,0,1]]].ravel())
        ao=ao*.56+neighbors/np.maximum(2,2*np.bincount(j))*.44
    for i,k in enumerate(labels):
        if k in ('Light','Jade','Edge'):ao[f[paint==i]]=0
    return ao


def bind(role):
    out=WORK/role;start=time.time()
    v,f,m,colors,parts,mats,markers=load_cut(role)
    rig=Rig(role,markers);rig.normalize(v,parts);repair(v,f)
    ix,w=skin(rig,v[:,:3],parts)
    groups=[surface(k,*c[3:]) for k,c in zip(mats,colors)]
    labels=sorted({groups[i] for i in np.unique(m)})
    slots=np.array([labels.index(s) if s in labels else -1 for s in groups])[m]
    assert slots.min()>=0
    p=ue(v[:,:3])*.1;n=ue(v[:,3:6])
    uv=v[:,6:8]*[1,-1];uv[:,1]+=1
    # Missing UVs on narrow pipes are anchored in reference space.
    no_uv=np.all(v[:,6:8]==0,axis=1)
    uv[no_uv]=p[no_uv]@np.array([[.026,.018],[.017,-.011],[.009,-.035]])
    if 'Patina' in labels:
        # Diamond underpainting on the storm god's skin, in his rest coordinates.
        k=np.unique(f[slots==labels.index('Patina')])
        uv[k]=v[k,:3]@np.array([[.001,0],[.000566,0],[0,.001]])
    tan,sgn=tangent(p,n,uv,f)
    assert np.isfinite(tan).all() and norm(tan).min()>.98
    if 'draft' in ARGS:ao=np.zeros(len(v))
    elif 'reuse' in ARGS and (out/'cavity.npy').exists():ao=np.load(out/'cavity.npy')
    else:
        ao=cavity(v,f,slots,labels)
        np.save(out/'cavity.npy',ao)
    c=np.clip(v[:,8:11]*(1-.64*ao[:,None]),0,1)
    v[:,8:11]=c
    c=np.where(c<.0031308,c*12.92,1.055*c**(1/2.4)-.055)
    raw=np.zeros(len(v),dtype=[('data','<f4',(12,)),('color','u1',(4,)),('ix','u1',(4,)),('w','u1',(4,))])
    raw['data']=np.column_stack([p,n,tan,sgn,uv]);raw['color'][:,:3]=np.rint(255*c)
    paint=np.zeros(len(v),dtype='i');paint[f]=m[:,None]
    raw['color'][:,3]=np.rint(255*colors[paint,4]);raw['ix']=ix
    W=np.rint(w*255).astype(int)
    W[np.arange(len(v)),np.argmax(W,axis=1)]+=255-W.sum(1)
    assert W.min()>=0 and W.max()<=255 and np.all(W.sum(1)==255)
    raw['w']=W
    with open(WORK/(role+'.skin'),'wb') as fp:
        fp.write(struct.pack('<4s4i',b'FSK1',len(rig.order),len(labels),len(v),len(f)))
        for k in rig.order:
            label(fp,k)
            fp.write(struct.pack('<i3f',rig.index.get(rig.parent[k],-1),*ue(rig.local(k))*.1))
        for k in labels:label(fp,'M_Ward_'+k)
        fp.write(raw.tobytes())
        fp.write(np.column_stack([slots,f]).astype('<i4').tobytes())
    np.savez(out/'weights.npz',v=v,ix=ix,w=raw['w'].astype('f')/255,order=rig.order,
             coords=np.array([rig.pos[k] for k in rig.order]),slots=slots)
    info=dict(name=role,triangles=len(f),vertices=len(v),bones=len(rig.order),slots=labels,
       vertices_per_influence_count=np.bincount(np.sum(W>0,axis=1),minlength=5).tolist(),
       sockets=[k for k in rig.order if rig.index[k] not in set(np.unique(ix[W>0]))])
    (out/'bind.json').write_text(json.dumps(info,indent=2))
    print('BIND',info,round(time.time()-start,2),flush=True)


if __name__=='__main__':
    for name in chosen():bind(name)
    header()
