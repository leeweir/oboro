"""Lacquer, tabi, zori and forged guards. All parts live in limb-local space."""
from studio import *
from surfaces import *
from cord import *
from brocade import *
from florals import Sprig
from dress import waves
A='07  |  Lacquer • 脚絆'
def varnish():
    if 'Sabi   |   lacquer' in materials:return materials['Sabi   |   lacquer']
    m=mat('Sabi   |   lacquer',0x161826,.252,.36,coating=.41)
    n=noise(m,169,3)
    put(m,'Roughness',remap(m,n,[(.2,.224),(.8,.368)],-664,97,False))
    put(m,'Base Color',remap(m,n,[(.2,0x0a0c15),(.57,0x1b1e2a),(.83,0x2c303d)],-644,356))
    relief(m,n,.28,.088)
    return m
black=varnish()
leather=mat('Kuro   |   leather',0x19171f,.41,.15,coating=.17,bump=.32)
rubber=mat('Sole   |   edge',0x15131a,.54,bump=.21)
strap=mat('Hanao   |   lining',0x171a30,.43,sheen=.12,bump=.22)
def root(x,p):return copysign(abs(x)**p,x)
def sandal(s,par,g):
    def sole(u,scale):
        a=tau*u
        t=root(cos(a),.682)
        w=45.4+5.9*t+2.35*cos(6*t-.34)
        return V((root(sin(a),.716)*w*scale+s*(2.1*t+3.1*t*t),-62-131*t*scale,0))
    def base(p):
        return max(0,6.76*gauss((p.y+64)/47)-.78)+ramp(-141,-193,p.y)*3.2
    def solecut(name,steps,m):
        def ring(u,v):
            size,z=spline([V(p) for p in steps],v)
            p=sole(u,size)
            p.z=base(p)+z
            return p
        n=78
        count=(len(steps)-1)*2
        pts=[ring(i/n,j/count) for j in range(count+1) for i in range(n)]
        faces=rectfaces(n,count,True)+[tuple(reversed(range(n))),tuple(range(n*count,len(pts)))]
        mesh(name,g,pts,faces,m,n=1,par=par)
    solecut('Zori   |   lower',[(.87,1.2),(.971,.5),(.996,1.8),(1,5.42),(.988,6.3),(.91,6.3)],rubber)
    solecut('Zori   |   base',[(.92,5.7),(.985,5.7),(1.005,7.1),(1,19.91),(.99,21.4),(.88,21.7)],leather)
    solecut('Zori   |   top',[(.9,21),(.994,21),(1.006,22.1),(1.01,25.9),(.976,27.2),(.87,27.1)],black)
    for scale,z,mt in [(1.008,22.84,pewter),(.995,6.9,iron)]:
        def welt(t):
            p=sole(t,scale)
            p.z=z+base(p)
            return p
        seam('Zori   |   rim',g,welt,.73,mt,103,par,True)
    cloth=textile('tabi')
    def white(u,v,p):
        return fade(0xd9cfcb,0xf0e6df,.31+.25*sin(5*u+v))
    # Continuous instep and a cloth-covered ankle with inset creases.
    lasts=[(-153,37,25,57),(-143,46,25,63),(-111,45,25,69),(-88,42,29,79),(-52,37,32,108),(-31,37,31,133),(-11,37,28,144),(14,35,26,140),(32,32,26,129),(51,26,26,106),(58,16,29,71),(61,9,34,64),(64,.02,47.83,47.84)]
    def foot(u,v):
        y=-153+217*v
        w,l,h=(hermite(y,lasts,i) for i in (1,2,3))
        a=u*tau
        z=mix(l,h,.5+.5*root(cos(a),.791))
        x=root(sin(a),.797)*max(w,.005)*(1-.05*cos(a))
        z+=.8*waves(3*a-.091*y)*ramp(-126,-37,y)
        return V((x+s*2.44*ramp(-24,-143,y),y,z))
    grid('Instep   |   silk',g,foot,64,55,cloth,wrap=True,paint=white,uvf=lambda u,v:(u*2.44,v*2.01),n=1,par=par)
    # Two sewn toe boxes leave a genuine channel between them.
    for l in [0,1]:
        def toe(u,v):
            a=tau*u
            y=mix(-185.2 if l else -179,-104,v)
            q=sqrt(max(1.e-7,1-min(0,v/.274-1)**2))*(1-.19*ramp(.78,1,v))
            w=q*(15.8 if l else 30.9)
            if not l:y+=q*(3.8*(sin(a)*s)+.64*cos(sin(a)*11))*ramp(.42,0,v)
            x=(root(sin(a),.85)*w+(-s*29.51 if l else s*17.1))
            z=42.4+q*root(cos(a),.82)*(15.6 if l else 14.7)+5.24*v
            z+=6.6*ramp(.27,.67,v)*ramp(1,.68,v)
            if not l:z-=q*1.2*(max(0,cos((x-4*s)*.435)))**11*ramp(.77,.11,v)*ramp(.1,.64,cos(a))
            return V((x,y,z))
        grid('Tabi   |   '+('hallux' if l else 'outer toes'),g,toe,52,34,cloth,wrap=True,paint=white,uvf=lambda u,v:(u*1.2,v*.73),par=par,n=1)
        for j in (-1,1):seam('Tabi   |   side welt',g,lambda t:toe(.25*j,t),.43,stitchmat,38,par)
    def ank(u,v):
        t=u*tau
        z=67+v*113
        w=hermite(v,[(0,37),(.23,37.8),(.47,32.6),(.77,32.9),(1,31.6)])
        knot=1.52*waves(20*v+sin(t*2))+1.18*waves(8*v+cos(t*4-.41))+.57*waves(t*7+sin(9*v))
        return V(((w+knot)*sin(t),6.4-(w+6.1+knot+18*ramp(.56,0,v))*cos(t),z+3.25*sin(t+v)))
    grid('Tabi   |   ankle',g,ank,60,44,cloth,n=1,wrap=True,paint=white,uvf=lambda u,v:(u*2.1,v*1.15),par=par,thick=1.2)
    seam('Tabi   |   ankle seam',g,lambda t:ank(0,.23+.77*t)-Y*.38,.49,stitchmat,49,par)
    seam('Tabi   |   instep seam',g,lambda t:foot(0,.672*t)-Y*.12+Z*.22,.42,stitchmat,44,par)
    for j in (0,1):
        def puttee(u,v):
            t=.26+.19*j+.186*v+.049*sin(tau*u-.83+j*pi)
            d=V((sin(tau*u),-cos(tau*u),0))*(2.53+sin(v*pi)*1.4)
            return ank(u,t)+d
        grid('Tabi   |   binding',g,puttee,61,9,cloth,wrap=True,paint=white,n=1,thick=1.31,par=par,uvf=lambda u,v:(u*2.11,v*.21))
        seam('Tabi   |   folded edge',g,lambda t:puttee(t,.015),.7,stitchmat,76,par,True)
    # Padded black hanao with a lacquered thong separating the toes
    anchor=V((-s*13.3,-173.3,30))
    stroke('Toe post',g,[anchor,anchor+Z*15,anchor+Z*24+Y*3,anchor+Z*30+Y*7],4.08,leather,18,par=par)
    for j in (-1,1):
        ctrl=[anchor+Z*28+Y*4,(-s*9+j*11,-153,63.5),(j*35,-134,63.8),(j*45.8,-115,54),(j*46.8,-94,40),(j*41.8,-68,26)]
        pts=smooth(ctrl,42)
        sections=[]
        for i,p in enumerate(pts):
            t=i/42
            d=unit(pts[min(42,i+1)]-pts[max(0,i-1)])
            n=unit(V((j*ramp(.18,.73,t),-.22,1-ramp(.22,.84,t))))
            ax=unit(n.cross(d))
            sections.append((p,ax,d.cross(ax)))
        def wrap(u,v):
            p,x,y=sections[min(42,round(v*42))]
            k=tau*u
            return p+x*(8.41*sin(k))+y*(4.68*cos(k))
        grid('Hanao'+side(j),g,wrap,16,42,strap,wrap=True,par=par,n=1,flip=True)
        for t in [-.15,.15]:seam('Hanao piping',g,lambda v:wrap(t,v),.62,leather,42,par)
