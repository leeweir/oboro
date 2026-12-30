"""Facial retopology fit from measured front/profile landmarks."""
from studio import *
from surfaces import *
from mathutils import kdtree
F='01  |  Visage'
E='02  |  Eyes'
def load(name):
    m=np.load(art/(name+'.npz'))
    return m['v'].astype(np.float64),[[int(t) for t in row if t>=0] for row in m['f']],m['source']
def fit(p):
    x,y,z=p
    a=abs(x)
    front=ramp(-63,-108,y)
    mid=ramp(1405,1430,z)
    out=hermite(z,[(1330,1440),(1374,1484),(1419,1549),(1443,1568),(1467,1588),(1491,1608),(1503,1617),(1534,1650),(1555,1676),(1595,1722),(1642,1774)])
    q=front*mid
    # narrower chin, long cheek transition, petite nose, lifted outer lids
    sx=hermite(z,[(1330,1),(1380,.84),(1423,.70),(1458,.775),(1480,.815),(1510,.855),(1548,.88),(1580,.89),(1642,.91)])
    sx+=.074*gauss((z-1470)/12)*gauss(a/22)
    sx-=.046*gauss((z-1449)/23)*gauss((a-38)/18)
    sx-=.069*gauss((z-1496)/17)*gauss((a-9)/10)*q
    newx=x*sx
    newy=(y+57)*.971
    # much shallower brow ridge, shorter nose length, soft lip roll
    newy+=q*(4*gauss((z-1553)/16)+2.8*gauss((z-1515)/17)+2.25*gauss((z-1504)/13)*gauss(a/10)*gauss(a/13)+2.5*gauss((z-1470)/16)*gauss(a/23)-5.2*gauss((z-1438)/20)*gauss(a/22)-1.9*gauss((z-1508)/21)*gauss((a-36)/17))
    newy+=(-19)*ramp(1440,1350,z)
    newy+=4*ramp(1380,1442,z)
    out+=q*(.038*a*gauss((z-1439)/30)+-.21*gauss((z-1467)/7)*gauss((a-23)/6)-1.7*gauss((z-1468)/9)*gauss(a/3)+1.25*gauss((z-1466)/5)*gauss((a-6)/6)+1.65*gauss((z-1465)/1.37)*gauss(a/17))
    ew=gauss(((a-32)/26)**2)*gauss(((z-1534)/17)**2)*ramp(-90,-123,y)
    tx=31.1+(a-32)*1.124
    tz=1649.15+(z-1534)*.853+(a-31.)*.208-.21*gauss((a-32)/6)+.62*gauss((a-45)/4)
    ty=(y+121.1)*1.14-58.73
    shoulder=ramp(1518,1457,out)
    newx*=1-.38*shoulder
    newy=13.+(newy-13.)*(1-.44*shoulder)
    skull=ramp(1662,1736,out)*ramp(-44,15,newy)
    newx*=1-.052*skull
    out-=7.8*skull
    return V((mix(newx,copysign(tx,x),ew),mix(newy,ty,ew),mix(out,tz,ew)))

def layer(c,shade,weight):
    f=np.clip(weight,0,1)[:,None]
    return c+(rgb(shade)-c)*f

