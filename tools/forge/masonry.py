"""Architectural carving for the Silver Cloud Court, in metres."""
from costume import *
stone=0x586a7f
lichen=0x737f74
charcoal=0x293342
cloud=0x425360
lead=0x303948
pine=0x192627
teal=0x314949
russet=0xaf271a
verm=0xda4024
cedar=0x792220
gilt=0xc6883c
lamp=0xff9536
paper=0xffdb7a
patina=0x725b3f

def beam(a,center,dims,c,m=STONE,edge=.015,bend=None,n=1,uvscale=.85):
    """Bevelled joist with separately shaded end grain and optional swept rise."""
    w,h,d=dims
    r=min(edge,h*.22,d*.22,w*.22)
    y=h*.5;z=d*.5
    around=[(-y+r,z),(-y+2*r,z),(y-2*r,z),(y-r,z),(y,z-r),(y,z-2*r),
            (y,-z+2*r),(y,-z+r),(y-r,-z),(y-2*r,-z),(-y+2*r,-z),(-y+r,-z),
            (-y,-z+r),(-y,-z+2*r),(-y,z-2*r),(-y,z-r),(-y+r,z)]
    # A continuous distance along the cross section avoids texture stretch.
    metrics=[0]
    for (y0,z0),(y1,z1) in zip(around,around[1:]):
        metrics.append(metrics[-1]+math.hypot(y1-y0,z1-z0))
    off1,off2=rnd(0,2),rnd(0,2)
    def pt(u,v):
        yy,zz=around[round(v*16)]
        return V((u-.5)*w,yy+(bend(u) if bend else 0.),zz)
    with a.at(center):
        a.grid(pt,n,16,c,m,uv=lambda u,v:(off1+u*w*uvscale,off2+metrics[round(v*16)]*uvscale),
               shade=lambda u,v:(.82+.18*sin(pi*u) if n>1 else 1.)*(.75+.23*smooth(.45+pt(u,v).y/h)))
        for end in (0,1):
            pts=[pt(end,j/16) for j in range(0,16,1)]
            a.mesh(pts,[range(16) if not end else range(15,-1,-1)],tint(c,.87),m,[(p.y*uvscale,p.z*uvscale) for p in pts])

def disc(a,x,y,z,r,c,m=BRASS,n=16,thick=.022):
    with a.at((x,y,z),roll(pi/2)):
        a.lathe([(-.008,r*.87),(-.001,r),(.01,r),(thick,r*.83),(thick,.001)],c,m,n)
def crest(a,scale=1,detail=True):
    # A moon and six petals over the doorway, repeated at the apexes of the lanterns.
    with a.at(scale=scale):
        disc(a,0,0,0,.408,bronze,BRASS,36,.042)
        disc(a,0,0,.038,.376,teal,LACQUER,34,.064)
        path=[V(.327*cos(tau*i/48),.327*sin(tau*i/48),.112) for i in range(49)]
        a.tube(path,.011,brass,BRASS,6,closed=True)
        disc(a,0,0,.106,.083,hiGold,BRASS,24,.043)
        for n in range(6):
            with a.at((0,0,.115),roll(z=n*tau/6)):
                a.grid(lambda u,v:V(.07*(u*2-1)*(.024+sin(v*pi)**.77),.074+.219*v,.03*sin(pi*u)*sin(pi*v)),
                    4,6,brass,BRASS,shade=lambda u,v:.53+.45*sin(pi*v)+.13*cos(7*u))
                if detail:a.orb((.138,.251,-.003),(.021,.021,.023),gilt,BRASS,8,5)
