import {Stat} from '../web/schema.js'
// Deterministic game capture. All geometry, lighting, animation and HUD are rendered live.
import {chromium} from 'playwright-core'
import {build,preview} from 'vite'
import {spawn,execFileSync} from 'node:child_process'
import {once} from 'node:events'
import {writeFileSync,existsSync,mkdirSync} from 'node:fs'
import {cueTrack} from '../web/cues.js'

const W=Number(process.env.W||1920),H=Number(process.env.H||1080),rate=Number(process.env.FPS||60)
if(120%rate!==0)throw Error('Use a divisor of 120 for the recording rate')
const ff=process.env.FFMPEG||(existsSync('.tools/ffmpeg')?'.tools/ffmpeg':'ffmpeg')
const py=process.env.PYTHON||(existsSync('.tools/python/bin/python')?'.tools/python/bin/python':'python3')
const dest=process.env.MOVIE||'Showcase/Oboro-WebGL.mp4'
const outDir='.tools/cut',prefix='.tools/replay'
mkdirSync('Showcase',{recursive:true})
await build({mode:'film',logLevel:'error',build:{outDir,emptyOutDir:true},base:'./'})
const serve=await preview({build:{outDir},preview:{host:'127.0.0.1',port:4901},logLevel:'error'})
const browser=await chromium.launch({executablePath:process.env.CHROME||'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:true,args:['--use-angle=metal','--disable-background-timer-throttling','--enable-unsafe-swiftshader','--disable-backgrounding-occluded-windows']})
let encoder
try{
  const page=await browser.newPage({viewport:{width:W,height:H},deviceScaleFactor:1})
  page.on('console',m=>{if(m.type()==='error')console.error(m.text())})
  page.on('pageerror',e=>console.error(e))
  await page.addInitScript(()=>{let seed=73312;Math.random=()=>((seed=(Math.imul(1664525,seed)+1013904223)>>>0)/4294967296)})
  await page.goto(serve.resolvedUrls.local[0]+'?capture')
  await page.waitForFunction(()=>!!window.shot,null,{timeout:45000})
  await page.addStyleTag({content:'.utils,#skip,.sheet button{display:none!important} #menu{animation:none!important}.settle #record{margin-bottom:0}'})
  await page.evaluate(async rate=>{
    await document.fonts.ready
    const {Stat,Action,Attack,game:g,frame}=window.shot
    const s=g.stats,tick=1/120,anim=new Map()
    let lock=0,k=0,end=0
    window.recordFrame=()=>{
      let cue=0
      if(!end||end<s[Stat.EndingLength]+.04){
        for(let j=0;j<120/rate;j++,k++){
          let press=0,go=k>=593
          if(go){
            lock-=tick
            const ready=s[Stat.TimeToImpact]>0&&s[Stat.TimeToImpact]<=.218&&(s[Stat.BossAction]===Action.Windup||s[Stat.BossAction]===Action.Cleave)
            if(ready&&lock<=0){press=s[Stat.BossAttack]===Attack.BloodMoon?2:4;lock=.46}
            else if(s[Stat.Focus]>=100&&!s[Stat.ChangeTime]&&!ready&&Math.round(s[Stat.Elapsed]*120)%12===0)press=8
          }
          g.advance(tick,0,0,press,go?1:0)
          g.sample();cue|=s[Stat.Cues]
        }
        s[Stat.Cues]=cue
        frame(1/rate)
      }else s[Stat.Cues]=0
      if(s[Stat.Result])end+=1/rate
      for(const a of document.getAnimations()){
        if(!anim.has(a)){a.pause();anim.set(a,0)}
        const cur=anim.get(a)+1000/rate
        anim.set(a,cur)
        a.currentTime=cur
        if(cur>=a.effect.getComputedTiming().endTime){a.finish();anim.delete(a)}
      }
      return {s:Array.from(s),end,rain:Array.from(g.waves)}
    }
  },rate)
  const score=[],clips=[],dips=[]
  let now=0,last='',count=0
  const conduct=cueTrack((name,gain,speed=1,pan=0,delay=0)=>clips.push([now+delay,name,gain,speed,pan]),
    name=>{if(name!==last){score.push([now,name]);last=name}},()=>dips.push(now))
  encoder=spawn(ff,['-nostdin','-loglevel','error','-y','-f','image2pipe','-framerate',String(rate),'-vcodec','mjpeg','-i','pipe:0','-an',
    '-pix_fmt','yuv420p','-c:v','libx264','-preset','fast','-crf','19','-threads','5','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
    '-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int,fade=t=in:d=0.317',prefix+'.mp4'],{stdio:['pipe','ignore','inherit']})
  const complete=once(encoder,'exit')
  const stop=+process.env.LIMIT||48
  for(;count<rate*stop;){
    const {s,end,rain}=await page.evaluate(()=>window.recordFrame())
    now=count/rate
    conduct(s,false,rain)
    const data=await page.screenshot({type:'jpeg',quality:96})
    if(!encoder.stdin.write(data))await once(encoder.stdin,'drain')
    if(count%(rate*2)===0){console.log('frame',count,'game',s[Stat.Elapsed].toFixed(2),'Boss',s[Stat.BossHP],'parry',s[Stat.Parries],'end',end.toFixed(2));writeFileSync(prefix+'-'+count+'.jpg',data)}
    ++count
    if(end>=s[Stat.EndingLength]+1.806){
      if(s[Stat.Result]!==1||!s[Stat.Rage]||s[Stat.Parries]<1)throw Error('Fight did not finish successfully')
      break
    }
  }
  encoder.stdin.end()
  if((await complete)[0])throw Error('Failed to encode video')
  const seconds=count/rate
  writeFileSync(prefix+'.json',JSON.stringify({seconds,score,clips,dips,rate,count,W,H},null,1))
  execFileSync(py,['tools/score.py',prefix],{stdio:'inherit'})
  execFileSync(ff,['-nostdin','-v','error','-y','-i',prefix+'.mp4','-i',prefix+'.wav','-c:v','copy','-c:a','aac','-b:a','256k','-movflags','+faststart','-metadata','title=胧月 · 月影神社  |  WebGL 实机演示','-shortest',dest],{stdio:'inherit'})
  console.log(dest,seconds,rate,W,H,clips.length,score)
}finally{
  if(encoder&&encoder.exitCode===null)encoder.kill()
  await browser.close()
  await serve.close()
}
