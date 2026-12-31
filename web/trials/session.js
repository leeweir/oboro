import {Stat} from '../schema.js'

// One sample per fixed combat step, independent of display refresh rate.
// Intro idle time is excluded. The final hit is included, the outro is not.
export function session(game,codec,hub){
  const trace=new Uint32Array(codec.maxTicks)
  let code=4,cursor=0,clock=0,opening=false,watch,finished=false,record=false,broken=false,training=false
  function begin(job,type,skip=false){
    code=job.code
    game.configure(code)
    cursor=0
    finished=record=broken=false
    watch=type===1?null:job
    if(watch){
      game.startAt(watch.clock,watch.opening)
      while(cursor<(watch.at||0)&&!finished&&!broken)step(0)
    }else if(skip)game.skip()
    // Also clear accumulated effects when seeking through an old fight.
    game.sample()
    if(type===3)game.sample()
  }
  function step(input){
    if(broken)return
    if(finished){game.control(0);return}
    if(!cursor&&!watch){
      clock=game.startTime()
      opening=!!game.opening()
    }
    if(watch)input=watch.controls[cursor]
    const status=game.control(input)
    finished=status===2
    if(watch){
      ++cursor
      if(!status||finished!==(cursor===watch.ticks))broken=true
    }else if(status){
      if(cursor<trace.length)trace[cursor]=input
      ++cursor
      if(finished)record=!training
    }
  }
  function sample(){
    game.sample()
    const s=game.stats
    if(broken||(watch&&finished&&watch.result!==s[Stat.Result])){
      hub.invalid()
      begin({code},1,true)
    }else if(record&&!training){
      record=false
      hub.finish(code,clock,opening,cursor,s[Stat.Result],s[Stat.Parries],s[Stat.HitsTaken],s[Stat.BestCombo],
        cursor<=trace.length?trace.subarray(0,cursor):null)
    }
  }
  function poll(mode){
    const s=game.stats
    const state=mode==='photo'?5:mode==='pause'?3:mode?4:s[Stat.Result]?6:s[Stat.Started]?2:s[Stat.IntroTime]?7:1
    return hub.tick(state,code,cursor,!!watch)
  }
  function setPractice(on){training=!!on;if(training)record=false}
  return {poll,step,sample,begin,setPractice,get code(){return code},get watching(){return !!watch}}
}
