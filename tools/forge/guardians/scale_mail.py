"""Lacquer scales, a diagonal rosary, shoulder coverts and the knot of four leaves."""
from plumage import *
from metalwork import mon,lugs
from bindings import braid,crossed,fringe
from kariginu import wind,collar,tails
blue=forge('Geese   /   old iron-blue',0x393a4c,.438,.538,wear=.48,under=0xaa8b67,burn=0x103140,depth=.162,scale=93,vert=True)
patina=forge('Geese   /   blackened bronze',0xa67a4e,.421,.679,wear=.514,under=0xd8b682,depth=.101,scale=117)
def shape(a,z,h=0):
    keys=[(-105,164,128),(-51,151,111),(0,149,108),(72,157,113),(155,182,135),(230,193,145),(292,188,127),(331,151,108),(356,122,86),(380,78,71),(396,59,57)]
    x,y=hermite(z,keys),hermite(z,keys,2)
    q=pwr(sin(a),.912)
    v=pwr(cos(a),.971)
    return V(((x+h)*q,-(y+h)*v+6-z*.034,z))
def corslet(p):
    g=C4+'/4.2   |   雁行胴'
    lp=LineSet('Hato   /   welt',g,[bronze,patina,gold,iron,black],res=1,par=p)
    lower=Batch('Hato   /   studs',g,[bronze,brass,gold],p)
    def shell_suit(a,v):
        z=-96+(406+40*ramp(.671,-.211,cos(a)))*v+41*ramp(.75,.965,v)*abs(sin(a))**.817
        return shape(a,z,-15.5*ramp(.586,.869,v)+3.141*cos(11*a-v*27)+3.93*sin(3.7*v*tau+2*sin(5*a)))
    shell('Juban   /   night silk',g,shell_suit,90,80,wind,p,n=1,thick=1.973,paint=lambda u,v,q:(.592+.344*arch(v),)*3)
    from anatomy import male
    orb('Neck   /   throat',g,V((0,-38,381)),(61,71,103),male,44,27,par=p)
    orb('Kariginu   /   undertunic',g,V((0,-66,293)),(96,74,84),crepe,36,24,par=p)
    collar(p,base=Z*358)
    def foundation(a,v):
        z=-64+v*(349+35*abs(sin(a))**3+26*ramp(-.2,-1,cos(a)))
        return shape(a,z,6.)
    shell('Do   /   backing',g,foundation,76,28,black,p,n=1,thick=6.67)
    # Seven flexible rows. Alternate pointed scales with over-and-under tips at the sides.
    for i in range(6):
        for k in range(10):
            ang=tau*k/10
            f=abs(cos(ang))
            if i==5 and f<.762:continue
            def edge(u,v,pad=0):
                w=tau/10*(1.055+.046*v)
                a=ang+(u-.5)*w
                b=abs(2*u-1)
                valley=32.54*(1-(.075+b**1.711)**.637)
                dr=24*abs(sin(a))**1.671+6.8*cos(4*a)+19.641*(k%2)
                t=min(1,(i+v)*.213)
                z=(i*52.1+v*74-43.1)+dr+27*t-1.067*valley
                if i==5:
                    z=mix(z,291+31*abs(sin(a))**1.8+26*ramp(-.2,-1,cos(a)),v)
                layer=8.2+13.1*(1-v)+4.61*arch(u)-1.666*b**2
                layer+=4.17 if k%2==0 else .18
                return shape(a,z,layer+pad)
            def tintscale(u,v,q):
                t=clamp(1-.593*v+.571*gauss((v-.036)/.061)-.342*ramp(.7,1,abs(2*u-1)))
                return (t,t,t*1.057)
            grid('Gankō   /   kote %02d · %02d'%(i+1,k+1),g,edge,20,13,blue,par=p,n=1,thick=4.073,rim=iron,paint=tintscale)
            lp.add(samples(lambda u:edge(u,.006,1.21),26),1.641,1)
            lp.add(samples(lambda u:edge(u,.039,1.191),26),.679,3)
            for u in (.014,.986):
                lp.add(samples(lambda v:edge(u,v,1.06),19),1.16,0)
            for n,u in enumerate((.056,.13,.5,.879,.949)):
                lower.bead(edge(u,.139+(n%2)*.081,1.972),2.367 if n%2==0 else 1.62,1 if n!=2 else 2)
            if i==5:lp.add(samples(lambda u:edge(u,1),28),2.41,1)
    for s in both:
        pts=[V((s*173,-23,133)),V((s*167,-88,200)),V((s*148,-115,281)),
              V((s*124,-94,331)),V((s*131,-34,361)),V((s*126,43,358)),V((s*151,94,302)),V((s*171,84,203)),V((s*179,23,153))]
        sweep('Do   /   armhole binding',g,pts,(8,16),darkleather,p,n=61,k=16,sub=1)
        for i in [0,1]:
            lp.add(smooth([a+X*(s*9.3*i) for a in pts],68),1.691,0 if i else 4)
    lower.finish()
