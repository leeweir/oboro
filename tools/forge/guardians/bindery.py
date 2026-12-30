"""Native project delivery. Nothing needs to execute when a model is opened."""
from atelier import *
import spec
import lighting
def animate_in(scene,ctl):
    ctl['Turntable']=True
    scene.frame_start=1;scene.frame_end=spec.FRAMES
    scene.render.fps=spec.FPS
    ctl.rotation_mode='XYZ'
    for frame,value in ((1,0),(spec.FRAMES+1,-tau)):
        ctl.rotation_euler.z=value
        ctl.keyframe_insert(data_path='rotation_euler',index=2,frame=frame,group='Turntable')
    action=ctl.animation_data.action
    action.name=title+'   /   一周'
    for layer in action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for fc in bag.fcurves:
                    for key in fc.keyframe_points:key.interpolation='LINEAR'
    for j,n in enumerate(['正面   Front','左侧   Profile','背面   Back','右侧   Reverse']):
        scene.timeline_markers.new(n,frame=1+j*spec.FRAMES//4)
    scene.frame_set(55)
    assert abs(ctl.rotation_euler.z+pi/2)<1e-5
    scene.frame_set(1)
def meta(scene,variant,cam):
    scene['Role']=role;scene['Variant']=variant
    scene.name=title+'   /   '+spec.DESC[variant]
    scene.camera=cam
    w,h=spec.ratio(spec.standard(role,variant)[0][2],cam['Aspect'])
    scene.render.resolution_x=w;scene.render.resolution_y=h
    scene.render.resolution_percentage=100
    scene.render.filepath='//Renders/'+role+'-'+spec.LABEL[variant]+'-'
    scene.cycles.samples=spec.standard(role,variant)[0][-1]
    scene.cycles.preview_samples=14
    scene.cycles.use_animated_seed=False;scene.cycles.seed=spec.SEED
    scene.cycles.device='CPU'
def supplementary(cam):
    """Collection instance, with a separate camera and dark studio in a second scene."""
    turn=sc.copy()
    turn.use_fake_user=True
    oldworld=sc.world;oldEV=sc.view_settings.exposure
    lights=set(sc.objects)
    lighting.setup()
    turn.world=sc.world;turn.view_settings.exposure=sc.view_settings.exposure+.073
    sc.world=oldworld;sc.view_settings.exposure=oldEV
    backdrop=materials['Unbleached canvas']
    put(backdrop,'Base Color',rgba(0x303949))
    put(backdrop,'Roughness',.615)
    if hasattr(turn,'compositor_effects'):
        for fx in turn.compositor_effects:fx.enable_for_render=False
    else:turn.compositing_node_group=None
    for col in list(turn.collection.children):turn.collection.children.unlink(col)
    for ob in list(turn.collection.objects):turn.collection.objects.unlink(ob)
    holder=bpy.data.collections.new(title+'  /  Full dress')
    for c in list(sc.collection.children):
        if c.name[:2].isdigit() and int(c.name[:2])<=10:holder.children.link(c)
    inst=bpy.data.objects.new('全装   /   Live instance',None)
    turn.collection.objects.link(inst)
    inst.instance_type='COLLECTION';inst.instance_collection=holder
    pivot=bpy.data.objects.new('Turn   /   旋转',None)
    turn.collection.objects.link(pivot)
    inst.parent=pivot
    for ob in list(set(sc.objects)-lights):
        turn.collection.objects.link(ob)
        for col in list(ob.users_collection):
            if col!=turn.collection:col.objects.unlink(ob)
    copy=cam.copy();copy.data=cam.data.copy()
    copy.name='Guard   /   全装';copy['Shot']='guard'
    turn.collection.objects.link(copy)
    meta(turn,'guard',copy)
    # On a moving assembly the maximum excursion can occur between cardinals.
    turn.render.image_settings.compression=11
    turn.cycles.adaptive_threshold=.019
    bpy.context.window.scene=turn
    try:animate_in(turn,pivot)
    finally:bpy.context.window.scene=sc
    phase('Shared instance',len(holder.all_objects))
    return turn

def initial_view(scene,variant,model):
    for ob in scene.objects:
        if ob.select_get():ob.select_set(False)
    bpy.context.view_layer.objects.active=None
    for scr in bpy.data.screens:
        for a in scr.areas:
            if a.type!='VIEW_3D':continue
            sp=a.spaces.active
            sp.clip_start=.005;sp.clip_end=192.
            sp.overlay.show_overlays=False
            sp.overlay.show_extras=False
            sp.overlay.show_relationship_lines=False
            sp.overlay.show_floor=False;sp.overlay.show_cursor=False
            sp.shading.type='SOLID';sp.shading.color_type='MATERIAL';sp.shading.light='STUDIO'
            sp.shading.show_cavity=True;sp.shading.cavity_type='WORLD'
            sp.shading.show_specular_highlight=True
            sp.shading.background_type='VIEWPORT'
            sp.shading.background_color=(.034,.048,.067)
            sp.camera=scene.camera
            view=sp.region_3d;view.view_rotation=scene.camera.rotation_euler.to_quaternion()
            view.view_location=V((0,0,model.height*.0005))
            view.view_distance=3.94
            view.view_camera_zoom=-3 if variant=='studio' else 6
            view.view_perspective='CAMERA' if scr.name=='Layout' else 'PERSP'
    # Heavy scenery and foreground rain remain accessible and renderable.
    if variant=='hero':
        c=next(c for c in scene.collection.children if c.name.startswith('80'))
        for ob in c.all_objects:
            if ob.type in ('MESH','CURVE','CURVES'):ob.hide_set(True)
    for col in scene.collection.children:
        if col.name[:2].isdigit():
            cc=int(col.name[:2])
            col.color_tag='COLOR_%02d'%(1+((cc+4)%8))
def intro(which,cams):
    d=bpy.data.texts.new('00   /   '+title+'   /   打开先读')
    d.use_fake_user=True
    d.write('胧月    •    '+title+'    /    '+spec.DESC[which]+'\n\n')
    d.write('Blender 5.3.1   ·   Cycles   ·   AgX   ·   米   ·   角色面向 −Y\n')
    d.write('打开工程后可直接选择和编辑部件。按数字键盘 0 进出相机视图，F12 重新渲染。\n')
    d.write('从 Rendering 工作区查看随工程打包的成片，按 Home 适应窗口。内嵌预览不会参与渲染。\n')
    if which=='hero':
        d.write('在右上方场景列表中选择持械转台，按空格播放。这两个场景引用同一套人物和装备，编辑请在雨夜定妆中进行。\n')
        d.write('80 为环境组。为了便于编辑角色，部分场景物体在视口中已隐藏，用 Alt+H 可显示，渲染不受影响。\n')
    if which!='relics':
        d.write('自然站姿和持械姿势分别塑形，采用静态高模。服装和发型按姿势制作，未绑定战斗骨骼。\n')
        d.write('转台为匀速旋转，24 帧每秒，共 9 秒。正面第 1 帧，左侧第 55 帧，背面第 109 帧，右侧第 163 帧。\n')
    else:d.write('展示时为便于看清细节，部分组件单独缩放或旋转。实际比例请参考雨夜工程。\n')
    d.write('00 为转动中心及部件控制，01 到 10 是分件，90、91 分别为相机和灯光。\n')
    d.write('手部等基础拓扑取自 Blender Studio / Community 的 Human Base Meshes 1.4.1，资产随附说明为 CC0。\n\n')
    d.write('内置机位和出图尺寸\n')
    for key,label,size,spp in spec.standard(role,which):
        w,h=spec.ratio(size,cams[key]['Aspect'])
        d.write(f'{label:16}  {w} × {h}    {key}    {spec.CARDINALS.get(label,1)} F\n')
    for scr in bpy.data.screens:
        for a in scr.areas:
            if a.type=='TEXT_EDITOR':a.spaces.active.text=d

def save(model,cams):
    which='relics' if relics else 'studio' if studio else 'hero'
    assert which!='hero' or 'night' in args
    assert not any(v in args for v in ('only','skip','draft','clear','dry'))
    for key,o in cams.items():o['Shot']=key
    shot='display' if relics else '0' if studio else 'hero'
    meta(sc,which,cams[shot])
    if which=='studio':animate_in(sc,CONTROL)
    if which=='hero':supplementary(cams['0'])
    intro(which,cams)
    initial_view(sc,which,model)
    sc.frame_set(1)
    assert not bpy.utils.blend_paths(absolute=False,packed=False)
    path=spec.paths(role,which);path.parent.mkdir(exist_ok=True,parents=True)
    phase('Persisting',path)
    assert 'FINISHED' in bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True,relative_remap=False)
    phase('Saved',path.stat().st_size)
