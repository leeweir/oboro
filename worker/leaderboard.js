import {records} from '../web/trials/record.js'
const {dailyDay,daily,valid,maxTicks}=records()
const cleanName=value=>{
  if(value===null||value===undefined)return ''
  const text=String(value).trim()
  if(!text)return ''
  if([...text].length>12||!/^[\p{L}\p{N} _·.-]+$/u.test(text))return null
  return text
}
const site='https://leeweir.github.io'
const rankSQL=`SELECT substr(player,1,10) AS tag,name,ticks,hits,parries,best
 FROM scores WHERE code=? ORDER BY ticks,hits,parries DESC,created LIMIT 20`
const saveSQL=`INSERT INTO scores (code,player,proof,ticks,hits,parries,best,created,name)
 SELECT ?1,?2,?3,?4,?5,?6,?7,?8,?9 WHERE NOT EXISTS
 (SELECT 1 FROM scores WHERE code=?1 AND proof=?3)
 ON CONFLICT(code,player) DO UPDATE SET proof=excluded.proof,ticks=excluded.ticks,
 hits=excluded.hits,parries=excluded.parries,best=excluded.best,created=excluded.created,name=excluded.name
 WHERE excluded.ticks<scores.ticks
 OR (excluded.ticks=scores.ticks AND (excluded.hits<scores.hits
 OR (excluded.hits=scores.hits AND excluded.parries>scores.parries)))`
const trimSQL=`DELETE FROM scores WHERE rowid IN
 (SELECT rowid FROM scores WHERE code=? ORDER BY ticks,hits,parries DESC,created LIMIT 1 OFFSET 100)`
const expireSQL='DELETE FROM scores WHERE rowid IN (SELECT rowid FROM scores WHERE code>=16 AND code<? LIMIT 12)'
const headers={
  'Access-Control-Allow-Origin':site,
  'Access-Control-Allow-Methods':'GET, POST, OPTIONS',
  'Access-Control-Allow-Headers':'Content-Type',
  'Access-Control-Max-Age':'3600',
  'X-Content-Type-Options':'nosniff',
  'Cache-Control':'no-store',
  'Content-Type':'application/json; charset=utf-8'
}

async function fingerprint(bytes){
  const digest=new Uint8Array(await crypto.subtle.digest('SHA-256',bytes))
  return Array.from(digest.subarray(0,16),n=>n.toString(16).padStart(2,'0')).join('')
}
async function bounded(request){
  const size=Number(request.headers.get('content-length'))
  if(!Number.isInteger(size)||size<34||size>32+maxTicks*5||!request.body)return
  const reader=request.body.getReader(),data=new Uint8Array(size)
  let offset=0
  while(true){
    const {value,done}=await reader.read()
    if(done)break
    if(offset+value.length>size){await reader.cancel();return}
    data.set(value,offset);offset+=value.length
  }
  if(offset===size)return data
}
export function leaderboard(verify,clock=Date.now){
  return async function fetch(request,env){
    const now=clock(),day=dailyDay(now)
    const respond=(status,info)=>new Response(info?JSON.stringify({day,...info}):null,{status,headers})
    const fail=(status,error)=>respond(status,{error})
    const {method}=request,origin=request.headers.get('origin')
    if((origin&&origin!==site)||(method==='POST'&&!origin))return fail(403,'origin')
    const url=new URL(request.url),board=/^\/v1\/board\/(0|[1-9]\d{0,6})$/.exec(url.pathname)
    const submit=url.pathname==='/v1/runs'
    if(!board&&!submit&&url.pathname!=='/v1/today')return fail(404,'route')
    if(method==='OPTIONS')return respond(204)
    if((submit&&method!=='POST')||(!submit&&method!=='GET'))return fail(405,'method')
    try{
      const limiter=submit?env.WRITES:env.READS
      const key=request.headers.get('CF-Connecting-IP')||'local'
      if(!(await limiter.limit({key})).success)return fail(429,'slow-down')
      if(!board&&!submit)return respond(200,{code:daily(day)})
      if(board){
        const code=Number(board[1])
        if(!valid(code)||(code>=16&&(code!==daily(day)&&code!==daily(day-1))))return fail(400,'trial')
        return respond(200,{code,rows:(await env.DB.prepare(rankSQL).bind(code).all()).results})
      }
      if(request.headers.get('content-type')!=='application/octet-stream'||request.headers.has('content-encoding'))
        return fail(415,'type')
      const name=cleanName(url.searchParams.get('name'))
      if(name===null)return fail(400,'name')
      const data=await bounded(request)
      if(!data)return fail(413,'size')
      const bytes=data.subarray(16),id=data.subarray(0,16)
      const code=new DataView(bytes.buffer,bytes.byteOffset).getUint32(4,true)
      if(!valid(code))return fail(400,'trial')
      if(code>=16&&code!==daily(day))return fail(409,'expired')
      if(bytes[14]!==1)return fail(422,'victory-required')
      let result
      try{result=verify(bytes)}catch{return fail(400,'format')}
      if(!result||result.code!==code||result.result!==1)return fail(422,'mismatch')
      // Only canonical simulation inputs identify the performance. Neither
      // changing the opening camera nor copying a link creates a new entry.
      const [player,proof]=await Promise.all([fingerprint(id),fingerprint(bytes.subarray(16))])
      const {ticks,hits,parries,best}=result
      const query=(sql,...values)=>env.DB.prepare(sql).bind(...values)
      const [insert,,,ranks]=await env.DB.batch([
        query(saveSQL,code,player,proof,ticks,hits,parries,best,now,name||null),
        query(trimSQL,code),query(expireSQL,(day-31)*16),query(rankSQL,code)
      ])
      return respond(200,{code,tag:player.slice(0,10),name:name||'',improved:insert.meta.changes>0,rows:ranks.results})
    }catch{
      return fail(503,'unavailable')
    }
  }
}
