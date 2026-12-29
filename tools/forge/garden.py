"""Scene dressing. Boulders are Poly Haven scans. Every branch, reed and maple leaf is a mesh."""
from masonry import *

burnt=[0x872020,0xd02b16,0x961219,0xbb1b10,0xb1220d,0xa6231f]
orange=[0xe75e1b,0xf8a134,0xbf4819,0xf08c2f,0xa12219]
def leaf(a,center,angle,length,c,tilt=0,fold=.09,high=False):
    # Five lobes and a bowed midrib, modelled in relief.
    p=Vector(center)
    f=V(sin(angle),tilt,cos(angle)).normalized()
    s=V(-cos(angle),0,sin(angle))
    up=f.cross(s)
    pattern=[(0,.04),(-.527,-.06),(-.329,.214),(-.764,.491),(-.34,.477),(-.115,.341),
        (0,1),(.142,.377),(.35,.477),(.777,.481),(.341,.211),(.528,-.068),(.12,.052)]
    if high:
        pattern=[(0,.04),(-.22,-.055),(-.42,-.027),(-.63,-.08),(-.483,.096),
        (-.515,.158),(-.271,.178),(-.484,.241),(-.646,.371),(-.594,.407),(-.801,.551),
        (-.481,.498),(-.389,.574),(-.227,.386),(-.164,.38),(-.211,.675),(-.122,.663),
        (0,1.04),(.118,.66),(.224,.693),(.167,.382),(.252,.394),(.427,.58),(.483,.531),
        (.819,.536),(.607,.408),(.643,.388),(.531,.283),(.28,.177),(.524,.133),
        (.465,.079),(.643,-.07),(.322,-.035),(.13,.005)]
    n=len(pattern)
    pts=[p+(s*x+f*y-up*fold*(abs(x)+.39*y*y))*length for x,y in pattern]
    pts.append(p+f*length*.241)
    a.mesh(pts,[(n,(i+1)%n,i) for i in range(n)],c,LEAVES,
           shades=[.78+.25*y-.27*abs(x) for x,y in pattern]+[1.19])
    if high:
        a.mesh([p+(s*x+f*y)*length+V(0,.001,0) for x,y in ((-.018,-.436),(.018,-.436),(0,1))],
            [(0,1,2)],fade(0xebbf62,c,.382),LEAVES)

def branch(a,path,r0,r1,sections,n,color):
    points=spline(path,sections)
    length=sum((p-q).length for p,q in zip(points,points[1:]))
    def radius(t):return (r0*(1-t)**1.27+r1*t)*(.938+.114*cos(t*pi*6)+.089*cos(t*pi*3.55))
    a.tube(points,radius,color,BARK,n,uv=lambda u,v:(u*max(1,math.ceil((r0+r1)*pi*1.24)),v*length*.516),
        shade=lambda u,v:.75+.17*cos(u*tau*8+3*v)+.11*sin(tau*u*13+v*6))
def canopy(a,p,b,size,rich):
    for tile in range(9 if rich else 6):
        d=b+rnd(-2.8,2.8)
        leafcolor=choose(orange if rnd()<.089 else burnt)
        dv=V(sin(d),rnd(-.51,.49),cos(d)).normalized()*size*rnd(.29,.99)
        start=p+dv*.11
        end=p+dv
        mid=start.lerp(end,.52)+V(0,rnd(.026,.088),0)
        a.tube([p,mid,end],[.018,.011,.0024],0x542222,LEAVES,3)
        for k in range(10 if rich else 7):
            off=k/(9 if rich else 6)
            angle=d+(-1 if k%2 else 1)*rnd(.412,1.47)
            anchor=mid.lerp(end,off*.98-.59)+V(0,rnd(-.077,.061),0)
            lc=fade(leafcolor,choose(burnt),rnd(.02,.591))
            leaf(a,anchor,angle,rnd(.164,.31) if rich else rnd(.242,.394),
                tint(lc,rnd(.58,1.48)),rnd(-.94,.45),rnd(.092,.39))
