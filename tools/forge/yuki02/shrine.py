"""A small winter set for the approval render.
All architecture, trees, ice, lanterns and weather are editable geometry.
"""
from studio import *
from surfaces import *
from cord import alloy
S='80  |  Winter court • 月影'
F=S+'/01   |   Frozen pond'
W=S+'/02   |   Shrine steps'
LANTERN=S+'/03   |   Lanterns'
P=S+'/04   |   Cedar grove'
WEATHER=S+'/05   |   Snow'
def block(name,g,c,size,m,bevel_mm=0,rot=None,par=None):
    x,y,z=(v*.5 for v in size)
    points=[(i*x,j*y,k*z) for k in (-1,1) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    faces=[(0,3,2,1),(4,5,6,7)]+rectfaces(4,1,True)
    return take(mesh(name,g,points,faces,m,shade=False,bev=bevel_mm,par=par),c,rot)
class Cloud:
    # Low-poly irregular particles with optional stretched axes for pine boughs.
    def __init__(self,name,g,m):
        self.name=name;self.g=g;self.m=m;self.ps=[];self.fs=[];self.idx=[]
    def add(self,c,r,i=0,M=None):
        if isinstance(r,(float,int)):r=(r,r,r)
        a,b,d=r
        off=len(self.ps)
        points=[(-a,0,0),(0,-b,0),(a,0,0),(0,b,0),(0,0,d*.87),(0,0,-d)]
        if M:points=[vec(c)+M@V(p) for p in points]
        else:points=[(c[0]+x,c[1]+y,c[2]+z) for x,y,z in points]
        self.ps.extend(points)
        self.fs.extend((j+off,(j+1)%4+off,off+4) for j in range(4))
        self.fs.extend(((j+1)%4+off,j+off,off+5) for j in range(4))
        self.idx.extend([i]*8)
    def build(self,par=None,smooth=False):
        if self.ps:return mesh(self.name,self.g,self.ps,self.fs,self.m,par=par,idx=self.idx,shade=smooth)
def winter(name,color,scale,amount=.43,rough=.69,rel=1.36,sky=.033):
    m=mat(name,color,rough,spec=.28,glow=sky,emcolor=color)
    n=noise(m,scale,5,rough=.61,distort=.17)
    pal=remap(m,n,[(.14,bright(color,1-amount)),(.74,bright(color,1+amount))],-710,251)
    put(m,'Base Color',pal)
    relief(m,n,.35,rel)
    return m
stone=winter('Kura   |   stone lantern',0x536075,8,.73)
granite=winter('Granite   |   dressed blocks',0x434b5a,10,.85)
cedar=winter('Charred cedar',0x382831,4,.8)
snow=winter('Snow   |   blue shadow',0x7489a6,39,.34,sky=.09)
frost=winter('Fresh powder',0x9daec4,36,.32,sky=.098)
vermilion=winter('Oxide shrine',0x692b23,16,.61,sky=.084)
tiles=winter('Slate   |   roof',0x242a36,4,.7)
brass=alloy('Shrine brass',0xb77938,.34)
def ice_sheet(q):
    m=mat('Pool   |   dark ice',0x1a2230,.214,.48,coating=.258,spec=.55,ior=1.33)
    coord=texcoord(m,x=-1900,y=404)
    d=noise(m,1.51,7,rough=.58,coord=coord,distort=.22,x=-1493,y=643)
    dr=node(m,'ShaderNodeVectorMath',-1561,327);dr.operation='MULTIPLY'
    wire(m,coord,dr.inputs[0]);wire(m,(1,7.6,1.4),dr.inputs[1])
    r=noise(m,11,4,coord=dr.outputs[0],rough=.64,distort=.13,x=-1172,y=137)
    s=noise(m,171,3,rough=.63,distort=.33,x=-1117,y=-287)
    tone=remap(m,d,[(.21,0x080f18),(.5,0x192335),(.681,0x34455d),(.84,0x97aeca)],-989,671)
    grit=remap(m,r,[(.34,0x151927),(.651,0x243247),(.78,0xa1aec4)],-717,372)
    base=mixers(m,tone,grit,.59,-311,651,'ADD')
    put(m,'Base Color',base)
    smoothness=remap(m,r,[(.2,.082),(.48,.155),(.69,.268),(.84,.416)],-591,29,False)
    put(m,'Roughness',smoothness)
    put(m,'Coat Roughness',mathnode(m,'MULTIPLY',smoothness,.77,x=-114,y=-135))
    a=relief(m,d,.36,4.97,x=-775,y=-353)
    b=relief(m,r,.62,.824,x=-483,y=-341,normal=a)
    relief(m,s,.29,.153,x=-145,y=-374,normal=b)
    block('Mirror ice',F,(0,4590,-98.47),(41000,31000,196),m)
    # Hairline fissures spread from the foot, with a second row beneath the lip.
    rng=random.Random(27233)
    edge=mat('Ice   |   trapped light',0x8592a5,.26,.24,glow=.384)
    frostline=mat('Ice   |   frost',0xdce4eb,.38,.21,glow=.433)
    cleft=mat('Ice   |   split',0x0b1625,.218,.16)
    cracks=LineSet('Stress fractures',F,[edge,frostline,cleft],res=0)
    grain=Cloud('Shaved rime',F,[frostline,edge,snow])
    def trace(start,heading,length,r,depth=0):
        p=vec(start);a=heading;pts=[p]
        step=0
        while step<length:
            a+=(heading-a)*.27+rng.uniform(-.368,.368)
            wd=rng.uniform(.011,.129)*length
            step+=wd
            p=p+V((cos(a)*wd,sin(a)*wd,0))
            pts.append(p)
            if rng.random()<.42 and depth<2:
                trace(p,a+rng.choice([-1,1])*rng.uniform(.32,1.31),length*rng.uniform(.063,.31),r*.493,depth+1)
            if rng.random()<.6:
                for j in range(rng.randint(1,6)):
                    h=rng.uniform(.21,1.83)*r
                    grain.add(p+V((rng.uniform(-5,5),rng.uniform(-4,4),.01)),(h,h*.42,h*.57),rng.randrange(3))
        rr=[rng.uniform(.42,1.34)*r*(1-.91*j/len(pts)) for j in range(len(pts))]
        cracks.add(pts,rr,0 if depth else 1)
        if not depth:
            cracks.add([a+X*1.05 for a in pts],[a*1.25 for a in rr],2)
            cracks.add([a-X*1.31+Z*.18 for a in pts],[a*.28 for a in rr],1)
    v=q.feet[-1][0]+V((0,-131,-.137))
    for k in range(14):
        a=k*tau/14+rng.uniform(-.28,.22)
        trace(v+V((rng.uniform(-27,27),rng.uniform(-24,24),0)),a,rng.uniform(201,754),rng.uniform(.54,2.01))
    for i in range(31):
        p=V((rng.uniform(-1801,1737),rng.uniform(-1310,2834),-.121))
        trace(p,rng.uniform(-.8,.8),rng.uniform(153,861),rng.uniform(.16,.71),1)
    for j in range(1243):
        x=rng.uniform(-2674,1999);y=rng.uniform(-1333,4084)
        r=rng.uniform(.57,3.32)
        grain.add((x,y,-.17),(r,r*.59,r*.369),rng.randrange(3))
    grain.build(smooth=True)
    phase('Pool')
def point(name,g,power,c,color,size):
    ld=bpy.data.lights.new(name,'POINT')
    ld.energy=power;ld.color=rgb(color)
    ld.shadow_soft_size=size*L
    return setx(link(ld,name,g),c)
def lantern(index,foot,k,turn=0):
    g=LANTERN
    p=empty('Guide lamp %02d'%index,g,foot,rz(turn),63)
    p.scale=(k,k,k)
    rng=random.Random(223+index)
    profile=[(0,183),(36,189),(60,174),(87,133),(152,109),(179,78),(214,64),(454,64),(511,79),(540,113),(573,134),(588,178),(605,181),(629,159),(641,148)]
    prof('Ishidoro   |   pedestal',g,O,profile,stone,8,M=rz(pi/8),par=p,shade=False,bev=6)
    block('Lamp base',g,(0,0,652),(294,294,32),stone,5,par=p)
    block('Lamp lintel',g,(0,0,866),(294,294,36),granite,5,par=p)
    light=mat('Flame   |   rice paper',0xffaf5f,.63,glow=5.75,emcolor=0xffab59)
    bulb=mat('Flame   |   core',0xffc16c,.38,glow=16.7,emcolor=0xffc678)
    block('Paper',g,(0,0,757),(147,147,162),light,7,par=p)
    for r in (-1,1):
        for w in (-1,1):
            block('Pier',g,(r*105,w*105,760),(43,43,199),stone,4,par=p)
        block('Candle',g,(0,r*75,751),(38,14,106),bulb,13,par=p)
        for x in (-48,0,48):
            block('Screen',g,(x,r*96,752),(8,8,187),cedar,1,par=p)
            block('Screen',g,(r*96,x,752),(8,8,187),cedar,1,par=p)
            if x==0:continue
            block('Screen',g,(0,r*96,754+x),(201,8,7),cedar,1,par=p)
            block('Screen',g,(r*96,0,754+x),(8,201,7),cedar,1,par=p)
    roof=[(866,164),(877,229),(889,260),(906,246),(919,191),(982,97),(1006,67),(1021,48)]
    prof('Canopy',g,O,roof,granite,8,M=rz(pi/8),par=p,shade=False,bev=4)
    prof('Snowcap',g,O,[(901,245),(915,243),(933,202),(977,136),(1008,83),(1018,36)],snow,12,par=p)
    prof('Finial',g,O,[(1002,53),(1024,67),(1039,41),(1063,62),(1092,53),(1132,16),(1158,3)],stone,12,par=p)
    orb('Finial   |   snow',g,(0,0,1112),(48,44,32),snow,16,8,par=p)
    for i in range(10):
        t=i*tau/10
        orb('Snow lip',g,(197*cos(t),197*sin(t),915),(rng.uniform(41,77),rng.uniform(34,64),rng.uniform(13,36)),snow,12,7,par=p)
    w=3.14 if index in (0,1) else 4.2
    point('Lantern flame',g,w*k*k,V(foot)+rz(turn)@V((0,-157,749))*k,0xff9f4d,111*k)
    return p


def stairs():
    rng=random.Random(9057)
    foot=V((1705,6220,-42))
    yaw=-.158
    M=rz(yaw)
    def real(x,y,z):return foot+M@V((x*.746,y,z))
    rise,run=83,406
    count=21
    for j in range(count):
        h=(j+1)*rise
        block('Approach  %02d'%j,W,real(0,run*j,h-169),(1710,run+45,338),granite,13,M)
        block('Step cap',W,real(0,run*j,h-24),(1733,run+63,43),stone,11,M)
        # swept snow and rubble along tread borders
        for s in [-1,1]:
            wid=rng.uniform(134,432)
            block('Edge stone',W,real(s*1246,j*run,h-137),(232,run+17,464),granite,31,M)
            block('Snow on stone',W,real(s*1246,j*run,h+91),(249,run+9,rng.uniform(26,69)),snow,22,M)
            block('Snow on tread',W,real(s*(1138-wid*.44),j*run,h+8),(wid,run+8,rng.uniform(23,56)),snow,21,M)
    for j in range(count,count+7):
        block('Landing',W,real(0,run*j,count*rise-138),(5624,run+77,280),granite,18,M)
    for s in (-1,1):
        for j in (0,5,10,15,20):
            loc=real(s*1119,j*run,(j+1)*rise+15)
            block('Lamp plinth',W,loc-Z*361,(511,495,716),granite,14,M)
            lantern(2+2*(j//5)+(s>0),loc,.602+(.066 if j in (0,20) else 0),yaw+pi/8)
    # timber torii with a gentle rise at the two ends of the ridge
    anchor=real(0,run*(count-.63),count*rise)
    gate=empty('Torii   |   threshold',W,anchor,M,160)
    gate.scale=(.687,.75,.746)
    for s in (-1,1):
        prof('Post',W,(s*1126,0,0),[(0,139),(115,145),(144,120),(788,111),(2311,91)],vermilion,22,M=ry(-s*.047),par=gate)
        prof('Socket',W,(s*1126,0,0),[(0,178),(138,159),(470,121),(478,124)],tiles,20,M=ry(-s*.047),par=gate)
        prof('Capital',W,(s*1020,0,2082),[(0,122),(81,151),(101,155)],tiles,16,par=gate)
    block('Lintel',W,(0,0,1762),(2954,145,138),vermilion,9,par=gate)
    block('Gakuzuka',W,(0,0,1999),(231,154,378),vermilion,9,par=gate)
    block('Plaque',W,(0,-104,1998),(262,51,385),tiles,9,par=gate)
    for i,(z,half,width,h,m) in enumerate([(2245,1670,234,132,vermilion),(2345,1836,351,129,tiles),(2423,1857,378,79,snow)]):
        ctrl=[]
        for k in range(17):
            x=(k/8-1)
            ctrl.extend([(x*half,y,z+139*x*x+79*x**4+zz) for y,zz in ((-width*.5,-h*.5),(width*.5,-h*.5),(width*.5,h*.5),(-width*.5,h*.5))])
        mesh('Ridge '+str(i),W,ctrl,rectfaces(4,16,True)+[(3,2,1,0),(64,65,66,67)],m,par=gate,bev=19)
    stroke('Sacred rope',W,[(x,-114,1694-246*(1-(x/1021)**2)) for x in range(-1021,1035,38)],19.7,cedar,par=gate)
    for x in (-780,-417,0,417,780):
        y=1694-246*(1-(x/1021)**2)
        for j in range(3):block('Paper streamers',W,(x+29*(j%2),-128,y-49-j*55),(75,3,71),snow,rot=ry(-.39),par=gate)
    area('Gate   |   cold',anchor+V((-725,-2097,4181)),anchor+Z*1113,128,2789,0xbfd8ff,g=W)
    area('Steps   |   snow',(960,8127,5127),(2001,9358,385),193,5235,0xaccfff,g=W)
    lantern(0,(-1219,4910,14),.863,.415)
    block('Right plinth',W,(1925,6444,331),(606,574,662),granite,16,rz(-.31))
    lantern(1,(1925,6444,662),.917,-.33)
    lantern(33,(-2227,8462,426),.517,.158)
    lantern(34,(-3587,13710,806),.573,.21)
    phase('Approach')
def woods():
    rng=random.Random(33991)
    greens=[winter('Needles %d'%i,c,8,.44,sky=.11) for i,c in enumerate((0x152128,0x101b24,0x1e2b37,0x0e1622))]
    pile=Cloud('Snow on the cedars',P,[snow,frost])
    pine=Cloud('Winter boughs',P,greens)
    branches=LineSet('Bare wood',P,cedar)
    hills=Cloud('Drifts',P,[snow,granite,stone])
    for j in range(178):
        side=rng.choice((-1,1))
        y=rng.uniform(3712,18562)
        a=(y-6220)*.138+1640
        x=a+side*rng.uniform(1890,6935)
        if side==-1 and x>-1760:continue
        if y<6000 and abs(x)<1750:continue
        z=(y-6440)*.191 if y>6440 else 0.
        r=rng.uniform(115,525)
        hills.add((x,y,z-213),(r*1.12,r,r*.72),2 if j%2 else 1)
        hills.add((x-17,y-21,z-137),(r*1.17,r*1.14,r*.75),0)
    hills.build(smooth=True)
    for i in range(55):
        side=-1 if i%3 else 1
        x=rng.uniform(-9068,520) if side==-1 else rng.uniform(4520,8798)
        y=rng.uniform(6742,25140)
        if y<14010 and x>39:x+=3820
        if x<0 and i>4:x-=1650
        if i<5:
            x,y=[(-3050,7892),(-3626,8420),(-2940,9760),(4911,9198),(5576,13949)][i]
        h=rng.uniform(4026,11310)
        w=rng.uniform(.103,.195)*h
        lean=rng.uniform(-460,460)
        def pos(t):return V((x+t*lean,y,h*t))
        branches.add([pos(t) for t in (0,.49,.82,1)],[h*.018,h*.013,h*.007,6])
        for j in range(39):
            t=(j+.3)/42+.05
            if t<.11:continue
            r=w*(1-t)**.66*rng.uniform(.714,1.14)
            ang=j*2.3912+rng.uniform(-.31,.31)
            d=V((cos(ang),sin(ang),0))
            p=pos(t)
            q=p+d*r
            n=unit(d.cross(Z))
            drop=r*(.102+.144*rng.random())
            b=q-Z*drop
            branches.add([p,p.lerp(b,.53)+Z*drop*.32,b],[r*.023,r*.013,2])
            for s in (-1,1):
                for k in range(5):
                    u=k/5+.096
                    c=p.lerp(b,u)+Z*.24*drop
                    m=rz(ang+s*(.374+.352*rng.random()))@ry(rng.uniform(.14,.35))
                    size=(.31-.16*u)*r
                    c+=m@X*size*.8
                    wid=rng.uniform(.38,.75)*size
                    pine.add(c,(size*1.3,wid,size*.44),rng.randrange(4),m)
                    if rng.random()<.608:
                        pile.add(c+Z*(.216*size),(size*1.107,wid*.84,size*.236),int(rng.random()<.135),m)
            pine.add(p.lerp(b,.65),(r*.69,r*.26,r*.177),rng.randrange(4),rz(ang)@ry(.153))
        pine.add(pos(.968),(w*.16,w*.17,h*.096),i%4)
    pine.build(smooth=True);pile.build(smooth=True)
    area('Grove   |   light',(-2182,4510,5613),(-2011,7881,2403),61,3829,0x97baff,g=P)
    phase('Winter grove')
def weather():
    rng=random.Random(721)
    pale=mat('Snowfall   |   diffuse',0xb8c4ce,.76,glow=.269)
    blue=mat('Snowfall   |   haze',0x95aec8,.63,glow=.156)
    fleck=mat('Snowfall   |   rime',0xdef1ff,.62,glow=.68)
    flakes=Cloud('Falling snow',WEATHER,[blue,pale,fleck])
    for i in range(11275):
        y=rng.uniform(-3290,13882)
        frac=(y+4388)/4388
        x=rng.uniform(-1079,1060)*frac-282
        z=rng.uniform(max(0,820-1208*frac),889+1450*frac)
        if y<592 and -700<x<488 and z<1975 and rng.random()<.88:continue
        if y<0 and abs(x+18)<131 and 1435<z<1840:continue
        w=rng.uniform(.34,1.68)*(1+.26*frac)
        h=w*rng.uniform(.96,2.08)
        flakes.add((x,y,z),(w,w*.48,h),rng.choices((0,1,2),(.59,.34,.07))[0],ry(-.51))
    ob=flakes.build(smooth=True)
    ob.visible_shadow=False;ob.visible_diffuse=False
    # A deep blue sky, clear of the lighting rig.
    sky=mat('Clouds   |   midnight',0x111c2b,.87)
    st=noise(sky,.248,7,rough=.59,distort=.482)
    tone=remap(sky,st,[(.22,0x0b121c),(.59,0x1b2637),(.82,0x415371)],-536,77)
    put(sky,'Emission Color',tone);put(sky,'Emission Strength',.496)
    block('Sky wall',WEATHER,(0,28808,4050),(64731,77,27352),sky)
    if 'clear' not in args:
        # Distance attenuation and ambient scatter are confined to the far court.
        haze=mat('Winter dusk   |   distance',0x273547,.9)
        out=haze.node_tree.nodes.get('Material Output')
        haze.node_tree.nodes.remove(bs(haze))
        v=node(haze,'ShaderNodeVolumePrincipled',-143,245)
        v.inputs['Density'].default_value=.0165
        v.inputs['Color'].default_value=rgba(0x4d586d)
        v.inputs['Emission Strength'].default_value=.016
        v.inputs['Emission Color'].default_value=rgba(0x1c2632)
        wire(haze,v.outputs[0],out.inputs['Volume'])
        block('Blue hour   |   air',WEATHER,(0,15982,4677),(38683,28026,12384),haze)
    phase('Snow')
def build(q):
    ice_sheet(q);stairs();woods();weather()
