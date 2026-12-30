"""Moonshadow. The blade, habaki, openwork tsuba, grip and lacquered saya
share the same sori. Coordinates follow the blade from crossguard to tip."""
from kurogane import *
from blades import brightsteel,sheensteel,fold,cold
from metalwork import mon,lugs,collar
walnut=forge('Saya   /   black urushi',0x12111b,.279,.319,wear=.227,under=0x93693b,
             coat=.427,scale=141,depth=.081,flow=(1.9,1.9,.231))
ray=forge('Tsuka   /   black rayskin',0x191721,.596,.147,wear=.17,under=0x795337,scale=716,depth=.252)
frost=forge('Kissaki   /   new silver',0xc1d1e9,.223,.911,scale=112,coat=.177,depth=.031,flow=(1,3,.111))
edge=mat('Yaiba   /   moon edge',0xffffff,.199,.721,coating=.28,glow=.411,emcolor=0xa2cdff)
LENGTH=795.
def curve0(t):
    return -62.71*t+83.61*t*t
def blade(g,p):
    # The edge carries a second, slightly broken polish line and a yokote.
    n=414
    pts=[];fs=[];index=[]
    for s in both:
        offset=len(pts)
        for j in range(n+1):
            t=j/n
            h=t*LENGTH
            kissaki=ramp(.909,1,t)
            width=32.38-8.74*t
            bevel=kissaki**1.897
            w=max(.092,width*(1-.997*bevel))
            back=curve0(t)+.489*width+(.471*kissaki-2.86*bevel)
            x0=back-w
            ham=.296+.039*sin(39*t+.78*sin(151*t))+.024*sin(147*t+cos(305*t))+.014*cos(389*t)+.008*sin(742*t)+.006*sin(1498*t)
            ham*=1-.367*kissaki
            k=(1-.89*bevel)*(1-.344*t)
            for x,y in [(0,.116),(.017,.741),(.046,.947),(ham-.013,1.893),(ham,1.974),(ham+.018,2.123),
                        (.721,4.574),(.748,4.377),(.923,3.264),(.976,2.634),(1,.467)]:
                pts.append(V((x0+w*x,s*(.057+y*k),h)))
        for j in range(n):
            for i,mt in enumerate([4,0,1,0,1,2,0,3,2,0]):
                idx=j*11+offset+i
                f=(idx,idx+1,idx+12,idx+11)
                if .927<j/n<.931:mt=0
                if j/n>=.931 and i>4:mt=5 if i!=6 else 0
                fs.append(f if s<0 else f[::-1]);index.append(mt)
    count=(n+1)*11
    for j in range(n):
        for i in (0,10):
            q=j*11+i
            f=(q,q+count,q+count+11,q+11)
            fs.append(f if i==10 else f[::-1]);index.append(4 if not i else 0)
    for j in (0,n):
        for i in range(10):
            q=j*11+i
            f=(q,q+1,q+1+count,q+count)
            fs.append(f if j==n else f[::-1]);index.append(0)
    mesh('Kage   /   刃文',g,pts,fs,[sheensteel,brightsteel,fold,cold,edge,frost],idx=index,par=p,shade=False)
    box('Habaki   /   鎺',g,(-.563,0,23.3),(17.42,6.63,14.18),moon,p,bev=1.639)
    box('Seppa   /   座金',g,(0,0,9.27),(21.8,10.23,2.347),ochre,p,bev=.791)
    for s in both:
        mon('Habaki   /   plum',g,V((0,s*6.26,23.57)),8.247,p,M=rx(-s*pi/2),detail=False,petals=6)
