"""Photograph the four approved sculpts at the same physical scale.
Load two existing Blender projects per shot. No rescaling and no 2D layers.
The contents of the native scene files are never overwritten.
"""
import sys,math
from pathlib import Path
from mathutils import Vector as V,Quaternion
from random import Random
sys.path.insert(0,str(Path(__file__).resolve().parent))
from capture import bpy,load,mainbody,snap,activate,log,audit
from spec import *

def solid(col):
    return tuple((n/12.92 if n<=.04045 else ((n+.055)/1.055)**2.4)
                 for n in ((col>>k & 255)/255 for k in (16,8,0)))
def attach(sc,role,col):
    path=paths(role,'hero',ART if 'final' in args else DRAFT)
    with bpy.data.libraries.load(str(path),link=False) as (ref,local):
        local.collections=[n for n in ref.collections if n.endswith('Full dress')]
    assert len(local.collections)==1
    group=local.collections[0]
    assert len(group.all_objects)>700 and group.library is None and all(o.library is None for o in group.all_objects), (len(group.all_objects),group.library)
    player=bpy.data.objects.new(ROLES[role]+'   /   全装',None)
    col.objects.link(player)
    player.instance_type='COLLECTION';player.instance_collection=group
    log('Attached',path.name,len(group.all_objects),'objects')
    return player
def point_at(ob,eye,tgt):
    ob.location=V(eye)
    ob.rotation_euler=(V(tgt)-V(eye)).to_track_quat('-Z','Y').to_euler()
def box(col,name,eye,tgt,color,power,w,h):
    area=bpy.data.lights.new(name,'AREA')
    area.shape='RECTANGLE';area.energy=power;area.size=w;area.size_y=h
    area.color=solid(color)
    ob=bpy.data.objects.new(name,area)
    col.objects.link(ob)
    point_at(ob,eye,tgt)
    return ob
def lens(col,name,eye,tgt,focal,focus,fstop):
    lens=bpy.data.cameras.new(name)
    ob=bpy.data.objects.new(name,lens)
    col.objects.link(ob)
    point_at(ob,eye,tgt)
    lens.lens=focal;lens.sensor_width=36;lens.sensor_fit='HORIZONTAL'
    lens.clip_start=.06;lens.clip_end=227
    lens.dof.use_dof=fstop>0
    lens.dof.focus_distance=(V(eye)-V(focus)).length
    lens.dof.aperture_fstop=max(1.,fstop)
    lens.dof.aperture_blades=9
    ob['Shot']='encounter'
    ob['Aspect']=2
    return ob
def limit_preview(sc):
    if 'draft' in args:
        sc.render.use_simplify=True
        sc.render.simplify_subdivision_render=0
        sc.cycles.max_bounces=3
        sc.cycles.diffuse_bounces=1
        sc.cycles.glossy_bounces=2
