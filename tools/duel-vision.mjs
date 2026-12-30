// Read only visible UI in the WebGPU canvas stream or decoded WebRTC video.
// A test never pokes memory or calls gameplay functions in either UE build.
export async function watchBattle(page,{stream=false,play=true,keys,clock,fingers,lord=0}){
  const input=fingers||page.keyboard
  let turns=0,busy=false,finalAt=0,reserveUntil=0
  const wait=n=>page.waitForTimeout(n)
  const tap=(key,ms=86)=>input.press(key,{delay:ms})
  await page.exposeFunction('answer',async(k,line)=>{
    const at=clock()
    // Summoning the fox locks the sword arm for nearly a second. Keep the
    // dodge available through a visible thunder warning and its follow-up.
    if(k==='thunder'){reserveUntil=at+1.66;return}
    if(busy||finalAt)return
    console.log('cue',k,at,line)
    keys.push({at,k,line})
    busy=true
    try{
      if(k==='surge'){
        reserveUntil=at+1.91
        await input.down('w')
        await tap('Space')
        await input.up('w')
      }else if(k==='sidestep'){
        const side=turns++%2?'d':'a'
        await input.up('j')
        await input.down(side)
        await wait(187)
        await tap('Space')
        await wait(lord===2?246:438)
        await input.up(side)
        await input.down('j')
      }else if(k==='finish'){
        await input.up('j')
        await wait(268)
        await tap('j',115)
        finalAt=Date.now()
      }else if(k==='strike'){
        await input.up('j')
        await wait(71)
        await input.down('j')
      }else await tap(k)
    }finally{busy=false}
  })
  await page.evaluate(({play,stream,touch,lord})=>{
    const v=stream?document.querySelector('video'):document.createElement('video')
    if(!stream){v.muted=true;v.srcObject=document.getElementById('canvas').captureStream()}
    window.preview=v
    const copy=document.createElement('canvas')
    const width=244
    copy.width=width;copy.height=32
    const ctx=copy.getContext('2d',{willReadFrequently:true})
    let t=performance.now(),n=0,locked=0,total=0,echoUntil=0,finishing=false,still=0,nextWarning=0
    const view=now=>{
      v.requestVideoFrameCallback(view)
      n++;window.totalFrames=++total
      if(now-t>1000){window.oboroFrames=Math.round(n*1000/(now-t));n=0;t=now}
      if(!play||finishing||now<locked)return
      const w=v.videoWidth,h=v.videoHeight,q=Math.max(.54,Math.min(2.7,w/1370,h/790))
      const sample=y=>{
        ctx.drawImage(v,w*.5-width*.5*q,y,width*q,32*q,0,0,width,32)
        return ctx.getImageData(0,0,width,32).data
      }
      const d=sample(h-(touch?240:137)*q)
      let peak=0,aqua=0,jade=0,r=0,g=0,cnt=0
      // Short gold bars warn of a hit. A long cyan bar contracts towards
      // the middle as the delayed blade approaches its locked footprint.
      for(let y=22;y<=27;y++){
        let gold=0,blue=0,green=0
        for(let x=0;x<width;x++){
          const i=4*(x+y*width),R=d[i],G=d[i+1],B=d[i+2]
          const edge=G-d[i+1-4*width*4]
          if(R>151&&G>113&&B<181&&R-B>43&&G-B>11&&edge>41)gold++
          if(G>178&&G-R>46&&G-B>24&&edge>38)green++
          if(B>171&&G>156&&G-R>46&&B-R>59&&edge>38)blue++
        }
        peak=Math.max(peak,gold);aqua=Math.max(aqua,blue);jade=Math.max(jade,green)
      }
      for(let y=14;y<19;y++)for(let x=50;x<194;x+=2){
        const i=4*(y*width+x)
        r+=d[i];g+=d[i+1];cnt++
      }
      const red=r>cnt*103&&r>g*1.9+cnt*9
      window.meterPeak=Math.max(window.meterPeak||0,peak)
      if(lord===3&&jade>41&&now>nextWarning){
        nextWarning=now+970
        window.answer('thunder',jade)
      }
      // Leave a little travel time for the wave to meet the forward roll.
      if(lord===3&&jade>13&&jade<=33){
        locked=now+620;echoUntil=locked
        window.answer('surge',jade)
      }else if(lord!==3&&aqua>67&&now>echoUntil){
        echoUntil=now+(lord===2?833:lord===1?1094:1530);locked=now+(lord===2?562:759)
        window.answer('sidestep',aqua)
      }else if(peak>175){
        locked=now+365
        window.answer('strike',peak)
      }else if(peak>(red?(stream?114:119):(stream?88:94))){
        locked=now+453
        window.answer(red?'Space':'k',peak)
      }else if((echoUntil>0||lord>0)&&total%3===0){
        // Two sampling strips lie inside the red confirmation panel, away
        // from its type. Require consecutive frames to reject impact flashes.
        const ink=sample(h*.731-16*q)
        let vermilion=0
        for(const y of [2,29])for(let x=13;x<231;x++){
          const i=4*(y*width+x)
          if(ink[i]>99&&ink[i]>ink[i+1]*1.72&&ink[i+2]<89)vermilion++
        }
        // The Tengu's dusk sky can fill both strips. The 44px confirmation
        // plaque also needs a distinct lower edge against the ink backdrop.
        let outside=0
        if(vermilion>381){
          const base=sample(h*.731+26*q)
          for(const y of [1,7])for(let x=13;x<231;x++){
            const i=4*(y*width+x)
            if(base[i]>99&&base[i]>base[i+1]*1.72&&base[i+2]<89)outside++
          }
        }
        still=vermilion>381&&outside<87?still+1:0
        if(still>=2){finishing=true;window.answer('finish',vermilion)}
      }
    }
    v.requestVideoFrameCallback(view)
    if(!stream)return v.play()
  },{play,stream,touch:!!fingers,lord})
  return {free:()=>!busy&&!finalAt&&clock()>=reserveUntil&&clock()-(keys.at(-1)?.at??0)>.57,
    finished:()=>!!finalAt&&Date.now()-finalAt>6570,cut:()=>!!finalAt}
}

