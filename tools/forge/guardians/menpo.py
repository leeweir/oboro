"""The red menpō. Built in local space around a line through the eye sockets."""
from finish import *
lacquer=forge('Shuten   /   oxidised cinnabar',0x8f2115,.365,.354,coat=.261,scale=96,wear=.52,under=0xe4a162,depth=.077,vert=True)
cheek=forge('Shuten   /   polished ridges',0x832015,.369,.399,coat=.231,scale=109,wear=.281,under=0xcb8c41,depth=.056)
edge=forge('Shuten   /   lip',0x9e2b18,.34,.393,coat=.246,scale=96,depth=.061)
cut=forge('Shuten   /   burnt recess',0x401114,.429,.418,coat=.217,scale=77)
brow=forge('Shuten   /   raised brow',0x571416,.359,.537,coat=.327,scale=87,wear=.381)
# z, half span, front, back
sections=[
    (-130,3,-92,-67),(-126,21,-109,-44),(-115,38,-117,-8),
    (-108,48,-113,3),(-92,68,-108,31),(-63,79,-105,65),
    (-44,83,-102,79),(-21,89,-101,85),(0,91,-101,89),
    (19,93,-105,97),(42,96,-102,105),(82,86,-77,104),
    (114,52,-33,72),(133,4,12,30)]
def base(a,z):
    w,f,b=[hermite(z,sections,k) for k in (1,2,3)]
    return (f+b)*.5-(b-f)*.5*max(0,1-(a/w)**2)**.412
def relief_at(a,z):
    g=gauss
    # chisel marks and ridge lines of the lower half
    orbit=g(((a-40)/27)**2)*g((z-(a-40)*.243)/15.5)
    bridge=g(a/13)*g((z+20)/25)
    brow=g((z-14-.37*(a-35))/11)*g(((a-33)/43)**2)
    lid=g((z+13-.163*(a-31))/4)*g(((a-40)/23)**2)
    cheekbone=g(((a-60)/22)**2)*g((z+26-.32*(a-55))/14)
    cutline=-24-max(0,a-20)**1.52*.29
    scowl=g((z-cutline)/(2.4+.133*max(0,a-22)))*g(((a-34)/19)**2)
    muzzle=g(((a)/37)**4)*g((z+59)/17)
    chin=g((a/20)**2)*g((z+107)/17)
    root=g(((a-49)/13)**2)*g((z+83)/16)
    lip=g(((a)/29)**4)*g((z+76+.16*a)/13)
    corner=g((a-24)/4.2)*g((z+82)/15)
    seam=g((a-70+.23*(z+39))/3)*g((z+60)/16)
    d=(15.5*orbit-21*bridge-15*brow+2.65*lid-15*cheekbone+7.3*scowl
        -7*muzzle-8*chin-10*root-4*lip+6*corner+4*seam)
    d-=3.1*g((a-24)/5)*g((z+111)/16)
    d+=2.4*g(a/1.61)*g((z+111)/11)
    d+=1.8*g((a-10.5)/2.1)*g((z+61)/8)
    k=.92-.887*orbit-.74*scowl-.68*corner-.62*seam-.19*lip
    k+=.296*cheekbone+.248*bridge+.295*chin+.159*root
    k*=1-.75*ramp(-22,12,z)
    return d,clamp(k,.048,1.38)
def atface(x,z,project=0):
    a=abs(x);w=hermite(z,sections,1)
    d,k=relief_at(a,z)
    return V((x,base(a,z)+d*ramp(w,w*.82,a)-project,z))
