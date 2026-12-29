import {chromium} from 'playwright-core'
import assert from 'node:assert/strict'
import {writeFileSync} from 'node:fs'
const browser=await chromium.launch({executablePath:process.env.CHROME||'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:true,args:['--use-angle=metal','--disable-background-timer-throttling','--enable-unsafe-swiftshader']})
const url=process.env.GAME_URL||'http://127.0.0.1:5173/'
const messages=[],report={}
async function setup(w,h,touch=false){
  const p=await browser.newPage({viewport:{width:w,height:h},deviceScaleFactor:1,isMobile:touch,hasTouch:touch})
  p.on('pageerror',e=>messages.push(e.message))
  p.on('console',msg=>{if(msg.type()==='error')messages.push(msg.text().slice(-500))})
  p.on('response',r=>{if(r.status()>399)messages.push([r.url(),r.status()])})
  await p.addInitScript(()=>{
    window.sounds={contexts:[],played:[]}
    const C=window.AudioContext
    window.AudioContext=class extends C {
      constructor(...args){super(...args);window.sounds.contexts.push(this)}
      createBufferSource(){
        let src=super.createBufferSource(),start=src.start.bind(src)
        src.start=(...args)=>{window.sounds.played.push(+src.buffer.duration.toFixed(2));start(...args)}
        return src
      }
    }
  })
  await p.goto(url+'?debug')
  await p.waitForSelector('#loading',{state:'detached',timeout:60000})
  return p
}
const snap=(p,n)=>p.screenshot({path:'.tools/'+n+'.jpg',quality:92})
try{
  const p=await setup(1440,900)
  await p.getByRole('button',{name:/跳过/}).click()
  await p.waitForTimeout(1272)
  assert.equal(await p.locator('#hp-val').innerText(),'100')
  await p.locator('#audio').click()
  await p.waitForTimeout(156)
  assert.equal(await p.locator('#audio').getAttribute('aria-label'),'开启声音')
  await p.locator('#audio').click()
  await p.keyboard.down('KeyW');await p.waitForTimeout(490);await p.keyboard.up('KeyW')
  await p.keyboard.press('KeyQ')
  await p.waitForTimeout(441)
  await p.keyboard.press('Escape')
  await p.locator('#resume').waitFor()
  await snap(p,'paused')
  const paused=await p.evaluate(()=>[document.querySelector('#boss').style.transform,window.sounds.contexts[0]?.state])
  await p.waitForTimeout(200)
  assert.equal(paused[0],await p.locator('#boss').evaluate(e=>e.style.transform))
  assert.equal(paused[1],'suspended')
  await p.locator('#resume').click()
  await p.keyboard.down('KeyJ')
  let alarms=[],start=Date.now(),delay=+process.env.TDELAY||119
  while(Date.now()-start<68000){
    const state=await p.evaluate(()=>{
      let w=document.querySelector('#warning')
      return {seen:!w.hidden,kind:w.classList.contains('peril')?'Space':'KeyK',pulse:w.classList.contains('timed'),menu:!document.querySelector('#menu').hidden,ready:!document.querySelector('#art').classList.contains('low'),film:document.querySelector('#hud').classList.contains('film')}
    })
    if(state.menu)break
    if(state.pulse&&state.seen){
      await p.waitForTimeout(delay)
      await p.keyboard.press(state.kind)
      alarms.push(state.kind)
      if(alarms.length===1)await snap(p,'real-parry')
      await p.waitForTimeout(264)
    }else if(state.ready&&!state.film&&!state.seen){
      await p.keyboard.press('KeyQ');await p.waitForTimeout(128)
    }
    await p.waitForTimeout(21)
  }
  await p.keyboard.up('KeyJ')
  await p.waitForTimeout(401)
  await snap(p,'outcome')
  report.desktop=await p.evaluate(()=>({
    result:document.querySelector('h1').innerText,detail:document.querySelector('.subtitle').innerText,
    record:document.querySelector('#record').innerText,health:document.querySelector('#hp-val').innerText,
    audio:[...new Set(window.sounds.played)],status:document.querySelector('output')?.innerText
  }))
  report.desktop.alarms=alarms
  console.log('desktop',report.desktop)
  await p.locator('#reset').click({timeout:3000})
  await p.waitForTimeout(150)
  assert.equal(await p.locator('#hp-val').innerText(),'100')
  await p.mouse.click(449,483)
  await p.waitForTimeout(560);await p.keyboard.press('KeyP');await p.keyboard.press('KeyR')
  assert.equal(await p.locator('#menu').isVisible(),false)
  await p.close()
  const m=await setup(390,844,true)
  await m.locator('#skip').tap()
  await m.waitForTimeout(450)
  await snap(m,'phone-court')
  await m.locator('#art').tap()
  await m.waitForTimeout(555)
  assert(await m.locator('#art').evaluate(e=>e.classList.contains('low')))
  await m.locator('#pause').tap();await m.locator('#reset').tap()
  await m.setViewportSize({width:844,height:390})
  await m.waitForTimeout(330);await snap(m,'phone-wide')
  await m.locator('#dash').tap();await m.waitForTimeout(130)
  assert(await m.locator('#dash').evaluate(e=>parseFloat(e.style.getPropertyValue('--rest'))>0))
  report.mobile='ok'
  console.log('mobile',report.mobile)
  assert.deepEqual(messages,[])
}finally{
  report.errors=messages
  if(messages.length)console.log(messages.slice(0,5))
  writeFileSync('.tools/browser-check.json',JSON.stringify(report,null,2))
  await browser.close()
}
