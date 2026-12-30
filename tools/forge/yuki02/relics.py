"""Hand-painted ceramic half-mask and fittings. No image textures."""
from studio import *
from surfaces import *
from cord import *
R='04  |  Remnant • 残面'
def cells(m,scale,x=-900,y=0,offset=.0,dist=0,name='Crackle'):
    nd=node(m,'ShaderNodeTexVoronoi',x,y,name)
    nd.feature='DISTANCE_TO_EDGE';nd.voronoi_dimensions='3D'
    nd.inputs['Scale'].default_value=scale
    nd.inputs['Randomness'].default_value=.88
    coords=texcoord(m,'Object',x=x-810,y=y)
    if dist:
        n=noise(m,scale*2,3,coord=coords,rough=.58,x=x-601,y=y-164,distort=.2)
        nudged=mixers(m,coords,n,dist/scale,x=x-300,y=y,blend='ADD')
        coords=nudged
    wire(m,coords,nd.inputs['Vector'])
    return nd.outputs['Distance']
def china():
    m=mat('Cracked glaze   |   porcelain',0xe5d8ca,.369,coating=.22,vert=True)
    d=cells(m,139,-1151,-220,dist=.32)
    r=remap(m,d,[(0,0x483023),(.009,0x9a826e),(.021,0xddd0c2),(.062,0xfafafa)],-708,-108)
    powder=noise(m,210,4,x=-1143,y=330)
    r2=remap(m,powder,[(.2,0x997663),(.7,0xfffcf8)],-680,239)
    glaze=mixers(m,tintnode(m,x=-699,y=628),r2,.37,x=-346,y=435,blend='MULTIPLY')
    put(m,'Base Color',mixers(m,glaze,r,.68,x=-106,y=369,blend='MULTIPLY'))
    relief(m,d,.22,.096)
    return m
outer=[(28,305),(35,266),(58,222),(108,165),(172,121),(234,102),(283,103),(339,116),(384,137),(421,162),(440,185),(442,192)]
inner=[(28,307),(41,301),(55,292),(68,298),(81,293),(96,290),(107,278),(124,285),(138,281),(156,296),(181,305),(197,299),(211,293),(224,292),(235,285),(243,268),(260,258),(274,257),(294,248),(311,267),(324,276),(333,263),(345,265),(354,258),(369,257),(384,238),(397,235),(405,223),(422,220),(430,208),(442,194)]
def edge(y):
    win=ramp(28,54,y)*ramp(442,414,y)
    k=(1.5*sin(y*.49)+1.1*sin(1.73*y)+.8*sin(.93*y))*win
    return hermite(y,outer),values(y,inner)+k
def shell(x,y):
    # Draped elliptical porcelain with hollow socket, bridge, lip and cheek planes.
    def relief(x0,y0,dx,dy,r=0):
        return gauss((x-x0+r*(y-y0))/dx)*gauss((y-y0)/dy)
    d=14*gauss((x-208-.18*(238-y))/125)*gauss((y-245)/258)
    d+=6.4*relief(173,272,64,57)+4.23*relief(199,401,53,32)
    d+=7.8*relief(246,245,23,75,.32)+6.94*relief(249,296,21,22)+6.7*relief(229,296,16,13,.21)
    d-=3.78*relief(232,308,9,6,-.21)+5.15*relief(211,214,46,23,.35)
    d+=3.85*relief(229,169,74,33)+5.09*relief(220,341,46,22,.37)
    d+=.21*sin(x*.073+y*.08)+.17*sin(x*.145-y*.052)
    return V(((x-203)*.337,-d, (235-y)*.337))
