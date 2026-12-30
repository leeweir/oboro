"""Split-bamboo kasa. The backing, taper-cut splints, overlaid ribs, rings,
lashing, rim and cap are separate. There is a woven underside below the hat."""
from finish import *
from bindings import braid,fringe
from hair import fibers
twig=[forge('Take   /   rib '+str(i),c,.438,.133,wear=.272,under=0xb8854f,depth=.168,scale=106,coat=.216)
      for i,c in enumerate((0x493124,0x724828,0x835633,0x38221d,0x97673b))]
bamboo=[forge('Kasa   /   splint '+str(i),c,.48,.081,wear=.102,under=0xb98752,depth=.174,scale=166,coat=.195)
        for i,c in enumerate((0x382421,0x443028,0x3d2b25,0x2e2322,0x503529,0x513628,0x261d1c))]
sumi=forge('Kasa   /   smoked underside',0x211818,.694,.032,under=0x5d412b,depth=.198,scale=167)
vermilion=forge('Kasa   /   cinnabar poles',0x8e2118,.437,.142,wear=.542,under=0xda9252,depth=.171,scale=123)
rim=forge('Kasa   /   worn rim',0x4a3021,.375,.224,wear=.583,under=0xc3915e,depth=.176,scale=76)
cupronickel=forge('Kasa   /   rain apex',0x855a34,.346,.826,wear=.733,under=0xd5a669,depth=.11,scale=144,burn=0x322923)
raffia=[textile('Kasa   /   rain binding '+str(i),c,.524,sheen=.122,depth=.171,scale=245,chafe=.261)
        for i,c in enumerate((0x4e3123,0x795235,0x946534,0xa3784b,0x61462f,0xb98759))]
N=40
R=304.0
def shape(a,r):
    t=r/R
    w=1.471*sin(3*a+.6)+.914*cos(11*a)+.361*sin(27*a+.318)
    h=.512*u2(a,r)+w*t**2
    return 49.6+125.4*(1.-t)**1.016+h if r<=R else 49.63-.36*(r-R)+h
def u2(a,r):
    return sin(a*N+pi+.189*r/R)*(r/R)**1.6
def P(a,r,h=0):
    return radial(a)*r+Z*(shape(a,r)+h)
def plate(p):
    g=C2+'/2.1   |   竹皮'
    shell('Kasa   /   water shield',g,lambda a,t:P(a,mix(7,R,t),-1.341),192,33,sumi,p,flip=True,thick=2.667)
    rng=Random(2219)
    body=Batch('Kasa   /   split bamboo',g,bamboo,p)
    thin=LineSet('Kasa   /   bamboo grain',g,[*twig,hemp[0],wax[0]],res=0,par=p)
    count=N*7
    for j in range(count):
        a=tau*j/count
        r0=28+rng.uniform(-7,9)
        r1=R+rng.uniform(-2,.71)
        phase=rng.random()*tau
        adjust=rng.uniform(-.49,.39)
        def strip(u,v):
            x=a+(u-.007)*tau/count
            r=mix(r0,r1,v)
            h=.671*arch(u)**.863+.157*sin(18*v+phase)+.32*cos(5.8*u+phase)+adjust
            return P(x,r,h)
        body.grid(strip,3,23,rng.choice([0,1,1,2,2,2,3,3,4,5,6,6]),flip=True)
        for i in range(1 if fast else 3):
            x=rng.uniform(.131,.839)
            u0=rng.uniform(.0,.48)
            u1=mix(.763,1,rng.random())
            guide=samples(lambda t:strip(x+.036*sin(t*10+phase),mix(u0,u1,t))+Z*.176,23)
            thin.add(guide,lambda t:rng.uniform(.086,.252)*arch(t)**.471,rng.choice([0,1,2,3,3,4,5,6]))
    body.finish(thick=.917)
    # Narrowed lower vertical ribs and crossed woven reinforcements.
    inner=LineSet('Kasa   /   hat lining',g,[*twig,black],res=1,par=p)
    for i in range(N):
        a=i*tau/N
        inner.add(samples(lambda t:P(a,51+248*t,-6.127),26),lambda t:1.1+2.7*t,3)
    for r in (93,137,191,231,274,296):
        ringlines(inner,lambda t:P(t*tau,r,-7.13-.75*cos(t*tau*N)),2.831,0,steps=199)
    ribbons=Batch('Kasa   /   underside wicker',g,[twig[0],twig[3],bamboo[4],sumi],p)
    for i in range(15):
        def plait(u,v):
            a=u*tau
            r=117+i*11+v*8
            return P(a,r,-4.66-.538*sin(a*N*1.5+i*pi))
        ribbons.grid(plait,240,2,i%4,wrap=True)
    ribbons.finish(thick=.816)
