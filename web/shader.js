import {REVISION} from 'three'

// These are private MeshStandardMaterial shader hooks. Never silently render
// without a material effect if a future Three revision changes one of them.
export function replaceChunk(shader,include,replacement){
  const at=shader.indexOf(include)
  if(at<0||shader.indexOf(include,at+include.length)!==-1){
    throw Error('Three r'+REVISION+' expected one shader hook '+include)
  }
  return shader.slice(0,at)+replacement+shader.slice(at+include.length)
}
