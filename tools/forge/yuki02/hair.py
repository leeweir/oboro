"""Silver groom. Editable sculpt curves over shaped, opaque locks.
The half-up style, temple locks, fringe and trailing layers are separate groups.
"""
from studio import *
from surfaces import *
H='03  |  Silver • 銀髪'
quality=float(param('density',1))
def shaders():
    m=mat('Smoke silver   |   locks',0x9fa0b6,.38,vert=True,sheen=.28)
    uv=texcoord(m,'UV',-1620,45)
    v=node(m,'ShaderNodeVectorMath',-1340,45);v.operation='MULTIPLY'
    wire(m,uv,v.inputs[0]);wire(m,(65,1.7,1),v.inputs[1])
    streak=noise(m,2.4,2,coord=v.outputs[0],rough=.58,distort=.07)
    r=remap(m,streak,[(.28,0x474454),(.55,0xacabb8),(.78,0xfdf7f5)],-590,30)
    put(m,'Base Color',mixers(m,tintnode(m,x=-649,y=380),r,.52,blend='MULTIPLY'))
    relief(m,streak,.28,.29)
    put(m,'Anisotropic',.53);put(m,'Anisotropic Rotation',.25)
    f=mat('Smoke silver   |   filaments',0xc5c3d1,.327,sheen=.33)
    nd=node(f,'ShaderNodeBsdfHairPrincipled',112,542,'Silk reflections')
    nd.parametrization='COLOR'
    nd.inputs['Roughness'].default_value=.374
    nd.inputs['Radial Roughness'].default_value=.52
    nd.inputs['Random Roughness'].default_value=.23
    info=node(f,'ShaderNodeHairInfo',-1090,445)
    haircolor=remap(f,info.outputs['Random'],[(0,0x4d4755),(.24,0x8d8998),(.59,0xbab8c4),(.9,0xe2e1ea),(1,0xfffaf6)],-745,540)
    root=remap(f,info.outputs['Intercept'],[(0,0x736d81),(.2,0xdadce1),(.94,0xffffff)],-703,275)
    w=mixers(f,haircolor,root,.61,x=-311,y=457,blend='MULTIPLY')
    wire(f,w,nd.inputs['Color'])
    put(f,'Base Color',w)
    # Blend a soft diffuse lobe for visibility in the shade of the sleeves.
    sel=node(f,'ShaderNodeMixShader',516,555)
    sel.inputs[0].default_value=.27
    wire(f,nd.outputs[0],sel.inputs[1]);wire(f,bs(f).outputs[0],sel.inputs[2])
    out=f.node_tree.nodes.get('Material Output');out.location=(782,460)
    wire(f,sel.outputs[0],out.inputs[0])
    return m,f

def fibers(name,g,paths,radii,material,par):
    n,k=paths.shape[:2]
    if not n:return
    h=bpy.data.hair_curves.new(name)
    h.add_curves([k]*n)
    h.position_data.foreach_set('vector',np.ascontiguousarray(paths*L,dtype='f').ravel())
    att=h.attributes.new('radius',type='FLOAT',domain='POINT')
    att.data.foreach_set('value',np.ascontiguousarray(radii*L,dtype='f').ravel())
    h.set_types(type='CATMULL_ROM')
    h.materials.append(material)
    return parent(link(h,name,g),par)
def interp(field,p):
    """Catmull-Rom, rows=guide index, columns=distance along the lock."""
    i=np.floor(p).astype(int);u=(p-i)[:,:,None]
    j=np.arange(p.shape[1])
    a,b,c,d=(field[np.clip(i+k,0,len(field)-1),j] for k in (-1,0,1,2))
    return cat(a,b,c,d,u)
