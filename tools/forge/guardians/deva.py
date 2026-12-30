"""Raijin's snarl. The brows, lids, malar pads, cheek folds and split chin
are formed in one continuous surface. Lips and teeth have separate cages.
"""
from finish import *
from anatomy import living,control
skin=living('Deva   /   celadon',0x586456,.462,True,.068)
def weathered():
    m=skin
    dermis=bs(m).inputs['Base Color'].links[0].from_socket
    normal=bs(m).inputs['Normal'].links[0].from_socket
    co=texcoord(m,x=-2186,y=1327)
    a=noise(m,172,4,coord=co,x=-1913,y=1416,rough=.661,distort=.417)
    n=noise(m,783,3,coord=co,x=-1836,y=1127,rough=.644)
    tone=curve(m,a,[(.194,.327),(.336,.591),(.427,.937),(.679,1.35),(.871,1.41)],-1258,1284)
    pores=curve(m,n,[(.371,.109),(.526,.051),(.652,.229),(.774,.439)],-1278,966)
    t=mixers(m,dermis,tone,.781,-986,1115,'MULTIPLY')
    put(m,'Base Color',mixers(m,t,rgba(0x2c241e),pores,-381,984))
    f=relief(m,a,.47,.314,-536,-916,normal)
    relief(m,pores,.571,.136,-121,-1172,f)
    put(m,'Coat Weight',.118);put(m,'Coat Roughness',.247)
weathered()
warm=living('Deva   /   flushed ear',0x756557,.438,False,.08)
pale=living('Deva   /   lip',0x695148,.425,False,.11)
dark=living('Deva   /   folds',0x41392e,.516,False,.086)
ivory=forge('Deva   /   worn tusks',0xe3cdaa,.393,.031,wear=.135,under=0x895c39,vert=True,scale=89,depth=.095,flow=(1,1,.347))
enamel=forge('Deva   /   aged teeth',0xbe9c78,.437,.031,wear=.152,under=0xffe1b7,scale=115,coat=.229,depth=.074)
gums=living('Deva   /   gums',0x582522,.326,False,.161)
# Sections measured from the line of the eyes.
facekeys=[
 (-172,3,-74,-45),(-167,37,-126,-2),(-159,63,-137,42),
 (-145,96,-139,63),(-124,113,-132,88),(-104,122,-133,109),
 (-79,124,-135,127),(-47,127,-133,136),(-21,128,-130,137),
 (0,127,-132,144),(31,128,-136,145),(72,129,-134,138),
 (99,116,-127,116),(129,109,-104,93),(152,79,-61,62),(176,3,-10,1)]
g=gauss
def ga(x,y,xx,yy,s,t):
    return g((x-xx)/s)*g((y-yy)/t)
