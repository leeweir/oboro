"""Assemble the editable rig and write a single reference-pose skin for UE."""
from pathlib import Path
import sys,struct,json,time
sys.path.insert(0,str(Path(__file__).resolve().parent))
from skeleton import *
import weights
import bpy,numpy as np
from collections import defaultdict

def surface(name):
    if name.startswith(('Wet pearl','Labradorite','Moon windows')):return 'Eyes'
    if name.startswith(('Camellia','Sumi','Carmine','Water line','Brow root','Pencil','Shell pink')):return 'Skin'
    if name.startswith(('Silver in','Smoke','Tucked')):return 'Tress'
    if name.startswith(('Loom   |   obi','Loom   |   night','Indigo','Kumihimo','Ume   |   silk','Fray','Hanao','Kuro')):return 'Obi'
    if name.startswith(('Loom','Ivory')):return 'Damask'
    if name.startswith(('Crystal','Winter')):return 'Glacier'
    if name.startswith('Ice'):return 'Rime'
    if name.startswith(('Fine silver','Kin','Weathered','Cold iron','Blued','Bud','Burnished','Ume   |   chased')):return 'Silver'
    return 'Porcelain'

def tangent(p,n,uv,f):
    q=p[f];z=uv[f]
    a,b=q[:,1]-q[:,0],q[:,2]-q[:,0]
    u,v=z[:,1]-z[:,0],z[:,2]-z[:,0]
    d=u[:,0]*v[:,1]-v[:,0]*u[:,1]
    def collect(raw):
        raw=weights.unit(raw)*np.sign(d)[:,None]
        result=np.zeros_like(p)
        for j in range(3):np.add.at(result,f[:,j],raw)
        return result
    t=collect(a*v[:,1:]-b*u[:,1:])
    w=collect(b*u[:,:1]-a*v[:,:1])
    tangent=t-np.sum(n*t,axis=1,keepdims=True)*n
    bad=np.linalg.norm(tangent,axis=1)<.001
    tangent[bad]=np.cross(n[bad],np.eye(3)[np.argmin(np.abs(n[bad]),axis=1)])
    tangent=weights.unit(tangent)
    s=np.where(np.sum(np.cross(n,tangent)*w,axis=1)<0,-1,1)
    return tangent,s

def export(v,f,m,mats,ix,w):
    labels=sorted(set(surface(mats[i]) for i in np.unique(m)))
    slots=np.array([labels.index(surface(s)) if surface(s) in labels else -1 for s in mats])[m]
    assert slots.min()>=0
    def world(t):return t[:,[1,0,2]]*[-1,-1,1]
    p=world(v[:,:3])*.1;n=world(v[:,3:6])
    uv=v[:,6:8]*[1,-1];uv[:,1]+=1
    # The ice study used procedural 3D materials. Project its bind positions
    # once, so internal cracks stay attached to each moving rib in UE.
    crystal=np.unique(f[slots==labels.index('Glacier')])
    uv[crystal]=p[crystal]@np.array([[.041,.018],[-.037,.011],[.009,-.049]])
    tan,sign=tangent(p,n,uv,f)
    c=np.clip(v[:,8:11],0,1)
    c=np.where(c<.0031308,c*12.92,1.055*c**(1/2.4)-.055)
    raw=np.zeros(len(v),dtype=[('data','<f4',(12,)),('color','u1',(4,)),('ix','u1',(4,)),('w','u1',(4,))])
    raw['data']=np.column_stack([p,n,tan,sign,uv]);raw['color'][:,:3]=np.rint(255*c)
    raw['color'][:,3]=255;raw['ix']=ix
    W=np.rint(w*255).astype(int)
    W[np.arange(len(v)),np.argmax(W,axis=1)]+=255-W.sum(1)
    assert W.min()>=0 and W.max()<=255 and np.all(W.sum(1)==255)
    raw['w']=W
    with open(WORK/'frost.skin','wb') as fp:
        fp.write(struct.pack('<4s4i',b'FSK1',len(order),len(labels),len(v),len(f)))
        for name in order:
            label(fp,name)
            fp.write(struct.pack('<i3f',index.get(parent[name],-1),*ue(localpos(name))))
        for name in labels:label(fp,'M_Frost_'+name)
        fp.write(raw.tobytes())
        fp.write(np.column_stack([slots,f]).astype('<i4').tobytes())
    with open(WORK/'surface.json','w') as fp:json.dump(labels,fp)
    # Bind-space stream used by the offline fit tests.
    np.savez(WORK/'weights.npz',ix=ix,w=raw['w'].astype('f')/255,order=order,coords=np.array([coords[k] for k in order]))
    info=dict(triangles=len(f),vertices=len(v),bones=len(order),slots=labels,
        vertices_per_influence_count=np.bincount(np.sum(W>0,axis=1),minlength=5).tolist(),
        unweighted_bones=[b for b in order if index[b] not in set(np.unique(ix[w>0]))])
    (WORK/'bind.json').write_text(json.dumps(info,indent=2))
    print('BIND',info,flush=True)

def collection(parent,name):
    c=bpy.data.collections.new(name);parent.children.link(c)
    return c
