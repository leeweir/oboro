"""Make a separate Blender study of the two actual UE takes, in character space.

No game pose data is used by the authored library. This path is one-way,
including foot placement and UE's spring solution, for orbiting a frozen frame.
"""
from pathlib import Path
import json
import os
import sys

import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from skeleton import ROOT, WORK, Q, V, angles, order, index, parent, localpos
from verify import read, rotations
from workshop import record, stage

base = int(os.environ.get('FROST_BASE', 220))
destination = ROOT/'Showcase/Yuki-Combat/Yuki-UE-Poses.blend'
takes = (
    (base, '01 · 修罗对局', 611, [(0,'回身'), (47,'展扇'), (295,'对峙'), (375,'突进'),
        (473,'右手引冰'), (562,'换手'), (610,'双扇'), (755,'破势'), (883,'回斩'),
        (978,'弹反'), (1036,'月影斩'), (1188,'化境'), (1268,'扬袖'), (1347,'冰阵 · 壹'),
        (1424,'贰'), (1482,'叁'), (1577,'跟拍结束'), (1751,'交错'), (1862,'处决'),
        (1954,'冰阵'), (2237,'横斩'), (2577,'风雪'), (2831,'末招'), (2984,'跪地'),
        (3140,'倒下')]),
    (base+6, '02 · 雪女取胜', 742, [(0,'回身'), (80,'开扇'), (303,'突进'), (352,'出手'),
        (384,'收势'), (443,'右手引冰'), (528,'左手引冰'), (589,'归扇'), (647,'上举'),
        (733,'下劈'), (762,'收腕'), (820,'回斩'), (906,'出手'), (915,'胜势'), (1020,'垂腕')]),
)

def capture(slot):
    names, _, pose = read(slot)
    if names != order:
        raise ValueError('Use the same rig and weights as the UE capture')
    # Inverse of the axis, handedness and unit map in moves.sequence.
    return pose[:, :, [1,0,2,6,4,3,5]]*np.array([-10.,-10.,10.,1.,1.,1.,-1.])

def relative(glob):
    """Parent-relative translations and rotations in the UE rest basis."""
    local = glob.copy()
    for k, bone in enumerate(order[1:], 1):
        p = index[parent[bone]]
        d = glob[:, k, :3] - glob[:, p, :3]
        r = glob[:, p, 3:]
        xyz = np.einsum('nji,nj->ni', rotations(r[:, [1,2,3,0]]), d)
        rest = np.array(localpos(bone))
        xyz[np.linalg.norm(xyz-rest,axis=1)<.002] = rest
        local[:, k, :3] = xyz
        # Unit quaternion: conjugate(parent) * child. Use WXYZ from here on.
        a, u = r[:, :1], -r[:, 1:]
        b, v = glob[:, k, 3:4], glob[:, k, 4:]
        local[:, k, 3] = (a*b).ravel() - np.sum(u*v,axis=1)
        local[:, k, 4:] = a*v + b*u + np.cross(u,v)
    q = local[:, :, 3:]
    q /= np.linalg.norm(q,axis=2,keepdims=True)
    return local

def armature(scene):
    rig, = [o for o in scene.objects if o.type == 'ARMATURE']
    return rig