def detail(x,z):
    a=abs(x);s=sgn(x)
    # brow, glabella, orbital pad
    brow=z-20-.398*(a-39)-s*.968
    eye=z-.273*(a-46)-s*.966
    socket=g(((a-45)/29)**2)*g(eye/16.6)
    ridge=g(((a-43)/42)**2)*g(brow/15.77)
    inner=ga(a,z,18,15,14,18)
    brow_crease=g(((a-32)/32)**2)*g((brow-19)/3.1)
    temple=ga(a,z,103,12,17,29)
    nasion=ga(a,z,0,-4,17,26)
    # Pronounced central frown and three soft compression creases
    yr=z-22
    frown=2.3*g(((a-.341*yr-13)/2.72))*g(yr/31)
    frown+=3.661*g(a/4.67)*g(yr/19)
    frown-=3.531*g((a-9)/5.83)*g((yr-7)/19)
    for j in range(3):
        u=z-(47+j*10+3.113*sin(.093*a)+a*.2)
        frown+=2.47*g((u+1.873)/1.971)*g(a/(52+j*4))
        frown-=1.43*g((u+5.6)/3.11)*g(a/(55+j*4))
    # Angled lower lid, tail crease and eye bag.
    lower=g(((a-45)/24)**2)
    lid=g((eye+13+.0026*(a-48)**2)/4.7)*lower
    line=g((eye+18.5)/2.119)*lower
    bag=ga(a,z,45,-19.8,31,8.1)
    sweepfold=0.
    for i in range(3):
        u=z+3+(a-76)*(.348-i*.281)+6.48*i
        sweepfold+=g(u/1.722)*g((a-83)/19.5)
    # Malar plane transitions into an exaggerated naso-labial muscle.
    cheek=ga(a,z,82,-34,32,24)
    pad=ga(a,z,67,-31,24,18.38)
    fold=a-34+(.742*min(0,z+29))
    smile=g((fold/5.)**1)*g(((z+59)/36)**2)
    fold2=g((fold-12.8)/12.77)*g((z+53)/32)
    crease=g((fold-20)/4.326)*g((z+67)/24)
    pit=ga(a,z,89,-55,23,24)
    outer=ga(a,z,96,-99,23,34)
    jowl=ga(a,z,65,-113,39,32)
    muzzle=ga(a,z,25,-61,34,19.674)
    muzzle2=ga(a,z,0,-64,36,17.3)
    philtrum=ga(a,z,1,-52,4.97,11.73)
    # One continuous nose including the shoulder of the ala and columella.
    bridge=ga(a,z,0,-10,15.4,25.51)
    ball=ga(a,z,0,-31,21.83,16.31)
    under=ga(a,z,0,-42,9.41,10.71)
    wing=ga(a,z,23.81,-36.11,12.831,9.883)
    cut=ga(a,z,16.97,-43.121,8.57,5.133)
    alar=ga(a,z,34.531,-36.711,3.67,10.44)
    bill=24.21*bridge+35.31*ball+17.31*under+28.67*wing-8.934*cut-2.317*alar
    # Mouth follows a compressed smile with a deep chin shelf.
    y0=z+84-.00155*a*a
    opening=g(((a-5)/54.9)**4)*g((y0/12.3)**2)
    corner=ga(a,z,66,-80,8,9.3)
    rut=g((z+111.873-.019*a-.00219*a*a)/5.417)*g((a/58)**2)
    chin=ga(a,z,26,-138,31.8,22)
    dimple=g(a/6.051)*g((z+146)/16)
    underside=g((z+155+.31*a)/5.)*g(((a-65)/33)**2)
    y=(14.31*socket-26.67*ridge-16.871*inner+4*brow_crease+9.14*temple-7.4*nasion+frown
       -5.176*lid+4.619*line-4.86*bag+2.51*sweepfold
       -23.97*cheek-9.147*pad+10.563*smile-11.23*fold2+4.177*crease+6.237*pit
       -9.91*outer-16.873*jowl-16.524*muzzle-6.331*muzzle2+1.762*philtrum
       -bill+15*opening+5.97*corner+9.036*rut-19.48*chin+8.194*dimple+5.81*underside)
    k=clamp(1-.963*socket-.627*smile-.853*opening-.689*corner-.438*rut-.323*sweepfold
       -.452*line-.341*crease-.134*brow_crease-.147*pit-.167*underside
       +.18*cheek+.231*ridge+.251*chin+.141*pad+.253*inner,.031,1.861)
    crimson=.511*cheek+.661*pad+.431*fold2+.322*bag+1.421*ball+.996*wing+.301*ridge+.563*muzzle2+.628*lid
    # Short wrinkle pairs anchored to the orbit, cheek crest and corner.
    wear=0
    for j in range(3):
        wave=z+25+a*.197-j*6.32-3.11*sin((a-37)*.096+.411*j)
        s1=ga(a,wave,84-3*j,-2.73,15.473,1.614)
        s2=ga(a,wave,84-3*j,-.4,18.39,1.731)
        fold0=a+.534*z-31.13-5.138*j+.719*sin(z*.229+tanh(x))
        s1+=ga(fold0,z,0,-86.42,1.54,10.3+3*j)
        s2+=ga(fold0,z,-2.71,-82.53,1.47,9.66+3*j)
        y+=s1*1.55-s2*.91
        wear+=.367*s1-.136*s2
        chisel=a+.726*min(0,z+70)-61.7-5.3*j+2.246*sin(.124*z-.54*j)
        f=ga(chisel,z,0,-106.7-3*j,1.77,12+3*j)
        y+=f*1.851-ga(chisel,z,3.131,-110,2.12,18)*1.04
        wear+=.29*f
    y+=.361*sin(.359*x+.711*sin(z*.348))*sin(z*.549)*ga(a,z,72,-66,37,67)
    k*=1.-min(.77,wear)
    k*=1-.417*ga(a,z,38,-127,53,23)-.366*ga(a,z,101,-78,22,42)
    tone=(k*(.937+.439*crimson),k*(1-.267*crimson),k*(1.063-.231*crimson))
    return y,tone
def plane(x,z):
    w,y,h=(hermite(z,facekeys,k) for k in (1,2,3))
    return (y+h)*.5-(h-y)*.5*max(.00012,1-(x/w)**2)**.436
def at(x,z,h=0):
    return V((x,plane(x,z)+detail(x,z)[0]-h,z))
