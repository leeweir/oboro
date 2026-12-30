"""Surface recipes. All colors entered as sRGB, all scales in cycles/metre."""
from atelier import *

def vmath(m,op,a,b,x=-953,y=0):
    k=node(m,'ShaderNodeVectorMath',x,y);k.operation=op
    wire(m,a,k.inputs[0]);wire(m,b,k.inputs[1])
    return k.outputs[0]
def vec_sep(m,a,x=-1200,y=0):
    k=node(m,'ShaderNodeSeparateXYZ',x,y)
    wire(m,a,k.inputs[0])
    return k.outputs
def maths(m,op,a,x=-450,y=0):
    k=node(m,'ShaderNodeMath',x,y);k.operation=op;wire(m,a,k.inputs[0])
    return k.outputs[0]
def curve(m,a,keys,x,y):return remap(m,a,keys,x,y,False)
def vary(m,fac,dark,light,x=-660,y=540,span=(.23,.76)):
    return remap(m,fac,[(span[0],dark),(span[1],light)],x,y)
def speckle(m,base,rough,w,patina=.1,depth=.12,scale=975,blend=.4,noise_strength=.35):
    micro=noise(m,scale,3,distort=.38,x=-965,y=-380,rough=.6)
    marks=mathnode(m,'ADD',w,mathnode(m,'MULTIPLY',micro,.51,-753,324),-496,380)
    grime=curve(m,marks,[(.36,.2),(.705,.8),(.971,1.22)],-306,622)
    col=mixers(m,base,grime,blend,-28,456,'MULTIPLY')
    put(m,'Roughness',curve(m,marks,[(.41,min(.95,rough+.16)),(1,rough-.116)],-196,90))
    if patina:
        worn=curve(m,micro,[(.197,1),(.254,0)],-560,-550)
        col=mixers(m,col,rgba(0x271914),mathnode(m,'MULTIPLY',worn,patina,-274,-550),-12,744)
    put(m,'Base Color',col)
    relief(m,micro,noise_strength,depth,x=-131,y=-337)
    return m

def forge(name,c,rough=.34,metal=.86,*,wear=0,under=0xc48b4f,coat=.18,scale=72,depth=.111,vert=False,burn=None,flow=(1,1,1)):
    if name in materials:return materials[name]
    m=mat(name,c,rough,metal,coating=coat)
    coord=texcoord(m,x=-1915,y=321)
    coord=vmath(m,'MULTIPLY',coord,flow,-1646,494)
    n=noise(m,scale,4,coord=coord,rough=.62,distort=.26,x=-1400,y=440)
    broad=noise(m,scale*.253,4,coord=coord,rough=.61,x=-1399,y=91)
    s=mixers(m,n,broad,.32,-1150,505)
    base=remap(m,s,[(.22,burn or bright(c,.14)),(.46,bright(c,.74)),(.66,bright(c,1.45)),(.81,bright(c,1.81))],-962,719)
    if vert:base=mixers(m,tintnode(m,x=-871,y=989),base,1,-458,862,'MULTIPLY')
    if wear:
        # On the rolled edge the chips run together. Isolated flakes
        # survive in the lacquer. Small scale scratches break up the edge.
        geom=node(m,'ShaderNodeNewGeometry',-1703,974)
        curv=geom.outputs['Pointiness']
        noise1=noise(m,430,3,coord=coord,x=-1404,y=1169,distort=.33)
        chip=mixers(m,s,noise1,.56,-1213,1164)
        rim=mathnode(m,'SUBTRACT',curv,.5,-1488,1490)
        rim=mathnode(m,'MULTIPLY',rim,1.08,-1234,1490)
        chip=mathnode(m,'ADD',chip,rim,-931,1232)
        mask=curve(m,chip,[(.686-wear*.084,0),(.705-wear*.084,1)],-703,1242)
        base=mixers(m,base,rgba(under),mask,-283,1039)
        put(m,'Metallic',mixers(m,(metal,metal,metal,1),(.91,.91,.91,1),mask,-120,1287))
    speckle(m,base,rough,s,.79,depth,985,.71,.29)
    return m
