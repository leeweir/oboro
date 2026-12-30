"""Hand fans, moon ring, and the shard armor.
Closed facet volumes and a network of scored ice membranes, no sprites.
"""
from studio import *
from surfaces import *
from relics import cells
from cord import *
I='09  |  Glaciers • 氷'
R=I+'/03   |   Sixfold moon'
glass=mat('Ice   |   cold edge',0xc7daef,.203,.24,coating=.17,glow=.31,emcolor=0xa6c6f5)
fizz=mat('Ice   |   microfracture',0xceddf4,.279,.186,glow=.21)
shine=mat('Ice   |   diamond',0xf3fbff,.158,.22,glow=.617)
glow=mat('Ice   |   heart of frost',0xf2fcff,.165,.12,glow=1.56)
def frost():
    key='Winter   |   lake ice'
    if key in materials:return materials[key]
    m=mat(key,0x849abd,.29,.218,coating=.324,ior=1.329)
    c=cells(m,69,-1177,571,dist=.19)
    s=cells(m,143,-1130,88,dist=.272)
    n=noise(m,23.52,6,rough=.61,x=-1032,y=982,distort=.52)
    veil=remap(m,n,[(.13,0x1e2f49),(.46,0x34435f),(.589,0x677c9c),(.803,0xdde8fb)],-730,966)
    k=remap(m,c,[(0,.94),(.006,.78),(.021,.19),(.043,0)],-692,548,False)
    thin=remap(m,s,[(0,.46),(.014,0)],-699,184,False)
    a=mathnode(m,'MAXIMUM',k,thin,-353,515)
    detail=mixers(m,veil,rgba(0xd2e0f4),a,x=-304,y=836)
    rim=tintnode(m,x=-701,y=1301)
    color=mixers(m,detail,rim,.35,x=-69,y=718,blend='MULTIPLY')
    put(m,'Base Color',color)
    put(m,'Transmission Weight',.174)
    put(m,'Emission Color',color);put(m,'Emission Strength',.319)
    relief(m,a,.31,.26,x=-221,y=-21)
    return m
def gems():
    key='Crystal   |   glacier'
    if key+' 1' in materials:return [materials[key+' '+str(i)] for i in range(6)]
    materials2=[]
    for j,col in enumerate((0xa8b8cc,0x788398,0x99a6b8,0xd3deec,0x59647e,0xe0eafa)):
        m=mat(key+' '+str(j),col,.239,.177,coating=.218,ior=1.31)
        n=noise(m,110,4,x=-1038,y=-186)
        micro=remap(m,n,[(.22,bright(col,.54)),(.75,bright(col,1.61))],-681,257)
        score=cells(m,105, x=-1225,y=774,dist=.17)
        veins=remap(m,score,[(0,.65),(.009,.45),(.024,.07),(.048,0)],-730,782,False)
        put(m,'Base Color',mixers(m,micro,rgba(0xf0f5ff),veins,x=-195,y=643))
        put(m,'Transmission Weight',.348)
        put(m,'Emission Color',rgba(col));put(m,'Emission Strength',.118)
        relief(m,n,.12,.044)
        materials2.append(m)
    return materials2
def shard(name,g,a,b,w,h,par,side_normal=-Y,ratio=.295,edge=.56,bias=0,seed=0):
    # Kite cut. A tilted table and unequal pavilion facets avoid a flat sprite read.
    a=V(a);b=V(b)
    d=unit(b-a)
    x=unit(d.cross(side_normal))
    n=unit(x.cross(d))
    c=a.lerp(b,ratio)
    p=c+x*(w*bias)
    i=p+n*h
    j=p-n*h*.78
    l=c-x*w;r=c+x*w
    # The scoring line is offset slightly, producing a split reflection on each facet.
    k=c.lerp(b,.37)+n*h*.71+x*(.163*w+bias*w*.615)
    ps=[a,l,b,r,i,j,k]
    fs=[(0,1,4),(1,6,4),(1,2,6),(6,2,3),(6,3,4),(4,3,0),(0,5,1),(1,5,2),(2,5,3),(3,5,0)]
    indices=[1,2,4,0,2,3,0,3,2,4]
    if seed%3==1:indices=[2,0,3,1,4,2,1,2,0,1]
    if seed%3==2:indices=[1,2,0,4,1,0,3,1,2,0]
    ob=mesh(name,g,ps,fs,gems(),par=par,idx=indices,shade=False,flip=True)
    line=LineSet(name+'   |   facets',g,[glass,fizz,shine],par=par)
    line.add([a,l,b,r],edge*.78,0,True)
    line.add([l,i,r],[edge*.45,edge*.71,edge*.48],1)
    line.add([a,i,k,b],[edge*.52,edge*.76,edge*.38,edge*.24],2)
    line.add([l,k,r],edge*.255,1)
    line.add([b,j,a],edge*.515,0)
    # two tiny air inclusions below the tip
    line.add([r.lerp(a,.44),i.lerp(a,.38),l.lerp(a,.29)],edge*.26,1)
    return ob
