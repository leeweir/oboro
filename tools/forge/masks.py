from costume import *

def kasa(a):
    # Sedge and split bamboo weave; blackened bands with gilt trim.
    with a.at((0,.106,-.004),roll(-.019,.11,-.058)):
        def weave(u,v):
            theta=tau*u
            r=.042+.396*v
            h=.212*(1-v**1.21)+.022*v**3+.011*cos(theta*2+.7)*v+.007*cos(5*theta)*v*v+.0017*cos(theta*53)
            return ring(theta,h,r,r*1.027)
        a.grid(weave,128,15,0x81532b,SATIN,flip=True,shade=lambda u,v:sat(.86+.14*sin(135*u)+.163*sin(237*u)+.08*sin(v*49+u)))
        a.grid(lambda u,v:weave(u,v)+V(0,-.014,0),56,5,0x412418,LEATHER,uv=lambda u,v:(u*7,v))
        for n in range(156):
            t=(n+.19)/156
            main=n%13==0
            points=[weave(t,k/9)+V(0,.0014,0) for k in range(10)]
            a.tube(points,lambda v:(.0012+.0049*v)*(.76 if not main else 1.05),0x281413 if main else choose([0x7d4f25,0xc28c50,0xa66e35,0x86532d,0x89582a]),SATIN,3,flat=.68)
            if n%9==2:
                p=points[-1]
                a.tube([p,p+ring(t*tau,rnd(-.032,.002),rnd(.015,.048))],[.0024,.0006],0xc4854d,SATIN,4)
        for i in range(16):
            v=(i+.9)/17.5
            a.tube([weave(k/72,v)+V(0,.0038+.0014*sin(131*tau*k/72),0) for k in range(73)],.0017,0xbc854d if i%4 else 0x4b2615,SATIN,4,closed=True)
        for v,w,h,c in [(.995,.012,0,0x20161a),(.967,.004,.002,bronze),(.936,.003,.002,brass),(.282,.005,.008,0x28151a),(.244,.003,.008,bronze)]:
            a.tube([weave(i/84,v)+V(0,h,0) for i in range(85)],w,c,BRASS if c in [brass,bronze] else LEATHER,6,closed=True)
        a.lathe([(.201,.089),(.207,.087),(.22,.061),(.231,.052),(.237,.016),(.243,.002)],0x2a1721,LACQUER,26)
        a.hoop(.216,.074,.074,.004,brass,BRASS)
        for n in range(12):a.orb(ring(n*tau/12,.207,.082),(.005,.005,.005),brass,BRASS,6,3)
        # Black lacquer clips, interleaved tamped reeds, rain beads and
        # two concentric gold cords follow the bent rim from both sides.
        for n in range(42):
            v=n/42
            if n%3==0:
                a.grid(lambda u,t:weave(v+(u-.5)*.016,.904+.093*t)+V(0,.007,0),4,4,ink,LACQUER)
                for sign in sides:
                    a.tube([weave(v+sign*.006,.91+k*.014)+V(0,.008,.0) for k in range(7)],
                           .0024,brass,BRASS,4)
                a.orb(weave(v,.942)+V(0,.009,0),(.006,.005,.006),hiGold,BRASS,7,4)
            if n%4==1:
                a.orb(weave(v,.998)+V(0,-.012,0),(.003,.006+.004*cos(n),.004),0xbcdfe9,METAL,6,4)
        for s in sides:
            a.tube([weave(n/169,.41+.042*cos(n*12*tau/169)*s)+V(0,.009,0) for n in range(170)],
                    .0032,brass if s>0 else bronze,BRASS,4)
        # A torn tassel tied to the rear brim catches the same wind as the cape.
        for n in range(8):
            p=weave(.927+.028*n/8,.942)
            a.silk([p,p+V(-.035,-.08,.021),p+V(-.08,-.142,.033),p+V(-.145,-.16-rnd(0,.045),.008)],lambda t:.004*(1-.95*t),scarlet if n%2 else bronze,SATIN,7,4)
    for s in sides:
        a.silk([(s*.271,.242,-.027),(s*.164,.048,-.044),(s*.104,-.039,-.084),(0,-.074,-.075)],.005,rope,SATIN,11,5)
    for j in range(44):
        k=(j/44)*tau
        a.tube([ring(k,.291,.079),ring(k,.188,.325),ring(k,.129,.411)],[.003,.004,.0025],0x5a3622,LEATHER,4)
    # Silver wisps under the brim.
    for n in range(48):
        k=rnd(-1.86,1.86)
        p=ring(k,.162,.099,.128)
        ap=ring(k*.81,.078,.129,.13)
        tip=ring(k*.56,-rnd(.032,.155),.123,.134)
        tip+=V(-.09,0,.023)
        a.silk([p,ap,tip],lambda t:.017*(1-t**1.8)+.001,choose([0x333138,0x473c3a,0x1f2234,0x857061,0x6b6061]),HAIR,6,4,.43)

