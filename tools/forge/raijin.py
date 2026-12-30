"""The thunder keeper, with deerskin drums and twin vajra mallets."""
from night_kit import *

garnet=0x941b12
storm=0x1f7572
auburn=0xd53d14

def head():
    a.select('Thunder · chiseled jade face',2)
    a.lathe([(-.116,.03,.056,-.08),(-.093,.102,.089,-.079),(-.057,.144,.124,-.048),
             (.007,.143,.153,-.023),(.102,.168,.169,-.014),(.188,.133,.141),(.236,.103,.102),(.252,.003,.007)],
            jade,IVORY,43,bias=lambda p,k,t:p+V(.008*sin(k*8)*sin(t*pi),0,0))
    # Cheek planes, heavy lower lip and two angled rows of teeth.
    planar((0,-.049,-.177),.116,.057,.025,ink,IVORY)
    planar((0,-.026,-.174),.094,.024,.031,0x911714,IVORY)
    for n in range(2):
        for k in range(-4,5):
            x=k*.0195
            y=-.022-.048*n+.013*(k/4)**2
            z=-.199+.005*(k/4)**2
            a.tube([(x,y,z),(x,y+(-.026 if not n else .02),z-.004)],[.012,.006],white,IVORY,7)
    for side in sides:
        s=side
        planar((s*.115,.031,-.12),.076,.061,.043,storm,IVORY,.47*s,21)
        planar((s*.141,.065,-.141),.063,.029,.035,jadeDark,IVORY,.591*s)
        a.orb((s*.081,.101,-.147),(.061,.057,.052),0x0b2329,LACQUER,18,12)
        a.orb((s*.081,.097,-.171),(.047,.043,.041),0xe7dfab,IVORY,20,14)
        a.orb((s*.072,.093,-.201),(.027,.024,.011),0x933122,LACQUER,17,10)
        a.orb((s*.071,.093,-.21),(.017,.019,.008),glow,LIGHT,15,9)
        planar((s*.071,.094,-.217),.005,.013,.004,ink,IVORY)
        for k in range(6):
            p=[(s*.012,.112+.024*k,-.217+.019*k),
               (s*.109,.152+.011*k,-.195+.014*k),
               (s*.163,.183+.006*k,-.15+.01*k),
               (s*.231,.264+.024*k,-.129+.018*k)]
            a.silk(p,lambda u:.021*sin(pi*u)**.55+.002,choose([0xd3591d,0x57131d,0x9b2517]),HAIR,12,6,.7)
        for k in range(3):
            pts=[(s*.063,.035-k*.014,-.173),(s*.126,.031-k*.014,-.164),(s*.149,.076-k*.014,-.144)]
            thread(pts,gold if k==0 else jadeDark,.0038)
        fang=[(s*.082,-.067,-.193),(s*.112,-.032,-.221),(s*.119,.012,-.214),(s*.133,.05,-.203)]
        a.silk(fang,lambda u:.023*(1-u**1.421)+.0003,white,IVORY,12,10)
        planar((s*.036,.029,-.192),.041,.031,.042,storm,IVORY,s*.235)
        planar((s*.031,.022,-.225),.014,.009,.009,ink,LEATHER,s*.317)
        ear=V(s*.191,.047,-.044)
        a.orb(ear,(.049,.081,.032),jade,IVORY,15,8,roll(0,0,-s*.552))
        disc(ear-V(.0,.081,.024),.061,.011)
        jewel(ear-V(0,.141,.017),.016,glow)
        # Ram's horns with segments and spiral ridges.
        spine=spline([(s*.128,.201,-.075),(s*.22,.23,-.149),(s*.274,.31,-.19),(s*.265,.383,-.098),(s*.224,.432,-.044)],26)
        a.tube(spine,lambda v:.076*(1-v**1.234)+.001,gold,BRASS,16,shade=lambda u,v:.87+.091*cos(u*tau*8))
        for k in range(1,22,2):
            a.tube([spine[k],spine[k+1]],.083*(1-(k/26)**1.234)+.001,0x773a20 if k%4==1 else 0xfedb83,BRASS,12)
    a.orb((0,.068,-.179),(.038,.067,.055),jade,IVORY,22,14)
    a.orb((0,.029,-.214),(.038,.027,.031),storm,IVORY)
    disc(V(0,.006,-.252),.03,.006,gold)
    thread([(-.12,-.061,-.166),(-.08,-.103,-.188),(0,-.112,-.183),(.08,-.103,-.188),(.12,-.061,-.166)],dark,.014,16,IVORY)
    for n in range(44):
        x=rnd(-.105,.105)
        a.silk([(x,-.083,-.171),(x,-.13,-.145),(x*.68,-.209+rnd(-.043,.024),-.073)],
               lambda u:.013*(1-u**1.44)+.0004,choose([0xe66920,0x882623,0xf0ab39]),HAIR,7,4)
    # Flame-shaped curls with a crest that reads against the rain.
    a.select('Fire crown · lacquered flame locks',2)
    for n in range(131):
        q=rnd(-2.378,2.378)
        h=rnd(.082,.249)
        r=rnd(.117,.173)
        start=ring(q,h,r,.136)
        tip=ring(q+.154,h+rnd(.062,.24),r+.129,.172)+V(.04,.037,.143)
        p=[start,start+ring(q,.091,.099),tip+V(-.025,-.058,.0),tip+V(-.074,.009,-.032)]
        w=rnd(.019,.043)
        dye=choose([0xb62911,0xa9321a,0xe76616,0x591720,0x962718])
        a.silk(p,lambda v:w*(1-v**1.27)+.001,lambda u,v:fade(dye,0xffb637,v**2*.69),HAIR,9,6,.62)
    jewel((0,.204,-.151),.024,glow)
    disc(V(0,.201,-.166),.034,.007)

