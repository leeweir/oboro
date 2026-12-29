import {Stat,Action,Attack,Cues} from './schema.js'
import {createMatch,Buttons} from './core.js'
import {createStage} from './stage.js'
import {effects} from './fx.js'
import {makeHUD} from './hud.js'
import {soundscape} from './sound.js'
import * as T from 'three'
import {photoMode} from './photo.js'
import {gamepad} from './gamepad.js'
const $=sel=>document.querySelector(sel)
const wasm=new URL('./duel.wasm',import.meta.url)
async function start(){
  const game=await createMatch(await (await fetch(wasm)).arrayBuffer())
  const stage=await createStage($('#world'),game)
  const shade=makeHUD(),sound=soundscape(),fx=effects(stage,game)
  let pressed=0,last=performance.now(),acc=0,mode='',shock=0
  const keys=new Set(),held=new Map(),stick=$('#stick'),axis=new T.Vector2()
  const shake=new T.Vector3(),marker=new T.Vector3()
  const reduced=matchMedia('(prefers-reduced-motion: reduce)').matches
  const photo=()=>{if(mode==='photo'||!mode)menu(mode?'':'photo')}
  const photos=photoMode(game,stage,photo)
  const pad=gamepad({photo,pause,restart:reset,active:shade.controller,picture:photos.controller,
    action:(hit,mask)=>{
      if(hit)sound.open()
      pressed|=hit
      if(mask)held.set('pad',mask)
      else held.delete('pad')
    }})
  shade.sound(sound.enabled())
  if(reduced || new URLSearchParams(location.search).has('quick'))game.skip()
  function menu(next){
    if(mode==='photo'||next==='photo')photos.visible(next==='photo')
    mode=next;pressed=0;keys.clear();held.clear();axis.set(0,0);stick.firstChild.style.transform=''
    shade.menu(mode==='photo'?'':mode,game.stats);sound.pause(mode==='pause'||mode==='photo')
    last=performance.now();acc=0
    document.querySelectorAll('.pressed').forEach(b=>b.classList.remove('pressed'))
  }
  function reset(){
    game.reset();game.skip();game.sample();shock=0;menu('')
    for(const id of ['#notice','#damage','#wound'])$(id).getAnimations().forEach(a=>a.cancel())
  }
  function pause(){
    if(!game.stats[Stat.Result])menu(mode?'':'pause')
  }
  function trigger(k,v){
    if(mode||game.stats[Stat.Result])return
    if(v){pressed|=v;held.set(k,v)}
  }
  const keymap={ArrowUp:'KeyW',ArrowDown:'KeyS',ArrowLeft:'KeyA',ArrowRight:'KeyD'}
  addEventListener('keydown',e=>{
    if(e.ctrlKey||e.altKey||e.metaKey)return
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
    keys.add(k);trigger(k,Buttons[k])
  })
  addEventListener('keyup',e=>{
    const k=keymap[e.code]||e.code
    keys.delete(k);held.delete(k)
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
  $('#pause').onclick=pause;$('#resume').onclick=()=>menu('');$('#reset').onclick=reset
  addEventListener('blur',()=>{if(game.stats[Stat.Started]&&!mode&&!game.stats[Stat.Result])menu('pause')})
  document.addEventListener('visibilitychange',()=>{if(document.hidden&&game.stats[Stat.Started]&&!mode&&!game.stats[Stat.Result])menu('pause')})
  arena.addEventListener('webglcontextlost',e=>{e.preventDefault();if(!mode)menu('pause')})
  arena.addEventListener('webglcontextrestored',()=>stage.paint(0))
  const fps=document.createElement('output')
  let frames=0,stamp=last
  if(location.search.includes('debug')){
    fps.style='position:fixed;top:8px;left:45%;color:white;background:#0009;font:12px monospace'
    document.body.append(fps)
  }
  const capture=(import.meta.env.DEV||import.meta.env.MODE==='film')&&new URLSearchParams(location.search).has('capture')
  function tick(time){
    if(!capture)requestAnimationFrame(tick)
    const dt=Math.min(.1,Math.max(0,(time-last)*.001));last=time
    if(!capture)pad.poll(mode,dt)
    if(mode)return
    let mask=0
    for(const value of held.values())mask|=value
    const x=axis.x+pad.axes[0]+Number(keys.has('KeyD'))-Number(keys.has('KeyA'))
    const y=axis.y+pad.axes[1]+Number(keys.has('KeyW'))-Number(keys.has('KeyS'))
    acc+=dt
    while(acc>=1/120){
      game.advance(1/120,x,y,pressed,mask)
      acc-=1/120;pressed=0
    }
    game.sample()
    output(dt,time,x*x+y*y>.025)
  }
  function output(dt,time,moving=false){
    const s=game.stats,cue=s[Stat.Cues]
    sound.play(s,moving,game.waves)
    if(!reduced && (cue&(Cues.hurt|Cues.hit|Cues.parry)))shock=cue&(Cues.hurt|Cues.parry)?.086:.045
    shock=Math.max(0,shock-dt*.4)
    shake.set(Math.random()-.5,Math.random()-.5,.1*(Math.random()-.5)).multiplyScalar(shock)
    stage.sync(shake)
    fx(dt)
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