def face(p):
    g=C1+'/1.1   |   赤鬼面'
    def mask(u,v):
        z=mix(-130,133,v)
        w,f,b=[hermite(z,sections,k) for k in (1,2,3)]
        a=(u-.5)*tau
        x=w*sin(a)
        if cos(a)>0:
            return atface(x,z)
        return V((x,(f+b)*.5-(b-f)*.5*cos(a),z))
    def tone(u,v,q):
        d,k=relief_at(abs(q.x),q.z)
        val=mix(.12,k,ramp(-9,-51,q.y))
        return (val,val**1.362,val**1.651)
    grid('Menpō   |   押出 • 朱漆面',g,mask,236,152,lacquer,wrap=True,par=p,paint=tone,n=1)
    # fitted muzzle and opening. Shape in elevation is wider at the bottom.
    def panel(name,rows,mt,cols=48,rows_n=32,wave=None):
        def fn(u,v):
            a=u*2-1
            z=mix(rows[0][0],rows[-1][0],v)
            w,yp,yc=[hermite(z,rows,i) for i in (1,2,3)]
            h=0 if not wave else wave(a,z)
            return V((w*a,mix(yc,yp,(1-abs(a)**1.71)**.56)+h,z))
        return grid(name,g,fn,cols,rows_n,mt,par=p,thick=2,n=1)
    panel('Tengu ridge   |   nasal boss',[(-64,2,-116,-111),(-57,10,-134,-105),
        (-50,25,-145,-98),(-41,30,-152,-100),(-30,26,-146,-102),
        (-24,21,-141,-103),(-17,17,-134,-96),(-2,10,-120,-101),(12,7,-113,-94)],cheek,
        wave=lambda u,z:4.8*gauss((abs(u)-.545)/.156)*gauss((z+41)/14)-2.9*gauss(u/.146)*gauss((z+32)/19))
    corner=LineSet('Noh   |   cast recesses',g,[cut,void,bronze,brass,cheek,edge],res=1,par=p)
    for s in both:
        def Q(x,y,z):return V((x*s,y,z))
        def R(x,z,h):return atface(x*s,z,h)
        def ridge(pts,r,idx,sm=22):corner.add(smooth([Q(*a) for a in pts],sm),r,idx)
        def trace(points,offset,rs,idx):
            cp=outline(points,9)
            corner.add([R(a,b,offset) for a,b in cp],rs,idx)
        # Sculpted recess of each ala
        orb('Ala'+side(s),g,Q(18,-121,-43),(13.5,11.5,10.3),cheek,M=rz(s*.273)@ry(-s*.145),par=p)
        orb('Bore'+side(s),g,Q(18,-131.3,-48.2),(8.5,3.53,4.1),void,M=rz(s*.461)@ry(-s*.23)@rx(.576),par=p)
        ridge([(9,-140,-50),(14,-137.9,-44),(20,-134,-43),(24,-130,-45),(25,-127,-51)],lambda t:1.21+1.26*arch(t),4)
        ridge([(11,-132,-25),(18,-122,-25),(30,-106,-32),(40,-98,-49),(44,-95,-63)],lambda t:3.56*arch(t)**.436+.4,0)
        # Upper jaw joins the cheek. Ink collects below the raised edge.
        ridge([(13,-130,-22),(22,-116,-25),(34,-105,-32),(42,-101,-45),(52,-92,-51),(65,-81,-47),(78,-58,-39)],
              lambda t:5.2*arch(t)**.548+.6,4)
        ridge([(14,-132,-21),(21,-117,-23),(32,-109,-31),(39,-104,-41),(46,-98,-49)],lambda t:.39+1.071*arch(t),5)
        ridge([(29,-106,-70),(39,-100,-53),(50,-100,-39),(68,-85,-28),(78,-62,-19),(79,-51,-9)],lambda t:2.14+4.9*arch(t),4)
        ridge([(33,-105,-68),(44,-104,-48),(55,-96,-38),(75,-72,-26)],lambda t:.4+1.29*arch(t),5)
        ridge([(45,-92,-56),(54,-90,-49),(69,-77,-43),(77,-64,-39)],lambda t:3.91*arch(t)**.6,0)
        trace([(6,-51),(12,-60),(18,-63),(25,-71),(30,-91)],2.36,lambda t:1.76+2.94*arch(t),4)
        ridge([(7,-126,-119),(20,-120,-119),(36,-112,-111),(53,-98,-97),(64,-77,-81)],lambda t:.7+4.7*arch(t)**.34,4)
        ridge([(5,-128,-113),(25,-121,-117),(36,-112,-110),(54,-98,-92)],lambda t:.42+1.42*arch(t),5)
        # Black shadow at the root of the two ivory tusks
        orb('Socket'+side(s),g,Q(38,-109,-82),(12,7,13.2),cut,M=ry(s*.333),par=p)
        ridge([(32,-110,-95),(30,-114,-87),(34,-115,-74),(44,-105,-72),(49,-102,-80)],lambda t:1.69+1.54*arch(t),3)
        sweep('Ivory   |   下牙'+side(s),g,[Q(33,-108,-83),Q(39,-118,-84),Q(53,-130,-85),Q(66,-135,-82),Q(77,-134,-75)],fit([(0,8.24),(.3,7.41),(.58,4.9),(1,.31)]),bone,p,n=22,k=12)
        sweep('Ivory   |   上牙'+side(s),g,[Q(54,-103,-89),Q(56,-107,-78),Q(60,-110,-62),Q(59,-113,-49)],lambda t:5.92*(1-t)**.7+.36,bone,p,n=18,k=14)
        eyes(g,p,s)
    # A tight, downturned mouth, seen from above and below
    def mouth(u,v):
        t=u*2-1
        return V((33*t,-119+6*t*t+1.2*sin(v*pi),-75-7*t**6+v*6.7))
    grid('A closed oath   |   唇缝',g,mouth,32,6,void,par=p,thick=2.35)
    for k in both:
        pts=[V((32*t,-120.1+7.1*t*t,-71.7-5.7*t**4-3.3*t**6+k*4.82+(1.76*abs(sin(1.29*pi*t)) if k>0 else -.93))) for t in np.linspace(-1,1,52)]
        corner.add(pts,lambda v:4.9*arch(v)**.43+.3,4 if k>0 else 5)
        corner.add([q+V((0,-3.7,k*1.95)) for q in pts],lambda v:1.02*arch(v),5 if k>0 else 4)
    corner.add(smooth([(-34,-110,-100),(-25,-114,-95),(-15,-121,-90),(0,-122,-89),(15,-121,-90),(25,-114,-95),(34,-110,-100)],36),lambda t:2.68*arch(t),0)
    # lower border and leather lining
    for s in both:
        cp=[(0,-104,-127),(25,-101,-125),(46,-88,-110),(71,-55,-84),(85,-29,-33),(90,-23,6)]
        corner.add(smooth([(x*s,y,z) for x,y,z in cp],36),1.61,2)
        for i in range(4):
            k=i/3
            orb('Mounting pin'+side(s),g,V((s*(84-20*k),-49-18*k,-18-61*k)),2.7,brass,12,8,par=p)

