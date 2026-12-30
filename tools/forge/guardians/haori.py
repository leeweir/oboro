"""The crane haori. A cut and frayed panel, embroidered on both faces."""
from finish import *
from pleats import rag,fringe_edge

def brocade():
    m=textile('月鹤   /   Faded damask',0x531f28,.668,sheen=.127,depth=.37,pattern=177,
              scale=29,chafe=.154,vert=True,uv=True)
    co=texcoord(m,'UV',-3159,2946)
    u,v,_=vec_sep(m,co,-2841,2941)
    # A loose, nearly effaced lozenge among the interlocking shippo.
    md=lambda op,a,b,x,y:mathnode(m,op,a,b,x,y)
    x=maths(m,'COSINE',md('MULTIPLY',u,106.2,-2620,2920),-2441,2907)
    z=maths(m,'COSINE',md('MULTIPLY',v,106.2,-2620,2711),-2441,2686)
    diamond=md('ADD',x,z,-2194,2831)
    k=maths(m,'ABSOLUTE',diamond,-1983,2748)
    band=curve(m,k,[(.003,.891),(.066,1.176),(.103,1.378),(.13,.748),(.29,.84),(.61,1.229),(.81,1.),(1.67,.911)],-1736,2671)
    hue=bs(m).inputs['Base Color'].links[0].from_socket
    pattern=mixers(m,hue,band,.686,-804,2616,'MULTIPLY')
    cloth=noise(m,18,5,x=-1818,y=2214,rough=.636,distort=.239)
    value=curve(m,cloth,[(.233,.985),(.464,.123),(.511,.096),(.713,.677)],-1544,2118)
    put(m,'Base Color',mixers(m,pattern,rgba(0x271c23),value,-351,2246))
    return m

threads=[mat('月鹤   /   fray '+str(i),c,.739,bump=.193,sheen=.091) for i,c in
         enumerate([0x401a27,0x23171a,0x864f4a,0x5c2732,0x4c2123,0x2d1b1f])]
def plane(u,t):
    """Lower and upper hems on the bias in the action pose. v=0 at neck."""
    f=u*2-1
    if hero:
        # Barrel along the shoulder before catching wind.  A broad section
        # downwind keeps the silhouette of the crane legible over the saya.
        h=ramp(0,.16,t)
        x=mix(-156+850*t+257*t*t,146+1113*t+86*t*t,u)
        x+=28*sin(7.1*t+1.63*u)*h+6.73*sin(4.3*f+8.3*t)
        z=mix(1323-1436*t+569*t*t,1388+49*t-389*t*t,u)
        x+=128*t*t*(1-f*f)
        z+=102*(1-f*f)*exp(-10*t)+29*sin(8.2*t+f)*h+8*sin(f*5-t*7)
        y=8.6+226*t+107*t*t+(159-138*t)*(1-f*f)+16*sin(t*8.3-f*4)
        y+=146*ramp(.005,.265,t)+83*gauss((t-.66)/.26)
        y+=51*sin(10*t+1.74*f)*t+59*t*gauss((u-.017)/.234)
        y+=144*gauss((t-.89)/.19)*gauss((u-.137)/.341)
        return V((x,y,z))
    z=1468-1012*t-48*f*f+8.4*sin(5.3*f-3*t)
    z+=7.4*sin(7.17*f-t*.41)*t+115*(1-u)*t**2.12
    x=-f*(154+178*t)+4*sin(6*t+f*3.71)
    y=113+135*sin(t*pi*.614)+68*t-61*f*f-20*f**8
    y+=42*ramp(.176,.446,t)
    return V((x,y,z))

def wave(u,t):
    base=plane(u,t)
    f=u*2-1
    # Several scales of folds. A high crease comb at the shoulder; broad
    # travelling folds on the field; tightly curled edges.
    a=13.7*pi*u+t*1.633+.611*cos(15.6*u-2.7*t)
    b=9.81*u+4.74*t
    m=.614*sin(a)+.313*cos(2*a+1.47*t)+.263*sin(5*b-7*t)+.134*sin(8*b-31*t)
    j=.51*cos(6.34*pi*u+2.54*t)+.226*sin(12.41*pi*u-4*t)
    strength=(14+16*t+11*abs(f)**3)*(1-.44*ramp(.14,.51,t)*ramp(1,.773,t))
    if hero:
        m=.53*m+.68*sin(8.37*pi*u+t*4.7+1.87*sin(2*u+4.93*t))
        base.y+=m*strength+32*j*arch(t)+17.3*sin(2.7*u+19*t)*t
        base.x+=f**5*(m+1.74*j)*14*t
        base.z+=m*(4+23*t**2.53)+21.44*j*t
    else:
        base.y+=(m+j)*strength+18.74*sin(12.2*u+1.274*t)*t
        base.x+=m*(1.87+8.11*f*f*t)
        base.z+=7.74*m*t
    return base