def tsuba(g,p):
    # Two concentric frames joined by twelve cast open scrolls.
    for r,w,h,mt in [(50,2.17,5.12,moon),(46,1.2,3.97,bronze),(21,1.2,4.3,brass)]:
        def band(u,v):
            t=tau*v
            return radial(tau*u)*(r+pwr(cos(t),.386)*w)+Z*(h*pwr(sin(t),.381))
        grid('Tsuba   /   hollow ring',g,band,96,19,mt,wrap=True,close=True,par=p)
    barrel('Nakago   /   seat',g,O,[(-9,19),(-6,23),(-3,24),(3,24),(6,23),(9,19)],bronze,p,seg=55,bev=.62)
    for s in both:
        for k,r in enumerate((50,46,41,25)):
            hoop('Tsuba   /   raised rim',g,Z*s*(5.1-.93*k),r,(1.34,1.171,.91,1.26)[k],ochre if k%2==0 else brass,nu=80,par=p)
        lugs('Tsuba   /   stars',g,lambda t:radial(t*tau)*48.61+Z*s*5.331,48,1.243,p,tagane)
    lines=LineSet('Tsuba   /   carved clouds',g,[bronze,moon,ochre,foil],res=1,par=p)
    for j in range(10):
        theta=tau*j/10
        def trail(t):
            a=theta+.441*t+(.267+.09*sin(pi*t))*sin(t*9.14)*(t*.81+.244)
            r=21.2+20.784*sin(t*pi*.871)-7.37*gauss((t-.67)/.144)
            return radial(a)*r
        sweep('Tsuba   /   piercing',g,trail,lambda t:(4.26,2.8-1.539*t),moon,p,n=39,k=10,normal=Z,sub=1)
        for s in both:
            lines.add(samples(lambda t:trail(t)+Z*s*4.012,44),lambda t:.37+1.12*arch(t),2)
            lines.add(samples(lambda t:radial(theta-.196+.347*t)*(21+23*t)+Z*(2.714*s*arch(t)),35),.687,1)
def tsukamaki(g,p):
    # Wide red braids fold into narrow strips where they cross. At the next
    # diamond each ribbon trades places with the one that ran underneath.
    dowel('Tsuka   /   鮫皮',g,-225*Z,-18*Z,12.636,ray,p,seg=48)
    silk=textile('Tsuka   /   iron red',0x881e21,.519,scale=263,chafe=.066,depth=.263,sheen=.173)
    hem=textile('Tsuka   /   black selvage',0x180f16,.452,scale=357,chafe=.048,sheen=.072)
    threads=LineSet('Tsuka   /   双折组带',g,[hem,*redrope],res=1,par=p)
    n=16
    for s in both:
        def site(u,v,lift=0):
            k=n*v
            a=pi*k
            turn=a-.382*sin(2*a)+.102*sin(4*a)-.023*sin(6*a)
            side=u*2.-1.
            over=s*cos(a)
            r=14.137+1.091*over+.513*arch(u)+lift+.236*abs(sin(a))
            width=(2.631+1.921*sin(a)**2)
            offset=side*width
            ang=.159+s*(turn-.0287*offset)
            return Z*(-223+201*v+offset)+radial(ang)*r
        grid('Tsuka   /   folded silk',g,site,14,n*48,silk,par=p,thick=.991,flip=s>0)
        for j in range(15):
            u=j/14
            r=.615 if j in (0,14) else .241
            ix=0 if j in (0,1,13,14) else (2,1,3,2,4)[j%5]
            threads.add(samples(lambda v:site(u+.0041*sin(v*415+2*j),v,.149),n*58),r,ix)
        for j in range(n*33):
            v=(j+.5)/(n*33)
            threads.add(samples(lambda t:site(.105+.79*t,v+.0023*(.5-t),.41),8),lambda t:.094*arch(t),1+j%4)
