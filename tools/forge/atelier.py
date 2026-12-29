"""Blender modelling and export tools for Oboro. Artist space is Y-up facing -Z."""
import bpy, bmesh, numpy as np, random, os, json, struct, gzip, array, math, time
from math import sin,cos,pi,tau,sqrt,atan2,pow,exp
from pathlib import Path
from mathutils import Vector, Quaternion, Matrix, Euler
from contextlib import contextmanager
from functools import lru_cache
from collections import defaultdict

ROOT=Path(__file__).resolve().parents[2]
STAGE=ROOT/'Content/Stage'
ART=ROOT/'Art'
BONE_NAMES='Root Body Head Thigh.L Shin.L Thigh.R Shin.R Arm.L Forearm.L Arm.R Forearm.R Sword Sash Scarf1 Scarf2 Scarf3 Scarf4 Scarf5 Scarf6 Foot.L Foot.R Saya Hand.L Aureole Wheel PalmHigh.L WristHigh.L FlameHigh.L PalmHigh.R WristHigh.R FlameHigh.R PalmLow.L WristLow.L FlameLow.L PalmLow.R WristLow.R FlameLow.R'.split()
BONES=len(BONE_NAMES)
GROUPS=('Sakuya','Akaki','Sanctuary','Yukikage','Sakasa')
SILK,METAL,LIGHT,STONE,LEAVES,WOOD,BARK,LEATHER,CRANE,BLADE,BOULDERS,HAIR,SATIN,BRASS,LACQUER,IVORY,MENPO,PEARL,FLAME,INK=range(20)
# Albedo factor is linear, texture RGB is sRGB. Parametrisation shared by preview and engine.
MATS=[
 ('Silk','quatrefoil_jacquard_fabric',.75,0.,2.9,.28),
 ('Blued steel','blue_metal_plate',.34,.69,1.04,4.7),
 ('Fire','',.46,0,2.7,0),
 ('Granite','rock_pitted_mossy',.78,.04,2.6,.91),
 ('Autumn','',.77,0.,1.,0),
 ('Painted cedar','japanese_cedar_planks',.45,.14,2.53,.37),
 ('Maple','trident_maple_bark',.83,0,2.6,1.25),
 ('Leather','fabric_leather_01',.55,.12,2.1,.62),
 ('Moon crane','Crane',.512,.168,1.64,0),
 ('Hamon','Blade',.34,.55,1.18,1.),
 ('Lichen','Boulders',.7,0,1.2,.88),
 ('Hair','',.51,.08,1,0),
 ('Satin','quatrefoil_jacquard_fabric',.577,.05,1.53,.453),
 ('Gold','blue_metal_plate',.32,.74,1.,3.71),
 ('Lacquer','blue_metal_plate',.36,.369,1.,4.526),
 ('Ivory','',.46,.07,1.,0),
 ('Oracle','Menpo',.42,.105,1.16,0),
 ('Moon fur','',.614,.031,1.28,0),
 ('Starlight','',.34,.136,2.7,0),
 ('Fox · lacquer','',.442,.339,1.32,0),
]
def matpath(stem,suffix):
    root=STAGE/'Surfaces'
    path=root/f'{stem}_{suffix}.jpg'
    return path if path.exists() else path.with_suffix('.png')
def linear(x):return x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4
def clamp(x):return max(0,min(1,x))
def sat(x):return max(.05,min(1.65,x))
def lerp(a,b,t):return a+(b-a)*t
def smooth(x):return clamp(x)**2*(3-2*clamp(x))
def pulse(x,width):return exp(-(x/width)**2)
def polar(x,y,r,a):return (x+r*cos(a),y+r*sin(a))
def V(x,y,z):return Vector((x,y,z))
def B(p):return V(p[0],-p[2],p[1])
def W(p):return V(p[0],p[2],-p[1])
def ring(theta,y,w,d=None):return V(w*sin(theta),y,(d if d!=None else w)*cos(theta))
def basis(x,y,z):return Matrix((x,y,z)).transposed()
def roll(x=0,y=0,z=0):return Euler((x,y,z),'XYZ').to_matrix()
def rnd(a=0,b=1):return random.uniform(a,b)
def choose(a):return random.choice(a)
def srgb(hexcode,gain=1.):
    if type(hexcode)!=int:return tuple(k*gain for k in hexcode)
    return tuple(linear(((hexcode>>i)&255)/255)*gain for i in [16,8,0])
