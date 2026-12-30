"""Raijin body sculpt. A continuous shoulder-to-belly form assembled from
section curves and muscle displacement fields, joined at the deltoids and
relaxed only at the seams. The vertex tints and relief survive subdivision.
"""
from finish import *
from anatomy import living
from deva import ga
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
g=gauss
leftmark=forge('Old injury   /   muted cinch',0x734934,.516,.071,coat=.081,depth=.08)
lip=mat('Raijin   /   healed tissue',0x552f25,.486,sss=.087,bump=.371)
swirl=forge('Raijin   /   faded meander',0x98784f,.537,.372,wear=.471,under=0x535947,depth=.097)
def earthen():
    m=living('Arita   /   weathered jade skin',0x525e52,.412,True,.061)
    co=texcoord(m,'Object',-2564,1410)
    v=vmath(m,'MULTIPLY',co,(1.02,1.394,1.034),-2317,1463)
    fiss=node(m,'ShaderNodeTexVoronoi',-2004,1769)
    fiss.feature='DISTANCE_TO_EDGE'
    wire(m,v,fiss.inputs['Vector']);fiss.inputs['Scale'].default_value=32.67
    fine=curve(m,fiss.outputs['Distance'],[(.002,.683),(.012,.167),(.079,0)],-1724,1689)
    x,y,z=vec_sep(m,co,-2261,2524)
    # Interrupted lozenges, like old ritual ink under the skin.
    x=mathnode(m,'ADD',x,mathnode(m,'MULTIPLY',y,.566,-2063,2241),-1837,2487)
    def cosine(a,strength,X,Y):
        return maths(m,'COSINE',mathnode(m,'MULTIPLY',a,strength,X-231,Y),X,Y)
    bumpfield=noise(m,21.8,4,coord=co,distort=.191,x=-1731,y=3031)
    x=mathnode(m,'ADD',x,mathnode(m,'MULTIPLY',bumpfield,.019,-1443,2936),-1224,2700)
    a=cosine(x,138.814,-1423,2514)
    b=cosine(z,145.898,-1423,2271)
    c=maths(m,'ABSOLUTE',mathnode(m,'ADD',a,b,-1158,2448),-944,2451)
    ornament=curve(m,c,[(.0,.51),(.067,.12),(.271,.045),(.33,.22),(.397,.041),(.882,.0)],-732,2453)
    tone=noise(m,8.7,4,coord=co,distort=.541,x=-1972,y=1113)
    shade=curve(m,tone,[(.353,.538),(.556,.076),(.74,.321)],-1641,1127)
    factor=mathnode(m,'MULTIPLY',shade,ornament,-931,1138)
    cp=bs(m).inputs['Base Color'].links[0].from_socket
    col=mixers(m,cp,rgba(0xb89657),factor,-291,1233)
    put(m,'Base Color',mixers(m,col,rgba(0x423e34),fine,-32,884))
    norm=bs(m).inputs['Normal'].links[0].from_socket
    mid=relief(m,ornament,.167,1.033,-174,-731,norm)
    cracks=relief(m,fine,.213,.476,144,-916,mid)
    grain=noise(m,157,6,coord=co,rough=.696,distort=.714,x=-1115,y=-1341)
    relief(m,grain,.364,.467,361,-1251,cracks)
    put(m,'Coat Weight',.162);put(m,'Coat Roughness',.318)
    return m
moss=earthen()
sinew=living('Arita   /   old sage',0x666e5e,.456,False,.054)
# (z relative to girdle, half-width, frontmost y, backmost y)
ribs=[(-216,183,-167,176),(-125,284,-216,218),(-12,319,-249,226),(49,341,-299,237),
      (133,374,-347,241),(205,379,-369,248),(282,365,-347,253),(356,344,-315,261),
      (401,356,-296,269),(481,369,-278,268),(542,379,-261,263),(604,401,-246,261),
      (656,373,-229,239),(701,322,-193,227),(743,247,-169,201),(792,152,-142,166),
      (852,119,-103,126),(913,95,-84,94),(986,61,-71,37)]
