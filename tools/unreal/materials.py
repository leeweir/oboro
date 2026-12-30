"""Run inside UnrealEditor. Idempotently import the Oboro art and build editable material graphs."""
from pathlib import Path
import os, json
import unreal as ue

root=Path(os.environ.get("OBORO_PROJECT",ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir())))
stage=root/'Content/Stage'
tools=ue.AssetToolsHelpers.get_asset_tools()
lib=ue.EditorAssetLibrary
ed=ue.MaterialEditingLibrary
pack='/Game/Oboro'
P=ue.MaterialProperty
for d in ('Materials','Sound','Textures','Sculpts'):
    lib.make_directory(pack+'/'+d)
def prop(asset,k,v):
    asset.set_editor_property(k,v)
    return asset
def save(asset):
    if not lib.save_loaded_asset(asset,False):
        raise RuntimeError('Unable to save '+str(asset.get_path_name()))
def import_file(src,folder,name):
    dest=pack+'/'+folder
    key=dest+'/'+name
    suffix=Path(src).suffix
    if lib.does_asset_exist(key) and os.environ.get('OBORO_REIMPORT') not in ('1',name):return lib.load_asset(key)
    task=ue.AssetImportTask()
    for attr,val in [('automated',True),('replace_existing',True),('replace_existing_settings',True),('save',False),
            ('destination_name',name),('filename',str(src)),('destination_path',dest)]:
        prop(task,attr,val)
    if suffix.lower() in ('.jpg','.png'):
        prop(task,'factory',ue.TextureFactory())
    tools.import_asset_tasks([task])
    results=task.get_editor_property('imported_object_paths')
    if not results:raise RuntimeError('Could not import '+str(src))
    asset=lib.load_asset(results[0])
    if asset.get_name()!=name:
        if not lib.rename_loaded_asset(asset,key):raise RuntimeError('Could not rename '+key)
        asset=lib.load_asset(key)
    return asset
textures={}
def texture(path,name,kind='C'):
    asset=import_file(path,'Textures','T_'+name)
    tc=ue.TextureCompressionSettings
    compression={'C':tc.TC_DEFAULT,'N':tc.TC_NORMALMAP,'R':tc.TC_MASKS,'L':tc.TC_DEFAULT,'UI':tc.TC_EDITOR_ICON}[kind]
    prop(asset,'compression_settings',compression)
    prop(asset,'srgb',kind in ('C','UI'))
    if kind=='N':prop(asset,'flip_green_channel',True)
    if kind=='UI':
        prop(asset,'lod_group',ue.TextureGroup.TEXTUREGROUP_UI)
        prop(asset,'mip_gen_settings',ue.TextureMipGenSettings.TMGS_NO_MIPMAPS)
        prop(asset,'never_stream',True)
    if name in ('Panorama','Signal'):
        prop(asset,'address_x',ue.TextureAddress.TA_CLAMP);prop(asset,'address_y',ue.TextureAddress.TA_CLAMP)
    save(asset)
    textures[name]=asset
for path in sorted((stage/'Surfaces').glob('*_*.*')):
    if path.suffix.lower() in ('.png','.jpg'):texture(path,path.stem,path.stem[-1])
texture(stage/'Moon.png','Panorama')
texture(stage/'Slate.png','Slate','L')
texture(root/'Art/UI/Hud.png','Hud','UI')
for path in sorted((root/'Art/Mix').glob('*.wav')):
    wave=import_file(path,'Sound',path.stem)
    prop(wave,'looping',path.stem in ('Moon','Blood','Mirror','Mist','Eaves'))
    prop(wave,'compression_quality',86 if path.stem in ('Moon','Blood','Mirror','Resolve','Mist') else 73)
    save(wave)
ue.log("OBORO_ART textures and sound ready")

