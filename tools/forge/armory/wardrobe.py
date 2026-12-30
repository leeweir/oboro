"""Editable Blender cut. Bake Ward::Motion onto the very same quantised
weights as the UE skeletal meshes. No linked files, drivers or startup code.
"""
import sys, collections
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from rig import *
import bpy
from mathutils import Vector, Matrix, Euler

titles=dict(zip(CAST,['朔夜','赤鬼武者','鸦天狗','雷公']))
colors={'Body':'THEME04','Weapon':'THEME09','Drape':'THEME03','Mantle':'THEME10','Hair':'THEME06'}
def channel(k):
    if k.startswith(('Grip','Edge','Tip','Spine')):return 'Weapon'
    if k.startswith(('Stream','Train','Knot')):return 'Drape'
    if k.startswith('Lock'):return 'Hair'
    if k.startswith(('Nimbus','Vow','Fist','Hinge','Drum','Plume')):return 'Mantle'
    return 'Body'

def skeleton(sc,r):
    data=bpy.data.armatures.new(r.role+' • articulated')
    data.display_type='STICK'
    ob=bpy.data.objects.new(r.role,data)
    sc.collection.objects.link(ob)
    ob.select_set(True)
    bpy.context.view_layer.objects.active=ob
    bpy.ops.object.mode_set(mode='EDIT')
    for k in r.order:
        p=r.parent[k]
        j=data.edit_bones.new(k)
        if p:j.parent=data.edit_bones[p]
        j.head=r.pos[k]*.001
        end=next((c for c in r.order if r.parent[c]==k and channel(c)==channel(k) and not c.startswith('Sode')),None)
        delta=r.pos[end]-r.pos[k] if end else vec(0,-61,0)
        if k=='Origin':delta=vec(0,-184,0)
        if k=='Skull':delta=vec(0,-17,194)
        if k.startswith('Ankle'):delta=vec(0,-133,-67)
        if k.startswith('Nimbus'):delta=vec(0,0,135)
        if norm(delta)<5:delta=vec(0,-36,0)
        j.tail=(r.pos[k]+delta)*.001
        j.use_connect=False
    bpy.ops.object.mode_set(mode='OBJECT')
    groups={}
    for k in r.order:
        group=channel(k)
        if group not in groups:groups[group]=data.collections.new(group)
        groups[group].assign(data.bones[k])
        data.bones[k].color.palette=colors[group]
        ob.pose.bones[k].rotation_mode='QUATERNION'
    ob['Game skin']='/Game/Oboro/Guardians/SK_'+r.role
    return ob


def material(name):
    metal,rough={
        'Patina':(.077,.509),'Skin':(.065,.417),'Light':(.145,.206),'Tress':(.116,.353),
        'Wing':(.374,.358),'Jade':(.187,.184),'Silk':(.031,.587),'Banner':(.085,.537),
        'Edge':(.81,.221),'Lacquer':(.436,.319),'Metal':(.816,.314)
    }[name]
    m=bpy.data.materials.new('M_Ward_'+name);m.use_nodes=True
    m.metallic=metal;m.roughness=rough
    tree=m.node_tree;bs=tree.nodes.get('Principled BSDF')
    bs.inputs['Metallic'].default_value=metal
    bs.inputs['Roughness'].default_value=rough
    vc=tree.nodes.new('ShaderNodeVertexColor');vc.layer_name='Tint';vc.location=(-520,300)
    tree.links.new(vc.outputs['Color'],bs.inputs['Base Color'])
    if name in ('Light','Jade'):
        tree.links.new(vc.outputs['Color'],bs.inputs['Emission Color'])
        bs.inputs['Emission Strength'].default_value=3.4 if name=='Light' else .51
    return m


