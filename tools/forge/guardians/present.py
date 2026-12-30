"""Pin a render as an offline proof in Rendering. The default Layout opens
on the actual 3D geometry. Never assign the proof to the renderer or a node."""
from pathlib import Path
import sys,hashlib
sys.path.insert(0,str(Path(__file__).resolve().parent))
from capture import bpy,audit,log
from spec import *
def curate(role):
    # Keep only the lenses for commissioned shots. Scratch fitting cameras are
    # still available when building the model from source.
    titles={'hero':'全身定妆','bust':'半身','mask':'面容','grip':'握持','duel':'横幅',
            'reverse':'背后视角','kasa':'竹笠','thread':'月鹤刺绣','coin':'家纹',
            'axe':'铜斧','plume':'飞羽','fan':'羽扇','thunder':'雷鼓','knot':'注连绳',
            '0':'站姿转台','guard':'持械转台','display':'兵装'}
    for scene in bpy.data.scenes:
        variant=scene['Variant']
        scene.cycles.seed=SEED
        required={}
        for key,_,size,spp in standard(role,variant):
            required.setdefault(key,(len(required)+1,size,spp))
        for ob in list(scene.objects):
            if ob.type!='CAMERA':continue
            key=ob.get('Shot')
            if key not in required:
                assert ob!=scene.camera and key
                bpy.data.objects.remove(ob,do_unlink=True)
                continue
            number,size,spp=required[key]
            w,h=ratio(size,ob['Aspect'])
            ob.name=f'{number:02}   {titles[key]}   /   {key}   {w} × {h}'
            ob.data.name=ob.name
            ob['PrintSize']=(w,h)
            ob['Samples']=spp
    guide=next(t for t in bpy.data.texts if '打开先读' in t.name)
    guide.cursor_set(len(guide.lines)-1,character=len(guide.lines[-1].body))
    guide.write('\n相机切换\n')
    guide.write('在大纲视图选中机位，将鼠标移至 3D 视口，按 Ctrl + 数字键盘 0 设为当前相机。\n')
    guide.write('机位名内标有对应画幅。换镜头后，在输出属性中按所选机位设置宽高。\n')
    guide.write('相机对象的自定义属性 PrintSize 和 Samples 分别列出宽高与采样数。\n')
    guide.cursor_set(0,character=0)

def add(role,k):
    source=paths(role,k)
    target=paths(role,k,ART)
    target.parent.mkdir(exist_ok=True,parents=True)
    src=dst(role,{'hero':'Key-Art','studio':'Turnaround','relics':'Catalog'}[k])
    raw=src.read_bytes()
    assert raw[:8]==b'\x89PNG\r\n\x1a\n' and raw[-8:]==b'IEND\xaeB`\x82',src
    bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=True,use_scripts=False)
    assert bpy.context.scene['Variant']==k and bpy.context.scene['Role']==role
    bpy.context.preferences.filepaths.save_version=0
    curate(role)
    screen=bpy.data.screens['Rendering']
    a=next(a for a in screen.areas if a.type=='IMAGE_EDITOR')
    space=a.spaces.active
    img=bpy.data.images.load(str(src),check_existing=False)
    img.name=ROLES[role]+'    /    '+DESC[k]+'    •    Cycles'
    img.use_fake_user=True
    img['Proof']=True
    img['Digest']=hashlib.sha256(raw).hexdigest()
    img.filepath_raw='//Proof/'+src.name
    img.pack(data=raw,data_len=len(raw))
    space.image=img
    for key,value in [('use_image_pin',True),('show_region_ui',False),('show_region_toolbar',False)]:
        if hasattr(space,key):setattr(space,key,value)
    try:
        with bpy.context.temp_override(screen=screen,area=a,region=next(r for r in a.regions if r.type=='WINDOW')):
            if bpy.ops.image.view_all.poll():bpy.ops.image.view_all(fit_view=True)
    except (RuntimeError,TypeError) as e:
        log('Image fit at startup',str(e))
    staging=target.with_suffix('.stage.blend')
    assert 'FINISHED' in bpy.ops.wm.save_as_mainfile(filepath=str(staging),compress=True,relative_remap=False)
    bpy.ops.wm.open_mainfile(filepath=str(staging),load_ui=True,use_scripts=False)
    stored=next(o for o in bpy.data.images if o.get('Proof'))
    assert stored.packed_file and stored.packed_file.data==raw
    assert bpy.context.scene['Variant']==k
    audit(bpy.context.scene)
    if k=='hero':
        bpy.context.window.scene=next(s for s in bpy.data.scenes if s.get('Variant')=='guard')
        audit(bpy.context.scene)
    staging.replace(target)
    log(target.name,target.stat().st_size,src.name,hashlib.sha256(raw).hexdigest()[:12])
if __name__=='__main__':
    if 'final' not in args:args.append('final')
    for name in param('role','Akaki').split(','):
        for kind in param('kind','studio,hero,relics').split(','):
            add(name,kind)
