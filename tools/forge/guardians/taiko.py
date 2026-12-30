"""Seven taiko. The two crowned membranes on each barrel carry inlaid
three-comma crests. Every stud, stake, hoop, seam and binding is editable."""
from finish import *
from bindings import braid
from metalwork import mon,lugs,collar
chestnut=forge('Dō   /   damp chestnut',0x8a2620,.393,.266,wear=.456,under=0xd78049,scale=67,coat=.216,flow=(1.3,1.7,.24))
stave=forge('Stave   /   lacquered edge',0x59201c,.456,.284,coat=.337,wear=.614,under=0x9f7946,flow=(3,1,.331))
taikored=forge('Miya   /   carved vermilion',0x941b16,.352,.493,coat=.281,wear=.67,under=0x9b714e)
hammered=forge('Suzu   /   antique gold',0xdca762,.322,.937,wear=.336,under=0x865422,burn=0x496455,scale=108)
hide=forge('Taiko   /   warm parchment',0xc8a778,.754,.069,vert=True,scale=67,depth=.308,wear=.32,under=0x653b22,coat=.036)
sumi=forge('Taiko   /   brushed sumi',0x191720,.642,.083,wear=.26,under=0x715346,coat=.049,depth=.28,scale=61)
rimdark=forge('Taiko   /   blackened copper',0x412620,.442,.623,coat=.18,wear=.471,under=0x785432)
radius=1004
def pointed(g,p,d=1,r=117,angle=0):
    """Knot consists of a rounded head seamlessly joined to an acute tail."""
    data=Batch('Mitsudomoe   |   三巴',g,sumi,p)
    for i in range(3):
        phi=i*tau/3+angle
        def project(x,y,elev=.732):
            rr=x*x+y*y
            return rz(phi)@V((r*x,r*y,d*(130.11+6.77*(1-rr*(r/153)**2)+elev)))
        def disk(u,v):
            f=v*tau
            return project(.409*u*sin(f),.591+.409*u*cos(f))
        def comet(u,v):
            ang=(.518*v)*pi
            out=V((sin(ang),cos(ang)))
            back=spline([V((.303,.576)),V((.534,.548)),V((.759,.439)),V((.929,.238)),V((.9984,-.0565))],v)
            a=back.lerp(out,u)
            return project(a.x,a.y,.664)
        data.grid(disk,11,55,close=True,flip=d>0)
        data.grid(comet,13,33,flip=d>0)
    data.finish(thick=.471)