def tint(c,t):return tuple(e*t for e in srgb(c))
def fade(a,b,t):return tuple(lerp(x,y,t) for x,y in zip(srgb(a),srgb(b)))

def init():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.engine='CYCLES'
    bpy.context.scene.cycles.samples=16
    bpy.context.preferences.filepaths.save_version=0
    random.seed(5239)
    for name in GROUPS:
        c=bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(c)
    data={'materials':[{'id':i,'name':name,'map':stem,'rough':rough,'metal':metal,'scale':scale,'normal':normal} for i,(name,stem,rough,metal,scale,normal) in enumerate(MATS)]}
    (STAGE/'Materials.json').write_text(json.dumps(data,indent=2))
@lru_cache(None)
def shader(id):
    name,stem,rough,metal,scale,normal=MATS[id]
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    n=m.node_tree.nodes
    link=m.node_tree.links.new
    bs=n.get('Principled BSDF')
    bs.inputs['Metallic'].default_value=metal
    bs.inputs['Roughness'].default_value=rough
    vertex=n.new('ShaderNodeVertexColor');vertex.layer_name='Pigment'
    vertex.location=(-790,390)
    color=vertex.outputs['Color']
    def img(path,x,y,isdata=False):
        image=bpy.data.images.load(str(path),check_existing=True)
        if isdata:image.colorspace_settings.name='Non-Color'
        a=n.new('ShaderNodeTexImage')
        a.location=(x,y)
        a.image=image
        return a.outputs['Color']
    if stem and matpath(stem,'C').exists():
        tex=img(matpath(stem,'C'),-780,150)
        mul=n.new('ShaderNodeMixRGB');mul.location=(-540,240);mul.blend_type='MULTIPLY'
        mul.inputs[0].default_value=1.
        if id in (METAL,LACQUER,BRASS,SILK,SATIN,WOOD,STONE):
            channels=n.new('ShaderNodeSeparateXYZ');channels.location=(-708,600);link(tex,channels.inputs[0])
            bias=n.new('ShaderNodeMath');bias.operation='MULTIPLY_ADD';bias.location=(-553,611)
            metal=id in (METAL,LACQUER,BRASS)
            gain,add=(10,.39) if metal else ((1.53,.22) if id in (SILK,SATIN) else (.91,.165) if id==WOOD else (.776,.061))
            link(channels.outputs[1 if metal else 0],bias.inputs[0]);bias.inputs[1].default_value=gain;bias.inputs[2].default_value=add
            tex=bias.outputs[0]
        link(tex,mul.inputs[1]);link(color,mul.inputs[2])
        color=mul.outputs['Color']
        if normal and matpath(stem,'N').exists():
            tex=img(matpath(stem,'N'),-690,-285,True)
            norm=n.new('ShaderNodeNormalMap');norm.location=(-395,-200)
            norm.inputs['Strength'].default_value=normal
            link(tex,norm.inputs['Color']);link(norm.outputs[0],bs.inputs['Normal'])
    if scale!=1:
        mul=n.new('ShaderNodeVectorMath');mul.operation='SCALE';mul.location=(-318,230)
        link(color,mul.inputs[0]);mul.inputs[3].default_value=scale;color=mul.outputs[0]
    link(color,bs.inputs['Base Color'])
    if id in (LIGHT,FLAME):
        link(color,bs.inputs['Emission Color']);bs.inputs['Emission Strength'].default_value=2.3
    return m

