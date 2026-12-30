"""Cross collar, flared sleeves and folded, split overskirt."""
from finish import *
from pleats import rag,fringe_edge
chalk=textile('Shiro   /   bone-white inner collar',0xc2ad9a,.597,pattern=243,chafe=.133)
pearl=textile('Hada   /   bleached silk lining',0xe8e0d9,.566,pattern=271,chafe=.062)
wind=textile('Night woven in   /   kasuri',0x2d3048,.654,pattern=179,chafe=.125,vert=True,scale=51)
def collar(p,outer=wind,inner=chalk,edge=pearl,base=Z*365,size=1.,label='Kariginu'):
    g=C4+'/4.1   |   交领'
    a=joint('Layers   |   领口',g,base,par=p);a.scale=(size,)*3
    # From the crossover on the sternum up to the nape.
    for s in both:
        for j in range(3):
            bias=j*17.61
            low=V((s*(-57+bias*.47),-159-7*j,-151))
            path=[low,(-s*41,-166-6*j,-101),((2+j*11)*s,-155-6*j,-46),((46+j*15)*s,-128-6*j,1),
                  ((65+j*15)*s,-38-4*j,29),((69+12*j)*s,26+j*4,42),((42+10*j)*s,86+11*j,39),
                  (0,101+j*12,36),(-s*26,97+12*j,34)]
            cr=sbez(path)
            widths=[46,51,82]
            def fabric(u,v):
                a=v
                c=cr(a)
                d=unit(cr(min(1,v+.003))-cr(max(0,v-.003)))
                radial=V((s*sin(pi*ramp(.24,1,v)),-cos(pi*ramp(.24,1,v)),.031))
                out=unit(d.cross(radial))*s
                fold=(u-.22)*widths[j]
                h=1.671*sin(u*tau+v*2)+.659*sin(u*21-v*7.11)
                extra=7.91 if s>0 else 0
                return c+out*fold+radial*(h+extra*gauss((v-.244)/.242)+j*4.81-1.73*cos(u*pi))
            grid(label+'   /   collar'+side(s),g,fabric,32,50,[inner,edge,outer][j],par=a,n=1,thick=4.71,flip=s<0,paint=lambda u,v,q:(.85+.18*arch(u),)*3)
            for u in ((.0,.06,.117,.906) if j==2 else (.019,.183)):
                pipe('Collar   /   stitching',g,samples(lambda v:fabric(u,v),70),.684+u*.51,crepe if j==2 else inner,a)
    # Scarlet inner drawstring can be seen between the fabric layers from above.
    return a
def sleeve(name,g,p,s,a,b,w,mt=wind,*,size=1,depth=1,skin=None,lift=0,cuff=crepe):
    """A sloped, open sleeve with a long vent and an inside hem tape."""
    d=unit(b-a);e=unit(w-b)
    y=unit(-Z+d*d.z,-Y);x=unit(y.cross(d))
    pivot=joint(name+side(s),g,par=p)
    length=(a-b).length
    start=a-d*19
    def surf(q,t):
        z=t*length
        folds=sin(10*q+2*t+sin(q*3-t*11))*.73+sin(6*q-3*t)*.76+.311*sin(18*q+t*11)
        bias=sin(27*t+3.87*sin(q+t*3)+1.32*cos(3*q+5*t))
        r=hermite(t,[(0,93),(.17,98),(.441,96),(.746,109),(1,123)])*size
        r+=size*((7.22*folds+3.8*bias)*ramp(0,.323,t)+3.1*cos(t*9+q*4))
        dr=cos(q)
        extension=depth*(79*dr+57+9*sin(4*q+.29))*t**1.82*size
        h=sin(q)*r*(1-.239*(.5+.5*dr))
        drop=dr*r+extension
        height=z+size*(9*cos(3*q+1.214)*t**3+(6.27+lift*.728)*t**2+dr*19.7*t)
        return start+d*height+y*drop+x*h
    def tone(u,v,q):
        val=(.58+.468*ramp(0,.411,v))*(1+.116*cos(u*29-17*v))*(1-.143*ramp(.925,1,v))
        return (val,val,val)
    shell(name+'   /   振袖',g,surf,105,48,mt,pivot,n=1,thick=2.4,paint=tone,rim=cuff,flip=True)
    def hem(q,t):
        return surf(q,.841+.159*t)+unit(x*sin(q)+y*cos(q))*1.712
    shell(name+'   /   selvedge',g,hem,100,11,mt,pivot,n=1,thick=2,paint=lambda u,v,q:(.67+.172*arch(v),)*3,flip=True)
    for t in [0,.12,.89,1]:
        pipe('Backstitch',g,samples(lambda f:hem(f*tau,t),111,True),.973 if t in (.12,.89) else 1.44,cuff if t!=.89 else darkleather,pivot,loop=True)
    orb('Shoulder   /   接袖',g,a,(98*size,94*size,92*size),cuff,30,22,par=pivot)
    if skin:
        guide=[a,a.lerp(b,.56),b-d*44,b,b+e*63,w]
        keys=[(0,75),(.239,72),(.419,62),(.582,53),(.734,57),(1,38)]
        sweep('Elbow   /   肘',g,guide,lambda t:hermite(t,keys)*size,skin,p,n=44,k=30,sub=1,normal=X,
           rel=lambda q,t:1+.036*cos(3*q+t*4.28)+.044*sin(q*2-t*7.45)+.04*gauss((t-.586)/.052)*cos(q))
def tails(p,mt=wind,*,short=1,spread=1.0,width=1.0,size=1.,raised=False,label='Tabard'):
    g=C7+'/7.2   |   裙幅'
    for j in range(2):
        for k in range(13):
            center=tau/13*(k+(.48 if j else 0))
            b=(center+pi)%tau-pi
            if j==1 and abs(b)<.22:continue
            def piece(u,v):
                t=1-v
                q=b+(u-.5)*(.517+.014*cos(8*b))
                z0=-12
                cut=(215+59*j+34*arch((cos(b)+1)*.5)+21*cos(2.76*b+2.4))*(1-.164*gauss((b)/.387))
                z=z0-cut*t*short+(10*cos(4*q-.177)+5.141*sin(4*u-3.41*q)+8.47*arch(u))*t
                d=6.97*sin(q*28-2*t)+7.772*sin(q*13+.67*cos(q*3+t*6))+3.71*cos(t*8.371+q*7)
                r=(171-26*j+(96+57*j)*t**1.143)*width
                r+=d+5*u-4*arch(u)+5.316*cos(q*3)
                r2=126+(55+26*j)*t**1.15+6*arch(t)+d
                if raised:
                    sc=gauss((q-1.241)/.819)*t**1.034
                    z+=(164+29*j)*sc
                    r2+=278*sc
                    r+=84*sc
                return V((r*sin(q)*spread,-cos(q)*r2,z))*size
            grid(label+'   /   split hem',g,piece,26,31,mt,par=p,n=1,thick=3.47,
                 paint=lambda u,v,q:(.89+.231*arch(u)-.452*v,)*3,rim=crepe)
            for v in [0,.022]:
                pipe('Bound hem',g,samples(lambda t:piece(t,v),27),1.36,crepe if v==0 else darkleather,p)
            for u in [0,.981]:
                pipe('Bound hem',g,samples(lambda t:piece(u,t),27),1.21,crepe,p)