def bake():
    bpy.ops.wm.open_mainfile(filepath=str(WORK/'bound.blend'), use_scripts=False, load_ui=False)
    first = bpy.context.scene
    stage(first,armature(first))
    # The two scenes have independent armatures. Share immutable vertex data
    # between the scenes, with armature modifiers specific to each scene.
    other = first.copy()
    # Non-active scenes otherwise lose their last user on background save.
    other.use_fake_user = True
    for col in list(other.collection.children):
        if any(obj.type=='MESH' for obj in col.objects):
            other.collection.children.unlink(col)
    original = armature(first)
    other.collection.objects.unlink(original)
    second = original.copy()
    second.data = original.data.copy()
    other.collection.objects.link(second)
    clothes = bpy.data.collections.new('雪女 • 第二场')
    other.collection.children.link(clothes)
    for source in first.objects:
        if source.type!='MESH':continue
        obj = source.copy()
        obj.parent = second
        for mod in obj.modifiers:
            if mod.type=='ARMATURE':mod.object = second
        clothes.objects.link(obj)
    for slot_data, scene in zip(takes,(first,other)):
        slot,name,focus,marks = slot_data
        bpy.context.window.scene = scene
        scene.name = name
        rig = armature(scene)
        rig.name = '霜华 · '+name[:2]
        local = relative(capture(slot))
        assert len(local)>marks[-1][0]
        action = record(rig,name,local,replay_marks=marks)
        rig.animation_data_create()
        rig.animation_data.action = action
        rig.animation_data.action_slot = action.slots[0]
        rig['Motion'] = 'Baked from UE 5.9. This take already includes physics. Do not use as an input clip.'
        scene.frame_start = 1
        scene.frame_end = len(local)
        scene.sync_mode = 'FRAME_DROP'
        scene.frame_set(focus)
        scene.timeline_markers.clear()
        for f,caption in marks:
            scene.timeline_markers.new(caption,frame=f+1)
        rig.select_set(True)
        scene.view_layers[0].objects.active = rig
        scene['Movie'] = ('Yuki-UE-Gameplay.mp4' if slot==base else 'Yuki-UE-Reversal.mp4')
    bpy.context.window.scene=first
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type!='VIEW_3D':continue
            space=area.spaces.active
            space.overlay.show_bones=False
            space.overlay.show_cursor=False
            space.overlay.show_outline_selected=False
            rv=space.region_3d
            rv.view_distance=3.52
            rv.view_location=V((-.025,0,1.015))
            rv.view_rotation=angles(86,0,18)
    guide=bpy.data.texts.new('请先读我 · UE 实机姿态')
    guide.write('''雪女「霜华」   /   60 fps
在 Blender 顶部场景菜单切换两局。位置以角色自身为基准，可用鼠标中键绕到身后。
01 对应「玩家视角」，前 1,578 帧也对应「近景跟拍」。02 对应「雪女取胜」。
在当前帧框输入试映页帧号。推荐 01 的 611、979、1269 帧和 02 的 742、907 帧。
如需查看骨架，请在视图叠加层打开骨骼。Alt + Z 可透视查看身体内部。
此文件取自 UE 实机骨骼记录，保留风、发丝惯性、振袖、触地和命中停顿。
这里不含角色在场地上的整体位移与朝向、1.17 倍场景缩放、消散材质、冰阵或其他演员。
模型沿用 Blender 的原始材质。请在 Yuki-Combat.blend 中创作或修改源动作。
''')
    bpy.context.preferences.filepaths.save_version=0
    destination.parent.mkdir(exist_ok=True,parents=True)
    print('Scenes at save', [(s.name,s.users) for s in bpy.data.scenes],flush=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(destination),compress=True)

def verify():
    bpy.ops.wm.open_mainfile(filepath=str(destination), use_scripts=False,load_ui=False)
    assert not any(o.library for o in bpy.data.objects)
    assert not any(i.source=='FILE' and not i.packed_file for i in bpy.data.images)
    report={}
    for slot,name,focus,marks in takes:
        scene=bpy.data.scenes[name]
        bpy.context.window.scene=scene
        rig=armature(scene)
        data=capture(slot)
        assert scene.frame_end==len(data) and scene.frame_start==1
        meshes=[o for o in scene.objects if o.type=='MESH']
        assert len(meshes)==18 and all(o.parent==rig and o.modifiers[0].object==rig for o in meshes)
        assert len(scene.timeline_markers)==len(marks)
        for o in meshes:o.hide_viewport=True
        ref=[rig.data.bones[b].matrix_local.to_quaternion().inverted() for b in order]
        bones=[rig.pose.bones[b] for b in order]
        measured=np.empty_like(data)
        for i in range(len(data)):
            scene.frame_set(i+1)
            for j,bone in enumerate(bones):
                m=bone.matrix
                q=(m.to_quaternion()@ref[j]).normalized()
                measured[i,j]=(*(m.translation*1000),*q)
        err=np.linalg.norm(data[:,:,:3]-measured[:,:,:3],axis=2)
        dot=np.abs(np.sum(data[:,:,3:]*measured[:,:,3:],axis=2))
        row=dict(frames=len(data),transforms=int(dot.size),max_position_error_mm=float(err.max()),min_abs_quaternion_dot=float(dot.min()))
        print(name,row,flush=True)
        if err.max()>.04 or dot.min()<.99999:
            t,k=np.unravel_index(err.argmax(),err.shape)
            raise ValueError((name,t+1,order[k],data[t,k],measured[t,k]))
        report[str(slot)]=row
    (WORK/'study.json').write_text(json.dumps(report,indent=2)+'\n')

if __name__=='__main__':
    if '--check' not in sys.argv:bake()
    verify()