def horn(a,s):
    # A fluted crescent, polished toward the tip.
    p=[(.067*s,.161,-.204),(.156*s,.179,-.223),(.258*s,.246,-.218),(.339*s,.355,-.194),(.394*s,.512,-.123),(.37*s,.615,.001)]
    spine=spline(p,22)
    a.tube(spine,lambda t:.063*(1-t**1.7)+.0015,lambda u,v:fade(0x662814,0xffdb78,smooth(v*1.7)),BRASS,12,.63,guide=V(0,0,1),shade=lambda u,v:.92+.14*cos(u*tau*6))
    for b in (-1,1):
        a.tube([v+V(.019*s*(1-i/22),.024*(1-i/22),b*(.062*(1-(i/22)**1.7))) for i,v in enumerate(spine)],lambda t:.0045*(1-t)+.00045,hiGold,BRASS,5)
    for i in (2,4,6):
        v=spine[i];tan=(spine[i+1]-spine[i-1]).normalized()
        a.tube([v-tan*.005,v+tan*.005],.064*(1-(i/22)**1.7)+.004,0x361716,METAL,11,.72,guide=V(0,0,1))

def kabuto(a):
    # White yak mane, grouped into locks rather than a solid helmet shell.
    for n in range(134):
        k=rnd(-2.35,2.35)
        length=rnd(.232,.497)
        p=ring(k,.217,.102,.118)
        q=ring(k,.132,.223,.215)
        r=ring(k*.967,.041,.234,.287)
        t=ring(k*1.095,.096-length,.26+rnd(-.03,.07),.39)
        t+=V(rnd(-.037,.099),rnd(-.097,.048),.113)
        col=choose([0x867e72,0xddd7c6,0xb0a695,0xece5cc,0x736d6a])
        a.silk([p,q,r,t],lambda v:.018*(1-v**1.5)+.001,col,HAIR,9,5,.55,shade=lambda u,v:.66+.47*v)
        if n%2==0:
            a.silk([p,q*1.085,r*1.14,t+V(.031,-.03,.026)],lambda v:.008*(1-v)+.0001,bone,HAIR,6,3)
    a.orb((0,.128,.014),(.169,.161,.18),0x281924,LACQUER,28,13)
    for n in range(21):
        k=tau*n/21
        a.tube([ring(k,.125+.163*sin(pi*t/2),.17*cos(pi*t/2),.18*cos(pi*t/2))+V(0,0,.016) for t in [j/9 for j in range(10)]],.004,bronze if n%3==0 else iron,METAL,5)
    for i in range(4):
        h=.145-i*.043;r=.191+.017*i
        a.lathe([(h-.04,r,r+.016),(h-.029,r,r+.015),(h+.024,r-.018,r)],0x581220,LACQUER,24,(-2.08,2.08))
        a.hoop(h-.03,r+.001,r+.016,.004,brass,BRASS,start=-2.09,end=2.09)
    a.lathe([(.157,.179,.208),(.175,.173,.217),(.198,.169,.201),(.231,.152,.169)],0x491324,LACQUER,28,(1.73,4.55),
            bias=lambda p,k,v:p+V(0,.03*cos(3*k),0))
    for s in sides:horn(a,s)
    for r,c,y in [(.038,bronze,.211),(.027,brass,.217),(.014,0xff2009,.223)]:
        a.orb((0,y,-.251+.48*r),(r*1.21,r*1.43,r*.49),c,BRASS if r>.017 else LIGHT,12,7)
    a.lathe([(.263,.03),(.295,.068),(.324,.036),(.332,.001)],brass,BRASS,10)

from oracle import menpo
def mask(a,demon):
    a.select('Menpo · carved mask',2)
    menpo(a,demon)
    a.select('Kabuto · moon horns' if demon else 'Kasa · split bamboo',2)
    if demon:kabuto(a)
    else:kasa(a)

