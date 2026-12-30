"""Single-frame, distortion-free model review. Front / profile / rear.
Blender resolves the same animated hierarchy as the runtime. Each column
shares a common ground plane and scale, including the accessories.
"""
import bpy, sys, math, json
from pathlib import Path
from mathutils import Vector, Matrix
root=Path(__file__).resolve().parents[2]
args=sys.argv[sys.argv.index('--')+1:]
quick='--proof' in args
study='--study' in args
if study:
    sys.path.insert(0,str(root/'tools/forge'))
    from study import neutral
    assert '--index-only' not in args
index_path=root/'Art/UI/Trials/angles.json'
index=json.loads(index_path.read_text()) if index_path.is_file() else {}
for key in filter(lambda name: not name.startswith('--'),args):
    source='Warriors' if key in ('Akaki','Sakuya') else key
    bpy.ops.wm.open_mainfile(filepath=str(root/'Art/Sculpt'/(source+'.blend')),load_ui=False,use_scripts=False)
    sc=bpy.context.scene
    sc.frame_set(37)
    rig=bpy.data.objects[key+' / Root']
    pieces=[ob for ob in rig.children_recursive if ob.type=='MESH' and abs(ob.matrix_world.determinant())>1e-8]
    assert pieces
    for item in list(sc.objects):
        if item.type!='CAMERA':item.hide_render=True
    if study:
        width,height,groups,lamps=neutral(key,rig)
    else:
        ref=rig.matrix_world.to_3x3().normalized().inverted().to_4x4()@Matrix.Translation((-rig.location.x,-rig.location.y,0))
        width=0
        height=0
        columns=[]
        cuts=[0]
        for angle in (0,math.pi*.5,math.pi):
            mat=Matrix.Rotation(angle,4,'Z')@ref
            points=[mat@p.matrix_world@v.co for p in pieces for v in p.data.vertices]
            l,r=min(v.x for v in points),max(v.x for v in points)
            height=max(height,max(v.z for v in points))
            columns.append((width+(r-l)*.5+.22,mat,(r+l)*.5))
            width+=r-l+.44
            cuts.append(width)
        if not quick:index[key]=[round(x/width,7) for x in cuts]
        if '--index-only' in args:continue
        lamps=[width/2-center for center,_,_ in columns]
        groups=[(x,Matrix.Translation((x-dx,0,0))@mat,pieces) for x,(_,mat,dx) in zip(lamps,columns)]
    def aim(ob,eye,focus):
        ob.location=eye
        ob.rotation_euler=(Vector(focus)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
    def fill(p,focus,color,power,size):
        lamp=bpy.data.lights.new('Area','AREA')
        lamp.energy=power;lamp.color=color;lamp.size=size
        ob=bpy.data.objects.new('Softbox',lamp)
        sc.collection.objects.link(ob)
        aim(ob,p,focus)
    for _,mat,parts in groups:
        for part in parts:
            dup=bpy.data.objects.new('Study',part.data)
            sc.collection.objects.link(dup)
            dup.matrix_world=mat@part.matrix_world
    for x in lamps:
        fill((x-1.72,2.65,3.42),(x,0,1.13),(1,.837,.674),118,2.17)
        fill((x+.74,-1.86,2.8),(x,0,1.4),(.427,.713,1),238,1.58)
    sc.render.engine='CYCLES'
    sc.cycles.samples=8 if quick else 36
    sc.cycles.max_bounces=3
    sc.cycles.use_denoising=True
    if bpy.app.version<(5,0,0):
        sc.world.use_nodes=True
    if not sc.world.node_tree:
        raise RuntimeError('The studio world requires a node tree')
    bg=sc.world.node_tree.nodes.get('Background')
    bg.inputs[0].default_value=(.102,.14,.20,1)
    bg.inputs[1].default_value=.409
    bpy.ops.mesh.primitive_plane_add(size=180,location=(0,0,-.021))
    ground=bpy.context.object
    mat=bpy.data.materials.new('Slate')
    mat.diffuse_color=(.068,.083,.124,1)
    ground.data.materials.append(mat)
    sc.render.image_settings.file_format='JPEG'
    sc.render.image_settings.quality=94
    sc.render.use_stamp_filename=False
    sc.render.resolution_percentage=100
    sc.render.resolution_x=1540 if quick else 3360
    sc.render.resolution_y=round(sc.render.resolution_x*(height+.51)/width)
    cam=sc.camera
    cam.data.type='ORTHO'
    cam.data.ortho_scale=width
    aim(cam,(0,12,height/2),(0,0,height/2))
    suffix='-study.jpg' if study else '-views.jpg'
    path=root/('.tools/plates' if quick else 'Showcase/V3')/(key+suffix)
    path.parent.mkdir(exist_ok=True,parents=True)
    sc.render.filepath=str(path)
    print(key, 'rig objects',len(pieces),'projection',width,height)
    bpy.ops.render.render(write_still=True)
if not (quick or study):
    index_path.parent.mkdir(exist_ok=True,parents=True)
    index_path.write_text(json.dumps(index,sort_keys=True,indent=2)+'\n')
