"""Ume blossoms, couched silver branches, the obi clasp and wedding bells."""
from studio import *
from surfaces import *
from cord import *
from brocade import *
P='06  |  Winter plum • 梅'
CM=P+'/01   |   Obidome'
K=P+'/02   |   Bridal ties'
EM=P+'/03   |   Couching'
scarlet=mat('Ume   |   silk thread',0x9e1421,.376,.16,sheen=.21,vert=True,coating=.15,bump=.26)
ivory=mat('Ume   |   chased shell',0xf5ede1,.317,.344,vert=True,coating=.241,bump=.12)
leaves=mat('Bud   |   cut silver',0xc7bfb3,.34,.78,vert=True)
def blossom(g,name,center,r,theta=0,par=None,normal=-Y,cream=False):
    n=unit(normal)
    x=unit(Z.cross(n));z=unit(n.cross(x))
    def f(u):return x*cos(u)+z*sin(u)
    c=V(center)
    rim=LineSet(name+'   |   selvedge',g,[gold,white,silver,pewter,silks[1]],par=par)
    embroidery=LineSet(name+'   |   veins',g,[gold,white,silver,silks[3],silks[1]],par=par)
    rng=random.Random(int(r*72))
    for i in range(5):
        ax=theta+tau*i/5+pi/2
        d=f(ax);w=f(ax+pi/2)
        height=r*rng.uniform(.91,1.046)
        width=r*rng.uniform(.295,.362)
        def petal(u,v):
            k=2*u-1
            g=sin(v*pi)**.51*(.82+.24*v)
            q=.076+.874*v-.051*gauss(k/.21)*v**9
            t=w*(width*k*g)+d*(height*q)
            offset=.027*sin(v*pi)*cos(u*8*pi)+.064*k*k+.043*v+.097*gauss((v-.18)/.16)
            return c+t+n*r*(.063+offset)
        def tone(u,v,p):
            f=.1+.68*v+.08*cos(6*pi*u+.31)+.08*sin(10*pi*u)
            return fade(0xa29081 if cream else 0x560810,0xfff8e7 if cream else 0xce2127,f)
        grid(name+'   |   petal %d'%(i+1),g,petal,18,20,ivory if cream else scarlet,paint=tone,n=1,thick=.059*r,par=par,flip=True)
        for edge in (0,1):
            rim.add([petal(edge,k/28) for k in range(29)],r*(.018 if cream else .016),2 if cream else 4)
        for l in range(7):
            off=.117+l*.127
            pts=[petal(mix(.5,off,t**.61),.146+t*.706)+n*r*.009 for t in (k/11 for k in range(12))]
            embroidery.add(pts,lambda t:r*.01*sin(pi*t)**.59+.013,2 if cream else (3 if l%2 else 4))
    stamen=c+n*.219*r
    orb(name+'   |   heart',g,stamen,(.116*r,.074*r,.116*r),gold,24,16,par=par)
    for i in range(12 if cream else 8):
        t=tau*i/(12 if cream else 8)
        p=stamen+f(t)*r*rng.uniform(.153,.26)+n*.047*r
        embroidery.add([stamen,p],r*.013,0)
        orb(name+'   |   pollen',g,p,r*.037,white if i%3 else gold,10,6,par=par)
    return c
