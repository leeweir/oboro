"""Build the four battle cuts from the approved sculpts, in Blender background.
Keep the gloved grips, blades and fine facial silhouettes from Duel. Source the
lower body and trailing cloaks from Atelier so neither a bent leg nor a gust
is baked into the rest pose. No writes to the source files.
"""
import bpy, sys, json, time
from pathlib import Path
from collections import Counter
sys.path.insert(0,str(Path(__file__).resolve().parent))
from shared import *


def ratio(c,n):
    # Budget the detail that survives at gameplay and photo distances.
    if n.startswith(('Hand /','Eightfold / fist')):return .31
    if c==1:
        if 'porcelain shell' in n or 'cheek' in n:return .14
        return .097 if name=='Raijin' else .18
    if c==2:return .117
    if c==3:return .099 if name=='Raijin' else .143
    if c==4:
        if '力士' in n:return .084
        if name=='Tengu':return .078
        return .127
    if c==5:return .122
    if c==6:return .074 if name=='Raijin' else .122
    if c==7:return .082
    if c==8:
        if name=='Tengu':return .108 if n.startswith(('Primary','Primaries','Sword','Flight')) else .045
        if name=='Raijin':return .056
        if name=='Akaki':return .127 if n.startswith('Banner') else .078
        return .246 if n.startswith('Kinsai') else .106
    if c==9:
        if n.startswith(('Hamon','Yaiba','Kissaki','Kage','Shinogi')):return .22
        return .075 if name=='Akaki' else .115
    return .113


def array(items,attr,n=1,dtype='f'):
    a=np.empty((len(items),n),dtype=dtype)
    items.foreach_get(attr,a.ravel())
    return a if n>1 else a.ravel()

def slots(o):return np.array([ids[clean(s.material.name)] if s.material else 0 for s in o.material_slots] or [0],dtype=int)
def world(o,P):
    w=np.array(o.matrix_world)
    return (P@w[:3,:3].T+w[:3,3])*1000
def crest(o):
    # Three commas on a crowned hide. Collapse by the original ring and
    # tail parameters, since unconstrained decimation turns them to wedges.
    ctrl=array(o.data.vertices,'co',3)
    assert len(ctrl)==3*(55*12+34*14)
    idx=np.arange(len(ctrl)).reshape(3,-1)
    faces=[]
    for part in idx:
        disk=part[:55*12].reshape(55,12)[::2][:,[0,5,11]]
        comet=part[55*12:].reshape(34,14)[::2][:,[0,7,13]]
        for rows,closed in ((disk,True),(comet,False)):
            for j in range(len(rows)-1+int(closed)):
                a,b=rows[j],rows[(j+1)%len(rows)]
                for i in (0,1):
                    faces.extend(((a[i],a[i+1],b[i+1]),(a[i],b[i+1],b[i])))
    f=np.array(faces)
    p=world(o,ctrl)
    center=np.array(o.parent.matrix_world)[:3,3]*1000
    outward=unit(p.mean(0)-center)
    p+=outward*1.31
    no=unit(outward+(.00056*(p-p.mean(0))))
    t=p[f]
    rev=(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])@outward)<0
    f[rev]=f[rev,::-1]
    ink=slots(o)[0]
    return p,no,ctrl[:,:2]*5,np.tile(palette[ink],(len(p),1)),f,np.full(len(f),ink)


def mesh(o):
    if o.name.startswith('Mitsudomoe'):return crest(o)
    m=o.evaluated_get(deps).data
    if not len(m.polygons):return
    m.calc_loop_triangles()
    p=world(o,array(m.vertices,'co',3))
    f=array(m.loop_triangles,'vertices',3,'i')
    cm=array(m.loop_triangles,'material_index',1,'i')
    sm=slots(o)[cm]
    no=unit(array(m.vertices,'normal',3)@np.linalg.inv(np.asarray(o.matrix_world)[:3,:3]))
    uv=np.zeros((len(p),2),'f')
    if m.uv_layers.active:
        uv[array(m.loops,'vertex_index',1,'i')]=array(m.uv_layers.active.data,'uv',2)
    else:uv[:]=p[:,[0,2]]*.0021
    # Keep hard paint boundaries (e.g. the tempered edge) without losing
    # smooth vertex normals or expanding a whole blade to triangle soup.
    if np.any(sm!=sm[0]):
        packed,inv=np.unique(f.ravel().astype(np.int64)*len(palette)+np.repeat(sm,3),return_inverse=True)
        k,paint=divmod(packed,len(palette))
        p=p[k];no=no[k];uv=uv[k];f=inv.reshape(-1,3)
    else:
        k=np.arange(len(p));paint=np.full(len(p),sm[0])
    col=palette[paint].copy()
    if 'Tint' in m.color_attributes:
        a=m.color_attributes['Tint']
        assert a.domain=='POINT',o.name
        tint=array(a.data,'color',4)[k,:3]
        if mats[sm[0]].endswith(' / undercoat'):col=tint
        else:col*=np.clip(tint,.045,1.6)
    if np.linalg.det(np.asarray(o.matrix_world)[:3,:3])<0:f=f[:,::-1]
    return p,no,uv,col,f,sm


