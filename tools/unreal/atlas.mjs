// Build texture glyphs so the packaged game needs no operating-system font or HTML UI.
import {chromium} from 'playwright-core'
import {writeFileSync,mkdirSync,readFileSync} from 'node:fs'
import {createServer} from 'node:http'
import {resolve,extname} from 'node:path'
const types={'.html':'text/html; charset=utf-8','.js':'text/javascript; charset=utf-8','.css':'text/css; charset=utf-8','.woff2':'font/woff2'}
const server=createServer((req,res)=>{
 const file=resolve('.'+new URL(req.url,'http://127.0.0.1').pathname)
 if(!file.startsWith(resolve('.'))||!['/tools/unreal/painter.html','/web/'].some(prefix=>file===resolve('.'+prefix)||file.startsWith(resolve('.'+prefix)+'/'))){res.writeHead(404).end();return}
 try{const body=readFileSync(file);res.writeHead(200,{'Content-Type':types[extname(file)]||'application/octet-stream'}).end(body)}catch{res.writeHead(404).end()}
})
await new Promise(done=>server.listen(0,'127.0.0.1',done))
const browser=await chromium.launch({headless:true,executablePath:process.env.CHROME||'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'})
try{
 const page=await browser.newPage({viewport:{width:2048,height:2048},deviceScaleFactor:1})
 await page.goto('http://127.0.0.1:'+server.address().port+'/tools/unreal/painter.html')
 const tiles=await page.evaluate(async()=>{
  const {makeHUD}=await import('/web/hud.js')
  const hud=makeHUD()
  const ref=s=>document.querySelector('#hud '+s).outerHTML
  const result=[]
  const requests=[]
  function rect(key,w,height,markup){requests.push({key,w,height,markup})}
  function pack(){
    // First-fit decreasing height keeps the complete controller, touch and
    // cinematic vocabulary on one 2048² atlas, including the new chapter.
    let bottom=4
    const shelves=[]
    for(const {key,w,height,markup} of requests.sort((a,b)=>b.height-a.height||b.w-a.w)){
      let row=shelves.filter(r=>r.x+w<=2043).sort((a,b)=>b.x-a.x)[0]
      if(!row){
        if(bottom+height>2044)throw Error(key+' exceeds atlas at '+bottom)
        row={x:5,y:bottom};shelves.push(row);bottom+=height+5
      }
      const {x,y}=row
      const tile=document.createElement('div')
      tile.className='tile';tile.style='left:'+x+'px;top:'+y+'px;width:'+w+'px;height:'+height+'px'
      tile.innerHTML=markup
      document.querySelector('#page').appendChild(tile)
      result.push([key,x,y,w,height]);row.x+=w+6
    }
  }
  rect('Brand',288,372,ref('#overture'))
  rect('BloodMoon',278,375,ref('#redmoon'))
  rect('MirrorTitle',278,375,ref('#redmoon').replace('血月','镜界').replace('修罗','水月').replace('id="redmoon"','id="redmoon" style="color:#bcffff"'))
  rect('FinalBlow',324,363,ref('#finale'))
  rect('Help',642,257,ref('.manual'))
  rect('Advice',725,112,ref('#tip'))
  rect('Mask',136,136,ref('.crest'))
  for(const key of ['attack','guard','dash','art','draw']){
    rect('Skill_'+key,184,224,'<div class="keys">'+ref('#'+key)+'</div>')
  }
  for(const key of ['pause','full','audio','camera'])rect('Option_'+key,92,92,'<div class="utils">'+ref('#'+key)+'</div>')
  hud.sound(false);rect('Option_off',92,92,'<div class="utils">'+ref('#audio')+'</div>')
  rect('Chapter',399,153,ref('.chapter'))
  rect('CrimsonChapter',414,153,ref('.chapter').replace('壹','贰').replace('月影神社','血月修罗').replace('击败赤鬼武者','精准弹反 · 斩断修罗臂'))
  rect('MirrorChapter',414,153,ref('.chapter').replace('壹','叁').replace('月影神社','水月镜界').replace('击败赤鬼武者','横移避影 · 破除封印'))
  rect('Unsealed',414,153,ref('.chapter').replace('壹','叁').replace('月影神社','水月镜界').replace('击败赤鬼武者','封印已破 · 击败赤鬼'))
  rect('Hint',552,81,ref('.hint'))
  rect('Skip',155,58,ref('#skip'))
  function text(key,value,font,w,ht,brush=false,color='#fff4db'){
    let face=brush?'var(--brush)':"'Songti SC',serif"
    rect(key,w,ht,'<div style="color:'+color+';font:'+(brush?'':'bold ')+font+'px/1.22 '+face+';letter-spacing:3px;white-space:pre">'+value+'</div>')
  }
  const gold='#f4cb86'
  text('PhotoHelp','留影    拖动环绕    滚轮缩放    1 / 2 / 3 切换    H 隐藏    C 返回',31,1212,64)
  text('PhotoBack','返回战斗',32,214,64,false,gold)
  text('PhotoFocus','切换焦点',32,214,64,false,gold)
  for(const [key,label] of Object.entries({Game:'胧月',Win:'胜利',Lose:'败北',Parry:'完美弹反',Counter:'反击',Dodge:'一闪',Art:'月影斩',Broken:'破势'})){
    const title=['Game','Win','Lose'].includes(key)
    text(key,label,title?115:69,title?282:320,title?151:103,true,title?'#fff4db':gold)
  }
  for(const [key,label] of Object.entries({Hero:'朔夜',Boss:'赤鬼武者',Phase:'赤鬼武者 · 修罗',Stage:'月 影 神 社',Paused:'战 斗 暂 停',Retry:'重新挑战',Continue:'继续战斗',Guard:'御    K 弹反',Peril:'危    空格 闪避',Combo:'连击',Time:'用时',Seconds:'秒',Record:'最高连击',Evade:'危   闪避',Block:'御   弹反'})){
    text(key,label,34,Math.max(130,label.length*38+34),62,false,['Paused','Time','Record','Perfect','Stage','Combo'].includes(key)?gold:'#ffefd0')
  }
  text('PracticeOff','练习模式',34,186,62,false,'#ffefd0')
  text('PracticeOn','退出练习',34,186,62,false,'#ffefd0')
  text('PracticeBadge','练习 · 不死 · 满精力',26,430,54,false,'#9ee9ff')
  for(const [key,label] of Object.entries({DrillFree:'自由演练',DrillPassive:'静观其招',DrillSlow:'慢招拆解',DrillParry:'只守不攻'}))
    text(key,label,30,170,54,false,'#ffefd0')
  for(const [key,label] of Object.entries({PracticePassive:'练习 · 观招 · 敌不还手',PracticeSlow:'练习 · 慢招 · 半速',PracticeParry:'练习 · 守招 · 敌不伤'}))
    text(key,label,24,428,48,false,'#9ee9ff')
  for(let i=0;i<=12;i++)rect('Digit'+i,55,82,'<span style="font:bold 59px/1 Georgia;color:#ffecd0">'+('0123456789./-')[i]+'</span>')
  // A thumb-sized touch deck. Its icons have no keyboard legends.
  for(const key of ['attack','guard','dash','art','draw']){
    rect('Touch_'+key,176,184,'<div class="keys touch">'+ref('#'+key)+'</div>')
  }
  const ring='<circle cx="112" cy="112" r="91" fill="#041127" fill-opacity=".39" stroke="#ffedc9" stroke-opacity=".74" stroke-width="2"/><circle cx="112" cy="112" r="85" fill="none" stroke="#ddbf81" stroke-width="1.2" stroke-opacity=".64"/><circle cx="112" cy="112" r="59" fill="none" stroke="#ffedc9" stroke-opacity=".43" stroke-dasharray="2 11" stroke-width="3"/>'
  const pointers=[0,90,180,270].map(a=>'<path transform="rotate('+a+' 112 112)" d="M98 24 L112 9 126 24 112 19Z" fill="#f5d8a4" fill-opacity=".87"/>').join('')
  rect('Touch_ring',224,224,'<svg width="224" height="224" viewBox="0 0 224 224">'+ring+pointers+'</svg>')
  rect('Touch_grip',112,112,'<svg width="112" height="112" viewBox="0 0 112 112"><circle cx="56" cy="56" r="48" fill="#0a1220" fill-opacity=".87" stroke="#e8c788" stroke-width="2"/><circle cx="56" cy="56" r="41" fill="none" stroke="#e8c788" stroke-width="1"/><path d="M56 20 60 49 78 34 63 52 92 56 63 60 78 78 60 63 56 92 52 63 34 78 49 60 20 56 49 52 34 34 52 49Z" fill="#fff0c4"/></svg>')
  text('Touch_help','左侧摇杆移动    按住斩击连招\n见金光弹反    遇「危」闪避',33,640,138,false,'#ffefd0')
  text('Touch_start','按住斩击连招    轻触月影斩唤灵',27,552,69,false,'#ffefd0')
  text('PhotoSave','保存照片',32,214,64,false,gold)
  text('PhotoHide','隐藏界面',32,214,64,false,gold)
  rect('Unscathed',144,186,'<div class="unscathed">无<br>伤</div>')
  text('TryEvade','红色「危」无法格挡，向侧面闪避',29,610,54,false,'#ffddae')
  text('TryParry','等刀光贴近，再按下弹反',29,596,54,false,'#ffddae')
  for(const [key,label] of Object.entries({Parries:'弹反',Evades:'一闪',HitsTaken:'受击'}))
    text(key,label,34,126,62,false,gold)
  const frost='#d3ffff'
  for(const [key,value] of Object.entries({Sever:'断臂',Step:'见切',Flank:'背袭',Fade:'避影'}))
    text(key,value,75,206,111,true,key==='Fade'?frost:gold)
  text('Sentence','天诛',113,286,162,true)
  text('FinalKey','松开后再按 J 斩击',30,369,60)
  text('FinalTouch','轻点斩击',30,224,60)
  text('FinalPad','按 X 斩击',30,241,60)
  text('Shadow','赤鬼武者 · 镜界',34,388,64,false,frost)
  text('StrikeThrust','突   W + 空格  见切',30,376,62)
  text('TouchThrust','前进 + 闪避  见切',29,338,60)
  text('Escape','A / D    横移避影',32,347,60,false,frost)
  text('TouchEscape','横移避影',32,202,60,false,frost)
  text('Execute','破势 · 再按 J 处决',31,358,60)
  text('TouchExecute','破势 · 轻点斩击',30,323,60)
  text('Hold','居合 · 蓄力',31,237,61)
  text('Release','松开出刀',32,216,61,false,frost)
  text('Assist','灵狐牵制 · 绕侧追击',30,407,60,false,frost)
  text('TryEcho','先避真身，再横移离开水中刀路',29,552,54,false,frost)
  for(const [key,label] of Object.entries({
    Yokai:'百鬼夜行',Tengu:'鸦天狗',Yuki:'雪女',Raijin:'雷公',GaleName:'风葬',IceName:'霜华',StormName:'万钧',
    Pilgrim:'行旅',Asura:'修罗',Abyss:'无间',Daily:'每日试炼',Replay:'回放',
    GaleTip:'横移离开刀路',IceTip:'横移避开冰阵',StormTip:'迎雷向前闪避',NightSelect:'选敌 1–4    难度 Tab'
  }))text(key,label,32,label.length*36+18,53,false,key.endsWith('Tip')?frost:'#fff0ce')
  rect('Maple',168,168,'<svg viewBox="0 0 160 160" width="158" height="158"><defs><linearGradient id="vein" x1=".05" y1=".9" x2=".63" y2=".12"><stop stop-color="#74050a"/><stop offset=".64" stop-color="#d61512"/><stop offset="1" stop-color="#ff5632"/></linearGradient></defs><path fill="url(#vein)" d="M78 114 46 123 23 129 39 112 22 110 33 103 7 86 34 87 29 78 56 87 29 52 35 53 20 19 54 47 57 41 71 74 67 41 74 46 80 3 92 41 98 35 92 75 108 42 112 48 142 22 127 54 134 52 106 87 137 74 129 87 157 81 133 108 143 109 118 115 133 131 85 114 93 154 89 154Z"/><path fill="none" stroke="#800815" opacity=".72" stroke-width="2.5" d="M81 110 80 26M81 110 43 52M81 110 121 54M81 110 29 93M81 110 133 92"/></svg>')
  hud.controller(true)
  for(const key of ['attack','guard','dash','art','draw'])
    rect('Pad_'+key,184,224,'<div class="keys">'+ref('#'+key)+'</div>')
  hud.controller(false)
  text('PadEscape','左摇杆横移避影',30,304,60,false,frost)
  text('PadExecute','破势 · 再按 X 处决',31,358,60)
  text('PadGuard','御   LB  弹反',31,258,60)
  text('PadDodge','危   A   闪避',31,258,60)
  text('PadThrust','前进 + A  见切',31,301,60)
  text('PadHelp','左摇杆移动       X 连斩       LB 弹反\nA 闪避       按住 RB 居合       Y 月影斩',29,662,127,false,'#ffefd0')
  pack()
  await document.fonts.ready
  return result
 })
 await page.waitForTimeout(250)
 mkdirSync('Art/UI',{recursive:true})
 console.log('Atlas',tiles.length,'cells, last at',tiles.at(-1))
 await page.screenshot({path:'Art/UI/Hud.png',omitBackground:true})
 const code=['#pragma once','// Generated from the browser HUD by tools/unreal/atlas.mjs.','struct FOboroGlyph { float X,Y,W,H; };','namespace OboroUI','{',...tiles.map(([name,...coords])=>'inline constexpr FOboroGlyph '+name+'{'+coords.join(',')+'};'),'}','']
 writeFileSync('Source/Oboro/OboroGlyphs.h',code.join('\n'))
}finally{await browser.close();server.closeAllConnections?.();server.close()}