def courtyard(sc,col,player):
    # Extend the cedar ridge to the left, beyond the solo portrait's original framing.
    grove=next(c for c in bpy.data.collections if c.name.startswith('80.4'))
    pines=bpy.data.objects.new('Valley   /   the far bank',None)
    col.objects.link(pines)
    pines.instance_type='COLLECTION';pines.instance_collection=grove
    pines.rotation_euler.z=.932
    pines.location=(-3.63,3.237,.015)
    other=pines.copy()
    col.objects.link(other)
    other.rotation_euler.z=-1.006
    other.location=(4.914,3.117,0.)
    # Clear the original foreground stones where the swordsman now stands.
    for o in sc.objects:
        if o.name.startswith('Pond   /   waterline'):o.scale.x*=2.91
        if o.type=='LIGHT' and o.data.type=='AREA' and o.name in ('Blue water','Face   /   honey','Maple fire','Low edge','Embers','Sword','Hem'):
            o.visible_glossy=False
        if o.name.startswith('Outcrop'):
            c=o.matrix_world@(sum((V(a) for a in o.bound_box),V())/8)
            if c.y<1.6 and c.x<0:o.hide_render=True
    # A low, irregular bank under the repeated pines, beyond the rain pools.
    rng=Random(115)
    stones=[o for o in sc.objects if o.name.startswith('Outcrop') and .469<o.dimensions.z<1.31 and o.dimensions.x<1.687 and not o.hide_render]
    assert stones
    for i in range(41):
        o=rng.choice(stones)
        mid=o.matrix_world@(sum((V(a) for a in o.bound_box),V())/8)
        loc=V((rng.uniform(-14.9,-4.8),rng.uniform(3.4,9.9),rng.uniform(-.35,-.054)))
        if i>=24:loc=V((rng.uniform(5.2,14.8),rng.uniform(1.44,7.72),rng.uniform(-.36,-.084)))
        if -6.61<loc.x<0 and loc.y>6.:continue
        d=o.copy();d.parent=None;col.objects.link(d)
        s=rng.uniform(1.17,2.47)
        d.scale*=s;d.location=loc-mid*s
    # Every ripple lies on the same flooded paving as the guardian.
    rng=Random(281)
    d=bpy.data.curves.new('Footfall   /   ripples','CURVE')
    d.dimensions='3D';d.bevel_depth=.0011;d.bevel_resolution=1
    rings=bpy.data.objects.new('Sakuya   /   入水',d);col.objects.link(rings)
    for k in ['silver ripple','bright ripple']:
        d.materials.append(next(m for m in bpy.data.materials if k in m.name))
    def ring(c,r,w,k):
        n=80 if r>.128 else 30
        line=d.splines.new('POLY');line.points.add(n-1)
        line.use_cyclic_u=True;line.material_index=k
        bias=rng.random()*math.tau
        for i,q in enumerate(line.points):
            theta=math.tau*i/n
            sine=math.sin
            v=r+w*.0028*(.41*sine(4*theta+bias)+.319*sine(12*theta)+.143*sine(27*theta+bias))
            q.co=(*(c+V((math.cos(theta),sine(theta),0))*v),1.)
            q.radius=w*(.73+.25*math.sin(3*theta+bias))*rng.uniform(.57,1.67)
    rot=player.rotation_euler.to_matrix()
    for q,w in [((-.423,-.624,.00061),1),((.579,.431,.00042),.64)]:
        foot=player.location+rot@V(q)
        for j,r in enumerate([.141,.169,.217,.298,.373]):
            for k in range(2):
                ring(foot,r+k*.0053,(1.416-.168*j)*w,1-k)
    for j in range(246):
        c=V((rng.uniform(-4.2,1.7),rng.uniform(-5.06,-1.13),.00032))
        ring(c,rng.uniform(.029,.117),rng.uniform(.261,.743),rng.choice([0,0,0,1]))
    # Keep the filament visible without burning out the puddles in this grazing view.
    for name in ['Fire   /   mulberry','Fire   /   wick']:
        m=bpy.data.materials.get(name)
        if not m:continue
        nodes=m.node_tree.nodes
        socket=nodes.get('Principled BSDF').inputs['Emission Strength']
        if socket.is_linked:continue
        rays=nodes.new('ShaderNodeLightPath')
        amount=nodes.new('ShaderNodeMapRange')
        amount.inputs['To Min'].default_value=socket.default_value
        amount.inputs['To Max'].default_value=.193*socket.default_value
        m.node_tree.links.new(rays.outputs['Is Glossy Ray'],amount.inputs[0])
        m.node_tree.links.new(amount.outputs[0],socket)