def armature(sc):
    arm=bpy.data.armatures.new('Frostbride • articulation')
    rig=bpy.data.objects.new('Yuki • Shuanghua',arm)
    sc.collection.objects.link(rig);bpy.context.view_layer.objects.active=rig
    rig.select_set(True)
    rig.show_in_front=False;arm.display_type='OCTAHEDRAL'
    sections={g:arm.collections.new(g) for g in sorted(set(group.values()))}
    colors=('THEME04','THEME03','THEME09','THEME13','THEME06','THEME02','THEME05')
    bpy.ops.object.mode_set(mode='EDIT')
    for name in order:
        b=arm.edit_bones.new(name)
        b.head=coords[name]*.001;b.tail=targets[name]*.001
        if parent[name]:b.parent=arm.edit_bones[parent[name]]
        b.use_connect=False
        sections[group[name]].assign(b)
    bpy.ops.object.mode_set(mode='OBJECT')
    for name in order:
        b=arm.bones[name]
        b.color.palette=colors[int(group[name][:2])-1]
        b.use_deform=True
        rig.pose.bones[name].rotation_mode='QUATERNION'
    rig['Study']='Yuki-Frostbride • 02'
    rig['Axes']='metres / -Y forward / Z up'
    rig['Motion']='Action Editor · root remains in place · hand pivots and individual rays are animatable'
    return rig

def piece(c,n,g,b):
    if c==5:
        if g.startswith('Sleeve'):return '05 • Furisode '+g[-1]
        if g.startswith(('03','04','05')):return '05 • Trailing silk'
        return '05 • Kosode'
    if c==9:
        if b.startswith('Pivot'):return '09 • '+('Fuyugumo XIV' if b.endswith('.R') else 'Shigure VII')
        return '09 • '+('Sixfold moon' if b.startswith('Sixfold') else 'Frost pauldron')
    if c==3:
        if g.startswith('04'):return '03 • Long hair'
        if g.startswith('03'):return '03 • Temple locks'
        return '03 • Fringe and crown'
    if c==7:return '07 • '+('Vambraces' if b.startswith('Kote') else 'Tabi and greaves')
    return {1:'01 • Portrait',2:'02 • Eyes',4:'04 • Remnant',6:'06 • Plum and bells',8:'08 • Hands'}[c]
def assemble(v,f,m,mats,ix,w,parts):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    study=ROOT/'Art/Studies/Yuki-02/Yuki-Frostbride.blend'
    needed={mats[i] for i in np.unique(m)}
    with bpy.data.libraries.load(str(study),link=False) as (src,dst):dst.materials=sorted(needed)
    sc=bpy.context.scene;sc.name='霜华  •  Combat library'
    sc.unit_settings.system='METRIC'
    sc.render.fps=60;sc.render.fps_base=1;sc.frame_end=240
    rig=armature(sc)
    wardrobe=collection(sc.collection,'Snow bride • weighted surfaces')
    sets=defaultdict(list)
    for c,n,g,b,s,e in parts:sets[piece(c,n,g,b)].append((s,e))
    for name,entries in sorted(sets.items()):
        sel=np.concatenate([np.arange(s,e) for s,e in entries])
        remap=np.full(len(v),-1,dtype='i');remap[sel]=np.arange(len(sel))
        keep=remap[f[:,0]]>=0;faces=remap[f[keep]]
        assert np.min(faces)>=0
        a=v[sel];mesh=bpy.data.meshes.new(name)
        mesh.from_pydata((a[:,:3]*.001).tolist(),[],faces.tolist())
        mesh.update()
        u=mesh.uv_layers.new(name='Cut')
        u.data.foreach_set('uv',a[faces,6:8].astype('f').ravel())
        ids,mat_index=np.unique(m[keep],return_inverse=True)
        for k in ids:mesh.materials.append(bpy.data.materials[mats[k]])
        mesh.polygons.foreach_set('material_index',mat_index.astype('i').ravel())
        mesh.polygons.foreach_set('use_smooth',np.ones(len(faces),dtype=bool))
        tint=mesh.color_attributes.new(name='Tint',type='FLOAT_COLOR',domain='POINT')
        tint.data.foreach_set('color',np.c_[np.clip(a[:,8:11],0,1),np.ones(len(a))].astype('f').ravel())
        mesh.normals_split_custom_set_from_vertices(a[:,3:6].tolist())
        ob=bpy.data.objects.new(name,mesh)
        wardrobe.objects.link(ob);ob.parent=rig
        groups={}
        for k in np.unique(ix[sel][w[sel]>0]):groups[k]=ob.vertex_groups.new(name=order[k])
        for j in range(4):
            entries=defaultdict(list)
            for h,(k,amount) in enumerate(zip(ix[sel,j],w[sel,j])):
                if amount>0:entries[k,round(float(amount),5)].append(h)
            for (k,weight),verts in entries.items():groups[k].add(verts,weight,'REPLACE')
        mod=ob.modifiers.new('Shuanghua • skin','ARMATURE')
        mod.object=rig;mod.use_deform_preserve_volume=False
        ob['Triangles']=len(faces)
    bpy.context.view_layer.update()
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(WORK/'bound.blend'),compress=True)

if __name__=='__main__':
    source=np.load(WORK/'cut.npz')
    parts=json.loads(str(source['parts']));mats=json.loads(str(source['mats']))
    v,f,m=source['v'],source['f'],source['m']
    ix,w=weights.skin(v[:,:3],parts)
    export(v,f,m,mats,ix,w)
    if '--data' not in sys.argv:assemble(v,f,m,mats,ix,w,parts)
