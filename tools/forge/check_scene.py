"""Reopen the artist deliverables in Blender. Never edit or resave the files."""
from pathlib import Path
from math import isfinite
import bpy

art = Path(__file__).resolve().parents[2] / 'Art' / 'Sculpt'
for name in ('Warriors', 'Sanctuary', 'Spirit', 'Oboro'):
    path = art / (name + '.blend')
    bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False, use_scripts=False)
    scene = bpy.context.scene
    assert not any(lib.users for lib in bpy.data.libraries), name
    textures = [im for im in bpy.data.images if im.source == 'FILE' and im.users]
    for image in textures:
        assert image.packed_file and image.packed_file.size > 0, (name, image.name)
        assert min(image.size) > 0, (name, image.name)
    meshes = [obj for obj in scene.objects if obj.type == 'MESH']
    assert meshes and scene.camera
    print('OBORO_ASSET', name, 'objects', len(scene.objects), 'meshes', len(meshes),
          'packed', len(textures), 'frames', scene.frame_end)
    if name != 'Oboro':
        continue
    assert scene.render.fps == 30 and scene.frame_start == 1 and scene.frame_end >= 922
    assert len(scene.timeline_markers) >= 11
    for group in ('Akaki', 'Sakuya', 'Yukikage'):
        assert bpy.data.collections[group].all_objects
    fox_root = bpy.data.objects['Yukikage / 00']
    locations = set()
    for frame in (42, 135, 165, 461, 890, 922):
        scene.frame_set(frame)
        cam = scene.camera
        locations.add(tuple(round(c, 3) for c in cam.matrix_world.translation))
        assert cam.data.lens > 0 and cam.data.dof.focus_distance > 0
        assert all(isfinite(v) for row in cam.matrix_world for v in row)
        if frame in (165, 922):
            assert min(fox_root.scale) > 0.1, ('fox hidden', frame)
        if frame in (42, 135):
            assert max(fox_root.scale) < 0.01, ('fox visible before summon', frame)
    assert len(locations) == 6
    print('OBORO_SCENE_OK', len(locations), 'cameras', len(scene.timeline_markers), 'markers')