def weave(m,frequency=10500,uv=False):
    co=texcoord(m,'UV' if uv else 'Object',x=-2050,y=-661)
    a,b,c=vec_sep(m,co,-1802,-667)
    if not uv:
        a=mathnode(m,'ADD',a,mathnode(m,'MULTIPLY',b,.62,-1610,-693),-1400,-605)
        b=mathnode(m,'SUBTRACT',c,mathnode(m,'MULTIPLY',b,.46,-1610,-909),-1400,-826)
    u=maths(m,'SINE',mathnode(m,'MULTIPLY',a,frequency,-1197,-602),-951,-599)
    v=maths(m,'SINE',mathnode(m,'MULTIPLY',b,frequency*1.042,-1197,-807),-951,-797)
    return mathnode(m,'MULTIPLY',u,v,-750,-910)
def textile(name,c,rough=.67,*,sheen=.125,depth=.24,scale=39,vert=False,pattern=0,chafe=0,uv=False):
    if name in materials:return materials[name]
    m=mat(name,c,rough,sheen=sheen,spec=.24)
    co=texcoord(m,x=-2035,y=321)
    cloud=noise(m,scale,5,coord=co,rough=.654,distort=.436,x=-1766,y=520)
    yarn=noise(m,491,3,coord=co,rough=.611,x=-1744,y=161)
    v=mixers(m,cloud,yarn,.29,-1436,441)
    base=remap(m,v,[(.225,bright(c,.128)),(.453,bright(c,.64)),(.604,bright(c,1.37)),(.815,bright(c,2.34))],-1128,645)
    if pattern:
        # Woven shippo / seven treasures. Repeated pairs of intersecting rings.
        u,vv,zz=vec_sep(m,texcoord(m,'UV' if uv else 'Object',x=-2628,y=1500),-2344,1617)
        if not uv:
            u=mathnode(m,'ADD',u,mathnode(m,'MULTIPLY',vv,.633,-2118,1720),-1928,1539)
            vv=zz
        def cosine(a,k,y):
            return maths(m,'COSINE',mathnode(m,'MULTIPLY',a,k,-1652,y),-1437,y)
        value=mathnode(m,'ADD',cosine(u,pattern,1731),cosine(vv,pattern,1446),-1195,1562)
        shade=curve(m,maths(m,'ABSOLUTE',value,-969,1562),[(.1,1.04),(.36,.83),(.5,1.51),(.67,.78),(.83,1.04),(.956,1.52)],-688,1666)
        base=mixers(m,base,shade,.78,-350,1280,'MULTIPLY')
    if chafe:
        dust=curve(m,yarn,[(.651,0),(.826,chafe)],-1121,920)
        base=mixers(m,base,rgba(0xb49672),dust,-619,868)
    if vert:base=mixers(m,base,tintnode(m,x=-604,y=679),1,-190,724,'MULTIPLY')
    put(m,'Base Color',base)
    put(m,'Roughness',curve(m,v,[(.2,rough+.157),(.81,rough-.154)],-839,12))
    h=weave(m,8650 if uv else 9016,uv)
    norm=relief(m,h,.224,.087,-439,-724)
    relief(m,yarn,.45,depth,-102,-327,norm)
    return m
def stone(name,c,r=.26,glow=0,**kw):
    if name in materials:return materials[name]
    m=mat(name,c,r,.12,coating=.41,sss=.08,glow=glow,**kw)
    a=noise(m,103,4,rough=.55,distort=1.6)
    put(m,'Base Color',remap(m,a,[(.19,bright(c,.07)),(.47,bright(c,.44)),(.601,bright(c,1.24)),(.755,tint(c,0xe7f4d2,.28))],-529,390))
    relief(m,noise(m,928,2,x=-740,y=-293),.134,.064)
    return m

