"""Torso, shoulder straps and tied obi of Sakuya."""
from kurogane import *

girth=[(-147,168,126),(-81,146,116),(-8,125,104),(38,128,106),(104,142,121),(178,151,133),
       (224,159,131),(262,158,124),(291,153,119),(332,142,104),(354,119,93),(393,78,77),(478,62,61)]
def shellpoint(a,z,d=0):
    w,h=(hermite(z,girth,i) for i in [1,2])
    return V(((w+d)*pwr(sin(a),.93),-(h+d)*pwr(cos(a),.92)-7*(z/300)**2,z))
def chest(p):
    g=C4+'/4.1   |   黒胴'
    def coat(a,v):
        z=mix(-151,471,v)
        d=-12.7+4.162*sin(12*a+.033*z)+3.371*cos(14*a-.053*z)+1.96*sin(23*a-.037*z)
        return shellpoint(a,z,d)
    def shade(u,v,q):
        k=.583+.334*arch(v)
        return (k,k,k*.921)
    shell('Kosode   /   beneath',g,coat,116,68,mauve,p,n=1,thick=5,paint=shade)
    for j in range(7):
        def strip(u,v,d):
            a=u*tau
            z=24+j*43.33+v*51.4-6.821*sin(a)**2-5.6*(cos(a))**6*cos(j*.537)
            return shellpoint(a,z,8.2*(1-v)+d+2.85)
        course(g,p,'Kuro   /   %02d'%(j+1),strip,24 if j<3 else 28,closed=True,seed=31+j)
    pips=Batch('Kuro   /   clinched studs',g,[tagane,reliefbronze,iron],p)
    for s in both:
        for back in [True,False]:
            def a_at(t):return s*(pi-.814-.274*t if back else .82+.256*t)
            def sidepath(t,r=13.87):
                return shellpoint(a_at(t),13+(298 if not back else 277)*t,r)
            pipe('Kuro   /   rim',g,samples(sidepath,34),6.31,darkleather,p)
            for k in both:
                pts=[sidepath(q,19)+X*k*2.13 for q in np.linspace(0,1,43)]
                pipe('Kuro   /   raised rim',g,pts,1.311,reliefbronze if k>0 else bronze,p)
            for j in range(6):
                pips.bead(sidepath(.11+.157*j,20.8),2.433,j%2)
            for j in range(3):
                h=88+j*62
                def tied(t):
                    b=t*.979
                    a=(.749+.958*b)*s
                    if back:a=pi*s-a
                    return shellpoint(a,h+sin(b*pi)*17,15.387+1.122*j)
                braid('Kuro   /   flank',g,p,tied,2.461,redrope,pitch=5.336,thread=False)
        def strap(u,v):
            theta=mix(-.209,pi+.196,v)
            return V((s*(111+u*40-21*cos(theta)**2),-119*cos(theta)-8,295+81*sin(theta)+7.463*u*sin(theta)))
        grid('Watagami   /   hide',g,strap,14,49,midnight[4],par=p,thick=9.34,bev=2.154,flip=s<0)
        for k in range(5):
            def edge(t):
                a=mix(-.209,pi+.196,t)
                return strap(.057+k*.219,t)+V((1.08*s,-1.46*cos(a),1.418*sin(a)))
            if k in [0,4]:pipe('Watagami   /   piping',g,samples(edge,34),1.46,reliefbronze,p)
            else:braid('Watagami   /   lining',g,p,edge,2.551,redrope if k==2 else wax,thread=False)
        pos=V((s*94.7,-135,280))
        hoop('Tosei   /   ring',g,pos,11.21,2.772,reliefbronze,front,nu=31,nv=9,par=p)
        for j in both:
            path=[pos+V((8*j,-1,4)),(s*99+8*j,-141,299),(s*112+7*j,-133,319),(s*129+4*j,-111,334),
                  (s*132+8*j,-69,364)]
            braid('Watagami   /   harness',g,p,path,4.93,redrope,pitch=5.97)
        end=V((s*77,-154,200 if s==1 else 197))
        path=[pos+Z*6,pos+X*9-Y*8,pos+V((4,-12,-11)),(s*89,-146,244),end,end-X*5,
              (s*76,-150,234),pos-X*6-Z*7]
        braid('Kuro   /   amulet',g,p,path,3.76,redrope if s==1 else wax,pitch=6.437)
        for j in range(4):
            hoop('Kuro   /   keeper',g,pos+V((0,-8,-2-4*j)),8.746,2.39,redrope[(j+1)%4],M=ry(-.13*s),nu=24,nv=8,par=p)
        if s>0:
            q=V((77,-158,156))
            crescent(p,q,M=rz(.215)@front@rz(-.177*hero))
        else:
            pipe('Kuro   /   punch braid',g,[end,(-88,-141,172),(-94,-134,141),(-88,-125,126)],2.647,wax[1],p,28)
    pips.finish()
    phase('Chest')
def obi(p):
    g=C6+'/6.1   |   茜纽'
    def contour(a,z,d=0):
        h=6.41*cos(3*a+z*.067)+2.23*sin(7*a-.071*z)
        ext=6*ramp(.31,1.,cos(a))
        return shellpoint(a,z,16.671+d+h+ext)
    def fold(a,v):
        z=mix(-48,46,v)+4*sin(a*3+1.016)
        f=3.612*cos(29*v+2.221*sin(a*4+v))+.84*cos(53*v-a*3)
        return contour(a,z,f)
    shell('Koshihimo   /   belt',g,fold,126,38,claret,p,n=1,paint=lambda u,v,q:(.76,.661,.684),thick=6)
    for j in range(6):
        def band(t):
            a=t*tau
            v=31*cos(a*2+(1.26*j-.7))+(j%3-1)*11+3.71*sin(5*a+j*.5)
            return contour(a,v,4+3.61*j)
        braid('Koshihimo   /   rope '+str(j),g,p,band,7.814,redrope,loop=True,thread=True,pitch=5.18,reverse=j%2==1,twist=.831*j)
    b=V((52,-157,-7))
    for j in range(3):
        braid('Koshihimo   /   cinch',g,p,[b+V((13-j*7,18,11)),b+V((13-j*7,-2,25)),b+V((5-j*7,-15,14)),
               b+V((-3-j*7,-11,-12)),b+V((-11-j*7,18,-27))],4.753,redrope)
    for j in both:
        length=183-j*18 if studio else 181-j*19
        def string(t):
            x=j*(8+14.8*t)+6.347*sin(6*t+j)
            y=-3-49*t**1.033-8*sin(7*t+.8*j)
            if hero:y-=24*arch(t)+58*t
            else:y-=9*arch(t)-8*t
            return b+V((x,y,-t*length))
        braid('Koshihimo   /   tail',g,p,string,4.612,redrope,thread=True)
        for r in [.541,.589,.812,.843,.904,.946]:
            hoop('Obi   /   tuck',g,string(r),6.12,2.976,redrope[2],nu=21,nv=8,par=p)
        fringe('Obi   /   long tassel',g,p,string(1),118-j*13,19.414,redrope,drift=V((7*hero+4*j,-15-54*hero,0)),count=162,seed=207+j)
