"""Blender garment patterns, laced lamellae and sword fittings."""
from atelier import *

ink=0x111320
iron=0x35455a
brass=0xd9a956
hiGold=0xffdd93
bronze=0x996037
indigo=0x1e2d45
scarlet=0xbf1818
garnet=0x6c1120
black=0x10111a
rope=0x9e4628
bone=0xe4cfa3
sides=(-1,1)

def twist_rope(a,points,width,color,material=SATIN,n=3,spirals=5,precision=4):
    path=spline(points,spirals*precision)
    a.tube(path,width*.83,color,material,5)
    for count in range(n):
        offset=[]
        for i,p in enumerate(path):
            direction=path[min(i+1,len(path)-1)]-path[max(0,i-1)]
            ax=direction.normalized()
            right=ax.orthogonal().normalized() if abs(ax.y)>.999 and i==0 else ax.cross(V(0,0,1)).normalized()
            other=ax.cross(right);angle=tau*(i/precision+count/n)
            offset.append(p+width*.56*(cos(angle)*right+sin(angle)*other))
        a.tube(offset,.43*width,tint(color,1-.12*count),material,4)

def robes(a,demon):
    a.select('Kosode · wrap and collar',1)
    main=0x361c2c if demon else 0x263158
    a.lathe([(-.092,.155,.123),(.04,.208,.144),(.14,.182,.129),(.275,.209,.139),(.404,.255,.153),(.507,.239,.12),(.552,.181,.093),(.584,.115,.096),(.628,.087,.09)],main,SATIN,44,
            bias=lambda p,k,t:p*(1+.027*(sin(8*k-4*t)+.53*cos(17*k+t))))
    for side in sides:
        a.silk([(.018*side,.314,-.139),(.126*side,.464,-.137),(.13*side,.535,-.098),(.1*side,.59,.038),(.038*side,.589,.093)],.042,ink,SATIN,10,8,.55)
        for t in (0,.012):
            a.silk([((.026+t)*side,.312,-.173),((.107+t)*side,.464,-.171),((.127+t)*side,.535,-.132),((.097+t)*side,.617,.03),((.038+t)*side,.618,.105)],.003,brass,BRASS,9,4)
    # Indented brass fastening beneath the collar.
    for r,z,c in ((.061,-.166,bronze),(.049,-.181,brass),(.036,-.191,ink),(.023,-.201,brass)):
        a.orb((0,.322,z),(r,r,.012),c,BRASS if c!=ink else LACQUER,20,8)
    # Ribbed do, leather binding and a second separately raised front placket.
    a.select('Do · cuirass',1)
    for n in range(7):
        h=.091+.049*n
        r=.199+.05*(n/6)**1.85
        d=.154+.024*(n/6)
        clr=0x771923 if demon else 0x1c2e44
        a.lathe([(h,r-.004,d-.01),(h+.002,r,d),(h+.017,r+.002,d+.004),(h+.064,r-.007,d),(h+.067,r-.015,d-.011)],
                tint(clr,1 if n%2 else .83),LACQUER,40,shade=lambda u,v:.61+.39*sin(pi*v))
        a.hoop(h+.006,r+.001,d+.001,.004,brass if n in (0,6) else iron,BRASS if n in (0,6) else METAL)
        for k in (-.61,.61,pi-.63,pi+.63):
            start=ring(k,h+.009,r+.006,d+.006)
            end=ring(k,h+.06,r+.008,d+.007)
            a.tube([start,end],.008,scarlet if demon else rope,SATIN,5)
            a.orb(start,(.009,.007,.009),brass,BRASS,6,3)
        # Linked seigaiha fans inset into the breastplate.
        for q in range(7):
            theta=pi+(q-3)*.154
            for w in (.008,.013):
                a.tube([ring(theta+w*cos(j*pi/7)/r,h+.021+w*sin(j*pi/7),r+.003,d+.005)
                        for j in range(8)],.0017,0xc99854 if demon else 0x939e95,BRASS,4)
    a.lathe([(.39,.234,.175),(.412,.24,.177),(.486,.213,.149),(.527,.168,.13)],0x382638 if demon else 0x293445,LEATHER)
    for s in sides:
        for n in range(2):
            x=(.147+n*.018)*s
            a.silk([(x,.231,-.089),(x,.42,-.143),(x,.548,-.079),(x,.563,.061),(x,.44,.14),(x,.226,.107)],.015,bronze if n else 0x574035,LEATHER,16,5)
            a.orb((x,.419,-.15),(.011,.011,.008),hiGold,BRASS,7,4)
        a.silk([(0,.38,-.198),(.1*s,.407,-.169),(.188*s,.437,-.125)],.006,brass,BRASS,8,5)

