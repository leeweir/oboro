"""Load a finished .blend in a new session, check the deliverable, then render.
No dependency on atelier geometry generators or external texture searches.
"""
import bpy,sys,json,math,time
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
import presets as pr
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
def param(key,default=None):
    return args[args.index(key)+1] if key in args else default
pr.WORK.mkdir(exist_ok=True,parents=True)
pr.SHOW.mkdir(exist_ok=True,parents=True)
start=time.monotonic()
def report(*xs):print('YUKI',round(time.monotonic()-start,2),*xs,flush=True)

def inspect(sc,which):
    assert sc['OboroScene']==which
    assert sc.camera and sc.camera.get('Shot')==pr.SHOTS[which][0][0]
    assert len(bpy.data.libraries)==0
    assert not bpy.utils.blend_paths(absolute=False,packed=False),'External dependency found'
    assert not any(t.use_module for t in bpy.data.texts)
    assert not any(o.type=='ARMATURE' for o in sc.objects)
    inventory={};proof=[]
    for im in bpy.data.images:
        if im.type in ('RENDER_RESULT','COMPOSITING'):continue
        report('Image',im.name,im.source,im.filepath,tuple(im.size),[f.filepath for f in im.packed_files])
        assert im.packed_file,(im.name,im.filepath)
        if im.get('ReviewOnly'):proof.append(im.name)
        if im.name.startswith('Woven relief'):
            assert min(im.size)>256
            p=np.empty(len(im.pixels),dtype='f');im.pixels.foreach_get(p)
            assert np.std(p[::4])>.012
            inventory[im.name]=list(im.size)
    geometries=[o for o in sc.objects if o.type in ('MESH','CURVE','CURVES')]
    def belongs(o,anchor):
        while o.parent:o=o.parent
        return anchor==o
    by_kind={'meshes':sum(o.type=='MESH' for o in geometries),
             'curves':sum(o.type=='CURVE' for o in geometries),
             'hair_objects':sum(o.type=='CURVES' for o in geometries)}
    missing=[ob.name for ob in geometries if not ob.data.materials]
    assert not missing,missing[:6]
    if which!='relics':
        assert len(inventory)==2
        assert by_kind['hair_objects']>50
        anchor=next(o for o in sc.objects if 'Origin' in o)
        char={obj for c in sc.collection.children if c.name[:2].isdigit() and int(c.name[:2])<=9 for obj in c.all_objects}
        loose=[ob.name for ob in char if not belongs(ob,anchor)]
        assert not loose,loose[:9]
        assert any(ob.name.startswith('Shrine bell') for ob in char)
        assert len([ob for ob in char if ob.name.startswith('Shrine bell')])==2
        assert len([ob for ob in char if 'Shoulder   |   scale' in ob.name])>=10
        assert sum(ob.name.startswith('Iris   |') for ob in char)==2
        assert all(len(obj.data.vertices) for obj in char if obj.type=='MESH')
    else:
        char=set(geometries)
    if which=='studio':
        assert not [o for o in sc.objects if 'Spokes' in o]
        assert sc.frame_end==pr.LENGTH and sc.render.fps==pr.FPS
        for i in range(5):
            sc.frame_set(1+pr.LENGTH*i//4)
            assert abs(anchor.rotation_euler.z+math.pi*.5*i)<.0001
        sc.frame_set(1)
    else:
        assert sorted([o['Spokes'] for o in sc.objects if 'Spokes' in o])==[7,14]
        assert [o['Crystals'] for o in sc.objects if 'Crystals' in o]==[6]
    for obj in geometries:
        if obj.type=='MESH':
            points=np.empty(len(obj.data.vertices)*3,dtype='f')
            obj.data.vertices.foreach_get('co',points)
            assert np.isfinite(points).all(),obj.name
        elif obj.type=='CURVES':
            points=np.empty(len(obj.data.position_data)*3,dtype='f')
            obj.data.position_data.foreach_get('vector',points)
            assert np.isfinite(points).all(),obj.name
    props=set(geometries).intersection(char)
    stats=dict(file=pr.path(which).name,blender=bpy.app.version_string,scene=which,objects=len(sc.objects),
               bytes=pr.path(which).stat().st_size,materials=len({m for ob in props for m in ob.data.materials}),
               editable_vertices=sum(len(ob.data.vertices) for ob in char if ob.type=='MESH'),
               hair_strands=sum(len(ob.data.curves) for ob in char if ob.type=='CURVES'),
               model_objects=len(props),textures=inventory,review=proof,
               cameras=[o.name for o in sc.objects if o.type=='CAMERA'],**by_kind)
    report('Verified',stats)
    (pr.WORK / (which+'-check.json')).write_text(json.dumps(stats,indent=2,ensure_ascii=False))

def open_file(which):
    bpy.ops.wm.open_mainfile(filepath=str(pr.path(which)),load_ui=False,use_scripts=False)
    sc=bpy.context.scene
    inspect(sc,which)
    sc.render.use_persistent_data=True
    sc.render.compositor_device='CPU'
    sc.render.image_settings.compression=26
    if 'metal' in args:
        prefs=bpy.context.preferences.addons['cycles'].preferences
        prefs.compute_device_type='METAL'
        prefs.refresh_devices()
        for d in prefs.devices:d.use=d.type=='METAL'
        if any(d.use for d in prefs.devices):sc.cycles.device='GPU'
        report('Backend',sc.cycles.device)
    return sc

def still(sc,f,cam,w,h,n,path):
    sc.camera=cam
    sc.frame_set(f)
    sc.render.filepath=str(path)
    sc.render.resolution_x=w;sc.render.resolution_y=h
    sc.cycles.samples=n
    report('Render',path.name,w,h,n,cam.name,f)
    bpy.ops.render.render(write_still=True)
    assert path.is_file() and path.stat().st_size>15000
    report('Wrote',path.name)

def run(which):
    sc=open_file(which)
    if 'audit' in args:return
    cams={o['Shot']:o for o in sc.objects if o.type=='CAMERA' and 'Shot' in o}
    if 'spin' in args:
        assert which=='studio'
        folder=pr.WORK / 'spin'
        folder.mkdir(exist_ok=True,parents=True)
        w=int(param('w',768));h=int(param('h',1344))
        spp=int(param('spp',16))
        sc.cycles.adaptive_threshold=.023
        sc.cycles.use_animated_seed=False
        sc.cycles.seed=319
        sc.render.image_settings.compression=8
        for i in range(int(param('start',1)),int(param('end',pr.LENGTH))+1,int(param('step',1))):
            dest=folder / ('%04d.png'%i)
            if 'resume' in args and dest.is_file() and dest.stat().st_size>30000:continue
            still(sc,i,cams['0'],w,h,spp,dest)
        return
    keys=param('shots','all').split(',')
    for key,frame,suffix,w,h,samples in pr.SHOTS[which]:
        if 'all' not in keys and suffix not in keys:continue
        if 'res' in args:
            r=int(param('res'))/max(w,h)
            w=round(w*r);h=round(h*r)
        n=int(param('spp',samples))
        path=(pr.WORK if 'draft' in args else pr.SHOW)/(param('out','Yuki-')+suffix+'.png')
        if 'resume' in args and path.exists() and path.stat().st_size>30000:continue
        still(sc,frame,cams[key],w,h,n,path)
if __name__=='__main__':
    for which in param('scene','hero').split(','):run(which)
    report('Done')
