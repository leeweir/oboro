import {rehearsal} from './rehearsal.mjs'
import {Stat,Bone,Action,Attack,Spirit,Relic} from '../web/schema.js'
import {createMatch} from '../web/core.js'
import {readFileSync,writeFileSync} from 'node:fs'
const game=await createMatch(readFileSync("web/duel.wasm"))
const key=process.argv[2]||'Warriors'
const id=['Warriors','Tengu','Yuki','Raijin'].indexOf(key)
if(id<0)throw Error('Unknown study '+key)
const frames=[],controls=[],companions=[],markers=[],ruins=[],ghosts=[]
game.configure(4+id);game.sample()
const act=rehearsal(id?'counter':'reel')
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
    ruins.push(Array.from(game.ruins))
    ghosts.push(s[Stat.EchoT]>=0?Array.from(game.echo):null)
    companions.push(game.companion[Spirit.Glow]>.0001?Array.from(game.companion):null)
    mark('序 · 拔刀')
    if(s[Stat.Clock]>1.36)mark('狐面')
    if(s[Stat.Clock]>=1.65)mark(['赤鬼','鸦天狗','雪女','雷公'][id])
    if(id&&s[Stat.SpellT]>.31)mark(s[Stat.Rage]?'奥义 · 连势':'奥义 · 起手')
    if(id&&s[Stat.BurstAge]<.17)mark(s[Stat.Rage]?'奥义 · 二式':'奥义 · 一式')
    if(s[Stat.Clock]>=4.44)mark('月影神社')
    if(s[Stat.PlayerAction]===Action.Art&&s[Stat.PlayerProgress]>.42)mark('月影斩')
    if(s[Stat.ParryFlash]>.4)mark('弹反')
    if(s[Stat.ChangeTime]>1.23)mark(['血月 · 修罗','风卷 · 天翔','霜华 · 六出','雷鸣 · 千鼓'][id])
    if(s[Stat.Rage]&&s[Stat.BossAttack]===Attack.BloodMoon&&s[Stat.BossProgress]>.52)mark('横扫')
    if(s[Stat.Charge]>.94)mark('居合')
    if(s[Stat.Exposed]>0)mark('破势')
    if(s[Stat.MikiriAge]<.6)mark('见切')
    if(s[Stat.SeverAge]<.3)mark('断臂')
    if(s[Stat.Realm]>.61)mark('镜界 · 倒悬')
    if(s[Stat.EchoT]>.5)mark('水月 · 残影')
    if(s[Stat.LastStand])mark('一念')
    if(s[Stat.FinalTime]>s[Stat.FinalImpact])mark('天诛')
    if(s[Stat.Result]===1)mark('终 · 斩')
    if(s[Stat.EndTime]>2.36)mark('归鞘')
    if(s[Stat.EndTime]>3.396)mark('归灵 · 同礼')
    if(s[Stat.EndTime]>=s[Stat.EndingLength])break
  }
  game.advance(1/120,...(i>=593?act(s,i-593):[0,0,0,0]))
  game.sample()
}
if(s[Stat.Result]!==1||!s[Stat.Rage])throw Error('Pose reel incomplete')
writeFileSync(id?'.tools/'+key+'.json':'.tools/pose.json',JSON.stringify({layout:{Stat,Bone,Spirit,Action,Relic},ruins,ghosts,parents:[...game.parents],frames,controls,companions,markers}))

