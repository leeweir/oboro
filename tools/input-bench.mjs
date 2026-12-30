// Replay the same decision policy with a fixed input delay. This measures
// motor timing sensitivity only. It does not estimate human win rates.
import {readFileSync} from 'node:fs'
import {createMatch} from '../web/core.js'
import {Stat} from '../web/schema.js'
import {records} from '../web/trials/record.js'
import {rehearsal} from './rehearsal.mjs'
const binary=readFileSync('web/duel.wasm')
const codec=records()
export async function lag(code,delay,strategy='counter'){
  const g=await createMatch(binary)
  g.configure(code)
  g.sample()
  const s=g.stats,action=rehearsal(strategy),queue=[]
  const delayTicks=Math.round(.12*delay)
  for(let i=0;i<120*150&&!s[Stat.Result];i++){
    queue.push(codec.pack(...action(s,i)))
    g.control(queue.length>delayTicks?queue.shift():0)
    g.sample()
  }
  return {code,delay:delayTicks,result:s[Stat.Result],hp:s[Stat.PlayerHP],enemy:s[Stat.BossHP],
    time:+s[Stat.Elapsed].toFixed(2),hits:s[Stat.HitsTaken],parries:s[Stat.Parries],
    dodges:s[Stat.Evades],avoided:s[Stat.Avoided],invoked:s[Stat.Invocations]}
}
if(import.meta.url===new URL('file://'+process.argv[1]).href){
  const results=[]
  for(let code=0;code<12;code++){
    const hp={code}
    for(const millis of [0,50,90,125,150,175,200,230]){
      const r=await lag(code,millis)
      hp[millis+'ms']=r.result===1?r.hp:r.result===-1?'loss':'timeout'
    }
    hp['hold only']=(await lag(code,0,'strike')).result
    results.push(hp)
  }
  console.log('Surviving health by input delay. Hold only is the win/loss sign.')
  console.table(results)
}
