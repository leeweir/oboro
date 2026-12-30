"""Validate native replay samples saved with -OboroFrostCheck. Python + NumPy only."""
from pathlib import Path
import sys,json
import numpy as np
root=Path(__file__).resolve().parents[3]
work=root/'Intermediate/Frost'

def rotations(q):
    x,y,z,w=q.T
    return np.array([[1-2*y*y-2*z*z,2*x*y-2*w*z,2*x*z+2*w*y],
                     [2*x*y+2*w*z,1-2*x*x-2*z*z,2*y*z-2*w*x],
                     [2*x*z-2*w*y,2*y*z+2*w*x,1-2*x*x-2*y*y]]).transpose(2,0,1)

def read(slot):
    joints=np.load(work/'weights.npz')
    order=list(joints['order'])
    stream=np.fromfile(root/('Saved/Film-%d/frost.f32'%slot),dtype='<f4').reshape(-1,13+len(order)*7)
    assert np.isfinite(stream).all()
    sim=stream[:,:13]
    pose=stream[:,13:].reshape(len(stream),len(order),7)
    assert np.max(np.abs(np.linalg.norm(pose[:,:,3:],axis=-1)-1))<.001
    return order,sim,pose
def inspect(slot,step=5):
    order,sim,pose=read(slot)
    clock,elapsed,act,kind,time,duration,move,volley,result,hp,hero,cues,slow=sim.T
    assert np.min(np.diff(clock))>=0 and np.all(hp>=0)
    report=dict(slot=slot,samples=len(sim),start=float(clock[0]),end=float(clock[-1]),
        finish=int(result[-1]),hp=int(hp[-1]),player_hp=int(hero[-1]),transforms=len(sim)*len(order))
    pausing=(np.diff(clock)==0)&(np.diff(move)==0)
    x=np.linalg.norm(np.diff(pose[:,:,:3],axis=0),axis=-1)
    report['freeze_max_cm']=float(x[pausing].max()) if pausing.any() else None
    report['freeze_rotation_max_delta']=float(np.abs(np.diff(pose[:,:,3:],axis=0)[pausing]).max()) if pausing.any() else None
    report['frozen_frames']=int(pausing.sum())
    changes=np.where(np.r_[True,move[1:]!=move[:-1]])[0]
    events=[]
    for i in changes:
        events.append([int(i),round(float(elapsed[i]),2),int(act[i]),int(kind[i]),int(volley[i])])
    report['events']=events
    # Skin garment probes against the real runtime bone matrices. Values are
    # in character-space cm, before the duel's uniform boss scale of 1.17.
    joints=np.load(work/'weights.npz')
    cut=np.load(work/'cut.npz')
    parts=json.loads(str(cut['parts']));v=cut['v'];masks={}
    for c,n,g,b,s,e in parts:
        tag=None
        if c==3 and g.startswith('04'):tag='hair'
        if c==5 and g.startswith('Sleeve'):tag='sleeve_'+g[-1]
        if c==5 and g.startswith(('03','04','05')):tag='train'
        if c==6 and g.startswith('Suzunari'):tag='bells'
        if c==7 and g.startswith('Tabi'):tag='feet'
        if c==9 and b.startswith('Pivot'):tag='fan_'+b[-1]
        if tag is None:tag='other'
        masks.setdefault(tag,[]).extend(range(s,e))
    bind=v[:,[1,0,2]]*[-.1,-.1,.1]
    heads=joints['coords'][:,[1,0,2]]*[-.1,-.1,.1]
    ii=np.concatenate([masks[k] for k in masks])
    ix=joints['ix'][ii];w=joints['w'][ii]
    assert len(ii)==len(v)==len(np.unique(ii))
    groups={};at=0
    for tag,items in masks.items():
        groups[tag]=slice(at,at+len(items));at+=len(items)
    points=bind[ii]
    # Factor the weighted bind offsets once per bone. Block dot products then
    # evaluate world height for *every* vertex, including small trim and piping.
    vi,influence=np.nonzero(w)
    bybone=ix[vi,influence]
    which=np.argsort(bybone)
    parts=[]
    for item in np.split(which,np.where(np.diff(bybone[which]))[0]+1):
        k=bybone[item[0]];u=vi[item];z=influence[item]
        basis=np.c_[points[u]-heads[k],np.ones(len(u))]
        parts.append((k,u,(basis*w[u,z,None]).astype('f')))
    tests=np.arange(0,len(clock),step)
    report['vertices']=len(ii)
    report['skinned_samples']=len(ii)*len(tests)
    lower={k:[] for k in groups}
    motion={}
    for i in range(0,len(tests),64):
        t=tests[i:i+64]
        r=rotations(pose[t,:,3:].reshape(-1,4))[:,2,:].reshape(len(t),len(order),3)
        mat=np.concatenate((r,pose[t,:,2:3]),axis=2)
        out=np.zeros((len(ii),len(t)),dtype='f')
        for k,indices,basis in parts:out[indices]+=basis@mat[:,k,:].T
        assert np.all(np.isfinite(out))
        for tag,g in groups.items():
            z=out[g]
            lower[tag].extend(zip(z.min(0),np.mean(z<-.5,0),np.mean(z<-4.,0)))
    for tag,a in lower.items():
        z,under,deep=np.array(a).T
        report[tag]=dict(worst_ground_cm=round(float(z.min()),3),frame=int(tests[z.argmin()]),
            max_fraction_below_ground=round(under.max(),3),severe_fraction=round(deep.max(),3),
            severe_frame=int(tests[deep.argmax()]))
    for b in ['head','foot_R','hand_R','fan_R','locks1_4','sleeve_R_4','sleeve_L_4','hem0_3','bell_L']:
        k=order.index(b)
        motion[b]=dict(max_step_cm=round(float(x[:,k].max()),2),frame=int(x[:,k].argmax()))
    report['motion']=motion
    # Detect rigid attachments. World travel alone would report a large swing
    # even for hair welded to the head. Measure each chain in its driver's
    # coordinate frame, from the base to the last joint, ignoring root travel.
    report['secondary']={}
    chains=[('locks%d_'%i,'head',4) for i in range(3)]
    chains.extend([('ponytail_','head',4),('wisps_','head',4),('tassel_','head',1)])
    for s in ('L','R'):
        chains.extend([('sleeve_'+s+'_','lowerarm_'+s,4),('temple_'+s+'_','head',3),
                       ('tie_'+s+'_','spine',2)])
    chains.extend(('hem%d_'%i,'pelvis',3) for i in range(8))
    for name,parent,last in chains:
        a,b,p=[order.index(i) for i in (name+'0',name+str(last),parent)]
        link=pose[:,b,:3]-pose[:,a,:3]
        local=np.einsum('nji,nj->ni',rotations(pose[:,p,3:]),link)
        flex=np.linalg.norm(local-np.mean(local,axis=0),axis=1)
        report['secondary'][name[:-1]]=dict(driver=parent,rms_cm=round(float(np.sqrt(np.mean(flex**2))),3))
        if elapsed[-1]>8 and len(pose)>600:
            assert float(flex.max())>.1,(name,'no detectable movement relative to',parent)
    out=work/('run%d.json'%slot)
    out.write_text(json.dumps(report,indent=1))
    print('Frame / time / action / kind / cast',events[:16],flush=True)
    del report['events']
    print('Ground, cm', {name:report[name]['worst_ground_cm'] for name in groups})
    print('Motion, cm RMS', {name:link['rms_cm'] for name,link in report['secondary'].items()})
    print('Frozen',report['frozen_frames'],'frames, max translation',report['freeze_max_cm'], 'max rotation delta', report['freeze_rotation_max_delta'])
    assert report['freeze_max_cm'] is None or report['freeze_max_cm']<.00001
    assert report['freeze_rotation_max_delta'] is None or report['freeze_rotation_max_delta']<.00001
    for tag in groups:
        assert report[tag]['worst_ground_cm']>=-.05,(tag,report[tag])
if __name__=='__main__':inspect(int(sys.argv[1]),int(sys.argv[2]) if len(sys.argv)>2 else 5)
