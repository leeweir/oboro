"""Render original roster plates from the same geometry the game loads."""
import bpy,sys
from mathutils import Vector
from pathlib import Path
root=Path(__file__).resolve().parents[2]
paths=sys.argv[sys.argv.index('--')+1:]
for key in paths:
    which='Warriors' if key=='Akaki' else key
    bpy.ops.wm.open_mainfile(filepath=str(root/'Art/Sculpt'/(which+'.blend')),load_ui=False,use_scripts=False)
    sc=bpy.context.scene
    sc.frame_set(37)
    if key=='Akaki':bpy.data.collections['Sakuya'].hide_render=True
    for ob in list(sc.objects):
        if ob.type=='LIGHT':ob.hide_render=True
    cam=sc.camera
    sc.render.engine='CYCLES'
    sc.cycles.samples=22
    sc.cycles.max_bounces=4
    sc.cycles.use_denoising=True
    sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='JPEG'
    sc.render.image_settings.quality=91
    sc.render.use_stamp_filename=False
    sc.render.film_transparent=False
    sc.world.use_nodes=True
    tree=sc.world.node_tree
    bg=tree.nodes.get('Background')
    coord=tree.nodes.new('ShaderNodeTexCoord')
    distance=tree.nodes.new('ShaderNodeVectorMath')
    distance.operation='DISTANCE'
    distance.inputs[1].default_value=(.4,.62,0)
    tree.links.new(coord.outputs['Window'],distance.inputs[0])
    gradient=tree.nodes.new('ShaderNodeValToRGB')
    ramp=gradient.color_ramp
    ramp.elements[0].position=.08
    ramp.elements[1].position=.71
    ramp.elements[1].color=(.002,.004,.011,1)
    tree.links.new(distance.outputs['Value'],gradient.inputs[0])
    tree.links.new(gradient.outputs['Color'],bg.inputs[0])
    bg.inputs[1].default_value=1.0
    base=bpy.data.objects[key+' / Root']
    frame=base.matrix_world.to_3x3().normalized()
    offset=Vector((base.location.x,base.location.y,0))
    def at(x,y,z):return offset+frame@Vector((x,-z,y))
    def view(ob,position,target):
        ob.location=position
        ob.rotation_euler=(target-position).to_track_quat('-Z','Y').to_euler()
    tint={'Tengu':(.96,.247,.075),'Yuki':(.122,.671,1.),'Raijin':(.157,1.,.521),'Akaki':(1.,.226,.062)}[key]
    ramp.elements[0].color=tuple(.194*v+.041 for v in tint)+(1,)
    def light(p,w,color,size):
        data=bpy.data.lights.new('Portrait','AREA')
        lamp=bpy.data.objects.new('Portrait',data)
        sc.collection.objects.link(lamp)
        data.energy=w;data.color=color;data.size=size
        view(lamp,at(*p),at(0,1.584,0))
    light((-1.94,3.61,-2.30),138 if key!='Yuki' else 99,(1.,.857,.661),2.33)
    light((1.89,2.54,-1.68),73,(.39,.681,1.),1.77)
    light((1.237,3.15,1.147),330,tint,1.57)
    light((-1.146,1.37,1.754),136,(.274,.481,.999),1.34)
    def render(path,x,y,eye,aim,lens):
        sc.render.resolution_x=x;sc.render.resolution_y=y
        cam.data.lens=lens
        view(cam,at(*eye),at(*aim))
        sc.render.filepath=str(path)
        path.parent.mkdir(parents=True,exist_ok=True)
        bpy.ops.render.render(write_still=True)
    render(root/'.tools'/'plates'/(key+'-full.jpg'),1120,820,(.282,1.527,-5.55),(0,1.33,0),39 if key=='Tengu' else 49)
    render(root/'.tools'/'plates'/(key+'-side.jpg'),990,840,(-4.617,1.742,-2.566),(0,1.39,0),46)
    sc.cycles.samples=42
    render(root/'Art'/'UI'/'Trials'/(key+'.jpg'),540,720,
           (-.487 if key in ('Akaki','Yuki') else .618,1.747,-2.626),
           (0,1.73 if key!='Raijin' else 1.586,0),53 if key!='Raijin' else 47)
