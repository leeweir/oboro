// Run against a live local renderer. All input goes through Chrome and Epic's WebRTC channel.
import {chromium} from 'playwright-core'
import {checkRun} from '../webgpu/outcome.mjs'
import {hudChecks} from '../hud-check.mjs'
import assert from 'node:assert/strict'
import {mkdirSync,readFileSync,writeFileSync,existsSync} from 'node:fs'
const browser=await chromium.launch({executablePath:process.env.CHROME||'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  headless:true,args:['--use-angle=metal','--disable-background-timer-throttling','--disable-renderer-backgrounding']})
const W=+(process.env.W||1440),H=+(process.env.H||900),out=process.env.OUT||'.tools/stream-test'
const p=await browser.newPage({viewport:{width:W,height:H},acceptDownloads:true})
const hud=await hudChecks(p,'video')
mkdirSync(out,{recursive:true})
const record={warnings:[],errors:[],keys:[],samples:[]}
const stamp=Date.now()
const elapsed=()=>+(1e-3*(Date.now()-stamp)).toFixed(2)
p.on('pageerror',e=>{record.errors.push(e.message);console.log('exception',e.message)})
p.on('console',m=>{if(['warning','error'].includes(m.type())){record.warnings.push(m.text().slice(0,235));if(record.warnings.length<12)console.log(m.text().slice(0,235))}})
const wait=ms=>p.waitForTimeout(ms)
const shot=async(name,delay=0)=>{
  if(delay)await wait(delay)
  await p.screenshot({path:out+'/'+name+'.jpg',quality:94,timeout:6500})
  console.log(elapsed(),name)
}
const key=async(k,ms=57)=>p.keyboard.press(k,{delay:ms})
const report=async()=>p.evaluate(async()=>{
  const video=document.querySelector('video')
  const data={width:video?.videoWidth,height:video?.videoHeight,time:video?.currentTime,decoded:video?.getVideoPlaybackQuality().totalVideoFrames}
  for(const rtc of window.peers){
    if(rtc.connectionState!=='connected')continue
    const stats=await rtc.getStats()
    for(const r of stats.values()){
      if(r.type==='inbound-rtp'){
        if(r.kind==='video'){
          Object.assign(data,{fps:r.framesPerSecond,decoded:r.framesDecoded,dropped:r.framesDropped,bytes:r.bytesReceived,loss:r.packetsLost,
            codec:stats.get(r.codecId)?.mimeType,averageDecodeMs:Math.round(10000*r.totalDecodeTime/r.framesDecoded)/10})
        } else if(r.kind==='audio') Object.assign(data,{audioBytes:r.bytesReceived,audioEnergy:r.totalAudioEnergy})
      }
    }
  }
  return data
})
try{
  await p.addInitScript(()=>{
    const RTC=window.RTCPeerConnection;window.peers=[]
    window.RTCPeerConnection=class extends RTC{constructor(...opts){super(...opts);window.peers.push(this)}}
  })
  await p.goto(process.env.GAME_URL||'http://127.0.0.1:8808/')
  await p.evaluate(()=>document.fonts.ready)
  await shot('00-Cover')
  await p.waitForFunction(()=>!document.querySelector('button').disabled,null,{timeout:125000})
  const btn=await p.textContent('button')
  assert.equal(btn,'踏入神社')
  record.readyTime=elapsed()
  await p.click('button')
  await p.waitForFunction(()=>document.querySelector('video')?.currentTime>0&&document.body.classList.contains('live'),null,{timeout:15000})
  await shot('01-Draw',660)
  await shot('02-Sakuya',660)
  await shot('03-Oni',747)
  await shot('04-Shrine',2220)
  console.log(await report())
  if(!process.env.REPLAY){
    await key('p');await shot('05-Pause',345)
    await hud.hidden('stream pause')
    await key('r');await wait(317)
    await key('c');await key('1');await shot('06-Photo',274)
    await key('h');await p.keyboard.down('ArrowRight');await wait(508);await p.keyboard.up('ArrowRight')
    await hud.hidden('stream photo')
    const save=p.waitForEvent('download',{timeout:6000})
    await key('v')
    await (await save).saveAs(out+'/07-Postcard.png')
    await key('c');await wait(222)
    record.hud=await hud.visible()
    record.fullscreen=record.hud.full
    await key('f');await wait(191)
    await key('p');await wait(288);await key('r');await wait(313)
    if(process.env.QUICK){await key('q');await shot('08-Soul',408);await shot('09-Return',1092)}
    else{
      // Detect the length of the gold warning line in decoded video, no access to game memory.
      await p.exposeFunction('block',async(red,fill)=>{
        const k=red?'Space':'k'
        record.keys.push({at:elapsed(),k,fill})
        console.log('respond',k,elapsed(),fill)
        await key(k,67)
      })
      if(!process.env.HOLD)await p.evaluate(()=>{
        const v=document.querySelector('video'),w=v.videoWidth,h=v.videoHeight,q=Math.min(w/1370,h/790)
        const c=document.createElement('canvas');c.width=154;c.height=28
        const ctx=c.getContext('2d',{willReadFrequently:true})
        let locked=0,max=0
        function inspect(){
          v.requestVideoFrameCallback(inspect)
          if(performance.now()<locked)return
          ctx.drawImage(v,w*.5-77*q,h-137*q,154*q,28*q,0,0,154,28)
          const d=ctx.getImageData(0,0,154,28).data
          let peak=0,r=0,g=0
          // Reject broad flashes from the arena. Read only the narrow, high-contrast gauge.
          for(let y=22;y<=24;y++){
            let n=0
            for(let x=0;x<154;x++){
              const i=4*(x+154*y)
              n+=(d[i]>151&&d[i+1]>113&&d[i+2]<173&&d[i]-d[i+2]>43&&d[i+1]-d[i+2]>11&&d[i+1]-d[i+1-4*154*4]>40)?1:0
            }
            peak=Math.max(peak,n)
          }
          // The calligraphic label can mask the panel color. Use the strip below it.
          let samples=0
          for(let y=14;y<19;y++)for(let x=4;x<150;x+=2){const i=4*(x+154*y);r+=d[i];g+=d[i+1];samples++}
          const red=r>samples*103&&r>g*1.9+samples*9
          max=Math.max(max,peak)
          window.peak=max
          if(peak>(red?114:88)){
            locked=performance.now()+590
            window.block(red,peak)
          }
        }
        v.requestVideoFrameCallback(inspect)
      })
      await key('q')
      await p.keyboard.down('j')
      const start=Date.now()
      for(let i=0;i<45;i++){
        await wait(945)
        if([0,2,4,7,9,11,14,17,20,23,26,29,34,40].includes(i))await shot('Fight-'+i)
        if(i%4===1){
          const diag=await report()
          diag.elapsed=elapsed()
          record.samples.push(diag)
          console.log(diag.fps,diag.decoded,diag.audioBytes,'line',await p.evaluate(()=>window.peak))
        }
        if(!process.env.HOLD&&[5,10,15,20,25,30].includes(i))await key('q')
        if(process.env.CHECK_LOG&&existsSync('.tools/logs/stream.log')){
          const log=readFileSync('.tools/logs/stream.log','utf8')
          const end=log.match(/OBORO END .+/)
          if(end){record.end=end[0];await wait(4050);break}
        }
        if(Date.now()-start>44000)break
      }
      await p.keyboard.up('j')
      await shot('Result')
      await hud.hidden('stream result')
      await key('r')
      await shot('Again',319)
    }
  }else{
    for(let n=0;n<31;n++){await wait(952);if([0,3,9,15,21,25,28].includes(n))await shot('Replay-'+n)}
  }
  record.video=await report()
  console.log('final',record.video)
  if(!process.env.QUICK&&!process.env.REPLAY){
    record.outcome=await checkRun(browser,out,!!process.env.HOLD,record.video.width/record.video.height)
    console.log('HUD',record.outcome)
  }
  assert(record.video.decoded>85)
  assert(record.video.audioBytes>0&&record.video.audioEnergy>0,'No audio received')
  assert.equal(record.errors.length,0)
} catch(e){
  await shot('Failure').catch(()=>{})
  console.log(await p.evaluate(()=>document.body.innerText).catch(()=>null))
  throw e
} finally{
  writeFileSync(out+'/report.json',JSON.stringify(record,null,2))
  await browser.close()
}
