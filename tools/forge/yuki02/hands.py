"""Neutral and grasp poses from one subdivision hand cage.
The original joint axes are realigned along independent arc-length finger guides.
"""
from studio import *
from surfaces import *
from visage import load,bake_subdiv
T='08  |  Hands • 掌'
# Landmark rows at the webbing, PIP and DIP joints, and pad of each fingertip
guides=[
    [(88,-31,9),(101,-35,9.6),(118,-40,9.4),(130,-44,10.6),(140,-47.5,14.1),(151,-49,16.8),(166,-50.2,19.8)],
    [(94,-10,2),(111,-12,1),(130,-12.6,1.4),(141,-13,0),(154,-13.6,3.9),(166,-13.3,10),(180,-12.2,18),(194,-12.2,20.4)],
    [(96,10,-1),(110,11,-1.4),(130,12.3,-3.9),(142,13,-3.1),(154,14.5,-1.6),(166,16,2),(180,17.6,7.4),(194,18.4,12.5),(205,18.8,14)],
    [(92,31,-1),(110,35,-2.7),(130,41,-1.7),(142,44.7,-1.3),(152,48,1.7),(166,50,6.5),(180,52.5,10.7),(190,54,12.3)]
]
def axis(ctrl,t):
    return spline([V(p) for p in ctrl],clamp(t))
def tangent(ctrl,t):
    return unit(axis(ctrl,t+.002)-axis(ctrl,t-.002))
