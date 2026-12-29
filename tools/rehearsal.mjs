// Offline input rehearsal for Blender and regression tests. Uses the same
// actions and sampled state as a human. There is no simulation override.
import {Stat,Action,Attack} from '../web/schema.js'
import {Buttons} from '../web/core.js'

export function rehearsal(strategy='counter'){
  let lock=0,direction=0,charged=false
  const aggressive=['counter','reel','locked'].includes(strategy)
  const evade=strategy==='dodge'
  const defensive=aggressive||evade||strategy==='parry'
  return (s,i)=>{
    let press=0,held=strategy==='idle'?0:Buttons.KeyJ,x=0,y=0
    lock-=1/120
    if(!i&&!held)y=1
    if(!defensive)return [x,y,press,held]
    if(s[Stat.LastStand]){
      if(s[Stat.JudgementAge]>.974&&!s[Stat.FinalTime])press=Buttons.KeyJ
      return [0,0,press,0]
    }
    const t=s[Stat.TimeToImpact],kind=s[Stat.BossAttack]
    const defend=t>0&&t<=.218
    const echo=s[Stat.EchoT]
    if(echo>=0&&echo<=1&&strategy!=='locked'){
      if(!direction)direction=s[Stat.EchoZ]*s[Stat.EchoDX]-s[Stat.EchoX]*s[Stat.EchoDZ]>0?1:-1
      held=0
      x=echo>.199&&echo<.611?direction:0
      if(strategy==='reel'&&echo>.31&&echo<.46&&s[Stat.DashCooldown]<=0&&s[Stat.Energy]>=24)press=Buttons.Space
    }else{
      direction=0
      if(defend&&lock<=0){
        press=kind===Attack.BloodMoon||evade?Buttons.Space:Buttons.KeyK
        if(aggressive&&kind===Attack.Spear){press=Buttons.Space;y=1}
        lock=.46
      }else if(s[Stat.Exposed]>0&&s[Stat.Exposed]<1.36&&!s[Stat.ChangeTime]){
        held=0
        if(i%14===0)press=Buttons.KeyJ
      }else if(strategy==='reel'&&!charged&&s[Stat.Elapsed]<2){
        if(s[Stat.Quickdraws])charged=true
        else if(!i||s[Stat.PlayerAction]===Action.Idle){press=held=Buttons.KeyL}
        else held=s[Stat.Charge]===1?0:Buttons.KeyL
      }else if(aggressive&&s[Stat.Focus]===100&&s[Stat.ChangeTime]===0&&!defend&&i%12===0)
        press=Buttons.KeyQ
    }
    return [x,y,press,held]
  }
}