class Graph:
    def __init__(self,name,unlit=False,additive=False):
        self.name=name
        path=pack+'/Materials'
        key=path+'/'+name
        if lib.does_asset_exist(key):
            self.asset=lib.load_asset(key)
            ed.delete_all_material_expressions(self.asset)
        else:
            self.asset=tools.create_asset(name,path,ue.Material,ue.MaterialFactoryNew())
        if not self.asset:raise RuntimeError('Could not create '+key)
        prop(self.asset,'two_sided',True)
        prop(self.asset,'blend_mode',ue.BlendMode.BLEND_ADDITIVE if additive else ue.BlendMode.BLEND_OPAQUE)
        prop(self.asset,'shading_model',ue.MaterialShadingModel.MSM_UNLIT if unlit else ue.MaterialShadingModel.MSM_DEFAULT_LIT)
        self.n=0;self.k=0
    def make(self,cls,x=None,y=None,**fields):
        if x is None:x=-1500
        if y is None:
            y=(self.n-5)*202
            self.n+=1
        obj=ed.create_material_expression(self.asset,getattr(ue,'MaterialExpression'+cls),x,y)
        if not obj:raise RuntimeError('Missing '+cls)
        for field,value in fields.items():prop(obj,field,value)
        return obj
    def scalar(self,key,number=0):
        return self.make('ScalarParameter',parameter_name=key,default_value=float(number))
    def vector(self,key,r=0,g=0,b=0):
        return self.make('VectorParameter',parameter_name=key,default_value=ue.LinearColor(r,g,b,1))
    def tex(self,key,sampler='COLOR',param=None):
        kind=getattr(ue.MaterialSamplerType,'SAMPLERTYPE_'+sampler)
        if param is not None:
            return self.make('TextureObjectParameter',parameter_name=param,texture=textures[key],sampler_type=kind)
        return self.make('TextureSample',texture=textures[key],sampler_type=kind)
    @staticmethod
    def pin(source):
        return source if isinstance(source,tuple) else (source,'')
    def expression(self,label,code,args,size=3):
        ports=[]
        for name in args:
            port=ue.CustomInput()
            prop(port,'input_name',name)
            ports.append(port)
        out=getattr(ue.CustomMaterialOutputType,'CMOT_FLOAT'+str(size))
        node=self.make('Custom',-726,-649+self.k*337,description=label,code=code,output_type=out,inputs=ports)
        self.k+=1
        for name,src in args.items():
            item,output=self.pin(src)
            if not ed.connect_material_expressions(item,output,node,name):
                raise RuntimeError('Cannot connect '+self.name+' '+label+' '+name+' from '+str(item))
        return node
    def plug(self,slot,source):
        item,output=self.pin(source)
        if not ed.connect_material_property(item,output,getattr(P,'MP_'+slot)):
            raise RuntimeError('Cannot connect '+self.name+' '+slot)
    def finish(self):
        ed.recompile_material(self.asset)
        save(self.asset)
        ue.log('OBORO_MATERIAL '+self.name)
