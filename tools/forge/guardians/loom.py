"""Embroider curved strokes in cloth coordinates. x along weft, y along warp.
A satin stitch has its own underlay, crown, gold couching and cross threads."""
from finish import *
rootgold=textile('Kasuri   /   umber',0x552611,.548,chafe=.279)
goldthread=mat('Kasuri   /   aged gold',0x935627,.453,.457,bump=.384,sheen=.147)
yellow=mat('Kasuri   /   gold wire',0xd09b4c,.394,.493,bump=.29,sheen=.154)
cream=mat('Kasuri   /   soft highlight',0xffda86,.459,.373,bump=.197,sheen=.124)
ricewhite=textile('Kasuri   /   silk white',0xefe2c5,.547,scale=176,sheen=.341,chafe=.087)
pearl=textile('Kasuri   /   pearl shade',0xa79d90,.541,scale=176,sheen=.271)
pitch=textile('Kasuri   /   indigo silk',0x222233,.494,scale=146,sheen=.367)
ruby=textile('Kasuri   /   benibana',0xbc2819,.513,sheen=.263,chafe=.107)
class Loom:
    def __init__(self,g,p,fn,seed=452):
        palette=[rootgold,goldthread,yellow,cream,ricewhite,pearl,pitch,ruby]
        self.piece=Batch('Kinsai   /   satin',g,palette,p)
        self.edges=LineSet('Kinsai   /   outline',g,palette,res=1,par=p)
        self.stitch=LineSet('Kinsai   /   couching',g,palette,res=0,par=p)
        self.fn=fn
        self.rng=Random(seed)
    def line(self,points,r=.8,mt=3,h=2.,loop=False):
        self.edges.add([self.fn(q[0],q[1],h) for q in points],r,mt,loop)
    def silk(self,path,w,shade=1,*,h=2.4,border=0,shine=2,turn=1,satin=True,chart=True,detail=1):
        if callable(path):
            path=samples(path,45)
        path=[V(c) for c in path]
        length=sum((b-a).length for a,b in zip(path,path[1:]))
        n=max(11,round(length/3.14*detail))
        points=arc(path,n)
        frame=[]
        for i,q in enumerate(points):
            tangent=unit(points[min(n,i+1)]-points[max(0,i-1)],V((0,1)))
            frame.append(V((-tangent[1],tangent[0])))
        def field(u,t):
            j=min(n-1,int(n*t))
            d=n*t-j
            unit0=frame[j].lerp(frame[j+1],d)
            a=points[j].lerp(points[j+1],d)
            r=ev(w,t)
            return a+unit0*((2*u-1)*r)
        def stroke(u,t,extra=0):
            x,y=field(u,t)
            return self.fn(x,y,h+extra+min(1.914,ev(w,t)*.231)*arch(u)**.59)
        self.piece.grid(stroke,6,n,shade,flip=True)
        if chart and border!=None:
            for side0 in (0.,1.):
                self.edges.add([stroke(side0,j/n) for j in range(n+1)],
                                lambda t:min(1.341,ev(w,t)*.371),border)
        if shine!=None:
            u=.261 if turn==1 else .739
            self.edges.add([stroke(u,j/n,.34) for j in range(n+1)],
                           lambda t:min(.921,ev(w,t)*.21),shine)
        if satin and not fast:
            for j in range(1,n,2):
                mt=self.rng.choice([shade,shine if shine!=None else shade,shade])
                slant=self.rng.uniform(-.53,.53)
                self.stitch.add([stroke(u/4.,(j+u/4.*slant)/n,.21) for u in range(5)],self.rng.uniform(.193,.446),mt)
    def finish(self):
        self.piece.finish(thick=1.341)
    def cloud(self,x,y,k=1.,s=1,h=2):
        def path(q):return [(x+s*k*a,y+k*b) for a,b in q]
        def trail(q,r,shade=1,z=0,shine=2):
            self.silk(path(q),lambda t:r*k*(.323+.934*arch(t)**.53),shade,h=h+z,turn=s,shine=shine)
        trail([(61,49),(42,44),(18,46),(-7,33),(-42,39),(-76,23),(-86,-1),
               (-72,-27),(-46,-31),(-35,-55),(-8,-65),(17,-60),(26,-49),
               (30,-32),(54,-37),(75,-23),(82,-4),(73,14),(49,21),(23,18)],10.77,1,0,2)
        trail([(78,4),(78,19),(70,32),(51,34),(27,29),(11,14)],6.33,1,.3,3)
        trail([(-48,-23),(-55,-43),(-38,-67),(-19,-73),(-2,-68)],5.27,1,.7)
        trail([(-36,-17),(-34,-34),(-15,-47),(.7,-46),(13,-36),(4,-25),(-9,-29)],9.11,2,1,3)
        trail([(-79,8),(-61,23),(-43,14),(-25,26),(-3,31),(14,16)],9.625,2,1.13,3)
        trail([(7,-11),(19,-23),(39,-23),(58,-21),(63,-3),(44,8),(33,3),(37,-7),(45,-8)],9.,1,1.27)
        trail([(-31,16),(-49,10),(-64,0),(-60,-13),(-44,-20),(-25,-14)],10.4,1,1.33)
        def spiral(t):
            a=t*2.31*pi+1.031
            b=mix(39,1,t)
            return (x+k*s*(-7+cos(a)*b),y+k*(sin(a)*b-2))
        self.silk(spiral,lambda t:(9.141+3.23*arch(t)-4.27*t**9)*k,2,h=h+2.6,shine=3)
    def bolt(self,x,y,k=1,h=2.1):
        # Folded gold cloth with sharp mitred bends. The return under the
        # middle bight is visibly darker than the upper face of the bolt.
        rows=[((47,-54),(47.4,-53.7)),((-44,11),(-3,-11)),((4,3),(39,-21)),((-54,69),(-53.6,69.2))]
        for j in range(3):
            a0,a1=[V(q) for q in rows[j]]
            b0,b1=[V(q) for q in rows[j+1]]
            def strip(u,t):
                a,b=a0.lerp(a1,u).lerp(b0.lerp(b1,u),t)
                return self.fn(x+k*a,y+k*b,h+.677*arch(u)+.453*j)
            self.piece.grid(strip,6,28,1 if j==1 else 2,flip=j==1)
            for u in (0.,1.):
                self.edges.add([strip(u,i/28) for i in range(29)],1.31,0)
            self.edges.add([strip(.814,i/28)-Y*.644 for i in range(29)],.891,3)
