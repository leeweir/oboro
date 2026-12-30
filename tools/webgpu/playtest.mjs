// All gameplay input is issued to the visible canvas. The test reads the gold
// timing line from rendered video and never calls into the game's memory.
import {chromium} from 'playwright-core'
import {mkdirSync,readFileSync,writeFileSync} from 'node:fs'
import assert from 'node:assert/strict'
import {records as replayCodec} from '../../web/trials/record.js'
import {referee} from '../../worker/judge.js'
import {arm,take} from './record.mjs'
import {checkRun} from './outcome.mjs'
import {hudChecks} from '../hud-check.mjs'
import {watchBattle,readDrawBar,sampleDrawBar} from '../duel-vision.mjs'
import {touchDuel} from './touch-duel.mjs'
import {checkPostcard} from './postcard-check.mjs'

const {CHROME,HEIGHT,WIDTH,OUT,TIER,MOBILE,HOLD,QUICK,GAME_URL,DPR,ENTER,OPT,CAPTURE}=process.env
const PLAY=!HOLD&&(process.env.PLAY||CAPTURE)
if(MOBILE&&CAPTURE)throw Error('CAPTURE is only available in the desktop combat test')
const touchFight=MOBILE&&PLAY
if(touchFight&&(process.env.TOUCH_CHECK||ENTER))throw Error('Use separate runs for touch-only combat and touch menu checks.')
const w=Number(WIDTH||1440),h=Number(HEIGHT||900),out=OUT||'.tools/webgpu-local'
const url=new URL(GAME_URL||'http://127.0.0.1:8900/')
const codec=replayCodec()
const chosen=process.env.TRIAL
const trial=chosen==='daily'?codec.daily(codec.dailyDay(Date.now())):Number(chosen||4)
assert(codec.valid(trial))
const checkTheme=!!process.env.CHECK_THEME
if(checkTheme)assert(url.hostname==='127.0.0.1'&&process.env.MUTE_FIGHT&&(HOLD||PLAY)&&!MOBILE,'CHECK_THEME needs a muted local desktop fight')
if(TIER)url.searchParams.set('tier',TIER)
if(OPT)for(const [k,v] of new URLSearchParams(OPT))url.searchParams.set(k,v)
mkdirSync(out,{recursive:true})
const browser=await chromium.launch({executablePath:CHROME||'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
    headless:process.env.HEADED!=='1',args:['--use-angle=metal','--disable-background-timer-throttling','--disable-renderer-backgrounding',...(process.env.HEADED==='1'?['--mute-audio']:[])]})
