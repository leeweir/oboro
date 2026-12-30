"""Build the non-destructive Blender atelier scene."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from studio import *
from surfaces import *
import visage
from pose import Pose

def booth():
    env(0x8794ad,.32)
    area('A   silk',(-490,-610,2180),(0,0,1640),19,530,0xffeee3)
    area('B   winter blue',(660,-180,1830),(0,0,1650),8,565,0xbaccff)
    area('C   rime',(-200,420,2020),(0,0,1640),28,410,0xb4d6ff)
    area('D   bounce',(10,-525,1350),(0,0,1560),2.4,400,0xffeae4)
    area('E   moonlight',(475,370,2180),(0,0,1650),19,270,0xffefeb)
def face(p,hero=False):
    visage.sculpt(p)
    if 'hair' in args:
        import hair
        hair.build(p,hero)
    if 'mask' in args:
        import relics
        relics.mask(p)
def construct():
    phase('New master')
    if 'complete' in args:args.extend('hair mask dress trim skirt feet sleeves hands ice'.split())
    if 'hero' in args and 'complete' in args:args.append('fans')
    q=Pose('hero' in args)
    if 'nohead' not in args:face(q.head,q.hero)
    if 'dress' in args:
        import dress
        dress.body(q)
        dress.obi(q)
    if 'skirt' in args:
        import skirt
        skirt.Robe(q).build()
    if 'trim' in args:
        import florals
        florals.clasp(q)
    if 'hands' in args:
        import hands
        hands.make(q)
        if 'fans' in args:
            import ice
            for j in (-1,1):ice.fan(q,j)
    if 'sleeves' in args:
        import sleeve
        sleeve.make(q)
    if 'ice' in args:
        import ice
        ice.plates(q)
        if q.hero or 'halo' in args:ice.halo(q)
    if 'feet' in args:
        import armor
        armor.feet(q)
    if 'hair' in args and 'dress' in args and 'nohead' not in args:
        import hair
        hair.settle(q)
    phase('Sculpt complete')
    return q

if __name__=='__main__':
    q=construct()
    booth()
    if 'full' in args:
        area('Wall',(-1262,-1693,1467),(0,0,781),112,1553,0xffeee6)
        area('Right wall',(1382,-724,1256),(0,-150,756),43,1336,0xc9dcff)
        area('Back wall',(0,1754,2390),(0,0,835),191,1311,0xced7e9)
    sc.view_settings.exposure=float(param('exp',-.88))
    size=int(param('res',560))
    samples=int(param('spp',5))
    mid=param('mid','1650')
    ext=float(param('ext',.324))
    prefix=param('out','face')
    if 'save' in args: bpy.ops.wm.save_as_mainfile(filepath=str(work/(prefix+'.blend')),compress=True)
    for a in param('angles','0,45,90').split(','):
        ang=radians(int(a))
        focus=V((float(param('x',0)),float(param('y',-26)),float(mid)))
        if 'wrist' in args:
            s=int(param('wrist',-1));focus=q.arms[s][2]+q.grips[s].M@V((0,23,-71))
        c=camera('Study  '+a,focus+V((1000*sin(ang),-1000*cos(ang),float(param('dz',0)))),focus,w=ext,ortho=True)
        render(c,work/(prefix+a+'.png'),size,size,samples)
