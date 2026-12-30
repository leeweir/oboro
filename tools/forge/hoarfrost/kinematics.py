"""Spatial choreography and contact IK. Solve in bind space, not Euler offsets on bones.
Only body and prop intent is keyed in dance.py. Overlap, drag, gravity and grounded
feet are resolved after that intent, in the same pose space as UE.
"""
from dance import *
import math
def norm(x):
    if x.length<.0001:return Z.copy()
    return x.normalized()
def safe_turn(a,b):
    return norm(a).rotation_difference(norm(b))
def hinge(a,b,c,start,goal,pole):
    d=goal-start;axis=norm(d)
    la=(b-a).length;lb=(c-b).length
    length=clamp(d.length,abs(la-lb)+4,la+lb-2.0)
    x=(length*length+la*la-lb*lb)/(2*length)
    y=math.sqrt(max(0,la*la-x*x))
    away=norm(pole-axis*pole.dot(axis))
    elbow=start+axis*x+away*y
    end=start+axis*length
    return safe_turn(b-a,elbow-start),safe_turn(c-b,end-elbow),end

class Pose:
    def __init__(self):
        self.q={};self.p={};self.local={}
    def joint(self,b,orientation=None,offset=None,point=None):
        a=parent[b]
        pos=self.p.get(a,O)
        rot=self.q.get(a,Q())
        t=localpos(b) if offset is None else offset
        if point is not None:t=rot.inverted()@(point-pos)
        self.q[b]=orientation if orientation is not None else rot
        self.p[b]=pos+rot@t
        self.local[b]=(t,rot.inverted()@self.q[b])
    def relative(self,b,q):
        self.joint(b,self.q[parent[b]]@q)

def primary(name,f,data):
    item=library[name]
    v=turn(item['keys'],f)
    dx,dy,sink,tilt,lean,tw=v[:6]
    pitch,roll,yaw=v[6:9]
    wind,rise=v[23:25]
    cycle=tau*f/item['frames']
    breath=sin(cycle*(2 if name in ('Vigil','Arrival') else 1))
    motion=Pose()
    motion.joint('root',Q(),O)
    pelvis=angles(.18*tilt,.33*lean,.36*tw)
    chest=angles(tilt+breath*.46,lean,tw)
    skull=angles(pitch+breath*.51,roll,yaw)
    motion.joint('pelvis',pelvis,localpos('pelvis')+V((dx,dy,rise-sink+breath*2.8)))
    motion.joint('spine',pelvis.slerp(chest,.48))
    motion.joint('chest',chest)
    motion.joint('neck',chest.slerp(skull,.45))
    motion.joint('head',skull)
    center=motion.p['head']+skull@(head(0,0,1648)-coords['head'])
    lift=57*wind if name in ('Mirror','Ascend','Whiteout') else 13*wind
    # Counter-rotate the floating ring. It never inherits the neck's full nod.
    front=angles(.22*pitch,.3*roll,.45*yaw+.22*tw)
    orbit=(-120 if name=='Mirror' else 60 if name=='Ascend' else 0)*ease((f-28)/85)
    moonpos=motion.p['head']+front@V((16,302+40*wind,145+lift+6*breath))
    motion.joint('moon',front@ry(orbit+4*breath+wind*14),point=moonpos)
    blink=0
    for t in item['blink']:blink=max(blink,ease((f-t+3)/3)*(1-ease((f-t)/5)))
    if name=='Fallen':blink=max(blink,ease((f-21)/9))
    for side in sides:
        h=who(side)
        motion.relative('gaze'+h,angles(clamp(-pitch*.18,-6,4),0,clamp(-yaw*.47,-8,8)+1.4*breath))
        motion.relative('lid'+h,rx(23*blink))
        thigh,calf,foot='thigh'+h,'calf'+h,'foot'+h
        p=motion.p['pelvis']+pelvis@localpos(thigh)
        ankle=coords[foot]
        swing=0;travel=V((0,0,rise))
        if name=='Glide':
            swing=side*sin(cycle)
            travel+=V((side*19*sin(cycle)**2,-side*147*cos(cycle),max(0,swing)*91))
        if name in ('Kneel','Fallen'):
            travel+=V((side*32,74 if side>0 else -26,0))*ease(sink/261)
        thighQ,calfQ,end=hinge(coords[thigh],coords[calf],ankle,p,ankle+travel,V((side*.38,-1,.17)))
        motion.joint(thigh,thighQ)
        motion.joint(calf,calfQ)
        motion.joint(foot,angles(-11*max(0,swing)-rise*.085,0,.19*tw+3*swing),point=ankle+travel)
        arm=v[9:16] if side<0 else v[16:23]
        shoulder,upper,lower,hand='clavicle'+h,'upperarm'+h,'lowerarm'+h,'hand'+h
        up=clamp((arm[2]-1430)/456)
        reach=clamp((-arm[1]-205)/404)
        shrug=angles(0,-16*up*side,-side*(12*reach))
        motion.joint(shoulder,chest@shrug)
        start=motion.p[shoulder]+motion.q[shoulder]@localpos(upper)
        # A partial counter-rotation at the wrist gives the weapons a clean line
        # even when the torso moves underneath them.
        shift=motion.p['chest']-coords['chest']+(chest@Z-Z)*100
        goal=V(arm[:3])+shift
        aa=coords[upper];bb=coords[lower];cc=coords[hand]
        down=clamp((arm[2]-1005)/368)
        pole=V((side*(.58+.37*up),.91-.59*down,-.19-.91*down))
        upperQ,lowerQ,end=hinge(aa,bb,cc,start,goal,pole)
        motion.joint(upper,upperQ)
        motion.joint(lower,lowerQ)
        if side>0:
            pad=chest.slerp(upperQ,.32)
            motion.joint('pauldron_L',pad,point=start+pad@(coords['pauldron_L']-aa))
        # Split the fan's twirl at its pin. The handle follows the fingers.
        desired=angles(*arm[3:6])
        grip=lowerQ.slerp(desired,.63)
        motion.joint(hand,grip)
        motion.joint('fan'+h,desired)
        aperture=clamp(arm[6],.085,1)
        for j in range(N[side]):
            angle=spoke(side,j)*(aperture-1)
            motion.relative(rib(side,j),Q(plane[side]@Y,deg(angle)))
    data.update(wind=wind,tilt=tilt,sink=sink,tw=tw,rise=rise,breath=breath,center=center)
    return motion

