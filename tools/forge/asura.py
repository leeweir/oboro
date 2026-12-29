"""A rotating gilt aureole, four bronze votive hands and four flame swords."""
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

def blade(a,b,s,upper):
    a.select('Fudo · flame sword',b)
    r=.911 if upper else .802
    def spine(u):
        return V(.107+r*u,.142*u*u+.011*sin(u*6*pi)*sin(u*pi),0)
    def point(u,v):
        p=spine(v)
        w=(.049+.012*sin(v*8*pi)+.081*pulse(v-.8,.113)+.047*pulse(v-.11,.092))*(1-v**4)
        k=u*tau
        return p+V(0,w*cos(k),(.012+.009*cos(v*pi))*sin(k))
    a.grid(point,8,48,0x8d4536,BRASS,shade=lambda u,v:.43+.42*cos(u*15)+.25*sin(v*19))
    for c in [0,.5]:
        a.tube([point(c,i/48) for i in range(49)],lambda u:.0055*(1-u**8)+.0007,0xff6f22 if not c else ember,LIGHT,5)
    for k in (.25,.75):
        a.tube([point(k,i/32)*1.001 for i in range(33)],.0047,gold,BRASS,4)
    for j in range(6):
        p=point(.75,.084+j*.076)
        a.orb(p,(.013,.013,.008),ember,LIGHT,6,3)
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

