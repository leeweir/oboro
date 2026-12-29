// The UE HUD owns hit testing. The browser supplies the transient user gesture.
// Touch activation arrives on release, sometimes after UE sends its response.
export function bindFullscreen(playing){
    let pointer=null,released=0,requested=false
    function toggle(){
        if(document.fullscreenElement)document.exitFullscreen().catch(()=>{})
        else document.documentElement.requestFullscreen?.().catch(()=>{})
    }
    function cancel(){pointer=null;requested=false;released=0}
    function fromHUD(){
        if(!playing())return
        if(pointer!==null){requested=true;return}
        if(released&&performance.now()-released<2000){
            cancel()
            toggle()
        }
    }
    addEventListener('pointerdown',e=>{
        if(!playing()||!e.isPrimary||e.button!==0)return
        cancel()
        pointer=e.pointerId
    },true)
    addEventListener('pointerup',e=>{
        if(e.pointerId!==pointer)return
        pointer=null
        released=performance.now()
        if(requested)fromHUD()
    },true)
    addEventListener('pointercancel',e=>{if(e.pointerId===pointer)cancel()},true)
    addEventListener('blur',cancel)
    return {toggle,fromHUD}
}
