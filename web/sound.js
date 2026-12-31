import {cueTrack} from './cues.js'
const clips=import.meta.glob('../Content/Stage/Sound/*.mp3',{eager:true,query:'?url',import:'default'})

// The score changes on combat events. The loop time remains independent of hit stop.
export function soundscape(){
  const bank={},ready={}
  let ctx,bus,music,limiter,muted=false,paused=false,cueName='',current=null,air=null
  const levels={master:1,music:1,sfx:1}
  try{muted=localStorage.getItem('oboro-muted')==='yes'}catch{}
  let requested='',loading=false,quiet=false,room
  function preload(){
    if(loading)return
    loading=true
    for(const [filename,url] of Object.entries(clips)){
      const name=filename.split('/').pop().split('.')[0]
      ready[name]=fetch(url).then(r=>{if(!r.ok)throw Error(filename);return r.arrayBuffer()}).catch(()=>null)
    }
  }
  if(!muted)preload()
  function open(){
    if(muted||paused||!window.AudioContext)return
    if(ctx){
      if(ctx.state==='suspended')ctx.resume().catch(()=>{})
      return
    }
    preload()
    ctx=new AudioContext({latencyHint:'interactive'})
    bus=ctx.createGain();music=ctx.createGain();limiter=ctx.createDynamicsCompressor()
    bus.gain.value=.725*levels.master;music.gain.value=.714*levels.music
    limiter.threshold.value=-9;limiter.knee.value=7;limiter.ratio.value=7;limiter.attack.value=.003;limiter.release.value=.16
    room=ctx.createGain();room.gain.value=quiet?.116:1
    room.connect(bus);music.connect(room);bus.connect(limiter).connect(ctx.destination)
    for(const [key,promise] of Object.entries(ready)){
      promise.then(bytes=>bytes&&ctx.decodeAudioData(bytes)).then(b=>{
        if(!b)return
        bank[key]=b
        if(key===requested)score(key)
      }).catch(()=>{})
    }
    // Low, non-tonal pressure behind the score, generated afresh on first gesture.
    const noise=ctx.createBuffer(1,ctx.sampleRate*4,ctx.sampleRate),ch=noise.getChannelData(0)
    for(let i=0;i<ch.length;i++)ch[i]=Math.random()*2-1
    const wind=ctx.createBufferSource(),filter=ctx.createBiquadFilter(),gain=ctx.createGain()
    wind.loop=true;wind.buffer=noise;filter.type='lowpass';filter.frequency.value=416;gain.gain.value=.044
    wind.connect(filter).connect(gain).connect(room);wind.start()
  }
  function sound(key,volume,rate=1,pan=0,delay=0){
    if(!bank[key])return
    const src=ctx.createBufferSource(),g=ctx.createGain(),st=ctx.createStereoPanner()
    src.buffer=bank[key];src.playbackRate.value=rate
    st.pan.value=Math.min(1,Math.max(-1,pan))
    g.gain.value=volume*levels.sfx;src.connect(g).connect(st).connect(bus)
    src.start(ctx.currentTime+delay)
  }
  function score(name,still=quiet){
    requested=name
    if(still!==quiet){
      quiet=still
      if(room)room.gain.setTargetAtTime(quiet?.116:1,ctx.currentTime,quiet?.031:.107)
    }
    if(!ctx||muted||paused||cueName===name||!bank[name])return
    const t=ctx.currentTime
    if(current){
      current.gain.gain.cancelScheduledValues(t)
      current.gain.gain.setTargetAtTime(.0001,t,.184)
      current.node.stop(t+.88);current=null
    }
    const node=ctx.createBufferSource(),gain=ctx.createGain()
    node.buffer=bank[name]
    node.loop=name!=='Resolve'
    node.connect(gain).connect(music)
    gain.gain.setValueAtTime(.0001,t)
    gain.gain.exponentialRampToValueAtTime((name==='Resolve'?.81:.794)*levels.music,t+(name==='Moon'?.173:.107))
    node.start(t)
    current={node,gain};cueName=name
  }
  function play(s,moving=false,rain=null){
    const audible=!!ctx&&!muted&&!paused
    if(audible&&!air&&bank.Eaves){
      const level=ctx.createGain()
      level.gain.value=.245
      air=ctx.createBufferSource();air.buffer=bank.Eaves;air.loop=true
      air.connect(level).connect(room);air.start()
    }
    conduct(s,moving,rain,audible)
  }
  const conduct=cueTrack(sound,score,()=>{
    const g=music.gain,time=ctx.currentTime
    g.cancelScheduledValues(time);g.setTargetAtTime(.32*levels.music,time,.025);g.setTargetAtTime(.714*levels.music,time+.343,.28)
  })
  function pause(value){
    paused=value
    // The first unmute may happen inside the pause menu. Continue can be
    // the only user gesture before the action resumes.
    if(!paused&&!ctx)open()
    if(!ctx)return
    if(value||muted)ctx.suspend().catch(()=>{})
    else {
      // Results stop the render loop, so resume the latest cue here as well.
      if(current&&requested!==cueName){current.node.stop();current=null;cueName=''}
      score(requested)
      ctx.resume().catch(()=>{})
    }
  }
  function toggle(){
    muted=!muted
    try{localStorage.setItem('oboro-muted',muted?'yes':'no')}catch{}
    if(!muted)open()
    pause(paused)
    return !muted
  }
  function setVolumes(value={}){
    const vol=(v,fallback)=>Number.isFinite(+v)?Math.min(1,Math.max(0,+v/100)):fallback
    levels.master=vol(value.volume,levels.master);levels.music=vol(value.music,levels.music);levels.sfx=vol(value.sfx,levels.sfx)
    if(!ctx)return
    const t=ctx.currentTime
    bus.gain.setTargetAtTime(.725*levels.master,t,.02)
    if(!current||cueName==='')music.gain.setTargetAtTime(.714*levels.music,t,.02)
  }
  return {open,play,pause,toggle,enabled:()=>!muted,setVolumes}
}