def palette(xyz):
    x,y,z=xyz.T
    a=np.abs(x)
    g=lambda x:np.exp(-x*x)
    c=np.broadcast_to(rgb(0xd3b1a8),xyz.shape)
    c=layer(c,0x995758, .44*g((a-68)/10)*g((z-1620)/24))
    c=layer(c,0xa97872,.38*g((z-1546)/30))
    f=np.clip((-y-37)*.05,0,1)
    c=layer(c,0xb0666a,f*(.32*g((a-42)/21)*g((z-1627)/11)+.14*g((a-56)/15)))
    c=layer(c,0x944044,f*.24*g(a/13)*g((z-1611)/7))
    c=layer(c,0x301824,f*.86*g((a-8.7)/3.3)*g((z-1610.9)/1.84))
    c=layer(c,0xa96563,f*.26*g((a-14)/2.1)*g((z-1612)/6))
    c=layer(c,0x55292e,f*.23*g(a/12)*g((z-1577)/2.8))
    # eye shadow follows the two canthi, deliberately uneven warmth
    u=(a-32)/15.4
    h=(z-1649.65)-u*3.4
    c=layer(c,0x692633,f*.94*g((u*.76)**2)*g((h-.9)/13))
    c=layer(c,0x703342,f*.59*g((u-.94)/.62)*g((h+2)/10))
    c=layer(c,0x210f22,f*.968*g((u*.96)**3)*g((h-3.7+u*u*4.25)/5))
    c=layer(c,0x471e2c,f*.68*g((u*.98)**4)*g((h+4.7-u*u*3.2)/1.16))
    c=layer(c,0xb34f4b,f*.49*g((u-1)/.66)*g((h+.5)/4.5))
    c=layer(c,0xf4d7ca,f*.43*g((u+.55)/.33)*g((h+8.1)/1.57))
    c=layer(c,0xffdfd0,f*.58*g((u+1.1)/.24)*g((h+1.5)/3.1))
    c=layer(c,0xa77d72,f*.34*g((a-10)/6)*g((z-1642)/12))
    # rouge laque
    t=(a/18.86)
    bow=1588.33-.23*t+1.358*g((a-5.55)/4.1)-.28*g(a/2.92)
    top=bow+(4.69+1.2*g((a-5.5)/4)-.41*g(a/2.8))*np.clip(1-t**1.55,0,1)
    low=bow-(7.73+1.24*g((a-6)/4))*np.clip(1-t*t,0,1)
    cover=np.minimum((top-z+.61)/1.31,(z-low+.77)/1.56)
    c=layer(c,0xb06560,f*.42*g((z-1588)/9)*g((a/19)**3))
    c=layer(c,0x78303c,f*cover*np.clip((21.4-a)*.78,0,1))
    c=layer(c,0x5d1c29,f*.8*cover*np.clip((20.7-a)*.6,0,1)*np.clip((z-bow+3)*.31,0,1))
    c=layer(c,0x30121f,f*.80*g((z-1588.1-(-.21*t))/1.29)*g((a/21)**5))
    c=layer(c,0x923641,f*.96*g((z-1584)/2)*g(a/8))
    c=layer(c,0xd99284,f*.5*g((z-1584.9)/.62)*g((a-3.1)/2.62))
    c=layer(c,0x301117,f*.68*g((a-19)/3.25)*g((z-1588.19)/1.26))
    c=layer(c,0x833437,f*.5*g((a-10.4)/3.15)*g((z-1612.95)/4.37))
    c=layer(c,0x602333,f*.52*g(a/5)*g((z-1607.7)/2.98))
    c=layer(c,0x421c2c,f*.36*g((a-36)/10.8)*g((z-1641.49-.23*(a-32))/1.25))
    c=layer(c,0xf3d7cd,f*.27*g((a-31)/10.3)*g((z-1642.63-.21*(a-32))/1.5))
    c=layer(c,0x7e3e43,f*.62*g((a-13.08)/2.07)*g((z-1614)/4.97))
    c=layer(c,0xffeee0,f*.88*g(a/3.31)*g((z-1617.84)/3.43))
    c=layer(c,0xe6cabb,f*.86*g(a/2.8)*g((z-1629)/11))
    c=layer(c,0x895059,f*.41*g((a-6.73)/3.21)*g((z-1631.93)/15.02))
    c=layer(c,0x8c4249,f*.36*g((a-28.34)/12.48)*g((z-1638.27)/6.11))
    c=layer(c,0x6b2b2a,f*.62*g((a-43.8)/14.6)*g((h+.4)/11.02))
    c=layer(c,0x300e18,f*.67*g((a-31.9)/15.75)*g((h+3.85-u*u*1.69)/1.08))
    c=layer(c,0xe2c4ba,f*.34*g(a/6.23)*g((z-1601)/4.1))
    c=layer(c,0x883a48,f*.37*g((a-2.41)/1.49)*g((z-1601)/3.44))
    c=layer(c,0x582139,f*.57*g(a/8.9)*g((z-1578.6)/2.08))
    c=layer(c,0x692529,f*.19*g((a-27)/6.14)*g((z-1577)/11.65))
    return c