# Hardware and cloth are shared to keep the family under one light.
gold=forge('Kogane   /   gilt high edge',0xe1b16a,.282,.901,scale=106,depth=.083)
foil=forge('Kirigane   /   pale inlay',0xffdb95,.279,.943,scale=41,depth=.051,coat=.26)
brass=forge('Tsukigane   /   incense brass',0xb9834a,.371,.89,wear=.62,under=0xeabb7a,burn=0x273739)
bronze=forge('Karamono   /   liver bronze',0x7b502d,.396,.789,wear=.6,under=0xc28b4c,burn=0x203b39)
copper=forge('Suaka   /   copper',0xae6239,.36,.805,wear=.46)
gun=forge('Kurogane   /   slate iron',0x44434b,.347,.793,wear=.355,under=0x92827a)
steel=forge('Migaki   /   burnished edge',0xd6d4d5,.26,.891,depth=.049,flow=(1,3,.35),coat=.19)
pewter=forge('Kasshoku   /   pewter',0x88858a,.357,.848)
iron=forge('Yakiiro   /   quenched',0x2e2b32,.371,.775,wear=.35,under=0x8e7153)
black=forge('Kuro urushi   /   black lacquer',0x17161f,.331,.431,wear=.234,under=0x72442d,coat=.336)
red=forge('Shu urushi   /   vermilion',0x9b2720,.331,.479,wear=.632,under=0xc58851,coat=.318)
darkred=forge('Tame   /   iron red',0x5a1715,.383,.57,wear=.773,under=0xb56a41,coat=.246)
silk=mat('Spun gilt',0xcba065,.468,.44,sheen=.166,bump=.252)
lacegold=mat('Spun gilt • shadow',0x947147,.451,.42,bump=.3)
oiled=forge('Ebony   /   polished hardwood',0x241519,.415,.29,wear=.316,under=0x704021,scale=93,flow=(1,1,.25))
darkleather=textile('Glove   /   smoked doeskin',0x262127,.493,sheen=.026,chafe=.061,depth=.163)
cords=[mat('Kumihimo • akane '+str(i),c,.525,spec=.33,sheen=.14,bump=.305) for i,c in enumerate((0x431011,0x5d1515,0x881911,0x9f2015,0x30090a,0xad4430))]
hemp=[mat('Tied rice • straw '+str(i),c,.634,spec=.32,sheen=.16,bump=.316) for i,c in enumerate((0x754b2e,0xa87944,0xc4985a,0xe5b973,0x653e28,0xd9bea3))]
wax=[mat('Dyed hide • thread '+str(i),c,.531,spec=.33,bump=.18) for i,c in enumerate((0x181315,0x382526,0x413132,0x514248,0x201718,0x986948))]
velvet=textile('Shinku   /   torn vermilion damask',0x7d171a,sheen=.106,chafe=.148,pattern=159,vert=True)
lining=textile('Sumi   /   black cotton',0x211d24,sheen=.083,chafe=.047,vert=True)
indigo=textile('Aizome   /   cloud indigo',0x272941,sheen=.111,chafe=.106,pattern=211,vert=True)
crepe=textile('Sable   /   sleeve lining',0x29252a,sheen=.084,pattern=198,chafe=.082)
void=mat('Cavity   /   smoked',0x0c0506,.66,spec=.17)
bone=forge('Warmed ivory',0xe6ceab,.345,.026,coat=.154,depth=.054,scale=92)
carnelian=stone('Garnet',0xb90910,.184,.132)
whitejade=stone('Chalcedony',0x95baab,.286)
glint=mat('Flame   /   glint',0xffe5a3,.132,glow=7)
ember=mat('Flame   /   iris',0xff7711,.209,glow=3.67)
coal=mat('Flame   /   cornea',0x400605,.26,glow=.312)