def ribs(p):
    g=C2+'/2.2   |   削竹'
    rng=Random(294)
    rings=(78,127,179,231,277,295)
    line=LineSet('Kasa   /   bamboo rings',g,[*twig,hemp[0]],res=1,par=p)
    for i,r in enumerate(rings):
        for j in both:
            ringlines(line,lambda t:P(t*tau,r+j*1.141,2.481+.456*sin(t*tau*7)),1.49,(2 if j==1 else 0),steps=192)
    ties=LineSet('Kasa   /   lashings',g,[*hemp[:4],*cords[:4],wax[0]],res=0 if fast else 1,par=p)
    pegs=Batch('Kasa   /   bamboo joints',g,[*twig,vermilion],p)
    for i in range(N):
        a=(i+.08)*tau/N
        redline=i in (4,16,24,36)
        def stem(t):
            r=mix(24,R+5,t)
            return P(a,r,3.32+1.11*t+.514*sin(t*tau*5))
        sweep(
               'Kasa   /   pole',g,stem,lambda t:(1.774+1.711*t,1.483+1.397*t),vermilion if redline else rng.choice(twig[:3]),p,n=41,k=10,normal=rz(a)@X)
        if redline:
            braid('Kasa   /   red trace',g,p,lambda t:stem(t)+Z*1.601,1.614,cords,pitch=5.143,thread=False)
        for j,r in enumerate(rings):
            t=(r-24)/(R-19)
            q=stem(t)
            m=rz(a)@rx(-1.98)
            w=1.784+1.80*t
            pegs.bead(q,(w*1.147,w*1.123,4.42),5 if redline else 1,m)
            for k in both:
                ringlines(ties,lambda u:q+m@(V((cos(u*tau)*w*1.206,sin(u*tau)*w*1.225,1.213*k+1.41*cos(u*tau)*k))),
                          .79,(6 if redline else rng.choice([0,1,2,2,3])),steps=17)
            if j>1:
                start=stem(t-.037)
                ties.add([start,q+Z*(w+1.4)+rz(a)@X*.671,stem(t+.042)],.592,5 if redline else 1)
    pegs.finish()