def belly(x,z):
    a=abs(x);s=sgn(x)
    # Sternal line, two pectoral pads and the raised lower tendon of each.
    slope=-.281*a+466+4*s+.00161*(a-169)**2
    bottom=z-slope
    fold=g(bottom/14.43)*g(((a-187)/149)**2)
    pec=g(((a-184)/160)**2)*g((bottom-72.4)/103.4)
    sternum=g((a/21.411)**2)*g((z-531)/116)
    upper=ga(a,z,184,608,169,84)
    notch=ga(a,z,0,692,41,36)
    armpit=g((a-.421*z-41)/13)*g((z-534)/80)
    bind=ga(a,z,293,529,56,69)
    clav=g((z-671-.321*a+1.96*s)/18)*g(((a-139)/125)**2)
    # Slanting obliques and the heavy lower belly rolling over the waistband.
    cross=ga(a,z,265,354,64,116)
    crease=g((z-423+.411*a)/16)*g((a-257)/48)
    crease2=g((z-368+.457*a)/9.86)*g((a-251)/46)
    upper_abs=ga(a,z,86,376,126,83)
    line=g((z-293-.048*a)/17)*g((a/192)**2)
    pad=ga(a,z,73,238,151,136)
    edge=ga(a,z,224,223,83,79)
    belly_button=ga(x,z,5,205,18.241,8.77)
    navel=g((z-205-.17*a)/3.85)*g((a/51)**2)
    bunch=g((z-116-.208*a)/18)*g(((a-142)/103)**2)
    split=g((a/11)**2)*g((z-375)/88)
    jaw=ga(a,z,4,849,96,113)
    neck=g((a-47-.464*(z-708))/28)*g((z-772)/111)
    throat=g(a/27)*g((z-777)/39)
    fat=ga(a,z,217,112,111,56)
    d=(25.31*fold-98.17*pec+13.147*sternum-33.86*upper+13.02*notch+13.57*armpit
        -26.831*bind-18.362*clav-17.531*cross+11.221*crease+3.21*crease2
        -29.76*upper_abs+6*line-21.76*pad-11.437*edge+21.41*belly_button+8.161*navel
        +9.173*bunch+5.24*split+12.44*jaw-19.231*neck-9.41*throat-4.141*fat)
    # Scars have one inset lip and a second, lighter healed edge.
    old1=g((z-449-.967*x+.001771*x*x)/4.617)*g(((x+133)/107)**2)
    old2=g((z-467-.521*x+.00094*x*x)/4.171)*g(((x+186)/112)**2)
    d+=2.41*old1+3.57*old2
    spot=g(((a-202)/26)**2)*g(((z-487+s*5)/21)**2)
    d-=5.461*spot
    k=1-.62*fold-.289*armpit-.281*crease-.169*crease2-.181*line-.763*belly_button-.555*navel-.134*sternum
    k+=.133*pec+.167*clav+.087*upper-.211*bunch-.293*notch-.344*jaw+.123*neck
    k*=1-.181*ramp(174,42,z)
    flushed=spot*.911+old1*.414+old2*.42+ga(a,z,206,497,45,40)*.47
    tint=(k*(.919+.217*flushed),k*(1-.461*flushed),k*(1.04-.391*flushed))
    return d,tint
def back(x,z):
    a=abs(x)
    spine=g(a/23)*g(((z-526)/319)**2)
    erector=ga(a,z,71,316,69,214)
    lat=g(((a-219)/96)**2)*g((z-271-.588*a)/94)
    trap=ga(a,z,117,676,111,131)
    shoulder=ga(a,z,264,543,94,97)
    groove=g((z-299-.825*a)/19)*g((a-197)/101)
    hook=g((z-518-.842*a)/39)*g(((a-165)/111)**2)
    roll=g((z-249+.41*a)/27.9)*g(((a-231)/94)**2)
    d=-32*spine+22*erector+46.78*lat+58.471*trap+46.43*shoulder-17.273*groove-14.722*hook-14.74*roll
    k=.94-.327*spine-.326*groove-.16*hook+.08*lat+.14*trap
    return d,(k*.972,k,k)
