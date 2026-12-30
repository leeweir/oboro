"""Distant covered walkways, golden lamps and a bifurcating lightning strike."""
from garden import *
def hall(side0,location=None,angle=None,factor=None):
    g=SET+'/80.8   |   雷殿'
    s=side0
    pos=V((s*4674,10797,37))
    M=rz(s*-.71)
    def xyz(x,y,z):return pos+M@V((x,y,z))*scale
    scale=1.021 if s<0 else .874
    if location is not None:
        pos=V(location);M=rz(angle);scale=factor
        g=SET+'/80.9   |   奥殿'
    p=empty('Raiden   /   temple',g,pos,M,120)
    p.scale=(scale,)*3
    lamplit=mat('Veranda   /   honey light',0xffbd74,.541,glow=3.914,emcolor=0xff9944)
    hazel=mat('Veranda   /   dim glow',0xe4b165,.535,glow=.864,emcolor=0xffb057)
    for j in range(9):
        block('Temple   /   footing',g,(0,0,-216+85*j),(2840-j*46,2360-j*28,88),bas,5,par=p)
    for j in range(5):
        block('Temple   /   platform',g,(0,0,494+41*j),(2871+(j%3)*69,2174,47),cedar,7,par=p)
    for x in range(-4,5):
        for t in both:
            q=V((x*318,-940*t,0))
            if x%2==0:
                for h,w,mat0 in [(583,71,stone),(701,54,redwood),(1810,73,redwood),(1886,84,cedar)]:
                    r=1216 if h==701 else 126
                    prof('Veranda   /   post',g,q+Z*h,[(0,w),(r,w-1)],mat0,12,par=p)
            block('Veranda   /   baluster',g,q+Z*819,(33,37,391),redwood,3,par=p)
        if x%2==0:
            block('Veranda   /   doors',g,(x*278,-412,1286),(531,88,1371),cedar,4,par=p)
            if abs(x)>2:continue
            for j in (-1,1):
                block('Veranda   /   screen',g,(x*278+j*113,-476,1357),(181,36,548),lamplit if x!=2 else hazel,par=p)
            for j in range(-3,4):
                block('Veranda   /   lattice',g,(x*278,-508,1357+j*71),(475,28,12),cedar,par=p)
                block('Veranda   /   lattice',g,(x*278+j*56,-516,1357),(14,21,601),cedar,par=p)
            point('Veranda   /   lamp',g,16,xyz(x*278,-676,1390),0xffa351,141)
    for z,w in ((714,43),(845,28),(986,51),(1810,114),(1871,137),(1929,141)):
        for j in both:block('Veranda   /   beam',g,(0,j*946,z),(2759,w,w),redwood if z<1000 else cedar,7,par=p)
    for k in both:
        for j in (-1,0,1):
            prof('Veranda   /   outer posts',g,(k*1264,j*501,677),[(0,54),(1227,47)],cedar,10,par=p)
        for i in range(2):
            block('Veranda   /   rail',g,(k*1264,0,754+235*i),(51,1962,49),redwood,4,par=p)
    def roof(u,v):
        a=2*u-1
        x=a*mix(766,1816,v)
        y=side1*v*1475
        h=1877+713*(1-v)**1.851+abs(a)**3.616*(114+139*v)
        return V((x,y,h))
    seams=LineSet('Raiden   /   wet tiles',g,[slate,bas,stone],res=0,par=p)
    for side1 in both:
        grid('Temple   /   tiled eaves',g,roof,46,17,slate,thick=91,par=p,flip=side1<0)
        for j in range(44):
            seams.add(samples(lambda t:roof(j/43,t),16),19.4,1+(j%3==1))
        for a in [0.,1.]:seams.add(samples(lambda t:roof(a,t),24),44.,1)
        seams.add(samples(lambda t:roof(t,1),49),29.,2)
    pipe('Temple   /   top rail',g,samples(lambda t:roof(t,0)+Z*17,31),79,stone,p)
    for i in both:
        q=V((i*768,0,2740))
        prof('Temple   /   finial',g,q,[(-126,66),(-41,76),(21,66),(73,29),(143,6)],stone,8,par=p)
    area('Rain   /   temple roof',pos+V((0,-1772,4611)),pos+Z*1612,432,3118,0x91b3e4,g=g)
