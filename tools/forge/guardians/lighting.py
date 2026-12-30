"""Temporary fitting lights, seamless, and lens presets."""
from atelier import *
def bar(name,eye,to,power,w,h,col):
    a=area(name,eye,to,power,w,col,shape='RECTANGLE')
    a.data.size_y=h*L
    return a
def setup():
    env(0xd6d8ed,.165)
    sc.view_settings.exposure=-.649
    stage=mat('Unbleached canvas',0x65615e,.811,spec=.093)
    # The wheel and weapons use the short apron of the first product studio.
    apron=6800 if role=='Akaki' and not studio else 14800
    curve=[(-apron,0),(0,0),(1700,0),(2400,0),(2800,0),(3270,125),(3640,485),(3830,977),(3900,2568),(3900,7932)]
    fn=sbez(curve)
    def fabric(u,v):
        y,z=fn(v)
        return ((u-.5)*24468,y,max(0,z)-.4)
    grid('Canvas','81  •  Cyclorama',fabric,2,40,stage,n=1)
    center=(0,0,1210)
    area('01   /   Warm silk',(-1590,-2060,2820),center,181,1470,0xffead8)
    bar('02   /   Cool bounce',(1650,-2070,1690),center,87,906,2150,0xc7dafa)
    bar('03   /   Porcelain',(1735,1278,2476),(0,0,1478),173,641,1550,0xe1eeff)
    bar('04   /   Lantern',(-1712,1260,1791),center,114,450,2030,0xffd6a5)
    area('05   /   Ground',(-158,-2070,470),(0,0,717),45,1680,0xfff6ec)
    area('06   /   Crown',(-125,142,3313),(0,0,1617),92,1240,0xd9deff)
    area('07   /   Backdrop',(0,1670,2200),(0,3910,1292),242,2084,0xfff3ed)
    bar('08   /   Eye card',(-720,-1584,1655),(0,-155,1680),13.5,214,802,0xffdfc3)

def optics(model):
    cams={}
    def lens(key,eye,to,w,aspect=1,ortho=False,dof=0,f=6.3):
        assert isinstance(ortho,bool),key
        eye,to=V(eye),V(to)
        ob=camera(key,eye,to,lens=36*(eye-to).length/w,w=w*L,ortho=ortho)
        if dof:
            ob.data.dof.use_dof=True
            ob.data.dof.focus_distance=((eye-to).length+dof)*L
            ob.data.dof.aperture_fstop=f
            ob.data.dof.aperture_blades=9
        ob['Aspect']=aspect
        ob['Width']=w
        cams[key]=ob
        return ob
    ht=model.height
    for a in [0,45,90,130,180,225,270,315]:
        t=V((0,0,ht*.497))
        asp=model.ratio if hero else model.studioratio
        w=ht*1.104*max(1,asp)
        lens(str(a),t+rz(radians(a))@(-Y*7200)+Z*338,t,w,asp,True)
    model.lenses(lens)
    return cams
def preview(cams):
    prefix=param('out','study')
    size=int(param('res',816))
    sample=int(param('spp',8))
    for shot in param('shots','0').split(','):
        if shot in ('','none'):continue
        if shot.isnumeric():
            CONTROL.rotation_mode='XYZ'
            CONTROL.rotation_euler.z=-radians(int(shot))
            c=cams['0']
        else:
            CONTROL.rotation_euler.z=0.
            c=cams[shot]
        ratio=c['Aspect']
        w=round(size*min(1,ratio));h=round(size*min(1,1/ratio))
        render(c,work/(prefix+'-'+shot+'.png'),w,h,sample)
