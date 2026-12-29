"""Create the editable shot-preview level. Never overwrite user edits to an existing map."""
import unreal as ue
level='/Game/Oboro/Maps/MoonShrine'
lib=ue.EditorAssetLibrary
if not lib.does_asset_exist(level):
    lib.make_directory('/Game/Oboro/Maps')
    world=ue.EditorLoadingAndSavingUtils.new_blank_map(False)
    if not world:raise RuntimeError('Cannot open blank world')
    actors=ue.get_editor_subsystem(ue.EditorActorSubsystem)
    editor=ue.get_editor_subsystem(ue.UnrealEditorSubsystem)
    def add(kind,name,position,rotation=ue.Rotator()):
        actor=actors.spawn_actor_from_class(kind,position,rotation)
        if not actor:raise RuntimeError('Cannot spawn '+name)
        actor.set_actor_label(name)
        return actor
    start=add(ue.PlayerStart,'PlayerStart',ue.Vector(0,0,100))
    eye=ue.Vector(-915,-7,219)
    gaze=ue.Rotator(pitch=-6.93,yaw=0,roll=0)
    camera=add(ue.CameraActor,'Oboro · Director',eye,gaze)
    camera.get_component_by_class(ue.CameraComponent).set_field_of_view(75.935)
    camera.set_editor_property('is_editor_only_actor',True)
    tableau=add(ue.OboroPreview,'Oboro · Preview frame',ue.Vector(0,0,0))
    tableau.set_editor_property('shot',camera)
    editor.set_level_viewport_camera_info(eye,gaze)
    if not ue.EditorLoadingAndSavingUtils.save_map(world,level):raise RuntimeError('Cannot save '+level)
ue.log('OBORO_SHRINE_COMPLETE')