class Salon:
    def __init__(self,par=None):
        self.par=par
        self.locks,self.fine=shaders()
        self.seed=1637
    def layer(self,g,name,fn,normal,*,width=48,density=6,n=24,m=45,k=28,loft=1,shade=1,wiggle=1,ends=1,blur=.34,fly=1,part=False,reverse=False):
        self.seed+=13
        rng=np.random.default_rng(self.seed)
        mats=self.locks
        def coat(u,v,p):
            t=clamp(.51+.25*sin(57*u+sin(25*u)*4+v)+.08*sin(137*u+v*2)+.07*cos(197*u+sin(v*pi)))
            s=tint(0x79778a,0xdbd7d8,t)
            return bright(s,shade*(.39+.61*ramp(.022,.36,v)))
        def cut(u,v):
            end=v if part else v*.976
            return fn(u,end)
        if loft:
            grid(name,g,cut,n,m,mats,n=1,thick=loft,par=self.par,flip=reverse,paint=coat,uvf=lambda u,v:(u*width/54,v))
        nF=int(width*density*quality);nv=np.linspace(0,1,k)
        if not nF:return
        nu=np.linspace(0,1,n+1)
        # Sampling a field keeps the tips coherent even as guide widths change.
        bases=[[(fn(float(u),float(v)),unit(vec(normal(float(u),float(v))))) for v in nv] for u in nu]
        field,nfield=np.transpose(np.asarray(bases),(2,0,1,3))
        toward=np.gradient(field,axis=1)
        tangent=toward/np.maximum(np.linalg.norm(toward,axis=2,keepdims=True),1e-4)
        t=nv[None,:]
        def r(a,b):return rng.uniform(a,b,(nF,1))
        u=r(.001,.999)
        wild=r(0,1)<.046*fly
        shift=np.sin(pi*t)*r(-1,1)*(wiggle*(1.42+wild*4.8)/width)
        shift+=np.sin(pi*t*r(1.1,3.8)+r(0,tau))*r(.03,.55)*wiggle/width
        slots=(u+shift)*n
        p=interp(field,slots);norm=interp(nfield,slots)
        tail=np.maximum(t-.55,0)**2*4.939
        extra=(r(-1.8,2.44)+r(-2,6)*wild)*ends*tail
        # Variation measured in mm, independent of scale and point count.
        d0=(r(.04,1.48)+wild*r(1.5,6.05))*blur
        off=(d0*(.62+.38*np.sin(pi*t))+np.sin(pi*t*r(3,6)+r(0,tau))*.21)*wiggle
        off+=wild*np.sin(pi*t*r(1,2.1))*r(1,4.85)*wiggle
        p+=norm*off[:,:,None]+interp(tangent,slots)*extra[:,:,None]
        radius=r(.044,.106)*(1+.09*np.sin(7*t))*(1-.97*t**8)*(1-.32*wild)
        if name.startswith('Gust'):radius*=.484*(1-.58*t**4)
        fibers(name+'   |   silk',g,p,radius,self.fine,self.par)
    def loose(self,g,name,paths,n=32,w=.086):
        paths=np.array([smooth(p,n) for p in paths])
        r=np.broadcast_to((.045+.955*np.sin(np.linspace(0,pi,n+1))**.475)*w,paths.shape[:2])
        fibers(name,g,paths,r,self.fine,self.par)

def bang_path(x,t):
    # x in [-1,1]. The cut is short at temples, center grazing the brows.
    a=abs(x);u=x*x
    last=1662.97+10.3*u-.52*cos(15*x+.64)-.4*sin(34*x)+.55*x
    pts=[
        (x*2.6-1,-8-7*u,1782.4-3.1*u),
        (x*28-1,-51+5*u,1770-5*u),
        (x*39,-73+14*u,1756-8*u),
        (x*46.6,-88+21*u,1734-6*u),
        (x*51,-94+25*u,1704-5*u),
        (x*50.72,-88.2+26*u,1679-2.4*u),
        (x*50.52,-84+26*u,last)]
    p=spline([V(p) for p in pts],t)
    p.x+=sin(t*pi)*(1.15*sin(14*x+1.47*t)+1.66*sin(x*9+1)+2.11*sin(3.141*x))
    p.y+=sin(t*pi*.84)*(.73*sin(36*x+.8*t)+.87*cos(x*19))
    return p
