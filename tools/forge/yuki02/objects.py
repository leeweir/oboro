"""A prop plate. All four items are renders of the same modeled parts."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from studio import *
from surfaces import *
import ice, hands, relics
from pose import Pose
def study():
    q=Pose(True)
    q.grips={s:hands.Grip(q,s) for s in (-1,1)}
    for s in (-1,1):
        a=ice.fan(q,s)
        a.parent=None
        setx(a,(-239,0,65 if s<0 else -331),ry(.0 if s<0 else -.023))
        a.scale=(1.077,)*3 if s<0 else (1.294,)*3
    ice.halo(q)
    r=next(o for o in sc.objects if o.name.startswith('Sixfold   |'))
    r.parent=None;setx(r,(314,-4,218),Matrix.Identity(3))
    r.scale=(.658,)*3
    a=relics.mask()
    setx(a,(346,-10,-167),rz(-.194)@rx(.08))
    a.scale=(2.13,2.12,2.068)
    grid('Smoked velvet','81  |  Backdrop',lambda u,v:V(((u-.5)*5000,74,(v-.5)*3200)),1,1,mat('Velvet',0x44434b,.67,bump=.36))
    c=camera('Catalog',(-68,-2900,0),(-24,0,0),w=1.335,ortho=True)
    env(0xcbd0df,.202)
    area('Window',(-850,-1074,930),(0,0,0),36.6,643,0xffe9d8)
    area('Bounce',(1010,-648,314),(0,0,-15),24.4,427,0xb8d1ff)
    area('Dome',(60,-374,1430),(138,0,3),28.7,514,0xc4d2ff)
    area('Back',(120,-81,-1380),(0,0,-319),5.6,847,0xe3e7ff)
    sc.view_settings.exposure=-.53
    return c
if __name__=='__main__':
    c=study()
    res=int(param('res',1140))
    render(c,(show if 'ship' in args else work)/(param('out','Yuki-Catalog')+'.png'),res,round(res*2/3),int(param('spp',12)))
