// Use touch events for the entire fight, including the simultaneous stick
// and dash gesture. Observe only the rendered frame and normal public events.
import assert from 'node:assert/strict'
import {watchBattle} from '../duel-vision.mjs'

export async function touchDuel(page,{report,shot,clock,lord=0}){
    const [w,h]=report.initial.resolution
    assert(w>h,'rotate to landscape before testing combat')
    const {width,height}=page.viewportSize()
    const q=Math.max(.54,Math.min(2.7,w/1370,h/790))
    const px=x=>x*width/w,py=y=>y*height/h
    const button=(x,y,id=0)=>({x:px(w-x*q),y:py(h-y*q),id})
    const stick=(dir,forward=0)=>({x:px((148+dir*72)*q),y:py(h-(162+forward*72)*q),id:0})
    const contacts={j:button(127,133),k:button(225,246),Space:button(263,104,1),q:button(98,273),a:stick(-1),d:stick(1),w:stick(0,1)}
    const cdp=await page.context().newCDPSession(page)
    const send=(type,touchPoints=[])=>cdp.send('Input.dispatchTouchEvent',{type,touchPoints})
    const wait=t=>page.waitForTimeout(t)
    let held=''
    async function up(){
        if(!held)return
        await send('touchEnd')
        held=''
        await wait(31)
    }
    async function down(key){
        if(held===key)return
        await up()
        await send('touchStart',[contacts[key]])
        held=key
    }
    async function press(key,{delay=70}={}){
        const previous=held
        if((held==='a'||held==='d'||held==='w')&&key==='Space'){
            await send('touchStart',[contacts[held],contacts.Space])
        }else await down(key)
        await wait(delay)
        await up()
        if(previous)await down(previous)
    }
    // Serialize decisions from the video callback and the periodic fox cast.
    // The DevTools protocol expects one coherent set of active touch IDs.
    let pending=Promise.resolve()
    const serial=fn=>(...args)=>{pending=pending.then(()=>fn(...args));return pending}
    const fingers={down:serial(down),up:serial(up),press:serial(press)}
    const test=await watchBattle(page,{keys:report.keys,clock,fingers,lord})
    await fingers.press('q')
    await fingers.down('j')
    const ending=page.locator('#oboro-trials #dock.end')
    for(let i=0;i<120&&!test.finished();i++){
        await wait(930)
        // A tap already in flight after a sidestep can confirm the cut before
        // the red prompt is visible for two sampled frames. Trust the actual
        // result screen and require both UE events, even for that short prompt.
        if(await ending.isVisible())break
        if(i%3===0)await shot('Fight-'+i)
        // The entire surface confirms the last cut on mobile. Once the
        // reflection appears, reserve taps for the indicated attacks.
        if(test.free()&&i%2===1&&!report.keys.some(k=>k.k==='sidestep'))await fingers.press('q')
    }
    await fingers.up()
    await ending.waitFor({state:'visible',timeout:8000})
    await shot('Result',471)
    const events=await page.evaluate(()=>window.gameMilestones.filter(e=>['finisher','win','loss'].includes(e)))
    assert.deepEqual(events,['finisher','win'],'touch combat must land the final cut and win')
    await page.touchscreen.tap(width*.5,py(h*.5+110*q))
    await shot('Restart',690)
    await cdp.detach()
}
