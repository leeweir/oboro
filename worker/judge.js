import {records} from '../web/trials/record.js'
const {decode,maxTicks}=records()

// One buffer per isolate. There is deliberately no await between copying the
// validated controls and reading the result back from WebAssembly.
export function referee(wasm){
  const {exports:f}=new WebAssembly.Instance(wasm,{env:{sinf:Math.sin,cosf:Math.cos,atan2f:Math.atan2}})
  const target=new Uint32Array(f.memory.buffer,f.controls(),maxTicks)
  return function judge(bytes,limit=maxTicks){
    const {code,ticks,result}=decode(bytes,limit,target)
    const address=f.replay(code,ticks)
    if(!address)return null
    const [outcome,parries,hits,best,evades,draws]=new Int32Array(f.memory.buffer,address,6)
    if(outcome!==result)return null
    return {code,ticks,result,parries,hits,best,evades,draws}
  }
}