def juzu(p):
    g=C4+'/4.3   |   念珠'
    ros=joint('Prayer staff   |   念珠',g,par=p)
    # Fitted to sit over the plates, not through the throat.
    guide=[(-173,-56,387),(-141,-107,377),(-116,-163,338),(-49,-199,280),
           (16,-209,206),(81,-182,152),(144,-133,106),(190,-87,71),(204,-11,64),
           (196,76,68),(156,127,104),(52,166,185),(-42,172,238),(-126,123,301),(-151,86,341),(-143,29,381)]
    pts=arc(guide,29,True)
    pipe('Juzu   /   thread',g,smooth(pts,126,True),7.621,wax[0],ros,loop=True)
    ebony=forge('Juzu   /   old jet',0x242332,.31,.253,wear=.124,under=0x976a49,coat=.32)
    ivory=forge('Juzu   /   bone beads',0xd5b99a,.364,.028,wear=.273,under=0x7f5341,coat=.13)
    lines=LineSet('Juzu   /   inlay',g,[bronze,gold,brass],res=1,par=ros)
    for j,a in enumerate(pts):
        b=pts[(j+1)%len(pts)]
        m=align(b-pts[j-1])
        walnut=j in (4,7,13,19,24)
        r=27.27 if walnut else 26.3
        orb('Juzu   /   '+('ivory' if walnut else 'onyx'),g,a,(r,r,r*.941),ivory if walnut else ebony,32,22,M=m,par=ros)
        for s in both:
            center=a+m@Z*(s*r*.881)
            ringlines(lines,lambda t:center+m@radial(t*tau)*(.432*r),1.517,2,24)
        barrel('Juzu   /   spacer',g,(a+b)/2,[(-7,8),(-5,10.2),(-2.1,9),(2,9),(5,10.2),(7,8)],brass,ros,M=axial(b-a),seg=16,bev=.777)
        if walnut:
            for i in range(6):
                t=i*tau/6
                normal=m@radial(t);axis=align(normal)
                c=a+normal*(r-.326)
                orb('Juzu   /   eye',g,c,(3.247,3.245,1.287),iron,12,6,M=axis,par=ros)
                ringlines(lines,lambda u:c+(axis@radial(u*tau))*3.61,.694,0,13)
            for j0 in [-1,1]:
                ringlines(lines,lambda t:a+m@(Z*(6.77*j0+2.8*sin(t*tau*6))+radial(t*tau)*25.92),.617,0,77)
