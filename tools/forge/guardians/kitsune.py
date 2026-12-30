"""Sakuya's noh. The porcelain is a curved shell pierced by two pointed
eye sockets. Pigment, lacquer, gilding and fine cracks follow its relief."""
from finish import *
def porcelain():
    m=forge('Gofun   /   ecru porcelain',0xede3db,.343,.041,coat=.249,vert=True,depth=.041,scale=47)
    co=texcoord(m,'Object',-2263,1671)
    wave=noise(m,211,6,coord=co,distort=.461,rough=.765,x=-1942,y=1895)
    worn=curve(m,wave,[(.134,.971),(.291,.307),(.347,.019),(.48,0)],-1604,1867)
    chip=node(m,'ShaderNodeTexVoronoi',-1902,2484)
    chip.feature='DISTANCE_TO_EDGE'
    wire(m,co,chip.inputs['Vector']);chip.inputs['Scale'].default_value=55
    crack=curve(m,chip.outputs['Distance'],[(0,.43),(.009,.12),(.031,0)],-1604,2449)
    stain=mathnode(m,'MULTIPLY',crack,wave,-1173,1991)
    mask=mathnode(m,'ADD',stain,worn,-863,1796)
    old=bs(m).inputs['Base Color'].links[0].from_socket
    vellum=mixers(m,rgba(0xdfd5c7),tintnode(m,x=-981,y=1282),1,-662,1247,'MULTIPLY')
    ivory=mixers(m,old,vellum,.763,-282,1363)
    put(m,'Base Color',mixers(m,ivory,rgba(0x6d4125),mask,-54,1492))
    old=bs(m).inputs['Normal'].links[0].from_socket
    relief(m,mask,.207,.117,-21,-1012,old)
    return m
ceramic=porcelain()
clay=forge('Gofun   /   chipped undercoat',0x705038,.481,.069,wear=.113,coat=.112)
scarlet=forge('Benigara   /   cinnabar',0xac2019,.381,.173,coat=.224,wear=.176,under=0xe2b282,depth=.047,scale=116)
umber=forge('Benigara   /   old red',0x581513,.374,.116,coat=.114,depth=.038)
smile=forge('Benigara   /   lip lacquer',0x9d1915,.264,.107,coat=.474,under=0xe9be71,depth=.036)
nose=forge('Obsidian   /   muzzle',0x251e1e,.283,.328,coat=.424,scale=76,depth=.059)
night=mat('Kitsune   /   recess',0x090609,.71,spec=.048)
burnt=mat('Gofun   /   old craze',0x8a6242,.563,bump=.11)
gilt=forge('Kintsugi   /   powder',0xce9656,.373,.783,wear=.313,under=0x804929,depth=.048)
blue=mat('Fox fire   /   iris',0x4ebdff,.187,.22,glow=2.9,emcolor=0x56c9ff)
white=mat('Fox fire   /   star',0xe1f4ff,.171,.084,glow=5.23,emcolor=0x85d7ff)
g=gauss
def bell(x,z,c,d,s,t):return g((x-c)/s)*g((z-d)/t)
# Heights around the chin, maxilla, brow and hollow ear tips.
width=[(-140,1),(-137,6.6),(-131,13.24),(-114,29.34),(-98,43.47),(-80,56.54),(-59,68.32),
       (-41,75.46),(-25,80.61),(-6,83),(21,83.93),(47,82.553),(78,81.68),(101,80.86),(132,79)]
spine=[(-140,-100.2),(-126,-106),(-110,-108),(-99,-106),(-91,-111),(-80,-112.4),(-69,-111.3),
       (-61,-110.5),(-25,-108.3),(-2,-107.7),(18,-107.4),(34,-106.9),(58,-101.5),(88,-89.7),(139,-75.8)]
def cap(u):
    a=abs(u)
    return hermite(a,[(0,82.78),(.249,82.321),(.336,82.79),(.451,89.57),(.648,111.79),
                       (.789,128.02),(.859,131.51),(.902,129.84),(.956,116.21),(1,91.27)])
