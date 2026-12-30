"""Feet of a giant. Splayed toe control cage, two-layer rice sole, fitted
suneate plates and cords. Local sole tangents follow the widened forefoot."""
from thunderwear import *
from anatomy import control
from sumo import moss
from pleats import gathers
from bindings import fringe
plum=textile('Ume   /   smoked plum brocade',0x3c1e30,.587,pattern=176,vert=True,sheen=.148,chafe=.128,depth=.31)
reed=textile('Waraji   /   straw warp',0xb88a56,.73,pattern=312,chafe=.329,scale=133,depth=.41)
nail=forge('Thunder   /   cracked horn',0x876f60,.433,.096,wear=.131,coat=.12,depth=.188,scale=71)
rawhide=textile('Thunder   /   undergreave',0x281819,.541,sheen=.069,chafe=.189)
def foot(g,p,s,d):
    # Center the CC0 ankle in the sandal last, then broaden and fan the toes.
    points,faces=control('Foot')
    def deform(x,y,z):
        a,b,c=rz(-.301)@V((x-174,y-56,z))
        f=ramp(54,127,z)
        q=V((s*3.419*(a-15.391*ramp(-18,-139,b)),b*1.86,(z+4.227)*2.176+30))
        q.x*=1-.191*f
        q.x+=s*5.*f
        q.y+=4.*f
        q.z+=5.4*gauss((b+192)/21)
        q.z+=2.711*sin(a*.18+.37)*gauss((b+90)/48)*ramp(24,42,c)
        # Tendon from ball of foot to shin, with bend governed by the ankle.
        return q+(d/max(.67,d.z)-Z)*(ramp(105,223,q.z)*(q.z-149))
    def paint(x,y,z):
        k=1-.237*ramp(28,4,z)+.102*gauss((y+81)/39)
        w=ramp(-74,-147,y)
        return (k*(.929+.117*w),k*(1-.185*w),k*(1.04-.31*w))
    foot=mesh('Lightning   /   instep',g,[deform(*a) for a in points],faces,moss,n=2,par=p,flip=s<0,
              colors=[paint(*a) for a in points])
    tree=bvh(foot)
    def drop(x,y):
        q,n,_,_=tree.ray_cast(V((x,y,245))*L,-Z,.251)
        if q is None:q,n,_,_=tree.find_nearest(V((x,y,82))*L)
        return q/L,n
    for j,(x,y,w,h) in enumerate([(-10.41,-182.11,24.81,18.76),(13.41,-178.81,15.68,12.81),
                                  (30.28,-170.77,13.67,11.652),(43.23,-158.36,12.19,9.46),(55.21,-141.21,10.88,8.71)]):
        def cut(u,v):
            a=2*u-1;b=2*v-1
            dx=a*w*(1-.211*abs(b)**5)
            dy=b*h*(1-.124*abs(a)**5)+3*a*a-1.42*a
            q,n=drop(s*((x-15.391)*3.419+dx),y*1.86+dy)
            return q+n*(.346+2.186*(1-a**4)*(1-b**4))
        grid('Thunder   /   nail '+str(j+1),g,cut,13,12,nail,par=p,n=1,thick=.69,flip=s<0)
        pipe('Thunder   /   nacre',g,samples(lambda u:cut(u,0),14),.629,hemp[1],p)
    # A broad, blunt rice-straw sole. The low face is woven too.
    def rim(a,width=1.,height=0):
        front=pwr(cos(a),.743)
        x=pwr(sin(a),.798)
        length=249.+18*s*x
        w=157+18*front-29*ramp(.2,-.658,front)
        v=-139-length*front*width
        h=4.681*ramp(-284,-377,v)+2.2*ramp(-15,87,v)
        return V((w*x*width+s*(3.1+6.51*sin(front*2)),v,h+height))
    uv=[(0,.21),(.978,.32),(1.01,7.86),(1.029,21.5),(.986,31.91),(.936,33.07),(.431,33.74),(0,33.78)]
    profs=sbez(uv)
    shell('Waraji   /   straw board',g,lambda a,t:rim(a,*profs(t)),96,26,reed,p,n=1)
    for k in range(3):
        braid('Waraji   /   stitched sole',g,p,lambda t:rim(t*tau,.99-.081*k,17.5 if k==0 else 30),
              (16.3,7.61,5.21)[k],hemp,loop=True,thread=True,reverse=(k==1),fy=.221,pitch=3.65)
    tie=LineSet('Waraji   /   edge turns',g,hemp,par=p)
    rng=Random(420+s)
    for i in range(114):
        a=tau*i/114
        q=radial(a)
        tie.add([rim(a,.982,2.821),rim(a+.006,1.038,7.582),rim(a+.016,1.073,15.4),
                 rim(a+.009,1.061,26.3),rim(a,.997,32.5),rim(a-.004,.883,34.2)],rng.uniform(1.164,2.414),rng.choice([0,1,2,2,3]))
    pres=V((-s*34,-313,33))
    braid('Waraji   /   front post',g,p,[pres,pres+Z*27,pres+Z*48+Y*4,pres+Z*59+Y*12],12.66,hemp,thread=False)
    anchor=V((-s*34,-292,99))
    for j in both:
        x=j*s
        line=[anchor,anchor+V((j*31,20,23)),(j*89,-241,125-4*x),(j*127,-211,104-12*x),
              (j*147,-168,72-11*x),(j*144,-121,51),(j*133,-83,31)]
        braid('Waraji   /   twisted strap',g,p,line,17.46,hemp,thread=True,fy=.816,pitch=4.78)
        braid('Waraji   /   fine band',g,p,[V(q)+Y*10-Z*9 for q in line],7.44,hemp,thread=False,reverse=True,pitch=4.3)
    for k in range(3):
        hoop('Waraji   /   front tie',g,anchor+Z*(-5+k*6),16.3,3.36,hemp[1+k],nu=31,nv=7,par=p)