def complexion():
    m=mat('Camellia   |   complexion',0xe5c6c1,.515,sss=.138,vert=True,spec=.30)
    skin=noise(m,2240,2.8,distort=.35,x=-970,y=-245)
    pores=noise(m,125,3,distort=.25,x=-975,y=50)
    overlay=remap(m,pores,[(.21,0xb17875),(.69,0xfff5f4)],-663,340)
    put(m,'Base Color',mixers(m,tintnode(m,x=-648,y=642),overlay,.23,x=-130,y=425,blend='MULTIPLY'))
    n=relief(m,skin,.41,.067,x=-180,y=-165)
    put(m,"Roughness",remap(m,skin,[(.22,.32),(.74,.557)],-505,-376,False))
    return m
def bake_subdiv(o,n):
    sub=o.modifiers[0];sub.levels=n
    bpy.context.view_layer.objects.active=o
    bpy.ops.object.modifier_apply(modifier=sub.name)
    return o
def sculpt(par=None):
    points,polys,ind=load("Cranium")
    ps=[fit(p) for p in points]
    ob=mesh('Yuki   |   retouched cranial cage',F,ps,polys,complexion(),n=2,par=par)
    # Preserve the editable low poly cage in a separate, hidden group
    low=ob.copy();low.data=ob.data.copy();low.name='Reserve   |   low-density facial cage'
    group('99  |  Reserve').objects.link(low)
    group('99  |  Reserve').hide_render=True
    group('99  |  Reserve').hide_viewport=True
    low.data.materials[0]=clay
    bake_subdiv(ob,2)
    v=ob.data.vertices
    vv=np.empty(len(v)*3,dtype=np.float32);v.foreach_get('co',vv)
    attribute(ob.data,palette(vv.reshape((-1,3))/L))
    if 'probe' in args:sample(ob)
    for s in (-1,1):
        eye(par,s)
    if 'bare' not in args:cosmetics(par,ob)
    return ob

def eyeDepth(x,z):
    return -58.3-12.84*sqrt(max(0,1-((x-31.7)/17.4)**2-((z-1649)/14.2)**2))+.147*(x-31.7)
def eye(par,s):
    white=mat('Wet pearl',0xd9cbc8,.275,sss=.072,coating=.19,vert=True)
    def bulb(u,v):
        a,b=tau*u,pi*(v-.5)
        x=31.7+sin(a)*cos(b)*17.4
        z=1649+14.2*sin(b)
        return (s*x,-58.3-12.84*cos(a)*cos(b)+.147*(x-31.7),z)
    def gloss(u,v,p):
        x,y,z=p
        return tint(0xb8b0b4,0x673135,.82*ramp(5.83,14.6,abs(abs(x)-31.7))+.62*ramp(1648.9,1654.8,z))
    grid('Sclera'+side(s),E,bulb,72,40,white,paint=gloss,wrap=True,flip=s<0,par=par)
    x0,z0=30.72,1650.82
    radius=7.24
    iris=mat('Labradorite   |   iris',0x526578,.244,coating=.29,vert=True,spec=.33)
    def surface(u,v):
        a=tau*u;r=clamp(v,.0001,1)*radius
        x=x0+cos(a)*r;z=z0+sin(a)*r
        return (s*x,eyeDepth(x,z)-.16-.87*(1-v*v),z)
    def striae(u,v,p):
        a=tau*u
        ca=sin(a)
        base=tint(0x686777,0x24212b,clamp(.48+.57*ca+.07*cos(a*19)))
        value=sin(a*62+sin(a*33)*7+sin(v*15)*.5)*.09+.22*sin(a*113+v*4)+.09*sin(37*a+5*v)
        base=bright(base,1+value+.54*gauss((v-.47)/.15))
        base=tint(base,0x181725,.97*ramp(.732,.972,v))
        base=tint(base,0x080912,.99*ramp(.49,.391,v))
        return base
    grid('Iris   |   256 rays'+side(s),E,surface,256,27,iris,paint=striae,wrap=True,par=par,flip=s>0)
    blink=mat('Moon windows',0xf3faff,.12,glow=3.36)
    for ox,oz,rr in [(-2.72,.48,.64),(-1.68,.77,.24),(2.6,-2.78,.21)]:
        x=x0+ox*s;z=z0+oz;r=(ox**2+oz**2)/radius**2
        orb('Glint'+side(s),E,(x*s,eyeDepth(x,z)-1.056+.867*r,z),(.81*rr,.31*rr,rr),blink,12,8,par=par)
