"""Transported guide locks with sculptable, tapered Catmull-Rom hair curves.
The forms are intentionally visible in Solid view with the fibers turned off.
"""
from finish import *
from hair import fibers
class Groom:
    def __init__(self,label,colors,seed=3317,sheen=.24,rough=.33):
        self.rng=np.random.default_rng(seed)
        self.label=label
        self.col=colors
        self.shell=mat(label+'   /   undercoat',colors[2],rough+.04,vert=True,sheen=sheen)
        m=self.shell
        co=vmath(m,'MULTIPLY',texcoord(m,'UV',-1760,-20),(112,1.81,1),-1450,-20)
        streak=noise(m,2.23,2,coord=co,rough=.55,distort=.156)
        mixr=remap(m,streak,[(.174,0x221c23),(.524,0x8f8892),(.729,0xfdf5eb)],-615,61)
        put(m,'Base Color',mixers(m,tintnode(m,x=-694,y=449),mixr,.62,blend='MULTIPLY'))
        relief(m,streak,.279,.193)
        put(m,'Anisotropic',.493);put(m,'Anisotropic Rotation',.241)
        f=self.fiber=mat(label+'   /   strands',colors[2],rough,sheen=sheen)
        nd=node(f,'ShaderNodeBsdfHairPrincipled',126,706,'Fine wet filaments')
        nd.parametrization='COLOR'
        nd.inputs['Roughness'].default_value=rough+.041
        nd.inputs['Radial Roughness'].default_value=.526
        nd.inputs['Random Roughness'].default_value=.24
        info=node(f,'ShaderNodeHairInfo',-1090,438)
        field=remap(f,info.outputs['Random'],list(zip([0,.237,.602,.931,1],colors)),-786,664)
        root=remap(f,info.outputs['Intercept'],[(0,0x484351),(.4,0xcbc5c1),(.97,0xf8f5fa)],-794,315)
        w=mixers(f,field,root,.73,x=-324,y=520,blend='MULTIPLY')
        wire(f,w,nd.inputs['Color']);put(f,'Base Color',w)
        sel=node(f,'ShaderNodeMixShader',522,507)
        sel.inputs[0].default_value=.31
        wire(f,nd.outputs[0],sel.inputs[1]);wire(f,bs(f).outputs[0],sel.inputs[2])
        out=f.node_tree.nodes.get('Material Output');out.location=(807,461)
        wire(f,sel.outputs[0],out.inputs[0])
    def lock(self,name,g,par,pts,width,*,thick=.632,guide=X,turn=0,plume=0,root=.58,shade=1,curl=1,
             n=33,k=12,loose=1,density=4.8,rand=.7,tip=.782,wire=.091):
        rng=self.rng
        pts=arc(pts,n) if not callable(pts) else samples(pts,n)
        fs=transport(pts,guide)
        a,b,z=np.array(fs).transpose(1,0,2)
        t=np.linspace(0,1,len(pts))[None,:,None]
        ranph=rng.uniform(0,tau)
        twist=turn*t+(.33*np.sin(t*tau*1.293+ranph)+.135*np.sin(t*23.4+ranph))*rand
        N=a*np.cos(twist)+b*np.sin(twist)
        B=b*np.cos(twist)-a*np.sin(twist)
        wp=width if isinstance(width,(int,float)) else max(width(v) for v in np.linspace(0,1,16))
        r=np.array([ev(width,float(v)) for v in np.linspace(0,1,n+1)])[None,:,None]
        r=r*np.maximum(.008,((root+(1-root)*np.sin(t*pi*.95)**.774)+plume*np.sin(t*pi*.98)**1.5)*(1-t**2.36)**tip+.0063)
        phase=rng.uniform(0,tau)
        oscill=(np.sin(t*17.5+phase)*.157+np.sin(t*27.5+2*phase)*.063)*curl
        center=np.array(pts)[None,:,:]+N*oscill*wp+B*np.cos(t*16.23+phase)*curl*.123*wp
        angles=np.linspace(0,tau,k+1)[:,None,None]
        ns=np.sin(angles)*N+np.cos(angles)*B*thick
        part=r*(.891+.043*np.sin(angles*4+t*8.28+phase))
        surface=center+ns*part
        u=np.linspace(0,1,k+1)[:,None]
        v=np.linspace(0,1,n+1)[None,:]
        tone=shade*(.37+.57*np.sin(v*2.805)**.618+.28*v)*(.64+.19*np.sin(u*19+v*9.1+phase)+.24*np.cos(u*12+v*8.7))
        color=np.asarray(rgb(self.col[1]))+(np.array(rgb(self.col[3]))-np.asarray(rgb(self.col[1])))*tone[:,:,None]
        uv=np.stack(np.broadcast_arrays(u*wp*.059,v),axis=-1)
        if wp>1.72:
            mesh(name,g,surface.transpose(1,0,2).reshape((-1,3)),rectfaces(k,n),self.shell,par=par,flip=True,
                 colors=color.transpose(1,0,2).reshape(-1,3),uv=uv.transpose(1,0,2).reshape(-1,2),n=int(wp>12 and not fast))
        m=int(wp*density*float(param('density',.326 if fast else 1.)))
        if m<1:return
        def noise(a,b):return rng.uniform(a,b,(m,1,1))
        stray=(noise(0,1)<.084*loose)
        ang=noise(0,tau)+noise(-.316,.316)*np.sin(t*noise(7,21)+noise(0,tau))*rand
        dist=noise(.805,1.224)+(stray*noise(.07,1.03))*(.57+np.sin(t*pi)*.43)*loose
        ns=np.sin(ang)*N+np.cos(ang)*B*thick
        fly=(stray*noise(1,4.6)+noise(-.68,.84))*np.sin(t*noise(11,24)+noise(0,tau))*curl
        paths=center+ns*(dist*r+fly+(1+wp*.109)*stray*t*t*loose)+z*(noise(-.58,.7)*wp*1.22*t**3)
        radii=noise(.581,1.17)*wire*(1-.94*t**6)*(1-.26*stray)
        return fibers(name+'   /   fibers',g,paths,radii[:,:,0],self.fiber,par)