def armor(g,s,ankle,knee,yaw):
    d=unit(knee-ankle)
    p=joint('Waraji   /   佩楯'+side(s),g,ankle,align(d,rz(yaw*.641)@(-Y)))
    h=(knee-ankle).length-207
    h=max(252.,h)
    a=51.
    def width(t):
        return hermite(t,[(0,97),(.11,101),(.52,126),(.813,141),(1,145)])
    def at(u,v,add=0):
        w=width(v)+add
        return V((sin(u)*w,-cos(u)*(w*1.015+4),a+h*v))
    shell('Suneate   /   leather' ,g,lambda u,v:at(u,mix(-.105,1.24,v),-8),64,23,rawhide,p,thick=11)
    # Central keeled panel and two flanking plates, divided by bronze lames.
    edge=[-pi,-1.777,-.783,.0,.783,1.777,pi]
    pins=Batch('Suneate   /   rivets',g,[sun,bronze,gold],p)
    for i,(start,end) in enumerate(zip(edge,edge[1:])):
        def plate(u,v):
            b=mix(start,end,u)
            return at(b,v,1.517+3.61*arch(u)**.75+12.52*gauss(b/.261))
        grid('Suneate   /   plate',g,plate,19,19,body,par=p,thick=8.3,bev=1.134)
        if end!=0:
            for k in both:
                pipe('Suneate   /   rail',g,samples(lambda v:at(end+k*.046,v,3.67),17),5.391,bronze if k<0 else stud,p)
            for t in (.193,.361,.637,.81):
                pins.bead(at(end,t,6.3),5.271,0,k=10,h=6)
    for i in range(2):
        t=.047 if i==0 else .938
        v0=t-.046;v1=t+.046
        def mount(u,v):
            return at(u,mix(v0,v1,v),16.682+.89*arch(v))
        shell('Suneate   /   brace',g,mount,72,5,stud,p,thick=13,bev=1.342)
        for j in range(2):
            pipe('Suneate   /   band',g,samples(lambda u:mount(u*tau,j),72,True),3.71,sun,p,loop=True)
        for j in range(18):
            u=tau*j/18
            pins.bead(mount(u,.5),7.253,1)
            pins.bead(mount(u,.5)+radial(u)*3.874,6.016,0)
    for j in both:
        pipe('Suneate   /   incised channel',g,samples(lambda v:at(j*.067,v,15.13),23),2.06,gun,p)
        pipe('Suneate   /   crest edge',g,samples(lambda v:at(j*.674,v,4.48),23),2.527,stud,p)
    pins.finish()
    for idx in (0,1):
        for j in range(2):
            t=(.514 if idx==0 else -.057)+(j-.5)*.051
            braid('Suneate   /   crossed wraps',g,p,lambda u:at(u*tau,t+.0198*sin(u*tau-j*.686),17 if idx==0 else -1),
                  9.27 if not idx else 7.251,cords,loop=True,thread=True,pitch=5.92)
    q=at(s*.048,.514,19.1)
    for j in both:
        arc0=[q,q+V((j*17,-14,-8)),q+V((j*37,-24,-42)),q+V((j*56,-22,-81)),q+V((j*23,-24,-64)),q+V((j*5,-4,-12))]
        braid('Suneate   /   knot',g,p,arc0,7.96)
        path=[q,q+V((j*13,-19,-23)),q+V((j*21,-15,-69)),q+V((j*32,-13,-109-j*14))]
        braid('Suneate   /   knot',g,p,path,7.521,thread=True)
        fringe('Suneate   /   frays',g,p,path[-1],24.,12.322,thimble=False,count=17)
    for j in range(3):hoop('Suneate   /   tie',g,q+X*(j-1)*7-Y*11,16,4.385,cords[1+j],ry(pi/2),26,7,par=p)

