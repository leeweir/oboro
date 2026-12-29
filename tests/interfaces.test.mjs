import test from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {REVISION,ShaderLib} from 'three'
import {frameSchema} from '../tools/frame-schema.mjs'
import {createMatch} from '../web/core.js'
import {Stat,Spirit,Bone,Joint,Wave} from '../web/schema.js'
import {cueTrack} from '../web/cues.js'
import {gamepad} from '../web/gamepad.js'
import {replaceChunk} from '../web/shader.js'
const read=path=>readFileSync(path,'utf8')

test('the generated layout, cached binary, skeleton and camera agree',async()=>{
  assert.equal(read('web/schema.js'),frameSchema().code,'run npm run wasm after a schema change')
  const game=await createMatch(readFileSync('web/duel.wasm'))
  assert.equal(game.stats.length,Stat.Count)
  assert.equal(game.poses.length,Joint.Actors*Joint.Stride*Bone.Count)
  assert.equal(game.companion.length,Spirit.Size)
  assert.equal(game.spiritParents.length,Spirit.Bones)
  assert.equal(Stat.CameraFov-Stat.CameraX,5)
  assert.equal(game.parents[Bone.Saya],Bone.Root)
  assert.equal(game.parents[Bone.Katana],Bone.RFore)
  assert.equal(game.stats[Stat.BossHP],game.stats[Stat.BossMaxHP])
  game.photo(1,0,0,0,0)
  const before=game.stats.slice()
  game.photo(-1,-.055,0,0,.06)
  assert(Math.abs(game.stats[Stat.CameraY]-before[Stat.CameraY]-.06)<.00001)
  assert(Math.abs(game.stats[Stat.CameraYaw]-before[Stat.CameraYaw]+.055)<.00001)
  assert(Math.abs(game.stats[Stat.FocusDistance]-before[Stat.FocusDistance])<.00001)
  // A partial cache refresh cannot mix an older module with the new JS view.
  const old=readFileSync('web/duel.wasm')
  const at=old.indexOf(Buffer.from('layoutId'))
  assert(at>=0)
  old[at]=76
  await assert.rejects(createMatch(old),/layout mismatch/)
})

test('UE and browser sticks share one rescaled deadzone per axis',()=>{
  const input=read('Config/DefaultInput.ini')
  const original=Object.getOwnPropertyDescriptors(globalThis)
  const pad={mapping:'standard',index:0,buttons:[],axes:[.193,-.18,.16,.12],connected:true}
  let picture,activity=0,buttons=[]
  try{
    Object.defineProperties(globalThis,{
      document:{value:{hidden:false},configurable:true},
      addEventListener:{value:()=>{},configurable:true},
      navigator:{value:{getGamepads:()=>[pad]},configurable:true}
    })
    const controller=gamepad({active:()=>activity++,picture:(...v)=>{picture=v},action:(hit,held)=>buttons.push([hit,held])})
    for(const axis of ['LeftX','LeftY','RightX','RightY']){
      const prefix='+AxisConfig=(AxisKeyName="Gamepad_'+axis+'",AxisProperties=(DeadZone='
      const matches=input.split('\n').filter(line=>line.startsWith(prefix))
      assert.equal(matches.length,1)
      assert.equal(parseFloat(matches[0].slice(prefix.length)),.193)
    }
    controller.poll('photo',.016)
    assert(controller.axes.every(x=>x===0))
    assert(picture.slice(0,4).every(x=>x===0))
    assert.equal(activity,0)
    pad.axes=[.5965,-1,-.5965,1]
    controller.poll('photo',.016)
    assert(Math.abs(controller.axes[0]-.5)<.0001&&controller.axes[1]===1)
    assert(Math.abs(picture[0]+.5)<.0001&&picture[1]===1)
    assert.equal(activity,1)
    pad.axes.fill(0)
    pad.buttons[5]={pressed:true}
    controller.poll('',.016)
    controller.poll('',.016)
    pad.buttons[5].pressed=false
    controller.poll('',.016)
    assert.deepEqual(buttons,[[16,16],[0,16],[0,0]],'RB must arm, hold and release iaido')
  }finally{
    for(const key of ['document','addEventListener','navigator']){
      if(original[key])Object.defineProperty(globalThis,key,original[key])
      else delete globalThis[key]
    }
  }
})
test('muted browser cues follow the timeline without replaying stale contacts or draws',()=>{
  const cues=[],themes=[]
  const track=cueTrack(key=>cues.push(key),key=>themes.push(key),()=>{})
  const s=new Float32Array(Stat.Count),waves=new Float32Array(Wave.Count*Wave.Stride).fill(2)
  track(s,false,waves)
  s[Stat.Started]=1
  waves[Wave.Age]=.01
  track(s,false,waves,false)
  track(s,false,waves,true)
  assert.deepEqual(cues,[])
  waves[Wave.Age]=.3;track(s,false,waves,false)
  waves[Wave.Age]=.02;track(s,false,waves)
  assert.deepEqual(cues,['PuddleA','Step'])
  s[Stat.Rage]=1;track(s,false,waves,false)
  s[Stat.Mirror]=1;s[Stat.EchoAge]=.35;track(s,false,waves,false)
  s[Stat.EchoAge]=.01;track(s,false,waves,false);track(s,false,waves)
  assert.deepEqual(cues,['PuddleA','Step'])
  s[Stat.EchoAge]=.41;track(s,false,waves)
  s[Stat.EchoAge]=.01;track(s,false,waves);track(s,false,waves)
  assert.deepEqual(cues,['PuddleA','Step','Chime'])
  s[Stat.Result]=-1;track(s,false,waves,false)
  assert.deepEqual([...new Set(themes)],['Mist','Moon','Blood','Mirror','Resolve'])
})
test('Three material injection points are present exactly once and the package is pinned',()=>{
  const three=JSON.parse(read('package.json')).dependencies.three
  assert.match(three,/^0\.\d+\.\d+$/)
  assert.equal(REVISION,three.split('.')[1])
  const hooks=new Set()
  for(const [,stage,include] of read('web/models.js').matchAll(/replaceChunk\(s\.(\w+),'([^']+)'/g)){
    hooks.add(include)
    assert(replaceChunk(ShaderLib.standard[stage],include,'OBORO_HOOK').includes('OBORO_HOOK'))
  }
  assert(hooks.has('#include <opaque_fragment>')&&hooks.size>=6)
  assert.throws(()=>replaceChunk('','missing','x'),/missing/)
  assert.throws(()=>replaceChunk('twice twice','twice','x'),/twice/)
})

test('portrait framing preserves landscape and the photo lens without accumulating camera drift',async()=>{
  const game=await createMatch(readFileSync('web/duel.wasm'))
  for(let i=0;i<611;i++){
    game.advance(1/120,0,0,0,0)
    game.sample()
    const shot=game.stats.slice(),fov=shot[Stat.CameraFov]
    for(const aspect of [1.25,16/9,21/9,0])assert.deepEqual([...game.framing(aspect)],[fov,0,0])
    const [lens,back,side]=game.framing(390/844)
    assert(lens>=fov&&lens<=97.5&&back>0&&back<=1.591&&Math.abs(side)<1)
    assert(game.framing(.12).every(Number.isFinite))
    assert.deepEqual(game.stats,shot)
  }
  game.photo(2,-.19,.15,-.2,.4)
  assert.deepEqual([...game.framing(0)],[game.stats[Stat.CameraFov],0,0])
})