def pagoda(a,quality):
    """Kasuga stone lantern with a concealed firebox and fluted six-cornered kasa."""
    a.lathe([(-.173,.565),(.052,.565),(.11,.496),(.15,.483),(.162,.418),(.18,.41),
              (.19,.382),(.254,.348),(.267,.328),(.272,.197),(.327,.186),(.381,.16),(.72,.133),
              (.873,.174),(.902,.207),(.935,.203),(.946,.233),(.99,.244),(1.034,.279),
              (1.056,.341),(1.1,.381),(1.139,.383),(1.155,.358),(1.177,.383),(1.218,.37),(1.246,.325)],
            stone,STONE,18 if quality else 12,
            shade=lambda u,v:.67+.23*sin(v*2.14)+.094*cos(v*19.26),
            uv=lambda u,v:(u*1.4+.3,v*1.54))
    for n in range(6):
        with a.at(rot=roll(y=(n+.5)*tau/6)):
            # Six open granite columns. Bronze lattice is inset from the front face.
            a.lathe([(1.204,.066,.051,.268),(1.241,.058,.044,.268),(1.6,.049,.043,.268),
                (1.669,.062,.056,.266),(1.70,.071,.062,.263)],cloud,STONE,6,uv=lambda u,v:(u*.51,v*.63))
            if quality:
                with a.at(rot=roll(y=-pi/6)):
                    for y in [1.317,1.568]:
                        a.tube([(-.134,y,.24),(.134,y,.24)],.009,bronze,BRASS,5)
                    for x in [-.063,.063]:
                        a.tube([(x,1.23,.238),(x,1.65,.238)],.007,patina,BRASS,4)
                    a.tube([V(.091*cos(k*pi/2),1.444+.115*sin(k*pi/2),.256) for k in range(5)],.011,bronze,BRASS,4,closed=True)
                    disc(a,0,1.444,.253,.025,gilt,BRASS,8)
                    a.orb((0,1.052,.309),(.132,.071,.044),lichen,STONE,8,5,roll(.59))
                    a.orb((0,.203,.359),(.125,.083,.066),lichen,STONE,8,5,roll(-.32))
    a.lathe([(1.203,.089),(1.244,.218),(1.554,.204),(1.679,.106)],lambda u,v:fade(lamp,paper,sin(v*pi)*.9),LIGHT,12)
    a.lathe([(1.64,.283),(1.663,.341),(1.705,.33),(1.729,.377)],cloud,STONE,12)
    # Slightly moss-stained eaves, upward-curling corners and a separate ornamental ridge.
    def roof(u,v):
        q=u*6;j=int(q);f=q-j
        p=ring((j+.5)*pi/3,0,1).lerp(ring((j+1.5)*pi/3,0,1),f)
        shape=[(.24,1.676),(.474,1.738),(.526,1.747),(.521,1.795),(.48,1.813),
               (.361,1.833),(.253,1.887),(.175,1.981),(.157,2.019),(.107,2.028)]
        r,h=shape[round(9*v)]
        return p*r+V(0,h+.103*(1-sin(pi*f)**.77)*(r/.526)**2,0)
    a.grid(roof,36 if quality else 18,9,lichen,STONE,uv=lambda u,v:(u*1.81,v*.6),
        shade=lambda u,v:.55+.49*smooth(v*2)+.09*sin(37*u))
    if quality:
        for n in range(6):
            a.tube([roof(n/6,k/9) for k in range(3,10)],lambda t:.022-t*.012,stone,STONE,6)
    a.lathe([(1.983,.079),(2.037,.124),(2.06,.115),(2.078,.088),(2.117,.112),
            (2.169,.092),(2.215,.049),(2.261,.028),(2.296,.004)],lichen,STONE,12)
    a.hoop(2.056,.12,.12,.008,bronze,BRASS,13,segments=4)

def chochin(a,detail):
    a.lathe([(-.382,.118),(-.335,.217),(-.252,.278),(-.121,.303),(0,.311),(.122,.305),(.24,.273),(.312,.222),(.367,.112)],
            lambda u,v:fade(0xfa3712,0xff9837,.73*sin(v*pi)),LIGHT,24)
    for s in (-1,1):
        a.lathe([(s*.328,.196),(s*.361,.16),(s*.39,.167),(s*.404,.154),(s*.404,.014)],charcoal,LACQUER,18)
        a.hoop(s*.361,.169,.169,.009,brass,BRASS,16)
    for i in range(-6,7,1 if detail else 2):
        y=i*.049
        r=.312*sqrt(1-(y/.447)**2)
        a.hoop(y,r,r,.0068 if i%4 else .01,0x5b2415,WOOD,20 if detail else 12,segments=4)
    if detail:
        for i in range(3):
            with a.at(rot=roll(y=i*tau/3)):
                with a.at((0,0,.302)):
                    crest(a,.355,False)
    a.tube([(0,.398,0),(0,.878,0)],.018,bronze,BRASS,8)
    a.tube([(0,-.376,0),(0,-.49,0),(-.037,-.654,.031)],[.035,.026,.068],russet,SATIN,9)
    a.orb((0,-.474,.016),(.051,.055,.051),brass,BRASS,9,5)

def place_lights(a,spots):
    for side in (-1,1):
        for j,(x,z,scale) in enumerate([(4.44,-8.54,1.22),(7.86,-6.07,.98),(9.43,-2.34,1.08),
                    (9.57,2.53,.98),(7.71,6.06,1.1),(4.587,8.47,.95),(5.04,-14.3,.86)]):
            y=1.62 if z<-12 else -.036
            a.select('Ishidoro '+str(side)+' · '+str(j))
            with a.at((x*side,y,z),roll(y=.35*side+j*.21),scale):
                pagoda(a,j<4)
                spots.append((*a.point((0,1.426,0)),scale))
    for x,z in [(-2,10.1),(2,10.1)]:
        a.select('Ishidoro · Back approach')
        with a.at((x,0,z),scale=.97):
            pagoda(a,False)
            spots.append((*a.point((0,1.426,0)),.97))
def steps(a):
    a.select('Sando · split granite terraces')
    for i in range(16):
        y=.156*i-.024
        z=-9.12-i*.433
        spans=4+(i%2)
        for j in range(spans):
            w=8.54/spans
            with a.at(((j-spans*.5+.5)*w,y+rnd(-.005,.005),z+rnd(-.01,.01)),roll(z=rnd(-.003,.003))):
                beam(a,(0,-.038,0),(w-.016,.217,.546),tint(stone,rnd(.87,1.17)),edge=.019)
                beam(a,(0,.009,.275),(w-.025,.015,.008),charcoal,STONE,.003)
    for side in sides:
        with a.at((4.314*side,1.15,-12.32),roll(y=pi/2)@roll(z=.346)):
            beam(a,(0,0,0),(7.63,.48,.5),cloud,edge=.026)
    beam(a,(0,2.18,-19.42),(9.3,.45,8.1),charcoal)
    # Cracked walkway border, fading to grass under the fence.
    for j in range(4):
        with a.at(rot=roll(y=pi*j/2)):
            for i in range(-10,10):
                if not j and -5<=i<5:continue
                beam(a,(i+.5,-.087,-10.137),(.98,.265,1.184),tint(cloud,rnd(.87,1.25)),edge=.026)

