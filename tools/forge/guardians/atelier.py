"""Common geometry for the three guardians.  Units in the workshop are mm.
Run from a clean background Blender process. The Snow Bride studio provides
the shared mesh writer, curve batching, cameras, and color management.
"""
from pathlib import Path
import sys
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'yuki02'))
sys.path.insert(0,str(here))
from studio import *
from surfaces import *
from cord import frames
from functools import partial, lru_cache
from contextlib import contextmanager
from types import SimpleNamespace
from random import Random

study=root/'Art/Studies/Guardians-02'
show=root/'Showcase/Guardians-02'
work=root/'.tools/atelier-guardians'
for path in (study,show,work):path.mkdir(exist_ok=True,parents=True)
role=param('role','Akaki')
title={'Akaki':'镜界 · 赤鬼武者','Tengu':'风葬 · 鸦天狗','Raijin':'万钧 · 雷公','Sakuya':'月影 · 朔夜'}[role]
stamp=time.monotonic()
def phase(*s):print(role,round(time.monotonic()-stamp,2),'|',*s,flush=True)
sc.name=title
studio= 'studio' in args
hero=not studio
relics='relics' in args
fast='draft' in args
heavy='fine' in args
I=Matrix.Identity(3)
front=rx(pi/2)
def feature(s):
    return not ('only' in args and s not in param('only').split(',')) and s not in param('skip','').split(',')
both=(-1,1)
C0='00  •  Controls   |   总控'
C1='01  •  Face   |   容貌'
C2='02  •  Crown   |   冠饰'
C3='03  •  Tresses   |   发束'
C4='04  •  Torso   |   上身'
C5='05  •  Arms   |   双臂'
C6='06  •  Obi   |   腰身'
C7='07  •  Legs   |   下装'
C8='08  •  Mantle   |   背饰'
C9='09  •  Arms of war   |   兵装'
c10='10  •  Accents   |   附饰'
CONTROL=empty('OBORO   /   '+title,C0,size=312)
def joint(name,g,pos=O,M=None,par=None,size=28):
    return parent(empty(name,g,pos,M,size),par or CONTROL)

def arch(t):return max(.0,sin(pi*t))
def sigmoid(x):return 1/(1+exp(-clamp(x,-64,64)))
def sgn(x):return copysign(1.,x)
def pwr(x,q):return copysign(abs(x)**q,x)
def sca(x=1.,y=1.,z=1.):return Matrix.Diagonal((x,y,z))
def radial(a):return X*sin(a)-Y*cos(a)
def polar(a):return X*cos(a)+Z*sin(a)
def pair(v):return (v,v) if isinstance(v,(float,int)) else v
def ev(x,t):return x(t) if callable(x) else x
def samples(fn,n,loop=False):return [fn(i/n) for i in range(n+int(not loop))]
def sbez(pts):
    a=[V(p) for p in pts]
    return lambda t:spline(a,t)
def outline(pts,n=8):return smooth(pts,(len(pts)-1)*n)
def fit(keys):return lambda t:hermite(t,keys)
def align(z,forward=-Y):
    z=unit(z)
    y=unit(-forward+z*z.dot(forward),X)
    x=unit(y.cross(z))
    return basis(x,z.cross(x),z)
def towards(axis,xhint=X):
    z=unit(axis)
    x=unit(xhint-z*z.dot(xhint),Y)
    return basis(x,z.cross(x),z)
def mxaxis(x,z=Z):
    x=unit(x);y=unit(z.cross(x),Y)
    return basis(x,y,x.cross(y))
def axial(d):return Z.rotation_difference(unit(d)).to_matrix()
def atpoint(p,m=None,extend=None):
    p=V(p)
    if m is None:m=I
    return lambda *a: p+m@(V(a) if len(a)>1 else V(a[0]))
def arc(pts,count,loop=False):
    vals=smooth(pts,max(6*(len(pts)-1),count*2),loop)
    if loop: vals.append(vals[0])
    lengths=[0]
    for a,b in zip(vals,vals[1:]):lengths.append(lengths[-1]+(b-a).length)
    out=[];j=1
    for i in range(count+int(not loop)):
        t=i/count*lengths[-1]
        while j+1<len(vals) and t>lengths[j]:j+=1
        out.append(vals[j-1].lerp(vals[j],clamp((t-lengths[j-1])/max(.0001,lengths[j]-lengths[j-1]))))
    return out
def transport(pts,normal=Y,loop=False):
    f=[]
    for i,p in enumerate(pts):
        t=unit(pts[(i+1)%len(pts) if loop else min(i+1,len(pts)-1)]-pts[i-1 if loop else max(i-1,0)])
        b=unit(t.cross(normal),X)
        normal=unit(b.cross(t),Y)
        f.append((normal,b,t))
    return f
def shell(name,g,fn,nu,nv,mt,par=None,**kw):
    return grid(name,g,lambda u,v:fn(u*tau,v),nu,nv,mt,wrap=True,par=par,**kw)
