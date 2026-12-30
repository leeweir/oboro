"""Large hanging sleeves with gravity folds and a separate short shoulder fall."""
from studio import *
from brocade import *
from dress import waves,fold
from armor import forearm
A=S+'/06   |   Furisode'
class Arm:
    def __init__(self,q,s):
        self.q=q;self.s=s
        self.raised=q.hero and s<0
        self.p=q.anchor
        self.g=A+'/Sleeve'+side(s)
        a,b,c=q.arms[s]
        self.upper=unit(b-a)
        self.cuff=b.lerp(c,.301 if self.raised else .372)
        self.guide=[q.frombody((s*88,12,1456)),a,a.lerp(b,.32),a.lerp(b,.716),b,b.lerp(self.cuff,.52),self.cuff]
        self.cache={}
    def frame(self,t):
        if t in self.cache:return self.cache[t]
        d=unit(spline(self.guide,t+.001)-spline(self.guide,t-.001))
        left=unit((-Y).cross(d))*self.s
        normal=unit(d.cross(left))*self.s
        o=spline(self.guide,t)
        self.cache[t]=o,d,left,normal
        return o,d,left,normal
    def cloth(self,u,t,add=0):
        a=tau*u
        o,d,up,front=self.frame(t)
        f=sin(a);e=cos(a)
        r=hermite(t,[(0,45),(.184,57),(.37,53),(.563,53),(.67,53),(.85,64),(1,62)])
        # Bias-cut underarm pulling on the diagonal.
        wr=2.49*waves(a*6+2*t)+1.7*waves(a*9-4*t)
        wr+=6.15*fold(t-.27-.091*sin(a-.68),.024)*ramp(.28,.59,t)
        wr+=6.89*fold(t-.413-.11*sin(a+.66),.039)
        wr+=5.52*fold(t-.601-.058*cos(a*2),.043)
        wr+=5.52*fold(t-.745-.062*cos(a*2+1),.048)
        wr+=3.47*fold(t-.937-.075*sin(a-.72),.026)
        wr+=2.63*sin(46*t+a*2.38+3*cos(a))*gauss((t-.56)/.25)
        r+=1.37*wr+add+3.9*fold(t-.621-.107*sin(a-.84),.034)-2.8*sin(t*pi)
        return o+front*(r*f)+up*(e*(r+2.1))+Z*(-36*max(0,-e)**2*gauss((t-.58)/.283))
    def short(self):
        g=self.g
        dress=textile()
        c=lambda u,v,p:fade(0xc7c1bf,IVORY,.55+.14*sin(8*u+v*5))
        grid('Sleeve   |   gathered'+side(self.s),g,lambda u,t:self.cloth(u,t),88,81,dress,n=1,wrap=True,thick=2.42,paint=c,par=self.p,flip=self.s>0,uvf=lambda u,v:(u*3.47,v*3.91))
        def cap(u,v):
            a=tau*u
            v0=.316+.021*cos(a)+.046*sin(a-.43)
            t=.018+v*v0
            r=9.42+4.75*waves(a*4-2.84*v)+5.62*sin(v*pi*.76)+3.11*sin(a*8-v*2)*sin(pi*v)
            p=self.cloth(u,t,r)
            p.z+=10*gauss((t-.164)/.21)*cos(a)*(1-v)+13.41*gauss((v-.96)/.31)*sin(a)**2
            p.z-=9.5*ramp(.5,1.,v)*max(0.,-cos(a))**2
            p.z+=7.67*gauss((t-.131)/.124)*sin(a)**2
            p.z-=14.4*ramp(.26,.03,t)
            p.z-=5.5*max(0.,cos(a))*sin(pi*v)
            return p
        grid('Sleeve   |   shoulder return'+side(self.s),g,cap,88,44,dress,wrap=True,n=1,par=self.p,paint=lambda u,v,p:fade(0xd5cdca,SNOW,.41+.15*sin(u*13)),thick=2.71,uvf=lambda u,v:(u*4.62,v*1.65),flip=self.s>0)
        seam('Cap   |   rolled shoulder',g,lambda t:cap(t,1),1.67,stitchmat,121,self.p,True)
        seam('Cap   |   top stitching',g,lambda t:cap(t,.96),.57,stitchmat,121,self.p,True)
        seam('Cuff   |   opening',g,lambda t:self.cloth(t,1),2.13,stitchmat,128,self.p,True)
        def lining(u,v):return self.cloth(u,1-.112*v,-3.21)
        grid('Cuff   |   lining',g,lining,84,6,textile('night'),wrap=True,n=1,par=self.p,thick=1.63,paint=lambda u,v,p:rgb(0x544d57),uvf=lambda u,v:(u*3.2,v*.39))
    def hang(self):
        # Each half is continuous around the arm opening. A split in the
        # lower hem exposes the dark, dyed layer at the back of the sleeve.
        q=self.q;s=self.s;g=self.g
        folds=[]
        for j in [0,1,2]:
            front=j>0
            visible=j>=2
            f=1 if front else -1
            def origin(u,v=.236):
                t=1-u*.283-(.027*j)
                if j==2:t=1-u*.273
                k=self.cloth(f*v,t,3.75+j*1.91)
                return k
            def point(u,v):
                top=.162 if self.raised else .224
                if v<top:
                    return origin(u,.236*v/top)
                h=(v-top)/(1-top)
                start=origin(u)
                t=v
                wide=self.raised
                width=1 if wide else .71
                wave=(.67*sin(10*u-3*h)+.37*sin(17*u+1.36*h)+.21*sin(29*u+h*4))
                k=u+.13*sin(u*pi+.7)*h
                # length for every cut is different. Hem fraying survives silhouette views.
                if wide:
                    low=[354+145*u+77*sin(pi*u),553-74*u+69*sin(u*pi),767-98*u+41*sin(4.47*u)][j]
                    lower=V((-646+269*u+26*j+22*sin(7*u+1.7*j),-42-87*front-25*j+21*sin(u*pi),low))
                    h0=start.lerp(lower,h)
                    h0.x+=sin(h*pi)*(35*u-23.1*j)+21*wave*sin(.71*pi*h)
                    if j==2:h0.x+=34.9*u**2*h**1.4
                    h0.y-=sin(h*pi)*(8.4*j-10.2+14.4*cos(u*7))
                else:
                    low=[242+222*u+32*sin(pi*u),399+151*u-31*sin(u*pi),515+152*u-27*sin(7*u)][j]
                    lower=V((s*(345-111*u-4*j-22*sin(u*4.1)),72-71*front-9*j+168*u+(27 if not front else 0),low))
                    if q.hero:lower+=V((-35,55,-37))
                    else:lower.x+=s*(-14+35*(1-u)*h**2+13*j*sin(pi*u))
                    h0=start.lerp(lower,h)
                    h0.x+=s*(sin(h*pi)*(4.78+11.32*u)+21.64*wave*sin(.69*pi*h))
                    h0.y+=sin(h*pi)*(.8*j+26.04+11.51*sin(u*6.74))
                h0.z+=12*sin(3.71*u-2*h)*h+hemwisp(203*u)*h**7
                h0.y+=width*f*(18.1*wave+14.7*sin(5.18*u+3*h+.1*j))*ramp(0,.61,h)
                h0.y+=width*f*15.62*fold(u-.12-.086*sin(h*6),.096)*ramp(0,.31,h)
                if j==2:
                    h0.y-=width*22.71*sin(pi*u)*ramp(0,.55,h)
                if not front:
                    h0.y+=sin(pi*h)*22
                return h0
            def dye(u,v,p):
                w=ramp(866-149*u,561-135*u,p.z) if self.raised else ramp(786-94*u,473-114*u,p.z)
                if j>=2:w=.22*ramp(781,585,p.z) if self.raised else .14*ramp(791,450,p.z)
                col=fade(0xc2bbbc,0xe1dad5,.44+.135*j+.08*cos(6*u+3*v))
                return fade(fade(col,SMOKE,ramp(0,.61,w)),MIDNIGHT,ramp(.235,1,w))
            def uv(u,v):
                return (u*(2.54 if self.raised else 1.94),point(u,v).z*.01)
            grid('Hanging layer   |   %02d'%(j+1),g,point,94,88,textile(),n=1,thick=1.914,paint=dye,par=self.p,flip=(s<0) != front,uvf=uv)
            ruche('Hanging layer   |   fray',g,lambda u:point(u,1),self.p,num=436,weight=.95,blue=lambda u:dye(u,1,point(u,1))[0]<.17)
            seam('Hanging layer   |   binding',g,lambda v:point(.0,v*.772),.962,stitchmat,78,self.p)
            folds.append([point(0.,t/100) for t in range(101)])
            if j>=2:seam('Hanging layer   |   hem',g,lambda u:point(u,1),.632,stitchmat,139,self.p)
        # Front and rear layers fold back on themselves around a shaped gusset.
        # A slit opening is preserved between the inner hem and the wrist.
        def return_panel(u,v):
            t=.243+.757*v
            if self.raised:t=.193+.807*v
            a=spline(folds[1],t)
            b=spline(folds[0],t)
            p=a.lerp(b,u)
            fall=sin(pi*u)*ramp(.01,.57,v)
            p.x+=s*(13.3+9.86*waves(u*12.5+1.4*v))*fall
            p.y+=9.2*fall*sin(u*7+v*5.2)
            p.z+=fall*(27.35*cos(pi*u)+16.31*sin(7*u+2*v))
            return p
        def shade(u,v,p):
            d=ramp(825-105*u,576-114*u,p.z) if self.raised else ramp(761-96*u,467-63*u,p.z)
            return fade(fade(0xd4caca,SMOKE,ramp(0,.61,d)),MIDNIGHT,ramp(.235,1,d))
        grid('Sleeve   |   lower return',g,return_panel,48,96,textile(),n=1,thick=1.66,par=self.p,paint=shade,uvf=lambda u,v:(u*1.17,return_panel(u,v).z*.01),flip=s>0)
        seam('Sleeve  |  opening',g,lambda u:return_panel(u,0),1.05,stitchmat,57,self.p)
        ruche('Sleeve  |  return',g,lambda t:return_panel(t,1),self.p,num=190,weight=1.,blue=True)
    def bias(self):
        s=self.s
        if self.raised:
            a=[(-376,-167,1394),(-369,-260,1320),(-391,-309,1210),(-401,-278,1092),(-425,-252,928),(-464,-266,803)]
            b=[(-259,-131,1356),(-208,-192,1287),(-204,-217,1191),(-229,-205,1062),(-280,-201,985),(-314,-209,932)]
        else:
            a=[(s*380,-27,1157),(s*336,-102,1102),(s*304,-131,1001),(s*277,-124,865),(s*294,-94,699),(s*329,-34,549)]
            b=[(s*290,-24,1328),(s*232,-67,1216),(s*191,-97,1086),(s*211,-95,953),(s*221,-93,865),(s*235,-83,802)]
            if self.q.hero:
                a=[(x-8,y+44,z-37) for x,y,z in a]
                b=[(x+35,y+97,z-43) for x,y,z in b]
        d0=[V(p) for p in a]
        d1=[V(p) for p in b]
        def drop(u,v):
            d=spline(d0,v).lerp(spline(d1,v),u)
            w=16.6*waves(u*13-3.4*v)+7.16*sin(u*29+v*5)
            w+=27.7*fold(u-.27+.14*v,.103)+14.3*fold(u-.64-.33*v,.101)
            d.y-=sin(u*pi)*(22.8+w*1.04)+11.8*(1-u)*sin(v*pi)
            d.x+=self.s*(w*.39+8)*ramp(.11,.49,v)
            d.z+=11.76*sin(u*7.46+2.5*v)*sin(pi*u)+v**6*hemwisp(u*231)
            t=1-u*.381
            p=self.cloth(.239*ramp(0,.213,v),t,5.17+6.98*sin(pi*u))
            v0=.041+.061*u
            v1=.257+.161*u
            return p.lerp(d,ramp(v0,v1,v))
        grid('Front sleeve   |   bias cut',self.g,drop,88,91,textile(),paint=lambda u,v,p:fade(0xd2c9c6,SNOW,.42+.2*cos(u*12+v*3)),par=self.p,n=1,thick=2.72,flip=s<0,uvf=lambda u,v:(u*1.97,drop(u,v).z*.01))
        seam('Bias   |   welt',self.g,lambda t:drop(0,t),1.67,stitchmat,96,self.p)
        seam('Bias   |   thread',self.g,lambda t:drop(.026,t),.67,stitchmat,96,self.p)
        ruche('Bias   |   fringe',self.g,lambda t:drop(t,1),self.p,431,1.01)
    def build(self):
        self.short()
        self.hang()
        self.bias()
        forearm(self.q,self.s)
        phase('Arm',self.s)
def make(q):
    for s in [-1,1]:Arm(q,s).build()
