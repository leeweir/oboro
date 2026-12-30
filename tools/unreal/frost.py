"""Import the frost bride and create the nine native UE surface graphs in their own folder.
OBORO_FROST=motion imports only the animation library. shaders only updates the materials.
"""
import os,json
from pathlib import Path
import unreal as ue

ROOT=Path(os.environ['OBORO_PROJECT'])
WORK=ROOT/'Intermediate/Frost'
mode=os.environ.get('OBORO_FROST','all')
pack='/Game/Oboro/Frost'
tools=ue.AssetToolsHelpers.get_asset_tools()
lib=ue.EditorAssetLibrary
ed=ue.MaterialEditingLibrary
lib.make_directory(pack)
def setup(obj,**values):
    for k,v in values.items():obj.set_editor_property(k,v)
    return obj
def save(asset):
    if not lib.save_loaded_asset(asset,False):raise IOError(asset.get_path_name())
def cloth_texture(name,source):
    key=pack+'/'+name
    if lib.does_asset_exist(key):return lib.load_asset(key)
    task=setup(ue.AssetImportTask(),automated=True,replace_existing=True,save=False,
               destination_name=name,filename=str(WORK/source),destination_path=pack,factory=ue.TextureFactory())
    tools.import_asset_tasks([task])
    result=lib.load_asset(task.get_editor_property('imported_object_paths')[0])
    if result.get_name()!=name:
        if not lib.rename_loaded_asset(result,key):raise IOError(name)
        result=lib.load_asset(key)
    setup(result,compression_settings=ue.TextureCompressionSettings.TC_MASKS,srgb=False)
    save(result)
    return result

