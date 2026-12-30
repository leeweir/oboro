"""The steps and approach at the opposite side of Sakuya's flooded court."""
from garden import *
def court():
    import storm
    g=SET+'/80.9   |   奥殿'
    rng=Random(129)
    storm.hall(1,(-4163,-9693,97),pi-.241,1.195)
    M=rz(pi-.269)
    base=V((-3201,-6111,75))
    torii(base,M,.821)
    for j in range(14):
        block('Okumiya   /   path',g,base+M@V((0,-482+j*283,-154+j*10)),(2426,302,326),bas,14,M)
        if j%5==0:
            for s in both:
                q=base+M@V((s*1240,-482+j*283,j*10))
                block('Okumiya   /   plinth',g,q-Z*112,(421,483,317),slate,21,M)
                lantern(201+j+s,q+Z*38,.824,rng.uniform(-.23,.08)+pi)
    for i in range(3):
        for s in both:
            q=V((-1131-374*i+s*(2073+341*i),-2582-1412*i,37))
            granite(g,q-Z*262,(592,743,297),mos,rng)
            block('Okumiya   /   stone',g,q-Z*109,(463,461,318),bas,18,rz(.29))
            lantern(300+i+s,q+Z*16,1.12-.117*i,pi-.27)
    for i in range(104):
        x=rng.uniform(-14012,16217)
        y=rng.uniform(-15856,-11465)
        granite(g,(x,y,-132),(rng.uniform(628,1546),1398,rng.uniform(537,1492)),bas,rng)
    # Cedars on the far bank enclose the horizon also in the oblique lenses.
    sticks=LineSet('Forest   /   upper pond',WOOD,[trunk,cedar])
    crowns=Cloud('Forest   /   canopy',WOOD,[shrub,trunk,bas])
    for j in range(237):
        if j<118:
            x=rng.uniform(-12162,13779)
            y=rng.uniform(-20134,-9138)
        else:
            x=rng.uniform(7519,14812)*rng.choice(both)
            y=rng.uniform(-8436,20267)
        z=rng.uniform(3691,10436)
        p=V((x,y,-281))
        if j>=118:
            granite(g,p,(rng.uniform(628,1694),1562,rng.uniform(609,2012)),rng.choice([shrub,trunk,bas]),rng)
        lean=V((rng.uniform(-356,242),rng.uniform(-192,368),z))
        sticks.add([p,p+lean*.65,p+lean],[z*.032,z*.016,12.61],j%2)
        for i in range(17):
            t=.236+.0431*i
            m=rz(i*2.497+j)@ry(.263)
            r=(1-t)**.611*z*rng.uniform(.117,.261)
            start=p+lean*t
            b=m@X*r
            sticks.add([start,start+b],[r*.048,5.743],j%2)
            for q in [.359,.744,.953]:
                crowns.add(start+b*q,(r*.416,r*.287,r*.164),rng.randrange(3),m)
    crowns.build(smooth=True)
    if 'clear' not in args:
        mist=bpy.data.materials.get('Petals of mist')
        air=box('Air   /   reverse mist',ATM,(0,-15228,5473),(16000,10220,5843),mist)
        air.display_type='WIRE';air.visible_shadow=False
        for s in both:
            air=box('Air   /   lateral mist',ATM,(11233*s,-1276,5473),(5198,3628,5843),mist)
            air.display_type='WIRE';air.visible_shadow=False
    area('Through the gate',(-4962,-4567,3783),base+Z*1055,310,4092,0x8bbaff,g=g)
    area('Back light',(-1330,-6398,6391),(0,-9786,3304),921,11661,0xbbdaff,g=g)
    # Turn down broad softbox reflections in the pond, keep the lanterns.
    for o in sc.objects:
        if o.type=='LIGHT' and o.data.type=='AREA':
            o.data.specular_factor=.814
            if o.name in ('Blue water','Low edge','Maple fire','Face   /   honey','Back light'):
                o.visible_glossy=False
                o.data.specular_factor=0
    # Preserve the warm wick in the air, tame its reflection at grazing angles.
    for name in ['Fire   /   mulberry','Fire   /   wick']:
        m=bpy.data.materials.get(name)
        if not m:continue
        rays=node(m,'ShaderNodeLightPath',-931,778)
        value=bs(m).inputs['Emission Strength'].default_value
        put(m,'Emission Strength',curve(m,rays.outputs['Is Glossy Ray'],[(0,value),(1,.114*value)],-579,748))
    phase('Okumiya')
