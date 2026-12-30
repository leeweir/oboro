"""Autumn approach to the moon gate. The rain, gate, reflections, trees and
lightning are three-dimensional parts of the project and work without backplates."""
from finish import *
from lighting import bar
from shrine import block,Cloud,point
from metalwork import collar
from bindings import braid
SET='80  •  The rainy court   |   雨夜'
WATER=SET+'/80.1   |   石潭'
MOUNT=SET+'/80.2   |   山门'
LAMPS=SET+'/80.3   |   石灯'
WOOD=SET+'/80.4   |   杉林'
SKY=SET+'/80.5   |   层云'
ATM=SET+'/80.6   |   雨丝'
ROAD=SET+'/80.7   |   山道'
LEAF=SET+'/80.8   |   红叶'
def basalt(name,c,scale=3,rough=.541,emit=.145,r=1.94,brightest=1.53):
    m=mat(name,c,rough,spec=.335,glow=emit,emcolor=c)
    a=noise(m,scale,5,rough=.621,distort=.46)
    put(m,'Base Color',remap(m,a,[(.214,bright(c,.244)),(.551,bright(c,.81)),(.783,bright(c,brightest))],-423,488))
    relief(m,a,.48,r)
    return m
bas=basalt('Rain   /   basalt',0x233034,19,.467,emit=.137,r=6.38)
stone=basalt('Rain   /   slate',0x4b5360,9,emit=.17)
slate=basalt('Rain   /   wet tile',0x202631,16,.482,.123,5)
mos=basalt('Rain   /   moss',0x3c4221,29,.721,.122,6)
trunk=basalt('Rain   /   cedars',0x192233,7,.636,.42)
shrub=basalt('Rain   /   foliage',0x223342,6,.691,.325)
redwood=basalt('Rain   /   red torii',0x942f21,12,.406,.261)
cedar=basalt('Rain   /   dark wood',0x211821,8,.523,.138)
paper=basalt('Rain   /   paper',0xb0ab97,41,.615,.218)
def granite(g,c,r,mt,rng,par=None):
    dr=[rng.uniform(-.241,.241) for _ in range(5)]
    def shape(u,v):
        a=u*tau;b=(v-.5)*pi
        q=cos(b)
        t=.93+dr[0]*sin(3*a+1.11*b)+dr[1]*cos(6*a-b)+.114*cos(2.4*b+4*a)+.077*sin(13*a+3*b)
        t+=.057*cos(19*a-17*b)+.037*cos(38*a+41*b)
        return V(c)+V((r[0]*sin(a)*t*pwr(q,.652),r[1]*cos(a)*t*pwr(q,.68),r[2]*pwr(sin(b),.754)*(1+q*(.169*sin(4*a+3*b)+dr[2]*cos(3*a)+.047*sin(19*a-15*b)))))
    return grid('Outcrop',g,shape,46,22,mt,wrap=True,flip=True,par=par,n=1)
def glowbox(name,g,pos,r,mt,par):
    ob=box(name,g,pos,r,mt,par,bev=3.21)
    ob.visible_diffuse=False
    return ob