def maple(a,rich):
    bark=0xa29882
    p0=V(0,-.861,0);p1=V(.11,.883,.26);p2=V(.72,2.371,.24);p3=V(.539,3.789,.103)
    p4=V(1.114,4.571,.244)
    branch(a,[p0,p1,p2,p3,p4],.729,.175,17,16,bark)
    for i in range(9):
        d=tau*i/9
        foot=ring(d,.129,rnd(.62,.976))
        branch(a,[ring(d,1.442,.275)+V(.317,0,.2),foot+V(0,.182,.11),foot*1.211,foot*1.582-V(0,.247,0)],.251,.037,6,8,bark)
    arms=[(p2,(1.62,3.38,.44),(3.04,3.746,.981),(3.958,4.267,.635)),
            (p3,(-.238,4.071,.343),(-1.976,4.6,.826),(-3.16,4.55,1.1)),
            (p4,(1.256,5.632,.377),(2.149,6.214,.293),(2.84,6.8,-.827)),
            (p2,(.79,3.661,-.826),(1.127,4.36,-1.708),(1.4,4.906,-2.867)),
            (p3,(.622,4.176,1.166),(.373,4.651,2.4),(1.44,4.792,3.62))]
    for k,arm in enumerate(arms):
        points=list(map(Vector,arm))
        start,u,v,w=points
        branch(a,points,.32 if k==0 else .211,.046,13,9,bark)
        tip=sample_curve(points,.82)
        for j in range(4 if rich else 3):
            angle=(j*.392+k*1.923)*tau
            q=sample_curve(points,.33+j*.192+rnd(.0,.147))
            fork=ring(angle,rnd(.338,1.25),rnd(.62,1.55))
            end=q+fork
            middle=q+fork*.41+ring(angle+pi*.5,rnd(.04,.58),rnd(-.24,.25))
            branch(a,[q,middle,end],.092,.019,5,6,bark)
            for side in (-1,1) if rich or j==2 else (1,):
                dest=end+ring(angle+side*.845,rnd(-.43,.25),rnd(.614,1.238))
                branch(a,[middle,end,dest],.041,.006,5,4,bark)
                canopy(a,dest,angle,1.07,rich)
            if rich:canopy(a,end,angle,1.145,j%2==1)
        canopy(a,w,angle,1.,rich)
    for n in range(8):
        p=sample_curve(list(map(Vector,choose(arms))),rnd(.43,.895))
        off=ring(rnd(0,tau),rnd(-.6,-.26),rnd(.37,1.102))
        branch(a,[p,p+off*.46+V(0,.286,0),p+off],.048,.004,5,4,bark)
        if n%2:canopy(a,p+off,.126,.725,False)

def silver(a,height):
    # Fine folded blade profiles, dark at the foot, warm silver along the wind edge.
    for i in range(10):
        k=i*2.39996
        h=height*rnd(.507,1.02);width=rnd(.012,.032)
        pos=ring(k,-.034,rnd(.0,.224))
        to=ring(k,h,rnd(.079,.368))+V(.122*h,0,0)
        left=ring(k+pi/2,0,width)
        mid=pos+to*.42+V(0,.167*h,0)
        top=pos+to
        c=choose([0x557358,0x879568,0x996438,0xa6713c,0xb8af86])
        a.mesh([pos-left,pos+left,mid+left,mid-left,top],[(0,1,2,3),(3,2,4)],c,LEAVES,shades=[.14,.15,.52,.79,1.05])
    if rnd()<.526:
        k=rnd(0,tau)
        end=ring(k,height*1.207,.127)+V(.112,0,0)
        tip=end+V(.207,.213,.047)
        a.tube([(0,-.021,0),end*.615,end,tip],[.008,.006,.016,.002],0xc3a977,LEAVES,3)
        for i in range(14):
            ang=i*2.39996
            point=end.lerp(tip,i/16)
            endp=point+ring(ang,.098,.05*(1-i/19))+V(.073,0,.013)
            mid=(point+endp)*.5+V(0,.018,0)
            r=ring(ang+.89,0,.016)
            a.mesh([point,mid-r,endp,mid+r],[(0,1,2,3)],choose([0xffd9a2,0xdec596,0xfae0b4]),LEAVES,
                shades=[.53,.93,1,.71])
def higanbana(a):
    height=rnd(.344,.691)
    tip=V(rnd(-.12,.146),height,rnd(-.101,.19))
    a.tube([(0,-.03,0),tip*.57,tip],[.012,.008,.006],0x426033,LEAVES,3)
    for n in range(5):
        k=n*2.39996
        end=tip+ring(k,.059,.086)
        a.tube([tip,end],[.009,.013],0xa93823,LEAVES,3)
        for i in range(4):
            angle=k+tau*i/4
            r=ring(angle+pi/2,0,.011)
            mid=end+ring(angle,.043,.049)
            point=end+ring(angle,-.017,.06)
            deep=end+ring(angle,-.03,.038)
            a.mesh([end-r,end+r,mid+r,mid-r,point-r*.47,point+r*.47,deep],
               [(0,1,2,3),(3,2,5,4),(4,5,6)],choose([0xeb2918,0xe8260d,0xff4d14]),LEAVES,
               shades=[.58,.65,.86,1,.69,.88,1])
            if i%2:
                a.tube([end,end+ring(angle,.093,.046),end+ring(angle,.136,.013)],[.002,.0017,.0011],0xff8633,LEAVES,3)
