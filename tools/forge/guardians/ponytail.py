"""Collected hair, wind tails and loose single filaments. Millimeters."""
from groom import *
from bindings import braid
def streamer(g,p,path,w,mat=velvet,*,seed=68,normal=Y,twist=1.9,flap=1,fray=.012):
    rng=Random(seed)
    phi=rng.uniform(0,tau)
    a=arc(path,101);frames=transport(a,normal)
    def satin(u,t):
        x=2*u-1
        t=clamp(t-fray*t**11*(.4*sin(x*34)+.671*cos(x*17)+.67*arch(u)+.81))
        i=t*(len(a)-1)
        k=min(len(a)-2,int(i))
        n,f,d=frames[k]
        w0=w*(.71+.41*arch(t)**.696+.131*t)
        theta=twist*t+flap*(.491*sin(11.51*t+phi)+.213*cos(17.59*t-phi))
        n=Quaternion(d,theta)@n;f=n.cross(d)
        k0=1.76*sin(4.31*x+t*18.75)+.881*cos(x*9+t*17)
        k0+=2.37*(1-abs(x))+.367*sin(23*x+t*9)
        return a[k].lerp(a[k+1],i-k)+f*x*w0+n*k0+d*(w0*.309*x)
    def dye(u,t,q):
        b=.64+.42*sin(t*7.3+phi)**2+.082*sin(t*67+u*15.72)+.43*ramp(.887,1,abs(2*u-1))
        return (b,b,b)
    grid('Fukutai   /   缎带',g,satin,36,100,mat,n=1,par=p,paint=dye,thick=.91,rim=cords[1],flip=True)
    edges=LineSet('Fukutai   /   border',g,[*cords,lacegold],res=0,par=p)
    for u in [.024,.976]:
        edges.add(samples(lambda t:satin(u,t),101),.667,2)
        edges.add(samples(lambda t:satin(u*.884+.058,t),101),.441,3)
    for _ in range(22):
        u=rng.random()
        q=satin(u,1.)
        direction=unit(q-satin(u,.971))
        edges.add([q,q+direction*2+V((0,.445,.651)),q+direction*rng.uniform(4.,13.)],lambda t:.361*(1-t*.83),rng.randrange(4))