def lids(u):
    # Eye bounds in the shell's unrolled x-coordinate, nose to temple.
    h=clamp((abs(u)-.206)/.708)
    center=-22.81+52.98*h+4.31*sin(h*tau)-2.43*arch(h)
    w=7.49*arch(h)**.883*(1+.108*sin(pi*h))
    return center-w,center+w
def form(x,z):
    a=abs(x)
    w=hermite(z,width)
    u=clamp(a/w)
    v=(abs(x)/83.971)
    k=(1-sqrt(max(.026,1-.94*u*u)))
    y=hermite(z,spine)+k*hermite(z,[(-140,1),(-121,17),(-83,37),(-46,52),(5,67),(61,62),(109,57),(134,61)])
    pupil=bell(a,z,42,4,23,10)
    slant=bell(a,z-(a-37)*.412,40,11,34,9)
    malar=bell(a,z,52,-24,28,22)
    muzzle=bell(a,z,20,-68,22,20)
    bridge=bell(a,z,0,-24,10.7,39)
    ridge=bell(a,z,0,-44,13.451,22)
    base=bell(a,z,0,-56,13.341,9.4)
    naris=bell(a,z,10.068,-60.4,5.9,7)
    line=bell(a,z,0,-63.41,7.3,7.1)
    groove=bell(a,z,0,-76,.964,5.1)
    philtrum=bell(a,z,4.473,-79,3.6,6.)
    forehead=bell(a,z,0,47,29,27)
    d=clamp(a/39.62)
    lipline=-86.516+18.81*d**3.417
    top=bell(a,z-lipline,7.72,2.87,9.633,2.167)
    lower=bell(a,z-lipline,0,-3.027,15.61,3.76)
    lowerline=g((z-lipline+8.41)/2.584)*g(a/14.62)
    corner=bell(a,z,34.3,-74.1,8.52,7.81)
    ear=ramp(48,118,z)*ramp(29,61,a)
    raised=g((a-(41.1+.525*(z-74)))/3.651)*ramp(54,89,z)
    tip=bell(a,z,64.7,96,13,21)
    spot=g((z-lipline)/1.811)*g((a/36.16)**3)
    t=clamp((u-.206)/.708)
    lo,hi=lids(u)
    outline=(g((z-hi)/2.651)+g((z-lo)/1.98))*arch(t)**.31
    y+=(-5.731*slant+8.532*pupil-6.511*malar-5.963*muzzle-17.91*bridge-7.117*ridge-10.414*base
        -8.862*naris-7.267*line+1.034*groove-2.24*philtrum-3.412*forehead+1.632*spot
        -2.231*top-3.047*lower+2.513*corner+.951*lowerline+6.027*tip-5.812*raised+5.61*ear-1.34*outline)
    y+=ramp(.731,1,u)*(11-7*ramp(4.,-92,z))+2.316
    q=V((x,y,z))
    k=1.064-.347*pupil-.114*malar-.231*tip-.126*lowerline-.23*corner-.361*spot-.38*outline
    k+=.104*slant+.058*bridge-.247*u**7-.211*ear+.096*raised
    return q,(k,k*.984,k*.962)
def point(x,z,h=0):
    q,_=form(x,z)
    return q-Y*h
def socket(s,t,v,h=0):
    u=.206+t*.708
    lo,hi=lids(u)
    z=mix(lo,hi,v)
    x=hermite(z,width)*u*s
    return point(x,z,h)
def mask(p):
    group=C1+'/1.1   |   白狐'
    N=100 if fast else 157
    lower=73 if fast else 114
    upper=55 if fast else 91
    U=[0]+[.206*t/round(N*.206) for t in range(1,round(N*.206)+1)]
    U+=[.206+.708*t/round(N*.708) for t in range(1,round(N*.708)+1)]
    U+=[.914+.086*t/round(N*.086) for t in range(1,round(N*.086)+1)]
    U=[-x for x in U[::-1] if x!=0]+U
    verts=[];indices=[];colors=[];seam={}
    for row,nu in enumerate([lower,upper]):
        prev=None
        for j in range(nu+1):
            now=[]
            for i,u in enumerate(U):
                if row and j==0 and (abs(u)<=.20601 or abs(u)>=.91399):
                    now.append(seam[i]);continue
                lo,hi=lids(u)
                t=j/nu
                z=mix(hi,cap(u),t) if row else mix(-140,lo,t)
                x=u*hermite(z,width)
                v,c=form(x,z)
                if not row and j==nu:seam[i]=len(verts)
                now.append(len(verts))
                verts.append(v);colors.append(c)
            if prev is not None:
                for i in range(len(now)-1):indices.append((prev[i],prev[i+1],now[i+1],now[i]))
            prev=now
    return mesh('Kitsune   /   porcelain shell',group,verts,indices,ceramic,par=p,n=1,
        colors=colors,thick=3.16,rim=clay,bev=.261)


