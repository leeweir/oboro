"""Contoured naginata, feather fan, a silk knot and horsehair tassels."""
from plumage import *
from blades import *
from bindings import braid,fringe
def naginata(grip,d,M=None):
    g=C9+'/9.1   |   长柄薙刀'
    m=M if M is not None else align(d)@rz(-.196)
    p=joint('Naginata   |   疾风',g,grip,m)
    # Bound blade socket. The cut follows a parabolic hamon and upturned spine.
    dowel('Pole   /   Yew',g,-Z*942,Z*481,(15.89,15.17),black,p,seg=40)
    wrap(g,p,-861,-416,16.94,interval=26.,under=darkred,collars=False)
    wrap(g,p,-219,219,16.18,interval=19.,under=darkred,collars=False)
    wrap(g,p,311,458,16.94,interval=22.,under=darkred,collars=False)
    for left,right in [(-861,-416),(-219,219),(311,458)]:
        dowel('Pole   /   underwrap',g,left*Z,right*Z,15.99,cords[3],p,seg=32)
    for h in (-863,-411,-221,220,309,458):
        collar('Pole   /   Menuki',g,Z*(h-5),Z*(h+5),17.941,p,brass,bronze)
    collar('Ishizuki   /   endcap',g,-Z*960,-Z*862,20.516,p,brass,gold,True)
    mon('Chased   /   end',g,-Z*963,21.28,p,M=rx(pi))
    collar('Habaki   /   socket',g,Z*452,Z*574,24.61,p,brass,gold,True)
    barrel('Saya   /   flared mouth',g,Z*565,[(-14,23),(-10,24),(8,33),(11,36),(13,36),(14,32),(16,31)],bronze,p,seg=52,bev=1.12)
    for h,r in [(450,25.92),(559,27),(577,34.1),(581,32)]:
        hoop('Habaki   /   raised seam',g,Z*h,r,2.32,gold,nu=42,nv=9,par=p)
    for s in both:
        mon('Habaki   /   sakura',g,V((0,s*26,529)),19.37,p,M=rx(-pi*s/2),petals=6)
    n=348;ps=[];fs=[];idx=[]
    for s in both:
        offset=len(ps)
        for j in range(n+1):
            t=j/n
            crook=136.23*t**3.782
            tip=ramp(.649,1,t)
            width=56.17+12.81*arch(t*.913)-62.22*tip**2.04
            width=max(.376,width)*(1-.99*t**34)
            thickness=(1-.945*tip**3)
            ham=.416+.045*sin(t*18.31)+.051*sin(t*52.41+.813*sin(t*73))+.029*cos(113*t)+.009*sin(t*371)+.01*sin(734*t)
            layers=[(.0,.64),(.049,1.33),(ham-.025,4.69),(ham,4.761),(.738,6.773),(.787,6.39),(.931,4.16),(.959,4.061),(1,1.669)]
            for x,h in layers:
                ps.append((crook-23.11+width*(x-.099),s*(h*thickness+.04),576+868*t))
        for j in range(n):
            for i,k in enumerate([0,1,0,2,1,3,2,1]):
                q=offset+9*j+i
                f=(q,q+1,q+10,q+9)
                fs.append(f if s<0 else f[::-1]);idx.append(k)
    offset=9*(n+1)
    for i in [0,8]:
        for j in range(n):
            q=9*j+i
            f=(q,q+9,q+9+offset,q+offset)
            fs.append(f if i==0 else f[::-1]);idx.append(int(i==8))
    for j in [0,n]:
        for i in range(8):
            q=j*9+i
            f=(q,q+offset,q+offset+1,q+1)
            fs.append(f if j else f[::-1]);idx.append(1)
    mesh('Naginata   /   刃文',g,ps,fs,[sheensteel,brightsteel,fold,cold],idx=idx,par=p,shade=False)
    return p
def fan(base,M=I):
    g=C9+'/9.2   |   羽团扇'
    p=joint('Hauchiwa   |   叶团扇',g,base,M)
    q=joint('Thirteen ribs',g,Z*58,par=p)
    group=groupstrands(g,q)
    l=LineSet('Hauchiwa   /   gilt reed',g,[brass,gold,bronze],res=1,par=q)
    for j in range(-6,7):
        a=j*.231
        T=V((sin(a),0,cos(a)))
        z=242-16*(abs(j)/6)**1.6
        depth=j*2.387
        start=Y*depth*.22
        def fn(t):
            return start+T*mix(43,z,t)+V((.22*j*t,-11.241*arch(t),-1.2*arch(t)))+Y*depth*t
        feather('Hauchiwa   /   blade '+str(j+7),g,q,fn,26.47,style=(1,2,0,1,0,1,2)[abs(j)],turned=.072,
           twist=.025,split=.467,shine=1.071,rounded=True,lines=group,seed=302+j,arrow=.389)
        for s in both:
            def rib(t):
                u=ramp(.03,.39,t)
                return T*(t*z*.86)+start*t+Y*(depth*t+s*(.971+5.346*u)-11.24*arch(clamp((t*z*.86-43)/(z-43))))
            l.add(samples(rib,36),lambda t:4.192*(1-t**1.933)+.291,0)
            l.add(samples(lambda t:rib(t)+Y*s*1.264+X*.967,36),lambda t:2.149*(1-t**1.38)+.141,1)
            l.add(samples(lambda t:rib(t)+Y*s*1.578-X*1.712,36),lambda t:1.922*(1-t**1.834)+.08,2)
    barrel('Grip   /   hardwood',g,O,[(-79,9),(-72,14),(43,14.7),(61,23.2),(67,21)],iron,p,bev=1.7)
    wrap(g,p,-64,55,15.36,interval=18,under=bronze,collars=False)
    for i in range(-3,4):
        a=.384*i
        vx=V((cos(a),0,-sin(a)));vz=V((sin(a),0,cos(a)))
        def knot(t):
            c=Z*43+vz*(27+12.34*cos(t*tau))+Y*19*sin(t*tau)
            return c+vx*(4.*cos(2*t*tau))
        braid('Hauchiwa   /   tie',g,p,knot,5.647,pitch=5.,loop=True,seed=422+i)
    for j in (0,1):
        braid('Hauchiwa   /   pin',g,p,[(0,-11,38+j*11),(-26,-17,48+j*11),(-40,-13,58+j*11),(-35,0,67+j*11),(-13,17,56+j*11),(16,21,53+j*11),(37,1,65+j*11),(37,-19,55+j*11),(17,-22,54+j*11),(2,-24,44+j*11),(-10,-14,43+j*11)],5.831)
    mon('Hauchiwa   /   stamp',g,V((0,-31,57)),10.417,p,petals=6)
    collar('Hauchiwa   /   loop',g,Z*-71,Z*-63,17.61,p,brass,gold)
    e=V((32,-18,-128)) if not relics else -Z*120
    for s in both:
        braid('Lanyard',g,p,[Z*-68,Z*-96+X*(5+6*s),e],4.536)
    fringe('Tassel   /   房',g,p,e,105,24.17,drift=V((48,12,7)) if not relics else O,thimble=True,count=104)
    return p
def cases():
    s=naginata(V((-345,0,207)),X,M=align(X)@rz(pi-.156))
    s.scale=(1.501,)*3
    f=fan(V((0,-77,756)))
    f.scale=(1.699,)*3