def lantern(idx,foot,k,turn=0):
    p=empty('Ishidōrō   %02d'%idx,LAMPS,foot,rz(turn),61);p.scale=(k,)*3
    rng=Random(339+idx)
    g=LAMPS
    profile=[(0,189),(51,193),(66,175),(86,125),(108,132),(153,92),(211,71),(418,78),(481,84),(526,112),(580,158),(597,172),(609,180),(634,149)]
    prof('Ishidōrō   /   pillar',g,O,profile,bas,8,M=rz(pi/8),par=p,shade=False,bev=6)
    block('Lamp   /   base',g,(0,0,645),(314,314,37),stone,6,par=p)
    block('Lamp   /   lintel',g,(0,0,883),(298,298,32),stone,5,par=p)
    bulb=mat('Fire   /   wick',0xffc16c,.38,glow=14.8,emcolor=0xffa54a)
    light=mat('Fire   /   mulberry',0xffb055,.641,glow=3.91,emcolor=0xff933a)
    if role=='Sakuya':
        put(light,'Emission Strength',2.14)
        put(bulb,'Emission Strength',6.1)
    glowbox('Lamp   /   paper',g,(0,0,761),(86,86,99),light,p)
    for j in both:
        for h in both:block('Lamp   /   post',g,(j*122,h*122,765),(42,42,211),bas,4,par=p)
        glowbox('Lamp   /   candle',g,(0,j*88,753),(27,12,67),bulb,p)
        for a in (-57,0,57):
            for q in (False,True):
                t=[a,102*j,766];dim=[9,8,211]
                if q:t.reverse();t[0],t[2]=a,766;t[0],t[1]=t[1],t[0]
                block('Lamp   /   iron grate',g,t,dim,cedar,1,par=p)
                if a:
                    block('Lamp   /   grate',g,(101*j,0,764+a) if q else (0,101*j,764+a),(10,231,7) if q else (231,10,7),cedar,1,par=p)
    prof('Lamp   /   kasagata',g,O,[(884,163),(903,220),(932,278),(955,285),(948+13,222),(948,204),(1002,100),(1035,56)],slate,8,M=rz(pi/8),par=p,shade=False,bev=4)
    prof('Lamp   /   bud',g,O,[(1026,53),(1051,62),(1066,34),(1094,59),(1127,51),(1161,16),(1194,2)],stone,12,par=p)
    for i in range(5):
        a=rng.random()*tau
        orb('Lamp   /   moss',g,(181*cos(a),181*sin(a),966),(rng.uniform(48,85),rng.uniform(36,74),rng.uniform(10,19)),mos,11,6,par=p)
    point('Lantern glow',g,6.06*k*k,V(foot)+rz(turn)@V((0,-194,738))*k,0xff9538,123*k)
    return p
def torii(pos,M,scale):
    p=empty('Torii   /   入山',MOUNT,pos,M,193);p.scale=(scale,)*3;g=MOUNT
    for s in both:
        prof('Post',g,(s*1126,0,0),[(0,139),(115,145),(144,120),(788,111),(2311,91)],redwood,22,M=ry(-s*.047),par=p)
        prof('Socket',g,(s*1126,0,0),[(0,178),(138,159),(470,121),(478,124)],slate,20,M=ry(-s*.047),par=p)
        prof('Capital',g,(s*1020,0,2082),[(0,122),(81,151),(101,155)],slate,16,par=p)
    block('Lintel',g,(0,0,1762),(2954,145,138),redwood,9,par=p)
    block('Gakuzuka',g,(0,0,1999),(231,154,378),redwood,9,par=p)
    block('Plaque',g,(0,-104,1998),(262,51,385),slate,9,par=p)
    for i,(z,half,width,h,m) in enumerate([(2245,1670,234,132,redwood),(2345,1836,351,129,slate),(2416,1847,379,50,cedar)]):
        ctrl=[]
        for k in range(17):
            x=(k/8-1)
            ctrl.extend([(x*half,y,z+139*x*x+79*x**4+zz) for y,zz in ((-width*.5,-h*.5),(width*.5,-h*.5),(width*.5,h*.5),(-width*.5,h*.5))])
        mesh('Ridge '+str(i),g,ctrl,rectfaces(4,16,True)+[(3,2,1,0),(64,65,66,67)],m,par=p,bev=19)
    pipe('Shimenawa',g,[(x,-114,1694-246*(1-(x/1021)**2)) for x in range(-1021,1035,38)],19.7,cedar,p)
    for x in (-780,-417,0,417,780):
        y=1694-246*(1-(x/1021)**2)
        for j in range(3):block('Shide',g,(x+29*(j%2),-128,y-49-j*55),(75,3,71),paper,rot=ry(-.39),par=p)
    return p