def mask(par=None):
    p=parent(empty('Right temple   |   mask mount',R,(-68.6,-63,1733.3),rz(-.416)@rx(.074)@ry(.205),18),par)
    p.scale=(.948,.98,.975)
    glaze=china()
    red=mat('Vermilion   |   lacquer',0x9e4d3b,.27,coating=.34)
    black=mat('Hollow   |   pitch',0x130f13,.57,spec=.17)
    carbon=mat('Soot pigment',0x473845,.58)
    raisin=mat('Mouth   |   ink',0x2c1418,.54,spec=.18)
    inside=mat('Aged stoneware',0x826054,.54,bump=.37)
    def draw(x,y,h=0):return shell(x,y)-Y*h
    def paper(u,v):
        y=28+414*v
        a,b=edge(y)
        return draw(mix(a,b,u),y)
    def coloration(u,v,co):
        y=28+414*v
        x=mix(*edge(y),u)
        d=gauss((x-211)/46)*gauss((y-210-.45*(x-211))/24)
        q=gauss((x-209)/49)*gauss((y-340-.6*(x-209))/24)
        n=gauss((x-233)/9)*gauss((y-309-.3*(x-233))/5)
        return tint(0xeaded4,0x95644d,clamp(.79*exp(-u*15)+.51*exp(-18*(1-u))+.26*q+.83*d+.98*n))
    ob=grid('Smiling fragment   |   ceramic',R,paper,85,207,glaze,paint=coloration,par=p,flip=True)
    solid(ob,3,inside)
    # A true cutout with a rolled lip, shadowed by the padding behind it
    loop=smooth([(167,195,0),(176,193,0),(193,191,0),(213,195,0),(228,207,0),(236,225,0),(228,232,0),(209,230,0),(190,222,0),(177,211,0)],66,True)
    ps=[((q.x-203)*.337,y,(235-q.y)*.337) for y in (-64,30) for q in loop]
    fs=rectfaces(len(loop),1,True)
    fs.extend([tuple(reversed(range(len(loop)))),tuple(range(len(loop),2*len(loop)))])
    bore=mesh('Socket drill',R,ps,fs,par=p,flip=False)
    cut=ob.modifiers.new('Hollow eye','BOOLEAN')
    cut.object=bore;cut.operation='DIFFERENCE';cut.solver='EXACT'
    bpy.context.view_layer.objects.active=ob
    for mod in list(ob.modifiers):
        bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.data.objects.remove(bore,do_unlink=True)
    phase('Mask cut',len(ob.data.polygons))
    bevel(ob,.146)
    orb('Silk lining   |   aperture',R,(-1,-4.1,8.2),(15.7,2.1,8.9),black,42,20,M=ry(.379),par=p)
    stroke('Eye   |   lip',R,[draw(q.x,q.y,.235) for q in loop],.53,red,loop=True,par=p)
    def pen(name,points,w,ink=red,h=.26):
        return stroke(name,R,[draw(q.x,q.y,h) for q in smooth([(x,y,0) for x,y in points],max(35,len(points)*6))],w,ink,par=p)
    pen('Rouge corner',[(145,177),(160,190),(176,194),(197,191),(213,194),(230,210)],lambda t:.06+1.19*sin(t*pi)**1.18,red,.31)
    pen('Long lower corner',[(215,233),(231,233),(236,230),(239,224),(239,211)],lambda t:.07+.81*sin(t*pi),red)
    pen('Whisper',[(175,155),(203,151),(229,156),(247,168),(252,172)],lambda t:.075+1.25*sin(t*pi*.764)**1.86,carbon)
    pen('Nostril',[(225,314),(228,309),(235,310),(241,314)],lambda t:.048+.59*sin(t*pi),raisin)
    # One broad half smile. A recessed dark slash between two convex lips.
    def smile(u):
        x=178+76*u
        y=310+45*(1-(1-u)**1.89)
        return x,y
    def lip(t,v,lower):
        x,y=smile(t)
        y+=(1 if lower else -1)*(2+v*10.25)*sin(t*pi*.6)**.68
        y+=4.3*t*t if lower else -.32
        d=1.4*sin(t*pi*.57)*sin(pi*v)
        return draw(x,y,.18+d)
    for b in (False,True):
        grid('Enamel smile   |   '+('rose' if b else 'umber'),R,lambda t,v:lip(t,v,b),58,8,red if b else raisin,n=1,par=p,flip=b,thick=.36)
    pen('Smile   |   negative', [smile(t/12) for t in range(13)],lambda t:.21+.94*sin(t*pi*.77),raisin,.33)
    pen('Ivory glimpse',[(203,344),(207,347),(214,350),(218,351)],lambda t:.02+.505*sin(pi*t),silver,1.59)
    # The gilt fracture follows every break in the irregular right edge.
    goldline=LineSet('Gold leaf   |   torn edges',R,[gold,pewter],res=2,par=p)
    ys=[28+i*414/370 for i in range(371)]
    for i in range(3):
        goldline.add([draw(edge(y)[1]-.9-i*.45,y,.32-i*1.01) for y in ys],lambda t:.81+.29*sin(t*pi*11)**2+.28*sin(t*126+1)**2)
    parts=[[(288,104),(268,98),(247,90),(236,85),(216,88),(196,95),(165,111)],
           [(248,90),(253,74),(272,56),(274,42)],[(218,88),(212,102),(199,118),(206,136),(202,151)],
           [(301,178),(284,167),(277,173),(263,187),(252,195),(230,186)],
           [(106,283),(122,278),(138,257),(142,247),(161,232),(179,236),(188,222)],
           [(138,257),(131,242),(118,224),(114,210)],[(161,232),(159,212),(168,201)],
           [(163,420),(164,387),(176,367),(193,357),(191,334)],[(174,371),(162,363),(148,364),(131,350)],
           [(218,416),(206,394),(191,389),(188,378)],[(257,362),(242,376),(220,370)]]
    rng=random.Random(30)
    for i,ctrl in enumerate(parts):
        pts=[]
        for v in smooth([(x,y,0) for x,y in ctrl],len(ctrl)*6):
            x=clamp(v.x+rng.uniform(-1.29,1.29),*edge(v.y))
            pts.append(draw(x,v.y,.12))
        goldline.add(pts,lambda t:(.22 if i%3==0 else .118)*(.24+sin(.54+pi*.7*t))*(1.06-.83*t))
    for _ in range(50):
        y=rng.uniform(35,427)
        x=edge(y)[1]-rng.random()**1.9*12
        if x<edge(y)[0]:continue
        orb('Gold   |   spall',R,draw(x,y,.117),(.16+rng.random()*.55,.25,.3+rng.random()),gold,8,6,par=p)
    tassel(p,draw(110,250))
    phase('Kintsugi')
    return p
