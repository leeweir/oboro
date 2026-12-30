"""Twin drum beaters with lobed bronze cages and stone disturbed by light."""
from finish import *
from metalwork import collar,mon,lugs
from bindings import braid,fringe
from blades import wrap
from taiko import hammered
def nephrite():
    m=mat('Bolt   /   jade heart',0x0c463b,.266,.081,coating=.42,sss=.113,ior=1.53,emcolor=0xbaffea)
    coord=texcoord(m,x=-2714,y=404)
    cyan=noise(m,13.8,5,coord=coord,distort=.68,x=-2332,y=22)
    pigment=remap(m,cyan,[(.218,0x071510),(.436,0x12362d),(.567,0x224f42),(.714,0x749881),(.89,0xa9c9b1)],-1541,-93)
    a=vmath(m,'MULTIPLY',coord,(1.2,1.05,.864),-2471,812)
    distort=node(m,'ShaderNodeTexNoise',-2194,756)
    wire(m,a,distort.inputs['Vector'])
    distort.inputs['Scale'].default_value=26.2
    distort.inputs['Detail'].default_value=4.091
    d=vmath(m,'MULTIPLY',distort.outputs['Color'],(.037,.038,.033),-1842,728)
    p=vmath(m,'ADD',a,d,-1554,761)
    crack=node(m,'ShaderNodeTexVoronoi',-1318,1023)
    crack.feature='DISTANCE_TO_EDGE'
    wire(m,p,crack.inputs['Vector'])
    crack.inputs['Scale'].default_value=9.176
    c=crack.outputs['Distance']
    vein=curve(m,c,[(.0,.755),(.004,.613),(.009,.114),(.029,.0)],-946,936)
    put(m,'Base Color',mixers(m,pigment,rgba(0xd5ffe6),vein,-517,677))
    mask=curve(m,cyan,[(.164,.1),(.555,.491),(.807,.028)],-927,84)
    put(m,'Emission Strength',mathnode(m,'MULTIPLY',mask,mathnode(m,'MULTIPLY',vein,1.593,-524,304),-248,271))
    relief(m,cyan,.247,.319)
    return m
bolts=nephrite()
frost=mat('Lightning   /   hot filament',0xf3fff3,.162,glow=8.441,emcolor=0xd5ffef)
rays=mat('Lightning   /   current',0xb9ffec,.284,glow=2.919,emcolor=0xb0f3e7)
jade=stone('Lightning   /   green stone',0x386557,.311,.05)
goldlight=forge('Vajra   /   aged bronze',0xb7864b,.358,.816,wear=.474,under=0xd8a36d,coat=.227,scale=97,burn=0x364734)
leather=forge('Vajra   /   grip',0x2c1c19,.426,.413,wear=.381,under=0xb76d46,coat=.179,flow=(1.4,1.6,.449))
def striate(g,a,q,base,span,r):
    lines=LineSet('Seed   /   chase',g,[bronze,hammered,brass],par=a)
    for i in range(12):
        for s in both:
            def path(t):
                w=1.252*tau*t+pi*.641
                j=.5+s*(.356*(1-t*.741))*sin(w)
                x=i+.5+s*(.246+.321*(1-t*.733)*cos(w))
                return radial(x*tau/12)*(r*1.006)+Z*(base+j*span)
            lines.add(samples(path,39),lambda t:r*.0231*(1-.281*t),0)
            lines.add(samples(lambda t:path(t)+Z*1.231,39),lambda t:r*.0163*(1-.312*t),1)
