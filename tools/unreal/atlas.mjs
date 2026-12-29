// Build texture glyphs so the packaged game needs no operating-system font or HTML UI.
import {chromium} from 'playwright-core'
import {writeFileSync,mkdirSync} from 'node:fs'
const browser=await chromium.launch({headless:true,executablePath:process.env.CHROME||'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'})
try{
 const page=await browser.newPage({viewport:{width:2048,height:2048},deviceScaleFactor:1})
 await page.goto((process.env.GAME_URL||'http://127.0.0.1:5173/')+'tools/unreal/painter.html')
 const tiles=await page.evaluate(async()=>{
  const {makeHUD}=await import('/web/hud.js')
  const hud=makeHUD()
  const ref=s=>document.querySelector('#hud '+s).outerHTML
  const result=[]
  let x=5,y=4,h=0
  function rect(key,w,height,markup){
    if(x+w>2043){x=5;y+=h+8;h=0}
    if(y+height>2048)throw Error(key+' exceeds atlas height at '+y)
    const tile=document.createElement('div')
    tile.className='tile';tile.style='left:'+x+'px;top:'+y+'px;width:'+w+'px;height:'+height+'px'
    tile.innerHTML=markup
    document.querySelector('#page').appendChild(tile)
    result.push([key,x,y,w,height]);x+=w+8;h=Math.max(h,height)
  }
  rect('Brand',288,372,ref('#overture'))
  rect('BloodMoon',278,375,ref('#redmoon'))
  rect('FinalBlow',324,363,ref('#finale'))
  rect('Help',642,257,ref('.manual'))
  rect('Advice',725,112,ref('#tip'))
  rect('Mask',136,136,ref('.crest'))
  for(const key of ['attack','guard','dash','art']){
    rect('Skill_'+key,184,224,'<div class="keys">'+ref('#'+key)+'</div>')
  }
  for(const key of ['pause','full','audio','camera'])rect('Option_'+key,92,92,'<div class="utils">'+ref('#'+key)+'</div>')
  hud.sound(false);rect('Option_off',92,92,'<div class="utils">'+ref('#audio')+'</div>')
  rect('Chapter',399,153,ref('.chapter'))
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
  for(const [key,label] of Object.entries({Hero:'朔夜',Boss:'赤鬼武者',Phase:'赤鬼武者 · 修罗',Stage:'月 影 神 社',Paused:'战 斗 暂 停',Retry:'重新挑战',Continue:'继续战斗',Guard:'御    K 弹反',Peril:'危    空格 闪避',Combo:'连击',Time:'用时',Seconds:'秒',Record:'最高连击',Perfect:'完美弹反',Times:'次',Evade:'危   闪避',Block:'御   弹反'})){
    text(key,label,34,Math.max(130,label.length*38+34),62,false,['Paused','Time','Record','Perfect','Stage','Combo'].includes(key)?gold:'#ffefd0')
  }
  for(let i=0;i<=12;i++)rect('Digit'+i,55,82,'<span style="font:bold 59px/1 Georgia;color:#ffecd0">'+('0123456789./-')[i]+'</span>')
  // A thumb-sized touch deck. Its icons have no keyboard legends.
  for(const key of ['attack','guard','dash','art']){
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
  await document.fonts.ready
  return result
 })
 await page.waitForTimeout(250)
 mkdirSync('Art/UI',{recursive:true})
 console.log('Atlas',tiles.length,'cells, last at',tiles.at(-1))
 await page.screenshot({path:'Art/UI/Hud.png',omitBackground:true})
 const code=['#pragma once','// Generated from the browser HUD by tools/unreal/atlas.mjs.','struct FOboroGlyph { float X,Y,W,H; };','namespace OboroUI','{',...tiles.map(([name,...coords])=>'inline constexpr FOboroGlyph '+name+'{'+coords.join(',')+'};'),'}','']
 writeFileSync('Source/Oboro/OboroGlyphs.h',code.join('\n'))
}finally{await browser.close()}
