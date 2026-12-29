import {bindFullscreen} from './fullscreen.js'
import {Config,PixelStreaming} from '@epicgames-ps/lib-pixelstreamingfrontend-ue5.8'
const $=s=>document.querySelector(s)
const scene=$('#scene'),enter=$('#enter'),cover=$('#arrival')
const updateHints=()=>{
    try{$('#how').classList.toggle('pad',Array.from(navigator.getGamepads?.()||[]).some(Boolean))}catch{}
}
updateHints()
for(const event of ['gamepadconnected','gamepaddisconnected'])addEventListener(event,updateHints)
for(let i=0;i<23;i++){
    const leaf=document.createElement('i')
    leaf.style.cssText='--x:'+((i*19)%129)+'%;--t:'+(10+i%7)+'s;--d:-'+(i*3.08%16)+'s;--w:'+(5+i%9)+'px;opacity:'+(0.25+i%5*.08)
    $('.maples').append(leaf)
}
const config=new Config({useUrlParams:false,initialSettings:{
    ss:'ws://'+location.host,AutoConnect:false,AutoPlayVideo:false,StartVideoMuted:false,WaitForStreamer:true,
    StreamerAutoJoinInterval:700,MaxReconnectAttempts:150,HoveringMouse:true,KeyboardInput:true,MouseInput:true,
    MouseDoubleClickAutoRelease:false,TouchInput:true,FakeMouseWithTouches:false,GamepadInput:true,SuppressBrowserKeys:true,
    TimeoutIfIdle:false,MatchViewportRes:false,UseMic:false,UseCamera:false,WebRTCFPS:60
}})
const stream=new PixelStreaming(config,{videoElementParent:scene})
let online=false,picture=false,playing=false,failed=false,pending=false
function key(code,ms=90){
    if(!online)return
    stream.toStreamerHandlers.get('KeyDown')?.([code,0])
    setTimeout(()=>stream.toStreamerHandlers.get('KeyUp')?.([code]),ms)
}
function update(){
    if(playing||failed)return
    enter.textContent=online&&picture?'踏入神社':online||picture?'正在点灯':'正在唤醒神社'
    enter.disabled=!(online&&picture)
}
function fail(reason){
    playing=false;pending=false;failed=true
    cover.hidden=false
    document.body.classList.remove('live')
    enter.textContent='重新连接'
    enter.disabled=false
    $('#how').textContent=reason
}
function enterGame(){
    if(failed){location.reload();return}
    if(pending||playing||enter.disabled)return
    pending=true
    stream.play()
    const video=$('video')
    function reveal(){
        if(!pending)return
        pending=false;playing=true
        scene.focus({preventScroll:true})
        document.body.classList.add('live')
        key(73,150)
        setTimeout(()=>{if(playing)cover.hidden=true},430)
    }
    if(video.requestVideoFrameCallback)video.requestVideoFrameCallback(reveal)
    else video.addEventListener('playing',reveal,{once:true})
    setTimeout(()=>{if(pending&&video.currentTime>0)reveal()},650)
}
stream.addEventListener('videoInitialized',()=>{picture=true;update()})
stream.addEventListener('dataChannelOpen',()=>{online=true;update()})
stream.addEventListener('playStreamRejected',()=>{pending=false;enter.textContent='点击进入'})
stream.addEventListener('playStreamError',()=>fail('视频未能播放，请重试'))
stream.addEventListener('webRtcDisconnected',()=>{
    if(playing||online)fail('与神社的连接已断开')
    online=false
})
stream.addEventListener('webRtcFailed',()=>fail('请关闭其他游戏页面，再试一次'))
let attempts=0
const watch=setInterval(async()=>{
    if(playing||failed){clearInterval(watch);return}
    try{
        const state=await(await fetch('/state')).json()
        if(state.lastFailure)fail('UE 启动失败，详情见本机运行日志')
        else if(state.engine==='ready'&&!(online&&picture))enter.textContent='正在点灯'
        else if(state.engine==='idle'&&attempts>9)fail('未找到运行中的神社')
        if(++attempts>100&&!picture)fail('连接超时，请关闭其他游戏页面后重试')
    }catch{fail('请先启动本机的胧月服务')}
},1000)
enter.onclick=enterGame
const {toggle:full,fromHUD}=bindFullscreen(()=>playing)
stream.addResponseEventListener('oboro-hud',message=>{
    if(message==='oboro-fullscreen')fromHUD()
})
function capture(){
    const video=$('video')
    if(!video?.videoWidth)return
    const canvas=document.createElement('canvas')
    canvas.width=video.videoWidth;canvas.height=video.videoHeight
    canvas.getContext('2d').drawImage(video,0,0)
    canvas.toBlob(blob=>{
        if(!blob)return
        const url=URL.createObjectURL(blob),link=document.createElement('a')
        link.href=url;link.download='胧月-UE-'+Date.now()+'.png'
        link.click()
        setTimeout(()=>URL.revokeObjectURL(url),4500)
        $('#flash').animate([{opacity:.4},{opacity:0}],{duration:230})
    })
}
for(const type of ['keydown','keyup'])window.addEventListener(type,event=>{
    if(event.altKey||event.ctrlKey||event.metaKey)return
    if(!playing||['KeyF','KeyV'].includes(event.code)){
        if(event.code!=='Tab'){event.preventDefault();event.stopImmediatePropagation()}
        if(type==='keydown'&&!event.repeat){
            if(!playing&&['Enter','Space'].includes(event.code))enterGame()
            if(event.code==='KeyF')full()
            if(playing&&event.code==='KeyV')capture()
        }
    }
},true)
addEventListener('contextmenu',e=>e.preventDefault())
document.addEventListener('visibilitychange',()=>{if(playing&&document.hidden)key(85)})
addEventListener('pagehide',()=>stream.disconnect())
stream.connect()