def bang_n(x,t):return V((.77*x,-.94*sin(pi*.61*t),cos(pi*.63*t)))
def bangs(a):
    g=H+'/01   |   Fringe'
    a.layer(g,'Cut fringe',lambda u,t:bang_path(2*u-1,t),lambda u,t:bang_n(2*u-1,t),width=106,density=15,n=114,m=33,k=27,loft=3.2,wiggle=.71,ends=1.52,reverse=True)
    rng=random.Random(251)
    for i in range(16):
        x=(i+.5)/8-1+rng.uniform(-.023,.023)
        w=rng.uniform(.102,.184)
        s=rng.uniform(-.1,.1)
        d=rng.uniform(.48,2.57)
        brim=rng.uniform(-2.17,.85)
        def pos(u,t):
            y=x+w*(u-.5)*(1-.76*t**4)+s*sin(t*pi)
            p=bang_path(y,t)
            p+=unit(bang_n(y,t))*(1.18+sin(t*pi*.74)*d*(.81+.19*sin(pi*u)))
            p.z-=brim*t**3+sin(pi*u)*1.93*t**4
            p.x+=s*32*t**3+1.12*sin(6*t+13*x)*t
            return p
        a.layer(g,'Tuft %02d'%(i+1),pos,lambda u,t:bang_n(x,t),width=6.8,density=7.8,n=7,m=28,k=22,loft=.46,blur=.3,wiggle=.28,ends=1.1,reverse=True)
    phase('Fringe')


def crest(s,u,t):
    # sections from crown to nape. u starts on the center part
    r=u*pi/2
    si=sin(r);co=cos(r)
    col=[
        (2+61*si+6*sin(2*r),-26-28*si,1664+112*co+6.8*sin(2*r)),
        (3+73*si+2*sin(2*r),-15-24*si,1649+131*co+9.5*sin(2*r)),
        (2+77*si,14+2*si,1650+136*co+5*sin(2*r)),
        (2+75*si,49+8*si,1637+145*co+13*sin(2*r)),
        (2+66*si,82+6*si,1635+127*co+11*sin(2*r)),
        (2+48*si,108+2*si,1642+92*co+5*sin(2*r)),
        (2+20*si,122,1665+39*co),
        (2+12*si,129,1674+20*co)]
    p=spline([V(a) for a in col],t)
    p.x+=-3*(1-u)**4+sin(pi*t)*2.5*sin(u*12-t*4)
    p.x*=s
    p.z+=3.2*sin(t*pi*-1)*sin(r*2)+sin(u*24+2*t)*sin(t*pi)*2.1
    return p
def crest_n(s,u,t):
    r=u*pi/2
    return V((s*sin(r),sin(pi*(t-.28)),cos(r)))
