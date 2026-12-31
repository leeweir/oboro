// Shared browser layer. The trial picker is available while UE downloads;
// it never injects commands until the actual game asks for its next frame.
export function trialHub(codec,book,images,styles,ue,studies){
  const names=['赤鬼武者','鸦天狗','雪女','雷公']
  const stages=['镜界','风葬','霜华','万钧']
  const captions=['六臂修罗','断空之翼','六出之舞','七鼓震天']
  const lessons=[
    '弹反断臂。镜界中横移避开残影，破除两道封印。',
    '黑翼收拢时横移，离开地上的刀路。半血后留力再躲一次。',
    '冰阵会锁住你刚才站的位置。持续横移，提防三连冰刺。',
    '雷环将触脚时向前闪避。迎着波峰穿过，留力防第二道。'
  ]
  const ranks=['行旅','修罗','无间']
  const levels=['招式更慢，弹反窗口更宽','读招弹反，留力应对变招','更短的窗口，更重的失误代价']
  const vows=['','疾风','枯泉','怒雷','铁壁']
  const rules=['','敌人的起手更快。','精力恢复减缓。','敌人的伤害提高。','敌人的架势更难打破。']
  const pageTitles={roster:'百鬼夜行',daily:'每日试炼',boards:'排行榜',reels:'回放录',gauntlet:'连战'}
  const gauntletCodes=[4,5,6,7]
  const number=['壹','贰','叁','肆']
  const stamp=day=>new Date(day*86400000).toISOString().slice(0,10).replaceAll('-','.')
  const today=()=>codec.dailyDay(Date.now())
  const isDaily=code=>code>=16
  const mode=code=>isDaily(code)?stamp(code>>4)+' · '+vows[codec.vow(code)]:ranks[code>>2]
  const title=code=>names[code&3]+' · '+mode(code)
  const two=n=>String(n).padStart(2,'0')
  const duration=n=>two(Math.floor(n/7200))+':'+two(Math.floor((n%7200)/120))+'.'+two(Math.floor((n%120)*100/120))
  const esc=value=>String(value).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]))
  function alias(tag){
    const words=['孤','苍','寒','流','惊','残','玄','暮','赤','凌','千','归','朔','青','照','白']
    const sigils=['月','岚','雪','火','影','霜','星','枫','鸿','灯','雷','鹤','刃','风','山','烬']
    return words[parseInt(tag[0],16)]+sigils[parseInt(tag[1],16)]+' · '+tag.slice(-5).toUpperCase()
  }
  const host=document.createElement('aside')
  host.id='oboro-trials'
  host.setAttribute('aria-label','修罗试炼')
  const root=host.attachShadow({mode:'open'}),get=s=>root.querySelector(s)
  const flower=`<svg class="mon" viewBox="0 0 64 64" aria-hidden="true"><g stroke="currentColor" fill="none"><circle cx="32" cy="32" r="29" stroke-dasharray="81 10" transform="rotate(-35 32 32)"/><circle cx="32" cy="32" r="25" opacity=".64"/>${Array.from({length:6},(_,i)=>`<path transform="rotate(${i*60} 32 32)" d="M32 32 Q19 21 32 10 Q45 21 32 32 Z M32 32 V17"/>`).join('')}</g><circle cx="32" cy="32" r="4" fill="currentColor"/></svg>`
  const icon=`<svg class="crest" viewBox="0 0 80 80" aria-hidden="true"><circle cx="40" cy="40" r="38" fill="none" stroke="currentColor" stroke-width=".8"/><path fill="currentColor" d="M48 8A32 32 0 1 0 69 54A30 30 0 0 1 48 8M43 26l4 11 11 4-11 4-4 11-4-11-11-4 11-4z"/></svg>`
  const actions=(item,text,cls='')=>`<button class="${cls}" type="button" data-act="${item}">${text}</button>`
  const tabs=Object.entries(pageTitles).map(([k,text])=>actions(k,text,'tab')).join('')
  root.innerHTML=`<style>${styles}</style>
    <div id="dock" hidden></div>
    <section id="gallery" role="dialog" aria-modal="true" aria-label="试炼与战绩" hidden>
      <div class="vignette"></div>
      <div class="galleryFrame">
        <header><span class="seal">${icon}<b>胧月</b><i>叁</i></span>
          <nav>${tabs}</nav>
          ${actions('close','<span aria-hidden="true">×</span><span class="sr">返回</span>','close')}
        </header>
        <div id="folio"></div>
      </div>
    </section>
    <div id="viewer" hidden>
      ${actions('freeze','暂停')}<span id="time"></span><input aria-label="回放进度" type="range" min="0" value="0" step="1">
      <span id="length"></span>${actions('rate','1×')}${actions('leave','退出回放')}
    </div>
    <div id="toast" role="status" hidden></div>
    <input id="file" type="file" hidden accept=".oboro,application/octet-stream">
  `
  document.body.append(host)
  const gallery=get('#gallery'),folio=get('#folio'),dock=get('#dock'),viewer=get('#viewer'),seek=get('#viewer input')
  const action=key=>get('[data-act="'+key+'"]')
  const toast=get('#toast')
  let noticeTimer
  function inform(message){
    clearTimeout(noticeTimer);toast.textContent=message;toast.hidden=false
    noticeTimer=setTimeout(()=>toast.hidden=true,4000)
  }
  let current=0,pick=0,filter=0,screen=ue?0:1,version=0,display='',pending,job,lastRun,watch,dragging=false,autoConfirm=null
  let speed=1,paused=false,track=book.online?'world':'local',nonce=0,processing=false,watching=false,wasPlaying=false,openedDay=today()
  let gauntletState={active:false,stage:0,ticks:0,hits:0,parries:0,awaiting:false,cleared:false,last:null}
  const available=()=>[0,1,3,4,7].includes(screen)&&!watching
  const isCover=()=>ue&&document.body.dataset.cover!=='lifted'
  const ready=()=>!ue||document.body.dataset.cover==='click'||!isCover()
  // The isolation bootstrap is a throwaway document. Don't accept an
  // opponent choice or a local file until the persistent shell is mounted.
  const bootstrapping=()=>ue&&!globalThis.crossOriginIsolated&&!ready()
  host.hidden=bootstrapping()
  function summary(){
    if(!gallery.hidden||!available()){
      dock.hidden=true
      return
    }
    const state=isCover()?'cover':screen===3?'pause':screen===4?'end':'idle'
    const chosen=state==='cover'&&pending?pending.job.code:current
    const win=!!lastRun?.tape&&lastRun.result===1
    dock.className=state
    dock.hidden=screen===7&&!isCover()
    if(state==='cover'){
      dock.innerHTML=`<div class="topline">${actions('roster',flower+'<span><b>百鬼夜行</b><small>'+(pending?.type===2?'待播 · ':'')+title(chosen)+'</small></span>','roster-open')}
      <div>${actions('daily','每日试炼')}${actions('boards','排行榜')}${actions('reels','回放录')}</div></div>`
    }else if(state==='end'){
      dock.innerHTML=(gauntletState.awaiting?actions('gauntletNext','下一阵'):'')+
        (gauntletState.cleared?actions('gauntletRecord','连战战绩'):'')+
        actions('roster','换对手')+(lastRun?.tape?actions('replay','回放')+actions('share','分享'):'')+
        (lastRun?actions('card','战报'):'')+
        (win&&book.online?actions('confirm',lastRun.tag?'已验算':'登全球榜','marked'):actions('boards','排行榜'))
    }else if(state==='pause'){
      dock.innerHTML=actions('roster',flower+'百鬼夜行')+actions('boards','排行榜')+actions('reels','回放录')
    }else dock.innerHTML=actions('roster',flower+'百鬼夜行 <kbd>B</kbd>')
  }
  function close(){
    gallery.hidden=true;display='';version++
    summary()
    if(isCover())document.getElementById('cover')?.focus({preventScroll:true})
    else document.querySelector('canvas')?.focus({preventScroll:true})
  }
  function launch(type,jobValue){
    pending={type,job:jobValue}
    if(type!==3)close()
    if(isCover()){
      if(ready())document.getElementById('cover')?.click()
      else inform('已选好，载入完成后点击「踏入神社」')
    }
  }
  function play(code,keep=false){
    if(!codec.valid(code))return
    if(isDaily(code)&&code!==codec.daily(today())){open('daily');inform('已过零点，试炼已更新');return}
    if(!keep)gauntletState={active:false,stage:0,ticks:0,hits:0,parries:0,awaiting:false,cleared:false,last:null}
    launch(1,{code})
  }
  function startGauntlet(){
    gauntletState={active:true,stage:0,ticks:0,hits:0,parries:0,awaiting:false,cleared:false,last:null}
    play(gauntletCodes[0],true)
  }
  function nextGauntlet(){
    if(!gauntletState.awaiting||gauntletState.stage>=gauntletCodes.length-1)return
    gauntletState.stage++;gauntletState.awaiting=false
    play(gauntletCodes[gauntletState.stage],true)
  }
  function gauntletPage(){
    const g=book.gauntlet()
    return heading('gauntlet','百鬼连战','四守门人 · 修罗 · 一气呵成')+
      `<div class="gauntlet"><ol>${names.map((name,i)=>`<li><i>${number[i]}</i><b>${name}</b><small>${stages[i]} · ${captions[i]}</small></li>`).join('')}</ol>
      <div class="rule"><p>不换刀、不喘息：依次迎战四位守门人，以修罗之力连战四阵。中途落败即止，四阵用时、受击与弹反合并记为本机最佳。</p>
      <p class="pb">最佳连战　${g.clears?duration(g.bestTicks)+'　受击 '+g.bestHits+'　弹反 '+g.bestParries:'尚未通关'}${g.clears?'　已通关 '+g.clears+' 次':''}</p>
      <p>${gauntletState.active?'连战进行中：第'+number[gauntletState.stage]+'阵 · 累计受击 '+gauntletState.hits+' · 弹反 '+gauntletState.parries:'每阵胜利后点击「下一阵」，无需返回菜单。'}</p></div></div>
      <footer>${actions('boards','排行榜','textbtn')}${main(gauntletState.awaiting?'下一阵':'开始连战','gauntletStart')}</footer>`
  }
  function heading(id,label,tag){
    return `<div class="title"><h2>${label||pageTitles[id]}</h2><span>${tag}</span></div>`
  }
  const button=(name,label,selected)=>`<button type="button" data-act="${name}" aria-pressed="${selected}">${label}</button>`
  const main=(text,key='fight')=>actions(key,text+' <span aria-hidden="true">›</span>','primary')
  const figures=[...names,'朔夜']
  const equipment=[
    '鬼面　·　大太刀　·　修罗轮',
    '乌金面　·　羽扇　·　薙刀',
    '金缮残面　·　冰轮　·　双扇',
    '金睛　·　连鼓　·　双槌',
    '狐面　·　斗笠　·　太刀'
  ]
  const legend=[
    '他向山门许下守誓。每违背一次，身后便多出一条执刃的手臂。',
    '山道上的风停了，只有一根羽毛还在往上飞。那是他拔刀的信号。',
    '她收拢双扇时，檐下的雨便凝成了雪。冰花记得每一个来客的脚印。',
    '七面鼓依次敲响。最后一道雷声，来自剑客脚下的水面。',
    '他在雨里等了一夜。刀未出鞘，狐火已经绕过鸟居，停在对手身后。'
  ]
  let figure=0,angle=3
  const label=['正面','侧面','背面','三视图']
  function folioPage(){
    const {file}=studies[figure]
    return heading('',figures[figure],studies[figure].equipment||equipment[figure])+
      `<div class="exhibit">
        <button type="button" data-act="previous" class="turn" aria-label="上一人">‹</button>
        <div class="study"><img src="${file}" alt="${figures[figure]} · ${label[angle]}"></div>
        <button type="button" data-act="next" class="turn" aria-label="下一人">›</button>
      </div>
      <div class="legend">${legend[figure]}</div>
      <footer><div class="choices">${label.map((t,i)=>button('pose'+i,t,i===angle)).join('')}</div>
      ${actions('back','返回选将','textbtn')}</footer>`
  }
  function framePlate(){
    const plate=get('.study'),photo=plate.firstChild
    const {cuts}=studies[figure]
    const from=angle===3?0:cuts[angle],span=angle===3?1:cuts[angle+1]-from
    const ready=()=>{
      if(!photo.naturalWidth)return
      const aspect=span*photo.naturalWidth/photo.naturalHeight
      photo.style.width=100/span+'%'
      photo.style.left=(-100*from/span)+'%'
      plate.style.setProperty('--ratio',String(aspect))
      plate.classList.add('framed')
    }
    photo.onload=ready
    photo.onerror=()=>inform('图鉴暂未载入，请稍后重试。')
    if(photo.complete)ready()
  }
  function cards(){
    const id=pick&3,rank=pick>>2
    return heading('roster','',actions('study','角色图鉴　›','atlas'))+
      `<div class="portraits">${names.map((name,i)=>`<button type="button" data-act="boss${i}" aria-pressed="${id===i}" class="portrait">
        <img class="face" src="${images[i]}" alt=""><i>${number[i]}</i>
        <div class="inscription"><small>${captions[i]}</small><strong>${name}</strong></div>
        <span class="mark">${flower}</span></button>`).join('')}</div>
      <div class="hint"><span>${stages[id]}</span>${lessons[id]}</div>
      <footer><div class="options"><div class="choices">${ranks.map((n,i)=>button('rank'+i,n,i===rank)).join('')}</div>
      <small>${levels[rank]}</small></div>${main('挑战'+names[id])}</footer>`
  }
  function challenge(){
    openedDay=today()
    const code=codec.daily(openedDay),id=code&3,mod=codec.vow(code),best=book.rows(code)[0]
    return heading('daily','',stamp(openedDay)+'　北京时间零点更替')+
      `<div class="today"><div class="poster"><img src="${images[id]}" alt="${names[id]}"></div>
        <div class="mission"><small>修罗　·　今日誓约</small><h3>${names[id]}</h3>
        <p><b class="vow">${vows[mod]}</b> ${rules[mod]}</p><p>${lessons[id]}</p>
        <p class="pb">本机最佳　${best?duration(best.ticks):'尚未通关'}</p>
        <footer>${main('迎战','today')}${actions('daily-board','今日榜单','textbtn')}</footer></div></div>`
  }
  const sponsor=()=>isDaily(filter)?'每日试炼 · '+title(filter):title(filter)
  const rankIntro=()=>heading('boards','','同一对手与难度分别排名')+`<div class="boardtop">
    <div class="choices">${button('world','全球榜',track==='world')}${button('local','本机榜',track==='local')}</div>
    <div class="filters">${actions('cycleBoss',isDaily(filter)?'今日 · '+names[filter&3]:names[filter&3])}
    ${actions('cycleRank',isDaily(filter)?vows[codec.vow(filter)]:ranks[filter>>2])}
    ${button('todayBoard','每日',isDaily(filter))}</div>
    </div><div class="caption">${sponsor()}　·　按用时、受击、弹反排序</div><div class="list" id="scores"></div>
    <footer>${actions('refresh','刷新榜单','textbtn')}${main('挑战本组','rerun')}</footer>`
  function table(rows,self=book.tag){
    if(!rows.length)return '<div class="blank">这组试炼尚无人登榜</div>'
    let html='<div class="row labels"><span>名次</span><span>剑客</span><span>用时</span><span>受击</span><span>弹反</span><span>连击</span></div>'
    for(const [index,r] of rows.entries()){
      const own=!!self&&r.tag===self
      const when=new Date(r.time||0)
      html+=`<div class="row ${own?'mine':''}"><span>${two(index+1)}</span>
        <span>${track==='world'?(r.name?esc(r.name):alias(r.tag))+(own?'　我':''):'朔夜　'+two(when.getMonth()+1)+'.'+two(when.getDate())}</span>
        <span>${duration(r.ticks)}</span><span>${r.hits}</span><span>${r.parries}</span><span>${r.best}</span></div>`
    }
    return html
  }
  async function scores(provided){
    const area=get('#scores'),token=++nonce
    if(track==='local'){area.innerHTML=table(book.rows(filter));return}
    area.innerHTML='<div class="blank">正在读取全球榜…</div>'
    try{
      const info=provided||await book.fetch(filter)
      if(token!==nonce||info.code!==filter)return
      area.innerHTML=table(info.rows,info.tag||book.tag)
    }catch(e){
      if(token!==nonce)return
      area.innerHTML='<div class="blank"></div>'
      area.firstChild.textContent=e.message
    }
  }
  const download=(r)=>{
    const link=document.createElement('a')
    link.download='胧月-'+names[r.code&3]+'-'+r.time+'.oboro'
    link.href=URL.createObjectURL(new Blob([codec.fromText(r.tape)],{type:'application/octet-stream'}))
    link.click()
    setTimeout(()=>URL.revokeObjectURL(link.href),10000)
  }
  async function share(r){
    const address='https://leeweir.github.io/oboro/#r='+r.tape
    if(address.length<=12000){
      try{await navigator.clipboard.writeText(address);inform('回放链接已复制，转发即可观看');return}catch{}
    }
    download(r);inform('已保存回放文件，对方可从「回放录」导入。')
  }
  function card(r){
    const W=1200,H=630,c=document.createElement('canvas')
    c.width=W;c.height=H
    const g=c.getContext('2d')
    g.fillStyle='#07101c';g.fillRect(0,0,W,H)
    const bg=g.createRadialGradient(940,120,40,940,120,760)
    bg.addColorStop(0,'#1d3a4f');bg.addColorStop(.55,'#0b1826');bg.addColorStop(1,'#050a12')
    g.fillStyle=bg;g.fillRect(0,0,W,H)
    g.strokeStyle='#e8c98788';g.lineWidth=2
    g.beginPath();g.arc(955,150,238,0,Math.PI*2);g.stroke()
    g.lineWidth=1;g.beginPath();g.arc(955,150,258,0,Math.PI*2);g.stroke()
    g.fillStyle='#efcc88';g.beginPath();g.arc(955,150,188,0,Math.PI*2);g.fill()
    g.fillStyle='#07101c';g.font='700 78px "Songti SC","Noto Serif SC",serif';g.textAlign='center';g.fillText('胧月',955,172)
    g.fillStyle='#e8c987';g.font='600 26px "Songti SC","Noto Serif SC",serif';g.textAlign='left'
    g.fillText('修 罗 试 炼  ·  战 报',72,96)
    g.fillStyle='#fff1d2';g.font='700 76px "Songti SC","Noto Serif SC",serif'
    g.fillText((r.result===1?'胜利':'败北')+' · '+names[r.code&3],72,208)
    g.fillStyle='#bfbbac';g.font='400 30px "Songti SC","Noto Serif SC",serif'
    g.fillText(title(r.code),74,258)
    g.fillStyle='#9c341f';g.fillRect(72,296,108,8)
    const rows=[['用时',duration(r.ticks)],['弹反',String(r.parries)],['受击',String(r.hits)],['最高连击',String(r.best)]]
    rows.forEach(([k,v],i)=>{
      const x=74+i*170
      g.fillStyle='#bfbbac';g.font='400 24px "Songti SC","Noto Serif SC",serif';g.fillText(k,x,372)
      g.fillStyle='#fff1d2';g.font='700 48px Georgia,"Songti SC",serif';g.fillText(v,x,434)
    })
    const who=(book.nickname()||'').trim()
    g.fillStyle='#e8c987';g.font='400 25px "Songti SC","Noto Serif SC",serif'
    g.fillText(who?('剑客　'+who):'胧月 · 月影神社',74,528)
    g.fillStyle='#7f8c99';g.font='400 21px Georgia,serif';g.fillText('leeweir.github.io/oboro',74,576)
    const link=document.createElement('a')
    link.download='胧月-战报-'+(r.result===1?'胜':'败')+'-'+Date.now()+'.png'
    link.href=c.toDataURL('image/png');link.click()
    inform('战报已保存，可转发分享。')
  }
  function reels(){
    const p=book.progress(),levels=['未胜','初解','熟稔','宗师']
    return heading('reels','','最近十场 · 仅保存在本机')+
      `<div class="progress"><b>连续挑战 ${p.streak} 天</b>　通关 ${p.wins}　无伤 ${p.flawless}　已胜守门人 ${p.bosses}/4　最高连击 ${p.best}</div>`+
      `<div id="reels" class="list"><div class="mastery">${p.mastery.map(m=>`<button type="button" data-act="boss${m.boss}" class="disc ${m.level?'lit':''}" title="${names[m.boss]} · 胜 ${m.wins} 场"><b>${names[m.boss]}</b><small>${levels[m.level]}</small><i>${m.wins}</i></button>`).join('')}</div>
      <div class="badges">${p.unlocks.map(u=>`<span class="${u.earned?'on':''}" title="${esc(u.desc)}" aria-label="${esc(u.label)}：${u.earned?'已解锁':'未解锁'} · ${esc(u.desc)}">${u.label}</span>`).join('')}</div>
      ${book.recent.map((r,i)=>`<div class="run">
        <b>${r.result===1?'胜':'败'}</b><span>${title(r.code)}<small>${duration(r.ticks)}　受击 ${r.hits}　弹反 ${r.parries}</small></span>
        <div>${r.tape?actions('view'+i,'回放')+actions('copy'+i,'分享')+actions('file'+i,'保存')+
          (r.result===1&&book.online?actions('send'+i,r.tag?'已验算':'登榜','marked'):''):'仅成绩'}</div>
        </div>`).join('')||'<div class="blank">完成一局后，可以在这里回看胜负。</div>'}</div>
        <footer><small>${book.persistent?'分享链接或 .oboro 文件。观看不会改写战绩。':'存储不可用，离开本页前请先保存文件。'}</small>${main('导入回放','import')}</footer>`
  }
  let candidate
  function confirm(){
    const r=candidate
    return heading('','登全球榜','本机战绩不会被替换')+
      `<div class="confirm"><img src="${images[r.code&3]}" alt="">
      <div><h3>${title(r.code)}</h3><p>${duration(r.ticks)}　受击 ${r.hits}　弹反 ${r.parries}</p>
      <label class="nickname"><span>榜单昵称（可选）</span><input id="nickname" maxlength="12" autocomplete="nickname" placeholder="最多 12 字，不填则显示匿名代号" value="${esc(codec.nickname(book.nickname()).value)}"><small id="nick-issue" role="status"></small></label>
      <p>提交这局的操作记录和本机随机代号。服务器会重新演算，只保留匿名标识、昵称、成绩和查重摘要，不保存回放内容。</p>
      <p>公开榜单展示昵称与成绩；昵称可随时改，成绩仍按本机随机代号归并。每个代号在本组保留最佳成绩。</p>
      <footer>${main('确认提交','submit')}${actions('close','取消','textbtn')}</footer></div></div>`
  }
  function open(section,provided){
    display=section;version++
    gallery.hidden=false;dock.hidden=true
    gallery.dataset.view=section
    for(const tab of root.querySelectorAll('.tab'))tab.setAttribute('aria-pressed',String(tab.dataset.act===(section==='study'?'roster':section)))
    folio.innerHTML=section==='study'?folioPage():section==='roster'?cards():section==='daily'?challenge():section==='boards'?rankIntro():section==='reels'?reels():section==='gauntlet'?gauntletPage():confirm()
    if(section==='study')framePlate()
    if(section==='confirm'){
      const input=get('#nickname'),issue=get('#nick-issue')
      const checkName=()=>{
        const state=codec.nickname(input.value)
        if(issue)issue.textContent=state.issue
        input.setAttribute('aria-invalid',state.issue?'true':'false')
        return state
      }
      input.oninput=()=>{book.rememberNickname(input.value);checkName()}
      checkName()
    }
    if(section==='boards')scores(provided)
    const focusTarget=section==='confirm'?get('#nickname'):(get('.portrait[aria-pressed=true]')||get('.tab[aria-pressed=true]')||get('.close'))
    focusTarget?.focus({preventScroll:true})
  }
  function loadTape(bytes){
    let tape
    try{tape=codec.decode(bytes)}
    catch{inform('回放文件损坏或版本不匹配');return}
    launch(2,tape)
  }
  function showRun(run){
    try{loadTape(codec.fromText(run.tape))}catch{inform('找不到完整回放')}
  }
  function check(run){
    if(run?.tag){track='world';filter=run.code;open('boards');return}
    if(!run?.tape||run.result!==1)return
    if(isDaily(run.code)&&run.code!==codec.daily(today())){inform('这场试炼已经结束，成绩只保留在本机。');return}
    candidate=run
    open('confirm')
  }
  async function submit(){
    if(processing)return
    const name=codec.nickname(get('#nickname')?.value)
    if(name.issue){inform(name.issue);return}
    book.rememberNickname(name.value)
    processing=true
    const token=version
    const btn=action('submit')
    btn.disabled=true;btn.textContent='复算中…'
    try{
      const info=await book.submit(candidate)
      if(token!==version)return
      filter=info.code;track='world';open('boards',info)
      inform((info.improved?'已收录　':'本组保留最佳　')+alias(info.tag))
    }catch(e){inform(e.message);btn.disabled=false;btn.textContent='重新提交'}
    finally{processing=false;summary()}
  }
  function seekTo(n){
    if(!watch)return
    pending={type:3,job:{...watch,at:Math.max(0,Math.min(watch.ticks-1,Math.floor(n)))}}
  }
  function switchPlay(){
    if(screen===4||screen===6){seekTo(0);paused=false}
    else paused=!paused
    action('freeze').textContent=paused?'继续':'暂停'
  }
  function activate(k){
    if(k==='close'){close();return}
    if(k==='freeze'){switchPlay();return}
    if(k==='rate'){
      speed=speed===1?2:speed===2?.5:1
      action('rate').textContent=speed+'×';return
    }
    if(k==='leave'){
      paused=false
      launch(1,{code:isDaily(current)&&current!==codec.daily(today())?4:current})
      return
    }
    if(k==='study'||k==='next'||k==='previous'||k.startsWith('pose')){
      if(k==='study'){
        figure=pick&3
        angle=innerWidth>innerHeight?3:0
      }else if(k.startsWith('pose'))angle=Number(k.slice(-1))
      else figure=(figure+(k==='next'?1:4))%5
      open('study')
      action(k==='study'?'pose'+angle:k)?.focus({preventScroll:true})
      return
    }
    if(k==='back'){open('roster');return}
    if(k==='roster'){pick=current<12?current:(current&3)|4;open('roster');return}
    if(k==='boards'){filter=current;open('boards');return}
    if(k==='daily-board'){filter=codec.daily(today());open('boards');return}
    if(k==='daily'||k==='reels'||k==='gauntlet'){open(k);return}
    if(k==='gauntletStart'){if(gauntletState.active&&gauntletState.awaiting)nextGauntlet();else startGauntlet();return}
    if(k==='gauntletNext'){nextGauntlet();return}
    if(k==='gauntletRecord'){open('gauntlet');return}
    if(k==='fight'){play(pick);return}
    if(k==='today'){play(codec.daily(openedDay));return}
    if(k==='rerun'){play(filter);return}
    if(k==='replay'){showRun(lastRun);return}
    if(k==='share'){share(lastRun);return}
    if(k==='card'){card(lastRun);return}
    if(k==='confirm'){check(lastRun);return}
    if(k==='submit'){submit();return}
    if(k==='import'){get('#file').click();return}
    if(k==='refresh'){scores();return}
    const index=+k.slice(4)
    if(k.startsWith('view')){showRun(book.recent[index]);return}
    if(k.startsWith('copy')){share(book.recent[index]);return}
    if(k.startsWith('file')){download(book.recent[index]);return}
    if(k.startsWith('send')){check(book.recent[index]);return}
    if(k.startsWith('boss')||k.startsWith('rank')){
      const next=k.startsWith('boss')?(pick&12)|index:(pick&3)|(index<<2)
      if(pick===next&&k.startsWith('boss'))return
      pick=next;open('roster')
      action(k).focus({preventScroll:true});return
    }
    if(k==='world'||k==='local')track=k
    if(k==='todayBoard')filter=isDaily(filter)?(filter&3)|4:codec.daily(today())
    if(k==='cycleRank')filter=(filter&3)+4*((isDaily(filter)?1:filter>>2)+1)%12
    if(k==='cycleBoss')filter=(isDaily(filter)?4:filter&12)|((filter+1)&3)
    open('boards')
    action(k)?.focus({preventScroll:true})
  }
  get('#file').onchange=async event=>{
    const file=event.target.files[0]
    event.target.value=''
    if(!file)return
    if(file.size>codec.maxTicks*5+16){inform('回放文件过大');return}
    try{loadTape(new Uint8Array(await file.arrayBuffer()))}catch{inform('无法读取回放')}
  }
  root.addEventListener('click',event=>{
    const btn=event.target.closest('button')
    if(btn&&!btn.disabled)activate(btn.dataset.act)
    event.stopPropagation()
  })
  for(const type of ['pointerdown','mousedown','pointerup','mouseup','touchstart','touchmove','touchend','wheel','contextmenu'])
    host.addEventListener(type,e=>e.stopPropagation())
  seek.onpointerdown=()=>{dragging=true;wasPlaying=!paused;paused=true}
  seek.oninput=()=>{get('#time').textContent=duration(+seek.value)}
  seek.onchange=()=>seekTo(+seek.value)
  seek.onpointerup=seek.onpointercancel=()=>{dragging=false;paused=!wasPlaying}
  function key(event){
    if(host.hidden||event.altKey||event.ctrlKey||event.metaKey)return
    const k=event.code
    if(k==='KeyB'&&available()&&gallery.hidden){
      event.stopImmediatePropagation();event.preventDefault()
      if(!event.repeat)activate('roster')
      return
    }
    if(!gallery.hidden){
      event.stopImmediatePropagation()
      const typing=root.activeElement?.tagName==='INPUT'&&root.activeElement.type!=='range'
      if(typing){
        if(k==='Enter'&&!event.repeat&&!event.isComposing){event.preventDefault();submit()}
        else if(k==='Escape'&&!event.repeat){event.preventDefault();close()}
        return
      }
      if(k==='Tab'){
        const buttons=[...root.querySelectorAll('button:not(:disabled)')].filter(x=>x.offsetWidth)
        const n=buttons.indexOf(root.activeElement)
        buttons[(n+(event.shiftKey?-1:1)+buttons.length)%buttons.length]?.focus()
        event.preventDefault();return
      }
      event.preventDefault()
      if(event.repeat)return
      if(k==='Escape'&&display==='study'){activate('back');return}
      if(k==='Escape'||k==='KeyB'){close();return}
      if(display==='study'){
        if(k==='ArrowRight'||k==='ArrowLeft'){activate(k==='ArrowRight'?'next':'previous');return}
        if(/^Digit[1-4]$/.test(k)){activate('pose'+(+k.slice(-1)-1));return}
      }
      if(display==='roster'&&k==='KeyI'){activate('study');return}
      if(k==='Enter'||k==='Space'){
        const focused=root.activeElement
        if(display==='roster'&&focused?.closest('.portrait,.choices'))activate('fight')
        else (focused||get('.primary'))?.click()
      }else if(display==='roster'){
        const next=(pick+(k==='ArrowLeft'?3:1))&3
        if(k==='ArrowRight'||k==='ArrowLeft')activate('boss'+next)
        if(/^Digit[1-4]$/.test(k))activate('boss'+(+k.slice(-1)-1))
        if(k==='ArrowUp'||k==='ArrowDown')activate('rank'+(((pick>>2)+(k==='ArrowUp'?2:1))%3))
      }
      return
    }
    if(!watching||k==='KeyM'||k==='KeyF')return
    event.stopImmediatePropagation()
    event.preventDefault()
    if(event.repeat)return
    if(k==='Escape')activate('leave')
    if(k==='Space'||k==='KeyP')switchPlay()
    if(k==='ArrowLeft'||k==='ArrowRight')seekTo(+seek.value+(k==='ArrowRight'?600:-600))
  }
  addEventListener('keydown',key,true)
  addEventListener('visibilitychange',()=>{
    if(document.hidden&&watching&&!paused) {paused=true;action('freeze').textContent='继续'}
  })
  let oldButtons=0
  function pollPad(){
    if(!host.hidden&&(!gallery.hidden||available()||watching)){
      let pad
      try{pad=Array.from(navigator.getGamepads?.()||[]).find(v=>v?.connected&&v.mapping==='standard')}catch{return}
      if(pad){
        const now=pad.buttons.reduce((s,b,i)=>b.pressed?s|1<<i:s,0),hit=now&~oldButtons
        oldButtons=now
        if(watching){
          if(hit&1)switchPlay()
          if(hit&2)activate('leave')
        }else if(!gallery.hidden){
          if(hit&2){if(display==='study')activate('back');else close()}
          else if(display==='study'){
            if(hit&0xc000)activate(hit&0x4000?'previous':'next')
            if(hit&1)activate('pose'+((angle+1)%4))
          }else if(hit&48){
            const ids=Object.keys(pageTitles)
            activate(ids[(Math.max(ids.indexOf(display),0)+(hit&16?ids.length-1:1))%ids.length])
          }else if(display==='roster'){
            if(hit&4)activate('study')
            else if(hit&1)activate('fight')
            if(hit&0xc000)activate('boss'+((pick+(hit&0x4000?3:1))&3))
            if(hit&0x3000)activate('rank'+(((pick>>2)+(hit&0x1000?2:1))%3))
          }else if(hit&1)get('.primary')?.click()
        }else if(hit&(1<<11))activate('roster')
      }
    }
    requestAnimationFrame(pollPad)
  }
  if('getGamepads' in navigator){
    try{navigator.getGamepads();pollPad()}catch{}
  }
  function tick(state,code,cursor,isReplay){
    if(pending&&!isCover()){
      const {type,job:next}=pending
      // A cold UE load reloads the document once for cross-origin isolation.
      // Keep the replay fragment until the running simulation takes the job.
      clearReplayHash()
      job=next;pending=undefined
      current=next.code
      if(type!==3){
        screen=7;watching=type===2
        watch=watching?job:null
        paused=false;speed=1
        viewer.hidden=!watching
        if(watch){
          get('#length').textContent=duration(watch.ticks)
          seek.max=String(watch.ticks-1);seek.value=0;get('#time').textContent=duration(0)
          action('rate').textContent='1×';action('freeze').textContent='暂停'
        }
        document.body.classList.toggle('oboro-watch',watching)
        summary()
      }
      return type
    }
    if(state!==screen||code!==current||watching!==isReplay){
      screen=state;current=code;watching=isReplay
      if(watching&&watch){
        if(state===4)action('freeze').textContent='重播'
        else action('freeze').textContent=paused?'继续':'暂停'
      }
      summary()
    }
    if(!gallery.hidden)return -1
    if(autoConfirm&&state===4&&!isReplay){
      const run=autoConfirm;autoConfirm=null
      if(run===lastRun&&run.result===1&&run.tape&&!run.tag&&book.online)check(run)
    }
    if(!isReplay)return 0
    if(!dragging){
      seek.value=cursor
      const time=duration(cursor)
      if(get('#time').textContent!==time)get('#time').textContent=time
    }
    return paused?-1:speed===.5?4:speed===2?5:0
  }
  function finish(code,clock,opening,ticks,result,parries,hits,best,controls){
    lastRun=book.save(code,clock,opening,ticks,result,parries,hits,best,controls)
    if(!book.persistent)inform('无法写入本机存储，离开前请保存回放。')
    else if(!lastRun?.tape)inform('本局仅保留成绩，回放上限为八分钟。')
    if(gauntletState.active&&!gauntletState.awaiting&&code===gauntletCodes[gauntletState.stage]){
      if(result>0){
        gauntletState.ticks+=ticks;gauntletState.hits+=hits;gauntletState.parries+=parries
        if(gauntletState.stage<gauntletCodes.length-1){
          gauntletState.awaiting=true
          inform('第'+number[gauntletState.stage]+'阵告捷 · 下一阵 '+names[gauntletState.stage+1])
        }else{
          const record=book.saveGauntlet(gauntletState)
          gauntletState.awaiting=false;gauntletState.active=false;gauntletState.cleared=true;gauntletState.last=record
          inform('百鬼连战告捷 · '+duration(record.ticks))
        }
      }else{
        gauntletState.active=false;gauntletState.awaiting=false
        inform('连战止于第'+number[gauntletState.stage]+'阵 · 下一阵从头再来')
      }
      summary()
    }
    if(result>0&&lastRun?.tape&&book.online&&!lastRun.tag&&!gauntletState.active&&!gauntletState.cleared)autoConfirm=lastRun
  }
  function invalid(message='无法完整重现这场对局'){
    viewer.hidden=true
    document.body.classList.remove('oboro-watch')
    watch=null;watching=false;paused=false
    inform(message)
  }
  function clearReplayHash(){
    if(!location.hash.startsWith('#r='))return
    try{history.replaceState(history.state,'',location.pathname+location.search)}catch{}
  }
  function importHash(){
    if(!location.hash.startsWith('#r='))return
    if(!available()){clearReplayHash();inform('请先结束当前对局再观看回放');return}
    try{launch(2,codec.decode(codec.fromText(location.hash.slice(3))))}
    catch{clearReplayHash();inform('回放链接无效或版本不匹配')}
  }
  addEventListener('hashchange',importHash)
  summary()
  importHash()
  return {tick,finish,invalid,get job(){return job},get blocked(){return !gallery.hidden||paused},
    get rate(){return speed},get watching(){return watching},
    coverChanged(){
      const mode=document.body.dataset.cover
      if(['ended','failed'].includes(mode)){host.hidden=true;return}
      host.hidden=bootstrapping()
      if(mode==='lifted'){screen=7;summary()}
    }}
}
