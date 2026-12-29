// Package the standalone WebGL client. Inline assets so an offline file: navigation works.
import {build} from 'vite'
import {mkdirSync,writeFileSync,readFileSync} from 'node:fs'
const result=await build({
  configFile:false,base:'./',publicDir:false,logLevel:'error',
  build:{target:'es2022',write:false,minify:'esbuild',assetsInlineLimit:64*1024*1024,modulePreload:false,
    cssCodeSplit:false,rollupOptions:{output:{inlineDynamicImports:true}}}
})
const take=ext=>{
  const files=result.output.filter(x=>x.fileName.endsWith(ext))
  if(files.length!==1)throw Error('Expected one '+ext)
  return files[0].code||files[0].source
}
let html=take('.html')
const js=take('.js'),css=take('.css')
if(result.output.length!==3)throw Error('External file in offline package '+result.output.map(f=>f.fileName))
const notices=['CREDITS.md','node_modules/three/LICENSE','web/OFL.txt'].map(p=>readFileSync(p,'utf8')).join('\n\n')
html=html.replace(/<script\b[^>]*><\/script>/,'')
  .replace(/<link rel="stylesheet"[^>]+>/,()=>'<style>'+css+'</style>')
  .replace('</body>',()=>'<script type="text/plain" id="licenses">'+notices+'</script><script type="module">'+js.replaceAll(/<\/script/gi,'<\\/script')+'</script></body>')
if(!html.includes('data:application/wasm')||html.includes('./assets/')||html.includes('window.shot'))throw Error('Unexpected live dependency')
mkdirSync('Showcase',{recursive:true})
writeFileSync('Showcase/胧月-离线预览.html',html)
console.log('Standalone build',Buffer.byteLength(html),'bytes')