def ringpad(g,name,fn,v0,width,rise,mat,par):
    def shape(u,v):
        h=v0+width*(v-.5)
        return fn(u,h,rise+.8*sin(pi*v))
    grid(name,g,shape,69,6,mat,wrap=True,n=1,thick=1.54,par=par)
    for t in (0,1):
        seam('Forged lip',g,lambda u:shape(u,t),.82,pewter,89,par,True)
def greave(s,par,q,g):
    def shell(u,t,extra=0):
        a=tau*u
        z=139+423*t
        r=hermite(z,[(127,34),(166,36),(217,34),(325,47),(373,53),(432,53),(502,47),(583,52)])
        y=(.31*sin(t*4.8)+.4)*12
        if q.hero:
            if s<0:y+=109*t-14*sin(pi*t)
            else:y-=137*t
        x=s*(1.31*t+3*sin(pi*t))
        if q.hero:x+=13*t
        d=extra+1.47*cos(6*a)*ramp(.0,.47,t)+1.05*gauss(sin(a)/.099)
        return V((x+(r+d)*sin(a),y-(r+6+d)*cos(a),z+7.51*(cos(a)*.5+.6)*ramp(.27,0,t)))
    grid('Suneate   |   lacquer',g,lambda u,t:shell(u,t),70,38,black,wrap=True,n=1,thick=3.22,par=par)
    for loc,w,mt in [(.021,.036,blued),(.089,.039,iron),(.159,.056,blued),(.62,.076,blued),(.751,.042,iron),(.935,.05,blued)]:
        ringpad(g,'Calf ring',shell,loc,w,2.51,mt,par)
    for j in (-1,1):
        seam('Ridgeline',g,lambda t:shell(j*.166,.08+t*.83,1),1.56,iron,49,par)
        seam('Chased edge',g,lambda t:shell(j*.158,.08+t*.83,1),.39,silver,52,par)
        for t in [.143,.62,.752]:
            orb('Rivet',g,shell(j*.126,t,3.7),2.5,silver,14,8,par=par)
    def pin(x,z):
        return shell(s*x/261,z/423,1.16)
    ivy=Sprig('Silver plum',g,pin,par,.831)
    ivy.curve([(-31,72),(-19,91),(-14,98),(-7,118),(-11,130),(-5,154),(-12,184),(-8,208),(1,223),(-2,253)],1.86,.52,1,8)
    ivy.curve([(-14,98),(10,77),(19,78),(31,61)],1.47,.31,1,3)
    ivy.curve([(-6,148),(8,177),(26,186),(33,196)],1.38,.22,1,2)
    ivy.curve([(-11,190),(-27,204),(-39,226)],1.18,.27,1,2)
    ivy.curve([(0,219),(17,235),(27,231)],1.38,.31,1,3)
    def knee(u,v):
        t=tau*u
        a=shell(u,.904,0)
        c=shell((u+.5)%1,.904,0)
        w=(a+c)*.5
        hip=rz(-q.feet[s][1])@(q.frombody((s*83,0,1007))-q.feet[s][0])
        p=w.lerp(hip,v)
        r=45.5+13.2*sin(pi*v)+12*v
        return p+V((r*sin(t),-r*cos(t),0))
    grid('Knee wrapping',g,knee,40,14,rubber,wrap=True,par=par)