def eyes(g,p,s):
    def q(x,y,z):return V((x*s,y,z))
    sub=g+'/1.2   |   火眼'+side(s)
    # Upper and lower margins share the same corners, leaving an actual
    # diamond shaped aperture inside the socket.
    def frame(u,v):
        x=19+44*u
        h=arch(u)**.62
        z=-6.8+u*14.81+(v-.5)*11.6*h-.94*h
        y=-107.73+(x-17)*.387-3.54*h+1.05*(2*v-1)**2
        return q(x,y,z)
    grid('Socket enamel'+side(s),sub,frame,29,8,coal,par=p,thick=2,flip=s<0)
    orb('Deep orbit'+side(s),sub,q(40,-95,.4),(27,5.4,13.7),void,32,16,M=rz(s*.349)@ry(-s*.313),par=p)
    c=frame(.465,.474)-Y*1.47
    orb('Amber'+side(s),sub,c,(6.42,2.81,4.45),ember,28,14,M=rz(s*.282)@ry(-s*.286),par=p)
    orb('Cat pupil'+side(s),sub,c-Y*2.91-X*(s*.6),(1.29,.68,4.36),void,M=rz(s*.216),par=p)
    orb('Flint'+side(s),sub,c-Y*3.45-X*2.4+Z*2,(2.07,.84,1.19),glint,16,8,par=p)
    for i in both:
        b=1 if i>0 else 0
        pipe('Waterline'+side(s),sub,samples(lambda t:frame(t,b)-Y*.735+Z*(i*2),34),lambda t:.67+2.73*arch(t)**.428,black,p)
    def band(name,pts,rad,mt,norm):
        sweep(name+side(s),sub,[q(*r) for r in pts],rad,mt,p,n=31,k=16,normal=norm,sub=1)
    band('Ridge   |   怒眉',[(1,-109,24),(11,-118,10),(26,-114,7.5),(45,-105,13),(62,-94,23),(76,-68,31),(81,-46,40)],
        lambda t:(2+8.8*arch(t)**.46,4+6.6*arch(t)**.48),brow,-Y)
    band('Welt',[(11,-115,-1),(13,-113,-10),(27,-108,-16),(46,-97,-15),(63,-86,-9),(71,-76,4),(73,-66,17)],
        lambda t:(1.02+3.4*arch(t)**.5,1.2+3.1*arch(t)),cheek,-Y)
    for i in range(2):
        pipe('Gilded furrow'+side(s),sub,[q(8,-125,13-i*3),q(20,-125,9-i*3),q(45,-115,16-i*3),q(63,-102,24-i*3),q(76,-75,31-i*3)],lambda t:.15+.77*arch(t),bronze if i else cut,p,26)



