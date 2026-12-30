"""The remnant of a torn shinku battle standard. The mon is a shader
constructed from the dart positions in the UV weave, not a decal image."""
from finish import *
from pleats import rag,fringe_edge
def wornmon():
    m=textile('Shinku   /   tattered banner',0x5b1420,.685,sheen=.093,depth=.356,scale=23,chafe=.218,pattern=137,vert=True)
    uv=texcoord(m,'UV',-3250,2721)
    x,y,_=vec_sep(m,uv,-3020,2860)
    md=lambda op,a,b,x,y:mathnode(m,op,a,b,x,y)
    r=maths(m,'SQRT',md('ADD',md('MULTIPLY',x,x,-2815,3240),md('MULTIPLY',y,y,-2817,3050),-2611,3155),-2424,3101)
    angle=md('ARCTAN2',y,x,-2777,2816)
    theta=md('PINGPONG',md('ADD',angle,pi*.8,-2579,2804),pi/8,-2392,2776)
    q=md('MULTIPLY',maths(m,'COSINE',theta,-2157,3080),r,-1949,3130)
    h=md('MULTIPLY',maths(m,'SINE',theta,-2157,2865),r,-1937,2884)
    w=curve(m,q,[(0,.0),(.102,.021),(.68,.241),(.801,.239),(.891,.203),(.946,.149),(.982,.087),(.997,0)],-1694,3319)
    petal=md('LESS_THAN',h,w,-1405,3031)
    petal=md('MULTIPLY',petal,md('GREATER_THAN',q,.12,-1675,2754),-1200,2881)
    petal=md('MAXIMUM',petal,md('LESS_THAN',r,.081,-1893,2524),-988,2697)
    fade=noise(m,143,5,x=-1497,y=2473,rough=.717,distort=1.11)
    factor=md('MULTIPLY',petal,curve(m,fade,[(.213,0),(.376,.101),(.455,.418),(.719,.873)],-1123,2289),-741,2509)
    base=bs(m).inputs['Base Color'].links[0].from_socket
    put(m,'Base Color',mixers(m,base,rgba(0xbd8247),factor,-341,2144))
    put(m,'Metallic',md('MULTIPLY',factor,.484,-253,2354))
    return m
