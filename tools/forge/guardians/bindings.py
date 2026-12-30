"""Silk lacings, rice-straw braid and frayed fringe. Curve based and editable."""
from finish import *
from hair import fibers
def braid(name,g,par,guide,r=6,palette=cords,*,loop=False,pitch=3.81,fy=0,seed=101,thread=True,depth=.735,plies=3,smoothcurve=True,reverse=False,twist=0):
    """Twist three or four laid cords around a soft core."""
    if callable(guide): guide=samples(guide,76,loop)
    curve=[V(q) for q in guide]
    length=sum((a-b).length for a,b in zip(curve,curve[1:]+([curve[0]] if loop else [])))
    turns=length/(r*pitch)
    n=max(14,round(turns*(11 if fast else 15)),len(curve)*2)
    if loop:turns=round(turns)
    pts=arc(curve,n,loop)
    frame=transport(pts,X if abs(unit(pts[1]-pts[0]).dot(X))<.87 else Y,loop)
    phi=0
    if loop:phi=atan2(frame[0][0].dot(frame[-1][1]),frame[0][0].dot(frame[-1][0]))
    coil=LineSet(name,g,palette,res=1 if r>=6 else 0,par=par)
    coil.add(pts,r*depth,0,loop)
    rng=Random(seed)
    def strand(j,hh,add,amount):
        path=[]
        for i,(p,(u,v,t)) in enumerate(zip(pts,frame)):
            q=i/n
            a=(q*(tau*turns*(-1 if reverse else 1)+phi)+tau*j/plies+twist)
            b=hh-q*tau*turns*1.94
            d=r*(.587+cos(b)*add)
            path.append(p+u*(d*cos(a)-r*add*sin(b)*sin(a))+v*(d*sin(a)+r*add*sin(b)*cos(a)))
        return path
    for k in range(plies):
        shade=[1,2,3,1,2,3][k%6]
        coil.add(strand(k,0,0,0),r*(.475 if plies==3 else .412),shade,loop)
        if thread and not fast:
            for j in range(2 if r>=8 else 1):
                line=[]
                for i,(p,(u,v,t)) in enumerate(zip(pts,frame)):
                    q=i/n;a=q*(tau*turns*(-1 if reverse else 1)+phi)+tau*k/plies+twist-.184+j*.228
                    line.append(p+(u*cos(a)+v*sin(a))*(r*1.039))
                coil.add(line,r*(.055 if j else .082),5 if k==1 and j==1 else (3 if k==1 else 1),loop)
    if fy:
        nstrand=round(fy*(2 if fast else 4)*r)
        arr=[];rad=[]
        for j in range(nstrand):
            arr.append(strand(j%plies,rng.uniform(0,tau),rng.uniform(.47,.518),0))
            rad.append(np.full(len(pts),rng.uniform(.07,.174)))
        if arr:fibers(name+'   /   loose straw',g,np.array(arr),np.array(rad),palette[2],par)
    return coil.o

def fringe(name,g,par,base,h,r,palette=cords,*,drift=O,seed=31,count=76,thimble=False):
    c=V(base)
    a=joint(name,g,c,par=par,size=r)
    lines=LineSet(name+'   /   silk warp',g,palette,res=0,par=a)
    rng=Random(seed)
    n=max(8,int(h/10))
    def pos(t):
        return -Z*(h*t)+drift*(t**1.64)+X*(.107*r*sin(t*pi))
    for j in range(count):
        f=(j/count)**.463;t0=j*2.39996323
        fl=rng.uniform(.849,1.073)
        dx=rng.uniform(-.28,.28);dy=rng.uniform(-.26,.26)
        def strand(t):
            cf=.422+.7*(t**.768)-.19*gauss((t-.211)/.072)
            a=t0+.16*sin(t*4.31+t0)+.08*sin(14*t+t0)
            off=radial(a)*f*cf*r+(X*dx+Y*dy)*r*(t**3)
            return pos(t*fl)+off
        lines.add(samples(strand,n),lambda t:r*(.134-.102*t**5),(0,1,2,3,4,1,2,1,0,3,1,1,2,2,2,5)[j%16])
    head=pos(.094)
    orb('Bouquet   /   head',g,head,(r*.568,r*.55,r*.781),palette[0],16,12,par=a)
    for i in range(6):
        d=radial(i*tau/6)
        lines.add(smooth([Z*(.01*h),head+d*r*.53,pos(.176)+d*r*.44,pos(.234)+d*.291*r],12),r*.159,2 if i%2 else 3)
    for j in range(4):
        hoop('Tassel   /   tie',g,pos(.209)+Z*((j-1.5)*r*.137),.511*r,.147*r,gold if thimble and j in (1,2) else palette[j%4],nu=17,nv=6,par=a)
    return a

def bow(name,g,par,pos,scale=1,M=I,tails=True,wind=O,palette=cords):
    a=joint(name,g,V(pos),M,par)
    a.scale=(scale,)*3
    for s in both:
        path=[(2,5,4),(s*28,-8,14),(s*62,-2,3),(s*78,-3,-25),(s*54,-9,-29),(s*21,-14,-16),(s*9,-23,1)]
        braid('Bow   |   结耳'+side(s),g,a,path,7.532,palette,pitch=4.3)
        if tails:
            length=102-11*s
            path=[(0,-1,-7),(s*15,-7,-22),(s*31,-18,-36),(s*37,-28,-68),V((s*39,-36,-length))+wind]
            braid('Bow   |   尾绳'+side(s),g,a,path,6.36,palette)
            fringe('Bow   |   尾穗'+side(s),g,a,path[-1],114+4*s,20,palette,drift=wind+X*4*s,seed=126+12*s)
    for j in range(3):
        path=[(0,8,2),(j*10-18,-4,18),(j*10-12,-24,10),(j*10-6,-29,-6),(j*10+2,-8,-17)]
        braid('Bow   |   束结',g,a,path,6.05,palette)
    return a
def crossed(name,g,par,fn,r=7,palette=cords,loops=2):
    """Girdle windings. fn(angle, height, lift) follows a changing waist section."""
    for j in range(loops):
        for s in both:
            def pt(q):
                a=q*tau
                d=11.4*s*sin(a*2.1+j*3.54)+r*1.61*j-1.12*r
                return fn(a,d,r*1.14+r*j*.61+cos(a*2.3+s*2)*.55*r)
            braid(name+str(j)+side(s),g,par,pt,r,palette,loop=True,pitch=5.46,thread=r>5.2)
