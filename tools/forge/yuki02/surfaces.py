from studio import *
materials={}
def node(m,typ,a,b,name=''):
    v=m.node_tree.nodes.new(typ)
    v.location=(a,b)
    if name:v.label=name
    return v
def wire(m,out,inp):
    if isinstance(out,bpy.types.NodeSocket):m.node_tree.links.new(out,inp)
    else:inp.default_value=out
    return inp
def bs(m):return m.node_tree.nodes.get("Principled BSDF")
def put(m,key,value):
    b=bs(m)
    if key in b.inputs:wire(m,value,b.inputs[key])
    return m
def tintnode(m,name='Tint',x=-640,y=120):
    nd=node(m,'ShaderNodeVertexColor',x,y,name);nd.layer_name=name
    return nd.outputs[0]
def mathnode(m,what,a,b,x=-400,y=0):
    k=node(m,'ShaderNodeMath',x,y);k.operation=what
    wire(m,a,k.inputs[0]);wire(m,b,k.inputs[1])
    return k.outputs[0]
def mixers(m,a,b,fac,x=-225,y=350,blend='MIX'):
    k=node(m,'ShaderNodeMixRGB',x,y);k.blend_type=blend
    wire(m,fac,k.inputs[0]);wire(m,a,k.inputs[1]);wire(m,b,k.inputs[2])
    return k.outputs[0]
def texcoord(m,kind='Object',x=-1280,y=70):
    return node(m,'ShaderNodeTexCoord',x,y).outputs[kind]
def noise(m,scale,detail=3,*,coord=None,rough=.55,x=-890,y=0,distort=0):
    nd=node(m,'ShaderNodeTexNoise',x,y)
    if coord is None:coord=texcoord(m,x=x-222,y=y)
    wire(m,coord,nd.inputs['Vector'])
    nd.inputs['Scale'].default_value=scale
    nd.inputs['Detail'].default_value=detail
    nd.inputs['Roughness'].default_value=rough
    nd.inputs['Distortion'].default_value=distort
    return nd.outputs[0]
def remap(m,socket,stops,x=-550,y=0,colors=True):
    k=node(m,'ShaderNodeValToRGB',x,y)
    r=k.color_ramp
    for i,(s,c) in enumerate(stops):
        e=r.elements[i] if i<2 else r.elements.new(s)
        e.position=s;e.color=rgba(c) if colors else (c,c,c,1)
    wire(m,socket,k.inputs[0]);return k.outputs[0]
def relief(m,height,strength=.2,mm=.13,x=-220,y=-290,normal=None):
    nd=node(m,'ShaderNodeBump',x,y)
    wire(m,height,nd.inputs['Height']);nd.inputs['Strength'].default_value=strength;nd.inputs['Distance'].default_value=mm*.001
    if normal:wire(m,normal,nd.inputs['Normal'])
    put(m,'Normal',nd.outputs[0])
    return nd.outputs[0]
def paint(m):put(m,'Base Color',tintnode(m));return m
def mat(name,col,rough=.46,metal=0,*,coating=0,sheen=0,sss=0,glow=0,emcolor=None,bump=0,spec=.42,ior=1.47,vert=False):
    if name in materials:return materials[name]
    m=materials[name]=bpy.data.materials.new(name)
    if bpy.app.version<(5,0,0):m.use_nodes=True
    m.diffuse_color=rgba(col);m.roughness=rough;m.metallic=metal
    b=bs(m);b.location=(180,200);m.node_tree.nodes.get('Material Output').location=(570,165)
    put(m,"Base Color",rgba(col));put(m,"Metallic",metal);put(m,"Roughness",rough);put(m,"Specular IOR Level",spec);put(m,"IOR",ior)
    if coating:put(m,'Coat Weight',coating);put(m,'Coat Roughness',rough*.6)
    if sheen:put(m,'Sheen Weight',sheen);put(m,'Sheen Roughness',.44)
    if glow:put(m,'Emission Color',rgba(emcolor or col));put(m,'Emission Strength',glow)
    if vert:paint(m)
    if sss:
        put(m,'Subsurface Weight',sss);put(m,'Subsurface Radius',(1,.51,.34));put(m,'Subsurface Scale',.0018)
    if bump:relief(m,noise(m,1550,2,x=-720,y=-285),bump,.13)
    return m
clay=mat('Biscuit   |   plaster',0xd7c7ba,.55)