def trim_ice(g,path,par,seed,m=.84):
    rng=random.Random(seed)
    needles=LineSet('Frozen lip',g,[shine,fizz,glass],res=0,par=par)
    needles.add(path,[m*rng.uniform(.61,1.23) for p in path],0)
    for i in range(2,len(path)-2,3):
        p=path[i]
        v=V((rng.uniform(-1.4,1.4),rng.uniform(-.43,.07),rng.uniform(-2.,2.8)))*m
        needles.add([p,p+v*.8,p+v*1.3],[m*.72,m*.41,m*.02],i%3)
    return needles.o
def fan(q,s):
    big=s<0
    g=I+('/01   |   Fuyugumo   •   XIV' if big else '/02   |   Shigure   •   VII')
    N=14 if big else 7
    radius=305 if big else 207
    arc=radians(165.2 if big else 90.6)
    hand=q.grips[s]
    pivot=hand.origin+hand.M@hand.hub
    if big:
        M=ry(radians(10.3))@rx(-.194)@rz(.102)
    else:
        M=ry(radians(161.2))@rx(.27)@rz(-.11)
    a=q.socket('Pivot'+side(s),pivot,M)
    a['Spokes']=N
    a['Open angle (deg)']=degrees(arc)
    rng=random.Random(273+s)
    def spoke(i):return -arc/2+arc*i/(N-1)
    def cone(i,r):
        b=spoke(i)
        return V((sin(b)*r,3.95+((i-(N-1)*.5)/(N-1))*min(18,.091*r+12.76)+.000213*r*r,cos(b)*r))
    # Hinged hand-hold in the palm
    start=hand.M@(hand.butt-hand.hub)
    start=M.transposed()@start
    axis=unit(-start)
    end=axis*22
    Handle=Z.rotation_difference(axis).to_matrix()
    prof('Pivot   |   grip',g,start,[(-2,10),(2,13),(7,13.2),(8,11.75),(36,12.5),(47,12.6),(52,13),(start.length,15.2),(start.length+9,12.6)],iron,44,M=Handle,par=a,bev=.52)
    for k in [5,8,15,22,29,36,43,50,57,64,71,78,85]:
        hoop('Grip   |   binding',g,start+axis*k,12.81,1.37,pewter if k==5 else iron,Handle,nu=32,nv=9,par=a)
    hub=rx(pi*.5)
    prof('Fan hub',g,O,[(-12,18),(-9,21.3),(3,22.2),(10,18),(13,13.4)],iron,54,M=hub,par=a,bev=.907)
    for j in [-1,1]:
        prof('Bearing cover',g,-Y*j*13,[(0,10),(1,9),(2.3,7)],silver,34,M=rx(j*pi*.5),par=a)
        hoop('Fan hub   |   leaf',g,-Y*j*14,8.4,.736,white,hub,nu=32,nv=8,par=a)
        orb('Fan hub   |   pin',g,-Y*j*15,(6.83,2.16,6.83),pewter,32,14,par=a)
    low=radius*(.376 if big else .411)
    high=radius-(47 if big else 42)
    for i in range(N):
        ang=spoke(i);t=ry(ang)
        d=t@Z
        def sh(r):return cone(i,r)
        guide=[sh(x) for x in np.linspace(9,high+4,28)]
        width=4.25 if big else 3.53
        stroke('Rib  %02d'%(i+1),g,guide,lambda u:width*(.882+.241*u),iron if i in (0,N-1) else blued,par=a,res=2)
        for j in [-1,1]:
            edge=[p+t@X*(j*width*.726)-Y*width*.58 for p in guide]
            stroke('Rib  %02d   |   silver inlay'%(i+1),g,edge,.658 if big else .516,silver,par=a)
        if i==0 or i==N-1:
            stroke('Guard   |   tracing',g,[v-Y*width for v in guide],.69,pewter,par=a)
        ferrule('Root collar',g,sh(low),width*1.128,par=a,M=t)
        ferrule('Tip collar',g,sh(high),width*1.27,par=a,M=t)
        for rad in (low-6,high):
            orb('Pin',g,sh(rad)-Y*width*1.29,1.87,white,12,8,par=a)
        tip=sh(radius)-Y*.737
        shard('Ice lance   |   %02d'%(i+1),g,sh(high+3.74),tip,9.65 if big else 7.91,7.5 if big else 6.6,a,ratio=.28,edge=.774,bias=.09,seed=i)
        if i==N-1:continue
        def outer(u):
            return high-.46-5.51*sin(pi*u)**2+1.61*sin(18*u+i*5)+1.14*cos(31*u+3*i)+.7*sin(69*u+.4*i)
        def cut(u,v):
            r=mix(low-1.71*sin(pi*u)+.97*cos(14*u+i),outer(u),v)
            p=cone(i,r).lerp(cone(i+1,r),u)
            p.y+=(4.73 if i%2 else -4.73)*(1-abs(u*2-1))*v+.847*sin(u*11+v*6)*sin(u*pi)
            return p
        def wash(u,v,p):
            t=clamp(.42+.45*v+.2*sin(4*v+2*u))
            return tint(0x586888,0xe7efff,t)
        grid('Frost leaf   %02d'%(i+1),g,cut,28,24,frost(),paint=wash,thick=1.85,par=a)
        trim_ice(g,[cut(k/36,1) for k in range(37)],a,43+i,.991 if big else .787)
        # Trace a few discrete cracks through the folded ice
        scoring=LineSet('Vein   %02d'%(i+1),g,[fizz,glass],par=a)
        for j in range(2):
            u=rng.uniform(.12,.85)
            pth=[]
            v=rng.uniform(.3,.96)
            for l in range(9):
                x=clamp(u+rng.uniform(-.082,.081)+.057*sin(l*1.55))
                pth.append(cut(x,clamp(v-l*.057))-Y*.256)
            scoring.add(pth,lambda t:(.086+.26*sin(pi*t))*(1-.52*t),j)
    for j in [-1,1]:
        k=(N-1 if j>0 else 0)
        for i in range(5 if big else 7):
            f=rng.uniform(.29,.96)
            r=mix(low,high,f)
            t=cone(k,r)+ry(spoke(k))@X*j*3.25
            v=M.transposed()@V((rng.uniform(-1,1),0,-rng.uniform(4.2,16.1)))
            line=LineSet('Rime drop',g,[glass,fizz],par=a,res=1)
            line.add([t,t+.28*v,t+.73*v,t+v],[2.44,1.7,1.02,.06],i%2)
    phase('Fan',N,tuple(round(v,2) for v in pivot))
    return a