const p=await browser.newPage({viewport:{width:w,height:h},deviceScaleFactor:+DPR||1,hasTouch:!!MOBILE,acceptDownloads:true})
const hud=await hudChecks(p,'#canvas')
if(process.env.SLOW_SHOT)await p.addInitScript(()=>{
    const grab=ImageCapture.prototype.grabFrame
    window.captureProbe={requests:0}
    window.addEventListener('oboro-save',e=>{captureProbe.requests++;captureProbe.id=String(e.detail)})
    ImageCapture.prototype.grabFrame=async function(...args){
        const id=document.body.dataset.postcard
        if(id){
            captureProbe.started=id
            await new Promise(resolve=>setTimeout(resolve,1250))
            captureProbe.pending=document.body.dataset.postcard
        }
        return grab.apply(this,args)
    }
})
// Exercise the same binary without counting automated QA as public visits.
const published = url.origin==='https://leeweir.github.io' && url.pathname.startsWith('/oboro/')
const liveStats=published&&process.env.LIVE_UMAMI==='1'
if(published&&!liveStats)await p.addInitScript(()=>{try{localStorage.setItem('umami.disabled','1')}catch{}})
const observeDuel=touchFight||liveStats||process.env.UE_EVENTS==='1'
if(observeDuel)await p.addInitScript(()=>{
    window.gameMilestones=[]
    window.addEventListener('oboro-duel',({detail})=>window.gameMilestones.push(detail))
})
// Observe the actual WebAudio output without connecting a second speaker.
await p.addInitScript(()=>{
    const connect=AudioNode.prototype.connect
    const monitored=new WeakSet()
    AudioNode.prototype.connect=function(...args){
        const result=connect.apply(this,args)
        if(args[0]!==this.context.destination||monitored.has(this))return result
        monitored.add(this)
        const analyser=this.context.createAnalyser()
        analyser.fftSize=2048
        connect.call(this,analyser)
        const samples=new Float32Array(analyser.fftSize)
        window.mix=window.mix||{peak:0,alive:0,rms:0,nodes:0}
        window.mix.nodes++
        setInterval(()=>{
            analyser.getFloatTimeDomainData(samples)
            let power=0,peak=0
            for(const v of samples){power+=v*v;peak=Math.max(Math.abs(v),peak)}
            const rms=Math.sqrt(power/samples.length)
            if(rms>.0001){
                window.mix.alive++
                if(window.themeProbe&&window.themeProbe.frames.length<10){
                    window.themeProbe.rate=analyser.context.sampleRate
                    window.themeProbe.frames.push(samples.slice())
                }
            }
            window.mix.peak=Math.max(window.mix.peak,peak)
            window.mix.rms=Math.max(window.mix.rms,rms)
        },127)
        return result
    }
})
// Compare the live game mix with the local master, allowing for resampling,
// codec loss, the rain bed and mixer latency. Only numeric scores leave Chrome.
async function compareTheme(encoded){
    const {rate,frames}=window.themeProbe
    delete window.themeProbe
    if(frames.length<7)return []
    const decoder=new OfflineAudioContext(1,1,rate)
    const source=await decoder.decodeAudioData(Uint8Array.from(atob(encoded),c=>c.charCodeAt(0)).buffer)
    const mono=new Float32Array(Math.min(source.length,rate*2))
    for(let c=0;c<source.numberOfChannels;c++){
        const data=source.getChannelData(c)
        for(let i=0;i<mono.length;i++)mono[i]+=data[i]
    }
    // Skip the fade-in. Compare several separate 2048-sample windows.
    return frames.slice(2,10).map(samples=>{
        let best=0
        for(let offset=0;offset<mono.length-samples.length;offset++){
            let xy=0,xx=0,yy=0
            for(let i=0;i<samples.length;i+=8){
                const x=samples[i],y=mono[offset+i]
                xy+=x*y;xx+=x*x;yy+=y*y
            }
            best=Math.max(best,xy/Math.sqrt(xx*yy+1e-18))
        }
        return +best.toFixed(3)
    })
}
const report={errors:[],warnings:[],external:[],httpFailures:[],keys:[],samples:[],browser:browser.version(),url:url.href}
const statsScript='https://cloud.umami.is/script.js'
const statsApi='https://gateway.umami.is/api/send'
if(liveStats){
    const stats=report.analytics={scripts:0,records:[]}
    p.on('response',r=>{
        if(r.url()===statsScript&&r.ok())stats.scripts++
        const req=r.request()
        if(r.url()!==statsApi||req.method()!=='POST')return
        const {type,payload}=req.postDataJSON()
        const {tag,name,url,website}=payload
        const valid=type==='event'&&url==='/oboro/'&&tag==='oboro'&&website==='b72a1b50-0b5a-4d61-a9f5-d3878d826048'&&
              !('data' in payload)&&!('id' in payload)&&!/[?#]/.test(payload.referrer||'')
        const record={event:name||'view',status:r.status(),valid}
        stats.records.push(record)
        // Keep private Umami cache values and session tokens out of the report.
        r.json().then(body=>{
            record.hasCache=Boolean(body?.cache)
            record.filtered=body?.beep==='boop'||!!body?.disabled
            record.accepted=r.ok()&&!record.filtered&&!body?.error&&record.hasCache
            console.log('Umami',tag,record.event,record.status,valid,record.accepted,record.hasCache)
        }).catch(()=>{record.accepted=false})
    })
}
if(CAPTURE)await arm(p)
const log=[],stamp=Date.now(),clock=()=>Math.round((Date.now()-stamp)/10)/100
if(process.env.PAGES_NETWORK){
    const net=report.downloads={chunks:0,bytes:0,attemptsFailed:[],navigations:0}
    p.on('framenavigated',f=>{if(f===p.mainFrame())net.navigations++})
    p.context().on('requestfailed',r=>{
        const u=new URL(r.url())
        if(u.origin===url.origin&&u.pathname.includes('/pack/')&&u.pathname.endsWith('.bin')){
            const error=r.failure()?.errorText
            net.attemptsFailed.push([u.pathname,error])
            console.log(clock(),'Chunk failed',u.pathname,error)
        }
    })
    p.context().on('response',r=>{
        const u=new URL(r.url())
        if(u.origin!==url.origin||!u.pathname.includes('/pack/')||!u.pathname.endsWith('.bin'))return
        if(!r.ok()){
            net.attemptsFailed.push([u.pathname,r.status()])
            console.log(clock(),'Chunk failed',u.pathname,r.status())
            return
        }
        net.chunks++
        net.bytes+=Number(r.headers()['content-length']||0)
        if(net.chunks===1||net.chunks%5===0)console.log(clock(),'Chunk headers received',net.chunks,net.bytes)
    })
    p.on('console',m=>{
        const s=m.text()
        if(/PAGE ISOLATION|SW STORED .*\.(?:wasm|ucas|pak) |UE_RUN BOOT|LOADSTEP .* failed/.test(s))console.log(clock(),s.slice(0,170))
    })
}
p.on('pageerror',e=>{report.errors.push(e.message);console.log('exception',e.message.slice(0,270))})
p.on('crash',()=>report.errors.push('Browser tab crashed'))
p.on('console',m=>{
    const msg=m.text()
    log.push(clock()+' '+m.type()+' '+msg.slice(0,2000))
    if(/UE_RUN (?:ERROR|READY|DONE)|WebGPU tier:|PAGE (?:SHELL|COVER)/.test(msg))console.log(clock(),msg.slice(0,235))
    if(['error','warning'].includes(m.type())){
        report.warnings.push(msg.slice(0,330))
        if(report.warnings.length<12)console.log('!',msg.slice(0,240))
    }
})
p.on('request',req=>{
    if(liveStats&&[statsScript,statsApi].includes(req.url()))return
    const target=new URL(req.url())
    if(/^https?:$/.test(target.protocol)&&target.origin!==url.origin&&!report.external.includes(target.origin))
        report.external.push(target.origin)
})
p.on('response',r=>{
    if(r.status()<400)return
    const path=new URL(r.url()).pathname
    log.push('HTTP '+r.status()+' '+path)
    // Epic's session-mode launchers probe for a UAT logger. The stock player
    // intentionally returns 404 there outside of a BuildCookRun -run session.
    if(r.status()===404&&path.endsWith('/__ue/log')&&url.searchParams.get('ue-session')==='1')return
    report.httpFailures.push([r.status(),path])
})
const wait=n=>p.waitForTimeout(n)
const key=(k,delay=52)=>p.keyboard.press(k,{delay})
const shot=async(label,delay=0)=>{
    if(delay)await wait(delay)
    await p.screenshot({path:out+'/'+label+'.jpg',quality:95,timeout:9000})
    console.log(clock(),label)
}
const readState=async()=>p.evaluate(()=>{
    const c=document.getElementById('canvas')
    return {cover:document.body.dataset.cover,ready:document.body.dataset.ready,viewport:[innerWidth,innerHeight],
       resolution:[c.width,c.height],isolation:crossOriginIsolated,locked:!!document.pointerLockElement,
       fps:window.oboroFrames||0,meter:window.meterPeak||0,mix:window.mix,frames:window.totalFrames||0,
       error:document.getElementById('error-text')?.innerText?.slice(0,320),fullscreen:!!document.fullscreenElement}
})
try{
    await p.goto(url.href,{timeout:Number(process.env.PAGE_TIMEOUT||45000),waitUntil:'domcontentloaded'})
    await shot('00-Arrival',565)
    await p.waitForFunction(()=>['click','lifted','failed','ended'].includes(document.body.dataset.cover),null,{timeout:Number(process.env.READY_TIMEOUT||175000)})
    report.first=await readState()
    report.readyTime=clock()
    await shot('01-Gate',265)
    assert.equal(report.first.isolation,true)
    assert.equal(report.first.cover,'click')
    if(MOBILE&&w<h&&await p.locator('#rotate').isVisible()){
        report.rotate=await p.locator('#rotate').textContent()
        await p.setViewportSize({width:h,height:w})
        await shot('01-Turned',537)
    }
    if(CAPTURE)await p.evaluate(()=>window.startOboroCapture())
    if(chosen){
        const choose=key=>p.locator('#oboro-trials button[data-act="'+key+'"]:visible').first().click()
        if(chosen==='daily'){
            await choose('daily')
            await shot('Selected-daily',190)
            await choose('today')
        }else{
            await choose('roster')
            await choose('boss'+(trial&3))
            await choose('rank'+(trial>>2))
            await shot('Selected-lord',270)
            await choose('fight')
        }
    }else if(ENTER)await key('Enter')
    else if(MOBILE)await p.touchscreen.tap(p.viewportSize().width*.5,p.viewportSize().height*.74)
    else await p.mouse.click(w*.23,h*.69)
    await p.waitForFunction(()=>document.body.dataset.cover==='lifted',null,{timeout:12000})
    await shot('02-Draw',635)
    await shot('03-Fox',608)
    await shot('04-Oni',773)
    await shot('05-Shrine',2305)
    report.initial=await readState()
    if(touchFight){
        await touchDuel(p,{report,shot,clock,lord:trial&3})
    }else if(MOBILE){
        const [W,H]=report.initial.resolution
        const {width,height}=p.viewportSize()
        const q=Math.max(.54,Math.min(2.7,W/(W<H?628:1370),H/(W<H?908:790)))
        const cdpt=await p.context().newCDPSession(p)
        const press=async(x,y)=>{
            if(!process.env.FINGER)return p.touchscreen.tap(x,y)
            await cdpt.send('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[{x,y}]})
            await wait(+process.env.FINGER)
            await cdpt.send('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]})
        }
        const tap=(x,y)=>press((W-x*q)*width/W,(H-y*q)*height/H)
        const option=(i)=>press((W-(67+74*i)*q)*width/W,67*q*height/H)
        const photoButton=(i)=>press((W-(97+145*i)*q)*width/W,60*q*height/H)
        await tap(98,273)
        await shot('06-Summon',419)
        await shot('07-Close',1178)
        await option(0)
        await shot('08-Pause',266)
        if(process.env.TOUCH_CHECK){
            await hud.hidden('touch pause',()=>option(1))
            await press(width*.5,(H*.5+186*q)*height/H)
            await shot('09-TouchRestart',237)
            await option(3)
            await shot('10-TouchCamera',265)
            assert.equal(await p.evaluate(()=>document.body.dataset.photo),'1','tap did not open camera')
            await photoButton(1)
            await shot('11-TouchPortrait',312)
            if(process.env.PINCH){
                const hands=span=>[0,1].map(id=>({id,x:width*(.5+(id?span:-span)),y:height*.52}))
                const send=(type,touchPoints)=>cdpt.send('Input.dispatchTouchEvent',{type,touchPoints})
                await send('touchStart',hands(.12))
                await wait(98)
                for(let v=1;v<=8;v++){await send('touchMove',hands(.12+v*.006));await wait(33)}
                await send('touchEnd',[])
                await shot('11-Zoom',214)
            }
            const save=p.waitForEvent('download',{timeout:5600})
            await photoButton(2)
            if(process.env.SLOW_SHOT){
                await p.waitForFunction(()=>!!captureProbe.started,null,{timeout:3000})
                await shot('12-Pending',740)
            }
            const download=await save
            await download.saveAs(out+'/12-TouchPostcard.png')
            await wait(596)
            if(process.env.SLOW_SHOT){
                report.capture=await p.evaluate(()=>({...captureProbe,active:document.body.dataset.postcard}))
                assert.equal(report.capture.requests,1)
                assert.equal(report.capture.pending,report.capture.id)
                assert(!report.capture.active)
                await shot('12-Restored')
                report.capture.pixels=await checkPostcard(browser,out)
                await p.bringToFront()
            }
            await photoButton(3)
            await shot('13-TouchClean',236)
            await hud.hidden('touch photo',()=>option(1))
            await shot('14-TouchBack',271)
            await photoButton(0)
            await shot('15-HUD',289)
            assert.equal(await p.evaluate(()=>document.body.dataset.photo),'0','did not return from camera')
            // Tengu and Yuki can thrust during the first hold. A hit interrupts
            // iaido and the spear warning replaces the meter. Bind them first.
            const earlyThrust=(trial&3)===1||(trial&3)===2
            if(earlyThrust){
                const start=clock()
                await tap(98,273)
                await wait(Math.max(0,1140-(clock()-start)*1000))
            }
            const draw={x:(W-354*q)*width/W,y:(H-228*q)*height/H,id:0}
            await cdpt.send('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[draw]})
            // Allow for the end of the fox attack and its hit stop before the
            // 644 ms charge. Check the same full-width meter and release on all bosses.
            report.chargeSamples=await sampleDrawBar(p,true,earlyThrust?960:855)
            report.charged=Math.max(...report.chargeSamples)
            await shot('15-Iaido')
            await cdpt.send('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]})
            await shot('15-Release',229)
            report.released=await readDrawBar(p,true)
            console.log('Touch iaido',report.charged,report.released)
            assert(report.charged>197&&report.released<174,'touch charge or release failed')
            const stick={x:147*q*width/W,y:(H-215*q)*height/H,id:0}
            const sword={x:(W-127*q)*width/W,y:(H-133*q)*height/H,id:1}
            await cdpt.send('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[stick]})
            await wait(164)
            await cdpt.send('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[stick,sword]})
            await shot('16-RunSlash',427)
            await shot('17-Close',682)
            await cdpt.send('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]})
            report.hud=await hud.visible(()=>option(1))
            report.fullscreen=await p.evaluate(()=>!!document.fullscreenElement)
        }
    }else{
        if(!CAPTURE&&process.env.HEADED!=='1'){
            await key('p')
            await shot('06-Pause',266)
            await hud.hidden('pause')
            await key('r');await wait(339)
            await key('c');await key('1');await shot('07-Photo',245)
            await key('h');await p.keyboard.down('ArrowRight');await wait(287);await p.keyboard.up('ArrowRight')
            await hud.hidden('photo')
            assert.equal(await p.evaluate(()=>document.body.dataset.photo),'1')
            const save=p.waitForEvent('download',{timeout:5300})
            await key('v')
            const download=await save
            await download.saveAs(out+'/08-Postcard.png')
            await key('c');await wait(229)
            report.hud=await hud.visible()
            report.fullscreen=report.hud.full
            await key('f')
            await p.waitForFunction(()=>!document.fullscreenElement,null,{timeout:2200})
            await wait(242);await key('p');await wait(165);await key('r');await wait(312)
        }
        const test=PLAY||HOLD||QUICK?await watchBattle(p,{play:!!PLAY,keys:report.keys,clock,lord:trial&3}):null
        if(process.env.MUTE_FIGHT){
            await key('m')
            await wait(1080)
            report.mutedAt=(await readState()).mix.alive
        }
        if(!HOLD)await key('q')
        if(PLAY||HOLD){
            await p.keyboard.down('j')
            const ref=clock()
            for(let i=0;i<158;++i){
                await wait(i?892:390)
                if([0,2,5,8,10,13,16,20,23,27,31,35,39].includes(i)||i>39&&i%4===0)await shot('Fight-'+i)
                if(i%3===2){
                    const state=await readState()
                    report.samples.push({...state,at:clock()})
                    console.log(clock(),state.fps,'frames/s',state.meter)
                }
                if(!HOLD&&i%2===1&&test.free())await key('q')
                if(test.finished()||clock()-ref>(HOLD?36:145))break
            }
            await p.keyboard.up('j')
            await shot('Result',886)
            if(CAPTURE)await take(p,out+'/Oboro-Browser.mp4')
            if(!CAPTURE)await hud.hidden('result')
            if(process.env.MUTE_FIGHT){
                const before=(await readState()).mix.alive
                assert.equal(before,report.mutedAt,'sound leaked during a muted duel')
                if(checkTheme)await p.evaluate(()=>{window.themeProbe={frames:[]}})
                await key('m');await wait(checkTheme?1750:915)
                report.resumedSamples=(await readState()).mix.alive-before
                assert(report.resumedSamples>1,'unmuting on the result screen did not resume audio')
                if(checkTheme){
                    const wave=readFileSync(new URL('../../Art/Mix/Resolve.wav',import.meta.url))
                    report.themeMatch=await p.evaluate(compareTheme,wave.toString('base64'))
                    console.log('Resolve correlation',report.themeMatch)
                    assert(report.themeMatch.filter(n=>n>.7).length>=4,'result audio did not match Resolve')
                }
            }
            await key('r')
            await shot('Restart',647)
        }else{
            await shot('09-Soul',365)
            await shot('10-Slash',1034)
            await key('j');await shot('11-Strike',179)
        }
    }
    report.final=await readState()
    console.log(report.final)
    assert.equal(report.final.cover,'lifted')
    assert(report.final.mix?.peak>.0001,'silent WebAudio output')
    assert.deepEqual(report.external,[],'Unexpected external network request')
    assert.deepEqual(report.httpFailures,[],'HTTP request failed')
    assert.equal(report.errors.length,0)
    if(touchFight||((PLAY||HOLD)&&!MOBILE)){
        const run=await p.evaluate(()=>JSON.parse(localStorage.getItem('oboro.v3.runs')||'[]')[0])
        assert(run?.tape,'Missing local replay after the actual match')
        assert.equal(run.code,trial)
        const verify=referee(new WebAssembly.Module(readFileSync(new URL('../../worker/referee.wasm',import.meta.url))))
        const bytes=codec.fromText(run.tape)
        const judged=verify(bytes)
        assert(judged,'Replay of UE controls did not produce a result')
        for(const field of ['code','ticks','result','hits','parries','best'])assert.equal(judged[field],run[field],field)
        writeFileSync(out+'/Duel.oboro',bytes)
        report.replay=judged
        console.log('Verified UE battle via the Worker module',judged)
        report.outcome=await checkRun(browser,out,!!HOLD)
        console.log('HUD',report.outcome)
    }
    if(observeDuel){
        report.milestones=await p.evaluate(()=>window.gameMilestones)
        console.log('Duel signals',report.milestones)
        if(touchFight||((PLAY||HOLD)&&!MOBILE)){
            const played=report.milestones.slice(report.milestones.indexOf('start'))
            if(HOLD)assert.deepEqual(played.filter(name=>name!=='blood-moon'),['start','loss','restart'])
            else assert.deepEqual(played,['start','blood-moon',...(trial&3?[]:['mirror']),'finisher','win','restart'])
        }
    }
    if(liveStats){
        const expected=['view','oboro-ready','oboro-enter']
        let playing=false
        for(const m of report.milestones){
            if(m==='start')playing=true
            if(!playing)continue
            expected.push(m==='start'?'oboro-duel-start':'oboro-'+m)
            if(m==='restart')playing=false
        }
        const {records}=report.analytics
        for(let i=0;i<90&&(records.length<expected.length||records.some(e=>e.accepted===undefined));i++)await wait(200)
        assert.equal(report.analytics.scripts,1)
        assert.deepEqual(records.map(r=>r.event),expected)
        assert(records.every(r=>r.valid&&r.accepted&&r.status>=200&&r.status<300))
    }
    if(process.env.PAGES_WARM){
        const before=report.downloads?.chunks, t=clock()
        const scope=await p.evaluate(async()=>(await navigator.serviceWorker.getRegistration())?.scope)
        assert.equal(scope,new URL('./',url).href,'Unexpected service worker scope')
        await p.reload({waitUntil:'domcontentloaded',timeout:Number(process.env.PAGE_TIMEOUT||45000)})
        await p.waitForFunction(()=>['click','failed','ended'].includes(document.body.dataset.cover),null,{timeout:Number(process.env.READY_TIMEOUT||175000)})
        report.warm={readyTime:+(clock()-t).toFixed(2),state:await readState(),scope,
            chunks:before===undefined?undefined:report.downloads.chunks-before}
        console.log('Warm visit',report.warm.readyTime,scope,report.warm.chunks,'chunks')
        await shot('Warm',225)
        assert.equal(report.warm.state.cover,'click')
        assert.equal(report.warm.state.isolation,true)
        assert.deepEqual(report.external,[])
        assert.deepEqual(report.httpFailures,[])
        assert.deepEqual(report.errors,[])
    }
    assert.equal(log.some(t=>t.includes('UE_RUN ERROR')),false)
}catch(e){
    report.issue=e.message.slice(0,512)
    console.error(e)
    await shot('ERROR').catch(()=>{})
    process.exitCode=1
}finally{
    writeFileSync(out+'/console.log',log.join('\n'))
    writeFileSync(out+'/report.json',JSON.stringify(report,null,2))
    await browser.close()
}