def approach():
    rng=Random(379)
    g=ROAD
    if role in ('Akaki','Sakuya'):
        sites=[(-2353,4560,217,1.21),(2528,5231,246,1.257),(-2592,9155,158,.897),(2965,10676,334,.911)]
        base=V((2226,6718,-12));yaw=-.201;count=25;scale=.516;run=369;rise=92
        if role=='Sakuya':
            sites=[(-2007,3744,763,.845),(4367,5218,151,.716),(-3681,9663,107,.726),(6614,11941,54,.654)]
            base=V((-1337,4822,-8));yaw=.196;count=23;scale=.647;run=333;rise=113
    elif role=='Tengu':
        sites=[(-2017,2175,93,1.021),(2711,8619,288,.42)]
        base=V((1763,8729,-12));yaw=-.227;count=27;scale=.316;run=379;rise=57
    elif role=='Raijin':
        sites=[(-2415,3446,15,.904),(2571,4122,10,1.06),(-2051,6715,24,.72),(2031,6334,0,.72)]
        base=V((-380,11000,-24));yaw=.08;count=23;scale=.843;run=378;rise=64
    M=rz(yaw)
    def xyz(x,y,z):return base+M@V((x,y,z))
    for i,(x,y,z,k) in enumerate(sites):
        block('Footing',g,(x,y,z-341),(463*k,483*k,679),bas,29)
        lantern(1+i,(x,y,z),k,rng.uniform(-.67,.66))
        if z>101:
            for j in range(9):
                granite(g,(x+rng.uniform(-368,348),y+rng.uniform(-381,347),-164),(378,476,268+rng.uniform(0,98)),rng.choice([bas,bas,mos]),rng)
    for j in range(count):
        h=rise*(j+1)
        block('Step %02d'%j,g,xyz(0,j*run,h-120),(1761 if role=='Tengu' else 2105,run+43,240),bas,15,M)
        block('Slab %02d'%j,g,xyz(0,j*run,h-21),(1781 if role=='Tengu' else 2122,run+68,42),stone,10,M)
        for s in both:
            block('Side stone',g,xyz(s*(928 if role=='Tengu' else 1137),j*run,h-126),(220,run+16,398),bas,26,M)
            if (j%6==0 and role!='Sakuya') or (role=='Sakuya' and j==16):
                center=xyz(s*(933 if role=='Tengu' else 1128),j*run,h)
                block('Guide lamp',g,center-Z*74,(377,398,431),bas,16,M)
                lantern(17+j*2+s,center+Z*137,.863 if role=='Sakuya' else (.672 if j<10 else .557),yaw+pi/8)
            if rng.random()<.6:
                granite(g,xyz(s*1468,j*run,h-620),(rng.uniform(313,766),798,rng.uniform(372,864)),rng.choice([bas,mos,bas]),rng)
    cap=xyz(0,run*(count-.491),count*rise)
    block('Landing',g,cap+M@V((0,1469,-1054)),(5311,3309,2103),bas,27,M)
    torii(cap+Y*236,M,scale)
    area('Moonlit stair',V((0,5413,5319)),base+Y*2298,487,4610,0xb5d3ff,g=g)
    area('Distant shrine',cap+V((-1224,-2230,2975)),cap+Z*1047,239,2544,0xabc6ef,g=g)
    for s in both:
        for i in range(45):
            x=rng.uniform(1970,3812)*s
            y=rng.uniform(948,7148)
            h=rng.uniform(189,515)*ramp(1,2048,y)
            granite(g,(x,y,-166),(rng.uniform(172,571),rng.uniform(307,614),h),rng.choice([bas,slate,bas,mos]),rng)
    for i in range(12):
        x,y=rng.choice(both)*rng.uniform(1282,1583),rng.uniform(-2187,-712)
        granite(g,(x,y,-79),(rng.uniform(117,357),rng.uniform(136,387),rng.uniform(71,138)),rng.choice([bas,bas,mos]),rng)


def clouds():
    # A curved skydome catching the same light in the wet stone reflections.
    m=mat('Cerulean   /   rain front',0x223248,.93,glow=.79,spec=.021)
    coord=texcoord(m,x=-2441,y=288)
    Xc,Yc,Zc=vec_sep(m,coord,-2124,81)
    stretch=vmath(m,'MULTIPLY',coord,(1,1.42,1.96),-2054,631)
    ns=noise(m,.163,7,coord=stretch,distort=.371,rough=.628,x=-1737,y=756)
    large=noise(m,.0684,5,coord=stretch,rough=.666,distort=.277,x=-1737,y=376)
    a=mixers(m,ns,large,.311,-1430,669)
    t=mathnode(m,'MULTIPLY',Zc,(.021 if role=='Tengu' else (.016 if role=='Raijin' else .031)),-1683,52)
    depth=mathnode(m,'ADD',mathnode(m,'SUBTRACT',a,t,-1211,437),(.269 if role=='Tengu' else (.296 if role=='Raijin' else .213)),-951,420)
    night=remap(m,depth,[(.061,0x081322),(.301,0x0e2138),(.466,0x203a58),(.581,0x3b6184),(.649,0x6789ab),(.766,0xb7d3ed),(.889,0xb6cde5)],-651,411)
    put(m,'Emission Color',night)
    put(m,'Emission Strength',1.323 if role=='Tengu' else (.864 if role=='Raijin' else .522))
    sky=shell('Cirrus   /   wind',SKY,lambda a,v:V((-42100*sin(a),37800*cos(a),mix(-9000,36400,v))),128,9,m,flip=True)
    sky.visible_diffuse=False;sky.visible_shadow=False;sky.visible_transmission=False
    sky.display_type='WIRE'
    if role in ('Tengu','Sakuya'):
        pos=V((1292,25417,5558) if role=='Tengu' else (4663,28204,8492))
        r=482 if role=='Tengu' else 635
        moon=mat('Hazy Moon',0xe0ebfe,.78,glow=2.63)
        crater=noise(moon,2.13,7,rough=.689,distort=.453)
        put(moon,'Emission Color',remap(moon,crater,[(.279,0x6c82b1),(.44,0x9fb4dc),(.612,0xeef6ff),(.767,0xfbf8ec)],-607,472))
        orb('Oboro   /   胧月',SKY,pos,r,moon,96,56).visible_diffuse=False