def enamel(name,group,p,guide,start,mt,*,h=.318,s=1,n=54,k=9,thick=.17,flip=False):
    """Apply a tapered, curved brushstroke to the relief using two edges."""
    a=sbez(guide)
    b=sbez(start)
    def field(u,v):
        x,z=a(u).lerp(b(u),v)
        return point(s*x,z,h+.172*arch(v)*arch(u))
    grid(name,group,field,n,k,mt,par=p,flip=flip!=(s<0),thick=thick,n=1)
def brush(name,group,p,a,b,mt,**opts):
    trans=lambda path:[((x-298)*.361,(413-y)*.361) for x,y in path]
    enamel(name,group,p,trans(a),trans(b),mt,**opts)
def eye(s,p,alone):
    group=C1+'/1.2   |   狐火'
    for j in range(2):
        def rim(t,u):
            q=socket(s,t,j)
            h=arch(t)**.657
            return point(q.x,q.z+(-1+2*j)*(u*(1.912+2.85*t)*h-.341),.24+.416*arch(u)*h)
        grid('Fox   /   eye paint',group,rim,94,8,scarlet,par=p,thick=.227,flip=(j==0)!=(s<0))
        pipe('Fox   /   folded edge',group,samples(lambda t:socket(s,t,j,.043),83),lambda t:.307+.49*arch(t)**.85,umber,p)
    # A curved dark inset sits behind each actual opening; the blue core is recessed.
    lower=stone('Tsukikage   /   dark iris',0x102034,.309)
    pupil=mat('Tsukikage   /   midnight',0x080e16,.542,.047,spec=.134)
    def lens(t,u,r=0):
        k=arch(t)**.63
        w=2*u-1
        q=socket(s,t,.5+w*.693)
        q.y+=6.3-3.741*k*(1-.61*w*w)-r
        return q
    grid('Fox   /   velvet recess',group,lambda t,u:lens(t,u),92,23,pupil,par=p,n=1,flip=s<0,thick=2.3)
    def h(t,u,r):
        q=socket(s,t,u)
        q.y+=3.31-1.361*arch(t)*arch(u)-r
        return q
    glow=mat('Fox fire   /   cold halo',0x7ed9ff,.376,.297,glow=.821,emcolor=0x327dcd,vert=True)
    put(glow,'Emission Color',mixers(glow,tintnode(glow,x=-823,y=663),rgba(0x338cef),1,-282,552,'MULTIPLY'))
    def hot(t,u,v):
        k=bell(t,u,.428,.51,.149,.179)*1.069+.003
        return (.005+.006*k,.008+k*.076,.012+.24*k)
    grid('Fox   /   moon glass',group,lambda t,u:h(t,u,0),69,24,glow,par=p,n=1,paint=hot,flip=s<0,thick=.742)
    if alone:return
    for i,(mt,w,r) in enumerate([(blue,.119,.819),(white,.043,1.031)]):
        def glowstrip(u,v):
            t=.408+w*(2*u-1)
            a=.518+(.217-.087*i)*arch(u)**.764*(2*v-1)
            return h(t,a,r+.193*arch(u)*arch(v))
        grid('Fox   /   moonlight',group,glowstrip,27,12,mt,par=p,n=1,flip=s<0)
    pipe('Fox   /   glimmer',group,samples(lambda t:h(mix(.304,.643,t),.535,1.237),29),lambda t:.431*arch(t),white,p)
    orb('Fox   /   glint',group,h(.373,.608,1.571),(.77,.493,.663),white,16,10,par=p)