def crown(a):
    g=H+'/02   |   Crown'
    rng=random.Random(1761)
    # A light-absorbing under-layer coats the occiput inside the coiffure.
    def dome(u,v):
        t=u*tau
        lat=mix(-.17+.49*ramp(.15,.94,cos(t)),pi*.499,v)
        return V((64.8*sin(t)*cos(lat),13-85*cos(t)*cos(lat),1664+106*sin(lat)))
    grid('Under cap',g,dome,82,25,mat('Silver in shadow',0x7c7985,.62),wrap=True,par=a.par,n=1)
    for s in [-1,1]:
        a.layer(g,'Sweep'+side(s),lambda u,t:crest(s,u,t),lambda u,t:crest_n(s,u,t),width=177,density=5.9,n=68,m=52,k=29,wiggle=1.75,loft=4.4,part=True,reverse=s<0)
        for i in range(11):
            v=(i+.37)/11
            wid=rng.uniform(.087,.184)
            angle=rng.uniform(-.088,.077)
            ph=rng.uniform(-1,2);off=rng.uniform(3.8,7.4)
            def sculpt(u,t):
                x=v+wid*(u-.5)*(.83+.17*sin(t*pi))+angle*sin(t*pi)
                p=crest(s,x,t)
                n=unit(crest_n(s,x,t))
                b=sin(pi*t)**.58
                return p+n*((.2+b*off)*(.32+.68*sin(u*pi)**.8))+Z*(b*sin(8*t+ph)*1.6)
            a.layer(g,'Comb %02d'%i+side(s),sculpt,lambda u,t:crest_n(s,v,t),width=18.2,density=5,n=11,m=34,k=28,wiggle=1.25,loft=1.4,part=True,reverse=s<0)
        # Short locks run from the front part to several rows into the back
        # comb. They cover the seam at the base of the long side locks.
        def fillet(u,t):
            a=.055+u*.81
            p=crest(s,a,t*.4)
            n=unit(crest_n(s,a,t*.4))
            offset=(1.4+5.83*sin(pi*u)**.86+1.71*sin(18*u+t))*(1.-t**1.45)
            return p+n*mix(-5.27,offset,ramp(0,.31,t))-Y*(.3+5.4*sin(pi*u)**.54)*(1-ramp(.11,.55,t))
        a.layer(g,'Comb return'+side(s),fillet,lambda u,t:crest_n(s,.055+u*.81,t*.4),width=119,density=6.24,n=57,m=34,k=22,wiggle=1.05,loft=4.13,part=True,reverse=s<0)
        def join(u,t):
            p=crest(s,.032+.761*u,.027+.33*t)
            v=unit(crest_n(s,.032+.761*u,.027+.33*t))
            q=bang_path(s*(.23+.73*u),.015+u*.36)
            q.x+=s*(3.11*sin(4.31*u)+.52)
            q.y-=1.03
            return q.lerp(p+v*(2.5+3.2*cos(21*u)),ramp(0,.88,t))+v*(1.54*sin(pi*t))
        a.layer(g,'Whorl'+side(s),join,lambda u,t:crest_n(s,.032+.761*u,.027+.33*t),width=77,density=4.3,n=38,m=22,k=21,wiggle=.896,loft=0,part=True,reverse=s<0)
    phase('Crown')
def rib(ctrl,t):
    p=[V(a) for a in ctrl]
    return spline(p,t)
