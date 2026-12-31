import test from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {DatabaseSync} from 'node:sqlite'
import {records} from '../web/trials/record.js'
import {capture} from '../tools/verify-bench.mjs'
import {referee} from '../worker/judge.js'
import {leaderboard} from '../worker/leaderboard.js'
const {encode,decode,pack,dailyDay,daily,vow,valid,maxTicks,toText,fromText}=records()
const judge=referee(new WebAssembly.Module(readFileSync('worker/referee.wasm')))
test('input codec uses signed axes, rejects malformed lengths and preserves complete runs',()=>{
  const controls=[pack(.5,-.5,31,31),0,0,pack(-1,1,3,0),...Array(20000).fill(0)]
  assert.equal(controls[0],(64<<10)|(192<<18)|1023)
  const tape=encode({code:0,clock:1.5,opening:true,result:-1,controls})
  assert.deepEqual(decode(fromText(toText(tape))),{code:0,clock:1.5,opening:true,result:-1,ticks:controls.length,controls:Uint32Array.from(controls)})
  assert.throws(()=>encode({code:12,result:-1,controls}))
  assert.throws(()=>encode({code:4,result:-1,controls:[128<<10]}))
  assert.throws(()=>encode({code:4,result:-1,controls:Array(maxTicks+1)}))
  assert.throws(()=>fromText('?x'))
  for(const invalid of [tape.slice(0,-1),tape.with(16,0),tape.with(3,8),tape.with(12,0),tape.with(15,2),tape.with(14,0)])assert.throws(()=>decode(invalid))
})
test('daily rotates all four opponents and vows at Beijing midnight',()=>{
  const a=dailyDay(Date.parse('2026-12-30T15:59:59Z'))
  assert.equal(dailyDay(Date.parse('2026-12-30T16:00:00Z')),a+1)
  const set=new Set()
  for(let k=0;k<16;k++){
    const seed=daily(a+k)
    assert(valid(seed));assert(!valid(seed^1));assert.equal((seed>>2)&3,1)
    set.add([seed&3,vow(seed)].join())
  }
  assert.equal(set.size,16)
})
test('the server reproduces every rank, boss and daily, including losses, from controls alone',async()=>{
  for(const code of [...Array.from({length:12},(_,i)=>i),...Array.from({length:8},(_,i)=>daily(20816+i))]){
    const run=await capture(code)
    assert.equal(run.stats.result,1,'trial '+code)
    assert.deepEqual(judge(run.bytes),run.stats)
    assert.equal(judge(run.bytes.with(14,255)),null)
    assert.equal(judge(encode({code,result:1,controls:[0,...run.controls]})),null)
    assert.equal(judge(encode({code,result:1,controls:run.controls.slice(0,-1)})),null)
  }
  const defeat=await capture(5,'strike')
  assert.equal(defeat.stats.result,-1);assert.deepEqual(judge(defeat.bytes),defeat.stats)
})
function service(){
  const db=new DatabaseSync(':memory:')
  db.exec(readFileSync('worker/schema.sql','utf8'))
  const prepare=sql=>({bind:(...values)=>({all(){
    const stmt=db.prepare(sql)
    if(stmt.columns().length)return {results:stmt.all(...values)}
    return {meta:stmt.run(...values)}
  }})})
  let now=Date.parse('2026-12-30T15:59:59Z')
  const api=leaderboard(judge,()=>now)
  const limiter={limit:()=>({success:true})}
  const env={DB:{prepare,batch:list=>list.map(q=>q.all())},READS:limiter,WRITES:limiter}
  function request(path,bytes,id=1,origin='https://leeweir.github.io'){
    const body=bytes?new Uint8Array([...Array(16).fill(id),...bytes]):null
    const headers={origin,'content-type':'application/octet-stream','content-length':String(body?.length||0)}
    return api(new Request('https://example.com/v1/'+path,{method:body?'POST':'GET',body,headers}),env)
  }
  return {request,db,limiter,tomorrow:()=>now+=86400000}
}
test('ranking verifies wins, isolates boards, suppresses duplicate runs and upgrades personal bests',async()=>{
  const {request,db,limiter,tomorrow}=service()
  const {code}=await (await request('today')).json()
  const slow=await capture(code,'counter',300),fast=await capture(code),loss=await capture(code,'strike')
  assert.equal((await request('runs',fast.bytes,1,'https://invalid.test')).status,403)
  assert.equal((await request('runs',loss.bytes)).status,422)
  assert.equal((await request('runs',loss.bytes.with(14,1))).status,422)
  assert.equal((await request('runs',fast.bytes.slice(0,-1))).status,400)
  assert.equal((await request('board/'+code+'?n=1')).status,200)
  const fresh=await (await request('runs?name='+encodeURIComponent('朔夜'),slow.bytes)).json()
  assert.equal(fresh.improved,true)
  assert.equal(fresh.rows.length,1)
  assert.equal(fresh.rows[0].ticks,slow.stats.ticks)
  assert.equal(fresh.rows[0].name,'朔夜')
  assert.equal((await request('runs?name='+encodeURIComponent('<bad>'),slow.bytes)).status,400)
  assert.equal((await request('runs?name='+encodeURIComponent('一二三四五六七八九十十一十二十三'),slow.bytes)).status,400)
  assert.equal((await (await request('runs',fast.bytes)).json()).improved,true)
  assert.equal((await (await request('runs',slow.bytes)).json()).improved,false)
  assert.equal((await (await request('runs',fast.bytes.with(15,0),2)).json()).improved,false)
  const table=await (await request('runs',slow.bytes,2)).json()
  assert.deepEqual(table.rows.map(row=>row.ticks),[fast.stats.ticks,slow.stats.ticks])
  assert.deepEqual(Object.keys(table.rows[0]).sort(),['best','hits','name','parries','tag','ticks'])
  assert.equal((await (await request('board/4')).json()).rows.length,0)
  assert.equal((await request('board/12')).status,400)
  tomorrow()
  assert.equal((await request('runs',fast.bytes)).status,409)
  limiter.limit=()=>({success:false})
  assert.equal((await request('runs',fast.bytes)).status,429)
  db.close()
})

test('published browser recordings remain playable against the local simulation and referee',async()=>{
  const {createMatch}=await import('../web/core.js')
  const {Stat}=await import('../web/schema.js')
  const g=await createMatch(readFileSync('web/duel.wasm'))
  const report=readFileSync('QA.md','utf8')
  const recordings=[['Akaki',4,1],['Tengu',5,1],['Yuki',6,1],['Raijin',7,1],
    ['DailyLoss',daily(20817),-1],['DailyWin',daily(20817),1]]
  for(const [boss,code,result] of recordings){
    const bytes=readFileSync('Showcase/V3/'+boss+'.oboro')
    const run=decode(bytes),verified=judge(bytes)
    assert(report.includes('https://leeweir.github.io/oboro/#r='+toText(bytes)+')'),boss)
    assert.equal(run.code,code)
    assert.equal(verified?.result,result)
    assert.equal(verified.ticks,run.ticks)
    g.configure(run.code);g.startAt(run.clock,run.opening)
    let at=0
    for(const input of run.controls)assert.equal(g.control(input),++at===run.ticks?2:1,boss+' at step '+at)
    g.sample()
    for(const [key,field] of Object.entries({result:Stat.Result,hits:Stat.HitsTaken,parries:Stat.Parries,best:Stat.BestCombo,evades:Stat.Evades}))
      assert.equal(g.stats[field],verified[key],boss+' '+key)
  }
})