def muzzle(p):
    m=C1+'/1.3   |   口元'
    for s in both:
        brush('Fox   /   whisker',m,p,[(394,539),(409,515),(436,503),(470,496),(505,452),(516,387)],
              [(394,539),(410,501),(436,482),(473,461),(505,421),(516,387)],scarlet,s=s,n=72)
        brush('Fox   /   whisker',m,p,[(410,560),(437,540),(459,539),(483,523),(500,483)],
              [(410,560),(430,531),(458,516),(483,505),(500,483)],scarlet,s=s)
        brush('Fox   /   nose',m,p,[(297,615),(307,611),(315,598),(328,594),(337,581)],
              [(297,596),(304,591),(317,586),(327,585),(337,581)],nose,h=.694,n=39,k=13,s=s,thick=.69)
        brush('Fox   /   muzzle',m,p,[(302,614),(311,607),(317,599),(326,594),(334,590)],
              [(302,614),(310,602),(316,596),(324,593),(334,590)],night,h=1.32,n=27,s=s)
        brush('Fox   /   smile',m,p,[(296,664),(324,658),(362,648),(390,622),(405,597)],
              [(296,648),(329,648),(362,642),(389,622),(405,597)],night,h=1.314,n=56,s=s,thick=.79)
        brush('Fox   /   upper lip',m,p,[(297,654),(313,655),(339,653),(365,643)],
              [(297,646),(313,639),(339,644),(365,643)],umber,h=1.917,n=43,s=s,thick=.487)
        brush('Fox   /   laugh',m,p,[(297,680),(319,677),(343,663),(360,648)],
              [(297,659),(318,657),(345,654),(360,648)],smile,h=1.826,n=44,s=s,thick=1.13)
    brush('Fox   /   chin seal',m,p,[(286,683),(293,699),(298,730)],[(310,683),(303,700),(298,730)],scarlet,flip=True,h=.62)
    pipe('Fox   /   seam',m,samples(lambda t:point(.079*sin(pi*t),mix(-84,-70,t),.236),21),
         lambda t:.845*arch(t)**.641+.189,umber,p)
    brush('Fox   /   nose leaf',m,p,[(293,584),(298,590),(304,584)],[(293,584),(298,575),(304,584)],gilt,h=.813,n=17)
    for s in both:
        brush('Fox   /   chin flake',m,p,[(297,794),(306,791),(322,783),(335,771)],
              [(297,755),(305,778),(317,773),(335,771)],gilt,h=.683,s=s,n=36)
def emblem(p):
    g=C1+'/1.4   |   月火'
    for s in both:
        brush('Fox   /   moon',g,p,[(298,392),(311,379),(335,360),(344,334),(337,308),(323,283)],
              [(298,357),(311,354),(320,339),(319,324),(311,316),(305,314)],scarlet,h=.584,s=s,flip=False)
        brush('Fox   /   flare',g,p,[(298,220),(294,251),(297,278),(300,298),(308,310),(326,324)],
              [(298,220),(305,251),(313,272),(308,292),(316,303),(326,324)],scarlet,h=.716,s=s,flip=True)
        brush('Fox   /   heart',g,p,[(297,279),(297,304),(297,323),(297,335)],
              [(298,279),(304,307),(310,327),(297,335)],scarlet,h=.943,s=s,n=39)
        brush('Fox   /   spike',g,p,[(298,379),(297,419),(298,454)],
              [(298,379),(305,396),(302,413),(298,454)],scarlet,s=s,n=34,h=.559)
def create(root,alone=False):
    p=joint('Kitsune   |   白狐面',C1,par=root)
    p.scale=(1.,.986,.948)
    mask(p)
    for s in both:eye(s,p,alone)
    muzzle(p);emblem(p)
    if feature('cracks'):craze(p)


