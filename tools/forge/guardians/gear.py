"""Segmented sleeves, steel splints, and flared cuffs."""
from finish import *
from bindings import braid,bow,fringe
def vambrace(name,g,par,start,end,wrist,elbow,*,face=-Y,main=gun,trim=brass,band=bronze,inner=iron,count=11,swirl=0,flat=.93,flute=1,shine=0):
    """Return the local parametrisation for lacing or tying the ends."""
    start,end=V(start),V(end)
    a=joint(name,g,start,align(end-start,face),par)
    h=(end-start).length
    def point(q,v,d=0):
        r=mix(wrist,elbow,v)+.087*elbow*sin(pi*v)*v+.063*wrist*gauss((v-.782)/.17)
        r+=d
        t=q+v*swirl
        return V((sin(t)*r,-cos(t)*r*flat,v*h))
    scale=wrist/52.
    shell('Kote   /   padded underbrace',g,lambda q,v:point(q,v,-1),64,22,inner,a,thick=4.7,bev=.72)
    panels=Batch('Kote   /   splints',g,[main,iron,gun],a)
    lines=LineSet('Kote   /   fluting',g,[trim,band,pewter,iron],res=1,par=a)
    heads=Batch('Kote   /   mountings',g,[trim,band,gold,pewter],a)
    for j in range(count):
        ang=(j-.5)*tau/count
        def facet(u,v):
            q=ang+(u*.944+.028)*tau/count
            return point(q,.049+v*.892,(3.12+flute*1.45*arch(u))*scale)
        panels.grid(facet,7,14,0 if j%6!=3 else 2)
        lines.add(samples(lambda t:point(ang,t,3*scale),20),1.48*scale,0 if shine else 1)
        if j%2:
            for j1 in range(2):
                lines.add(samples(lambda t:facet(.069+j1*.86,t),18),.687*scale,1)
        for v in [.241,.765]:
            heads.bead(point(ang,v,3.9*scale),2.52*scale,0,k=10)
    panels.finish(thick=4.1*scale,rim=band,bev=.72*scale)
    for idx,(a0,b0) in enumerate([(.017,.128),(.817,.96)]):
        def bandfc(q,v):
            return point(q,mix(a0,b0,v),scale*(8.32+.75*arch(v)))
        shell('Kote   /   band',g,bandfc,58,7,band if shine else main,a,thick=7.21*scale,bev=1.47*scale)
        for k in [0,1]:
            ringlines(lines,lambda t:bandfc(t*tau,k),2.01*scale,0 if not k else 1,56)
        for j in range(count):
            q=j*tau/count
            heads.bead(bandfc(q,.5),3.1*scale,0 if not shine else 2)
    for v in [0,1]:
        ringlines(lines,lambda t:point(t*tau,v,3.5*scale),5.1*scale,3,56)
        ringlines(lines,lambda t:point(t*tau,v,7.2*scale),1.53*scale,0,56)
    heads.finish()
    return a,point
def sleeve(g,s,p,shoulder,elbow,wrist,size=1.,m=lining,cover=True):
    a,b,c=V(shoulder),V(elbow),V(wrist)
    d=unit(b-a);f=unit(c-b)
    sleeve=joint('Kosode'+side(s),g,a,par=p)
    between=(a+b)*.5
    path=sbez([(a-d*73)-a,O,between-a,b-a-d*43,b-a+f*26,b-a+f*(71 if role=='Sakuya' else 111)])
    def section(t):
        pts=[(0,33),(.19,112),(.4,108),(.73,98),(.832,98),(1,64)]
        return hermite(t,pts)*size
    def ridges(q,t):
        k=9.6*q/pi+1.56*cos(t*6.2)+s*t
        flow=t*55.3+5.5*sin(q+s*7.14*t)+1.41*cos(q*3.12-t*7.4)
        broad=sin(q*8.0-t*2.4+1.1*sin(q*4-t*12))
        return 1+(.047*broad+.037*sin(q*15+2*sin(q*5+t*12))+
            .081*sin(flow)+.049*cos(flow*1.84)+.01*cos(k*12.57+t*13.4))*ramp(.0,.483,t)+.064*cos(4*q+8*t)
    sweep('Kosode   /   pleated silk'+side(s),g,path,section,m,sleeve,n=72,k=86,normal=-Y,rel=ridges,sub=1,
          paint=lambda q,t,v:(.48+sin(t*3)*.56,)*3)
    orb('Kosode   /   pad'+side(s),g,O,(101*size,104*size,106*size),crepe,24,16,par=sleeve)
    if cover:
        n=align(a-b)
        def cuff(q,t):
            dr=V((sin(q),-cos(q),0))
            r=(115-19*t+6*sin(9*q+t*3.33)+6*cos(q*12-3*t))*size
            return a+n@(dr*r-Z*((b-a).length*(.765-.724*t)+sin(q*3)*12))
        shell('Kosode   /   oversleeve'+side(s),g,cuff,69,23,crepe,p,thick=3.26,n=1)
        for t in [.006,.042,.074]:
            pipe('Kosode   /   seam',g,samples(lambda v:cuff(v*tau,t),74,True),1.75 if t<.04 else .936,bronze if t>.04 else darkleather,p,loop=True)
    return sleeve