def torso(a,z):
    w,y,b=[hermite(z,ribs,j) for j in (1,2,3)]
    x=w*sin(a)
    t=cos(a)
    offset,c=(belly if t>0 else back)(x,z)
    Yc=mix(y,b,.5-.5*pwr(t,.857))
    Yc+=offset*ramp(.01,.567,abs(t))
    return V((x,Yc,z)),c
def point(x,z,extra=0,reverse=False):
    width=hermite(z,ribs,1)
    a=asin(clamp(x/width,-.999,.999))
    if reverse:a=pi-a
    q,_=torso(a,z)
    return q+Y*(1 if reverse else -1)*extra
def build_chest(bag):
    n,r=((186,146) if fast else (281,230))
    verts=[];colors=[]
    for j in range(r+1):
        z=mix(-216,1002,j/r)
        for i in range(n):
            v,c=torso((i/n-.5)*tau,z)
            verts.append(v);colors.append(c)
    bag.form(verts,colors,n,r)
def studs(g,p):
    for s in both:
        x=202*s;z=487-s*5
        def mark(u,v,h=.4):
            theta=u*tau
            dx=V((cos(theta),sin(theta)))*v*(1+.063*sin(6*theta))
            return point(x+dx.x*25.41,z+dx.y*22.61,2.46*(1-v*v)+h)
        def stain(u,v,q):
            h=clamp(1.3*v**1.4-.236)
            return (.891,.24+.76*h,.241+.76*h)
        grid('Arita   /   skin',g,mark,64,14,moss,wrap=True,paint=stain,par=p,n=1,flip=True)
        orb('Arita   /   chest',g,mark(.5,0),(8.142,6.21,7.14),lip,21,14,par=p)
    # Old sword cuts. The second edge catches a narrow pearly glint in moonlight.
    for i in range(2):
        def scar(t,f=0):
            x=mix(-243-51*i,-14-86*i,t)
            z=449+.967*x-.001771*x*x if i==0 else 467+.521*x-.00094*x*x
            return point(x+f,z,.41+f*.227)
        pipe('Sunder   /   healed seam',g,samples(scar,53),lambda t:3.664*arch(t)**.546,lip,p)
        pipe('Sunder   /   edge',g,samples(lambda t:scar(t,3.11),53),lambda t:2.081*arch(t)**.62,leftmark,p)
    pipe('Navel   /   fold',g,samples(lambda t:point(-21+42*t,206.1+5.814*abs(t*2-1),.364),29),lambda t:3.111*arch(t),darkleather,p)


class Sculpt:
    def __init__(self,p):
        self.verts=[];self.faces=[];self.colors=[];self.p=p
    def form(self,v,c,n,r):
        fs=rectfaces(n,r,True)+[tuple(reversed(range(n))),tuple(range(n*r,n*(r+1)))]
        mark=len(self.verts)
        self.faces.extend([tuple(i+mark for i in f) for f in fs])
        self.verts+=v;self.colors+=c
    def union(self,g):
        p=self.p
        o=mesh('Arita   /   力士',g,self.verts,self.faces,moss,par=p)
        if 'coarse' in args:
            attribute(o.data,self.colors)
            return o
        # Bake the union of overlapping volumes once. No live booleans.
        bpy.context.view_layer.objects.active=o
        o.select_set(True)
        data=o.data
        voxelsize=6.31 if fast else 4.741
        data.remesh_voxel_size=voxelsize*L
        data.remesh_voxel_adaptivity=0.
        if hasattr(data,'use_remesh_fix_poles'):data.use_remesh_fix_poles=True
        result=bpy.ops.object.voxel_remesh()
        assert 'FINISHED' in result
        o.select_set(False)
        data=o.data
        if not data.materials:data.materials.append(moss)
        count=len(data.vertices)
        assert count>90000,count
        coords=np.zeros((count,3),'f');data.vertices.foreach_get('co',coords.ravel())
        ed=np.zeros((len(data.edges),2),'i');data.edges.foreach_get('vertices',ed.ravel())
        a,b=ed.T
        wt=np.bincount(ed.ravel(),minlength=count)
        wt[wt<1]=1
        # Broad relaxation at the shoulder seam, light denoising elsewhere.
        w=.48+.41*np.clip((abs(coords[:,0])-.261)/.141,0,1)
        for it in range(22):
            if it==9:
                w=.807*np.clip((abs(coords[:,0])-.187)/.113,0,1)*np.clip((coords[:,2]-.357)/.131,0,1)
            for axis in range(3):
                h=coords[:,axis]
                avg=(np.bincount(a,weights=h[b],minlength=count)+np.bincount(b,weights=h[a],minlength=count))/wt
                h+=(avg-h)*w
        data.vertices.foreach_set('co',coords.ravel())
        data.polygons.foreach_set('use_smooth',np.ones(len(data.polygons),dtype=bool))
        index=KDTree(len(self.verts))
        for i,q in enumerate(self.verts):index.insert(q,i)
        index.balance()
        idx=np.array([index.find(q)[1] for q in coords/L],dtype=int)
        C=np.asarray(self.colors)[idx]
        for it in range(3):
            for axis in range(3):
                v=C[:,axis]
                avg=(np.bincount(a,weights=v[b],minlength=count)+np.bincount(b,weights=v[a],minlength=count))/wt
                v+=(avg-v)*.639
        attribute(data,C)
        data.update()
        if not fast:subdiv(o,1)
        phase('Sculpted',len(data.vertices))
        return o