def locks(a,hero=False):
    g=H+'/03   |   Temple'
    rng=random.Random(792)
    for s in (-1,1):
        # x, y, z, half-breadth
        controls=[
          (5,-17,1773,4),(42,-42,1759,10),(58,-47,1724,12),
          (62,-46,1688,11),(62,-50,1643,9.9),(61,-56,1590,9.23),
          (65,-64,1530,10.5),(79,-95,1486,10.7),(85,-133,1431,10.4),
          (88,-151,1372,8.1),(96,-157,1318,7.55),(112,-159,1256,4.85),
          (138,-156,1192,1.63),(163,-161,1141,.17)]
        if s==1:
            controls=controls[:9]+[(88,-154,1374,7.3),(103,-156,1315,3.82),(130,-160,1240,.268)]
        def line(t):
            c=rib(controls,t)
            return V((s*c[0],c[1],c[2])),c[3]
        def norm(t):
            return unit(V((s*.87*(1-ramp(.2,.58,t)),-1,1.7*ramp(.189,0,t))))
        def flat(u,t):
            p,w=line(t)
            p.x+=s*(.68*sin(t*19)+ramp(.44,.81,t)*7.12*sin(12*t+.83*s))
            p.y-=ramp(.23,.83,t)*7.64*cos(7*t+.63*s)
            p.z+=ramp(.86,1,t)*(32*sin(u*3.43+.46)+7.12*cos(16*u))
            d=unit(Z.cross(norm(t)))
            return p+d*(2*(u-.5)*w)+norm(t)*w*(.33*sin(pi*u)+.12*sin(u*9.8+3*t)+.064*sin(u*22))
        a.layer(g,'Cheek ribbon'+side(s),flat,lambda u,t:norm(t),width=19.8,density=17.36,n=28,m=62,k=47,loft=1.01,wiggle=1.88,ends=10,reverse=True)
        for j in range(5):
            off=rng.uniform(1.75,5.25)
            h=.834+rng.uniform(.02,.165)
            sway=rng.uniform(-.31,.65)
            curl=rng.uniform(-.68,.69)
            def outer(u,t):
                v=t*h
                q=.15+j*.19+.34*(u-.5)*(1-.86*t**5)+sway*t*t+curl*sin(t*pi)*.44
                return flat(q,v)+norm(v)*(off*(.64+.36*sin(pi*t))*(1-.61*t**3))
            a.layer(g,'Temple wisp %02d'%j+side(s),outer,lambda u,t:norm(t),width=5.3,density=15.1,n=7,m=47,k=44,loft=.13 if j in (1,2) else 0,wiggle=2.27,ends=11.8,reverse=True)
        veil=[]
        for i in range(59):
            dr=rng.uniform(-1,1)
            h=rng.uniform(.66,1)
            rootx=rng.uniform(-4.46,5.42)
            curl=rng.uniform(-30,23)
            pts=[]
            for j in range(21):
                t=j/20
                p=flat(.32+dr*.31,.18+t*(h-.18))
                p.x+=rootx*t+curl*sin(pi*t*1.68)*t
                p.y-=5.2+t*rng.uniform(1.3,2.7)-6*dr
                pts.append(p)
            veil.append(pts)
        a.loose(g,'Sidelights'+side(s),veil,53,.083)
        def blend(u,t):
            p=rib([(4,-11,1777,4.4),(34,-49,1766,11.5),(51,-66,1735,12.6),(56,-66,1701,10.8),(55,-64,1663,10),(56,-65,1629,6.7),(56.7,-66,1598,4.5),(64,-70,1550,2.2),(69,-79,1526,.3)],t)
            w=p[3]*(2*u-1)
            return V((s*(p[0]+w*.72),p[1]+.82*w-2.4*sin(pi*u),p[2]+(u-.5)*5*t*t))
        a.layer(g,'Parting'+side(s),blend,lambda u,t:V((s*.9,-1,ramp(.31,0,t))),width=22,density=9,n=14,m=38,k=36,loft=3.4,wiggle=1.12,ends=2.42,reverse=s>0)
        paths=[]
        for j in range(13):
            h=rng.uniform(-2.3,3)
            paths.append([(24*s,-46,1766),(s*(47+h),-70+h,1733),(s*(50+h),-74+h,1683),(s*(54+h+.28*j),-69+h,1622),(s*(53+h+.61*j),-75+h*1.7,1570),(s*(70+h+1.5*j),-96+j,1507),(s*(74+h+1.39*j),-133+j,1446-j*6.3)])
        a.loose(g,'Face veil'+side(s),paths,38,.087)
        # Sparse flyaways in front of the ear preserve the rim light down
        # the jaw in three-quarter light.
        whisper=[]
        for j in range(27):
            y=rng.uniform(-41,-34)
            x=s*rng.uniform(61,65)
            whisper.append([(s*42,-38,1750),(s*58,-34,1715),(x,y,1670),
                            (x+s*1.5,y+3,1641),(x+s*3,y,1619),
                            (x+s*4,y-3,1600+rng.uniform(-15,15))])
        a.loose(g,'Baby hairs'+side(s),whisper,32,.063)
    phase('Temple')
def build(par=None,hero=False):
    a=Salon(par)
    bangs(a);crown(a);locks(a,hero)
    if 'bob' not in args:tail(a,hero)


