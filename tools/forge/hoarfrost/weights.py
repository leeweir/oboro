"""Weight by the actual garment pattern, anatomical landmarks and prop hardware.
Continuous weights use at most four bones per vertex, shared by Blender and UE.
"""
from skeleton import *
import numpy as np

def smooth(x):
    t=np.clip(x,0,1)
    return t*t*(3-2*t)
def ramp(x,a,b):return smooth((x-a)/(b-a))
def V3(a):return np.asarray(a,dtype=float)
def basis(q):return V3(q.to_matrix())
def unit(a):return a/np.maximum(1e-9,np.linalg.norm(a,axis=-1,keepdims=True))
def hem_weights(P,w):
    x,y,z=P.T
    a=np.arctan2(x-21,-y-12)*SECTORS/tau
    root=ramp(z,1105,925)
    w[:,index['spine']]=ramp(z,1060,1175)
    w[:,index['pelvis']]=1-root-w[:,index['spine']]
    k=np.clip((1030-z)/252-.23,0,3)
    # Two heights, two adjacent sectors per height.
    rows=np.arange(len(x))
    for right in (0,1):
        j=(np.floor(a).astype(int)+right)%SECTORS
        f=a-np.floor(a);t=root*(f if right else 1-f)
        for lower in (0,1):
            n=np.minimum(3,k.astype(int)+lower)
            b=index['hem0_0']+j*4+n
            w[rows,b]+=t*((k%1) if lower else (1-k%1))
def body_weights(P,w):
    x,y,z=P.T
    mid=ramp(z,1040,1159);up=ramp(z,1215,1392)
    w[:,index['pelvis']]=1-mid;w[:,index['spine']]=mid-up;w[:,index['chest']]=up