from metalwork import mon,collar,flecks
def helm(p):
    g=C2+'/2.1   |   筋兜'
    # A 24 ribbed bowl. Each plate has its own relief and a row of peened rivets.
    ridge=LineSet('Hachi   |   二十四筋',g,[iron,bronze,brass,gun,gold],res=1,par=p)
    studs=Batch('Hoshi   |   星铆',g,[gold,brass,bronze,pewter],p)
    count=24
    def bowl(a,v,extra=0):
        t=v*pi*.493
        r=1+.023*(1-cos(count*a))-.011*(1-cos(2*count*a))*.41
        return V((sin(a)*(111*r*cos(t)+extra),-cos(a)*(123*r*cos(t)+extra)-6+19*sin(t),39+129*sin(t)+extra*v))
    shell('Kurokabuto   |   黑铁鉢',g,bowl,240,41,iron,p,thick=4)
    for i in range(count):
        t=i*tau/count
        pts=samples(lambda v:bowl(t,v*.916,1),24)
        ridge.add(pts,lambda v:mix(3.1,.69,v),1 if i%3 else 3)
        for s in both:
            ridge.add(samples(lambda v:bowl(t+s*.023,v*.862,1.53),22),lambda v:mix(.796,.46,v),2 if i%3==0 else 3)
        for j in range(4):
            v=.065+.183*j
            studs.bead(bowl(t,v,3.1),2.19-.186*j,1 if j%2 else 2)
    for j in range(3):
        pt=lambda t:bowl(t*tau,0,1.9)+Z*[1,-4,-10][j]
        ringlines(ridge,pt,[3.7,4.4,2.71][j],[2,0,1][j],98)
    # The top knot and gold shaped washers
    mon('Tehen   |   八幡座',g,V((0,13,168)),39,p,M=I,dome=.211,raised=.116)
    barrel('Lily knob',g,(0,13,171),[(0,12),(6,13),(8,11),(13,8),(16,11),(20,9),(22,6),(24,3)],brass,p,bev=.7)
    # Raked and scalloped peak, with thick lower edge
    def peak(u,v,dy=0):
        a=(u-.5)*2.034
        ripple=6.21*gauss(a/.097)
        x=sin(a)*(119+16*v)
        y=-cos(a)*(129+41*v)-1.3
        z=35-(14.2+3.1*abs(sin(3*a)))*v+ripple*v**3+5.75*sin(pi*v)-3*sin(a)**2
        return V((x,y+dy,z))
    grid('Mabizashi   |   眉庇',g,peak,79,14,gun,par=p,thick=4,bev=1.07,flip=True)
    for t,m,r in [(.001,2,2.89),(.948,1,1.27),(1,2,2.06)]:
        ridge.add(samples(lambda u:peak(u,t,-.704),72),r,m)
    for s in both:
        ridge.add(samples(lambda v:peak((s+1)/2,v),16),2.12,1)
        for t in range(3):
            studs.bead(peak(.5+s*(.162+t*.139),.39)-Y*1.3+Z*2.3,3.11,1)
    mon('Mabizashi   |   莳绘',g,V((0,-155,32)),14,p,M=rx(.926),raised=.131)
    def disc(name,c,r,h,mt):
        orb(name,g,c,(r,h,r),mt,42,24,par=p)
    # Three leaf mount and carved jewel setting
    for s in both:
        ridge.add(smooth([(0,-131,27),(s*16,-137,37),(s*33,-130,62),(s*26,-115,92),(0,-106,108)],33),lambda t:1.27+2.9*arch(t),2)
    disc('Stand • metal',(0,-127,72),36,13.6,bronze)
    for h,r,t,m in [(-134,31.4,3.11,brass),(-138,29.5,1.84,bronze),(-140,27.5,1.83,gold)]:
        hoop('Fukurin • bead seat',g,V((0,h,72)),r,t,m,front,54,9,par=p)
    for k in range(34):
        a=tau*k/34
        studs.bead(V((31.6*sin(a),-137.1,72+31.6*cos(a))),1.19,0)
    disc('Hōju   |   额心石',(0,-140,72),26.3,19,forge("Deep garnet",0x85020a,.196,.232,scale=57,coat=.51,depth=.043))
    studs.finish()
    for s in both:horn(p,s)
    skirt(p)

