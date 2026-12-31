import {Stat,Action,Attack,Cues} from './schema.js'
import {createMatch,Buttons} from './core.js'
import {createStage} from './stage.js'
import {effects} from './fx.js'
import {makeHUD} from './hud.js'
import {soundscape} from './sound.js'
import * as T from 'three'
import {photoMode} from './photo.js'
import {gamepad} from './gamepad.js'
import {records} from './trials/record.js'
import {readSettings,writeSettings,defaults,bindings,assignKey} from './settings.js'
import {openBook} from './trials/book.js'
import {trialHub} from './trials/hub.js'
import {session} from './trials/session.js'
import styles from './trials/hub.css?raw'
import cuts from '../Art/UI/Trials/angles.json'
const plates=import.meta.glob(['../Showcase/V3/*-views.jpg','!../Showcase/V3/Yuki-views.jpg'],{eager:true,query:'?url',import:'default'})
const frost=new URL('../Art/UI/Trials/Frost-views.jpg',import.meta.url).href
const studies=['Akaki','Tengu','Yuki','Raijin','Sakuya'].map(name=>({
  file:name==='Yuki'?frost:plates['../Showcase/V3/'+name+'-views.jpg'],
  cuts:name==='Yuki'?[0,1/3,2/3,1]:cuts[name]
}))
const posters=[
  new URL('../Art/UI/Trials/Akaki.jpg',import.meta.url).href,
  new URL('../Art/UI/Trials/Tengu.jpg',import.meta.url).href,
  new URL('../Art/UI/Trials/Frost.jpg',import.meta.url).href,
  new URL('../Art/UI/Trials/Raijin.jpg',import.meta.url).href
]
const $=sel=>document.querySelector(sel)
const wasm=new URL('./duel.wasm',import.meta.url)
async function start(){
  const game=await createMatch(await (await fetch(wasm)).arrayBuffer())
  const stage=await createStage($('#world'),game)
  const shade=makeHUD(),sound=soundscape()
  const params=new URLSearchParams(location.search)
  const capture=(import.meta.env.DEV||import.meta.env.MODE==='film')&&params.has('capture')
  const codec=records()
  let storage
  try{storage=localStorage}catch{}
  let settings=readSettings(storage),actionMap=bindings(settings),binding=null
  const book=openBook(codec,storage,location.origin==='https://leeweir.github.io'&&location.pathname.startsWith('/oboro/'))
  const hub=capture?null:trialHub(codec,book,posters,styles,false,studies)
  const trial=session(game,codec,hub)
  let pending=false,blocked=false,practice=false,practiceSpeed=1,installPrompt=null
  let pressed=0,last=performance.now(),acc=0,mode='',shock=0
  const keys=new Set(),held=new Map(),stick=$('#stick'),axis=new T.Vector2()
  const shake=new T.Vector3(),marker=new T.Vector3()
  const systemReduced=matchMedia('(prefers-reduced-motion: reduce)')
  const reduced=()=>settings.motion==='on'||(settings.motion==='system'&&systemReduced.matches)
  const fx=effects(stage,game,reduced)
  const photo=()=>{if(!trial.watching&&!pending&&(mode==='photo'||!mode))menu(mode?'':'photo')}
  const photos=photoMode(game,stage,photo)
  const pad=gamepad({photo,pause,restart:reset,active:shade.controller,picture:photos.controller,
    action:(hit,mask)=>{
      if(hit)sound.open()
      pressed|=hit
      if(mask)held.set('pad',mask)
      else held.delete('pad')
    }})
  shade.sound(sound.enabled())
  function applySettings(save=false){
    reduced()
    actionMap=bindings(settings)
    document.body.classList.toggle('colorblind',!!settings.colorblind)
    document.body.classList.toggle('calm-flash',settings.flash==='calm')
    document.body.classList.toggle('big-touch',settings.touch==='large')
    sound.setVolumes(settings)
    shade.applySettings(settings)
    const badge=$('#practice-badge')
    if(badge){
      badge.hidden=!practice
      badge.textContent='练习 · 不死 · 满精力'+(practiceSpeed!==1?' · '+practiceSpeed+'×':'')
    }
    if(save)writeSettings(storage,settings)
  }
  const quick=reduced()||params.has('quick')
  if(quick)game.skip()
  function clearInput(){
    pressed=0;keys.clear();held.clear();axis.set(0,0);stick.firstChild.style.transform=''
    document.querySelectorAll('.pressed').forEach(b=>b.classList.remove('pressed'))
  }
  function menu(next){
    if(mode==='photo'||next==='photo')photos.visible(next==='photo')
    mode=next;clearInput()
    shade.menu(mode==='photo'?'':mode,game.stats);sound.pause(mode==='pause'||mode==='photo')
    last=performance.now();acc=0
  }
  function syncPractice(){
    const badge=$('#practice-badge'),button=$('#practice')
    if(badge)badge.hidden=!practice
    if(button)button.textContent=practice?'退出练习':'练习模式'
    document.body.classList.toggle('training',practice)
    if(badge)badge.textContent='练习 · 不死 · 满精力'+(practiceSpeed!==1?' · '+practiceSpeed+'×':'')
    const speed=$('#opt-speed')
    if(speed)speed.value=String(practiceSpeed)
  }
  function reset(job={code:trial.code},type=1,skip=true){
    if(!codec.valid(job.code))job={code:trial.code}
    trial.begin(job,type,skip)
    game.practice(practice?1:0)
    trial.setPractice(practice)
    shock=0;menu('')
    syncPractice()
    for(const id of ['#notice','#damage','#wound'])$(id).getAnimations().forEach(a=>a.cancel())
  }
  async function switchTrial(command){
    pending=true
    const job=hub.job
    try{
      await stage.equip(job.code&3)
      reset(job,command,quick)
    }catch(e){
      console.error(e)
      hub.invalid('对手模型载入失败，请检查网络后重试。')
      reset()
    }finally{pending=false}
  }
  function pause(){
    if(!trial.watching&&!pending&&!game.stats[Stat.Result])menu(mode?'':'pause')
  }
  function trigger(k,v){
    if(mode||trial.watching||pending||game.stats[Stat.Result])return
    if(v){pressed|=v;held.set(k,v)}
  }
  const keymap={ArrowUp:'KeyW',ArrowDown:'KeyS',ArrowLeft:'KeyA',ArrowRight:'KeyD'}
  addEventListener('keydown',e=>{
    if(pending||e.ctrlKey||e.altKey||e.metaKey)return
    if(binding){
      e.preventDefault()
      if(e.code!=='Escape'&&assignKey(settings,binding,e.code))applySettings(true)
      else applySettings(false)
      binding=null
      return
    }
    if(mode==='photo'){
      e.preventDefault()
      if(!e.repeat||e.code.startsWith('Arrow')||e.code==='Minus'||e.code==='Equal')photos.key(e.code)
      return
    }
    const k=keymap[e.code]||e.code
    if(k==='Space' && !mode)e.preventDefault()
    if(e.repeat)return
    sound.open()
    if(k==='KeyC'&&!mode){photo();return}
    if(k==='Enter'&&game.stats[Stat.IntroTime]){game.skip();return}
    if(k==='KeyF'){if(!$('#full').hidden)$('#full').click();return}
    if(k==='KeyM'){shade.sound(sound.toggle());return}
    if(k==='Escape'||k==='KeyP'){pause();return}
    if(k==='KeyR'&&mode){reset();return}
    if(mode||game.stats[Stat.Result])return
    const button=actionMap[e.code]
    if(button){keys.add(e.code);trigger(e.code,button)}
  })
  addEventListener('keyup',e=>{
    const k=keymap[e.code]||e.code
    keys.delete(k);held.delete(k);keys.delete(e.code);held.delete(e.code)
  })
  const arena=$('#world')
  arena.addEventListener('contextmenu',e=>e.preventDefault())
  arena.addEventListener('pointerdown',e=>{
    if(mode==='photo')return
    sound.open()
    if(e.button===0||e.button===2)trigger(e.pointerId,e.button===2?Buttons.KeyK:Buttons.KeyJ)
  })
  addEventListener('pointerup',e=>held.delete(e.pointerId))
  addEventListener('pointercancel',e=>held.delete(e.pointerId))
  document.querySelectorAll('[data-move]').forEach(button=>{
    button.onpointerdown=e=>{
      e.preventDefault();sound.open();button.classList.add('pressed')
      button.setPointerCapture(e.pointerId);trigger(e.pointerId,+button.dataset.move)
    }
    button.onlostpointercapture=e=>{held.delete(e.pointerId);button.classList.remove('pressed')}
    button.onclick=e=>{if(e.detail===0)trigger('assist',+button.dataset.move);held.delete('assist')}
  })
  const moveStick=e=>{
    if(!stick.hasPointerCapture(e.pointerId))return
    const r=stick.getBoundingClientRect()
    axis.set(e.clientX-r.x-r.width/2,r.y+r.height/2-e.clientY).divideScalar(r.width*.36).clampLength(0,1)
    stick.firstChild.style.transform='translate('+axis.x*29+'px,'+(-axis.y*29)+'px)'
  }
  stick.onpointerdown=e=>{sound.open();stick.setPointerCapture(e.pointerId);moveStick(e)}
  stick.onpointermove=moveStick
  stick.onlostpointercapture=()=>{axis.set(0,0);stick.firstChild.style.transform=''}
  $('#skip').onclick=()=>{sound.open();game.skip()}
  $('#audio').onclick=()=>shade.sound(sound.toggle())
  $('#full').onclick=()=>{
    if(document.fullscreenElement)document.exitFullscreen()
    else document.documentElement.requestFullscreen?.().catch(()=>{})
  }
  if(!document.fullscreenEnabled)$('#full').hidden=true
  $('#pause').onclick=pause;$('#resume').onclick=()=>menu('');$('#reset').onclick=()=>reset()
  $('#practice').onclick=()=>{
    practice=!practice
    if(practice)game.practice(1)
    reset()
    menu('')
  }
  for(const name of ['volume','music','sfx']){
    const input=$('#opt-'+name)
    input.oninput=()=>{settings[name]=+input.value;input.nextElementSibling.textContent=input.value;applySettings(true)}
  }
  $('#opt-shake').onchange=e=>{settings.shake=e.target.checked;applySettings(true)}
  $('#opt-colorblind').onchange=e=>{settings.colorblind=e.target.checked;applySettings(true)}
  $('#opt-motion').onchange=e=>{settings.motion=e.target.value;applySettings(true)}
  $('#opt-flash').onchange=e=>{settings.flash=e.target.value;applySettings(true)}
  $('#opt-touch').onchange=e=>{settings.touch=e.target.value;applySettings(true)}
  $('#opt-speed').onchange=e=>{practiceSpeed=+e.target.value||1;syncPractice()}
  const install=$('#install')
  addEventListener('beforeinstallprompt',e=>{e.preventDefault();installPrompt=e;if(install)install.hidden=false})
  install&&(install.onclick=async()=>{if(!installPrompt)return;installPrompt.prompt();await installPrompt.userChoice.catch(()=>null);installPrompt=null;install.hidden=true})
  addEventListener('appinstalled',()=>{installPrompt=null;if(install)install.hidden=true})
  const net=$('#net-status')
  const syncNet=()=>{if(net)net.hidden=navigator.onLine!==false}
  addEventListener('online',syncNet);addEventListener('offline',syncNet);syncNet()
  $('#opt-reset').onclick=()=>{settings=defaults();applySettings(true)}
  document.querySelectorAll('.bind').forEach(button=>{
    button.addEventListener('click',()=>{
      if(binding===button.dataset.bind){binding=null;applySettings(false);return}
      binding=button.dataset.bind
      for(const other of document.querySelectorAll('.bind'))other.classList.toggle('listening',other===button)
      button.querySelector('kbd').textContent='按键…'
    })
  })
  applySettings(false)
  addEventListener('blur',()=>{if(game.stats[Stat.Started]&&!mode&&!trial.watching&&!game.stats[Stat.Result])menu('pause')})
  document.addEventListener('visibilitychange',()=>{if(document.hidden&&game.stats[Stat.Started]&&!mode&&!trial.watching&&!game.stats[Stat.Result])menu('pause')})
  arena.addEventListener('webglcontextlost',e=>{e.preventDefault();if(!mode)menu('pause')})
  arena.addEventListener('webglcontextrestored',()=>stage.paint(0))
  const fps=document.createElement('output')
  let frames=0,stamp=last
  if(location.search.includes('debug')){
    fps.style='position:fixed;top:8px;left:45%;color:white;background:#0009;font:12px monospace'
    document.body.append(fps)
  }
  function tick(time){
    if(!capture)requestAnimationFrame(tick)
    const dt=Math.min(.1,Math.max(0,(time-last)*.001));last=time
    if(pending)return
    const command=capture?0:trial.poll(mode)
    if(command>=1&&command<=3){
      blocked=false
      switchTrial(command)
      return
    }
    if(blocked!==(command<0)){
      blocked=command<0
      clearInput()
      sound.pause(blocked||mode==='pause'||mode==='photo')
    }
    if(blocked)return
    if(!capture&&!trial.watching)pad.poll(mode,dt)
    if(mode)return
    let mask=0
    for(const value of held.values())mask|=value
    const x=axis.x+pad.axes[0]+Number(keys.has('KeyD'))-Number(keys.has('KeyA'))
    const y=axis.y+pad.axes[1]+Number(keys.has('KeyW'))-Number(keys.has('KeyS'))
    const elapsed=dt*(command===4?.5:command===5?2:1)*(practice?practiceSpeed:1)
    acc+=elapsed
    while(acc>=1/120){
      if(capture)game.advance(1/120,x,y,pressed,mask)
      else trial.step(codec.pack(x,y,pressed,mask))
      acc-=1/120;pressed=0
    }
    if(capture)game.sample()
    else trial.sample()
    output(elapsed,time,!trial.watching&&x*x+y*y>.025)
  }
  function output(dt,time,moving=false){
    const s=game.stats,cue=s[Stat.Cues]
    sound.play(s,moving,game.waves)
    if(!reduced() && settings.shake && (cue&(Cues.hurt|Cues.hit|Cues.parry)))shock=cue&(Cues.hurt|Cues.parry)?.086:.045
    shock=Math.max(0,shock-dt*.4)
    shake.set(Math.random()-.5,Math.random()-.5,.1*(Math.random()-.5)).multiplyScalar(shock)
    stage.sync(shake,false,reduced()?0:1)
    fx(dt,reduced())
    marker.copy(stage.bones[game.count].position);marker.y+=1.52
    marker.project(stage.cam)
    marker.x=(marker.x+1)*.5*innerWidth;marker.y=(1-marker.y)*.5*innerHeight-6
    shade.sync(s,marker)
    stage.paint(dt)
    if(s[Stat.Result]&&s[Stat.EndTime]>s[Stat.EndingLength])menu(s[Stat.Result]===1?'win':'loss')
    if(++frames>=40){
      fps.textContent=Math.round(frames*1000/(time-stamp))+' FPS · '+stage.renderer.info.render.calls+' draws'
      frames=0;stamp=time
    }
  }
  if(capture){
    const act=import.meta.env.MODE==='film'?(await import('../tools/rehearsal.mjs')).rehearsal('reel'):null
    window.shot={act,Stat,Action,Attack,game,stage,frame:dt=>{if(!mode)output(dt,last+=dt*1000)},draw:(ms=0)=>tick(last+ms),key:(k,v)=>trigger(k,v),release:k=>held.delete(k),menu,reset}
  }
  tick(last)
  stamp=last=performance.now()
  frames=0
  $('#loading').remove()
}
start().catch(e=>{
  console.error(e)
  $('#loading').textContent='加载失败，请使用支持 WebGL 2 的浏览器并刷新。'
  $('#loading').style.fontSize='16px'
})
