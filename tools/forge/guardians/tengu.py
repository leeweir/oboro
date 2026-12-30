"""Karasu Tengu, the mountain wind. One raised foot on single-tooth geta."""
from finish import *
height=2016 if studio else 2190
ratio=1.676
studioratio=.69
hc=V((0,-44,1716)) if studio else V((29,-118,1704))
hm=I if studio else rz(.402)@rx(.121)@ry(-.074)
wc=V((0,0,1201)) if studio else V((33,-28,1214))
wm=I if studio else rz(.228)@ry(-.044)@rx(.063)
def lenses(lens):
    t=hc+hm@V((0,-60,-17))
    for n,a in [('eyes',0),('bill',.824),('side',1.571),('top',-.357),('back',pi)]:
        lens(n,t+hm@rz(a)@(-Y*1352)+Z*(241 if n=='top' else 36),t,437,1.072)
    lens('mask',hc+hm@V((502,-1187,33)),hc+hm@V((0,-99,-14)),394,1.103,dof=-17,f=15.71)
    lens('crown',hc+V((141,-2474,191)),hc+Z*59,698,1.021,dof=-106,f=10.7)
    lens('bust',(371,-2350,1510),(74,-37,1511),1294,1.099,dof=-164,f=6.83)
    lens('hero',(0,-7317,859),(0,-40,928),3853,1.5,dof=-62,f=3.77)
    lens('display',(0,-7000,1324),(0,0,1324),3970,1.514,True)
    lens('grip',(-325,-1519,613),PG+Z*11,667,1.143,dof=-50,f=9.653)
    lens('fan',(504,-1569,1621),FG+Z*46,748,1.092,dof=-19,f=8.97)
    lens('duel',(-336,-3848,1537),(0,-61,1476),2451,1.7778,dof=-153,f=6.12)
    lens('test',(0,-6161,1125),(0,-40,1009),2343,.784)
    lens('belt',(738,-2174,1324),wc+V((19,-141,16)),891,1.261)
    lens('knee',(-31,-1941,713),(48,-73,823),1334,1.208)
    lens('plume',(-2486,-1739,1996),(-1052,479,1649),1571,1.231,dof=81,f=7.3)
def create():
    if hero and feature('wings'):
        import wings
        wings.build()
    if relics:
        import gale
        gale.cases()
        return
    if feature('head'):
        import karasu
        head=joint('H01   |   Tokin',C0,hc,hm)
        karasu.mask(head)
        karasu.crest(head)
        phase('Mask')
        if feature('hair'):
            import ponytail
            ponytail.raven(head)
    body=joint('T01   |   Shugenja',C0,wc,wm)
    if feature('body'):
        import scale_mail
        scale_mail.dress(body)
    if feature('arms'):arms()
    if feature('legs'):
        import gust
        gust.legs(wc,wm)

PG=V((-470,19,958))
PA=unit(V((-.645,-.342,-.689)))
FG=V((398,-341,1421))
FM=rz(.268)@ry(.251)@rx(-.381)
FA=FM@Z
def arms():
    import kariginu,gale
    from gear import vambrace
    from glove import Palm
    from anatomy import male
    for s in both:
        g=C5+'/5.1   |   腕甲'+side(s)
        a=wc+wm@V((s*192,0,288))
        if studio:
            b=V((s*328,3,1202))
            hand=Palm(s,b,g,V((433*s,-47,942)),size=1.149)
        elif s<0:
            b=V((-357,-62,1236))
            hand=Palm(s,b,g,PG,PA,size=1.164,twist=.084)
        else:
            b=V((338,-70,1247))
            hand=Palm(s,b,g,FG,FA,size=1.169,twist=-.416)
        w=hand.origin
        hand.build(variant='short',skin=male)
        phase('Arm',s,a,b,w,(a-b).length,(b-w).length)
        kariginu.sleeve('Kuro',g,CONTROL,s,a,b,w,size=1.015,skin=male,depth=1.182,lift=(22 if s>0 else 4) if hero else -9)
        d=unit(b-w)
        vambrace('Kote'+side(s),g,CONTROL,w-d*7,b-d*61,39,59,face=-Y,swirl=-s*.201,count=10,main=gun)
        dowel('Lining',g,w-d*17,b-d*58,(39,53),darkleather,CONTROL)
    if hero:
        gale.naginata(PG,PA)
        gale.fan(FG,FM)

def shrine():
    from garden import bas,mos,basalt,granite,ROAD,LEAF,lantern,bar
    from bindings import braid
    import plumage
    rng=Random(833)
    # Tether stones and the handrail down the moonlit path.
    path=[V((2506,471,692)),V((2113,979,631)),V((2018,2213,547)),V((1987,4176,481)),V((1741,5532,374))]
    for i,pt in enumerate(path):
        M=rz(rng.uniform(-.21,.23))@ry(rng.uniform(-.048,.062))
        box('Railing   /   stone',ROAD,pt-Z*(pt.z*.5),(77,75,pt.z*.5+3),bas,M=M,bev=14)
        for j in range(11):
            q=V((rng.uniform(-77,74),rng.uniform(-76,69),rng.uniform(-16,2)))
            orb('Railing   /   moss',ROAD,pt+q,(16,27,12),mos,12,7,par=None)
        for j in range(3):
            hoop('Railing   /   tie',ROAD,pt-Z*(87+j*23),106,14,crepe,nu=22,nv=8)
        if i:
            j=path[i-1]
            braid('Railing   /   guide rope',ROAD,None,lambda t:j.lerp(pt,t)-Z*(107+133*arch(t)),17.4,wax,loop=False,pitch=6.341)
    for s in both:
        for i in range(12):
            q=V((s*rng.uniform(1813,2273),rng.uniform(-377,1464),-146))
            granite(ROAD,q,(rng.uniform(111,264),rng.uniform(223,394),rng.uniform(188,476)),rng.choice([bas,bas,mos]),rng)
    bar('Moon   /   sky fill',(106,-2382,3059),(0,0,1467),92,2926,1097,0xcfdeff)
    area('Moon   /   top sheen',(-433,1234,2917),(0,0,1350),217,844,0xc0d8ff)
    # Wind-caught alula, separated from the actor collection.
    plumage.feather('Loose feather',LEAF,None,[(183,-271,228),(231,-279,288),(263,-271,360)],22.61,twist=.475,style=2,seed=292,arrow=.52)
    plumage.feather('Loose feather',LEAF,None,[(-1293,651,807),(-1334,594,788),(-1363,560,778)],14.7,twist=1.2,style=2,seed=14,arrow=.51)