// Detect the 234-pixel charge bar, independent of the background and font.
// The ordinary hit warning is deliberately shorter (148 px).
export async function readDrawBar(page,touch=false){
  return (await sampleDrawBar(page,touch,0))[0]
}

// The incoming strike replaces the charge bar with a shorter parry prompt.
// Sample throughout the hold, before the screenshot or late warning can
// obscure it. Keep the full sequence to diagnose input latency and overlap.
export async function sampleDrawBar(page,touch,holdMs){
  return page.evaluate(async ({touch,holdMs})=>{
    const track=document.querySelector('#canvas').captureStream(30).getVideoTracks()[0]
    const grabber=new ImageCapture(track)
    const read=async()=>{
      const image=await grabber.grabFrame()
      const w=image.width,h=image.height,tall=w<h
      const q=Math.max(.54,Math.min(2.7,w/(tall?628:1370),h/(tall?908:790)))
      const y=h-(tall?476:touch?236:133)*q
      const c=document.createElement('canvas')
      c.width=242;c.height=13
      const ctx=c.getContext('2d')
      ctx.drawImage(image,w/2-121*q,y+14*q,242*q,13*q,0,0,242,13)
      image.close()
      const d=ctx.getImageData(0,0,242,13).data
      let best=0
      for(let row=5;row<=10;row++){
        let count=0
        for(let x=0;x<242;x++){
          const i=(242*row+x)*4
          if(d[i]>152&&d[i+1]>110&&d[i]-d[i+2]>38&&d[i+1]-d[i+1-242*4*4]>32)count++
        }
        best=Math.max(best,count)
      }
      return best
    }
    const until=performance.now()+holdMs
    const widths=[]
    try{
      if(holdMs)await new Promise(resolve=>setTimeout(resolve,330))
      do{
        widths.push(await read())
        if(performance.now()>=until)break
        await new Promise(resolve=>setTimeout(resolve,24))
      }while(performance.now()<until)
      return widths
    }finally{track.stop()}
  },{touch,holdMs})
}
