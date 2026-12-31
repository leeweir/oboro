import {Bone,Joint,Relic} from './schema.js'
import {replaceChunk} from './shader.js'
import * as T from "three"
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js'
import materials from '../Content/Stage/Materials.json'

const files=import.meta.glob('../Content/Stage/Surfaces/*.{jpg,png}',{eager:true,query:'?url',import:'default'})
const scalarToLinear=Float32Array.from({length:256},(_,i)=>T.ColorManagement.colorSpaceToWorking(new T.Color(i/255,0,0),T.SRGBColorSpace).r)
const path=new URL('../Content/Stage/Warriors.meshbin.gz',import.meta.url)
const otherLords=[
  new URL('../Content/Stage/Tengu.meshbin.gz',import.meta.url),
  new URL('../Content/Stage/Yuki.meshbin.gz',import.meta.url),
  new URL('../Content/Stage/Raijin.meshbin.gz',import.meta.url)
]
const spirit=new URL('../Content/Stage/Spirit.meshbin.gz',import.meta.url)
const sakasa=new URL('../Content/Stage/Ruins.meshbin.gz',import.meta.url)
export const atmo={time:{value:0},realm:{value:0},dawn:{value:0},flow:{value:0},eclipse:{value:0},spectre:{value:0},ash:{value:0},kick:{value:new T.Vector3()}}
export async function decompress(url){
  const response=await fetch(url)
  if(!response.ok)throw Error('Scene asset missing '+url)
  const bytes=await response.arrayBuffer()
  if(new Uint8Array(bytes)[0]!==31)return bytes
  return new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()
}
export function decode(buffer){
  let off=0
  const header=size=>{const v=new Int32Array(buffer,off,size);off+=size*4;return v}
  const [magic,parts,lights]=header(3)
  if(magic!==0x4f425232)throw new Error('模型格式错误')
  const groups=new Map()
  const view=new DataView(buffer),words=new Uint8Array(buffer)
  const fromHalf=T.DataUtils.fromHalfFloat
  for(let i=0;i<parts;i++){
    const bone=view.getInt32(off,true),mat=view.getInt32(off+4,true),n=view.getInt32(off+8,true),count=view.getInt32(off+12,true)
    off+=16
    const geo=new T.BufferGeometry(),pos=new Float32Array(3*n),normals=new Int8Array(3*n),colors=new Float32Array(3*n),uv=new Float32Array(2*n)
    for(let j=0;j<n;j++,off+=24){
      for(let axis=0;axis<3;axis++){
        pos[3*j+axis]=view.getFloat32(off+axis*4,true)
        normals[3*j+axis]=words[off+12+axis]
        colors[3*j+axis]=scalarToLinear[words[off+20+axis]]
      }
      uv[2*j]=fromHalf(view.getUint16(off+16,true))
      uv[2*j+1]=fromHalf(view.getUint16(off+18,true))
    }
    const indices=n<65536?new Uint16Array(count):new Uint32Array(count)
    for(let j=0;j<count;j++){
      indices[j]=n<65536?view.getUint16(off,true):view.getUint32(off,true)
      off+=indices.BYTES_PER_ELEMENT
    }
    geo.setAttribute('position',new T.BufferAttribute(pos,3))
    geo.setAttribute('normal',new T.BufferAttribute(normals,3,true))
    geo.setAttribute('uv',new T.BufferAttribute(uv,2))
    geo.setAttribute('color',new T.BufferAttribute(colors,3))
    geo.setIndex(new T.BufferAttribute(indices,1))
    const key=bone*100+mat
    if(!groups.has(key))groups.set(key,{bone,mat,meshes:[]})
    groups.get(key).meshes.push(geo)
  }
  const lamps=[]
  for(let i=0;i<lights*4;i++,off+=4)lamps.push(view.getFloat32(off,true))
  return {groups,lamps:new Float32Array(lamps)}
}
let cache
async function pbr(){
  const loader=new T.TextureLoader()
  const maps={}
  await Promise.all(Object.entries(files).map(async ([file,url])=>{
    const name=file.split('/').pop().split('.')[0]
    const tex=await loader.loadAsync(url)
    if(name.endsWith('_C'))tex.colorSpace=T.SRGBColorSpace
    tex.wrapS=tex.wrapT=T.RepeatWrapping
    tex.anisotropy=4
    maps[name]=tex
  }))
  return maps
}
function material(id,actor,maps){
  const {normal,map,metal,rough,scale}=materials.materials[id]
  const found=map&&maps[map+'_C']
  const params={vertexColors:true,side:T.DoubleSide,color:new T.Color(scale,scale,scale)}
  if(found)params.map=found
  if(id===2)return new T.MeshBasicMaterial(params)
  if(normal&&maps[map+'_N']){
    params.normalMap=maps[map+'_N'];params.normalScale=new T.Vector2(normal,normal)
  }
  const mat=new T.MeshStandardMaterial({...params,roughness:rough,metalness:metal})
  mat.userData.actor=actor
  mat.userData.surface=id
  if(maps[map+'_R']){
    mat.roughnessMap=maps[map+'_R']
    mat.roughness=map==='blue_metal_plate'?1:Math.min(1,rough*1.41)
    if(id!==10){mat.aoMap=mat.roughnessMap;mat.aoMapIntensity=.53}
  }
  mat.customProgramCacheKey=()=>String(id)+'-'+actor
  mat.onBeforeCompile=s=>{
    s.uniforms.ash=atmo.ash
    s.uniforms.force=atmo.flow
    s.uniforms.timer=atmo.time
    s.uniforms.spectre=atmo.spectre
    s.uniforms.eclipse=atmo.eclipse
    s.uniforms.kick=atmo.kick
    s.vertexShader='uniform float timer; uniform float eclipse; uniform vec3 kick; varying vec3 obj;\n'+s.vertexShader
    let vs='obj=position;'
    if(id===0||id===8||id===11||id===12){
      // Cloth, sleeves, hair and feathers take a short damped ripple from
      // parries, hits and dashes instead of moving as rigid shells.
      vs+=`
      float cling=smoothstep(.12,.94,uv.y);
      float tremor=kick.x*sin(timer*15.7+position.y*11.3+position.x*7.1)
        +kick.y*sin(timer*10.1+uv.y*13.+position.z*8.3);
      transformed+=normal*clamp(tremor,-1.7,1.7)*cling*.031;
      transformed.x+=kick.z*cling*sin(timer*6.1+uv.y*8.7)*.026;
    `}
    if(id===8){
      s.vertexShader='uniform float force;\n'+s.vertexShader
      vs+=`
      float power=pow(max(0.,1.-uv.y),1.75)*(.87+.86*force);
      transformed.x+=power*(.106*sin(timer*2.8+uv.y*3.+uv.x*2.4)-.045);
      transformed.z+=power*(.096*cos(timer*3.2+8.*uv.y+uv.x*7.));
      transformed.y+=power*.061*cos(timer*2.51+uv.y*4.-uv.x*2.0);
    `}
    if(id===4)vs+=`
      float gust=sin(position.x*.93+position.z*.84+timer*1.63);
      float phase=position.y+position.z+timer*1.9;
      float force=smoothstep(.25,5.,position.y)*(.92+eclipse*1.5);
      transformed.x+=force*(.087*gust+.049*sin(phase));
      transformed.y+=force*(.076*sin(position.x*1.66+phase));
    `
    s.vertexShader=replaceChunk(s.vertexShader,'#include <begin_vertex>','#include <begin_vertex>\n'+vs)
    s.fragmentShader='varying vec3 obj; uniform float eclipse; uniform float spectre;\n'+s.fragmentShader
    if(id===0||id===5||id===3||id===12||map==='blue_metal_plate'){
      const factor=map==='blue_metal_plate'?'(.39+10.0*patternColor.g)':id===0||id===12?'(.22+1.53*patternColor.r)':id===5?'(.21+.782*patternColor.r+.42*patternColor.g)':'(.064+.543*patternColor.r+.25*patternColor.g)'
      s.fragmentShader=replaceChunk(s.fragmentShader,'#include <map_fragment>',`
        vec3 patternColor=texture2D(map,vMapUv).rgb;
        diffuseColor.rgb*=${factor};
      `)
    }
    if(id===8||id===0||id===7||id===12){
      s.fragmentShader=replaceChunk(s.fragmentShader,'#include <roughnessmap_fragment>',`#include <roughnessmap_fragment>
        float pattern=sin(vMapUv.y*871.)*sin(vMapUv.x*913.);
        roughnessFactor=clamp(roughnessFactor+.08*pattern,.32,.89);
        diffuseColor.rgb*=1.+.048*pattern;
      `)
    }
    if(id===1||id===13||id===14){
      s.fragmentShader=replaceChunk(s.fragmentShader,'#include <roughnessmap_fragment>',`#include <roughnessmap_fragment>
        float patchy=sin(247.*obj.y+8.*sin(28.*obj.x)+cos(obj.z*63.));
        roughnessFactor=clamp(roughnessFactor*.81+.133+.068*patchy,.223,.713);
        diffuseColor.rgb*=.98+patchy*.074;
      `)
    }
    if(actor===1){
      s.vertexShader='varying vec3 lacquerPoint;\n'+replaceChunk(s.vertexShader,'#include <project_vertex>',`
        lacquerPoint=(modelMatrix*vec4(transformed,1.)).xyz;
        #include <project_vertex>
      `)
      s.fragmentShader='varying vec3 lacquerPoint;uniform float ash;\n'+replaceChunk(s.fragmentShader,'#include <opaque_fragment>',`
        if(ash>0.0001){
          vec3 u=lacquerPoint;
          float wisps=.104*sin(22.*u.x+4.*sin(11.*u.z))+.063*cos(43.*u.y+11.*u.x+u.z*23.)+.039*sin(127.*u.z+172.*u.x);
          float remain=2.864-3.204*ash-u.y+wisps;
          if(remain<0.)discard;
          outgoingLight+=vec3(6.17,1.26,.144)*(1.-smoothstep(.0,.114,remain));
        }
        #include <opaque_fragment>
      `)
    }
    if(actor===2){
      s.fragmentShader=replaceChunk(s.fragmentShader,'#include <clipping_planes_fragment>',`#include <clipping_planes_fragment>
        float grain=fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))));
        if(grain>spectre)discard;`)
      s.fragmentShader=replaceChunk(s.fragmentShader,'#include <opaque_fragment>',`
        float haze=pow(1.-abs(dot(normalize(vViewPosition),normal)),1.78);
        outgoingLight=outgoingLight*.373+diffuseColor.rgb*${id===18?'2.1':id===17?'.273':'.453'}+vec3(.071,.419,1.248)*haze*${id===19?'.14':'.93'};
        #include <opaque_fragment>
      `)
    }
    if(actor<0)s.fragmentShader=replaceChunk(s.fragmentShader,'#include <clipping_planes_fragment>',`#include <clipping_planes_fragment>
      float veil=smoothstep(1.04,2.55,length(vViewPosition));
      if(veil<.999&&fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))>veil)discard;`)
    if(actor>=0)s.fragmentShader=replaceChunk(s.fragmentShader,'#include <opaque_fragment>',`
      float fresnel=pow(max(0.,1.-abs(dot(normalize(vViewPosition),normal))),3.4);
      vec3 rim=mix(vec3(.12,.43,.62),vec3(.95,.096,.012),eclipse);
      outgoingLight+=rim*fresnel*smoothstep(-.62,.64,normal.x+normal.y+.22)*.58;
      #include <opaque_fragment>
    `)
  }
  return mat
}
// A single masked surface shares all geometry with the living guardian.
function silvered(){
  return new T.ShaderMaterial({
    uniforms:{age:{value:-1}},side:T.DoubleSide,vertexColors:true,
    vertexShader:`
    varying vec3 p,v,n,paint;
    void main(){
      p=(modelMatrix*vec4(position,1.)).xyz;
      vec4 view=modelViewMatrix*vec4(position,1.);
      n=normalMatrix*normal;v=-view.xyz;paint=color;
      gl_Position=projectionMatrix*view;
    }`,
    fragmentShader:`
    varying vec3 p,v,n,paint;
    uniform float age;
    void main(){
      float coverage=smoothstep(.018,.217,age)*(1.-smoothstep(1.055,1.44,age));
      float grain=fract(dot(floor(p*71.),vec3(.5757,.2719,-.3571)));
      if(p.y<.002||grain>.854*coverage)discard;
      float rim=pow(max(0.,1.-abs(dot(normalize(n),normalize(v)))),2.1);
      float line=pow(.5+.5*cos(p.y*14.3-11.*age+.7*sin(p.x*7.3-p.z*7.)),11.);
      float light=.38+rim*1.89+.281*line+.24*step(.91,age);
      gl_FragColor=vec4(vec3(.021,.149,.272)+light*vec3(.147,.922,1.386)*(.499+.721*paint),1.);
      #include <colorspace_fragment>
    }`
  })
}
export async function assemble(scene,game,worldPath){
  const load=url=>decompress(url).then(decode)
  const [actors,fox,world,court,maps]=await Promise.all([load(path),load(spirit),worldPath?load(worldPath):null,worldPath?load(sakasa):null,cache??=pbr()])
  const bones=[],palette=[],ghost=[],relics=[],glass=silvered()
  for(let k=0;k<Bone.Aureole;k++){
    const joint=new T.Group()
    if(!k)joint.scale.setScalar(1.17)
    ;(k?ghost[game.parents[k]]:scene).add(joint)
    ghost.push(joint)
  }
  ghost[0].visible=false
  for(let k=0;k<Relic.Count;k++){
    const part=new T.Group()
    scene.add(part)
    relics.push(part)
  }
  for(let i=0;i<game.count*Joint.Actors;i++){
    const parent=game.parents[i%game.count],joint=new T.Group()
    if(parent<0 && i)joint.scale.setScalar(1.17)
    const anchor=parent<0?scene:bones[i-i%game.count+parent]
    anchor.add(joint);bones.push(joint)
  }
  const foxRoot=game.count*Joint.Actors
  for(const parent of game.spiritParents){
    const joint=new T.Group()
    ;(parent<0?scene:bones[foxRoot+parent]).add(joint)
    bones.push(joint)
  }
  const costumes=[[],[],[],[]]
  let active=0
  function addPart({bone,mat,meshes},isRuin=false,lord=0){
    const actor=isRuin?-1:bone>=foxRoot?2:Math.floor(bone/game.count),index=(actor+1)*20+mat
    const m=palette[index]??=material(mat,actor,maps)
    const obj=new T.Mesh(meshes.length===1?meshes[0]:mergeGeometries(meshes),m)
    obj.castShadow=mat!==2 && (bone>=0||mat===3||mat===5||mat===6)
    obj.receiveShadow=mat!==2
    const anchor=isRuin?relics[bone]:bone>=0?bones[bone]:scene
    anchor.add(obj)
    const k=bone-game.count
    if(actor===1){costumes[lord].push(obj);obj.visible=lord===active}
    if(actor===1&&!lord&&k<ghost.length)ghost[k].add(new T.Mesh(obj.geometry,glass))
  }
  for(const set of [actors,fox,world,court])set?.groups.forEach(part=>addPart(part,set===court))
  const loads=[Promise.resolve()]
  async function equip(lord){
    if(active===lord)return
    if(!loads[lord]){
      loads[lord]=load(otherLords[lord-1]).then(set=>set.groups.forEach(p=>addPart(p,false,lord)))
        .catch(e=>{loads[lord]=null;throw e})
    }
    await loads[lord]
    for(const obj of costumes[active])obj.visible=false
    for(const obj of costumes[lord])obj.visible=true
    active=lord
  }
  return {palette,bones,ghost,glass,relics,lights:world?.lamps,equip}
}
export function studioLight(scene,renderer){
  // Procedural HDR environment for reflections on aged lacquer and gilt edging.
  const W=384,H=192,data=new Uint16Array(W*H*4)
  for(let y=0;y<H;y++)for(let x=0;x<W;x++){
    const u=x/W,v=y/H
    const spot=(a,b,w,h)=>Math.exp(-(((u-a)/w)**2+((v-b)/h)**2))
    let rim=2.2*spot(.321,.61,.078,.046)+6*spot(.321,.61,.022,.015)+.26*Math.max(.13,v)
    let warm=1.72*(spot(.067,.49,.038,.103)+spot(.717,.48,.025,.068))
    const c=[rim*.41+warm,rim*.93+warm*.49,rim*1.42+warm*.23,1]
    for(let n=0;n<4;n++)data[(y*W+x)*4+n]=T.DataUtils.toHalfFloat(c[n])
  }
  const tex=new T.DataTexture(data,W,H,T.RGBAFormat,T.HalfFloatType)
  tex.mapping=T.EquirectangularReflectionMapping;tex.needsUpdate=true
  const pmrem=new T.PMREMGenerator(renderer)
  const light=pmrem.fromEquirectangular(tex)
  scene.environment=light.texture
  scene.environmentIntensity=.71
  pmrem.dispose();tex.dispose()
}