def cloth(m,params,name,f):
    wind=params['wind'];tw=params['tw'];tilt=params['tilt'];rise=params['rise']
    t=f/60;breath=params['breath'];drop=params['sink']-rise
    chest=m.q['chest'];skull=m.q['head']
    for s in sides:
        h=who(s)
        low='lowerarm'+h;first='sleeve'+h+'_0'
        root=m.p[low]+m.q[low]@localpos(first)
        # Gravity counteracts the forearm. Redirect a crossing sleeve to the
        # front of the skirt; a deep kneel rolls extra material on the outside.
        close=ease((363-root.x*s)/278)
        lowfall=ease((1040-root.z)/547)
        towards=ease((-root.y-63)/235)
        forward=close*towards
        flap=wind*(1-.71*forward)
        spread=16*close+26*lowfall+8.5*flap
        trailing=(29 if s>0 else 25)*flap-31*forward-14*lowfall*towards
        yaw=tw*.21-4*s*flap
        for k in range(5):
            b='sleeve'+h+'_'+str(k)
            r=(k+.3)/5
            q=angles(trailing*(.66+.45*r)-4*r*r, -s*spread*(.68+.35*r),yaw)
            m.joint(b,q)
        for k in range(4):
            b='temple'+h+'_'+str(k)
            q=skull.slerp(chest,clamp(.31+.196*k))
            m.joint(b,angles(-5*wind*(k+1)-tilt*.23,-s*(4+2*k)*wind,0)@q)
        for k in range(3):
            b='tie'+h+'_'+str(k)
            q=angles(-8*wind-k*3.3*wind+1.5*breath,-10*wind-3.1*k*wind,.39*tw)
            m.joint(b,q)
        m.joint('bell'+h,angles(-17*wind,-21*wind,.21*tw))
    for j,prefix in enumerate(('locks0_','locks1_','locks2_','ponytail_','wisps_')):
        for k in range(5):
            q=skull.slerp(chest,clamp(.28+.194*k))
            windup=wind*(.36+.17*k)
            swept=angles((24+(3 if j==3 else 0))*windup,
                         (7 if j<3 else 13)*windup-(j-1)*.85*wind,
                         -tw*.36*clamp((k+.3)/4))
            # A pitched head must not drive the back layer through the neck.
            m.joint(prefix+str(k),swept@q)
    for k in range(2):m.joint('tassel_'+str(k),skull@angles(-5*wind,8*wind,0))
    for j in range(SECTORS):
        a=tau*j/SECTORS
        forward=.5+.5*cos(a)
        if name=='Glide':
            spread=max(0,cos(a)*-sin(a)*cos(tau*t))*12
        else:spread=0
        for k in range(4):
            b='hem%d_%d'%(j,k);r=k/3
            flare=clamp(drop,0,560)*(.087 if drop<200 else .076)+wind*(4+7*r)*(1.1-.48*forward)
            flare+=spread+rise*.043
            if drop>170:flare+=11*max(0,cos(a))*ease(drop/340)
            q=Q(V((-cos(a),-sin(a),0)),deg(flare*(.73+r*.48)))
            m.joint(b,rz(tw*(.29-.22*r))@rx(6*wind*(1-forward)+2*breath*r)@q)
    assert len(m.local)==len(order)
    return m