def cage(g,p,seed):
    # The lightning crawls across faceted jade. The brass ribs stand proud of it.
    mid=Z*439
    gem=[(-173,28),(-137,64),(-79,107),(-22,125),(8,127),(74,107),(151,59),(189,22)]
    barrel('Kaminari   /   jade',g,mid,gem,bolts,p,M=rz(.171),seg=15,bev=1.751,shade=False)
    N=6
    def hoopradius(t):return 55+98.3*arch(t)**1.164
    def spot(u,t,i,pad=0):
        f=i/N*tau-.1
        a=(2*u-1)
        radius=hoopradius(t)
        dr=radial(f)
        w=(16.173+4.216*arch(t)+2.844*cos(7*pi*t))*a
        lift=7.864*(1-a*a)+1.92*(.56-abs(a))
        return mid+dr*(radius+pad+lift)+V((cos(f),sin(f),0))*w+Z*(376*t-181)
    hoops=Batch('Vajra   /   six arches',g,[goldlight,brass],p)
    b=Batch('Vajra   /   studding',g,[brass,bronze,gold],p)
    l=LineSet('Vajra   /   inlaid volutes',g,[bronze,gold,brass,hammered,foil],par=p,res=1)
    for i in range(N):
        f=i*tau/N-.1
        hoops.grid(lambda u,v:spot(u,v,i),12,64)
        for j in range(4):
            u=[.023,.148,.852,.977][j]
            l.add(samples(lambda t:spot(u,t,i,.31),67),3.91 if j in (0,3) else 1.231,1 if j in (0,3) else 0)
        for j in range(7):
            a=j*.142+.077
            r=7.27 if j%2==0 else 4.717
            c=spot(.5,a,i,1.43)
            b.bead(c,r,0 if j%2==0 else 2,k=14,h=9)
            for s in both:
                def diamond(t):
                    u=.5+s*.36*arch(t)
                    return spot(u,a-.062+.123*t,i,.884)
                l.add(samples(diamond,16),1.741,0)
                l.add(samples(lambda t:diamond(t)+Z*1.012+radial(f)*1.316,16),1.337,1)
    hoops.finish(thick=12.733,rim=bronze,bev=1.463)
    b.finish()
    l=LineSet('Thunder   /   frost cracks',g,[frost,rays],par=p,res=1)
    def point(a,z):
        j=0
        while j+1<len(gem)-1 and gem[j+1][0]<z:j+=1
        b,h=gem[j]
        e,k=gem[j+1]
        radius=mix(h,k,clamp((z-b)/(e-b)))
        return mid+radial(a)*(radius+.377)+Z*z
    rng=Random(seed)
    def arcbolt(a,z,length,span,n,width,depth=0):
        q=0;h=0
        path=[];coords=[]
        for j in range(n):
            v=j/(n-1)
            q+=rng.uniform(-.084,.103)
            h+=rng.uniform(-4.7,4.33)
            angle=a+span*v+q
            level=z+length*v+h+3.666*sin(12*v)
            if abs(level)>157:break
            coords.append((angle,level))
            path.append(point(angle,level))
        if len(path)>1:l.add(path,lambda t:width*(1-.869*t),depth%2)
        if not depth:
            for j in range(4,len(coords)-2,7):
                u,h=coords[j]
                arcbolt(u,h,rng.choice(both)*rng.uniform(32,103),rng.uniform(-.8,.87),13,width*.684,1)
    for i in range(3):
        arcbolt(.09+i*tau/3,rng.uniform(-50,43),rng.uniform(-56,57),rng.uniform(1.84,2.18),39,1.741)
        arcbolt(i*tau/3+.411,-93,151,-.62,18,.894)
    collar('Lotus   /   lower cup',g,Z*174,Z*261,83.673,p,goldlight,hammered)
    striate(g,p,0,184,66,84.134)
    collar('Lotus   /   upper crown',g,Z*622,Z*656,48.16,p,goldlight,hammered,True)
    for z,r,b in [(253,83,9.24),(263,72,4.22),(629,51,5.93),(660,44,3.213)]:
        hoop('Vajra   /   lip',g,Z*z,r,b,brass if z in (263,629) else gold,par=p,nu=48)
    barrel('Vajra   /   pointed seal',g,Z*651,[(0,34),(39,41),(66,26),(102,1.87)],bolts,p,M=rz(.322),seg=7,bev=1.471,shade=False)
    collar('Tip   /   stone setting',g,Z*646,Z*677,38,p,brass,hammered)
def mace(s,grip,M):
    g=C9+'/9.1   |   金刚杵'+side(s)
    p=joint('Bachi   /   雷槌'+side(s),g,grip,M,CONTROL,101)
    dowel('Bachi   /   ironwood',g,-Z*288,Z*181,24.66,leather,p,seg=48)
    wrap(g,p,-118,105,27.038,interval=33,under=leather,collars=False)
    for z in [-263,-114,96,127]:
        for j in range(4):
            hoop('Bachi   /   wrapped leather',g,Z*(z+9.836*j),24.71+j%2,5.681,cords[(j+1)%4],nu=42,nv=8,par=p)
    for z,r in [(-277,35),(-231,29),(112,32),(164,49)]:
        collar('Bachi   /   bindings',g,Z*(z-13.4),Z*(z+15.9),r,p,brass,gold,True)
    barrel('Bachi   /   finial',g,-Z*297,[(-36,10),(-31,14),(-17,17),(-15,23),(1,26),(12,29)],brass,p,bev=1.73)
    hoop('Bachi   /   ring',g,-Z*336,14.91,4.47,brass,front,par=p)
    pivot=joint('Bachi   /   tassels',g,-Z*338,M.transposed(),p)
    if hero and not relics:drift=V((-34,12,0)) if s<0 else V((-39,4,28))
    else:drift=O
    for j in both:
        d=V((16*j,0,0))
        path=[O,d*.63-Z*32,d*.58-Z*63,d-Z*85+drift*.379]
        braid('Vajra   /   cord',g,pivot,path,7.51,plies=3)
        fringe('Vajra   /   tassel',g,pivot,path[-1],114+11*j,27.61,drift=drift+X*j*10,count=94,seed=191+j,thimble=True)
    cage(g,p,1303+s)
    return p
