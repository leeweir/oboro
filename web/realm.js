import * as T from 'three'
import {Action,Bone,Stat,Joint,Spirit} from './schema.js'
import {Cues} from './core.js'

const smooth=T.MathUtils.smoothstep
const vec=(...a)=>new T.Vector3(...a)
const add=(scene,mesh)=>{scene.add(mesh);return mesh}
const additive={depthWrite:false,transparent:true,blending:T.AdditiveBlending}
export function mapleGeometry(){
  const vertices=[[0,.118,.24]],colors=[[1.92,1.72,1.25]],index=[]
  const half=[[-.021,-.442],[-.04,0],[-.46,-.071],[-.623,-.052],[-.44,.12],[-.51,.179],[-.282,.18],
    [-.54,.274],[-.684,.39],[-.627,.428],[-.84,.568],[-.455,.506],[-.401,.56],[-.167,.383],[-.201,.699],[-.11,.662],[0,1.013]]
  for(const [x,y] of [...half,...half.slice(0,-1).reverse().map(([x,y])=>[-x,y])]){
    vertices.push([x,.045*y-.24*Math.abs(x),y])
    colors.push([.8+.26*y,.68+y*.31,.56+y*.2])
    if(vertices.length>2)index.push(0,vertices.length-2,vertices.length-1)
  }
  index.push(0,vertices.length-1,1)
  const g=new T.BufferGeometry()
  g.setAttribute('position',new T.Float32BufferAttribute(vertices.flat(),3))
  g.setAttribute('color',new T.Float32BufferAttribute(colors.flat(),3))
  g.setIndex(index);g.computeVertexNormals()
  return g
}

