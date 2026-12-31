import test from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {createMatch} from '../web/core.js'
import {Stat} from '../web/schema.js'

test('practice mode keeps the player alive with full energy and focus',async()=>{
  const game=await createMatch(readFileSync('web/duel.wasm'))
  assert.equal(typeof game.practice,'function')
  game.configure(4);game.practice(1);game.skip()
  let hits=0
  for(let i=0;i<3600;i++){
    game.advance(1/120,i<8?1:0,0,0,0);game.sample()
    assert.equal(game.stats[Stat.PlayerHP],100)
    assert.equal(game.stats[Stat.Energy],100)
    assert.equal(game.stats[Stat.Focus],100)
    if(game.stats[Stat.HitsTaken]>hits)hits=game.stats[Stat.HitsTaken]
  }
  assert(hits>0,'practice should still let enemy attacks connect for learning')
  assert.equal(game.stats[Stat.Result],0)
  game.practice(0)
  assert.equal(game.stats[Stat.PlayerHP],100)
})
