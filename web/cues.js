import {Stat,Action,Attack,Wave} from './schema.js'
import {Cues} from './core.js'

export function cueTrack(sound,score,duck){
  let prevAct=0,foot=0,phase=0,lastEcho=9,still=false
  const lastRain=Array(Wave.Count).fill(2)
  return (s,moving=false,rain=null,audible=true)=>{
    const flags=s[Stat.Cues],t=s[Stat.Clock],state=s[Stat.PlayerAction]
    const newPhase=s[Stat.Result]?4:s[Stat.Mirror]?3:s[Stat.Rage]?2:s[Stat.Started]?1:0
    const quiet=!!s[Stat.LastStand]&&!s[Stat.Result]
    const enter=quiet&&!still
    const chime=s[Stat.Mirror]&&s[Stat.EchoAge]<lastEcho&&s[Stat.EchoAge]<.18
    still=quiet;lastEcho=s[Stat.EchoAge]
    score(['Mist','Moon','Blood','Mirror','Resolve'][newPhase],quiet)
    const draw=phase!==newPhase&&newPhase===1
    phase=newPhase
    if(!audible){
      if(rain)for(let i=0;i<lastRain.length;i++)lastRain[i]=rain[i*Wave.Stride+Wave.Age]
      prevAct=state;foot=t
      return
    }
    if(draw)sound('Unsheathe',.53,1.07,-.29)
    if(chime)sound('Chime',.72,1.41,.191)
    if(enter)sound('Chime',.81,.786)
    if(flags&Cues.quickdraw)sound('Unsheathe',.827,quiet?.712:.971,-.089)
    if(flags&Cues.sever){sound('Ring',.74,.64);sound('Spark',.59,.792,.19)}
    if(flags&Cues.mikiri){sound('Splash',.65,1.24);sound('Step',.91,.73)}
    if(flags&Cues.breakGuard)sound('Impact',.668,.619)
    if(flags&Cues.rift){sound('Splash',.549,.548);sound('Thunder',.553,.59)}
    if(flags&Cues.echoStrike)sound('Cut',.74,.64,-.21)
    if(flags&Cues.judgement){sound('Sever',1.01,1.199);sound('Impact',.79,.672)}
    const swing=.934+Math.random()*.129
    if(flags&Cues.sheathe){sound('Ring',.49,.849,-.072);sound('Step',.53,.82)}
    if(flags&Cues.draw)sound('Unsheathe',.87,1,-.12)
    if(flags&Cues.slash)sound('Cut',state===Action.Art?.461:.65,swing*(s[Stat.BossAction]===Action.Cleave?.744:1.03),s[Stat.BossAction]===Action.Cleave?.33:-.241)
    if(flags&Cues.parry){
      sound('Deflect',1.05);sound('Impact',.75,.79,0,.03)
    }else if(flags&Cues.block)sound('Ring',.62,.71)
    else if(flags&Cues.hit){
      sound('Impact',.65,swing*(s[Stat.PlayerVariant]===2?.808:1.07),.225)
      sound('Ring',.314,1.19*swing,.315,.003)
    }else if(flags&Cues.hurt)sound('Impact',.846,.646*swing,-.294)
    if(flags&Cues.dodge)sound('Dodge',.862,1.111,-.284)
    if(flags&Cues.perfect)sound('Unsheathe',.66,.821)
    if(flags&Cues.tell)sound(s[Stat.BossAttack]===Attack.BloodMoon?'Thunder':'Dodge',.421,s[Stat.BossAttack]===Attack.BloodMoon?.924:.843,.267)
    if(flags&Cues.glint){
      if(s[Stat.Feint])sound('Cut',.34,1.42,.249)
      else if(s[Stat.BossAttack]===Attack.BloodMoon)sound('Thunder',.5,1.44,.249)
      else sound('Spark',.626,1.283,.249)
    }
    if(flags&Cues.cast)sound('Sever',.954,1.074,-.052,.137)
    if(flags&(Cues.rage|Cues.finish))sound('Thunder',.912,flags&Cues.finish?.699:.771)
    if(flags&Cues.emerge)sound('Unsheathe',.62,.732,.229)
    if(flags&(Cues.parry|Cues.cast|Cues.finish)){
      duck()
    }
    if(rain){
      for(let i=0;i<Wave.Count;i++){
        const age=rain[i*Wave.Stride+Wave.Age]
        if(lastRain[i]>age+.001&&age<.135&&s[Stat.Started]&&!s[Stat.Result]){
          const x=rain[i*Wave.Stride]-s[Stat.CameraX],z=rain[i*Wave.Stride+1]-s[Stat.CameraZ]
          const pan=Math.min(.71,Math.max(-.71,(Math.cos(s[Stat.CameraYaw])*x+Math.sin(s[Stat.CameraYaw])*z)*.22))
          if(i===Wave.Splash)sound('Splash',.396,swing*(s[Stat.PlayerAction]===Action.Dash?1.266:.96),pan)
          else{
            const enemy=i>=2
            sound('Puddle'+'ABCD'[i],enemy?.197:.249,swing*(enemy?.872:1.083),pan)
            sound('Step',enemy?.22:.186,swing*(enemy?.784:1.117),pan)
          }
        }
        lastRain[i]=age
      }
    }else if(state===Action.Idle&&moving&&s[Stat.Started]&&!s[Stat.Result]&&(t>foot+.249||t<foot||prevAct!==Action.Idle)){
      foot=t;sound('Step',.273,swing*1.173,-.133)
    }
    prevAct=state
  }
}