def katana(pos,M,holder=None):
    g=C9+'/9.1   |   月影'
    p=joint('Kage   /   刀',g,pos,M,holder)
    tsuba(g,p)
    blade(g,p)
    tsukamaki(g,p)
    collar('Kashira   /   头金',g,-Z*245,-Z*221,16.2,p,brass,ochre,True)
    mon('Kashira   /   尾花',g,-245*Z,14.31,p,rx(pi),detail=False,petals=7)
    collar('Fuchi   /   鞘口金',g,-Z*28,-Z*10,17.41,p,reliefbronze,ochre,True)
    # Rayskin high points lie below the woven crosses.
    specks=Batch('Tsuka   /   rayskin',g,[black,gun,midnight[4]],p)
    rng=Random(649)
    for i in range(2194):
        h=rng.uniform(-217,-23)
        r=radial(rng.uniform(-pi,pi))
        specks.bead(Z*h+r*12.631,rng.uniform(.318,.858),rng.choice([0,0,0,1,2]),k=5,h=3)
    specks.finish()
    return p
def spine(t):return X*curve0(t)+Z*t*822
def curveframe(t):return ry(atan2(-62.71+167.22*t,822))
def saya(pos,M,holder=None):
    g=C9+'/9.2   |   黑鞘'
    p=joint('Kage   /   鞘',g,pos,M,holder)
    def field(a,t,r=0):
        w=1.-.151*t
        return spine(t)+curveframe(t)@V(((22.01*w+r)*pwr(sin(a),.774),-(14.376*w+r)*pwr(cos(a),.764),0))
    shell('Saya   /   urushi',g,field,53,141,walnut,p,thick=4.471,bev=.613)
    hair=LineSet('Saya   /   fine dust',g,[gold,bronze,iron,gun,midnight[5]],res=0,par=p)
    rng=Random(121)
    for i in range(716):
        t=rng.uniform(.034,.91)
        a=rng.uniform(0,tau)
        h=rng.uniform(.001,.019)
        hair.add([field(a,t,.047),field(a+.011,t+h*.49,.091),field(a+.0071,t+h,.034)],
                 [0.015,rng.uniform(.057,.419),.021],rng.choice([0,1,1,1,2,2,3,4]))
    for j in range(2):
        for i in both:
            def rim(a,u):
                d=(1.-u if j else u)
                t=d*.031+ramp(.48,1.,d)*j*.031*max(0,cos(a*3))**6
                if j:t=1.-t
                return field(a,t,2.41+.87*sin(pi*u))
            if i<0:
                shell('Saya   /   keeper',g,rim,87,11,reliefbronze,p,thick=3.17,bev=.832)
            pipe('Saya   /   fluted lip',g,samples(lambda t:rim(t*tau,(i+1)*.5),132,True),1.821,ochre,p,loop=True)
        for k in range(6):
            def vine(t):
                a=(k+t)*tau/6
                return rim(a,.493+.338*sin(t*tau))+radial(a)*.603
            pipe('Saya   /   arabesque',g,samples(vine,23),1.27,ochre,p)
    cap=spine(1)
    orb('Saya   /   end',g,cap,(20.,14.9,11.116),brass,36,21,curveframe(1),par=p)
    mouth=joint('Koiguchi   /   mouth',g,O,curveframe(.0),p)
    orb('Saya   /   interior',g,(0,0,1),(19.831,11.87,1.711),nightsteel,37,13,par=mouth)
    for index,t in enumerate((.211,.576)):
        for s in both:
            w0=t+s*.017
            for j in range(2):
                def binding(u):
                    tc=w0+(j-.5)*.0091+.0016*sin(tau*u+index*.57)
                    return field(u*tau,tc,3.017+.581*j)
                braid('Saya   /   cords',g,p,binding,3.4,redrope,loop=True,pitch=5.201)
            q=field(pi*.527 if not relics else -.5*pi,w0,3)
            a=joint('Saya   /   小穗',g,q,rz(0)@ry(-pi*.49 if not relics else pi*.5),p)
            braid('Saya   /   tail',g,a,[(2,0,5),(1,1,-4),(0,-2,-11),(2,0,-19)],2.91,redrope)
            fringe('Saya   /   tassel',g,a,V((2,0,-17)),43.,9.166,redrope,drift=X*3*s,count=46)
    return p
nightsteel=mat('Saya   /   dark lining',0x0e090b,.673)
