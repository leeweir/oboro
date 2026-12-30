"""Bind landmarks. Joint origins follow the sculpt, including each actual
weapon grip and blade tip. Translations in mm here, metres for the motion
solver and Blender, cm for the Unreal reference skeleton.
"""
import json
from shared import *

def load_cut(role):
    with np.load(WORK/role/'cut.npz') as d:
        return tuple(d[k].copy() for k in ('v','f','m','colors'))+tuple(json.loads(str(d[k])) for k in ('parts','mats','markers'))

def sign(s,xyz):
    return np.array(xyz)*[s,1,1]

def named(s):return '.R' if s<0 else '.L'
def extra(g):return next((j for j,p in enumerate(('战斧','三叉枪','钩刀','月牙刃')) if p in g),-1)

class Rig:
    def __init__(self,role,markers):
        self.role=role
        self.order=[];self.pos={};self.parent={};self.index={}
        self.mark={n:np.array(m) for n,m in markers.items()}
        def marker(prefix):
            return next(m for n,m in self.mark.items() if n.startswith(prefix))
        self.torso=marker('S04' if role=='Sakuya' else 'T01')
        self.gaze=marker('S01' if role=='Sakuya' else 'H01')
        self.waist=vec(0,0,WAIST[role])
        self.head=np.array(HEAD[role])
        self.mount=vec(0,0,WAIST[role]-self.torso[2,3])
        self.armature()

    def body(self,p):
        return self.waist+(np.array(p)-self.torso[:3,3])@self.torso[:3,:3]

    def normalize(self,v,parts):
        for c,n,g,path,a,b,_ in parts:
            p=v[a:b,:3];m=v[a:b,3:6]
            if c<=3:
                # Raijin has a nonuniform scale baked into his facial sculpt.
                r=unit(self.gaze[:3,:3].T).T
                p[:]=self.head+(p-self.gaze[:3,3])@r
                m[:]=m@r
            elif c==7:continue
            elif c==8:
                if self.role=='Sakuya':
                    if '8.2' in g:p[:,1]+=1.28 if '表' in g else -1.28
                elif '千切' not in g:p+=self.mount
            elif c==9 and extra(g)>=0:p+=self.mount
            else:
                p[:]=self.body(p)
                m[:]=m@self.torso[:3,:3]

    def bone(self,k,parent,p):
        assert k not in self.index and (parent is None or parent in self.index)
        self.index[k]=len(self.order)
        self.order.append(k)
        self.pos[k]=np.array(p,dtype='d')
        self.parent[k]=parent

    def row(self,k,parent,points):
        for j,p in enumerate(points):
            b=k+str(j);self.bone(b,parent,p);parent=b

    def armature(self):
        role=self.role
        bone=self.bone;P=self.pos
        center=vec(0,0,HIPS[role][2])
        bone('Origin',None,[0,0,0])
        bone('Hips','Origin',center)
        bone('Trunk','Hips',self.waist)
        bone('Skull','Trunk',self.head)
        for s in (-1,1):
            h=side(s)
            bone('Hip'+h,'Hips',sign(s,HIPS[role]))
            bone('Knee'+h,'Hip'+h,sign(s,KNEE[role]))
            bone('Ankle'+h,'Knee'+h,sign(s,FEET[role][:3]))
            bone('Shoulder'+h,'Trunk',self.waist+sign(s,SHOULDER[role]))
            bone('Sode'+h,'Shoulder'+h,P['Shoulder'+h]+[s*16,0,18])
            bone('Elbow'+h,'Shoulder'+h,self.body(ELBOW[role][int(s>0)]))
            bone('Wrist'+h,'Elbow'+h,self.body(self.mark['Grip'+named(s)][:3,3]))
            label={
                'Sakuya':('Kage / 刀','Kage / 鞘'),
                'Akaki':('D01 | Ōdachi',)*2,
                'Tengu':('Naginata | 疾风','Hauchiwa | 叶团扇'),
                'Raijin':('Bachi / 雷槌.R','Bachi / 雷槌.L')
            }[role][int(s>0)]
            origin=self.mark[label]
            def point(z,x=0):return self.body(origin[:3,3]+origin[:3,:3]@vec(x,0,z))
            grip,start,end,curve={
                'Sakuya':((-89,0,795,20.9),(91,0,822,20.9)),
                'Akaki':((-68.1,0,1505,49.3),(-236.3,0,1505,49.3)),
                'Tengu':((0,576,1444,113.12),(0,58,300,0)),
                'Raijin':((0,291,753,0),)*2
            }[role][int(s>0)]
            bone('Grip'+h,'Wrist'+h,point(grip))
            bone('Edge'+h,'Grip'+h,point(start))
            bone('Tip'+h,'Edge'+h,point(end,curve))
            bone('Spine'+h,'Grip'+h,point(grip,100))
        # Three interpolated chains: two temple locks and a central crest/queue.
        for i in range(3):
            s=i-1
            e=vec(115*s,25 if not s else -59,14)
            fall={'Sakuya':(136,101,-281),'Akaki':(151,326,-446),
                  'Tengu':(-777,355,-211),'Raijin':(22,162,342)}[role]
            if s:fall=(141*s,33 if role=='Raijin' else -92,251 if role=='Raijin' else -334)
            self.row('Lock'+str(i)+'_','Skull',[self.head+e*(1-u)+np.array(fall)*u for u in np.linspace(0,1,4)])
        # The front knots and loose belts follow the hip, with a flexible fall.
        dist={'Sakuya':201,'Akaki':246,'Tengu':198,'Raijin':392}[role]
        drop={'Sakuya':446,'Akaki':296,'Tengu':378,'Raijin':891}[role]
        self.row('Knot','Hips',[self.waist+[0,-dist-122*u,-drop*u] for u in np.linspace(0,1,5)])
        if role in ('Sakuya','Akaki'):
            top,bot,width,tw,depth=(1428,470,298,186,341) if role=='Sakuya' else (1581,113,586,256,453)
            for i,s in enumerate(np.linspace(-1,1,5)):
                self.row('Train'+str(i)+'_','Trunk',
                    [vec(s*(tw*(1-u)+width*u),154+(depth-154)*u-108*s*s,top*(1-u)+bot*u) for u in np.linspace(0,1,6)])
        if role in ('Sakuya','Raijin'):
            a,b=(vec(67,105,1416),vec(1167,451,1552)) if role=='Sakuya' else (vec(-352,9,1063),vec(-1250,-53,518))
            self.row('Stream','Trunk' if role=='Sakuya' else 'Hips',[a*(1-u)+b*u for u in np.linspace(0,1,7)])
        if role=='Tengu':
            for j in range(4):
                s=2*(j%2)-1
                tail=j>=2
                self.row('Plume'+str(j)+'_','Trunk',
                    [vec(s*(159+(1027 if tail else 1637)*u),159+u*450,(1104-744*u if tail else 1451+583*math.sin(u*2.177))) for u in np.linspace(0,1,5)])
        if role=='Akaki':
            start=self.mark['D02 | Wheel of four vows']
            hub=start[:3,3]+self.mount
            bone('Nimbus','Trunk',hub)
            for j in range(4):
                s=2*(j%2)-1;high=j<2
                q=('Upper' if high else 'Lower')+' / 鎏金臂'+named(s)
                h=str(j)
                bone('Vow'+h,'Nimbus',self.mark[q][:3,3]+self.mount)
                bone('Hinge'+h,'Vow'+h,hub+start[:3,:3]@sign(s,(663,-178,107) if high else (639,-201,-282)))
                bone('Fist'+h,'Hinge'+h,hub+start[:3,:3]@sign(s,(905,-395,274) if high else (852,-446,-410)))
        if role=='Raijin':
            bone('Nimbus','Trunk',self.mark['Thunder / 七曜轮'][:3,3]+self.mount)
            for j in range(7):bone('Drum'+str(j),'Nimbus',self.mark['Miya daiko %02d / 雷鼓'%(j+1)][:3,3]+self.mount)
        assert len(self.order)<128

    def local(self,k):
        return self.pos[k]-self.pos.get(self.parent[k],0)