def lower(center,M):
    def waist(q,t):
        # Set the wide folds below the binding in the moving pelvis frame.
        a=M.transposed()@(q-center)
        a.y+=34
        r=max(1.,sqrt(a.x*a.x+(a.y*1.226)**2))
        z=a.z
        h=ramp(-285,-50,z)
        dist=r-351.
        direct=max(0.,z+64.+dist*.396)
        dz=min(direct,dist*.724+24)*h*ramp(-47,41,dist)*(.28+.72*ramp(786,517,r))
        dz*=.84+.097*cos(.017*a.x+.004*a.y)
        a.z-=max(dz,0.)
        boundary=338+max(-a.z,0)*.364+max(0.,-a.z-55)*1.36+max(0.,-a.z-124)*2.78
        delta=r-boundary
        compression=.516*(delta+sqrt(delta*delta+48**2))
        k=max(.62,1-compression/r*(.111+.889*ramp(822,544,r)))
        a.x*=k;a.y=a.y*k-34
        return center+M@a
    group=joint('Raijin   /   legs',C0)
    for s in both:
        g=C7+'/7.'+str(1 if s<0 else 2)+'   |   脚絆'+side(s)
        if studio:
            origin=V((s*364,21,0))
            hip=V((s*178,0,1008))
            knee=V((s*322,-43,681))
            yaw=s*.298
        else:
            origin=V((-624,-578,0) if s<0 else (656,281,0))
            hip=V((-207,-137,975) if s<0 else (181,-33,965))
            knee=V((-511,-523,668) if s<0 else (539,3,646))
            yaw=-.184 if s<0 else 1.124
        ankle=origin+Z*149
        d=unit(knee-ankle)
        if feature('feet'):
            p=joint('Raijin   /   waraji'+side(s),g,origin,rz(yaw))
            foot(g,p,s,rz(-yaw)@d)
            armor(g,s,ankle,knee,yaw)
        if feature('legs'):
            gathers(g,group,s,hip,knee,ankle,plum,1.514,1.104,'thunder',waist)
    if feature('legs'):
        def seat(q,v):
            r=arch(v)**.5
            u=q+.337*v
            x=r*(338+15*sin(u*9))*sin(q)
            y=-r*(291+13*cos(u*13))*cos(q)+(-6 if studio else -53)
            return V((x,y,764+v*381+14*sin(q*7)*arch(v)))
        shell('Ume   /   seat',C7,seat,110,38,plum,group,paint=lambda u,v,q:(.51,.494,.52))
