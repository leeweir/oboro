// Exercise the actual UE input path using a standard browser pad and observe
// rendered canvas pixels, the audio mix and normal public gameplay events.
import {readDrawBar,sampleDrawBar} from '../duel-vision.mjs'
import {chromium} from 'playwright-core'
import {mkdirSync,writeFileSync} from 'node:fs'
import assert from 'node:assert/strict'
const out=process.env.OUT||'.tools/control-check'
const url=new URL(process.env.GAME_URL||'http://127.0.0.1:8900/')
assert.equal(url.hostname,'127.0.0.1','use a local test server')
mkdirSync(out,{recursive:true})
const browser=await chromium.launch({executablePath:process.env.CHROME||'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:true,
    args:['--use-angle=metal','--disable-background-timer-throttling','--disable-renderer-backgrounding']})
const p=await browser.newPage({viewport:{width:1280,height:800},acceptDownloads:true})
const report={downloads:[],errors:[]}
const key=code=>p.keyboard.press(code,{delay:77})
const wait=t=>p.waitForTimeout(t)
const axes=(...values)=>p.evaluate(values=>window.pad.axes=values,values)
const events=()=>p.evaluate(()=>window.events.map(e=>e.name))
const sample=()=>p.evaluate(async()=>{
    const track=document.querySelector('#canvas').captureStream(30).getVideoTracks()[0]
    try{
        const bitmap=await new ImageCapture(track).grabFrame()
        const c=document.createElement('canvas')
        c.width=64;c.height=40
        const ctx=c.getContext('2d');ctx.drawImage(bitmap,0,0,c.width,c.height)
        bitmap.close()
        return Array.from(ctx.getImageData(0,0,c.width,c.height).data)
    }finally{track.stop()}
})
const diff=(a,b)=>a.reduce((n,v,i)=>n+Math.abs(v-b[i]),0)/a.length
p.on('pageerror',err=>report.errors.push(err.message))
p.on('download',file=>report.downloads.push(file.suggestedFilename()))
try{
    await p.addInitScript(()=>{
        window.pad={index:0,mapping:'standard',id:'QA controller',connected:true,buttons:Array(17).fill(0),axes:[.18,-.17,.18,.18]}
        window.polls=0
        Object.defineProperty(navigator,'getGamepads',{value:()=>{polls++;return [pad]}})
        window.events=[];window.levels=[]
        window.addEventListener('oboro-duel',e=>events.push({at:performance.now(),name:e.detail}))
        window.addEventListener('oboro-save',e=>events.push({at:performance.now(),name:'save-'+e.detail}))
        const connect=AudioNode.prototype.connect
        AudioNode.prototype.connect=function(...args){
            const result=connect.apply(this,args)
            if(args[0]===this.context.destination){
                const analyser=this.context.createAnalyser()
                analyser.fftSize=1024
                connect.call(this,analyser)
                const samples=new Float32Array(analyser.fftSize)
                setInterval(()=>{
                    analyser.getFloatTimeDomainData(samples)
                    const rms=Math.sqrt(samples.reduce((a,x)=>a+x*x,0)/samples.length)
                    if(rms>.0001)levels.push({at:performance.now(),rms})
                },13)
            }
            return result
        }
    })
    await p.goto(url.href,{waitUntil:'domcontentloaded'})
    await p.waitForFunction(()=>document.body.dataset.cover==='click',null,{timeout:120000})
    await p.mouse.click(291,524)
    await p.waitForFunction(()=>document.body.dataset.cover==='lifted')
    await wait(4550)
    report.polls=await p.evaluate(()=>polls)
    console.log('Pad polls',report.polls,'events',await events())
    assert(report.polls>10)
    assert.deepEqual(await events(),[],'idle drift started the match')
    await key('c');await key('1');await wait(405)
    await p.waitForFunction(()=>document.body.dataset.photo==='1')
    const still=await sample();await wait(615)
    const drift=await sample()
    await axes(0,0,.73,0);await wait(620);await axes(0,0,0,0);await wait(195)
    const turned=await sample()
    report.deltas={idle:diff(still,drift),turn:diff(drift,turned)}
    console.log('Photo pixel deltas',report.deltas)
    assert(report.deltas.idle<1.5&&report.deltas.turn>8)
    await p.setViewportSize({width:1200,height:680})
    await wait(430)
    await p.screenshot({path:out+'/resized.jpg',quality:95})
    // Cancel a pending capture and re-enter before its asynchronous result arrives.
    await p.evaluate(()=>{
        const original=ImageCapture.prototype.grabFrame
        let calls=0
        ImageCapture.prototype.grabFrame=async function(...args){
            const index=++calls
            window.startedCapture=index
            await new Promise(resolve=>setTimeout(resolve,index===1?840:1100))
            return original.apply(this,args)
        }
    })
    await key('v');await p.waitForFunction(()=>window.startedCapture===1)
    await key('c');await wait(180);await key('c');await wait(125);await key('v')
    await p.waitForFunction(()=>window.startedCapture===2)
    await wait(555)
    assert.equal(await p.evaluate(()=>document.body.dataset.postcard),'2')
    await p.waitForFunction(()=>!document.body.dataset.postcard)
    await wait(200)
    assert.equal(report.downloads.length,1)
    assert.deepEqual(await events(),['save-1','save-2'])
    await key('c');await wait(310)
    await key('m');await wait(1100)
    const quiet=await p.evaluate(()=>performance.now())
    // .285 maps to >.1 after the .193 project deadzone, <.1 with UE's .25 default.
    await axes(.285,0,0,0);await wait(490);await axes(0,0,0,0)
    const end=await p.evaluate(()=>performance.now())
    report.liveEvents=await p.evaluate(()=>events)
    report.leak=await p.evaluate(([a,b])=>levels.filter(s=>s.at>=a&&s.at<b),[quiet,end])
    console.log('Movement and audio',report.liveEvents,report.leak.slice(0,7))
    assert((await events()).includes('start'),'mapped stick did not start the match')
    await key('m');await wait(650)
    assert(await p.evaluate(t=>levels.some(s=>s.at>t+230),end),'no sound when unmuted')
    assert.equal(report.leak.length,0,'audio during silent phase change')
    // A fresh match leaves the full draw window clear of the first hit.
    await key('p');await wait(163);await key('r');await wait(312)
    const shoulder=pressed=>p.evaluate(pressed=>{pad.buttons[5]={pressed,value:+pressed}},pressed)
    await shoulder(true)
    report.chargeSamples=await sampleDrawBar(p,false,805)
    report.charged=Math.max(...report.chargeSamples)
    await p.screenshot({path:out+'/iaido.jpg',quality:95})
    await shoulder(false);await wait(165)
    report.released=await readDrawBar(p)
    console.log('RB iaido',report.charged,report.released)
    assert(report.charged>197&&report.released<174,'gamepad charge or release failed')
    assert.deepEqual(report.errors,[])
    console.log('PASS controller deadzone, charged draw, orbit, delayed re-entry and mute transition')
}finally{
    writeFileSync(out+'/report.json',JSON.stringify(report,null,2))
    await browser.close()
}
