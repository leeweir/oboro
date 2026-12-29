// Keep the two UE launchers visually identical while letting Epic own the
// browser compatibility check, asset progress, user activation and error cards.
import {copyFileSync, mkdirSync, readFileSync, writeFileSync} from 'node:fs'
import {bindFullscreen} from '../stream/client/fullscreen.js'
import {resolve} from 'node:path'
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
const arrival=read('tools/webgpu/arrival.js')
  .replace('/*fullscreen*/null',()=>bindFullscreen.toString())
  .replace('/*scene*/null',()=>JSON.stringify('<style>'+css+'</style>'+body))
writeFileSync(resolve(dest,'arrival.js'),arrival)
for (const [from,file] of [
  ['Showcase/Blender/Oboro-0042.jpg','overture.jpg'],
  ['web/brush.woff2','brush.woff2'],
  ['web/OFL.txt','OFL.txt']
])copyFileSync(from,resolve(dest,file))
