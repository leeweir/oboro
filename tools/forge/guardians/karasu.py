"""Paired lacquer brow and forged mask, fitted to a human jaw."""
from finish import *
from anatomy import jaw,male
raven=forge('Karasu   /   blue lacquer',0x252531,.328,.476,wear=.17,under=0x705243,coat=.34,depth=.071,scale=126,vert=True)
verm=forge('Suzaku   /   crimson lacquer',0xb11f1b,.342,.317,wear=.28,under=0xf4bd75,coat=.221,depth=.051)
beak=forge('Karasu   /   patinated bill',0xa77347,.318,.826,wear=.445,under=0xffd295,coat=.244,scale=133,depth=.072,vert=True,flow=(1.01,.37,.857))
ridge=forge('Karasu   /   burnished gold',0xd9a364,.267,.823,wear=.423,under=0xf3dba7,coat=.21,scale=167,depth=.056)
flame=mat('Kogane   /   eye',0xffbe34,.221,glow=4.42)
def height(x,z):
    a=abs(x)
    crop=gauss(((a-38)/24)**2)
    socket=gauss((z-2.6-.447*(a-38))/15.3)*crop
    zig=gauss((z-24-.631*(a-38))/18)*gauss(((a-38)/38)**2)
    brow=gauss((z-18-.751*(a-38))/5)*gauss(((a-38)/31)**2)
    channel=gauss((z-20-1.27*(a-21))/4.6)*gauss(((a-26)/18)**2)
    cheek=gauss(((a-54)/21)**2)*gauss((z+24-.279*(a-54))/15)
    sunken=gauss((a-52)/18)*gauss((z+47-.26*(a-51))/11)
    lip=gauss(((a-30)/37)**2)*gauss((z+76-.27*(a-30))/7)
    d=13*socket-7.49*zig-3.02*brow+2.96*channel-9*cheek+5*sunken-3*lip
    d+=1.533*gauss((a-8.37)/3)*gauss((z-24)/26)
    d-=6.818*gauss(a/9.6)*gauss((z-7)/35)
    d-=7*gauss(a/18)*gauss((z-33)/37)
    y=(-119+9.45*ramp(13,87,z)+13*ramp(-36,-98,z))*max(0.,1-(a/90.6)**2)**.447
    return y+d,.912-.856*socket-.481*sunken-.29*channel+.243*cheek+.251*zig
def pos(x,z,h=0):
    return V((x,height(x,z)[0]-h,z))
def panel(u,v):
    q=(u*2-1)*1.388
    base=-87+35*abs(sin(q))**4.7
    crown=92-45*abs(sin(q))**8.41+13.12*gauss((abs(q)-.71)/.321)
    z=mix(base,crown,v)
    w=90.03-16.84*ramp(-21,-96,z)-1.61*ramp(44,91,z)
    x=w*sin(q)
    pt=pos(x,z)
    pt.y+=ramp(.951,1.39,abs(q))*(14+23*ramp(-11,-74,z)+6*ramp(23,71,z))
    return pt
def mask(p):
    jaw(p)
    g=C1+'/1.1   |   乌面'
    def dye(u,v,q):
        k=max(.087,height(q.x,q.z)[1])
        return (k,k,k*1.071)
    grid('Karasu   /   面颊',g,panel,173,112,raven,thick=6.836,rim=iron,par=p,paint=dye,n=1)
    for j in range(2):
        pipe('Karasu   /   honed seam',g,samples(lambda t:panel(t,j),97),1.51,iron,p)
    for s in both:
        pipe('Karasu   /   hinge',g,samples(lambda t:panel((s+1)/2,t),22),2.21,gun,p)
        braidline=[(s*86,-31,32),(s*82,0,37),(s*65,64,31),(s*37,99,27),(0,108,23)]
        from bindings import braid
        braid('Karasu   /   hair tie',g,p,braidline,6.44,wax)
        for v in (.221,.802):
            a=panel((s+1)/2,v)
            orb('Pin',g,a,(4.96,3.71,3.71),brass,18,12,par=p)
        eye(s,g,p)
        upper=[(8,3),(16,13),(34,29),(58,44),(71.371,64),(75.84,78)]
        for j,(h,w,m) in enumerate([(1.48,1.21,black),(10.82,1.,verm)]):
            def stroke(t):
                x,z=spline([V(a) for a in upper],t)
                return pos(x*s,z,h+(4.17*ramp(.651,.964,t) if j else 0))
            def radius(t):
                width=fit([(0,.151),(.19,7.21),(.421,10.76),(.697,11.26),(.896,6.001),(1,.168)])(t)*w
                return (width*.863,width)
            sweep('Brow   /   '+('ground' if not j else '朱雀'),g,stroke,radius,m,p,n=64,k=19,normal=-Y,sub=1)
            if j:
                pipe('Raised brow',g,samples(lambda t:stroke(t)+V((s,-7.931,-.631))*arch(t)**.611,49),lambda t:1.817*arch(t),red,p)
    bill(p)
