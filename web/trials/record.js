// Shared across WebGPU, WebGL, the referee and the headless regression tests.
// The wire format has no coordinates, health, timescale or score fields.
export function records(){
  const maxTicks=120*60*8, dailyDay=ms=>Math.floor((ms+28800000)/86400000)
  const daily=day=>(day<<4)|4|(day+2)%4
  const valid=code=>Number.isSafeInteger(code)&&code>=0&&code<1600000&&(code<12||(code>=16&&daily(code>>4)===code))
  const vow=code=>code<16?0:1+((code>>4)+(code>>6))%4
  const axis=x=>Math.sign(x)*Math.round(Math.min(Math.abs(x),1)*127)&255
  function pack(x,y,edges,held){
    return (held&31)|((edges&31)<<5)|(axis(x)<<10)|(axis(y)<<18)
  }
  function check(fields){
    const {code,ticks,clock,result}=fields
    if(!valid(code)||!Number.isInteger(ticks)||ticks<1||ticks>maxTicks||!Number.isFinite(clock)||clock<0||clock>86400||
       (result!==1&&result!==-1))throw RangeError('无效的对局')
  }
  function word(control){
    if(!Number.isInteger(control)||control<0||control>=67108864||((control>>10)&255)===128||((control>>18)&255)===128)
      throw RangeError('输入超出范围')
  }
  function encode({code,clock=0,opening=false,controls,result}){
    const ticks=controls.length
    check({code,clock,ticks,result})
    const bytes=new Uint8Array(16+ticks*5),view=new DataView(bytes.buffer)
    bytes.set([79,66,3,1])
    view.setUint32(4,code,true)
    view.setFloat32(8,clock,true)
    view.setUint16(12,ticks,true)
    view.setInt8(14,result)
    view.setUint8(15,opening?1:0)
    let count=16
    function put(n){while(n>=128){bytes[count++]=128|(n&127);n>>>=7}bytes[count++]=n}
    for(let i=0;i<ticks;){
      const key=controls[i],start=i++
      word(key)
      while(controls[i]===key&&i<ticks)i++
      put(i-start);put(key)
    }
    return bytes.slice(0,count)
  }
  function decode(bytes,limit=maxTicks,target=null){
    if(!(bytes instanceof Uint8Array)||bytes.length<18||bytes.length>16+limit*5)throw RangeError('回放大小异常')
    const view=new DataView(bytes.buffer,bytes.byteOffset,bytes.length)
    if(view.getUint32(0)!==0x4f420301||bytes[15]>1)throw RangeError('回放版本不匹配')
    const code=view.getUint32(4,true),clock=view.getFloat32(8,true),ticks=view.getUint16(12,true),result=view.getInt8(14)
    check({code,clock,ticks,result})
    if(ticks>limit||ticks>(target?.length??limit))throw RangeError('回放超过时长限制')
    const controls=target?target.subarray(0,ticks):new Uint32Array(ticks)
    let at=16,prev=-1,filled=0
    function read(){
      let v=0
      for(let shift=0;shift<28&&at<bytes.length;shift+=7){
        const b=bytes[at++]
        v|=(b&127)<<shift
        if(b<128){
          if(shift&&!b)break
          return v
        }
      }
      throw RangeError('回放数据损坏')
    }
    while(at<bytes.length){
      const run=read(),key=read()
      word(key)
      if(run===0||filled+run>ticks||prev===key)throw RangeError('回放帧不连续')
      controls.fill(key,filled,filled+run)
      filled+=run;prev=key
    }
    if(filled!==ticks)throw RangeError('缺少输入帧')
    return {code,clock,ticks,result,opening:!!bytes[15],controls}
  }
  function toText(bytes){
    let s=''
    for(let i=0;i<bytes.length;i+=8192)s+=String.fromCharCode(...bytes.subarray(i,i+8192))
    return btoa(s).replace(/\+/g,'-').replace(/\//g,'_').replace(/=+$/,'')
  }
  function fromText(text){
    if(typeof text!=='string'||text.length>384024||!/^[a-zA-Z0-9_-]+$/.test(text))throw RangeError('回放链接不完整')
    return Uint8Array.from(atob(text.replace(/-/g,'+').replace(/_/g,'/')),x=>x.charCodeAt(0))
  }
  // Nickname hygiene shared by both renderers: strip invisible controls and
  // reject reserved or advertising-style names before they leave the browser.
  const blocked=['官方','管理员','客服','代练','外挂','脚本','刷分','工作室','公众号','加微','加v','vx','qq群','discord','admin','official','moderator','system']
  function nickname(value){
    const text=[...String(value??'').replace(/[\u0000-\u001f\u007f-\u009f\u200b-\u200f\u202a-\u202e\u2060-\u206f\ufeff]/g,'').trim()].slice(0,12).join('')
    if(!text)return {value:'',issue:''}
    if(!/^[\p{Script=Han}A-Za-z0-9 _·.\-]+$/u.test(text))return {value:text,issue:'昵称只能使用文字、数字、空格和 _ · . -。'}
    const key=text.toLowerCase().replace(/\s+/g,'')
    if(blocked.some(word=>key.includes(word)))return {value:text,issue:'该昵称不可用，请换一个。'}
    return {value:text,issue:''}
  }
  return {maxTicks,pack,valid,daily,dailyDay,vow,encode,decode,toText,fromText,nickname}
}
