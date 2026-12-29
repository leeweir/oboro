import {Stat,Action,Joint,Spirit,Trail,Wave} from '../web/schema.js'
import test from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync,mkdirSync} from 'node:fs'
import {execFileSync} from 'node:child_process'
import {createMatch,Buttons,Cues} from '../web/core.js'
import {inspect} from '../tools/duel-bench.mjs'
const data=readFileSync('web/duel.wasm')
const run=()=>createMatch(data)
const step=(g,hit=0,held=0,x=0,y=0)=>{g.advance(1/120,x,y,hit,held);g.sample();return g.stats}
test('guard duration, stamina, arena separation and device state',()=>{
  mkdirSync('.tools',{recursive:true})
  execFileSync(process.env.CXX||'clang++',['tests/invariants.cpp','-O2','-std=c++20','-Wall','-Wextra','-Werror','-o','.tools/test-invariants'])
  execFileSync('.tools/test-invariants')
})
test('cinematic has no combat until input, and resets cleanly',async()=>{
  const g=await run()
  for(let i=0;i<3000;i++){
    const s=step(g)
    assert.equal(s[Stat.PlayerHP],100)
    assert.equal(s[Stat.Started],0)
    assert.equal(s[Stat.Elapsed],0)
    if(i>530)assert.equal(s[Stat.IntroTime],0)
  }
  step(g,2)
  assert.equal(g.stats[Stat.PlayerAction],Action.Dash)
  assert.equal(g.stats[Stat.Energy],76)
  step(g,2)
  assert.equal(g.stats[Stat.Energy],76)
  g.reset();g.sample()
  assert.equal(g.stats[Stat.PlayerHP],100)
  assert.equal(g.stats[Stat.BossHP],890)
  assert(g.trail.every((x,i)=>i%Trail.Stride!==Trail.Brightness||x===0))
})
test('a guard on contact earns a counter, holding a guard only absorbs damage',async()=>{
  for(const late of [true,false]){
    const g=await run()
    let pressed=false,matched=false
    for(let i=0;i<610;i++){
      const t=g.stats[Stat.TimeToImpact],deflect=!pressed&&t>0&&t<(late?.19:.63)
      if(deflect)pressed=true
      const s=step(g,deflect?4:0,pressed?4:0,0,i===0?1:0)
      if(s[Stat.Cues]&(Cues.parry|Cues.block)){
        assert(s[Stat.Cues]&(late?Cues.parry:Cues.block))
        assert.equal(s[Stat.PlayerHP],late?100:98)
        if(late){
          assert(s[Stat.ParryFlash]>0)
          let riposte=false
          for(let j=0;j<200;j++)if(step(g,0,1)[Stat.Cues]&Cues.riposte)riposte=true
          assert(riposte)
        }
        matched=true;break
      }
    }
    assert(matched)
  }
})
test('one sustained guard can block both delayed hits without a second parry window',async()=>{
  const g=await run(),blocks=[]
  for(let i=0;i<600;i++){
    const s=step(g,i===0?Buttons.KeyK:0,Buttons.KeyK)
    if(s[Stat.Cues]&Cues.block)blocks.push(i/120)
    assert.equal(s[Stat.PlayerAction],Action.Guard)
    assert.equal(s[Stat.Parries],0)
    assert.equal(s[Stat.HitsTaken],0)
  }
  assert.equal(blocks.length,2)
  assert(blocks[0]>2.37&&blocks[1]>4)
  assert.equal(g.stats[Stat.PlayerHP],96)
  assert(g.stats[Stat.Energy]>24&&g.stats[Stat.Energy]<26)
  assert.equal(step(g)[Stat.PlayerAction],Action.Idle)
})
test('attack pressure alone loses, timed counters beat both phases',async()=>{
  const fail=await inspect('strike'),deflect=await inspect('parry'),dodge=await inspect('dodge'),win=await inspect('counter')
  assert.equal(fail.result,-1)
  for(const r of [deflect,dodge,win]){
    assert.equal(r.result,1)
    assert.equal(r.hits,0)
    assert(r.phaseTime>6&&r.time>r.phaseTime+6)
    assert(r.evades>=1)
    assert.equal(new Set(r.sequence.split('.')).size,5)
  }
  assert(win.parries>1&&win.arts>1)
})
test('C++ and WebAssembly agree across poses, time, cues and camera',async()=>{
  mkdirSync('.tools',{recursive:true})
  execFileSync(process.env.CXX||'clang++',['tests/native.cpp','-O2','-std=c++20','-Wall','-Wextra','-Werror','-ffp-contract=off','-o','.tools/native-duel'])
  const bytes=execFileSync('.tools/native-duel',[],{maxBuffer:4*1024*1024})
  const values=new Float32Array(bytes.buffer,bytes.byteOffset,bytes.byteLength/4)
  const g=await run()
  let n=0
  for(let i=0;i<4700;i++){
    let press=0,held=0,x=0,y=0
    if(i>=601){
      x=i%617<148?.53:0;y=i%421<66?-.57:0
      if(i%210===68)press|=2
      if(i%271===37)press|=4
      if(i%712===219)press|=8
      if(i%447<365)held|=1
    }
    const s=step(g,press,held,x,y)
    if(i%20===0){
      const compare=(array,angle,label)=>{
        for(let j=0;j<array.length;j++,n++){
          const delta=array[j]-values[n]
          const error=Math.abs(angle(j)?Math.atan2(Math.sin(delta),Math.cos(delta)):delta)
          if(!(error<.0035))assert.fail(label+' step '+i+', field '+j+': '+values[n]+' vs '+array[j])
        }
      }
      compare(s,j=>j===Stat.CameraYaw,'stats')
      compare(g.poses,j=>j%Joint.Stride>=Joint.Rotation,'joint')
      compare(g.companion,j=>j<Spirit.Glow&&j%Joint.Stride>=Joint.Rotation,'spirit')
      const stride=Trail.Capacity*Trail.Stride
      for(let k=0;k<Joint.Actors;k++)compare(g.trail.subarray(stride*k,stride*k+Trail.Stride),()=>false,'sword')
      compare(g.waves,()=>false,'water')
      g.photo((i/20)%4,.21,-.015,-.24,.105)
      compare(s.subarray(Stat.CameraX,Stat.CameraFov+1),j=>j===Stat.CameraYaw-Stat.CameraX,'orbit')
    }
  }
  assert.equal(n,values.length)
})
test('splash positions stay planted, expire with game time, and reset',async()=>{
  const game=await run()
  step(game,2,0,1,0)
  const offset=Wave.Splash*Wave.Stride,splash=game.waves.slice(offset)
  assert(splash[Wave.Age]<.02)
  const start=game.poses[0]
  for(let n=0;n<18;n++)step(game)
  assert.equal(game.waves[offset],splash[0])
  assert.equal(game.waves[offset+1],splash[1])
  assert(Math.abs(game.poses[0]-start)>.6)
  assert(game.waves[offset+Wave.Age]>.13)
  for(let n=0;n<244;n++)step(game)
  assert(game.waves[offset+Wave.Age]>1.2)
  game.reset()
  for(let k=0;k<Wave.Count;k++)assert.equal(game.waves[k*Wave.Stride+Wave.Age],2)
})
test('adversarial movement stays finite and inside the arena',async()=>{
  let seed=9754
  const random=()=>((seed=(1664525*seed+1013904223)>>>0)/4294967296)
  const game=await run()
  for(let r=0;r<8;r++){
    game.reset();game.skip()
    let x=0,y=0
    for(let i=0;i<5000;i++){
      if(!(i%44)){x=2*random()-1;y=2*random()-1}
      const s=step(game,i%16===0?1<<Math.floor(4*random()):0,random()<.4?1:0,x,y)
      if(i%31===0){
        assert(game.poses.every(Number.isFinite))
        assert(game.trail.every(Number.isFinite))
        assert(Math.hypot(game.poses[0],game.poses[2])<=8.226)
        const enemy=game.count*6
        assert(Math.hypot(game.poses[enemy],game.poses[enemy+2])<=7.846)
        for(const j of [Stat.PlayerHP,Stat.BossHP,Stat.Energy,Stat.Focus])assert(s[j]>=0&&s[j]<=(j===Stat.BossHP?890:100))
      }
      if(s[Stat.Result])break
    }
  }
})