def tree_stand():
    rng=Random(334)
    leaves=[basalt('Cedar needles '+str(i),c,5,.78,.516) for i,c in enumerate([0x0d1824,0x162637,0x1a2d42,0x213246])]
    for m in leaves:
        a=noise(m,14.5,3,rough=.631,distort=.493,x=-1133,y=-430)
        put(m,'Alpha',curve(m,a,[(.343,.03),(.54,1)],-576,-606))
    pine=Cloud('Rain   /   pines',WOOD,leaves)
    tips=Cloud('Rain   /   new growth',WOOD,leaves)
    detail=Random(639)
    limbs=LineSet('Rain   /   timber',WOOD,[trunk,cedar])
    n=92 if role!='Tengu' else 66
    for i in range(n):
        y=rng.uniform(7990,32114)
        x=rng.uniform(-12043,11943)
        if x>1074 and x<5629 and y<22221:continue
        if role=='Sakuya' and x<0 and -4326<x and y<16544:continue
        h=rng.uniform(.151,.24)*(y+3540)
        if role=='Tengu':h*=.772
        if i<5:
            x,y=[(-3684,7916),(-3072,6912),(-1894,8113),(4893,8613),(6723,10411)][i]
            h=rng.uniform(2511,3427)
            if role=='Tengu':h*=.656
        if role=='Sakuya' and y<14671 and -4525<x<-662:
            y+=7534
        if role=='Raijin' and y<11215:y+=6336;h*=1.48
        w=rng.uniform(.154,.274)*h
        tilt=rng.uniform(-.071,.063)*h
        pos=lambda t:V((x+tilt*t,y,t*h))
        limbs.add([pos(t) for t in (0,.52,.86,1)],[h*.023,h*.013,h*.006,6])
        for j in range(33):
            t=j/34+.036
            if t<.139:continue
            r=w*(1.01-t)**.563*rng.uniform(.622,1.19)
            d=j*2.41+rng.uniform(-.41,.41)
            p=pos(t);b=p+rz(d)@X*r-Z*(r*rng.uniform(.111,.241))
            limbs.add([p,p.lerp(b,.523)+Z*r*.074,b],[r*.03,r*.014,2])
            for k in range(3):
                for s in both:
                    u=.251*k+.193
                    m=rz(d+s*(.527+.658*rng.random()))@ry(rng.uniform(.04,.287))
                    r1=rng.uniform(.82,1.35)*(.38-.147*u)*r
                    pv=p.lerp(b,u)+Z*.056*r+m@X*(.493*r1)
                    pine.add(pv,(r1*1.164,rng.uniform(.41,.763)*r1,.523*r1),rng.randrange(len(leaves)),m)
                    for q in range(4):
                        o=m@V((detail.uniform(-.97,1.21)*r1,detail.uniform(-.6,.6)*r1,detail.uniform(-.4,.4)*r1))
                        tips.add(pv+o,(.49*r1,.327*r1,.211*r1),detail.randrange(len(leaves)),m@rz(detail.uniform(-1,1)))
        if role=='Akaki':
            pine.add(pos(.968),(w*.207,w*.209,h*.072),i%4)
        else:
            # Needle sprays break up the silhouette of the cedar crown.
            for m in range(28):
                t=m/28;d=m*2.39996+detail.uniform(-.1,.1)
                k=detail.uniform(.33,.91)
                r=(.044+.159*t)*w
                b=pos(.996-.098*t)+rz(d)@X*(r*k)
                mat=detail.randrange(4)
                tips.add(b,(r*.633,r*.387,.0163*h),mat,rz(d)@ry(.886))
                tips.add(b+rz(d)@X*r*.363,(r*.37,r*.29,h*.009),mat,rz(d)@ry(.719))
    pine.build(smooth=True);tips.build(smooth=True)
    area('Cool ridge',(-1533,4682,8534),(-1200,9932,3554),1239,11061,0x859bb1,g=WOOD)
    if role=='Tengu':
        hills=basalt('Mountains   /   blue distance',0x384764,1.66,.834,.626,2)
        for j in range(36):
            x=rng.uniform(-11411,11327)
            y=rng.uniform(11930,28317)
            h=rng.uniform(.066,.155)*y
            if abs(x)<2500:h*=.51
            granite(WOOD,(x,y,-421),(rng.uniform(1567,4807),3584,h+421),hills,rng)