class Grip:
    def __init__(self,q,s):
        self.s=s;self.q=q
        a,b,wrist=q.arms[s]
        self.origin=wrist
        if q.hero:
            if s<0:
                x=unit(V((-.466,.363,.825)))
                y=unit(V((.672,-.495,.558)))
            else:
                twist=rz(-.792)
                x=twist@unit(V((-.193,-.918,.33)))
                y=twist@unit(V((-.776,.017,-.626)))
            z=unit(x.cross(y))*(-s)
            y=unit(z.cross(x))*(-s)
            self.M=basis(x,y,z)
        else:
            z=unit((b-wrist).lerp(Z*274,.56))
            x=unit(V((-s*.452,-.925,0)))
            y=unit(z.cross(x))*(-s)
            x=unit(y.cross(z))*(-s)
            self.M=basis(x,y,z)
        self.holder=q.socket('Wrist'+side(s),wrist)
        self.close=q.hero
        self.g=T+('/Open'+side(s) if not self.close else '/Grasp'+side(s))
        self.shaft=V((12.5,28.28,-79.4))
        q.fans[s]=wrist+self.M@self.shaft
        self.butt=self.shaft+X*(-61 if s<0 else 37)
        offset=V((-2,3.5,8.9)) if s<0 else V((2.3,-1,-4.3))
        self.hub=self.shaft+X*(41 if s<0 else -64)+self.M.transposed()@offset
    def center(self,x):
        return self.butt.lerp(self.hub,(x-self.butt.x)/(self.hub.x-self.butt.x))
    def finger(self,j,t):
        if self.close:
            # Guides fold from the four metacarpals over the actual axis of
            # each fan grip. Short fingers reach a smaller angle, rather than
            # cutting a chord through the solid cylinder.
            x0=[-26.34,-9.57,8.21,26.27][j]
            h=[-75.6,-83.9,-87.6,-82.5][j]
            _,yc,zc=self.center(x0)
            pts=[(x0,[4.5,2.4,-.5,.32][j],h)]
            for i,deg in enumerate((
                (147,117,99,76,50,27),
                (148,113,88,55,28,-4),
                (142,114,86,47,16,-13),
                (149,112,86,49,22,-12)
            )[j]):
                ang=radians(deg)
                r=([20.4,22.4,22.8,22.1][j]+[
                    (1.86,1.22,.86,.31,.16,-.33),
                    (2.55,1.1,.41,-.16,-.47,-1.51),
                    (1.65,.84,.14,-.28,-1.18,-2.15),
                    (3.42,2.24,.88,-.38,-.8,-2.08)
                ][j][i])
                x=x0+[1.51,.19,-.48,-1.92][j]*((i+1)/6)
                pts.append((x,yc+r*cos(ang),zc-r*sin(ang)))
        else:
            g=guides[j]
            pts=[(k[1]*.861,k[2]*.835,-k[0]*.884) for k in g]
            for i,(z,x,y) in enumerate(g):
                t1=(z-g[0][0])/(g[-1][0]-g[0][0])
                pts[i]=(x*.877-(j-1.57)*5.36*t1,.81*y+5*t1**2,-z*.887+6*t1**2)
            d=mix(g[0][0],g[-1][0],clamp(t))
            p0=V(tuple(hermite(d,[(row[0],row2[i]) for row,row2 in zip(g,pts)]) for i in range(3)))
            p1=V(tuple(hermite(d+.1,[(row[0],row2[i]) for row,row2 in zip(g,pts)]) for i in range(3)))
            p2=V(tuple(hermite(d-.1,[(row[0],row2[i]) for row,row2 in zip(g,pts)]) for i in range(3)))
            return p0,unit(p1-p2)
        return axis(pts,t),tangent(pts,t)
    def thumb(self,t):
        if self.close:
            _,yc,zc=self.center(11)
            row=[(26,8,-34),(28,19,-41),(30.5,29,-46),
                 (28.5,yc+9.6,zc+26),(22,yc+15.4,zc+17),(11,yc+17.43,zc+9.5)]
        else:
            row=[(32,5,-26),(44,11,-44),(51,15,-57),(55,22,-72),(58,28,-87),(59,32,-103)]
        return axis(row,t),tangent(row,t)
    def remap(self,pt):
        x,y,z=pt;d=-z
        old=V((x*.886,y*.835,-d*.885))
        palm=old.copy()
        grip=self.close
        if grip:
            palm.x*=1-.052*ramp(0,96,d)
            palm.z+=2.62*ramp(26,99,d)*gauss((x+31)/17)
            palm.y+=1.51*gauss(x/19)*ramp(27,75,d)
            palm.y+=6.8*gauss((x-22)/18)*gauss((d-49)/23)*ramp(-4,11,y)
        tone=0
        if x>31 and d<116:
            # Orthogonal thumb coordinate along the metacarpal and phalanges.
            dr=unit(V((.553,.185,-.812)))
            start=V((36,5,-32));dd=V(pt)-start
            r=dd.dot(dr)
            aim=clamp(r/98)
            weight=ramp(31+max(0,d-52)*.415,51+max(0,d-73)*.295,x)*ramp(4,31,r)
            if d>84 and x<53:weight=0
            if weight>.001:
                mid,along=self.thumb(aim)
                w=unit(dr.cross(Y));v=w.cross(dr)
                a=unit(along.cross(Y.lerp(X,ramp(.08,.95,aim)*.6) if grip else Y))
                b=a.cross(along)
                rho=ramp(.3,.82,aim)
                thumb=mid+a*dd.dot(w)*.827+b*dd.dot(v)*.838
                if grip:
                    thumb=mid+(thumb-mid)*(1+.168*ramp(.68,.2,aim))
                    weight*=.25+.75*ramp(.06,.34,aim)
                palm=palm.lerp(thumb,weight);tone=weight*(.16+.54*rho)
                if weight>.83:return palm,tone
        if d>77:
            j=(0 if x<-24.8 else 1 if x<-.49 else 2 if x<24.65+.033*(d-100) else 3)
            g=guides[j];k0=g[0][0]
            t=clamp((d-k0)/(g[-1][0]-k0))
            mid,along=self.finger(j,t)
            dx=x-hermite(d,g,1);dy=y-hermite(d,g,2)
            a=unit(along.cross(Y),X) if not grip else unit(X-along*along.x)
            b=unit(a.cross(along))
            f=palm.lerp(mid+a*dx*(.965 if grip else .925)+b*dy*(.939 if grip else .898),ramp(k0-12,k0+19,d))
            if grip:f.y-=3.1*gauss((d-k0)/12)*ramp(-6,-15,y)
            tone=.16*gauss((d-k0)/17)+.36*gauss((t-.55)/.103)+.57*ramp(.65,.94,t)
            return f,tone
        return palm,.11*ramp(5,86,d)
    def create(self):
        points,polys,_=load('Palm')
        skin=mat('Camellia   |   knuckles',0xd8b1a8,.493,sss=.144,bump=.25,vert=True)
        arr=[self.remap(tuple(map(float,p))) for p in points]
        d=unit(self.q.arms[self.s][1]-self.origin)
        def bend(p):
            a=self.M@p
            k=ramp(-42,8,p.z)
            v=a.lerp((self.M@Z).rotation_difference(d)@a,k)
            # The wrist sits inside the oval steel cuff. Ease the last
            # centimeter of skin into the bore, leaving the fingers untouched.
            if p.z<-51:
                if self.close:
                    # Compress only the inner pads. Leave the silhouettes and
                    # nail beds round as the fingers brace against the handle.
                    dr=p-self.center(p.x)
                    r=dr.length
                    extra=13.86-r+.76*ramp(-8,-13,dr.y)
                    delta=.5*(extra+sqrt(extra*extra+.32))
                    v+=self.M@unit(dr)*delta
                return v
            h=v.dot(d)  # radial clearance inside the cuff
            t=v-d*h
            wide=unit(d.cross(-Y))
            deep=wide.cross(d)
            ellipse=hypot(t.dot(wide),t.dot(deep)/.858)
            r=25.62+2.13*ramp(8,-18,h)
            correction=.5*((ellipse-r)+sqrt((ellipse-r)**2+1.31))
            return v-t*(correction*ramp(-45,-19,h)*ramp(-51,-33,p.z)/max(.1,ellipse))
        vertices=[bend(p) for p,_ in arr]
        if self.close:
            # Relax the fleshy root of the opposing thumb into the thenar
            # eminence after the wrist bends. Keep the knuckles and tips fixed.
            rings=[set() for _ in vertices]
            for face in polys:
                for i,j in zip(face,face[1:]+face[:1]):
                    rings[i].add(j)
                    rings[j].add(i)
            weights=[.58*ramp(6,22,p.x)*ramp(-65,-46,p.z)*ramp(-1,-20,p.z)
                     *ramp(-8,5,p.y)*ramp(41,24,p.y) for p,_ in arr]
            for _ in range(6):
                vertices=[v.lerp(sum((vertices[j] for j in ring),V((0,0,0)))/len(ring),w)
                          if w>0 and ring else v for v,w,ring in zip(vertices,weights,rings)]
        body=mesh('Hand'+side(self.s),self.g,vertices,polys,skin,
                  colors=[tint(0xe1b7af,0xbc7373,t) for p,t in arr],n=2,par=self.holder,flip=self.s>0)
        if 'probe' in args:
            print("GRIP",self.s,'pivot',self.M@self.shaft)
            print("HAND_XYZ",*(self.M@q for q in [X,Y,Z]))
            print("THUMB",*[self.M@(self.thumb(j/5)[0]-self.shaft) for j in range(6)])
        self.nails(body)
        return body
    def nails(self,body):
        tree=bvh(body)
        polish=mat('Shell pink   |   nails',0xd6a6a0,.296,sss=.056,coating=.34,vert=True)
        for j in range(5):
            pts=[]
            def site(u,v):
                t=(.772 if j==0 else .811)+(.185 if j==0 else .152)*v
                t+=.015*(2*u-1)**2*(1-v)
                p,d=self.finger(j,t) if j!=4 else self.thumb(t)
                b=unit(X-d*d.x)
                if j==4:
                    b=unit(d.cross(-Y-X*.56-Z*.37 if self.close else Y))
                n=unit(d.cross(b))
                k=(u-.5)*2
                w=(3.41 if j==0 else (4.7 if j==4 else 4.03))*(1-.37*(2*v-1)**6)
                source=self.M@(p+b*w*k+n*10.26)
                ray=-(self.M@n)
                co,normal,_,_=tree.ray_cast(source*L,ray,.012)
                if co is None:
                    co,normal,_,_=tree.find_nearest((source+ray*4)*L)
                return co/L-ray*(.135+.21*sin(pi*u)*sin(pi*v))
            grid('Nail %d'%j+side(self.s),self.g,site,9,12,polish,par=self.holder,n=1,thick=.17,flip=self.s<0,
                 paint=lambda u,v,p:tint(0xb97675,0xebc5bd,.21+.57*ramp(.77,.886,v)))
    def mock(self):
        center=self.M@self.shaft
        m=basis(self.M@Y,self.M@Z,self.M@X*(-self.s))
        prof('Shaft axis',self.g,center,[(-91,14),(62,14)],clay,32,M=m,par=self.holder)
        orb('Rivet',self.g,center+(self.M@Y*-12),9,mat('Nickel',0x3d3536,.29,.862),par=self.holder)
def make(q):
    q.grips={}
    for s in (-1,1):
        a=Grip(q,s);q.grips[s]=a
        a.create()
        if 'stick' in args:a.mock()
    phase('Hands')
