"""Crossed kosode, obi and the overlapping layers of the wedding robe."""
from studio import *
from surfaces import *
from brocade import *
from cord import *
G=S+'/01   |   Crossing'
B=S+'/02   |   Obi'
def waves(x):
    return .72*sin(x)+.31*sin(x*2.31+.8)+.18*sin(x*4.6+.45)
def fold(x,s):
    u=x/s
    return (gauss(u-.67)-.76*gauss(u+1.02))
# x radius, y radius, y offset. The first rows also support the lower panels.
cuts=[(1080,183,123,8),(1130,168,119,7),(1185,145,102,5),(1230,134,94,3),
      (1294,134,99,1),(1325,141,108,-1),(1359,154,118,-5),(1396,162,132,-9),
      (1412,164,132,-8),(1435,173,116,-4),(1463,186,92,7),(1489,182,75,8),
      (1504,160,64,10),(1517,109,53,9),(1535,63,48,10),(1551,50,44,10)]
def outline(phi,z,add=0):
    a,b,c=(hermite(z,cuts,i) for i in (1,2,3))
    h=cos(phi);w=sin(phi)
    return V(((a+add)*w,c-(b+add)*h,z))
def jacket(phi,z,offset=0,raw=False):
    a=abs(phi);q=sin(phi)
    b=ramp(1.48,.55,a)*ramp(1334,1400,z)*ramp(1478,1420,z)
    d=b*(-5*gauss(q/.24)+3.4*gauss((abs(q)-.48)/.29))
    f=ramp(1308,1373,z)*ramp(1533,1458,z)
    r=(4.46*waves(q*16-.017*z+1.34)+3.23*waves(phi*9+.033*z))*f
    r+=4.74*fold(a-.86-.0028*(z-1406),.091)*f
    r+=4.32*fold(a-1.16+.0031*(z-1406),.059)*f
    r+=6.4*fold(a-1.57-.0097*(z-1400),.11)*f
    r*=.29+.71*ramp(.2,1.32,a)
    r+=4.45*fold(a-.64-.0045*(z-1356),.097)*ramp(1306,1340,z)*ramp(1450,1399,z)
    r+=4.1*fold(a-.37-.0076*(z-1356),.094)*ramp(1313,1343,z)*ramp(1430,1394,z)
    r+=4.25*fold(a-.721+.006*(z-1430),.038)*f
    r+=3.22*fold(a-.872-.0036*(z-1421),.054)*f
    r+=2.83*waves(q*21.4-z*.068)*ramp(1331,1368,z)*ramp(1496,1392,z)
    return outline(phi,z,d+r+offset+1.53*waves(z*.046+q*9))
def Vtop(phi):
    a=abs(phi)
    return 1443+92.7*sin(min(a*1.58,pi/2))**.961+9*ramp(1.63,2.61,a)