def dress(sc,rig,r,v,f,parts,ix,w,slots,labels):
    materials=[material(label) for label in labels]
    pieces=collections.defaultdict(list)
    for _,_,group,_,start,end,_ in parts:pieces[group].append((start,end))
    collection=bpy.data.collections.new('Wardrobe  /  '+titles[r.role])
    sc.collection.children.link(collection)
    for name,spans in sorted(pieces.items()):
        sel=np.concatenate([np.arange(a,b) for a,b in spans])
        lookup=np.full(len(v),-1,dtype=np.int32);lookup[sel]=np.arange(len(sel))
        keep=lookup[f[:,0]]>=0
        faces=lookup[f[keep]]
        assert faces.min()>=0
        p=v[sel]
        me=bpy.data.meshes.new(name)
        me.from_pydata((p[:,:3]*.001).tolist(),[],faces.tolist())
        me.update()
        uv=me.uv_layers.new(name='Cut')
        uv.data.foreach_set('uv',p[faces,6:8].astype('f').ravel())
        indices,table=np.unique(slots[keep],return_inverse=True)
        for k in indices:me.materials.append(materials[k])
        me.polygons.foreach_set('material_index',table.astype('i').ravel())
        me.polygons.foreach_set('use_smooth',np.ones(len(faces),dtype=bool))
        tint=me.color_attributes.new(name='Tint',type='FLOAT_COLOR',domain='POINT')
        tint.data.foreach_set('color',np.c_[p[:,8:11],np.ones(len(p))].astype('f').ravel())
        me.normals_split_custom_set_from_vertices(p[:,3:6].tolist())
        obj=bpy.data.objects.new(name,me);obj.parent=rig
        collection.objects.link(obj)
        weights=collections.defaultdict(list)
        for i,j in zip(*np.nonzero(w[sel])):
            weights[int(ix[sel[i],j]),int(round(float(w[sel[i],j])*255))].append(int(i))
        for (k,amount),ids in sorted(weights.items()):
            key=r.order[k]
            vg=obj.vertex_groups.get(key) or obj.vertex_groups.new(name=key)
            vg.add(ids,amount/255,'REPLACE')
        mod=obj.modifiers.new('Game weights','ARMATURE')
        mod.object=rig;mod.use_deform_preserve_volume=False
    assert sum(len(ob.data.polygons) for ob in collection.objects)==len(f)
    return pieces


def track(bag,key,prop,data):
    if prop=='rotation_quaternion':
        d=np.sum(data[:-1]*data[1:],axis=1)
        data[1:]*=np.cumprod(np.where(d<0,-1,1))[:,None]
    for i,col in enumerate(data.T):
        fc=bag.fcurves.new('pose.bones["'+key+'"].'+prop,index=i,group_name=key)
        # Always reset constant values when switching takes.
        n=1 if np.ptp(col)<.00000013 else len(col)
        points=fc.keyframe_points
        points.add(n)
        points.foreach_set('co',np.c_[np.arange(1,n+1),col[:n]].astype('f').ravel())
        points.foreach_set('interpolation',np.ones(n,dtype='i'))
        fc.update()


def record(r,ob,name,p,q,s):
    take=bpy.data.actions.new(r.role+' · '+name)
    take.use_fake_user=True
    take.use_frame_range=True
    take.frame_start=1;take.frame_end=len(p)
    take.asset_mark()
    take.asset_data.description='胧月 / %s   •   %s   /   %d frames at 30 fps'%(titles[r.role],name,len(p))
    take.asset_data.tags.new(titles[r.role]);take.asset_data.tags.new('Combat')
    slot=take.slots.new('OBJECT',ob.name)
    layer=take.layers.new('In place')
    bag=layer.strips.new(type='KEYFRAME').channelbags.new(slot)
    for i,k in enumerate(r.order):
        # Delta in the rest basis of this Blender bone. The game transmits
        # absolute orientations about its pivot, independent of bone roll.
        basis=np.array(ob.data.bones[k].matrix_local.to_3x3())
        if r.parent[k]:
            j=r.index[r.parent[k]]
            inv=q[:,j].transpose(0,2,1)
            offset=(inv@((p[:,i]-p[:,j])/s[:,j,None])[...,None])[...,0]
            turn=inv@q[:,i]
            scale=s[:,i]/s[:,j]
        else:
            offset=p[:,i];turn=q[:,i];scale=s[:,i]
        shift=(offset-.001*r.local(k))@basis
        spin=np.array([Matrix(m).to_quaternion()[:] for m in basis.T@turn@basis])
        track(bag,k,'location',shift)
        track(bag,k,'rotation_quaternion',spin)
        track(bag,k,'scale',np.repeat(scale[:,None],3,axis=1))
    return take


