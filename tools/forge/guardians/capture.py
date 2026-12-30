"""Reopen, inspect, photograph, and turn the native Blender projects."""
import sys,time,hashlib,math
from pathlib import Path
import bpy,numpy as np
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from spec import *
start=time.monotonic()
def log(*s):print('OBORO',round(time.monotonic()-start,2),*s,flush=True)
def activate(scene):
    bpy.context.window.scene=scene
    if 'metal' in args:
        prefs=bpy.context.preferences.addons['cycles'].preferences
        prefs.compute_device_type='METAL'
        prefs.refresh_devices()
        for d in prefs.devices:d.use=d.type=='METAL'
        if any(d.use for d in prefs.devices):scene.cycles.device='GPU'
    scene.render.use_persistent_data=True
def load(role,variant):
    path=paths(role,('hero' if variant=='guard' else variant),ART if 'final' in args else DRAFT)
    assert path.exists(),path
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=True,use_scripts=False)
    bpy.context.preferences.filepaths.save_version=0
    sc=next(s for s in bpy.data.scenes if s.get('Variant')==variant)
    assert sc['Role']==role
    activate(sc)
    return sc
def mainbody():
    return next(ob for ob in bpy.data.objects if ob.type=='EMPTY' and ob.name.startswith('OBORO'))
def actors(scene):
    if scene['Variant']=='guard':
        group=next(o.instance_collection for o in scene.objects if o.instance_type=='COLLECTION')
        return set(group.all_objects)
    return {ob for col in scene.collection.children if col.name[:2].isdigit() and int(col.name[:2])<11 for ob in col.all_objects}
def audit(sc):
    variant=sc['Variant'];role=sc['Role']
    assert not bpy.utils.blend_paths(absolute=False,packed=False)
    assert len(bpy.data.libraries)==0
    assert sc.camera and sc.render.engine=='CYCLES'
    assert bpy.context.window.workspace.name=='Layout'
    assert sc.view_settings.view_transform=='AgX'
    if 'final' in args:
        img=next(a for a in bpy.data.screens['Rendering'].areas if a.type=='IMAGE_EDITOR').spaces.active.image
        assert img and img.get('Proof') and img.packed_file
        assert hashlib.sha256(img.packed_file.data).hexdigest()==img['Digest']
        assert not any(getattr(n,'image',None)==img for m in bpy.data.materials if m.node_tree for n in m.node_tree.nodes)
        assert not any(getattr(n,'image',None)==img for g in bpy.data.node_groups for n in g.nodes)
    cameras=[o for o in sc.objects if o.type=='CAMERA']
    shots=standard(role,variant)
    for key,_,_,_ in shots:
        assert any(o.get('Shot')==key for o in cameras),key
    if 'final' in args:
        assert len(cameras)==len(set(key for key,_,_,_ in shots))
        assert sc.cycles.seed==SEED and sc.camera.get('Shot')==shots[0][0]
        for key,_,size,spp in shots:
            cam=next(o for o in cameras if o.get('Shot')==key)
            assert tuple(cam['PrintSize'])==ratio(size,cam['Aspect']) and cam['Samples']==spp
        assert tuple(sc.camera['PrintSize'])==(sc.render.resolution_x,sc.render.resolution_y)
        assert sc.render.resolution_percentage==100 and sc.cycles.samples==shots[0][3]
    members=actors(sc)
    root=mainbody()
    assert root in members
    unattached=[o.name for o in members if o!=root and not o.parent]
    if unattached:log('Unparented',len(unattached),unattached[:16])
    assert not unattached
    assert all(o.data.materials and not any(m is None for m in o.data.materials) for o in members if o.type in ('MESH','CURVES','CURVE'))
    for o in members:
        if not o.type=='MESH': continue
        assert len(o.data.vertices) and len(o.data.polygons),o.name
        assert np.isfinite(np.array(o.matrix_world)).all(),o.name
    if variant in ('guard','studio'):
        assert sc.frame_end==FRAMES and sc.render.fps==FPS
        spin=next(o for o in sc.objects if o.get('Turntable'))
        for f in [1,27,55,109,142,163,217]:
            sc.frame_set(f)
            assert abs(spin.rotation_euler.z+math.tau*(f-1)/FRAMES)<1e-5
        sc.frame_set(1)
    if variant in ('hero','guard'):
        duel=next(s for s in bpy.data.scenes if s['Variant']=='hero')
        guard=next(s for s in bpy.data.scenes if s['Variant']=='guard')
        assert actors(duel)==actors(guard)
        if hasattr(duel,'compositor_effects'):
            assert any(fx.enable_for_render for fx in duel.compositor_effects)
            assert not any(fx.enable_for_render for fx in guard.compositor_effects)
        assert duel.camera!=guard.camera
    meshes={ob.data for ob in members if ob.type=='MESH'}
    curves={ob.data for ob in members if ob.type=='CURVE'}
    hair={ob.data for ob in members if ob.type=='CURVES'}
    log('Verified',role,variant,len(members),'parts',len(meshes),'meshes',
        sum(len(m.vertices) for m in meshes),'vertices',sum(len(m.polygons) for m in meshes),'faces',
        sum(len(m.splines) for m in curves),'spline paths',sum(len(m.curves) for m in hair),'strands')
