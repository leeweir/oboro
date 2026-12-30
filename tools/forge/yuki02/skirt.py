"""Free-cut diagonal hem, pale upper folds, dark inner kimono and plum branch."""
from dress import *
from florals import Sprig,blossom,EM
from functools import lru_cache
C=S+'/03   |   Trailing panels'
D=S+'/04   |   Folded hems'
U=S+'/05   |   Indigo underskirt'
# z, transverse radius, depth, rear drift
drape=[(-50,263,211,34),(96,248,196,36),(300,217,173,28),(562,191,150,17),(847,178,130,11),(1016,162,114,9),(1096,150,101,7),(1142,138,88,5),(1175,126,76,3),(1216,100,64,3)]
@lru_cache(maxsize=131072)
def cross(z):
    return tuple(hermite(z,drape,i) for i in (1,2,3))
class Robe:
    def __init__(self,q):
        self.q=q
        self.hero=q.hero
        self.p=q.body
    def shape(self,a,z,offset=0):
        # The leading knee carries the cloth forward. The fold relief grows
        # from the hips toward the ground, continuously across panel boundaries.
        w=ramp(1145,834,z)
        low=ramp(1120,45,z)
        h=float(self.hero)
        r,b,c=cross(z)
        u=sin(a);v=cos(a)
        ang=a+.043*sin(z*.0045+a*3.0)+.108*low*sin(a*2.0+.56)
        g=(3.85+15.38*low)*(.69*sin(ang*13-z*.0017)+.51*sin(ang*19+.34+z*.001)+.25*sin(ang*32+sin(ang*8)))
        g+=(3.1+4.1*low)*sin(a*9+.004*z)
        g+=6.65*fold(a+.43-.0023*(z-575),.083)*gauss((z-642)/220)
        g+=5.85*fold(a+.54-.00257*(z-601),.058)*gauss((z-625)/226)
        g+=2.25*waves(29*ang-z*.008)*ramp(928,1161,z)
        g+=2.31*waves(z*.084+7*a)*ramp(1057,1145,z)
        g*=.68+.32*ramp(.39,1.7,abs(a))
        g+=6.74*fold(a-.0039*(z-989)-.02,.082)*ramp(670,997,z)*ramp(1198,1052,z)
        g+=7.73*fold(a-.0029*(z-979)-.31,.085)*ramp(685,968,z)*ramp(1198,1052,z)
        g+=10.64*fold(a-.0031*(z-420)+.44,.083)*gauss((z-490)/172)
        g+=6.13*waves(a*18+.014*z)*gauss((z-972)/158)
        radius=(offset+g)*(.58+.42*ramp(1181,1034,z))*ramp(1205,1178,z)
        r+=h*(5*w+130*low**1.43)
        b+=h*(14*w+52*low**1.62)
        # Rear hem resting on the ice.
        trail=h*(ramp(320,18,z)**2)*(198*ramp(-.16,-1,v)+85)
        x=(r+radius+trail*.78)*u
        y=c-(b+radius+trail)*v
        lead=h*gauss((a+.416)/.57)
        y-=lead*(89*gauss((z-556)/319)+12*low)*w
        y+=h*(58*low*ramp(-.02,.89,u)+28*low**2)
        x+=h*(-26*low+29*low**1.3*sin(3*a+.36))
        k=-self.q.yaw*ramp(1164,358,z)
        return V((x*cos(k)-y*sin(k),x*sin(k)+y*cos(k),z))
    def panel(self,g,name,fn,color,uv,steps=(85,123),edgeblue=False,hem=True,finishing=stitchmat,flip=False,kind='silk',solid=1.64):
        w,h=steps
        o=grid(name,g,fn,w,h,textile(kind),par=self.p,n=1,paint=color,uvf=uv,thick=solid,flip=not flip)
        if finishing is not None:
            seam(name+'   |   fold',g,lambda t:fn(0,t),.82,finishing,143,self.p)
        if hem:
            ruche(name+'   |   fringe',g,lambda t:fn(t,1.),self.p,num=w*4,blue=edgeblue)
        return o
    def inner(self):
        def slip(u,v):
            a=(u-.5)*tau
            tip=48+125*ramp(-.05,-1,cos(a))-99*gauss((abs(a)-2.18)/.43)+390*gauss((a+.402)/.60)+126*gauss((a-.182)/.47)
            tip+=10*sin(8*a)+6.3*sin(19*a+1.63)+hemwisp(200*a)*2
            z=mix(1181,tip,v)
            w=4.2*waves(a*47+z*.006)+6.67*waves(a*27+z*.001)
            return self.shape(a,z,-16.7+w*ramp(0,1,v))
        self.panel(U,'01 • Shadow pleats',slip,
            lambda u,v,p:fade(0x171725,INDIGO,.35+.19*sin(u*60)+.18*sin(134*u+v*1.71)),
            lambda u,v:(u*13.3,slip(u,v).z*.01),(247,65),edgeblue=True,finishing=None,kind='night')
        def lining(u,v):
            z=mix(1183,294+91*u+69*sin(u*2.64)+11*sin(u*23)+hemwisp(273*u),v)
            a=-.134+1.34*u+.054*sin(v*4.37)-.055*v
            return self.shape(a,z,-4.28+3.5*waves(a*24+z*.0049))
        self.panel(U,'02 • Lining',lining,lambda u,v,p:fade(HEM,MIDNIGHT,v),lambda u,v:(u*2.87,-v*8.77),(67,82),True,True,darktrim,kind='night')
        phase('Indigo')
    def white(self):
        # Two cut ivory folds crossing in front of the advancing greave.
        for j in (0,1):
            def drape(u,v):
                z=mix(1198,(65 if j==0 else 206)+125*u+35*sin(u*4)+14*sin(23*u+1.49)+hemwisp(u*247),v)
                a=hermite(z,[(34,-1.31),(173,-.978),(325,-.687),(481,-.28),(627,-.039),(829,.103),(1000,.03),(1183,-.31)])
                a+=(-.125 if not j else .097)+.032*sin(.013*z)+.016*float(self.hero)
                a-=u*(1.09+1.29*ramp(51,907,z))
                w=4.86*fold(u-.118+.08*sin(z*.007),.035)+4.1*waves(u*41+.005*z)
                w+=3.82*waves(13*a-z*.014)*ramp(1190,899,z)
                w+=8.22*fold(u+.16*v-.37,.043)+1.44*waves(u*76+z*.034)
                return self.shape(a,z,(5.85 if not j else 17.8)+w*.725)
            def stain(u,v,p):
                return fade(0xbeb5b2 if j==0 else 0xc7bfba,IVORY,.37+.37*ramp(.025,.18,u)+.22*sin(9*u+v*3))
            self.panel(D,'0%d • Stepped silk'%(j+1),drape,stain,lambda u,v:(u*3.53,drape(u,v).z*.01),(92,134),False,flip=True)
        phase('Stepped folds')
    def leftedge(self,z):
        return hermite(z,[(56,.218),(270,.097),(452,.092),(639,.032),(814,-.06),(980,-.227),(1080,-.424),(1198,-.65)])
    def front(self,phi,z):
        u=phi-self.leftedge(z)
        d=3.25*waves(phi*16+z*.0057)+3.35*waves(phi*7.43+z*.004)
        d+=6.25*fold(u-.087-.042*gauss((z-500)/310),.053)+3.91*fold(u-.53+.12*sin(.003*z),.12)
        d+=5.62*fold(phi-.0037*(z-1010)-.24,.142)*ramp(687,1067,z)
        d+=5.15*fold(phi-.0022*(z-1030)-.046,.093)*ramp(834,1072,z)
        return self.shape(phi,z,31.7+d*.76)
    def petal(self):
        def point(u,v):
            a=u*2
            z0=235-203*ramp(.03,1.24,a)+12*sin(8*a)+6*sin(21*a+3)+hemwisp(u*350)*1.8
            z0+=-33*float(self.hero)*ramp(.3,1,a)
            z=mix(1198,max(5,z0),v)
            return a+self.leftedge(z),z
        def rim(u,v):
            return self.front(*point(u,v))
        def grad(u,v,p):
            a,z=point(u,v)
            r=ramp(935-136*a+35*sin(a*3.54),462-126*a,z+28*waves(a*7+z*.006))
            r+=.54*ramp(.047,.0,u)*ramp(830,577,z)
            q=fade(0xded6d1,0x888493,ramp(0,.57,r))
            h=fade(q,INDIGO,ramp(.21,1,r))
            return fade(h,0x111732,.66*ramp(620,266,z))
        self.panel(C,'03 • Outer leaf',rim,grad,lambda u,v:(u*4.56,point(u,v)[1]*.01),(157,149),True,finishing=None)
        seam('Outer leaf   |   turned edge',C,lambda t:rim(0,t*.427),1.05,stitchmat,57,self.p)
        seam('Outer leaf   |   indigo edging',C,lambda t:rim(0,.412+.588*t),1.33,darktrim,96,self.p)
        if 'trim' in args:self.bough()
        phase('Outer brocade')
    def bough(self):
        def stitch(x,z,d=2.16):
            # x measures distance along the fabric from the bias cut.
            a=self.leftedge(z)+x/(cross(z)[0]+34+(self.hero*52))
            return self.front(a,z)+V((sin(a),-cos(a),0))*d
        vine=Sprig('Couched branch',EM,stitch,self.p,1.14,True)
        # Each branch is individually laid and outlined. The trunk narrows upward.
        stem=[(185,182),(204,201),(195,220),(184,224),(161,230),(139,252),(106,275),(85,304),(78,326),(88,371),(81,405),(64,433),(59,465),(74,487),(88,517),(84,534),(66,556),(50,586),(52,608),(75,647),(67,672),(76,700),(64,741),(53,778),(54,813),(34,854),(41,906),(51,951),(62,983),(63,1023),(58,1056)]
        vine.curve(stem[:13],5.4,3.38,0,8)
        vine.curve(stem[12:],3.65,.64,1,15)
        for a,b,t in [
            ([(196,213),(173,226),(145,241),(127,257),(106,274)],2.5,4),
            ([(139,252),(115,263),(90,276),(65,260),(42,253),(24,258)],2.8,5),
            ([(85,304),(71,307),(54,321),(32,346),(22,370)],2,3),
            ([(143,251),(161,258),(151,285),(155,296)],1.68,2),
            ([(80,399),(111,410),(131,399),(149,369)],1.64,3),
            ([(59,465),(88,485),(119,522),(147,539)],2.56,3),
            ([(75,702),(54,719),(40,757)],1.87,2),
            ([(51,951),(33,953),(24,975),(13,997)],1.44,3),
            ([(62,981),(86,994),(96,1018)],1.45,3)]:
            vine.curve(a,b,.38,1,t)
        for i,(x,z,r) in enumerate([(43,753,19.12),(127,530,19.63),(46,341,19),(152,302,19.05)]):
            p=stitch(x,z,6.22)
            dx=stitch(x+1,z)-stitch(x-1,z);dz=stitch(x,z+1)-stitch(x,z-1)
            n=unit(dx.cross(dz))
            blossom(EM,'Ume %02d'%(i+1),p,r,i*1.07,self.p,unit(n*.52-Y*.48))


    def over(self):
        # Indigo strip under the outer left edge, followed by the crossed pale silk.
        for i in (0,1):
            def outer(u,v):
                z0=(209 if i else 78)+116*u+55*sin(u*3.63+.11)+19*sin(8.2*u)+hemwisp(205*u)
                z=mix(1197,z0,v)
                a=hermite(z,[(0,-1.42),(209,-1.02),(422,-.84),(716,-.687),(948,-.57),(1068,-.325),(1201,.16)])
                a-=(.165 if i else 0)+u*1.53
                d=32+13*i+2.48*waves(14*a+.003*z)+1.94*waves(21*u+.009*z)
                d+=3.44*fold(u-.054-.105*sin(v*pi),.059)
                d-=5*ramp(706,1108,z)*ramp(.05,.5,u)
                return self.shape(a,z,d)
            self.panel(D,'05 • Side strip '+str(i),outer,lambda u,v,p:fade(0xbdb2b0,IVORY,.59+.23*sin(u*9+v*4)) if i else fade(MIDNIGHT,HEM,.31+.11*cos(23*u)),lambda u,v:(u*3.8,outer(u,v).z*.01),(104,118),not i,True,stitchmat if i else darktrim,True,'silk' if i else 'night')
        # Bias-cut ivory strip wrapping from the opening around to the hip.
        def sash(u,v):
            a=mix(.094,-2.86,v)
            z1=hermite(v,[(0,1194),(.082,1128),(.168,1043),(.29,917),(.47,771),(.57,741),(.76,963),(1,1135)])
            z=mix(z1,1198,u)
            d=55+6.73*sin(pi*u)+6.48*waves(u*10+3.55*v)+7.34*fold(u-.35-.46*v,.096)
            return self.shape(a,z,d-4*ramp(.17,.7,v))
        self.panel(C,'06 • Bias wrap',sash,lambda u,v,p:fade(0xc5bcb8,SNOW,.6+.22*cos(11*u)),lambda u,v:(u*2.42,v*6.8),(45,133),False,False,stitchmat,False)
        def apron(u,v):
            a=u*1.93-.335+.17*v
            h=1121-116*ramp(.0,1.53,a)+8*waves(u*6.7)
            z=mix(h,1199,v)
            return self.shape(a,z,40+4.5*waves(u*16+v*1.87)+5.2*sin(v*pi)-8*v)
        grid('Folded ohashori',D,apron,122,28,textile(),n=1,thick=2.6,par=self.p,paint=lambda u,v,p:fade(0xc4b9b9,SNOW,.53+v*.17),uvf=lambda u,v:(u*3.53,v*1.08))
        seam('Ohashori edge',D,lambda t:apron(t,0),1.41,stitchmat,130,self.p)
        phase('Hip folds')
    def back(self):
        for s in (-1,1):
            def flounce(u,v):
                z0=158+308*u+92*sin(4*u+.13)+17*sin(21*u)+2*hemwisp(224*u)
                z=mix(1197,z0,v)
                a=1.04+u*2.19+.08*sin(v*4)+.11*v
                d=51.4-6*s+2.95*waves(34*u+v*5)+3.97*fold(u-.52-.31*v,.062)
                d+=3.44*fold(u-.17-v*.47,.08)
                return self.shape(s*a,z,d)
            self.panel(D,'07 • Mantle'+side(s),flounce,lambda u,v,p:fade(UNDERSIDE,IVORY,.67+.18*sin(6*u+2*v)),lambda u,v:(u*4.77,flounce(u,v).z*.01),(132,93),False,True,stitchmat,s<0)
        def overlay(u,v):
            z0=mix(774,345,u)+22*sin(8*u)+1.51*hemwisp(219*u)
            z=mix(1197,z0,v)
            a=(2.42+1.76*u)-.49*v-.2*v*v
            return self.shape(a,z,68+4.46*waves(a*11+z*.004)+7.62*fold(u-.31+v*.46,.073))
        self.panel(D,'08 • Rear leaf',overlay,lambda u,v,p:fade(UNDERSIDE,IVORY,.78+.12*sin(u*7)),lambda u,v:(u*4.,overlay(u,v).z*.01),(79,83),False)
        phase('Back folds')
    def build(self):
        self.inner();self.white();self.petal();self.over();self.back()
