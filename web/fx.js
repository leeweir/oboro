import {Stat,Bone,Action,Joint,Spirit,Wave} from './schema.js'
import {blades} from './blades.js'
import * as T from 'three'
import {halo} from './stage.js'
const vec=(...x)=>new T.Vector3(...x)
const rnd=(a,b)=>a+(b-a)*Math.random()
const pi=Math.PI, tau=pi*2
function mapleGeometry(){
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
export function effects(stage,game){
  const {scene,bones,map}=stage
  const hero=bones[Bone.Root],boss=bones[game.count]
  const traces=blades(stage,game)
  const flash=halo(scene,map,0xff9a31,4,.3,0,0,0)
  const danger=halo(scene,map,0xff1804,2.7,.1,0,0,0)
  const sparks=new T.InstancedMesh(new T.OctahedronGeometry(1),new T.MeshBasicMaterial({transparent:true,blending:T.AdditiveBlending,depthWrite:false}),128)
  const petals=new T.InstancedMesh(mapleGeometry(),new T.MeshBasicMaterial({side:T.DoubleSide,vertexColors:true}),181)
  scene.add(sparks,petals)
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
  let impact=0
  function burst(p,n,c){
    for(let i=0;i<n;i++){
      const velocity=vec(rnd(-1,1),rnd(-.44,1.35),rnd(-1,1)).normalize().multiplyScalar(rnd(1.3,9))
      streaks.push({start:p.clone(),v:velocity,t:0,length:rnd(.07,.33),ttl:rnd(.22,.69),color:new T.Color(i%4?c:0xfff7bf)})
    }
    streaks=streaks.slice(-128)
  }
  const axis=vec(0,1,0),tmp=vec()
  return dt=>{
    const s=game.stats,t=s[Stat.Clock],event=s[Stat.Cues]
    if(event&(4|16|128|2)){
      let c=event&16?0x5afcff:event&2?0xff2800:0xff961a
      flash.position.set(s[Stat.ContactX],1.29,s[Stat.ContactZ]);flash.material.color.setHex(c);impact=1
      burst(flash.position,event&16?95:46,c)
    }
    if(event&8)burst(vec(hero.position.x,.19,hero.position.z),21,0x6defff)
    if(event&256)burst(boss.position,100,0xff4b17)
    if(event&512)burst(flash.position,87,0xff9921)
    if(s[Stat.Ash]>.11&&s[Stat.Ash]<.97&&dt>0){
      const rise=2.864-s[Stat.Ash]*3.204
      for(let i=0;i<4;i++){
        const at=vec(boss.position.x+rnd(-.382,.382),rise+rnd(-.091,.091),boss.position.z+rnd(-.324,.324))
        streaks.push({start:at,v:vec(rnd(-1.6,1.6),rnd(1.3,4.8),rnd(-1.6,1.6)),t:0,length:rnd(.017,.142),ttl:rnd(.31,.93),
          color:new T.Color(i%2?0xffeb74:0xff430b)})
      }
      streaks=streaks.slice(-128)
    }
    if(event&131072)burst(bones[Bone.Saya].getWorldPosition(tmp),14,0x7dd7ff)
    if(event&32)burst(vec(hero.position.x,.86,hero.position.z),60,0x5eefff)
    if(!s[Stat.Started]){streaks=[];impact=0}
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
    wind.forEach(([x,y,z,v,w],i)=>{
      const h=(y+9-t*v*.58%9)%9
      body.position.set((x+t*v)%22-11+1.23*s[Stat.Eclipse]*Math.sin(i+t*2.2)-.279*Math.sin(2.8*t+z),h,z+Math.sin(t*v*.68+i))
      body.rotation.set(t*v*3+i,Math.sin(i+t)*3,t*2+i)
      body.scale.setScalar(w*Math.min(1,h*4));body.updateMatrix();petals.setMatrixAt(i,body.matrix)
    })
    petals.instanceMatrix.needsUpdate=true
    haze.forEach((o,i)=>{o.position.x=Math.sin(t*.092+i)*9;o.material.color.setHex(s[Stat.Eclipse]>.59?0xaa4632:0x5594bf);o.material.opacity=.186+.096*Math.sin(t*.4+i)})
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
