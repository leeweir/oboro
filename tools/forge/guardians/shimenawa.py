"""Rice rope, woven sash and divided streamers. Right handed lay, left handed yarn."""
from finish import *
from hair import fibers
from pleats import rag,fringe_edge
from bindings import braid
sash=textile('Kurenai   /   rain silk',0x6e151b,.533,pattern=141,vert=True,chafe=.124,sheen=.138)
tawny=[textile('Inaho   /   fibre '+str(i),c,.654,depth=.428,scale=227,chafe=.3,sheen=.167)
       for i,c in enumerate([0x9e7141,0xa77946,0xbc9055])]
rice=[mat('Inaho   /   glint '+str(i),c,.621,spec=.326,sheen=.214,bump=.394)
        for i,c in enumerate([0x825630,0x79451e,0xcca373,0xebc493,0xbe8d5d])]
def straw(g,p,fn,r,turns,loop,seed):
    length=round(turns*42)+22
    pts=arc(samples(fn,102,loop),length,loop)
    dirs=transport(pts,Y,loop)
    twist=0
    if loop:
        twist=atan2(dirs[0][0].dot(dirs[-1][1]),dirs[0][0].dot(dirs[-1][0]))
    rng=Random(seed)
    bundle=LineSet('Inaho   /   threefold',g,[*tawny,hemp[4]],res=3,par=p)
    bundle.add(pts,r*.76,3,loop)
    yarn=LineSet('Inaho   /   rice yarn',g,rice,res=0,par=p)
    for i in range(3):
        path=[];outer=[]
        for j,(c,(a,b,d)) in enumerate(zip(pts,dirs)):
            h=(j/length)*(tau*turns+twist)+tau*i/3
            n=a*cos(h)+b*sin(h)
            outer.append(n)
            path.append(c+n*r*.477)
        bundle.add(path,r*.524,i,loop)
        def loose(start,end,offset,width,drift,noise):
            strand=[]
            for j in range(start,end):
                k=j%len(path)
                x=outer[k]
                axis=unit(path[(k+1)%len(path) if loop else min(len(path)-1,k+1)]-path[k-1 if loop else max(0,k-1)])
                y=unit(axis.cross(x))
                q=offset+drift*(j-start)/length
                f=width+noise*(.432*sin(.741*j+q)+.39*cos(1.161*j-q)+.227*sin(2*j+q))
                strand.append(path[k]+(x*cos(q)+y*sin(q))*f*r)
            return strand
        for j in range(7 if fast else 15):
            u=mix(-1.211,1.211,(j+.5)/15)
            vals=loose(0,len(path),u,.519,rng.uniform(-.71,.51),.014)
            yarn.add(vals,r*rng.uniform(.011,.028),rng.choice([0,1,2,2,4]),loop)
        # Individual short straw filaments from each twisted ply.
        if not fast:
            for j in range(4):
                rows=[];radii=[]
                for _ in range(round(16*turns)):
                    l=rng.randint(0,len(path)-22)
                    f=rng.uniform(.509,.543)
                    rows.append(loose(l,l+20,rng.uniform(-1.61,1.61),f,rng.uniform(-4,4),.016))
                    radii.append(np.linspace(rng.uniform(.18,.581),.06,20))
                fibers('Inaho   /   loose ends',g,np.array(rows),np.array(radii),rice[j],p)
def belt(a,z=0,r=0):
    f=cos(a)
    h=ramp(76,-111,z)
    w=mix(378,422 if studio else 451,h)+r
    x=sin(a)*w
    y=-29-f*(mix(317,374,h)+r)
    if hero:
        y-=46*gauss((sin(a)+.659)/.36)*ramp(-.2,.66,f)
    return V((x,y,z))
