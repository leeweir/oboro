import test from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {session} from '../web/trials/session.js'
import {openBook} from '../web/trials/book.js'
import {records} from '../web/trials/record.js'
import {createMatch} from '../web/core.js'
import {Stat} from '../web/schema.js'
import {capture} from '../tools/verify-bench.mjs'
import {lag} from '../tools/input-bench.mjs'
import {referee} from '../worker/judge.js'

const codec=records()
const binary=readFileSync('web/duel.wasm')
const judge=referee(new WebAssembly.Module(readFileSync('worker/referee.wasm')))
function memory(limit=Infinity){
  const data=new Map()
  return {getItem:k=>data.get(k),setItem(k,v){
    if(v.length>limit)throw Error('quota')
    data.set(k,v)
  }}
}
const save=(book,{controls,stats:s})=>book.save(s.code,.957,false,s.ticks,s.result,s.parries,s.hits,s.best,controls)
test('a game saves only active inputs once, including the terminal step at low refresh rates',async()=>{
  const game=await createMatch(binary)
  const book=openBook(codec,memory(),false)
  const trial=session(game,codec,{finish:book.save,invalid:assert.fail})
  for(const code of [4,5,6,7,codec.daily(20824)]){
    const run=await capture(code)
    trial.begin({code},1)
    for(let i=0;i<731;i++)trial.step(0)
    trial.sample()
    const start=game.stats[Stat.Clock]
    for(let i=0;i<run.controls.length+28;i++){
      trial.step(run.controls[i]||0)
      if(i%11===0)trial.sample()
    }
    trial.sample()
    const rows=book.rows(code)
    assert.equal(rows.length,1)
    const bytes=codec.fromText(rows[0].tape)
    const record=codec.decode(bytes)
    assert.equal(record.clock,start)
    assert.equal(record.opening,false)
    assert.deepEqual(record.controls,Uint32Array.from(run.controls))
    assert.deepEqual(judge(bytes),run.stats)
    for(const at of [0,Math.floor(record.ticks*.69),record.ticks-1]){
      trial.begin({...record,at},at?3:2)
      assert(trial.watching)
      for(let i=at;i<record.ticks;i++)trial.step(1023)
      trial.sample()
      assert.equal(game.stats[Stat.Result],1)
      assert.equal(game.stats[Stat.Parries],run.stats.parries)
      assert.equal(book.rows(code).length,1)
    }
  }
})
test('an incomplete, extra or mismatched replay exits without a result or a saved record',async()=>{
  const game=await createMatch(binary),run=codec.decode((await capture(5,'strike')).bytes)
  let failures=0
  const trial=session(game,codec,{finish:assert.fail,invalid(){failures++}})
  for(const bad of [{ticks:run.ticks-1},{ticks:run.ticks+2},{result:1},{controls:run.controls.with(0,0)}]){
    trial.begin({...run,...bad},2)
    for(let i=0;i<=run.ticks;i++)trial.step(0)
    trial.sample()
    assert.equal(game.stats[Stat.Result],0)
    assert(!trial.watching)
  }
  assert.equal(failures,4)
})
test('archive keeps ten recent games separately from each local top ten, including across reloads',async()=>{
  const data=memory()
  const book=openBook(codec,data,false)
  const victory=await capture(4),defeat=await capture(7,'idle')
  save(book,victory)
  for(let k=1;k<=17;k++)book.save(4,0,true,victory.stats.ticks+k,1,2,0,4,null)
  for(let k=0;k<13;k++)save(book,defeat)
  const copy=openBook(codec,data,false)
  assert.equal(copy.recent.length,10)
  assert(copy.recent.every(r=>r.result===-1&&r.tape))
  assert.deepEqual(copy.rows(4).map(r=>r.ticks),Array.from({length:10},(_,i)=>victory.stats.ticks+i))
  assert.equal(copy.rows(4)[0].tape,undefined)
  assert.equal(copy.rows(7).length,0)
  await assert.rejects(copy.submit(copy.recent[0]))
  await assert.rejects(copy.fetch(4))
  const absent=openBook(codec,undefined,false)
  assert(save(absent,victory).tape)
  assert(!absent.persistent)
  const tiny=openBook(codec,memory(20),true)
  assert(save(tiny,victory).tape)
  assert(!tiny.persistent)
  const restricted=openBook(codec,memory(1600),false)
  for(let k=0;k<7;k++)save(restricted,victory)
  assert(restricted.recent[0].tape)
  assert(restricted.recent.some(r=>!r.tape))
})
test('only an explicit submission creates an anonymous seal and posts inputs; only local wins qualify',async()=>{
  const store=memory(),requests=[]
  const client=async (url,options)=>{
    requests.push({url,...options})
    return Response.json({code:5,tag:'0123456789',rows:[],improved:true})
  }
  const book=openBook(codec,store,true,client)
  const run=save(book,await capture(5))
  const loss=save(book,await capture(5,'idle'))
  assert.equal(requests.length,0)
  assert(!store.getItem('oboro.v3.seal'))
  await assert.rejects(book.submit(loss))
  await assert.rejects(book.submit({...run}))
  const victory=book.recent[1]
  await book.submit(victory)
  assert.equal(requests.length,1)
  const post=requests[0]
  assert.equal(post.method,'POST')
  assert.equal(post.referrerPolicy,'no-referrer')
  assert.equal(post.credentials,'omit')
  assert.equal(codec.toText(post.body.subarray(0,16)),store.getItem('oboro.v3.seal'))
  assert.equal(codec.toText(post.body.subarray(16)),run.tape)
  assert.equal(openBook(codec,store,true).tag,'0123456789')
  await book.fetch(5)
  assert.equal(requests[1].method,'GET')
  assert(!requests[1].body)
})
test('each lord has visible, bounded world-space warnings during its signature attack', async()=>{
  for(const code of [5,6,7]){
    const game=await createMatch(binary),run=await capture(code)
    game.configure(code)
    const {marks,count,limit}=game.sigils
    const seen=[false,false]
    for(let i=0;i<run.controls.length;i++){
      game.control(run.controls[i])
      if(i%4)continue
      game.sample()
      const n=count()
      assert(n<limit,'clipped sigil batch for '+code)
      if(game.stats[Stat.SpellT]>.22&&game.stats[Stat.SpellT]<.96){
        assert(n>=100)
        seen[game.stats[Stat.Rage]?1:0]=true
      }
      for(let k=0;k<n;k+=7){
        for(let j=0;j<12;j++)assert(Math.abs(marks[k*15+j])<44)
        for(const j of [13,14])assert(marks[k*15+j]>=0&&marks[k*15+j]<=1)
      }
    }
    assert.deepEqual(seen,[true,true])
  }
})
test('a 90 ms control delay is playable on default, holding strike alone fails every encounter',async()=>{
  for(let i=0;i<4;i++){
    assert.equal((await lag(4+i,90)).result,1)
    for(let rank=0;rank<=2;rank++)assert.equal((await lag(rank*4+i,0,'strike')).result,-1)
  }
})