class Sprig:
    def __init__(self,name,g,project,par=None,scale=1,stitch=False):
        self.g=g;self.project=project;self.par=par;self.s=scale
        self.name=name;self.stitch=stitch
        self.vine=LineSet(name+'   |   stem',g,[pewter,silver,white,gold,iron],par=par,res=1)
        self.grain=LineSet(name+'   |   twists',g,[pewter,silver,white,gold,iron],par=par,res=0)
        self.rng=random.Random(237101)
    def curve(self,ctrl,r=1.8,end=.43,accent=1,buds=0):
        def to(t):
            x,z=spline(guide,t)
            return self.project(x,z)
        guide=[V(q) for q in ctrl]
        pts=[to(i/(len(ctrl)*6)) for i in range(len(ctrl)*6+1)]
        k=self.rng
        scale=self.s
        sizes=np.linspace(r*scale,end*scale,len(pts))*(1+.14*np.sin(np.arange(len(pts))*.98))
        self.vine.add(pts,sizes,accent)
        uv=frames(pts)
        for j in range(2 if r>1.3 else 1):
            line=[]
            for l,(p,(u,v),h) in enumerate(zip(pts,uv,sizes)):
                w=.51*l+pi*j
                line.append(p+(u*cos(w)+v*sin(w))*h*.875)
            self.grain.add(line,sizes*.29,2 if j==0 else 0)
        if self.stitch:
            for j in range(0,len(pts)-1,2):
                p=pts[j]
                rad=sizes[j]
                x=unit((pts[j+1]-p).cross(-Y))
                self.grain.add([p-x*rad*1.15+Y*rad*.72,p-Y*rad*1.09,p+x*rad*1.14+Y*rad*.71],rad*.19,2)
        for j in range(buds):
            t=.97 if j==0 else k.uniform(.28,.86)
            t2=clamp(t+.032)
            p=to(t);d=unit(to(t2)-p)
            w=unit(d.cross(-Y))*k.choice([-1,1])
            b=d*.78+w*.64
            self.bud(p,b,k.uniform(2.25,3.69)*scale)
    def bud(self,p,t,r):
        w=unit(t.cross(Y))
        n=unit(t.cross(w))
        if n.y>0:n=-n
        h=t*r*2.44
        def scale(u,v):
            return p+h*v+(w*(.5-u)*1.25+n*.22*sin(u*pi))*r*sin(v*pi)**.73
        grid(self.name+'   |   sepal',self.g,scale,5,10,leaves,par=self.par,thick=r*.18,paint=lambda u,v,p:fade(0x6a6262,0xdfd9d6,v*.6+u*.36))
        self.grain.add([p,p+h*.5+n*r*.21,p+h],r*.096,2)
        orb(self.name+'   |   bud',self.g,p,r*.542,gold if self.rng.random()<.2 else silver,10,7,par=self.par)
def bells(p,par,s):
    # A bell made from two shells and a waist seam. Slots follow its surface.
    name='Shrine bell'+side(s);k=K+'/Suzunari'+side(s)
    orb(name,k,p,(14.3,14.34,14.6),silver,48,32,par=par)
    for i in (-1,1):
        hoop('Scored waist',k,p+Z*i*1.21,14.32,.4,iron,par=par)
    hoop('Raised waist',k,p,14.56,1.11,white,par=par)
    for j in range(4):
        a=j*pi*.5-.49
        d=X*cos(a)+Y*sin(a)
        seam('Bell slit',k,lambda t:p+d*sin(t*1.03)*14.35-Z*cos(t*1.03)*14.62,.61,iron,18,par)
        q=p+d*sin(1.03)*14.41-Z*cos(1.03)*14.56
        orb('Sound hole',k,q,1.48,iron,14,9,par=par)
    prof('Bell cap',k,p,[(12,6),(13.2,7.7),(14.5,7.3),(15.2,6),(16,5)],pewter,28,par=par)
    hoop('Bell ring',k,p+Z*17,4.35,1.46,silver,rx(pi/2),nu=24,par=par)