def rocks(a):
    sources=imported('rock_moss_set_01')
    # Build reusable, reduced-distance copies with seams preserved by Blender's decimator.
    proxies=[]
    for num,(pts,uvs,faces) in enumerate(sources):
        surface=Surface()
        for p,uv in zip(pts,uvs):surface.append(p,(1,1,1),uv)
        surface.polys=faces
        obj=surface.create('Lichen proxy',BOULDERS,2,-1)
        decimate(obj,min(.71,2160/len(faces)))
        applied=obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
        data=applied.to_mesh()
        data.calc_loop_triangles()
        pos=[W(v.co) for v in data.vertices]
        uvmap=[None]*len(pos)
        for i,loop in enumerate(data.loops):uvmap[loop.vertex_index]=tuple(data.uv_layers.active.data[i].uv)
        tris=[tuple(f.vertices) for f in data.loop_triangles]
        proxies.append((pos,[v or (0,0) for v in uvmap],tris))
        applied.to_mesh_clear()
        bpy.data.objects.remove(obj,do_unlink=True)
    def rock(p,r,stretch,hi):
        vs,uv,fs=choose(sources if hi else proxies)
        with a.at(p,roll(rnd(-.223,.272),rnd(0,tau),rnd(-.19,.22))@Matrix.Diagonal(Vector((1,stretch,1))),r):
            a.mesh(vs,fs,choose([0xccd7c9,0xb5bbbd,0x8ea2b5,0xc5c7b2]),BOULDERS,uv)
    for s in sides:
        for i in range(5):
            x=5+s*.281+i*1.744
            rock((x*s,-.372,-10.89-i*.43),rnd(1.26,2.08),rnd(.762,1.41),i==1)
        for i in range(10):
            q=ring((i+.31)*.312*s,-.154,rnd(10.684,11.236))
            if q.z<-8.037:continue
            rock(q,rnd(.775,1.682),rnd(.575,1.46),i==6)
        for j in range(8):
            q=ring((j+.576)*.335*s,.014,rnd(8.997,9.493))
            rock(q,rnd(.19,.43),rnd(.517,.997),False)
    for i in range(11):
        q=ring(i*tau/11,-1.64,rnd(16.78,23.53))
        if abs(q.x)<6.51 and q.z<0:continue
        rock(q,rnd(2.024,4.82),rnd(.9,1.51),False)

def garden(a):
    random.seed(718)
    a.select('Grotto · mossy boulders')
    rocks(a)
    for s in sides:
        for j,(x,y,z,k,rot) in enumerate([(9.809,-.124,-5.819,1.065,-.123),
                   (9.832,-.136,4.021,1.208,.947),(6.977,.213,-13.99,1.014,1.969),(3.199,-.314,11.559,1.039,.496)]):
            a.select(f'Acer palmatum {s} · {j}')
            if s>0 and j==0:
                x=10.838;z=-5.136;rot=-.32;k=1.37
            if s>0 and j==2:
                x=15.686;z=-10.427;k=.85;rot=2.19
            if s<0 and j==0:
                x=10.804;z=-6.032;k=1.13
            if s<0 and j==2:
                x=8.976;z=-16.196;k=1.252;rot=1.72
            with a.at((x*s,y,z),roll(y=(pi if s>0 else 0)+s*rot),k):
                maple(a,j==0)
    a.select('Susuki · silvergrass')
    for j in range(429):
        t=rnd(-2.68,2.68)
        r=rnd(8.912,10.713)
        if t<0:t-=.014
        q=ring(t,.032 if r>9.9 else 0,r)
        with a.at(q):
            silver(a,rnd(.24,.839))
    a.select('Lycoris · scarlet spider lilies')
    for j in range(27):
        t=rnd(-2.592,2.592)
        if j==0:t=2.48
        if j==1:t=-2.51
        q=ring(t,0,rnd(8.369,9.354))
        for k in range(4):
            with a.at(q+ring(k*2.39996,0,rnd(.07,.39))):
                higanbana(a)
    a.select('Scattered red maple')
    for i in range(965):
        r=1+8.46*rnd()**.223
        ang=rnd(0,tau)
        size=rnd(.053,.168)
        color=tint(choose(burnt if i%3 else orange),rnd(.63,1.07))
        leaf(a,ring(ang,rnd(.005,.014),r),ang+rnd(-1.98,2),size,color,.026,.018,True)

