import {Button} from './schema.js'

export const STORAGE_KEY='oboro-settings'
export const ACTIONS=[
  {id:'attack',button:Button.Strike,label:'斩击',key:'KeyJ'},
  {id:'guard',button:Button.Deflect,label:'弹反',key:'KeyK'},
  {id:'dash',button:Button.Evade,label:'闪避',key:'Space'},
  {id:'draw',button:Button.Heavy,label:'居合',key:'KeyL'},
  {id:'art',button:Button.Special,label:'月影斩',key:'KeyQ'}
]
const RESERVED=new Set(['KeyW','KeyA','KeyS','KeyD','ArrowUp','ArrowDown','ArrowLeft','ArrowRight',
  'KeyC','KeyF','KeyM','KeyP','KeyR','KeyB','KeyI','KeyH','KeyV','Escape','Enter','Tab'])
const MOTION=new Set(['system','on','off'])
const FLASH=new Set(['full','calm'])
const TOUCH=new Set(['normal','large'])
const volume=value=>Number.isFinite(+value)?Math.min(100,Math.max(0,Math.round(+value))):100
const usable=code=>typeof code==='string'&&/^(Key[A-Z]|Space|Shift(Left|Right)|Control(Left|Right)|Alt(Left|Right)|Digit[0-9]|F([1-9]|1[0-2]))$/.test(code)&&!RESERVED.has(code)

export function defaults(){
  return {volume:100,music:100,sfx:100,shake:true,motion:'system',colorblind:false,flash:'full',touch:'normal',
    keys:Object.fromEntries(ACTIONS.map(a=>[a.id,a.key]))}
}
export function normalize(input){
  const base=defaults(),value=input&&typeof input==='object'?input:{}
  const out={...base,keys:{...base.keys}}
  for(const name of ['volume','music','sfx'])if(value[name]!==undefined)out[name]=volume(value[name])
  if(typeof value.shake==='boolean')out.shake=value.shake
  if(MOTION.has(value.motion))out.motion=value.motion
  if(typeof value.colorblind==='boolean')out.colorblind=value.colorblind
  if(FLASH.has(value.flash))out.flash=value.flash
  if(TOUCH.has(value.touch))out.touch=value.touch
  if(value.keys&&typeof value.keys==='object'){
    const used=new Set(),keys={}
    for(const action of ACTIONS){
      const code=value.keys[action.id]
      if(usable(code)&&!used.has(code)){keys[action.id]=code;used.add(code)}
    }
    const spare=ACTIONS.map(a=>a.key).concat('KeyU','KeyO','KeyT','KeyG','KeyH','Digit1','Digit2','Digit3','Digit4','Digit5')
    for(const action of ACTIONS){
      if(keys[action.id])continue
      const code=used.has(action.key)?spare.find(k=>!used.has(k))||action.key:action.key
      keys[action.id]=code;used.add(code)
    }
    out.keys=keys
  }
  return out
}
export function readSettings(storage){
  try{return normalize(JSON.parse(storage?.getItem(STORAGE_KEY)||'null'))}catch{return defaults()}
}
export function writeSettings(storage,settings){
  try{storage?.setItem(STORAGE_KEY,JSON.stringify(normalize(settings)))}catch{}
  return normalize(settings)
}
export function bindings(settings){
  const out={}
  for(const action of ACTIONS)out[settings.keys[action.id]]=action.button
  return out
}
export function assignKey(settings,action,code){
  if(!ACTIONS.some(a=>a.id===action)||!usable(code))return false
  const other=ACTIONS.find(a=>settings.keys[a.id]===code)
  if(other&&other.id!==action)settings.keys[other.id]=settings.keys[action]
  settings.keys[action]=code
  return true
}
export function keyLabel(code){
  if(code==='Space')return '空格'
  if(code.startsWith('Key'))return code.slice(3)
  if(code.startsWith('Digit'))return code.slice(5)
  if(code.startsWith('Shift'))return code==='ShiftLeft'?'左Shift':'右Shift'
  if(code.startsWith('Control'))return code==='ControlLeft'?'左Ctrl':'右Ctrl'
  if(code.startsWith('Alt'))return code==='AltLeft'?'左Alt':'右Alt'
  return code
}