def shoulders(p,s):
    g=C4+'/4.4   |   羽披'+side(s)
    a=joint('Scapular'+side(s),g,par=p)
    rng=Random(8632+s)
    l=groupstrands(g,a)
    # The tract fans around the shoulder, in four rows of graded lengths.
    for row in range(4):
        n=[17,15,13,11][row]
        for j in range(n):
            u=j/(n-1)
            q=mix(-1.29,1.53,u)+rng.uniform(-.057,.058)
            d=V((s*cos(q),sin(q),0))
            tangent=V((-s*sin(q),cos(q),0))
            broad=arch(u)**.64
            length=(135+58*broad)-row*28.103
            fall=(158+21*broad)-row*45.119
            start=V((s*(117+11.51*(3-row)),12,368+row*6.3))+d*(21+6.1*row)+tangent*rng.uniform(-6.,7.)
            offset=tangent*rng.uniform(-18.12,12)+Z*rng.uniform(-23,10)
            f=unit(d+Z*.728)
            stem=[start,start+d*length*.346+Z*(.063*length-.09*fall),
                start+d*length*.682-Z*fall*.296+offset*.42,
                start+d*length*.938-Z*fall*.756+offset*.697,
                start+d*length-Z*fall+offset]
            feather('Mantle   /   rain feather',g,a,stem,24.13-row*1.881,normal=f,style=rng.choice([0,1,2,2,3]),
                 seed=rng.randrange(42152),lines=l,point=.623,split=.737,shine=1.31,arrow=.667,twist=rng.uniform(-.42,.421),detail=1.314)
def obi(p):
    g=C6+'/6.1   |   四叶结'
    def belt(q,z,h=0):
        return shape(q,z,32.4+h+5.163*cos(3*q+z*.259)+2.471*sin(q*18+z*.077))
    shell('Obi   /   wrapped',g,lambda q,v:belt(q,mix(-58,68,v)),151,39,lining,p,n=1,thick=5.71,paint=lambda u,v,q:(.667+.36*arch(v),)*3)
    for i in range(5):
        def path(t):
            q=t*tau
            return belt(q,(-2+i)*21.39+19.841*sin(2*q+2.718*i)+7.42*cos(3*q+1.672*i),13.472+4.614*cos(2*q+i))
        braid('Obi   /   crimson',g,p,path,16.677 if i%2==0 else 15.126,plies=4,pitch=6.741,loop=True)
    b=joint('Knot   /   四叶',g,V((0,-203,8)),front,p)
    for j in range(4):
        def tip(u,v,h=0):
            a=u*2-1
            w=22.847*(.037+arch(v)**.847)+.147
            d=4.268*arch(v)+9.761*(.862-abs(a))*arch(v)**.736+.243+3.46*max(0.,a)**2
            return rz(j*pi*.5+.817)@V((a*w,78*v+3.214*abs(a),d+h-1.268*j))
        grid('Obidome   /   four leaves',g,tip,21,30,brass,par=b,n=1,thick=7.033,rim=bronze)
        for k in [0,.5,1.]:
            pipe('Leaf   /   rib',g,samples(lambda t:tip(k,t,1.486),32),2.16,gold,b)
        for k in range(1,7):
            for s in both:
                pipe('Leaf   /   vein',g,samples(lambda t:tip(.5+s*t*.467,.09*k+.234*t+.061,.712),12),.821,bronze,b)
    mon('Obidome   /   stud',g,Z*12.4,16,b,M=I,petals=6)
    for s in both:
        path=[(s*9,-163,14),(-31+12*s,-209,-47),(-51+13*s,-218,-118),(-63+s*16,-238,-169),(-49+s*18,-254,-223-44*s)]
        braid('Cord'+side(s),g,p,path,9.418,plies=4,pitch=5.91)
        fringe('Double tassel'+side(s),g,p,V(path[-1]),112.41,23.9,seed=314+s,drift=X*(-19*hero+s*5),count=95)
        path=[(-21,-164,0),(122*s,-156,-51),(s*207,-124,-87),(s*237,-164,-117)]
        if s>0 and hero:path=[(-21,-164,0),(104,-207,-12),(168,-284,-38),(199,-277,-49)]
        braid('Cord end'+side(s),g,p,path,12.631,plies=3,pitch=6.219)
        fringe('Cord end   /   silk',g,p,V(path[-1]),71,17,drift=V((s*18,-16,14)),thimble=True,seed=612+s,count=37)
def dress(p):
    corslet(p)
    tails(p,raised=hero)
    obi(p)
    juzu(p)
    for s in both:shoulders(p,s)
    phase('Hato')