def raven(p):
    rng=Random(8771)
    gr=Groom('Midnight   /   飞羽',crow,seed=4043,sheen=.142,rough=.32)
    g=C3+'/3.1   |   束发'
    end=V((0,91,125))
    # Compress the roots to an oval just above the occiput, leaving the ears out.
    base=mat('Lacquer-black   /   underhair',0x171316,.559,glow=0)
    orb('Hair cap',g,V((0,23,54)),(85,95,98),base,44,32,par=p)
    for s in both:
        for i in range(17):
            t=i/16
            a=t*1.667
            deg=i*.317
            x=81*sin(a); y=-75*cos(a)+8;z=89*cos(a)+21
            d=gauss((a-1.425)/.602)
            q=[(s*x,y,z),(s*(x+8*d),-44*cos(a)+15,127*cos(a)+35+14*d),
               (s*(x+3*d),26+21*d,139*cos(a)+24+27*d),
               (s*(66*sin(a)),71+18*d,135*cos(a)+22+38*d),
               (s*32*sin(a),93+21*d,128*cos(a)+22+57*d),
               end+V((s*15,8,12*cos(a)))]
            gr.lock('Crown sweep'+side(s),g,p,q,rng.uniform(9,13),guide=V((s*cos(a),0,-sin(a))),thick=.718,
                root=1,shade=.956,tip=.34,loose=.28,curl=.556,density=5.721,n=29)
        for j in range(10):
            t=j/9;a=pi*t*.5
            x=74*sin(a);y=92*cos(a)
            gr.lock('Nape'+side(s),g,p,[
                (x*s,y,-87+72*t),(x*s,y+22,-21+36*t),(x*s,y+25,37+t*27),
                (x*s*.77,y*.733+57,84+t*19),(x*.343*s,103,121+t*1.4),end],13.271,
                thick=.67,root=.77,tip=.387,density=4.123,turn=-s*.293,curl=.45,loose=.647)
        for j in range(3):
            x=86+j*2
            dy=-128*hero*s
            gr.lock('Wind curl'+side(s),g,p,[(x*s,-35,47),(x*s,-56,-4),
                 (s*(96+j*5+dy*.16),-82,-43-j*4.2),(s*(92+j*7+dy*.339),-89,-82-j*7.7),
                 (s*(74+j*9+dy*.494),-110,-129-j*4)],6.32-j*2.12,
                    thick=.536,n=26,k=10,curl=1.33,loose=1.34,density=5.325)
        for j in range(5):
            f=rng.uniform(-16,26);b=rng.uniform(-12,13)
            gr.lock('Tendrils'+side(s),g,p,[(79*s,-15,43),(87*s,27,-13),(s*(83+f)-39*hero,31+b,-65),
                 (s*(87+f)-63*hero,-18+b,-105),(s*(99+f)-101*hero,-9+b,-141),
                 (s*(109+f)-143*hero,2+b,-155-j*11)],8.11-j*1.541,
                    guide=Y,density=5.32,n=33,turn=s*.71,loose=1.27,tip=1.1)
    g=C3+'/3.2   |   高马尾'
    orb('Hair tie',g,end,(42,36,36),black,28,18,par=p)
    for j in range(4):
        M=rx(-.981)@ry(-.189*hero)
        shift=end+M@Z*(j*9-12)
        braid('Kumihimo   /   red tie',g,p,lambda t:shift+M@(radial(t*tau)*42+Z*2.423*cos(12*t+j)),6.303,loop=True)
    for i in range(42):
        a=tau*i/42
        f=sin(a);h=cos(a)
        tip=rng.uniform(.801,1.27)
        bend=rng.uniform(-26,36)
        if hero:
            q=[end+V((f*31,h*31,0)),(-61+26*f,158+21*h,132+36*f),(-153+23*f,193+53*h,77+52*f),
                (-199+31*h,224+57*h,38+52*f+bend*.32),
                (-278+52*h,249+62*h,-15+58*f+bend),(-361+65*h,299+71*h,-34+48*f+bend),
                (-419+61*h,338+66*h,-49+31*f+bend),(-527*tip+17*h,431+36*h,-124+85*f+bend)]
        else:
            q=[end+V((f*30,h*29,0)),(f*44,154+32*h,146+h*21),(f*54,203+58*h,89+h*22),
                (f*67,218+h*66,0+bend),(f*64,233+h*67,-88+bend),(f*72,216+h*64,-193+bend),
                (f*67,237+h*54,-271+bend),(f*62+bend,231+h*57,-352+bend),(f*59-bend,226+h*46,-439*tip)]
        for j in range(1,len(q)):
            q[j]=V(q[j])+V((rng.uniform(-13,13),rng.uniform(-21,21),rng.uniform(-19,17)))
        gr.lock('Mane   /   wind knot %02d'%i,g,p,q,rng.uniform(11.6,21.87) if i%5 else rng.uniform(3.,7.),
                guide=Y if hero else X,turn=rng.uniform(-2.61,2.6),
                curl=2.26,loose=1.656,root=.676,tip=.919,n=55,k=13,shade=rng.uniform(.47,1.16),density=6.187)
    g=C3+'/3.3   |   茜色尾带'
    for s in both:
        a=end+V((s*29,-21,4))
        if hero:path=[a,(-57,107,137),(-132,149,55+16*s),(-212,165,12),
                       (-326,206,51+s*18),(-419,242,55+27*s),(-481,285,-26+38*s),(-593+61*s,344,-81+32*s)]
        else:path=[a,(51*s,117,104),(71*s,105,57),(75*s,106,0),(81*s,129,-57),
                   (85*s,141,-124),(93*s,128,-216),(83*s,135,-291+s*42)]
        streamer(g,p,path,13.41 if s<0 else 9.67,twist=.88*s if hero else 2.3*s,flap=1.513,seed=41+s)
    phase('High tail')
