import {Stat,Action,Attack,Button,Lord} from './schema.js'
import {Cues} from './core.js'
import {ACTIONS,keyLabel} from './settings.js'
const svg=(data,view="0 0 64 64")=>'<svg aria-hidden="true" viewBox="'+view+'" fill="none" xmlns="http://www.w3.org/2000/svg">'+data+'</svg>'
const glyph=(d)=>svg('<path d="'+d+'" fill="currentColor"/>')
const stroke=(d)=>svg('<path d="'+d+'" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round" stroke-linecap="round"/>','0 0 24 24')
const icons={
  mask:svg(`<g stroke="#e6ba75" stroke-width=".8"><circle cx="32" cy="32" r="30"/><circle cx="32" cy="32" r="28.5" stroke-dasharray=" .8 2.6"/></g>
    <path fill="#fff6d7" d="M11 10Q20 13 26 22Q32 18 38 22Q46 13 53 10L50 32Q55 40 43 45L34 55H30L21 45Q10 40 14 32Z"/>
    <path fill="#af1d22" d="M14 15L24 24 19 27ZM50 15L40 24 45 27ZM32 21 29 26 32 33 35 26ZM14 36Q24 38 26 45L20 41 22 44 16 40ZM50 36Q40 38 38 45L44 41 42 44 48 40ZM24 26Q19 29 16 28L20 31ZM40 26Q45 29 48 28L44 31Z"/>
    <path fill="#131523" d="M17 29Q21 32 25 32L30 39Q21 38 17 29M47 29Q43 32 39 32L34 39Q43 38 47 29M28 45L32 44 36 45 32 49Z"/>
    <path d="m29 51 3-2 3 2" stroke="#601c12"/></svg>`),
  draw:glyph('M10 50Q34 45 55 10Q52 29 25 49L11 55ZM19 43L7 32 10 29 22 39ZM22 25L18 12 27 19 34 8 32 25 24 33ZM33 46Q50 37 57 24Q50 41 34 50Z'),
  attack:glyph('M12 47Q18 23 52 9Q28 25 20 41L43 24Q29 37 24 49ZM24 52Q38 34 56 27Q42 37 38 48L48 44Q41 53 34 55ZM10 38Q12 22 34 13Q18 24 10 38'),
  guard:svg('<g stroke="currentColor" stroke-width="2.8" stroke-linejoin="round"><path d="M32 6Q40 14 52 15Q53 42 32 56Q11 42 12 15Q24 14 32 6Z"/><path d="M32 14V48Q46 36 46 21Z" fill="currentColor"/><path d="M25 21L18 23 21 32"/></g>'),
  dash:glyph('M50 7L33 27 53 24 15 58 31 35 12 38ZM6 31 26 17 19 29ZM38 46 55 35 47 46Z'),
  art:svg(`<path fill="currentColor" d="M44 6A26 26 0 1 0 58 40C46 60 16 50 16 29Q17 9 44 6Z"/>
    <path d="M8 50Q39 12 61 8Q32 27 8 50ZM14 50Q32 32 47 27Q31 40 14 50ZM47 6L49 14L56 16L49 18L47 25L45 18L38 16L45 14Z" fill="currentColor"/>`),
  camera:stroke('M3 6.5h4L9 4h6l2 2.5h4a1 1 0 0 1 1 1v11a1 1 0 0 1-1 1H3a1 1 0 0 1-1-1v-11a1 1 0 0 1 1-1M16.3 13a4.3 4.3 0 1 0-8.6 0 4.3 4.3 0 1 0 8.6 0'),
  volume:stroke('M11 4 5 9H2v6h3l6 5zM15 8q4 4 0 8m3-11q7 7 0 14'),
  silent:stroke('M11 4 5 9H2v6h3l6 5zM16 9l6 6m0-6-6 6'),
  pause:svg('<path fill="currentColor" d="M19 13H27V51H19ZM37 13H45V51H37Z"/>'),
  full:stroke('M4 9V4H9M15 4h5V9M20 15v5h-5M9 20H4v-5'),
  mouse:svg('<rect x="16" y="5" width="32" height="53" rx="16" stroke="currentColor" stroke-width="3"/><path fill="currentColor" d="M16 26V22Q16 5 31 5V26Z"/>')
}
const moves=[['attack',Button.Strike,'斩击','J'],['guard',Button.Deflect,'弹反','K'],['dash',Button.Evade,'闪避','空格'],['draw',Button.Heavy,'居合','L'],['art',Button.Special,'月影斩','Q']]
const $=sel=>document.querySelector(sel)
const names=['赤鬼武者','鸦天狗','雪女','雷公']
const arts=['修罗','风葬','霜华','万钧']
const attacks=['横扫','回斩','重劈','血月','突刺']
const tactics=['','横移离开刀路','横移避开冰阵','迎雷向前闪避']
const ranks=['行旅','修罗','无间']
export function makeHUD(){
  $('#hud').innerHTML=`
  <div id="shade"></div><div id="wound"></div>
  <section class="player"><div class="crest">${icons.mask}</div><div class="life">
  <div class="who"><b>朔夜</b><span><strong id="hp-val">100</strong> / 100</span></div>
  <div class="bar hp"><i></i></div><div class="bar energy"><i></i></div></div></section>
  <section class="utils">
  <button id="camera" aria-label="留影" title="留影 · C">${icons.camera}</button>
  <button id="audio" aria-label="静音" title="静音">${icons.volume}</button>
  <button id="full" aria-label="全屏" title="全屏">${icons.full}</button>
  <button id="pause" aria-label="暂停" title="暂停 · Esc">${icons.pause}</button>
  <button id="install" aria-label="安装应用" title="安装应用" hidden>${stroke('M12 3v11m0 0 4-4m-4 4-4-4M4 17v3h16v-3')}</button>
  </section>
  <div id="net-status" role="status" hidden>离线 · 使用本机缓存</div>
  <div id="boss"><div id="title">赤鬼武者</div><div class="enemybar"><i></i></div><div class="posture"><i></i></div>
    <div class="seals">${'<i></i>'.repeat(4)}</div><div class="lock"></div></div>
  <div class="chapter"><div class="place"><em>壹</em><span>月影神社</span></div><div class="objective"><i></i><span>击败赤鬼武者</span></div></div>
  <div class="keys">${moves.map(([id,v,label,key])=>`<button data-move="${v}" id="${id}" aria-label="${label}" title="${label} · ${key}"><div class="disc"><div class="cover"></div>${icons[id]}</div><kbd>${key}</kbd><small>${label}</small></button>`).join('')}</div>
  <div class="hint"><span><kbd>W</kbd><kbd>A</kbd><kbd>S</kbd><kbd>D</kbd> 移动</span><span>${icons.mouse} 点击攻击</span></div>
  <div id="last-cut"><em>天诛</em><b>轻点斩击</b></div>
  <div id="shadow-hint"></div>
  <div id="warning"><b></b><i></i><span></span></div>
  <div id="letter"></div><div id="overture"><div>胧月</div><em>壹</em><small>月 影 神 社</small></div>
  <button id="skip" type="button">跳过 <span>›</span></button>
  <div id="redmoon">血月<em>修罗</em></div><div id="finale">斩</div>
  <div id="notice"></div><div id="chain"></div><div id="damage"></div><div id="stick"><i></i></div>
  <div id="practice-badge" hidden>练习 · 不死 · 满精力</div>
  <div id="announcer" role="status" aria-live="polite" style="position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%);white-space:nowrap"></div>
  <div id="rotate-hint" aria-hidden="true">请将手机横过来<br><small>横屏操作更稳</small></div>
  <div id="menu" hidden><div class="sheet">
    <div class="intro">月 影 神 社</div>
    <h1>胧月</h1><div class="subtitle"></div>
    <div class="manual">
      <div><span>移动</span>W A S D</div><div><span>连斩</span><b data-act-key="attack">左键 / J</b></div>
      <div><span>闪避</span><b data-act-key="dash">空格 / Shift</b></div><div><span>弹反</span><b data-act-key="guard">右键 / K</b></div>
      <div><span>月影斩</span><b data-act-key="art">Q</b></div><div><span>蓄力居合</span><b data-act-key="draw">长按 L</b></div>
    </div>
    <div id="tip">迎着突刺按前进和闪避可见切，红色「危」需闪避。<br>破势后再按斩击处决。镜界横移避开水中刀路。</div>
    <details class="manual-more"><summary>进阶招式</summary>
      <p>金光弹反回气，红「危」只能闪避。蓄满居合、在刀落前一瞬松开可反制。<br>破势后按斩击处决。月影斩牵制后绕到侧后方可背袭。</p>
    </details>
    <details class="manual-more"><summary>招式与窗口</summary>
      <p>弹反窗口：行旅 284 / 修罗 219 / 无间 158 毫秒。居合蓄力 0.64 秒，闪避 0.38 秒。<br>闪避消耗 24 精力，居合消耗 18，抬刀防御先扣 6。精力耗尽会放下刀。</p>
    </details>
    <details class="options"><summary>设置</summary>
      <label class="opt"><span>总音量</span><input id="opt-volume" type="range" min="0" max="100" step="1"><output></output></label>
      <label class="opt"><span>音乐</span><input id="opt-music" type="range" min="0" max="100" step="1"><output></output></label>
      <label class="opt"><span>音效</span><input id="opt-sfx" type="range" min="0" max="100" step="1"><output></output></label>
      <label class="opt"><span>镜头震动</span><input id="opt-shake" type="checkbox"></label>
      <label class="opt"><span>色弱配色</span><input id="opt-colorblind" type="checkbox"></label>
      <label class="opt"><span>动态效果</span><select id="opt-motion"><option value="system">跟随系统</option><option value="on">开启</option><option value="off">减少</option></select></label>
      <label class="opt"><span>闪光强度</span><select id="opt-flash"><option value="full">标准</option><option value="calm">减弱</option></select></label>
      <label class="opt"><span>触屏按钮</span><select id="opt-touch"><option value="normal">标准</option><option value="large">加大</option></select></label>
      <label class="opt training-only"><span>练习速度</span><select id="opt-speed"><option value="1">1.0×</option><option value="0.75">0.75×</option><option value="0.5">0.5×</option></select></label>
      <div class="binds">${ACTIONS.map(a=>`<button type="button" class="bind" data-bind="${a.id}"><span>${a.label}</span><kbd></kbd></button>`).join('')}</div>
      <button type="button" id="opt-reset">恢复默认</button>
    </details>
    <div id="record"></div>
    <div id="lesson" hidden></div>
    <div id="recap" hidden></div>
    <button id="practice" type="button">练习模式</button>
    <button id="resume">继续战斗</button><button id="reset">重新挑战</button>
  </div></div>`
  const elements={hp:$('.hp i'),energy:$('.energy i'),boss:$('#boss'),health:$('.enemybar i'),name:$('#title'),art:$('#art'),attack:$('#attack'),dash:$('#dash'),guard:$('#guard'),menu:$('#menu'),resume:$('#resume'),notice:$('#notice'),num:$('#hp-val'),chain:$('#chain'),damage:$('#damage'),wound:$('#wound'),audio:$('#audio')}
  function menu(mode,stats){
    const win=mode==='win',pause=mode==='pause'
    $('.sheet h1').textContent=pause?'胧月':win?'胜利':'败北'
    $('.sheet .subtitle').textContent=pause?'战 斗 暂 停':('用时 '+stats[Stat.Elapsed].toFixed(1)+' 秒  ·  最高 '+stats[Stat.BestCombo]+' 连击')
    $('#record').textContent='弹反 '+stats[Stat.Parries]+' 次　 一闪 '+stats[Stat.Evades]+' 次　 受击 '+stats[Stat.HitsTaken]+' 次'
    $('#record').hidden=pause
    $('.sheet').classList.toggle('flawless',win&&stats[Stat.PlayerHP]>=99.99)
    $('#lesson').hidden=win||pause
    $('#lesson').textContent=stats[Stat.Opponent]&&stats[Stat.BurstAge]<.6?tactics[stats[Stat.Opponent]]:stats[Stat.Mirror]?'离开青色水纹，破除两道封印':stats[Stat.BossAttack]===Attack.BloodMoon?'红色「危」无法格挡，向侧面闪避':'等刀光贴近，再按下弹反'
    const recap=$('#recap'),lost=!win&&!pause,last=attacks[stats[Stat.BossAttack]]||'最后一击'
    recap.hidden=!lost
    if(lost)recap.textContent='败因：受击 '+stats[Stat.HitsTaken]+' 次，最后挨了'+last+'。本期提示：'+$('#lesson').textContent
    $('#menu').classList.toggle('settle',!pause)
    $('#resume').hidden=!pause
    $('#practice').hidden=!pause
    $('#menu').hidden=!mode
  }
  function sound(on){
    elements.audio.innerHTML=on?icons.volume:icons.silent
    elements.audio.title=on?'静音':'开启声音'
    elements.audio.setAttribute('aria-label',elements.audio.title)
  }
  function flash(el,duration,float=false){
    el.getAnimations().forEach(a=>a.cancel())
    el.animate([{opacity:1,translate:'0 0'},{opacity:.95,offset:.47},{opacity:0,translate:float?'0 -50px':'0 -5px'}],{duration,easing:'ease-out'})
  }
  const txt=(node,text)=>{if(node.textContent!==String(text))node.textContent=text}
  const warning=$('#warning'),caption=warning.querySelector('span'),signal=warning.querySelector('b')
  const overture=$('#overture'),finale=$('#finale'),change=$('#redmoon'),hud=$('#hud'),skip=$('#skip')
  const clamp=x=>Math.min(1,Math.max(x,0))
  let pad=false,keyNames=Object.fromEntries(ACTIONS.map(a=>[a.id,a.key]))
  function showKeys(){
    moves.forEach(([id,,,key],i)=>txt($('#'+id+' kbd'),pad?['X','LB','A','RB','Y'][i]:keyLabel(keyNames[id]||key)))
  }
  function controller(active){
    pad=active
    document.body.classList.toggle('pad',pad)
    showKeys()
  }
  function applySettings(value){
    keyNames={...value.keys}
    for(const name of ['volume','music','sfx']){
      const input=$('#opt-'+name)
      input.value=value[name];input.nextElementSibling.textContent=value[name]
    }
    $('#opt-shake').checked=value.shake
    $('#opt-colorblind').checked=value.colorblind
    $('#opt-motion').value=value.motion
    $('#opt-flash').value=value.flash
    $('#opt-touch').value=value.touch
    for(const action of ACTIONS){
      const button=$('.bind[data-bind="'+action.id+'"]')
      button.querySelector('kbd').textContent=keyLabel(value.keys[action.id])
    }
    for(const node of document.querySelectorAll('[data-act-key]')){
      const id=node.dataset.actKey,label=keyLabel(value.keys[id])
      node.textContent=id==='attack'?'左键 / '+label:id==='guard'?'右键 / '+label:id==='dash'?label+' / Shift':id==='draw'?'长按 '+label:label
    }
    showKeys()
  }
  const touch=matchMedia('(pointer:coarse)').matches
  const showPeril=s=>s[Stat.TimeToImpact]>0&&s[Stat.TimeToImpact]<.51
  function sync(s,pos){
    const e=elements, cue=s[Stat.Cues]
    const film=(s[Stat.IntroTime]&&s[Stat.IntroTime]<4.08)||(s[Stat.ChangeTime]&&s[Stat.ChangeTime]<(s[Stat.Mirror]?3.04:2.257))||s[Stat.Result]||s[Stat.LastStand]
    hud.classList.toggle('film',!!film)
    const realm=!!s[Stat.Mirror],broken=s[Stat.Exposed]>0,echo=s[Stat.EchoT]>=0&&s[Stat.EchoT]<1
    const finish=!!s[Stat.LastStand]&&!s[Stat.Result]&&!s[Stat.FinalTime]&&s[Stat.JudgementAge]>.455
    const feint=!!s[Stat.Feint]
    hud.classList.toggle('mirror',realm)
    hud.classList.toggle('awaiting',finish)
    hud.classList.toggle('exposed',broken)
    e.attack.classList.toggle('ready',finish||broken||(s[Stat.PlayerAction]===Action.Prepare&&s[Stat.Charge]>=1))
    const lord=s[Stat.Opponent],invoking=s[Stat.SpellT]>=0
    const chapter=lord?(s[Stat.Rage]?arts[lord]:names[lord]):realm?'水月镜界':s[Stat.Rage]?'血月修罗':'月影神社'
    txt($('.place span'),chapter)
    txt($('.place em'),realm?'叁':s[Stat.Rage]?'贰':'壹')
    txt($('.objective span'),lord?(s[Stat.Challenge]?'每日':ranks[s[Stat.Difficulty]])+' · '+tactics[lord]:realm?(s[Stat.Seals]>=2?'封印已破 · 击败赤鬼':'横移避影 · 破除封印  '+s[Stat.Seals]+' / 2'):s[Stat.Rage]?'精准弹反 · 斩断修罗臂':'击败赤鬼武者')
    const word=lord?arts[lord]:realm?'镜界':'血月'
    if(change.firstChild.nodeValue!==word)change.firstChild.nodeValue=word
    txt(change.querySelector('em'),lord?names[lord]:realm?'水月':'修罗')
    txt($('#last-cut b'),touch?'轻点斩击':pad?'按 X 斩击':'松开后再按 J 斩击')
    const guidance=$('#shadow-hint')
    const spellKeys=lord===Lord.Raijin?(touch?'向前闪避':pad?'前 + A':'W + 空格'):(touch?'横移':pad?'左摇杆横移':'A / D 横移')
    const context=invoking?spellKeys+' · '+tactics[lord]+'　'+(s[Stat.Pulse]+1)+' / '+s[Stat.Pulses]:echo?(touch?'横移避影':pad?'左摇杆横移避影':'A / D  横移避影'):
      broken?(touch?'破势 · 再点斩击':pad?'破势 · 再按 X':'破势 · 再按 J'):
      s[Stat.PlayerAction]===Action.Prepare?(s[Stat.Charge]===1?'居合 · 松开出刀':'居合 · 蓄力'):
      s[Stat.BindAge]<1.34?'灵狐牵制 · 绕侧追击':''
    txt(guidance,context)
    guidance.hidden=!!film||!context||(!invoking&&showPeril(s))
    guidance.style.setProperty('--beat',invoking?s[Stat.SpellT]:echo?s[Stat.EchoT]:broken?s[Stat.Exposed]/1.57:s[Stat.PlayerAction]===Action.Prepare?s[Stat.Charge]:1-s[Stat.BindAge]/1.52)
    guidance.classList.toggle('echo',echo||invoking)
    hud.classList.toggle('summoning',s[Stat.PlayerAction]===Action.Art&&s[Stat.Bars]>.17&&!showPeril(s)&&!invoking)
    hud.style.setProperty('--frame',s[Stat.Bars]*Math.min(innerHeight*.099,innerWidth*.073)+'px')
    skip.hidden=!s[Stat.IntroTime]||s[Stat.IntroTime]>3.88
    overture.style.opacity=clamp((s[Stat.IntroTime]-.728)*2.98)*clamp((3.74-s[Stat.IntroTime])*2.46)
    change.style.opacity=clamp((s[Stat.ChangeTime]-.31)*2.36)*clamp(((realm?2.96:2.19)-s[Stat.ChangeTime])*3.22)
    finale.style.opacity=s[Stat.Result]===1?clamp((s[Stat.EndTime]-.143)*5.9)*clamp((1.588-s[Stat.EndTime])*1.81):0
    const peril=s[Stat.BossAttack]===Attack.BloodMoon,show=!film&&!invoking&&s[Stat.TimeToImpact]>0&&s[Stat.TimeToImpact]<=(peril?1.25:.638)
    warning.hidden=!show
    if(show){
      warning.classList.toggle('timed',!!s[Stat.ParryWindow])
      warning.classList.toggle('peril',peril)
      warning.classList.toggle('feint',feint&&!peril)
      warning.style.setProperty('--time',clamp(1-s[Stat.TimeToImpact]/(peril?1.25:.638)))
      const stab=s[Stat.BossAttack]===Attack.Spear
      const move=attacks[s[Stat.BossAttack]]||'攻击'
      txt(signal,feint&&!peril?'虚':peril?'危':stab?'突':'御')
      txt(caption,feint&&!peril?'虚招 · 停一下':peril?(pad?'A 闪避':touch?'闪避':'空格 闪避'):stab?(pad?'前 + A 见切':touch?'前 + 闪避':'W + 空格 见切'):(pad?(move+' · LB 弹反'):touch?(move+' · 弹反'):(move+' · K 弹反')))
    }
    txt(e.num,s[Stat.PlayerHP])
    e.hp.style.transform='scaleX('+s[Stat.PlayerHP]/100+')'
    e.energy.style.transform='scaleX('+s[Stat.Energy]/100+')'
    e.boss.style.transform='translate(-50%,-100%) translate('+pos.x+'px,'+pos.y+'px)'
    e.boss.hidden=!!s[Stat.Result]||pos.z>1||pos.y<12
    e.health.style.transform='scaleX('+s[Stat.BossHP]/(s[Stat.BossMaxHP]||1)+')'
    $('.posture i').style.transform='scaleX('+s[Stat.Posture]/100+')'
    const markers=$('.seals')
    markers.hidden=!!lord||!s[Stat.Rage]
    markers.querySelectorAll('i').forEach((el,k)=>{
      el.hidden=realm&&k>=2
      el.classList.toggle('whole',realm?k>=s[Stat.Seals]:!!(s[Stat.ArmMask]&(1<<k)))
      el.classList.toggle('live',!realm&&s[Stat.ActiveArm]===k)
    })
    txt(e.name,lord?names[lord]+(s[Stat.Rage]?' · '+arts[lord]:''):realm?'赤鬼武者 · 镜界':s[Stat.Rage]?'赤鬼武者 · 修罗':'赤鬼武者')
    e.name.classList.toggle('danger',s[Stat.BossAction]===Action.Windup)
    $('#draw').classList.toggle('ready',s[Stat.Charge]>=1)
    $('#draw').style.setProperty('--rest',s[Stat.Charge]>0?(1-s[Stat.Charge])*360+'deg':'0deg')
    e.art.classList.toggle('low',s[Stat.Focus]<100)
    e.art.style.setProperty('--rest',(1-s[Stat.Focus]/100)*360+'deg')
    e.dash.style.setProperty('--rest',Math.max(0,s[Stat.DashCooldown]/.54,1-s[Stat.Energy]/24)*360+'deg')
    e.guard.style.setProperty('--rest',Math.max(0,s[Stat.GuardLock]/.5)*360+'deg')
    document.body.classList.toggle('active',!!s[Stat.Started])
    e.chain.hidden=s[Stat.Combo]<2
    if(s[Stat.Combo]>1&&parseInt(e.chain.textContent)!==s[Stat.Combo])e.chain.innerHTML='<b>'+s[Stat.Combo]+'</b> 连击'
    if(cue&Cues.hurt)flash(e.wound,360)
    if((cue&Cues.hit)&&s[Stat.LastDamage]>0){
      e.damage.style.left=(pos.x+49)+'px';e.damage.style.top=(pos.y+50)+'px'
      e.damage.textContent=s[Stat.LastDamage];flash(e.damage,580,true)
    }
    let tip=cue&Cues.mikiri?'见切':cue&Cues.sever?'断臂':cue&Cues.breakGuard?'破势':cue&Cues.echoStrike&&s[Stat.EchoMiss]?'避影':cue&Cues.riposte&&s[Stat.FlankAge]<.3?'背袭':cue&Cues.parry?'完美弹反':cue&Cues.perfect?'一闪':cue&Cues.riposte?'反击':cue&Cues.cast?'月影斩':''
    if(tip){e.notice.textContent=tip;flash(e.notice,830);announce(tip)}
    const result=s[Stat.Result]
    if(result&&!spoken){
      spoken=result
      const text=result>0?('胜利。用时 '+s[Stat.Elapsed].toFixed(1)+' 秒，弹反 '+s[Stat.Parries]+' 次，一闪 '+s[Stat.Evades]+' 次，受击 '+s[Stat.HitsTaken]+' 次。'):('败北。受击 '+s[Stat.HitsTaken]+' 次。')
      announce(text)
    }else if(!result)spoken=0
  }
  let spoken=0
  function announce(text){
    const node=$('#announcer')
    if(node&&node.textContent!==text)node.textContent=text
  }
  return {menu,sync,sound,controller,applySettings}
}
