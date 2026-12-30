"""Hand variants on the same neutral CC0 palm topology as the Snow Bride.
The hilt axis is solved first; the wrist, vambrace and elbow then meet the palm.
"""
from finish import *
from hands import Grip
from visage import load
class Palm(Grip):
    def __init__(self,s,eb,g,center,axis=None,*,size=1.22,twist=0,aim=None,par=None,oblique=0):
        self.s=s;self.close=axis is not None;self.scale=size;self.g=g;self.skew=None
        self.shaft=V((0,28.28,-79.4))
        self.butt=self.shaft-X*62;self.hub=self.shaft+X*62
        a=V(eb)-V(center)
        if self.close:
            x=unit(V(axis))
            d=unit(a-x*x.dot(a))
            d=Quaternion(x,twist)@d
            # Project the centreline through the curled fingers, not the wrist.
            z=Quaternion(x,-(-s)*atan2(self.shaft.y,-self.shaft.z))@d
            y=unit(z.cross(x))*(-s)
            self.M=basis(x,y,z)
            self.origin=V(center)-self.M@self.shaft*size
            if oblique:
                # For a low cut the sword crosses the hand diagonally. Shift the
                # carpus toward the elbow, keeping the contact curve on the hilt.
                heel=self.origin-V(center)
                new=unit(unit(heel).lerp(unit(a),oblique))*heel.length
                self.skew=(new-heel)/size
                self.origin+=new-heel
        else:
            z=unit(unit(a).lerp(Z,.51))
            x=unit(V((-.401*s,-.921,-.102)))
            y=unit(z.cross(x))*(-s)
            x=unit(y.cross(z))*(-s)
            self.M=Quaternion(z,twist).to_matrix()@basis(x,y,z) if twist else basis(x,y,z)
            self.origin=V(center)
        self.axis=unit(V(eb)-self.origin)
        self.holder=joint('Grip'+side(s),g,self.origin,par=par)
        self.holder.scale=(size,)*3
    def thumb(self,t):
        if not self.close or role!='Sakuya':return super().thumb(t)
        from hands import axis,tangent
        row=[(26,8,-34),(29,16,-40),(33.9,26,-46),(35.43,38.1,-54.2),
             (29.8,47.9,-59.17),(17.77,50.43,-66.43)]
        return axis(row,t),tangent(row,t)
    def finger(self,j,t):
        if self.close or role!='Raijin':return super().finger(j,t)
        def rest(u):
            p,d=super(Palm,self).finger(j,u)
            curl=u*u*(1.123-j*.156)
            p.y+=curl*35.1
            p.z+=curl*20.1
            return p
        return rest(t),unit(rest(t+.002)-rest(t-.002))
    def warp(self,p):
        m=self.M
        a=m@p
        if self.close and p.z<-52:
            delta=p-self.center(p.x)
            r=delta.length
            s=13.85-r+.6*ramp(-8,-13,delta.y)
            a+=m@unit(delta)*(.5*(s+sqrt(s*s+.42)))
        f=ramp(-44,14,p.z)
        a=a.lerp((m@Z).rotation_difference(self.axis)@a,f)
        if self.skew is not None:
            # Fade on the metacarpals. The thumb meets the handle earlier.
            a-=self.skew*ramp(1,-74+23*ramp(6,30,p.x)*ramp(0,21,p.y),p.z)
        return a
    def build(self,mt=darkleather,metal=gun,trim=bronze,variant='full',skin=None,paint=None):
        points,polys,_=load('Palm')
        P=[self.remap(p) for p in points]
        pts=[self.warp(q) for q,h in P]
        if role=='Sakuya' and variant=='cast':
            from doeskin import sew
            return sew(self,pts,polys,P)
        idx=[]
        mats=[mt]
        if variant=='short':
            mats.append(skin)
            idx=[int(np.mean([p[2] for p in points[f]])<-132 or (np.mean(points[f,0])>63 and np.mean(points[f,2])<-39)) for f in polys]
        if variant=='cast':mats=[mt]
        if skin and variant=='skin':mats=[skin]
        if paint:colors=[paint(q,h) for q,h in P]
        else:colors=None
        par=self.holder;g=self.g
        body=mesh('Hand   /   手'+side(self.s),g,pts,polys,mats,idx=idx or None,colors=colors,flip=self.s>0,n=2,par=par)
        if variant in ('skin','short'):
            self.nailset(body,skin)
            if variant=='skin':return body
        k=LineSet('Hand   /   指节',g,[trim,metal,black],res=1,par=par)
        for j in range(5):
            def curve(t):
                p,d=self.finger(j,t) if j!=4 else self.thumb(t)
                w=unit(X-d*d.dot(X))
                if j==4:w=unit(d.cross(-Y-X*.56-Z*.37 if self.close else Y))
                return p,d,w,unit(d.cross(w))
            if variant=='short':holes=[.341]
            elif j==4:holes=[.665]
            else:holes=[.234,.584,.805]
            for i,t in enumerate(holes):
                a,d,w,b=curve(t)
                r=(9.71 if j!=4 else 11.71)-(1 if j==0 else 0)-i*.983
                if variant=='short':r*=1.065
                def tube(u):
                    return self.warp(a+(w*sin(u*tau)+b*cos(u*tau))*r)
                ringlines(k,tube,1.12 if i==0 else .871,0 if i!=2 else 2,steps=18)
            if variant in ('cast','short'):continue
            for i,(u,v) in enumerate([(.126,.412),(.466,.66),(.69,.857)] if j<4 else [(.323,.624),(.69,.88)]):
                def pad(a,t):
                    q,d,w,b=curve(mix(u,v,t))
                    r=(9.82 if j!=4 else 11.74)-(1 if j==0 else 0)-i*.917
                    h=(a-.5)*(2.043-.37*abs(t*2-1)**4)
                    return self.warp(q+(b*cos(h)+w*sin(h))*r)
                grid('Glove   /   lame '+str(j)+'.'+str(i),g,pad,7,7,metal,par=par,thick=.884,flip=self.s>0,bev=.334)
        if variant!='cast':
            # A fan of four raised knuckle guards and the articulated hand plate.
            def back(u,v):
                a=2*u-1;d=mix(8.,78-8*a*a,v)
                return self.warp(V((a*(26+v*8),-23+6*v+5*a*a-2.7*arch(v),-d)))
            grid('Tekko   /   手甲',g,back,21,14,metal,par=par,thick=6,flip=self.s<0,bev=.877)
            for i in range(5):
                k.add(samples(lambda t:back(.06+.22*i,t),14),.742,0)
            for i in (0,1):k.add(samples(lambda u:back(u,i),21),1.42,0)
        return body
    def nailset(self,body,skin):
        # Project the nail plates onto the final posed surface.
        tree=bvh(body)
        for j in range(5):
            def site(u,v):
                t=(.771 if j==0 else .809)+(.18 if j==0 else .156)*v
                t+=.019*(2*u-1)**2*(1-v)
                p,d=self.finger(j,t) if j!=4 else self.thumb(t)
                b=unit(X-d*d.x) if j!=4 else unit(d.cross(-Y-X*.56-Z*.37 if self.close else Y))
                n=unit(d.cross(b));w=(3.61 if j==0 else (4.92 if j==4 else 4.21))*(1-.39*(2*v-1)**6)
                source=self.M@(p+b*w*(2*u-1)+n*14.3)
                ray=-(self.M@n)
                co,normal,_,_=tree.ray_cast(source*L,ray,.021)
                if co is None:co,normal,_,_=tree.find_nearest((source+ray*6)*L)
                return co/L-ray*(.185+.29*sin(pi*u)*sin(pi*v))
            mt=mat('Nails   /   horn',0x927968 if role=='Raijin' else 0xc99171,.376,coating=.132,bump=.15)
            grid('Nail '+str(j),self.g,site,10,11,mt,par=self.holder,n=1,thick=.221,flip=self.s<0)