def nearstones():
    rng=Random(891)
    # Irregular, damp granite rising in front of the two low curbstones.
    rows=[(-2143,3325,59,528,587,623),(-2166,3716,146,716,701,586),(-2517,2781,446,589,839,814),
          (-1991,2563,161,441,601,421),(-2168,2113,211,456,482,539),(-2017,1729,74,509,661,276),
          (-1761,1330,2,463,701,252),(-1766,873,-3,361,551,127),
          (2169,2071,17,538,542,338),(1974,1286,-14,388,465,246),(1847,638,-53,482,346,213)]
    shale=basalt('Okumiya   /   dark schist',0x111825,19,.512,.061,9.34)
    damp=basalt('Okumiya   /   lichen',0x20281a,41,.688,.173,4.34)
    for m in (shale,damp):
        co=texcoord(m,x=-2208,y=172)
        a=noise(m,7.36,5,coord=co,distort=.733,rough=.697,x=-1961,y=511)
        b=noise(m,177,5,coord=co,distort=.31,rough=.787,x=-1641,y=-347)
        t=mixers(m,a,b,.273,-1423,592)
        c=remap(m,t,[(.237,0x040914),(.418,0x101621),(.623,0x222832),(.811,0x3b464a)],-1067,664)
        d=curve(m,b,[(.457,.0),(.696,.141 if m==shale else .781)],-1088,143)
        put(m,'Base Color',mixers(m,c,rgba(0x4a4719),d,-518,519))
        put(m,'Roughness',curve(m,t,[(.27,.241),(.451,.347),(.623,.621),(.873,.489)],-827,272))
        h=relief(m,a,.872,48,-636,-77)
        relief(m,b,.781,5.32,-245,-344,h)
    def rock(c,r,m):
        from mathutils.noise import noise as solid
        v=granite(ROAD,c,r,m,rng)
        for pt in v.data.vertices:
            q=pt.co*1000-V(c)
            s=min(max(r),570)*.057
            a=solid(pt.co*12.6)
            b=abs(solid(pt.co*5.83))
            q+=unit(q)*s*(a+1.87*b-.886)
            q.z+=q.x*.166
            pt.co=(q+V(c))*.001
        v.data.update()
    for x,y,z,a,b,h in rows:
        rock((x,y,z),(a,b,h),shale)
        for j in range(7):
            u=rng.random()*tau
            q=V((x+.686*a*sin(u),y+.796*b*cos(u),z+h*rng.uniform(.039,.526)))
            rock(q,(a*.273,b*.312,h*.291),rng.choice([damp,shale,shale,damp]))
    area('Rain on the stone',(-1415,1581,2239),(-1928,3162,792),13,741,0xa1c6ff,g=ROAD)
    for i in range(26):
        side=rng.choice(both)
        x=rng.uniform(1782,3278)*side;y=rng.uniform(-3377,1692)
        granite(ROAD,(x,y,-139),(rng.uniform(171,491),rng.uniform(312,569),rng.uniform(142,457)),rng.choice([mos,shale,bas]),rng)
