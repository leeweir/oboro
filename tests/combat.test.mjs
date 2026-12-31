import {Stat,Action,Joint,Spirit,Trail,Wave,Relic} from '../web/schema.js'
import test from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync,mkdirSync} from 'node:fs'
import {execFileSync} from 'node:child_process'
import {createMatch,Buttons,Cues} from '../web/core.js'
import {inspect} from '../tools/duel-bench.mjs'
import {rehearsal} from '../tools/rehearsal.mjs'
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
  assert.equal(g.stats[Stat.BossHP],1660)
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
  assert(g.stats[Stat.Energy]>18&&g.stats[Stat.Energy]<20)
  assert.equal(step(g)[Stat.PlayerAction],Action.Idle)
})
test('attack pressure alone loses, timed counters beat all three phases',async()=>{
  const fail=await inspect('strike'),deflect=await inspect('parry'),dodge=await inspect('dodge'),win=await inspect('counter')
  assert.equal(fail.result,-1)
  for(const r of [deflect,dodge,win]){
    assert.equal(r.result,1)
    assert.equal(r.hits,0)
    assert(r.phaseTime>6&&r.mirrorTime>r.phaseTime+6&&r.time>r.mirrorTime+6)
    assert.equal(r.seals,2)
    assert(r.executions>1)
    assert(r.evades>=1)
    assert.equal(new Set(r.sequence.split('.')).size,5)
  }
  assert(win.parries>1&&win.arts>1&&win.severed===4)
})
test('C++ and WebAssembly agree across poses, time, cues and camera',async()=>{
  mkdirSync('.tools',{recursive:true})
  execFileSync(process.env.CXX||'clang++',['tests/native.cpp','-O2','-std=c++20','-Wall','-Wextra','-Werror','-ffp-contract=off','-o','.tools/native-duel'])
  const g=await run()
  for(const victory of [false,true]){
    const plan=[],act=rehearsal('reel')
    g.reset();g.sample()
    for(let i=0;i<(victory?7100:4700);i++){
      let press=0,held=0,x=0,y=0
      if(victory){
        if(i>=593)[x,y,press,held]=act(g.stats,i-593)
      }else if(i>=601){
        x=i%617<148?.53:0;y=i%421<66?-.57:0
        if(i%210===68)press|=2
        if(i%271===37)press|=4
        if(i%712===219)press|=8
        if(i%447<365)held|=1
      }
      plan.push(x,y,press,held)
      step(g,press,held,x,y)
    }
    const bytes=execFileSync('.tools/native-duel',victory?['victory']:[],{
      input: victory?new Float32Array(plan):undefined,maxBuffer:4*1024*1024})
    const values=new Float32Array(bytes.buffer,bytes.byteOffset,bytes.byteLength/4)
    g.reset();g.sample()
    let n=0
    for(let i=0;i<plan.length/4;i++){
      const [x,y,press,held]=plan.slice(4*i,4*i+4)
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
        compare(g.ruins,j=>j%Relic.Stride>=Joint.Rotation&&j%Relic.Stride<Relic.Scale,'shrines')
        compare(g.echo,j=>j%Joint.Stride>=Joint.Rotation,'echo')
        g.photo((i/20)%4,.21,-.015,-.24,.105)
        compare(s.subarray(Stat.CameraX,Stat.CameraFov+1),j=>j===Stat.CameraYaw-Stat.CameraX,'orbit')
      }
    }
    assert.equal(n,values.length)
  }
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
      const s=step(game,i%16===0?1<<Math.floor(5*random()):0,random()<.4?1:0,x,y)
      if(i%31===0){
        assert(game.poses.every(Number.isFinite))
        assert(game.trail.every(Number.isFinite))
        assert(Math.hypot(game.poses[0],game.poses[2])<=8.226)
        const enemy=game.count*6
        assert(Math.hypot(game.poses[enemy],game.poses[enemy+2])<=7.846)
        for(const j of [Stat.PlayerHP,Stat.BossHP,Stat.Energy,Stat.Focus])assert(s[j]>=0&&s[j]<=(j===Stat.BossHP?s[Stat.BossMaxHP]:100))
      }
      if(s[Stat.Result])break
    }
  }
})