def fog():
    # Single-scattering mist behind the character. Renders directly in Cycles.
    # No screen-space grading or painted backgrounds.
    mist=bpy.data.materials.new('Petals of mist')
    if bpy.app.version<(5,0,0):mist.use_nodes=True
    out=mist.node_tree.nodes.get('Material Output')
    mist.node_tree.nodes.remove(bs(mist))
    n=node(mist,'ShaderNodeVolumePrincipled',123,80)
    n.inputs['Color'].default_value=rgba(0x778595)
    n.inputs['Anisotropy'].default_value=.312
    n.inputs['Emission Color'].default_value=rgba(0x8ea4b8)
    coord=texcoord(mist,x=-1973,y=373)
    v=vmath(mist,'MULTIPLY',coord,(1,.571,3.2),-1621,419)
    z=vec_sep(mist,coord,-1657,69)[2]
    a=noise(mist,.486,3,coord=v,distort=.71,x=-1279,y=611)
    height=mathnode(mist,'ADD',z,5.473,-1463,91)
    h=mathnode(mist,'MULTIPLY',height,.116,-1247,68)
    m=mathnode(mist,'SUBTRACT',a,h,-964,348)
    ka=(1.136 if role=='Tengu' else .838)
    density=curve(mist,m,[(0,.008*ka),(.391,.037*ka),(.636,.118*ka),(.912,.19*ka)],-671,563)
    wire(mist,density,n.inputs['Density'])
    strength=mathnode(mist,'MULTIPLY',density,.1063,-273,151)
    wire(mist,strength,n.inputs['Emission Strength'])
    wire(mist,n.outputs['Volume'],out.inputs['Volume'])
    m=box('Air   /   mist',ATM,(0,14322,5473),(14510,11968,5843),mist)
    m.display_type='WIRE';m.visible_shadow=False
    sc.cycles.volume_step_rate=2.13
    sc.cycles.volume_max_steps=92
def pool():
    m=mat('Mirror    /    flooded basalt',0x181c23,.188,.37,coating=.613,spec=.556,ior=1.355)
    coord=texcoord(m,x=-2247,y=560)
    d=noise(m,1.732,7,rough=.619,coord=coord,distort=.67,x=-1926,y=913)
    v=vmath(m,'MULTIPLY',coord,(1.29,3.54,1),-1682,496)
    wave=noise(m,14.4,4,rough=.586,coord=v,distort=.19,x=-1400,y=223)
    s=noise(m,193,3,rough=.631,distort=.374,x=-1258,y=-346)
    t=mixers(m,d,wave,.263,-1473,931)
    put(m,'Base Color',remap(m,t,[(.248,0x0d0e11),(.415,0x121923),(.617,0x21232a),(.721,0x404452)],-788,836))
    g=curve(m,t,[(.21,.1),(.523,.166),(.683,.309),(.788,.51)],-846,357)
    put(m,'Roughness',g)
    put(m,'Coat Roughness',mathnode(m,'MULTIPLY',g,.757,-345,315))
    a=relief(m,d,.417,3.81,-808,-108)
    b=relief(m,wave,.682,.861,-475,-229,normal=a)
    relief(m,s,.368,.121,-149,-435,normal=b)
    block('Pond   /   waterline',WATER,(0,9598,-98.3),(30981,44320 if role=='Sakuya' else 30133,196),m)
    rainrings()
