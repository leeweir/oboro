import test from 'node:test'
import assert from 'node:assert/strict'
import {records} from '../web/trials/record.js'
import {openBook} from '../web/trials/book.js'
const {dailyDay,daily}=records()
test('local progress counts streak, wins, flawless runs and cleared guardians',()=>{
  const store=new Map(),storage={getItem:k=>store.get(k)??null,setItem:(k,v)=>store.set(k,v)}
  const now=Date.now(),day=86400000
  const run=(code,result,hits,back)=>({code,ticks:1000,result,parries:4,hits,best:5,time:now-back*day})
  store.set('oboro.v3.runs',JSON.stringify([run(4,1,0,0),run(5,1,0,1),run(6,1,3,1),run(7,-1,5,3)]))
  const book=openBook(records(),storage,false)
  const p=book.progress()
  assert.equal(p.streak,2);assert.equal(p.wins,3);assert.equal(p.flawless,2);assert.equal(p.bosses,3);assert.equal(p.parries,12);assert.equal(p.best,5)
  assert.equal(dailyDay(now),dailyDay(now))
})

test('mastery tracks each guardian, unlocks reward milestones and gauntlet keeps the best clear',()=>{
  const store=new Map(),storage={getItem:k=>store.get(k)??null,setItem:(k,v)=>store.set(k,v)}
  const now=Date.now(),day=86400000
  const run=(code,result,hits,back,parries=4,best=5)=>({code,ticks:1000,result,parries,hits,best,time:now-back*day})
  const runs=[run(4,1,0,0,30,25),run(4,1,1,1),run(4,1,1,2),run(4,1,1,3),
    run(5,1,1,4),run(6,-1,5,5),run(8,1,0,6),run(11,1,0,7),run(daily(dailyDay(now)),1,0,8)]
  store.set('oboro.v3.runs',JSON.stringify(runs))
  const book=openBook(records(),storage,false)
  const p=book.progress()
  assert.deepEqual(p.mastery.map(m=>[m.wins,m.level]),[[5,2],[1,1],[0,0],[1,1]])
  assert.equal(p.mastery[0].flawless,2);assert.equal(p.mastery[0].best,25)
  const earned=Object.fromEntries(p.unlocks.map(u=>[u.id,u.earned]))
  assert.equal(earned.first,true);assert.equal(earned.flawless,true);assert.equal(earned.guardians,false)
  assert.equal(earned.combo,true);assert.equal(earned.abyss,true);assert.equal(earned.daily,true)
  assert.equal(earned.gauntlet,false);assert.equal(earned.steel,false);assert.equal(earned.streak,true)
  assert.equal(book.gauntlet().clears,0)
  const first=book.saveGauntlet({ticks:900,hits:3,parries:12})
  assert.equal(first.improved,true);assert.equal(first.ticks,900)
  const second=book.saveGauntlet({ticks:1200,hits:0,parries:20})
  assert.equal(second.improved,false);assert.equal(second.clears,2);assert.equal(second.ticks,1200)
  assert.deepEqual(book.gauntlet(),{clears:2,lastTime:second.time,bestTicks:900,bestHits:3,bestParries:12})
  assert.equal(book.progress().unlocks.find(u=>u.id==='gauntlet').earned,true)
  assert.equal(book.saveGauntlet({ticks:0,hits:0,parries:0}),null)
})
