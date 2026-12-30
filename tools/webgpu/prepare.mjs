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
// UE has the Frostbride rig. Keep the original lightweight model paired
// with its own portrait and plate in the Three.js build.
const portraits=['Akaki','Tengu','Frost','Raijin'].map(k=>'data:image/jpeg;base64,'+readFileSync('Art/UI/Trials/'+k+'.jpg').toString('base64'))
const cuts=JSON.parse(read('Art/UI/Trials/angles.json'))
const studies=['Akaki','Tengu','Yuki','Raijin','Sakuya'].map(name=>{
  const file=name+'-views.jpg'
  if(name==='Yuki'){
    // Three equal 896 px columns from the approved Blender turntable.
    copyFileSync('Art/UI/Trials/Frost-views.jpg',resolve(dest,file))
    return {file:'./shell/'+file,cuts:[0,1/3,2/3,1],equipment:'金缮残面　·　冰轮　·　双扇'}
  }
  copyFileSync('Showcase/V3/'+file,resolve(dest,file))
  if(cuts[name]?.length!==4)throw Error('Missing study dimensions for '+name)
  return {file:'./shell/'+file,cuts:cuts[name]}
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
  ['Showcase/Blender/Oboro-0042.jpg','overture.jpg'],
  ['web/brush.woff2','brush.woff2'],
  ['web/OFL.txt','OFL.txt']
])copyFileSync(from,resolve(dest,file))