def rainrings():
    rng=Random(47)
    clear=mat('Water   /   silver ripple',0x74859d,.113,.71,coating=.561,spec=.66,glow=.053)
    high=mat('Water   /   bright ripple',0x9daece,.123,.711,coating=.581,glow=.132)
    a=LineSet('Rain   /   rings',WATER,[clear,high,black],par=None)
    splash=Cloud('Spray   /   droplets',WATER,[clear,high])
    locations={'Akaki':V((-422,-503,1)),'Tengu':V((0,0,1)),'Raijin':V((-659,-712,1)),'Sakuya':V((-423,-624,1))}
    center=locations[role]
    def circle(c,r,s,jitter,idx):
        n=92 if r>100 else 27
        ph=rng.uniform(-1.1,1.1)
        def q(t):
            a=t*tau
            return c+radial(a)*(r+jitter*(.692*sin(4*a+ph)+.23*sin(21*a)+.26*sin(12*a+ph)))
        pts=samples(q,n,True)
        a.add(pts,[rng.uniform(.6,1.47)*s for i in range(n)],idx,True)
    for i in range(6):
        r=132+36*i+i*i*5.34
        if role=='Raijin':r*=1.511
        for j in range(2):circle(center,r+j*5.7,1.769/(.83+i*.151),3.36,1 if j==0 else 2)
    for i in range(415):
        x=rng.uniform(-3027,3159);y=rng.uniform(-2239,4368)
        radius=rng.uniform(21,112)
        circle(V((x,y,.23)),radius,rng.uniform(.374,.812),.886,rng.choice([0,0,1,2]))
        if i%5==0:circle(V((x,y,.131)),radius*1.841,.69,.777,0)
        for k in range(4):
            r=rng.uniform(.62,2.67)
            splash.add((x+rng.uniform(-8,8),y+rng.uniform(-12,12),rng.uniform(1,24)),(r,r,r*1.43),k%2)
    if role in ('Akaki','Raijin','Sakuya'):
        l=LineSet('Water   /   impact',WATER,[clear,high],res=1)
        for i in range(810):
            q=rng.random()*tau
            r=rng.uniform(76,241)
            h=(rng.random()**3.8)*87
            k=rng.uniform(.27,2.45)
            c=center+radial(q)*r
            splash.add(c+Z*h,(k,k,1.71*k),i%2)
            if i%18==0:
                l.add(smooth([c, c+Z*(h*.581)+radial(q)*6,c+Z*h+radial(q)*27],6),[2.54,2.01,1.43,.786,.642,.512,.168],i%2)
    splash.build(smooth=True)


def leaf(g,par,pos,size,turn,mt,rng):
    p=empty('Acer   /   maple',g,pos,turn,size=15);parent(p,par)
    vein=LineSet('Acer   /   veins',g,brass,par=p)
    for j in range(-3,4):
        a=j*.661
        t=rz(a)@X;f=rz(a)@Y
        w=size*(1-.176*abs(j))*rng.uniform(.891,1.092)
        def pointat(u,v):
            k=u*2-1
            d=(.206-.127*v)*arch(v)**.66
            # subtle serration on each pointed lobe
            d*=.87+.09*cos(14*tau*v)+.12*sin(7*tau*v)
            return (t*v+f*(d*k)+Z*(.099*sin(v*3.26)+v*.034-.032*k*k))*w
        grid('Acer   /   leaf',g,pointat,4,31,mt,par=p,flip=True)
        vein.add(samples(lambda v:pointat(.5,v),14),lambda v:(1-v*.91)*size*.00631)
    vein.add([O,-X*size*.69],size*.00926)
