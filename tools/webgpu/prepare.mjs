// Keep the two UE launchers visually identical while letting Epic own the
// browser compatibility check, asset progress, user activation and error cards.
import {copyFileSync, mkdirSync, readFileSync, writeFileSync} from 'node:fs'
import {bindFullscreen} from '../stream/client/fullscreen.js'
import {resolve} from 'node:path'
import {records} from '../../web/trials/record.js'
import {openBook} from '../../web/trials/book.js'
import {trialHub} from '../../web/trials/hub.js'
const dest=resolve('Build/Wasm/Template/shell')
mkdirSync(dest,{recursive:true})
const read=file=>readFileSync(file,'utf8')
const template=read('tools/stream/client/index.html')
const body=template.slice(template.indexOf('<div id="arrival">'),template.indexOf('<div id="flash"'))
  .replace('id="enter"','id="enter" tabindex="-1"')
const css=read('tools/stream/client/scene.css')
  .replaceAll('/overture.jpg','./shell/overture.jpg')
  .replaceAll('/brush.woff2','./shell/brush.woff2')
  .replace('body,html{',':host{')
// Use the combatants present in the UE build. The small WebGL client
// still reads its own matching plates from Showcase/V3.
const trialArt='Art/UI/Trials/'
const portrait=name=>trialArt+(name==='Frost'?'':'Guardians/')+name+'.jpg'
const portraits=['Akaki','Tengu','Frost','Raijin'].map(name=>
  'data:image/jpeg;base64,'+readFileSync(portrait(name)).toString('base64'))
const studies=['Akaki','Tengu','Yuki','Raijin','Sakuya'].map(name=>{
  const file=name+'-views.jpg'
  const equipment={
    Akaki:'赤鬼面　·　大太刀　·　四臂修罗轮',
    Tengu:'乌金面　·　四翼　·　薙刀与羽扇',
    Yuki:'金缮残面　·　冰轮　·　双扇',
    Raijin:'羊角　·　七曜雷鼓　·　双金刚杵',
    Sakuya:'白狐面　·　竹笠　·　月鹤羽织'
  }
  copyFileSync(trialArt+(name==='Yuki'?'Frost-views.jpg':'Guardians/'+file),resolve(dest,file))
  return {file:'./shell/'+file,cuts:[0,1/3,2/3,1],equipment:equipment[name]}
})
const arrival=read('tools/webgpu/arrival.js')
  .replace('/*records*/null',()=>records.toString())
  .replace('/*book*/null',()=>openBook.toString())
  .replace('/*hub*/null',()=>trialHub.toString())
  .replace('/*art*/null',()=>JSON.stringify(portraits))
  .replace('/*studies*/null',()=>JSON.stringify(studies))
  .replace('/*style*/null',()=>JSON.stringify(read('web/trials/hub.css')))
  .replace('/*fullscreen*/null',()=>bindFullscreen.toString())
  .replace('/*scene*/null',()=>JSON.stringify('<style>'+css+'</style>'+body))
writeFileSync(resolve(dest,'arrival.js'),arrival)
for (const [from,file] of [
  [trialArt+'Guardians/Overture.jpg','overture.jpg'],
  ['web/brush.woff2','brush.woff2'],
  ['web/OFL.txt','OFL.txt']
])copyFileSync(from,resolve(dest,file))
