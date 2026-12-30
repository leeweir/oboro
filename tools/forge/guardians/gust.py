"""Split scarlet riding trousers, embroidered with a rolling wind motif."""
from finish import *
from pleats import rag,fringe_edge
from bindings import braid
from gear import vambrace
from foot import shoes
akane=textile('Kurenai   /   autumn red brocade',0x702326,.663,pattern=252,chafe=.067,vert=True,scale=109,depth=.353,sheen=.145)
russet=textile('Kurenai   /   damask cuff',0x57191c,.628,pattern=263,chafe=.092,vert=True,scale=118,depth=.154,sheen=.103)
def hakama(g,p,s,hip,knee,ankle):
    bent=s>0 and hero
    d=unit(knee-ankle)
    thigh=unit(hip-knee)
    bottom=knee-d*157.3
    end=hip+Z*123
    if bent:
        pts=[bottom,bottom+d*36,knee-d*86,knee-d*21+thigh*52,knee+thigh*127,hip-thigh*87+Z*23,hip+Z*31,end]
        keys=[(0,151),(.114,162),(.284,164),(.474,161),(.663,137),(.796,122),(1,98)]
    else:
        pts=[bottom,bottom+d*45,knee-d*51,knee+d*30,knee+thigh*167,hip-thigh*156,hip+Z*21,end]
        keys=[(0,143),(.074,148),(.189,157),(.351,154),(.571,133),(.781,111),(1,92)]
    curve=sbez(pts);n=124
    centers=samples(curve,n)
    basis=transport(centers,X)
    # With the knee nearly at hip level, give the inner crook its own cross
    # sections. Transporting a circular sleeve into the crook self-intersects.
    raised=[(0,279,-317,849,150,141),(.111,292,-324,913,158,161),
            (.274,302,-321,981,169,173),(.446,297,-292,1054,172,187),
            (.571,286,-241,1101,164,182),(.71,258,-192,1137,134,153),
            (.821,217,-117,1147,114,102),(.927,168,-59,1152,96,84),
            (1,119,-13,1179,74,70)]
    def raised_knee(q,t,pad=0):
        x,y,z,w,h=[hermite(t,raised,j) for j in range(1,6)]
        wave=11*q+1.16*sin(3*q+t*8)+3.814*t+2.171*t*t
        diagonal=7*q+19*t+2.891*sin(q*2+.616*t)
        cloth=sin(wave)*10.842+3.128*cos(2*wave-1.721)
        b=sin(32*t+1.332*cos(5*q+7*t)-7.221*sin(q+4*t))
        pleat=8.742*sin(diagonal)+3.176*cos(2*diagonal+2.4)
        c=gauss((t-.218)/.212)
        d=(cloth+2.31*sin(q*16-t*4))*c+(9.581*b+pleat)*arch(t)**1.169
        d+=1.24*cos(27*q-18*t)
        d*=1-.641*gauss((t-.482)/.16)*gauss((sin(q*.5))/.224)
        d+=pad
        x+=(w+d)*sin(q)+11.28*sin(q+6*t)
        y-=(h+d)*cos(q)
        z+=63.17*cos(q+.42)*gauss(t/.36)+15.16*cos(q-7.3*t)*arch(t)
        z+=-26.431*sin(q)*gauss(t/.541)+49*gauss((t-.461)/.236)*cos(q)
        z+=17.78*sin(6*q+t*21)*arch(t)**1.186
        z+=(-42.2*rag(q/tau,s*.316,633)-25.27*gauss((sin(3*q+s)-1)/.133))*(1-t)**12
        return V((x,y,z))
    def cloth(q,t,pad=0):
        if bent:return raised_knee(q,t,pad)
        tv=t*(n-.00001)
        i=int(tv)
        x,y,z=(a.lerp(b,tv-i) for a,b in zip(basis[i],basis[i+1]))
        spread=clamp((q-pi)/pi)
        base=centers[i].lerp(centers[i+1],tv-i)
        sinuous=sin(3*q+5*t+s)
        shift=.224*s*sin(t*4.1)+.075*sinuous
        a=q+shift
        theta=11*q+s*2.274*t+.636*sinuous+.45*sin(7*q-11.21*t)
        knife=13.721*sin(theta)+6.627*cos(2*theta-.841)+3.976*cos(theta*3-.786)
        crease=sin(27*t+q*3+sin(9*t+2*q)*2.671)
        shear=sin(38*t+5.2*cos(q+3.261*t)+2.13*sin(5*q-.31*t))
        front=gauss((t-.428)/.239)
        val=hermite(t,keys)+pad
        val+=(knife+4.512*sin(4*q+t*9)+4.47*cos(15*q-5*t))*ramp(.972,.629,t)*(.781+.237*arch(t))
        val+=(7.11*crease+11.11*shear)*front*(.55+.671*int(bent)+.36*cos(q))
        val+=(1.12*sin(2*theta+t*33)+3.02*cos(5*theta+t*21))*.39
        direction=x*sin(a)-y*cos(a)
        val*=1-.234*ramp(.071,.965,-s*direction.x)*ramp(.31,.923,t)
        if studio:val*=1-.168*ramp(.12,1,-s*direction.x)*ramp(.63,.34,t)
        val*=1-.057*gauss((t-.914)/.1)
        lift=(-46.2*rag(q/tau,s*.316,633)-29.37*gauss((sin(3*q+s)-1)/.133)-8.932*arch(q))*(1-t)**15
        lift+=-9*cos(q*6+2*t)*(1-t)**3
        return base+direction*val+z*lift
    def wash(u,v,k):
        a=u*tau
        ink=.876+.146*sin(a*11+1.516*v)+.158*cos(3*a-v*5)
        ink*=.66+.386*ramp(.019,.114,v)
        return (ink,ink*.872,ink*.781)
    shell('Hakama   /   襞'+side(s),g,cloth,245 if not fast else 151,n,akane,p,paint=wash,n=1,thick=1.886,rim=lining)
    def band(a,t):return cloth(a,t*.176,2.841)
    shell('Hakama   /   破缘'+side(s),g,band,260 if not fast else 159,32,russet,p,n=1,thick=2.682,rim=darkred,paint=wash)
    fringe_edge('Hakama   /   windblown silk',g,p,lambda u:band(u*tau,0),lambda u:unit(band(u*tau,.003)-band(u*tau,.111)),cords+[crepe],seed=33+s,count=528,long=49.41)
    # torn streamers, held by a few remaining stitches
    rng=Random(311*s)
    for j in range(31):
        a=rng.uniform(0,tau);w=rng.uniform(.018,.078);length=rng.uniform(11,71)
        lean=rng.uniform(-.17,.24)
        def flap(u,t):
            m=a+w*(2*u-1)*(.96-.719*t)
            return band(m,.017)-d*(length*t*(1+.194*sin(10*u)))+X*(length*t*lean+1.366*sin(u*11+t*13))
        grid('Fray   /   ripped hem',g,flap,5,8,russet,par=p,paint=wash,thick=.821,n=1)
    l=LineSet('Kaze   /   风纹',g,[lacegold,silk,cords[0],cords[5]],par=p,res=1)
    def at(a,v,h=0.):
        return cloth(a,.025+v*.169,4.711+h)
    for y0 in (.816,.862):ringlines(l,lambda t:at(t*tau,y0),.941,0,293)
    for j in range(7):
        a0=tau*(j+.317)/7
        def swirl(t,branch=0):
            if t<.575:
                k=t/.575
                x=mix(-.486,.082,k)
                z=.294+.184*(.25+k)*sin(k*4.114+.389)+.258*k**5
                if branch:z+=.14*sin(pi*k)+.03
                return x,z
            k=(t-.575)/.425
            angle=pi*(-.5+2.613*k)
            radius=1-k**.947
            return .082+.179*cos(angle)*radius,.567+.21*sin(angle)*radius
        for k in range(3):
            def flowing(t):
                x,v=swirl(t)
                return at(a0+s*x,v+.044*k,1.074 if k==1 else .53)
            l.add(samples(flowing,70),lambda t:(2.024 if k!=1 else 1.267)*arch(t)**.631,0 if k!=1 else 1)
        for j1 in range(3):
            def dash(t):
                u=.236+(j1-1)*.017+.192*t
                return at(a0+s*u,.231+j1*.083+.101*sin(4.821*t+j1*.671),.41)
            l.add(samples(dash,19),lambda t:1.378*arch(t),1 if j1==0 else 0)
