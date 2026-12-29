"""Yukikage. A full three-dimensional fox for the moon-blade technique."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from atelier import *
from studio import light_rig,aim

white=0xf8fbf4
opal=0xb8dfeb
down=0x89bfd3
grey=0x6186ad
blue=0x286488
navy=0x0c203e
glint=0x91ecff
rouge=0xb7211b
sun=0xe6a238
sides=(-1,1)

def tuft(a,base,mid,end,width,dye,guide,material=PEARL,steps=4):
    # Individual fluted guard-hair locks. The root sits underneath the pelt.
    ps=spline([base,mid,end],steps)
    guide=Vector(guide)
    def blade(u,v):
        k=round(v*steps)
        tangent=(ps[min(k+1,steps)]-ps[max(0,k-1)]).normalized()
        right=(guide-tangent*guide.dot(tangent)).normalized()
        normal=right.cross(tangent)
        w=width*(1-v**1.31)*(.61+.39*sin(pi*v)**.72)
        return ps[k]+right*((2*u-1)*w)+normal*(w*.29*sin(u*pi))
    a.grid(blade,2,steps,dye,material,shade=lambda u,v:.607+.322*sin(pi*u)+.25*v)

def body(a):
    a.select('Flank · guard hairs',0)
    with a.at(rot=roll(pi/2)):
        a.lathe([(-.651,.052,.061),(-.583,.194,.294),(-.434,.229,.318,.032),
          (-.245,.211,.273,.018),(-.066,.19,.224,-.012),(.12,.172,.171,-.067),
          (.224,.226,.193,-.057),(.383,.271,.243,-.023),(.518,.201,.189,-.022),(.588,.044,.048,-.053)],
          lambda u,v:fade(opal,white,.51+.471*cos(u*tau)),PEARL,39)
    for i in range(88):
        k=rnd(0,tau);z=rnd(-.584,.456)
        r=.19+.051*abs(sin(z*pi))
        p=V(r*sin(k),.021+r*cos(k),z)
        out=V(sin(k),cos(k),0)
        tuft(a,p-out*.052,p+out*.033+V(0,0,.115),p+out*rnd(.032,.126)+V(0,-.056,rnd(.164,.32)),
             rnd(.021,.051),choose([opal,white,white,0xd7eef0]),V(cos(k),-sin(k),0))
    a.select('Neck · white ruff',1)
    a.orb((0,.062,-.024),(.234,.337,.314),opal,PEARL,26,18)
    with a.at((0,.069,-.091),roll(-.672)):
        a.lathe([(-.16,.155,.168),(-.06,.22,.222),(.114,.241,.259),(.221,.197,.209),
                 (.31,.169,.181),(.407,.156,.165),(.466,.09,.101)],white,PEARL,32)
        for i in range(91):
            k=rnd(0,tau);y=rnd(.171,.368)
            p=ring(k,y,.154)
            out=ring(k,0,1)
            lower=p+out*rnd(.073,.139)+V(0,-.085,.022)
            tip=lower+out*rnd(.019,.089)+V(0,-rnd(.12,.331),.082)
            tuft(a,p,lower,tip,rnd(.04,.081),choose([opal,white,0xe9fbfb]),V(cos(k),0,-sin(k)),steps=5)
    # Cord and three small shrine bells swing beneath the throat.
    with a.at((0,.268,-.217),roll(-.789)):
        for n in range(4):
            a.hoop(.018*n,.228,.25,.013,rouge if n in (1,2) else sun,INK,32)
        for n in (-1,0,1):
            with a.at(ring(pi+.63*n,-.029,.239,.265)):
                a.tube([(0,.061,0),(0,-.101,-.035)],.009,rouge,INK,6)
                a.orb((0,-.092,-.038),(.042,.049,.046),sun,INK,12,9)
                a.hoop(-.094,.045,.047,.008,0xffce51,FLAME,13,zoff=-.038)
                for i in range(5):
                    p=ring(i*1.2,-.127,.018)+V(0,0,-.031)
                    a.tube([p,p+V(.008,-.144,.065)],[.011,.004],rouge,INK,4)

def head(a):
    a.select('Vulpine · muzzle and cheek',2)
    with a.at(rot=roll(pi/2)):
        a.lathe([(-.482,.028,.037,.068),(-.447,.053,.051,.071),(-.391,.078,.059,.061),
             (-.334,.093,.074,.047),(-.292,.116,.105,.027),(-.24,.141,.153,-.008),
             (-.159,.18,.191,-.014),(-.051,.209,.212,-.019),(.059,.187,.191,-.013),
             (.134,.119,.123,-.016),(.169,.018,.032)],
             lambda u,v:fade(0x9eceed,white,.832-.14*cos(tau*u)),PEARL,39)
    a.orb((0,-.048,-.469),(.058,.042,.039),navy,INK,18,11,roll(.143))
    a.orb((0,-.021,-.489),(.026,.007,.008),glint,FLAME,8,5)
    a.orb((0,-.103,-.344),(.092,.056,.123),white,PEARL,18,11,roll(.045))
    for s in sides:
        a.silk([(0,-.112,-.459),(.056*s,-.109,-.43),(.083*s,-.089,-.386),(.107*s,-.079,-.289),
            (.114*s,-.058,-.264)],lambda t:.008*sin(pi*t)+.002,navy,INK,13,5)
        a.orb((.039*s,-.042,-.493),(.012,.006,.012),0x061122,INK,9,6)
        # Almond sockets are wrapped around the turn of the forehead.
        def eye(u,v):
            k=pi*u
            x=.049+.119*u
            y=.026+.069*u**1.62+.022*(2*v-1)*sin(k)**.69
            z=-.329+.111*u-.024*sin(k)-.009*sin(pi*v)
            return V(x*s,y,z)
        a.grid(eye,20,6,navy,INK,flip=s>0)
        a.orb((.102*s,.046,-.311),(.016,.014,.009),0xffb032,FLAME,11,7,roll(0,-s*.51,.14*s))
        a.orb((.109*s,.049,-.32),(.004,.007,.004),0xfffbc6,FLAME,9,5)
        a.silk([(.047*s,.066,-.293),(.093*s,.101,-.268),(.139*s,.132,-.181),(.171*s,.16,-.114)],
            lambda t:.016*sin(pi*t)**.73+.001,rouge,INK,11,6,.57)
        for n in range(2):
            p=V(.093*s,.002-.031*n,-.295+.01*n)
            a.silk([p,V(.13*s,.015-.034*n,-.244),V(.178*s,.051-.047*n,-.142),V(.201*s,.101-.034*n,-.039)],
                lambda t:.011*sin(pi*t)**.79+.001,rouge if n==0 else sun,INK,10,6,.729)
        for i in range(29):
            p=V(s*rnd(.102,.154),rnd(-.099,.087),rnd(-.202,-.056))
            mid=p+V(s*rnd(.066,.106),rnd(-.052,.029),.091)
            end=mid+V(s*rnd(.017,.133),rnd(-.086,.021),rnd(.105,.277))
            tuft(a,p,mid,end,rnd(.032,.068),choose([white,white,opal,0xe0f5fc]),V(0,1,0))
        for i in range(4):
            p=V(.076*s,-.061-.011*i,-.379+.021*i)
            a.silk([p,p+V(.1*s,.019,.013),p+V((.233+.036*i)*s,.027-.022*i,.106)],
                lambda t:.0024*(1-t)+.00017,opal,PEARL,7,3)
        # Tall swept ears. The concave inner surface has a warm ivory border.
        with a.at((.123*s,.11,-.034),roll(.42,.22*s,-.394*s)):
            a.lathe([(-.044,.096,.066),(.028,.122,.067),(.088,.104,.063),(.176,.075,.054),
                (.241,.031,.031),(.279,.002,.005)],lambda u,v:fade(opal,blue,smooth((v-.31)/.79)),PEARL,21)
            def ear(u,v):
                w=.09*(1-v**1.29)
                return V(w*(u*2-1),.018+.225*v,-.056*(1-v**2)-.023+.011*sin(u*pi))
            a.grid(ear,9,12,lambda u,v:fade(0x713248,0xea9b64,sin(pi*v)*.522),INK,flip=True)
            for side in (0,1):a.tube([ear(side,i/10) for i in range(11)],lambda t:.013*(1-t)+.002,white,PEARL,5)
    # The forehead repeats the hero's vermilion flame.
    a.silk([(0,.032,-.301),(0,.132,-.236),(0,.202,-.154),(0,.219,-.059)],lambda t:.028*sin(pi*t)**1.11+.0015,rouge,INK,13,6,.55)
    a.orb((0,.127,-.243),(.012,.019,.017),0xffbe55,FLAME,11,7)

def legs(a):
    for pair in range(2):
        for i in range(2):
            side=sides[i];k=3+pair*6+i*3
            length=.394 if pair else .368
            a.select('Haunch' if pair else 'Shoulder',k)
            w=.133 if pair else .097
            a.lathe([(-length-.051,.017,.014),(-length-.014,.063,.068),(-length*.69,w*.716,w*.806),
                (-.137,w*.915,w*1.178),(-.043,w,w*1.336),(.062,w*.852,w),(.102,.054,.057),(.112,.001,.003)],
                lambda u,v:fade(down,white,v),PEARL,17)
            for n in range(8):
                p=V(rnd(.02,.071)*side,rnd(-.23,.024),.092)
                tuft(a,p,p+V(.014*side,-.076,.044),p+V(.016*side,-.121,.12),.024,opal,V(1,0,0))
            a.select('Hock' if pair else 'Carpal',k+1)
            length=.407 if pair else .412
            a.lathe([(-length-.016,.041,.039),(-length+.042,.046,.043),(-length*.716,.04,.047),
                     (-length*.483,.049,.061),(-length*.254,.057,.062),(-.043,.072,.073),
                     (.024,.064,.068),(.041,.039,.046),(.047,.002,.002)],
                    lambda u,v:fade(blue,white,smooth(v*1.66)),PEARL,14)
            for y,w0,c in [(-.34,.045,glint),(-.287,.047,sun)]:
                a.hoop(y,w0,w0+.004,.0055,c,INK if c==sun else FLAME,14)
            a.select('Pads · split claws',k+2)
            a.orb((0,-.023,-.028),(.066,.067,.106),blue,PEARL,14,8)
            for n in (-1,0,1):
                p=V(.042*n,-.046,-.122+.016*abs(n))
                a.orb(p,(.031,.041,.056),opal,PEARL,10,6)
                a.tube([p,p+V(.008*n,-.016,-.056)],[.009,.0012],navy,INK,5)
def tails(a):
    for t in range(3):
        for j in range(6):
            a.select('Tail '+str(t+1)+' · plume '+str(j+1),15+t*6+j)
            def width(k):
                u=clamp((k+j)/6)
                return (.006+.164*sin(pi*u)**.64+.089*(1-u))*(1 if t==1 else .869)
            with a.at(rot=roll(pi/2)):
                rows=[((n/7-.187)*.3345,width(n/7-.187)) for n in range(10)]
                if j==5:rows[-1]=(.347,.001)
                a.lathe(rows,lambda u,v:fade(0x83b4dd,white,.38+.617*smooth((j+v)/5)),PEARL,21,
                    bias=lambda p,k,v:p+ring(k,0,.006*sin(11*k+v*3)*(1-v*.8)))
            if j==0:continue
            for i in range(18):
                k=rnd(0,tau);z=rnd(.016,.231);r=width(z/.334)
                out=V(sin(k),cos(k),0)
                base=out*(r*.704)+V(0,0,z)
                mid=base+out*(.438*r)+V(0,.013,.143)
                tip=mid+out*rnd(-.014,.054)+V(0,.011,rnd(.132,.313))
                tuft(a,base,mid,tip,.044,choose([opal,white,white,0xd3eff4]),V(cos(k),-sin(k),0))
            for i in range(4):
                k=i*pi/2+.087*j
                path=[]
                for n in range(9):
                    r=width(n/8)*1.071
                    path.append(V(sin(k+n*.017)*r,cos(k+n*.017)*r,n/8*.341))
                a.tube(path,lambda v:.0041+.002*sin(v*pi),glint,FLAME,4)
def pose(objects):
    preview=json.loads((ROOT/'.tools/spirit.json').read_text());parents=preview['parents']
    rig=[]
    for idx,parent in enumerate(parents):
        pivot=bpy.data.objects.new('Yukikage / '+str(idx).zfill(2),None)
        bpy.data.collections[GROUPS[3]].objects.link(pivot)
        pivot.rotation_mode='QUATERNION'
        pivot.empty_display_size=.054
        if parent>=0:pivot.parent=rig[parent]
        rig.append(pivot)
    for obj in objects:obj.parent=rig[obj['boneIndex']-2*BONES]
    scene=bpy.context.scene
    scene.frame_start=1;scene.frame_end=len(preview['frames']);scene.render.fps=60
    for time,frame in enumerate(preview['frames']):
        for idx,p in enumerate(rig):
            x,y,z,rx,ry,rz=frame[6*idx:6*idx+6]
            p.location=(x,-z,y)
            q=Quaternion((0,0,1),ry)@Quaternion((1,0,0),rx)@Quaternion((0,-1,0),rz)
            if p.rotation_quaternion.dot(q)<0:q.negate()
            p.rotation_quaternion=q
            p.keyframe_insert(data_path='location',frame=time+1);p.keyframe_insert(data_path='rotation_quaternion',frame=time+1)
    scene.frame_set(min(32,scene.frame_end))
    pos=rig[0].matrix_world.translation
    cam=scene.camera;cam.location=pos+Vector((4.58,-.26,.821));aim(cam,pos)
    cam.data.lens=36
init()
random.seed(34811)
fox=Model(3)
body(fox);head(fox);legs(fox);tails(fox)
objects=fox.finish()
for item in objects:
    if item['materialIndex']==PEARL:bake_ao(item,.36,.067,4)
save_mesh(objects,'Spirit')
light_rig()
pose(objects)
bpy.ops.wm.save_as_mainfile(filepath=str(ART/'Sculpt/Spirit.blend'),compress=True)

