"""Sections from a fixed spine, a moving hamon and a polished cutting edge."""
from finish import *
from metalwork import *
from bindings import *
def polish(name,a,b,r,mirror=.86):
    m=forge(name,a,r,mirror,scale=26,depth=.053,flow=(2,1.4,.28),coat=.22)
    nd=node(m,'ShaderNodeTexNoise',-1614,-972)
    wire(m,vmath(m,'MULTIPLY',texcoord(m,x=-2184,y=-973),(4,2,.423),-1936,-973),nd.inputs[0])
    nd.inputs['Scale'].default_value=430.
    nd.inputs['Roughness'].default_value=.61
    normal=bs(m).inputs['Normal'].links[0].from_socket
    relief(m,nd.outputs[0],.137,.089,39,-773,normal)
    put(m,'Anisotropic',.319)
    put(m,'Emission Color',rgba(b));put(m,'Emission Strength',.128)
    return m
brightsteel=polish('Hamon   /   silver cloud',0xc3c4cb,0xa7abb5,.29)
sheensteel=polish('Yaiba   /   wet edge',0xe4e0d9,0xc5c5d4,.215)
fold=polish('Shinogi   /   folded steel',0x7c7c8a,0x616575,.321)
cold=polish('Mune   /   smoky spine',0x3f3b43,0x373038,.293)
def swordblade(g,p,length=1505,base=44,sweepback=1,depth=1):
    # Local +Z runs from the guard to the tip. The tip has its own wider bevel.
    n=302
    pts=[];fs=[];idx=[]
    for s in both:
        start=len(pts)
        for j in range(n+1):
            t=j/n
            belly=(27+23*t+18*t*t)*sweepback
            wid=(base+3.27*gauss((t-.051)/.094)-11*t)
            yaki=arch(min(1,t*.831))*.618
            tip=ramp(.91,1,t)
            width=max(.6,wid*(1-tip**1.114))
            taper=(1-tip*.931)*depth
            x=belly-26*sweepback+7.3*t*tip
            edge=x-width
            ham=.311+.031*sin(41*t+.65*sin(t*93))+.021*cos(117*t)+.014*sin(t*223)-.007*(1+sin(556*t))**2
            a=[(0,.242),(.034,1.12),(ham-.017,3.525),(ham+.013,3.579),(.776,6.11),(.81,5.98),(.967,3.531),(1,.71)]
            for f,b in a:
                pts.append(V((edge+width*f,s*(b*taper+.074),t*length)))
        for j in range(n):
            for i,m in enumerate([0,1,0,2,1,3,0]):
                a=start+j*8+i
                f=(a,a+1,a+9,a+8)
                fs.append(f if s<0 else f[::-1]);idx.append(m)
    k=(n+1)*8
    for j in range(n):
        for i in [0,7]:
            a=8*j+i
            f=(a,k+a,k+a+8,a+8)
            fs.append(f if i else f[::-1]);idx.append(0)
    for j in [0,n]:
        for i in range(7):
            a=8*j+i
            fs.append((a,a+k,a+k+1,a+1));idx.append(2)
    mesh('Ōdachi   |   波乱刃文',g,pts,fs,[sheensteel,brightsteel,fold,cold],idx=idx,par=p,shade=False)
def wrap(g,p,start,stop,r,name='Tsuka',interval=23,under=bone,collars=True,twine=cords,seed=36):
    # Woven diamonds, alternately over and under at each crossing
    dowel(name+'   /   samegawa',g,start*Z,stop*Z,r*.894,under,p,seg=32)
    n=max(2,round((stop-start)/interval))
    l=LineSet(name+'   /   kasane',g,twine,res=1,par=p)
    for s in both:
        for i in range(5):
            def braid(t):
                a=pi*(n*t*s+.5*s)
                b=(1+.038*sin(t*n*tau+s*1.571))*r
                return Z*(mix(start+4,stop-4,t)+.203*r*(i-2))+radial(a)*b
            l.add(samples(braid,n*14),r*.129,(0,1,2,3,1)[i if s<0 else 4-i])
    if collars:
        for h in (stop,start):
            collar(name+'   /   leather ferrule',g,Z*(h-r*.239),Z*(h+r*.239),r*1.19,p,bronze,brass)
def odachi(pos,axis,par=CONTROL,M=None):
    g=C9+'/9.1   |   大太刀'
    a=joint('D01   |   Ōdachi',g,pos,align(axis) if M is None else M,par,125)
    # One hilt for both hands
    wrap(g,a,-315,-19,16.34,interval=15.4,under=forge('Rayskin',0x64361d,.58,.113,depth=.266))
    collar('Fuchi   /   柄头',g,-Z*337,-Z*308,21.57,a,brass,gold,True)
    mon('Kashira   /   菊',g,-Z*338,22.58,a,M=rx(pi))
    # Laminated tsuba and chased floral border, front and back.
    barrel('Tsuba   /   铁锷',g,O,[(-12,42),(-9,52),(-7,63),(-5,66),(5,66),(7,63),(9,52),(12,42)],iron,a,seg=76,bev=1.41)
    for s in both:
        center=Z*(s*7.7)
        hoop('Tsuba   /   gilt lip',g,center,64,3.37,brass,nu=77,nv=9,par=a)
        hoop('Tsuba   /   line',g,center+Z*s*1.9,53,1.4,gold,nu=77,nv=7,par=a)
        mon('Tsuba   /   crest',g,Z*(13*s),50.5,a,M=rx(pi if s<0 else 0),turn=.369)
        lugs('Tsuba   /   granulation',g,lambda t:radial(t*tau)*57.7+Z*s*8.41,34,2.16,a)
    box('Habaki   /   鎺',g,V((-21,0,30)),(25.76,9.41,14.6),brass,a,bev=1.751)
    for s in both:
        mon('Habaki   /   worn stamp',g,V((-20,s*10,30)),10.76,a,M=rx(-s*pi/2),detail=False)
    swordblade(g,a)
    return a
