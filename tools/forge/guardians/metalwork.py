"""Mon, attaching rings, gilt ribs, chased bands and pitting."""
from finish import *
def mon(name,g,pos,r,par,M=front,*,dome=.175,inner=brass,pale=gold,deep=bronze,petals=8,raised=0,turn=0,detail=True):
    """Eight waterdrop petals sunk into the same casting."""
    a=joint(name,g,pos,M@rz(turn),par,r*.333)
    barrel('Eightfold   /   seat',g,O,[(r*h,r*w) for h,w in [
        (-.133,.834),(-.108,.962),(-.063,1.003),(-.034,1.003),(-.018,.974),(-.01,.931),
        (.014,.892),(.044,.815),(.069,.725),(.091,.647),(dome*.731,.502),(dome*.931,.229),(dome,.059)]],deep,a,seg=64,bev=.008*r)
    for w,h,m,t in [(1.004,-.063,deep,.019),(.972,-.016,pale,.032),(.882,.024,inner,.018)]:
        hoop('Eightfold   /   lip',g,Z*(h*r),w*r,r*t,m,nu=72,nv=8,par=a)
    def posat(t):return hermite(t,[(0,dome),(.229,dome*.93),(.5,dome*.73),(.647,.091),(.725,.069),(.815,.044),(.892,.014),(.94,0)])
    lines=LineSet('Eightfold   /   engraved return',g,[deep,pale,inner,foil,iron],res=1,par=a)
    petalsurface=Batch('Eightfold   /   raised petals',g,[inner,pale,brass],a)
    for i in range(petals):
        d=tau*i/petals
        x=V((cos(d),sin(d),0));y=V((-sin(d),cos(d),0))
        def floret(u,v):
            k=u*2-1
            w=.268*arch(v)**.52*(.579+.577*v)*8/petals
            b=mix(.064,.84+raised,v)
            point=x*b+y*(w*k)
            z=posat(point.length)
            bell=(arch(v)**.666*(1-k*k)**.655)
            h=z+.023+bell*(.072+raised*.41)+.022*bell*abs(k)
            return (point+Z*h)*r
        petalsurface.grid(floret,12,19,0,flip=True)
        end=samples(lambda t:floret(0,t),23)[:-1]+samples(lambda t:floret(1,1-t),23)[:-1]
        lines.add([p-Z*.014*r for p in end],r*.022,0,True)
        lines.add([p+Z*.002*r for p in end],r*.011,1,True)
        if detail:
            for s in both:
                lines.add(samples(lambda t:floret(.5+s*.412,t*.824+.07)+Z*.002*r,25),lambda t:r*.005*arch(t),1)
            lines.add(samples(lambda t:floret(.5,t*.72+.11),22),lambda t:r*.005*arch(t),2)
    petalsurface.finish(thick=r*.024)
    hoop('Eightfold   /   heart',g,Z*((dome+.048)*r),r*.105,r*.027,deep,nu=32,par=a)
    orb('Eightfold   /   heart',g,Z*((dome+.068)*r),(.106*r,.106*r,.074*r),pale,24,12,par=a)
    return a

def lugs(name,g,fn,count,r,par,mt=brass,bb=None):
    B=bb or Batch(name,g,mt,par)
    for i in range(count):B.bead(fn((i+.5)/count),r)
    if bb is None:B.finish()
def collar(name,g,a,b,r,par,mt=brass,surface=gold,elaborate=False):
    a,b=V(a),V(b);d=b-a;h=d.length;M=axial(d)
    o=barrel(name,g,a,[(f*h,k*r) for f,k in [(0,.91),(.038,1.035),(.109,1.051),(.156,.951),(.201,1),(.784,1),(.842,.951),(.883,1.048),(.956,1.058),(1,.968)]],mt,par,M,seg=36,bev=.019*r)
    for t in [.126,.871]:
        hoop('Inlaid rim',g,a+d*t,r*1.036,r*.042,surface,M,36,7,par=par)
    if elaborate:
        emboss=LineSet('Karakusa   /   chased vine',g,[bronze,surface],res=1,par=par)
        def at(q,f,pad):
            return a+M@radial(q)*(r+pad)+d*f
        rolls=min(30,max(5,round(r/h*8)))
        for i in range(rolls):
            for j in [0,1]:
                ctr=lambda t:at((i+(.079+.796*t))*tau/rolls,.5+(.226*sin(t*tau+i*pi) if rolls%2==0 else .189*sin(t*tau)),r*.017*j)
                emboss.add(samples(ctr,18),lambda t:r*(.055 if not j else .033)*arch(t)**.465,j)
    return o
def flecks(name,g,fn,count,par,seed=42,md=(bronze,gold,iron),scale=1):
    rng=Random(seed)
    b=Batch(name,g,md,par)
    for i in range(count):
        x=rng.random();y=rng.random()
        u=10**rng.uniform(-3.45,-1.395)*scale;v=10**rng.uniform(-3.81,-1.912)*scale
        turn=rng.uniform(-1.46,1.46)
        def P(q):
            k=cos(q)*rng.uniform(.66,1.36);f=sin(q)*rng.uniform(.6,1.29)
            return fn(clamp(x+u*k+u*f*turn*.156),clamp(y+f*v+u*turn*k*.25))
        b.add([P(tau*k/6) for k in range(6)],[(0,1,2,3,4,5)],rng.randrange(len(md)))
    return b.finish(shade=False)
