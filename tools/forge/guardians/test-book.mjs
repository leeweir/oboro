/** Local gallery regression, run with node + playwright-core + installed Chrome. */
import { chromium } from 'playwright-core'
import {resolve,dirname} from 'node:path'
import {fileURLToPath,pathToFileURL} from 'node:url'
import fs from 'node:fs/promises'
import assert from 'node:assert/strict'
const root=resolve(dirname(fileURLToPath(import.meta.url)),'../../..')
const quick=process.argv.includes('sample')
const gallery=resolve(root,'Showcase/Guardians-02')
const work=resolve(root,'.tools/atelier-guardians')
await fs.mkdir(work,{recursive:true})
const browser=await chromium.launch({executablePath:process.env.CHROME||'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:true,
    args:['--disable-background-networking','--disable-component-update','--disable-sync','--no-first-run','--disable-gpu']})
const issues=[]
const file=pathToFileURL(resolve(gallery,'index.html')).toString()
const tabs=['Sakuya','Akaki','Tengu','Raijin']
const sleep=n=>new Promise(done=>setTimeout(done,n))
async function inspect(width,height,tag){
  const mobile=width<600
  const p=await browser.newPage({viewport:{width,height},deviceScaleFactor:1,hasTouch:mobile,reducedMotion:'reduce',acceptDownloads:false})
  p.setDefaultTimeout(9500)
  p.on('pageerror',e=>issues.push(e.message))
  p.on('console',m=>{if(m.type()==='error')issues.push(m.text())})
  await p.route(/^https?:/i,r=>{issues.push(r.request().url());return r.abort()})
  const shot=async name=>{
    await p.evaluate(()=>document.fonts.ready)
    await p.screenshot({path:resolve(work,'book-'+tag+'-'+name+'.png')})
  }
  const ready=async()=>{
    await p.waitForSelector('#frame:not(.busy)',{state:'visible'})
    assert(!await p.isVisible('#issue'),p.url())
    const size=await p.evaluate(()=>[document.documentElement.scrollWidth,document.documentElement.scrollHeight])
    assert(size[0]<=width+1,JSON.stringify({size,width,height,url:p.url()}))
    if(height>=610)assert(size[1]<=height+1,JSON.stringify({size,width,height,url:p.url()}))
  }
  const go=async hash=>{
    await p.goto(file+'#'+hash)
    await p.waitForFunction(h=>location.hash==='#'+h,hash)
    await sleep(90)
    await ready()
  }
  const click=async s=>{await p.locator(s).first().click();await sleep(70);await ready()}
  try{
    await p.goto(file)
    await p.waitForFunction(()=>document.querySelectorAll('.roll img').length===4&&[...document.querySelectorAll('.roll img')].every(o=>o.naturalWidth>0))
    await p.evaluate(async()=>{
      await Promise.all([...document.querySelectorAll('.roll img')].map(el=>el.decode()))
      await new Promise(ok=>requestAnimationFrame(()=>requestAnimationFrame(ok)))
    })
    await shot('home')
    assert.equal(await p.locator('.roll').count(),4)
    const proof=p.locator('#pageProof')
    assert(await proof.isVisible())
    const filePath=fileURLToPath(await proof.evaluate(a=>a.href))
    assert.equal(filePath,resolve(root,'output/pdf/Oboro-Comparison.pdf'))
    const pdf=await fs.readFile(filePath)
    assert.equal(pdf.subarray(0,5).toString(),'%PDF-')
    assert(pdf.length>1e6)
    assert(await p.locator('#home footer .textButton').evaluateAll(items=>items.every(el=>{
      const r=el.getBoundingClientRect()
      return r.x>=0&&r.right<=innerWidth&&r.bottom<=innerHeight+1&&el.contains(document.elementFromPoint(r.x+r.width/2,r.y+r.height/2))
    })))
    if(!quick){
      const reel=p.locator('#showreel')
      assert(await reel.isVisible())
      const info=await reel.evaluate(link=>new Promise((resolve,reject)=>{
        const film=document.createElement('video')
        film.muted=true;film.preload='metadata'
        film.onloadedmetadata=()=>{
          resolve([film.videoWidth,film.videoHeight,film.duration])
          film.onloadedmetadata=film.onerror=null
          film.removeAttribute('src');film.load()
        }
        film.onerror=()=>reject(new Error('Cannot open showreel'))
        film.src=link.href
      }))
      assert.deepEqual(info,[1920,1080,55])
      await p.locator('#allCast').click()
      const entries=await p.locator('#groupView nav button').count()
      assert.equal(entries,6)
      for(let i=0;i<entries;i++){
        await p.locator('#groupView nav button').nth(i).click()
        const source=await p.locator('#groupOriginal').getAttribute('href')
        if(source.endsWith('.png')){
          const el=p.locator('#groupPic')
          assert.equal(await el.getAttribute('src'),source)
          await el.evaluate(img=>img.decode())
          assert(await el.evaluate(img=>img.naturalWidth>3100))
        }else{
          await p.waitForFunction(src=>{
            const vid=document.querySelector('#groupFilm')
            return vid.currentSrc.endsWith('/'+src)&&vid.readyState>=2&&vid.videoWidth>2500&&vid.duration===9
          },source)
        }
        if([1,2,4].includes(i))await shot('all-'+i)
        const groupBox=await p.locator('#groupView').boundingBox()
        assert(groupBox.height<=height&&groupBox.width<=width)
        assert(await p.locator('#groupView [aria-pressed=true]').count()===1)
      }
      await p.keyboard.press('Escape')
      await p.waitForSelector('#groupView',{state:'hidden'})
      assert(await p.locator('#groupFilm').evaluate(el=>el.paused))
    }
    await click('.roll[href*="Akaki"]')
    await shot('print')
    await click('button[data-mode=compare]')
    const box=await p.locator('#canvas').boundingBox()
    const slide=async pct=>p.mouse.move(box.x+box.width*pct,box.y+box.height*.41)
    await slide(.39);await p.mouse.down();await slide(.68);await p.mouse.up()
    assert(Math.abs(await p.locator('#split').inputValue()-680)<6)
    await shot('compare')
    await click('[data-mode=art]')
    assert((await p.locator('#art').getAttribute('src')).includes('Concepts'))
    await click('#expand')
    await click('#grow')
    assert.equal(await p.locator('#factor').innerText(),'134%')
    await p.keyboard.press('Escape')
    await click('#modes button[data-mode="print"]')
    if(mobile){
      const session=await p.context().newCDPSession(p)
      const box=await p.locator('#canvas').boundingBox()
      const middle=box.x+box.width*.57
      const touch=async (type,points)=>session.send('Input.dispatchTouchEvent',
        {type,touchPoints:points.map(([id,x])=>({x:middle+x,y:box.y+box.height*.4,id}))})
      await touch('touchStart',[[1,-30],[2,30]])
      await touch('touchMove',[[1,-55],[2,55]])
      await touch('touchMove',[[1,-80],[2,80]])
      await p.waitForFunction(()=>Number.parseFloat(document.querySelector('#factor').textContent)>240)
      await touch('touchEnd',[])
      await shot('pinch')
      await p.keyboard.press('Escape')
      await p.waitForSelector('#reader:not(.inspecting)')
      await session.detach()
    }
    await click('#sections [data-s="1"]')
    assert(await p.locator('#movie').evaluate(el=>el.paused))
    await click('#angles [data-f="108"]')
    await click('#orbitMode [data-j="1"]')
    await p.waitForFunction(()=>Math.abs(document.querySelector('video').currentTime-4.5)<.065)
    assert.equal(await p.locator('#degree').innerText(),'180°')
    await shot('orbit')
    await p.keyboard.press('ArrowLeft')
    await p.waitForFunction(()=>document.querySelector('#degree').textContent==='90°')
    await p.keyboard.press('ArrowRight')
    await p.waitForFunction(()=>document.querySelector('#degree').textContent==='180°')
    await p.keyboard.press('Shift+ArrowRight')
    assert.equal(await p.locator('#angle').inputValue(),'109')
    await click('#play')
    await p.waitForFunction(()=>document.querySelector('video').currentTime>4.66)
    await click('#play')
    assert(await p.locator('#movie').evaluate(el=>el.paused))
    await click('#sections [data-s="3"]')
    await shot('gear')
    await click('#sections [data-s="2"]')
    await click('#shots [data-j="3"]')
    assert((await p.locator('#print').getAttribute('src')).endsWith('-Back.png'))
    await click('button[data-mode=compare]')
    assert(await p.locator('#reference.single').isVisible())
    await p.locator('#split').evaluate(el=>{el.value=500;el.dispatchEvent(new Event('input'))})
    await shot('reverse-check')
    await click('#shots [data-j="2"]')
    assert(p.url().endsWith('/Profile/compare'))
    await shot('side-check')
    await click('#modes button[data-mode="art"]')
    assert((await p.locator('#art').getAttribute('src')).endsWith('-Turnaround.png'))
    await shot('side-original')
    await click('#shots [data-j="1"]')
    await click('#modes button[data-mode="compare"]')
    await shot('front-check')
    await click('#shots [data-j="4"]')
    assert(await p.locator('#modes').isHidden())
    assert(await p.locator('#reference').isHidden())
    await click('.source:visible')
    assert.equal(await p.locator('#contents a').count(),3)
    await p.keyboard.press('Escape')
    if(!quick){
      for(const role of tabs){
        await go(role+'/Key-Art')
        for(let group=0;group<7;group++){
          await click('#sections [data-s="'+group+'"]')
          const buttons=p.locator(group===1?'#orbitMode button':'#shots button')
          const n=await buttons.count()
          for(let j=0;j<Math.max(1,n);j++){
            if(j)await click((group===1?'#orbitMode':'#shots')+' button[data-j="'+j+'"]')
            if(group===1){
              assert(await p.locator('#movie').evaluate(el=>el.videoWidth>0&&el.duration===9))
            }else{
              assert(await p.locator('#print').evaluate(el=>el.naturalWidth>900))
              if(await p.isVisible('#modes')){
                await click('#modes button[data-mode="compare"]')
                assert(await p.locator('#art').evaluate(el=>el.naturalWidth>900))
                if(group===2&&j>=1&&j<=3){
                  assert(await p.locator('#reference.single').isVisible())
                  await shot(role+'-check-'+j)
                }
                await click('#modes button[data-mode="print"]')
              }
            }
          }
        }
        if(role==='Sakuya'){
          for(let n=1;n<=3;n++){
            await click('#rivals button[data-rival="'+n+'"]')
            assert.equal(await p.locator('#print').getAttribute('src'),tabs[n]+'/'+tabs[n]+'-Gaze.png')
            assert.equal(await p.locator('#cast [aria-current]').innerText(),'朔夜')
            if(n===3)await shot('shoulder')
            await click('#shots [data-j="0"]')
            assert.equal(await p.locator('#print').getAttribute('src'),tabs[n]+'/'+tabs[n]+'-Encounter.png')
            await click('#shots [data-j="1"]')
          }
        }
        await click('.source:visible')
        for(const href of await p.locator('#contents a').evaluateAll(ls=>ls.map(el=>el.href))){
          assert((await fs.stat(fileURLToPath(href))).size>1e6)
        }
        await p.keyboard.press('Escape')
        console.log(tag,role,'all shots, originals, movies, projects verified')
      }
      await go('Akaki/Encounter')
      await shot('standoff')
      await click('#rivals button[data-rival="2"]')
      assert(p.url().includes('#Tengu/Encounter'))
      await click('#cast a:first-child')
      assert(p.url().includes('#Sakuya/Encounter/Tengu'))
      await p.keyboard.press('ArrowRight')
      await p.waitForFunction(()=>location.hash==='#Sakuya/Gaze/Tengu')
      await ready()
      await go('Sakuya/Key-Art')
      await shot('hero')
      await go('Sakuya/Embroidery')
      await shot('thread')
      await go('Sakuya/Key-Art/compare')
      await shot('crane')
    }
    await p.locator('#actions a').click()
    await p.waitForSelector('#home:visible')
    console.log('OK',tag,width,height)
  }finally{await p.close()}
}
try{
  await inspect(1512,948,'desk')
  await inspect(390,844,'phone')
  assert.deepEqual(issues,[])
}finally{if(issues.length)console.log(issues);await browser.close()}
