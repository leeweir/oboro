"""Sakuya. Smoked blue armour with overlapping lames, one large left sode,
and a suspended crescent with a concave, hand-worn inner edge."""
from finish import *
from bindings import braid,bow,fringe
midnight=[forge('Sabi   /   lacquer '+str(i),c,.409 if i!=3 else .371,.659,wear=.525,under=0x966947,
                coat=.191,scale=116,depth=.147,flow=(1.61,1.41,.41))
          for i,c in enumerate([0x252531,0x292938,0x242530,0x2d2d3b,0x1c1c26,0x3d3e48])]
reliefbronze=forge('Sabi   /   worn copper',0x96633a,.399,.789,wear=.743,under=0xb28b63,scale=143,burn=0x352829)
ochre=forge('Sabi   /   gilt edge',0xd0a764,.349,.904,wear=.631,under=0xa97844,scale=176,burn=0x413533)
moon=forge('Sakuya   /   broken moon',0xbe8f4e,.339,.859,wear=.683,under=0xd4b180,burn=0x604125,depth=.164,scale=91)
tagane=forge('Sakuya   /   rivets',0xc4a175,.344,.798,wear=.514,under=0xedc783,burn=0x34261c,depth=.113,scale=228)
mauve=textile('Sakuya   /   dark satin',0x1c1d2b,.677,pattern=185,chafe=.124,vert=True,sheen=.108,depth=.33)
redrope=[mat('Sakuya   /   odoshi '+str(j),c,.555,sheen=.166,spec=.314,bump=.251)
         for j,c in enumerate([0x381114,0x652621,0x7e3027,0x83342e,0x2b1011,0x9a4d38])]
claret=textile('Sakuya   /   knot',0x61231f,.571,sheen=.126,pattern=183,chafe=.067,vert=True)
def crescent(parent,center,M=front,*,alone=False):
    g=C4+'/4.4   |   朔月'
    p=joint('Tsuki   /   crescent',g,center,M,parent)
    r,b=31.82,24.5
    D=V((-12.,5.84,0.))
    k=D.length
    dist=(r*r-b*b+k*k)/(2*k)
    start=atan2(D.y,D.x)
    phi=acos(dist/r)
    chi=acos((dist-k)/b)
    def arc0(t,a):
        u=start+a+t*(tau-2*a)
        return V((cos(u),sin(u),0))
    def body(u,t):
        a=arc0(t,phi)*r
        c=D+arc0(t,chi)*b
        out=a.lerp(c,.5-.5*pwr(cos(u*tau),.741))
        out.z=(a-c).length*.347*pwr(sin(u*tau),.619)
        return out
    grid('Tsuki   /   crescent',g,body,29,82,moon,wrap=True,par=p,n=1,flip=True)
    for i,u in enumerate([.081,.139,.403,.456,.574,.912]):
        pipe('Moon   /   rolled edge',g,samples(lambda t:body(u,t),74),lambda t:(.717 if i%2==0 else .358)*arch(t)**.622,ochre if i%2==0 else brass,p)
    rng=Random(637)
    n=Batch('Moon   /   aged spots',g,[brass,bronze,foil,iron],p)
    for i in range(191):
        u=rng.uniform(.08,.451)
        t=rng.uniform(.064,.926)
        w=rng.uniform(.13,.491)
        n.bead(body(u,t),(w,w*1.063,w*.562),rng.choice([0,1,2,0]),k=6,h=3)
    n.finish()
    hoop('Moon   /   eye',g,V((0,35.42,0)),4.67,1.47,brass,ry(pi/2),32,8,par=p)
    hoop('Moon   /   jump ring',g,(0,42.5,0),7.76,1.971,ochre,nu=36,nv=9,par=p)
    if alone:
        braid('Moon   /   knotted strap',g,p,[(0,44,0),(-3,57,1),(-6,78,0),(-12,112,0),(-7,125,-2),(2,128,-1),(9,121,1),(11,108,2),(7,78,1),(5,55,0),(0,45,0)],
              3.271,wax,loop=True)
        for j in range(4):
            hoop('Moon   /   tie',g,(0,52+4*j,0),8.03,2.774,wax[j],rx(pi/2)@ry(j*.31),31,7,par=p)
    return p
