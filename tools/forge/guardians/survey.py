"""Measure model bounds in camera coordinates over the complete turn.
This takes the extrema analytically over all angles, not just snapshots."""
import sys,math,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from capture import bpy,np,load,actors,audit,log
from spec import *
def inspect(role,variant):
    sc=load(role,variant)
    sc.frame_set(1)
    audit(sc)
    objs=actors(sc)
    cam=sc.camera
    assert cam.data.type=='ORTHO'
    world=np.array(cam.matrix_world.inverted())
    span=np.array([cam.data.ortho_scale,cam.data.ortho_scale/cam['Aspect']])*.5
    if cam['Aspect']<1:span*=cam['Aspect']
    mins=np.ones(2)*100
    maxs=-mins.copy()
    peak=0.;names=['']*3
    floor=math.inf;top=-math.inf
    left=math.inf;right=-math.inf
    counts=dict(meshes=0,vertices=0,faces=0,splines=0,hairs=0)
    for o in sorted(objs,key=lambda a:a.name):
        if o.hide_render:continue
        m=o.data
        if o.type=='MESH':
            counts['meshes']+=1
            counts['vertices']+=len(m.vertices)
            counts['faces']+=len(m.polygons)
            if len(m.vertices)<1:continue
            verts=np.empty(3*len(m.vertices),dtype=np.float32)
            m.vertices.foreach_get('co',verts)
            verts=verts.reshape(-1,3)
            margin=0.0
            for mod in o.modifiers:
                if mod.type=='SOLIDIFY':margin+=abs(mod.thickness)
                if mod.type=='BEVEL':margin+=abs(mod.width)
        elif o.type=='CURVE':
            counts['splines']+=len(m.splines)
            verts=[];radius=0
            for line in m.splines:
                k=len(line.points)
                if k:
                    row=np.empty(4*k,dtype=np.float32)
                    line.points.foreach_get('co',row)
                    verts.append(row.reshape(-1,4)[:,:3])
                    rad=np.empty(k,dtype=np.float32)
                    line.points.foreach_get('radius',rad)
                    radius=max(radius,float(rad.max()))
            if not verts:continue
            verts=np.concatenate(verts)
            margin=m.bevel_depth*radius
        elif o.type=='CURVES':
            counts['hairs']+=len(m.curves)
            verts=np.empty(3*len(m.points),dtype=np.float32)
            m.attributes['position'].data.foreach_get('vector',verts)
            verts=verts.reshape(-1,3)
            margin=.002
        else:continue
        transform=np.array(o.matrix_world)
        pos=verts@transform[:3,:3].T+transform[:3,3]
        assert np.isfinite(pos).all(),o.name
        floor=min(floor,float(pos[:,2].min()));top=max(top,float(pos[:,2].max()))
        left=min(left,float(pos[:,0].min()));right=max(right,float(pos[:,0].max()))
        r=np.hypot(pos[:,0],pos[:,1])
        radius=r.max()
        if peak<radius:
            peak=radius;names[0]=o.name
        mid=pos[:,2,None]*world[:2,2]+world[:2,3]
        amp=r[:,None]*np.linalg.norm(world[:2,:2],axis=1)
        extra=margin*max(o.scale)
        lo=(mid-amp).min(axis=0)-extra
        hi=(mid+amp).max(axis=0)+extra
        if lo[1]<mins[1]:names[1]=o.name
        if hi[1]>maxs[1]:names[2]=o.name
        mins=np.minimum(lo,mins)
        maxs=np.maximum(hi,maxs)
    safe=100*np.minimum(span+mins,span-maxs)/span/2
    log(role,variant,'max radius',round(peak*1000,2),'mm','smallest margins %',safe.round(3).tolist(),names)
    log(role,variant,'cage',round((right-left)*1000),'x',round((top-floor)*1000),'mm')
    result=dict(character=role,scene=variant,**counts,radius_mm=round(1000*float(peak),2),
                cage_mm=[round(1000*x,2) for x in (left,right,floor,top)],
                margin_percent=[round(float(s),3) for s in safe],extremes=names)
    out=WORK/('final' if 'final' in args else 'build')/'survey'
    out.mkdir(exist_ok=True,parents=True)
    (out/f'{role}-{variant}.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
    if 'strict' in args:assert min(safe)>0, (role,variant,safe,names)
if __name__=='__main__':
    for role in param('role',','.join(CAST)).split(','):
        for v in param('kind','studio,guard').split(','):inspect(role,v)
