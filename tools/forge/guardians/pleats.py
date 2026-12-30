"""Cloth around a bent leg and distressed selvages."""
from finish import *
def rag(u,roll=0,seed=0):
    a=roll+seed*3.742+u*tau
    return (.318*sin(9*a+1.6*sin(3.1*a))+.235*sin(a*18+sin(9*a))+
            .173*cos(42*a+sin(23*a))+.087*sin(96*a+2.1*cos(a*41))+
            .062*cos(197*a)+.225*(1-sin(a*25))**4/16+.13*sin(67*a)**7)
def fringe_edge(name,g,p,fn,vec,mt,seed=17,count=216,long=23):
    rng=Random(seed)
    l=LineSet(name,g,mt,res=0,par=p)
    for j in range(count):
        s=rng.random()
        d=ev(vec,s)
        a=fn(s)
        tangent=unit(fn(clamp(s+.005))-fn(clamp(s-.005)),X)
        h=long*rng.random()**1.57
        dt=rng.uniform(-.33,.33)
        path=[a-d*rng.uniform(.2,2.5),a+tangent*dt,a+d*(h*.55)+tangent*dt*h*.68,a+d*h+tangent*dt*h*.86+X*rng.uniform(-1.4,1.4)]
        l.add(path,lambda v:(1-.95*v)*(.246+.747*rng.random()),rng.randrange(len(mt)))
    return l.o
def gathers(g,p,s,hip,knee,ankle,mt=lining,size=1,fold=.774,mode='armor',warp=None):
    # Parameters progress upward in a transported frame through the knee.
    hip,knee,ankle=V(hip),V(knee),V(ankle)
    d=unit(knee-ankle);t=unit(hip-knee)
    a=knee-d*min(191*size,(knee-ankle).length*.429)
    guide=[a,a+d*34*size,knee-d*76*size,knee,knee+t*142*size,knee.lerp(hip,.637),hip,hip+Z*(69*size)]
    if mode=='shinobi':
        a=knee-d*min(164*size,(knee-ankle).length*.435)
        guide=[a,a+d*29*size,knee-d*67*size,knee-d*11+t*11,knee+t*132*size,knee.lerp(hip,.695),hip,hip+Z*(57*size)]
    if mode=='thunder':
        a=knee-d*min(93*size,(knee-ankle).length*.255)
        guide=[a,a+d*21*size,knee-d*38*size,knee,knee+t*121*size,knee.lerp(hip,.73),hip,hip+Z*(61*size)]
    screen=transport(smooth(guide,124),X)
    A=np.array(screen)
    nr=124
    if mode=='shinobi':
        profile=[(0,63),(.036,94),(.094,127),(.196,144),(.302,146),(.531,138),(.755,114),(.911,102),(1,75)]
    elif mode=='tengu':
        profile=[(0,68),(.036,99),(.109,133),(.226,156),(.324,166),(.493,143),(.74,107),(.88,105),(1,89)]
    elif mode=='thunder':
        profile=[(0,78),(.04,98),(.113,135),(.212,151),(.32,156),(.51,159),(.74,166),(.89,162),(1,151)]
    elif mode=='sumo':
        profile=[(0,69),(.041,103),(.116,148),(.217,169),(.333,164),(.52,157),(.74,142),(.89,134),(1,120)]
    else:
        profile=[(0,77),(.046,106),(.117,141),(.216,156),(.333,159),(.531,155),(.728,128),(.9,121),(1,102)]
    def P(q,v,offset=0):
        i=clamp(round(v*nr),0,nr)
        x,y,z=screen[i]
        b=V(spline(guide,v))
        yaw=sin(5.62*v+q*1.23+s)*.165+v*.38*s
        r=hermite(v,profile)
        # Accordion crests fan out as the leg bends, with short compression folds.
        bend=clamp((1-d.dot(t))*1.721)
        inner=(.43+.57*cos(q-2.8))**2
        u=q+yaw*.771
        ao=10*u+.61*sin(q*5-13*v)+.18*cos(8*q+3*v)+.27*sin(5*v+q*3)
        flutes=sin(ao)*.619+sin(ao*2.0+.863)*.311+.32*sin(q*6-8*v)+.193*sin(q*22+9*v)
        bias=(39.61*v+sin(q*2+v*4)*1.871+2.617*cos(q*3+v*7))
        foldline=(sin(bias)+.527*sin(2*bias+2.71))*(.371+.737*gauss((v-.214)/.188)+bend*inner)
        r+=fold*ramp(0,.15,v)*((16.1*flutes+7.11*foldline)*(1-.45*gauss((v-.952)/.2))+2.8*sin(27*q-v*29))
        r+=7*cos(5*v+q*2)
        if mode=='thunder':
            r+=9.14*sin(20*v+2.21*sin(q*3.))*(1-v)+6.226*gauss((v-.183-.026*cos(2*q))/.016)
        if mode=='shinobi':
            # Long paired tucks and diagonal stress folds under the knee.
            ridge=(.5+.5*cos(8*u+.68*sin(q*3+v*6)))**3
            r+=(-13.87*ridge+6.84*sin(4*q+v*6))*ramp(0,.17,v)
            r+=7.6*sin(v*44+2.5*sin(q*3.2+v*4)+cos(7*q))*gauss((v-.143)/.102)
        r*=size
        # Thigh roots taper into the pelvis, never invert inside the bent knee.
        direction=x*sin(q)-y*cos(q)
        r+=offset
        r*=1-.085*bend*gauss((v-.396)/.167)*inner
        out=b+direction*r+z*(size*ramp(.3,.042,v)*(-12.8*sin(q*5+1.43*v)-6.26*cos(q*9+v*3)))
        return warp(out,v) if warp else out
    def paint(u,v,q):
        k=(.485+.51*ramp(0,.237,v))*(.86+.151*sin(15*u*tau+v*6)+.063*cos(7*u*tau-.7*v))
        return (k,k*.965,k)
    shell('Hakama   /   pleats'+side(s),g,P,138 if not fast else 98,nr,mt,p,paint=paint,n=1,thick=1.47)
    return P