def halo(q):
    ring=q.socket('Sixfold   |   flying mount',(17,302,1662),rx(-.114)@rz(.057))
    r=239
    ring['Crystals']=6
    # Triple-profile silver annulus polished at both edges.
    for i,(rad,y,w,m) in enumerate(((r,0,4.51,pewter),(r-3.32,-1.71,1.6,silver),(r+2.88,-2.41,1.38,white),(r+1.14,-4,.656,pewter))):
        hoop('Moon   |   wire %02d'%i,R,Y*y,rad,w,m,rx(pi*.5),nu=230,nv=11,par=ring)
    def radial(a):return X*sin(a)+Z*cos(a)
    seed=random.Random(881)
    for j in range(6):
        angle=j*tau/6
        tip=radial(angle)
        c=tip*r
        shard('Lunar crystal   |   %02d'%(j+1),R,c-tip*29-Y*6,c+tip*52-Y*6,14.73,13.7,ring,ratio=.42,edge=.96,bias=.017,seed=j)
        for u in (-1,1):
            a=angle+u*.076
            v=radial(a)
            m=ry(a+pi/2)
            ferrule('Claw',R,v*r,4.97,ring,m)
            orb('Claw   |   bead',R,v*r-Y*4.83,2.18,gold,12,8,par=ring)
    needles=LineSet('Needle frost',R,[shine,glass,fizz],par=ring)
    for i in range(588):
        t=seed.uniform(0,tau)
        d=radial(t);f=d.cross(Y)
        p=d*(r+seed.choice((1,1,1,-1))*seed.uniform(2.6,4.27))+Y*seed.uniform(-1.78,1.67)
        w=seed.uniform(.52,1.68)
        v=unit(d*seed.uniform(.25,1.5)+f*seed.uniform(-.86,.86)-Y*.4)
        h=w*(1.24+seed.random()**4*3.77)
        needles.add([p,p+v*h*.45,p+v*h],[w*.71,w,.036],seed.randrange(3))
    phase('Sixfold')