def header():
    # One registration table per mesh. Same names/indices in the Unreal
    # cooked skin, the simulation-only tests and the Blender action library.
    keys=[];rigs=[]
    for name in CAST:
        with np.load(WORK/name/'cut.npz') as d:
            rig=Rig(name,json.loads(str(d['markers'])))
        rigs.append(rig)
        for k in rig.order:
            if k not in keys:keys.append(k)
    f=['// Generated by tools/forge/armory/rig.py. Artist coordinates in metres.',
       'enum Pin {']
    for j in range(0,len(keys),6):f.append('    '+', '.join(keys[j:j+6])+',')
    f+=['    PinCount','};','','template<class T> inline void layout(Kind kind,T& rig)','{','    switch(kind)','    {']
    for rig in rigs:
        f.append('    case Kind::'+rig.role+':')
        for k in rig.order:
            data=','.join('%.7ff'%a for a in to_world(rig.pos[k])*.001)
            f.append('        rig.add(%s,"%s",%s,{%s});'%(k,k,rig.parent[k] or '-1',data))
        # A support envelope as the toes roll over the floor. Sample the
        # actual skinned sole, including Tengu's single-toothed geta.
        d=np.load(WORK/rig.role/'weights.npz')
        for i,h in enumerate(('_R','_L')):
            sel=((d['ix']==rig.index['Ankle'+h])&(d['w']>.94)).any(axis=1)
            p=to_world(d['v'][sel,:3]-rig.pos['Ankle'+h])*.001
            yaw=(-1 if i==0 else 1)*FEET[rig.role][3]
            at=p[:,0]*np.sin(yaw)+p[:,2]*np.cos(yaw)
            samples=[]
            for pitch in np.linspace(-.8,.6,15):
                samples.append(-min(p[:,1]*np.cos(pitch)-at*np.sin(pitch)))
            f.append('        rig.sole(%d,%.7ff,{%s});'%(i,yaw,','.join('%.7ff'%a for a in samples)))
        f.append('        break;')
    f+=['    }','}','']
    (ROOT/'Source/Oboro/GuardianBind.inl').write_text('\n'.join(f))


if __name__=='__main__':header()
