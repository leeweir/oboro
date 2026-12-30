// Exercise the actual public inline adapter + Umami's script. All browser
// requests are intercepted, including the collector. No test traffic is sent.
import assert from 'node:assert/strict'
import {readFile} from 'node:fs/promises'
import {chromium} from 'playwright-core'

const source = await readFile(new URL('./pages-analytics.js',import.meta.url),'utf8')
const cloud = 'https://cloud.umami.is/script.js'
const ingest = 'https://gateway.umami.is/api/send'
const origin = 'https://leeweir.github.io'
const url = origin+'/oboro/index.html?test=omit-query#omit-fragment'
const tracker = await readFile(process.env.UMAMI_SCRIPT || '.tools/umami-cloud.js','utf8')
const browser=await chromium.launch({executablePath:process.env.CHROME||'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:true})
const context=await browser.newContext({serviceWorkers:'block'})
const script=await readFile((process.argv[2]||'.tools/pages-build/oboro')+'/index.html','utf8')
assert.equal(script.split('id="oboro-analytics"').length,2)
assert(script.includes(source))
const errors=[]
async function visit({href=url,isolated=true,blocked=false,setup='',slow=0}={}) {
    const page=await context.newPage()
    const events=[],scripts=[]
    page.on('pageerror',err=>errors.push(err.message.slice(0,120)))
    await page.route('**/*',async route=>{
        const req=route.request()
        const target=req.url()
        if(req.resourceType()==='document')return route.fulfill({
            status:200,contentType:'text/html; charset=utf-8',
            headers:isolated?{'Cross-Origin-Opener-Policy':'same-origin','Cross-Origin-Embedder-Policy':'require-corp'}:{},
            body:'<!doctype html><title>胧月</title><body><main id="cover"></main><script>'+setup+';</script><script>'+source+'</script></body>'
        })
        const cors={'Access-Control-Allow-Origin':'*','Access-Control-Allow-Headers':'*'}
        if(target===cloud){
            scripts.push(target)
            if(blocked)return route.abort('blockedbyclient')
            if(slow)await new Promise(r=>setTimeout(r,slow))
            return route.fulfill({status:200,contentType:'application/javascript',body:tracker,headers:cors})
        }
        if(target===ingest){
            if(req.method()==='POST')events.push(req.postDataJSON())
            return route.fulfill({status:200,contentType:'application/json',body:'{"cache":"local-only"}',headers:cors})
        }
        errors.push('Unexpected external request '+target.slice(0,88))
        return route.abort()
    })
    await page.goto(href,{waitUntil:'domcontentloaded',referer:'https://example.com/personal?omit-source=yes#hidden'})
    const stage=state=>page.evaluate(value=>{document.body.dataset.cover=value},state)
    const match=async (...states)=>page.evaluate(values=>{for(const detail of values)window.dispatchEvent(new CustomEvent('oboro-duel',{detail}))},states)
    async function check(names,scriptCount=1) {
        for(let i=0;i<64&&events.length<names.length;i++)await page.waitForTimeout(45)
        await page.waitForTimeout(116)
        assert.equal(scripts.length,scriptCount,'unexpected script count for '+href)
        assert.deepEqual(events.map(evt=>evt.payload.name||'view'),names)
        for(const evt of events){
            assert.equal(evt.type,'event')
            const p=evt.payload
            assert.equal(p.website,'b72a1b50-0b5a-4d61-a9f5-d3878d826048')
            assert.equal(p.hostname,'leeweir.github.io')
            assert.equal(p.url,'/oboro/')
            assert.equal(p.tag,'oboro')
            assert.equal(p.title,'胧月 · 修罗试炼')
            assert(!p.referrer||p.referrer==='https://example.com/')
            assert(!('data' in p)&&!('id' in p))
            assert(!/omit-|personal|hidden/.test(JSON.stringify(evt)))
        }
        await page.close()
    }
    return {page,stage,match,check}
}
try{
    const pre=await visit({isolated:false})
    await pre.stage('loading')
    await pre.check([],0)
    const game=await visit({slow:330})
    assert(await game.page.evaluate(()=>crossOriginIsolated))
    await game.stage('click')
    await game.stage('click')
    await game.match('start')
    await game.stage('lifted')
    await game.match('restart','start','start','mirror','blood-moon','blood-moon','mirror','mirror','finisher','finisher','win','win','loss','restart','unrecognized','start','loss')
    await game.page.evaluate(()=>history.replaceState({},'',location.pathname+'?omit-another#omit-hash'))
    await game.check(['view','oboro-ready','oboro-enter','oboro-duel-start','oboro-blood-moon','oboro-mirror','oboro-finisher','oboro-win','oboro-restart','oboro-duel-start','oboro-loss'])
    const trial=await visit({href:origin+'/oboro/#r=mock-replay'})
    await trial.stage('lifted')
    await trial.match('start','blood-moon','finisher','finisher','win','win','loss')
    await trial.check(['view','oboro-ready','oboro-enter','oboro-duel-start','oboro-blood-moon','oboro-finisher','oboro-win'])
    const mirror=await visit()
    await mirror.stage('lifted')
    await mirror.match('start','blood-moon','mirror','loss','finisher','win')
    await mirror.check(['view','oboro-ready','oboro-enter','oboro-duel-start','oboro-blood-moon','oboro-mirror','oboro-loss'])
    const unavailable=await visit({isolated:false})
    await unavailable.stage('failed')
    await unavailable.check(['view','oboro-load-failed'])
    const blocked=await visit({blocked:true})
    await blocked.stage('lifted')
    await blocked.match('start','loss')
    await blocked.check([])
    for(const options of [{href:'http://127.0.0.1:8919/oboro/'},{href:origin+'/second/'},
        {href:origin+'/oboro/?harness=1'},{href:origin+'/oboro/?ue-session=1'},
        {setup:'Object.defineProperty(navigator,"doNotTrack",{value:"1"})'},
        {setup:'Object.defineProperty(navigator,"globalPrivacyControl",{value:true})'},
        {setup:'localStorage.setItem("umami.disabled","1")'}]){
        const excluded=await visit(options)
        await excluded.stage('click')
        await excluded.stage('lifted')
        await excluded.match('start','loss')
        await excluded.check([],0)
    }
    assert.deepEqual(errors,[])
    console.log('PASS: isolated reload, one view, ordered events, mirror, finisher, victory, loss, restart, load failure, blocked script, privacy, local and harness exclusions.')
}finally{await browser.close()}