def imported(src):
    """Read the public-domain glTFs with Blender; retain the authored seam UVs."""
    bpy.ops.object.select_all(action='DESELECT')
    bpy.ops.import_scene.gltf(filepath=str(ART/'Library'/src/(src+'.gltf')))
    result=[]
    for obj in sorted(bpy.context.selected_objects,key=lambda o:o.name):
        if obj.type!='MESH':continue
        t=obj.data;t.calc_loop_triangles()
        uv=t.uv_layers.active.data
        lookup={};vs=[];uvs=[];fs=[]
        for face in t.loop_triangles:
            indices=[]
            for li in face.loops:
                idx=t.loops[li].vertex_index;xy=tuple(uv[li].uv)
                key=(idx,xy)
                if key not in lookup:
                    lookup[key]=len(vs)
                    vs.append(W(t.vertices[idx].co));uvs.append(xy)
                indices.append(lookup[key])
            fs.append(indices)
        result.append((vs,uvs,fs))
        bpy.data.objects.remove(obj,do_unlink=True)
    return result

class Surface:
    def __init__(self):
        self.v=[];self.uv=[];self.c=[];self.polys=[]
    def append(self,p,c,uv):
        self.v.append(B(p));self.uv.append(uv);self.c.append((*c,1))
    def create(self,name,material,group,id,smoothly=True):
        mesh=bpy.data.meshes.new(name)
        mesh.from_pydata(self.v,[],self.polys)
        mesh.update()
        col=mesh.color_attributes.new(name='Pigment',type='BYTE_COLOR',domain='POINT')
        col.data.foreach_set('color',np.asarray(self.c,dtype=np.float32).ravel())
        uv=mesh.uv_layers.new(name='Weave')
        loops=np.zeros(len(mesh.loops),dtype=np.int32);mesh.loops.foreach_get('vertex_index',loops)
        pairs=np.asarray(self.uv,dtype=np.float32)
        uv.data.foreach_set('uv',np.ascontiguousarray(pairs[loops]).ravel())
        mesh.polygons.foreach_set('use_smooth',np.full(len(self.polys),smoothly,dtype=bool))
        mesh.materials.append(shader(material))
        obj=bpy.data.objects.new(name,mesh)
        obj['boneIndex']=id;obj['materialIndex']=material
        bpy.data.collections[GROUPS[group]].objects.link(obj)
        return obj