def barrel(name,g,c,keys,mt,par=None,M=I,seg=40,**kw):
    return prof(name,g,c,keys,mt,seg,M=M,par=par,**kw)
def dowel(name,g,a,b,r,mt,par=None,seg=28,**kw):
    a,b=V(a),V(b);r1,r2=pair(r)
    return prof(name,g,a,[(0,r1),((b-a).length,r2)],mt,seg,M=axial(b-a),par=par,**kw)
def box(name,g,c,r,mt,par=None,M=I,bev=0):
    p=[V((i*r[0],j*r[1],k*r[2])) for k in both for j in both for i in both]
    f=[(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)]
    return setx(mesh(name,g,p,f,mt,shade=False,bev=bev,par=par),c,M)
def pipe(name,g,pts,r,mt,par=None,n=None,loop=False,res=1):
    return stroke(name,g,pts,r,mt,n,loop,res,par)
def sweep(name,g,curve,r,mt,par=None,*,n=28,k=16,normal=Y,shift=0,rel=None,cap=True,paint=None,sub=0,**kw):
    """Tapered, optionally fluted sweep along a transported frame."""
    pts=samples(curve,n) if callable(curve) else smooth(curve,n)
    fs=transport(pts,normal)
    ps=[];colors=[]
    for i,(p,(x,y,z)) in enumerate(zip(pts,fs)):
        v=i/n
        rx,ry=pair(ev(r,v))
        for j in range(k):
            t=j/k*tau+ev(shift,v)
            s=rel(t,v) if rel else 1
            pos=p+(x*(cos(t)*rx)+y*(sin(t)*ry))*s
            ps.append(pos)
            if paint:colors.append(paint(t,v,pos))
    ff=rectfaces(k,n,True)
    if cap:ff.extend((tuple(reversed(range(k))),tuple(range(k*n,k*(n+1)))))
    return mesh(name,g,ps,ff,mt,par=par,colors=colors or None,n=sub,**kw)
def ringlines(lines,fn,rad,idx=0,steps=56):return lines.add(samples(fn,steps,True),rad,idx,True)

class Batch:
    """Small repeated forms, kept as disconnected islands in one editable mesh."""
    def __init__(self,name,g,mt,par=None):
        self.name=name;self.g=g;self.mt=mt;self.par=par
        self.ps=[];self.fs=[];self.idx=[]
    def add(self,verts,faces,idx=0,flip=False):
        n=len(self.ps)
        self.ps.extend(verts)
        self.fs.extend(tuple(i+n for i in (f[::-1] if flip else f)) for f in faces)
        if isinstance(idx,int):self.idx.extend([idx]*len(faces))
        else:self.idx.extend(idx)
    def grid(self,fn,nu,nv,idx=0,*,wrap=False,close=False,flip=False):
        self.add([fn(i/nu,j/nv) for j in range(nv+int(not close)) for i in range(nu+int(not wrap))],rectfaces(nu,nv,wrap,close),idx,flip)
    def bead(self,c,r,idx=0,M=None,k=9,h=5):
        if M is None:M=I
        if isinstance(r,(int,float,np.floating)):r=(r,r,r)
        verts=[c-(M@Z)*r[2]]
        for j in range(1,h):
            a=(j/h-.5)*pi
            for i in range(k):
                b=i*tau/k
                verts.append(c+M@V((r[0]*sin(b)*cos(a),-r[1]*cos(b)*cos(a),r[2]*sin(a))))
        verts.append(c+(M@Z)*r[2])
        f=[(0,1+(i+1)%k,1+i) for i in range(k)]
        f.extend(tuple(v+1 for v in face) for face in rectfaces(k,h-2,True))
        f.extend((1+(h-2)*k+i,1+(h-2)*k+(i+1)%k,len(verts)-1) for i in range(k))
        self.add(verts,f,idx)
    def finish(self,**kw):
        if self.ps:return mesh(self.name,self.g,self.ps,self.fs,self.mt,idx=self.idx,par=self.par,**kw)
def animate(ctl=CONTROL):
    sc.frame_start=1;sc.frame_end=216
    ctl.rotation_mode='XYZ'
    for f in [1,217]:
        ctl.rotation_euler.z=-(f-1)*tau/216
        ctl.keyframe_insert(data_path='rotation_euler',index=2,frame=f)
    action=ctl.animation_data.action
    for layer in action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for fc in bag.fcurves:
                    for kp in fc.keyframe_points:kp.interpolation='LINEAR'
    sc.frame_set(1)
def inspect_scene():
    hist={}
    for ob in sc.objects:
        hist[ob.type]=hist.get(ob.type,0)+1
    geos=[d for d in bpy.data.meshes if d.users>0]
    phase('objects',hist,'mesh cage',sum(len(d.vertices) for d in geos),'vertices',sum(len(d.polygons) for d in geos),'faces',sum(len(d.splines) for d in bpy.data.curves),'strands')