def tail(a,hero):
    from cord import lace,silks
    g=H+'/04   |   Pinned fall'
    rng=random.Random(330)
    # Curved back curtain, divided into front and back groom layers.
    def wind(t):
        return V((-267*t**2.03+sin(t*6.4)*t*39,66*t*t,48*t**2)) if hero else V((6*t*sin(t*4),16*t,7*t))
    def cascade(u,t,front=False):
        k=2*u-1
        h=abs(k)
        s=rib([(54,97,1652),(68,117,1595),(76,135,1527),(87,147,1446),(103,157,1345),(112,161,1231),(118,168,1101),(112,172,971),(95,182,910),(62,196,838)],t)
        q=2.4*sin(u*41+t*5)+3.4*sin(u*22-t*5)+3.29*sin(u*8+t*9)
        bend=(62-30*ramp(.03,.35,t))*k**2
        y=s[1]+q-bend-(26-14*t)*(1-h**2) if front else s[1]+q-bend+10-12*t**2
        z=s[2]+76*h**1.27*t*t+(.42*sin(u*35)+.68*cos(42*u))*53*t**4
        return V((s[0]*k+3.7*t*sin(k*18+t*6.7),y,z))+wind(t)*(.8+.13*sin(9*u))
    for front in (False,True):
        def nrm(u,t):return V((u-.5,(-1 if front else 1),.1))
        a.layer(g,'Drape   |   '+('inner' if front else 'outer'),lambda u,t:cascade(u,t,front),nrm,width=222,density=3.34 if front else 5.5,n=107,m=56,k=39,wiggle=3.2,ends=22,loft=5,reverse=front)
        for j in range(5 if front else 16):
            u0=(j+.48)/(5 if front else 16)
            wid=rng.uniform(.103,.211)
            flow=rng.uniform(-.051,.071)
            end=rng.uniform(.94,1.07)
            h=rng.uniform(8,20)
            ph=rng.uniform(-1,4)
            def point(u,t):
                i=u0+wid*(u-.5)*(1-.95*t**3)+flow*sin(t*7+ph)*t
                b=cascade(i,t,front)
                b+=unit(nrm(i,t))*(sin(pi*u)*h*.46+.48*h+sin(t*6+ph)*3)
                b.z-=727*(end-1)*t**1.5
                b.x+=19*sin(t*4+ph)*t*t
                return b
            a.layer(g,'Curl %02d'%j,point,lambda u,t:nrm(u0,t),width=24,density=4.5,n=14,m=45,k=30,wiggle=3.8,ends=19,loft=1.95,reverse=front)
    prof('Tie core',g,(0,129,1684),[(-12,15.5),(-3,17),(12,15)],silks[0],par=a.par)
    orb('Tucked braid',g,(0,121,1656),(19,20,35),mat('Tucked shade',0x837e92,.57),par=a.par)
    for i,z in enumerate((1675,1684,1693)):
        ps=[(16.3*cos(t),126+16.8*sin(t),z+2*sin(t+i)) for t in (j*tau/12 for j in range(12))]
        lace('Binding %02d'%i,g,ps,5.3,a.par,True)
    for j in range(9):
        # The upper ponytail overlaps the longer, loose hair beneath it.
        t0=j*pi/8-.5*pi
        h=rng.uniform(.84,1.048)
        sway=rng.uniform(-18,18)
        q=rng.uniform(2,10)
        def ribbon(u,t):
            k=t0+.62*(u-.5)*(1-.73*t**2)
            p=rib([(14,130,1682),(24,133,1651),(31,139,1596),(42,153,1504),(49,163,1397),(60,177,1252),(73,186,1117),(65,192,984),(38,205,865)],t)
            x=p[0]*sin(k)*(1-.24*t**3)+sway*sin(t*5)*t
            y=p[1]+(q+sin(pi*u)*2.78+14*cos(k))*(.23+.77*ramp(0,.17,t))
            z=p[2]+t**1.6*(1-h)*780
            return V((x,y,z))+wind(t)
        a.layer(g,'Bound %02d'%j,ribbon,lambda u,t:V((sin(t0),cos(t0),0)),width=22,density=5.5,n=15,m=57,k=40,wiggle=2.34,ends=19,loft=4.7)
    for s in (-1,1):
        paths=[]
        for j in range(15):
            d=(s*(rng.uniform(73,101)),rng.uniform(66,140),rng.uniform(1400,1510))
            dist=rng.uniform(63,208) if hero else rng.uniform(1,24)
            z=rng.uniform(835,1090)
            paths.append([(s*42,64,1664),(s*68,80,1550),d,(d[0]*1.27-dist*.52,146,1278),(d[0]*1.35-dist,158,z*.41+687),(d[0]*1.14-dist*1.12,177,z)])
        a.loose(g,'Spun silver'+side(s),paths,48,.089)
    if hero:
        # Gusts have a smooth wind-driven arc. Neighboring hairs share the
        # root and separate at the tips, so the rim light falls off softly.
        for j in range(9):
            h=rng.uniform(-81,58)
            reach=rng.uniform(-51,44)
            wav=rng.uniform(-1.9,1.3)
            def stream(u,t):
                p=rib([(-56,74,1586),(-72,81,1468),(-156,94,1364),
                       (-265,104,1283+h*.16),(-401,116,1207+h*.39),
                       (-527,121,1152+h*.69),(-633+reach*.45,129,1105+h*.89),
                       (-701+reach*.8,141,1054+h),(-737+reach,158,984+h),
                       (-740+reach*1.06,182,914+h+wav*17)],t)
                p.z+=sin(8.7*t+wav*4)*12*t+22*(u-.5)*sin(t*pi)+wav*27*sin(t*pi*.79)
                p.y+=(u-.5)*32*sin(t*pi)+wav*t*18
                p.x+=sin(6*t+wav*7)*17*t+31*(u-.5)*t*t
                return p
            a.layer(g,'Gust %02d'%j,stream,lambda u,t:-Y,width=12,density=.47,n=8,m=46,k=58,loft=0,wiggle=6.9,ends=18,blur=1.51)
    phase('Trailing groom')


