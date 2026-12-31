import {Stat,Bone,Action,Joint,Spirit,Relic,Lord} from './schema.js'
import * as T from 'three'
import {assemble,studioLight,atmo} from './models.js'
import {film} from './lens.js'
import {finalInk} from './realm.js'
import {Reflector} from 'three/addons/objects/Reflector.js'
const source=new URL('../Content/Stage/Sanctuary.meshbin.gz',import.meta.url)
const moon=new URL('../Content/Stage/Moon.png',import.meta.url)
const slate=new URL('../Content/Stage/Slate.png',import.meta.url)
const vec=(...a)=>new T.Vector3(...a)
const add=(root,obj,...p)=>{if(p.length)obj.position.set(...p);root.add(obj);return obj}

export function haloTexture(){
  const c=document.createElement('canvas');c.width=c.height=128
  const ctx=c.getContext('2d')
  const g=ctx.createRadialGradient(64,64,0,64,64,64)
  for(const [f,a] of [[0,1],[.085,.87],[.19,.45],[.39,.15],[.7,.04],[1,0]])g.addColorStop(f,'rgba(255,255,255,'+a+')')
  ctx.fillStyle=g;ctx.fillRect(0,0,128,128)
  return new T.CanvasTexture(c)
}
export function halo(root,map,col,size,alpha,x,y,z){
  const mat=new T.SpriteMaterial({map,color:col,transparent:true,depthWrite:false,blending:T.AdditiveBlending,opacity:alpha})
  const obj=add(root,new T.Sprite(mat),x,y,z);obj.scale.setScalar(size);return obj
}
function sky(scene,texture){
  texture.colorSpace=T.SRGBColorSpace
  texture.wrapS=T.MirroredRepeatWrapping
  const sphere=add(scene,new T.Mesh(new T.SphereGeometry(95,64,32),new T.ShaderMaterial({
    uniforms:{env:{value:texture},eclipse:atmo.eclipse,realm:atmo.realm,dawn:atmo.dawn,tick:atmo.time},depthWrite:false,side:T.BackSide,
    vertexShader:`
      varying vec3 ray;
      void main(){
        ray=position;
        gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);
      }`,
    fragmentShader:`
      varying vec3 ray;
      uniform sampler2D env;
      uniform float eclipse,tick,realm,dawn;
      void main(){
        vec3 d=normalize(ray);
        vec2 uv=vec2(atan(d.x,-d.z)*0.516+.493,asin(d.y)*1.548+.416);
        vec2 disc=vec2((uv.x-.67)/.0517,(uv.y-.634)/.155);
        float r=length(disc);
        float lunar=smoothstep(.41,.87,uv.y)*.32+.77;
        vec3 c=texture2D(env,uv).rgb*lunar;
        float luma=dot(c,vec3(.2126,.7152,.0722));
        float rim=exp(-abs(r-.984)*26.);
        vec3 dark=mix(vec3(.009,.011,.027),vec3(.86,.179,.079),pow(max(.0,luma),.727));
        dark+=vec3(.5,.086,.011)*exp(-r*r*.34);
        float shadow=1.-smoothstep(.89,1.01,length(disc+vec2(-2.19+eclipse*2.137,.022)));
        dark=mix(dark,dark*vec3(.136,.146,.258),shadow*(1.-smoothstep(.97,1.026,r)));
        dark+=vec3(1.6,.32,.048)*rim+.004*cos(53.*d.x+tick*.07);
        c=mix(c,dark,eclipse);
        c=mix(c,vec3(.016,.048,.11),smoothstep(.93,1.29,uv.y));
        if(realm>.0001)
        {
            float latitude=atan(d.x,-d.z);
            float band=d.y-.274-.073*sin(4.*latitude+tick*.124)-.046*cos(11.*latitude-tick*.091);
            float warp=latitude*23.+tick*.371+sin(latitude*19.+tick*.286);
            float strands=.48+.25*sin(warp)+.154*cos(5.1*warp)+.063*sin(warp*19.);
            float curtain=exp(-abs(band)*6.87)*(.21+.79*smoothstep(-.026,.013,band))*strands;
            vec2 st=vec2(latitude,d.y)*136.;
            float h=fract(sin(dot(floor(st),vec2(34.541,21.731)))*714.52);
            float stars=step(.976,h)*exp(-89.*dot(fract(st)-.5,fract(st)-.5))*smoothstep(.01,.394,d.y);
            vec3 glass=vec3(.007,.015,.057)+pow(max(luma,.0001),.814)*vec3(.212,.662,.717);
            glass+=mix(vec3(.07,.783,.638),vec3(.147,.11,.466),smoothstep(.041,.39,band))*curtain;
            glass+=vec3(.33,.871,1.)*exp(-abs(r-.983)*31.)+vec3(.96,1.69,1.538)*stars;
            glass+=vec3(.084,.501,.576)*exp(-r*r*.469);
            glass=mix(glass,vec3(.176,.397,.452)+vec3(.678,.81,.834)*luma,1.-smoothstep(.94,1.02,r));
            c=mix(c,glass,realm);
        }
        if(dawn>.0001)
        {
            float sun=exp(-r*r*.167);
            float fog=exp(-abs(d.y)*3.86);
            vec3 day=mix(vec3(.085,.261,.481),vec3(1.232,.643,.322),fog);
            day+=vec3(.922,.772,.498)*luma+vec3(1.621,.814,.361)*sun;
            day+=vec3(1.451,1.083,.572)*exp(-r*r*2.1);
            c=mix(c,day,dawn);
        }
        gl_FragColor=vec4(c,1.);
        #include <colorspace_fragment>
      }`
  })))
  sphere.renderOrder=-8
  return sphere
}
function ground(scene,stone,small){
  stone.wrapS=stone.wrapT=T.RepeatWrapping;stone.anisotropy=8
  const shader={
    ...Reflector.ReflectorShader,
    uniforms:{...Reflector.ReflectorShader.uniforms,realm:{value:0},dawn:{value:0},fracture:{value:0},
      lane:{value:new T.Vector4()},pulse:{value:new T.Vector2()},rock:{value:stone},heroes:{value:new T.Vector4()},kitsune:{value:new T.Vector3()},pads:{value:Array.from({length:4},()=>new T.Vector3())},actors:{value:new T.Vector2()},ripples:{value:new Float32Array(15)},feet:{value:Array.from({length:4},()=>new T.Vector3())},eclipse:{value:0},tick:{value:0}},
    vertexShader:`uniform mat4 textureMatrix;
      varying vec4 rUV;
      varying vec3 p;
      void main(){
        p=(modelMatrix*vec4(position,1.)).xyz;
        rUV=textureMatrix*vec4(position,1.);
        gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);
      }`,
    fragmentShader:`
      varying vec4 rUV;
      varying vec3 p;
      uniform sampler2D tDiffuse,rock;
      uniform vec4 heroes;
      uniform vec3 kitsune;
      uniform vec3 pads[4];
      uniform vec2 actors;
      uniform vec3 feet[4];
      uniform vec3 ripples[5];
      vec3 ripple(vec2 at,vec3 source,float shock){
        float u=source.z;
        if(u>=.794+shock*.41)return vec3(0.);
        vec2 delta=at-source.xy;
        float d=length(delta);
        float x=d-.052-u*mix(1.363,3.87,shock);
        float spread=1.+u*1.32+shock*1.54;
        x/=spread;
        if(x>.12||x<-.28)return vec3(0.);
        float envelope=smoothstep(-.28,.009,x)*(1.-smoothstep(.004,.107,x))*(1.-smoothstep(.018,.782+shock*.396,u));
        float h=sin(x*68.-2.*u)*envelope;
        return vec3(h*delta/max(d,.001),max(h,0.)*max(h,0.));
      }
      uniform float eclipse,realm,dawn,fracture;
      uniform vec4 lane;
      uniform vec2 pulse;
      uniform float tick;
      float hash(vec2 p){return fract(sin(dot(p,vec2(13.811,73.54)))*7852.123);}
      float noise(vec2 p){
        vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);
        return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+1.),f.x),f.y);
      }
      float contact(vec2 point) {
        vec2 delta=p.xz-point;
        float shade=exp(-dot(delta,delta)*1.7);
        vec2 off=delta-vec2(-.19,.49);
        shade+=.43*exp(-dot(off,off)*1.31);
        return 1.-min(.95,shade*.89);
      }
      void main(){
        vec2 uv=p.xz/7.;
        vec3 diffuse=texture2D(rock,uv).rgb;
        float v=diffuse.r;
        vec2 slope=vec2(texture2D(rock,uv+vec2(.0017,0)).r-v,texture2D(rock,uv+vec2(0,.0017)).r-v);
        float pool=noise(p.xz*.93)+.4*noise(p.xz*3.)+.16*noise(p.xz*10.);
        float wet=smoothstep(.51,1.055,pool+.7*(.362-v));
        vec3 eye=normalize(cameraPosition-p);
        float fres=.18+.82*pow(1.-abs(eye.y),2.);
        vec2 uvScreen=rUV.xy/rUV.w;
        float shift=(noise(p.xz*vec2(17.,95.)+tick*.11)-.5);
        uvScreen+=slope*mix(.19,.046,wet)+vec2(shift*.002,shift*.014);
        vec3 wake=vec3(0.);
        for(int i=0;i<4;i++)wake+=ripple(p.xz,ripples[i],0.);
        wake+=ripple(p.xz,ripples[4],1.);
        wake*=mix(.41,1.,wet)*smoothstep(.12,.342,v);
        uvScreen+=vec2(.008,.017)*wake.xy;
        float spread=.0012+.006*(1.-wet);
        vec3 reflected=texture2D(tDiffuse,uvScreen).rgb*.4;
        reflected+=.15*(texture2D(tDiffuse,uvScreen+vec2(spread,spread)).rgb+texture2D(tDiffuse,uvScreen-vec2(spread,spread)).rgb
            +texture2D(tDiffuse,uvScreen+vec2(-spread,spread)).rgb+texture2D(tDiffuse,uvScreen+vec2(spread,-spread)).rgb);
        vec3 surface=pow(diffuse,vec3(2.15))*vec3(.099,.246,.403);
        surface*=mix(1.24,.64,wet)*clamp(1.+dot(slope,vec2(1.5,-4.5)),.45,1.5);
        vec3 color=surface+reflected*fres*mix(.23,1.22,wet)*smoothstep(.09,.32,v);
        float d1=length(p.xz-heroes.xy),d2=length(p.xz-heroes.zw);
        color*=contact(heroes.xy)*contact(heroes.zw);
        vec2 guest=p.xz-kitsune.xy;
        color+=vec3(.014,.128,.242)*exp(-dot(guest,guest)*1.28)*kitsune.z*(.26+.74*wet);
        color*=mix(1.,contact(p.xz-guest*1.18),kitsune.z*.91);
        if(kitsune.z>.001)for(int i=0;i<4;i++){
          vec2 delta=p.xz-pads[i].xz;
          float w=1.-smoothstep(.093,.223,pads[i].y);
          color*=1.-kitsune.z*w*(.76*exp(-dot(delta,delta)*107.)+.223*exp(-dot(delta,delta)*32.));
        }
        color+=vec3(.124,.32,.47)*wake.z;
        for(int i=0;i<4;i++){
          vec2 gap=feet[i].xz-p.xz;
          float weight=1.-smoothstep(.113,.36,feet[i].y);
          color*=1.-weight*.91*exp(-dot(gap,gap)*46.);
          vec2 heel=gap+vec2(-.067,.109);
          color*=1.-weight*.52*exp(-dot(heel,heel)*21.);
        }
        vec2 q=abs(p.xz);
        float rimPool=exp(-pow(length(q-vec2(4.44,8.54)),2.)*.52)+exp(-pow(length(q-vec2(7.86,6.066)),2.)*.5)+exp(-pow(length(q-vec2(9.5,2.43)),2.)*.51);
        color+=vec3(.31,.078,.012)*rimPool*v;
        float caustic=sin(45.*p.z+2.*sin(7.*p.x)+3.*v+tick*.6);
        color+=vec3(.04,.128,.17)*pow(max(0.,1.-abs(p.x-3.68)*.18),3.)*wet*(.6+.31*caustic);
        color+=vec3(.016,.29,.51)*exp(-d1*d1)*actors.x;
        color+=vec3(.9,.036,.008)*exp(-d2*d2)*actors.y;
        color+=vec3(.026,.093,.149)*smoothstep(7.,21.,distance(cameraPosition,p))*.38;
        float radius=length(p.xz);
        float crack=clamp((.39+v)*noise(p.xz*4.183)*1.52,0.,1.);
        float lines=(1.-smoothstep(.003,.017,abs(radius-6.954)))+.55*(1.-smoothstep(.003,.015,abs(radius-7.044)));
        float ticks=pow(max(.0,cos(64.*atan(p.x,p.z))),37.)*(1.-smoothstep(.029,.116,abs(radius-6.999)));
        color=mix(color,vec3(.242,.143,.059)+reflected*.38,clamp((lines+ticks)*crack,.0,1.));
        color*=mix(vec3(1.),vec3(1.43,.711,.647),eclipse);
        if(realm>.0001){
          vec2 grid=p.xz*.677+.051*vec2(v,pool);
          vec2 cell=fract(grid);
          float first=9.,second=9.;
          for(int j=-1;j<=1;++j)for(int i=-1;i<=1;++i){
            vec2 n=vec2(i,j),id=floor(grid)+n;
            vec2 site=.229+.542*fract(vec2(dot(id,vec2(.723,.414)),dot(id,vec2(.449,-.621)))*3.838);
            vec2 off=n+site-cell;
            float gap=dot(off,off);
            second=min(second,max(first,gap));
            first=min(first,gap);
          }
          float seam=sqrt(second)-sqrt(first);
          float advance=1.-smoothstep(0.,1.13,radius-11.4*fracture);
          float deep=(1.-smoothstep(.007,.036,seam))*advance;
          float thin=(1.-smoothstep(.001,.009,seam))*advance;
          float spark=.34+.16*sin(tick*2.3-radius*1.63)+.65*(1.-fracture);
          vec3 midnight=color*vec3(.518,.73,.82)+min(vec3(2.),reflected)*(.076+.23*fres);
          midnight*=1.-.91*deep;
          midnight+=vec3(.126,.718,.947)*deep*spark*.347;
          midnight+=vec3(1.47,.92,.418)*thin*spark*(.246+.754*crack);
          float cut=abs(p.x*.93-p.z*.367+.075*(pool-1.)+.027*sin(p.z*7.5));
          midnight*=.21+.79*smoothstep(.025,.119,cut);
          midnight+=vec3(.128,1.11,1.47)*exp(-abs(cut-.106)*67.)*.504;
          color=mix(color,midnight,realm);
        }
        if(pulse.x>=0.){
          vec2 delta=p.xz-lane.xy;
          float side=abs(dot(delta,vec2(-lane.w,lane.z)));
          float across=abs(side-pulse.y);
          float signal=smoothstep(.0,.092,pulse.x)*(1.-smoothstep(.995,1.32,pulse.x));
          float along=dot(delta,lane.zw)-pulse.x*3.7;
          float hot=pow(max(0.,cos(along*11.)),4.);
          float slice=abs(side-max(0.,1.-pulse.x)*pulse.y);
          float line=1.-smoothstep(.008,.019,across)+.37*exp(-across*14.);
          float center=1.-smoothstep(.005,.015,slice);
          float contact=1.-smoothstep(pulse.y-.004,pulse.y+.004,side);
          color+=signal*(vec3(.36,1.31,1.62)*((.79+.83*hot)*line+.36*center)
                  +vec3(.009,.226,.373)*contact*(.673+.6*pulse.x));
        }
        color=mix(color,color*vec3(1.84,1.26,.93)+vec3(.245,.122,.061)*wet,dawn);
        gl_FragColor=vec4(color,1.);
        #include <colorspace_fragment>
      }`
  }
  const f=new Reflector(new T.PlaneGeometry(22.2,22.2),{textureWidth:small?432:900,textureHeight:small?288:540,multisample:0,shader})
  f.rotateX(-Math.PI/2)
  add(scene,f)
  return f
}
export async function createStage(canvas,game) {
  const small=matchMedia('(pointer:coarse)').matches
  const renderer=new T.WebGLRenderer({canvas,alpha:false,antialias:true,powerPreference:'high-performance'})
  renderer.info.autoReset=false
  const scene=new T.Scene(),cam=new T.PerspectiveCamera(47,1,.08,145)
  scene.background=new T.Color(0x356284)
  scene.fog=new T.FogExp2(0x3e6783,.024)
  const loader=new T.TextureLoader()
  const [{bones,palette,ghost,equip,glass,relics,lights:lamps},landscape,stone]=await Promise.all([assemble(scene,game,source),loader.loadAsync(moon.href),loader.loadAsync(slate.href)])
  const globe=sky(scene,landscape),floor=ground(scene,stone,small)
  const photograph=film(renderer,small),ink=finalInk(renderer)
  studioLight(scene,renderer)
  const map=haloTexture(),glow=[],lampSprites=[]
  add(scene,new T.HemisphereLight(0x9fbdf6,0x735d83,1.06))
  const moonlight=add(scene,new T.DirectionalLight(0x86d7ff,4.65),6,10,-9)
  if(!small){
    renderer.shadowMap.enabled=true
    renderer.shadowMap.type=T.PCFShadowMap
    moonlight.castShadow=true
    moonlight.shadow.mapSize.set(1536,1536)
    moonlight.shadow.normalBias=.011
    moonlight.shadow.bias=-.00023
    Object.assign(moonlight.shadow.camera,{left:-11,right:11,top:11,bottom:-11,near:.23,far:38})
    moonlight.shadow.camera.updateProjectionMatrix()
  }
  const key=add(scene,new T.DirectionalLight(0xffbb8f,1.45),-6,4,3)
  const cool=new T.Color(0x86d7ff),bloody=new T.Color(0xff602c)
  const opal=new T.Color(0x97fff6),stormLight=new T.Color(0x80b098),dawnKey=new T.Color(0xffd6a6)
  const aqua=new T.Color(0x256278),apricot=new T.Color(0xcb886a)
  const blueMist=scene.fog.color.clone(),ash=new T.Color(0x702e38)
  add(scene,new T.DirectionalLight(0x7ca4fe,.64),1,1,8)
  for(let i=0;i<lamps.length;i+=4){
    let [x,y,z,s]=lamps.subarray(i,i+4)
    const obj=halo(scene,map,0xff762c,3.543*s,.73,x,y,z+.32*s)
    glow.push(obj);lampSprites.push({o:obj,base:obj.position.clone()})
    const rim=halo(scene,map,0xff5122,5.7*s,.206,x,y,z+.38*s)
    lampSprites.push({o:rim,base:rim.position.clone()})
    if(z<-6&&z>-13&&Math.abs(x)<6)add(scene,new T.PointLight(0xff6926,z<-11?30:27,6.5,1.7),x,y,z+.492)
  }
  const cold=add(scene,new T.PointLight(0x3be2ff,2.1,3.8)),warm=add(scene,new T.PointLight(0xff3312,5,4.4))
  const spiritHalo=halo(scene,map,0x52ceff,4.88,.21,0,0,0)
  const flare=[halo(scene,map,0x38cfff,1.12,.66,0,0,0),halo(scene,map,0xff1807,1.75,.9,0,0,0)]
  let quality=Math.min(devicePixelRatio,small?1.4:1.75)
  function resize(){
    cam.aspect=innerWidth/innerHeight
    renderer.setPixelRatio(Math.min(quality,Math.sqrt(3200000/(innerWidth*innerHeight))))
    renderer.setSize(innerWidth,innerHeight,false);cam.updateProjectionMatrix()
  }
  resize()
  addEventListener('resize',resize)
  let motionScale=1
  function sync(shake,photo=false,motion=1){
    if(photo)motion=0
    motionScale=motion
    const {stats:s}=game,t=s[Stat.Clock]
    const alpha=game.companion[Spirit.Glow]
    atmo.spectre.value=alpha
    bones[game.count*Joint.Actors].visible=alpha>.001
    const disc=bones[game.count+Bone.Aureole]
    disc.visible=s[Stat.Halo]>.002
    disc.scale.setScalar(Math.max(.001,s[Stat.Halo]))
    for(let arm=0;arm<4;arm++){
      const joint=bones[game.count+Bone.HighLeft+arm*3]
      const size=s[Stat.Opponent]||(s[Stat.ArmMask]&(1<<arm))?1:arm===s[Stat.SeverArm]?s[Stat.SeverScale]:0
      joint.visible=size>.002
      if(joint.visible)joint.scale.setScalar(size)
    }
    ghost[0].visible=s[Stat.EchoT]>=0
    if(ghost[0].visible){
      glass.uniforms.age.value=s[Stat.EchoT]
      for(let n=0;n<ghost.length;n++){
        const p=game.echo,k=n*Joint.Stride
        ghost[n].position.fromArray(p,k)
        if(!n)ghost[n].position.y*=1.17
        ghost[n].rotation.set(p[k+3],p[k+4],p[k+5],'YXZ')
      }
    }
    for(let n=0;n<Relic.Count;n++){
      const part=relics[n],p=game.ruins,k=n*Relic.Stride
      part.visible=p[k+Relic.Scale]>.004
      if(!part.visible)continue
      part.position.fromArray(p,k)
      part.rotation.set(p[k+3],p[k+4],p[k+5],'YXZ')
      part.scale.setScalar(p[k+Relic.Scale])
    }
    atmo.ash.value=s[Stat.Ash]
    bones[game.count].visible=s[Stat.Ash]<.998
    bones.forEach((bone,i)=>{
      const fox=i>=game.count*Joint.Actors
      const p=fox?game.companion:game.poses
      const k=(fox?i-game.count*Joint.Actors:i)*Joint.Stride
      bone.position.set(p[k],p[k+1]*(i===game.count?1.17:1),p[k+2]);bone.rotation.set(p[k+3],p[k+4],p[k+5],'YXZ')
    })
    const winter=s[Stat.Opponent]===Lord.Yuki,storm=s[Stat.Opponent]===Lord.Raijin
    const phase=s[Stat.Eclipse],day=s[Stat.Dawn]
    const realm=winter?.63*phase:storm?.284*phase:s[Stat.Realm]
    const blood=winter?0:storm?.428*phase:phase*(1-realm)
    const age=s[Stat.BurstAge],smooth=T.MathUtils.smoothstep
    const bolt=storm&&age<.384?smooth(age,0,.049)*(1-smooth(age,.049,.384)):0
    warm.color.setHex(winter?0x57beff:storm?0x40fbc6:0xff3312)
    flare[1].material.color.copy(warm.color)
    moonlight.intensity=4.65+1.14*realm+3.61*bolt
    atmo.time.value=t;atmo.eclipse.value=blood;atmo.realm.value=realm;atmo.dawn.value=day
    atmo.flow.value=s[Stat.PlayerAction]===Action.Dash||s[Stat.PlayerAction]===Action.Iaido?Math.sin(Math.PI*s[Stat.PlayerProgress]):0
    atmo.kick.value.set(Math.min(1.6,s[Stat.PlayerFlash]*2.1+s[Stat.ParryFlash]*3.1),
      Math.min(1.4,s[Stat.BossFlash]*1.9),Math.min(1.4,s[Stat.ParryFlash]*2.6))
    moonlight.color.copy(cool).lerp(storm?stormLight:bloody,blood).lerp(opal,realm).lerp(dawnKey,day)
    key.intensity=1.36+s[Stat.Bars]*.929+day*.528
    scene.fog.color.copy(blueMist).lerp(ash,blood).lerp(aqua,realm).lerp(apricot,day)
    const hero=bones[Bone.Root],boss=bones[game.count]
    spiritHalo.position.copy(bones[game.count*Joint.Actors].position);spiritHalo.material.opacity=alpha*.361
    const u=floor.material.uniforms
    u.tick.value=t;u.eclipse.value=blood;u.realm.value=realm;u.dawn.value=day
    u.fracture.value=T.MathUtils.smoothstep(s[Stat.RealmTime],.27,1.837)
    u.lane.value.fromArray(s,Stat.EchoX)
    u.pulse.value.set(s[Stat.EchoT],s[Stat.EchoWidth])
    u.ripples.value=game.waves
    for(let n=0;n<4;n++){
      bones[game.count*(n>>1)+(n%2?Bone.RFoot:Bone.LFoot)].getWorldPosition(u.feet.value[n])
      if(n>1&&s[Stat.Ash]>.88)u.feet.value[n].x=99
      if(alpha>.001)bones[game.count*Joint.Actors+Spirit.FirstPaw+Spirit.PawStride*n].localToWorld(u.pads.value[n].set(0,0,-.046))
    }
    const charge=s[Stat.BossAction]===Action.Windup?s[Stat.BossProgress]:0,flash=s[Stat.PlayerAction]===Action.Art?Math.sin(s[Stat.PlayerProgress]*Math.PI):0
    u.heroes.value.set(hero.position.x,hero.position.z,s[Stat.Ash]>.88?99:boss.position.x,boss.position.z)
    const fox=spiritHalo.position
    u.kitsune.value.set(fox.x,fox.z,alpha*T.MathUtils.clamp((2.26-fox.y)*.71,0,1))
    u.actors.value.set(.025+flash,.081+.42*charge)
    palette.forEach(m=>{
      const i=m.userData.actor
      if(!m.emissive||i===-1||i===2)return
      const a=Math.max(0,(i?s[Stat.BossFlash]:s[Stat.PlayerFlash])-.046)*3.35
      m.emissive.setRGB(a+(i?.08*charge:0),a*.42+(!i?flash*.11:0),a*.22+(!i?flash*.22:0))
    })
    const v=vec(1.36,0,0)
    for(let i=0;i<2;i++){
      let sword=bones[i*game.count+Bone.Katana],l=i?warm:cold
      const exposure=i?1-s[Stat.Ash]:s[Stat.BladeReveal]
      l.position.copy(sword.localToWorld(v.set((i?1.389:1.295)*exposure,0,0)))
      l.intensity=i?(4+charge*14)*exposure:(.53+1.87*(s[Stat.IntroTime]?T.MathUtils.smoothstep(t,1.1,1.4):1)+flash*16)*exposure
      flare[i].position.copy(l.position)
      flare[i].material.opacity=i?(.72+charge)*exposure:(.5+flash*.44)*exposure
    }
    glow.forEach((o,i)=>o.material.opacity=.744+.05*Math.sin(i+4.38*t)+.055*Math.sin(i*2+11.1*t))
    // Lanterns swing in the storm and pick up the realm's colour.
    const lampHue=blood>.08?(storm?0x66ffd4:winter?0x9be6ff:0xff3d12):realm>.08?0x4fe6ff:0xff762c
    const sway=motion>0?(storm?3.4+7.2*Math.min(1,s[Stat.BurstAge]/.32):.34):0
    lampSprites.forEach(({o,base},i)=>{
      o.position.set(base.x+Math.sin(t*2.71+i*1.37)*sway*.072,
        base.y+Math.abs(Math.sin(t*2.71+i*1.37))*sway*.013,
        base.z+Math.sin(t*2.19+i*.83)*sway*.052)
      o.material.color.setHex(lampHue)
    })
    const shot=game.framing(photo?0:cam.aspect)
    let addFov=0,addBack=0,addSide=0,addHeight=0,addRoll=0
    if(motion>0&&!photo&&s[Stat.Started]){
      const action=s[Stat.PlayerAction],progress=s[Stat.PlayerProgress]
      if(action===Action.Dash){
        const k=Math.sin(Math.PI*progress)
        addBack+=.25*k
        addSide+=(s[Stat.PlayerVariant]===2?-.22:s[Stat.PlayerVariant]===3?.22:0)*k
        addRoll+=(s[Stat.PlayerVariant]===1?.012:0)*k
      }
      if(action===Action.Impale){const k=Math.sin(Math.PI*progress);addHeight-=.27*k;addBack-=.42*k;addFov-=3.2*k;addRoll+=.015*k}
      else if(action===Action.Iaido||action===Action.StepCounter){addFov-=2.1*Math.sin(Math.PI*progress)}
      else if(action===Action.Art){const k=Math.sin(Math.PI*progress);addBack+=.32*k;addRoll-=.017*k;addFov+=2.7*k}
      if(s[Stat.ChangeTime]>0){
        const len=s[Stat.Mirror]?3.14:2.35,q=Math.min(1,s[Stat.ChangeTime]/len),k=Math.sin(Math.PI*q)
        addBack+=.58*k;addFov+=4.1*k;addSide+=.26*Math.sin(q*Math.PI*2)*k
      }
      const last=s[Stat.LastStand]&&!s[Stat.Result]?smooth(s[Stat.JudgementAge],0,.52):0
      if(last>0){addBack-=.46*last;addFov-=3.4*last;addHeight-=.11*last}
      const parry=Math.min(1,s[Stat.ParryFlash]/.612)
      if(parry>0){addFov-=2.6*parry;addRoll+=Math.sin(t*61)*.0035*parry}
    }
    cam.fov=shot[0]+addFov
    cam.userData.dolly=shot[1]
    cam.position.set(s[Stat.CameraX]+shake.x,s[Stat.CameraY]+shake.y,s[Stat.CameraZ])
    cam.rotation.set(-s[Stat.CameraPitch],-s[Stat.CameraYaw],shake.z+addRoll,'YXZ')
    cam.translateZ(shot[1]+addBack);cam.translateX(shot[2]+addSide)
    if(addHeight)cam.position.y+=addHeight
    const hit=motion>0&&!photo?Math.min(1,Math.max(0,s[Stat.PlayerFlash],s[Stat.BossFlash])*2.1):0
    if(hit>0){
      const dx=cam.position.x-s[Stat.ContactX],dz=cam.position.z-s[Stat.ContactZ],len=Math.hypot(dx,dz)||1
      cam.position.x+=dx/len*hit*.2;cam.position.z+=dz/len*hit*.2
      cam.fov-=hit*1.9
    }
    cam.updateProjectionMatrix()
    globe.position.copy(cam.position)
    cam.updateMatrixWorld()
  }
  let badFrames=0
  function paint(dt,photo=false){
    if(!small&&dt>.028&&dt<.12)badFrames++
    else badFrames=Math.max(0,badFrames-.25)
    if(badFrames>80 && quality>.85){
      quality=Math.max(.85,quality*.82);resize();badFrames=0
    }
    renderer.info.reset()
    if(photograph)photograph(scene,cam,game.stats,photo,photo?0:motionScale)
    else renderer.render(scene,cam)
    ink(game.stats,cam,bones[game.count])
  }
  return {renderer,scene,cam,bones,ghost,relics,map,sync,paint,equip}
}