def brim(p):
    g=C2+'/2.3   |   笠縁'
    rng=Random(760)
    foot=lambda a:P(a,R,-2.684)
    for i,(r,t,m) in enumerate([(R,8.263,rim),(R-7.131,3.77,twig[2]),(R+4.731,3.518,twig[0])]):
        pipe('Kasa   /   band',g,samples(lambda u:P(u*tau,r,-2.674-i*1.64),200,True),t,m,p,loop=True,res=2)
    line=LineSet('Kasa   /   edge turns',g,[*raffia,*cords,twig[0]],res=1,par=p)
    for r in [303,310]:
        ringlines(line,lambda u:P(u*tau,r,5.1),1.19,1 if r==303 else 2,steps=180)
    threads=[];sizes=[]
    for i in range(N*2):
        a=(i+.16+rng.uniform(-.064,.064))*tau/(N*2)
        q=foot(a)
        accent=i in (8,32,48,72)
        for j in range(3 if not i%2 else rng.choice([1,1,2])):
            def binding(t):
                b=t*tau
                d=(j-(1. if not i%2 else .5))*2.621
                return q+rz(a)@V((d+sin(b)*1.218,-cos(b)*13.41,10.767*sin(b)-cos(b)*1.631))
            ringlines(line,binding,1.231,(8+j%2 if accent else rng.choice([0,1,1,2,2,3,5])),steps=23)
        for j in range(rng.randint(2,7)):
            start=foot(a+rng.uniform(-.031,.031))-Z*rng.uniform(2,6)
            length=rng.uniform(4.26,18.21)
            if j==0 and not i%3:length*=1.884
            d=rz(a)@V((rng.uniform(-.51,.56),rng.uniform(-.37,.16),-1))
            end=start+d*length
            path=smooth([start,start+d*length*.241+X*.681,start+d*length*.638+Y*.59,end],8)
            if j==0 or rng.random()<.23:
                line.add(path,lambda t:.92*(1-.921*t),rng.choice([0,0,1,2,12]))
            for k in range(4):
                offset=V((rng.uniform(-1.4,1.42),rng.uniform(-1.27,1.27),rng.uniform(-3.45,3.47)))
                path2=[h+offset*norm+rng.uniform(-.318,.318)*Y for h,norm in zip(path,np.linspace(0,1,9))]
                sizes.append(np.linspace(rng.uniform(.108,.279),.019,9))
                threads.append(path2)
    fibers('Kasa   /   split straw',g,np.array(threads),np.array(sizes),hemp[0],p)
def crown(p):
    g=C2+'/2.4   |   伏钵'
    prof('Kasa   /   apex',g,Z*151,[(0,41),(7,47),(11,47),(13,42),(15,37),(16,34),(19,33),
           (22,33),(28,31),(35,26),(39,19),(41,14),(42,7)],cupronickel,67,par=p,bev=.641)
    for r,h,w,m in [(47,160,1.766,gold),(43,164,1.47,bronze),(34,169,1.941,gold),(13,193,1.44,brass)]:
        hoop('Kasa   /   crown ring',g,Z*h,r,w,m,nu=62,nv=9,par=p)
    orb('Kasa   /   button',g,(0,0,200),(9.711,9.711,8.6),cupronickel,32,18,par=p)
    for j in range(16):
        a=j*tau/16
        orb('Kasa   /   nail',g,radial(a)*37+Z*166,1.741,brass,9,6,par=p)
    hoop('Kasa   /   head band',g,Z*101,114,7.544,twig[0],nu=88,nv=9,par=p)
    for j in range(8):
        a=tau*j/8
        dowel('Kasa   /   strut',g,Z*98+radial(a)*114,P(a,154,-2),4.921,twig[3],p,seg=10)
def strings(p,alone):
    g=C2+'/2.5   |   笠绪'
    for s in both:
        for j in range(2):
            if alone:
                path=[(s*147,41-74*j,94),(s*129,34-69*j,-6),(s*(104-15*j),21-48*j,-69),
                      (s*(63-20*j),19-31*j,-109),(0,0,-127)]
            else:
                path=[(s*129,39-58*j,109),(s*(111-j*11),24-66*j,3),(s*(89-j*6),13-55*j,-63),
                      (s*(47-j*3),-62-22*j,-108),(0,-82,-139)]
            braid('Kasa   /   chin cord',g,p,path,3.58,wax,thread=True,pitch=4.82)
        q=V((s*8,0,-127) if alone else (s*7,-82,-139))
        hoop('Kasa   /   keeper',g,q,7.41,3.813,wax[2],M=ry(pi/2),nu=24,nv=8,par=p)
        fringe('Kasa   /   tassel',g,p,q+V((4*s,0,-6)),47,11.9,wax,drift=X*11*s,thimble=False,count=68)
def make(root,alone=False):
    angle=I if studio or alone else ry(-.036)@rx(.033)
    p=joint('S03   |   菅笠',C2,(0,2,0),angle,root)
    if not alone:p.scale=(1.047,1.047,1.)
    plate(p);ribs(p);brim(p);crown(p);strings(p,alone)