def surface(p):
    g=C1+'/1.1   |   狮颊'
    pts=[];c=[];na=238 if fast else 306;nz=155 if fast else 195
    for j in range(nz+1):
        z=mix(-172,176,j/nz)
        w,y,f=(hermite(z,facekeys,k) for k in (1,2,3))
        for i in range(na):
            a=tau*(i/na-.5)
            x=w*sin(a)
            if cos(a)>0:
                off,dye=detail(x,z)
                y0=plane(x,z)+off*ramp(.017,.376,cos(a))
            else:
                y0=(y+f)*.5-cos(a)*(f-y)*.5
                dye=(.644,.696,.671)
            pts.append((x,y0,z));c.append(dye)
    mesh('Raijin   /   狮颊',g,pts,rectfaces(na,nz,True),skin,par=p,colors=c,n=1)
    # Draw the helix around a deep concha and fold the tip back below the horn.
    for s in both:
        def auricle(u,t):
            a=u*tau
            x=127+(27.1+14.52*ramp(0,1,-cos(a)))*sin(a)*t+16*t*t*ramp(0,1,-cos(a))
            z=-31-48.3*cos(a)*t+16.51*sin(a)*t
            rim=13.111*gauss((t-.852)/.117)+6.38*gauss((t-.515)/.119)*ramp(-.8,.3,sin(a))
            y=-19.29+.483*(x-117)-rim+3.76*cos(a)+17*(1-t)**1.51
            return V((x*s,y,z))
        def paint(u,v,q):
            k=.37+.624*ramp(.312,.931,v)
            return (1.244*k,.714*k,.697*k)
        grid('Raijin   /   helix',g,auricle,57,24,skin,wrap=True,n=1,paint=paint,par=p,thick=8.711,flip=s>0)
        hoop('Ear   /   hoop',g,V((124*s,-24,-81)),17.47,3.842,brass,M=front@ry(-s*.863),par=p)
        for i in range(3):
            pos=auricle(.127+i*.029,.85)
            orb('Ear   /   pin',g,pos,(3.66,5.41,3.66),bronze,14,9,par=p)
def nose(p):
    g=C1+'/1.2   |   鼻梁'
    for s in both:
        def nare(u,v):
            x=17+9.24*v*sin(u*tau)
            z=-43.14+4.311*v*cos(u*tau)+.117*(x-17)
            return at(x*s,z,1.61)
        grid('Nose   /   nostril',g,nare,32,14,void,wrap=True,par=p,thick=.862,n=1,flip=s<0)
        pipe('Nose   /   rim',g,samples(lambda t:nare(t,1),47,True),.721,dark,p,loop=True)
        orb('Nose   /   septum',g,at(s*18,-42,-2),(8,6.42,4.88),dark,17,12,par=p)
def eye(s,p):
    g=C1+'/1.3   |   雷瞳'
    # Each eyelid has its own lead-in at the nose. Iris partly eclipsed by the upper lid.
    def f(u,v,h=0):
        x=19.4+53.073*u
        a=arch(u)**.812
        z=.258*(x-46)+s*.712+(.621-1.574*u)
        z+=mix(-8.376,5.917,v)*a
        q=at(x*s,z)
        q.y-=4.39+h+9.472*a*arch(v)+6.344*a+2.157*(1-v)
        return q
    sclera=mat('Storm   /   bronze sclera',0x683d24,.213,glow=.234)
    grid('Lids   /   sclera',g,f,56,19,sclera,par=p,n=1,flip=s<0,thick=.71)
    for j in range(2):
        edge=lambda t:f(t,j,1.23)
        c=samples(edge,51)
        pipe('Lids   /   rim',g,c,lambda t:2.937*arch(t)**.48+.631,dark,p)
        def lower(u,v):
            a=edge(u)
            z=a.z+(2*j-1)*v*8.91
            x=a.x+s*1.41*arch(u)*v
            pt=a.lerp(at(x,z,-1),v)
            pt.y-=3.871*arch(v)*arch(u)
            return pt
        grid('Lids   /   flesh',g,lower,42,13,skin,par=p,n=1,flip=(s<0)==(j==1),
             paint=lambda u,v,q:(.72+.173*v,.493+.431*v,.468+.514*v))
    orange=mat('Storm   /   iris',0xff8b22,.196,glow=2.483)
    amber=mat('Storm   /   heliodor',0xffa72e,.239,glow=2.913)
    iris=LineSet('Storm   /   pupil fires',g,[amber,ember,glint,orange],par=p)
    def spot(a,b,h=0):
        x=43.114+8.317*a
        z=-.635+8.12*b
        u=(x-19.4)/53.073
        lo=f(u,0).z;hi=f(u,1).z
        return f(u,clamp((z-lo)/(hi-lo),.023,.98),h+.561)
    for j,(scale,mt) in enumerate([(1.095,ember),(.924,amber),(.359,void)]):
        def pupil(u,v):
            return spot(sin(u*tau)*scale*v,cos(u*tau)*scale*v,.491*j+.336*(1-v))
        grid('Eye   /   fire',g,pupil,47,8,mt,par=p,wrap=True,flip=s<0)
    for k in range(37):
        phi=k*tau/37
        iris.add(samples(lambda t:spot(sin(phi)*(.47+t*.376),cos(phi)*(.47+t*.376),.832),7),lambda t:.313*arch(t),k%4)
    orb('Eye   /   catch',g,spot(-s*.21,.271,2.074),(1.854,1.73,1.803),glint,18,9,par=p)


