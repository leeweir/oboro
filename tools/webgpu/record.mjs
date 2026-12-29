// Record the shipped browser game as it is played. The only sources are
// the page's own canvas and WebAudio mix. No mic or screen recording.
export async function arm(page){
  await page.addInitScript(()=>{
    let bus=null,record=null,video=null
    const connect=AudioNode.prototype.connect
    AudioNode.prototype.connect=function(...args){
      const result=connect.apply(this,args)
      if(args[0]===this.context.destination){
        if(!bus)bus=this.context.createMediaStreamDestination()
        connect.call(this,bus)
        start()
      }
      return result
    }
    let enabled=false
    const chunks=[]
    const mimeType='video/mp4;codecs=avc1.64002a,mp4a.40.2'
    const start=()=>{
      if(!enabled||!bus||record)return
      video=document.getElementById('canvas').captureStream(60)
      const mix=new MediaStream([...video.getVideoTracks(),...bus.stream.getAudioTracks()])
      record=new MediaRecorder(mix,{mimeType,videoBitsPerSecond:28000000,audioBitsPerSecond:224000})
      record.ondataavailable=e=>{if(e.data.size)chunks.push(e.data)}
      record.onstop=()=>{
        const link=document.createElement('a')
        link.href=URL.createObjectURL(new Blob(chunks,{type:'video/mp4'}))
        link.download='Oboro-Browser.mp4'
        document.body.append(link)
        link.click()
        link.remove()
        for(const t of video.getTracks())t.stop()
        setTimeout(()=>URL.revokeObjectURL(link.href),5000)
      }
      record.start(1000)
      console.log('OBORO recording',record.mimeType)
    }
    window.startOboroCapture=()=>{
      if(!MediaRecorder.isTypeSupported(mimeType))throw Error('Requires H.264 / AAC MediaRecorder')
      enabled=true
      start()
    }
    window.finishOboroCapture=()=>{
      if(!record||record.state!=='recording')throw Error('No game capture')
      record.stop()
    }
  })
}
export async function take(page,path){
  const download=page.waitForEvent('download',{timeout:18000})
  await page.evaluate(()=>window.finishOboroCapture())
  await (await download).saveAs(path)
}
