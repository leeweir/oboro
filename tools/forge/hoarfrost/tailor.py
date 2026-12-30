"""Build a game-resolution cut of the approved guard model, without modifying the study.
Run in Blender background before bind.py. The intermediate is local and disposable.
"""
import bpy, numpy as np, os, sys, json, math
from pathlib import Path
from collections import Counter
root=Path(__file__).resolve().parents[3]
work=root/'Intermediate/Frost'
work.mkdir(exist_ok=True,parents=True)
bpy.ops.wm.open_mainfile(filepath=str(root/'Art/Studies/Yuki-02/Yuki-Frostbride.blend'),load_ui=False,use_scripts=False)
scene=bpy.context.scene
objects=[(int(c.name[:2]),o) for c in scene.collection.children if c.name[:2].isdigit() and 1<=int(c.name[:2])<=9 for o in c.all_objects if o.type in ('MESH','CURVE','CURVES')]
for im in bpy.data.images:
    if im.name.startswith('Woven relief'):
        print('Brochure',im.name,*im.size)
        im.save(filepath=str(work/(im.name.split('   |   ')[1]+'.png')))
# The study uses many very small rolled-edge meshes. Preserve the contour of each
# garment and its Cut UVs. Small static details have independent budgets.
def ratio(c,o):
    n=o.name
    if c==1:return .228
    if c==2:return .14 if n.startswith(('Sclera','Iris')) else .43
    if c==3:return .197 if n.startswith(('Drape','Cheek','Cut fringe','Tuft')) else .106
    if c==4:return .095 if 'ceramic' in n else .218
    if c==5:
        if 'Hanging' in n or 'Mantle' in n or 'Side strip' in n:return .119
        if 'gathered' in n or 'collar' in n:return .213
        return .147
    if c==6:return .111 if 'petal' in n or 'bell' in n else .085
    if c==7:return .117 if n.startswith(('Suneate','Gauntlet','Instep','Kote','Tabi')) else .074
    if c==8:return .398 if 'Hand' in n else .22
    if c==9:
        if 'Frost leaf' in n:return .174
        if 'wire' in n:return .179
        return .097
    return .125
for c,o in objects:
    if o.type!='MESH':continue
    for mod in list(o.modifiers):
        if 'Hand.' in o.name and mod.type=='SUBSURF':mod.levels=1
        else:o.modifiers.remove(mod)
    if len(o.data.vertices)>24:
        mod=o.modifiers.new('Camera distance budget','DECIMATE')
        mod.ratio=min(1,max(10/len(o.data.vertices),ratio(c,o)))
bpy.context.view_layer.update()
deps=bpy.context.evaluated_depsgraph_get()
def array(items,attr,n=1,dtype='f'):
    a=np.empty((len(items),n),dtype=dtype)
    items.foreach_get(attr,a.ravel())
    return a if n>1 else a.ravel()
def unit(x):
    return x/np.maximum(1e-9,np.linalg.norm(x,axis=-1,keepdims=True))
mats=[m.name for m in bpy.data.materials]
palette=np.array([m.diffuse_color[:3] for m in bpy.data.materials])
def slots(o):return np.array([mats.index(s.material.name) if s.material else 0 for s in o.material_slots],dtype=int)
def world(o,P):
    w=np.array(o.matrix_world)
    return (P@w[:3,:3].T+w[:3,3])*1000
def mesh(o):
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
    if 'Tint' in m.color_attributes:
        col=array(m.color_attributes['Tint'].data,'color',4)[:,:3]
    elif len(np.unique(sm))==1:col=np.broadcast_to(palette[sm[0]],p.shape)
    else:
        # Faceted glacier blades use different paint and normals for each facet.
        p=p[f].reshape(-1,3);uv=uv[f].reshape(-1,2);f=np.arange(len(p)).reshape(-1,3)
        no=np.repeat(unit(np.cross(p[1::3]-p[::3],p[2::3]-p[::3])),3,axis=0)
        col=np.repeat(palette[sm],3,axis=0)
    return p,no,uv,col,f,sm

