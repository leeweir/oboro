"""Raijin: the seven peals. The great drums are worn at an angle behind the shoulders."""
from finish import *
height=2370 if studio else 2739
ratio=1.3
studioratio=.925
rc=V((61,688,1422))
hc=V((0,-114,1966)) if studio else V((41,-263,1919))
hm=I if studio else rz(-.101)@rx(.02)@ry(.087)
wc=V((0,0,1053)) if studio else V((-11,-73,1016))
wm=I if studio else rz(.182)@ry(.061)@rx(.145)
GR={-1:V((-1082,-596,1626)),1:V((931,-519,789))}
AX={-1:unit(V((-.361,.293,.884))),1:unit(V((.664,.352,-.755)))}
def lenses(lens):
    t=hc+hm@V((0,-57,-14))
    for key,theta in [('eyes',0),('three',.82),('side',pi/2),('reverse',pi),('left',-.833)]:
        lens(key,t+hm@rz(theta)@(-Y*1305),t,509,1.174)
    lens('mask',hc+hm@V((331,-1177,-34)),hc+hm@V((0,-123,-32)),533,1.2,dof=-29,f=12.71)
    lens('crown',hc+V((-147,-2097,149)),hc+Z*26,863,1.231,dof=-111,f=9.741)
    lens('bust',(-182,-3419,1783),(0,-101,1713),1751,1.224,dof=-141,f=6.713)
    lens('hero',(0,-6691,672),(0,-36,1142),3761,1.25,dof=-172,f=4.091)
    lens('files',(0,-6956,1284),(0,-73,1305),4027,1.5)
    lens('thunder',(1949,-1414,2527),V((819,623,1992)),1390,1.246,dof=-119,f=10.23)
    lens('crest',(183,-1717,2701),V((0,659,2431)),679,1.14,dof=-102,f=11.2)
    lens('gem',(-1878,-1621,2134),(-1619,0,1894),1232,.919,dof=-123,f=6.218)
    lens('feet',(-637,-2160,312),(-658,-650,221),712,1.24)
    lens('legs',(0,-3746,636),(0,-98,551),2133,1.694)
    lens('chest',(0,-2721,1556),wc+V((0,-9,514)),1553,1.324)
    lens('back',(0,2721,1524),wc+V((0,0,482)),1561,1.267)
    lens('grip',(-1488,-2092,1566),GR[-1]+Z*27,1013,1.11,dof=-106,f=7.31)
    lens('knot',(361,-2114,1037),wc+V((36,-321,-199)),1324,1.321,dof=-97,f=6.51)
    lens('duel',(-937,-3724,1766),(-81,-139,1661),3041,1.7778,dof=-128,f=6.21)
    lens('display',(0,-9000,1310),(0,0,1310),3977,1.527,True)
def create():
    if relics:
        import taiko
        taiko.make(V((0,0,1296)))
        import vajra
        for s in both:
            p=vajra.mace(s,V((s*1589,0,1132)),I)
            p.scale=(1.717,)*3
        return
    if feature('drums') and hero:
        import taiko
        taiko.make(rc,rx(.114)@ry(.036))
    if feature('head'):
        import deva
        p=joint('H01   |   Raijin',C0,hc,hm)
        p.scale=(1.054,1.057,1.044)
        deva.face(p)
        import raihair
        for s in both:raihair.curl(p,s)
        raihair.band(p)
        if feature('hair'):raihair.flames(p)
    p=joint('T01   |   Titan',C0,wc,wm)
    if feature('arms') or feature('body'):build(p)
    if feature('belt'):
        import shimenawa
        shimenawa.shimenawa(p)
        shimenawa.tails(p)
    if feature('apron'):
        import shimenawa
        shimenawa.apron(p)
    if feature('legs') or feature('feet'):
        import waraji
        waraji.lower(wc,wm)
def build(p):
    import sumo
    from glove import Palm
    limbs={}
    for s in both:
        g=C5+'/5.1   |   神腕'+side(s)
        shoulder=wc+wm@V((s*381,3,553))
        if studio:
            elbow=V((s*597,-13,1321))
            hand=Palm(s,elbow,g,V((s*806,-75,1029)),size=1.89,twist=-.561*s)
        else:
            elbow=V((-718,-161,1531) if s==-1 else (671,-151,1187))
            hand=Palm(s,elbow,g,GR[s],AX[s],size=1.944,twist=.129 if s<0 else -.091)
        wrist=hand.origin
        limbs[s]=[wm.transposed()@(q-wc) for q in (shoulder,elbow,wrist)]
        phase('Arm',s,*(round((a-b).length,1) for a,b in ((shoulder,elbow),(elbow,wrist))),wrist)
        if feature('arms'):
            hand.build(variant='skin',skin=sumo.moss,paint=lambda v,h:(.926-.118*h,1-.317*h,.961-.282*h))
            if hero:
                import vajra
                vajra.mace(s,GR[s],align(AX[s]))
        if feature('cuffs'):
            import thunderwear
            thunderwear.cuff(g,s,wrist,elbow)
    if feature('body'):sumo.sculpt(p,limbs)
    if feature('beads'):
        import thunderwear
        thunderwear.prayer(p)
def shrine():
    import storm
    storm.flash()