def drum(parent,i,where,turn=0.,M=I):
    g=C8+'/8.2   |   雷鼓'
    p=joint('Miya daiko   %02d   /   雷鼓'%i,g,where,M@rz(turn),parent,42)
    # The lacquer is split into staves underneath the leather.
    def radius(z):
        return 166.2+29.03*(1-(z/129.)**2)+3.67*gauss((abs(z)-112)/8)
    shell('Taiko   /   桶',g,lambda a,v:radial(a)*radius(mix(-128,128,v))+Z*mix(-128,128,v),96,26,rimdark,p,thick=8.11)
    slats=Batch('Taiko   /   carved ribs',g,[chestnut,taikored,stave],p)
    n=26
    for k in range(n):
        def cut(u,v):
            z=mix(-122,122,v)
            a=(k+.031+.941*u)*tau/n
            return radial(a)*(radius(z)+2.16+.911*arch(u))+Z*z
        slats.grid(cut,5,17,1 if k%5==0 else 0)
    slats.finish(thick=3.631,bev=1.556,rim=stave)
    rng=Random(924+i)
    lines=LineSet('Rope   /   stitches',g,[bronze,gold,iron,stave,rimdark],par=p,res=1)
    nails=Batch('Tacks   /   鼓钉',g,[brass,hammered,bronze],p)
    for s in both:
        mf=rx(pi if s<0 else 0)
        for distance,r in [(66,7.331),(73,2.929),(53,2.471),(88,3.731)]:
            hoop('Taiko   /   tension band',g,Z*s*distance,radius(distance)+3.76,r,stave if distance in (66,88) else brass,M=mf,par=p,nu=97,nv=7)
        barrel('Ko   /   Hide seat',g,O,[(88,185),(91,188),(102,189),(124,182),(138,174),(138,165),(131,158)],rimdark,p,M=mf,seg=98,bev=1.78)
        for h,r,w,mt in [(92,187,3.75,bronze),(115,182,3.126,stave),(135,169,3.7,hammered),(131,155,4.267,brass)]:
            hoop('Taiko   /   edge',g,Z*s*h,r,w,mt,par=p,nu=96,nv=8)
        for j in range(28):
            a=j*tau/28
            n=radial(a)
            q=V((n.x,n.y,.812*s)).normalized()
            nails.bead(n*177.61+Z*s*127.4,(10.98,10.98,10.327),0 if j%5!=0 else 1,k=15,h=10)
            nails.bead(n*164.42+Z*s*138.62,(3.88,3.87,1.52),2,k=11,h=7)
            nails.bead(n*191.66+Z*s*87.11,3.717,1,k=8,h=6)
        def skin(u,v):
            v=max(.0001,v)
            c=radial(u*tau)
            off=sin(u*tau*28+.175)*gauss((v-.998)/.061)*.746
            return c*(v*160)+Z*s*(130.11+6.77*(1-(v*160/153)**2)+off)
        def stain(u,v,q):
            t=(1-.567*v**2.871)*(1+.135*cos(u*tau*16+v*3))+.043*sin(6.334*u*tau+13*v)
            return (t,t**1.118,t**1.248)
        grid('Taiko   /   鼓皮',g,skin,151,44,hide,wrap=True,flip=s>0,par=p,thick=1.123,paint=stain)
        pointed(g,p,d=s,r=116.81,angle=.073*sin(i))
        # A fine dark line anchors the parchment in the groove.
        ringlines(lines,lambda t:skin(t,.977),1.841,0,96)
        ringlines(lines,lambda t:skin(t,.929),.631,4,96)
        for j in range(12):
            a=j*tau/12
            ringlines(lines,lambda t:skin(a/tau+t/236.,.974+.012*sin(t*tau))+.83*s*Z,.911,0,15)
    nails.finish()
    for j in range(6):
        a=tau*(j+.5)/6
        for k in (-1,1):
            def bound(t):
                z=mix(-126,126,t)
                return radial(a+.021*k)*(radius(z)+11.9)+Z*z
            braid('Taiko   /   rawhide',g,p,bound,6.787,hemp,pitch=4.69,thread=False)
        for s in both:
            q=radial(a)
            x=Z.cross(q)
            mid=q*178+Z*(s*136)
            pipe('Taiko   /   loop',g,[mid+q*2+x*9-Z*s*23,mid+q*9+x*5,mid+Z*s*7,mid+q*4-x*5,mid+q*2-x*9-Z*s*23],4.527,hemp[1],p,n=21)
    return p
def make(center,M=I):
    g=C8+'/8.1   |   烈轮'
    a=joint('Thunder   /   七曜轮',g,center,M@front,CONTROL,248)
    hoop('Taiko   /   red wheel',g,O,radius,32.11,taikored,nu=192,nv=22,par=a)
    def pt(t,r=radius):return V((sin(t),cos(t),0))*r
    for m in (-1,1):
        hoop('Taiko   /   gilded line',g,Z*(m*28.47),radius+13.5,2.1,bronze,par=a,nu=189,nv=7)
    # Seven barrel centres cover 198 degrees. Struts tie them to the inner arc.
    pipe('Taiko   /   second arc',g,samples(lambda f:pt((f-.5)*3.526,radius-127)-Z*32,129),12.49,taikored,a)
    dt=radians(33.0)
    for j in range(-3,4):
        x=dt*j;v=pt(x)
        rot=rz(-x)@rx(-.174)@rz(x)@rx(-.133)
        if relics:rot=rx(-.317)
        drum(a,j+4,v+Z*69,M=rot)
    for j in range(-3,3):
        t=(j+.5)*dt
        x=pt(t,1);y=V((x.y,-x.x,0));c=x*radius
        dowel('Shackle   /   brace',g,c,c-x*131-Z*32,14.77,taikored,a)
        collar('Shackle   /   rim',g,c-y*38,c+y*38,43.17,a,brass,gold,True)
        mon('Shackle   /   bolt',g,c+Z*43,17.41,a,M=I,petals=6,detail=False)
        collar('Shackle   /   sub',g,c-x*143-Z*32,c-x*117-Z*32,17.637,a,bronze,brass)
    for j in range(5):
        t=pi+(j-2)*.48
        x=pt(t,1);y=V((x.y,-x.x,0))
        c=x*radius
        collar('Shackle   /   lower',g,c-y*58,c+y*58,42.17,a,hammered,gold,True)
        mon('Shackle   /   boss',g,c+Z*42,22.33,a,M=I,petals=6,detail=False)
    phase('Seven drums')
    return a
