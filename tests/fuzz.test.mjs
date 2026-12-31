import test from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {createMatch} from '../web/core.js'
import {Stat} from '../web/schema.js'
import {records} from '../web/trials/record.js'
import {referee} from '../worker/judge.js'

const wasm=readFileSync('web/duel.wasm'),refwasm=readFileSync('worker/referee.wasm')
const judge=referee(new WebAssembly.Module(refwasm))
const {pack,encode}=records()
function random(seed){
  let a=seed>>>0
  return ()=>{a|=0;a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}
}
const BUTTONS=[1,2,4,8,16]
test('seeded random input streams stay finite, deterministic and referee-compatible',async()=>{
  for(const seed of [1,7,19]){
    const rnd=random(seed),ticks=1800,code=4+seed%4
    const script=[]
    let x=0,y=0,held=0,pressed=0
    for(let i=0;i<ticks;i++){
      if(i%7===0){x=rnd()*2-1;y=rnd()*2-1;held=rnd()<.62?BUTTONS[Math.floor(rnd()*BUTTONS.length)]:0}
      pressed=rnd()<.12?BUTTONS[Math.floor(rnd()*BUTTONS.length)]&~held:0
      script.push({x,y,pressed,held})
    }
    const one=await createMatch(wasm),two=await createMatch(wasm)
    let result=0
    for(const g of [one,two]){g.configure(code);g.skip()}
    const controls=[]
    for(const inp of script){
      for(const g of [one,two]){
        g.advance(1/120,inp.x,inp.y,inp.pressed,inp.held);g.sample()
      }
      controls.push(pack(inp.x,inp.y,inp.pressed,inp.held))
      for(const v of one.stats)assert(Number.isFinite(v),'non-finite stat seed '+seed)
      for(const v of one.poses)assert(Number.isFinite(v),'non-finite pose seed '+seed)
      result=one.stats[Stat.Result]
      assert([-1,0,1].includes(result))
      if(result)break
    }
    assert.deepEqual(Array.from(one.stats),Array.from(two.stats),'determinism seed '+seed)
    if(result){
      const bytes=encode({code,result,controls})
      const verified=judge(bytes)
      assert(verified,'referee rejects seed '+seed)
      assert.equal(verified.result,result)
      assert.equal(verified.parries,one.stats[Stat.Parries])
      assert.equal(verified.hits,one.stats[Stat.HitsTaken])
      assert.equal(verified.best,one.stats[Stat.BestCombo])
      assert.equal(verified.evades,one.stats[Stat.Evades])
    }
  }
})