// Drops scatter across a fixed volume. They stop in world space when
// the procession arrives, so a photo orbit retains the depth of the rain.
function suspendedRain(scene){
  const count=658
  const geo=new T.InstancedBufferGeometry().copy(new T.PlaneGeometry(1,1))
  const seeds=new Float32Array(4*count)
  for(let i=0;i<count;i++)seeds.set([i*11.6769%24.57-12.28,i*4.2721%7.82,12.49-i*8.7931%24.98,(i*217%661)/661],4*i)
  geo.setAttribute('origin',new T.InstancedBufferAttribute(seeds,4))
  geo.instanceCount=count
  const weather=new T.Vector4(),climate=new T.Vector4()
  const rain=add(scene,new T.Mesh(geo,new T.ShaderMaterial({
    ...additive,uniforms:{weather:{value:weather},climate:{value:climate}},
    vertexShader:`
      attribute vec4 origin;
      uniform vec4 weather,climate;
      varying vec2 st;varying float heat;
      void main(){
        float k=origin.w,m=weather.z;
        float h=mod(origin.y-weather.x*(7.13+2.41*k),7.82);
        vec3 p=vec3(origin.x+.141*h+climate.x*(.35+.62*h),h+.04,origin.z+climate.y*(.35+.62*h));
        vec4 view=modelViewMatrix*vec4(p,1.);
        heat=weather.w*(.127+m*(.713+.361*sin(2.94*weather.y+k*113.)))*smoothstep(.88,1.5,-view.z);
        st=uv-.5;
        view.xy+=vec2(position.x+position.y*.289*(1.-m),position.y)*mix(vec2(.009,.224),vec2(.057,.067),m)*(.61+.72*k);
        gl_Position=projectionMatrix*view;
      }`,
    fragmentShader:`
      varying vec2 st;varying float heat;
      uniform vec4 weather;
      void main(){
        float r=length(st);
        float core=mix((.5-st.y)*2.,exp(-r*7.)+.4*exp(-abs(st.y)*37.),weather.z);
        gl_FragColor=vec4(.276,.827,1.,heat*(1.-smoothstep(.19,.5,r))*core);
        #include <colorspace_fragment>
      }`
  })))
  rain.frustumCulled=false
  return s=>{
    const t=s[Stat.Clock]
    weather.set(s[Stat.RainTime],t,s[Stat.Realm],(1-s[Stat.Dawn])*(1-.784*s[Stat.Monochrome]))
    const dash=s[Stat.PlayerAction]===Action.Dash?Math.sin(Math.PI*s[Stat.PlayerProgress]):0
    const art=s[Stat.PlayerAction]===Action.Art?Math.sin(Math.PI*s[Stat.PlayerProgress]):0
    const cleave=s[Stat.BossAction]===Action.Cleave?Math.sin(Math.PI*s[Stat.BossProgress]):0
    const gx=Math.sin(s[Stat.CameraYaw])*(dash*.75+art*.5)+cleave*.35
    const gz=Math.cos(s[Stat.CameraYaw])*(dash*.75+art*.5)-cleave*.3
    climate.set(gx,gz,s[Stat.Eclipse],s[Stat.ParryFlash])
    rain.visible=weather.w>.01
  }
}
export function realmEffects(stage,game,burst){
  const {scene,map,bones,ghost}=stage
  const rain=suspendedRain(scene)
  const hero=bones[0],boss=bones[game.count]
  const halo=(tint,w,h)=>{
    const o=add(scene,new T.Sprite(new T.SpriteMaterial({map,color:tint,...additive})))
    o.scale.set(w,h,1)
    return (pos,gain)=>{o.visible=gain>.003;if(o.visible){o.material.opacity=gain;o.position.copy(pos)}}
  }
  const hilt=halo(0x78ffff,2.2,1.28),star=halo(0xffffff,3.21,.103)
  const arm=halo(0xffbc44,2.07,1.72),spirit=halo(0x42dcff,4.57,3.92)
  const flash=halo(0xffb326,3.56,.56)
  const line=add(scene,new T.Mesh(new T.PlaneGeometry(1,1),new T.MeshBasicMaterial({
    ...additive,side:T.DoubleSide,color:0xbdffff
  })))
  const target=vec(),up=vec(0,1,0)
  const bolts=new T.InstancedMesh(new T.OctahedronGeometry(1),new T.MeshBasicMaterial({...additive,color:0x98f8ff}),96)
  bolts.frustumCulled=false
  scene.add(bolts)
  const matrix=new T.Object3D(),a=vec(),b=vec(),direction=vec()
  function ray(start,end,width){
    direction.subVectors(end,start)
    matrix.position.lerpVectors(start,end,.5)
    matrix.scale.set(width,direction.length()*.53,width)
    matrix.quaternion.setFromUnitVectors(up,direction.normalize())
    matrix.updateMatrix();bolts.setMatrixAt(bolts.count++,matrix.matrix)
  }
  return s=>{
    const t=s[Stat.Clock],act=s[Stat.PlayerAction],events=s[Stat.Cues]
    rain(s)
    bolts.count=0
    const level=act===Action.Prepare?s[Stat.Charge]:0
    bones[Bone.Saya].getWorldPosition(target)
    hilt(target,level*.76);star(target,level)
    if(level>.011)for(let i=0;i<37;i++){
      const u=(i*.618+t*1.59)%1,angle=i*2.399+t*.584
      a.set(Math.cos(angle),Math.cos(i*.69)*.416,Math.sin(angle))
      b.copy(a).multiplyScalar(1.11-.94*u).add(target)
      a.multiplyScalar(.95-.92*u).add(target)
      ray(a,b,.006*level*Math.sin(u*Math.PI))
    }
    const bind=s[Stat.BindAge]
    const opacity=smooth(bind,.11,.37)*(1-smooth(bind,1.01,1.5))
    if(opacity>.01&&game.companion[Spirit.Glow]>.01){
      const fox=bones[game.count*Joint.Actors].position
      a.copy(fox)
      for(let i=1;i<=44;i++){
        const u=i/44,k=t*4.29+u*9.61
        b.set(Math.cos(k)*.52,-.41+.83*u,Math.sin(k)*.52).add(boss.position)
        b.lerp(fox,1-smooth(u,0,.421))
        ray(a,b,.009*opacity);a.copy(b)
      }
    }
    if(bolts.count)bolts.instanceMatrix.needsUpdate=true
    const n=s[Stat.ActiveArm]
    if(n>=0)bones[game.count+Bone.HighLeftBlade+3*n].getWorldPosition(target)
    arm(target,n<0?0:.28+.61*s[Stat.BossProgress])
    if(events&Cues.sever)burst(bones[game.count+Bone.HighLeftFore+3*s[Stat.SeverArm]].getWorldPosition(target),56,0xff9223)
    if(events&Cues.rift)burst(boss.position,114,0x8deaff)
    if(events&Cues.judgement)burst(boss.position,112,0xe0ffff)
    if(events&Cues.echoStrike)burst(target.set(s[Stat.EchoX],1.08,s[Stat.EchoZ]),48,0x6dedff)
    const u=s[Stat.EchoT],q=s[Stat.PlayerProgress]
    spirit(ghost[0].position,.39*smooth(u,0,.116)*(1-smooth(u,.996,1.317)))
    line.visible=false
    flash(target,0)
    if(u>.851&&u<1.269){
      const dx=s[Stat.EchoDX],dz=s[Stat.EchoDZ]
      line.visible=true
      line.position.set(s[Stat.EchoX],1.08,s[Stat.EchoZ])
      line.rotation.y=Math.atan2(-dz,dx)
      line.scale.set(27,.035,1)
      line.material.opacity=smooth(u,.851,1)*(1-smooth(u,1,1.269))
    }else if([Action.StepCounter,Action.Impale,Action.Iaido].includes(act)){
      const alpha=smooth(q,.08,.35)*(1-smooth(q,.37,.816))
      a.lerpVectors(hero.position,boss.position,.5)
      a.y+=act===Action.StepCounter?-.66:.03
      flash(a,alpha)
      line.visible=alpha>.01
      line.position.copy(a)
      line.rotation.y=hero.rotation.y+(act===Action.Iaido?0:Math.PI*.5)
      line.scale.set(act===Action.Iaido?6.2:3.26,.022,1)
      line.material.opacity=alpha*.741
    }
  }
}