def tubes(o,c):
    """Re-sweep the original mitred seams, inlay, cord and bamboo splines."""
    label=clean(o.name)
    d=o.data
    if not len(d.splines):return
    mat=slots(o);acc=[];faces=[];paints=[];i=0
    detailed=c in (1,2) or label.startswith(('Kinsai','Hamon','Saya / tassel'))
    broad=d.bevel_depth>.0037
    cap=50 if detailed else 39 if broad else 22
    segments=4 if broad else 3
    shafts=label.startswith('Rachides')
    take=14 if c==9 else 25 if c==2 else 49 if shafts else 10
    if 'outline' in label:take=125
    if 'grain' in label:take=47
    if 'stitch' in label:take=5
    if 'Taiko / rawhide' in label:take=2
    if 'Eightfold / engraved' in label:take=2
    if 'Tsuka / 双折' in label:take=54
    vein=label.startswith(('Kintsugi / thunder veins','Thunder / frost cracks'))
    if vein:take=len(d.splines);cap=148;detailed=True
    step=max(1,math.ceil(len(d.splines)/take))
    for h,sp in enumerate(d.splines):
        if h%step:continue
        p=world(o,array(sp.points,'co',4)[:,:3]);r=array(sp.points,'radius')*d.bevel_depth*1000
        if len(p)<2 or not np.isfinite(p).all():continue
        if np.max(r)<(.23 if detailed else .62 if shafts else .91):continue
        length=np.linalg.norm(np.diff(p,axis=0),axis=-1).sum()
        budget=min(cap,max(3,round(length/(10.7 if detailed else 19 if broad else 32))))
        if vein:budget=len(p)
        if sp.use_cyclic_u:budget=max(7,budget)
        keep=np.linspace(0,len(p)-1,min(budget,len(p))).round().astype(int)
        p=p[keep];r=r[keep]
        if sp.use_cyclic_u:p=np.r_[p,p[:1]];r=np.r_[r,r[:1]]
        r=np.maximum(.135,r)*(1.38 if vein else 1.11)
        acc.append((p,r));j=np.arange(len(p)-1)[:,None]*segments
        a=np.arange(segments)[None,:];b=(a+1)%segments
        faces.append(i+np.stack([j+a,j+b,j+b+segments,j+a,j+b+segments,j+a+segments],axis=-1).reshape(-1,3))
        i+=len(p)*segments
        paints.append(np.full(len(faces[-1]),mat[min(sp.material_index,len(mat)-1)]))
    if not acc:return
    # A rotation-minimising frame keeps thin pipes stable through hairpin turns.
    t=unit(np.concatenate([np.gradient(p,axis=0) for p,r in acc]))
    d=np.zeros_like(t);index=0
    for p,r in acc:
        start=t[index];prior=np.eye(3)[np.argmin(np.abs(start))]
        for i in range(index,index+len(p)):
            f=prior-t[i]*(prior@t[i])
            prior=f/max(1e-8,math.sqrt(f@f));d[i]=prior
        index+=len(p)
    angles=np.arange(segments)*math.tau/segments
    no=np.cos(angles)[None,:,None]*d[:,None,:]+np.sin(angles)[None,:,None]*np.cross(t,d)[:,None,:]
    p=np.concatenate([a for a,b in acc])[:,None,:]+np.concatenate([b for a,b in acc])[:,None,None]*no
    f=np.concatenate(faces);sm=np.concatenate(paints)
    col=np.zeros_like(p.reshape(-1,3));col[f]=palette[sm,None,:]
    return p.reshape(-1,3),no.reshape(-1,3),np.zeros((p.size//3,2)),col,f,sm


def strands(o):
    d=o.data;nc=len(d.curves)
    if not nc:return
    fine='stubble' in o.name
    n=min(nc,147 if fine else 2 if nc>60 else 1)
    ix=rng.choice(nc,n,False)
    r=.74 if fine else 1.86
    mat=slots(o)[0]
    ps=[];fs=[];colors=[];uv=[];normals=[];base=0
    pts=world(o,array(d.attributes['position'].data,'vector',3))
    for j in ix:
        st=d.curves[int(j)]
        seq=pts[st.first_point_index:st.first_point_index+st.points_length]
        size=min(len(seq),13 if len(seq)>23 else 7)
        if size<3:continue
        c=seq[np.linspace(0,len(seq)-1,size).round().astype(int)]
        along=unit(np.gradient(c,axis=0))
        face=c-np.array(HEAD[name]);face[:,2]=np.maximum(0,face[:,2])
        face[:,1]+=rng.uniform(-51,51)
        side=unit(np.cross(along,unit(face)))
        norm=unit(np.cross(side,along));t=np.linspace(0,1,size)
        width=(.10+.28*(1-t**2))*r*rng.uniform(.62,1.38)
        offset=side*width[:,None]
        ps.extend((c-offset,c+offset));normals.extend((norm,norm))
        u=rng.random();uv.extend((np.c_[t*0+u,t],np.c_[t*0+u+.014,t]))
        col=palette[mat]*rng.uniform(.58,1.59)*(.62+.52*np.sin(t*2.2))[:,None]
        colors.extend((col,col))
        a=np.arange(size-1)+base
        fs.extend((np.c_[a,a+size,a+1+size],np.c_[a,a+1+size,a+1]))
        base+=size*2
    if not ps:return
    f=np.concatenate(fs)
    return np.concatenate(ps),np.concatenate(normals),np.concatenate(uv),np.concatenate(colors),f,np.full(len(f),mat)


def atelier(c,g):
    return c==7 or (c==8 and (name=='Sakuya' or name=='Akaki' and '千切' in g))


def cut():
    global mats,ids,palette,deps,rng
    out=WORK/name;out.mkdir(exist_ok=True,parents=True)
    rng=np.random.default_rng(362)
    start=time.time()
    parts=[];verts=[];faces=[];paint=[];at=0;stats=Counter()
    markers={};mats=[];colors=[];ids={}
    for studio in (False,True):
        variant='Atelier' if studio else 'Duel'
        file=STUDY/name/(name+'-'+variant+'.blend')
        bpy.ops.wm.open_mainfile(filepath=str(file),load_ui=False,use_scripts=False)
        scene=bpy.context.scene
        objects=[]
        for group in scene.collection.children:
            if not group.name[:2].isdigit():continue
            c=int(group.name[:2])
            if c>9:continue
            for o in group.all_objects:
                g=clean(o.users_collection[0].name)
                if studio!=atelier(c,g):continue
                if o.type=='EMPTY':
                    w=np.array(o.matrix_world);w[:3,3]*=1000
                    markers[clean(o.name)]=w.tolist()
                elif c and o.type in ('MESH','CURVE','CURVES'):
                    objects.append((c,g,o))
                    for s in o.material_slots:
                        m=s.material
                        if m and clean(m.name) not in ids:
                            ids[clean(m.name)]=len(mats)
                            mats.append(clean(m.name));colors.append([*m.diffuse_color[:3],m.metallic,m.roughness])
        palette=np.array(colors)[:,:3]
        for c,g,o in objects:
            if o.type!='MESH':continue
            for mod in list(o.modifiers):o.modifiers.remove(mod)
            if len(o.data.vertices)>15:
                mod=o.modifiers.new('Camera distance budget','DECIMATE')
                mod.ratio=min(1,max(9/len(o.data.vertices),ratio(c,clean(o.name))))
        bpy.context.view_layer.update()
        deps=bpy.context.evaluated_depsgraph_get()
        for c,g,o in objects:
            if o.type=='MESH':data=mesh(o)
            elif o.type=='CURVE':data=tubes(o,c)
            else:data=strands(o)
            if data is None:continue
            p,no,uv,col,f,sm=data
            valid=norm(np.cross(p[f[:,1]]-p[f[:,0]],p[f[:,2]]-p[f[:,0]]))>.001
            if not valid.any():continue
            ix,fi=np.unique(f[valid],return_inverse=True)
            base=at;at+=len(ix);faces.append(base+fi.reshape(-1,3));paint.append(sm[valid])
            verts.append(np.column_stack([p,no,uv,col])[ix].astype('f'))
            path=[];parent=o.parent
            while parent:
                path.append(clean(parent.name));parent=parent.parent
            parts.append([c,clean(o.name),g,path,base,at,int(sum(valid))])
            stats[(c,o.type)]+=int(sum(valid))
        print(name,variant,len(parts),'parts',at,'vertices',round(time.time()-start,2),flush=True)
    v=np.concatenate(verts);f=np.concatenate(faces).astype('i')
    assert np.isfinite(v).all()
    np.savez(out/'cut.npz',v=v,f=f,m=np.concatenate(paint).astype('i'),colors=colors,
             parts=json.dumps(parts,ensure_ascii=False),mats=json.dumps(mats,ensure_ascii=False),markers=json.dumps(markers))
    print(name,stats,'Total',len(v),len(f),len(parts),flush=True)


for name in chosen():cut()
