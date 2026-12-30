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
    let shadow,root,observer,dial,peak=0
    const controllerEvents=new AbortController()
    const font=new FontFace('brush','url(./shell/brush.woff2)')
    document.fonts.add(font)
    font.load().catch(()=>{})
    const showPercent=value=>{
        if(!dial||!Number.isFinite(value))return
        peak=Math.min(1,Math.max(peak,.013,value))
        dial.setAttribute('stroke-dasharray',peak+' 1')
    }
    addEventListener('ue-progress',evt=>showPercent(evt.detail.fraction))
    function refresh(){
        if(!root)return
        const mode=cover()
        window.oboroTrials?.coverChanged()
        const button=shadow.getElementById('enter')
        if(mode==='failed'||mode==='ended'||mode==='lifted'){
            observer.disconnect()
            controllerEvents.abort()
            if(mode==='lifted')setTimeout(()=>root.remove(),680)
            else root.hidden=true
            return
        }
        const value=Number(document.getElementById('progressbar')?.getAttribute('aria-valuenow'))/100
        if(value>0)showPercent(value)
        button.textContent=mode==='click'?'踏入神社':mode==='level'?'正在点灯':mode==='engine'?'正在载入庭院':mode==='ready'?'月色已至':'正在唤醒神社'
        if(mode==='click'){
            button.disabled=false
            showPercent(1)
        }
    }
    function dressPage(){
        document.documentElement.lang='zh-Hans'
        document.title='胧月 · 修罗试炼'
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
            style.textContent=':host{position:absolute;inset:0;color-scheme:dark}#arrival{pointer-events:none}button{pointer-events:none}svg .dial{transition:stroke-dasharray .42s ease-out}'
            shadow.append(style)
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