def arm(bag,s,shoulder,elbow,wrist):
    # A set of joined lofts. The undersurface of the elbow has its own form.
    a,b,c=shoulder,elbow,wrist
    d=unit(b-a);e=unit(c-b)
    f0=a-d*89
    def muscle(pts,keys,swell,normal=-Y):
        n,r=((59,61) if fast else (87,103))
        ax=arc(pts,r)
        fr=transport(ax,normal)
        vertices=[];colors=[]
        for i,(p,(x,y,z)) in enumerate(zip(ax,fr)):
            t=i/r
            r0=hermite(t,keys)
            for j in range(n):
                q=j/n*tau
                v=x*cos(q)+y*sin(q)
                h,k=swell(q,t,v)
                radius=r0+h*ramp(0,.22,t)*ramp(1.,.864,t)
                vertices.append(p+v*radius)
                colors.append((k*.946,k,k*1.036))
        bag.form(vertices,colors,n,r)
    def biceps(q,t,v):
        up=ramp(-.9,.72,v.z)
        front=cos(q)
        center=gauss((t-.61)/.229)
        delt=gauss((t-.211)/.171)
        line=gauss((t-.412-.061*front)/.032)
        tricep=(.42-.56*front+.22*v.z)*gauss((t-.567)/.218)
        tendon=gauss((t-.841-.047*sin(q*2))/.058)
        h=17.81*up*delt+28.14*front*center+29.13*tricep
        h+=6.944*sin(q*3+1.031*t)*center+8.671*sin(3*q+2.16*t)*delt-4.44*line-4.76*tendon
        h+=6.634*gauss((v.z+.31)/.25)*ramp(-.2,1,front)
        h+=5.57*center+9.2*delt-4.45*line-6.467*tendon+11.21*tricep
        h-=6.51*g((v.z+.451)/.122)*g((t-.53)/.166)
        k=.921+.123*delt+.12*tricep+.109*front*center-.243*line-.136*tendon
        return h,k
    def forearm(q,t,v):
        bias=sin(3*q+1.541*t+s)
        lobe=g((t-.391)/.172)
        sinew=gauss((sin(3*q-.631*t)-.61)/.286)*lobe
        h=14.362*bias*lobe+13.631*cos(2*q+t)*lobe-3.741*sinew
        return h,.931+.09*lobe-.151*sinew
    muscle([f0,a,a.lerp(b,.45),b-d*64,b,b+d*36],
        [(0,41),(.09,119),(.151,149),(.232,161),(.319,151),(.435,136),(.591,141),(.709,126),(.841,104),(.926,93),(1,19)],biceps)
    muscle([b-e*68,b,b+e*98,c-e*62,c+e*12],
        [(0,33),(.119,99),(.227,123),(.378,129),(.519,118),(.691,98),(.86,76),(1,59)],forearm)
    # Round the acromion and ease the end of the deltoid into the arm.
    muscle([a+Z*191,a+Z*97,a,a-Z*87,a-Z*174],
        [(0,9),(.076,79),(.192,132),(.371,158),(.51,174),(.75,148),(.899,91),(1,22)],lambda q,t,v:(7*cos(q*2),.967))
    muscle([a-X*s*211+Z*51,a-X*s*89+Z*38,a,a+X*s*109-Z*35],
        [(0,129),(.291,163),(.543,155),(.793,129),(1,42)],lambda q,t,v:(6*cos(q*2),1+.04*sin(q)))
