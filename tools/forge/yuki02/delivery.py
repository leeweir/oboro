"""Assemble a review-ready, native Blender model. No plugins or auto-run scripts."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from studio import *
import presets as pr
import showroom as sr
import build
import json

def turntable(base):
    base.rotation_mode='XYZ'
    base['Turntable']=True
    sc.frame_start=1
    sc.frame_end=pr.LENGTH
    for frame,value in ((1,0),(sc.frame_end+1,-tau)):
        base.rotation_euler.z=value
        base.keyframe_insert(data_path='rotation_euler',index=2,frame=frame,group='Turntable')
    action=base.animation_data.action
    action.name='静    •    One revolution'
    for layer in action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for curve in bag.fcurves:
                    for k in curve.keyframe_points:k.interpolation='LINEAR'
    for i,label in enumerate(['正面   Front','左侧   Profile','背面   Back','右侧   Reverse']):
        sc.timeline_markers.new(label,frame=1+i*pr.LENGTH//4)
    sc.frame_set(55)
    assert abs(base.rotation_euler.z+pi/2)<1e-5
    sc.frame_set(1)

def intro(which,cams):
    text=bpy.data.texts.new('00  •  霜华  /  Read me')
    text.use_fake_user=True
    text.write('胧月   /   雪女「霜华」    •    '+pr.NAMES[which]+'\n\n')
    text.write('Blender 5.3.1     /     Cycles     /     AgX     /     1 m = 1 Blender unit\n')
    text.write('全部为可编辑几何、毛发或曲线。材质已内嵌，可离线打开。\n')
    text.write('打开后为实体视图，便于选取和编辑。按 F12 查看正式材质和灯光，数字键盘 0 退出或进入相机。\n\n')
    if which=='studio':
        text.write('棚拍自然站姿，取下了双扇、冰轮。根对象带一圈线性旋转，时长 9 秒，24 帧/秒。\n')
        text.write('正 / 左侧 / 背 / 右侧    1 / 55 / 109 / 163 帧。可在时间轴查看角度。\n')
    elif which=='hero':
        text.write('雪夜场景，角色右手 14 尖大扇、左手 7 尖小扇。双铃和冰甲在她左侧。\n')
        text.write('80 为神社庭院，可暂时隐藏该集合单独编辑角色。90 和 91 分别为镜头和灯光。\n')
    else:
        text.write('拆件灯箱。双扇、冰轮和金缮残面独立摆放，展示时分别缩放，实际安装比例以持扇工程为准。\n')
    if which!='relics':
        text.write('高精度静态造型，衣摆及头发已按本姿势定型。没有角色骨骼、动作或实时布料模拟。\n')
        text.write('01 至 09 为独立部件组，99 是隐藏的低密度面部编辑底网。\n')
        text.write('面部与手部起始拓扑取自 Blender Studio / community, Human Base Meshes, CC0.\n')
        text.write('https://www.blender.org/download/demo-files/#assets\n')
    text.write('\n预设机位与输出尺寸\n')
    for key,frame,tag,w,h,_ in pr.SHOTS[which]:
        text.write('%-14s  %d × %d    %d F    %s\n'%(tag,w,h,frame,cams[key].name))
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='TEXT_EDITOR':area.spaces.active.text=text

def viewport(which):
    # Keep solid mode fast. Keep rendering the lit geometry even if helpers
    # are hidden in the editing viewport.
    for obj in sc.objects:
        if obj.name.startswith('Blue hour   |   air'):
            obj.display_type='WIRE'
        if obj.type in ('LIGHT','CAMERA'):
            obj.hide_select=False
        if obj.select_get():
            obj.select_set(False)
    bpy.context.view_layer.objects.active=None
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type!='VIEW_3D':continue
            sp=area.spaces.active
            sp.clip_start=.005
            sp.clip_end=180.
            sp.overlay.show_overlays=False
            sp.shading.type='SOLID'
            sp.shading.color_type='MATERIAL'
            sp.shading.light='STUDIO'
            sp.shading.show_cavity=True
            sp.shading.cavity_type='WORLD'
            sp.shading.show_specular_highlight=True
            sp.shading.background_type='VIEWPORT'
            sp.shading.background_color=(.045,.054,.068)
            sp.camera=sc.camera
            r=sp.region_3d
            r.view_rotation=sc.camera.rotation_euler.to_quaternion()
            r.view_location=V((-.144 if which=='hero' else 0,0,.92 if which!='relics' else 0))
            r.view_distance=3.27 if which!='relics' else 2.1
            r.view_perspective='CAMERA'
            r.view_camera_zoom=1.0 if which!='relics' else 17.
            r.view_camera_offset=(0,0)
    for col in bpy.data.collections:
        code=col.name[:2]
        tags={'00':3,'01':2,'02':2,'03':4,'04':2,'05':5,'06':1,'07':8,'08':2,'09':5,
              '80':4,'81':4,'90':3,'91':3,'99':8}
        if code in tags:col.color_tag='COLOR_%02d'%tags[code]

def save(which):
    assert which in pr.NAMES
    sc.render.fps=pr.FPS
    if which=='relics':
        import objects
        cams={'catalog':objects.study()}
    else:
        args.append('complete')
        if which=='hero' and 'hero' not in args:args.append('hero')
        q=build.construct()
        cams=sr.optics(q)
        q.anchor['Origin']='Oboro / Yuki-02 / millimeter design, meter storage'
        if which=='hero':
            import shrine
            shrine.build(q)
            sr.halation()
            sr.night()
            sc.view_settings.exposure=-.638
        else:
            sr.studio()
            sc.view_settings.exposure=-.67
            turntable(q.anchor)
        for key,cam in list(cams.items()):
            if (key.lstrip('-').isdigit() and (which=='hero' or key!='0')) or key=='back':
                bpy.data.objects.remove(cam,do_unlink=True)
                del cams[key]
        if which=='studio':
            cams['0'].name='00   |   Turntable'
            cams['hero'].name='01   |   Three-quarter'
    for key,c in cams.items():
        c['Shot']=key
        c.data.passepartout_alpha=.96
    start,frame,tag,w,h,samp=pr.SHOTS[which][0]
    sc.name='胧月   /   霜华   /   '+which
    sc['OboroScene']=which
    sc.camera=cams[start]
    sc.frame_set(frame)
    sc.render.filepath='//Renders/'+pr.NAMES[which]+'-'
    sc.render.resolution_x=w;sc.render.resolution_y=h
    sc.render.resolution_percentage=100
    sc.render.use_persistent_data=False
    sc.render.compositor_device='CPU'
    sc.cycles.device='CPU'
    sc.cycles.samples=samp
    sc.cycles.preview_samples=20
    sc.cycles.adaptive_threshold=.0125
    sc.cycles.use_animated_seed=False
    # Named collections and an internal readme survive moving this .blend.
    intro(which,cams)
    viewport(which)
    bpy.context.view_layer.update()
    for im in bpy.data.images:
        if im.name.startswith('Woven relief'):
            assert im.packed_file,im.name
            assert im.packed_files[0].filepath and im.size[0]>256
    file=pr.path(which)
    phase('Writing',file)
    assert 'FINISHED' in bpy.ops.wm.save_as_mainfile(filepath=str(file),compress=True,relative_remap=False)
    phase('Saved',file.stat().st_size)
if __name__=='__main__':save(param('scene','studio'))