def weather():
    rng=Random(313)
    # Short, thin individual arcs. No flat sheet over the lens.
    rain=[mat('Rain   /   shadow',0x374657,.351,.22,glow=.314),
          mat('Rain   /   drop',0x637995,.174,.27,glow=.421),
          mat('Rain   /   high',0xa8c6e3,.168,.51,glow=.521)]
    strokes=LineSet('Passing rain',ATM,rain)
    for i in range(28200 if role=='Raijin' else 17122):
        y=rng.uniform(-3180,12851)
        w=(5790+y)*.342
        x=rng.uniform(-w,w)
        z=rng.uniform(6,1330+.268*(y+6124))
        if y<0 and abs(x)<741 and z>83 and rng.random()<.883:continue
        h=rng.uniform(24,123)
        r=rng.uniform(.065,.249)*(.68 if y<0 else 1.07)
        if y>5200:r*=1.16
        if role=='Raijin':r*=1.49;h*=1.043
        if role=='Sakuya':r*=1.317;h*=1.108
        c=V((x,y,z))
        direction=V((.042+rng.uniform(-.02,.05),.17,1))
        strokes.add([c,c+direction*h*.36,c+direction*h],[r*.174,r,.093*r],rng.choice([0,0,0,1,1,1,2]))
    strokes.o.visible_shadow=False
    strokes.o.visible_diffuse=False
    redleaves=[basalt('Maple '+str(i),h,131,.449,.329,.1) for i,h in enumerate([0x982e17,0xc03b1e,0x9c2110,0xcc5423])]
    for i in range(29):
        x=rng.choice(both)*rng.uniform(290,1976)
        y=rng.uniform(-1116,2518)
        leaf(LEAF,None,(x,y,1.27),rng.uniform(47,96),rz(rng.random()*tau)@ry(.029),rng.choice(redleaves),rng)
    if role in ('Sakuya','Tengu'):
        for i in range(11):
            x=rng.choice(both)*rng.uniform(762,1942)
            y=rng.uniform(-915,2866)
            h=rng.uniform(216,2069)
            leaf(LEAF,None,(x,y,h),rng.uniform(22,69),rz(rng.random()*tau)@rx(rng.uniform(-1.5,.5)),rng.choice(redleaves),rng)
def shine():
    sc.render.compositor_device='CPU'
    a=bpy.data.node_groups.new('Oboro   /   rain halation','CompositorNodeTree')
    if hasattr(sc,'compositor_effects'):
        effect=sc.compositor_effects.new('Moisture')
        effect.node_group=a
        effect.enable_for_render=True
    else:sc.compositing_node_group=a
    a.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
    layers=a.nodes.new('CompositorNodeRLayers');layers.location=(-495,0)
    bloom=a.nodes.new('CompositorNodeGlare');bloom.location=(-173,0)
    bloom.inputs['Type'].default_value='Fog Glow'
    bloom.inputs['Quality'].default_value='High'
    bloom.inputs['Threshold'].default_value=.941
    bloom.inputs['Strength'].default_value=.343
    bloom.inputs['Smoothness'].default_value=.331
    bloom.inputs['Size'].default_value=.485
    output=a.nodes.new('NodeGroupOutput');output.location=(198,0)
    a.links.new(layers.outputs['Image'],bloom.inputs['Image'])
    a.links.new(bloom.outputs['Image'],output.inputs[0])
def keylight():
    sc.view_settings.exposure=-.329
    env(0xa5bad3,.115)
    at=(0,0,1141)
    bar('Moonlit veil',(-1490,-2021,3063),(0,0,1445),63,1076,681,0xf3e9e1)
    bar('Blue bounce',(1620,-1774,1672),at,36,639,1533,0xc9dcff)
    bar('Winter rim',(1679,1255,2635),(0,0,1637),216,636,1177,0xa5cfff)
    bar('Maple fire',(-1574,937,1357),(0,0,1257),74,327,1742,0xffb178)
    area('Blue water',(-1175,-1328,354),(0,0,961),21,1394,0x99bafa)
    bar('Low edge',(723,-1431,574),(0,-139,413),11.73,349,865,0xcedfff)
    bar('Hem',(2283,491,685),(156,-32,583),47,417,721,0x84acfe)
    area('Moon through cloud',(-642,583,3694),(0,0,1754),213,864,0xb4d4ff)
    area('Water   /   cold',(-402,-1413,2852),(-631,-651,0),32,1021,0x9eb8df)
    area('Face   /   honey',(-289,-1512,1862),(0,-118,1658),7.53,373,0xffd3a3)
def film(model):
    keylight()
    clouds();pool()
    approach();tree_stand()
    if 'clear' not in args:fog()
    if 'dry' not in args:weather()
    if 'shrine' in model.__dict__:model.shrine()
    shine()
    phase('Night courtyard')
