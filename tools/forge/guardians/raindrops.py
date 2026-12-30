"""Clinging beads of water on the top-facing parts of the metalwork.
Drops are sampled on evaluated meshes, never on a two-dimensional overlay."""
from finish import *
def cling():
    if studio or relics or 'dry' in args or fast:return
    random=np.random.default_rng(395)
    clear=mat('Water   /   beads',0xa7bed0,.118,.231,ior=1.336,coating=.672,spec=.57)
    put(clear,'Transmission Weight',.728)
    bead=Batch('Rain   /   露珠',c10,clear,CONTROL)
    deps=bpy.context.evaluated_depsgraph_get()
    for o in list(sc.objects):
        if o.type!='MESH' or o.hide_render or not o.data.materials:continue
        if not o.users_collection:continue
        m=o.data.materials[0]
        if not m:continue
        is_deva=role=='Raijin' and o.name.startswith(('Arita','Raijin   /   狮颊','Hand   /   手'))
        if 'skin' in m.name.lower() and not is_deva:continue
        if not (is_deva or m.metallic>.345 or o.name.startswith(('Kurokabuto','Menpō','Kasa','Kitsune','Hana','Mabizashi'))):continue
        if len(o.data.vertices)<232:continue
        geo=o.evaluated_get(deps);mesh0=geo.data
        tf=np.array(geo.matrix_world)
        N=len(mesh0.polygons)
        if not N:continue
        area=np.empty(N,dtype='f');mesh0.polygons.foreach_get('area',area)
        A=area.sum()*1e6
        if A<285:continue
        n=min(4586 if is_deva else 315,round(A/(503 if is_deva else 690)))
        take=random.choice(N,size=n,p=area.astype('d')/area.astype('d').sum())
        for f in take:
            poly=mesh0.polygons[int(f)]
            v=poly.vertices
            if len(v)>6:continue
            normal=unit(V(tf[:3,:3]@np.array(poly.normal)))
            if normal.z<-.42 or random.random()>.41+.619*normal.z:continue
            pt=poly.center.lerp(mesh0.vertices[int(random.choice(v))].co,random.uniform(.02,.748))
            center=(geo.matrix_world@pt)*1000.
            r=.34+1.61*random.random()**3.52
            M=align(normal)
            bead.bead(center+normal*r*.159,(r,r*(1.3-.36*normal.z),.84*r),M=M,k=8,h=5)
    bead.finish()
    phase('Rain beads',len(bead.ps)//34)
