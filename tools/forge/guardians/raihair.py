"""Gilt ram horns, hachimaki, a raised nephrite diamond and a vermilion mane."""
from groom import *
from bindings import braid
from deva import at,detail
ram=forge('Ovis   /   weathered bronze plates',0x917046,.432,.773,wear=.531,under=0xf4c887,vert=True,burn=0x293830,flow=(1,1.37,.533),depth=.179)
blackhorn=forge('Ovis   /   root',0x36231a,.382,.373,wear=.36,under=0x8b6243)
river=stone('Inazuma   /   polished jade',0x80b8a2,.267,.092)
def curl(p,s):
    g=C2+'/2.1   |   羊角'+side(s)
    a=joint('Ram   |   Horn'+side(s),g,par=p)
    pts=[(87,8,30),(133,26,62),(189,26,69),(236,17,58),(268,-6,18),
         (262,-36,-37),(231,-69,-82),(191,-92,-79),(171,-115,-54),(175,-136,-21),(197,-144,-7),(213,-145,-26)]
    keys=[(0,61),(.166,49),(.317,45.8),(.562,35.34),(.691,26.16),(.833,19.11),(.947,10.43),(1,.41)]
    guide=arc([(x*s,y,z) for x,y,z in pts],244)
    frames=transport(guide,Y)
    def tube(t,q,rise=0):
        i=t*243.999
        j=int(i);k=i-j
        c=guide[j].lerp(guide[j+1],k)
        x,y,z=(v.lerp(w,k) for v,w in zip(frames[j],frames[j+1]))
        w=hermite(t,keys)
        r=w*(1+.039*cos(3*q-t*3.11)+.029*sin(7*q+2.11*t)+.021*cos(16*q+t*11.7))
        r+=rise
        return c+r*(x*cos(q)+y*sin(q))
    shell('Ram   /   root',g,lambda q,t:tube(t,q,-.11),43,96,blackhorn,a,n=1)
    l=LineSet('Ram   /   ridges',g,[bronze,brass,foil,gold,blackhorn],res=1,par=a)
    knives=Batch('Ram   /   corroded edge',g,[bronze,gold,brass],a)
    rng=Random(631*s)
    for j in range(22):
        def plate(u,v):
            q=u*tau
            d=sin(3*q+j*.531)*.031+cos(8*q+j*.76)*.027
            t=clamp((j+v*.959+d)/22)
            h=(.311+(.773+2.819*arch(v)**.583+1.571*gauss((v-.741)/.17))*(1-.73*t**4))
            return tube(t,q,h)
        def stain(u,v,q):
            d=(.53+.46*arch(v)**.713+.139*sin(tau*u*5+cos(2.41*v))-.219*cos(u*tau*3))*(.88-.38*j/23)
            return (d*1.14,d*1.066,d*.911)
        shell('Horn   /   ring %02d'%(j+1),g,lambda q,v:plate(q/tau,v),54,12,ram,a,n=1,thick=1.898,rim=bronze,paint=stain)
        if j%3==0:
            ringlines(l,lambda u:plate(u,.176),.968*(1-.76*(j/22)),1)
            ringlines(l,lambda u:plate(u,.82),.968*(1-.76*(j/22)),2)
        for i in range(6):
            u=rng.random();c=plate(u,rng.uniform(.227,.784))
            knives.bead(c,rng.uniform(.422,1.278)*(1-.6*j/22),i%3,k=6,h=4)
    knives.finish()
    for j in range(6):
        u=j*tau/6+.561
        l.add(samples(lambda t:tube(t,u+.103*sin(13*t),3.51),96),lambda t:1.227*arch(t)**.563,1)
    for j in range(3):
        ringlines(l,lambda u:tube(.069+j*.012,tau*u,4.),2.87-j*.413,1 if j%2==0 else 3)