def veins(g,p,tree,limb):
    # Reproject fine repairs directly onto the relaxed volume in both views.
    rng=Random(109)
    old=forge('Kintsugi   /   filings',0xeaa547,.376,.748,wear=.32,under=0xffe78d,coat=.131)
    hot=mat('Kintsugi   /   furnace',0xffb035,.28,.46,glow=.503)
    ls=LineSet('Kintsugi   /   thunder veins',g,[bronze,old,hot,foil],par=p,res=1)
    def sample(pos):
        r,n,_,_=tree.find_nearest(pos*L)
        return (r/L,n)
    def crack(route,w=5.631,twigs=3,bias=0):
        path=arc(route,round(sum((V(b)-V(a)).length for a,b in zip(route,route[1:]))/6.6)+4)
        N=[];P=[];R=[]
        for j,pt in enumerate(path):
            u=j/(len(path)-1)
            w0=w*(.393+.657*arch(u)**.6)*(.66+.363*cos(17*u+.31))
            if j%3==0 or j==0:offset=V((rng.uniform(-1,1),rng.uniform(-1,1),rng.uniform(-1,1)))*w
            q,n=sample(pt+offset*ramp(.0,.121,u)*ramp(1.,.959,u))
            if N and (P[-1]-q).length>51:break
            N.append(n);P.append(q);R.append(w0)
        if len(P)<3:return
        # Three offset ledges, so the hot metal remains visible at grazing angles.
        for i in range(3):
            h=(-.43,.123,.627)[i]
            r=(1.36,.919,.357)[i]
            ls.add([a+n*(w*h+1) for a,n in zip(P,N)],[v*r for v in R],i if i<=1 or not bias else 3)
        for j in range(1,twigs+1):
            k=clamp(round(j*len(P)/(twigs+1)),1,len(P)-2)
            a=P[k];n=N[k]
            f=unit(P[k+1]-P[k-1])
            v=n.cross(f)*rng.choice(both)
            d=unit(v*rng.uniform(.32,.94)+f*rng.choice(both)*rng.uniform(.126,.83))
            size=rng.uniform(42.,104.)
            crack([a,a+d*size*.424+v*w*2.,a+d*size+n*w*2],w*.44,0)
    a,b,c=limb
    x=unit(b-a)
    fc=unit(-Y+x*x.y)
    H=a+fc*132
    crack([point(97,536),point(163,568),point(217,609),point(271,627),a-x*43+fc*124+Z*76,H+Z*12,H+x*133,
           b.lerp(a,.47)+fc*136,b.lerp(a,.27)+fc*112,b+fc*113,b+(c-b)*.32+fc*116],6.7,13)
    crack([point(201,596),point(279,649),a-X*71+fc*81+Z*118,a+Z*142,a+Y*119+Z*104,
           point(253,667,21,True),point(165,653,4,True)],5.128,7,1)
    crack([a+Z*136,a+X*63+Z*111,a+X*103+Z*51,a+X*166-Z*19,a+x*242+X*86],4.21,6,1)
    crack([point(209,681,2,True),point(279,624,1,True),a+Y*174+Z*67,a+Y*175+X*94,
           a.lerp(b,.391)+Y*148+X*86,a.lerp(b,.57)+Y*155,a.lerp(b,.777)+Y*127+X*33,b+Y*106],5.627,11,1)
    crack([point(-242,488),point(-263,486),point(-281,465)],1.84,1)
def sculpt(p,limbs):
    g=C4+'/4.0   |   金身'
    bag=Sculpt(p)
    build_chest(bag)
    for s in both:arm(bag,s,*limbs[s])
    o=bag.union(g)
    studs(g,p)
    veins(g,p,bvh(o),limbs[1])
    return o
