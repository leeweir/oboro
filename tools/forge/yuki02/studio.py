"""Model construction primitives. Artist-facing lengths are millimeters.
The project stores meters, +Z up, the model's anatomical left is +X.
"""
from pathlib import Path
import bpy,sys,os,random,math,time,colorsys
import numpy as np
from math import *
from mathutils import Matrix, Quaternion, Vector as V
from mathutils.bvhtree import BVHTree

root=Path(__file__).resolve().parents[3]
art=root/'Art/Studies/Yuki-02'
show=root/'Showcase/Yuki-02'
work=root/'.tools/atelier-yuki'
for path in (art,show,work):path.mkdir(exist_ok=True,parents=True)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
def param(name,default=None):
    return args[args.index(name)+1] if name in args else default
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.edit.use_global_undo=False
    bpy.context.preferences.filepaths.save_version=0
    bpy.context.scene.render.engine='CYCLES'
    bpy.context.scene.name="Oboro     /     Yuki     雪女"
reset()
sc=bpy.context.scene
sc.unit_settings.system='METRIC'
sc.unit_settings.length_unit='CENTIMETERS'
sc.unit_settings.scale_length=1
sc.cycles.max_bounces=7
sc.cycles.diffuse_bounces=2
sc.cycles.glossy_bounces=3
sc.cycles.transmission_bounces=5
sc.cycles.transparent_max_bounces=7
sc.cycles.volume_bounces=0
sc.cycles.caustics_reflective=False
sc.cycles.caustics_refractive=False
sc.cycles.sample_clamp_indirect=5.
sc.render.resolution_percentage=100
sc.render.image_settings.file_format='PNG'
sc.render.image_settings.color_mode='RGB'
sc.render.image_settings.color_depth='8'
sc.render.use_stamp_filename=False
sc.render.use_file_extension=True
sc.render.use_persistent_data=True
sc.cycles.use_denoising=True
sc.cycles.use_adaptive_sampling=True
sc.cycles.adaptive_threshold=.018
sc.render.film_transparent=False
sc.render.fps=24
sc.render.image_settings.compression=18
if 'metal' in args:
    prefs=bpy.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type='METAL'
    prefs.refresh_devices()
    for d in prefs.devices:d.use=d.type=='METAL'
    if any(d.use for d in prefs.devices):sc.cycles.device='GPU'
    print("Backend",sc.cycles.device,flush=True)

sc.view_settings.view_transform='AgX'
sc.view_settings.look='AgX - Medium High Contrast'
sc.view_settings.exposure=.15
# Phase markers in the build log, independent of engine or GUI language.
stamp=time.monotonic()
def phase(*s):print('YUKI',round(time.monotonic()-stamp,2),*s,flush=True)
X=V((1,0,0));Y=V((0,1,0));Z=V((0,0,1));O=V((0,0,0))
L=1.e-3
def clamp(x,a=0.,b=1.):return min(b,max(a,x))
def ease(x):
    t=clamp(x);return t*t*(3-2*t)
def ramp(a,b,x):return ease((x-a)/(b-a))
def mix(a,b,t):return a+(b-a)*t
def gauss(x):return exp(-x*x)
def vec(p):return p if type(p)==V else V(p)
def unit(p,d=Z):return p.normalized() if p.length_squared>1.e-12 else d.copy()
def rgb(h):
    if isinstance(h,(int,np.integer)):
        v=[((int(h)>>i)&255)/255. for i in (16,8,0)]
        return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in v)
    return tuple(h[:3])
def rgba(h):return (*rgb(h),1.)
def tint(a,b,v):return tuple(mix(x,y,v) for x,y in zip(rgb(a),rgb(b)))
def bright(a,p):return tuple(x*p for x in rgb(a))
def rz(t):return Matrix.Rotation(t,3,'Z')
def ry(t):return Matrix.Rotation(t,3,'Y')
def rx(t):return Matrix.Rotation(t,3,'X')
def basis(x,y,z):return Matrix((x,y,z)).transposed()
def at(q):return Matrix.Translation(vec(q)*L)
def setx(ob,p=O,m=None):
    ob.location=vec(p)*L
    if m is not None:
        ob.rotation_mode='QUATERNION'
        ob.rotation_quaternion=m.to_quaternion()
    return ob
def cat(a,b,c,d,t):
    return b+.5*t*(c-a+t*(2*a-5*b+4*c-d+t*(3*(b-c)+d-a)))
def spline(control,t,cyc=False):
    n=len(control)
    k=float(t)*(n if cyc else n-1)
    i=floor(k)
    def p(j):return control[j%n if cyc else min(n-1,max(0,j))]
    return cat(p(i-1),p(i),p(i+1),p(i+2),k-i)
def smooth(control,n,cyc=False):
    c=[V(p) for p in control]
    return [spline(c,i/n,cyc) for i in range(n+(not cyc))]
def values(y,keys,i=1):
    for a,b in zip(keys,keys[1:]):
        if y<=b[0]:
            return mix(a[i],b[i],clamp((y-a[0])/(b[0]-a[0])))
    return keys[-1][i]