def sash(a,demon):
    a.select('Obi · brocade sash',12)
    # Wide obi and rows of hand-braided himo.
    a.lathe([(-.101,.235,.185),(-.082,.23,.179),(-.056,.241,.188),(-.018,.225,.182),(.023,.228,.184),(.048,.211,.175),(.086,.211,.16),(.098,.199,.158)],
            0x762024 if demon else 0x723226,SILK,48,bias=lambda p,k,t:p+V(0,.012*sin(k+t),0),uv=lambda u,v:(u*4,v*.6))
    for n in range(4):
        path=[ring(k,-.038+n*.02+.018*cos(k*2+n*.41),.238-.005*n,.192)+V(.002*cos(k*44),.002*sin(k*44),0) for k in (i*tau/118 for i in range(119))]
        a.tube(path,.009,ink if n in (1,2) else bronze,LEATHER,5,closed=True)
    a.orb((-.105,-.044,.188),(.072,.051,.039),black,LEATHER)
    for s in sides:
        x=-.105
        twist_rope(a,[(x,-.02,.217),(x+.072*s,-.01,.221),(x+.092*s,-.035,.241),(x+.054*s,-.062,.239),(x,-.036,.233)],.011,rope,spirals=4)
        twist_rope(a,[(x,-.035,.216),(x+.032*s,-.102,.244),(x+.065*s,-.19,.287),(x+.052*s,-.258,.338)],.008,brass,spirals=4)
        with a.at((x+.052*s,-.258,.338),roll(-.44,.25*s,.12*s)):
            a.lathe([(-.033,.013),(-.028,.019),(-.019,.019),(0,.013),(.004,.006)],brass,BRASS,10)
            for n in range(12):
                a.tube([ring(n*.52,-.016,.012),ring(n*.52,-.059,.019),ring(n*.52,rnd(-.139,-.101),.032)],.006,scarlet,SATIN,3)
    a.select('Saya · urushi lacquer and gilded throat',21)
    def p(u):return V(1.218*u,-.001-.012*u+.063*u*u,0)
    guide=V(0,0,1)
    def collar(start,width,rad,dye,material=BRASS):
        a.tube([p(start+width*j/6) for j in range(7)],rad,dye,material,16,1.39,guide=guide)
    # Open oval throat, an inner shadow lining, then the urushi shell.
    a.tube([p(i/38) for i in range(39)],lambda u:.027-.006*u,black,LACQUER,18,1.39,guide=guide)
    collar(.0001,.078,.0201,0x180f11,LEATHER)
    for i,u in enumerate([0,.067,.089,.171,.205,.22,.845,.87,.912,.941,.982]):
        collar(u,[.035,.006,.006,.018,.004,.004,.006,.006,.011,.009,.023][i],.029-.006*u,brass if i%2==0 else bronze)
    for u in [.003,.009,.026,.032,.174,.186,.987,.998]:
        collar(u,.002,.0301-.006*u,hiGold)
    for i in range(9):
        u=.186+i*.0088
        collar(u,.0082,.0311 if i%3 else .032,scarlet if i%3 else garnet,SATIN)
    for i in range(13):
        u=.292+i*.038
        for s in sides:
            a.orb(p(u)+V(0,0,s*(.027-.006*u)),(.0087,.0087,.0017),bronze,BRASS,6,4)
    a.orb(p(1.006),(.018,.031,.024),bronze,BRASS,16,8)
    if demon:
        a.tube([p(0),p(-.025)],.063,brass,BRASS,15)
        a.tube([p(-.027),p(-.348)],.019,0x362029,LEATHER,8)
        for n in range(10):
            u=-.038-.03*n
            a.tube([p(u),p(u-.009)],.021,brass if n in (0,9) else rope,SATIN,6)
    twist_rope(a,[p(.185),p(.189)+V(.015,-.016,.041),p(.239)+V(.016,-.165,.106),p(.374)+V(.01,-.117,.093),p(.458)],.01,0x711722,spirals=12)