class Model:
    def __init__(self,index):
        self.index=index;self.bone=-1;self.tag='Body'
        self.origin=V(0,0,0);self.rot=Matrix.Identity(3)
        self.parts=defaultdict(Surface)
        self.objects=[]
    @contextmanager
    def at(self,pos=(0,0,0),rot=None,scale=1):
        old,prev=self.origin,self.rot
        self.origin,self.rot=old+prev@Vector(pos),prev@(rot or Matrix.Identity(3))*scale
        yield
        self.origin,self.rot=old,prev
    def select(self,tag,bone=-1):self.tag=tag;self.bone=bone
    def point(self,p):return self.origin+self.rot@Vector(p)
    def mesh(self,vs,fs,c,mat,uvs=None,shades=None):
        p=self.parts[(self.bone,self.tag,mat)];n=len(p.v);color=srgb(c)
        for i,v in enumerate(vs):
            uv=uvs[i] if uvs else (v[0],v[1])
            p.append(self.point(v),tint(color,shades[i]) if shades else color,uv)
        p.polys.extend([tuple(k+n for k in poly) for poly in fs])
    def grid(self,fn,U,D,c,mat,*,uv=None,shade=None,flip=False,holes=None):
        p=self.parts[(self.bone,self.tag,mat)]
        col=srgb(c) if not callable(c) else None
        start=len(p.v)
        for j in range(D+1):
            v=j/D
            for i in range(U+1):
                u=i/U
                color=col if col is not None else srgb(c(u,v))
                if shade:color=tint(color,shade(u,v))
                p.append(self.point(fn(u,v)),color,uv(u,v) if uv else (u,v))
                if not i or not j or (holes and holes((i-.5)/U,(j-.5)/D)):continue
                k=start+(U+1)*j+i
                poly=(k-U-2,k-U-1,k,k-1)
                p.polys.append(poly[::-1] if flip else poly)
    def orb(self,center,radii,c,m=SILK,n=14,d=9,rot=None):
        with self.at(center,rot):
            x,y,z=radii
            self.grid(lambda u,v:ring(tau*u,(sin((v-.5)*pi))*y,x*max(.003,sin(v*pi)),z*max(.003,sin(v*pi))),n,d,c,m)
    def lathe(self,profile,c,m,n=24,arc=(0,tau),bias=None,shade=None,uv=None,flip=False):
        """Each ring is y, x radius, optional z radius, optional z and x offsets."""
        def vertex(u,v):
            row=profile[round(v*(len(profile)-1))]
            a=lerp(*arc,u);y,x=row[:2];z=row[2] if len(row)>2 else x
            p=ring(a,y,x,z)
            if len(row)>3:p.z+=row[3]
            if len(row)>4:p.x+=row[4]
            return bias(p,a,v) if bias else p
        self.grid(vertex,n,len(profile)-1,c,m,shade=shade,uv=uv,flip=flip)
    def tube(self,path,radius,c,m,n=6,flat=1,guide=None,closed=False,shade=None,uv=None):
        """Parallel transport along a polyline. Radius can be a list of widths or a function."""
        ps=list(map(Vector,path));frames=[]
        if len(ps)<2:return
        ax=None
        for i,p in enumerate(ps):
            prev=ps[i-1] if i else ps[-2] if closed else p
            end=ps[i+1] if i+1<len(ps) else ps[1] if closed else p
            tangent=(end-prev).normalized()
            if guide is not None:ax=Vector(guide)
            if ax is None or abs(tangent.dot(ax))>.999:
                ax=V(0,0,1) if abs(tangent.z)<.97 else V(0,1,0)
            other=tangent.cross(ax).normalized()
            ax=other.cross(tangent)
            w=radius(i/(len(ps)-1)) if callable(radius) else radius[i] if isinstance(radius,(tuple,list)) else radius
            frames.append((p,ax*w,other*w*flat))
        def vert(u,v):
            p,x,y=frames[round(v*(len(ps)-1))]
            return p+x*cos(u*tau)+y*sin(u*tau)
        self.grid(vert,n,len(ps)-1,c,m,shade=shade,uv=uv)
    def silk(self,p,w,c,m=SILK,steps=8,n=6,flat=1,**kwargs):
        self.tube(spline(p,steps),w,c,m,n,flat,**kwargs)
    def hoop(self,y,x,z,w,c,m,n=30,zoff=0,xoff=0,start=0,end=tau,segments=5):
        self.tube([ring(lerp(start,end,i/n),y,x,z)+V(xoff,0,zoff) for i in range(n+1)],w,c,m,segments,closed=(end-start)>6.27)
    def finish(self):
        for (bone,tag,m),surf in self.parts.items():
            if not surf.polys:continue
            stem=f'{tag} | {MATS[m][0]}'
            idx=bone if self.index==4 else bone+BONES*(2 if self.index==3 else self.index) if bone>=0 else -1
            obj=surf.create(stem,m,self.index,idx)
            self.objects.append(obj)
        self.parts.clear()
        return self.objects

def sample_curve(points,t):
    x=clamp(t)*(len(points)-1)
    i=min(len(points)-2,int(x));u=x-i
    a,b,c,d=(points[max(0,min(len(points)-1,k))] for k in range(i-1,i+3))
    return b+((c-a)+(a*2-b*5+c*4-d+(b*3-c*3-a+d)*u)*u)*(.5*u)
def spline(points,n):
    p=list(map(Vector,points))
    return [sample_curve(p,i/n) for i in range(n+1)]
def decimate(obj,ratio):
    mod=obj.modifiers.new('Screen size','DECIMATE');mod.ratio=ratio
def subd(obj,levels):
    mod=obj.modifiers.new('Smooth folds','SUBSURF');mod.levels=levels;mod.render_levels=levels