def tassel(par,eyelet):
    g=R+'/Kumihimo'
    hoop('Eyelet',g,eyelet,2.54,.65,iron,rx(pi*.5),nu=28,par=par)
    hoop('Gilded rim',g,eyelet-Y*.54,2.36,.25,gold,rx(pi*.5),nu=28,par=par)
    k=eyelet+V((-6,-2,-24))
    lace('Anchor',g,[eyelet,eyelet-Y*4-X*5,eyelet-X*9-Y*4-Z*8,k-Y*2],1.88,par)
    lace('Bow   |   loop',g,[k,k+V((-9,0,5)),k+V((-17,-1,3)),k+V((-21,-2,-5)),k+V((-15,-4,-9)),k+V((-8,-4,-7)),k-Y*3],2.2,par)
    lace('Knot',g,[k+Z*3,k-X*4,k-Z*3,k+X*2,k+X-Y*4+Z*2,k-X*2-Y*5-Z*2,k+X-Y*3-Z*3],2.44,par)
    rng=random.Random(86)
    for j in (-1,1):
        p=k+V((j*3.8,-3,-26-j*4.3))
        lace('Thread',g,[k-X*1.2+Z+Y*.4,k+V((j*2.4,-1,-7.6)),p+Z*6,p],1.56,par)
        ferrule('Antique brass end',g,p,3.12,par)
        silk=LineSet('Tassel'+side(j),g,silks,par=par)
        for i in range(82):
            t=rng.random()*tau
            r=rng.uniform(.46,2.48);l=rng.uniform(36,42)
            d=V((cos(t),sin(t),0))
            strand=[p+d*r,p+d*r*1.26-Z*9,p+d*r*1.74-Z*23-X*.61,p+d*r*rng.uniform(1.74,2.54)-Z*l-X*rng.random()*2]
            silk.add(smooth(strand,12),rng.uniform(.185,.45),rng.choices([0,1,2,3,4],[.2,.42,.22,.07,.09])[0])