def kusazuri(a,demon):
    a.select('Haidate · divided skirt',12)
    # Two overlapping pieces of pleated silk open over the thighs.
    for side in sides:
        with a.at((0,0,0),roll(0,.035*side,0)):
            def skirt(u,v):
                k=(u*(pi-.138)+.061)*side
                a0=1-v;fold=(.014+.015*a0)*(sin(39*u+v*1.3)+.31*sin(81*u-1.6*v))
                r=.212+.149*a0+fold
                d=.183+.163*a0+fold
                return ring(k,-.032-a0*(.371+.037*cos(k)+.025*sin(18*k)),r,d)+V(-.044*a0*a0,0,.120*a0*a0)
            a.grid(skirt,52,10,0x421932 if demon else 0x19305b,SILK,uv=lambda u,v:(1.63*u,v),shade=lambda u,v:.77+.19*sin(39*u+v)+.09*cos(u*79))
            for t in [.013,.046]:
                a.tube([skirt(j/54,t)+ring(j*pi/54*side,0,.004) for j in range(55)],.005 if t<.02 else .0025,brass,BRASS,4)
    # Articulated tassets with separately shaded face, metallic trim, corner studs and silk lacing.
    a.select('Kusazuri · lamellar tassets',12)
    for i in range(7):
        center=(i/7+.012)*tau
        width=.384 if i in (0,3,4) else .371
        for n in range(5):
            ht=-.119-n*.068
            size=.277+n*.029
            def plate(u,v):
                k=center+(u-.5)*2*width
                arch=.019*(u*2-1)**2
                r=size-.027*v+.013*sin(pi*v)+.008*arch
                return ring(k,ht+.08*v+arch-.036*n/4*cos(k),r,r*.84)+V(0,0,.017*(n+1))
            a.grid(plate,10,5,0x681923 if demon else (0x233141 if n%2 else 0x192435),LACQUER,
                   shade=lambda u,v:.57+.47*sin(pi*v)+.14*cos(21*u))
            def edge(u,v,off):
                p=plate(u,v)
                return p+ring(center+(u-.5)*2*width,0,off)
            for t in [.03,.14] if n==4 else [.05]:
                a.tube([edge(j/10,t,.003) for j in range(11)],.0045,brass if n in (4,0) else iron,BRASS if n in (4,0) else METAL,5)
            for u in (.091,.22,.78,.91):
                a.tube([edge(u,.177,.002),edge(u,.469,.011),edge(u,.81,.005)],.0068,scarlet if demon else rope,SATIN,5)
                a.orb(edge(u,.205,.006),(.007,.007,.007),brass,BRASS,6,3)

