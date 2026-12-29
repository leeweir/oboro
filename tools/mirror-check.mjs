// Capture the genuine WebGL render on the same input stream as the editor.
// This uses Vite's development-only capture mode, never a production shortcut.
import {chromium} from 'playwright-core'
import {mkdirSync} from 'node:fs'
import assert from 'node:assert/strict'
const out=process.env.OUT||'.tools/reflection'
mkdirSync(out,{recursive:true})
const browser=await chromium.launch({executablePath:process.env.CHROME||'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  headless:true,args:['--use-angle=metal','--enable-unsafe-swiftshader']})
const errors=[]
try{
  for(const [width,height,touch] of [[1440,900,false],[844,390,true],[390,844,true]]){
    const page=await browser.newPage({viewport:{width,height},hasTouch:touch,isMobile:touch})
    page.on('console',m=>{if(m.type()==='error')errors.push(m.text())})
    page.on('pageerror',e=>errors.push(String(e)))
    await page.goto((process.env.GAME_URL||'http://127.0.0.1:5173/')+'?capture')
    await page.waitForFunction(()=>!!window.shot,null,{timeout:50000})
    await page.evaluate(async()=>{
      const {rehearsal}=await import('/tools/rehearsal.mjs')
      let i=0,lastTime=0
      const act=rehearsal('reel'),{game,Stat,Action,stage}=shot,s=game.stats
      window.reach=label=>{
        const arrived=()=>{
          switch(label){
            case 'Charge':return s[Stat.Charge]>.97
            case 'Bind':return s[Stat.BindAge]>.47&&s[Stat.BindAge]<.53
            case 'Asura':return s[Stat.ChangeTime]>1.23
            case 'Sever':return s[Stat.MikiriAge]>.087&&s[Stat.MikiriAge]<.125
            case 'Mirror':return s[Stat.Realm]>.96&&s[Stat.ChangeTime]>1.98
            case 'Echo':return s[Stat.EchoT]>.62&&s[Stat.EchoT]<.71
            case 'Still':return s[Stat.LastStand]&&s[Stat.JudgementAge]>.737
            case 'Strike':return s[Stat.FinalTime]>s[Stat.FinalImpact]+.075
            case 'Bow':return s[Stat.Result]===1&&s[Stat.EndTime]>3.474
            case 'Win':return s[Stat.Result]===1&&s[Stat.EndTime]>3.91
          }
        }
        while(!arrived()&&i<120*77){
          game.advance(1/120,...(i>=593?act(s,i-593):[0,0,0,0]))
          game.sample()
          i++
        }
        if(!arrived())throw Error('missing '+label+' at '+i)
        shot.frame(1/60)
        for(const a of document.getAnimations())if(Number.isFinite(a.effect.getTiming().iterations))a.finish()
        const hud=document.querySelector('#hud')
        const record={shot:label,time:+s[Stat.Elapsed].toFixed(3),calls:stage.renderer.info.render.calls}
        if(i<=lastTime)throw Error('sequence '+label)
        lastTime=i
        if(label==='Charge'&&s[Stat.PlayerAction]!==Action.Prepare)throw Error('not drawing')
        if(label==='Echo'){
          if(!stage.ghost[0].visible||!document.querySelector('#shadow-hint.echo:not([hidden])'))throw Error('missing ghost or lane')
          if(!stage.relics[12].visible)throw Error('missing shrine')
        }
        if(label==='Still'&&!hud.classList.contains('awaiting'))throw Error('missing finisher')
        if(label==='Win'&&document.querySelector('.sheet h1').textContent!=='胜利')throw Error('no result')
        return record
      }
    })
    for(const label of (touch?['Charge','Asura','Mirror','Echo','Still','Bow','Win']:['Charge','Bind','Asura','Sever','Mirror','Echo','Still','Strike','Bow','Win'])){
      console.log(width,await page.evaluate(k=>reach(k),label))
      await page.screenshot({path:out+'/'+width+'-'+label+'.jpg',quality:94})
    }
    await page.close()
    assert.deepEqual(errors,[])
  }
}finally{
  await browser.close()
  if(errors.length)console.error(errors.join('\n'))
}
