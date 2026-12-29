"""Render the opening portrait from the live choreography for both UE launchers."""
import bpy
import os
from pathlib import Path

root=Path(__file__).resolve().parents[2]
bpy.ops.wm.open_mainfile(filepath=str(root/'Art/Sculpt/Oboro.blend'),load_ui=False)
scene=bpy.context.scene
scene.frame_set(42)
scene.camera.data.shift_x=-.264
scene.render.engine='CYCLES'
scene.render.resolution_percentage=100
scene.render.resolution_x=2160
scene.render.resolution_y=1215
scene.cycles.samples=48
scene.cycles.use_denoising=True
scene.cycles.max_bounces=5
scene.render.image_settings.file_format='JPEG'
scene.render.image_settings.quality=94
# Omit the source workstation path from the public JPEG comment.
scene.render.use_stamp_filename=False
scene.render.filepath=os.environ.get('OBORO_COVER',str(root/'Showcase/Blender/Oboro-0042.jpg'))
Path(scene.render.filepath).parent.mkdir(parents=True,exist_ok=True)
bpy.ops.render.render(write_still=True)
