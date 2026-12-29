"""A rotating gilt aureole, four bronze votive hands and a forked spear, temple axe, crescent and hooked saber."""
from costume import *

gold=0xf5ac4f
dark=0x41232c
copper=0xb3562c
ember=0xff3409
ivory=0xffdfa9

def aureole(a):
    a.select('Rin · openwork solar disc',24)
    def polar(k,r,z=0):return V(r*sin(k),r*cos(k),z)
    for r,w,c,m in [(.654,.009,copper,BRASS),(.671,.004,ember,LIGHT),(.714,.018,bronze,BRASS),
                    (.726,.007,gold,BRASS),(.757,.004,0xff6736,LIGHT),(.771,.005,gold,BRASS)]:
        a.tube([polar(tau*j/120,r) for j in range(121)],w,c,m,7,closed=True)
    for i in range(24):
        k=tau*i/24
        focus=i%3==0
        for s in sides:
            steps=10 if focus else 6
            path=[polar(k+.126*s*u,.767+.042*sin(pi*u)+.035*u-.079*u*u,.015*cos(pi*u)) for u in (n/steps for n in range(steps+1))]
            a.tube(path,.005,copper,BRASS,4)
            if focus:
                path=[polar(k+s*.057*sin(pi*u),.738+.179*u,.008*sin(2*pi*u)) for u in (n/9 for n in range(10))]
                a.tube(path,lambda u:.013-.008*u,gold,BRASS,5)
        a.orb(polar(k,.715,-.01),(.026,.026,.018) if focus else (.015,.015,.013),ember if focus else gold,LIGHT if focus else BRASS,8,4)
        if focus:
            a.silk([polar(k,r,z) for r,z in ((.64,0),(.719,-.01),(.823,-.01),(.961,.014))],
                   lambda t:.029*(1-t*t)+.001,ember,LIGHT,8,5,.5,guide=V(cos(k),-sin(k),0))
        else:
            a.tube([polar(k,.655),polar(k,.703)],.009,bronze,BRASS,6)
    # Serpentine flames are asymmetrical, leaving some of the eclipse in negative space.
    for i in range(8):
        k=(i+.5)*pi/4
        for n in range(2):
            path=[polar(k+.117*t+.039*sin(7.2*t+n),.783+.244*t-.093*n*t,.012+.037*sin(pi*t)) for t in (j/14 for j in range(15))]
            a.tube(path,lambda t:.003+.026*(1-t)**1.41,0xe3390b if not n else gold,LIGHT if not n else BRASS,5,.32,guide=V(cos(k),-sin(k),0))

def weapon(a,b):
    """Separate silhouettes and bevels for the four moves in armOf()."""
    arm=(b-27)//3
    title=['Hibari · forked spear','Kongō · temple axe','Gekkō · crescent','Tsubame · hooked saber'][arm]
    a.select(title,b)
    garnet=0x5d1321
    steel=0x574254
    def forged(spine,depth,w,shade=steel,line=0xff9134):
        # Lenticular cross-section, sharpened bevel and a hot edge inset into
        # the steel. Both faces carry the same longitudinal gold groove.
        path=spline(spine,32)
        def pt(u,v):
            j=round(v*32)
            tangent=(path[min(j+1,32)]-path[max(0,j-1)]).normalized()
            normal=V(-tangent.y,tangent.x,0)
            return path[j]+normal*(cos(tau*u)*w(v))+V(0,0,sin(tau*u)*depth*(1-v**6))
        a.grid(pt,10,32,shade,LACQUER,shade=lambda u,v:.47+.29*abs(sin(4*pi*u))+.24*sin(v*pi))
        for k in (0,.5):
            a.tube([pt(k,j/32) for j in range(33)],lambda u:.002+.007*(1-u**5),line if k==0 else ember,LIGHT,5)
        for k in (.25,.75):
            a.tube([pt(k,j/32)*1.001 for j in range(31)],lambda u:.001+.005*(1-u**6),gold,BRASS,4)
    length=(.966,.751,.562,.416)[arm]
    a.tube([(-.195,0,0),(length,0,0)],.026,garnet,LEATHER,9)
    for j in range(3):
        a.tube([roll(z=pi/2)@ring(j*2.094+t*14*pi,.0,.024)+V(t*length,0,0)
                for t in (n/71 for n in range(72))],.004,copper if j else gold,BRASS,4)
    a.tube([(.147,0,0),(length-.094,0,0)],.02,black,LACQUER,8)
    for x in (length-.074,length-.039,length-.012):
        a.tube([(x-.012,0,0),(x+.012,0,0)],.038,gold,BRASS,11)
    if arm==0:
        forged([(.76,0,0),(.936,0,0),(1.041,0,0),(1.472,0,0)],.028,
               lambda t:.002+.072*(1-t**1.6)*(.584+.74*pulse(t-.39,.21)),0x61323c,0xffcf67)
        for s in sides:
            forged([(.764,0,0),(.813,s*.128,0),(.924,s*.177,0),(1.133,s*.151,0)],.013,
                   lambda t:.003+.038*(1-t**2),0x8a5033)
            a.silk([(.728,.032*s,0),(.627,.117*s,.02),(.482,.117*s,.08),(.318,.238*s,.043)],lambda t:.029*(1-t)+.002,
                   scarlet,SATIN,12,6,.211,guide=V(0,1,0))
    elif arm==1:
        for s in sides:
            forged([(.586,0,0),(.641,.14*s,0),(.732,.25*s,0),(.798,.434*s,0)],.036,
                   lambda t:.006+.193*(1-t**3)*(.29+.83*pulse(t-.68,.445)),0x7d2c27)
            forged([(.497,.076*s,0),(.45,.232*s,0),(.559,.337*s,0)],.021,
                   lambda t:.004+.049*(1-t),copper)
        forged([(.753,0,0),(.938,0,0),(1.12,0,0)],.041,lambda t:.003+.09*(1-t*t),steel)
    elif arm==2:
        forged([(.398,-.452,0),(.699,-.353,0),(.827,-.074,0),(.783,.251,0),(.539,.466,0),(.282,.51,0)],.026,
               lambda t:.002+.126*sin(pi*t)**1.61,0x996144,0xffc149)
        for s in sides:
            a.silk([(.323,0,0),(.548,.095*s,0),(.52,.246*s,0),(.667,.266*s,0)],
                   lambda t:.012+.007*sin(t*pi),gold,BRASS,12,7)
    else:
        forged([(.274,0,0),(.586,.014,0),(.922,.117,0),(1.113,.278,0),(1.059,.441,0)],.025,
               lambda t:.005+.082*(1-t**5)*(.52+.82*pulse(t-.72,.235)),0x572c34)
        for n in range(4):
            x=.569+.121*n
            y=.021*n*n
            forged([(x,y,0),(x-.047,y+.113,0),(x-.147,y+.151,0)],.012,lambda t:.002+.035*(1-t**2))
    for s in sides:
        a.orb((length-.012,0,s*.024),(.081,.083,.031),bronze,BRASS,15,6)
        a.orb((length-.012,0,s*.041),(.053,.055,.024),ember,LIGHT,12,6)
        a.orb((length-.012,0,s*.056),(.021,.036,.011),ivory,LIGHT,9,5)

