// UE 5.9 Wasm intro shell. The public scoreboard is only contacted by
// the official Pages build, on a player's explicit board or submit action.
;(function(){
    const sceneMarkup=/*scene*/null
    const records=/*records*/null
    const openBook=/*book*/null
    const mount=/*hub*/null
    const url=new URL(document.baseURI)
    const harness=url.searchParams.get('harness')==='1'
    const cover=()=>document.body.dataset.cover
    let shadow,root,observer,dial,peak=0,detail=null,detailFill=null,detailText=null
    const controllerEvents=new AbortController()
    const font=new FontFace('brush','url(./shell/brush.woff2)')
    document.fonts.add(font)
    font.load().catch(()=>{})
    const showPercent=value=>{
        if(!dial||!Number.isFinite(value))return
        peak=Math.min(1,Math.max(peak,.013,value))
        dial.setAttribute('stroke-dasharray',peak+' 1')
        if(detail){
            const active=value>0&&value<1
            detail.classList.toggle('on',active)
            detail.setAttribute('aria-hidden',String(!active))
            detailFill.style.transform='scaleX('+Math.min(1,Math.max(0,value)).toFixed(4)+')'
            detailText.textContent='已载入 '+Math.round(value*174)+' / 174 MB'
        }
    }
    addEventListener('ue-progress',evt=>showPercent(evt.detail.fraction))
    const tips=[
        [/not cross-origin isolated|runs in a frame.*SharedArrayBuffer|cannot start its threads/i,'中文提示：页面未能开启跨源隔离（COOP / COEP）。请直接用系统浏览器打开 https 地址，不要在微信、QQ 等内置浏览器或 App 内嵌页面、无痕模式中运行；桌面请使用最新版 Chrome。'],
        [/over https or from localhost/i,'中文提示：请通过 https 地址或本机 localhost 打开。局域网 http 地址无法启用 WebGPU 和共享内存。'],
        [/needs (iOS|iPadOS|macOS|Safari) \d/i,'中文提示：系统或 Safari 版本过低。iPhone / iPad 需要 iOS 26 并在「设置 > App > Safari > 高级 > Feature Flags」开启 WebGPU；Mac 请升级系统和 Safari 后再试。'],
        [/has no WebGPU|no WebGPU|WebGPU is off|WebGPU on Android|gives the page no WebGPU/i,'中文提示：此浏览器没有可用的 WebGPU。iPhone / iPad 需要 iOS 26 并在「设置 > App > Safari > 高级 > Feature Flags」开启 WebGPU；Android 请使用 Chrome 133 或更新版本；桌面请更新 Chrome 并开启硬件加速。'],
        [/64-bit WebAssembly memory|iPhone and iPad/i,'中文提示：此浏览器不支持 64 位 WebAssembly 内存，无法运行本游戏，请换用桌面 Chrome。'],
        [/too old for the game|Chromium/i,'中文提示：浏览器内核版本过旧，请更新到最新版 Chrome 后再试。'],
        [/phones and tablets are not supported/i,'中文提示：当前版本不支持在手机或平板上运行，请使用桌面浏览器。'],
        [/cannot share WebAssembly memory|no WebAssembly SIMD/i,'中文提示：此浏览器不支持 WebAssembly 多线程或 SIMD，无法运行本游戏，请换用最新版 Chrome。']
    ]
    function explainFailure(){
        const text=document.getElementById('error-text')
        if(!text)return
        const content=text.textContent||''
        const hit=tips.find(([re])=>re.test(content))
        if(!hit||content.includes(hit[1]))return
        text.textContent=content.trimEnd()+'\n\n'+hit[1]
    }
    function watchFailures(){
        const apply=()=>{if(cover()==='failed')explainFailure()}
        const text=document.getElementById('error-text')
        if(text)new MutationObserver(apply).observe(text,{childList:true,characterData:true,subtree:true})
        new MutationObserver(apply).observe(document.body,{attributes:true,attributeFilter:['data-cover']})
        apply()
    }
    function refresh(){
        if(!root)return
        const mode=cover()
        window.oboroTrials?.coverChanged()
        const button=shadow.getElementById('enter')
        if(mode==='failed'||mode==='ended'||mode==='lifted'){
            if(mode==='failed')explainFailure()
            observer.disconnect()
            controllerEvents.abort()
            if(mode==='lifted')setTimeout(()=>root.remove(),680)
            else root.hidden=true
            return
        }
        const value=Number(document.getElementById('progressbar')?.getAttribute('aria-valuenow'))/100
        if(value>0)showPercent(value)
        const percent=value>0&&value<1?' '+Math.round(value*100)+'%':''
        button.textContent=mode==='click'?'踏入神社':(mode==='level'?'正在点灯':mode==='engine'?'正在载入庭院':mode==='ready'?'月色已至':'正在唤醒神社')+percent
        if(mode==='click'){
            button.disabled=false
            showPercent(1)
        }
    }
    function dressPage(){
        document.documentElement.lang='zh-Hans'
        document.title='胧月 · 修罗试炼'
        // Warn before a large first download on metered connections.
        try{
            const net=navigator.connection||navigator.mozConnection||navigator.webkitConnection
            if(net&&(net.saveData||/^(slow-2g|2g|3g)$/.test(net.effectiveType||''))){
                const note=document.createElement('div')
                note.id='oboro-data-note'
                note.textContent='当前网络可能按流量计费：首次载入约需 174 MB，建议连入 Wi-Fi 后游玩。'
                note.style='position:fixed;left:50%;bottom:9%;transform:translateX(-50%);z-index:9999;max-width:86%;padding:.55em 1.1em;border:1px solid #e8c98788;background:#07101ce6;color:#ffe9c2;font:13px/1.6 system-ui,sans-serif;text-align:center'
                document.body.append(note)
            }
        }catch{}
        const turn=document.getElementById('rotate')
        if(turn){
            const tip=turn.querySelector('span')
            tip.removeAttribute('data-i18n')
            tip.textContent='请将手机横过来，踏入神社'
            turn.style.background='linear-gradient(#0409158a,#060c19f5),url(./shell/overture.jpg) 62% center/cover'
            turn.style.color='#ffedc7'
            turn.style.fontFamily='"Songti SC","Noto Serif SC",serif'
            turn.style.letterSpacing='.095em'
            turn.querySelector('svg').style.stroke='#e9c68c'
        }
        const icon=document.createElement('link')
        icon.rel='icon'
        icon.href='data:image/svg+xml,'+encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><path d="M45 5A29 29 0 1 0 60 42A26 26 0 0 1 45 5" fill="#efcc88"/></svg>')
        document.head.append(icon)
        document.querySelector('canvas')?.setAttribute('aria-label','胧月，修罗试炼，月影神社剑术对决')
    }
    watchFailures()
    window.ue.shell.register({
        hideLoader:true,
        show(container){
            if(harness)return
            dressPage()
            let storage
            try{storage=localStorage}catch{}
            const codec=records()
            const live=url.origin==='https://leeweir.github.io'&&url.pathname.startsWith('/oboro/')
            window.oboroTrials=mount(codec,openBook(codec,storage,live),/*art*/null,/*style*/null,true,/*studies*/null)
            root=document.createElement('div')
            container.append(root)
            shadow=root.attachShadow({mode:'open'})
            shadow.innerHTML=sceneMarkup
            const hints=shadow.getElementById('how')
            const controls=()=>{
                try{hints.classList.toggle('pad',Array.from(navigator.getGamepads?.()||[]).some(Boolean))}catch{}
            }
            controls()
            for(const event of ['gamepadconnected','gamepaddisconnected'])addEventListener(event,controls,{signal:controllerEvents.signal})
            const style=document.createElement('style')
            style.textContent=`:host{position:absolute;inset:0;color-scheme:dark}#arrival{pointer-events:none}button{pointer-events:none}svg .dial{transition:stroke-dasharray .42s ease-out}
                .load-detail{display:flex;flex-direction:column;align-items:center;gap:8px;width:min(13.6em,68vw);margin:10px auto 0;opacity:0;translate:0 -4px;transition:opacity .32s ease,translate .32s ease;color:#d9c49c;font:normal clamp(10px,.82vw,14px)/1.4 Georgia,"Songti SC",serif;letter-spacing:.17em;text-indent:.17em;text-shadow:0 1px 6px #000}
                .load-detail.on{opacity:.88;translate:0 0}
                .load-detail .rail{position:relative;width:100%;height:1px;overflow:hidden;background:#d7ba8038}
                .load-detail .rail i{position:absolute;inset:0;transform-origin:left center;transform:scaleX(0);background:linear-gradient(90deg,#9c6f3b,#f8dfaa 72%,#fff3d2);box-shadow:0 0 9px #dfa65e99;transition:transform .42s ease-out}
                .load-detail .text{white-space:nowrap;font-variant-numeric:tabular-nums}
                @media(max-height:520px){.load-detail{margin-top:6px;gap:5px}button{margin-top:5vh}}
            `
            shadow.append(style)
            const enter=shadow.getElementById('enter')
            if(enter){
                detail=document.createElement('div');detail.className='load-detail';detail.setAttribute('aria-hidden','true')
                detail.innerHTML='<span class="rail"><i></i></span><span class="text"></span>'
                enter.after(detail)
                detailFill=detail.querySelector('.rail i');detailText=detail.querySelector('.text')
            }
            const svg=shadow.querySelector('svg')
            dial=document.createElementNS('http://www.w3.org/2000/svg','circle')
            for(const [k,v] of Object.entries({class:'dial',cx:100,cy:100,r:98,fill:'none',stroke:'#fff1c2','stroke-width':.67,'stroke-dasharray':'.015 1',pathLength:'1',transform:'rotate(-90 100 100)'}))dial.setAttribute(k,v)
            svg.appendChild(dial)
            for(let i=0;i<23;i++){
                const leaf=document.createElement('i')
                leaf.style.cssText='--x:'+((i*19)%129)+'%;--t:'+(10+i%7)+'s;--d:-'+(i*3.08%16)+'s;--w:'+(5+i%9)+'px;opacity:'+(0.25+i%5*.08)
                shadow.querySelector('.maples').append(leaf)
            }
            observer=new MutationObserver(refresh)
            observer.observe(document.body,{attributes:true,attributeFilter:['data-cover']})
            const gauge=document.getElementById('progressbar')
            if(gauge)observer.observe(gauge,{attributes:true,attributeFilter:['aria-valuenow']})
            refresh()
        },
        handoff(){showPercent(1)}
    })
    const playing=()=>!harness&&cover()==='lifted'
    const bindFullscreen=/*fullscreen*/null
    const {toggle:full,fromHUD}=bindFullscreen(playing)
    addEventListener('oboro-fullscreen',fromHUD)
    async function save(id=0){
        const active=()=>playing()&&(!id||Number(document.body.dataset.postcard)===id)
        const canvas=document.querySelector('canvas')
        if(!canvas?.width||!active())return
        let dest=canvas
        // UE has submitted a clean frame. Let the compositor present before capture.
        if(id)await new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)))
        if(!active())return
        if(canvas.captureStream&&window.ImageCapture){
            let track,frame,timer
            try{
                track=canvas.captureStream(30).getVideoTracks()[0]
                const deadline=new Promise((_,reject)=>{timer=setTimeout(()=>reject(Error('Capture timeout')),8500)})
                frame=await Promise.race([new ImageCapture(track).grabFrame(),deadline])
                dest=document.createElement('canvas')
                dest.width=frame.width;dest.height=frame.height
                dest.getContext('2d').drawImage(frame,0,0)
            }catch{dest=canvas}
            finally{clearTimeout(timer);frame?.close();track?.stop()}
        }
        if(!active())return
        const blob=await new Promise(resolve=>dest.toBlob(resolve,'image/png'))
        if(!blob||!active())return
        const href=URL.createObjectURL(blob),anchor=document.createElement('a')
        anchor.href=href
        anchor.download='胧月-UE-'+Date.now()+'.png'
        anchor.click()
        setTimeout(()=>URL.revokeObjectURL(href),8000)
        canvas.animate([{filter:'brightness(2.2)'},{filter:'brightness(1)'}],{duration:210})
    }
    addEventListener('oboro-save',async({detail:id})=>{
        if(!id||Number(document.body.dataset.postcard)!==id)return
        try{await save(id)}
        catch(e){console.warn('保存画面失败',e)}
        finally{
            // Never release the HUD of a newer capture after cancel/re-entry.
            if(Number(document.body.dataset.postcard)===id)delete document.body.dataset.postcard
        }
    })
    addEventListener('keydown',evt=>{
        if(!playing()||window.oboroTrials?.blocked||evt.repeat||evt.ctrlKey||evt.metaKey||evt.altKey)return
        if(evt.code==='KeyF')full()
        if(evt.code==='KeyV'&&document.body.dataset.photo!=='1')save().catch(e=>console.warn('保存画面失败',e))
    },true)
    addEventListener('contextmenu',e=>{if(playing())e.preventDefault()},true)
})()