def scene(role):
    sc=load(role,'hero')
    audit(sc)
    sc.frame_set(1)
    boss=mainbody()
    col=bpy.data.collections.new('12    /    望月')
    sc.collection.children.link(col)
    you=attach(sc,'Sakuya',col)
    pos={'Akaki':(-2.396,-2.287,0.),'Tengu':(-2.533,-2.493,0.),'Raijin':(-2.156,-2.819,0.)}
    b=V(pos[role])
    you.location=b
    angle=math.atan2(b.x,-b.y)
    you.rotation_euler.z=math.pi+angle+.045
    boss.rotation_euler.z=angle+{'Tengu':.118,'Raijin':.286,'Akaki':.134}[role]
    if role=='Tengu':
        # The solo portrait looks past the fan. Turn only the head assembly so
        # that the beak and the eyes address the approaching swordsman.
        head=next(o for o in sc.objects if o.name.startswith('H01'))
        q=Quaternion((0,0,1),-.469)
        head.rotation_quaternion=q@head.rotation_quaternion
        # Dew was sampled in actor space. Rotate each bead on the mask with
        # its parent assembly, keeping the droplets on the pauldron still.
        drops=next(o for o in sc.objects if o.name.startswith('Rain   /   露珠'))
        verts=drops.data.vertices
        # Each k=8, h=5 drop uses two poles and four rings of eight vertices.
        assert len(verts)%34==0
        for i in range(0,len(verts),34):
            center=(verts[i].co+verts[i+33].co)*.5-head.location
            if (center.z>-.086 and center.length<.233) or (center.z>.083 and center.length<.318):
                for j in range(i,i+34):verts[j].co=head.location+q@(verts[j].co-head.location)
        drops.data.update()
    for obj in (you,boss):assert (V(obj.scale)-V((1,1,1))).length<1e-5
    box(col,'Kasumi',b+V((1.28,.91,2.37)),b+V((0,0,1.16)),0xa1d4ff,133,.4,1.37)
    box(col,'Embers',b+V((-1.31,.17,1.68)),b+V((0,0,1.13)),0xff9e54,76,.345,1.1)
    box(col,'Moon',b+V((-.36,-1.96,2.76)),b+V((0,0,1.14)),0xc4d9ff,108,1.27,1.41)
    box(col,'Sword',b+V((1.85,-.91,.614)),b+V((.34,0,.731)),0x8aacff,21,.17,1.08)
    # The shared level surface is at z = 0 for both characters.
    angles={
      'Akaki':((.373,-7.768,1.061),(-1.397,-.694,.946),42.51,(0,-.3,1.53),6.83),
      'Tengu':((-.125,-8.068,1.223),(-1.336,-.711,.936),37.37,(0,-.21,1.63),6.83),
      'Raijin':((.133,-8.117,.932),(-1.386,-.811,1.037),39.61,(0,-.41,1.73),6.83)}
    cam=lens(col,'Versus   /   '+role,*angles[role])
    fill=box(col,'Twilight',(-.732,-2.892,2.622),(0,0,1.461),0xd9deff,52 if role=='Akaki' else 17,1.927,1.237)
    fill.visible_glossy=False
    courtyard(sc,col,you)
    limit_preview(sc)
    bpy.context.view_layer.update()
    line=-b.normalized();right=V((line.y,-line.x,0))
    eye=b-line*1.453+right*(1.317 if role=='Raijin' else 1.228)+V((0,0,1.519))
    focus={'Akaki':1.286,'Raijin':1.337,'Tengu':1.189}[role]
    angle={'Akaki':33.63,'Raijin':30.3,'Tengu':29.71}[role]
    at=V((0,0,focus))-right*.616
    close=lens(col,'Gaze   /   '+role,eye,at,angle,(0,0,1.66),8.1)
    return sc,{'Encounter':cam,'Gaze':close}
def frame(role):
    sc,cams=scene(role)
    width=int(param('res',1056 if 'draft' in args else 3200))
    samples=int(param('spp',6 if 'draft' in args else 64))
    for label in param('shots','Encounter,Gaze').split(','):
        out=dst(role,param('plate','')+label)
        if 'draft' in args:out=WORK/'proof'/role/out.name
        if 'bare' not in args:snap(sc,cams[label],1,width,width//2,samples,out)
        log('Ready',role,out)
if __name__=='__main__':
    for name in param('role','Akaki,Tengu,Raijin').split(','):frame(name)