def surface(d,demon=False):
    idx=d['id']
    name=d['map']
    g=Graph(('M_Asura%02d' if demon else 'M_Surface%02d')%idx,unlit=idx in (2,18))
    vc=g.make('VertexColor')
    args={'Paint':vc}
    # The static mesh vertex factory exposes normalized sRGB bytes. Decode
    # once, using the same toe as Blender on very dark silk, cord and lacquer.
    body='float3 dye=saturate(Paint.rgb);\nfloat3 c=lerp(dye/12.92,pow((dye+.055)/1.055,2.4),step(.04045,dye));\n'
    if name:
        args['Pigment']=g.tex(name+'_C')
        if name=='blue_metal_plate':body+='c*=.39+10.*Pigment.g;\n'
        elif idx in (0,12):body+='c*=.22+1.53*Pigment.r;\n'
        elif idx==3:body+='c*=.064+.543*Pigment.r+.25*Pigment.g;\n'
        elif idx==5:body+='c*=.21+.782*Pigment.r+.42*Pigment.g;\n'
        else:body+='c*=Pigment.rgb;\n'
    body+='return c*%s;'%float(d['scale'])
    col=g.expression(d['name'],body,args)
    if idx>=17:
        prop(g.asset,'blend_mode',ue.BlendMode.BLEND_MASKED)
        g.plug('OPACITY_MASK',g.expression('Moon dust',"""
float randN=frac(52.982*frac(dot(clipUV.xy*float2(1817.3,1083.725),float2(.06711,.00583))));
return step(randN,Visibility);
""",{'clipUV':g.make('ScreenPosition'),'Visibility':g.scalar('Manifest',1)},1))
        if idx==18:
            g.plug('EMISSIVE_COLOR',col)
        else:
            g.plug('BASE_COLOR',g.expression('Fur tone','return Fur*.39;',{'Fur':col}))
            g.plug('ROUGHNESS',g.make('Constant',r=float(d['rough'])))
            g.plug('EMISSIVE_COLOR',g.expression('Cyan rim',"""
float glow=pow(saturate(1.-abs(dot(normalize(Ray),normalize(N)))),1.91);
return Amount*(Base.rgb*.46+float3(.093,.57,1.47)*glow);
""",{'Base':col,'N':g.make('PixelNormalWS'),'Ray':g.make('CameraVectorWS'),'Amount':g.scalar('Power',.91 if idx==17 else .214)}))
        g.finish();return
    if demon:
        prop(g.asset,'blend_mode',ue.BlendMode.BLEND_MASKED)
        rim=g.expression('Votive ashes',"""
if (Vanish<.0001) return 3.;
float3 p=float3(Pos.y,Pos.z,-Pos.x)*.01;
float w=.104*sin(22.*p.x+4.*sin(11.*p.z))+.063*cos(43.*p.y+11.*p.x+p.z*23.)+.039*sin(127.*p.z+172.*p.x);
return 2.864-3.204*Vanish-p.y+w;
""",{'Pos':g.make('WorldPosition'),'Vanish':g.scalar('Ash',0)},1)
        g.plug('OPACITY_MASK',g.expression('Burn through','return step(0.,Edge);',{'Edge':rim},1))
    def burning(emission):
        if not demon:return emission
        return g.expression('Burning lacquer','return Tone.rgb+float3(6.17,1.26,.144)*(1.-smoothstep(0.,.114,Edge));',{'Edge':rim,'Tone':emission})
    if idx==2:
        g.plug('EMISSIVE_COLOR',burning(g.expression('Incandescence','return Dyed.rgb*1.28;',{'Dyed':col})))
        g.finish()
        return
    g.plug('BASE_COLOR',col)
    g.plug('METALLIC',g.make('Constant',r=float(d['metal'])))
    rough=float(d['rough'])
    if name+'_R' in textures:
        orm=g.tex(name+'_R','MASKS')
        code='return clamp(R.g*.81+.133,.228,.738);' if name=='blue_metal_plate' else 'return clamp(R.g*%s,0.22,0.96);'%min(1,rough*1.41)
        g.plug('ROUGHNESS',g.expression('Micro roughness',code,{'R':orm},1))
        if idx!=10:g.plug('AMBIENT_OCCLUSION',(orm,'R'))
    else:g.plug('ROUGHNESS',g.make('Constant',r=rough))
    if d['normal'] and name+'_N' in textures:
        normal=g.tex(name+'_N','NORMAL')
        g.plug('NORMAL',g.expression('Relief','return normalize(float3(N.xy*%s,max(.025,N.z)));'%float(d['normal']),{'N':normal}))
    phase=g.scalar('Eclipse')
    tick=g.scalar('Tick')
    if idx==8:
        g.plug('WORLD_POSITION_OFFSET',g.expression('Wind in silk',"""
float force=pow(saturate(Tex.y),1.76);
float2 uv=float2(Tex.x,1.-Tex.y);
float3 ripple=float3(-7.2*cos(Clock*3.2+8.*uv.y+uv.x*7.),8.6*sin(Clock*2.8+uv.y*3.+uv.x*2.4)-3.,5.1*cos(Clock*2.51+uv.y*4.-uv.x*2.0));
return force*(ripple+float3(Lag.xy*26.,Lag.z*(21.+4.7*sin(Clock*11.-uv.y*9.))));
""",{'Tex':g.make('TextureCoordinate'),'Clock':tick,'Lag':g.vector('Wake')}))
    if idx==4:
        g.plug('WORLD_POSITION_OFFSET',g.expression('Mountain gust',"""
float3 p=float3(Point.y,Point.z,-Point.x)*.01;
float wind=sin(p.x*.93+p.z*.84+Clock*1.63);
float w=p.y+p.z+Clock*1.9;
float force=smoothstep(.25,5.,p.y)*(.92+Blood*1.5);
return force*float3(0,8.7*wind+4.9*sin(w),7.6*sin(p.x*1.66+w));
""",{'Point':g.make('WorldPosition'),'Clock':tick,'Blood':phase}))
    glow=g.expression('Sky bounce, lacquer edge and atmosphere',"""
float fres=pow(saturate(1.-abs(dot(normalize(Ray),normalize(NormalV)))),3.1);
float actor=step(.5,Group);
float3 blue=lerp(float3(.052,.232,.393),float3(.66,.047,.008),Phase);
float3 light=Color.rgb*lerp(float3(.139,.234,.394),float3(.27,.119,.158),Phase);
float mask=smoothstep(-.67,.93,NormalV.y+NormalV.z+.14);
float fog=1.-exp(-Dist*Dist*.0000000576);
float3 air=lerp(float3(.066,.149,.266),float3(.182,.033,.035),Phase);
blue=lerp(blue,float3(.109,.642,.686),Realm);
air=lerp(air,float3(.04,.176,.239),Realm);
air=lerp(air,float3(.612,.417,.251),Dawn);
light+=Dawn*Color.rgb*float3(.43,.32,.216);
return light+blue*fres*mask*(.08+.715*actor)+Impact.rgb+air*fog;
""",{'Color':col,'NormalV':g.make('PixelNormalWS'),'Ray':g.make('CameraVectorWS'),'Dist':g.make('PixelDepth'),
     'Group':g.scalar('Actor'),'Impact':g.vector('Heat'),'Phase':phase,'Realm':g.scalar('Realm'),'Dawn':g.scalar('Dawn')})
    g.plug('EMISSIVE_COLOR',burning(glow))
    g.finish()

