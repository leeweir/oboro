import test from 'node:test'
import assert from 'node:assert/strict'
import {records} from '../web/trials/record.js'
import {openBook} from '../web/trials/book.js'
const {dailyDay}=records()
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