test('charged draw, severance, mirrored strikes and manual finishing cut compose in one unbroken duel',async()=>{
  const game=await run(),s=game.stats,act=rehearsal('reel')
  let rainStop=null
  let flags=0,mask=15,stationary=0,echoCount=0,ghost=false,feint=false
  for(let i=0;i<120*80&&!s[Stat.LastStand];i++){
    game.advance(1/120,...act(s,i));game.sample()
    flags|=s[Stat.Cues];feint||=s[Stat.Feint]===1
    if(s[Stat.Cues]&Cues.sever) {
      const arm=s[Stat.SeverArm]
      assert(mask&(1<<arm))
      mask&=~(1<<arm)
    }
    assert.equal(mask,s[Stat.ArmMask])
    if(s[Stat.RealmTime]>1.25){
      rainStop??=s[Stat.RainTime]
      assert.equal(s[Stat.RainTime],rainStop,'suspended rain drifted')
    }else if(!s[Stat.Mirror])assert.equal(s[Stat.RainTime],s[Stat.Clock])
    if(s[Stat.ActiveArm]>=0)assert(mask&(1<<s[Stat.ActiveArm]))
    if(s[Stat.EchoT]>=0){
      assert(s[Stat.Mirror])
      assert(game.echo.every(Number.isFinite))
      if(s[Stat.EchoT]>.5&&s[Stat.EchoT]<.8&&game.echo[1]>.2)ghost=true
    }
    if(s[Stat.Cues]&Cues.echoStrike)echoCount++
    if(s[Stat.PlayerAction]===Action.Prepare&&s[Stat.Charge]>.7)stationary++
    assert(s[Stat.BossHP]>=1)
    assert.equal(s[Stat.Result],0)
  }
  assert(ghost&&feint&&echoCount>=2&&stationary>12)
  assert(rainStop>0&&rainStop<s[Stat.Clock]-3)
  for(const flag of ['quickdraw','mikiri','parry','breakGuard','sever','cast','rift','echoStrike'])
    assert(flags&Cues[flag],flag)
  assert.equal(mask,0);assert.equal(s[Stat.LastStand],1)
  for(let i=0;i<480;i++)step(game,0,1)
  assert.equal(s[Stat.FinalTime],0);assert.equal(s[Stat.Monochrome],1)
  assert.equal(s[Stat.BossHP],1);assert.equal(s[Stat.Seals],2)
  // Synthesized press after resume, but no physical release yet.
  step(game,1,1)
  assert.equal(s[Stat.FinalTime],0)
  step(game,0,0)
  let finish=0,cleave=0
  for(let i=0;i<720;i++){
    step(game,i===0?1:0,1)
    if(s[Stat.Cues]&Cues.judgement)cleave++
    if(s[Stat.Cues]&Cues.finish)finish++
  }
  assert.equal(finish,1);assert.equal(cleave,1);assert.equal(s[Stat.Dawn],1)
  assert.equal(s[Stat.Result],1);assert.equal(s[Stat.Monochrome],0)
  game.reset();game.sample()
  assert.equal(s[Stat.ArmMask],15);assert.equal(s[Stat.Mirror],0)
  assert.equal(s[Stat.EchoT],-1);assert.equal(s[Stat.LastStand],0)
  assert.equal(s[Stat.RainTime],s[Stat.Clock])
})

test('perfectly parrying the guardian cannot block the mirror lane',async()=>{
  const blocked=await inspect('locked')
  assert.equal(blocked.boss,1)
  assert.equal(blocked.result,-1)
  assert.equal(blocked.seals,0)
  assert(blocked.hits>=5)
})

test('foot contacts and sword transitions remain continuous at 120 Hz',()=>{
  mkdirSync('.tools',{recursive:true})
  execFileSync(process.env.CXX||'clang++',['tests/motion.cpp','-O2','-std=c++20','-Wall','-Wextra','-Werror','-o','.tools/test-motion'])
  execFileSync('.tools/test-motion')
})

test('UE guardians keep grips aligned, arms within reach and weapon tips above ground in all 47 takes',()=>{
  mkdirSync('.tools',{recursive:true})
  execFileSync(process.env.CXX||'clang++',['tools/forge/armory/takes.cpp','-I','Source/Oboro',
    '-O2','-std=c++20','-Wall','-Wextra','-Werror','-o','.tools/test-guardians'])
  const report=execFileSync('.tools/test-guardians',{encoding:'utf8'})
  const counts=Array.from(report.matchAll(/(\d+) takes\s+(\d+) frames/g),m=>[+m[1],+m[2]])
  assert.deepEqual(counts,[[13,1109],[12,1070],[11,972],[11,972]])
})