def craze(p):
    group=C1+'/1.5   |   金继'
    rng=Random(613)
    dust=Batch('Gofun   /   gilt loss',group,[gilt,brass,clay,burnt,foil],p)
    cuts=LineSet('Gofun   /   hairline fracture',group,[burnt,gilt,clay,bronze,foil],par=p)
    def crack(ps,width,branch=True):
        path=[]
        for u,v in zip(ps,ps[1:]):
            a=V(u);b=V(v)
            d=unit(b-a)
            tangent=V((-d.y,d.x))
            n=max(3,round((b-a).length/1.387))
            for j in range(n):
                h=j/n
                q=a.lerp(b,h)+tangent*rng.uniform(-1.5,1.5)*(width/.544)**.561*arch(h)
                if abs(q.x)>hermite(q.y,globals()['width']):continue
                path.append(point(q.x,q.y,.113))
                if branch and j==3 and rng.random()<.48:
                    dr=tangent*rng.choice(both)
                    crack([q,q+dr*6+d*2,q+dr*rng.uniform(7,12)+d*rng.uniform(-3,7)],width*.433,False)
        if len(path)>2:
            w=[width*rng.uniform(.46,1.174)*(.16+.951*arch(j/len(path))**.44) for j in range(len(path))]
            cuts.add(path,w,0 if branch else 2)
            if branch:
                cuts.add([q-Y*.176+X*(r*.351) for q,r in zip(path,w)],[r*.49 for r in w],1)
    guide=[[(19,76),(27,69),(29,62),(41,51),(40,43),(35,37),(36,30),(29,12),(27,2)],
           [(76,101),(63,82),(65,65),(58,60),(52,51),(40,52)],
           [(76,66),(66,67),(62,55),(79,37)],
           [(21,-47),(28,-53),(35,-49),(47,-32),(59,-36),(72,-26)],
           [(19,-70),(23,-64),(23,-58),(27,-54),(26,-52)],
           [(55,-60),(42,-86),(41,-92),(29,-102),(15,-109),(14,-118),(4,-133)]]
    for s in both:
        for j,path in enumerate(guide):
            crack([(s*(x+rng.uniform(-2.,1.96)),z+rng.uniform(-2.,2.2)) for x,z in path],.47 if j==0 else .29)
        def rim(t):
            u=mix(.487,1.,t)
            z=cap(u)
            return point(s*u*hermite(z,width),z,.16)
        qs=samples(rim,104)
        weights=[(.28+1.384*g((j/104-.723)/.191))*(.557+.468*cos(.71*j)**2) for j in range(105)]
        cuts.add(qs,weights,2)
        cuts.add([a-Y*.21 for a in qs],[w*.723 for w in weights],1)
        for j in range(413):
            t=clamp(rng.gauss(.712,.171))
            u=mix(.487,1.,t)
            z=cap(u)-abs(rng.gauss(2.,3.128))
            x=u*hermite(z,width)*s
            size=rng.uniform(.057,.794)*(1.13+.62*g((t-.7)/.191))
            q=point(x,z,.156)
            dust.bead(q,(size,.461*size,rng.uniform(.41,2.)*size),rng.choice([0,1,2,3,4]),k=6,h=4)
        for i in range(262):
            z=rng.uniform(-121,78)
            u=rng.choice([rng.uniform(.0,1.),rng.uniform(.52,.99),rng.uniform(.81,1.)])
            if lids(u)[0]-2.<z<lids(u)[1]+2.:continue
            x=hermite(z,width)*u*s
            q=point(x,z,.113)
            s0=rng.uniform(.069,.332)
            dust.bead(q,(s0,.257*s0,rng.uniform(.6,1.647)*s0),rng.choice([2,3,3,0]),k=5,h=3)
    dust.finish()
def lining(p):
    group=C1+'/1.7   |   面里'
    shadow=textile('Kitsune   /   black silk lining',0x161319,.562,chafe=.029,scale=77)
    def facing(a,t):
        z=mix(-148,68,t)
        w=hermite(z,[(-148,39),(-128,48),(-89,63),(-41,71),(-2,76),(30,71),(68,68)])
        m=hermite(z,[(-148,-57),(-128,-77),(-104,-94),(-49,-93),(-4,-86),(67,-83)])
        return V((w*sin(a),12+(m-12)*cos(a),z))
    shell('Fox   /   lining',group,facing,76,29,shadow,p,thick=1.3)
    from bindings import braid
    braid('Fox   /   face ties',group,p,lambda u:V((sin(tau*u)*82,18-104*cos(tau*u),19-3*cos(tau*u))),2.862,wax,loop=True,thread=False)