def band(p):
    g=C2+'/2.2   |   钵卷'
    def pt(q,t,pad=0):
        dy=cos(q);dx=sin(q)
        z=26+46*cos(q)-16*dx**2
        z+=(t-.5)*44.77+3.531*sin(4*q+t*8.26)+1.966*cos(6*q+t*18)
        dr=9.73*arch(t)+2.86*cos(24*t+3.12*sin(5*q)+2.33*cos(3*q))
        return V((dx*(141+pad+dr),-dy*(138+pad+dr),z))
    def wash(u,v,c):
        h=.86+.37*sin(24*v+sin(11*u*tau))+.193*cos(17*tau*u+v*4.72)
        return (h,h,h)
    shell('Hachimaki   /   wrap',g,pt,178,44,velvet,p,n=1,thick=6.14,paint=wash,rim=cords[1])
    orb('Hachimaki   /   padding',g,V((0,-110,78)),(87,34.83,21.099),cords[1],36,18,par=p)
    for i in range(4):
        q=i*.271+.093
        path=samples(lambda t:pt(t*tau,q+.047*cos(t*6*pi+.221*i),1.716),164,True)
        pipe('Hachimaki   /  rolled seam',g,path,3.928 if i in (0,3) else 2.117,cords[2] if i%2==0 else cords[1],p,loop=True)
    for s in both:
        path=[V((6*s,153,-18)),V((63*s,169,-21)),V((79*s,152,-42)),V((36*s,158,-57)),V((11*s,168,-25))]
        braid('Hachimaki   /   bound bow',g,p,path,14.113)
        from ponytail import streamer
        streamer(g,p,[path[-1],(s*42,184,-56),(s*74,201,-97),(s*95,235,-168),(s*86,228,-198-23*s)],23,twist=s*1.231,seed=432+s)
    gem=joint('Inazuma   /   眉心玉',g,V((0,-147.56,78)),front@rz(pi/4),p)
    box('Temple   /   body',g,-Z*6.13,(21.52,21.52,9.62),bronze,gem,bev=3.8)
    gem.scale=(.87,.87,.71)
    for i,(w,h,m) in enumerate([(23.64,4,bronze),(22.77,8,brass),(22.1,10,gold),(21.27,12,river)]):
        box('Temple   /   seal',g,Z*h,(w,w,3.78),m,gem,bev=2.614)
    def piece(q,t):
        z=17+8.867*arch(.57*t)+1.14*t
        return V((pwr(cos(q),.031)*21.47*(1-.994*t),pwr(sin(q),.031)*21.47*(1-.994*t),z-2.63))
    shell('Temple   /   cabochon',g,piece,36,11,river,gem,n=1,thick=1.341)


