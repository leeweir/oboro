import {Cues,Stat,Bone,Action,Joint,Spirit,Wave,Lord} from './schema.js'
import {sigilEffects} from './sigils.js'
import {blades} from './blades.js'
import * as T from 'three'
import {halo} from './stage.js'
const vec=(...x)=>new T.Vector3(...x)
const rnd=(a,b)=>a+(b-a)*Math.random()
import {realmEffects,mapleGeometry} from './realm.js'
export function effects(stage,game,reduced=()=>false){
  const {scene,bones,map}=stage
  const hero=bones[Bone.Root],boss=bones[game.count]
  const traces=blades(stage,game)
  const flash=halo(scene,map,0xff9a31,4,.3,0,0,0)
  const danger=halo(scene,map,0xff1804,2.7,.1,0,0,0)
  const sparks=new T.InstancedMesh(new T.OctahedronGeometry(1),new T.MeshBasicMaterial({transparent:true,blending:T.AdditiveBlending,depthWrite:false}),128)
  const petals=new T.InstancedMesh(mapleGeometry(),new T.MeshBasicMaterial({side:T.DoubleSide,vertexColors:true}),181)
  scene.add(sparks,petals)
  // Boss wind-up embers / feathers / ice / storm arcs gather toward the body.
  const aura=new T.InstancedMesh(new T.OctahedronGeometry(1),
    new T.MeshBasicMaterial({transparent:true,blending:T.AdditiveBlending,depthWrite:false,opacity:0}),96)
  aura.frustumCulled=false
  scene.add(aura)
  const auraTint=new T.Color()
  // Leaves lifted by a dash, a heavy cleave or the moon fox's leap.
  const gustLeaves=new T.InstancedMesh(mapleGeometry(),new T.MeshBasicMaterial({
    side:T.DoubleSide,vertexColors:true,transparent:true,opacity:.96,depthWrite:false}),72)
  gustLeaves.frustumCulled=false
  for(let i=0;i<gustLeaves.count;i++)gustLeaves.setColorAt(i,new T.Color(i%3===0?0xff8a3c:0xcf3212).multiplyScalar(rnd(.68,1.18)))
  scene.add(gustLeaves)
  const gusts=[]
  const body=new T.Object3D()
  const wind=[]
  for(let i=0;i<petals.count;i++){
    wind.push([rnd(0,22),rnd(.2,9),rnd(-11,7),rnd(.43,1.34),rnd(.026,.099)])
    petals.setColorAt(i,new T.Color(i%3===0?0xff7631:0xc52b12).multiplyScalar(rnd(.46,1.05)))
  }
  let streaks=[]
  const dust=new T.BufferGeometry()
  const dustPos=new Float32Array(300*3),dustColor=new Float32Array(dustPos.length)
  for(let i=0;i<dustPos.length;i+=3){
    dustPos.set([rnd(-11,11),rnd(.28,7.2),rnd(-11.5,10)],i)
    dustColor.set(i%4===0?[.32,.79,.99]:[1,.42,.087],i)
  }
  const motes=dustPos.slice()
  dust.setAttribute('position',new T.BufferAttribute(dustPos,3));dust.setAttribute('color',new T.BufferAttribute(dustColor,3))
  const particles=new T.Points(dust,new T.PointsMaterial({map,vertexColors:true,transparent:true,blending:T.AdditiveBlending,opacity:.93,depthWrite:false,size:.176}))
  scene.add(particles)
  const droplets=new T.InstancedMesh(new T.OctahedronGeometry(1),new T.MeshBasicMaterial({color:0x93dcf1,blending:T.AdditiveBlending,transparent:true,opacity:.654,depthWrite:false}),128)
  droplets.frustumCulled=false
  scene.add(droplets)
  function splash(){
    let count=0
    const rings=game.waves
    for(let k=0;k<Wave.Count;k++){
      const t=rings[k*Wave.Stride+Wave.Age]
      if(t>.585)continue
      const power=k===Wave.Splash?1.66:1
      for(let n=0;n<(k===Wave.Splash?47:14);n++){
        const j=n+k*47,angle=j*2.399
        const speed=(.45+.58*Math.cos(j*5.18)**2)*power
        const impulse=(.646+.856*Math.sin(j*29.3)**2)*power
        const h=.014+t*(impulse-4.905*t)
        if(h<.004)continue
        const span=(.087+t*speed)*power,a=Math.cos(angle),b=Math.sin(angle)
        body.position.set(rings[k*Wave.Stride]+span*a,h,rings[k*Wave.Stride+1]+span*b)
        tmp.set(a*speed*power,impulse-9.81*t,b*speed*power)
        const w=(.004+.004*Math.cos(j)**2)*Math.min(1,h*39)
        body.scale.set(w,w+tmp.length()*.006,w)
        body.quaternion.setFromUnitVectors(axis,tmp.normalize())
        body.updateMatrix()
        droplets.setMatrixAt(count++,body.matrix)
      }
    }
    droplets.count=count
    droplets.instanceMatrix.needsUpdate=true
  }
  const haze=[]
  for(let i=0;i<12;i++){
    const fog=halo(scene,map,0x4a92ce,1,.32,rnd(-10,10),rnd(.08,.78),rnd(-10,-6.44))
    fog.scale.set(rnd(7,14),rnd(1,2.6),1)
    haze.push(fog)
  }
  // Yuki's breath condenses around the mask while she is still standing.
  const breath=[]
  for(let i=0;i<6;i++){
    const o=halo(scene,map,0xb8ecff,.6,.0,0,0,0)
    breath.push(o)
  }
  const toward=(from,to)=>{
    const dx=to.x-from.x,dz=to.z-from.z,l=Math.hypot(dx,dz)||1
    return {x:dx/l,z:dz/l}
  }
  function kickLeaves(point,dir,count,power=1){
    const n=reduced()?Math.ceil(count*.3):count
    for(let i=0;i<n;i++){
      const a=rnd(-.95,.95),sp=rnd(.55,2.75)*power
      const c=Math.cos(a),s=Math.sin(a)
      gusts.push({x:point.x+rnd(-.55,.55),y:rnd(.06,.95),z:point.z+rnd(-.55,.55),
        vx:(dir.x*c-dir.z*s)*sp+rnd(-.45,.45),vy:rnd(.65,2.65)*power,
        vz:(dir.x*s+dir.z*c)*sp+rnd(-.45,.45),
        t:0,ttl:rnd(.72,1.6),spin:rnd(-5.2,5.2),scale:rnd(.42,1.08),rot:rnd(0,6.28)})
    }
    if(gusts.length>72)gusts.splice(0,gusts.length-72)
  }
  let impact=0
  function burst(p,n,c){
    for(let i=0;i<n;i++){
      const velocity=vec(rnd(-1,1),rnd(-.44,1.35),rnd(-1,1)).normalize().multiplyScalar(rnd(1.3,9))
      streaks.push({start:p.clone(),v:velocity,t:0,length:rnd(.07,.33),ttl:rnd(.22,.69),color:new T.Color(i%4?c:0xfff7bf)})
    }
    streaks=streaks.slice(-128)
  }
  const axis=vec(0,1,0),tmp=vec()
  const casts=sigilEffects(scene,game)
  const realm=realmEffects(stage,game,burst)
  return (dt,quiet=false)=>{
    const s=game.stats,t=s[Stat.Clock],event=s[Stat.Cues]
    realm(s)
    casts()
    if(event&(Cues.hit|Cues.parry|Cues.block|Cues.hurt)){
      let c=event&Cues.parry?0x5afcff:event&Cues.hurt?0xff2800:0xff961a
      flash.position.set(s[Stat.ContactX],s[Stat.ContactY],s[Stat.ContactZ]);flash.material.color.setHex(c);impact=1
      burst(flash.position,event&Cues.parry?95:46,c)
    }
    if(event&Cues.dodge){
      burst(vec(hero.position.x,.19,hero.position.z),21,0x6defff)
      kickLeaves(hero.position,toward(boss.position,hero.position),14,1.05)
    }
    if(event&Cues.slash){
      const bossCleave=s[Stat.BossAction]===Action.Cleave
      const heroArt=s[Stat.PlayerAction]===Action.Art
      if(heroArt)kickLeaves(hero.position,toward(hero.position,boss.position),16,1.2)
      else if(s[Stat.PlayerAction]===Action.Cut)kickLeaves(hero.position,toward(hero.position,boss.position),7,.72)
      if(bossCleave)kickLeaves(boss.position,toward(boss.position,hero.position),13,1.1)
    }
    const winter=s[Stat.Opponent]===Lord.Yuki,storm=s[Stat.Opponent]===Lord.Raijin
    if(event&Cues.rage)burst(boss.position,100,winter?0x71c8ff:storm?0x42ffc5:0xff4b17)
    if(event&Cues.finish){burst(flash.position,87,0xff9921);kickLeaves(boss.position,{x:0,z:1},22,1.35)}
    if(event&Cues.judgement){
      burst(boss.position,138,0xfff0d4)
      kickLeaves(boss.position,{x:0,z:-1},18,1.5)
    }
    if(event&Cues.cast){
      burst(vec(hero.position.x,.86,hero.position.z),60,0x5eefff)
      kickLeaves(hero.position,toward(hero.position,boss.position),15,1.18)
    }
    if(s[Stat.Ash]>.11&&s[Stat.Ash]<.97&&dt>0){
      const rise=2.864-s[Stat.Ash]*3.204
      for(let i=0;i<4;i++){
        const at=vec(boss.position.x+rnd(-.382,.382),rise+rnd(-.091,.091),boss.position.z+rnd(-.324,.324))
        streaks.push({start:at,v:vec(rnd(-1.6,1.6),rnd(1.3,4.8),rnd(-1.6,1.6)),t:0,length:rnd(.017,.142),ttl:rnd(.31,.93),
          color:new T.Color(i%2?0xffeb74:0xff430b)})
      }
      streaks=streaks.slice(-128)
    }
    if(event&Cues.sheathe)burst(bones[Bone.Saya].getWorldPosition(tmp),14,0x7dd7ff)
    if(!s[Stat.Started]){streaks=[];impact=0;gusts.length=0}
    impact=Math.max(0,impact-dt*5.9)
    flash.material.opacity=impact
    if(game.companion[Spirit.Glow]>.045&&!(s[Stat.Result]>0&&s[Stat.EndTime]>1.956)){
      const id=game.count*Joint.Actors,f=game.companion[Spirit.Phase],end=f>.704
      for(let i=0;i<3;i++){
        const joint=bones[id+(end?i*5+1:Spirit.FirstTailTip+i*Spirit.TailStride)]
        if(Math.random()<(end?.84:.47))burst(joint.getWorldPosition(tmp),end?4:1,0x78efff)
      }
    }
    splash()
    traces(s,dt)
    danger.position.copy(boss.position);danger.position.y+=.38
    danger.material.opacity=s[Stat.BossAction]===Action.Windup?.14+.46*s[Stat.BossProgress]:0
    // Boss wind-up: a distinct gathering aura in each guardian's own element.
    const bossAction=s[Stat.BossAction],lord=Math.trunc(s[Stat.Opponent])
    const windPower=Math.max(bossAction===Action.Windup?s[Stat.BossProgress]:0,
      bossAction===Action.Invoke?s[Stat.BossProgress]*.72:0)*(s[Stat.Started]&&!s[Stat.Result]?1:0)
    const chargeAura=windPower>.012
    aura.visible=chargeAura
    if(chargeAura){
      const hue=lord===Lord.Yuki?0x8fe9ff:lord===Lord.Raijin?0x50ffd0:lord===Lord.Tengu?0xff7826:0xff4a16
      aura.material.opacity=Math.min(.92,windPower*(.7+.35*Math.sin(t*9)))
      const spin=t*(.55+.16*lord)
      for(let i=0;i<aura.count;i++){
        const phase=i*2.399+spin
        const u=(i*.618+t*(.42+.13*lord))%1
        const radius=(1-u)*(1.1+.95*windPower)
        const y=.14+u*(1.9+1.25*windPower)+Math.sin(t*2.4+i)*.09
        body.position.set(boss.position.x+Math.cos(phase)*radius,y,boss.position.z+Math.sin(phase)*radius)
        const size=(.011+.031*windPower)*(1-u*.52)
        if(lord===Lord.Yuki)body.scale.set(size*.55,size*2.05,size*.55)
        else if(lord===Lord.Tengu)body.scale.set(size*2.0,size*.34,size*.72)
        else if(lord===Lord.Raijin)body.scale.set(size*1.85,size*.42,size*.42)
        else body.scale.setScalar(size)
        body.rotation.set(t*3.1+i,i*.7,t*2.3+i*.3)
        body.updateMatrix();aura.setMatrixAt(i,body.matrix)
        aura.setColorAt(i,auraTint.setHex(i%5===0?0xfff3d4:hue))
      }
      aura.instanceMatrix.needsUpdate=true
      if(aura.instanceColor)aura.instanceColor.needsUpdate=true
    }
    // Lifted maple leaves track their own short ballistic dance.
    const leafDt=dt*(.55+.45*s[Stat.SlowMotion])*(quiet?.55:1)
    for(let i=gusts.length-1;i>=0;i--){
      const o=gusts[i]
      o.t+=leafDt
      if(o.t>=o.ttl){gusts.splice(i,1);continue}
      const drag=Math.exp(-leafDt*1.25)
      o.vx=o.vx*drag+Math.sin(t*2.3+o.rot)*leafDt*1.35
      o.vz=o.vz*drag+Math.cos(t*2.1+o.rot)*leafDt*1.49
      o.vy=o.vy*drag-leafDt*1.35
      o.x+=o.vx*leafDt;o.y=Math.max(.025,o.y+o.vy*leafDt);o.z+=o.vz*leafDt
      o.rot+=o.spin*leafDt
    }
    gustLeaves.count=gusts.length
    gusts.forEach((o,i)=>{
      const fade=Math.min(1,o.t/.08)*(1-Math.max(0,(o.t-o.ttl+.28)/.28))
      body.position.set(o.x,o.y,o.z)
      body.rotation.set(o.rot,o.rot*.71+o.t*2.1,o.rot*.37)
      body.scale.setScalar(o.scale*Math.max(.001,fade))
      body.updateMatrix();gustLeaves.setMatrixAt(i,body.matrix)
    })
    gustLeaves.instanceMatrix.needsUpdate=true
    gustLeaves.visible=gusts.length>0
    // Cold breath around Yuki's mask; fades out with the ash.
    breath.forEach((o,i)=>{
      const live=winter&&s[Stat.Started]&&!s[Stat.Result]&&s[Stat.Ash]<.97
      o.visible=live
      if(!live)return
      const k=(t*.44+i*.167)%1
      const drift=(.15+.18*i)*k
      o.position.set(boss.position.x+Math.sin(i*2.1)*.19+Math.cos(i*3.1)*drift,
        1.34+.24*Math.sin(i*1.3)+.32*k,boss.position.z+Math.cos(i*2.3)*.19+Math.sin(i*3.7)*drift)
      const sc=.42+1.15*k
      o.scale.set(sc,sc*.82,1)
      o.material.opacity=(.045+.13*windPower+.05*(1-windPower))*Math.sin(k*pi)*(1-s[Stat.Ash]*.7)
    })
    wind.forEach(([x,y,z,v,w],i)=>{
      const h=(y+9-t*v*.58%9)%9
      body.position.set((x+t*v)%22-11+1.23*s[Stat.Eclipse]*Math.sin(i+t*2.2)-.279*Math.sin(2.8*t+z),h,z+Math.sin(t*v*.68+i))
      body.rotation.set(t*v*3+i,Math.sin(i+t)*3,t*2+i)
      body.scale.setScalar(w*Math.min(1,h*4));body.updateMatrix();petals.setMatrixAt(i,body.matrix)
    })
    petals.instanceMatrix.needsUpdate=true
    haze.forEach((o,i)=>{o.position.x=Math.sin(t*.092+i)*9;o.material.color.setHex(s[Stat.Dawn]>.34?0xffca95:s[Stat.Realm]>.52?0x36cfde:s[Stat.Eclipse]>.59?(winter?0x79cef9:storm?0x37b4a5:0xaa4632):0x5594bf);o.material.opacity=.186+.096*Math.sin(t*.4+i)})
    for(let i=0;i<dustPos.length;i+=3){
      dustPos[i]=motes[i]+.49*Math.sin(t*.56+i)
      dustPos[i+1]=motes[i+1]+.47*Math.cos(t*.47+i)
    }
    dust.attributes.position.needsUpdate=true
    streaks=streaks.filter(o=>(o.t+=dt*(.155+.68*s[Stat.SlowMotion]))<o.ttl)
    sparks.count=streaks.length
    streaks.forEach(({start,v,t,length,ttl,color},i)=>{
      let size=1-t/ttl
      body.position.copy(start).addScaledVector(v,t);body.position.y-=t*t*6.7
      tmp.copy(v);tmp.y-=13.4*t
      body.quaternion.setFromUnitVectors(axis,tmp.normalize())
      body.scale.set(.015*size,length*size,.015*size)
      body.updateMatrix();sparks.setMatrixAt(i,body.matrix);sparks.setColorAt(i,color)
    })
    sparks.instanceMatrix.needsUpdate=true
    if(sparks.instanceColor)sparks.instanceColor.needsUpdate=true
    sparks.frustumCulled=petals.frustumCulled=false
  }
}
