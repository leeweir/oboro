"""Yuki. Porcelain Noh face, dress combs, folding fans and frost needles."""
from night_kit import *

violet=0x443059
sable=0x18213b
blush=0xf7e8eb
ice=0x8adfff

def face():
    a.select('Koomote · porcelain relief',2)
    a.orb((0,.104,.01),(.123,.164,.135),sable,HAIR,28,17)
    def facepoint(u,v):
        angle=(u-.5)*pi*1.041
        scale=.127*(.02+.98*sin(v**.821*pi)**.421)
        x=sin(angle)*scale
        y=-.069+.319*v
        z=-.017-.141*cos(angle)*sin(v**.811*pi)**.377
        # Build the ridge of the nose and shape the shadow under the lids.
        z-=.017*pulse(x,.014)*pulse(y-.059,.063)+.021*pulse(x,.021)*pulse(y-.029,.018)
        z+=.015*pulse(abs(x)-.051,.032)*pulse(y-.082,.026)
        z-=.007*pulse(abs(x)-.052,.054)*pulse(y-.119,.015)
        z-=.015*pulse(x,.041)*pulse(y+.004,.012)
        z-=.009*pulse(x,.051)*pulse(y+.046,.018)
        z-=.014*pulse(abs(x)-.072,.029)*pulse(y-.046,.021)
        return V(x,y,z)
    a.grid(facepoint,64,48,lambda u,v:fade(0xf8f4f6,0xde938e,.285*pulse(abs(u-.5)-.18,.079)*pulse(v-.353,.064)),IVORY,flip=True)
    for side in sides:
        # Hand-painted eyeliner follows the curved porcelain instead of a flat decal.
        def point(x,y):
            return facepoint(.5+side*x,y)+V(0,0,-.0041)
        for n in range(2):
            pts=[point(.035+t*.231,.47+.043*t-.041*sin(t*pi)+.021*n) for t in (j/16 for j in range(17))]
            a.tube(pts,lambda u:.002+.008*sin(u*pi),0x112047 if not n else 0xa32a4a,IVORY,6,.32)
        a.tube([point(.049+t*.139,.467+.019*t-.039*sin(t*pi)) for t in (j/13 for j in range(14))],
               lambda u:.0003+.003*sin(u*pi),blue,LIGHT,6)
        a.tube([point(.042+t*.181,.616+.087*t+.023*sin(t*pi)) for t in (j/17 for j in range(18))],
               lambda u:.001+.004*sin(pi*u),sable,LACQUER,6)
        for k in range(3):
            thread([point(.176+.022*k,.412),point(.2+.024*k,.372),point(.234+.017*k,.344)],0xb8495a,.0023,6,IVORY)
        jewel(point(.18,.372),.0039,0xffddaf,BRASS)
        a.silk([point(.0,.221),point(.024,.222),point(.053,.226)],.0047,0x951435,IVORY,9,6,.583)
        a.silk([point(.0,.195),point(.029,.199),point(.051,.219)],.0047,0xb5274b,LACQUER,9,5,.613)
        gem((side*.121,.025,-.04),.173,.018,blue)
        pendant((.121*side,.061,-.037),.25,0x6ab2d2)
    gem((0,.148,-.159),.061,.011,0x4a72a1)
    # A court coiffure formed from bundles of combed hair with gilt hairpins.
    a.select('Kanzashi · moon comb and tassels',2)
    a.orb((0,.224,.094),(.168,.172,.151),sable,HAIR,26,15)
    for i in range(79):
        q=(i+.12)/79
        ang=(q-.5)*5.71
        strand=ring(ang,.196,.126,.125)
        first=ring(ang,.251+.051*cos(ang),.143,.14)
        last=ring(.819*ang,.242,.161,.151)+V(0,0,.062)
        tip=ring(.621*ang,-.24-rnd(.053,.427),.219,.139)+V(.121,.0,.339)
        tone=choose([0x252f51,0x252a45,0x28283a,0x364a70,0x50618b])
        a.silk([strand,first,last,ring(ang*.723,.102,.189,.16)+V(0,0,.116),tip],lambda v:.026*(1-v**2)+.0007,
               lambda u,v:fade(tone,0xc5e1fe,smooth(v-.43)),HAIR,14,5,.46)
        if i%4==0:
            a.silk([first,last+V(.019,.032,.017),tip+V(.039,0,.078)],.003,0xc5dbff,HAIR,10,3)
    for s in sides:
        pos=V(.162*s,.218,.041)
        a.orb(pos,(.092,.093,.093),0x262650,HAIR,20,13)
        for k in range(12):
            theta=tau*k/12
            path=[pos+V(.097*cos(theta),.097*sin(theta),0),pos+V(.069*cos(theta),.074*sin(theta),-.069),pos+V(.013*cos(theta),.011*sin(theta),-.097)]
            thread(path,0x7c9aca if k%3 else gold,.0046,7,HAIR)
        a.tube([(s*.074,.154,-.089),(s*.31,.354,.045)],.009,trim,BRASS,9)
        flower((s*.198,.236,-.061),.071)
        flower((s*.224,.311,-.042),.038)
        flower((s*.272,.343,.004),.05)
        for k in range(3):
            x=s*(.196+.023*k)
            rosary([(x,.189,-.032),(x,.138,-.025),(x+.016*s,.048-k*.032,.012)],6,.007,[0xc8e3ff,gold,white])
            gem((x+.016*s,.017-k*.032,.012),.068,.014,ice)
        for j in range(8):
            x=.023*j
            line=[(s*x*.58,.19+.014*sin(j*.581),-.128+.028*j/8),
                  (s*(x+.021),.276,.002),(s*(.122+x*.57),.241,.143)]
            a.silk(line,.015,0x18233e if j%2 else 0x353555,HAIR,11,6)
    # Half moon filigree and swept snow petals
    disc(V(0,.24,-.115),.124,.0091,gold)
    for k in range(13):
        q=k*pi/12
        p=V(.139*cos(q),.248+.139*sin(q),-.117)
        planar(p,.035,.013,.009,white,IVORY,q,9)
        jewel(p,.0069,blue)
    flower((0,.224,-.146),.047)

