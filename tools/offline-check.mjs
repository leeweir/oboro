import {chromium} from 'playwright-core'
import {pathToFileURL} from 'node:url'
import assert from 'node:assert/strict'
const browser=await chromium.launch({executablePath:process.env.CHROME||'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:true,args:['--use-angle=metal','--enable-unsafe-swiftshader']})
const f=pathToFileURL('Showcase/胧月-离线预览.html').href
try{
  const p=await browser.newPage({viewport:{width:1280,height:800},offline:true})
  const errors=[]
  p.on('pageerror',e=>errors.push(e.message.slice(0,240)))
  p.on('console',m=>{if(m.type()==='error')errors.push(m.text().slice(0,240))})
  p.on('request',r=>{if(r.url().startsWith('http'))errors.push('unexpected request '+r.url())})
  await p.addInitScript(()=>{
    const pad={mapping:'standard',connected:true,index:0,axes:[0,0,0,0],buttons:Array.from({length:17},()=>({pressed:false}))}
    Object.defineProperty(navigator,'getGamepads',{value:()=>[pad]})
    window.testPad=pad
  })
  await p.goto(f+'?quick',{timeout:60000})
  await p.waitForFunction(()=>!document.querySelector('#loading')||document.querySelector('#loading').innerText.includes('加载失败'),null,{timeout:60000})
  assert.deepEqual(errors,[])
  assert.equal(await p.locator('#hp-val').innerText(),'100')
  await p.screenshot({path:'.tools/offline.jpg',quality:91})
  const button=async n=>{
    await p.evaluate(n=>window.testPad.buttons[n].pressed=true,n)
    await p.waitForTimeout(136)
    await p.evaluate(n=>window.testPad.buttons[n].pressed=false,n)
    await p.waitForTimeout(107)
  }
  await button(11)
  const catalog=p.locator('#oboro-trials #gallery')
  assert(await catalog.isVisible())
  await button(2) // standard gamepad X
  await p.locator('#oboro-trials .study.framed').waitFor({timeout:6000})
  await button(1)
  await button(1)
  assert(!(await catalog.isVisible()))
  await button(3)
  assert.equal(await p.locator('#attack kbd').innerText(),'X')
  assert(await p.locator('#art').evaluate(e=>e.classList.contains('low')))
  await button(8)
  assert(await p.locator('#photo').isVisible())
  await button(1)
  await button(9)
  assert(await p.locator('#resume').isVisible())
  await button(3)
  assert(!(await p.locator('#resume').isVisible()))
  await p.keyboard.press('KeyJ')
  assert.equal(await p.locator('#attack kbd').innerText(),'J')
  assert.deepEqual(errors,[])
  console.log('Standalone file loaded with all networking disabled. Controller and keyboard controls passed.')
}finally{await browser.close()}