def paint(P,c,n,g,parentName):
    x,y,z=P.T
    w=np.zeros((len(P),len(order)),np.float32)
    def add(b,f=1):w[:,index[b]]+=f
    def two(a,b,t):
        add(a,1-t);add(b,t)
    def lay(name,k,count,value=1):
        q=np.clip(k,0,count-1)
        for j in range(count):add(name+str(j),value*np.maximum(0,1-np.abs(q-j)))
    if c==1:
        headFac=ramp(z,1480,1550)
        neckFac=ramp(z,1423,1480)
        add('chest',1-neckFac);add('neck',neckFac-headFac);add('head',headFac)
        # Eyelids taper into the canthi, with no influence on the brows or cheek.
        a=(P-V3(body(0,8,1517)))@basis(angles(6.68,.25,-4))+[0,8,1517]
        u=(np.abs(a[:,0])-31.7)/15.65
        h=a[:,2]-1649.5-u*3.31
        lid=ramp(1.07-np.abs(u),0,.45)*ramp(h,-.34,2.61)*ramp(h,16.3,5)*ramp(-a[:,1],52,64)
        for s in sides:
            t=lid*(a[:,0]*s>0)
            add('lid'+who(s),t);add('head',-t)
    elif c==2:
        h='_R' if '.R' in n else '_L'
        if n.startswith(('Iris','Glint','Sclera')):add('gaze'+h)
        elif n.startswith(('Indigo','Fan lashes','Ciliary','Swallow','Lid crease')):
            d=np.linalg.norm(P[:,:2]-V3(coords['gaze'+h])[:2],axis=1)
            two('head','lid'+h,ramp(d,29,16)*(.29 if 'crease' in n else 1))
        else:add('head')
    elif c==3:
        if g.startswith('03'):
            h='_R' if '.R' in n else '_L';v=ramp(z,1595,1510)
            add('head',1-v);lay('temple'+h+'_',(1570-z)/121-.38,4,v)
        elif g.startswith('04'):
            if n.startswith(('Bound','Spun')):
                t=ramp(z,1648,1540);add('head',1-t);lay('ponytail_',(1645-z)/141-.36,5,t)
            elif n.startswith('Gust'):
                t=ramp(z,1570,1464);add('head',1-t);lay('wisps_',(1550-z)/139-.32,5,t)
            else:
                t=ramp(z,1618,1504);add('head',1-t)
                u=np.clip((x+7+.225*(1560-z))/np.clip(87+(1560-z)*.099,68,145),-1,1)
                for j in range(3):
                    lay('locks%d_'%j,(1560-z)/142-.39,5,t*np.maximum(0,1-np.abs(u-(j-1))))
        else:add('head')
    elif c==4:
        if n.startswith(('Tassel','Thread','Antique brass','Knot','Bow')):
            t=ramp(z,1747,1707);add('head',1-t)
            lay('tassel_',(1723-z)/52-.35,2,t)
        else:add('head')
    elif c==5:
        if g.startswith('Sleeve'):
            s=R if g.endswith('.R') else L;h=who(s)
            shoulder=V3(coords['upperarm'+h]);elbow=V3(coords['lowerarm'+h]);hand=V3(coords['hand'+h])
            u=unit(elbow-shoulder);d=unit(hand-elbow)
            root=ramp((P-shoulder)@u,-62,36)
            shrug=ramp((P-shoulder)@u,-119,-14)
            bend=ramp((P-elbow)@unit(u+d),-69,43)
            loose=0
            if n.startswith(('Hanging','Sleeve   |   lower','Sleeve  |','Front sleeve','Bias')):
                base=coords['sleeve'+h+'_0'].z
                loose=ramp(z,base+8,base-154)
                lay('sleeve'+h+'_',(base-z)/182-.37,5,loose)
                # A broad fall across both confining seams at the elbow.
                bend=1-(1-bend)*ramp(z,base-84,base+40)
                root=shrug=1
            add('chest',(1-loose)*(1-root)*(1-shrug))
            add('clavicle'+h,(1-loose)*(1-root)*shrug)
            add('upperarm'+h,(1-loose)*root*(1-bend))
            add('lowerarm'+h,(1-loose)*root*bend)
        elif g.startswith(('03','04','05')):hem_weights(P,w)
        else:body_weights(P,w)
    elif c==6:
        if g.startswith('03'):hem_weights(P,w)
        elif g.startswith('Suzunari'):add('bell_R' if g.endswith('.R') else 'bell_L')
        elif n.startswith(('Braided tail','Silver keeper')):
            h='_R' if '.R' in n else '_L'
            k=(1134-z)/(284 if h=='_R' else 405)
            t=ramp(z,1151,1093);add('spine',1-t)
            lay('tie'+h+'_',k*3-.34,3,t)
        else:body_weights(P,w)
    elif c==7:
        h='_R' if parentName.endswith('.R') else '_L'
        if g.startswith('Kote'):add('lowerarm'+h)
        elif g.startswith('Greaves'):
            two('calf'+h,'thigh'+h,ramp(z,488,587) if n.startswith('Knee') else 0)
        else:two('foot'+h,'calf'+h,ramp(z,88,175))
    elif c==8:
        h='_R' if parentName.endswith('.R') else '_L'
        origin=V3(coords['hand'+h])
        f=(P-origin)@unit(origin-V3(coords['lowerarm'+h]))
        two('lowerarm'+h,'hand'+h,ramp(f,-25,31) if n.startswith('Hand') else 1)
    elif c==9:
        if parentName.startswith('Pivot.'):
            s=R if parentName.endswith('.R') else L
            hub='fan'+who(s)
            if n.startswith(('Pivot','Grip')):add('hand'+who(s))
            elif n.startswith(('Fan hub','Bearing')):add(hub)
            else:
                p=(P-V3(coords[hub]))@basis(plane[s])
                a=(np.arctan2(p[:,0],p[:,2])/deg(arc[s])+.5)*(N[s]-1)
                if n.startswith(('Frost leaf','Frozen lip','Vein')):
                    a=np.clip(a,0,N[s]-1)
                    for j in range(N[s]):add(rib(s,j),np.maximum(0,1-np.abs(a-j)))
                else:add(rib(s,int(round(clamp(float(np.median(a)),0,N[s]-1)))))
        elif parentName.startswith('Sixfold'):add('moon')
        else:add('pauldron_L')
    assert np.max(np.abs(w.sum(1)-1))<.001,(n,np.min(w.sum(1)),np.max(w.sum(1)))
    assert w.min()>=-.0001,n
    ix=np.argpartition(-w,3,axis=1)[:,:4]
    v=np.take_along_axis(w,ix,axis=1)
    v[v<.004]=0
    v/=v.sum(1,keepdims=True)
    ix[v==0]=0
    return ix.astype('uint8'),v

def skin(p,parts):
    weights=[];bones=[]
    for c,n,g,b,s,e in parts:
        ix,w=paint(p[s:e],c,n,g,b)
        weights.append(w);bones.append(ix)
    return np.concatenate(bones),np.concatenate(weights)