def cape(waist,wm):
    g=C8+'/8.1   |   千切羽织'
    p=joint('The standard   /   破旗',g,O,size=164)
    rng=Random(63)
    nu=314;nv=159
    tears=[(.078,.143,.009),(.115,.12,.012),(.179,.091,.007),(.254,.194,.011),(.308,.079,.005),
           (.38,.111,.01),(.434,.168,.007),(.476,.071,.009),(.573,.153,.017),(.641,.204,.015),(.698,.071,.008),
           (.849,.132,.007),(.916,.118,.013),(.947,.19,.011),(.984,.114,.005)]
    def drop(u):
        g=.04*rag(u,.45)+.023*sin(56.12*u+1.66*sin(98*u))-.016*sin(152*u)
        g+=.019*sin(305*u)**4+.009*cos(704*u)
        return g-.61*sum(depth*gauss((u-pos)/width) for pos,depth,width in tears)
    def billow(u,t):
        f=u*2-1
        a=sin(pi*f*.47)
        # Folds open under their own weight from four attachment points.
        m=sin(10*pi*f+t*2.54)*.3+sin(7*pi*f-.9*t+sin(4*f+t*4))*.7+.19*cos(21*pi*f+t*.7)
        m+=.12*cos(31*pi*f+3*t)+.134*cos(25*pi*f-4*t)
        x=(265+218*t+60*t*t)*(.713*f+.287*a)
        y=199+162*t-174*f*f-106*f**4+26*sin(t*4.1)
        z=1621-1379*t+23.17*sin(f*6.14+t*1.368)+12*sin(f*4.3-t*3.16)
        if hero:
            z-=111
            k=ramp(-.48,1,f)
            x+=(381+442*k)*t**1.82-87*t
            x+=36*t*sin(t*10.5+f*3)+74*t*k
            z+=(366*k+151*k*k)*t**2.13-35*sin(6*t+f)
            y+=204*t+164*t*k-81*t*t*k+70*sin(3*f-t*4.1)*t
            # Wrap round the rear calf, then furl back at the free corner.
            y+=154*t*gauss((x-407)/269)
            y+=37*sin(f*11+t*8)*t
            x+=65*t*gauss((f-1)/.336)
            x-=44*k*t
            z+=32*t*sin(15*f+4*t)
        else:
            y+=ramp(.233,.562,t)*(71+72*f*f)
            x+=74*f*t
        amp=17+46*t
        x+=(f**5)*m*28*t
        y+=m*amp*(.65+.35*(1-f*f))
        z+=m*(5+30*t*t)+26*cos(f*12.3+9*t)*t
        return V((x,y,z))
    def drape(u,v):
        t=v+(v**4.421)*drop(u)
        weight=v**1.81*(abs(u*2-1)**12)
        return billow(u+weight*.016*rag(v),t)
    def palette(u,v,q):
        dirt=1-.48*(v**7.12)-.25*abs(2*u-1)**22
        k=(.58+.53*ramp(.01,.187,v))*dirt*(.98+.27*sin(43*u+v*2))
        return (k,k*.87,k*.86)
    def mark(u,v):
        x,y,z=billow(u,v)
        if hero:
            f=(x-781)/107;h=(z-614)/106
            return (f-.059*h+.019*sin(y*.041),h+.056*f+.046*cos(y*.031))
        return (x/153,(z-581)/162)
    # Sparse holes, with denser wear at the hem. Keep a stable material field
    # across the gaps so the jacquard follows each surviving strip.
    verts=[];uv=[];colors=[]
    cuts=[]
    for i in range(178):
        u=rng.random();v=1-.36*rng.random()**2.46
        du=rng.uniform(.001,.005)
        cuts.append((u,v,du,du*rng.uniform(1,3.1)))
    faces=[];used=set()
    for j in range(nv+1):
        for i in range(nu+1):
            u,v=i/nu,j/nv
            q=drape(u,v);verts.append(q);uv.append(mark(u,v));colors.append(palette(u,v,q))
            if i and j:
                omit=(v>.614 and (uv[-1][0]**2+uv[-1][1]**2>1.21) and any(abs(u-a)<dx and abs(v-b)<dy for a,b,dx,dy in cuts))
                if omit:continue
                ix=j*(nu+1)+i
                face=(ix-nu-2,ix-nu-1,ix,ix-1)
                faces.append(face);used.update(face)
    order=sorted(used);idx={k:i for i,k in enumerate(order)}
    cape=mesh('Banner   /   破锦 • 家纹',g,[verts[i] for i in order],[tuple(idx[q] for q in f) for f in faces],
        wornmon(),par=p,n=1,thick=1.54,uv=[uv[i] for i in order],colors=[colors[i] for i in order])
    for s in both:
        a=(s+1)*.5
        for j in range(3):
            path=[drape(a-s*(.0063+j*.00317),i/nv) for i in range(nv+1)]
            pipe('Banner   /   selvage'+side(s),g,path,1.324 if not j else .859,cords[0] if j<2 else cords[1],p)
    fringe_edge('Banner   /   fray',g,p,lambda t:drape(t,1),lambda t:unit(drape(t,1)-drape(t,.974)),cords[:3]+[cords[4]],seed=49,count=471,long=39)
    # stray strips hanging from the longest split ends
    for i in range(32):
        t=rng.uniform(.012,.987)
        width=rng.uniform(.00074,.007)
        l=rng.uniform(.014,.05)
        def strip(u,v):
            a=t+width*(2*u-1)*(1-v**2.17)*.791+.003*v*sin(t*80+v*4)
            return billow(a,.977+drop(t)+v*(l+.026))+Y*(5.3*sin(9*v+t*4))
        grid('Banner   /   ribbon',g,strip,4,12,cords[4],par=p,n=1,thick=.7)
    phase('Brocade')