def course(g,p,name,F,n,*,closed=False,wide=False,seed=57,laced=False):
    # F(u,v,offset) interpolates across and then up one curved plate.
    rng=Random(seed)
    row=Batch(name+'   /   scales',g,midnight,p)
    pins=Batch(name+'   /   hollow rivets',g,[tagane,bronze,foil,ochre,black],p)
    lines=LineSet(name+'   /   brass edging',g,[bronze,reliefbronze,ochre,brass,midnight[5],black],par=p,res=1)
    grid(name+'   /   leather lining',g,lambda u,v:F(u,v,-1),n*5,8,midnight[4],wrap=closed,par=p,bev=.873,thick=4.72)
    for j in range(n):
        touch=rng.uniform(.971,1.852)
        def cut(u,v):
            t=abs(v*2-1)**6
            a=j+.018+.964*u+.027*(.5-u)*t
            b=.034+.932*v+.032*(.5-v)*abs(2*u-1)**6
            return F(a/n,b,touch+.576*arch(u)+.524*(1-v))
        row.grid(cut,8,7,rng.choice([0,1,1,2,3,2]))
        if j or closed:
            lines.add(samples(lambda t:F(j/n,t,1.7),9),.717,5)
            lines.add(samples(lambda t:cut(.019,t),9),.269,4)
        for i in range(2 if wide else 1):
            if i and j%2:continue
            u=(.5+j)/n
            a=.216 if not i else .791
            if wide and (j==0 or j==n-1):u=(.751 if not j else n-.751)/n
            pos=F(u,a,2.7)
            r=2.853 if wide else 2.574
            pins.bead(pos,1.259*r,1,k=9,h=5)
            pins.bead(F(u,a,4.023),r,0,k=11,h=6)
            if wide:pins.bead(F(u,a,5.74),r*.491,2)
    row.finish(thick=2.867,rim=midnight[4],bev=.587)
    for v,k,idx,h in [(0,3.172 if wide else 2.017,0,1.661),(.029,1.77 if wide else .862,2 if wide else 1,3.135),
                       (.078,.771,2 if wide else 0,2.917),(.976,1.591,1 if wide else 5,.81)]:
        lines.add(samples(lambda u:F(u,v,h),n*6,closed),k,idx,closed)
    if not closed:
        for s in both:
            edge=.5+s*.493
            lines.add(samples(lambda t:F(edge,t,1.122),11),3.016 if wide else 1.874,1)
            lines.add(samples(lambda t:F(edge-s*.009,t,3.716),11),1.071 if wide else .697,2)
            if wide:
                for j in range(2):
                    a=[(.011,.47),(.026,.426),(.031,.371),(.029,.307),(.048,.331),(.06,.29),(.057,.213),(.071,.241),(.084,.204),(.093,.144),(.114,.117),(.134,.051)]
                    lines.add([F(edge-s*x,h,3.18+j*1.311) for x,h in smooth(a,29)],2.43 if not j else .92,0 if not j else 2)
            if laced:
                u=.5+s*.361
                for i in range(2):
                    v=.128+.681*i
                    pins.bead(F(u,v,2),(6.548,5.116,6.326),4)
                    if not i:
                        for k in both:
                            lines.add([F(u+k*.016,v0,h) for v0,h in [(.218,2.),(.176,5.71),(.089,8.29),(-.047,8.81),(-.18,6.421),(-.301,-2.4)]],2.54,5)
                        braid('Odoshi   /   fastening',g,p,[F(u,v0,h) for v0,h in [(.203,1.),(.149,6.18),(.074,9.13),(-.027,9.041),(-.141,7.941),(-.256,3.61),(-.331,-3.451)]],3.642,redrope,thread=False,pitch=5.216)
    pins.finish()
    return F
def sode(parent,center,M):
    g=C4+'/4.3   |   片袖'
    p=joint('Sode   /   left',g,center,M,parent)
    def blank(u,t,h=0):
        a=(2*u-1)*1.131
        r=99.24+12.647*t
        x=r*sin(a)
        y=r*.84*(1.-cos(a))-.721*h-57.11-73.*t-13.36*arch(t)
        z=105-198*t+22.101*arch(t)**.783-12.5*(1.-t)*(1-cos(a))
        return V((x+h*sin(a),y,z+h*.417*(1.217-t)))
    for j in range(5):
        def F(u,v,d):
            t=.245+.191*j-.245*v
            return blank(u,t,d+12.84*(1-v))
        course(g,p,'O-Sode   '+str(1+j),F,7,wide=True,laced=True,seed=380+j)
    for s in both:
        guide=[blank(.5+s*.471,q,-18)+Y*13 for q in (.041,.312,.51,.762,.968)]
        braid('Sode   /   seam',g,p,guide,5.981,redrope)
        for j in range(4):
            q=blank(.5+s*.482,.173+j*.211,-18)
            braid('Sode   /   hook',g,p,[q-X*s*7,q+X*s*9-Y*6,q+Y*13+X*13*s,q+Y*22,q-X*s*6+Y*14],3.111,redrope)
    return p
