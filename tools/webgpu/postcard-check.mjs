import {readFileSync} from 'node:fs'
import assert from 'node:assert/strict'

// Compare the actual button area. A successful download is insufficient if
// the UI returned before the asynchronous readback, or never returned at all.
export async function checkPostcard(browser,out){
    const page=await browser.newPage()
    try{
        const errors=await page.evaluate(async files=>{
            const samples=[]
            for(const url of files){
                const image=new Image()
                image.src=url
                await image.decode()
                const w=image.width,h=image.height,q=Math.max(.54,Math.min(2.7,w/1370,h/790))
                const canvas=document.createElement('canvas')
                canvas.width=500;canvas.height=50
                const ctx=canvas.getContext('2d')
                ctx.drawImage(image,w-535*q,35*q,500*q,50*q,0,0,500,50)
                samples.push(ctx.getImageData(0,0,500,50).data)
            }
            const distance=(a,b)=>a.reduce((sum,v,i)=>sum+Math.abs(v-b[i]),0)/(a.length*.75)
            return {waiting:distance(samples[0],samples[1]),restored:distance(samples[0],samples[2])}
        },['12-TouchPostcard.png','12-Pending.jpg','12-Restored.jpg'].map(name=>
            'data:image/'+(name.endsWith('png')?'png':'jpeg')+';base64,'+readFileSync(out+'/'+name,'base64')))
        assert(errors.waiting<12&&errors.restored>errors.waiting+7,'HUD pixels '+JSON.stringify(errors))
        return errors
    }finally{await page.close()}
}
