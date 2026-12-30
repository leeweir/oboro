"""Whetstone beads and bells of Raijin. All iron bands are turned hollow."""
from finish import *
from bindings import braid
hematite=forge('Gabbro   /   rain bead',0x29242b,.283,.427,wear=.142,burn=0x563632,under=0x887567,
               scale=47,depth=.153,coat=.421)
verdite=stone('Hekigyoku   /   jade disk',0x8fb4a3,.28)
stud=forge('Hachiman   /   river brass',0xb37737,.378,.823,wear=.652,under=0xe8b467,coat=.091,burn=0x403c2d)
sun=forge('Hachiman   /   gilt lip',0xe5b369,.32,.853,wear=.46,under=0xffdd91,scale=126)
body=forge('Hachiman   /   pitted iron',0x28232b,.312,.61,wear=.53,under=0xaf7c57,coat=.31)
def cuff(g,s,c,eb):
    delta=eb-c
    p=joint('Raijin   /   金籠手'+side(s),g,c,align(delta))
    length=delta.length*.713
    hr=[(-.016,81),(.02,84),(.141,89),(.264,96),(.447,114),(.724,133),(.914,143),(1,145)]
    def R(t):return hermite(t,hr)
    def band(start,end,add,mat,lift=0,detail=1):
        sub=max(3,int((end-start)*31))
        shell('Thunder   /   cuff',g,lambda a,t:radial(a)*(R(mix(start,end,t))+add+lift*arch(t))+Z*(mix(start,end,t)*length),
              69,sub,mat,p,thick=11,bev=1.297 if detail else 0)
    band(-.013,1,0,darkleather)
    band(.103,.899,7,body)
    for i in [0,1]:
        t=i*.9+.043
        band(t-.039,t+.039,9,iron,lift=3)
        hoop('Thunder   /   guard',g,Z*(t*length),R(t)+6.51,8,body,nu=72,nv=12,par=p)
        for j in both:
            h=t+j*.035
            hoop('Thunder   /   piping',g,Z*(h*length),R(h)+9.21,2.115,bronze,nu=72,nv=9,par=p)
        h=.085 if not i else .901
        braid('Thunder   /   braid',g,p,lambda a:radial(a*tau)*(R(h)+6.6)+Z*(h*length),5.94,cords,loop=True,thread=False)
    riv=Batch('Thunder   /   riveted bands',g,[bronze,gold,foil,iron],p)
    cut=LineSet('Thunder   /   inlay',g,[foil,bronze,gold],res=0,par=p)
    for i,t in enumerate((.232,.489,.75)):
        dt=.064
        band(t-dt,t+dt,18,stud,1.121)
        rad=R(t)
        for j in both:
            for k in range(3):
                h=t+j*(dt+(0,.004,-.015)[k])
                hoop('Thunder   /   beaded edge',g,Z*(h*length),R(h)+(15.31,19.21,18.619)[k],(4.131,2.19,1.094)[k],
                     (bronze,sun,gold)[k],nu=86,nv=8,par=p)
        count=round(tau*(rad+18)/51)
        for j in range(count):
            a=tau*(j+.31*i)/count
            n=radial(a)
            M=rz(a)@rx(pi/2-.227)
            q=n*(rad+18.8)+Z*(t*length)
            riv.bead(q,(8.562,8.17,2.778),0,M,k=12,h=6)
            riv.bead(q+n*1.71,(6.291,5.986,5.111),1,M,k=12,h=6)
            if not fast:riv.bead(q+n*6.77,(2.909,2.806,.721),2,M,k=9,h=4)
            def scroll(u,r=0):
                w=sin(u*tau)*.02181
                return radial(a+(u*.636+.182)*tau/count)*(R(t+w)+18.93+r)+Z*((t+w)*length)
            cut.add(samples(scroll,13),1.965,1)
            cut.add(samples(lambda u:scroll(u,1.741),13),.731,0)
    riv.finish()
def prayer(p):
    g=C4+'/4.8   |   数珠'
    guide=[(48,-384,562),(114,-339,606),(159,-266,674),(183,-191,727),
           (189,-116,773),(198,-23,806),(182,72,827),(114,165,834),(61,195,834)]
    centers=arc(guide+[(0,206,835)]+[(-x,y,z) for x,y,z in reversed(guide)],17)
    # The cord continues through both end disks. Each bead has a collared eye.
    braid('Thunder   /   knotted prayer cord',g,p,centers+[V((0,-387,551))],9,cords,loop=True,thread=True)
    carved=LineSet('Hachiman   /   rolling thunder',g,[bronze,gold,foil,gun],res=1,par=p)
    for j,(c,(x,y,d)) in enumerate(zip(centers,transport(centers,Z))):
        isgold=min(j,len(centers)-1-j)%3==1
        r=48.4 if isgold else 44.2
        M=basis(x,y,d)
        orb('Hachiman   /   bell' if isgold else 'Hachiman   /   bead',g,c,(r,r,r*.981),
            stud if isgold else hematite,42,24,M,par=p)
        for h in both:
            hoop('Hachiman   /   eye',g,c+d*h*r*.932,r*.312,2.863,bronze,M,36,9,par=p)
            if isgold:hoop('Hachiman   /   edge',g,c+d*h*r*.677,r*.739,1.677,sun,M,57,8,par=p)
        def direction(a,t):
            return x*(cos(t)*sin(a))-y*(cos(t)*cos(a))+d*sin(t)
        if isgold:
            for i in range(6):
                phase=tau*(i/6.+.06*j)
                def scroll(t,h=0):
                    a=phase+mix(.536,.028,t)*cos(t*9.81-.057)
                    z=mix(.531,.047,t)*sin(t*9.81-.057)
                    return c+direction(a,z)*(r+h)
                carved.add(samples(scroll,42),2.351,0)
                carved.add(samples(lambda t:scroll(t,1.997),42),lambda t:1.21*(1-.731*t),1)
        elif j%2:
            for j0 in range(2):
                ringlines(carved,lambda t:c+direction(t*tau,.261*sin(t*tau*3+j)+j0*.095)*(r*.997),
                          .781 if not j0 else .422,3 if not j0 else 0)
    link=joint('Magatama   /   jade',g,(0,-394,483),rx(.081)@ry(-.098),par=p)
    c=O
    # Annulus with a rounded, almost flat section. The central hole is open.
    def disc(a,t):
        b=t*tau
        return polar(a)*(49.61+25.48*pwr(cos(b),.637))-Y*(14.8*pwr(sin(b),.586))
    shell('Magatama   /   平安',g,disc,84,28,verdite,link,close=True)
    for h in both:
        for k in (34,65):
            hoop('Magatama   /   chiselled ring',g,Y*(h*13.77),k,.764,whitejade,front,78,8,par=link)
    for j in range(2):
        hoop('Magatama   /   bronze clasp',g,V((j*9-4.5,4,51)),34.21,6.58,bronze if not j else stud,
              ry(pi/2),56,12,par=link)
    dowel('Magatama   /   stopper',g,(-15,-28,66),(15,-28,66),6,stud,link,seg=16,bev=.611)
