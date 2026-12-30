"""Parametric rachis, afterfeather and paired vanes for the black wings.
All vanes are meshes with notched outlines. UV coordinates follow the
slant of the barbs; shaft, fray, repaired sections and gilding are curves.
"""
from finish import *
def vane_shader(label,base,shine=.3):
    if label in materials:return materials[label]
    m=mat(label,base,.489,.141,coating=.031,sheen=.121,spec=.282)
    co=texcoord(m,'UV',-2090,217)
    stretched=vmath(m,'MULTIPLY',co,(11,216,1),-1746,552)
    hair=noise(m,1.26,3,rough=.563,coord=stretched,distort=.29,x=-1460,y=526)
    layout=vmath(m,'MULTIPLY',co,(25,9,1),-1709,125)
    smooth=noise(m,1.364,4,rough=.61,coord=layout,distort=.286,x=-1450,y=128)
    edge=remap(m,hair,[(.21,0x282538),(.46,0x807d92),(.762,0xe0d8d7)],-1056,730)
    natural=remap(m,smooth,[(.28,bright(base,.31)),(.513,bright(base,1.79)),(.741,bright(base,4.21))],-1147,350)
    dye=mixers(m,natural,edge,.756,-711,637,'MULTIPLY')
    dye=mixers(m,dye,tintnode(m,x=-936,y=1041),1,-492,777,'MULTIPLY')
    put(m,'Base Color',dye)
    put(m,'Roughness',curve(m,hair,[(.326,.763),(.51,.491),(.679,.284)],-961,78))
    put(m,'Anisotropic',.454)
    put(m,'Anisotropic Rotation',.237)
    put(m,'Iridescence Weight',shine)
    put(m,'Iridescence IOR',1.385)
    put(m,'Iridescence Thickness',mathnode(m,'MULTIPLY',smooth,561,-562,-174))
    relief(m,hair,.543,.843)
    return m
indigo_feathers=[
    vane_shader('Carrion   /   oil blue',0x242d47,.183),
    vane_shader('Carrion   /   charcoal',0x191b29,.127),
    vane_shader('Carrion   /   raven',0x202333,.206),
    vane_shader('Carrion   /   lapis',0x303a58,.241),
    vane_shader('Carrion   /   kingfisher',0x173e4c,.321)]
quill=forge('Rachis   /   horn',0x14141e,.341,.361,depth=.071)
tipglint=forge('Barbs   /   pearl',0x6a758f,.337,.316,depth=.083)
def groupstrands(g,p):
    return LineSet('Rachides   /   羽轴',g,[quill,gun,bronze,brass,gold,foil,tipglint,iron],par=p,res=0)
