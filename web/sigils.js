import * as T from 'three'

// Each quad is drawn directly from the authoritative simulation. Use a single
// streaming draw call, including snow, the flight lane and lightning branches.
export function sigilEffects(scene,{sigils}){
  const {marks,rgb,limit}=sigils
  const geometry=new T.BufferGeometry(),index=[]
  const vertices=new T.BufferAttribute(new Float32Array(12*limit),3).setUsage(T.DynamicDrawUsage)
  const colors=new T.BufferAttribute(new Float32Array(16*limit),4).setUsage(T.DynamicDrawUsage)
  for(let n=0;n<limit*4;n+=4)index.push(n,n+1,n+2,n,n+2,n+3)
  geometry.setIndex(index)
  geometry.setAttribute('position',vertices)
  geometry.setAttribute('color',colors)
  const material=new T.MeshBasicMaterial({vertexColors:true,side:T.DoubleSide,transparent:true,
    depthWrite:false,blending:T.AdditiveBlending,toneMapped:false,forceSinglePass:true})
  const mesh=new T.Mesh(geometry,material)
  mesh.frustumCulled=false
  mesh.renderOrder=4
  scene.add(mesh)
  const dye=new T.Color()
  return ()=>{
    const count=sigils.count()
    mesh.visible=!!count
    if(!count)return
    for(let i=0;i<count;i++){
      const start=15*i
      dye.setHex(rgb[start+12]).multiplyScalar(2.33)
      for(let j=0;j<4;j++){
        const p=start+j*3
        vertices.setXYZ(4*i+j,marks[p],marks[p+1],marks[p+2])
        colors.setXYZW(4*i+j,dye.r,dye.g,dye.b,marks[start+(j<2?13:14)])
      }
    }
    geometry.setDrawRange(0,6*count)
    for(const attribute of [vertices,colors]){
      attribute.clearUpdateRanges()
      attribute.addUpdateRange(0,count*4*attribute.itemSize)
      attribute.needsUpdate=true
    }
  }
}