def bake_ao(obj,energy=.46,maxdist=.172,steps=7):
    """Bake a short-range accessibility term into the pigment channel."""
    from mathutils.bvhtree import BVHTree
    mesh=obj.data
    tree=BVHTree.FromPolygons([v.co for v in mesh.vertices],[p.vertices[:] for p in mesh.polygons])
    c=mesh.color_attributes.get('Pigment')
    axes=[]
    for i in range(steps):
        a=2.39996*i;z=sqrt((i+.5)/steps);r=sqrt(1-z*z)
        axes.append(Vector((r*cos(a),r*sin(a),z)))
    for v in mesh.vertices:
        if v.normal.length_squared<.01:continue
        q=v.normal.to_track_quat('Z','Y');start=v.co+v.normal*.001
        amount=0.
        for d in axes:
            hit=tree.ray_cast(start,q@d,maxdist)
            if hit[0] is not None:amount+=1-hit[3]/maxdist
        factor=1.-energy*(amount/steps)**.83
        px=c.data[v.index];px.color=(*(t*factor for t in px.color[:3]),1.)

# Store the Blender evaluated mesh in a compact format. lib UE and WebGL read this structure directly.
def section(obj,deps):
    applied=obj.evaluated_get(deps)
    mesh=applied.to_mesh()
    try:
        mesh.calc_loop_triangles()
        count=len(mesh.vertices)
        coords=np.empty((count,3),dtype=np.float32)
        norms=coords.copy()
        colors=np.empty((count,4),dtype=np.float32)
        uv=np.zeros((count,2),dtype=np.float32)
        mesh.vertices.foreach_get('co',coords.ravel())
        mesh.vertices.foreach_get('normal',norms.ravel())
        mesh.color_attributes.get('Pigment').data.foreach_get('color_srgb',colors.ravel())
        loops=np.zeros(len(mesh.loops),dtype=np.int32)
        mesh.loops.foreach_get('vertex_index',loops)
        uvs=np.empty((len(loops),2),dtype=np.float32)
        mesh.uv_layers.active.data.foreach_get('uv',uvs.ravel())
        uv[loops]=uvs
        vi=np.empty(len(mesh.loop_triangles)*3,dtype=np.uint32)
        mesh.loop_triangles.foreach_get('vertices',vi.view(np.int32))
        # Artist meshes use split UVs, hence vertices and UVs are in one-to-one correspondence.
        coords=coords[:,[0,2,1]];coords[:,2]*=-1
        norms=norms[:,[0,2,1]];norms[:,2]*=-1
        header=struct.pack('<iiII',obj['boneIndex'],obj['materialIndex'],count,len(vi))
        payload=np.zeros((count,24),dtype='u1')
        payload[:,:12]=np.ascontiguousarray(coords,dtype='<f4').view('u1').reshape(-1,12)
        payload[:,12:15]=np.rint(np.clip(norms,-1,1)*127).astype('i1').view('u1')
        payload[:,16:20]=np.ascontiguousarray(uv,dtype='<f2').view('u1').reshape(-1,4)
        payload[:,20:]=np.rint(np.clip(colors,0,1)*255).astype('u1')
        idx=vi.astype('<u2' if count<65536 else '<u4')
        return header+payload.tobytes()+idx.tobytes(),len(vi)//3
    finally:applied.to_mesh_clear()

def save_mesh(objects,name,lights=[]):
    deps=bpy.context.evaluated_depsgraph_get()
    sections=[]
    tri=0
    for obj in objects:
        raw,n=section(obj,deps)
        tri+=n;sections.append(raw)
    data=(struct.pack('<III',0x4f425232,len(sections),len(lights))+b''.join(sections)+np.array(lights,dtype='<f4').tobytes())
    dest=STAGE/f'{name}.meshbin'
    dest.write_bytes(data)
    compressed=gzip.compress(data,compresslevel=5,mtime=0)
    (STAGE/f'{name}.meshbin.gz').write_bytes(compressed)
    print('EXPORTED',name,len(sections),'sections',tri,'tris',len(data),'bytes',len(compressed),'compressed',flush=True)

