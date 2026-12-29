// Exercise the GitHub Pages build over an ephemeral, headerless local host.
// Simulate one corrupt CDN response and one unavailable chunk, then revisit
// at the same quality without HTTP caching. The second visit should only need the engine's own cache.
import assert from 'node:assert/strict'
import { createServer } from 'node:http'
import { readFile, realpath } from 'node:fs/promises'
import { extname, resolve, sep } from 'node:path'
import { once } from 'node:events'
import { chromium } from 'playwright-core'

const dir=await realpath(process.argv[2]||'.tools/pages-build/oboro')
const files=JSON.parse(await readFile(resolve(dir,'wasm-cache.json'),'utf8'))
const wasm=files.find(file=>file.url.endsWith('.wasm'))
const scope='/oboro/'
const tier=process.env.TIER||'deferred'
assert(['forward','deferred'].includes(tier))
const retries=new Map([[wasm.parts[0].url,'503'],[wasm.parts[2].url,'corrupt']])
const hits=new Map()
const mime={'.html':'text/html; charset=utf-8','.css':'text/css','.js':'application/javascript',
    '.json':'application/json','.jpg':'image/jpeg','.png':'image/png','.woff2':'font/woff2','.txt':'text/plain'}
const http=createServer(async(req,res)=>{
    try {
        const path=new URL(req.url,'http://127.0.0.1/').pathname
        if(!path.startsWith(scope))throw Error('Out of scope')
        const name=path.slice(scope.length)||'index.html'
        const local=await realpath(resolve(dir,name))
        if(!local.startsWith(dir+sep))throw Error('Out of scope')
        const bytes=await readFile(local)
        res.setHeader('Cache-Control','no-store')
        if(name.startsWith('pack/')&&name.endsWith('.bin')){
            const attempts=1+(hits.get(name)||0)
            hits.set(name,attempts)
            if(attempts===1&&retries.get(name)==='503'){
                res.writeHead(503).end()
                return
            }
            if(attempts===1&&retries.get(name)==='corrupt')bytes[bytes.length-1]^=1
        }
        res.writeHead(200,{'Content-Type':mime[extname(name)]||'application/octet-stream','Content-Length':bytes.length})
        res.end(bytes)
    }catch{
        res.writeHead(404).end()
    }
})
http.listen(0,'127.0.0.1')
await once(http,'listening')
const origin='http://127.0.0.1:'+http.address().port
const url=origin+scope
let browser
const stats=()=>files.filter(e=>e.parts).map(e=>[e.url.split('/').pop().slice(0,29),e.parts.filter(p=>hits.has(p.url)).length,e.parts.reduce((n,p)=>n+(hits.get(p.url)||0),0)])
const count=()=>[...hits.values()].reduce((n,x)=>n+x,0)
try{
    browser=await chromium.launch({executablePath:process.env.CHROME||'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
        headless:true,args:['--use-angle=metal']})
    const page=await browser.newPage({viewport:{width:1280,height:800}})
    let reloads=0
    const errors=[]
    page.on('pageerror',e=>errors.push(e.message))
    page.on('console',m=>{
        const msg=m.text()
        if(msg.includes('PAGE ISOLATION reload'))++reloads
        if(/WebGPU tier:|SW (?:STORED|FAILED|BROKEN) .*\.(?:wasm|pak|ucas|ushaderbytecode) |SW .*error/i.test(msg))console.log(msg.slice(0,170))
    })
    async function visit(){
        const began=performance.now(),start=count()
        await page.goto(url+'?tier='+tier,{waitUntil:'domcontentloaded'})
        await page.waitForFunction(()=>['click','failed','ended'].includes(document.body.dataset.cover),null,{timeout:70000})
        const result=await page.evaluate(async()=>({
            cover:document.body.dataset.cover,isolated:crossOriginIsolated,
            worker:(await navigator.serviceWorker.getRegistration())?.scope,
            outside:!!(await navigator.serviceWorker.getRegistration('/')),
            error:document.getElementById('error-text')?.innerText?.slice(0,200)
        }))
        console.log(stats()); console.log({...result,ms:Math.round(performance.now()-began),navigationsForIsolation:reloads,packRequests:count()-start})
        assert.equal(result.worker,url)
        assert.equal(result.outside,false)
        assert.equal(result.isolated,true)
        assert.equal(result.cover,'click')
        await page.mouse.click(333,550)
        await page.waitForFunction(()=>document.body.dataset.cover==='lifted',null,{timeout:10000})
        await page.waitForTimeout(6200)
    }
    await visit()
    for(const [name,test] of retries)assert.equal(hits.get(name),2,test)
    const first=count()
    assert(first>=wasm.parts.length+2)
    await page.goto('about:blank')
    await visit()
    assert.equal(count(),first,'second run downloaded extra chunks')
    assert.equal(reloads,1)
    assert.deepEqual(errors,[])
    console.log('PASS: recovered from HTTP 503 and altered bytes. Second visit reused all game chunks.')
}finally{
    if(browser)await browser.close()
    http.close()
    http.closeAllConnections()
}
