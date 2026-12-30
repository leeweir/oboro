"""Sakuya, the moon crane. A single pauldron on the left shoulder.
The mask, hat, sword, sheath and ornaments are all removable components."""
from finish import *
height=1801 if studio else 1742
ratio=1.643
studioratio=.632
hc=V((0,-46,1598) if studio else (-12,-155,1539))
hm=I if studio else rz(-.063)@ry(-.057)@rx(.044)
wc=V((0,0,1083) if studio else (2,-28,1004))
wm=I if studio else rz(-.225)@ry(.031)@rx(.113)
def lenses(lens):
    t=hc+hm@V((0,-97,-16))
    for key,theta in [('eyes',0.),('three',.749),('side',pi/2),('neck',pi),('left',-.87)]:
        lens(key,t+hm@rz(theta)@V((0,-976,4)),t,356,1.034)
    lens('mask',hc+hm@V((191,-750,-54)),hc+hm@V((0,-95,-23)),298,1.107,dof=-8,f=14.1)
    lens('kasa',hc+V((-429,-892,376)),hc+V((0,-51,57)),812,1.31,dof=-97,f=14.3)
    lens('bust',(319,-2179,1397),(0,-99,1372),998,1.156,dof=-49,f=6.108)
    lens('hero',(0,-4531,637),(0,-41,849),2927,1.25,dof=-176,f=5.417)
    lens('cape',(25,3098,1221),(0,156,1086),1686,1.131)
    lens('reverse',(701,3520,1601),(149,69,1083),3046,1.77778,dof=7,f=5.31)
    lens('thread',(22,1772,1072),(0,257,1050),604,1.053)
    lens('embroidery',(1171,-992,1007),(895,344,954),775,1.211)
    lens('player',(0,2720,1192),(213,92,1049),2520,1.77778)
    lens('duel',(-1599,-3127,1411),(-145,-199,1232),2164,1.77778,dof=-86,f=4.619)
    lens('grip',(-935,-1831,971),(-435,-346,834),426,1.192,dof=-11,f=14.61)
    lens('wrist',(-781,-1568,928),(-425,-358,822),287,1.125)
    lens('saya',(847,-1516,923),(210,-207,1006),573,1.251)
    lens('obi',(658,-1842,1078),(71,-113,1091),882,1.34)
    lens('waraji',(-786,-1517,201),(-404,-461,144),531,1.281)
    lens('legs',(-422,-2818,439),(-133,-217,451),1855,1.731)
    lens('display',(0,-6000,960),(0,0,960),2851,1.5,True)
def create():
    if relics:
        display()
        return
    p=joint('S01   |   Head',C0,hc,hm)
    if feature('mask'):
        import kitsune
        kitsune.create(p)
    if feature('head'):
        import anatomy
        a=joint('S02   |   Face',C1,(0,13,-6),par=p)
        a.scale=(.944,.917,.923)
        anatomy.jaw(a,'Sakuya')
        if feature('mask'):kitsune.lining(p)
    if feature('hair'):
        import sable
        sable.make(p)
    if feature('kasa'):
        import kasa
        kasa.make(p)
    torso=joint('S04   |   Moon cuirass',C0,wc,wm)
    if feature('armor'):
        import tsuki
        tsuki.sode(torso,V((166,-17,285) if studio else (186,-29,282)),rz(.838 if studio else 1.075)@ry(.106 if studio else .146)@rx(0 if studio else -.201))
        tsuki.chest(torso)
        tsuki.obi(torso)
    if feature('scarf'):
        import akane
        akane.shawl(torso);akane.tails(torso)
    if feature('arms'):arms()
    if feature('legs'):
        import hakama
        hakama.dress(wc,wm,torso)
    if feature('cape'):
        import haori
        haori.coat()
def display():
    import kitsune
    p=joint('A01   |   White fox',C0,(0,0,1362))
    p.scale=(2.487,)*3
    kitsune.create(p,alone=True)
    import kasa,tsuki
    hat=joint('A02   |   Kasa',C0,(-808,0,1363),rx(.25)@ry(-.019))
    hat.scale=(1.718,)*3
    kasa.make(hat,True)
    sode=tsuki.sode(CONTROL,V((851,0,1361)),ry(-.307)@rz(.286)@rx(.086))
    sode.scale=(2.63,)*3
    jewel=tsuki.crescent(CONTROL,V((410,0,1148)),front,alone=True)
    jewel.scale=(2.749,)*3

    import kage
    a=kage.katana(V((-663,0,721)),rz(.371)@ry(pi/2)@rz(pi))
    a.scale=(2.704,)*3
    b=kage.saya(V((-1239,0,369)),ry(pi/2)@rz(pi))
    b.scale=(2.945,)*3


def arms():
    import tsuki,kage,gear
    from glove import Palm
    from bindings import braid
    grip={-1:V((-408,-356,827)),1:V((211,-231,987))}
    axes={-1:unit(V((-.732,-.407,-.561))),1:unit(V((.922,.214,-.366)))}
    if hero:
        kage.katana(grip[-1]+89*axes[-1],align(axes[-1])@rz(.053))
        kage.saya(grip[1]-91*axes[1],align(axes[1])@rz(-.112))
    for s in both:
        g=C5+'/5.2   |   手甲'+side(s)
        a=wc+wm@V((s*172,-1,295))
        if studio:
            b=V((s*276,-29,1136))
            w=V((s*373,-63,933))
            palm=Palm(s,b,g,w,size=1.038,twist=-s*.614)
        else:
            b=V((-315,-128,1093) if s<0 else (412,-68,1154))
            aim=axes[s]*(-s)
            palm=Palm(s,b,g,grip[s],aim,size=1.064 if s<0 else 1.134,twist=-.753 if s<0 else -.168,oblique=.645 if s<0 else .607)
            w=palm.origin
        phase('Arm',s,'wrist',w,'links',(b-a).length,(w-b).length)
        palm.build(variant='cast')
        d=unit(b-w)
        gear.sleeve(g,s,CONTROL,a,b,w,.876,tsuki.mauve,cover=False)
        dowel('Kote   /   lining',g,w-d*26,b-d*41,(32.1,51),darkleather,CONTROL)
        br,pt=gear.vambrace('Kote   /   dark splints'+side(s),g,CONTROL,w-d*7,b-d*39,34.66,48.97,
                           main=tsuki.midnight[0],trim=tsuki.reliefbronze,band=bronze,inner=darkleather,
                           face=-Y,count=10,swirl=.067*s,flute=.684)
        for k in range(3):
            def band(q,v):
                r=32.651+.734*k+1.4*arch(v)
                return V((r*sin(q),-r*.941*cos(q),-19.12+k*6.15+v*9.83+sin(q+s*1.34*k)*3.1))
            shell('Kote   /   layered doeskin',g,band,36,5,darkleather,br,thick=2.14,bev=.667)
            pipe('Kote   /   waxed seam',g,samples(lambda t:band(t*tau,.157),45,True),.87,wax[1],br,loop=True)
        for u in [.091,.876]:
            for i in range(2):
                braid('Kote   /   tie',g,br,lambda t:pt(t*tau,u+i*.032+.018*cos(tau*t+s),8.1+i*.641),3.48,tsuki.redrope,loop=True,thread=False)
    phase('Sword and saya')


def shrine():
    from tsukiyo import build
    build()
