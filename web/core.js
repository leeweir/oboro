import {Button,LayoutId,Stat,Bone,Joint,Spirit,Trail,Wave,Relic} from './schema.js'
export {Cues} from './schema.js'
export const Buttons=Object.freeze({KeyJ:Button.Strike,Space:Button.Evade,ShiftLeft:Button.Evade,ShiftRight:Button.Evade,KeyK:Button.Deflect,KeyQ:Button.Special,KeyL:Button.Heavy})
export async function createMatch(bytes){
  const {instance:{exports:f}}=await WebAssembly.instantiate(bytes,{env:{sinf:Math.sin,cosf:Math.cos,atan2f:Math.atan2}})
  if(!f.framing||!f.layoutId||(f.layoutId()>>>0)!==LayoutId||f.bones()!==Bone.Count)
    throw Error('Duel frame layout mismatch. Refresh the page or run npm run wasm.')
  f.__wasm_call_ctors()
  f.restart()
  const count=f.bones(),size=count*Joint.Stride*Joint.Actors
  const frame=new Float32Array(f.memory.buffer,f.sample(),size+Stat.Count)
  const poses=frame.subarray(0,size),stats=frame.subarray(size)
  const ruins=new Float32Array(f.memory.buffer,f.ruins(),Relic.Count*Relic.Stride)
  const echo=new Float32Array(f.memory.buffer,f.echo(),count*Joint.Stride)
  const parents=new Int32Array(f.memory.buffer,f.parents(),count)
  const trail=new Float32Array(f.memory.buffer,f.ribbon(),Joint.Actors*Trail.Capacity*Trail.Stride)
  const companion=new Float32Array(f.memory.buffer,f.companion(),Spirit.Size)
  const spiritParents=new Int32Array(f.memory.buffer,f.spiritParents(),Spirit.Bones)
  const waves=new Float32Array(f.memory.buffer,f.waves(),Wave.Count*Wave.Stride)
  const shot=new Float32Array(f.memory.buffer,f.framing(0),3)
  const framing=aspect=>{f.framing(aspect);return shot}
  const marks=new Float32Array(f.memory.buffer,f.glyphs(),15*f.glyphLimit())
  const rgb=new Uint32Array(marks.buffer,marks.byteOffset,marks.length)
  const sigils={marks,rgb,limit:f.glyphLimit(),count:f.glyphCount}
  return {sigils,configure:f.selectTrial,control:f.control,startAt:f.startAt,startTime:f.startTime,opening:f.opening,framing,ruins,echo,waves,companion,spiritParents,photo:f.photo,trail,advance:f.advance,sample:f.sample,reset:f.restart,skip:f.skip,practice:f.practice,drill:f.drill,stats,poses,parents,count}
}