def legs(wc,wm):
    center=wc+wm@V((0,0,-183))
    seat=joint('Sashinuki   /   saddle',C7,center,wm)
    def under(q,t):
        r=hermite(t,[(0,28),(.171,119),(.517,185),(1,139)])
        return V((sin(q)*r,-cos(q)*(.682*r+6.11*sin(11*q+7*t)),-142+311*t))
    shell('Sashinuki   /   seat',C7,under,72,32,akane,seat,n=1,paint=lambda u,v,q:(.439+.15*arch(v),)*3)
    for s in both:
        g=C7+'/7.1   |   山伏'+side(s)
        hip=wc+wm@V((s*116,0,-136))
        if studio:
            k=V((153*s,-18,616))
            pos=V((165*s,16,76.35));m=rz(.177*s)
        elif s<0:
            k=V((-114,-104,629))
            pos=V((1,0,76.35));m=rz(-.14)
        else:
            k=V((296,-338,1021))
            pos=V((159,-202,543));m=rz(.162)@rx(.796)@ry(.163)
        p=joint('Geta'+side(s),g,pos,m)
        p.scale=(1.18,1.124,1.)
        shoes(s,g,p,'geta')
        a=pos+m@Z*92
        d=unit(k-a)
        sweep('Tabi   /   shaft',g,[pos+m@Z*83,a+d*103,k],lambda t:mix(39,61,t),darkleather,CONTROL,k=28,n=22,sub=1)
        h,F=vambrace('Suneate'+side(s),g,CONTROL,a+d*7,k-d*109,45.23,69.41,face=m@(-Y),main=gun,band=bronze,trim=brass,count=10,swirl=.131*s)
        for i,z in enumerate([.238,.566,.802]):
            for j in range(2):
                braid('Suneate   /   dyed hide',g,h,lambda t:F(t*tau,z+.022*sin(t*tau*2+j*.741)+.018*j,7.81),4.137,palette=wax if j==0 else hemp,loop=True,thread=False)
        hakama(g,CONTROL,s,hip,k,a)
    phase('Geta')