def light(sc,ob,role):
    def place(o,at,target):
        o.location=at
        o.rotation_euler=(Vector(target)-Vector(at)).to_track_quat('-Z','Y').to_euler()
        sc.collection.objects.link(o)
    for key,pos,power,width,color in (
        ('Rain',(-2.45,-3.1,3.95),429,3.8,(1,.81,.64)),
        ('Moon',(1.38,1.77,3.14),555,2.6,(.43,.73,1)),
        ('Lantern',(-1.89,1,1.8),227,1.92,(1,.32,.12)),
        ('Linen',(2.26,-3.41,2.56),180,2.7,(.79,.89,1))):
        lamp=bpy.data.lights.new(key,'AREA');lamp.energy=power
        lamp.color=color;lamp.shape='DISK';lamp.size=width
        place(bpy.data.objects.new(key,lamp),pos,(0,0,1.18))
    world=bpy.data.worlds.new('Rain');world.use_nodes=True
    bg=world.node_tree.nodes.get('Background')
    bg.inputs[0].default_value=(.042,.066,.107,1);bg.inputs[1].default_value=.52
    sc.world=world
    cam=bpy.data.cameras.new('Proscenium');cam.lens=58
    sc.camera=bpy.data.objects.new('Screen',cam)
    aim=(0,0,{'Sakuya':.99,'Akaki':1.16,'Tengu':1.18,'Raijin':1.24}[role])
    span={'Sakuya':5.56,'Akaki':6.77,'Tengu':7.64,'Raijin':6.34}[role]
    place(sc.camera,(-span*.224,-span,1.51),aim)
    sc.render.engine='CYCLES';sc.cycles.samples=32;sc.cycles.use_denoising=True
    sc.render.resolution_x=1600;sc.render.resolution_y=1200;sc.render.resolution_percentage=100
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type!='VIEW_3D':continue
            sp=area.spaces.active
            sp.clip_start=.005;sp.clip_end=80
            sp.overlay.show_floor=False;sp.overlay.show_axis_x=False;sp.overlay.show_axis_y=False
            sp.overlay.show_relationship_lines=False;sp.overlay.show_extras=False
            sp.overlay.show_bones=False
            sp.shading.type='SOLID';sp.shading.light='STUDIO';sp.shading.color_type='VERTEX'
            sp.shading.show_cavity=True;sp.shading.cavity_type='WORLD'
            rv=sp.region_3d;rv.view_distance=span*.78;rv.view_location=Vector(aim)
            rv.view_rotation=Euler(tuple(map(math.radians,(87,0,-10)))).to_quaternion()
            rv.view_perspective='ORTHO'
    ob.select_set(True);bpy.context.view_layer.objects.active=ob


def pose(ob,act,sc,at):
    ob.animation_data.action=act
    ob.animation_data.action_slot=act.slots[0]
    sc.frame_start=1;sc.frame_end=int(act.frame_end)
    sc.frame_set(at)
    bpy.context.view_layer.update()


def read_samples(r):
    folder=WORK/r.role
    raw=np.fromfile(folder/'samples.bin',dtype='<f4').reshape(-1,len(r.order),13).astype(float)
    q=raw[:,:,3:12].reshape(*raw.shape[:2],3,3).transpose(0,1,3,2)
    h=to_world(np.eye(3))
    p=raw[:,:,:3]@h
    q=h@q@h
    s=raw[:,:,12]
    actions={}
    start=0
    for row in (folder/'actions.tsv').read_text().splitlines():
        name,n=row.split('\t')
        end=start+int(n)
        actions[name]=p[start:end],q[start:end],s[start:end]
        start=end
    assert start==len(p)
    return actions


