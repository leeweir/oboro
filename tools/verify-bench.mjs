import {readFileSync} from 'node:fs'
import {createMatch} from '../web/core.js'
import {Stat} from '../web/schema.js'
import {rehearsal} from './rehearsal.mjs'
import {records} from '../web/trials/record.js'
import {referee} from '../worker/judge.js'
import {deepStrictEqual} from 'node:assert/strict'
const {maxTicks,pack,encode,daily,dailyDay}=records()

export async function capture(code=4,strategy='counter',rest=0){
  const g=await createMatch(readFileSync('web/duel.wasm')),s=g.stats
  g.configure(code);g.sample()
  const controls=[],action=rehearsal(strategy)
  for(let i=0;i<maxTicks&&!s[Stat.Result];i++){
    const input=s[Stat.LastStand]&&rest>0?(--rest,0):pack(...action(s,i))
    controls.push(input)
    g.control(input);g.sample()
  }
  const stats={code,ticks:controls.length,result:s[Stat.Result],parries:s[Stat.Parries],hits:s[Stat.HitsTaken],best:s[Stat.BestCombo],evades:s[Stat.Evades],draws:s[Stat.Quickdraws]}
  const bytes=encode({code,controls,result:stats.result,opening:true})
  return {stats,bytes,controls}
}
if(import.meta.url===new URL('file://'+process.argv[1]).href){
  const module=new WebAssembly.Module(readFileSync('worker/referee.wasm'))
  const verify=referee(module),table=[]
  for(const [code,pause] of [[4,0],[5,0],[6,0],[7,0],[daily(dailyDay(Date.now())),0],[4,8400],[4,15600],[4,36000]]){
    const {stats,bytes}=await capture(code,'counter',pause)
    const times=[]
    for(let run=0;run<80;run++){
      const t=performance.now()
      const result=verify(bytes)
      times.push(performance.now()-t)
      deepStrictEqual(result,stats)
    }
    const cold=times.shift()
    times.sort((a,b)=>a-b)
    table.push({code,seconds:(stats.ticks/120).toFixed(1),bytes:bytes.length,first:cold.toFixed(3),p50:times[39].toFixed(3),p95:times[75].toFixed(3),worst:times.at(-1).toFixed(3)})
  }
  console.table(table)
}