def acer():
    g=LEAF;rng=Random(146)
    leaves=[basalt('Acer   /   autumn '+str(i),h,89,.742,.083,.183) for i,h in enumerate([0x620e0e,0x881f0e,0x430818,0x76150c,0x910e1a])]
    m=basalt('Acer   /   rain',0x251a21,65,.749,.071,2.78)
    twig=LineSet('Acer   /   twigs',g,[m,cedar],res=1)
    # The open space above the hat separates its finial from the foliage.
    nodes=[(-2061,69,1543),(-1568,89,1611),(-1267,124,1703),(-1054,147,1824),
           (-919,208,1876),(-709,235,1889),(-511,314,2007),(-364,472,2137)]
    nodes=[V(n)+V((-162,194,149)) for n in nodes]
    path=sbez(nodes)
    twig.add(samples(path,58),lambda t:39.32*(1-t)**1.34+2.09)
    for j in range(27):
        t=rng.uniform(.203,.886);s=(-1)**j
        span=rng.uniform(116,346)
        a=path(t)
        b=a+V((span*.67,rng.uniform(-131,93),s*span*.581))
        d=b+V((span*.323,rng.uniform(-96,135),s*span*.296))
        twig.add(smooth([a,b,d],16),lambda t:6.43*(1-t*.931))
        for i in range(4):
            v=0.41+.186*i
            pt=spline([a,b,d],v)
            turn=ry(rng.uniform(-1.41,.411)+(.86 if s<0 else -.2))@rx(rng.uniform(.54,1.694))
            r=rng.uniform(34,76)
            leaf(g,None,pt+turn@X*(r*.56),r,turn,rng.choice(leaves),rng)
    for leaf_mat in leaves+[m]:
        put(leaf_mat,'Specular IOR Level',.124)
    area('Maple leaves',(-613,-582,2326),(-1218,218,1675),2.8,853,0xdbe2ff,g=g)


def foxlight():
    g=ATM
    rng=Random(92)
    path=sbez([(719,431,19),(706,429,79),(755,458,140),(756,437,212),(823,469,279),
               (852,464,349),(805,514,407),(815,522,462)])
    # Wisps of reflected blue light. Slender surfaces fold through one
    # another and turn translucent at their edges.
    for j in range(3):
        m=mat('狐火   /   blue flame '+str(j),0x517dd8,.668,glow=[1.931,2.083,1.654][j],
              emcolor=[0x6596ff,0x8cc5ff,0x709fff][j])
        uv=texcoord(m,'UV',-1929,1114)
        u,v,z=vec_sep(m,uv,-1721,1161)
        a=curve(m,u,[(0,0),(.04,.11),(.108,.23),(.271,.029),(.488,.107),(.733,.026),(.841,.23),(.889,.191),(.967,.08),(1,0)],-1392,1277)
        b=curve(m,v,[(0,.02),(.216,.684),(.39,.432),(.516,.873),(.893,.271),(1,0)],-1147,946)
        n=noise(m,11,4,coord=uv,x=-1394,y=641,distort=.754)
        v0=curve(m,n,[(.171,0),(.583,.842),(.777,.31)],-1020,417)
        t=mathnode(m,'MULTIPLY',a,b,-721,841)
        put(m,'Alpha',mathnode(m,'MULTIPLY',t,v0,-429,711))
        def wisp(u,v):
            a=1.947*j+15.67*v+sin(9.28*v+1.542*j)
            offset=V((cos(a),sin(a),0))*(13.1+9*arch(v))*arch(v)
            vec=unit(V((cos(a*.71),sin(a*.71),.441*sin(a))))
            w=(11.46+32*arch(v)+6*sin(17.3*v))*ramp(1.0,.824,v)
            return path(v)+offset+vec*(w*(2*u-1))+Z*(4*sin(13*u+9*v))
        f=grid('狐火   /   foxfire',g,wisp,21,118,m,uvf=lambda u,v:(u,v),n=1)
        f.visible_shadow=False;f.visible_diffuse=False
    sl=mat('狐火   /   cyan',0x8ebefd,.668,glow=1.185)
    a=LineSet('狐火   /   sparks',g,[sl])
    for i in range(22):
        t=rng.uniform(.035,.937)
        q=path(t)+V((rng.uniform(-56,62),rng.uniform(-79,86),0))
        a.add([q,q+Z*rng.uniform(1.3,5.64)],[rng.uniform(.542,1.031),.131])
    point('Fox fire',g,1.23,path(.122),0x3984ff,64)