def hermite(y,keys,i=1):
    j=0
    while j<len(keys)-2 and keys[j+1][0]<y:j+=1
    a,b,c,d=keys[max(0,j-1)],keys[j],keys[j+1],keys[min(j+2,len(keys)-1)]
    span=c[0]-b[0];t=clamp((y-b[0])/span)
    m=(c[i]-a[i])*span/(c[0]-a[0]);n=(d[i]-b[i])*span/(d[0]-b[0])
    return b[i]+(c[i]-b[i])*ease(t)+t*(1-t)*((1-t)*m-t*n)
def side(s):return '.L' if s>0 else '.R'
def cname(name):return name.replace('/',' · ')

collections={}
def group(name):
    if isinstance(name,bpy.types.Collection):return name
    if name in collections:return collections[name]
    parent=sc.collection if '/' not in name else group(name.rsplit('/',1)[0])
    coll=bpy.data.collections.new(name.split('/')[-1])
    parent.children.link(coll)
    collections[name]=coll
    return coll
def link(data,name,g):
    o=bpy.data.objects.new(name,data)
    group(g).objects.link(o)
    return o
def empty(name,g,loc=O,rot=None,size=30):
    o=setx(link(None,name,g),loc,rot)
    o.empty_display_size=size*L
    o.empty_display_type='PLAIN_AXES'
    return o
def parent(o,anchor,keep=False):
    if anchor is not None:
        if keep:
            bpy.context.view_layer.update()
            o.parent=anchor;o.matrix_parent_inverse=anchor.matrix_world.inverted()
        else:o.parent=anchor
    return o
def subdiv(o,n=1):
    if n:
        mod=o.modifiers.new("Silhouette   |   Subdivision","SUBSURF")
        mod.levels=min(n,1);mod.render_levels=n
        mod.show_only_control_edges=True
        mod.use_creases=True
    return o
def solid(o,t,edge=None,offset=-1):
    if not t:return o
    mod=o.modifiers.new('Edge return   |   thickness','SOLIDIFY')
    mod.thickness=t*L;mod.offset=offset
    if edge is not None:
        o.data.materials.append(edge)
        mod.material_offset_rim=len(o.data.materials)-1
    return o
def bevel(o,width,n=2):
    if width:
        mod=o.modifiers.new('Micro bevel','BEVEL')
        mod.width=width*L;mod.segments=n
        mod.limit_method='ANGLE';mod.angle_limit=.38
    return o
def attribute(m,colors,name='Tint'):
    att=m.color_attributes.new(name=name,type='FLOAT_COLOR',domain='POINT')
    a=np.ascontiguousarray(colors,dtype=np.float32)
    if a.shape[1]==3:a=np.c_[a,np.ones(len(a),dtype='f')]
    att.data.foreach_set('color',a.ravel())
    return att
def mesh(name,g,ps,fs,mat=None,*,colors=None,uv=None,shade=True,n=0,thick=0,rim=None,bev=0,par=None,flip=False,idx=None):
    data=bpy.data.meshes.new(name)
    if flip:fs=[f[::-1] for f in fs]
    data.from_pydata(ps*L if isinstance(ps,np.ndarray) else [(x*L,y*L,z*L) for x,y,z in ps],[],fs)
    if mat is not None:
        for m in mat if isinstance(mat,(tuple,list)) else (mat,):data.materials.append(m)
    if shade:data.polygons.foreach_set('use_smooth',np.ones(len(data.polygons),dtype=bool))
    if idx is not None:data.polygons.foreach_set('material_index',np.array(idx,dtype=np.int32))
    if colors is not None:attribute(data,colors)
    if uv is not None:
        attr=data.uv_layers.new(name='Cut')
        loop=np.empty(len(data.loops),dtype=np.int32)
        data.loops.foreach_get("vertex_index",loop)
        attr.data.foreach_set('uv',np.asarray(uv,dtype='f')[loop].ravel())
    data.update()
    ob=parent(link(data,name,g),par)
    if n:subdiv(ob,n)
    if thick:solid(ob,thick,rim)
    if bev:bevel(ob,bev)
    return ob
def rectfaces(nu,nv,wrap=False,close=False):
    a=nu+int(not wrap);b=nv+int(not close)
    return [(j*a+i,j*a+(i+1)%a,((j+1)%b)*a+(i+1)%a,((j+1)%b)*a+i) for j in range(nv) for i in range(nu)]
def grid(name,g,fn,nu,nv,mat,*,wrap=False,close=False,paint=None,uvf=None,**kw):
    ps=[];colors=[];uv=[]
    for j in range(nv+int(not close)):
        v=j/nv
        for i in range(nu+int(not wrap)):
            u=i/nu
            p=fn(u,v)
            ps.append(p)
            if paint:colors.append(paint(u,v,p))
            if uvf:uv.append(uvf(u,v))
    return mesh(name,g,ps,rectfaces(nu,nv,wrap,close),mat,colors=colors or None,uv=uv or None,**kw)


