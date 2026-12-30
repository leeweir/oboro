"""Native UE battle materials and skeletal assets for the four new combatants.
Run after armory/bind.py, with OBORO_GUARDIANS=shaders for surface-only changes.
"""
import os,json
from pathlib import Path
import unreal as ue

ROOT=Path(os.environ['OBORO_PROJECT'])
WORK=ROOT/'Intermediate/Guardians'
mode=os.environ.get('OBORO_GUARDIANS','all')
pack='/Game/Oboro/Guardians'
tools=ue.AssetToolsHelpers.get_asset_tools()
lib=ue.EditorAssetLibrary
ed=ue.MaterialEditingLibrary
lib.make_directory(pack)
def setup(obj,**values):
    for k,v in values.items():obj.set_editor_property(k,v)
    return obj
def save(asset):
    if not lib.save_loaded_asset(asset,False):raise IOError(asset.get_path_name())

def material(part):
    label='M_Ward_'+part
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

    metal,rough,fill,rim={
        'Patina':(.077,.509,.326,.097),'Skin':(.065,.417,.323,.129),'Light':(.145,.206,.49,.082),'Tress':(.116,.353,.273,.306),
        'Wing':(.374,.358,.371,.226),'Jade':(.187,.184,.49,.283),'Silk':(.031,.587,.282,.175),
        'Banner':(.085,.537,.263,.149),'Edge':(.81,.221,.176,.329),'Lacquer':(.436,.319,.232,.165),
        'Metal':(.816,.314,.232,.192)
    }[part]
    vertex=node('VertexColor')
    uv=node('TextureCoordinate')
    pp={'Dye':vertex,'Cut':uv}
    pigment="""
float3 rgb=saturate(Dye.rgb);
float3 c=lerp(rgb/12.92,pow((rgb+.055)/1.055,2.4),step(.04045,rgb));
float2 st=Cut.xy;
float lod=1.-smoothstep(.0014,.019,length(fwidth(st)));
"""
    if part in ('Silk','Banner'):
        pigment+="""
float thread=sin(st.x*613.+.96*cos(st.y*32.))*cos(st.y*443.);
float lattice=cos(st.x*63.+st.y*47.)*cos(st.y*47.-st.x*63.);
c*=1.044+lod*(.103*thread+.046*lattice);
"""
    if part=='Banner':
        pigment+="""
// Eight-petal mon taken from the fabric coordinates of the actual standard.
float2 uv=float2(st.x,1.-st.y);
float r=length(uv);
float a=abs(frac((atan2(uv.y,uv.x+.000001)+2.513274)*1.2732395+.5)-.5)*.785398;
float2 d=float2(cos(a),sin(a))*r;
float width=min(.245,sqrt(saturate(1.-pow(saturate(d.x),5.)))*.298)*smoothstep(.035,.704,d.x);
float px=max(.001,.63*fwidth(r));
float mon=max(1.-smoothstep(.081-px,.081+px,r),
    (1.-smoothstep(width-px,width+px,d.y))*smoothstep(.11,.135,d.x)*(1.-smoothstep(.99,1.,d.x)));
float wear=.65+.19*sin(78.*d.x+sin(d.y*52.))+.11*cos(d.y*132.-d.x*71.);
c=lerp(c,float3(.439,.189,.046),saturate(mon*wear));
"""
    if part in ('Tress','Wing'):
        pigment+="""
float flow=st.x*362.+3.*sin(st.y*7.+st.x*21.);
float aa=1.-smoothstep(.27,4.1,fwidth(flow));
c*=float3(.91,.96,1.094)*(1.06+aa*(.172*cos(flow)+.087*sin(flow*2.37)));
"""
    if part=='Patina':
        pigment+="""
float n=sin(st.x*94.+st.y*41.)*.51+cos(st.y*79.-st.x*98.)*.29+sin(st.y*179.+st.x*177.)*.20;
float field=abs(cos(st.x*138.814+.47*n)+cos(st.y*145.898));
float ink=1.-smoothstep(.024,.151,min(field,abs(field-.33)*1.71));
float cloud=sin(st.x*23.+cos(st.y*16.)+.11*n)*sin(st.y*29.+st.x*9.);
c*=float3(1.06,.917,.998)*(.98+.172*cloud+.084*n*lod);
c=lerp(c,float3(.383,.249,.105),lod*ink*(.047+.083*cloud*cloud));
"""
        plug('NORMAL',code('Weathered stone',"""
float2 st=Cut.xy;
float grain=cos(st.x*618.+sin(st.y*253.))*sin(st.y*683.-st.x*33.);
float lod=1.-smoothstep(.0012,.0076,length(fwidth(st)));
return normalize(float3(.11*grain*lod,.094*lod*cos(st.y*562.+st.x*323.),1.));
""",{'Cut':uv}))
    if part in ('Metal','Lacquer','Edge'):
        pigment+="""
float forge=st.y*183.+sin(st.x*13.73+st.y*26.7)*1.6;
c*=1.082+.06*lod*sin(forge);
"""
    if part=='Skin':pigment+='c*=float3(1.051,1.044,1.062);\n'
    base=code('Maki-e / '+part,pigment+'return c;',pp)
    plug('BASE_COLOR',base)
    plug('METALLIC',node('Constant',-422,r=float(metal)))
    # Preserve the authored roughness on each stud, enamel rim and silk fold.
    wet='return clamp(.73*Dry+.27*%.3f-.029,.151,.71);'%rough
    if part=='Patina':wet='return .339+.412*Dry;'
    alpha=node('Custom',-1328,description='Rain film',code=wet,
        output_type=ue.CustomMaterialOutputType.CMOT_FLOAT1,inputs=[setup(ue.CustomInput(),input_name='Dry')])
    if not ed.connect_material_expressions(vertex,'A',alpha,'Dry'):raise RuntimeError('Roughness channel')
    plug('ROUGHNESS',alpha)
    edge=code('Wind-borne ash',"""
float3 p=Point*0.01;
float w=.077*sin(p.x*22.+cos(p.y*15.))+.056*cos(52.*p.z+p.x*81.)+.024*sin(dot(p,float3(19.,75.,-141.)));
return Progress<.0001 ? 8. : 3.48-3.92*Progress-p.z+w;
""",{'Point':node('WorldPosition'),'Progress':scalar('Ash')},1,-820)
    plug('OPACITY_MASK',code('Dissolve','return step(0.,H);',{'H':edge},1,-414))
    fx="""float3 n=normalize(Norm);
float3 v=normalize(Ray);
float rim=pow(saturate(1.-abs(dot(v,n))),2.85);
float up=saturate(n.z*.65+.73);
float3 sky=lerp(float3(.57,.745,1.02),Aura.rgb,.24*Focus);
float3 c=Body.rgb*sky*(.77+.31*up)*Fill;
c+=sky*rim*Edge*(.39+.61*up);
"""
    if part in ('Metal','Edge','Lacquer','Jade'):
        fx+="""
float3 r=reflect(-v,n);
float stripe=pow(saturate(dot(r,normalize(float3(.37,-.64,.73)))),14.);
float horizon=smoothstep(-.3,.84,r.z);
c+=lerp(sky,Body.rgb,.56)*(.071*horizon+.239*stripe);
"""
    if part=='Light':fx+='c+=Body.rgb*(2.51+3.87*Focus)+Aura.rgb*.16;\n'
    if part=='Edge':fx+='c+=Aura.rgb*(.052+Focus*.87)*(.42+Body.r+rim);\n'
    if part=='Metal':fx+='c+=Body.rgb*float3(.116,.089,.061)+Aura.rgb*.046*Focus;\n'
    if part=='Jade':fx+='c+=(.311+Focus*1.831)*float3(.061,.689,.411)*(.261+rim+Body.g);\n'
    if part=='Tress':fx+='c+=Body.rgb*float3(.079,.065,.057);\n'
    if part=='Silk':fx+='c+=Body.rgb*float3(.207,.097,.115);\n'
    if part=='Wing':fx+='c+=float3(.019,.106,.182)*rim*(.61+Focus)+Body.rgb*.128;\n'
    fx+="""
float3 delta=(Point.xyz-Contact.xyz)*float3(.019,.019,.014);
float burn=exp(-dot(delta,delta)*.69);
return c+Hit.rgb*(.071+.81*burn+.164*rim)+Aura.rgb*3.17*(1.-smoothstep(0.,.116,H));"""
    plug('EMISSIVE_COLOR',code('Rain rim and impact',fx,{
        'Body':base,'Ray':node('CameraVectorWS'),'Norm':node('PixelNormalWS'),
        'Edge':scalar('Rim',rim),'Fill':scalar('Fill',fill),
        'Focus':scalar('Focus'),'H':edge,'Point':node('WorldPosition'),
        'Contact':node('VectorParameter',parameter_name='ImpactPoint',default_value=ue.LinearColor(0,0,0,1)),
        'Aura':node('VectorParameter',parameter_name='Aura',default_value=ue.LinearColor(.41,.689,1,1)),
        'Hit':node('VectorParameter',parameter_name='Hit',default_value=ue.LinearColor(0,0,0,1))},3,-321))
    ed.recompile_material(asset)
    save(asset)
    ue.log('OBORO GUARDIAN material '+part)

names=('Sakuya','Akaki','Tengu','Raijin')
if mode in ('all','shaders'):
    for part in sorted({slot for name in names for slot in json.loads((WORK/name/'bind.json').read_text())['slots']}):
        material(part)
    ghost=lib.load_asset('/Game/Oboro/Materials/M_Reflection')
    if not ghost.get_editor_property('used_with_skeletal_mesh'):
        setup(ghost,used_with_skeletal_mesh=True)
        ed.recompile_material(ghost);save(ghost)
if mode!='shaders':
    for name in names:
        if mode in names and mode!=name:continue
        body=ue.OboroFrost.bake_guardian(name)
        if not body:raise RuntimeError('Import failed: '+name)
        if not lib.save_directory(pack,only_if_is_dirty=True,recursive=True):raise RuntimeError('Failed to save '+pack)
        ue.log('OBORO GUARDIAN READY %s | %d slots'%(body.get_path_name(),len(body.get_editor_property('materials'))))