def horn(p,s):
    g=C2+'/2.2   |   弦月角'+side(s)
    # In side elevation each horn sweeps back above the tehen boss.
    c=[(67,-79,62),(102,-99,66),(154,-105,78),(218,-99,109),(267,-75,158),
       (289,-41,212),(291,7,273),(274,44,331),(240,82,383),(200,113,421),(158,139,449)]
    controls=[(x*s,y,z) for x,y,z in c]
    a=joint('Kuwagata'+side(s),g,V(controls[0]),par=p)
    v0=V(controls[0]);path=[V(q)-v0 for q in controls];fn=sbez(path)
    def radius(t):
        return hermite(t,[(0,30.6),(.109,27.9),(.291,24.74),(.52,18.73),(.738,11.62),(.901,5.56),(1,.45)])
    def norm(t):
        return axial(fn(t+.0001)-fn(t-.0001))
    surface=forge('Moon horns   |   foil over horn',0xd59a50,.315,.879,wear=.428,under=0xf0c575,depth=.097,vert=True)
    def ring(t):
        return t*16.2+t*t*5.71
    def contour(theta,t):return (1+.009*sin(theta*9+2*t)+.0021*sin(theta*37)+.014*abs(sin(pi*ring(t)))**.43)
    def paint(theta,t,pos):
        k=.77+.228*sin(pi*t*.82)-.16*gauss((t-.096)/.08)+.147*cos(theta*5)*.16
        k*=.822+.178*abs(sin(pi*ring(t)))**.31
        return (k,k,k*.934)
    sweep('Gilt horn   |   锻片'+side(s),g,fn,radius,surface,a,n=195,k=36,normal=-Y,rel=contour,paint=paint)
    for i in range(20):
        t=(sqrt(16.2**2+4*5.71*(i+1))-16.2)/(2*5.71)
        r=radius(t)
        M=norm(t)
        for k in [0,1]:
            hoop('Horn   |   环箍',g,fn(t+.0018*k),r*1.001,r*(.026 if not k else .019),bronze if not k else foil,M,36,7,par=a)
    collar('Root   |   角元',g,fn(.005),fn(.145),33,a,bronze,brass,True)
    collar('Root • reinforcement',g,fn(.124),fn(.163),29.3,a,gun,gold)

def skirt(p):
    g=C2+'/2.3   |   吹返 • 护颈'
    # Neck lames wrap around the hair, leaving a large open crescent at the cheeks.
    laces=LineSet('Odoshi   |   缀带',g,[cords[0],cords[2],cords[4],bronze,brass,gun,gold],res=1,par=p)
    pegs=Batch('Kabuto • rivets',g,[gold,brass,bronze],p)
    for j in range(4):
        def plate(u,v,off=0):
            a=1.076+u*(tau-2.152)+.078*(j+v)*(1-2*u)
            k=(j+1-v)
            x=(119+19.71*k+off)*sin(a)
            y=-cos(a)*(140+27.9*k+off)+23.9+6*k
            z=36-37.7*j-45.3*(1-v)+6.2*cos(a)-2*cos(12*a)*sin(pi*v)
            z-=11.3*(1-cos(a))**2*.39
            return V((x,y,z))
        grid('Shikoro   |   %02d'%(j+1),g,plate,94,6,iron,par=p,thick=5.7,bev=1.3)
        for h,r,k in [(.014,3.44,3),(.073,1.74,4),(.824,1.6,5)]:
            laces.add(samples(lambda t:plate(t,h,1.92),101),r,k)
        for i in range(17):
            t=.012+.976*i/16
            laces.add(samples(lambda v:plate(t,v,2.93),8),1.44,3)
            for v in [.222,.743]:pegs.bead(plate(t,v,3.68),2.49,1)
            if j<3 and i%2==0:
                for s in both:
                    t1=t+s*.0067
                    laces.add([plate(t1,.37,3),plate(t1,.23,6),plate(t1,.05,8),plate(t1,-.16,6),plate(t1,-.206,1)],2.191,1)
    for s in both:
        for j in range(2):
            def lam(u,v,o=0):
                a=.814+.684*u
                k=j+1-v
                return V((s*((118+20.5*k+o)*sin(a)+11),-cos(a)*(137+17*k+o)+5,34-29*j-35*(1-v)+9*sin(pi*u)-8*(1-u)**3))
            grid('Fukigaeshi'+side(s),g,lam,31,9,gun,par=p,thick=6.1,flip=s<0,bev=1.53)
            for h in (0,1):
                laces.add(samples(lambda t:lam(t,h,1),29),2.98,4 if not h else 3)
                laces.add(samples(lambda t:lam(h,t,1),13),2.4,3)
            for i in range(5):pegs.bead(lam(.12+.19*i,.49,2),2.5,1)
    pegs.finish()
