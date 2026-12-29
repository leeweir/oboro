import {chromium} from 'playwright-core'
import {existsSync,mkdirSync} from 'node:fs'
const chrome='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
const browser=await chromium.launch({executablePath:process.env.CHROME|| (existsSync(chrome)?chrome:undefined),headless:true,args:['--enable-unsafe-swiftshader','--use-angle=metal','--disable-background-timer-throttling']})
const page=await browser.newPage({viewport:{width:+process.env.W||1280,height:+process.env.H||800},deviceScaleFactor:1})
page.on('console',msg=>{if(['error','warning'].includes(msg.type()))console.log(msg.text().slice(-1200))})
page.on('pageerror',e=>console.log(e))
try{
  const url=process.env.GAME_URL||'http://127.0.0.1:5173/'
  await page.goto(url+'?capture')
  await page.waitForFunction(()=>window.shot,{timeout:35000})
  await page.evaluate(async()=>{await document.fonts.ready})
  const dest=process.env.OUT||'.tools'
  mkdirSync(dest,{recursive:true})
  const save=async name=>{await page.waitForTimeout(130);await page.screenshot({path:dest+'/'+name+'.jpg',quality:95})}
  await page.evaluate(async()=>{
    const {rehearsal}=await import('/tools/rehearsal.mjs')
    const {Cues}=await import('/web/schema.js')
    const act=rehearsal('reel')
    let frameNo=0
    const {Stat,Action,Attack,game:g,frame}=window.shot
    const s=g.stats,inspect=()=>{
      return [s[Stat.Elapsed],s[Stat.PlayerHP],s[Stat.BossHP],s[Stat.PlayerAction],s[Stat.BossAction],s[Stat.IntroTime],s[Stat.Eclipse],s[Stat.ChangeTime],s[Stat.EndTime]].map(x=>+x.toFixed(2))
    }
    window.rehearse=({time,go,tag})=>{
      let event=0
      for(let i=0;i<122*120;i++){
        if(!go&&s[Stat.Clock]>=time||go&&s[Stat.Elapsed]+s[Stat.EndTime]>=time)break
        if(tag&&((tag==='parry'&&event&Cues.parry)||(tag==='blood'&&s[Stat.BossAction]===Action.Windup&&s[Stat.BossAttack]===Attack.BloodMoon&&s[Stat.BossProgress]>.61)||
            (tag==='enrage'&&s[Stat.ChangeTime]>1.22)||(tag==='ready'&&s[Stat.BossAction]===Action.Windup&&s[Stat.BossProgress]>.73)||
            (tag==='swing'&&s[Stat.PlayerAction]===Action.Cut&&s[Stat.PlayerProgress]>=.415)||(tag==='special'&&s[Stat.PlayerAction]===Action.Art&&s[Stat.PlayerProgress]>.471)||(tag==='leap'&&s[Stat.PlayerAction]===Action.Art&&s[Stat.PlayerProgress]>.361)||(tag==='summon'&&s[Stat.PlayerAction]===Action.Art&&s[Stat.PlayerProgress]>.204)||
            (tag==='mirror'&&s[Stat.Mirror]&&s[Stat.ChangeTime]>1.98)||(tag==='echo'&&s[Stat.EchoT]>.62)||
            (tag==='still'&&s[Stat.LastStand]&&s[Stat.JudgementAge]>.825)||
            (tag==='finish'&&s[Stat.EndTime]>.19)||(tag==='resolve'&&s[Stat.EndTime]>1.46)||(tag==='return'&&s[Stat.EndTime]>2.34)||(tag==='restored'&&s[Stat.EndTime]>3.43)))break
        g.advance(1/120,...(go?act(s,frameNo++):[0,0,0,0]))
        g.sample()
        event=s[Stat.Cues]
      }
      if(tag&&s[Stat.Elapsed]+s[Stat.EndTime]>=time)throw Error("Missing "+tag)
      frame(1/60)
      return inspect()
    }
  })
  for (let [n,t] of [['rest',.25],['draw',.532],['throat',.71],['iaido',.89],['open',1.076],['arc',1.207],['fox',1.396],['oni',2.431],['dolly',2.897],['court',4.78]]){
    const info=await page.evaluate(time=>window.rehearse({time}),t)
    if(!process.env.ONLY||process.env.ONLY.includes(n)){console.log(n,info.join(' '));await save(n)}
  }
  if(process.env.FIGHT){
    for (let tag of ['summon','leap','special','swing','ready','parry','enrage','blood','mirror','echo','still','finish','resolve','return','restored']){
      const info=await page.evaluate(tag=>window.rehearse({time:100,go:true,tag}),tag)
      console.log(tag,info.join(' '));await save(tag)
    }
  }
}finally{await browser.close()}