def winding(g,p):
    def brocade(a,t,outer=0):
        z=mix(-173,137,t)+17*sin(a+.16)*t+11*sin(2*a+.82)-31*cos(a)**3
        k=8*sin(a*7-11*t)+7.61*cos(9*a-21*t)+6.29*cos(14*a-31*t)
        q=belt(a,z,k+outer)
        return q
    def tint(u,v,q):
        k=.587+.177*sin(4*tau*u+17*v)+.113*sin(9*tau*u-29*v)
        return (k,.937*k,.91*k)
    shell('Kurenai   /   folded sash',g,brocade,136,58,sash,p,n=1,thick=5,paint=tint)
    rows=[(118,45,27,0.),(63,36,28,3.6),(8,38,27,-1.5),(-34,42,18,1.3),(-76,43,24,2.1),(-113,49,33,-2.4)]
    for j,(h,w,b,seed) in enumerate(rows):
        def welt(a,t):
            f=cos(a);v=t*2-1
            z=h+v*w+17*sin(a*2+seed)+13*cos(3*a+seed+1.4)-36*f**3
            folds=6.84*sin(3*pi*t+2*cos(5*a+seed))+3.3*sin(7*pi*t+a*7)+1.4*cos(14*pi*t+9*a)
            return belt(a,z,4+arch(t)**.781*(b+folds)+11*cos(a*3+seed))
        def shade(u,v,q):
            k=.371+.619*arch(v)**.42+.088*cos(18*v-4*tau*u+seed)
            return (k,k*.93,k*.84)
        shell('Kurenai   /   rolled fold',g,welt,148,25,sash,p,n=1,thick=3.69,paint=shade)
    # Raw ends of the tied wrapping opening over the hip.
    for s in both:
        for j in range(2):
            def fall(u,v):
                a=s*(.492+v*2.13+.17*u)
                h=-67-143*sin(v*pi*.88)**1.28+54*arch(v)+45*cos(a*3+j*.8)
                z=h+37*j+u*(66+31*arch(v))+(6.32*cos(4*a)+18*rag(v,.1*j))*(1-u)**4
                w=(48+24*arch(v)+13*cos(a*5+u*9)+7*sin(u*17-2*a))*(.46+.71*arch(v))
                return belt(a,z,w-17*j)
            grid('Kurenai   /   torn binding',g,fall,32,146,sash,n=1,paint=lambda u,v,q:(.81,.699,.684),
                 par=p,flip=s>0,thick=3.113,rim=cords[1])
            fringe_edge('Kurenai   /   fray',g,p,lambda t:fall(0,t),-Z,cords,seed=20+j+s,count=77,long=19)
def shimenawa(p):
    g=C6+'/6.1   |   注连绳'
    winding(g,p)
    def hempath(t):
        a=t*tau
        z=6.531-69.86*max(cos(a),0)**3+7.413*sin(3*a)
        return belt(a,z,58)
    straw(g,p,hempath,62.33,10,True,3294)
    root=hempath(0)
    q=joint('Inaho   /   御结',g,root,ry(-.097),p)
    for j in both:
        pts=[(j*62,43,0),(j*47,22,44),(j*19,-31,57),(j*14,-69,28),
             (j*26,-66,-39),(j*41,-37,-65),(j*51,27,-49),(j*46,56,-4)]
        straw(g,q,sbez(pts),30.743,1.691,False,386+j)
    pts=[(-87,9,21),(-62,13,66),(-26,-5,78),(23,-28,69),(44,-60,57),
         (26,-84,14),(-23,-84,-34),(-43,-51,-63),(-11,-25,-71),(37,7,-55),(57,51,-21)]
    straw(g,q,sbez(pts),30.883,2.41,False,211)

def tails(p):
    g=C6+'/6.3   |   裂帛'
    if studio:
        routes=[[(-318,165,-79),(-464,176,-182),(-532,131,-293),(-584,108,-435),(-621,110,-576),(-597,67,-658)],
                [(-339,77,-88),(-479,55,-191),(-537,17,-264),(-613,-20,-344),(-657,-44,-409),(-689,-8,-473)]]
    else:
        routes=[[(-319,11,-43),(-521,-117,-96),(-634,-127,-169),(-853,-98,-297),(-1002,-96,-372),(-1224,-126,-585)],
                [(-314,32,-57),(-463,-38,-121),(-679,-53,-194),(-839,41,-254),(-998,71,-200),(-1112,67,-286)]]
    for i,route in enumerate(routes):
        curve=sbez(route)
        def strip(u,v):
            t=v-(.042*rag(u,.26,i)+.063*arch(u)**.68+.091*gauss((u-.31)/.041))*v**12
            t=clamp(t)
            d=unit(curve(t+.004)-curve(t-.004))
            f=unit(Y.cross(d))
            f=Quaternion(d,1.2*sin(t*6.371+i*.662)+.228*cos(18*t-i))@f
            n=unit(d.cross(f))
            h=(u-.5)*(158+62*arch(t)-29*t)+72*t**11*rag(u,.3,i)
            h+=16*rag(t,.42,i)*(abs(2*u-1)**6)
            w=12.6*sin(6.27*u+t*8.12)+7*cos(19*u-t*8)+4.712*cos(35*u-9*t)
            return curve(t)+f*h+n*w
        def shade(u,t,q):
            k=.92+.081*cos(37*t+u*21)-.334*(t**6)
            return (k,k*.91,k*.89)
        grid('Kurenai   /   flying ends',g,strip,81,103,sash,par=p,n=1,paint=shade,thick=1.771,rim=cords[0])
        for edge in [0,1]:
            fringe_edge('Kurenai   /   torn warp',g,p,lambda t:strip(edge,t),-Z,cords,seed=118+i,count=139,long=38.6)
        fringe_edge('Kurenai   /   torn ends',g,p,lambda t:strip(t,1),unit(curve(1)-curve(.932)),cords,seed=83+i,count=302,long=71.6)


