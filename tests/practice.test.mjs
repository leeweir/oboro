import test from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {createMatch} from '../web/core.js'
import {Stat,Button} from '../web/schema.js'

async function gym(){
  const game=await createMatch(readFileSync('web/duel.wasm'))
  return (drill,frames=3600,input=i=>[i<8?1:0,0]) => {
    game.configure(4);game.practice(1);game.drill(drill);game.skip();game.sample()
    let hits=0,firstHit=0,minBoss=game.stats[Stat.BossHP]
    for(let i=0;i<frames;i++){
      const [x,forward,pressed=0]=input(i)
      game.advance(1/120,x,forward,pressed,0);game.sample()
      if(game.stats[Stat.HitsTaken]>hits){hits=game.stats[Stat.HitsTaken];if(!firstHit)firstHit=i}
      minBoss=Math.min(minBoss,game.stats[Stat.BossHP])
    }
    return {hits,firstHit,minBoss,maxBoss:game.stats[Stat.BossMaxHP],hp:game.stats[Stat.PlayerHP],energy:game.stats[Stat.Energy],focus:game.stats[Stat.Focus],result:game.stats[Stat.Result]}
  }
}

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

test('training drills offer passive, half-speed and parry-only practice',async()=>{
  const run=await gym()
  const free=run(0),passive=run(1),slow=run(2)
  assert(free.hits>0)
  assert.equal(passive.hits,0,'passive drill holds the opponent idle')
  assert.equal(passive.firstHit,0)
  assert(slow.hits<free.hits,'slow drill halves attack cadence')
  assert(slow.firstHit>=free.firstHit*1.8,'slow drill delays the first hit')
  assert.equal(slow.hp,100)
  // Strikes still connect and damage the opponent in free practice, but the
  // parry drill preserves the opponent so only defence is rehearsed.
  const strike=run(0,1200,i=>[0,1,i%20===0?Button.Strike:0])
  assert(strike.minBoss<strike.maxBoss)
})

test('parry drill blocks all outgoing damage while enemy attacks still land',async()=>{
  const game=await createMatch(readFileSync('web/duel.wasm'))
  const run=drill=>{
    game.configure(4);game.practice(1);game.drill(drill);game.skip();game.sample()
    for(let i=0;i<1200;i++){
      game.advance(1/120,0,1,i%20===0?Button.Strike:0,0);game.sample()
    }
    return {minBoss:game.stats[Stat.BossHP],hits:game.stats[Stat.HitsTaken],result:game.stats[Stat.Result]}
  }
  const free=run(0),parry=run(3)
  assert(free.minBoss<1660)
  assert.equal(parry.minBoss,1660)
  assert(parry.hits>0)
  assert.equal(parry.result,0)
  game.practice(0);game.drill(0)
})
