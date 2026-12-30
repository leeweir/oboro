"""The plates are built over curved patterns, not planar rectangles.
Each row carries its own returns, triangular corner studs, and odoshi.
"""
from finish import *
from metalwork import mon,flecks
from bindings import braid,bow,fringe,crossed
lacqs=[
    forge('Kozane   /   red oxide',0x681e1c,.453,.496,wear=.801,under=0xc2804f,coat=.141,scale=102),
    forge('Kozane   /   persimmon',0x7d211d,.431,.528,wear=.686,under=0xa36743,coat=.179,scale=92),
    forge('Kozane   /   mulberry',0x581819,.443,.484,wear=.713,under=0xad7449,coat=.184),
    forge('Kozane   /   soot',0x481c22,.423,.535,wear=.754,under=0x955434,coat=.203,scale=145),
    forge('Kozane   /   black return',0x24191c,.361,.65,wear=.458,under=0x775337,coat=.216),
    forge('Kozane   /   tempered edge',0x995335,.369,.705,wear=.621,under=0xf1bd7e,coat=.237)]
def row(g,p,label,fn,n,*,nu=48,h=78,k=4.1,flip=False,seed=244,depth=1,lacquer=lacqs,edges=True,loop=False):
    rng=Random(seed)
    def F(u,v,off=0):return fn(u,v,off)
    vcount=6
    grid(label+'  /  backing',g,lambda u,v:fn(u,v,-.6),nu,vcount,lacquer[4],thick=5.6*depth,par=p,flip=flip,bev=1.16*depth,wrap=loop)
    plate=Batch(label+'  /  kozane',g,lacquer,p)
    cordsA=LineSet(label+'  /  raised edges',g,[bronze,brass,lacquer[5],lacquer[4],gold],res=1,par=p)
    ties=LineSet(label+'  /  lacing',g,[cords[0],cords[1],cords[2],cords[4],wax[1],wax[0]],par=p,res=1)
    stars=Batch(label+'  /  rivets',g,[brass,bronze,gold,copper,cords[4]],p)
    # narrow channels between overlapping scales, continuous underplate
    for i in range(n):
        lift=rng.uniform(1.8,3.52)*depth
        idx=rng.choice([0,0,0,1,1,1,1,2,2,2,3])
        def curve(u,v):
            a=(.041+.926*u)+(.067*(.5-u))*abs(2*v-1)**6
            b=(.067+.863*v)+(.091*(.5-v))*abs(2*u-1)**6
            return fn((a+i)/n,b,lift+depth*(.764*arch(u)+.92*cos(pi*v*.5)))
        plate.grid(curve,6,6,idx,flip=flip)
        if edges:
            for a in (.024,.982):
                cordsA.add(samples(lambda t:curve(a,t),8),.766*depth,2 if i%3 else 0)
        u=(i+.5)/n
        for j in (0,1):
            if j and not edges:continue
            stars.bead(fn(u,.179 if not j else .848,lift+1),2.568*depth,rng.choice([0,1,0,3]))
        if i or loop:
            # bow binding rolls over the lower edge into the back
            u=i/n
            for sign in both:
                a=u+sign*.055/n
                ties.add([fn(a+.018/n,.714,1.5),fn(a,.612,3.9),fn(a,.419,4.8),fn(a,.206,4.6),fn(a,.174,2)],1.835*depth,1 if i%3 else 4)
            ties.add([fn(u-.051/n,.24,2),fn(u-.039/n,.178,4.5),fn(u,.054,4),fn(u,0,3.6),fn(u,-.021,1.53),fn(u,-.024,-2.81),fn(u,.009,-6.86)],2.18*depth,2 if i%2 else 1)
            stars.bead(fn(u,.232,4.1),1.9*depth,2)
    for v,t,m in [(0,k,3),(.014,k*.42,1),(.071,k*.33,0),(.904,k*.39,2),(.982,k*.91,3)]:
        cordsA.add(samples(lambda t:fn(t,v,1.873 if m!=3 else -.632),nu,loop),t*depth,m,loop)
    if not loop:
        for u in (0,1):
            cordsA.add(samples(lambda t:fn(u,t,0),11),k*depth*.82,0)
            cordsA.add(samples(lambda t:fn(u,t,2.88),11),k*depth*.32,1)
            for v in (.134,.838):
                stars.bead(fn(.042+.916*u,v,4),3.48*depth,rng.choice([0,1,2]))
    stars.finish()
    plate.finish(thick=3.211*depth,rim=bronze,bev=1.02*depth)
    return fn
