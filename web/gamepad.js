import {Button} from './schema.js'
// W3C standard gamepad layout. The neutral zone also prevents idle drift starting a fight.
export function gamepad({action,photo,pause,restart,picture,active}){
  let previous=0,connected=-1,used=false
  const axes=[0,0]
  const deadzone=.193
  const dead=x=>Math.sign(x)*Math.max(0,Math.min(1,(Math.abs(x)-deadzone)/(1-deadzone)))
  const offline=()=>{
    if(connected<0)return
    connected=-1
    axes.fill(0)
    previous=0
    action(0,0)
    if(used){used=false;active(false)}
  }
  function keyboard(){
    if(used){used=false;active(false)}
  }
  function poll(mode,dt){
    if(!navigator.getGamepads||document.hidden)return
    let pads
    try{pads=navigator.getGamepads()}catch{offline();return}
    let pad=pads[connected]
    if(!pad)pad=Array.from(pads).find(p=>p?.connected&&p.mapping==='standard')
    if(!pad){offline();return}
    connected=pad.index
    let mask=0
    pad.buttons.forEach((b,i)=>{if(b.pressed)mask|=1<<i})
    const hit=mask&~previous
    previous=mask
    const axis=i=>dead(pad.axes[i]||0)
    const press=i=>Boolean(hit&(1<<i))
    const down=i=>Number(!!(mask&(1<<i)))
    axes[0]=axis(0)+down(15)-down(14)
    axes[1]=-axis(1)+down(12)-down(13)
    if(!used&&(hit||Math.hypot(...axes)>.075)){
      used=true;active(true)
    }
    if(press(8)&&(!mode||mode==='photo')){photo();return}
    if(mode==='photo'){
      if(press(1)||press(9))photo()
      else picture(axis(2),axis(3),down(4)-down(5),axes[1],press(3),press(2),dt)
      return
    }
    if(mode==='win'||mode==='loss'){
      if(press(0))restart()
      return
    }
    if(press(9)||(mode==='pause'&&press(0))){pause();return}
    if(mode==='pause'){if(press(3))restart();return}
    const buttons=value=>((value&(1<<2))?Button.Strike:0)|((value&1)?Button.Evade:0)|
      ((value&(1<<4))?Button.Deflect:0)|((value&(1<<3))?Button.Special:0)|((value&(1<<5))?Button.Heavy:0)
    action(buttons(hit),buttons(mask))
  }
  addEventListener('gamepaddisconnected',offline)
  addEventListener('keydown',keyboard)
  addEventListener('pointerdown',keyboard)
  return {poll,axes}
}
