// The archive is per origin. No request leaves the browser on save or playback.
export function openBook(codec,storage,online,request=globalThis.fetch){
  const archive='oboro.v3.runs',device='oboro.v3.seal',nick='oboro.v3.nickname',gauntletKey='oboro.v3.gauntlet',api='https://oboro-ranks.leeweir.workers.dev/v1/'
  const validRun=r=>r&&codec.valid(r.code)&&[1,-1].includes(r.result)&&
    [r.time,r.ticks,r.parries,r.hits,r.best].every(n=>Number.isSafeInteger(n)&&n>=0)&&
    r.ticks>0&&(!r.tape||(typeof r.tape==='string'&&r.tape.length<=384024))&&(!r.name||typeof r.name==='string'&&[...r.name].length<=12)
  const read=()=>{
    try{return JSON.parse(storage.getItem(archive)||'[]').filter(validRun).slice(0,480)}
    catch{return []}
  }
  const readGauntlet=()=>{
    try{
      const g=JSON.parse(storage.getItem(gauntletKey)||'null')
      if(g&&[g.clears,g.bestTicks,g.bestHits,g.bestParries].every(n=>Number.isSafeInteger(n)&&n>=0))return g
    }catch{}
    return {clears:0,bestTicks:0,bestHits:0,bestParries:0,lastTime:0}
  }
  const compare=(a,b)=>a.ticks-b.ticks||a.hits-b.hits||b.parries-a.parries||a.time-b.time
  let saved=read(),persistent=!!storage
  function rows(code){return saved.filter(r=>r.code===code&&r.result>0).sort(compare).slice(0,10)}
  function commit(){
    const best=new Set()
    for(const code of new Set(saved.map(r=>r.code)))for(const r of rows(code))best.add(r)
    const threshold=codec.dailyDay(Date.now())-31
    let allocated=0
    saved=saved.filter((r,i)=>{
      if(i>=10&&(!best.has(r)||(r.code>=16&&(r.code>>4)<threshold)))return false
      if(r.tape){
        if(i>=10||allocated+r.tape.length>1300000)delete r.tape
        else allocated+=r.tape.length
      }
      return true
    })
    if(!storage)return
    // Evict old replays before discarding scores when browser storage is full.
    for(;;){
      try{storage.setItem(archive,JSON.stringify(saved));persistent=true;return}
      catch{
        const older=saved.findLast((r,i)=>i>0&&r.tape)
        if(!older){persistent=false;return}
        delete older.tape
      }
    }
  }
  function save(code,clock,opening,ticks,result,parries,hits,best,controls){
    if(persistent)saved=read()
    const run={code,ticks,result,parries,hits,best,time:Date.now()}
    if(!validRun(run))return
    if(controls&&controls.length===ticks){
      try{run.tape=codec.toText(codec.encode({code,clock,opening,controls,result}))}catch{}
    }
    saved.unshift(run)
    commit()
    return run
  }
  function saveGauntlet(run){
    const clean={ticks:run?.ticks,hits:run?.hits,parries:run?.parries,time:Date.now()}
    if(clean.ticks<=0||![clean.ticks,clean.hits,clean.parries].every(n=>Number.isSafeInteger(n)&&n>=0))return null
    const previous=readGauntlet()
    const improved=!previous.bestTicks||clean.ticks<previous.bestTicks||
      (clean.ticks===previous.bestTicks&&clean.hits<previous.bestHits)
    const next={clears:previous.clears+1,lastTime:clean.time,
      bestTicks:improved?clean.ticks:previous.bestTicks,
      bestHits:improved?clean.hits:previous.bestHits,
      bestParries:improved?clean.parries:previous.bestParries}
    try{storage?.setItem(gauntletKey,JSON.stringify(next))}catch{}
    return {...clean,clears:next.clears,improved}
  }
  function progress(now=Date.now()){
    const days=new Set(saved.map(r=>codec.dailyDay(r.time||0)))
    const today=codec.dailyDay(now)
    let cursor=days.has(today)?today:today-1,streak=0
    while(days.has(cursor)){++streak;--cursor}
    const wins=saved.filter(r=>r.result>0)
    const bosses=new Set(wins.filter(r=>r.code<16).map(r=>r.code&3))
    const parries=wins.reduce((n,r)=>n+(r.parries||0),0)
    const best=wins.reduce((n,r)=>Math.max(n,r.best||0),0)
    const g=readGauntlet()
    const mastery=[0,1,2,3].map(boss=>{
      const list=wins.filter(r=>r.code<16&&(r.code&3)===boss)
      return {boss,wins:list.length,flawless:list.filter(r=>r.hits===0).length,
        best:list.reduce((n,r)=>Math.max(n,r.best||0),0),
        level:list.length>=10?3:list.length>=4?2:list.length>=1?1:0}
    })
    const unlocks=[
      {id:'first',label:'初入神社',desc:'赢得第一场试炼',earned:wins.length>=1},
      {id:'flawless',label:'无伤之剑',desc:'无伤通关任意试炼',earned:wins.some(r=>r.hits===0)},
      {id:'guardians',label:'四守门人',desc:'击败全部四位守门人',earned:bosses.size>=4},
      {id:'combo',label:'连击二十',desc:'单局最高连击达到 20',earned:best>=20},
      {id:'abyss',label:'无间行者',desc:'以无间难度取胜',earned:wins.some(r=>r.code<16&&(r.code>>2)===2)},
      {id:'daily',label:'每日之约',desc:'完成一场每日试炼',earned:wins.some(r=>r.code>=16)},
      {id:'streak',label:'七日不辍',desc:'连续七日挑战试炼',earned:streak>=7},
      {id:'gauntlet',label:'百鬼连战',desc:'一气呵成击败四位守门人',earned:g.clears>=1},
      {id:'steel',label:'百炼成钢',desc:'累计弹反 100 次',earned:parries>=100}
    ]
    return {streak,wins:wins.length,flawless:wins.filter(r=>r.hits===0).length,bosses:bosses.size,
      parries,best,mastery,unlocks}
  }
  function nickname(){
    try{return [...String(storage?.getItem(nick)||'')].slice(0,12).join('')}catch{return ''}
  }
  function rememberNickname(value){
    const text=[...String(value??'').trim()].slice(0,12).join('')
    try{storage?.setItem(nick,text)}catch{}
    return text
  }
  function seal(){
    let key=storage?.getItem(device)
    if(!/^[A-Za-z0-9_-]{22}$/.test(key||'')){
      key=codec.toText(crypto.getRandomValues(new Uint8Array(16)))
      storage?.setItem(device,key)
    }
    return codec.fromText(key)
  }
  async function call(path,body){
    if(!online)throw Error('全球榜在正式游戏页面开放，本机榜与回放可离线使用。')
    const abort=new AbortController(),timer=setTimeout(()=>abort.abort(),10000)
    let response,info
    try{
      response=await request(api+path,{method:body?'POST':'GET',mode:'cors',cache:'no-store',
        referrerPolicy:'no-referrer',credentials:'omit',signal:abort.signal,body,
        headers:body?{'Content-Type':'application/octet-stream'}:{}})
      info=await response.json()
    }catch{throw Error('暂时无法连接全球榜，请稍后重试。')}
    finally{clearTimeout(timer)}
    if(!response.ok){
      const reasons={'expired':'今日试炼已结束，成绩保留在本机。','mismatch':'战斗记录未通过复算。','slow-down':'请求过于频繁，请稍后再试。','trial':'请确认日期与北京时间一致。','name':'昵称只能使用文字、数字、空格和 _ · . -，且不超过 12 个字。'}
      throw Error(reasons[info?.error]||'全球榜暂时无法处理这条记录。')
    }
    if(!Array.isArray(info?.rows)||info.rows.length>20||!info.rows.every(row=>row&&/^[a-f0-9]{10}$/.test(row.tag)&&
      [row.ticks,row.parries,row.hits,row.best].every(n=>Number.isSafeInteger(n)&&n>=0)))throw Error('榜单数据不可用。')
    return info
  }
  async function submit(run){
    if(!run?.tape||run.result!==1||!saved.includes(run))throw Error('只可提交本机通关的完整回放。')
    if(!online||!storage)throw Error('请在正式游戏页面允许本机存储后提交。')
    let id
    try{id=seal()}catch{throw Error('浏览器未允许保存匿名代号。')}
    const tape=codec.fromText(run.tape)
    const payload=new Uint8Array(tape.length+16)
    payload.set(id);payload.set(tape,16)
    const chosen=rememberNickname(nickname())
    const info=await call('runs'+(chosen?'?name='+encodeURIComponent(chosen):''),payload)
    if(info.code!==run.code||!/^[a-f0-9]{10}$/.test(info.tag))throw Error('榜单暂时不可用。')
    run.tag=info.tag;if(chosen)run.name=info.name||chosen
    commit()
    return info
  }
  return {save,saveGauntlet,rows,submit,online,progress,nickname,rememberNickname,gauntlet:()=>readGauntlet(),fetch:code=>call('board/'+code),get persistent(){return persistent},
    get recent(){return saved.slice(0,10)},get tag(){return saved.find(r=>/^[a-f0-9]{10}$/.test(r.tag))?.tag}}
}