// A foreground pass keeps only these maples and the cut vermilion.
// Using the renderer's canvas also preserves them on a saved photograph.
export function finalInk(renderer){
  const scene=new T.Scene(),camera=new T.OrthographicCamera(-1,1,1,-1,.1,10)
  camera.position.z=3
  const leaves=add(scene,new T.InstancedMesh(mapleGeometry(),new T.MeshBasicMaterial({
    color:0xec2608,vertexColors:true,side:T.DoubleSide,depthWrite:false,depthTest:false,transparent:true
  }),29))
  leaves.frustumCulled=false
  const obj=new T.Object3D(),stroke=add(scene,new T.Mesh(new T.PlaneGeometry(1,1),new T.MeshBasicMaterial({
    color:0xff3210,transparent:true,depthWrite:false,depthTest:false
  })))
  const stroke2=add(scene,new T.Mesh(new T.PlaneGeometry(1,1),new T.MeshBasicMaterial({
    color:0xffe0b4,transparent:true,depthWrite:false,depthTest:false
  })))
  const center=vec(),fract=x=>x-Math.floor(x)
  return (s,cam,boss)=>{
    const fade=s[Stat.Monochrome]
    if(fade<.001)return
    const t=s[Stat.JudgementAge],cut=s[Stat.FinalTime]-s[Stat.FinalImpact],release=smooth(cut,-.034,.89)
    const aspect=cam.aspect
    camera.left=-aspect;camera.right=aspect;camera.updateProjectionMatrix()
    leaves.material.opacity=fade*(1-.86*release)
    leaves.count=0
    for(let i=0;i<29;i++){
      const seed=fract(.618034*i+.319),bias=fract(.3813+i*.41421)
      const u=seed+(seed-.5)*release*.92
      const v=.117+.71*bias+.027*Math.sin(i*13.84+t*.66)+release*(bias-.5)
      if(u>.297&&u<.677&&v>.21&&v<.77)continue
      obj.position.set((u*2-1)*aspect,1-2*v,0)
      obj.scale.setScalar((.011+.056*fract(i*.3831)**2)*(1+release*.92))
      obj.rotation.set(Math.PI*.5+i*.013,2.39996*i+t*.129+release*i*.16,0)
      obj.updateMatrix()
      leaves.setMatrixAt(leaves.count++,obj.matrix)
    }
    leaves.instanceMatrix.needsUpdate=true
    stroke.visible=cut>-.051&&cut<.586
    if(stroke.visible){
      center.copy(boss.position).project(cam)
      const end=smooth(cut,-.051,.046),x=aspect*(end-1)
      stroke.position.set(x,center.y+(x-center.x)*.142,0)
      stroke.rotation.z=.141
      stroke.scale.set(2.026*aspect*end,(12-9*end)*.0024,1)
      stroke.material.opacity=smooth(cut,-.051,.009)*(1-smooth(cut,.074,.586))
    }
    stroke2.visible=cut>-.02&&cut<.75
    if(stroke2.visible){
      center.copy(boss.position).project(cam)
      const end=smooth(cut,.0,.16),x=aspect*(1-end)
      stroke2.position.set(x,center.y-(x-center.x)*.09,0)
      stroke2.rotation.z=-.081
      stroke2.scale.set(1.85*aspect*end,(5.5+3*end)*.0018,1)
      stroke2.material.opacity=smooth(cut,-.02,.04)*(1-smooth(cut,.2,.75))*.72
    }
    const auto=renderer.autoClear
    renderer.autoClear=false
    renderer.render(scene,camera)
    renderer.autoClear=auto
  }
}