def material(part,textures):
    label='M_Frost_'+part
    key=pack+'/'+label
    if lib.does_asset_exist(key):
        asset=lib.load_asset(key);ed.delete_all_material_expressions(asset)
    else:asset=tools.create_asset(label,pack,ue.Material,ue.MaterialFactoryNew())
    setup(asset,two_sided=True,blend_mode=ue.BlendMode.BLEND_MASKED,
        shading_model=ue.MaterialShadingModel.MSM_DEFAULT_LIT,used_with_skeletal_mesh=True)
    rows={}
    def node(kind,x=-1890,**kw):
        y=rows.get(x,-1152)
        rows[x]=y+(373 if kind=='Custom' else 245)
        return setup(ed.create_material_expression(asset,getattr(ue,'MaterialExpression'+kind),x,y),**kw)
    def scalar(name,val=0):return node('ScalarParameter',parameter_name=name,default_value=float(val))
    def code(title,hlsl,inputs,size=3,x=-1060):
        expr=node('Custom',x,description=title,code=hlsl,
            output_type=getattr(ue.CustomMaterialOutputType,'CMOT_FLOAT'+str(size)),
            inputs=[setup(ue.CustomInput(),input_name=k) for k in inputs])
        for k,v in inputs.items():
            if not ed.connect_material_expressions(v,'',expr,k):raise RuntimeError(k)
        return expr
    def plug(prop,val):
        if not ed.connect_material_property(val,'',getattr(ue.MaterialProperty,'MP_'+prop)):raise RuntimeError(label+prop)
    # GGX metal, roughness, ambient, blue edge. Vertex factory exposes normalized colour bytes.
    metal,rough,ambient,rim={
        'Skin':(0,.51,.31,.051),'Eyes':(.04,.21,.47,.14),'Porcelain':(.04,.272,.211,.126),
        'Silver':(.78,.292,.14,.34),'Damask':(.035,.529,.161,.289),'Obi':(.092,.434,.169,.114),
        'Tress':(.103,.371,.193,.347),'Glacier':(.236,.202,.326,.76),'Rime':(.15,.168,.864,.918)
    }[part]
    pp={'Dye':node('VertexColor')}
    pigment="""
float3 rgb=saturate(Dye.rgb);
float3 c=lerp(rgb/12.92,pow((rgb+.055)/1.055,2.4),step(.04045,rgb));
"""
    if part in ('Damask','Obi'):
        uv=node('TextureCoordinate',u_tiling=1.03,v_tiling=1.193)
        lace=node('TextureSample',-1520,texture=textures[part],sampler_type=ue.MaterialSamplerType.SAMPLERTYPE_MASKS)
        if not ed.connect_material_expressions(uv,'',lace,'UVs'):raise RuntimeError('Cut UV')
        pp.update(Weft=lace,Cut=uv)
        pigment+="""
float w=Weft.r;
float yarn=sin(Cut.x*223.)*cos(Cut.y*166.);
float fade=1.-smoothstep(.0008,.013,length(fwidth(Cut.xy)));
c*=.903+.251*w-.144*sin(w*5.3)+.025*yarn*fade;
"""
        plug('NORMAL',code('Jacquard relief',"""
float z=Weft.r;
float2 st=Cut.xy;
float2 dU=ddx(st),dV=ddy(st);
float det=dU.x*dV.y-dU.y*dV.x;
float2 slope=float2(ddx(z)*dV.y-ddy(z)*dU.y,ddy(z)*dU.x-ddx(z)*dV.x);
float2 relief=clamp(slope*sign(det)*.0022/max(abs(det),.000001),-.36,.36);
return normalize(float3(-relief,1.));
""",{'Weft':lace,'Cut':uv}))
    if part=='Tress':
        pp['Comb']=node('TextureCoordinate')
        pigment+="""
float a=Comb.x*434.+1.8*sin(7.*Comb.y+Comb.x*27.);
float t=1.-smoothstep(.3,4.7,fwidth(a));
c*=float3(.88,.947,1.08)*(.932+t*(.132*cos(a)+.097*cos(2.46*a)));
"""
    if part=='Skin':pigment+='c*=float3(1.052,1.078,1.15);\n'
    if part=='Glacier':
        pp['Facet']=node('TextureCoordinate')
        pigment+="""
float2 uv=Facet.xy;
float s=sin(dot(uv,float2(5.2,6.4))+.47*cos(dot(uv,float2(11.1,-8.7))));
float t=dot(uv,float2(-4.6,10.3))+.361*sin(uv.x*8.)+.38*abs(sin(uv.y*16.));
float dt=max(.022,.62*fwidth(t));
float vein=(1.-smoothstep(dt,dt+.068,abs(sin(t))))*(1.-smoothstep(.048,.39,dt));
float gleam=.5+.5*cos(uv.x*58.+12.*uv.y+.69*s);
c*=float3(.63,.901,1.17)*(.89+.156*s+.15*gleam);
c+=float3(.141,.235,.279)*vein*(.64+.36*s);
"""
    base=code('Frostbride / '+part,pigment+'return c;',pp)
    plug('BASE_COLOR',base)
    plug('METALLIC',node('Constant',-422,r=float(metal)))
    plug('ROUGHNESS',node('Constant',-422,r=float(rough)))
    edge=code('Last snow',"""
float3 p=Point*0.01;
float w=.081*sin(p.x*22.+cos(p.y*15.))+.056*cos(52.*p.z+p.x*81.)+.023*sin(dot(p,float3(19.,75.,-141.)));
return 2.93-3.35*Progress-p.z+w;
""",{'Point':node('WorldPosition'),'Progress':scalar('Ash')},1,-820)
    plug('OPACITY_MASK',code('Melt line','return step(0.,H);',{'H':edge},1,-414))
    fx='''float3 n=normalize(Norm);
float rim=pow(saturate(1.-abs(dot(normalize(Ray),n))),2.72);
float3 sky=float3(.55,.738,1.);
float up=saturate(n.z*.65+.73);
float3 c=Body.rgb*sky*(.68+.41*up)*Fill;
c+=float3(.226,.641,1.22)*rim*Edge*(.41+.59*up);
'''
    if part in ('Rime','Glacier'):
        fx+='c+=(.17+2.2*Focus+.38*Winter)*float3(.041,.331,.69)*(.246+rim+Body.g);\n'
    if part=='Glacier':
        fx+="""
float3 reflected=reflect(-normalize(Ray),n);
float window=pow(saturate(dot(reflected,normalize(float3(.37,-.64,.73)))),8.);
float haze=smoothstep(-.79,.6,reflected.z);
c+=float3(.039,.109,.168)*haze+float3(.474,.791,.948)*window;
"""
    if part=='Eyes':fx+='c+=float3(.012,.12,.165)*Focus;\n'
    if part=='Skin':fx+='c+=Body.rgb*float3(.105,.067,.071);\n'
    fx+="""
float3 delta=(Point.xyz-Contact.xyz)*float3(.019,.019,.014);
float burn=exp(-dot(delta,delta)*.69);
return c+Hit.rgb*(.063+.81*burn+.17*rim)+float3(.534,2.01,4.9)*(1.-smoothstep(0.,.108,H));"""
    plug('EMISSIVE_COLOR',code('Winter rim and shatter',fx,{
        'Body':base,'Ray':node('CameraVectorWS'),'Norm':node('PixelNormalWS'),
        'Edge':scalar('Rim',rim),'Fill':scalar('Fill',ambient),'Winter':scalar('Winter'),
        'Focus':scalar('Focus'),'H':edge,'Point':node('WorldPosition'),
        'Contact':node('VectorParameter',parameter_name='ImpactPoint',default_value=ue.LinearColor(0,0,0,1)),
        'Hit':node('VectorParameter',parameter_name='Hit',default_value=ue.LinearColor(0,0,0,1))},3,-321))
    ed.recompile_material(asset)
    save(asset)
    ue.log('OBORO FROST material '+part)

if mode in ('all','shaders'):
    sheets={'Damask':cloth_texture('T_Plum','Plum damask.png'),'Obi':cloth_texture('T_Asanoha','Asanoha.png')}
    for part in json.loads((WORK/'surface.json').read_text()):material(part,sheets)
if mode!='shaders':
    data=ue.OboroFrost.bake_frost(mode=='motion')
    if not data:raise RuntimeError('Failed to build native frost data')
    if not lib.save_directory(pack,only_if_is_dirty=True,recursive=True):raise RuntimeError('Failed to save '+pack)
    body=data.get_editor_property('body')
    dances=data.get_editor_property('dances')
    ue.log('OBORO FROST READY %s | %d takes | %d slots'%(body.get_path_name(),len(dances),len(body.get_editor_property('materials'))))
    for k,dance in dances.items():
        if dance.get_play_length()<=0:raise ValueError(str(k))