def coat():
    g=C8+'/8.1   |   月鹤羽织'
    p=joint('S08   |   The Crane',g,O,size=165)
    rng=Random(2274)
    matl=brocade()
    tears=[(rng.uniform(.008,.993),rng.uniform(.024,.116),rng.uniform(.002,.009)) for i in range(24)]
    def length(u):
        if hero:
            k=1-.134*gauss((u-.132)/.105)-.083*gauss((u-.543)/.062)-.05*gauss((u-.771)/.044)
            k+=.025*sin(8.57*pi*u+1.826)
        else:
            k=1-.172*gauss((u-.114)/.24)-.045*gauss((u-.436)/.104)-.205*gauss((u-.944)/.131)
            k+=.053*sin(4.57*pi*u+1.43)
        k-=sum(h*gauss((u-a)/w) for a,h,w in tears)
        k+=.031*rag(u,.28)+.013*sin(119*u)+.0085*sin(471*u+1.83*sin(83*u))
        if hero:
            # Keep the torn ends downwind of the bird. The long tears belong
            # to the free ends, away from the double layer of embroidery.
            k=max(k,.783+.117*ramp(.211,.429,u)*ramp(.827,.686,u)+.012*sin(113*u))
        return clamp(k,.612,1.055)
    def drape(u,v):
        t=v+(length(u)-1)*(ramp(.656,1,v)**1.27 if hero else ramp(.586,1,v)**1.26)
        f=2*u-1
        shift=f**13*(.0189*rag(v,2.09 if u>.5 else 1.29)+.0084*sin(57*v))*v
        if hero:shift+=.007*ramp(.86,1,v)*sin(u*27.13)
        return wave(u+shift,t)
    def paint(u,v,q):
        e=abs(u*2-1)
        light=(.714+.132*cos(13*u+3*v)+.204*arch(v)+.229*sin(6.2*u-1.43*v))*(.66+.34*ramp(0,.141,v))
        edge=.481*e**24+.927*ramp(.912,1,v)
        return (light+.76*edge,light*.904+1.63*edge,light*.911+.566*edge)
    nu,nv=(354,229) if not fast else (224,133)
    vert=[];colors=[];faces=[];uv=[]
    # A frayed bottom, a few loose loops and narrow slits at points of stress.
    cuts=set()
    for j in range(232):
        u=rng.random();v=1-rng.random()**2.284*.117
        k=rng.randint(0,1);h=rng.randint(0,2)
        if j<61:
            u=(1 if j%2 else 0)+(-1 if j%2 else 1)*rng.uniform(.001,.022)
            v=rng.uniform(.19,.97)
        if hero and .23<u<.767:v=.981+(v-.883)*.187
        for a in range(-k,k+1):
            for b in range(-h,h+1):cuts.add((round(u*nu)+a,round(v*nv)+b))
    used=set()
    for i in range(nu+1):
        for j in range(nv+1):
            u,v=i/nu,j/nv
            q=drape(u,v)
            vert.append(q);colors.append(paint(u,v,q))
            uv.append(((u-.5)*(.38+v*(.626 if hero else .363)),v*(1.21 if hero else 1.03)))
            if i and j and (i,j) not in cuts:
                ix=i*(nv+1)+j
                face=(ix-nv-2,ix-1,ix,ix-nv-1)
                faces.append(face);used.update(face)
    order=sorted(used);ids={q:i for i,q in enumerate(order)}
    mesh('Haori   /   battered silk',g,[vert[i] for i in order],[tuple(ids[q] for q in f) for f in faces],
         matl,par=p,colors=[colors[i] for i in order],uv=[uv[i] for i in order],thick=1.363,n=1,flip=studio)
    for s in both:
        u=(s+1)/2.
        for j in range(3):
            path=samples(lambda v:drape(u-(.0021+.00298*j)*s,v),nv)
            pipe('Haori   /   selvedge',g,path,1.432 if j==1 else .891,threads[[2,1,3][j]],p)
        fringe_edge('Haori   /   edge threads',g,p,lambda t:drape(u,t),
                    lambda v:unit(drape(u,v)-drape(u-.02*s,v)),threads,seed=54+s,count=282,long=17.1)
    fringe_edge('Haori   /   frayed edge',g,p,lambda u:drape(u,1),
                lambda u:unit(drape(u,1)-drape(u,.977)),threads,seed=37,count=636,long=47.)
    for j in range(67):
        t=rng.uniform(.002,.998)
        width=rng.uniform(.0005,.0065)
        reach=rng.uniform(6.34,58.11)
        def shred(u,v):
            a=t+width*(2*u-1)*(1-v**2.06)
            e=drape(a,1.)
            d=unit(e-drape(a,.961)).lerp(-Z,.057 if hero else .307)
            return e+d*(v*reach-8.3)+Y*4.17*sin(v*7.3+22*t)+X*6.17*sin(v*4+t*14.1)*v
        grid('Haori   /   torn ribbon',g,shred,5,13,rng.choice(threads),par=p,n=1,thick=.489)
    phase('Haori')
    if feature('crane'):
        import crane
        crane.embroider(g,p,vert,faces)
