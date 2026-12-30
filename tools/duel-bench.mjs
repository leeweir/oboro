import {rehearsal} from './rehearsal.mjs'
import {Stat,Cues} from '../web/schema.js'
import {createMatch} from '../web/core.js'
import {readFileSync} from 'node:fs'
export async function inspect(strategy='counter',verbose=false,frames=120*120,code=4) {
  const g=await createMatch(readFileSync('web/duel.wasm'))
  g.configure(code)
  const s=g.stats
  g.sample()
  const record=[]
  let phaseTime=0,mirrorTime=0,severed=0
  const act=rehearsal(strategy)
  const kinds=new Set()
  for(let i=0;i<frames&&!s[Stat.Result];i++){
    g.advance(1/120,...act(s,i))
    g.sample()
    if(s[Stat.Cues]&Cues.tell)kinds.add(s[Stat.BossAttack])
    if(s[Stat.Cues]&Cues.rift)mirrorTime=s[Stat.Elapsed]
    if(s[Stat.Cues]&Cues.sever)severed++
    if(s[Stat.Cues]&Cues.rage)phaseTime=s[Stat.Elapsed]
    if(s[Stat.Cues]){
      record.push({t:s[Stat.Elapsed].toFixed(2),hp:s[Stat.PlayerHP],boss:s[Stat.BossHP],action:s[Stat.PlayerAction],enemy:s[Stat.BossAction],move:s[Stat.BossAttack],event:s[Stat.Cues]})
      if(verbose)console.log(record.at(-1))
    }
  }
  return {strategy,code,bossID:s[Stat.Opponent],spells:s[Stat.Invocations],avoided:s[Stat.Avoided],time:+s[Stat.Elapsed].toFixed(2),phaseTime:+phaseTime.toFixed(2),mirrorTime:+mirrorTime.toFixed(2),
    severed,seals:s[Stat.Seals],executions:s[Stat.Executions],result:s[Stat.Result],hp:s[Stat.PlayerHP],boss:s[Stat.BossHP],parries:s[Stat.Parries],evades:s[Stat.Evades],hits:s[Stat.HitsTaken],arts:s[Stat.Arts],sequence:[...kinds].join('.')}
}
if(import.meta.url===new URL('file://'+process.argv[1]).href)console.table(await Promise.all(['idle','strike','parry','dodge','counter','reel','locked'].map(x=>inspect(x))))