for d in json.loads((stage/'Materials.json').read_text())['materials']:
    surface(d)
    if d['id']<17:surface(d,True)
# Use depth-writing coverage instead of stacking dozens of additive layers.
g=Graph('M_Reflection',unlit=True)
prop(g.asset,'used_with_skeletal_mesh',True)
prop(g.asset,'blend_mode',ue.BlendMode.BLEND_MASKED)
pos=g.make('WorldPosition')
age=g.scalar('Age')
g.plug('OPACITY_MASK',g.expression('Rising through water',"""
float pulse=smoothstep(.018,.217,U)*(1.-smoothstep(1.055,1.44,U));
float speck=frac(dot(floor(W*.71),float3(.3571,.5757,.2719)));
return step(.017,W.z)*step(speck,.861*pulse);
""",{'U':age,'W':pos},1))
g.plug('EMISSIVE_COLOR',g.expression('Silvered apparition',"""
float rim=pow(1.-abs(clamp(dot(normalize(N),normalize(Eye)),-1.,1.)),2.1);
float filament=pow(.5+.5*cos(W.z*.143-11.*U+.7*sin(W.x*.07+W.y*.073)),11.);
float luminous=.37+1.69*rim+.281*filament+.24*step(.91,U);
return float3(.021,.149,.272)+luminous*float3(.147,.922,1.386)*(.499+.721*Paint.rgb);
""",{'N':g.make('PixelNormalWS'),'Eye':g.make('CameraVectorWS'),'W':pos,'U':age,'Paint':g.make('VertexColor')}))
g.finish()
g=Graph('M_Sky',unlit=True)
g.plug('EMISSIVE_COLOR',g.expression('Moon atlas and moving umbra',(root/'tools/unreal/sky.ush').read_text(),{
    'Panorama':g.tex('Panorama','COLOR','Panorama'),'ViewRay':g.make('CameraVectorWS'),'Phase':g.scalar('Eclipse'),
    'Clock':g.scalar('Tick'),'Realm':g.scalar('Realm'),'Dawn':g.scalar('Dawn')}))
