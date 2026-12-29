import {LayoutId,Stat,Bone,Joint,Spirit,Trail,Wave} from './schema.js'
export const Buttons={KeyJ:1,Space:2,ShiftLeft:2,ShiftRight:2,KeyK:4,KeyQ:8}
export const Cues={slash:1,hurt:2,hit:4,dodge:8,parry:16,cast:32,tell:64,block:128,rage:256,finish:512,perfect:1024,riposte:2048,glint:4096,breakGuard:8192,emerge:16384,draw:32768,rush:65536,sheathe:131072}
export async function createMatch(bytes){
  const {instance:{exports:f}}=await WebAssembly.instantiate(bytes,{env:{sinf:Math.sin,cosf:Math.cos,atan2f:Math.atan2}})
  if(!f.layoutId||(f.layoutId()>>>0)!==LayoutId||f.bones()!==Bone.Count)
    throw Error('Duel frame layout mismatch. Refresh the page or run npm run wasm.')
  f.__wasm_call_ctors()
  f.restart()
  const count=f.bones(),size=count*Joint.Stride*Joint.Actors
  const frame=new Float32Array(f.memory.buffer,f.sample(),size+Stat.Count)
  const poses=frame.subarray(0,size),stats=frame.subarray(size)
  const parents=new Int32Array(f.memory.buffer,f.parents(),count)
  const trail=new Float32Array(f.memory.buffer,f.ribbon(),Joint.Actors*Trail.Capacity*Trail.Stride)
  const companion=new Float32Array(f.memory.buffer,f.companion(),Spirit.Size)
  const spiritParents=new Int32Array(f.memory.buffer,f.spiritParents(),Spirit.Bones)
  const waves=new Float32Array(f.memory.buffer,f.waves(),Wave.Count*Wave.Stride)
  return {waves,companion,spiritParents,photo:f.photo,trail,advance:f.advance,sample:f.sample,reset:f.restart,skip:f.skip,stats,poses,parents,count}
}