ash=[0x36313a,0x7e7270,0xb8ada6,0xeee2da,0xfff4ed]
crow=[0x0c0a0c,0x1d171c,0x251e26,0x403b42,0x887c73]
ochre=[0x471711,0x80311d,0xaf502a,0xe68e4e,0xffc690]
def whitehair(p):
    g=Groom('Ashen   /   霜发',ash,3378)
    rng=Random(121)
    for s in both:
        sub=C3+'/3.1   |   Side locks'+side(s)
        for i in range(17):
            k=i/16
            x=rng.uniform(-13,13);y=rng.uniform(-12,10)
            tip=412-136*k+rng.uniform(-41,61)
            def P(a,b,z,j=0):return V(((a+x+j)*s,y+b,z))
            cr=rng.uniform(-24,22)
            wind=0 if studio else s*28
            g.lock('鬓   |   %02d'%i+side(s),sub,p,[
                P(80,-41+52*k,24),P(93,-66+55*k,-54),
                P(97+22*k,-98+42*k,-105),P(116+34*k,-155+32*k,-161,wind*.22),
                P(122+29*k,-191+38*k,-207,wind*.39),P(132+34*k,-191+26*k,-262,wind*.61),
                P(137+43*k,-194+20*k,-mix(tip,279,.49),wind*.886),
                P(130+43*k+cr,-218+20*k,-tip,wind)],
                rng.uniform(9.3,21.8),thick=.692,shade=rng.uniform(.69,1.16),turn=rng.uniform(-1.4,1.4),
                curl=1.59,n=39,k=13,density=6.84,loose=1.44,tip=1.01)
        for i in range(9):
            k=i/8
            g.lock('Undercoat'+side(s),sub,p,[(80*s,-23+99*k,12),(105*s,-46+107*k,-88),
                   (121*s,-33+103*k,-142),(152*s,-89+131*k,-193),(s*(158+48*k),-122+191*k,-259-rng.uniform(0,35)),
                   (s*(138+78*k),-158+212*k,-298-rng.uniform(0,36))],
                   32,thick=.844,shade=.61,turn=rng.uniform(-1,1.08),guide=Y,curl=1.23,tip=.702)
    sub=C3+'/3.2   |   Cascade'
    for i in range(39):
        a=pi+(i/38-.5)*2.896
        dx=sin(a)
        dy=-cos(a)
        w=dx*dx
        layer=rng.uniform(0,28)
        tip=rng.uniform(-427,-349)+w*165
        end=(0 if studio else 56)
        pts=[(dx*89,dy*93,43),(dx*112,dy*122,-47),(dx*134,dy*(181+layer),-123),
             (dx*161,dy*(286+layer),-166),(dx*197+end*.324,dy*(362+layer),-233+w*29),
             (dx*224+end*.621,dy*(438+layer),-303+93*w),
             (dx*245+end+rng.uniform(-23,25),dy*(479+layer),tip)]
        g.lock('Mane   |   %02d'%i,sub,p,pts,rng.uniform(17,32),thick=.69,guide=V((cos(a),sin(a),0)),
            turn=rng.uniform(-2,2),curl=1.52,tip=.921,shade=rng.uniform(.53,1.07),n=34,k=12,density=5.54)
    phase('Ash groom')