def torso_profile(a,z,d=0):
    keys=[(-180,199,143),(-77,203,153),(-14,189,139),(61,205,157),(183,225,184),(283,232,181),(326,226,171),(394,188,143),(432,126,123),(492,82,77),(549,74,66)]
    w,h=[hermite(z,keys,i) for i in (1,2)]
    return V(((w+d)*pwr(sin(a),.906),-(h+d)*pwr(cos(a),.913)-11*sin(z*.006),z))
def torso(p):
    g=C4+'/4.1   |   胴丸'
    def shirt(a,v):
        z=mix(-196,535,v)
        d=-6+4*sin(16*a+z*.027)+5*sin(33*a-z*.0063)
        return torso_profile(a,z,d)
    shell('Undercoat   /   quilted',g,shirt,128,61,crepe,p,thick=4)
    # Collar: crossed folds, front edge of each touches the neck.
    for s in both:
        def wrap(u,v):
            a=mix(-.403,pi+.003,u)*s
            z=mix(341+28*v,382+76*v,ramp(-.314,1.372,a*s))+19*min(1.4,a*s)
            z+=31*ramp(.05,1.595,a*s)
            return torso_profile(a,z,7+7*sin(pi*v)-4*cos(v*3*pi)+s*2.52)
        grid('Eri   /   交领'+side(s),g,wrap,84,16,crepe,par=p,thick=5,flip=s<0,bev=1)
        for h,ma,r in [(1,bronze,2.2),(.92,cords[4],2.1),(.84,gun,3.55)]:
            pipe('Eri   /   piping'+side(s),g,samples(lambda t:wrap(t,h),88),r,ma,p)
    # Seven rows, overlap should open downwards even on the lower abdomen.
    for j in range(7):
        def F(u,v,d):
            a=u*tau
            z=18+j*49+v*57-11*cos(a)*sin((j+v)*.486)-6*gauss((j-1)/1.7)*sin(a)**2
            return torso_profile(a,z,5.1+12.9*(1-v)+d)
        row(g,p,'Dō    %02d'%(j+1),F,31 if j<3 else 36,nu=124,loop=True,seed=3113+j,depth=.872,edges=False)
    # armhole lacings, corroded bronze welts
    for s in both:
        for back in (False,True):
            def strap(t,z=0):
                a=.936 if not back else pi-.936
                p1=torso_profile(a*s,386*t,26)
                return p1+V((9*s+z*s*.615,z*(1 if back else -1),0))
            pipe('Side seam',g,samples(strap,30),14,lacqs[4],p)
            for f in both:
                cp=[strap(t,14)+X*(s*f*8.3) for t in np.linspace(.0,1,31)]
                pipe('Side seam braid',g,cp,3.251,cords[0],p)
                for j in range(7):orb('Stud',g,cp[1+j*4],3.11,brass,11,7,par=p)
        # gilt-trim patterned shoulder strap
        def bridge(u,v):
            t=v*pi
            return V((s*(136+73*u-18*cos(2*t)),-169*cos(t),298+121*sin(t)+27*u*sin(t)))
        grid('Watagami'+side(s),g,bridge,13,52,lacqs[3],par=p,thick=10,bev=2.57,flip=s<0)
        for k in range(3):
            fn=lambda v:bridge(.171+k*.307,v)+V((0,-3*cos(pi*v),4*sin(pi*v)))
            braid('War cord'+side(s),g,p,fn,5.93,thread=False)
        for j in both:
            ctrl=[(0,-222,326),(94*s,-207,352+j*8),(158*s,-155,376+j*7),(208*s,-95,403+j*5)]
            braid('Chest knot'+side(s),g,p,ctrl,5.87,pitch=5.1)
        bow('Gorget   /   水引'+side(s),g,p,(185*s,-148,332),.621,rz(s*.627),True,V((s*7,-4,0)))
    bow('Sternum   /   揃结',g,p,(0,-227,333),.29,tails=False)
    mon('Mon   /   源纹',g,V((0,-225,211)),98.1,p,M=rx(1.67),dome=.173,turn=.187,inner=bronze,pale=brass)
    belt(p)
    phase('Cuirass')
