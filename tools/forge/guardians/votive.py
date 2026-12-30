"""Four offerings. All ornament, sockets, cabochons, hand grips and blades
live under a separate piece transform. When the upper arms move, the fittings follow."""
from finish import *
from metalwork import mon,collar,lugs
from bindings import braid,fringe
from glove import Palm
verdigris=forge('Kundoku   /   incense-blackened brass',0x785036,.395,.827,scale=32,wear=.674,under=0xe5b572,burn=0x283a38)
cast=forge('Shidō   /   devotional bronze',0x977452,.371,.839,wear=.601,under=0xe9b878,scale=64,depth=.164,burn=0x2a403e)
patina=forge('Nanten   /   brown tempered steel',0x4b3c3a,.361,.825,scale=96,depth=.154,burn=0x183036,wear=.366)
brushed=forge('Zogan   /   rippled edge',0xd6c8b5,.317,.901,scale=95,depth=.162,coat=.14)
# sockets, from centre top
R=527
def rune(t,r=R,y=0):
    return V((r*sin(t),y,r*cos(t)))
def wheel(p):
    g=C8+'/8.2   |   修罗轮'
    metal=LineSet('Gilt chase   /   folded edge',g,[gold,brass,bronze,verdigris],res=1,par=p)
    bb=Batch('Seed pearls',g,[brass,gold,verdigris],p)
    # Two continuous rolled rails surround the pierced arabesques.
    for s in both:
        r=R+s*49.8
        for h,d,t,m in [(0,0,14.3,verdigris),(0,s*8,7.5,brass),(0,-s*8,7.17,bronze),(-11,0,6.5,brass),(11,0,4.81,brass)]:
            hoop('Halo   /   rolled rail',g,V((0,h,0)),r+d,t,m,front,173,12,par=p)
        for j in both:
            ringlines(metal,lambda t:rune(t*tau,r+j*9.1,-11),2.47,0,steps=196)
            ringlines(metal,lambda t:rune(t*tau,r+j*8.65,11),1.57,1,steps=196)
        for i in range(217):
            a=tau*i/217
            bb.bead(rune(a,r,-16.91),1.96,0,k=7,h=4)
    # The S-shaped halves interlace without a mesh disk behind them.
    for s in both:
        for j in range(32):
            phi=j*tau/32
            path=[(0,.001),(.08,.34),(.18,.64),(.31,.765),(.429,.77),
                  (.512,.672),(.56,.524),(.525,.38),(.447,.331),(.401,.413)]
            for k in both:
                def Pt(v,h=0):
                    x,y=spline([V(a) for a in path],v)
                    a=phi+(.5+(x-.5)*k)*tau/32
                    y=y*49*s
                    return rune(a,R+y,3.3*sin(3*pi*x+s*2.61)+h)
                metal.add(samples(Pt,23),lambda t:3.04+1.01*arch(t)+1.62*t*t,3)
                metal.add(samples(lambda t:Pt(t,-2.54),23),1.39,1)
                bb.bead(Pt(1),4.8,1)
            metal.add(smooth([rune(phi,R,-s*3),rune(phi+.046,R+s*4.8,-3),rune(phi+.101,R+s*21,1),rune(phi+.113,R+s*33,0),rune(phi+.094,R+s*39,-2)],19),2.12,1)
    for j in range(12):
        a=tau*j/12
        if j in [2,4,8,10]:continue
        M=front@rz(-a)
        c=rune(a,R)
        scale=66 if j==0 else 39.7
        # A bracket behind the socket, accessible from the reverse.
        dowel('Halo   /   through bolt',g,c+Y*14,c-Y*14,scale*.78,bronze,p)
        for k in both:
            mon('Halo   /   rosette %02d'%j,g,c-Y*(k*14),scale*(1 if k>0 else .834),p,M=M@rx(pi if k<0 else 0),dome=.241,raised=.112 if j==0 else 0,detail=False)
    bb.finish()