def build():
    nearstones()
    court()
    acer()
    foxlight();moonveil();dew()
    area('Halo   /   drizzle',(-961,2669,2286),(0,-135,1323),151,752,0x91beff,g=SKY)
    area('Halo   /   blade',(-1782,-651,1744),(-839,-589,442),51,661,0xc1cfff,g=SKY)


def moonveil():
    # Curved layer of wind-stretched cloud at the far edge of the cedar grove.
    m=mat('Tsukiyo   /   cloud light',0x162234,.883,glow=.591,spec=.094)
    co=texcoord(m,'Object',-1834,792)
    f=vmath(m,'MULTIPLY',co,(1,.98,1.941),-1591,1164)
    cloud=noise(m,.817,7,coord=f,rough=.642,distort=.851,x=-1272,y=1114)
    wisp=noise(m,2.673,5,coord=f,rough=.596,distort=.461,x=-1272,y=817)
    t=mixers(m,cloud,wisp,.27,-917,981)
    col=remap(m,t,[(.167,0x0b1728),(.366,0x0c1623),(.548,0x21395a),(.632,0x8095b6),(.843,0xe1e9ee)],-531,1152)
    put(m,'Emission Color',col)
    r=vec_sep(m,texcoord(m,'UV',-1733,451),-1514,368)[1]
    glow=curve(m,r,[(0,.327),(.142,.627),(.259,.811),(.573,.211),(.833,.038),(1,0)],-1184,408)
    put(m,'Emission Strength',glow)
    a=curve(m,t,[(.281,.073),(.512,.184),(.629,.93),(.791,.943)],-533,639)
    edge=curve(m,r,[(.0,.531),(.13,.46),(.369,.783),(.721,.441),(.986,.0)],-982,102)
    put(m,'Alpha',mathnode(m,'MULTIPLY',edge,a,-383,281))
    def cap(u,t):
        z=u*tau
        return V((3593+3983*t*cos(z),20637-896*t*t+226*sin(9*t+z)*t,6681+2595*t*sin(z)-617*t*cos(z)))
    sky=grid('Moon   /   fast cirrus',SKY,cap,101,29,m,wrap=True,uvf=lambda u,t:(u,t))
    sky.visible_shadow=False;sky.visible_diffuse=False
    sky.display_type='WIRE'

def dew():
    import sakuya,kasa
    rng=Random(291)
    clear=mat('Tsukiyo   /   eaves',0xa0c5ec,.098,.224,spec=.563,coating=.611,glow=.126)
    put(clear,'Transmission Weight',.456)
    m=Batch('Tsukiyo   /   hanging raindrops',ATM,clear)
    for j in range(162):
        a=j*tau/162+rng.uniform(-.012,.012)
        # The portrait looks slightly across the hat. Keep the long falling
        # drops out of the painted flame's sight line for both face cameras.
        open_face=cos(a)>.612 and -.161<sin(a)<.526
        q=sakuya.hc+sakuya.hm@(V((0,2,0))+ry(-.036)@rx(.033)@sca(1.047,1.047,1.)@kasa.P(a,304.5,-8.157))
        r=rng.uniform(.671,2.124)
        e=rng.random()**3.16
        m.bead(q,(r,r,2.37+r*1.56+e*4.697),k=8,h=6)
        if e>.26:
            drop=rng.uniform(16,53)
            if open_face:continue
            q-=Z*drop
            m.bead(q,(r*.71,r*.71,3.14+e*4.76),k=8,h=6)
            if e>.61:m.bead(q-Z*7.4,r*.572,k=8,h=5)
    m.finish()