def fan(left):
    a.select('Tessen · frost fan '+('left' if left else 'right'),22 if left else 11)
    side=-1 if left else 1
    scale=.801 if left else 1
    # The pleats are geometry. Ribs have alternating height and a second,
    # sharply pointed silhouette beyond the fabric.
    with a.at((0,0,0),roll(.144*side,0,0),scale):
        a.tube([(-.121,0,0),(.217,0,0)],.024,dark,LEATHER,12)
        n=15
        def radial(u,v):
            angle=side*(u-.5)*1.96
            r=.186+v*(.543+.046*cos(pi*u)+.027*sin(n*pi*u))
            fold=.044*cos(tau*n*u)*v
            return V(.058+r*cos(angle),r*sin(angle),fold)
        def dye(u,v):
            field=fade(0x342d68,0xe6f1ff,smooth(v*1.31))
            return fade(field,0x2a5d9f,.63*pulse(v-.87,.055))
        a.grid(radial,n*4,12,dye,SATIN,shade=lambda u,v:.782+.211*cos(n*tau*u),flip=left)
        for k in range(n+1):
            u=k/n
            root=radial(u,0)
            tip=radial(u,1)
            a.tube([(.079,0,0),root,tip],[.019,.011,.006],gold,BRASS,6)
            a.tube([root-V(0,0,.013),tip-V(0,0,.013)],.003,blue,LIGHT,4)
            reach=1.17+.421*sin(pi*u)**3+.043*sin(5*u)
            peak=radial(u,reach)
            near=radial(u-.024,.96)
            far=radial(u+.024,.96)
            middle=radial(u,1.081)-V(0,0,.066)
            a.mesh([near,far,tip,middle,peak],[(0,3,4),(3,1,4),(1,2,4),(2,0,4)],0x8dc1f9,METAL)
            a.tube([near,peak,far],[.002,.003,.0025],glow,LIGHT,4)
            if k%3==1:flower(radial(u,.72)-V(0,0,.038),.027)
        for v in (.044,.162,.88,.999):
            a.tube([radial(i/(n*2),v)-V(0,0,.008) for i in range(n*2+1)],.0044,gold,BRASS,4)
        jewel((.116,0,-.026),.031,gold,BRASS)
        pendant((-.113,0,0),.244,0x6863b2)

