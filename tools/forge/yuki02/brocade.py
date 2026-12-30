"""Woven damask and finishing techniques. The repeat is constructed in memory
from a kagome lattice and curved plum petals. No file paths or image dependencies.
"""
from studio import *
from surfaces import *
IVORY=0xd4cbc8
UNDERSIDE=0xbcb4b3
SNOW=0xdad4d6
SMOKE=0x97949d
MIDNIGHT=0x171e36
INDIGO=0x202642
HEM=0x2b304e
S='05  |  Uchikake • 花嫁衣'
mill={}
def damask(petals=True,N=768):
    key='Plum damask' if petals else 'Asanoha'
    if key in mill:return mill[key]
    # Warp and weft are independent. Rectangle fits two offset rows of cells.
    W=N;H=int(round(W*sqrt(3)/2));w=W/2;h=H/2
    weft=np.zeros((H,W),dtype='f')
    def segment(p,q,r,v):
        (x,y),(x1,y1)=p,q
        x0m=max(0,int(min(x,x1)-r-1));x1m=min(W,int(max(x,x1)+r+2))
        y0m=max(0,int(min(y,y1)-r-1));y1m=min(H,int(max(y,y1)+r+2))
        if x0m>=x1m or y0m>=y1m:return
        c=weft[y0m:y1m,x0m:x1m]
        dx=x1-x;dy=y1-y
        py,px=np.ogrid[y0m:y1m,x0m:x1m]
        px=px-x;py=py-y
        t=np.clip((dx*px+dy*py)/max(1.e-6,dx**2+dy**2),0,1)
        a=(dx*t-px);b=(dy*t-py)
        val=np.maximum(0,1-(a*a+b*b)/r**2)**.56
        np.maximum(c,val*v,out=c)
    for j in range(-1,4):
        for i in range(-2,4):
            a=(i+.5*(j%2))*w;b=j*h
            def polar(t,f):return a+w*f*cos(t),b+w*f*sin(t)
            for l in range(6):
                t=l*pi/3
                nd=polar(t,.52)
                lt=polar(t-pi/6,.57735);rt=polar(t+pi/6,.57735)
                segment(lt,rt,w*.012,.46)
                segment(polar(t-pi/6,.535),polar(t+pi/6,.535),w*.005,.64)
                segment(polar(t-pi/6,.577),polar(t-pi/6,.134),w*.009,.42 if petals else .78)
                segment(nd,polar(t,.021),w*.007,.38 if petals else .9)
                if not petals:
                    for s in (-1,1):
                        segment(polar(t+s*.04,.46),polar(t+s*.49,.491),w*.006,.41)
                        segment(polar(t,.29),polar(t+s*.15,.422),w*.007,.31)
                    continue
                for side in [-1,1]:
                    points=[]
                    for x in np.linspace(0,1,20):
                        r=.056+.396*x
                        d=sin(x*pi)**.74*(.37+.08*cos(pi*x))
                        points.append(polar(t+side*d,r))
                    for z,(p,q) in enumerate(zip(points,points[1:])):
                        segment(p,q,w*(.006+.013*sin(z*pi/19)),.82)
                    # Paired chevrons and an inner satin stitch in each petal
                    for k in range(8):
                        d=.13+.029*k
                        segment(polar(t,d-.05),polar(t+side*.32*sin((k+1)*pi/10)**.47,d),w*.007,.52)
                    segment(polar(t+side*.049,.422),polar(t,.115),w*.008,.71)
                for k in range(3):
                    p=polar(t+k*pi/9,.068)
                    segment(p,p,w*.016,.87)
    # Store the monochrome relief inside the .blend, identical on every machine.
    field=np.clip(weft,0,1)
    image=bpy.data.images.new('Woven relief   |   '+key,width=W,height=H,alpha=False,float_buffer=False)
    image.colorspace_settings.name='Non-Color'
    canvas=np.ones((H,W,4),dtype='f');canvas[:,:,:3]=field[:,:,None]
    image.filepath_raw='//Embedded/'+key+'.png'
    image.pixels.foreach_set(canvas.ravel());image.update();image.pack()
    assert image.packed_file and image.packed_files[0].filepath
    mill[key]=image
    return image
