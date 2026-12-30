"""Give the Rendering workspace an offline proof of the scene's own render.
Run AFTER photograph.py. Nothing from the image editor is used by Cycles.
"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from photograph import bpy,pr,inspect,param,args,report
import hashlib
def add(which):
    file=pr.path(which)
    target=pr.WORK/'delivery'/file.name
    target.parent.mkdir(exist_ok=True,parents=True)
    bpy.ops.wm.open_mainfile(filepath=str(file),load_ui=True,use_scripts=False)
    bpy.context.preferences.filepaths.save_version=0
    sc=bpy.context.scene
    label={'hero':'Key-Art','studio':'Turnaround','relics':'Catalog'}[which]
    src=pr.SHOW/('Yuki-'+label+'.png')
    assert src.exists()
    screen=bpy.data.screens['Rendering']
    area=next(a for a in screen.areas if a.type=='IMAGE_EDITOR')
    region=next(r for r in area.regions if r.type=='WINDOW')
    editor=area.spaces.active
    # Removing/replacing only a previous proof keeps rerunning the job idempotent.
    for image in list(bpy.data.images):
        if image.get('ReviewOnly'):bpy.data.images.remove(image)
    raw=src.read_bytes()
    img=bpy.data.images.load(str(src),check_existing=False)
    img.name='霜华  |  '+label+'   •   Cycles'
    img.use_fake_user=True
    img['ReviewOnly']=True
    img['SHA256']=hashlib.sha256(raw).hexdigest()
    img.filepath_raw='//Review/'+src.name
    img.pack(data=raw,data_len=len(raw))
    assert img.packed_file
    editor.image=img
    if hasattr(editor,'use_image_pin'):editor.use_image_pin=True
    if hasattr(editor,'show_region_ui'):editor.show_region_ui=False
    if hasattr(editor,'show_region_toolbar'):editor.show_region_toolbar=False
    report('Image',img.name,tuple(img.size),img.packed_files[0].filepath,editor.zoom[:])
    # Default Layout stays in the 3D camera. The proof lives only in Rendering.
    try:
        with bpy.context.temp_override(screen=screen,area=area,region=region):
            if bpy.ops.image.view_all.poll():
                report('Fit',bpy.ops.image.view_all(fit_view=True),editor.zoom[:])
    except (RuntimeError,TypeError) as exc:
        report('Image editor will fit at launch',str(exc))
    # Leave a separate sculpt-friendly perspective view, without the sky
    # volume, camera cages or the rig of lighting helpers obstructing it.
    for screen_name in ('Modeling','Sculpting'):
        for a in bpy.data.screens[screen_name].areas:
            if a.type!='VIEW_3D':continue
            sp=a.spaces.active
            sp.overlay.show_overlays=True
            sp.overlay.show_extras=False
            sp.overlay.show_relationship_lines=False
            sp.overlay.show_floor=False
            sp.overlay.show_cursor=False
            sp.region_3d.view_perspective='PERSP'
            sp.region_3d.view_distance=3.04 if which!='relics' else 2.34
    note=next(t for t in bpy.data.texts if t.name.startswith('00  •  霜华'))
    prefix='切换到 Rendering 工作区可查看内嵌成片，鼠标悬停在图上按 Home 可显示完整画面。\n'
    source=note.as_string()
    if prefix not in source:
        note.clear()
        note.write(source.replace('打开后为实体视图',prefix+'打开后为实体视图'))
    if which=='hero':
        from guard import install
        install(bpy.context.scene)
    assert not bpy.utils.blend_paths(absolute=False,packed=False)
    assert bpy.context.window.workspace.name=='Layout'
    assert 'FINISHED' in bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True,relative_remap=False)
    bpy.ops.wm.open_mainfile(filepath=str(target),load_ui=True,use_scripts=False)
    sc=bpy.context.scene
    inspect(sc,which)
    if which=='hero':
        from guard import validate_scaffold
        validate_scaffold(sc,next(s for s in bpy.data.scenes if s.get('OboroScene')=='guard'))
    screen=bpy.data.screens['Rendering']
    img=next(a for a in screen.areas if a.type=='IMAGE_EDITOR').spaces.active.image
    assert img and img.get('ReviewOnly') and img.packed_file
    assert hashlib.sha256(img.packed_file.data).hexdigest()==img['SHA256']
    assert not bpy.utils.blend_paths(absolute=False,packed=False)
    assert not any(getattr(n,'image',None)==img for m in bpy.data.materials if m.node_tree for n in m.node_tree.nodes)
    assert not any(getattr(n,'image',None)==img for g in bpy.data.node_groups for n in g.nodes)
    assert bpy.context.window.workspace.name=='Layout'
    report('Ready',target,target.stat().st_size,img.size[:])
    if 'include' in args:
        target.replace(file)
        inspect(sc,which)
if __name__=='__main__':
    for which in param('scene','hero').split(','):add(which)
