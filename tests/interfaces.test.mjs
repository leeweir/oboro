import test from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {frameSchema} from '../tools/frame-schema.mjs'
import {createMatch} from '../web/core.js'
import {Stat,Spirit,Bone,Joint} from '../web/schema.js'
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