def castarm(g,p,s,up,base,eb,hand):
    w=hand.origin
    # Deltoid, biceps, elbow, wrist. Asymmetrical tapered sections add twist.
    arm=joint(('Upper' if up else 'Lower')+'   /   鎏金臂'+side(s),g,base,par=p)
    b=eb-base;c=w-base
    a=unit(b);d=unit(c-b)
    control=[O,a*35,b*.586,b-a*24,b,b+d*64,b.lerp(c,.676),c,c+d*38]
    axes=arc(control,70)
    fs=transport(axes,-Y)
    def radius(t):
        j=(t*(len(axes)-1))
        x=axes[round(j)]
        if x.dot(a)<b.length-14:
            u=x.dot(a)/b.length
            return hermite(u,[(0,36),(.156,44),(.498,40),(.888,32),(1,36)])
        u=(x-b).dot(d)/(c-b).length
        return hermite(u,[(-.2,31),(0,36),(.272,48),(.523,45),(.847,32),(1,27),(1.2,24)])
    def shellpt(q,t,pad=0):
        i=round(t*70)
        x,y,z=fs[i]
        r=radius(t)+pad
        g=q+1.65*t
        r*=1+.061*sin(3*g)+.046*cos(2*q)-.03*sin(5*g)+.034*sin(q+3.41*t)
        return axes[i]+r*(x*cos(q)+y*sin(q))
    shell('Arm   /   incense bronze',g,shellpt,42,70,cast,arm,n=1)
    rng=Random(int((s+1)*75+up*86+2))
    veins=LineSet('Kintsugi   /   gold seams',g,[gold,foil,brass],par=arm,res=1)
    for j in range(4):
        q=.159+pi*j/2
        knots=[]
        for i in range(62):
            if i%3==0:q+=rng.uniform(-.336,.3)
            q+=.021*sin(i*.43+1.76*j)+.009
            knots.append(shellpt(q,i/70,.56))
            if i in (11,19,28,41,50):
                branch=[];ang=q
                for k in range(9):
                    ang+=(-1 if i%2 else 1)*rng.uniform(.02,.15)
                    branch.append(shellpt(ang,(i+k)/70,.43))
                veins.add(branch,lambda t:1.19*(1-t)**.71,0)
        veins.add(knots,lambda t:.33+1.36*arch(t)**.36,0 if j%2 else 1)
    collar('Arm   /   wrist ring',g,c-d*71,c-d*21,37.41,arm,verdigris,brass,True)
    for j in [-21,-6]:
        hoop('Arm   /   incised line',g,c+d*j,33,4.41,gold,axial(d),42,9,par=arm)
    M=align(d)
    for j in range(3):
        m=c-d*(79+j*11.7)
        braid('Arm   /   cord',g,arm,lambda t:m+M@radial(t*tau)*42.3,5.46,loop=True,thread=False)
    start=c-d*92-Y*35-Z*16
    for j in both:
        pt=start+V((j*15-8,-8,-97-j*14))
        braid('Arm   /   tie',g,arm,[start,start-Z*42+X*7*j,pt],3.23)
        fringe('Arm   /   fringe',g,arm,pt,49-j*7,7.1,drift=V((11,-3,0)),count=17)
    return arm
def bracket(g,p,s,up,base):
    # Raised chrysanthemum over the pivots.
    collar('Shoulder   /   axle',g,base+Y*57,base-Y*64,47,p,gun,brass)
    orb('Joint   /   sphere',g,base,55,cast,26,18,par=p)
    for k in both:
        c=base-Y*(k*(63 if k>0 else 54))
        mon('Shoulder   /   radiant chrysanthemum',g,c,65.31,p,M=front@rx(pi if k<0 else 0),dome=.34,raised=.363,turn=.204)
        hoop('Shoulder   /   band',g,c,63.4,3.71,brass,front,57,9,par=p)
        flowers=LineSet('Shoulder   /   lobes',g,[brass,gold],res=1,par=p)
        for i in range(8):
            path=[c+rune((i+(v-.5)*.89)*tau/8+.21,56+23*arch(v)**.71,k*(6-4*arch(v))) for v in np.linspace(0,1,18)]
            flowers.add(path,4.32,0)
            flowers.add([q-k*Y*3.86 for q in path],1.21,1)