def feet(q):
    for s in (-1,1):
        g=A+'/Tabi'+side(s)
        foot,yaw=q.feet[s]
        par=q.socket('Foot'+side(s),foot,rz(yaw))
        sandal(s,par,g)
        greave(s,par,q,A+'/Greaves'+side(s))
    phase('Footwear')


def forearm(q,s):
    g=A+'/Kote'+side(s)
    shoulder,elbow,wrist=q.arms[s]
    axis=unit(elbow-wrist)
    top=unit(axis.cross(-Y))
    front=top.cross(axis)
    length=(elbow-wrist).length+15
    par=q.socket('Kote'+side(s),wrist)
    def shape(u,t,d=0):
        phi=tau*u
        x=sin(phi);y=cos(phi)
        r=hermite(t,[(0,33.7),(.086,31.5),(.18,30.8),(.37,35.7),(.66,43.4),(.819,47.2),(1,44.1)])
        k=d+1.22*cos(phi*8)-1.64*cos(phi*4)
        lo=-25-13*gauss(sin(phi/2)/.32)
        return axis*mix(lo,length,t)+top*(x*(r+k))+front*(y*(r+k)*.858)
    grid('Gauntlet   |   base',g,lambda u,v:shape(u,v),66,40,black,wrap=True,n=1,par=par,thick=2.51)
    for t,w,mt in [(.038,.036,blued),(.134,.067,iron),(.287,.052,iron),(.79,.081,blued),(.912,.036,leather)]:
        ringpad(g,'Leather cuff',shape,t,w,2.16,mt,par)
    def pad(u,v):
        a=(u-.5)*.366
        h=mix(.126+.076*sin(pi*u)**1.7,.855-.072*sin(pi*u)**1.5,v)
        return shape(a,h,2.05+1.18*sin(u*pi))
    grid('Kote   |   splint',g,pad,36,43,blued,par=par,n=1,thick=2.16)
    for edge in [0,1]:
        seam('Splint   |   silver wire',g,lambda t:pad(edge,t),.79,pewter,63,par)
        seam('Splint   |   silver wire',g,lambda t:pad(t,edge),.86,silver,54,par)
        for t in [.036,.954]:
            orb('Kote   |   rivet',g,pad(.041+edge*.918,t),2.77,silver,18,11,par=par)
    def vine(x,t):
        return shape(s*x/231,.252+t/304,4.65)
    ivy=Sprig('Ume   |   forearm',g,vine,par,.824)
    ivy.curve([(-23,-26),(-16,11),(-1,23),(9,43),(3,61),(8,87),(3,112),(-6,137),(-21,156)],1.67,.52,1,6)
    ivy.curve([(5,40),(-9,49),(-25,67)],1.47,.23,1,2)
    ivy.curve([(4,120),(26,139),(30,147)],1.49,.41,1,3)
    ivy.curve([(5,66),(17,80),(23,93)],1.21,.29,1,2)
    for j in (-1,1):
        seam('Kote   |   side seam',g,lambda t:shape(j*.188,.15+.76*t,2.86),1.48,iron,55,par)
    seam('Kote   |   wrist rim',g,lambda t:shape(t,0),1.74,leather,78,par,True)
    return par
