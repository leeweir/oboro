"""Sakasa. Bells, faulted stairways and the three gates above the sky."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from torii import *
from studio import light_rig,aim

class Court(Model):
    def __init__(self):
        super().__init__(4)
        self.section=0
    def select(self,tag,bone=-1):
        super().select(tag,self.section)

def votive(a,i):
    # Each stone post is held together only by the lintel on the movable bell.
    a.section=i*3
    a.select('Votive · wind carved foot')
    a.lathe([(-.082,.413),(.041,.413),(.062,.394),(.081,.343),(.117,.337),(.187,.272),
             (.214,.218),(.243,.204),(.276,.146),(.42,.133),(.473,.148),(.519,.219),
             (.534,.222),(.547,.019)],cloud,STONE,12,shade=lambda u,v:.71+.17*sin(19*u)+.13*cos(37*v))
    a.hoop(.201,.251,.251,.021,gilt,BRASS,18)
    a.hoop(.487,.181,.181,.01,gilt,BRASS,18)
    a.section=i*3+1
    a.select('Votive · pierced firebox')
    a.lathe([(-.371,.018),(-.35,.231),(-.319,.298),(-.271,.311),(-.237,.219),(.156,.204),(.211,.24),
             (.278,.266),(.281,.018)],lead,STONE,8)
    for h,r in [(-.298,.309),(-.244,.235),(.169,.211),(.211,.243)]:
        a.hoop(h,r,r,.012,gilt,BRASS,16)
    for j in range(4):
        with a.at(rot=roll(y=j*pi/2)):
            with a.at((0,-.031,.221),roll(z=pi/4)):
                beam(a,(0,0,0),(.189,.189,.023),brass,BRASS,.012)
                beam(a,(0,0,.017),(.147,.147,.024),0x1f3944,LACQUER,.012)
            for n in range(4):
                with a.at((0,-.031,.248),roll(z=pi*n/2)):
                    a.orb((0,.046,0),(.016,.042,.009),0xff9b33,LIGHT,9,5)
            for s in sides:
                a.tube([(s*.145,-.277,.171),(s*.145,.207,.171)],.015,gilt,BRASS,6)
    a.section=i*3+2
    a.select('Votive · tiled cap and copper finial')
    a.lathe([(-.336,.007),(-.316,.251),(-.281,.296),(-.262,.388),(-.216,.396),
             (-.171,.328),(-.134,.26),(-.041,.169),(-.029,.127),(.037,.073),(.059,.016)],
             stone,STONE,18,bias=lambda p,k,v:p+V(0,.042*cos(6*k)*(1-v),0))
    for j in range(6):
        p=tau*j/6
        a.silk([ring(p,-.011,.119),ring(p,-.117,.229),ring(p,-.148,.354),ring(p,-.113,.447)],
               lambda t:.021-.014*t,bronze,BRASS,9,5)
    a.lathe([(-.067,.132),(-.026,.112),(.045,.064),(.119,.128),(.182,.089),(.267,.006)],brass,BRASS,16)
    for n in range(2):a.hoop(.058+n*.019,.102,.102,.006,0xff8e19,LIGHT,18)

def crystal(a,point,r,h,split):
    # Explicit split edges keep the illuminated rim sharp at grazing angles.
    with a.at(point,roll(rnd(-.166,.166),rnd(0,pi),rnd(-.288,.288))):
        sides=6
        top=[ring(tau*j/sides,rnd(.03,.21)*r,r*rnd(.86,1.15)) for j in range(sides)]
        base=[p*.71+V(.14*r,-h*.63,.04*r) for p in top]
        tip=V(-.11*r,-h,-.03*r)
        for j in range(sides):
            k=(j+1)%sides
            shade=choose([0x22314c,0x344462,0x194059,0x475368])
            a.mesh([base[j],base[k],top[k],top[j]],[(0,1,2,3)],shade,STONE)
            a.mesh([base[j],tip,base[k]],[(0,1,2)],tint(shade,.61),STONE)
            if split and j%2:
                a.tube([tip,base[j],top[j],top[k]],lambda v:.009+.011*sin(pi*v),0x75f1ff,LIGHT,4)
        a.mesh(top,[range(sides)],0x69a8b6,METAL)

def procession(a,i):
    a.section=12+i
    a.select('Inverted sanctuary · columns')
    torii(a,[],False)
    for s in sides:
        a.select('Inverted sanctuary · opal inlay')
        a.tube([(s*3.143,.117,.492),(s*3.114,1.644,.371),(s*2.998,6.213,.306)],
               .026,0x89fcff,LIGHT,5)
        for j in range(7):
            with a.at((s*(4.031-.147*j),.198,-1.474*j)):
                beam(a,(0,0,0),(.214,1.115,.214),russet,WOOD)
                a.orb((0,.639,0),(.149,.156,.149),0xf6b872,LIGHT,8,4)
        a.silk([(3.911*s,.673,0),(3.729*s,.716,-4.399),(3.189*s,.826,-8.851)],.056,brass,BRASS,13,7)
    a.select('Inverted sanctuary · golden fault')
    for j in range(9):
        beam(a,(0,-.136-.182*j,-1.121*j),(8.759-j*.29,.432,1.215),stone,STONE,.047)
        beam(a,(0,-.251-.182*j,.576-1.121*j),(8.526-j*.29,.025,.061),0x83dccc,LIGHT,.011)
    for n in range(22):
        crystal(a,(rnd(-4,4),-.314,rnd(-9.3,.1)),rnd(.46,1.682),rnd(2.3,4.7),n%3==1)
    a.select('Inverted sanctuary · bronze lunar seal')
    with a.at((0,5.463,.12),scale=1.683):
        crest(a)
    for r,w in ((4.49,.021),(4.64,.033),(4.71,.016)):
        a.tube([V(r*sin(j*tau/96),3.77+r*cos(j*tau/96),-.622) for j in range(97)],w,
               0xffce81 if w<.029 else 0x65d7fa,LIGHT,6,closed=True)
    for j in range(32):
        k=j*tau/32
        a.tube([V(r*sin(k),3.77+r*cos(k),-.622) for r in (4.725,4.953 if j%4 else 5.22)],
               [.036,.009],0xace5df,LIGHT,5)

def floating(a,i):
    a.section=15+i
    a.select('Fracture · floating basalt')
    for j in range(5):
        r=rnd(.178,.56)
        crystal(a,(rnd(-1.685,1.685),rnd(-.53,.31),rnd(-.61,.613)),r,rnd(.523,1.736),True)
    for n in range(7):
        with a.at((rnd(-1.683,1.683),rnd(.06,1.553),rnd(-1.11,.19)),roll(rnd(-1,1),rnd(-1,1),rnd(-1,1))):
            size=rnd(.049,.161)
            beam(a,(0,0,0),(size*2,size*1.286,size*.671),0x68cbd9,METAL,.012)
    if i%3!=1:
        with a.at((0,.481,0),roll(z=rnd(-.27,.27))):
            beam(a,(0,-.334,0),(1.827,.28,.923),cloud,STONE,.031)
            beam(a,(-.45,.107,0),(.271,1.468,.257),verm,WOOD)
            beam(a,(.143,.53,0),(2.01,.213,.296),cedar,WOOD)
            beam(a,(.181,.678,0),(2.171,.079,.393),brass,BRASS)
            for k in range(5):
                a.tube([(-.646+.311*k,.607,.174),(-.646+.311*k,.696,.174)],.026,0xffcc73,LIGHT,4)

init()
a=Court()
for i in range(4):votive(a,i)
for i in range(3):procession(a,i)
for i in range(9):floating(a,i)
objects=a.finish()
save_mesh(objects,'Ruins')
data=json.loads((ROOT/'.tools/pose.json').read_text())
ids=data['layout']['Relic']
collection=bpy.data.collections['Sakasa']
rig=[]
for k in range(ids['Count']):
    obj=bpy.data.objects.new('Reflection / %02d'%k,None)
    collection.objects.link(obj);obj.rotation_mode='QUATERNION'
    obj.empty_display_size=.067
    rig.append(obj)
for obj in objects:obj.parent=rig[obj['boneIndex']]
for n,frame in enumerate(data['ruins']):
    for i,obj in enumerate(rig):
        first=i*ids['Stride']
        x,y,z,rx,ry,rz,scale=frame[first:first+7]
        if n and frame[first:first+7]==data['ruins'][n-1][first:first+7] and n+1<len(data['ruins']) and frame[first:first+7]==data['ruins'][n+1][first:first+7]:continue
        obj.location=(x,-z,y);obj.scale=(scale,)*3
        q=Quaternion((0,0,1),ry)@Quaternion((1,0,0),rx)@Quaternion((0,-1,0),rz)
        if obj.rotation_quaternion.dot(q)<0:q.negate()
        obj.rotation_quaternion=q
        for path in ('location','scale','rotation_quaternion'):obj.keyframe_insert(data_path=path,frame=n+1)
sc=bpy.context.scene;sc.frame_end=len(data['ruins']);sc.render.fps=30
light_rig()
sc.frame_set(dict((label,i) for i,label in data['markers'])['镜界 · 倒悬']+39)
sc.camera.location=B((4.946,2.289,1.421));aim(sc.camera,B((-2,6,-15)));sc.camera.data.lens=33
bpy.ops.wm.save_as_mainfile(filepath=str(ART/'Sculpt/Ruins.blend'),compress=True)