def belt(p):
    g=C6+'/6.1   |   猩红带'
    def at(a,z,r):
        d=(sin(a*7+z*.041)*3.71+sin(a*11-z*.061)*1.94)
        return torso_profile(a,z,d+r+30)
    def wrap(a,v):
        z=mix(-53,51,v)+sin(a*3.23)*7
        return at(a,z,5*sin(pi*v)-6*cos(v*9*pi+sin(a*8+v*4)*2))
    shell('Haraate   /   sash',g,wrap,124,40,textile('Akane • sash',0x671916,.52,chafe=.133),p,thick=5)
    crossed('Belt   /   朱纽',g,p,lambda a,h,d:at(a,h,d+6),8.25,loops=3)
    bow('Obi   /   甲纽',g,p,(0,-203,4),1.055,tails=True,wind=V((22 if hero else 1,-27,0)))


def shoulders(p,s):
    g=C5+'/5.1   |   大袖'+side(s)
    M=rz(s*(-.347 if studio else -.611)-(.152 if hero else 0))@ry(s*(-.023 if studio else -.02))
    o=joint('Sode'+side(s),g,V((s*257,(-5 if studio else -48),417)),M,p)
    for j in range(4):
        def F(u,v,d=0):
            t=j+1-v
            a=(u-.5)*2.2
            w=(168.1+t*14)
            z=30.1-t*70+14.5*v+11.3*sin(pi*t*.246)-33*a*a+11.51*a+7*arch(u)
            x=32.4+112.3*sqrt(.122+t*.31)+24.2*t+(1-v)*7.9-83*a*a
            # From forward-facing front edge around to rear edge
            x+=d*.864;z+=d*.496
            return V((s*x,w*sin(a)+d*.891*sin(a)-(18.5*t if hero else 0),z))
        row(g,o,'Sode    %02d'%(j+1),F,7+j%2,nu=57,flip=s<0,seed=317+j*4+s,depth=1.05)
    for i in range(4):
        a=.081+.2637*i
        start=F(a,.069,-13)
        end=start-Z*(40+(i%2)*12)-X*(s*12)+Y*5
        braid('Sode   /   knot',g,o,[start,start-Z*24,end],4.46,thread=False)
        fringe('Sode   /   tassel',g,o,end,79-11*(i%2),15.4,seed=i+131,drift=V((s*6+14*hero,-9,0)))
    # Upper curved leather cap with two tie-bows
    def cap(u,v):
        a=mix(-1.2,1.2,u)
        r=(66+85*v)
        z=42+17*sin(v*pi)-46*a*a+16*a-24*v*v
        return V((s*(r-38*a*a),145*sin(a),z))
    grid('Kanagu   /   shoulder head',g,cap,37,17,lacqs[4],par=o,thick=15,flip=s>0,bev=3)
    for j in range(3):
        braid('Sode   /   shoulder lash',g,o,lambda t:cap(t,.337+j*.266)+Z*7.2,6.33,thread=False)
    bow('Sode   /   fastening',g,o,(84,-69,38),.529,M=rz(s*.18)@ry(-s*.41)@rx(.898),tails=False)
    return o