def tubes(o):
    """Re-sweep the original splines. No camera-facing cards for the jewellery."""
    name=o.name
    if any(k in name for k in ('fray','fringe','Needle frost','stitch','Eyebrow hairs','Rime drop','Forged lip','Scored waist','internal fracture','veins','sepal','pollen','Ume   |   forearm','Chased edge','Kote   |   side','Rivet','twists')):return
    if name.startswith('Claw'):return
    d=o.data
    if not len(d.splines):return
    mat=slots(o);acc=[];faces=[];paints=[];i=0
    jewellery=any(k in name for k in ('tail.','knot','Loop','Thread','Tassel','Cord','Bow','Anchor','Binding','Entry'))
    detailed=any(k in name for k in ('Sumi','Ciliary','Nostril','Eye   |','Kohl','Facets','Waterline','Gold leaf','Smile','Lid crease','Braid','Shallows','Rib ','Whisper'))
    cap=90 if jewellery else 66 if detailed else 45
    segments=5 if jewellery or 'Rib ' in name else 3
    step=max(1,len(d.splines)//(13 if jewellery else 24))
    for h,sp in enumerate(d.splines):
        if len(d.splines)>=11 and name.startswith(('Braided','Loop','Lucky','Binding','Crimson','Thread','Bow','Knot','Anchor')):
            if h not in (0,1,7,13):continue
        elif h%step:continue
        p=world(o,array(sp.points,'co',4)[:,:3]);r=array(sp.points,'radius')*d.bevel_depth*1000
        if len(p)<2 or not np.isfinite(p).all():continue
        if not detailed and not jewellery and np.max(r)<.36 and 'lashes' not in name:continue
        length=np.linalg.norm(np.diff(p,axis=0),axis=-1).sum()
        budget=min(cap,max(4,round(length/(4.3 if detailed else (6.5 if jewellery else 12)))))
        if sp.use_cyclic_u:budget=max(9,budget)
        keep=np.linspace(0,len(p)-1,min(budget,len(p))).round().astype(int)
        p=p[keep];r=r[keep]
        if sp.use_cyclic_u:p=np.r_[p,p[:1]];r=np.r_[r,r[:1]]
        r=np.maximum(.078,r)*(1.19 if h==0 and jewellery else 1)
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

rng=np.random.default_rng(1295)
def strands(o):
    # Keep the crown locks, longer flyaways and windward silhouettes from the groom.
    # Use a tapered ribbon along each selected individual strand, fixed in the bind mesh.
    d=o.data;name=o.name;nc=len(d.curves)
    if not nc:return
    long=name.startswith(('Curl','Gust','Drape','Temple','Cheek','Bound','Spun'))
    n=min(nc,3 if 'Gust' in name else 37 if name.startswith(('Drape','Cheek')) else 5 if long else 14 if name.startswith(('Cut fringe','Sweep','Comb return')) else 2)
    ix=rng.choice(nc,n,False)
    r=1 if long else .66
    mat=mats.index('Smoke silver   |   locks')
    ps=[];fs=[];colors=[];uv=[];normals=[];base=0
    pts=world(o,array(d.attributes['position'].data,'vector',3))
    for j in ix:
        st=d.curves[int(j)]
        seq=pts[st.first_point_index:st.first_point_index+st.points_length]
        size=min(len(seq),18 if long else 11)
        if size<3:continue
        c=seq[np.linspace(0,len(seq)-1,size).round().astype(int)]
        along=unit(np.gradient(c,axis=0))
        face=c-np.array([0,8,1660]);face[:,2]=np.maximum(0,face[:,2])
        if long:face[:]=[rng.uniform(-.64,.64),1 if name.startswith(('Drape','Gust','Curl','Bound')) else -1,.18]
        side=unit(np.cross(along,unit(face)))
        norm=unit(np.cross(side,along));t=np.linspace(0,1,size)
        width=(.10+.28*(1-t**2))*r*rng.uniform(.62,1.38)
        offset=side*width[:,None]
        ps.extend((c-offset,c+offset));normals.extend((norm,norm))
        u=rng.random();uv.extend((np.c_[t*0+u,t],np.c_[t*0+u+.014,t]))
        col=np.array([.71,.74,.88])*rng.uniform(.39,1.04)*(.64+.32*np.sin(t*2.2))[:,None]
        colors.extend((col,col))
        a=np.arange(size-1)+base
        fs.extend((np.c_[a,a+size,a+1+size],np.c_[a,a+1+size,a+1]))
        base+=size*2
    if not ps:return
    f=np.concatenate(fs)
    return np.concatenate(ps),np.concatenate(normals),np.concatenate(uv),np.concatenate(colors),f,np.full(len(f),mat)

parts=[];verts=[];faces=[];paint=[];at=0;stats=Counter()
for c,o in objects:
    try:data={'MESH':mesh,'CURVE':tubes,'CURVES':strands}[o.type](o)
    except Exception:
        print('Check',o.name,o.type);raise
    if data is None:continue
    p,no,uv,col,f,sm=data
    area=np.linalg.norm(np.cross(p[f[:,1]]-p[f[:,0]],p[f[:,2]]-p[f[:,0]]),axis=1)
    valid=area>.0005
    if not valid.any():continue
    ix,fi=np.unique(f[valid],return_inverse=True)
    base=at;at+=len(ix);faces.append(base+fi.reshape(-1,3));paint.append(sm[valid])
    verts.append(np.column_stack([p,no,uv,col])[ix].astype('f'))
    parts.append([c,o.name,o.users_collection[0].name,o.parent.name if o.parent else '',base,at])
    stats[(c,o.type)]+=int(sum(valid))
    if len(parts)%200==0:print(len(parts),'pieces',at,flush=True)
v=np.concatenate(verts);f=np.concatenate(faces)
assert np.isfinite(v).all()
np.savez(work/'cut.npz',v=v,f=f.astype('i'),m=np.concatenate(paint).astype('i'),parts=json.dumps(parts),mats=json.dumps(mats))
print(stats,'Total',len(v),len(f),len(parts))