def make(pos,parent=None,M=I):
    p=joint('D02   |   Wheel of four vows',C8,pos,M,parent,218)
    wheel(p)
    for s in both:
        for up in [True,False]:
            label={(-1,True):'Masakari   /   战斧',(1,True):'Trishula   /   三叉枪',(-1,False):'Haken   /   钩刀',(1,False):'Gekka   /   月牙刃'}[s,up]
            g=C9+'/9.2   |   '+label
            k=1 if up else -1
            base=rune((1.264 if up else 2.045)*s)
            eb=V(((663 if up else 639)*s,-178 if up else -201,(107 if up else -282)))
            pos=V(((905 if up else 852)*s,-395 if up else -446,(274 if up else -410)))
            axis=unit(V((.318,-.047,.946))) if up else unit(V((s*.773,-.067,.639)))
            # Make the knuckles face the viewer for either hand.
            grip=Palm(s,eb,g,pos,axis if up else (-axis if s<0 else axis),size=1.305,twist=(-.052 if up else .116)*s,par=p)
            grip.build(cast,brass,bronze,variant='cast')
            bracket(g,p,s,up,base)
            castarm(g,p,s,up,base,eb,grip)
            handle=joint(label,g,pos,align(axis)@rz(-.19 if up else .06),p)
            weapon(g,handle,s,up)
    phase('Wheel and four offerings')
    return p


def tempered(g,p,name,back,edge,*,facing=1,thickness=9,width=.315,scroll=True):
    # Uniform arc sampling keeps the edge loops well behaved even on the hook.
    B=arc([(a,0,b) for a,b in back],72)
    E=arc([(a,0,b) for a,b in edge],72)
    n=len(B)-1
    ps=[];fs=[];ids=[]
    for s in both:
        start=len(ps)
        for j,(b,e) in enumerate(zip(B,E)):
            v=j/n
            r=thickness*min(1,.142+(e-b).length/36)
            a=width+.015*cos(v*36)+.008*cos(v*102)
            for t,d in [(0,.072),(.071,.423),(a,.893),(a+.015,.973),(.92,1.003),(.98,.774),(1,.21)]:
                ps.append(e.lerp(b,t)+Y*(s*d*r))
        for j in range(n):
            for i,k in enumerate([0,1,2,3,3,4]):
                a=start+7*j+i
                f=(a,a+1,a+8,a+7)
                fs.append(f if facing*s<0 else f[::-1]);ids.append(k)
    offset=7*(n+1)
    for i in [0,6]:
        for j in range(n):
            a=i+j*7
            f=(a,a+offset,a+offset+7,a+7)
            fs.append(f if (i==0)==(facing<0) else f[::-1]);ids.append(4 if i else 0)
    for j in [0,n]:
        for i in range(6):
            a=i+j*7
            f=(a,a+1,a+offset+1,a+offset)
            fs.append(f if (j==0)==(facing>0) else f[::-1]);ids.append(3)
    mesh(name,g,ps,fs,[steel,brushed,brass,patina,gun],par=p,idx=ids,shade=False)
    # The two faces carry matching inlaid tendrils set into the metal.
    if not scroll:return
    l=LineSet('Zōgan   /   唐草',g,[gold,foil,bronze],par=p,res=1)
    for s in both:
        def motif(t,j):
            b=spline(B,t);e=spline(E,t)
            r=thickness*min(1,.142+(e-b).length/36)
            return e.lerp(b,mix(width+.02,.962,j))+Y*(s*r)
        for u in [.07,.927]:
            l.add(samples(lambda t:motif(t,u),97),.813,0)
        for j in range(8):
            c=.091+j*.109
            pts=[]
            for i in range(27):
                t=i/26
                theta=t*tau*1.017
                pts.append(motif(c-.054*cos(theta)*(.82-.42*t),.501+.292*sin(theta)*(.95-.67*t)))
            l.add(pts,lambda t:.34+1.17*arch(t)**.63,0)
            for k in both:
                path=[motif(c-.037,.51),motif(c-.045,.51+k*.18),motif(c-.026,.51+k*.236)]
                l.add(smooth(path,12),lambda t:.36+1.71*arch(t),1)
def masakari(g,p):
    # Two arcs rejoin at the lower horn of the axe.
    edge=[(-193,-28),(-252,34),(-282,126),(-277,208),(-245,287),(-201,342),(-136,398)]
    back=[(-193,-28),(-177,62),(-137,112),(-66,141),(-4,141),
          (-4,281),(-62,290),(-107,321),(-136,398)]
    tempered(g,p,'Masakari   /   花斧',back,edge,thickness=13.8,width=.284,scroll=False)
    collar('Masakari   /   case',g,Z*124,Z*299,39.8,p,verdigris,gold,True)
    barrel('Masakari   /   finial',g,O,[(293,28),(307,34),(319,38),(329,36),(333,21),(343,19),(350,9)],brass,p,bev=2.31)
    for s in both:
        a=V((-132,15*s,210))
        mon('Masakari   /   crest',g,a,53.2,p,M=rx(-s*pi/2),raised=.081)
        l=LineSet('Masakari   /   engraved leaves',g,[gold,foil],par=p,res=1)
        for k in range(12):
            q=k*tau/12+.053
            path=[a+polar(q+.276*sin(t*tau)*.46)*(59+t*(18+11*(k%2))) for t in np.linspace(0,1,18)]
            l.add(path,lambda t:2.27*arch(t)**.51,0)