def textile(kind='silk'):
    title='Loom   |   '+kind
    if title in materials:return materials[title]
    obi=kind in ('obi','night')
    tiny=kind in ('tabi','binding')
    m=mat(title,INDIGO if obi else IVORY,.496,vert=True,sheen=.135 if not obi else .118,spec=.377)
    base=tintnode(m,x=-882,y=853)
    put(m,'Anisotropic',.34)
    uv=texcoord(m,'UV',-1934,225)
    def scale(a,b,x,y):
        nd=node(m,'ShaderNodeVectorMath',x,y);nd.operation='MULTIPLY'
        wire(m,uv,nd.inputs[0]);wire(m,(a,b,1),nd.inputs[1])
        return nd.outputs[0]
    # All cut panels are UV mapped in units of 100 mm.
    mag=1.034 if not obi else 1.116
    if tiny:mag=1.95
    coords=scale(mag,mag*1.1547,-1586,483)
    image=node(m,'ShaderNodeTexImage',-1246,511,'Jacquard repeat')
    image.image=damask(petals=not obi and not tiny)
    image.interpolation='Linear';image.extension='REPEAT'
    wire(m,coords,image.inputs['Vector'])
    lace=image.outputs['Color']
    grain=noise(m,6.5,3,coord=uv,x=-1273,y=-8,distort=.16)
    flecks=noise(m,117,2,coord=scale(1,1.97,-1550,-398),x=-1190,y=-354,rough=.78,distort=.2)
    irregular=remap(m,grain,[(.2,0x9995a3),(.63,0xf9f8f5)],-898,209)
    weft=mixers(m,base,irregular,.34 if not obi else .37,x=-534,y=687,blend='MULTIPLY')
    thread=remap(m,lace,[(0,0xfdfafa),(.18,0x716c74),(.48,0xdad3ce),(.82,0xffffff)],-874,515)
    silk=mixers(m,weft,thread,.732 if not tiny else .14,x=-257,y=545,blend='MULTIPLY')
    silk=mixers(m,silk,lace,.48 if obi else (.026 if tiny else .094),x=-49,y=471,blend='ADD' if not obi else 'MULTIPLY')
    put(m,'Base Color',silk)
    put(m,'Roughness',remap(m,lace,[(0,.51),(.85,.291)],-340,160,False))
    coarse=relief(m,lace,.625 if not tiny else .29,.573 if not tiny else .18,x=-571,y=-118)
    relief(m,flecks,.37,.142,x=-261,y=-236,normal=coarse)
    return m
stitchmat=mat('Ivory welting',0xd7d0cc,.48,sheen=.18)
darktrim=mat('Indigo welting',0x191a2b,.44,sheen=.14)
stitched=mat('Old silver thread',0xb2a89f,.383,.452,sheen=.11)
fringe=[mat('Fray   |   '+str(j),h,.69,sheen=.13) for j,h in enumerate((IVORY,UNDERSIDE,SMOKE,HEM,INDIGO,MIDNIGHT))]
def fade(a,b,t):return tint(a,b,clamp(t))
def seam(name,g,f,r=1,mt=stitchmat,steps=110,par=None,loop=False):
    return stroke(name,g,[f(i/steps) for i in range(steps+(not loop))],r,mt,par=par,loop=loop)
def ruche(name,g,f,par=None,num=380,weight=1,blue=None):
    # Broken end of a woven cut. Variable length, direction and fiber color.
    rng=random.Random(7461+num)
    tr=LineSet(name,g,fringe,par=par)
    for j in range(num):
        t=rng.uniform(.002,.998)
        c=vec(f(t));d=(vec(f(t+.001))-c).normalized()
        r=rng.uniform(.135,.511)*weight**.52
        length=(2.2+rng.random()**3*13.8)*weight
        D=V((rng.uniform(-.38,.38),rng.uniform(-.31,.31),-1))
        Q=d*rng.uniform(-.72,.72)
        pts=[c-D*.52,c+(D+.4*Q)*(.29*length),c+(D+.55*Q)*(.66*length),c+(D+Q)*length]
        index=3 if (callable(blue) and blue(t) or blue is True) else 0
        tr.add(pts,[r,r*.77,r*.57,r*.134],index+rng.choices((0,1,2),(.41,.43,.16))[0])
    return tr.o
def hemwisp(x):
    return .73*sin(x*2.5)+.57*sin(x*1.34+.6)+.39*sin(x*.25)+1.21*sin(x*.713+1.2)