def apron(p):
    from loom import Loom
    g=C6+'/6.2   |   雷云'
    paper=textile('Washi   /   folded lightning',0xe1d9ce,.732,scale=131,depth=.14,chafe=.071)
    shadepaper=textile('Washi   /   back',0xad9e91,.798,scale=173,depth=.21,chafe=.081)
    def billow(x,d,h=0):
        a=x/178
        t=d/759
        fold=(11*sin(2*a*pi+.97*t)+6*cos(5*a*pi+2.71*t)+2.57*sin(9*a*pi-2*t))
        dist=-416-51*sin(t*pi*.84)-62*t+28*a*a-12*sin(4*t+2*a)+fold*(.491+.61*a*a)
        if hero:
            dist-=87*ramp(19,211,d)*ramp(671,393,d)*ramp(-.19,-.91,a)
        else:dist+=37+123*t**.833
        x=x*(.947+.121*t)+14*sin(4*t)+9*t+5.7*a*sin(7*t)
        x+=8.71*hero*cos(t*4.71)
        return V((x,dist-h,-31-d+6.483*cos(a*3.1)*t+5.77*sin(d*.03+a)))
    def cloth(u,t,layer=0):
        w=(174+layer*18)*(2*u-1)
        d=30+t*(676+layer*43)
        d+=t**8*(47*rag(u,.44,layer)+51*gauss((u-.28)/.087)+11*sin(7*u))
        w+=8.43*abs(2*u-1)**12*rag(t,seed=layer)
        return billow(w,d,-9*layer)
    for i in [1,0]:
        def shade(u,v,q):
            k=.691+.126*cos(21.4*u+v*3.14)-.447*i-.344*v**13-.271*ramp(.711,1,abs(2*u-1))
            return (k,.871*k,.894*k)
        grid('Thunder   /   lightning apron',g,lambda u,t:cloth(u,t,i),115,119,velvet if i==0 else sash,
             n=1,thick=4.796,rim=cords[1],paint=shade,flip=True,par=p)
        fringe_edge('Thunder   /   threads',g,p,lambda t:cloth(t,1,i),-Z,cords,seed=297+i,count=342,long=69+19*i)
        for s in both:
            fringe_edge('Thunder   /   frayed border',g,p,lambda t:cloth(.5+.5*s,t,i),-Z+X*s*.217,cords,seed=124+i-s,count=100,long=27)
    loom=Loom(g,p,billow)
    for s in both:
        for j,x in enumerate([134,139,160,165]):
            loom.line([(x*s,d) for d in range(41,687,3)],(2.46,1.12,1.993,3.031)[j],0 if j in [0,3] else 1)
        for j in range(15):
            loom.line([(139*s,56+j*41),(151*s,66+j*41),(156*s,85+j*41),(147*s,78+j*41),(149*s,67+j*41)],1.167,0)
    loom.bolt(-36,176,1.136)
    loom.bolt(59,213,1.327)
    loom.bolt(-92,531,1.063)
    loom.cloud(-48,322,.992,1)
    loom.cloud(67,446,.864,-1)
    loom.cloud(49,570,.982,1)
    loom.cloud(-62,637,.609,1)
    for line in [
        [(-53,354),(-26,390),(26,403),(48,425),(26,391),(-23,374)],
        [(67,468),(111,479),(126,491),(89,493),(58,514)],
        [(50,596),(12,620),(-23,618),(-36,638),(-52,648),(-117,673)]]:
        loom.silk(line,lambda t:12.*arch(t)**.481)
        loom.silk([(x,y+14) for x,y in line],lambda t:6.55*arch(t)**.593)
    loom.finish()
    # Individually folded washi, face and reverse alternate on the strip.
    for s in both:
        guide=[]
        for j in range(6):
            w=j/5
            x=s*(171.+(j%2)*51+13*sin(w*3. +s))
            d=1+56*j
            pt=billow(x,d,18+19*w+13*sin(w*9+1.3*s))
            pt.y+=72*ramp(136,30,d)
            guide.append(pt)
        for j,(start,end) in enumerate(zip(guide,guide[1:])):
            direction=unit(end-start)
            ribbon=(Y.cross(direction)).normalized()
            def plane(u,t):
                w=2*u-1
                a=(w*33)*(1+.027*cos(t*4))
                center=start.lerp(end,t)
                return center+ribbon*a-Y*(2.61*arch(u)+.027*a+5*(j%2))
            grid('Shide   /   纸垂',g,plane,12,9,paper if j%2==0 else shadepaper,par=p,thick=1.16,bev=.417)
            pipe('Shide   /   crease',g,samples(lambda u:plane(u,0),13),1.031,pewter,p)
