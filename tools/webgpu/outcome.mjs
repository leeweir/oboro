// Identify the visible result with the same glyphs that the UE HUD uses.
// No game state is exposed to the browser. The video path can be letterboxed.
import {readFileSync} from 'node:fs'
import assert from 'node:assert/strict'
const header=readFileSync(new URL('../../Source/Oboro/OboroGlyphs.h',import.meta.url),'utf8')
const boxes=Object.fromEntries([...header.matchAll(/FOboroGlyph (Win|Lose|Parries|Evades|HitsTaken)\{([0-9,]+)\}/g)]
    .map(m=>[m[1],m[2].split(',').map(Number)]))

export async function inspectOutcome(browser,file,videoAspect=0){
    const tab=await browser.newPage()
    try{
        return await tab.evaluate(async({boxes,photo,sheet,videoAspect})=>{
            const load=async(src)=>{
                const image=new Image()
                image.src=src
                await image.decode()
                return image
            }
            const frame=await load(photo),atlas=await load(sheet)
            const W=frame.width,H=frame.height
            const w=videoAspect?Math.min(W,H*videoAspect):W,h=videoAspect?w/videoAspect:H
            const q=Math.max(.54,Math.min(2.7,w/1370,h/790))
            const canvas=document.createElement('canvas')
            canvas.width=282;canvas.height=151
            const ctx=canvas.getContext('2d',{willReadFrequently:true})
            const region=(image,x,y,a,b)=>{
                ctx.clearRect(0,0,282,151)
                ctx.drawImage(image,x,y,a,b,0,0,282,151)
                return ctx.getImageData(0,0,282,151).data
            }
            const size=q*.839
            const label=region(frame,W/2-141*size,H/2-123*q-75.5*size,282*size,151*size)
            const overlap=(key,pixels=label)=>{
                const glyph=region(atlas,...boxes[key])
                let shared=0,ink=0
                for(let i=0;i<glyph.length;i+=4){
                    const a=pixels[i]>155&&pixels[i+1]>134
                    const b=glyph[i+3]>127
                    if(a&&b)shared++
                    if(a||b)ink++
                }
                return +(shared/Math.max(ink,1)).toFixed(3)
            }
            const win=overlap('Win'),loss=overlap('Lose')
            const stamp=region(frame,W/2+101*q,H/2-163*q,50*q,68*q)
            let red=0
            for(let i=0;i<stamp.length;i+=4)
                if(stamp[i]>125&&stamp[i]>stamp[i+1]*1.8&&stamp[i]>stamp[i+2]*1.85)red++
            const tallies=['Parries','Evades','HitsTaken'].map((key,i)=>{
                const [, ,gw,gh]=boxes[key],a=gw*.517*q,b=gh*.517*q
                return overlap(key,region(frame,W/2+((i-1)*108-17)*q-a/2,H/2+16*q-b/2,a,b))
            })
            return {win,loss,seal:win>.55&&red>3000,tallies}
        },{boxes,photo:'data:image/jpeg;base64,'+readFileSync(file,'base64'),
           sheet:'data:image/png;base64,'+readFileSync(new URL('../../Art/UI/Hud.png',import.meta.url),'base64'),videoAspect})
    }finally{await tab.close()}
}
export async function checkRun(browser,directory,expectLoss,aspect=0){
    const result=await inspectOutcome(browser,directory+'/Result.jpg',aspect)
    const restart=await inspectOutcome(browser,directory+(aspect?'/Again.jpg':'/Restart.jpg'),aspect)
    const good=expectLoss?'loss':'win'
    assert(result[good]>.55&&result[good]>result[expectLoss?'win':'loss']+.15,'Expected '+good+', got '+JSON.stringify(result))
    assert(Math.max(restart.win,restart.loss)<.42,'Result screen is still visible after restart')
    assert(result.tallies.every(value=>value>.25),'Missing combat tallies '+JSON.stringify(result.tallies))
    if(process.env.FLAWLESS)assert(result.seal,'No flawless seal detected')
    return {result,restart}
}