def eye(s,g,p):
    # A tilted almond. The iris, pupil and edges all follow the same curved bed.
    def bead(u,v,d=0):
        x=12.21+52.125*u
        z0=4.04+(x-38.21)*.441
        z=z0+(v*2-1)*(9.42*arch(u)**.706+.016)-2.27*arch(u)**.746
        return pos(x*s,z,1.173+d+3.638*arch(v)*arch(u))
    grid('Karasu   /   eye socket',g,bead,52,21,void,par=p,flip=s<0,thick=.357,n=1)
    for j in range(2):
        pipe('Karasu   /   eye ledge',g,samples(lambda t:bead(t,j,.75),42),lambda t:2.27*arch(t)**.51+1.477,iron if j==0 else black,p)
    def disk(i):
        def r(u,v):
            a=u*tau
            rad=v if i!=1 else .846+.154*v
            b=[10.47,10.63,5.271,1.87][i]
            x=[36.19,36.19,36.19,32.471][i]+b*rad*cos(a)
            z=[4.09,4.09,4.09,6.816][i]+b*rad*sin(a)
            f=(x-12.21)/52.125
            lo=bead(f,0).z;hi=bead(f,1).z
            t=clamp((z-lo)/(hi-lo),.031,.97)
            return bead(f,t,1+i*.52+.733*(1-v*v))
        grid('Karasu   /   iris',g,r,56,14,[flame,ember,void,glint][i],wrap=True,par=p,flip=s>0)
    for j in range(4):disk(j)
    def lip(t):
        return bead(t,.077,.12)
    pipe('Karasu   /   rim of gold',g,samples(lip,44),lambda t:.637*arch(t),bronze,p)