def sample(ob):
    tree=bvh(ob)
    for z in (1773,1750,1725,1700,1685,1675,1668,1655,1652,1649,1647,1645,1640,1620,1611,1606,1594,1589,1585,1568,1557,1530,1500,1470,1445):
        print('PROBE',z,' '.join(f'{p.y:.1f}' if (p:=patch(i,-240,z,tree)) else '_' for i in [0,8,14,18,22,26,31,36,40,44,47,51,55,60,65,70,75]))


def cosmetics(par,ob):
    tree=bvh(ob)
    def scan(s,x,z):
        return patch(s*x,-190,z,tree)
    def slide(s,x,z,dy=-.18):
        p=scan(s,x,z)
        return p+Y*dy
    soot=mat('Sumi   |   root',0x20121b,.51,spec=.26)
    burg=mat('Sumi   |   rouge',0x481b2c,.47)
    lash=mat('Sumi   |   sable',0x110d16,.47,spec=.21)
    line=mat('Carmine fold',0x783d42,.58,spec=.22)
    water=mat('Water line',0xc58a83,.21,coating=.27)
    pearl=mat('Water line glint',0xdfb7a0,.14,coating=.5)
    brows=[mat('Brow root   |   '+str(j),h,.66,spec=.19) for j,h in enumerate((0x2f2030,0x43313c,0x584651,0x71565a))]
    for s in (-1,1):
        rng=random.Random(59013+s)
        where=side(s)
        # Shaped socket boundaries taken from the actual subdivided surface
        # Every line follows the three-dimensional edge of the eyelid.
        spans=[]
        for x in np.arange(16.75,47,.25):
            zs=[z for z in np.arange(1640,1658.25,.25) if scan(s,x,z).y>-56]
            if not zs:continue
            if len(zs)<3:continue
            def rim(z,d):
                for i in range(13):
                    v=scan(s,x,z+i*.025*d)
                    if v.y<-56:break
                v.z=z+(i-.45)*.025*d
                return v
            spans.append([rim(zs[-1],1),rim(zs[0],-1)])
        # local filter the projection at inner corners
        if 'probe' in args: print('LID',s,[tuple(round(t,2) for t in a)+tuple(round(t,2) for t in b[1:]) for a,b in spans[::14]])
        def band(i):
            pts=[a[i] for a in spans]
            n=len(pts)
            for j in range(2):
                pts=[pts[0]]+[(a+b*2+c)*.25 for a,b,c in zip(pts,pts[1:],pts[2:])]+[pts[-1]]
            return pts
        up=band(0);lo=band(1)
        def on(t,pts=up):return spline(pts,t)
        def ink(t,v):
            p=on(t)
            w=(.45+1.5*sin(t*pi*.66)**.69+.33*t)
            z=p.z+(v-.3)*w
            dy=mix(-.9,-.1,v)
            k=slide(s,abs(p.x),max(p.z+.34,z),dy)
            return V((p.x,k.y-.26*sin(v*pi),z))
        grid('Indigo wing'+where,E,ink,84,6,soot,par=par,n=1,flip=s<0,thick=.17)
        stroke('Ciliary line'+where,E,[ink(i/90,.47) for i in range(91)],lambda t:.24+.27*t,lash,res=2,par=par)
        def wing(u,v):
            p=up[-1];x=abs(p.x)-2.33+10.65*u
            z=p.z-.31+.25*sin(pi*u)+u*u*5+(2.89+sin(u*pi))*(1-u)*(v-.23)
            p=slide(s,x,z)
            if p.y>-55 and u<.35:p.y=slide(s,x,z+1.8).y
            return p
        grid('Swallow tail'+where,E,wing,28,6,soot,par=par,n=1,flip=s<0,thick=.23)
        tails=LineSet('Fan lashes'+where,E,[lash,soot,burg],res=0,par=par)
        for j in range(85):
            t=.055+.935*((j+rng.uniform(0,.7))/85)**.756
            p=ink(t,.38)+Y*.13
            k=(.7+.31*t)*rng.uniform(.65,1.23)*(.77+.28*sin(61*t))
            dr=V((s*(-1.38+6.62*t+rng.uniform(-.45,.45)),-(4.4+1.73*t+.4*rng.random()),.75+t*2+rng.random()*.84))*k
            ctrl=[p,p+dr*.43-Y*.15-Z*.72,p+dr*.79-Z*.59,p+dr]
            rad=rng.uniform(.08,.153)
            tails.add(smooth(ctrl,7),lambda u:rad*(1-u**1.7)+.013,rng.choices([0,1,2],[.75,.22,.03])[0])
        def lower(t):
            p=on(t,lo)
            k=slide(s,abs(p.x),p.z-.45)
            return V((p.x,k.y-.044,p.z-.12))
        stroke('Waterline'+where,E,[lower(j/91) for j in range(92)],lambda t:.092+.21*sin(t*pi),water,par=par)
        stroke('Shallows'+where,E,[lower(.16+.46*j/47)-Y*.26+Z*.12 for j in range(48)],lambda t:.016+.081*sin(t*pi),pearl,par=par)
        stroke('Kohl'+where,E,[lower(.37+.63*j/45)-Z*.51-Y*.1 for j in range(46)],lambda t:.035+.44*t,burg,par=par)
        for j in range(28):
            t=.22+.77*((j+.57)/28)**.78
            p=lower(t)-Z*.48
            d=V((s*(-.8+3.4*t+rng.uniform(-.4,.4)),-2.39,-2.15+1.17*t+rng.uniform(-.51,.3)))*rng.uniform(.65,1.32)
            tails.add(smooth([p,p+d*.47+Z*.25,p+d],5),lambda v:.088*(1-v*v)+.016,rng.choice((1,1,2)))
        def crease(t):
            p=on(t)
            z=p.z+2.79+.68*sin(t*pi)
            return slide(s,abs(p.x),z,-.08)
        stroke('Lid crease'+where,E,[crease(t/60) for t in range(61)],lambda t:.017+.189*sin(t*pi)**.71,line,par=par)
        def brow(u,v,dy=-.09):
            x=13.73+39.85*u
            z=1659.02+14.15*u+2.39*sin(pi*u)-4.02*u**7+(.4+.92*(1-u)+3.52*(max(.0,sin(u*pi))**.62))*(v-.5)
            return slide(s,x,z,dy)
        browtone=mat('Pencil underpainting',0x43343c,.61,vert=True)
        grid('Brow'+where,E,brow,38,5,browtone,paint=lambda u,v,p:tint(0x35232e,0x996f6c,.94*gauss(u/.2)+.15*v),flip=s<0,n=1,par=par)
        hair=LineSet('Eyebrow hairs'+where,E,brows,par=par)
        for b in range(154):
            u=rng.uniform(0,.939)
            v=rng.uniform(-.13,1.15)
            du=min(rng.uniform(.12,.236)*(.35+.81*sqrt(u)),1.06-u)
            dv=.64-.79*u+.51*(.5-v)+rng.uniform(-.28,.2)
            p=[brow(min(1.023,u+t*du),v+t*dv+.12*sin(pi*t),-.18-.17*sin(t*pi)) for t in np.linspace(0,1,7)]
            r=rng.uniform(.036,.12)
            hair.add(p,lambda t:r*(1-.98*t**1.62),rng.randrange(4))
