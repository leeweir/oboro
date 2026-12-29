import {Stat,Bone,Action,Attack,Spirit} from '../web/schema.js'
import {createMatch} from '../web/core.js'
import {readFileSync,writeFileSync} from 'node:fs'
const game=await createMatch(readFileSync("web/duel.wasm"))
const frames=[],controls=[],companions=[],markers=[]
game.reset()
let lock=0
const s=game.stats
let flagged=new Set()
function mark(label){
  if(flagged.has(label))return
  flagged.add(label)
  markers.push([frames.length,label])
}
for(let i=0;i<120*75;i++){
  if(i%4===0){
    frames.push(Array.from(game.poses))
    controls.push(Array.from(s))
    companions.push(game.companion[Spirit.Glow]>.0001?Array.from(game.companion):null)
    mark('序 · 拔刀')
    if(s[Stat.Clock]>1.36)mark('狐面')
    if(s[Stat.Clock]>=1.65)mark('赤鬼')
    if(s[Stat.Clock]>=4.44)mark('月影神社')
    if(s[Stat.PlayerAction]===Action.Art&&s[Stat.PlayerProgress]>.42)mark('月影斩')
    if(s[Stat.ParryFlash]>.4)mark('弹反')
    if(s[Stat.ChangeTime]>1.23)mark('血月 · 修罗')
    if(s[Stat.Rage]&&s[Stat.BossAttack]===Attack.BloodMoon&&s[Stat.BossProgress]>.52)mark('横扫')
    if(s[Stat.Result]===1)mark('终 · 斩')
    if(s[Stat.EndTime]>2.36)mark('归鞘')
    if(s[Stat.EndTime]>3.396)mark('归灵 · 同礼')
    if(s[Stat.EndTime]>=s[Stat.EndingLength])break
  }
  let press=0,go=i>=593
  if(go){
    lock-=1/120
    let defend=s[Stat.TimeToImpact]>0&&s[Stat.TimeToImpact]<=.218&&(s[Stat.BossAction]===Action.Windup||s[Stat.BossAction]===Action.Cleave)
    if(defend&&lock<=0){press=s[Stat.BossAttack]===Attack.BloodMoon?2:4;lock=.46}
    else if(s[Stat.Focus]>=100&&!s[Stat.ChangeTime]&&!defend&&Math.round(s[Stat.Elapsed]*120)%12===0)press=8
  }
  game.advance(1/120,0,0,press,go?1:0)
  game.sample()
}
if(s[Stat.Result]!==1||!s[Stat.Rage])throw Error('Pose reel incomplete')
writeFileSync('.tools/pose.json',JSON.stringify({layout:{Stat,Bone,Spirit,Action},parents:[...game.parents],frames,controls,companions,markers}))