def snarl(p):
    g=C1+'/1.4   |   獠牙'
    def labial(x,q=0):
        a=abs(x)
        x0=max(.1,1-(x/68)**2)
        y=-158.73+(.006007*a*a)
        z=-81.146-.00106*a*a+.917*sin(x*.117)+.431*cos(x*.21)
        w=8.21*(x0**.571)+5.431*gauss((a-53)/11.87)
        return V((x,y,z+q*w))
    def throat(u,v):
        x=(2*u-1)*67.914
        return labial(x,(2*v-1)*.981)+Y*(6.083*arch(u)*arch(v)+.84)
    grid('Snarl   /   throat',g,throat,94,31,void,par=p,thick=6.871,n=1)
    for j in both:
        def lip(u,v):
            x=(2*u-1)*67.72
            a=abs(x)
            pads=6.637+3.883*gauss((a-17)/16)
            if j<0:pads+=8.481
            q=labial(x,j*(.896-.139*arch(u)))
            z=q.z+j*v*pads*(.29+.853*arch(u)**.541)
            b=at(x,z,-1.368)
            r=q.lerp(b,v**1.71)
            r.y-=(10.021-2.63*j+2.362*gauss(x/15))*arch(v)+1.231*gauss((v-.274)/.133)
            r.y+=.237*cos(1.31*x+sin(v*7.231))+.289*cos(.453*x+3.76*v)
            return r
        def dye(u,v,q):
            h=.294+.749*arch(v*.694)
            return h*(1.39-.44*v),h*(.449+.391*v),h*(.494+.417*v)
        grid('Snarl   /   '+('upper' if j>0 else 'lower'),g,lip,126,31,skin,par=p,n=1,flip=j<0,paint=dye,thick=1.4)
        pipe('Gum   /   lip',g,samples(lambda t:labial((t-.5)*92,j*.85)+Y*1.321,39),2.822,gums,p)
        for i in range(-4,4):
            r=Random(621+j*i)
            x=(i+.5)*9.841+r.uniform(-.621,.422)
            if j<0:x+=1.23
            length=(12.873 if j>0 else 6.219)-abs(i)*.337+r.uniform(-1.611,1.773)
            center=labial(x,.852*j)-Z*j*(length*.334)+Y*4.379
            M=rz(.0087*x+r.uniform(-.061,.088))@ry(r.uniform(-.186,.235))@rx(.141*j)
            def tooth(a,t):
                w=(.887+.117*arch(t))*(1-.285*abs(2*t-1)**6)
                q=V((pwr(sin(a),.61)*(4.584+1.021*gauss(x/17.)-.114*(i%2))*w,-pwr(cos(a),.72)*4.441*w,(t-.5)*length))
                return center+M@q
            shell('Snarl   /   tooth',g,tooth,17,8,enamel,p,n=1,thick=1.764)
    for s in both:
        v=[V((s*38,-139,-100.8)),V((s*46.4,-152.21,-94.31)),V((s*56.4,-155.37,-82.77)),
            V((s*62,-156.4,-71.2)),V((s*65.13,-156.14,-60.47))]
        def ward(t):
            w=hermite(t,[(0,5.67),(.198,9.57),(.47,8.73),(.71,5.417),(1,.271)])
            return w,w*.817
        def color(a,t,k):
            root=ramp(.042,.571,t)
            v=.261+.789*root+.041*sin(a*17+.153*cos(t*9))
            return v,v**1.28,v**1.61
        sweep('Fang   /   ivory'+side(s),g,v,ward,ivory,p,normal=X,n=41,k=38,sub=1,
           rel=lambda a,t:1+.021*cos(a*7-t*.416)+.018*sin(21*t+sin(a*3)),paint=color)
        pipe('Fang   /   root'+side(s),g,smooth([(37*s,-150,-104),(48*s,-149,-104),(60*s,-140,-100),(68*s,-130,-89)],21),
            lambda t:4.217*arch(t),dark,p)
def face(p):
    surface(p)
    nose(p)
    for s in both:eye(s,p)
    snarl(p)
    phase('Snarl')