def check(path,r,actions,parts,v,w,ix):
    bpy.ops.wm.open_mainfile(filepath=str(path),use_scripts=False,load_ui=False)
    sc=bpy.context.scene;ob=sc.objects[r.role]
    assert len(bpy.data.actions)==len(actions) and len(ob.data.bones)==len(r.order)
    assert not bpy.data.libraries and not any(i.source=='FILE' for i in bpy.data.images)
    rest=np.array([np.array(ob.data.bones[k].matrix_local.to_3x3()) for k in r.order])
    ref=np.array([r.pos[k] for k in r.order])*.001
    groups=collections.defaultdict(list)
    for _,_,g,_,a,b,_ in parts:groups[g].append(np.arange(a,b))
    ids={g:np.concatenate(entries) for g,entries in groups.items()}
    samples=0;error=0.;surface=0.
    for name,(p,q,s) in actions.items():
        a=bpy.data.actions[r.role+' · '+name]
        assert a.use_fake_user and int(a.frame_end)==len(p)
        for t in (0,len(p)//2,len(p)-1):
            pose(ob,a,sc,t+1)
            bones=np.array([np.array(ob.pose.bones[k].matrix) for k in r.order])
            error=max(error,np.max(norm(bones[:,:3,3]-p[t])),
                np.max(norm(bones[:,:3,:3]-(q[t]@rest)*s[t,:,None,None])))
            if t==len(p)//2:
                deps=bpy.context.evaluated_depsgraph_get()
                for key,sel in ids.items():
                    mesh=sc.objects[key].evaluated_get(deps).data
                    actual=np.empty((len(sel),3),dtype=np.float32)
                    mesh.vertices.foreach_get('co',actual.ravel())
                    ids4=ix[sel]
                    delta=(v[sel,None,:3]*.001-ref[ids4])*s[t,ids4,None]
                    target=p[t,ids4]+(q[t,ids4]@delta[...,None])[...,0]
                    combined=(target*w[sel,:,None]).sum(axis=1)
                    surface=max(surface,np.max(norm(combined-actual)))
                    samples+=len(sel)
    print('REOPEN',r.role,len(actions),'actions,',samples,'skin samples, max bone',error,'max surface mm',surface*1000,flush=True)
    assert error<.0002 and surface<.0002


def run(role):
    _,f,_,_,parts,_,markers=load_cut(role)
    r=Rig(role,markers)
    with np.load(WORK/role/'weights.npz') as d:
        v,ix,w,slots=[d[k] for k in ('v','ix','w','slots')]
        assert r.order==d['order'].tolist()
    labels=json.loads((WORK/role/'bind.json').read_text())['slots']
    actions=read_samples(r)
    ART.mkdir(exist_ok=True,parents=True)
    path=ART/(role+'-Combat.blend')
    if 'audit' not in ARGS:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        sc=bpy.context.scene;sc.name=titles[role]+'   /   Combat library'
        sc.unit_settings.system='METRIC';sc.render.fps=30;sc.render.fps_base=1
        ob=skeleton(sc,r)
        dress(sc,ob,r,v,f,parts,ix,w,slots,labels)
        light(sc,ob,role)
        takes=[record(r,ob,k,*data) for k,data in actions.items()]
        guide=bpy.data.texts.new('README · '+titles[role])
        guide.write('胧月  /  '+titles[role]+'\n\n30 fps，米制，角色正面朝 −Y。选中角色骨架，在动作编辑器切换下列片段。\n'
            '按空格播放，切换后可在时间轴设置动作起止帧。视图叠加中可打开骨骼。\n'
            '骨骼分组可单独显示。每个零件最多四个骨骼权重，使用与 UE 相同的八位量化值。\n'
            '此处在原地演示姿态，战斗中的平移、转向和打击停顿由游戏接管。\n\n'+
            '\n'.join('%s    /    1–%d'%(a.name,a.frame_end) for a in takes))
        ob.animation_data_create()
        active,frame={'Sakuya':(4,50),'Akaki':(10,25),'Tengu':(0,14),'Raijin':(0,12)}[role]
        pose(ob,takes[active],sc,frame)
        bpy.context.preferences.filepaths.save_version=0
        bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True)
    check(path,r,actions,parts,v,w,ix)


if __name__=='__main__':
    for name in chosen():run(name)
