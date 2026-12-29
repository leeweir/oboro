import {Stat,Action,Attack} from '../web/schema.js'
import {createMatch} from '../web/core.js'
import {readFileSync} from 'node:fs'
export async function inspect(strategy='counter',verbose=false,frames=120*120) {
  const g=await createMatch(readFileSync('web/duel.wasm'))
  const s=g.stats
  g.sample()
  const record=[]
  let lock=0,phaseTime=0
  const kinds=new Set()
  for(let i=0;i<frames&&!s[Stat.Result];i++){
    let press=0,hold=strategy==='idle'?0:1,go=0
    lock-=1/120
    if(i===0&&strategy==='idle')go=1
    const defend=s[Stat.TimeToImpact]>0&&s[Stat.TimeToImpact]<=.218&&(s[Stat.BossAction]===Action.Windup||s[Stat.BossAction]===Action.Cleave)
    if(strategy==='counter'||strategy==='parry'||strategy==='dodge'){
      if(defend&&lock<0){
        press=s[Stat.BossAttack]===Attack.BloodMoon||strategy==='dodge'?2:4
        lock=.46
      } else if (strategy==='counter'&&s[Stat.Focus]===100&&s[Stat.ChangeTime]===0&&!defend&&i%12===0)press=8
    }
    g.advance(1/120,0,go,press,hold)
    g.sample()
    if(s[Stat.Cues]&64)kinds.add(s[Stat.BossAttack])
    if(s[Stat.Cues]&256)phaseTime=s[Stat.Elapsed]
    if(s[Stat.Cues]){
      record.push({t:s[Stat.Elapsed].toFixed(2),hp:s[Stat.PlayerHP],boss:s[Stat.BossHP],action:s[Stat.PlayerAction],enemy:s[Stat.BossAction],move:s[Stat.BossAttack],event:s[Stat.Cues]})
      if(verbose)console.log(record.at(-1))
    }
  }
  return {strategy,time:+s[Stat.Elapsed].toFixed(2),phaseTime:+phaseTime.toFixed(2),result:s[Stat.Result],hp:s[Stat.PlayerHP],boss:s[Stat.BossHP],parries:s[Stat.Parries],evades:s[Stat.Evades],hits:s[Stat.HitsTaken],arts:s[Stat.Arts],sequence:[...kinds].join('.')}
}
if(import.meta.url===new URL('file://'+process.argv[1]).href)console.table(await Promise.all(['idle','strike','parry','dodge','counter'].map(x=>inspect(x))))