def blade(a,b,s,upper):
    weapon(a,b)
    # Crescent guard and a gilded cord wound around the handle.
    a.tube([V(-.172,0,0),V(.132,0,0)],.023,0x621c17,LEATHER,9)
    for u in (-.161,-.134,-.092,.087,.116):
        a.tube([V(u,0,0),V(u+.018,0,0)],.027,gold,BRASS,9)
    for j in sides:
        a.silk([(.13,0,0),(.109,j*.069,0),(.135,j*.107,0),(.189,j*.156,0)],
               lambda t:.036*(1-t**1.7)+.001,gold,BRASS,9,6,.52)
    a.orb((.114,0,0),(.061,.062,.031),copper,BRASS,10,6)
    a.orb((.114,0,-.028),(.023,.023,.017),ember,LIGHT,8,5)
    # Armoured clenched fist, with four individually bent fingers.
    a.select('Gilt votive hand',b)
    a.orb((0,.012,.024),(.075,.071,.044),dark,LEATHER,11,7)
    for n in range(4):
        x=s*(.045-.031*n)
        a.silk([(x,.019,.058),(x,-.032,.035),(x,-.042,-.014),(x,-.009,-.044),(x,.017,-.023)],lambda u:.017-.006*u,gold,BRASS,8,6)
        a.orb((x,-.024,-.037),(.015,.018,.011),copper,BRASS,7,4)
    a.silk([(.046*s,.018,.049),(.056*s,.042,.008),(.033*s,.043,-.03),(-.019*s,.018,-.042)],lambda u:.023-.008*u,copper,BRASS,9,7)

def arm(a,k):
    s=1 if k%2 else -1
    high=k<2
    b=25+k*3
    a.select('Bronze · raised upper arm' if high else 'Bronze · outstretched upper arm',b)
    for p in (0,-.394):
        a.orb((0,p,0),(.087,.089,.082),copper,BRASS,12,7)
        a.orb((0,p,-.056),(.053,.053,.046),dark,LACQUER,10,5)
        a.orb((0,p,-.087),(.034,.034,.026),ember,LIGHT,10,5)
    a.lathe([(-.378,.067),(-.297,.056),(-.224,.073),(-.159,.105),(-.09,.093),(-.035,.062)],0x64202e,LACQUER,15)
    for j in range(5):
        k0=-.072-j*.056
        a.hoop(k0,.074+.024*sin(j*pi/3),.077+.024*sin(j*pi/3),.011 if j in (0,3) else .006,gold,BRASS,14)
    for n in range(4):
        v=n*tau/4
        a.silk([ring(v,-.04,.058),ring(v+s*.23,-.144,.113),ring(v,-.213,.087),ring(v,-.333,.064)],
               .006,ember if n%2 else gold,LIGHT if n%2 else BRASS,8,5)
    a.select('Bronze · lotus vambrace',b+1)
    a.lathe([(-.454,.037),(-.386,.052),(-.16,.083),(-.129,.105),(-.064,.116),(-.001,.042)],dark,LACQUER,18)
    for j in range(6):
        k0=-.079-.059*j
        r=.106-.011*j
        a.lathe([(k0-.061,r-.017),(k0-.051,r+.003),(k0-.014,r+.011),(k0,r-.024)],copper if j%2 else 0x81332d,BRASS,15)
        a.hoop(k0-.016,r+.01,r+.01,.005,gold,BRASS,16)
        a.orb((0,k0-.031,-r-.008),(.012,.015,.011),ember if not j%2 else gold,LIGHT if not j%2 else BRASS,8,4)
    for u in (-.053,-.375,-.397):
        r=.119 if u==-.053 else .065
        a.hoop(u,r,r,.011,gold,BRASS,19)
    blade(a,b+2,s,high)

def six_arms(a):
    aureole(a)
    for i in range(4):arm(a,i)

