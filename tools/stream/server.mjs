// One local match per Mac. The renderer only exists while someone is playing.
import http from 'node:http'
import path from 'node:path'
import { fileURLToPath } from 'node:url'
import { readFileSync, existsSync, mkdirSync, openSync, closeSync } from 'node:fs'
import { spawn } from 'node:child_process'
import { createRequire } from 'node:module'
import { build } from 'esbuild'
const { SignallingServer, InitLogging } = createRequire(import.meta.url)('@epicgames-ps/lib-pixelstreamingsignalling-ue5.8')
const root=fileURLToPath(new URL('../../',import.meta.url))
process.chdir(root)
const host='127.0.0.1',port=+(process.env.WEB_PORT||8808),signal=+(process.env.STREAM_PORT||8898)
const address=host+':'+port,url='http://'+address
const renderWidth=Number(process.env.WIDTH||1920),renderHeight=Number(process.env.HEIGHT||1080)
if(![port,signal,renderWidth,renderHeight].every(n=>Number.isInteger(n)&&n>0&&n<65536))throw Error('Invalid port or render size')
const packaged=process.env.GAME_BIN || path.join(root,'Build/Mac/Mac/Oboro.app/Contents/MacOS/Oboro')
const editor=path.join(process.env.UE_ROOT||'/Users/Shared/Epic Games/UE_5.9','Engine/Binaries/Mac/UnrealEditor.app/Contents/MacOS/UnrealEditor')
const useGame=existsSync(packaged)&&!process.env.USE_EDITOR
const filename=useGame?packaged:editor
const useExternal=!!process.env.EXTERNAL_UE
const logs=path.join(root,'.tools/logs')
mkdirSync(logs,{recursive:true})
InitLogging({logLevelConsole:'warn',logLevelFile:'info',logDir:path.join(logs,'signal'),logMaxSize:'2m',logMaxFiles:2})
const output=await build({entryPoints:['tools/stream/client/start.js'],write:false,format:'esm',minify:true,legalComments:'eof',banner:{js:'/*!\n'+readFileSync('tools/stream/EPIC-LICENSE.md','utf8')+'\n*/'},bundle:true,target:'es2022'})
const assets=new Map()
for(const [name,mime,file] of [
    ['/','text/html; charset=utf-8','tools/stream/client/index.html'],
    ['/scene.css','text/css; charset=utf-8','tools/stream/client/scene.css'],
    ['/overture.jpg','image/jpeg','Art/UI/Trials/Guardians/Overture.jpg'],
    ['/brush.woff2','font/woff2','web/brush.woff2'],
    ['/OFL.txt','text/plain; charset=utf-8','web/OFL.txt'],
    ['/Epic-LICENSE.txt','text/plain; charset=utf-8','tools/stream/EPIC-LICENSE.md'],
    ['/start.js','text/javascript; charset=utf-8',null]
])assets.set(name,[mime,file?readFileSync(file):output.outputFiles[0].contents])
let child=null, shutdown, players=new Set(),engine='idle',lastFailure=false,closing=false
function launch(){
    if(closing||useExternal||child)return
    lastFailure=false
    engine='starting'
    const args=useGame?[]:[path.join(root,'Oboro.uproject'),'-game']
    args.push('-RenderOffScreen','-Windowed','-ForceRes','-ResX='+renderWidth,'-ResY='+renderHeight,
        '-NoVSync','-nosplash','-NoLiveCoding','-noscreenmessages','-unattended','-nop4','-AudioMixer',
        '-OboroStream','-PixelStreamingConnectionURL=ws://'+host+':'+signal,'-PixelStreamingID=Oboro',
        '-PixelStreamingEncoderCodec='+(process.env.CODEC||'H264'),'-PixelStreamingWebRTCFps=60',
        '-PixelStreamingWebRTCMinBitrate=12000000','-PixelStreamingWebRTCMaxBitrate=65000000',
        '-PixelStreamingWebRTCStartBitrate=30000000','-ExecCmds=t.MaxFPS 60',
        '-abslog='+path.join(logs,'stream.log'),'-stdout','-FullStdOutLogOutput')
    if(process.env.OBORO_REPLAY)args.push('-OboroReplay')
    const log=openSync(path.join(logs,'ue-player.log'),'w')
    console.log('正在启动胧月 · '+renderWidth+' × '+renderHeight+(useGame?' · UE 游戏':' · UE 开发模式'))
    child=spawn(filename,args,{stdio:['ignore',log,log]})
    closeSync(log)
    child.on('error',e=>console.error(e.message))
    child.on('close',(code,sig)=>{
        const intentional=engine==='stopping'
        child=null
        if(closing)process.exit(0)
        engine='idle'
        if(!intentional){
            console.error('UE 进程已退出',code,sig)
            lastFailure=true
        } else if(players.size) launch()
    })
}
function stop(){
    if(!child)return
    engine='stopping'
    const last=child
    last.kill('SIGTERM')
    setTimeout(()=>{if(child===last)last.kill('SIGKILL')},8000).unref()
}
function close(){
    if(closing)return
    closing=true
    if(!child)process.exit(0)
    stop()
}
for(const name of ['SIGINT','SIGTERM','SIGHUP'])process.once(name,close)
const app=http.createServer((req,res)=>{
    if(req.headers.host!==address||!['GET','HEAD'].includes(req.method)){res.writeHead(403);res.end();return}
    const key=new URL(req.url,url).pathname
    const entry= key==='/state'?['application/json',JSON.stringify({engine,lastFailure,renderWidth,renderHeight})]:assets.get(key)
    if(!entry){res.writeHead(404);res.end();return}
    res.writeHead(200,{'Content-Type':entry[0],'Cache-Control':'no-store','X-Content-Type-Options':'nosniff',
        'X-Frame-Options':'DENY','Referrer-Policy':'no-referrer',
        'Permissions-Policy':'camera=(), microphone=(), geolocation=()',
        'Content-Security-Policy':"default-src 'self'; connect-src 'self' ws://"+address+"; object-src 'none'; img-src 'self' data: blob:; media-src 'self' blob:; style-src 'self' 'unsafe-inline'; frame-ancestors 'none'"})
    res.end(entry[1])
})
app.on('error',e=>{console.error(e.message);close()})
app.listen(port,host,()=>{
    const ps=new SignallingServer({
        httpServer:app,streamerPort:signal,peerOptions:{iceServers:[]},maxSubscribers:1,
        playerWsOptions:{verifyClient:({origin,req})=>origin===url&&req.headers.host===address&&players.size===0},
        streamerWsOptions:{host,verifyClient:({origin,req})=>{
            // libwebsockets uses the address without its port as the Origin.
            const ok=req.socket.remoteAddress===host&&(!origin||origin==='http://'+host||origin==='http://'+host+':'+signal)
            if(!ok) console.warn('Declined streamer origin',String(origin).slice(0,55))
            return ok
        }}
    })
    ps.streamerRegistry.on('added',()=>{engine='ready';console.log('UE 已接入')})
    ps.streamerRegistry.on('removed',()=>{if(engine!=='stopping')engine='idle'})
    ps.playerRegistry.on('added',id=>{
        players.add(id)
        clearTimeout(shutdown)
        launch()
    })
    ps.playerRegistry.on('removed',id=>{
        players.delete(id)
        clearTimeout(shutdown)
        if(!players.size)shutdown=setTimeout(stop,+(process.env.IDLE_SECONDS||25)*1000)
    })
    console.log('OBORO '+url+' · 仅本机 · 退出请按 Control + C')
})
