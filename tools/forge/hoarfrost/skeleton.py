"""Rest landmarks of 霜华. In millimetres, anatomical right is Blender -X.
The names index both UE's reference skeleton and the editable Blender armature.
"""
import math, os
from math import sin,cos,atan2,pi,tau,radians as deg
from mathutils import Vector as V, Quaternion as Q, Matrix
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
WORK=ROOT/'Intermediate/Frost'
OUT=ROOT/'Art/Studies/Yuki-Combat'
WORK.mkdir(exist_ok=True,parents=True)
OUT.mkdir(exist_ok=True,parents=True)
X=V((1,0,0));Y=V((0,1,0));Z=V((0,0,1));O=V((0,0,0))
def rx(x):return Q(X,deg(x))
def ry(y):return Q(Y,deg(y))
def rz(z):return Q(Z,deg(z))
def angles(x=0,y=0,z=0):return rz(z)@ry(y)@rx(x)
def clamp(x,l=0,h=1):return min(h,max(l,x))
def ease(x):
    t=clamp(x)
    return t*t*(3-2*t)
def vec(p):return V(p)
def body(x,y,z):return V((58,-2,0))+rz(19.16)@Q(Y,-.037)@V((x,y,z))
def head(x,y,z):return body(0,8,1517)+angles(6.68,.25,-4)@V((x,y-8,z-1517))
def ue(p):return (-.1*p[1],-.1*p[0],.1*p[2])
def ueq(q):return (q.y,q.x,-q.z,q.w)
def who(s):return '_R' if s<0 else '_L'
def rib(s,j):return 'ray%02d'%j+who(s)
R,L=-1,1
sides=(R,L)
N={R:14,L:7}
arc={R:165.2,L:90.6}
plane={R:ry(10.3)@Q(X,-.194)@Q(Z,.102), L:ry(161.2)@Q(X,.27)@Q(Z,-.11)}
def spoke(s,j):return arc[s]*(j/(N[s]-1)-.5)
def axis(s,j):
    a=deg(spoke(s,j))
    return plane[s]@V((sin(a),0,cos(a)))
coords={};targets={};parent={};order=[];group={};index={}
def bone(name,base,p,t,g='01 • Body'):
    assert name not in parent and (base is None or base in coords)
    parent[name]=base;coords[name]=V(p);targets[name]=V(t);group[name]=g
    index[name]=len(order);order.append(name)
    assert (coords[name]-targets[name]).length>1e-4
def chain(name,base,points,g):
    for j,(a,b) in enumerate(zip(points,points[1:])):
        node=name+str(j)
        bone(node,base,a,b,g);base=node
bone('root',None,O,-Y*194)
bone('pelvis','root',body(0,0,1007),body(0,0,1104))
bone('spine','pelvis',body(0,0,1104),body(0,2,1271))
bone('chest','spine',body(0,2,1271),body(0,7,1458))
bone('neck','chest',body(0,7,1458),body(0,8,1517))
bone('head','neck',body(0,8,1517),head(0,8,1730))
bone('moon','chest',(17,302,1662),(17,263,1884),'07 • Moon and jewellery')
bone('pauldron_L','chest',body(118,11,1442),body(238,8,1431),'07 • Moon and jewellery')
for s in sides:
    h=who(s)
    a=body(s*153,8,1433)
    b=V((-277,-148,1283) if s<0 else (270,54,1196))
    c=V((-550,-252,1423) if s<0 else (391,-53,971))
    d=V((-605.70,-306.51,1492.91) if s<0 else (427.92,-66.48,875.04))
    bone('clavicle'+h,'chest',body(s*33,7,1445),a)
    bone('upperarm'+h,'clavicle'+h,a,b)
    bone('lowerarm'+h,'upperarm'+h,b,c)
    bone('hand'+h,'lowerarm'+h,c,d)
    bone('fan'+h,'hand'+h,d,d+plane[s]@Z*95,'02 • War fans')
    for j in range(N[s]):
        bone(rib(s,j),'fan'+h,d,d+axis(s,j)*(305 if s<0 else 207),'02 • War fans')
    f=V((-79,-200,0) if s<0 else (89,170,0))
    yaw=Q(Z,.057 if s<0 else .768)
    k=f+yaw@V((13,100 if s<0 else -122,521))
    ankle=f+yaw@V((0,11,110))
    bone('thigh'+h,'pelvis',body(s*83,0,1007),k)
    bone('calf'+h,'thigh'+h,k,ankle)
    bone('foot'+h,'calf'+h,ankle,f+yaw@V((0,-153,41)))
    bone('gaze'+h,'head',head(s*31.7,-58.3,1649),head(s*31.7,-79,1649),'06 • Expression')
    bone('lid'+h,'head',head(s*31.7,-56.7,1649.7),head(s*31.7,-71,1654.5),'06 • Expression')
    cuff=b.lerp(c,.301 if s<0 else .372)
    # First joint sits just inside the gathered collar of the sleeve.
    centers=[cuff,cuff+V((-43,16,-170)),(-448,-110,939),(-510,-108,755),(-551,-94,558),(-611,-81,357)] if s<0 else [
        cuff,cuff+V((-4,14,-168)),(303,58,776),(292,99,586),(284,130,406),(279,170,217)]
    chain('sleeve'+h+'_','lowerarm'+h,centers,'03 • Furisode')
    chain('temple'+h+'_','head',[(s*69,-92,1570),(s*79,-125,1440),(s*94,-166,1320),(s*112,-183,1210),(s*136,-180,1100)],'04 • Hair')
    end=V((187,-127,850) if s<0 else (220,-117,729))
    p=V((155,-103,1134) if s<0 else (175,-100,1134))
    chain('tie'+h+'_','spine',[p,p.lerp(end,.32),p.lerp(end,.69),end],'07 • Moon and jewellery')
    bone('bell'+h,'tie'+h+'_2',end+Z*21,end-Z*15,'07 • Moon and jewellery')
# Independent back layers, ponytail and wisps. Keep a common root at the pin.
for j,factor in enumerate((-1,0,1)):
    path=[(-7+factor*66,89,1560),(-28+factor*105,142,1418),(-63+factor*131,178,1282),(-95+factor*139,213,1143),(-141+factor*141,259,985),(-187+factor*156,310,812)]
    chain('locks%d_'%j,'head',path,'04 • Hair')
chain('ponytail_','head',[(1,104,1645),(-27,152,1519),(-82,199,1372),(-168,245,1225),(-239,282,1087),(-306,291,919)],'04 • Hair')
chain('wisps_','head',[(-46,46,1550),(-95,80,1415),(-243,138,1270),(-490,181,1140),(-695,222,987),(-870,276,872)],'04 • Hair')
chain('tassel_','head',[(-118,-79,1723),(-123,-82,1675),(-127,-84,1621)],'07 • Moon and jewellery')
# Circular blend between sectors, no slit at the polar seam.
SECTORS=8
for j in range(SECTORS):
    a=j*tau/SECTORS
    path=[(x+w*sin(a),y-r*cos(a),z) for z,x,y,w,r in [(1030,21,-12,153,106),(777,25,-16,208,167),(518,25,-20,271,225),(272,19,-12,353,282),(26,12,7,424,341)]]
    chain('hem%d_'%j,'pelvis',path,'05 • Train')
assert len(order)<160
def localpos(name):
    return coords[name]-coords.get(parent[name],O)
def label(f,name):
    b=name.encode('ascii');assert 1<=len(b)<=64
    f.write(bytes([len(b)])+b)