def take(o,c,rot=None):return setx(o,c,rot)
def orb(name,g,c,r,mat,seg=28,steps=16,M=None,**kw):
    if isinstance(r,(float,int)):r=(r,)*3
    # avoid collapsed quads at poles
    ps=[(0,0,-r[2])]
    for j in range(1,steps):
        a=(j/steps-.5)*pi
        for i in range(seg):
            b=i*tau/seg
            ps.append((r[0]*sin(b)*cos(a),-r[1]*cos(b)*cos(a),r[2]*sin(a)))
    ps.append((0,0,r[2]))
    fs=[(0,1+(i+1)%seg,1+i) for i in range(seg)]
    fs.extend(tuple(k+1 for k in f) for f in rectfaces(seg,steps-2,True))
    fs.extend((1+(steps-2)*seg+i,1+(steps-2)*seg+(i+1)%seg,len(ps)-1) for i in range(seg))
    return take(mesh(name,g,ps,fs,mat,**kw),c,M)
def prof(name,g,c,rings,mat,seg=40,M=None,**kw):
    pts=[(r*sin(tau*i/seg),-r*cos(tau*i/seg),h) for h,r in rings for i in range(seg)]
    fs=rectfaces(seg,len(rings)-1,True)
    fs.extend((tuple(reversed(range(seg))),tuple(range(len(pts)-seg,len(pts)))))
    return take(mesh(name,g,pts,fs,mat,**kw),c,M)
def hoop(name,g,c,r,t,mat,M=None,nu=72,nv=10,**kw):
    fn=lambda a,b:((r+t*cos(tau*b))*sin(tau*a),-(r+t*cos(tau*b))*cos(tau*a),t*sin(tau*b))
    return take(grid(name,g,fn,nu,nv,mat,wrap=True,close=True,**kw),c,M)
class LineSet:
    """Many tapered strands in one editable curve datablock."""
    def __init__(self,name,g,mat,depth=1,res=0,par=None,caps=True):
        data=bpy.data.curves.new(name,'CURVE')
        data.dimensions='3D'
        data.resolution_u=2;data.bevel_resolution=res;data.bevel_depth=depth*L
        data.use_fill_caps=caps
        for m in mat if isinstance(mat,(list,tuple)) else (mat,):data.materials.append(m)
        self.o=parent(link(data,name,g),par)
        self.data=data
        self.n=0
    def add(self,pts,r=1,index=0,loop=False):
        a=np.asarray(pts,dtype=np.float32)
        n=len(a)
        if n<2:return
        s=self.data.splines.new('POLY')
        s.points.add(n-1)
        s.points.foreach_set('co',np.c_[a*L,np.ones(n,dtype='f')].ravel())
        if callable(r):r=[r(i/(n-1)) for i in range(n)]
        if np.isscalar(r):r=np.full(n,r,dtype='f')
        s.points.foreach_set('radius',np.ascontiguousarray(r,dtype='f'))
        s.use_cyclic_u=loop
        s.material_index=index
        self.n+=1
        return self.o
def stroke(name,g,points,r,mat,n=None,loop=False,res=1,par=None):
    obj=LineSet(name,g,mat,1,res,par)
    return obj.add(smooth(points,n,loop) if n else points,r,loop=loop)
def fixed(o,string):o['Workshop']=string;return o
def bvh(ob):
    d=bpy.context.evaluated_depsgraph_get()
    return BVHTree.FromObject(ob,d)
def patch(x,y,z,tree):
    hit,n,i,dist=tree.ray_cast((x*L,y*L,z*L),Y,1)
    return hit/L if hit is not None else None
def camera(name,eye,to,lens=80,w=.3,clip=.014,ortho=False,par=None):
    cam=bpy.data.cameras.new(name);cam.lens=lens
    cam.clip_start=clip;cam.clip_end=180
    cam.display_size=.095
    cam.sensor_width=36
    if ortho:cam.type='ORTHO';cam.ortho_scale=w
    ob=link(cam,name,'90  |  Lenses')
    ob.location=V(eye)*L
    ob.rotation_euler=(V(to)-V(eye)).to_track_quat('-Z','Y').to_euler()
    return parent(ob,par)
def area(name,eye,to,watts,size,color,shape='DISK',g='91  |  Softboxes',spec=1):
    m=bpy.data.lights.new(name,'AREA')
    m.shape=shape;m.energy=watts;m.size=size/1000
    m.color=rgb(color)
    m.specular_factor=spec
    ob=link(m,name,g)
    ob.location=V(eye)*L
    ob.rotation_euler=(V(to)-V(eye)).to_track_quat('-Z','Y').to_euler()
    return ob
def env(col,power=.4):
    sc.world=m=bpy.data.worlds.new('Moon silk')
    if bpy.app.version<(5,0,0):m.use_nodes=True
    bg=m.node_tree.nodes.get('Background')
    bg.inputs[0].default_value=rgba(col);bg.inputs[1].default_value=power
def render(cam,path,w=640,h=640,samples=5,save=False):
    sc.render.resolution_x=w;sc.render.resolution_y=h;sc.camera=cam
    sc.render.filepath=str(path.resolve())
    sc.cycles.samples=samples
    phase('Start render',cam.name,path.name,w,h,samples)
    bpy.ops.render.render(write_still=True)
    phase('End render',path)