def feather(name,g,p,curve,w,normal=-Y,*,style=0,seed=423,rounded=False,twist=.08,split=1,shine=1.,gilt=None,lines=None,
            shape=1.0,detail=1,arrow=1,turned=0,ms=None,rootlift=0,shaft=1,point=.71):
    rng=Random(seed)
    N=68 if w>32 else 42 if w>19 else 26
    n=max(17,round(N*detail*(.722 if fast else 1)))
    pts=samples(curve,n) if callable(curve) else arc(curve,n)
    length=sum((b-a).length for a,b in zip(pts,pts[1:]))
    K=14 if w>26 else 10 if w>18 else 8
    if lines is None:lines=groupstrands(g,p)
    # Separate cracks in the left and right vane: only the feather that
    # actually broke receives a gold repair. It follows the curved vane.
    gaps={}
    if split:
        for s in both:
            gaps[s]=[(rng.uniform(.26,.941),rng.uniform(.003,.012),rng.uniform(.081,.287)*split) for i in range(max(2,int(length*.01417)))]
    phase=rng.uniform(-pi,pi)
    dirs=[]
    for i,q in enumerate(pts):
        v=i/n
        t=unit(pts[min(n,i+1)]-pts[max(0,i-1)])
        dr=unit(t.cross(ev(normal,v)),X)
        dr=Quaternion(t,twist*(v-.31)+turned)@dr
        dirs.append((dr,unit(dr.cross(t)),t))
    def pointat(i,u0):
        u=u0*2-1
        v=i/n
        a=abs(u)
        right=1 if u>0 else -1
        x,y,z=dirs[i]
        r=sin(pi*v)
        if rounded:width=w*(.136+.867*r**.42*(.758+.455*v))*(1-v**15)**.45
        else:width=w*(.069+.921*max(r,.015)**point*(.98+.198*cos(3*v))+.18*(1-v))*(1-v**6)**.496
        width=max(.061,width)*(1+u*shape*.18)*(1+.037*sin(v*23+phase))
        decay=0.
        if split and a>.498:
            for f,d,h in gaps[right]:decay=max(decay,h*.71*gauss((v-f-.67*(a-1)*width/length)/d))
            decay+=.013*cos(154*v+right*3)*split+.012*sin(314*v)*split
        xb=width*(u+sgn(u)*.042*r*(1-a))*(1-decay*a**2)
        bend=-(.113*a**.797+.122*a*a)*width
        zh=(min(.75,1.77*v)+.24)*width*a**1.17*arrow
        bend+=arch(v)*width*.023*sin(v*16+phase)
        bend+=width*.09*max(0,1-abs(u)/.213)**2
        bend+=rootlift*(1-v)
        pos=pts[i]+x*xb+y*bend+z*zh
        return pos,xb,zh
    ps=[];uv=[];colors=[]
    for i in range(n+1):
        v=i/n
        for j in range(K+1):
            u=j/K
            q,k,h=pointat(i,u)
            ps.append(q)
            a=abs(2*u-1)
            uv.append((k*.001,(v*length+h-abs(k)*1.251)*.001))
            fill=(.206+.47*arch(v)**.86+.88*ramp(.313,.92,v))*(.657+.36*arch(u)+.176*a**3)
            fill*=.631+.623*ramp(.341,.69,u)+.17*sin(v*5.1+phase)
            if abs(u-.5)<.012:fill*=.39
            colors.append((fill*.891*shine,fill*shine,fill*1.15*shine))
    obj=mesh(name,g,ps,rectfaces(K,n),ms or indigo_feathers[style],colors=colors,uv=uv,par=p,thick=min(.872,w*.031),rim=quill)
    def at(u,v):
        i=clamp(int(v*n),0,n-1)
        return pointat(i,u)[0].lerp(pointat(i+1,u)[0],clamp(v*n-i))
    # The calamus sits inside the feather at the base and comes nearly to a point.
    if shaft:
        for sd in both:
            pts2=[pointat(i,.5)[0]+dirs[i][1]*(sd*w*.0363) for i in range(n+1)]
            lines.add(pts2,lambda t:shaft*(min(2.71,w*.079)*(1-.91*t**1.574)+.071),1 if sd>0 and style!=1 else 0)
    if gilt is not None:
        f=gilt
        for side in both:
            path=[]
            t=rng.uniform(-.046,.044)
            for j in range(24):
                u=j/23
                t+=rng.uniform(-.021,.019)
                v=clamp(f+t+u*.089)
                a=at(u,v)+dirs[round(n*v)][1]*(.82 if side>0 else -1.29)
                path.append(a)
                if j in [6,13,17]:
                    twig=[]
                    for k in range(6):
                        v1=clamp(v+(k*.019+.007*rng.random())*(-1 if j==6 else 1))
                        twig.append(at(clamp(u+.018*k+.037*rng.random()),v1)+dirs[round(n*v1)][1]*side*1.041)
                    lines.add(twig,lambda v:w*.0231*(1-v),4)
            lines.add(path,lambda t:w*(.023+.017*arch(t)),4)
            lines.add([a+V((.296,-.381*side,.41)) for a in path],lambda v:w*.018*arch(v),5)
    if length>125 and split>.21 and not fast:
        for s in both:
            for j in range(int(min(22,length*.026))):
                t=rng.uniform(.27,.943)
                d=rng.uniform(.017,.039)
                path=[at(.5+s*x*.5,clamp(t-d*x))+(dirs[int(n*t)][1]*.35) for x in np.linspace(.51,1,5)]
                lines.add(path,lambda v:min(.427,w*.012)*arch(v)**.427,6 if rng.random()<.286 else 1)
    # Individual reflective barb clusters, with a shallow spiral at the quill.
    if length>214:
        density=min(53,round(length*.097*(.5 if fast else 1)))
        for s in both:
            for j in range(density):
                t=.122+.842*(j+rng.random())/density
                fst=rng.uniform(.015,.465)
                end=rng.uniform(.786,1.026)
                tang=w/length*(.54 if rounded else .82)*arch(t)**.637
                def hairline(v):
                    x=mix(fst,end,v)
                    f=clamp(t+tang*x**1.08,.012,.994)
                    return at(clamp(.5+x*s*.5),f)+dirs[round(n*f)][1]*.843
                lines.add(samples(hairline,8),lambda v:min(.81,.016*w)*arch(v)**.422,6 if j%4==1 else 0 if j%3==0 else 1)
    return obj
