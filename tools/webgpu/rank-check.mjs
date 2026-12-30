// Test the built selector and the real Worker handler together. No requests
// reach production, and the in-memory SQL database only lives for this test.
import assert from 'node:assert/strict'
import {readFileSync,mkdirSync} from 'node:fs'
import {DatabaseSync} from 'node:sqlite'
import {join} from 'node:path'
import {chromium} from 'playwright-core'
import {records} from '../../web/trials/record.js'
import {referee} from '../../worker/judge.js'
import {leaderboard} from '../../worker/leaderboard.js'
import {capture} from '../verify-bench.mjs'

const out=process.env.OUT||'.tools/rank-check',site=process.argv[2]||'.tools/pages-build/oboro'
const base='https://leeweir.github.io/oboro/',remote='https://oboro-ranks.leeweir.workers.dev/v1/'
const codec=records(),judge=referee(new WebAssembly.Module(readFileSync('worker/referee.wasm')))
const bytes=process.argv[3]?new Uint8Array(readFileSync(process.argv[3])):(await capture(5)).bytes
const run=codec.decode(bytes),stats=judge(bytes)
assert.equal(stats?.result,1)
assert(run.code<12,'use a non-expiring duel for the opt-in check')
const db=new DatabaseSync(':memory:')
db.exec(readFileSync('worker/schema.sql','utf8'))
const prepare=sql=>({bind:(...values)=>({all(){
  const stmt=db.prepare(sql)
  return stmt.columns().length?{results:stmt.all(...values)}:{meta:stmt.run(...values)}
}})})
let deny=true,posts=0,gets=0
const env={DB:{prepare,batch:list=>list.map(q=>q.all())},READS:{limit:()=>({success:true})},WRITES:{limit:()=>({success:!deny})}}
const api=leaderboard(judge),errors=[]
mkdirSync(out,{recursive:true})
const browser=await chromium.launch({executablePath:process.env.CHROME||'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:true})
const p=await browser.newPage({viewport:{width:1440,height:900},serviceWorkers:'block'})
p.setDefaultTimeout(6000)
const state=()=>p.evaluate(()=>({id:localStorage.getItem('oboro.v3.seal'),rows:JSON.parse(localStorage.getItem('oboro.v3.runs')||'[]')}))
const act=k=>p.locator('#oboro-trials [data-act="'+k+'"]:visible').first()
const click=k=>act(k).click()
const snap=name=>p.screenshot({path:out+'/'+name+'.jpg',quality:94})
try{
  p.on('pageerror',e=>errors.push(e.message))
  await p.route('**/*',async route=>{
    const req=route.request(),url=req.url()
    try{
      if(url===base)return route.fulfill({contentType:'text/html; charset=utf-8',body:`<!doctype html>
        <body data-cover="click"><div id="cover"></div><canvas></canvas>
        <script>window.ue={shell:{register(o){o.show(document.querySelector('#cover'))}}}</script>
        <script src="shell/arrival.js"></script></body>`})
      if(url.startsWith(base+'shell/'))return route.fulfill({path:join(site,url.slice(base.length))})
      assert(url.startsWith(remote))
      const method=req.method(),body=req.postDataBuffer(),headers=await req.allHeaders()
      assert.equal(headers.origin,new URL(base).origin)
      assert.equal(headers.cookie,undefined)
      if(method==='POST'){
        ++posts
        assert.equal(url,remote+'runs')
        assert.equal(headers.referer,undefined)
        assert.deepEqual(body.subarray(16),Buffer.from(bytes))
        headers['content-length']=String(body.length)
      }else if(method==='GET')++gets
      else assert.equal(method,'OPTIONS')
      const res=await api(new Request(url,{method,body,headers}),env)
      return route.fulfill({status:res.status,headers:Object.fromEntries(res.headers),body:await res.text()})
    }catch(e){errors.push(e.message);await route.abort()}
  })
  await p.goto(base)
  const {clock,opening,controls}=run
  await p.evaluate(({code,clock,opening,ticks,result,parries,hits,best,controls})=>{
    document.body.dataset.cover='lifted'
    window.oboroTrials.finish(code,clock,opening,ticks,result,parries,hits,best,Uint32Array.from(controls))
  },{...stats,clock,opening,controls:[...controls]})
  await p.evaluate(code=>window.oboroTrials.tick(4,code,0,false),run.code)
  const before=await state()
  assert.equal(before.rows[0].tape,codec.toText(bytes))
  assert.equal(before.id,null)
  await click('confirm')
  await snap('01-review')
  await p.keyboard.press('Escape')
  assert.deepEqual(await state(),before)
  assert.deepEqual([gets,posts],[0,0])
  await click('confirm')
  await click('submit')
  await p.getByText(/请求过于频繁/).waitFor()
  assert.deepEqual((await state()).rows,before.rows)
  assert.equal(posts,1)
  deny=false
  await click('submit')
  await p.locator('#oboro-trials #scores .mine').waitFor()
  assert.equal(posts,2)
  const after=await state()
  assert.equal(after.rows[0].tape,before.rows[0].tape)
  assert.match(after.rows[0].tag,/^[a-f0-9]{10}$/)
  const score=db.prepare('SELECT ticks,hits,parries,best FROM scores').all()
  assert.equal(score.length,1)
  for(const field of Object.keys(score[0]))assert.equal(score[0][field],stats[field])
  await snap('02-verified')
  await click('local')
  await p.getByText(/朔夜　/).waitFor()
  await snap('03-local')
  await click('world')
  await p.locator('#oboro-trials #scores .mine').waitFor()
  await click('reels')
  await click('send0')
  await p.locator('#oboro-trials #scores .mine').waitFor()
  assert.deepEqual(await state(),after)
  assert.deepEqual([gets,posts],[2,2])
  assert.deepEqual(errors,[])
  console.log('No implicit submission, cancel, throttled retry, local and verified rank, no repeat POST',stats)
}catch(e){
  console.error(errors);await snap('failure').catch(()=>{});throw e
}finally{db.close();await browser.close()}
