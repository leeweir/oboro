// These test points are deliberately independent of the browser clients.
// Coordinates describe the visible desktop glyph in the *rendered* video/canvas.
import assert from 'node:assert/strict'

export async function hudChecks(page,selector){
  await page.addInitScript(()=>{
    window.hudChecks={changes:0,requests:0}
    document.addEventListener('fullscreenchange',()=>window.hudChecks.changes++)
    window.addEventListener('oboro-fullscreen',()=>window.hudChecks.requests++)
  })
  async function clickFull(){
    const [x,y]=await page.locator(selector).first().evaluate(surface=>{
      const w=surface.videoWidth||surface.width,h=surface.videoHeight||surface.height
      const rect=surface.getBoundingClientRect(),k=Math.min(rect.width/w,rect.height/h)
      const q=Math.max(.54,Math.min(2.7,w/(w<h?628:1370),h/(w<h?908:790)))
      return [rect.left+rect.width/2+(w/2-111*q)*k,rect.top+rect.height/2-(h/2-57*q)*k]
    })
    await page.mouse.click(x,y,{delay:86})
  }
  async function state(){
    return page.evaluate(()=>({...window.hudChecks,full:!!document.fullscreenElement}))
  }
  async function hidden(label,click=clickFull){
    const before=await state()
    await click()
    await page.waitForTimeout(430)
    const after=await state()
    assert.deepEqual(after,before,label+' had an invisible fullscreen hit target')
    console.log('No fullscreen hit in',label)
  }
  async function visible(click=clickFull){
    const before=await state()
    await click()
    await page.waitForFunction(()=>!!document.fullscreenElement,null,{timeout:2900})
    await page.waitForTimeout(150)
    const after=await state()
    assert.equal(after.changes,before.changes+1,'fullscreen should toggle exactly once')
    if(selector!=='video')assert.equal(after.requests,before.requests+1,'missing UE HUD request')
    console.log('Visible fullscreen accepted',after)
    return after
  }
  return {hidden,visible,state}
}
