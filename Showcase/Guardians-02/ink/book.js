'use strict';
/* A file:// reader. All artwork, stills, fonts and films stay on disk. */
(() => {
const people = [
  {
    id:'Sakuya',name:'朔夜',title:'月影',latin:'SAKUYA',mark:'壹',anchor:'49%',
    kit:'白狐面 · 月鹤羽织',hand:'持刀',body:'竹笠与片袖',
    detail:[['Player','背后视角'],['Kasa','竹笠'],['Embroidery','月鹤刺绣']],
    notes:[
      '白狐面下露出一线冷蓝。右手执刀，左手按鞘，朱巾与绣着月鹤的披风往同一侧扬起。',
      '转到背面看鹤翼。持刀时披风迎风展开，站姿下则垂落在背后。',
      '两套姿势保留同一侧肩甲。持刀时前腿屈起，左前方的裙甲随之抬高。',
      '面具额前的朱焰、分片竹笠、月牙坠和黑漆刀鞘都可独立查看。',
      '竹笠、甲片、编绳与刀镡使用统一的灰色材质，便于辨认起伏。',
      '注意面具的细裂、刀刃的波纹和披风上的飞羽。背后视角取自 Blender 雨庭。'
    ]
  },
  {
    id:'Akaki',name:'赤鬼武者',title:'镜界',latin:'AKAKI',mark:'贰',anchor:'50%',
    kit:'赤漆甲 · 修罗轮',hand:'六臂',body:'双角盔与赤甲',
    detail:[['Crest','家纹'],['Votive','铜斧']],
    notes:[
      '武者双手握住大太刀，身后的铜臂分持斧、叉枪、钩刀和月牙刃。',
      '转到侧面和背面，检查修罗轮与四条铜臂的前后层次。站姿卸下背具和兵器。',
      '本体收起背轮，可看清甲裙、披风和头盔后部。全装保留六臂的动作。',
      '大太刀、四柄祭器和铜臂围绕修罗轮陈列。八瓣花纹从甲面延伸至背轮。',
      '去掉漆色与金属高光后，可看清盔角、层叠肩甲与铜臂关节。',
      '看鬼面的开口、盔下的白发、握刀手指和铜斧上的錾花。'
    ]
  },
  {
    id:'Tengu',name:'鸦天狗',title:'风葬',latin:'TENGU',mark:'叁',anchor:'51%',
    kit:'四翼 · 鸦羽扇',hand:'展翼',body:'山伏装束',
    detail:[['Plume','飞羽'],['Fan','羽扇']],
    notes:[
      '上翼抬起，腰后短翼向下展开。右手长柄薙刀，左手撑开一柄鸦羽扇。',
      '先从侧面看两对翅膀的间距，再切到站姿查看背后的束带和衣褶。',
      '长翼和短翼分层展开。切换到站姿，可看到单齿木屐和没有羽翼遮挡的肩背。',
      '四翼分开陈列。主飞羽沿翼梢排布，扇面和薙刀列在下方。',
      '单色灯光下检查羽片的层次，以及羽扇与握柄的厚度。',
      '看长喙上方的红光、三枚朱羽、扇骨接点和蓝黑飞羽。'
    ]
  },
  {
    id:'Raijin',name:'雷公',title:'万钧',latin:'RAIJIN',mark:'肆',anchor:'50%',
    kit:'七雷鼓 · 金刚槌',hand:'执槌',body:'盘角与注连绳',
    detail:[['Thunder','雷鼓'],['Knot','注连绳']],
    notes:[
      '盘角下的金色雷痕延伸到肩臂。七鼓环身，金刚槌从两侧分开。',
      '翻到背面看七面鼓与朱漆鼓架。站姿取下鼓架，露出背肌和腰后的绳结。',
      '正面看双槌的开合，侧面看鼓架到肩背的距离。鼓架下沿留空。',
      '一面鼓居中，左右各三面。铜肋包住两枚透亮的玉芯。',
      '统一材质后查看盘角、躯干、股绳与金刚槌之间的体量关系。',
      '看手指扣住槌柄的弧度、鼓钉、绳股和深浅不同的金色裂纹。'
    ]
  }
];
const episodes = ['雨夜定妆','360° 转台','三视图','兵装','灰模','特写','对阵'];
const direction = ['正面','左侧','背面','右侧'];
const sides = ['Front','Profile','Back','Reverse'];
const files = ['Duel','Atelier','Relics'];
function groups(p){
  return [
    [['Key-Art','全身'],['Portrait','半身'],['Duel','横幅']],
    [['Guard','全装'],['Atelier','站姿']],
    [['Turnaround','三视图'],...sides.map((s,i)=>[s,direction[i]])],
    [['Catalog','拆件'],['Guard-Turnaround','全装三视图'],...sides.map((s,i)=>['Guard-'+s,direction[i]])],
    [['Clay','灰模']],
    [['Close','面容'],['Grip','握持'],...p.detail],
    [['Encounter','全景'],['Gaze','肩后']]
  ];
}
const artKey = name => ({'Key-Art':'Key-Art',Turnaround:'Turnaround',Catalog:'Props',
  Front:'Turnaround',Profile:'Turnaround',Back:'Turnaround'}[name]);
// Viewports into the unaltered reference sheets. Each entry holds the three
// subject centres, the two empty gutters, the matching height and the matte.
const sheetViews = {
  Sakuya:[[.193,.499,.806],[.354,.639],.957,'#706a68'],
  Akaki:[[.186,.499,.812],[.375,.625],.935,'#7a7471'],
  Tengu:[[.203,.5,.797],[.381,.624],.934,'linear-gradient(#867c7b,#8a807f)'],
  Raijin:[[.193,.5,.81],[.389,.611],.915,'linear-gradient(#7e7877,#807979)']
};
function referenceView(p,tag){
  const frame=byId('reference'), i=sides.indexOf(tag);
  const single=i>=0&&i<3&&!drawing.hidden;
  frame.hidden=drawing.hidden;
  frame.style.background=artKey(tag)==='Turnaround'?sheetViews[p.id][3]:'';
  frame.classList.toggle('single',single);
  if(!single)return null;
  const [centre,cuts,scale]=sheetViews[p.id];
  const edges=[0,...cuts,1];
  const width=2*Math.min(centre[i]-edges[i],edges[i+1]-centre[i]);
  frame.style.setProperty('--axis',-100*centre[i]+'%');
  frame.style.setProperty('--trim-l',100*edges[i]+'%');
  frame.style.setProperty('--trim-r',100*(1-edges[i+1])+'%');
  frame.style.setProperty('--art-size',mode==='compare'?scale*100+'%':'100%');
  return width;
}
const byId = id => document.getElementById(id);
const $all = q => [...document.querySelectorAll(q)];
const ico = n => '<svg aria-hidden="true"><use href="#i-'+n+'"/></svg>';
const home=byId('home'), reader=byId('reader'), frame=byId('frame'), canvas=byId('canvas');
const pic=byId('print'), drawing=byId('art'), movie=byId('movie'), split=byId('split');
const panel=byId('panel'), range=byId('angle'), play=byId('play');
const prefersStill=matchMedia('(prefers-reduced-motion: reduce)').matches;
const FPS=24, FRAMES=216;
const radial=(i,n)=>(i%n+n)%n;
const bound=(n,low,high)=>Math.min(high,Math.max(low,n));
let opponent,person,section,view,shot,mode,hashCache='',ticket=0;
let inspecting=false, scale=1, tx=0, ty=0, cursor=0,playing=!prefersStill;
let raf=0, pendingSeek=null, zoomState=null, pixelWidth=0,pixelHeight=0;
const roleName = p=>'<div class="rubric">'+p.title+'<i></i><small>'+p.latin+'</small></div>';
function current(el,yes){ if(yes)el.setAttribute('aria-current','true');else el.removeAttribute('aria-current'); }
const isVersus=s=>s==='Encounter'||s==='Gaze';
function route(p,s,m='print'){
  const tail=isVersus(s)?(p===people[0]&&opponent?'/'+opponent.id:''):m==='print'||m==='spin'?'':'/'+m;
  return '#'+p.id+'/'+s+tail;
}
function go(h,replace=false){
  if(replace){history.replaceState(null,'',h);read()}
  else if(location.hash!==h)location.hash=h;
  else read();
}
function openShot(i,j=0,m='print'){
  if(i===1&&!hasFilms){i=j?2:3;j=i===3?1:0}
  go(route(person,groups(person)[i][j][0],m),true)
}
function switchRole(p){
  const list=groups(p)[section];
  return route(p,list[Math.min(view,list.length-1)][0],mode);
}
function move(dir){
  if(home.hidden===false){
    const i=$all('.roll').indexOf(document.activeElement);
    $all('.roll')[i<0?0:radial(i+dir,people.length)].focus();return;
  }
  if(mode==='spin'){seek(cursor+dir*54);return}
  const list=groups(person).filter((_,i)=>hasFilms||i!==1).flat();
  const ix=list.findIndex(([s])=>s===shot);
  const tag=list[radial(ix+dir,list.length)][0];
  go(route(person,tag,artKey(tag)?mode:'print'),true);
}
byId('roster').innerHTML=people.map(p=>`<a href="${route(p,'Key-Art')}" class="roll" style="--anchor:${p.anchor}" aria-label="查看${p.name}的模型">
  <img src="ink/${p.id}-Key-Art.jpg" alt="" decoding="sync"><span class="number">${p.mark}</span>
  <div class="copy">${roleName(p)}<strong>${p.name}</strong><div class="caption">${p.kit}${ico('arrow')}</div></div>
</a>`).join('');
byId('cast').innerHTML=people.map(p=>`<a href="${route(p,'Key-Art')}" aria-label="选择${p.name}"><img alt="" src="ink/${p.id}-Close.jpg">${p.name}</a>`).join('');
byId('rivals').innerHTML=people.slice(1).map((p,i)=>'<button data-rival="'+(i+1)+'">'+p.name+'</button>').join('');
byId('rivals').onclick=e=>{
  const b=e.target.closest('button');
  if(!b)return;
  opponent=people[+b.dataset.rival];
  go(route(person===people[0]?person:opponent,shot),true);
};
byId('sections').innerHTML=episodes.map((s,i)=>`<button data-s="${i}"><small>0${i+1}</small>${s}${ico('arrow')}</button>`).join('');
byId('angles').innerHTML=direction.map((name,i)=>`<button data-f="${i*54}">${name}</button>`).join('');
function read(){
  const key=location.hash;
  if(hashCache===key&&key!=='')return;
  hashCache=key;
  const [id,tag,m]=key.slice(1).split('/');
  const p=people.find(a=>a.id===id);
  if(panel.open)panel.close();
  if(group.open)group.close();
  const resume=mode==='spin'&&playing;
  contacts.clear();zoomState=null;
  if(!home.hidden && p) window.scrollTo(0,0);
  stopFilm();
  setInspection(false);
  const request=++ticket;
  home.hidden=byId('edition').hidden=!!p;
  reader.hidden=byId('cast').hidden=byId('actions').hidden=!p;
  if(!p){ document.title='胧月 · 人物志';mode=null;return }
  const old=person;
  person=p;
  const set=groups(p);
  section=Math.max(0,set.findIndex(g=>g.some(([n])=>n===tag)));
  const items=set[section];
  view=Math.max(0,items.findIndex(([n])=>n===tag));
  shot=items[view][0];
  const spin=section===1;
  if(spin&&!hasFilms){openShot(1,view);return}
  const fromSpin=mode==='spin';
  mode=spin?'spin':(artKey(shot)&&['compare','art'].includes(m)?m:'print');
  frame.dataset.mode=mode;
  document.title=p.name+' · '+episodes[section]+' | 胧月人物志';
  const folder=p.id+'/';
  const versus=isVersus(shot);
  if(versus)opponent=p!==people[0]?p:people.slice(1).find(r=>r.id===m)||people[1];
  const full=versus?opponent.id+'/'+opponent.id+'-'+shot+'.png':folder+p.id+'-'+shot+(spin?'.mp4':'.png');
  byId('rivals').hidden=!versus;
  $all('#rivals button').forEach(b=>b.setAttribute('aria-pressed',String(people[+b.dataset.rival]===opponent)));
  const art='../../Art/Concepts/'+(p.id==='Sakuya'?'Sakuya-02/':'Guardians-02/'+folder)+p.id+'-'+artKey(shot)+'.png';
  byId('identity').innerHTML=roleName(p)+'<h1>'+p.name+'</h1>';
  const text=versus?'朔夜与'+opponent.name+'在雨庭相遇。两套模型沿用原尺寸，切换全景与肩后机位，可比较身形和兵器的距离。':p.notes[section];
  byId('note').textContent=text;
  byId('colophon').textContent=text;
  byId('verso').innerHTML='<b>'+p.name+'</b><i></i>'+p.title+'　·　'+p.latin;
  byId('caption').textContent=versus?'朔夜 · 对阵':section===5?items[view][1]:section===3&&view>0?'全装 · '+items[view][1]:
    section===2?'站姿 · '+items[view][1]:spin?p.name+' · 转台':episodes[section];
  byId('full').href=mode==='art'?art:full;
  byId('modes').hidden=!artKey(shot);
  byId('orbitMode').hidden=byId('transport').hidden=!spin;
  byId('shots').hidden=spin;
  byId('slider').hidden=mode!=='compare';
  $all('#cast a').forEach((el,i)=>{current(el,people[i]===p);el.href=switchRole(people[i])});
  $all('#sections button').forEach((el,i)=>current(el,i===section));
  const tab=byId('sections').querySelector('[aria-current]');
  if(tab&&byId('sections').scrollWidth>byId('sections').clientWidth)byId('sections').scrollLeft=tab.offsetLeft+(tab.offsetWidth-byId('sections').clientWidth)/2;
  $all('#modes button').forEach(el=>el.setAttribute('aria-pressed',String(el.dataset.mode===mode)));
  const bar=byId(spin?'orbitMode':'shots');
  bar.innerHTML=items.length===1?'':items.map(([name,label],i)=>
      (section===3&&i===1?'<i class="break"></i>':'')+'<button data-j="'+i+'">'+label+'</button>').join('');
  bar.querySelectorAll('button').forEach((el,i)=>spin?el.setAttribute('aria-pressed',String(i===view)):current(el,i===view));
  byId('issue').hidden=true;
  pic.hidden=mode==='art'||spin;drawing.hidden=!['art','compare'].includes(mode);
  const windowWidth=referenceView(p,shot);
  movie.hidden=!spin;
  frame.classList.add('busy');
  if(spin){
    if(!fromSpin){cursor=0;playing=!prefersStill}else playing=resume;
    film(full,request);
  }else{
    if(old!==p && mode!=='compare')split.value=500;
    const todo=[];
    if(!pic.hidden)todo.push(still(pic,full,(versus?'朔夜对阵'+opponent.name:p.name)+' · '+items[view][1]));
    if(!drawing.hidden)todo.push(still(drawing,art,p.name+' · '+items[view][1]+'原画'));
    Promise.all(todo).then(()=>{
      const owner=mode==='art'?drawing:pic;
      const portion=mode==='art'&&windowWidth?windowWidth:1;
      loaded(request,owner.naturalWidth*portion,owner.naturalHeight);
    }).catch(()=>failed(request));
  }
}


function still(el,url,alt){
  el.alt=alt;
  if(el.getAttribute('src')!==url)el.src=url;
  if(typeof el.decode==='function')return el.decode();
  if(el.complete&&el.naturalWidth)return Promise.resolve();
  return new Promise((resolve,reject)=>{el.onload=resolve;el.onerror=reject});
}
function failed(request){
  if(request!==ticket)return;
  frame.classList.remove('busy');byId('issue').hidden=false;
}
function loaded(request,w,h){
  if(request!==ticket)return;
  if(!(w>0&&h>0)){failed(request);return}
  pixelWidth=w;pixelHeight=h;scale=1;tx=0;ty=0;
  frame.classList.remove('busy');fit();
}
function fit(){
  if(!pixelWidth||reader.hidden)return;
  const w=frame.clientWidth,h=frame.clientHeight;
  if(!w||!h)return;
  const s=Math.min(w/pixelWidth,h/pixelHeight);
  canvas.style.width=Math.round(pixelWidth*s)+'px';
  canvas.style.height=Math.round(pixelHeight*s)+'px';
  const gap=(h-canvas.clientHeight)/2;
  frame.style.setProperty('--gap',gap+'px');
  frame.classList.toggle('spacious',gap>93);
  place();
}
function place(){
  const maxX=Math.max(0,(canvas.clientWidth*scale-frame.clientWidth)/2);
  const maxY=Math.max(0,(canvas.clientHeight*scale-frame.clientHeight)/2);
  tx=bound(tx,-maxX,maxX);ty=bound(ty,-maxY,maxY);
  byId('surface').style.transform='translate('+tx+'px,'+ty+'px) scale('+scale+')';
  canvas.style.setProperty('--split',Number(split.value)/10+'%');
  const x=((Number(split.value)/1000-.5)*canvas.clientWidth-tx);
  const offset=x/Math.max(1,canvas.clientWidth*scale);
  byId('surface').style.setProperty('--split',bound(.5+offset,0,1)*100+'%');
  byId('factor').textContent=Math.round(scale*100)+'%';
  byId('shrink').disabled=scale<=1;
  byId('grow').disabled=scale>=6;
}
function setInspection(flag){
  inspecting=!!flag;
  reader.classList.toggle('inspecting',inspecting);
  byId('magnifier').hidden=!inspecting;
  byId('expand').innerHTML=ico(inspecting?'close':'inspect');
  byId('expand').title=inspecting?'退出放大':'放大检查';
  byId('expand').setAttribute('aria-label',byId('expand').title);
  scale=1;tx=ty=0;fit();
}
function zoom(want,x=0,y=0){
  if(!inspecting)setInspection(true);
  const next=bound(want,1,6);
  tx=x+(tx-x)*next/scale;ty=y+(ty-y)*next/scale;
  scale=next;place();
}
function offset(e){
  const box=frame.getBoundingClientRect();
  return {x:e.clientX-box.left-box.width/2,y:e.clientY-box.top-box.height/2};
}
function setCursor(raw){
  cursor=radial(raw,FRAMES);
  const a=cursor*360/FRAMES;
  byId('degree').textContent=String(Math.round(a))+'°';
  range.value=cursor;
  range.setAttribute('aria-valuetext',Math.round(a)+' 度，第 '+(cursor+1)+' 帧');
  range.style.setProperty('--done',100*cursor/(FRAMES-1)+'%');
  $all('#angles button').forEach(el=>current(el,Number(el.dataset.f)===cursor));
}
function state(active){
  playing=active;
  play.innerHTML=ico(active?'pause':'play');
  play.setAttribute('aria-label',active?'暂停':'播放');
  play.title=active?'暂停':'播放';
}
function stopFilm(){
  cancelAnimationFrame(raf);
  movie.onloadedmetadata=movie.onloadeddata=movie.onerror=movie.onseeked=null;
  movie.pause();pendingSeek=null;
  if(movie.hasAttribute('src')){movie.removeAttribute('src');movie.load()}
}
function seek(f){
  const i=radial(Math.round(f),FRAMES);
  movie.pause();state(false);setCursor(i);
  const t=(i+.161)/FPS;
  if(movie.readyState<1||movie.seeking)pendingSeek=t;
  else {pendingSeek=null;movie.currentTime=t}
}
function start(){
  const latest=ticket;state(true);
  movie.play().then(()=>{
    if(latest!==ticket||movie.paused)return;
    cancelAnimationFrame(raf);
    function update(){
      if(movie.paused||latest!==ticket)return;
      const next=Math.min(FRAMES-1,Math.floor(movie.currentTime*FPS));
      if(next!==cursor)setCursor(next);
      raf=requestAnimationFrame(update);
    }
    update();
  }).catch(()=>{if(latest===ticket&&movie.paused)state(false)});
}
function toggle(){
  if(movie.paused)start();
  else {movie.pause();state(false);setCursor(Math.floor(movie.currentTime*FPS))}
}
function film(file,request){
  state(playing);setCursor(cursor);
  movie.onerror=()=>{
    if(request===ticket)openShot(view?2:3,view?0:1)
  };
  movie.onloadedmetadata=()=>{
    if(ticket!==request)return;
    movie.currentTime=pendingSeek??(cursor+.161)/FPS;
    pendingSeek=null;
  };
  movie.onseeked=()=>{
    if(pendingSeek!==null){
      const t=pendingSeek;pendingSeek=null;
      if(Math.abs(t-movie.currentTime)>.0001)movie.currentTime=t;
    }
  };
  movie.onloadeddata=()=>{
    if(ticket!==request)return;
    loaded(request,movie.videoWidth,movie.videoHeight);
    if(playing)start();
  };
  movie.setAttribute('aria-label',person.name+' · '+(view===0?'全装':'站姿')+'转台');
  movie.muted=true;movie.preload='auto';movie.src=file;movie.load();
}


const group=byId('groupView'),groupPic=byId('groupPic'),groupFilm=byId('groupFilm');
const groupChoices=$all('#groupView nav button');
const bodyKey='从左至右为朔夜、鸦天狗、赤鬼武者和雷公。四人站在同一地面上，镜头与比例一致。';
const groupFiles=[
  ['Four-Characters.png','左上朔夜，右上赤鬼武者，左下鸦天狗，右下雷公。'],
  ['Four-Faces.png','朔夜的瓷釉、赤鬼的朱漆、鸦天狗的铜喙、雷公的盘角。'],
  ['Scale-Front.png',bodyKey],
  ['Scale-Back.png',bodyKey],
  ['Four-Guards.mp4','四组持械造型同步转动。各画面分别取景，正面、左侧、背面、右侧依次出现。'],
  ['Four-Atelier.mp4','四组站姿同步转动。各画面分别取景，身高差别请看正面和背面。']
];
let lastGroup=0;
function displayGroup(i){
  lastGroup=radial(i,hasFilms?groupFiles.length:4);
  const [src,caption]=groupFiles[lastGroup];
  const spin=src.endsWith('.mp4');
  const el=spin?groupFilm:groupPic;
  groupChoices.forEach((b,i)=>b.setAttribute('aria-pressed',String(i===lastGroup)));
  groupFilm.pause();
  groupPic.hidden=spin;groupFilm.hidden=!spin;
  byId('groupNote').textContent=caption;
  byId('groupOriginal').href=src;
  el.src=src;
  const label='四人同览 · '+groupChoices[lastGroup].innerText;
  if(spin){
    groupFilm.setAttribute('aria-label',label);
    if(!prefersStill)groupFilm.play().catch(()=>{});
  }else groupPic.alt=label;
}
groupChoices.forEach((b,i)=>b.onclick=()=>displayGroup(i));
groupFilm.onerror=()=>{if(group.open&&lastGroup>=4)displayGroup(lastGroup-2)};
// A source checkout ships stills and editable models. The offline edition
// adds the optional rendered films. Keep all stills usable in either copy.
let hasFilms=true;
const guideFilm=document.createElement('video');
guideFilm.preload='metadata';
guideFilm.muted=true;
guideFilm.onerror=()=>{
  hasFilms=false;
  byId('showreel').hidden=true;
  const tagline=document.querySelector('footer .small');
  if(tagline)tagline.textContent='四套造型 · 原画对照';
  $all('#sections button')[1].hidden=true;
  groupChoices.slice(4).forEach(button=>{button.hidden=true});
  if(mode==='spin')openShot(1,view);
  if(group.open&&lastGroup>=4)displayGroup(lastGroup-2);
};
guideFilm.src=byId('showreel').href;
byId('allCast').onclick=()=>{group.showModal();displayGroup(lastGroup)};
byId('groupClose').onclick=()=>group.close();
group.addEventListener('close',()=>{
  groupFilm.pause();
  groupFilm.removeAttribute('src');
  groupFilm.load();
  groupPic.removeAttribute('src');
});
group.addEventListener('click',e=>{
  if(e.target!==group)return;
  const rect=group.getBoundingClientRect();
  if(e.clientX<rect.left||e.clientY<rect.top||e.clientX>rect.right||e.clientY>rect.bottom)group.close();
});
group.addEventListener('keydown',e=>{
  if(e.target===groupFilm||!['ArrowLeft','ArrowRight'].includes(e.key))return;
  e.preventDefault();
  displayGroup(lastGroup+(e.key==='ArrowRight'?1:-1));
  groupChoices[lastGroup].focus();
});
function dialog(title,body){
  byId('panelTitle').textContent=title;
  byId('contents').innerHTML=body;
  panel.showModal();
}
function source(){
  const items=[['雨夜定妆','含全装转台'],['自然站姿','含本体转台'],['兵装陈列','独立展示配件和武器']];
  const prefix='../../Art/Studies/Guardians-02/'+person.id+'/'+person.id+'-';
  dialog(person.name+' · Blender 工程',items.map(([s,t],i)=>
    '<a href="'+prefix+files[i]+'.blend" download><span>'+s+'<small>'+t+'  ·  '+person.id+'-'+files[i]+'.blend</small></span>'+ico('open')+'</a>').join('')+
    '<p>选择文件后用 Blender 5.3.1 打开。Rendering 工作区包含静态成片，按 F12 可重新渲染。两种姿势分别塑形，尚未绑定战斗骨骼。</p>');
}
function shortcuts(){
  dialog('快捷键',[
    ['上一个、下一个角色','↑　↓'],['切换镜头或转台方位','←　→'],['选择分类','1 – 7'],
    ['原画对照','C'],['放大检查','F'],['放大、缩小','＋　－'],['适应窗口','0'],
    ['播放、暂停转台','空格'],['转台逐帧查看','Shift ＋ ←　→'],['返回上一级','Esc']
  ].map(([s,k])=>'<div><span>'+s+'</span><kbd>'+k+'</kbd></div>').join(''));
}
byId('keys').onclick=shortcuts;
$all('.source').forEach(el=>el.onclick=source);
byId('dismiss').onclick=()=>panel.close();
panel.onclick=e=>{if(e.target===panel)panel.close()};
byId('sections').onclick=e=>{
  const b=e.target.closest('button');
  if(b)openShot(+b.dataset.s);
};
for(const id of ['orbitMode','shots']){
  byId(id).onclick=e=>{
    const b=e.target.closest('button');
    if(!b)return;
    const index=+b.dataset.j;
    const tag=groups(person)[section][index][0];
    openShot(section,index,artKey(tag)?mode:'print');
  };
}
byId('modes').onclick=e=>{
  const b=e.target.closest('button');
  if(b)openShot(section,view,b.dataset.mode);
};
byId('angles').onclick=e=>{
  const b=e.target.closest('button');
  if(b)seek(+b.dataset.f);
};
range.oninput=()=>seek(+range.value);
play.onclick=toggle;
split.oninput=place;
byId('expand').onclick=()=>setInspection(!inspecting);
byId('normal').onclick=byId('factor').onclick=()=>zoom(1);
byId('shrink').onclick=()=>zoom(scale/1.34);
byId('grow').onclick=()=>zoom(scale*1.34);


const contacts=new Map();
function midpoint(){
  const [a,b]=[...contacts.values()];
  const dx=a.clientX-b.clientX,dy=a.clientY-b.clientY;
  return {size:Math.max(1,Math.hypot(dx,dy)),...offset({
    clientX:(a.clientX+b.clientX)*.5,clientY:(a.clientY+b.clientY)*.5
  })};
}
function splitAt(e){
  const r=canvas.getBoundingClientRect();
  split.value=bound(Math.round(1000*(e.clientX-r.left)/r.width),0,1000);
  place();
}
function down(e){
  if(e.button!==0||frame.classList.contains('busy')||!byId('issue').hidden)return;
  if(e.target.closest('#magnifier')||(!inspecting&&!e.target.closest('#canvas')))return;
  const {x,y}=offset(e);
  if(contacts.size>1)return;
  contacts.set(e.pointerId,{clientX:e.clientX,clientY:e.clientY});
  canvas.setPointerCapture(e.pointerId);
  if(contacts.size===2){
    const p=midpoint();
    zoomState={kind:'pinch',size:p.size,scale,
      u:(p.x-tx)/(canvas.clientWidth*scale),v:(p.y-ty)/(canvas.clientHeight*scale)};
    if(!inspecting)setInspection(true);
    return;
  }
  const line=(+split.value/1000-.5)*canvas.clientWidth;
  const nearLine=mode==='compare'&&(!inspecting||scale<=1||Math.abs(x-line)<22);
  const kind=nearLine?'split':mode==='spin'&&scale===1?'film':'pan';
  zoomState={kind,x,y,tx,ty,cursor,dragged:false};
  if(kind==='split'&&e.pointerType!=='touch')splitAt(e);
}
function drag(e){
  if(!zoomState||!contacts.has(e.pointerId))return;
  const {x,y}=offset(e),z=zoomState;
  contacts.set(e.pointerId,{clientX:e.clientX,clientY:e.clientY});
  if(z.kind==='pinch'){
    if(contacts.size!==2)return;
    const p=midpoint();
    scale=bound(z.scale*p.size/z.size,1,6);
    tx=p.x-z.u*canvas.clientWidth*scale;
    ty=p.y-z.v*canvas.clientHeight*scale;
    place();
    return;
  }
  const dx=x-z.x,dy=y-z.y;
  if(Math.abs(dx)+Math.abs(dy)>5)z.dragged=true;
  if(z.kind==='split')splitAt(e);
  else if(z.kind==='film'&&z.dragged)seek(z.cursor+dx*FRAMES/canvas.clientWidth);
  else if(inspecting){tx=z.tx+dx;ty=z.ty+dy;place()}
}
function lift(e){
  if(!contacts.has(e.pointerId))return;
  contacts.delete(e.pointerId);
  if(e.type!=='pointerup'||!zoomState){zoomState=null;return}
  const z=zoomState;
  if(z.kind==='pinch'&&contacts.size===1){
    const point=offset([...contacts.values()][0]);
    zoomState={kind:'pan',...point,tx,ty,dragged:true};
    return;
  }
  if(!z.dragged){
    if(z.kind==='split')splitAt(e);
    if(z.kind==='film')toggle();
    else if(z.kind==='pan'){
      if(!inspecting)setInspection(true);
      else zoom(scale>1?1:2.1,z.x,z.y);
    }
  }
  zoomState=null;
}
frame.addEventListener('pointerdown',down);
canvas.addEventListener('pointermove',drag);
for(const name of ['pointercancel','pointerup','lostpointercapture'])canvas.addEventListener(name,lift);
frame.addEventListener('wheel',e=>{
  if(!inspecting)return;
  e.preventDefault();
  const p=offset(e);
  zoom(scale*Math.exp(-bound(e.deltaY,-133,133)*.0031),p.x,p.y);
},{passive:false});
window.addEventListener('keydown',e=>{
  if(e.altKey||e.metaKey||e.ctrlKey||panel.open||group.open)return;
  const key=e.key,dir=key==='ArrowRight'||key==='ArrowDown'?1:-1;
  if(!home.hidden){
    if(key.startsWith('Arrow')){e.preventDefault();move(dir)}
    if(/^[1-4]$/.test(key))go(route(people[+key-1],'Key-Art'));
    return;
  }
  if(key==='Escape'){
    if(inspecting)setInspection(false);
    else if(['art','compare'].includes(mode))openShot(section,view);
    else go('#home');
    return;
  }
  if(key==='?'||key==='h'){shortcuts();return}
  if(key===' '&&mode==='spin'){
    e.preventDefault();toggle();return;
  }
  if(['ArrowLeft','ArrowRight'].includes(key)){
    if(e.target===split&&!e.shiftKey)return;
    e.preventDefault();
    if((e.shiftKey||e.target===range)&&mode==='spin')seek(cursor+dir);
    else move(dir);
    return;
  }
  if(['ArrowUp','ArrowDown'].includes(key)){
    e.preventDefault();
    go(switchRole(people[radial(people.indexOf(person)+dir,people.length)]),true);
    return;
  }
  if(/^[1-7]$/.test(key))openShot(+key-1);
  if(key.toLowerCase()==='f')setInspection(!inspecting);
  if(key.toLowerCase()==='c'&&artKey(shot))openShot(section,view,mode==='compare'?'print':'compare');
  if(key==='='||key==='+')zoom(scale*1.3);
  if(key==='-')zoom(scale/1.3);
  if(key==='0'&&inspecting)zoom(1);
});
document.addEventListener('visibilitychange',()=>{
  if(document.hidden&&mode==='spin'&&playing){movie.pause();state(false)}
});
window.addEventListener('hashchange',read);
new ResizeObserver(fit).observe(frame);
read();
})();