def settle(q):
    """Resolve the front groom against the dressed body in head coordinates.
    A smoothed depth field bends the locks over seams instead of stapling each
    individual point to the nearest polygon. Both meshes and curves use it.
    """
    from brocade import S
    bpy.context.view_layer.update()
    inv=q.head.matrix_world.inverted()
    vertices=[];faces=[]
    for o in group(S).all_objects:
        if o.type!='MESH' or o.parent!=q.body:continue
        if not any(tag in o.name for tag in ('Lapel','Kosode','Obi','Facing','Ohashori','ohashori','sash','03 • Outer leaf','06 • Bias wrap','Narrow collar','Tucked silk')):continue
        mat=inv@o.matrix_world;idx=len(vertices)
        vertices.extend(mat@pt.co for pt in o.data.vertices)
        faces.extend([tuple(i+idx for i in poly.vertices) for poly in o.data.polygons])
    if not faces:return
    tree=BVHTree.FromPolygons(vertices,faces)
    xs=np.arange(-220,221,5);zs=np.arange(1050,1631,5)
    def sample(x,z):
        p,_,_,_=tree.ray_cast((x*.001,-.37,z*.001),Y,.36)
        return p.y*1000 if p else 0.
    field=np.array([[sample(x,z) for x in xs] for z in zs])
    for mask in [0,1,0]:
        field=np.minimum(field,np.minimum(np.roll(field,1,axis=mask),np.roll(field,-1,axis=mask)))
    for j in range(17):
        field=.5*field+.125*(np.roll(field,1,0)+np.roll(field,-1,0)+np.roll(field,1,1)+np.roll(field,-1,1))
    def push(a):
        x,y,z=(a/L).T
        def coord(t,base):
            v=np.clip((t-base[0])/5,.01,len(base)-1.01)
            k=np.floor(v).astype(int);return k,v-k
        i,u=coord(x,xs);j,v=coord(z,zs)
        lim=(1-v)*((1-u)*field[j,i]+u*field[j,i+1])+v*((1-u)*field[j+1,i]+u*field[j+1,i+1])
        # smooth min. Preserve enough bundle thickness for a grazing angle.
        d=(lim-7.5)-y
        delta=.5*(d-np.sqrt(d*d+13.2**2))
        delta*=np.clip((1581-z)/58,0,1)
        a[:,1]+=delta*.948*L
    for ob in group(H+'/03   |   Temple').all_objects:
        if ob.type=='CURVES':
            attr=ob.data.position_data;prop='vector'
        elif ob.type=='MESH':
            attr=ob.data.vertices;prop='co'
        else:continue
        a=np.empty(len(attr)*3,dtype='f')
        attr.foreach_get(prop,a)
        push(a.reshape(-1,3))
        attr.foreach_set(prop,a)
        ob.data.update_tag()
    phase('Groom clearance')