def bill(p):
    g=C1+'/1.2   |   喙'
    # Rows from the cheek and bridge to the needle point. Key values specify
    # depth, half-width, crown, opening and a second hooked lower mandible.
    keys=[(0,-78,61,-17,-50,-74),(.11,-103,52,-11,-43,-74),(.24,-127,37,-6,-48,-76),
          (.38,-154,31,-18,-56,-77),(.54,-185,25,-34,-71,-89),
          (.72,-216,18,-62,-95,-108),(.866,-239,11,-97,-121,-132),(.946,-249,5,-127,-144,-149),(1,-254,.131,-164.2,-165,-165)]
    def form(a,v,lower=False):
        x=2*a-1
        y,w,top,gap,end=[hermite(v,keys,i) for i in range(1,6)]
        if lower:
            z=end+(gap-end)*(1-(1-x*x)**.843)-3.631*(1-v**5)
            x*=.976
            y+=1.8*(1-v**5)
        else:
            z=gap+(top-gap)*(1-abs(x)**1.392)**.694
        f=abs(x)
        y-=4.614*gauss(x/.14)*arch(v)
        y+=3.6*f**2
        return V((w*x,y,z))
    def tint_bill(u,v,q):
        a=abs(u*2-1)
        k=.631+.296*gauss((a-.51)/.36)+.321*gauss(a/.18)-.459*ramp(.74,1,a)+.324*arch(v)
        return (k,k,k)
    grid('Beak   /   bronze',g,form,77,84,beak,par=p,n=1,thick=2.76,flip=True,rim=bronze,paint=tint_bill)
    grid('Beak   /   jaw',g,lambda u,v:form(u,v,True),62,77,bronze,par=p,n=1,thick=1.931,rim=gold)
    for s in both:
        i=(s+1)/2
        def edge(t):
            return form(i,t)
        def contour(t):
            a=edge(t)
            return a.lerp(form(i,t,True),.46)-V((s,0,1))*(1.78*(1-t**8))
        pipe('Beak   /   cut',g,samples(contour,52),lambda t:(3.39-1.842*t)*(1-t**6),void,p)
        pipe('Beak   /   thin gilt',g,samples(edge,53),lambda t:1.684*(1-t**6),ridge,p)
        def nose(u,v):
            a=tau*u
            return form(.5+s*(.347+.025*v*sin(a)),.297+v*.045*cos(a))+V((s*.961,-.62,1.137))
        grid('Beak   /   nostril',g,nose,24,5,void,par=p,wrap=True,thick=.47)
        pipe('Beak   /   rolled nare',g,samples(lambda t:nose(t,1),36,True),1.047,brass,p,loop=True)
        for i in range(3):
            path=[form(.5+s*(.29+i*.073),t)+V((s*.158,-.171,.19)) for t in np.linspace(.218+i*.029,.966-i*.027,56)]
            pipe('Beak   /   chased line',g,path,lambda t:.292*arch(t)**.49,gold if i==1 else bronze,p)
    pipe('Tomium   /   polished crown',g,samples(lambda t:form(.5,t),65),lambda t:1.34*arch(t)**.52,ridge,p)
    sweep('Beak   /   polished tip',g,[(0,-249,-146),(0,-251,-155),(0,-253.1,-162.5),(0,-253.31,-166.67)],lambda t:5.31*(1-t**1.4)+.17,brass,p,n=19,k=16,sub=1)
    pipe('Tomium   /   shadow',g,[V((0,-106,-44)),V((0,-153,-51)),V((0,-209,-86)),V((0,-239,-121)),V((0,-252,-159))],
         lambda t:30.5*(1-t**1.131)+.214,void,p,n=54)

def crest(p):
    from plumage import feather,groupstrands
    from bindings import braid
    g=C2+'/2.1   |   头襟'
    a=joint('Tokin   |   八角冠',g,(0,-86,89),rx(.373),p)
    # Faceted relic cap of a yamabushi, the central seam points toward the beak.
    lacquer=forge('Kikuzato   /   ribbed iron',0x23212a,.435,.45,wear=.189,under=0x938377,coat=.081)
    rings=[(-15,41),(-9,48),(1,49),(30,46),(43,26),(47,21)]
    V0=8;points=[]
    for z,r in rings:
        for i in range(V0):
            t=i/V0*tau
            points.append(radial(t)*r+Z*(z-(11.7 if z<=1 else 4.8)*cos(t*2)))
    f=rectfaces(V0,len(rings)-1,True)+[tuple(reversed(range(8))),tuple(range(40,48))]
    mesh('Tokin   /   folding crown',g,points,f,lacquer,shade=False,bev=1.183,par=a)
    for j in range(8):
        pipe('Tokin   /   bound fold',g,[points[k*8+j] for k in range(len(rings))],1.295,iron,a)
    for k in (1,2,3,5):
        pipe('Tokin   /   border',g,points[k*8:k*8+8],1.881 if k==1 else 1.21,black if k==1 else gun,a,loop=True)
    orb('Tokin   /   socket',g,Z*45,(19,19,5),gun,22,9,par=a)
    l=groupstrands(g,a)
    fj=forge('Qidan   /   dyed red feathers',0xad231b,.418,.176,wear=.131,scale=112,vert=True)
    for j in (-1,0,1):
        path=[V((j*10,0,39)),V((j*17,-7,74)),V((j*28,-22,108)),V((j*41,-32,153)) if j else V((0,-42,183))]
        feather('Tokin   /   three plumes',g,a,path,13.21 if j else 15.78,normal=rx(-.226)@-Y,
                style=0,ms=fj,point=.653,seed=4453+j,twist=.471*j,split=.549,arrow=.55,detail=2.,lines=l)
        pipe('Tokin   /   quill',g,arc(path,35),lambda t:2.34*(1-t**1.47),darkred,a)
        for s in both:
            collar=V((j*12,0,46))
            hoop('Tokin   /   ferrule',g,collar+Z*s*1.36,4.861,.911,bronze,par=a)