g.finish()
g=Graph('M_WetSlate',unlit=True)
inputs={'Point':g.make('WorldPosition'),'ViewRay':g.make('CameraVectorWS'),'Dist':g.make('PixelDepth'),
    'Stone':g.tex('Slate','LINEAR_COLOR','Tiles'),'Pool':g.tex('Slate','LINEAR_COLOR','Reflection'),
    'Hero':g.vector('Player'),'Enemy':g.vector('Boss'),'Heat':g.vector('Action'),'Kitsune':g.vector('Kitsune',0,0,0),
    'AxisF':g.vector('ForwardDir',1,0,0),'AxisR':g.vector('RightDir',0,.539,0),'AxisU':g.vector('UpDir',0,0,.976),
    'Clock':g.scalar('Tick'),'Phase':g.scalar('Eclipse'),'Realm':g.scalar('Realm'),
    'Fracture':g.scalar('Fracture'),'Dawn':g.scalar('Dawn')}
for i in range(4):
    inputs['F'+str(i)]=g.vector('Foot'+str(i))
    inputs['P'+str(i)]=g.vector('Paw'+str(i),0,0,2)
for i,n in enumerate(('Step0','Step1','Step2','Step3','Wave')):inputs['Ripple'+str(i)]=g.vector(n,0,0,2)
g.plug('EMISSIVE_COLOR',g.expression('Obsidian rain',(root/'tools/unreal/slate.ush').read_text(),inputs))
g.finish()
for name,power in [('Leaves',1.076),('Glow',1.237),('Energy',2.66)]:
    g=Graph('M_'+name,unlit=True,additive=name!='Leaves')
    pigment=g.make('VertexColor')
    g.plug('EMISSIVE_COLOR',g.expression('Pigment','return pow(max(.001,Paint.rgb),2.2)*%s;'%power,{'Paint':pigment}))
    if name=='Energy':g.plug('OPACITY',(pigment,'A'))
    if name=='Glow':
        g.plug('OPACITY',g.expression('Radial falloff',"""
float r=length(Uv-.5)*2.;
return alpha*(exp(-r*r*13.)*.46+exp(-r*r*75.)*.54+.093*exp(-r*r*3.6))*(1.-smoothstep(.74,1.,r));
""",{'Uv':g.make('TextureCoordinate'),'alpha':(pigment,'A')},1))
    g.finish()
for label in ('Warriors','Tengu','Yuki','Raijin','Sanctuary','Spirit','Ruins'):
    refresh=os.environ.get('OBORO_REBAKE','').split(',')
    if lib.does_asset_exist(pack+'/Sculpts/DA_'+label) and '1' not in refresh and label not in refresh:continue
    art=ue.OboroAssembly.bake_sculpt(label)
    if not art or not art.get_editor_property('pieces'):raise RuntimeError('Could not bake '+label)
    if not lib.save_directory(pack+'/Sculpts',True,True):raise RuntimeError('Could not save assets '+label)
    save(art)
ue.log('OBORO_ART_COMPLETE')

