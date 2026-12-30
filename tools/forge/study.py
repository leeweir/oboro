"""Arrange three neutral, equally scaled views plus the actual weapon meshes.
Operate only on Blender's in-memory copy. Never save over animation data.
"""
import math
import bpy
from mathutils import Matrix, Quaternion, Vector

def bounds(parts, transform):
    low=[math.inf]*3
    high=[-math.inf]*3
    for part in parts:
        to_sheet=transform@part.matrix_world
        for point in part.bound_box:
            for i,v in enumerate(to_sheet@Vector(point)):
                low[i]=min(low[i],v)
                high[i]=max(high[i],v)
    return low,high

def neutral(key,rig):
    if key not in ('Tengu','Yuki','Raijin'):
        raise ValueError('Study sheets are set up for the three new lords')
    joints={obj.name.split(' / ')[-1]:obj for obj in [rig,*rig.children_recursive] if obj.type=='EMPTY'}
    # Rest axes in these rigs are -Z down the limb and +Y forward.
    for ob in joints.values():
        ob.animation_data_clear()
        ob.rotation_mode='QUATERNION'
        ob.rotation_quaternion=Quaternion()
    rig.location=(0,0,0)
    for side,sign in [('L',-1),('R',1)]:
        rotation=lambda degrees:Quaternion((0,-1,0),math.radians(sign*degrees))
        joints['Thigh.'+side].rotation_quaternion=rotation(5)
        joints['Foot.'+side].rotation_quaternion=rotation(-5)
        joints['Arm.'+side].rotation_quaternion=rotation(36)
        joints['Forearm.'+side].rotation_quaternion=Quaternion((1,0,0),.1)
    # Keep the ribbon behind the shoulder instead of crossing the forearm.
    joints['Scarf1'].rotation_quaternion=Quaternion((0,-1,0),1.49)
    joints['Sword'].rotation_quaternion=Quaternion((0,0,1),-math.pi*.5)
    joints['Hand.L'].rotation_quaternion=Quaternion((0,0,1),math.pi*.5)
    bpy.context.view_layer.update()
    gear={p for name in ('Aureole','Sword','Hand.L') for p in joints[name].children_recursive}
    # Hands share the grip pivot with the weapon, but stay on the body.
    gloves={p for p in gear if p.name.startswith('Yugake')}
    assert {p.parent for p in gloves}=={joints['Sword'],joints['Hand.L']}
    gear-=gloves
    body=[p for p in rig.children_recursive if p.type=='MESH' and p not in gear]
    assert body
    z=min((p.matrix_world@v.co).z for p in body for v in p.data.vertices)
    width,height=7.74,2.8
    groups=[]
    for i,x in enumerate((2.76,1.17,-.42)):
        mat=Matrix.Translation((x,0,-z))@Matrix.Rotation(i*math.pi*.5,4,'Z')
        groups.append((x,mat,body))
    # All weapons retain their original unit scale. Use the local grip as
    # the origin, so the sheets are independent of the animation frame.
    slots={'Tengu':[(-1.99,.015),(-2.98,.72)],
           'Yuki':[(-2.55,.018),(-2.55,1.628)],
           'Raijin':[(-2.09,.38),(-3.02,.38)]}
    for name,(x,bottom) in zip(('Sword','Hand.L'),slots[key]):
        pivot=joints[name]
        items=[p for p in pivot.children_recursive if p.type=='MESH' and p in gear]
        assert items
        upright=Matrix.Rotation(-math.pi*.5,4,'Y')@Matrix.Scale(rig.scale.x,4)@pivot.matrix_world.inverted()
        lo,hi=bounds(items,upright)
        mat=Matrix.Translation((x-(lo[0]+hi[0])/2,0,bottom-lo[2]))@upright
        groups.append((x,mat,items))
    boxes=[]
    for x,mat,items in groups:
        lo,hi=bounds(items,mat)
        assert lo[0]>-width*.5 and hi[0]<width*.5 and lo[2]>-.2 and hi[2]<height+.2,(key,x,lo,hi)
        for a,b in boxes:
            assert hi[0]<a[0] or lo[0]>b[0] or hi[2]<a[2] or lo[2]>b[2],(key,x,'overlap',lo,hi,a,b)
        boxes.append((lo,hi))
    # One softbox pair per region, shared by both weapons.
    return width,height,groups,[2.76,1.17,-.42,-2.55]