def legs(a,demon):
    for s in sides:
        a.select('Hakama · pleats',3 if s<0 else 5)
        def fn(u,v):
            k=u*tau
            t=1-v
            w=.124+.021*sin(5.8*t)+.021*sin(t*3)+.019*pulse(t-.8,.16)
            fold=(sin(12*k+1.5*t)+.38*sin(19*k+3*t))*.011+.012*cos(22*t+3.7*sin(k))
            return ring(k,-.447*t+.01*cos(2*k),w+fold,w+.009+fold)+V(0,0,.017)
        a.grid(fn,42,16,0x471a28 if demon else 0x2d4267,SILK,
               shade=lambda u,v:sat(.76+.21*sin(24*pi*u+1.5*(1-v))+.13*cos(v*21)))
        a.select('Suneate · shin guard',4 if s<0 else 6)
        a.lathe([(-.432,.049,.061),(-.385,.051,.057),(-.286,.066,.079,.017),(-.214,.084,.091,.019),(-.117,.088,.089,.011),(-.058,.101,.094),(-.012,.111,.101),(.054,.097,.081)],0x272238,LEATHER,24)
        for i in range(9):
            y=-.373+.033*i;r=.064+.029*sin(i*.28)
            a.lathe([(y-.011,r-.003,r+.002,.01),(y-.008,r,r+.005,.01),(y+.036,r-.002,r+.013,.012)],0x2e2c38 if i%2 else 0x594039,SATIN,17,bias=lambda p,k,v:p+V(0,.023*sin(k+.42*i),0))
        for n in [-1,0,1]:
            angle=pi+n*.612
            def sh(u,v):
                k=angle+.65*(u-.5)
                w=.067+.039*v+.004*sin(pi*u)
                return ring(k,-.36+.28*v-.023*abs(n),w,w+.007)
            a.grid(sh,6,5,iron,METAL,shade=lambda u,v:.77+.27*cos(6*u))
            a.tube([sh(.5,n/5) for n in range(6)],.004,bronze,BRASS,4)
        a.orb((0,-.016,-.074),(.094,.107,.061),ink,LACQUER,12,9)
        # Articulated, overlapping patella shells continue the shin lacing.
        for layer in range(3):
            def kneecap(u,v):
                k=(u-.5)*(1.93+.383*layer)
                return V(.108*sin(k),-.085+.054*layer+.057*v-.034*k*k,-.071-(.079+.004*layer)*cos(k))
            a.grid(kneecap,17,4,0x6f2330 if demon else 0x203245,LACQUER)
            a.tube([kneecap(j/17,.899)+V(0,0,-.003) for j in range(18)],.004,brass,BRASS,5)
            for sign in sides:
                a.orb(kneecap(.5+.403*sign,.51),(.008,.007,.008),brass,BRASS,7,4)
        for h,r in [(-.132,.102),(-.262,.088),(-.343,.071)]:
            a.hoop(h,r,r+.003,.013,0x6c2a24,LEATHER,19)
            a.hoop(h-.007,r+.011,r+.013,.003,brass,BRASS,19)
        a.select('Tabi · split leather boots',19 if s<0 else 20)
        # Heel stays flush to the ground during inverse kinematics.
        a.lathe([(-.083,.072,.146,-.067),(-.067,.08,.158,-.071),(-.054,.081,.154,-.069),(-.028,.076,.147,-.075),(.003,.072,.098,-.022),(.05,.063,.073,.004),(.092,.055,.058)],
                0x281f27,LEATHER,26,bias=lambda p,k,v:p+V(.007*s*sin(k*2),.013*pulse(k-pi,.61),0))
        a.lathe([(-.092,.001,.001,-.07),(-.092,.075,.151,-.071),(-.085,.081,.159,-.071),(-.068,.081,.16,-.071),(-.061,.076,.155,-.07)],0x493123,SATIN,25)
        for n in range(3):
            with a.at((0,-.033-n*.006,-.091-n*.037),roll(.48,0,.046*n)):
                a.tube([(-.072,-.016,0),(-.047,.032,0),(0,.044,-.013),(.045,.032,0),(.072,-.016,0)],.008,rope if n else brass,SATIN,6)
        for n in range(3):
            a.hoop(.025*n+.016,.065,.085-.005*n,.007,bronze if n==2 else ink,SATIN,19,zoff=-.006)

