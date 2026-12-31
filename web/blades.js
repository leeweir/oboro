import {Cues,Stat,Bone,Action,Attack,Trail,Lord} from './schema.js'
import * as T from 'three'

const tau=Math.PI*2
const add=(root,mesh)=>{root.add(mesh);return mesh}
const vector=(...p)=>new T.Vector3(...p)
const smooth=T.MathUtils.smoothstep
const vshader='varying vec2 st;void main(){st=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}'

function fan(count) {
  const geometry=new T.BufferGeometry(),index=[],positions=new Float32Array(count*6),uv=new Float32Array(count*4)
  for(let i=0;i<count;i++){
    let k=i*2
    if(i)index.push(k-2,k-1,k,k,k-1,k+1)
  }
  geometry.setIndex(index)
  geometry.setAttribute('position',new T.BufferAttribute(positions,3).setUsage(T.DynamicDrawUsage))
  geometry.setAttribute('uv',new T.BufferAttribute(uv,2).setUsage(T.DynamicDrawUsage))
  const update=n=>{
    geometry.setDrawRange(0,Math.max(0,6*(n-1)))
    geometry.attributes.position.needsUpdate=geometry.attributes.uv.needsUpdate=true
  }
  return {geometry,positions,uv,update}
}
function glow(uniforms,shader){
  return new T.ShaderMaterial({uniforms,transparent:true,depthWrite:false,side:T.DoubleSide,
    blending:T.AdditiveBlending,vertexShader:vshader,fragmentShader:shader})
}
function trail(owner,history,index){
  const {geometry,positions,uv,update}=fan(Trail.Capacity)
  const uniforms={hue:{value:new T.Color(index?0xff340a:0x29beff)},boost:{value:1},density:{value:1},
    widen:{value:1},ghost:{value:.55},core:{value:1}}
  const mat=glow(uniforms,String.raw`
    varying vec2 st; uniform vec3 hue; uniform float boost,density,ghost,core;
    void main(){
      float x=clamp(st.x,.0,1.);
      float y=st.y;
      float taper=pow(max(.001,1.-x),.64);
      float roll=sin(x*8.4+7.*y)*.013*taper;
      float t=(.95-y+roll)/taper;
      float phantom=exp(-abs(t-.19)*9.)*ghost;
      float wave=sin(118.*t+4.*sin(19.*t)+3.*x)*.39+.62;
      float edge=exp(-abs(t)*35.);
      float wide=exp(-abs(t)*9.);
      float splash=abs(t-.027);
      float white=exp(-splash*104.)+.34*exp(-abs(t+.009)*71.);
      float flare=pow(max(0.,sin(92.*t-4.*x)),19.)*phantom;
      vec3 radiance=hue*(.27*wide+phantom*.39+edge*.95+flare*wave*1.74)*density
        +vec3(1.,.953,.826)*white*1.4*core;
      gl_FragColor=vec4(radiance*boost,taper*smoothstep(-.041,.12,x)*.97*clamp(density,.45,1.35));
      #include <colorspace_fragment>
    }`)
  const obj=add(owner,new T.Mesh(geometry,mat))
  obj.frustumCulled=false;obj.renderOrder=6;mat.forceSinglePass=true
  return (_s,style)=>{
    let n=0
    const extra=.068+(style.widen-1)*1.35
    for(;n<Trail.Capacity;n++){
      const offset=(index*Trail.Capacity+n)*Trail.Stride,k=n*6
      if(history[offset+Trail.Brightness]<=0)break
      for(let i=0;i<3;i++){
        const base=history[offset+i],tip=history[offset+i+Trail.Tip]
        positions[k+i]=base
        positions[k+i+3]=tip+(tip-base)*extra
      }
      const time=history[offset+Trail.Age]/history[offset+Trail.Lifetime]
      uv.set([time,0,time,1],4*n)
    }
    uniforms.hue.value.setHex(style.hue)
    uniforms.boost.value=style.boost
    uniforms.density.value=style.density
    uniforms.widen.value=style.widen
    uniforms.ghost.value=style.ghost
    uniforms.core.value=style.core
    update(n);obj.visible=n>1
  }
}
// Each cut has its own signature in colour, width and afterimage so a sweep,
// a charged draw and a mirrored moon strike never read as one ribbon.
function ribbonStyle(s,index){
  if(!index){
    switch(s[Stat.PlayerAction]){
      case Action.Art:return {hue:0x63f2ff,boost:1.9,density:1.18,widen:1.24,ghost:.95,core:1.15}
      case Action.Iaido:
      case Action.StepCounter:return {hue:0xff4b1d,boost:2.05,density:1.22,widen:1.3,ghost:.5,core:1.3}
      case Action.Impale:return {hue:0xffb33a,boost:1.7,density:1.1,widen:1.14,ghost:.35,core:1.2}
      case Action.LastCut:return {hue:0xfff1c4,boost:2.5,density:1.28,widen:1.42,ghost:.75,core:1.45}
      case Action.Prepare:return {hue:0xffd27a,boost:.85,density:.72,widen:.92,ghost:.22,core:.8}
      case Action.Cut:
      case Action.Guard:{
        const variant=Math.trunc(s[Stat.PlayerVariant])%3
        if(variant===1)return {hue:0xff5a25,boost:1.5,density:1.08,widen:1.16,ghost:.4,core:1.05}
        if(variant===2)return {hue:0xffa126,boost:1.78,density:1.18,widen:1.26,ghost:.55,core:1.18}
        return {hue:0xffd79c,boost:1.28,density:1.02,widen:1.05,ghost:.32,core:1}
      }
      default:return {hue:0x29beff,boost:1.11,density:1,widen:1,ghost:.55,core:1}
    }
  }
  const act=s[Stat.BossAction],lord=Math.trunc(s[Stat.Opponent])
  if(act===Action.Invoke||act===Action.Ascend){
    const hue=lord===Lord.Yuki?0x66ddff:lord===Lord.Raijin?0x3dffc6:lord===Lord.Tengu?0xff6220:0xff2a0c
    return {hue,boost:1.85,density:1.16,widen:1.22,ghost:.7,core:1.2}
  }
  switch(Math.trunc(s[Stat.BossAttack])){
    case Attack.Backcut:return {hue:0xff4a1c,boost:1.62,density:1.12,widen:1.16,ghost:.45,core:1.12}
    case Attack.HelmSplitter:return {hue:0xff9625,boost:1.95,density:1.24,widen:1.32,ghost:.55,core:1.3}
    case Attack.BloodMoon:return {hue:0xff1c06,boost:2.35,density:1.34,widen:1.46,ghost:.85,core:1.5}
    case Attack.Spear:return {hue:0xffb248,boost:1.75,density:1.14,widen:1.1,ghost:.4,core:1.25}
    default:return {hue:0xff8a2d,boost:1.28,density:1.02,widen:1.04,ghost:.4,core:1}
  }
}
function wave(root,tint,warning=false){
  const {geometry,positions,uv,update}=fan(100)
  const uniforms={hue:{value:new T.Color(tint)},opacity:{value:1},tick:{value:0},mark:{value:warning?1:0}}
  const mat=glow(uniforms,String.raw`
    varying vec2 st;
    uniform vec3 hue; uniform float opacity,mark,tick;
    void main(){
      float y=1.-st.y;
      float x=st.x;
      float line=exp(-abs(y-.047)*71.);
      float sub=exp(-abs(y-.185)*127.);
      float gleam=pow(.5+.5*cos(94.247*x-tick*.29),13.);
      float rune=pow(.5+.5*sin(465.*x),33.)*exp(-abs(y-.248)*16.);
      float lobe=.21+.207*cos(31.4*x+tick*3.)+.22*sin(75.*x+tick*3.9);
      float strip=exp(-y*4.4)*(.12+gleam*.2+max(.01,lobe)*.43);
      vec3 c=hue*(.715*line+sub*.327+strip+rune*.61)+vec3(.81,.81,.65)*line*.37;
      c*=1.+(1.-mark)*.54;
      gl_FragColor=vec4(c,opacity);
      #include <colorspace_fragment>
    }`)
  const o=add(root,new T.Mesh(geometry,mat))
  o.frustumCulled=false;mat.forceSinglePass=true
  return (p,yaw,radius,arc,width,alpha,t,tint,height=.035,surge=0)=>{
    o.visible=alpha>.007
    if(!o.visible)return
    o.position.set(p.x,height,p.z)
    uniforms.opacity.value=alpha;uniforms.tick.value=t;uniforms.hue.value.setHex(tint)
    for(let i=0;i<100;i++){
      const u=i/99,angle=(u-.5)*arc+yaw,x=Math.sin(angle),z=-Math.cos(angle)
      const rise=(.36+.38*Math.cos(117*u+t)+.34*Math.sin(72*u+4*t))*surge
      const w=width*(1+rise*.42)
      positions.set([(radius-w)*x,.0,(radius-w)*z,radius*x,rise,radius*z],6*i)
      uv.set([u,0,u,1],4*i)
    }
    update(100)
  }
}
export function blades(stage,game){
  const {scene,map,bones}=stage
  const hero=bones[Bone.Root],boss=bones[game.count],track=[0,1].map(i=>trail(scene,game.trail,i))
  const red=0xff3311,gold=0xff962c,azure=0x19caff
  const warning=wave(scene,gold,true),shock=wave(scene,red),magic=wave(scene,azure),guard=wave(scene,azure)
  const light=(color)=>{
    const o=new T.Sprite(new T.SpriteMaterial({map,color,depthWrite:false,blending:T.AdditiveBlending,transparent:true}))
    return add(scene,o)
  }
  const flares=[light(0xffdc8b),light(0xfff4c8),light(0x8efcff),light(0xffe1a6),light(0xffffe2)]
  const tmp=vector()
  let flash=0
  const contact=vector()
  return (s,dt)=>{
    const event=s[Stat.Cues],t=s[Stat.Clock]
    const danger=s[Stat.BossAttack]===Attack.BloodMoon,charge=s[Stat.BossAction]===Action.Windup?s[Stat.BossProgress]:0
    const cleave=s[Stat.BossAction]===Action.Cleave?s[Stat.BossProgress]:0
    const cast=s[Stat.PlayerAction]===Action.Art?s[Stat.PlayerProgress]:0
    if(!s[Stat.Started])flash=0
    track.forEach((arc,i)=>arc(s,ribbonStyle(s,i)))
    const angle=-boss.rotation.y
    const w=danger?tau:s[Stat.BossAttack]===Attack.Spear?1.19:s[Stat.BossAttack]===Attack.HelmSplitter?1.72:2.85
    warning(boss.position,angle,s[Stat.AttackReach],w,danger?.97:.546,charge?.25+.58*charge:0,t,danger?red:gold)
    const risen=s[Stat.ChangeTime],q=smooth(risen,.31,1.83)
    const expanding=risen?q:cleave
    shock(boss.position,angle,risen?.34+10.7*expanding:s[Stat.AttackReach]*smooth(expanding,.01,.649),tau,1.18,
      risen?Math.sin(q*Math.PI):danger?Math.sin(Math.PI*expanding):0,t,risen&&s[Stat.Mirror]?azure:red,.029,.438)
    const alpha=smooth(cast,.251,.454)*(1-smooth(cast,.53,.886))
    magic(hero.position,0,.23+4.61*smooth(cast,.286,.799),tau,1.159,alpha*.895,t,azure,.219,.211)
    const parry=Math.min(1,s[Stat.ParryFlash]/.612)
    guard(hero.position,0,.3+(1-parry)**.62*4.7,tau,.79,Math.min(1,parry*1.7),t,0xd9ffff,.021,.19)
    // A second, slower white ring trails the guard flash like a struck bell.
    guard(hero.position,0,3.1+parry*2.4,tau,.31,parry*parry*.62,t,0xffffff,.014,.05)
    const point=bones[game.count+Bone.Katana].localToWorld(tmp.set(1.445,0,0))
    const flare=s[Stat.ParryWindow]?1.0:charge**4*.417
    const glint=(id,p,x,y,k,color)=>{
      const o=flares[id];o.position.copy(p);o.scale.set(x,y,1)
      o.material.opacity=k;o.visible=k>.002
      if(color)o.material.color.setHex(color)
    }
    glint(0,point,4.38,.119,flare,danger?red:gold)
    glint(1,point,.217,2,flare)
    if(event&(Cues.hurt|Cues.hit|Cues.dodge|Cues.parry)){
      flash=1
      contact.set(s[Stat.ContactX],s[Stat.ContactY],s[Stat.ContactZ])
      flares[2].material.color.setHex(event&Cues.parry?0x57faff:gold)
      flares[3].material.rotation=event&Cues.parry?.689:-.472
      flares[4].material.rotation=flares[3].material.rotation+1.76
    }
    flash=Math.max(0,flash-dt*4.63)
    glint(2,contact,6.15,.179,flash**2)
    glint(3,contact,4.39,.074,flash)
    glint(4,contact,1.95,.102,flash)
  }
}