def clay(sc):
    mt=bpy.data.materials.new('Bone • clay')
    if bpy.app.version<(5,0,0):mt.use_nodes=True
    d=mt.node_tree.nodes.get('Principled BSDF')
    d.inputs['Base Color'].default_value=(.346,.279,.244,1)
    d.inputs['Roughness'].default_value=.66
    seen=set()
    for obj in actors(sc):
        if obj.type in ('MESH','CURVE','CURVES') and obj.data not in seen:
            d=obj.data;seen.add(d)
            for i in range(len(d.materials)):d.materials[i]=mt
    sc.view_settings.exposure=-.521
def snap(sc,cam,frame,w,h,spp,dest):
    sc.frame_set(frame)
    sc.camera=cam
    r=sc.render
    r.resolution_percentage=100;r.resolution_x=w;r.resolution_y=h
    sc.cycles.samples=spp;sc.cycles.seed=SEED;sc.cycles.use_animated_seed=False
    r.filepath=str(dest);dest.parent.mkdir(exist_ok=True,parents=True)
    log(sc['Role'],sc['Variant'],frame,cam.name,dest.name,w,h,spp,sc.cycles.device)
    result=bpy.ops.render.render(write_still=True)
    assert 'FINISHED' in result and dest.is_file() and dest.stat().st_size>3000
def complete(path):
    if not path.exists() or path.stat().st_size<16000:return False
    with path.open('rb') as f:
        f.seek(-8,2)
        return f.read()==b'IEND\xaeB\x60\x82'
def photo(sc):
    variant=sc['Variant'];role=sc['Role']
    if 'spin' in args:
        assert variant in ('studio','guard')
        h=int(param('h',1136 if variant=='guard' else 1264))
        w=round(h*sc.camera['Aspect']/2)*2
        dest=turns(role,variant)
        sc.render.image_settings.compression=9
        sc.cycles.adaptive_threshold=.024
        sc.cycles.max_bounces=4;sc.cycles.diffuse_bounces=1;sc.cycles.glossy_bounces=2
        frames=range(int(param('start',1)),int(param('end',FRAMES))+1,int(param('step',1)))
        if 'frames' in args:frames=[int(s) for s in param('frames').split(',')]
        if 'draft' in args:dest=WORK/'proof'/role/variant
        for f in frames:
            path=dest/f'{f:04}.png'
            if 'resume' in args and complete(path):continue
            snap(sc,sc.camera,f,w,h,int(param('spp',14)),path)
        return
    cams={o.get('Shot'):o for o in sc.objects if o.type=='CAMERA' and o.get('Shot') is not None}
    requests=param('select','').split(',')
    for key,label,w,spp in standard(role,variant):
        if 'select' in args and key not in requests and label not in requests:continue
        f=CARDINALS.get(label.removeprefix('Guard-'),1)
        path=dst(role,label)
        if 'draft' in args:path=WORK/'proof'/role/path.name
        if 'resume' in args and complete(path):continue
        cam=cams[key]
        dim=ratio(int(param('res',w)),cam['Aspect'])
        snap(sc,cam,f,*dim,int(param('spp',spp)),path)
    if variant=='guard' and ('select' not in args or 'Clay' in requests):
        clay(sc)
        path=dst(role,'Clay')
        if 'draft' in args:path=WORK/'proof'/role/path.name
        if 'resume' not in args or not complete(path):snap(sc,sc.camera,1,*ratio(int(param('res',2400)),sc.camera['Aspect']),int(param('spp',34)),path)
def execute():
    for role in param('role','Akaki').split(','):
        for variant in param('kind','hero').split(','):
            sc=load(role,variant)
            audit(sc)
            if 'audit' not in args:photo(sc)
    log('Finished')
if __name__=='__main__':execute()
