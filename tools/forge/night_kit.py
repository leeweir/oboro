"""Three independent nocturnal challengers. Sculpt, rig and game vertex export.
Run in Blender with -- Tengu, -- Yuki or -- Raijin, after tools/pose.mjs.
The starting space is Y-up, forward -Z. Each model has its own weights,
accessories, articulations, silhouette and weapon contact length.
"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from atelier import *
from costume import legs,twist_rope,sides,ink,brass,bronze,black,hiGold,scarlet
from armour import palms
from studio import pose_scene,light_rig,aim

key=sys.argv[sys.argv.index('--')+1]
bird=key=='Tengu'
snow=key=='Yuki'
drum=key=='Raijin'
assert bird or snow or drum
init()
random.seed(6307+{'Yuki':0,'Raijin':1,'Tengu':2}[key])
a=Model(1)
gold=0xe6b961 if not snow else 0xb4dbef
trim=0x946137 if not snow else 0x799ab9
glow=0xff973d if bird else 0xc1faff if snow else 0x9dff9a
dark=0x14273a if bird else 0x302655 if snow else 0x123132
silk=0x552f3c if bird else 0x6585b7 if snow else 0xa52e22
white=0xf2dfb8 if not snow else 0xf5f6ff
jade=0x267373
blue=0x5edbff
jadeDark=0x194a51

def thread(p,c,w=.004,n=12,mat=BRASS):
    a.silk(p,w,c,mat,n,5)

def jewel(p,r,c=glow,material=LIGHT):
    a.orb(p,(r,r,r),c,material,10,6)

def pendant(p,length,dye):
    x,y,z=p
    a.silk([p,(x,y-length*.35,z-.014),(x+.015,y-length*.55,z)],.003,dye,SATIN,7,4)
    jewel((x+.014,y-length*.54,z),.012,gold,BRASS)
    for n in range(7):
        t=tau*n/7
        a.silk([(x+.014,y-.55*length,z),(x+.011*cos(t),y-length*.72,z+.012*sin(t)),
                (x+.026*cos(t)-.029,y-length+rnd(-.015,.02),z+.019*sin(t)+.022)],
               lambda u:.007*(1-u)+.0012,dye if n else gold,SATIN,6,3)

def planar(p,width,height,depth,c,m,angle=0,n=12):
    a.orb(p,(width,height,depth),c,m,n,6,rot=roll(0,0,angle))

def disc(center,r,w,c=gold,m=BRASS,count=42):
    a.tube([center+V(r*cos(i*tau/count),r*sin(i*tau/count),0) for i in range(count+1)],w,c,m,6,closed=True)

def gem(p,height,radius,dye):
    x,y,z=p
    # Marquise facet pairs on a gilt collet
    for side in (-1,1):
        with a.at((x,y,z),roll(0,0,pi if side<0 else 0)):
            a.lathe([(-.001,radius),(.21*height,radius*.85),(.63*height,.0004)],dye,IVORY,6,
                     shade=lambda u,v:.84+.12*sin(tau*u*2)+.19*v)
            a.tube([(0,0,-radius-.002),(0,.62*height,0)],lambda v:radius*.12*(1-v)+.0003,glow,LIGHT,4)
    a.hoop(y,radius,radius,.003,trim,BRASS,8,zoff=z,xoff=x)

def flower(p,r,count=6):
    with a.at(p):
        for i in range(count):
            t=tau*i/count
            planar((r*.57*cos(t),r*.57*sin(t),-.002),r*.535,r*.209,r*.154,
                   white if snow else gold,IVORY if snow else BRASS,t,8)
        jewel((0,0,-r*.22),r*.29,glow)

def rosary(points,count,radius,colors):
    path=spline(points,count)
    a.tube(path,radius*.22,0x842f20,SATIN,4)
    for i,p in enumerate(path):
        color=colors[i%len(colors)]
        jewel(p,radius,color,BRASS if color==gold else IVORY if color==white else LACQUER)

def cuff(side):
    limb=8 if side<0 else 10
    a.select('Wrist · articulated cuff',limb)
    r=.077 if bird else .063 if snow else .096
    a.lathe([(-.335,.045),(-.253,r*.83),(-.137,r),(-.042,r*1.038),(.031,r*.84)],jade if drum else dark,LEATHER,21)
    for j in range(4 if snow else 6):
        h=-.051-.042*j
        radius=r*(1.25-.05*j)
        a.lathe([(h-.04,radius),(h-.018,radius*1.058),(h+.013,radius*.96)],white if snow else 0x365360 if bird else 0x763d27,LACQUER,14,
                shade=lambda u,v:.53+.38*sin(v*pi)+.11*cos(9*tau*u))
        a.hoop(h-.031,radius*1.045,radius*1.045,.004 if j%2 else .006,gold if j%2 else trim,BRASS,16)
        for t in [-.6,.6]:
            pos=ring(side*1.57+t,h-.013,radius*1.055)
            jewel(pos,.0073,glow if snow and j%2 else gold,BRASS if not snow else IVORY)
    a.hoop(-.287,.061,.061,.011,silk,SATIN,16)
    a.hoop(-.296,.066,.066,.003,gold,BRASS,16)
    palms(a,side,not snow)

def sleeve(side):
    bone=7 if side<0 else 9
    a.select('Uwa · tied sleeve',bone)
    if drum:
        a.orb((0,-.046,0),(.158,.143,.171),jade,IVORY,24,13)
        a.orb((.03*side,-.19,0),(.114,.172,.119),jade,IVORY,20,12)
        a.orb((0,-.167,-.057),(.106,.141,.089),0x33777a,IVORY,16,12)
        for k in range(3):
            h=-.126-.032*k
            a.hoop(h,.131,.144,.023,trim if k!=1 else dark,BRASS if k!=1 else LEATHER,24)
        planar((.135*side,-.16,-.062),.039,.052,.024,gold,BRASS)
        for k in range(4):
            h=-.046-.055*k
            thread([(.125*side,h,.064),(.153*side,h-.028,.007),(.124*side,h-.051,-.061)],gold,.004,6)
    else:
        def folds(u,v):
            ang=tau*u
            r=(.122+.047*(1-v) if snow else .096+.025*sin(v*pi))+.009*cos(11*ang+v*4)+.005*sin(19*ang+v*2)
            return ring(ang,-.338+.402*v+.012*cos(6*ang),r,r*1.12)
        a.grid(folds,48,14,lambda u,v:fade(silk,white if snow else dark,smooth(v)),SILK,
               shade=lambda u,v:.83+.172*cos(11*tau*u+v*4)+.051*sin(19*tau*u))
        for v in [.01,.101,.785]:
            a.tube([folds(i/48,v)+ring(tau*i/48,0,.004) for i in range(49)],.007 if v<.08 else .0041,gold,BRASS,5)
        a.orb((0,0,.001),(.122,.105,.141),white if snow else ink,SATIN)
        if snow:
            # Cut-back tails let the hand and paired fans clear the silk.
            def panel(u,v):
                x=(u-.5)*(.203+.118*v)
                return V(x+.019*sin(u*9+5*v),-.171-.333*v+.049*sin(u*pi)*v,.082+.099*v+.078*v*v+.031*cos(u*23+v))
            a.grid(panel,24,10,lambda u,v:fade(0xf1f8ff,0x435988,smooth(v)),SATIN)
            for v in [.9,1]:
                a.tube([panel(k/30,v) for k in range(31)],.006,gold,BRASS,4)
        for k in range(3):
            a.hoop(-.018+.028*k,.127,.143,.009,gold if k==1 else dark,BRASS if k==1 else SILK,23)
    a.orb((0,-.318,0),(.095,.089,.096),dark,LEATHER)
    cuff(side)

def robe():
    a.select('Kosode · folded collar',1)
    if not drum:
        a.lathe([(-.074,.185,.133),(.09,.179,.122),(.196,.156,.119),(.328,.191,.144),
                 (.417,.221,.156),(.522,.219,.128),(.573,.15,.117),(.652,.088,.076)],
                white if snow else dark,SILK,43,bias=lambda p,k,t:p*(1+.021*cos(14*k+t)))
        for n in range(5):
            s=(-1)**n
            p=[(-s*.158,.047+.038*n,-.112),(-s*.017,.231+.036*n,-.174),
               (s*.126,.421+.018*n,-.168),(s*.136,.552+.014*n,-.111),(s*.075,.612+.006*n,.093)]
            a.silk(p,.034,white if snow and n%2 else silk,SATIN,16,7,.452)
            thread([V(*v)+V(0,.022,-.013) for v in p],gold,.004,15)
        if snow:
            rosary([(-.122,.568,-.107),(-.091,.447,-.177),(0,.415,-.198),(.115,.521,-.146),(.112,.588,-.091)],23,.011,[gold,white,white])
            flower((0,.407,-.215),.052)
        else:
            rosary([(-.144,.595,-.132),(-.118,.405,-.214),(0,.317,-.236),(.15,.458,-.174),(.134,.591,-.139)],17,.024,[0x191926,0x231d2a,gold,0x7e3028])
            flower((0,.306,-.255),.036,8)
    else:
        a.select('Storm · hammered breast and rib cage',1)
        a.lathe([(-.102,.221,.159),(.122,.208,.162),(.197,.199,.162),(.293,.245,.172),(.437,.31,.187),
                 (.515,.301,.155),(.581,.206,.153),(.638,.12,.111)],jade,IVORY,46,
                bias=lambda p,k,t:p*(1+.013*sin(9*k+.21*t)),shade=lambda u,v:.73+.24*v)
        for s in sides:
            a.orb((s*.126,.438,-.117),(.151,.102,.086),jade,IVORY,25,13,rot=roll(0,s*.266,s*.171))
            for k in range(3):
                a.orb((s*(.066+k*.005),.173+k*.065,-.134),(.072,.045,.047),jade,IVORY,14,8)
            for k in range(3):
                p=[(s*.217,.457-.046*k,-.164),(s*.147,.381-.046*k,-.198),(s*.104,.357-.046*k,-.186)]
                thread(p,0xa0bd7c,.0031,9,IVORY)
            a.silk([(s*.081,.658,-.011),(s*.146,.537,-.092),(s*.258,.465,-.067)],
                   .079,0x305d58,IVORY,8,9)
        rosary([(-.198,.571,-.153),(-.185,.456,-.208),(0,.317,-.22),(.157,.429,-.21),(.171,.581,-.171)],14,.038,[gold,0x257169,0x092239])
        disc(V(0,.305,-.251),.058,.013)
        jewel((0,.306,-.257),.031,glow)
    a.lathe([(.5,.08),(.657,.076),(.719,.07)],white if snow else jade if drum else ink,IVORY,20)
    a.select('Obi · threaded panels',12)
    for k in range(4):
        y=-.063+k*.045
        w=.217+.016*drum-.008*k
        a.lathe([(y-.031,w+.014,w*.84),(y,w+.017,w*.89),(y+.042,w,w*.79)],dark if k%2 else silk,SATIN,32)
        a.hoop(y-.021,w+.017,w*.871,.007,gold if k%2 else trim,BRASS,32)
    for n in range(2):
        twist_rope(a,[(-.228,-.048+n*.05,0),(-.147,-.036+n*.044,-.157),(.067,.012,-.218),
                      (.183,-.039+n*.05,-.132),(.219,-.027+n*.033,0)],.012,0xc83218 if not snow else 0x4763a7,spirals=10)
    disc(V(.044,.001,-.213),.051,.007,gold)
    jewel((.044,.001,-.213),.021,glow)
    for s in sides:pendant((.044+.017*s,-.016,-.231),.257-.032*s,silk)
    for s in sides:
        def skirt(u,v):
            k=(.048+u*(pi-.093))*s
            t=1-v;f=.012*sin(41*u+v*2)+.012*sin(21*u-3*v)+.006*sin(67*u+v)
            height=(.728 if snow else .424 if bird else .392)+.105*cos(k)+.016*sin(u*43)
            r=.213+(.26 if snow else .166)*t+f
            return ring(k,-.045-height*t,r,r*.89)+V(.054*sin(k*2)*t*t,0,(.032 if snow else .157)*t*t)
        dye=0x443263 if snow else 0x183342 if bird else 0x6d1c21
        a.grid(skirt,74,19,lambda u,v:fade(dye,white if snow else silk,smooth(v)),SILK,
               uv=lambda u,v:(2*u,v),shade=lambda u,v:.79+.178*sin(41*u+v*2)+.061*sin(67*u+v),flip=s<0)
        for v in [.015,.058,.189]:
            a.tube([skirt(k/72,v)+ring(s*pi*k/72,0,.004) for k in range(73)],.0045 if v<.05 else .0029,gold,BRASS,5)
        for n in range(12):
            q=.04+n/13
            path=[skirt(q+.024*sin(t*tau),.022+t*.167)+ring(q*pi*s,0,.007) for t in [i/12 for i in range(13)]]
            a.tube(path,lambda u:.004*(1-u)+.00031,white if snow else gold,SATIN,4)
    for s in sides:sleeve(s)
    if snow:
        from yuki import underskirt
        underskirt()
    else:legs(a,True)
