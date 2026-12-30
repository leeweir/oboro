"""Neutral clay proof. Same render camera, original visible geometry, no texture.
This runs against the portable hero .blend in memory and never writes it back.
"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from photograph import *
from mathutils import Vector

def coat(name,col,rough=.52):
    m=bpy.data.materials.new(name)
    m.diffuse_color=(*col,1.)
    p=m.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value=m.diffuse_color
    p.inputs['Specular IOR Level'].default_value=.27
    p.inputs['Roughness'].default_value=rough
    return m

def proof():
    sc=open_file('hero')
    # All scene elements are left untouched in the saved project.
    if hasattr(sc,'compositor_effects'):
        for fx in sc.compositor_effects:fx.enable_for_render=False
    else:sc.compositing_node_group=None
    for group in sc.collection.children:
        if group.name[:2] in ['80','91']:group.hide_render=True
    porcelain=coat('Plaster',(.51,.481,.446),.535)
    graphite=coat('Plaster   |   incised lines',(.108,.097,.09),.396)
    for ob in sc.objects:
        if ob.type not in ('MESH','CURVE','CURVES'):continue
        for m in ob.material_slots:
            incised=ob.name.startswith(('Iris','Ciliary','Fan lashes','Kohl','Indigo wing','Lid crease','Swallow tail','Eyebrow hairs','Brow.'))
            m.material=graphite if incised else porcelain
    # Bench with continuous cove and soft shadows.
    data=bpy.data.meshes.new('Seamless')
    coords=[(-4.,-.001),(.88,-.001),(1.5,-.001)]
    for j in range(1,35):
        a=j*math.pi/68
        coords.append((1.5+.9*math.sin(a),.899-.9*math.cos(a)))
    coords.append((2.4,6))
    data.from_pydata([(x,y,z) for y,z in coords for x in [-6,6]],[],
        [(j,j+1,j+3,j+2) for j in range(0,2*(len(coords)-1),2)])
    for f in data.polygons:f.use_smooth=True
    data.materials.append(coat('Charcoal',(.049,.052,.063),.89))
    sc.collection.objects.link(bpy.data.objects.new('Bench',data))
    def card(name,p,target,power,size,color):
        light=bpy.data.lights.new(name,'AREA')
        light.shape='DISK'
        light.size=size
        light.energy=power
        light.color=color
        o=bpy.data.objects.new(name,light)
        sc.collection.objects.link(o)
        o.location=p
        o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
    card('North window',(-1.52,-1.35,2.63),(0,0,1.15),88,1.025,(1.,.931,.858))
    card('Muslin',(1.74,-1.97,1.66),(0,0,.92),27,1.72,(.72,.814,1.))
    card('Glancing light',(.74,.92,2.46),(0,0,1.23),116,.71,(.889,.92,1.))
    card('Reflector',(-.5,-1.4,.165),(0,0,.52),8,.701,(.89,.86,.844))
    card('Backdrop',(-.52,.86,1.98),(0,2.4,1.16),65,2.,(.8,.846,1.))
    sc.view_settings.exposure=-.58
    sc.cycles.max_bounces=4
    sc.world.node_tree.nodes.get('Background').inputs[1].default_value=.061
    cam=sc.camera
    cam.data.dof.use_dof=False
    h=int(param('res',2300))
    path=(pr.WORK if 'draft' in args else pr.SHOW)/(param('out','Yuki-Clay')+'.png')
    still(sc,1,cam,round(h*.8),h,int(param('spp',36)),path)
if __name__=='__main__':proof()