def trident(g,p):
    collar('Yari   /   throat',g,Z*94,Z*171,23,p,brass,gold,True)
    def tine(path,x,base,w=1):
        ps=[];ff=[];ids=[]
        for i,(h,r) in enumerate(path):
            for j in range(8):
                ang=tau*j/8
                ps.append(V((x+sin(ang)*r*w,-cos(ang)*r*.465,h)))
        for i in range(len(path)-1):
            for j in range(8):
                a=i*8+j;b=i*8+(j+1)%8
                ff.append((a,b,b+8,a+8));ids.append([1,0,0,1,1,0,0,1][j])
        mesh('Yari   /   blade',g,ps,ff,[steel,patina],idx=ids,par=p,shade=False,bev=.397)
        l=LineSet('Yari   /   inlay',g,[brass,gold],res=1,par=p)
        for s in both:
            l.add([V((x,s*rad*.465,h)) for h,rad in path],lambda t:.32+1.29*(1-t),1)
    tine([(146,11),(175,21),(196,24),(225,19),(376,9.24),(443,.18)],0,0)
    for s in both:
        path=[(0,0,159),(s*13,0,181),(s*33,0,193),(s*58,0,191),(s*79,0,162)]
        sweep('Yari   /   arched return',g,path,lambda t:(10+6*arch(t),11.91),patina,p,normal=Y,n=19,k=11)
        for side in both:
            pipe('Yari   /   chased curve',g,[(x,10.512*side,z) for x,y,z in path],1.973,gold,p,25)
        tine([(145,.142),(183,14),(206,16),(295,7.14),(359,.18)],s*77,0)
    for s in both:
        mon('Yari   /   badge',g,V((0,-s*12,186)),15,p,M=rx(s*pi/2),detail=False)
def hook(g,p):
    collar('Hook   /   throat',g,Z*98,Z*156,26.31,p,brass,gold)
    tempered(g,p,'Hook   /   刃',
        [(16,142),(21,218),(27,291),(46,375),(84,466),(123,525),(147,538),(176,534),(196,515)],
        [(-22,141),(-21,239),(-14,312),(9,403),(60,501),(78,531),(44,565),(19,546),(30,568),(65,593),(117,598),(161,580),(196,515)],
        thickness=9.13,width=.283)
def crescent(g,p):
    collar('Gekka   /   throat',g,Z*114,Z*178,27.1,p,brass,gold,True)
    tempered(g,p,'Gekka   /   偃月',
        [(-36,168),(14,217),(43,289),(42,342),(23,413),(-14,461),(-74,504),(-139,521),(-183,512)],
        [(-6,138),(66,158),(126,210),(152,271),(154,344),(134,419),(88,481),(10,534),(-72,556),(-143,539),(-183,512)],
        facing=-1,thickness=11.46,width=.317)
def weapon(g,p,s,up):
    # Blue-black ferrule cores, lacquered cylindrical haft, a single pommel.
    handle=233 if up else 187
    barrel('Haft   /   red lacquer',g,O,[(-handle,16.2),(-handle+23,17.63),(-78,16.2),(72,16.4),(151,17.7)],red,p,seg=32,bev=.95)
    for h in np.arange(-handle+61,116,39):
        hoop('Haft   /   bands',g,Z*h,16.98,1.668,darkred,nu=24,nv=7,par=p)
    collar('Haft   /   ferrule',g,-Z*(handle+12),-Z*(handle-47),23,p,brass,gold,True)
    orb('Pommel   /   gilt',g,-Z*(handle+23),(28,28,24.65),verdigris,24,16,par=p)
    mon('Pommel   /   lotus',g,-Z*(handle+36),25,p,M=rx(pi),dome=.54,detail=False)
    if up:
        if s<0:masakari(g,p)
        else:trident(g,p)
    elif s<0:hook(g,p)
    else:crescent(g,p)
