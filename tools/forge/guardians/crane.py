"""Tsuru. Gold couching and relief embroidery worked onto the actual folds.
The drawing is in traditional square pattern coordinates. Small stitches,
rachides and guard feathers are separate from the cloth and remain editable."""
from loom import *
def embroider(g,p,vert,faces):
    tree=BVHTree.FromPolygons(vert,faces)
    k=1.713 if hero else 1.583
    ox=821 if hero else 6
    oz=929 if hero else 1027
    for face in (-1,1):
        rng=Random(792)
        missing=[]
        grp=g+'/8.2   |   '+('表' if face>0 else '裏')
        def field(x,y,h):
            # Anchor the embroidery on the real weave. Retain the small
            # distortions as each feather crosses a crest of the fabric.
            xx=ox-face*(x-211)*k
            zz=oz-(y-268)*k
            if hero:zz-=.048*(xx-ox)
            xx+=2.13*sin(.022*zz+.91)+1.43*sin(.053*xx)
            zz+=2.371*cos(.023*xx)+1.734*sin(.071*xx+.034*zz)
            hit,n,ix,dist=tree.ray_cast(V((xx,-1200,zz)),Y,3851)
            if hit is None:
                missing.append((xx,zz))
                hit,n,_,_=tree.find_nearest(V((xx,473 if hero else 214,zz)))
            if n.y<0:n=-n
            return hit+face*unit(n*.432+Y*.568)*(.85+h*.631)
        w=Loom(grp,p,field,seed=42)
        # A tarnished pale metal with exposed silk in the pits.
        golds=forge('Kinran   /   tarnished moon',0xc99a58,.487,.564,wear=.878,under=0xdbb272,
                    scale=153,burn=0x42201a,depth=.248)
        oldsilk=textile('Kinran   /   ivory',0xd8c3a3,.491,sheen=.274,scale=197,chafe=.217)
        for i,m in [(1,golds),(4,oldsilk)]:
            w.piece.mt[i]=m
            w.edges.data.materials[i]=m
            w.stitch.data.materials[i]=m
        def silk(pts,r,shade=4,h=2.,edge=6,shine=3,taper=True,turn=1):
            w.silk(pts,r if callable(r) else (lambda t:r*(.041+.959*arch(t)**.713)) if taper else r,
                   shade,h=h,border=edge,shine=shine,turn=turn,detail=1.76 if fast else 2.32)
        def line(pts,r=.55,mt=1,h=3.):
            w.line(smooth(pts,max(9,len(pts)*4)),r,mt,h)
        def bead(x,y,rx,ry,c,h):
            silk([(x-rx,y),(x,y),(x+rx,y)],lambda t:ry*sqrt(max(.0003,1-(2*t-1)**2)),c,h,None,None)
        def arcmoon(t):
            a=-2.134+3.649*t
            r=59.6+4.61*sin(t*pi)
            return V((222+cos(a)*r,172+sin(a)*r))
        def moonband(t):
            return 8.354*arch(t)**1.146*(.845+.142*sin(44*t)+.106*cos(137*t))+.053
        silk(arcmoon,moonband,1,1.6,0,2)
        l=[]
        for i in range(122):
            t=(i+.13)/122
            a=arcmoon(t)
            d=unit(arcmoon(t+.001)-arcmoon(t-.001))
            p1=a+V((d.y,-d.x))*moonband(t)*.721
            l.append(p1)
        for i,j in [(0,15),(19,34),(36,77),(79,97),(104,112),(114,121)]:
            w.line(l[i:j+1],.967,3,3.11)
        for i in range(125):
            t=rng.uniform(.037,.982)
            a=arcmoon(t)
            d=unit(arcmoon(t+.001)-arcmoon(t-.001))
            b=a+V((d.y,-d.x))*moonband(t)*rng.uniform(-.89,.82)
            size=rng.uniform(.217,1.363)
            line([b-d*size,b+V((.47,-.273)),b+d*size*1.71],size,0 if i%4 else 2,4.8)
        # String-like cloud scrolls. A long thread is left running across
        # each open spiral as in a tarnished kinran brocade.
        cloudpaths=[
            [(71,304),(88,302),(97,297),(107,298),(113,290),(126,289),(132,282),(146,279),(161,286),(163,295),(172,304),(169,319),(160,329),(157,342),(165,347),(189,345)],
            [(90,299),(117,302),(132,293),(144,294),(146,302),(136,304),(130,298)],
            [(130,282),(145,283),(152,292),(161,293)],
            [(115,312),(124,318),(139,322),(145,330),(142,339),(134,344),(128,343)],
            [(126,313),(135,317),(144,316),(152,319),(154,333),(148,343),(151,350),(177,348),(191,354),(218,352),(226,345),(226,334)],
            [(149,338),(168,341),(186,340),(194,332),(204,331),(211,325),(225,326),(233,333),(244,334),(252,340),(256,347)],
            [(176,343),(192,344),(205,339),(218,343),(220,349),(215,356),(201,357),(186,354)],
            [(278,220),(292,219),(311,222),(320,219),(318,213),(315,206),(324,213),(329,224),(322,229),(303,228),(293,224)],
            [(301,225),(309,225),(318,220),(316,216)],
            [(319,229),(331,235),(337,235)]]
        for j,path in enumerate(cloudpaths):
            silk(path,1.701 if j%3 else 2.43,1,2.36,0,2,turn=j%2*2-1)
            line(path,lambda t:.819*arch(t)**.71,3,4.65)
        for path in [[(212,265),(251,232),(278,211),(290,189)],
                     [(224,252),(259,232),(277,218),(288,209)]]:
            silk(path,4.124,5,3.,6,4)
        # Long fine legs, then splayed feet trailing the tail.
        for j,path in enumerate([[(239,274),(269,302),(301,341),(319,361)],
                                 [(233,275),(268,331),(289,363),(305,392)]]):
            if hero and j==1:path=[(238,277),(269,302),(301,326),(333,345)]
            silk(path,lambda t:1.944*(1-t*.63),5,3.13,0,3)
            end=V(path[-1])
            for i in range(3):
                d=V((17+6*i,14-9*i))
                line([end-V((11,11)),end,end+d*.746,end+d+V((0,-2.86))],lambda t:1.03*(1-.886*t),4,4.27)
        def feather(root,tip,width,curve,layer,shade=4):
            a,b=V(root),V(tip)
            tangent=unit(b-a)
            normal=V((tangent.y,-tangent.x))
            def fn(t):
                return a.lerp(b,t)+normal*(curve*arch(t)+.172*curve*sin(2*pi*t))
            def wid(t):
                return width*(.026+arch(t)**.699*(1.213-.525*t))
            silk(fn,wid,shade,layer,0,3 if shade==4 else 4,turn=1 if curve>0 else -1)
            line([fn(i/10) for i in range(1,10)],lambda t:min(.92,.314*width)*arch(t)**.531,6 if shade==4 else 0,layer+2.273)
            if (a-b).length>24.:
                for j in range(3):
                    t=.43+j*.132
                    pt=fn(t)
                    for s in both:
                        end=pt+normal*(s*wid(t)*.769)-tangent*3.757
                        line([pt,pt.lerp(end,.48)+tangent*.267,end],.351,5 if j%2 else 3,layer+2.061)
        # First wing. Long primaries splay away from the shaft while the
        # secondaries close toward the shoulder.
        for j,(x,y) in enumerate([(129,153),(143,146),(156,149),(170,155),(184,166),(195,178),
                                    (205,193),(213,204),(221,216),(225,228),(223,239)]):
            a=(164+j*5.04,208+j*5.77)
            feather(a,(x,y),6.04-j*.163,-4.137,4.317+.231*j,5 if j in (0,3,8) else 4)
        for j in range(9):
            feather((188+3.51*j,234+4.14*j),(158+6.273*j,186+6.57*j),4.87,-2.73,6.91+j*.167,5 if j%4==2 else 4)
        for j in range(6):
            feather((204+j*2.7,254+j*2.19),(177+j*6.82,215+j*5.431),4.24,-2.21,8.16+j*.21)
        # Body and the continuous neck, worked from beak to breast.
        silk([(180,272),(205,269),(223,262),(247,268),(265,284),(275,292)],
             lambda t:(.1+arch(t)**.683)*15.764,5,7.621,6,4)
        neck=[(147,237),(154,236),(165,238),(173,246),(179,260),(186,272),(198,277),
              (211,274),(221,268),(229,264)]
        silk(neck,lambda t:(4.923+2.441*cos(t*6.174)+1.13*sin(18*t))*(.561+.439*ramp(0,.064,t)),4,9.517,0,3)
        line([(153,241),(164,243),(172,255),(178,268),(186,277),(197,281),(213,277)],1.443,5,11.673)
        line([(146,239),(158,236),(167,241),(175,254),(181,267),(190,273),(198,274)],.787,6,12.47)
        silk([(147,237),(157,231),(165,233),(171,239)],3.271,7,12.34,0,7)
        silk([(115,226),(132,230),(149,236)],lambda t:.033+3.646*t,1,11.49,6,3)
        line([(115,226),(134,232),(149,238)],.714,6,13.24)
        bead(155,237,2.12,2.28,6,13.926)
        bead(154.6,236.4,.721,.686,4,15.5)
        for j in range(5):
            feather((203+6.11*j,267+j*1.36),(228+j*7.,294+j*3.41),4.618,-2.134,10.51+j*.127,5 if j%2 else 4)
        # Near wing crosses the rump. Give each primary a curving dark rachis.
        for j,(x,y) in enumerate([(269,231),(277,238),(287,247),(292,257),(304,269),(307,279),
                                    (313,294),(309,297),(299,300),(291,307),(284,315)]):
            a=(223+2.84*j,257+2.05*j)
            feather(a,(x,y),6.37-j*.111,5.85,9.63+j*.287,4 if j%4 else 5)
        for j in range(9):
            feather((216+j*3.23,254+j*2.41),(257+j*3.362,240+j*7.53),5.153,4.167,12.732+j*.211,5 if j%4==1 else 4)
        for j in range(8):
            feather((207+j*3.61,267+j*.58),(233+j*3.89,246+j*5.73),4.313,2.24,14.33+j*.21)
        w.finish()
        phase('Crane',face,'off panel',len(missing), (np.min(missing,axis=0),np.max(missing,axis=0)) if missing else '')
