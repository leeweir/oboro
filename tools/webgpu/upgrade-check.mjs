import {chromium} from "playwright-core"
import {createServer} from "node:http"
import {readFile} from "node:fs/promises"
import {extname,resolve,sep} from "node:path"
import {once} from "node:events"
import assert from "node:assert/strict"
// Load the old release first, then serve the replacement to the same profile.
// Preserve stock cache headers and verify that a reload sees the new HUD bridge.
const [before,after]=process.argv.slice(2)
if(!before||!after)throw Error('usage: node tools/webgpu/upgrade-check.mjs previous/oboro current/oboro')
let dir=resolve(before)
const previous=JSON.parse(await readFile(resolve(dir,'wasm-cache.json'),'utf8'))
const incoming=JSON.parse(await readFile(resolve(after,'wasm-cache.json'),'utf8'))
const currentWasm=incoming.find(a=>a.url.endsWith('.wasm'))
const expected=previous.find(a=>a.url===currentWasm.url)
assert(currentWasm?.parts?.length&&expected?.parts?.length)

const hit=[], errors=[],requests=[]
const server=createServer(async(req,res)=>{
    try{
        const p=new URL(req.url,'http://127.0.0.1').pathname
        if(!p.startsWith('/oboro/'))throw Error()
        const name=p.slice(7)||'index.html'
        const file=resolve(dir,name)
        if(!file.startsWith(dir+sep))throw Error()
        const b=await readFile(file)
        const type={'.html':'text/html; charset=utf-8','.js':'application/javascript','.json':'application/json','.jpg':'image/jpeg','.woff2':'font/woff2'}[extname(name)]||'application/octet-stream'
        if(name.startsWith('pack/'))hit.push(name)
        if(/(\.js|index\.html|wasm-cache\.json)$/.test(file))requests.push(name)
        res.writeHead(200,{'Content-Type':type,'Content-Length':b.length,'Cache-Control':'max-age=600'}).end(b)
    }catch{res.writeHead(404).end()}
})
server.listen(0,'127.0.0.1')
await once(server,'listening')
let b
try{
    b=await chromium.launch({executablePath:process.env.CHROME||'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:true,args:['--use-angle=metal']})
    const page=await b.newPage({viewport:{width:1240,height:730}})
    page.on('pageerror',e=>errors.push(e.message))
    page.on('console',m=>{if(/MISMATCH|UE_RUN ERROR|UE_RUN READY|PAGE COVER failed/.test(m.text())) console.log(m.text().slice(0,179))})
    await page.addInitScript(()=>{window.events=[]
        window.shots=[]
        addEventListener('oboro-save',e=>shots.push(e.detail))
        addEventListener('oboro-duel',e=>events.push(e.detail))})
    const url='http://127.0.0.1:'+server.address().port+'/oboro/?tier=deferred'
    for(const phase of ['first','upgrade']){
        hit.length=0
        requests.length=0
        if(phase==='first')await page.goto(url,{waitUntil:'domcontentloaded'})
        else {
            dir=resolve(after)
            await page.reload({waitUntil:'domcontentloaded'})
        }
        await page.waitForFunction(()=>['click','failed','ended'].includes(document.body.dataset.cover),null,{timeout:55000})
        const state=await page.evaluate(()=>[document.body.dataset.cover,!!document.getElementById('oboro-analytics'),crossOriginIsolated,document.getElementById('error-text').textContent.slice(0,136)])
        console.log(phase,state,hit.length,'chunks',requests.filter(s=>s.includes('Shipping')||s==='index.html'))
        assert.equal(state[0],'click')
        assert.equal(state[1],true)
        assert.equal(state[2],true)
        await page.mouse.click(290,480)
        await page.waitForTimeout(1954)
        await page.keyboard.press('q',{delay:140})
        await page.waitForTimeout(930)
        const signals=await page.evaluate(()=>window.events)
        console.log('signals',signals)
        assert.deepEqual(signals,['start'])
        if(phase==='upgrade'){
            assert(!hit.some(path=>!incoming.some(asset=>asset.parts?.some(p=>p.url===path))))
            if(expected.sha1!==currentWasm.sha1)assert(hit.some(path=>currentWasm.parts.some(p=>p.url===path)))
            await page.keyboard.press('c',{delay:85})
            await page.waitForFunction(()=>document.body.dataset.photo==='1',null,{timeout:2600})
            const download=page.waitForEvent('download',{timeout:6000})
            await page.keyboard.press('v',{delay:90})
            await download
            await page.waitForFunction(()=>!document.body.dataset.postcard)
            const shots=await page.evaluate(()=>window.shots)
            assert.deepEqual(shots,[1],'new UE photo protocol not active after upgrade')
        }
    }
    assert.deepEqual(errors,[])
    console.log('PASS: cold launch then upgrade on same cache and service worker')
}finally{await b?.close();server.close();server.closeAllConnections()}
