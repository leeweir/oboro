"""One orthographic studio, four natural stances on a shared floor."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from encounter import solid,bpy,load,mainbody,audit,lens,box,snap,V,limit_preview,log
from spec import *

POSITIONS={'Sakuya':-2.377,'Tengu':-1.205,'Akaki':.153,'Raijin':1.938}
def add(sc,name,group):
    path=paths(name,'studio',ART if 'final' in args else DRAFT)
    with bpy.data.libraries.load(str(path),link=False) as (source,target):
        target.collections=[n for n in source.collections if n[:2].isdigit() and n[2:3]==' ' and int(n[:2])<=10]
    person=bpy.data.collections.new(ROLES[name])
    for part in target.collections:person.children.link(part)
    assert person.library is None
    count=len(person.all_objects)
    assert count>500 and all(o.library is None for o in person.all_objects)
    root=next(o for o in person.all_objects if o.get('Turntable'))
    inst=bpy.data.objects.new(name,None)
    group.objects.link(inst)
    inst.instance_type='COLLECTION';inst.instance_collection=person
    inst.location.x=POSITIONS[name]
    assert (V(inst.scale)-V((1,1,1))).length<1e-6
    log('Actor',path.name,count,'parts',POSITIONS[name])
    return root

def cyc(sc,col):
    # Broad seamless, with an analytic tangent where it leaves the floor.
    backdrop=next(o for o in sc.objects if o.name=='Canvas')
    backdrop.hide_render=True
    mat=backdrop.data.materials[0].copy()
    mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(*solid(0x525962),1.)
    yz=[(-12,0),(-3,0),(0,0),(.951,0)]
    for i in range(121):
        angle=math.pi*i/240
        yz.append((1.512+2.39*math.sin(angle),2.39*(1-math.cos(angle))))
    yz.extend([(3.902,3.12),(3.902,8.11)])
    coords=[(x,y,z-.0004) for y,z in yz for x in (-13.,13.)]
    mesh=bpy.data.meshes.new('Backdrop   /   同尺')
    mesh.from_pydata(coords,[],[(i,i+1,i+3,i+2) for i in range(0,len(coords)-2,2)])
    for p in mesh.polygons:p.use_smooth=True
    mesh.materials.append(mat)
    col.objects.link(bpy.data.objects.new(mesh.name,mesh))
def setup():
    sc=load('Sakuya','studio')
    audit(sc)
    local=mainbody()
    local.location.x=POSITIONS['Sakuya']
    group=bpy.data.collections.new('12   /   四相')
    sc.collection.children.link(group)
    roots=[local]+[add(sc,n,group) for n in ('Tengu','Akaki','Raijin')]
    for ob in sc.objects:
        if ob.type=='LIGHT':ob.hide_render=True
    cyc(sc,group)
    cam=lens(group,'Four   /   同尺',(0.,-20.,2.74),(0,0,1.129),50.,(0,0,1.177),0)
    cam.data.type='ORTHO';cam.data.ortho_scale=6.19
    cam['Aspect']=2.25
    cam.data.dof.use_dof=False
    sc.camera=cam
    sc.view_settings.exposure=-.663
    box(group,'Large key',(-2.182,-4.677,4.44),(0,0,1.04),0xffead5,621,5.35,1.946)
    box(group,'Cool wash',(3.184,-3.651,2.019),(1.31,0,1.083),0xc1d8ff,263,3.28,2.103)
    box(group,'Shoulders',(.711,1.567,3.274),(.129,-.225,1.554),0xd2dfff,521,6.978,.96)
    for i in (-1,1):
        box(group,'Separation',(i*3.757,1.111,1.954),(i*2,0,1.021),0xffdab2 if i<0 else 0xc2ddff,156,.487,2.344)
        box(group,'Low bounce',(i*1.631,-1.813,.291),(i*1.721,-.27,.9),0xfff3ea,39,2.291,.619)
    box(group,'Horizon',(-.17,1.318,2.19),(0,3.943,1.411),0xfff3ee,616,6.616,2.991)
    box(group,'Silk',(0,-2.928,1.491),(0,0,1.767),0xffedde,61,5.3,.622)
    limit_preview(sc)
    bpy.context.view_layer.update()
    return sc,cam,roots
def run():
    sc,cam,roots=setup()
    w=int(param('res',1368 if 'draft' in args else 4824))
    h=round(w/cam['Aspect']/2)*2
    spp=int(param('spp',6 if 'draft' in args else 48))
    for side in param('sides','Front,Back').split(','):
        index=CARDINALS[side]
        dest,base=(WORK,param('out','Scale')) if 'draft' in args else (SHOW,'Scale')
        filename=dest/(base+'-'+side+'.png')
        sc.frame_set(index)
        for r in roots:
            assert abs(r.rotation_euler.z+math.tau*(index-1)/FRAMES)<1e-5,(r.name,r.rotation_euler.z)
        if 'bare' not in args:snap(sc,cam,index,w,h,spp,filename)
if __name__=='__main__':run()