def taiko():
    a.select('Celestial drum wheel · shippo',24)
    center=V(0,0,0)
    disc(center,.796,.048,0x791519,LACQUER,84)
    for r in [.719,.766,.831,.857]:
        disc(center,r,.0095,gold,BRASS,84)
    for k in range(7):
        alpha=pi/2+k*tau/7
        z=.814*cos(alpha)
        y=.814*sin(alpha)
        with a.at((z,y,0),roll(-pi/2,0,0)):
            radius=.201 if k<3 or k>=5 else .17
            a.lathe([(-.112,.002),(-.112,radius*.94),(-.089,radius),(-.021,radius*1.057),
                     (.021,radius*1.057),(.089,radius),(.112,radius*.94),(.112,.002)],
                    0x9d2111,LACQUER,33,shade=lambda u,v:.824+.162*cos(tau*u*16))
            for h in (-.104,-.072,.078,.106):
                a.hoop(h,radius*1.015,radius*1.015,.008,gold if abs(h)>.09 else trim,BRASS,27)
            for j in range(16):
                base=tau*j/16
                a.tube([ring(base,-.09,radius),ring(base+.183,.088,radius*1.058)],.0072,bronze,BRASS,5)
                jewel(ring(base,.102,radius),.011,gold,BRASS)
            for face in [1,-1]:
                with a.at((0,.116*face,0),roll(0,0,0 if face>0 else pi)):
                    a.lathe([(0,radius*.924),(.004,radius*.891),(.005,.002)],0xe6c38e,IVORY,25)
                    for r in (.701,.887):
                        a.hoop(.008,radius*r,radius*r,.0048,dark,LEATHER,24)
                    for e in range(3):
                        angle=e*tau/3
                        line=[ring(angle+.317*t,.011,radius*(.346+.092*t)) for t in [0,1,2,2.44]]
                        line.extend([ring(angle+1.3,.011,.58*radius),ring(angle+1.91,.011,.446*radius)])
                        a.silk(line,lambda t:.177*radius*(1-t)+.0013,dark,LACQUER,12,7,.41)
                        jewel(line[0],.14*radius,dark,LACQUER)
                    jewel((0,.014,0),.014,glow)
    for n in range(4):
        a.select('Rai · wind pennant '+str(n),25+3*n)
        with a.at((0,0,-.042)):
            point=[(.117,0,0),(.232,.069,.046),(.316,.13,.082),(.46,.125,.172)]
            a.silk(point,lambda t:.049*(1-t*t)+.001,0xcb421c,SATIN,12,7,.284)
            thread(point,gold,.005)
            jewel(point[0],.027,glow)

def club(left):
    a.select('Vajra · lightning rod',22 if left else 11)
    size=.936 if left else 1
    with a.at((0,0,0),roll(0,0,-pi/2),size):
        a.lathe([(-.201,.002),(-.165,.051),(-.138,.038),(-.117,.028),(.59,.033),(.764,.061),(.923,.02)],ink,LACQUER,18)
        for k in range(13):
            h=k*.051-.117
            a.hoop(h,.036,.036,.006,gold if k%2 else scarlet,BRASS if k%2 else SILK,12)
        a.lathe([(.478,.035),(.522,.103),(.639,.146),(.941,.165),(1.04,.135),(1.097,.085),(1.126,.019)],jadeDark,LACQUER,10)
        for k in range(10):
            t=k*tau/10
            profile=[ring(t,h,r) for h,r in [(.498,.03),(.609,.161),(.923,.207),(1.087,.126),(1.242,.045)]]
            a.silk(profile,lambda v:.019+.025*sin(pi*v),gold if k%2 else bronze,BRASS,15,6,.53)
            sigil=ring(t+.314,.891,.159)
            a.tube([sigil,ring(t+.314,.79,.193),ring(t+.314,.677,.14)],[.004,.012,.003],glow,LIGHT,5)
        for h,r in [(.575,.156),(.637,.184),(.981,.203),(1.073,.146)]:
            a.hoop(h,r,r,.014,trim if h==.637 else gold,BRASS,24)
        gem((0,1.216,0),.326,.057,0x94f09d)
        jewel((0,-.18,0),.023,glow)

def build():
    head()
    taiko()
    club(False)
    club(True)
    a.select('Shimenawa · waist rope',12)
    for k in range(3):
        phi=k*tau/3
        path=[ring(u,.051*sin(u*3)+.021*cos(21*u+phi),.246+.019*sin(21*u+phi),.199+.019*sin(21*u+phi)) for u in (tau*i/161 for i in range(162))]
        a.tube(path,.023,0xe4be80 if k==0 else 0xb58651,SATIN,5)
    for k in range(12):
        with a.at((0,0,0),roll(0,k*tau/12,0)):
            a.silk([(0,.017,-.197),(0,-.081,-.249),(.017,-.214,-.32)],.019,tint(silk,1.6),SATIN,8,5,.72)
            pendant((.012,-.171,-.323),.193,0xcc4922)
