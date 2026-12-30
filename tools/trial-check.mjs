// Chrome, production assets, UI events only. No gameplay debugging hooks.
import {chromium} from 'playwright-core'
import {mkdirSync,readFileSync,writeFileSync} from 'node:fs'
import {strict as assert} from 'node:assert'
import {capture} from './verify-bench.mjs'
import {records} from '../web/trials/record.js'
const {CHROME,UE,MOBILE,OUT='.tools/trial-check',GAME_URL='http://127.0.0.1:4173/',LINK,REPLAY_ONLY,ENTRY}=process.env
const codec=records()
const url=new URL(GAME_URL)
const offline=url.protocol==='file:'
const official=url.origin==='https://leeweir.github.io'&&url.pathname.startsWith('/oboro/')
if(!UE)url.searchParams.set('quick','1')
const example=process.env.REPLAY_FILE?{bytes:new Uint8Array(readFileSync(process.env.REPLAY_FILE))}:await capture(7)
const expected=codec.decode(example.bytes)
if(LINK)url.hash='#r='+codec.toText(example.bytes)
mkdirSync(OUT,{recursive:true})
const browser=await chromium.launch({executablePath:CHROME||'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:true,args:['--use-angle=metal','--disable-background-timer-throttling','--disable-renderer-backgrounding','--mute-audio']})
const desktop={width:1440,height:900},phone={width:844,height:390}
const p=await browser.newPage({viewport:MOBILE?phone:desktop,deviceScaleFactor:1,offline,hasTouch:!!MOBILE,acceptDownloads:true})
p.setDefaultTimeout(17000)
const messages=[],ranks=[],errors=[],boardReplies=[],boards=[]
p.on('pageerror',e=>{errors.push(e.message);console.log('ERROR',e.stack?.slice(0,500))})
p.on('console',m=>{if(m.type()==='error'||m.type()==='warning')messages.push(m.text().slice(0,200))})
p.on('request',r=>{if(offline&&r.url().startsWith('http'))errors.push('unexpected network request');if(r.url().includes('oboro-ranks.'))ranks.push([r.method(),r.url()])})
p.on('response',r=>{
  if(r.status()>=400)console.log('HTTP',r.status(),r.url().slice(0,128))
  if(r.url().startsWith('https://oboro-ranks.leeweir.workers.dev/v1/board/')&&r.request().method()==='GET')
    boardReplies.push(r)
})
await p.addInitScript(()=>{
  try{localStorage.setItem('umami.disabled','1')}catch{}
  window.moments=[]
  addEventListener('oboro-duel',e=>moments.push(e.detail))
})
const select=s=>p.locator('#oboro-trials '+s)
const act=k=>select('button[data-act="'+k+'"]:visible').first()
const tap=async k=>MOBILE?act(k).tap():act(k).click()
const shot=async (name,ms=250)=>{
  await p.waitForTimeout(ms)
  if(name!=='failure'&&await select('#gallery').isVisible()){
    const ext=await select('#gallery').evaluate(e=>e.scrollWidth-e.clientWidth)
    assert(ext<=1,'horizontal overflow at '+name+': '+ext)
  }
  await p.screenshot({path:OUT+'/'+name+'.jpg',quality:94,timeout:18000})
  console.log(name,await p.evaluate(()=>{
    const s=document.querySelector('#oboro-trials')?.shadowRoot
    const g=s?.querySelector('#gallery')
    return [document.body.dataset.cover,s?.querySelector('#dock:not([hidden])')?.className,g&&!g.hidden?[g.dataset.view,g.clientHeight,g.scrollHeight,g.scrollWidth]:null,s?.querySelector('#viewer:not([hidden]) #time')?.textContent,document.querySelector('#title')?.textContent,window.moments].filter(x=>x!=null)
  }))
}
const rows=()=>p.evaluate(()=>JSON.parse(localStorage.getItem('oboro.v3.runs')||'[]'))
async function go(){
  await p.goto(url.href,{waitUntil:'domcontentloaded',timeout:90000})
  await p.locator('#oboro-trials').waitFor({timeout:140000})
  if(UE){
    await shot('00-load')
    await p.waitForFunction(()=>['click','failed','ended'].includes(document.body.dataset.cover),null,{timeout:520000})
    assert.equal(await p.getAttribute('body','data-cover'),'click')
  }else await p.locator('#loading').waitFor({state:'detached',timeout:72000})
  await shot('01-gate',520)
}
async function enter(){
  if(!UE)return
  await p.waitForTimeout(900)
  if((await p.getAttribute('body','data-cover'))==='click'){
    console.log('explicit cover gesture')
    await p.mouse.click(264,268)
  }
  await p.waitForFunction(()=>document.body.dataset.cover==='lifted',null,{timeout:20000})
}
async function panels(){
  await tap('roster')
  await select('#gallery').waitFor()
  assert.equal(await select('.portrait').count(),4)
  await shot('02-roster')
  await tap('study')
  await select('.study.framed').waitFor()
  await shot('02-study')
  await tap('next')
  await tap('pose0')
  await select('.study.framed').waitFor()
  await shot('02-front')
  await tap('pose1')
  await select('.study.framed').waitFor()
  await shot('02-side')
  await tap('pose2')
  await tap('next')
  await select('.study.framed').waitFor()
  await shot('02-back')
  await tap('pose3')
  await select('.study.framed').waitFor()
  await shot('02-turn')
  await tap('next')
  await select('.study.framed').waitFor()
  await tap('next')
  await select('.study.framed').waitFor()
  await shot('02-sakuya')
  await tap('back')
  await tap('daily')
  await shot('03-daily')
  await tap('daily-board')
  if(official){
    await select('#scores').getByText('正在读取全球榜…').waitFor({state:'hidden'})
    assert.equal(boardReplies.length,1,'one board request per click')
    const [reply]=boardReplies
    assert.equal(reply.status(),200)
    const {day,code,rows:players}=await reply.json()
    assert.equal(code,codec.daily(day))
    assert(reply.url().endsWith('/'+code))
    const table=select('#scores')
    assert.equal(await table.locator('.row:not(.labels)').count(),players.length)
    if(!players.length)assert(await table.getByText('这组试炼尚无人登榜').isVisible(),await table.innerText())
    // A response returned via the isolation service worker can have its
    // CORS headers filtered. Check the endpoint separately in that case.
    let allowed=await reply.headerValue('access-control-allow-origin')
    if(!allowed){
      const probe=await p.request.get(reply.url(),{headers:{Origin:url.origin},maxRedirects:0,timeout:15000})
      assert.equal(probe.status(),200)
      allowed=probe.headers()['access-control-allow-origin']
      await probe.dispose()
    }
    assert.equal(allowed,url.origin,'live board CORS origin')
    boards.push({status:reply.status(),allowed,code,count:players.length,viaWorker:reply.fromServiceWorker()})
  }
  await shot('04-board')
  await tap('local')
  await tap('reels')
  await shot('05-reels')
  await tap('roster')
  if(MOBILE){
    await p.setViewportSize({width:390,height:844})
    await shot('06-vertical')
    await tap('study');await select('.study.framed').waitFor()
    await shot('06-detail');await tap('back')
    await p.setViewportSize(phone)
    await tap('boss2');await tap('rank2')
  }else{
    await p.keyboard.press('Digit3')
    await p.keyboard.press('ArrowDown')
  }
  await shot('07-choice')
  assert.equal(await act('boss2').getAttribute('aria-pressed'),'true')
  assert.equal(await act('rank2').getAttribute('aria-pressed'),'true')
  if(REPLAY_ONLY){
    await tap('reels')
    await select('#file').setInputFiles({name:'test.oboro',mimeType:'application/octet-stream',buffer:Buffer.from(example.bytes)})
  }else if(MOBILE)await tap('fight')
  else await p.keyboard.press('Enter')
  await select('#gallery').waitFor({state:'hidden',timeout:4500})
  await enter()
}
async function replay(n){
  await select('#viewer').waitFor()
  if(LINK)assert.equal(new URL(p.url()).hash,'','replay data left in address bar')
  const range=select('#viewer input')
  await p.waitForFunction(()=>Number(document.querySelector('#oboro-trials').shadowRoot.querySelector('#viewer input').value)>20,null,{timeout:20000})
  await shot('10-watch'+n,602)
  await tap('freeze')
  await p.waitForTimeout(270)
  const value=await range.inputValue()
  await p.waitForTimeout(420)
  assert.equal(await range.inputValue(),value)
  await p.keyboard.press('ArrowRight')
  await p.waitForTimeout(500)
  assert(Number(await range.inputValue())>Number(value))
  await tap('rate')
  await tap('freeze')
  await shot('11-seek'+n,680)
  const box=await range.boundingBox()
  await p.mouse.click(box.x+box.width-9,box.y+box.height/2)
  await p.waitForFunction(()=>document.querySelector('#oboro-trials').shadowRoot.querySelector('[data-act=freeze]').textContent==='重播',null,{timeout:33000})
  if(n==='Shared'||n==='Import')assert.equal(Number(await range.getAttribute('max')),expected.ticks-1)
  await shot('12-reached'+n)
  await tap('freeze')
  await p.waitForTimeout(700)
  assert(Number(await range.inputValue())<480)
  await tap('leave')
  await select('#viewer').waitFor({state:'hidden'})
}
async function exercise(){
  await shot('08-ready',1860)
  await select('#dock.idle').waitFor({timeout:38000})
  await shot('08-foe')
  if(!UE)assert((await p.locator('#title').innerText()).includes('雪女'))
  await p.keyboard.down('KeyJ')
  await p.waitForTimeout(780)
  await p.keyboard.up('KeyJ')
  await p.keyboard.press('Escape')
  await select('#dock.pause').waitFor()
  await shot('09-pause')
  await tap('roster')
  await p.keyboard.press('Escape')
  await p.keyboard.press('Escape')
  await select('#dock.pause').waitFor({state:'hidden'})
  await shot('09-duel',2100)
  await select('#dock.end').waitFor({timeout:100000})
  await shot('09-result')
  const saved=await rows()
  assert.equal(saved.length,1)
  assert.equal(saved[0].code,10)
  assert.equal(saved[0].result,-1)
  assert.equal(codec.decode(codec.fromText(saved[0].tape)).ticks,saved[0].ticks)
  await tap('replay')
  await replay('Local')
  assert.deepEqual(await rows(),saved)
  await select('#dock.idle').waitFor()
  await tap('roster');await tap('reels')
  await shot('13-archive')
  const saving=p.waitForEvent('download')
  await tap('file0')
  const file=await saving
  assert(file.suggestedFilename().endsWith('.oboro'))
  await select('#file').setInputFiles({name:'test.oboro',mimeType:'application/octet-stream',buffer:Buffer.from(example.bytes)})
  await replay('Import')
  assert.deepEqual(await rows(),saved)
}
try{
  await go()
  if(LINK){
    if(UE){
      assert(await act('roster').getByText('待播',{exact:false}).isVisible(),'shared replay missing from cover')
      assert(new URL(p.url()).hash.startsWith('#r='),'cleared fragment before UE startup')
    }
    await enter()
  }
  else await panels()
  if(ENTRY)await shot('entry',1700)
  else if(LINK||REPLAY_ONLY){await replay('Shared');assert.deepEqual(await rows(),[])}
  else await exercise()
  assert(!ranks.some(([method])=>method==='POST'))
  assert.deepEqual(errors,[])
  console.log('Passed trial flow',ranks)
}catch(e){
  console.log('Warnings',messages.slice(-6))
  await shot('failure',0).catch(()=>{})
  throw e
}finally{
  writeFileSync(OUT+'/result.json',JSON.stringify({ranks,boards,messages,errors},null,2))
  await browser.close()
}
