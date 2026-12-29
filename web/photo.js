// Photo mode owns an orbit only. The match, animation, score and all FX remain frozen.
import {Vector3} from 'three'
export function photoMode(game,stage,toggle){
  const panel=document.createElement('section'),view=stage.renderer.domElement
  panel.id='photo';panel.hidden=true
  panel.setAttribute('aria-label','留影模式')
  panel.innerHTML='<header><b>留影</b><span>拖动或 ← → 环绕　滚轮或双指缩放　↑ ↓ 升降　H 隐藏</span></header>'+
    '<div class="focal">'+['原镜','朔夜','赤鬼','对决'].map((s,i)=>'<button data-subject="'+i+'">'+s+'</button>').join('')+'</div>'+
    '<div class="shutter"><button id="snap">保存画面</button><button id="back">返回战斗</button></div>'
  document.body.appendChild(panel)
  const tabs=Array.from(panel.querySelectorAll('[data-subject]'))
  const pointers=new Map(),zero=new Vector3()
  let current=0,on=false
  function change(target=-1,x=0,y=0,zoom=0,height=0){
    if(!on)return
    if(target!==-1){
      current=target
      tabs.forEach((node,i)=>node.setAttribute('aria-pressed',String(i===target)))
    }
    game.photo(target,x,y,zoom,height)
    stage.sync(zero,true)
    stage.paint(0,true)
  }
  function visible(v){
    on=v;panel.hidden=!v;panel.classList.remove('clean')
    document.body.classList.toggle('photograph',v)
    pointers.clear()
    if(v)change(0)
    else game.sample()
  }
  function save(){
    if(!on)return
    change()
    view.toBlob(file=>{
      if(!file)return
      const a=document.createElement('a'),url=URL.createObjectURL(file)
      a.download='胧月-'+new Date().toISOString().replace(/\D/g,'').slice(0,14)+'.png'
      a.href=url
      a.click()
      setTimeout(()=>URL.revokeObjectURL(url),5000)
    },'image/png')
  }
  function key(code){
    if(!on)return
    if(code==='KeyC'||code==='Escape'||code==='KeyP')toggle()
    if(code==='KeyH')panel.classList.toggle('clean')
    if(code==='KeyR'||code==='Digit0')change(0)
    if(code==='Digit1'||code==='Digit2'||code==='Digit3')change(Number(code[5]))
    if(code==='Tab')change((current+1)%4)
    if(code==='KeyS')save()
    if(code==='KeyW'||code==='Equal')change(-1,0,0,-.09)
    if(code==='Minus')change(-1,0,0,.09)
    if(code==='ArrowUp')change(-1,0,0,0,.06)
    if(code==='ArrowDown')change(-1,0,0,0,-.06)
    if(code==='ArrowLeft')change(-1,-.055)
    if(code==='ArrowRight')change(-1,.055)
  }
  const point=e=>({x:e.clientX,y:e.clientY})
  view.addEventListener('pointerdown',e=>{
    if(!on)return
    view.setPointerCapture(e.pointerId)
    pointers.set(e.pointerId,point(e))
  })
  view.addEventListener('lostpointercapture',e=>pointers.delete(e.pointerId))
  const gap=()=>{
    const [a,b]=pointers.values()
    return Math.max(3,Math.hypot(a.x-b.x,a.y-b.y))
  }
  view.addEventListener('pointermove',e=>{
    if(!on||!pointers.has(e.pointerId))return
    const old=pointers.get(e.pointerId)
    const prev=pointers.size>1?gap():0
    pointers.set(e.pointerId,point(e))
    if(prev){change(-1,0,0,Math.min(.37,prev/gap()-1));return}
    const dx=e.clientX-old.x,dy=e.clientY-old.y
    if(e.buttons===2||e.shiftKey)change(-1,0,0,0,dy*.005)
    else change(-1,dx*.00623,-dy*.00542)
  })
  view.addEventListener('wheel',e=>{
    if(!on)return
    e.preventDefault()
    change(-1,0,0,Math.min(.331,Math.max(-.294,e.deltaY*.00148)))
  },{passive:false})
  addEventListener('resize',()=>change())
  tabs.forEach((btn,i)=>btn.onclick=()=>change(i))
  panel.querySelector('#snap').onclick=save
  panel.querySelector('#back').onclick=toggle
  document.querySelector('#camera').onclick=toggle
  function controller(x,y,z,h,next,hide,dt){
    if(hide)key('KeyH')
    if(next)key('Tab')
    if(x||y||z||h)change(-1,dt*x*2.15,-dt*y*1.443,dt*z,dt*h*1.064)
  }
  return {visible,key,controller}
}

