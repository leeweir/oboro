from costume import *

def palms(a,s,demon):
    # Anchor each glove to the local grip axis so the fingers stay on the weapon.
    a.select('Yugake · stitched leather gauntlet',22 if s<0 else 11)
    base=0x321e24 if demon else 0x2d2530
    a.orb((0,.012,-.026),(.066,.056,.039),base,LEATHER,21,10)
    a.orb((0,.012,-.053),(.053,.041,.018),iron,LACQUER,17,10)
    for k in [-1,1]:
        a.orb((k*.031,.009,-.067),(.006,.006,.005),brass,BRASS,8,5)
    for i in range(4):
        x=s*(.04-.026*i)
        h=.005 if i in (1,2) else 0
        pts=[(x,-.004,-.049),(x+.004*s,-.033,-.031),(x,-.042-h,.002),
             (x-.004*s,-.027-h,.031),(x-.005*s,.003,.033),(x-.008*s,.019,.019)]
        a.silk(pts,lambda v:.0168-.004*v,base,LEATHER,14,9)
        a.orb(pts[1],(.015,.018,.015),iron,LACQUER,9,6)
        a.tube([pts[2],pts[3]],[.015,.014],iron,LACQUER,9)
        a.orb((x-.004*s,-.026-h,.043),(.008,.009,.004),bronze if i==0 else iron,METAL,8,4)
        a.tube([(x,-.042-h,.005),(x,-.04-h,.009)],.0157,bronze,BRASS,8)
    a.silk([(.041*s,.018,-.029),(.052*s,.044,-.006),(.041*s,.047,.025),(.017*s,.034,.039),(-.009*s,.021,.038)],lambda u:.023-.007*u,base,LEATHER,16,10)
    a.orb((.034*s,.047,.036),(.019,.015,.012),iron,LACQUER,9,5)
    for i in range(3):
        a.silk([(-.045,.025+.007*i,-.05),(0,.046+.007*i,-.035),(.045,.029+.007*i,-.043)],.0023,brass if i==1 else bronze,BRASS,10,4)

def kote(a,s,demon):
    a.select('Kote · layered sleeve',7 if s<0 else 9)
    def sleeve(u,v):
        x=tau*u
        dist=.095+.026*sin(pi*v)+.013*(1-v)
        fold=sin(x*6+v*3)*.009+sin(x*12+v*4)*.004+.011*sin(5*cos(x)+v*22+.65*cos(11*v))
        r=dist+fold
        r-=.046*(1-smooth(v/.28))
        return ring(x,-.339+.403*v+.009*sin(x+v*4),r,r+.011)
    a.grid(sleeve,40,20,0x5f1e26 if demon else 0x2b4770,SILK,
           shade=lambda u,v:.78+.12*cos(13*pi*u+3*v)+.18*sin(5*cos(tau*u)+v*22))
    a.orb((0,-.015,0),(.105,.112,.116),ink,SATIN)
    a.orb((0,-.321,0),(.095,.07,.097),0x2c2431,LEATHER,19,12)
    a.lathe([(-.368,.071,.071),(-.356,.101,.105),(-.344,.124,.126),(-.311,.125,.123),(-.299,.105,.112)],ink,LEATHER,26)
    a.hoop(-.32,.129,.132,.013,ink,LEATHER)
    a.hoop(-.323,.136,.138,.003,bronze,BRASS)
    # Sode. Each plate curls into the next with a scalloped lower lip.
    a.select('Sode · shoulder plates',7 if s<0 else 9)
    count=6 if demon else (5 if s>0 else 4)
    for i in range(count):
        y=.075-i*.053
        extension=.032 if demon else 0
        radius=.125+.012*i+extension
        offset=.017*s
        def plate(u,v):
            k=(.093+.806*u)*pi*s
            w=radius-.021*v+.011*sin(v*pi)
            q=ring(k,y-.075+v*.078+.033*(u*2-1)**2,w,w+.037)
            return q+V(offset,0,.013)
        a.grid(plate,19,5,0x70191b if demon else (0x263547 if i%2 else 0x273147),LACQUER,
               flip=s<0,shade=lambda u,v:.54+.34*sin(pi*v)+.12*sin(tau*u*9))
        def outer(u,v,off):
            return plate(u,v)+ring((.093+.806*u)*pi*s,0,off)
        for v in (.0,.12) if i==count-1 else (.038,):
            a.tube([outer(j/19,v,.002) for j in range(20)],.0048 if i==count-1 else .0037,brass if i in (0,count-1) else bronze,BRASS)
        for u in [.035,.136,.20,.445,.555,.8,.864,.965]:
            x=outer(u,.21,.004)
            a.tube([x,outer(u,.54,.007),outer(u,.91,.005)],.006,rope if u<.3 or u>.7 else scarlet,SATIN,5)
            a.orb(x,(.0068,.0068,.0068),brass,BRASS,7,3)
        for u in [.31,.69]:
            a.orb(outer(u,.37,.003),(.011,.013,.012),bronze,BRASS,8,5)
        # Raised double chevron odoshi braids. The knots cast shadows across
        # the lamellae and leave a dark gap down the centre of each diamond.
        for u in (.225,.377,.623,.775):
            for slope in (-1,1):
                a.silk([outer(u-.043*slope,.15,.006),outer(u,.467,.008+.002*slope),
                        outer(u+.043*slope,.917,.009)],.0044,scarlet if demon else rope,SATIN,6,5)
        if i==0:
            for k in range(12):
                u=.09+k*.074
                a.orb(outer(u,.747,.007),(.004,.004,.004),hiGold,BRASS,5,3)
        # A blackened backing and rolled edges give the lamella a visible wall thickness.
        a.grid(lambda u,v:outer(u,v,-.009),19,3,ink,LEATHER,flip=s>0)
        for edge in (0,1):
            a.grid(lambda u,v:outer(u,edge,-.009*v),19,1,bronze if i==0 else iron,METAL)
        # Side caps keep the sode closed in the draw pose.
        for side in (.0,.999):
            a.tube([outer(side,j/5,.002) for j in range(6)],.0065,brass if i==0 else bronze,BRASS,6)
    # Curled top ridge and a small gilt crest.
    for n in range(2):
        a.silk([(.034*s,-.012,-.124),(.13*s,.074,-.123),(.122*s,.054,0),(.113*s,.051,.142),(.043*s,-.006,.133)],.008+n*.002,brass if not n else bronze,BRASS,12,6)
    if demon:
        for n in [-1,0,1]:
            at=V(.16*s,.052,.106*n)
            a.silk([at,at+V(.09*s,.01,.036),at+V(.16*s,.075+.029*(1-abs(n)),.081)],lambda u:.052*(1-u)**.77+.001,brass,BRASS,9,8)
    a.select('Tekko · vambraces',8 if s<0 else 10)
    a.lathe([(-.289,.05,.049),(-.228,.062,.064),(-.151,.071,.078),(-.08,.084,.092),(.031,.077,.075)],ink,LEATHER,24)
    for i in range(6):
        w=.087-i*.006;y=-.013-.043*i
        a.lathe([(y-.04,w+.005,w+.006),(y-.025,w+.009,w+.013),(y+.017,w,w+.006)],0x791d27 if demon else 0x313446,LACQUER,19)
        a.hoop(y-.038,w+.008,w+.01,.004,bronze if i%2 else gold_for(demon),BRASS,21)
    for i in [-1,1]:
        edge=[(.064*s,-.262,.027*i),(.091*s,-.104,.039*i),(.099*s,-.046,.04*i)]
        a.silk(edge,.005,brass,BRASS,7,5)
    a.silk([(.073*s,-.258,0),(.096*s,-.137,0),(.103*s,-.023,0)],lambda t:.013+.02*t,iron,METAL,9,8,.43,guide=V(0,0,1))
    for i in range(3):
        a.orb(((.083+.012*i)*s,-.2+.069*i,0),(.005,.01,.01),brass,BRASS,8,4)
    twist_rope(a,[(.058*s,-.067,-.069),(.082*s,-.104,-.043),(.081*s,-.201,-.032),
                  (.049*s,-.258,-.025)],.0057,gold_for(demon),BRASS,spirals=7)
    angle=-.054*s
    with a.at((0,0,0),roll(angle)):
        a.hoop(-.268,.065,.065,.009,scarlet,SATIN)
        a.hoop(-.278,.065,.066,.007,brass,BRASS)
    a.lathe([(-.345,.036,.034),(-.32,.051,.04),(-.263,.064,.059)],ink,LEATHER,22)
    a.hoop(-.295,.058,.051,.005,bronze,BRASS,21)
    palms(a,s,demon)

