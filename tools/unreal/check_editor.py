"""Verify the map and scrubber by loading the project's own editor world offscreen.
No map, asset, or layout changes are saved by this test.
"""
import unreal as ue
import traceback

sub = ue.get_editor_subsystem(ue.EditorActorSubsystem)
project = ue.get_editor_subsystem(ue.UnrealEditorSubsystem).get_editor_world()
if not project or 'MoonShrine' not in project.get_path_name():
    if not ue.get_editor_subsystem(ue.LevelEditorSubsystem).load_level('/Game/Oboro/Maps/MoonShrine'):
        raise RuntimeError('Cannot load MoonShrine')
actors = sub.get_all_level_actors()
preview = next(a for a in actors if isinstance(a, ue.OboroPreview))
camera = preview.get_editor_property('shot')
original = int(preview.get_editor_property('frame_number'))
assert camera
ue.log('OBORO_EDITOR_MAP '+str(camera.get_path_name())+' '+str(original))
ue.EditorPythonScripting.set_keep_python_script_alive(True)
frames = [42, 145, 168, 461, 528, 984, 1091, 1552, 1574, 1704, original]
probe = {'tick':0, 'step':0, 'poses':set()}
def finish():
    ue.unregister_slate_post_tick_callback(probe['handle'])
    preview.set_editor_property('frame_number',original)
    ue.EditorPythonScripting.set_keep_python_script_alive(False)
def test(delta):
    probe['tick']+=1
    if probe['tick']%9!=3:
        return
    i=probe['step']
    try:
        if i:
            point=camera.get_actor_location()
            pose=tuple(round(v,1) for v in (point.x,point.y,point.z))
            probe['poses'].add(pose)
            ue.log('OBORO_EDITOR_FRAME '+str(frames[i-1])+' '+str(pose))
        if i<len(frames):
            preview.set_editor_property('frame_number',frames[i])
            probe['step']=i+1
            return
        if len(probe['poses'])<10:
            raise RuntimeError('Scrubber failed to drive camera')
        ue.log('OBORO_EDITOR_VERIFIED')
    except Exception:
        ue.log_error(traceback.format_exc())
    finish()
probe['handle']=ue.register_slate_post_tick_callback(test)

