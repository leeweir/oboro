import {Cues,Stat,Bone,Action,Attack,Trail} from './schema.js'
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
  const uniforms={hue:{value:new T.Color(index?0xff340a:0x29beff)},boost:{value:1}}
  const mat=glow(uniforms,String.raw`
    varying vec2 st; uniform vec3 hue; uniform float boost;
    void main(){
      float x=clamp(st.x,.0,1.);
      float y=st.y;
      float taper=pow(max(.001,1.-x),.64);
      float roll=sin(x*8.4+7.*y)*.013*taper;
      float t=(.95-y+roll)/taper;
      float ghost=exp(-abs(t-.19)*9.)*.39;
      float wave=sin(118.*t+4.*sin(19.*t)+3.*x)*.39+.62;
      float edge=exp(-abs(t)*35.);
      float wide=exp(-abs(t)*9.);
      float splash=abs(t-.027);
      float white=exp(-splash*104.)+.34*exp(-abs(t+.009)*71.);
      float flare=pow(max(0.,sin(92.*t-4.*x)),19.)*ghost;
      vec3 radiance=hue*(.27*wide+ghost*.39+edge*.95+flare*wave*1.74)+vec3(1.,.953,.826)*white*1.4;
      gl_FragColor=vec4(radiance*boost,taper*smoothstep(-.041,.12,x)*.97);
      #include <colorspace_fragment>
    }`)
  const obj=add(owner,new T.Mesh(geometry,mat))
  obj.frustumCulled=false;obj.renderOrder=6;mat.forceSinglePass=true
  return s=>{
    let n=0
    for(;n<Trail.Capacity;n++){
      const offset=(index*Trail.Capacity+n)*Trail.Stride,k=n*6
      if(history[offset+Trail.Brightness]<=0)break
      for(let i=0;i<3;i++){
        const base=history[offset+i],tip=history[offset+i+Trail.Tip]
        positions[k+i]=base
        positions[k+i+3]=tip+(tip-base)*.068
      }
      const time=history[offset+Trail.Age]/history[offset+Trail.Lifetime]
      uv.set([time,0,time,1],4*n)
    }
    uniforms.boost.value=!index&&s[Stat.PlayerAction]===Action.Art?1.71:1.11
    update(n);obj.visible=n>1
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
    track.forEach(arc=>arc(s))
    const angle=-boss.rotation.y
    const w=danger?tau:s[Stat.BossAttack]===Attack.Spear?1.19:s[Stat.BossAttack]===Attack.HelmSplitter?1.72:2.85
    warning(boss.position,angle,s[Stat.AttackReach],w,danger?.97:.546,charge?.25+.58*charge:0,t,danger?red:gold)
    const risen=s[Stat.ChangeTime],q=smooth(risen,.31,1.83)
    const expanding=risen?q:cleave
    shock(boss.position,angle,risen?.34+10.7*expanding:s[Stat.AttackReach]*smooth(expanding,.01,.649),tau,1.18,
      risen?Math.sin(q*Math.PI):danger?Math.sin(Math.PI*expanding):0,t,risen&&s[Stat.Mirror]?azure:red,.029,.438)
    const alpha=smooth(cast,.251,.454)*(1-smooth(cast,.53,.886))
    magic(hero.position,0,.23+4.61*smooth(cast,.286,.799),tau,1.159,alpha*.895,t,azure,.219,.211)
    guard(hero.position,0,.3+(1-s[Stat.ParryFlash]/.612)*3.31,tau,.645,s[Stat.ParryFlash]*1.43,t,azure,.021,.074)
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
