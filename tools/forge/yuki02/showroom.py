"""Lighting and lens studies, then delivery scene assembly."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from studio import *
from surfaces import *
import build
BG='81  |  Studio sweep'
def sweep():
    m=mat('Stage   |   seamless canvas',0x514e52,.742,spec=.052)
    curve=[(-4600,0),(0,0),(730,0),(1660,0),(2000,0),(2390,28),(2690,182),(2870,481),(2920,885),(2920,2304),(2920,6341)]
    def stage(u,v):
        y,z=spline([V(p) for p in curve],v)
        return V(((u-.5)*19348,y,max(0,z)-.24))
    grid('Studio   |   sweep',BG,stage,4,44,m,n=1)
def softbox(name,eye,to,pwr,w,h,col):
    l=area(name,eye,to,pwr,w,col,shape='RECTANGLE')
    l.data.size_y=h*.001
    return l
def studio():
    env(0xd4daef,.127)
    center=(0,0,1121)
    area('Muslin   |   key',(-1550,-2070,2553),center,107,1420,0xffeee8)
    softbox('Silk   |   cool bounce',(1329,-1820,1640),center,56,785,1990,0xb9d1f7)
    softbox('Rim   |   winter',(1156,1003,2330),(0,0,1244),118,686,1148,0xe4eeff)
    softbox('Rim   |   warm',(-1452,1087,1568),center,56,412,1696,0xffdfcc)
    area('Sky   |   feather',(-43,189,2936),center,31.6,1106,0xb4caff)
    area('Lower bounce',(-164,-2174,245),(0,0,389),22,1051,0xfffbf6)
    area('Sweep   |   gray',(0,1221,1905),(0,2820,1006),60.5,1402,0xe0e1e9)
    sweep()
def night():
    env(0xa2bfe3,.094)
    center=(0,0,1236)
    softbox('A   |   moon through cloud',(-1162,-1700,3050),(0,0,1340),48.4,671,599,0xffeee4)
    softbox('B   |   winter reflection',(1326,-1810,1412),center,14.6,745,1870,0xc8d7fa)
    softbox('C   |   outline',(1183,1143,2452),(0,0,1528),127,608,966,0xbfd8ff)
    softbox('D   |   fire at left',(-1038,1008,1360),(0,0,1173),77,293,1521,0xffc8a0)
    area('E   |   ice pool',(-1135,-1147,324),(0,0,832),11.5,916,0x92b3e8)
    area('F   |   face card',(-190,-980,1997),(0,-59,1612),2.17,337,0xffdcce)
    area('G   |   silver crest',(-118,654,2948),(0,-80,1447),49,718,0x94baff)
    softbox('Low silver   |   trim',(705,-1323,619),(84,-113,459),11.7,338,892,0xe0eaff)
    softbox('Ice rim   |   dress',(1527,556,461),(89,-56,660),32.7,284,682,0x9dbdf6)
    area('H   |   ground',(-25,-1265,2380),(-566,-669,0),23,822,0xa3bef5)
def halation():
    sc.render.compositor_device='CPU'
    a=bpy.data.node_groups.new('Soft halation','CompositorNodeTree')
    if hasattr(sc,'compositor_effects'):
        effect=sc.compositor_effects.new('Soft halation')
        effect.node_group=a
        effect.enable_for_render=True
    else:
        sc.compositing_node_group=a
    a.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
    layers=a.nodes.new('CompositorNodeRLayers');layers.location=(-422,0)
    bloom=a.nodes.new('CompositorNodeGlare');bloom.location=(-166,0)
    bloom.inputs['Type'].default_value='Fog Glow'
    bloom.inputs['Quality'].default_value='High'
    bloom.inputs['Threshold'].default_value=1.157
    bloom.inputs['Strength'].default_value=.292
    bloom.inputs['Smoothness'].default_value=.285
    bloom.inputs['Size'].default_value=.464
    output=a.nodes.new('NodeGroupOutput');output.location=(146,0)
    a.links.new(layers.outputs['Image'],bloom.inputs['Image'])
    a.links.new(bloom.outputs['Image'],output.inputs[0])
def optics(q):
    c={}
    def lens(key,name,eye,to,fl=76,dof=0,aperture=4):
        o=c[key]=camera(name,eye,to,lens=fl)
        if dof:
            o.data.dof.use_dof=True
            o.data.dof.focus_distance=dof*.001
            o.data.dof.aperture_fstop=aperture
            o.data.dof.aperture_blades=9
        return o
    if q.hero:
        lens('hero','01   |   The lost bride',(-330,-4088,943),(-159,0,921),65.49,4003,4.37)
        lens('close','02   |   Cold gaze',(-93,-1389,1651),(12,-40,1635),79,1320,4.63)
        lens('bust','03   |   Silence',(-230,-2172,1488),(0,-22,1520),83,2118,5.1)
        lens('fan','04   |   Crystal fan',(-423,-1560,1666),(-611,-220,1613),59.1,1322,6.2)
        lens('obi','05   |   Red thread',(691,-1578,1227),(73,-106,1004),83.1,1585,6.7)
        lens('back','06   |   Reverse',(-1635,3973,1100),(-106,0,950),68.6)
        lens('trim','07   |   Plum embroidery',(477,-2068,762),(49,-104,422),73.5,1956,8.5)
        lens('mask','08   |   Broken smile',(-708,-835,1720),(-61,-80,1684),110,992,6.2)
        lens('wide','09   |   Duel',(-623,-3213,1385),(-189,-27,1478),62.83,3112,4.21)
    else:
        lens('hero','01   |   The lost bride',(-1070,-4479,1156),(0,0,905),80.3)
        lens('close','02   |   Portrait',(51,-1342,1645),(6,-31,1617),84,1277,6.8)
        lens('detail','03   |   Hem',(850,-1520,821),(66,-156,712),56.5)
    for i,a in enumerate((0,90,180,-90,40,-47,145)):
        eye=(4200*sin(radians(a)),-4200*cos(radians(a)),1128)
        c[str(a)]=camera('Plate  %02d  |  %d°'%(i+1,a),eye,(0,0,900),w=1.956,ortho=True)
    return c
def shots(c,pose=None):
    prefix=param('out','study')
    base=int(param('res',849))
    samp=int(param('spp',9))
    for key in param('shots','hero,close').split(','):
        if key in ('skip',''):return
        ratio=1.25
        if key=='hero':ratio=.8 if 'hero' in args else .67
        if key in ('close','bust','detail'):ratio=1 if key!='bust' else .805
        if key=='fan':ratio=1.456
        if key=='trim':ratio=.837
        if key=='mask':ratio=.94
        if key=='wide':ratio=1.78
        if key=='obi':ratio=.817
        if key.lstrip('-').isdigit():ratio=.578 if 'hero' not in args else .965
        w=round(base*min(1,ratio));h=round(base*min(1,1/ratio))
        cam=c.get(key,c["0"]) if key.lstrip("-").isdigit() else c[key]
        if pose is not None and not pose.hero:
            angle=key.lstrip('-').isdigit()
            pose.anchor.rotation_euler.z=-radians(float(key)) if angle else 0
            if angle:cam=c['0']
        render(cam,work/(prefix+key+'.png'),w,h,samp)
if __name__=='__main__':
    q=build.construct()
    c=optics(q)
    if 'set' in args:
        import shrine
        shrine.build(q)
        if 'noglow' not in args:halation()
    if 'night' in args:night()
    else:studio()
    sc.view_settings.exposure=float(param('exp',-.43))
    phase('On set')
    shots(c,q)