def ice_halo():
    a.select('Rikka · sixfold halo',24)
    for r in (.448,.486):
        disc(V(0,0,0),r,.0067,0xa6dcfc,BRASS,72)
    for k in range(6):
        angle=k*pi/3+pi*.5
        with a.at((0,0,0),roll(0,0,angle)):
            for order in [0,1]:
                for side in sides:
                    x=.412+.076*order
                    p=V(x,0,0);q=V(x+.104,side*.082,0)
                    a.tube([p,q],[.012,.002],ice if order else gold,BRASS,6)
                    a.tube([p+V(.041,.029*side,0),q+V(-.061,.012*side,0)],[.006,.002],blue,IVORY,5)
            a.tube([(.321,0,0),(.453,0,0),(.641,0,0)],[.003,.021,.001],ice,BRASS,8)
            a.tube([(.365,0,-.016),(.612,0,-.013)],.0037,blue,LIGHT,5)
            jewel((.454,0,-.017),.023,glow)
    for n in range(4):
        a.select('Frost spindle '+str(n+1),25+3*n)
        for k in range(-1,2):
            with a.at((k*.04,k*.023,0),roll(0,.3*k,-.354*k)):
                gem((0,0,0),.237 if not k else .151,.032,0xbce3fc if not k else 0x5989c2)
        a.select('Frost drop '+str(n+1),26+3*n)
        thread([(0,-.071,0),(.009,-.177,0)],gold,.003,4)
        gem((.009,-.192,0),.061,.015,ice)

def build():
    face()
    fan(False)
    fan(True)
    ice_halo()
    a.select('Snow · ermine collar',1)
    for i in range(84):
        theta=tau*i/84
        pos=ring(theta,.549,.187,.133)
        end=pos+ring(theta,rnd(-.142,-.066),.159,.106)
        a.silk([pos,pos+ring(theta,.037,.107,.083),end],lambda t:.028*(1-t**1.8)+.001,choose([white,0xe4e4fd,0xafc4e6]),HAIR,7,4,.65)
    for k in range(6):
        a.select('Sash · ribbon '+str(k+1),13+k)
        for s in sides:
            a.grid(lambda u,v:V(-.164*v,(u-.5)*(.091-.006*k)+s*.053,.027*sin(pi*v)+.042*s),
                   4,7,lambda u,v:fade(white,ice,(k+v)/6),SILK)
            a.tube([V(-.164*v,-.049+.053*s,.018*sin(pi*v)+.042*s) for v in [t/7 for t in range(8)]],.0025,gold,BRASS,4)

def underskirt():
    # Each side of the inner silk train follows the thigh. This keeps the
    # front vent closed at rest and opens it on a lunge without rigid knees.
    for s in sides:
        a.select('Uchikake · layered brocade',3 if s<0 else 5)
        def pleat(u,v):
            k=tau*u
            t=1-v
            w=.123+.073*t+.012*sin(12*k+3*t)+.009*cos(21*k-2*t)
            return ring(k,-.07-.519*t+.014*sin(4*k)*t,w,w*.936)+V(0,0,.021)
        a.grid(pleat,48,19,lambda u,v:fade(0x486394,white,smooth(v)),SILK,
               shade=lambda u,v:.871+.129*sin(12*tau*u+3*(1-v)))
        for v in (0,.082,.117):
            a.tube([pleat(i/48,v) for i in range(49)],.0036,white if v else gold,SATIN,4)
        a.select('Silk gaiter',4 if s<0 else 6)
        a.lathe([(-.432,.047),(-.311,.053),(-.15,.066),(-.078,.073),(.02,.068)],0xadbfdf,SATIN,22)
        for k in range(8):
            y=-.386+k*.039
            a.hoop(y,.061+k*.002,.063+k*.002,.0043,trim if k%3 else gold,BRASS,16)
        a.select('Snow sandal',19 if s<0 else 20)
        a.lathe([(-.073,.061,.128,-.059),(-.047,.064,.137,-.067),(-.023,.064,.121,-.059),
                 (.024,.051,.079,-.023),(.071,.048,.051)],white,SATIN,24)
        a.lathe([(-.092,.051,.118,-.063),(-.085,.066,.137,-.066),(-.064,.067,.139,-.066)],dark,LACQUER,22)
        a.hoop(-.062,.067,.141,.004,gold,BRASS,23,zoff=-.065)
        for sign in sides:
            thread([(0,-.021,-.171),(.036*sign,.015,-.115),(.061*sign,-.042,-.052)],dark,.009,8,LEATHER)
        jewel((0,-.009,-.154),.014,gold,BRASS)
    a.select('Frost · stitched boughs',12)
    for s in sides:
        for k in range(4):
            x=s*(.067+.039*k)
            y=-.261-.078*k
            z=-.288-.018*k
            thread([(x-.054*s,y+.064,z+.038),(x,y,z),(x+.046*s,y-.136,z-.071)],trim,.0029,9)
            flower((x,y,z-.008),.025+.009*sin(k*2))