def body(q):
    par=q.body
    silk=textile()
    def wrap(u,v):
        phi=(u-.5)*tau
        return jacket(phi,mix(1309,Vtop(phi),v))
    grid('Kosode   |   gathered torso',G,wrap,168,43,silk,n=1,thick=2.4,par=par,
         paint=lambda u,v,p:fade(0xc8bfb9,IVORY,ramp(.04,.39,v)),uvf=lambda u,v:((u-.5)*9,pow(v,.97)*2.12))
    # rolled-over top edge connects the fabric to the nape and front neckline
    def inner(u,v):
        angle=(u-.5)*tau
        start=wrap(u,1)
        h=1478+54*ramp(0,1.4,abs(angle))
        target=V((35*sin(angle),7-35*cos(angle),h))
        return start.lerp(target,v)+Z*(5.9*sin(v*pi))
    grid('Facing   |   reverse',G,inner,128,14,textile('night'),thick=1,par=par,n=1,
         paint=lambda u,v,p:fade(MIDNIGHT,UNDERSIDE,ramp(.36,.46,v)),uvf=lambda u,v:(u*5,v*.38))
    def wrapband(s,z,a,u):
        # Each lapel turns without a hard angle between nape and waist.
        norm=unit(V((sin(a),-cos(a),0)))
        return jacket(a,z,0)+norm*u
    def neckline(t,s,w=0.):
        # t across cloth width. Positive w runs up and out around the shoulder.
        z0=Vtop(w)
        p=jacket(w*s,z0,1.45)
        base=V((36*sin(w*s),7-36*cos(w*s),1479+52*ramp(0,1.4,w)))
        return p.lerp(base,t)+Z*(sin(t*pi)*6.9)
    for s in (-1,1):
        # Two staggered diagonal under-collars with a pearl cord welt
        def vline(u,v):
            theta=v**1.44*pi
            p=neckline(u*.425+.025,s,theta)
            p.x-=s*(1-v)**10*1.05
            if s==1:p.z+=1.1
            return p+Z*(2.24+1.63*sin(pi*u))+Y*(-1.92*(1-u)*cos(theta))
        grid('Narrow collar'+side(s),G,vline,12,74,textile('night'),paint=lambda u,v,p:fade(MIDNIGHT,0x2a3046,u),uvf=lambda u,v:(u*.154,v*3),par=par,n=1,thick=1.94,flip=s>0)
        for u in [.06,.91]:
            seam('Collar   |   white piping'+side(s),G,lambda t:vline(u,t)+Z*.66,.92,stitchmat,77,par)
        def lapel(u,v):
            theta=hermite(v,[(0,-.464),(.24,-.262),(.49,-.056),(.69,.109),(.86,.307),(1,.901)])
            z=hermite(v,[(0,1312),(.24,1362),(.49,1416),(.69,1460),(.86,1489),(1,1531)])
            if s<0:
                theta+=.008
                z-=.7
            w=(.34-.054*v)*u
            a=s*(theta+w)
            z-=39*u*(1-.62*v)
            z-=ramp(.76,1,v)*(5*u+4)
            b=11.6 if s>0 else 4.6
            r=b+4.42*sin(u*pi)+2.43*sin(3*pi*u+v*4.2)+2.38*fold(u-.65-v*.51,.169)+2.12*fold(u+.31-v,.148)
            r-=24*ramp(1368,1328,z)
            r-=8.5*ramp(.8,1,v)
            p=wrapband(s,z,a,r)
            return p
        grid('Lapel   |   '+('over' if s>0 else 'under'),G,lapel,22,66,silk,n=1,thick=3.34,par=par,flip=s<0,paint=lambda u,v,p:fade(0xd5cfce,SNOW,.43+.31*u),uvf=lambda u,v:(u*.65,v*2.74))
        seam('Felled seam'+side(s),G,lambda t:lapel(.996,t),1.05,stitchmat,88,par)
        seam('Crossed cord'+side(s),G,lambda t:lapel(.014,t),1.21,stitchmat,74,par)
        if s>0:
            def welt(u,v):
                return lapel(.001,v)+V((-.83,.61,.46))*(u*8.2)
            grid('Blue return',G,welt,7,69,textile('night'),n=1,thick=1.06,flip=True,par=par,
                 paint=lambda u,v,p:rgb(MIDNIGHT),uvf=lambda u,v:(u*.085,v*2.74))
            seam('Blue piping',G,lambda t:welt(.47,t)-Y*.78,1.62,darktrim,91,par)
    phase('Lapped torso')
def belt(phi,t,add=0):
    h=1173+164*t+5*sin(phi*2+.6)+3*sin(phi*3+1.7*t)+8.2*sin(t*pi*.89)
    z=h+3.3*ramp(.66,1,t)*cos(phi*5-.4)
    sx=156-8.4*sin(pi*t)+6*t
    sy=114-4.8*sin(pi*t)+22.1*t
    wr=1.6*waves(phi*6.5+.9*t)+1.3*sin(t*pi*3+sin(phi*4+t)*.73)+3.2*fold(t-.83+.12*sin(phi*6),.051)
    wr+=2*fold(t-.12-.09*sin(phi*7+.5),.056)
    wr+=1.76*fold(t-.59-.25*sin(phi*3.4+.5),.053)
    return V(((sx+wr+add)*sin(phi),2.4-(sy+wr+add)*cos(phi),z))
def obi(q):
    par=q.body
    def sash(u,t):
        return belt((u-.5)*tau,t)
    def blue(u,v,p):return fade(0x151c34,0x303655,.45+.16*sin(u*28)+.22*sin(5*v-2.5))
    grid('Obi   |   midnight brocade',B,sash,141,40,textile('obi'),n=1,thick=4,par=par,paint=blue,uvf=lambda u,v:((u-.5)*8.6,v*1.69))
    for j in range(2):
        def trim(u,t):
            a=(u-.5)*tau
            k=t*.084 if j==0 else 1-t*.099
            return belt(a,k,2.1+.91*sin(t*pi))
        grid('Obi   |   facing '+str(j),B,trim,136,6,textile('night'),thick=1.21,n=1,par=par,flip=j>0,paint=lambda u,v,p:rgb(0x14162c),uvf=lambda u,v:(u*7.48,v*.13))
        seam('Obi   |   rolled edge',B,lambda t:trim(t,0),1.74,darktrim,172,par,True)
        seam('Obi   |   self piping',B,lambda t:trim(t,1),.79,darktrim,172,par,True)
    # two uneven folds emerge above the obi and tuck underneath at the hips
    for j in (0,1):
        def foldover(u,v):
            a=(u-.5)*tau
            h=1.024+.029*sin(a*3.1+j*1.6)+.037*abs(sin(a*3.28+j*1.85))
            k=mix(.924,h,v)
            p=belt(a,k,-5.9*j+1.8*sin(v*pi)-2.05*v)
            p.z+=2.9*j-5*sin(2*a+.76*j)
            return p
        grid('Tucked silk  '+str(j),B,foldover,125,9,textile('night'),n=1,thick=2.31,par=par,paint=blue,uvf=lambda u,v:(u*8.69,v*.16))
        seam('Tucked cord',B,lambda t:foldover(t,1),1.67,darktrim,156,par,True)
    phase('Obi')