def clasp(q):
    from dress import belt
    par=q.body
    def pin(x,z=0):
        a=x/158
        return belt(a,.488+z/167,6.3)
    # Silver cord spans the full obi. A fork doubles around the buckle.
    for i in [-1,0,1]:
        def orbit(t):
            phi=(t-.5)*tau
            return belt(phi,.484+.022*sin(phi*3+.4)+.009*i,3.09+.53*cos(t*tau*79+2*i))
        seam('Metal braid  '+str(i+1),CM,orbit,2.31 if i==0 else 1.46,[silver,pewter,white][i],432,par,True)
    vine=Sprig('Ume   |   buckle',CM,pin,par,1.08)
    vine.curve([(-136,-3),(-119,-4),(-81,-3),(-55,0),(-34,-4),(-13,-8),(11,-6),(35,-10),(53,-7),(67,-2),(84,9),(95,8),(134,-4)],3.44,1.71,1,6)
    vine.curve([(-12,-3),(-37,3),(-53,13),(-63,15),(-73,25)],2.57,.44,1,4)
    vine.curve([(-31,0),(-47,13),(-47,21)],1.48,.37,1,2)
    vine.curve([(19,1),(38,-14),(69,-23),(98,-34),(115,-38),(138,-34),(160,-21)],3.5,.77,1,5)
    vine.curve([(56,-7),(65,6),(64,16),(71,27),(67,31)],1.84,.36,1,4)
    vine.curve([(30,-8),(31,-19),(44,-30)],1.9,.35,1,1)
    blossom(CM,'Moon plum',pin(0,2)-Y*4.7,33.95,-.025,par,cream=True)
    # Bride's tie exits underneath the clasp on her left hip.
    # Sweep the body of the cord clear of the measured silk profile.
    panels=[bvh(o) for o in group(S).all_objects if o.type=='MESH' and o.parent==par]
    def depth(x,z):
        return min((v.y for t in panels if (v:=patch(x,-600,z,t)) is not None),default=-72)
    cx=108 if q.hero else 131
    anchor=V((cx,min(-107,depth(cx,1137)-22),1137))
    original=V((cx-46,-125,1210))
    lace('Crimson entry',K,[original+Y*33+Z*20,original+Y*7+Z*9,(cx-27,-114,1194),(cx-12,-117,1171),anchor-Y*6+Z*5],10.23,par)
    def knot(title,ctrl,r):
        lace(title,K,[anchor+V(p) for p in ctrl],r,par)
    knot('Loop   |   wide',[(0,6,14),(-25,-4,6),(-44,-9,-16),(-43,-14,-35),(-29,-19,-42),(-11,-22,-33),(-6,-22,-11),(6,-20,7)],8.32)
    knot('Loop   |   narrow',[(0,7,10),(27,5,-3),(41,4,-27),(39,-4,-39),(24,-9,-34),(11,-14,-7),(6,-19,5)],7.75)
    knot('Lucky knot  •  I',[(-6,0,-13),(-15,-10,8),(-8,-15,24),(7,-10,24),(15,-9,9),(6,-11,-8)],8.43)
    knot('Lucky knot  •  II',[(14,-12,-6),(5,-25,8),(-14,-22,14),(-20,-16,2),(-10,-11,-8),(11,-7,-2)],7.82)
    knot('Lucky knot  •  III',[(-6,-4,-15),(-9,-17,-1),(0,-28,9),(8,-21,17),(17,-15,7),(8,-4,-9)],7.49)
    for s in (-1,1):
        z=835 if s<0 else 712
        z+=12 if q.hero else 0
        arc=[]
        start=anchor+V((s*7,-14,1))
        for j in range(28):
            t=j/27
            x=cx+s*7+(s*7.94+7)*ramp(0,.34,t)+(12.33 if q.hero else 4.4)*t
            h=mix(start.z,z+23,t)
            y=min(depth(x+dx,h+dh) for dx in (-7,2,7) for dh in (-8,0,8))
            arc.append((x,min(start.y,y-12.5),h))
        # Use the lower envelope of taut sections instead of following every ripple.
        y=np.array([v[1] for v in arc])
        y[0]=start.y
        for i in range(67):
            y[1:-1]=np.minimum(y[1:-1],(y[:-2]+y[2:])*.5)
        y=np.minimum.accumulate(y)
        pts=[V((x,float(y[j]),h)) for j,(x,raw,h) in enumerate(arc)]
        base=pts[-1]-Z*23
        lace('Braided tail'+side(s),K,pts,7.1,par,pitch=3.32)
        ferrule('Silver keeper'+side(s),K,base+Z*28,5.74,par)
        bells(base,par,s)
    phase('Branch and bells')