def plates(q):
    g=I+'/04   |   Shoulder blossoms'
    a=parent(empty('Pauldron   |   left socket',g,(0,0,0),size=25),q.body)
    # Successive front, top and rear plates along the deltoid.
    # The long lower row sits behind the short blades, like overlapping scales.
    spec=[
        ((151,-49,1458),(245,-43,1310),38,15,(.27,-1,.1),.433),
        ((188,1,1462),(278,51,1325),54,16,(1,.15,.2),.449),
        ((144,59,1461),(214,101,1355),40,16,(.25,1,.23),.456),
        ((144,-54,1468),(182,-79,1352),28,13,(0,-1,.2),.534),
        ((137,-59,1488),(263,-57,1365),45,20,(.19,-1,.26),.418),
        ((166,-11,1498),(263,62,1376),54,22,(.77,-.12,.63),.437),
        ((143,50,1496),(216,109,1410),45,15,(.126,1,.32),.536),
        ((119,-44,1498),(154,-90,1401),35,18,(.12,-1,.24),.484),
        ((118,-54,1500),(254,-68,1418),43,21,(.27,-1,.45),.446),
        ((119,-25,1513),(244,35,1456),49,21,(.31,.12,1),.424),
        ((107,10,1515),(188,100,1461),45,18,(.24,.6,.78),.554),
        ((166,-48,1473),(103,-35,1549),27,17,(.2,-1,.2),.414),
        ((141,-28,1483),(181,-24,1538),21,17,(0,-1,.41),.396),
        ((113,-67,1503),(212,-91,1481),23,14,(.2,-1,.6),.23),
        ((159,27,1492),(211,41,1526),22,13,(.31,.16,1),.321)
    ]
    rng=random.Random(283)
    for i,(p0,p1,w,h,normal,r) in enumerate(spec):
        p0=V(p0);p1=V(p1)
        if q.hero:
            p0.x-=7;p1.x-=12
            p0.y-=12;p1.y-=23
        k=unit(p1-p0)
        tangent=unit(k.cross(V(normal)))
        n=tangent.cross(k)
        c=p0.lerp(p1,r)
        bias=rng.uniform(-.2,.22)
        apex=c+n*h+tangent*(w*bias)
        l=c+tangent*w;rl=c-tangent*w
        shard('Shoulder   |   scale %02d'%(i+1),g,p0,p1,w,h,a,V(normal),ratio=r,edge=.84,bias=bias,seed=i)
        trace=LineSet('Scale   |   internal fracture',g,[fizz,glass,shine],par=a)
        for j in range(14):
            P=rng.choice((l,rl));Q=rng.choice((p0,p1))
            b=rng.uniform(.23,.83)
            f=Q.lerp(P,b)
            d=Q.lerp(P,clamp(b+rng.uniform(-.27,.27)))
            v=f.lerp(apex,rng.uniform(.02,.68))
            end=d.lerp(apex,rng.uniform(.26,.89))
            mid=v.lerp(end,rng.uniform(.37,.63))
            mid=mid.lerp(P,rng.uniform(.014,.078))
            trace.add([v+n*.24,mid+n*.34,end+n*.148],[.081,.413,.024],j%2)
        if i%3==1:
            for j in range(7):
                p=l.lerp(p1,rng.uniform(.15,.87))
                trace.add([p,p-Z*4,p-Z*rng.uniform(4.51,11.2)],[1.97,.971,.01],1)
        if i%2==0:
            orb('Scale   |   frozen bead',g,apex,1.52,shine,12,8,par=a)
    phase('Crystal shoulder')
