"""Braided silk, bindings and the hammered silver fittings shared by the outfit."""
from studio import *
from surfaces import *
def alloy(name,col,rough=.31,metal=.9,coat=.17,scale=315):
    if name in materials:return materials[name]
    m=mat(name,col,rough,metal,coating=coat)
    w=noise(m,scale,4,distort=.17)
    tone=remap(m,w,[(.16,bright(col,.4)),(.78,bright(col,1.3))],-607,420)
    put(m,'Base Color',tone)
    put(m,'Roughness',remap(m,w,[(.17,rough+.13),(.8,rough-.095)],-620,16,False))
    relief(m,w,.26,.078)
    return m
pewter=alloy('Weathered pewter',0x958b8a,.34)
silver=alloy('Fine silver',0xc9bfaf,.268)
white=alloy('Burnished edge',0xefe4da,.243)
gold=alloy('Kin   |   beaten gold leaf',0xe6b572,.26)
iron=alloy('Cold iron',0x39333a,.36,.807)
blued=alloy('Blued steel',0x343444,.324,.76)
silks=[mat('Kumihimo   |   '+str(i),h,.46,sheen=.17,bump=.24,spec=.32) for i,h in enumerate((0x721019,0x900714,0xae1121,0xc11c20,0x96191c,0x380810))]
def frames(pts,cyc=False):
    # Parallel transport keeps the section stable on knots and loops.
    e=pts[1:]+[pts[0] if cyc else pts[-1]]
    d=[pts[-1] if cyc else pts[0]]+pts[:-1]
    t=[unit(x-y) for x,y in zip(e,d)]
    u=unit(t[0].cross(Y if abs(t[0].y)<.84 else Z))
    uv=[]
    for b in t:
        u=unit(u-b*b.dot(u))
        uv.append((u,b.cross(u)))
    return uv
def lace(name,g,ctrl,radius=5,par=None,loop=False,pitch=2.85,thread=True,texture=1,shade=silks):
    ctrl=[V(p) for p in ctrl]
    length=sum((a-b).length for a,b in zip(ctrl,ctrl[1:]+([ctrl[0]] if loop else [])))
    steps=max(int(length/(radius*pitch)*15*texture),len(ctrl)*4,15)
    pts=smooth(ctrl,steps,loop)
    uv=frames(pts,loop)
    lengths=np.r_[0,np.cumsum([(x-y).length for x,y in zip(pts,pts[1:])])]
    period=radius*pitch
    if loop:period=lengths[-1]/max(1,round(lengths[-1]/period))
    p=tau*lengths/period
    coil=LineSet(name,g,shade,res=1,par=par)
    coil.add(pts,radius*.76,0,loop)
    # Alternating over-and-under braid with a second, finer tracing yarn.
    for j in range(2):
        for k in range(5):
            def ply(d,offset):
                t=p*(1 if j else -1)*.67+tau*k/5+offset
                r=radius*(d+.079*np.cos(5*p*.67+j*pi))
                return [v+(x*cos(a)+y*sin(a))*h for v,(x,y),a,h in zip(pts,uv,t,r)]
            coil.add(ply(.755,0),radius*.281,(1,2,3,1,4,2,1,4,2,3)[j*5+k],loop)
            if thread:coil.add(ply(.976,.096),radius*.043,3 if k%2 else 4,loop)
    return coil.o
def ferrule(name,g,base,r,par=None,M=None):
    c=vec(base)
    if M is None:M=Matrix.Identity(3)
    rings=[(-1.05,1.06),(-.92,1.16),(-.71,1.14),(-.66,.98),(-.58,1.04),(-.3,1),(.3,1),(.58,1.04),(.66,.98),(.71,1.14),(.92,1.16),(1.05,1.06)]
    prof(name,g,c,[(h*r,t*r) for h,t in rings],silver,24,M=M,par=par,bev=.042*r)
    for s in [-1,1]:
        hoop(name+'   |   annulet',g,c+M@Z*(s*.45*r),r*1.02,.053*r,iron,M,nu=24,nv=7,par=par)