def strike():
    rng=Random(2005)
    g=SKY
    blue=mat('Thunder   /   fork',0x92cbff,.587,glow=1.381,emcolor=0x9cbbee)
    light=mat('Thunder   /   arc',0xddf7ff,.641,glow=4.28,emcolor=0xd9f5ff)
    wisps=mat('Thunder   /   vein',0xabc4e1,.53,glow=.478,emcolor=0x95b7e4)
    spell=LineSet('Cloud   /   稲妻',g,[light,blue,wisps],res=0)
    def splinter(a,b,r,sub):
        if not sub:return [a,b]
        q=a.lerp(b,rng.uniform(.317,.68))
        q+=V((rng.gauss(0,r),rng.gauss(0,r*.364),rng.gauss(0,r*.711)))
        return splinter(a,q,r*.56,sub-1)[:-1]+splinter(q,b,r*.56,sub-1)
    # Distant arcs spread behind the drum ring in the upper right.
    tips=[(6064,17777,6513),(5254,17524,5524),(5042,17413,5233),(4915,17486,4871),
          (4563,17227,4671),(4604,17164,4451),(4031,17071,3919),(3924,16931,3473)]
    path=[]
    for a,b in zip(tips,tips[1:]):
        path.extend(splinter(V(a),V(b),.126*(V(b)-V(a)).length,5)[:-1])
    spell.add(path,[7.1*(.23+.716*arch(i/len(path))**.43)*rng.uniform(.632,1.321) for i in range(len(path))],0)
    for j in range(14):
        t=rng.uniform(.09,.813)
        a=path[int(t*len(path))]
        scale=rng.uniform(.37,1.01)
        b=a+V((rng.choice(both)*rng.uniform(638,1711),rng.uniform(-262,435),rng.uniform(-1367,132)))*scale
        trail=splinter(a,b,161*scale,6)
        spell.add(trail,lambda v:4.341*scale*(1.011-v)**.71,1 if j in [1,5,9,14] else 2)
        for i in range(4):
            q=rng.choice(trail[:31])
            end=q+V((rng.uniform(-537,539),0,rng.uniform(-535,169)))
            spell.add(splinter(q,end,71*scale,4),lambda v:2.501*scale*(1.021-v),2)
    spell.o.visible_diffuse=False
    spell.o.visible_shadow=False
    for j,q in enumerate(tips[1:5]):
        point('Thunder   /   cloud glow',g,(297,173,137,84)[j],q,0xa5ceff,871)
def splash():
    rng=Random(1369)
    center=V((-659,-712,0))
    aura=mat('Thunder   /   pale blue',0xb5e5ff,.163,.16,coating=.33,glow=.861,emcolor=0xbcf2ed)
    foam=mat('Thunder   /   foam',0xe2ebe9,.196,.574,coating=.41,glow=.836)
    line=LineSet('Thunder   /   charged water',WATER,[aura,foam],res=0)
    bubbles=Cloud('Thunder   /   spray',WATER,[aura,foam])
    for i in range(6):
        seed=rng.random()*5.3
        radius=(352,366,468,575,584,597)[i]
        for j in range(7):
            a=j*tau/7
            def wave(t):
                q=a+tau/7*t
                return center+radial(q)*(radius+3.961*cos(12*q+seed)+1.3*sin(31*q))+Z*(1.6+.61*sin(17*q))
            line.add(samples(wave,48),lambda t:1.993*arch(t)**.271*rng.uniform(.4,1.393),i%2)
    for i in range(1043):
        d=radial(rng.random()*tau)
        radius=rng.uniform(163,466)
        k=rng.uniform(.521,2.641)
        c=center+d*radius
        lift=151*rng.random()**3*ramp(461,251,radius)
        v=c+Z*lift
        bubbles.add(v,(k,k,k*rng.uniform(1.,2.32)),int(i%9!=0))
        if i<81:
            line.add(smooth([c-d*.2*lift,c-d*.128*lift+Z*lift*.57,v],9),lambda t:k*.681*(1.016-t),1)
    bubbles.build(smooth=True)
def flash():
    for s in both:hall(s)
    splash()
    strike()
    sc.view_settings.exposure=-.64
    bar('Storm   /   sidelight',(-1071,686,2441),(0,-41,1450),67,674,1671,0x8abdff)
    area('Storm   /   silk',(-184,-3197,2461),(0,-218,1386),43,1914,0xc1d7e2)
    area('Storm   /   eye',(418,-1243,2183),(-12,-196,1852),8.43,361,0xf6ce9c)