def gold_for(demon):return 0xce7231 if demon else brass

def katana(a,demon,data):
    a.select('Odachi' if demon else 'Aogane',11)
    vs,uvs,faces=data
    # The guard sits 14 cm beyond the fist. The enemy has an extended odachi.
    extent=1.91 if demon else 1.72
    def pos(v):
        return V(v.y*(extent if v.y>0 else 1.15)+.133,v.x*1.26,v.z*1.16)
    a.mesh([pos(v) for v in vs],faces,0xffffff,BLADE,uvs)
    # Edge channel follows the actual polished metal rather than a cylinder.
    # Sample the edge by arclength. At the rounded kissaki only a single vertex
    # remains in each cross section, so a minimum width test would lose the tip.
    def edge(u):
        profile=[(0.,-.0192),(.174,-.0208),(.349,-.020),(.521,-.0151),(.67,-.0078),
                 (.797,.0033),(.928,.0164),(.964,.0223),(.981,.0276),(.994,.0321),(1.,.041)]
        i=next(k for k in range(1,len(profile)) if u<=profile[k][0])
        a0,y0=profile[i-1];a1,y1=profile[i]
        y=lerp(y0,y1,(u-a0)/(a1-a0))
        return V(.133+(.0277+u*.6686)*extent,y,0)
    profile=[edge(j/100) for j in range(101)]
    color=0xff3419 if demon else 0x8deaff
    a.tube(profile,lambda u:.0039*(1-u**14)+.0003,color,LIGHT,6)
    for z in (-1,1):
        strip=[p+V(0,(.0053+sin(i*.93)*.00084)*(1-(i/100)**11),z*.0032) for i,p in enumerate(profile)]
        a.tube(strip,lambda u:.00123*(1-u**10)+.00018,0xff9a40 if demon else 0xefffff,LIGHT,4)
    # Raised openwork petals of the tsuba.
    for n in range(6):
        theta=tau*n/6
        q=[V(.14,sin(theta+t*.334)*(.055+.015*cos(t*pi)),cos(theta+t*.334)*(.055+.015*cos(t*pi))) for t in (i/5-1 for i in range(11))]
        a.tube(q,.0037,brass,BRASS,5)
    for n in range(8):
        x=-.203+.04*n
        path=[V(x+.011*sin(tau*u/12),.323*(.108-x)**2+.015*sin(tau*u/12),.011*cos(tau*u/12)) for u in range(13)]
        if n in (0,6):a.tube(path,.002,brass if n==0 else garnet,SATIN,5)