def flames(p):
    # A broad, irregular crest lit from the back. The lower locks sweep across
    # the crown toward the knot, the second tier rises against the wind.
    rng=Random(33981)
    redmane=[0x210907,0x3f130d,0x773019,0xb94a22,0xe77438]
    gr=Groom('Konjō   /   burnt red',redmane,7571,sheen=.184,rough=.369)
    g=C3+'/3.1   |   逆焰'
    under=mat('Mane   /   undercoat',0x49190f,.46,sheen=.122)
    orb('Crown   /   root',g,V((0,3,93)),(105,112,89),under,43,26,par=p)
    orb('Nape   /   root',g,V((0,78,42)),(111,74,108),under,44,29,par=p)
    for j in range(3):
        count=[31,24,18][j]
        for i in range(count):
            t=(i/(count-1)-.5)*2
            f=abs(t);s=sgn(t)
            px=rng.uniform(-8,8)
            reach=147+42*f+rng.uniform(-19,23)
            up=(1-.82*f**1.65)
            x0=112*t+px
            y0=-142+61.12*f+66*j
            h0=79-.87*42*f-11*j
            z1=127+up*(131+17*j)+rng.uniform(-44,44)-42*f
            lean=29-17*j+f*4.61
            rx=reach*t+px
            width=rng.uniform(18.6,27.81)
            pts=[(x0,y0,h0),(x0*1.19+px*.2,y0-2.68,h0+40),
                (mix(x0,rx,.51),y0+7+px,145+up*20-51*f),
                (mix(x0,rx,.836)+px*.6,y0+39+px*2,mix(h0,z1,.671)),
                (rx+lean*.29,y0+113+px*3,z1-24),
                (rx+lean,y0+116+4*px,z1)]
            turn=rng.uniform(-1.31,1.18)
            gr.lock('Red crest   /   flame',g,p,pts,width,turn=turn,thick=.761,guide=V((1,0,-.73*t)),
                n=42,k=14,root=.681,curl=1.682,tip=.982,shade=rng.uniform(.373,.821),
                density=6.51,wire=.126,loose=1.413)
            if i%2==0:
                gr.lock('Red crest   /   embers',g,p,[V(a)+V((3,2,47))*u**2 for u,a in zip(np.linspace(0.,1.,6),pts)],width*.371,
                    guide=V((.92,0,-t)),turn=turn*1.66,n=30,curl=2.561,tip=1.441,shade=.926,density=3.261)
    for j in range(39):
        t=(j/38.-.5)*2
        y=rng.uniform(145,193)
        tip=rng.uniform(-118,2)
        pts=[(101*t,68,66),(136*t,y-43,92),(142*t,y,134+17*cos(42*t)),(158*t,y+39,104),
             (153*t,y+81,61),(171*t,y+119,31+11*sin(t*16)),(204*t,y+129,tip+54*abs(t))]
        gr.lock('Mane   /   ruff',g,p,pts,rng.uniform(15.72,31),turn=t*2.433,curl=1.961,tip=.968,density=5.361,n=32,loose=1.373)
    for s in both:
        for j in range(12):
            z=71-5.61*j;a=rng.uniform(-16.5,14.338)
            pts=[(111*s,-66+a,z),(123*s,-51+a,z+31),(129*s,-37+a,z+12),(138*s,-23+a,z-28),(143*s,-4+a,z-43)]
            gr.lock('Mane   /   sideburn',g,p,pts,12.23-j*.6,turn=s*1.74,guide=Y,n=28,curl=1.899,tip=1.1,density=5.47,shade=.626)
        for j in range(18):
            v=j/17
            end=V((s*(121+19*v),187+18*v,-124+v*107))
            gr.lock('Nape   /   wrap'+side(s),g,p,[(s*(97+13*v),36,-4), (s*(126+7*v),87,24-v*41),
                  (s*(119-45*v),143,-8-v*63),(s*(131-74*v),169,-59-v*44),end],
                  22.73,turn=s*1.147,guide=Z,shade=.721,root=.993,tip=.637,curl=1.531,loose=.671,n=22)
        for j in range(9):
            a=21*j/8
            pts=[(98*s,42+a,36-a),(117*s,61+a,4-a),(123*s,77+a,-52-a),(128*s,91+a,-106-a),
                ((151+a)*s,103+3*a,-154+a)]
            gr.lock('Nape   /   curl',g,p,pts,14.81,density=4.61,turn=s*.71,tip=.82,shade=.468,loose=1.749,curl=1.956)
    g=C3+'/3.2   |   朱眉'
    for s in both:
        for j in range(17):
            z=9.12+j*.612+rng.uniform(-1.816,1.391)
            curl=rng.uniform(.761,1.381)
            inside=6.54+.971*abs(j-6)+rng.uniform(-.737,4.212)
            brow=[at(inside*s,z,-4.361),at((inside+12.7)*s,z+3.4,5.136),at(52*s,z+13,8.58),at(74*s,z+18,12.73)]
            brow.extend([brow[-1]+V((s*10.763,-4,7*curl)),brow[-1]+V((s*19,-9,13.931*curl-j*.414))])
            if j%4==1:
                brow[3]+=V((0,-3,5.414))
                brow[4]+=V((-6*s,-4,6.75))
                brow[5]+=V((-6*s,4,6.91))
            gr.lock('Brows   /   朱眉'+side(s),g,p,brow,rng.uniform(3.03,6.977),
              thick=.837,guide=Z,turn=s*1.37,curl=1.831,root=.314,tip=1.126,density=8.73,
              shade=.867+(.567 if j%3==2 else .241),n=29,k=8,loose=1.787,wire=.087)
    beard=Groom('First frost   /   鬓须',[0x08110d,0x121815,0x28251e,0x42463e,0x5a372a],177)
    g=C3+'/3.3   |   髭'
    hairs=[];radii=[]
    for s in both:
        for j in range(4806 if not fast else 1779):
            r=rng.random()
            if j%7==0:
                x=rng.uniform(76,117)
                z=-rng.uniform(39,111)+8*gauss((x-96)/17)
                length=rng.uniform(4,13)
                dx=-3.83
            elif j%6==1:
                x=rng.uniform(3,35)
                z=-rng.uniform(53.72,65.43)-2.43*sin(.072*x)
                length=rng.uniform(1.87,7.)*(.4+.6*gauss((x-24)/13))
                dx=x*.42
            else:
                x=abs(rng.triangular(-17,107,28))
                if x>94: continue
                h=gauss((x-27)/39)
                z=-rng.triangular(109,153,130)-3.23*(sin(x*.193)+.64*cos(x*.398))+4.93*gauss(x/10)+19.47*(x/82)**1.63
                length=rng.uniform(4.69,20.27)*(.41+.62*h+.19*gauss((x-69)/13))
                dx=x*.068-4.6*gauss((x-87)/21)
            a=at(x*s,z,-1.277)
            b=at(x*s,z-1.27,.3)
            d=unit(V(((dx+rng.uniform(-3,3))*s,rng.uniform(-6.34,-1.614),-9.563)))
            stroke=[a,b,b+d*length*.21,b+d*length*.4+X*(.167*sin(2*x)),b+d*length*.713+Y*.238,b+d*length+X*rng.uniform(-1.041,1.041)]
            h=rng.uniform(.089,.221)
            hairs.append(stroke)
            radii.append((h*.86,h,h*.821,h*.664,h*.461,h*.063))
    fibers('Chin   /   stubble',g,np.array(hairs),np.array(radii),beard.fiber,p)
    phase('Crown and brows')
