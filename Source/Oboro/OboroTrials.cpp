#include "OboroMode.h"
#include "OboroGuardian.h"
#include "GameFramework/PlayerController.h"
#include "Components/AudioComponent.h"
#include "InputCoreTypes.h"
#if defined(PLATFORM_WASM) && PLATFORM_WASM
#include <emscripten/emscripten.h>
#endif

void AOboroDuel::BeginTrial(int32 Code,bool bWatch)
{
    const auto Trial=Oboro::Trial::decode(Code);
    if(!EquipLord(Trial.boss))return;
    bPlayback=bWatch;
    bPractice=false;
    PracticeDrill=0;
    if(!bScrubbing)Tape.Reset();
    Cursor=TouchState=TouchPress=TouchButtons=0;
    PlayRate=1;
    Screen=-1;
    Fight=Oboro::Match(Trial);
    RestartMatch();
    Fight.cinematic=!bWatch&&!bSkipMovies;
}

void AOboroDuel::FixedStep(int32 Keys)
{
    const bool bEnding=Fight.result!=0;
    if(!bEnding)
    {
        if(bPlayback)
        {
            if(!Tape.IsValidIndex(Cursor))return;
            Keys=Tape[Cursor++];
        }
        else if(!Fight.started)
        {
            FirstFrame=Fight.clock;
            bOpening=Fight.cinematic;
        }
    }
    Fight.input(Keys);
    TracePose();
    if(!bPlayback&&Fight.started&&!bEnding)
    {
        ++Cursor;
#if defined(PLATFORM_WASM) && PLATFORM_WASM
        if(Cursor<=Oboro::ReplayLimit)Tape.Add(Keys);
#endif
    }
}

// Record the actual solved grip and ankle points at the combat step.
// GPU skinning and material updates still happen once per displayed frame.
void AOboroDuel::TracePose()
{
    if(Fight.clock==History.last)return;
    Sample.build(Fight);
    Oboro::Frame::Edge Edges[2];
    Oboro::V Soles[4];
    for(int32 I=0;I<2;++I)
    {
        auto* Model=I?Guardians[Fight.trial.boss].Get():Swordsman.Get();
        if(Model)
        {
            Model->Advance(Fight,Sample);
            Edges[I]=Model->Edge();
            for(int32 Side=0;Side<2;++Side)Soles[2*I+Side]=Model->Plant(Side);
        }
        else
        {
            Edges[I]=Oboro::Frame::bladeEdge(Sample.pose[I],I);
            for(int32 Side=0;Side<2;++Side)Soles[2*I+Side]=Oboro::RainTrace::plant(Fight,I,Side);
        }
    }
    History.record(Fight,Edges);
    Rain.record(Fight,Soles);
}

void AOboroDuel::SaveRun()
{
#if defined(PLATFORM_WASM) && PLATFORM_WASM
    if(bPlayback||bPractice||!Fight.result||bTestReplay||bTestHold||bReview)return;
    // Copy now while the engine owns the buffer. The browser never receives
    // a reference to mutable Wasm memory and never uploads on match end.
    MAIN_THREAD_EM_ASM({
        const desk=window.oboroTrials;
        if(desk){
            const ptr=Number($0)>>>2;
            desk.finish($2,$3,$4!==0,$5,$6,$7,$8,$9,
                $1===$5?HEAPU32.slice(ptr,ptr+$1):null);
        }
    },Tape.GetData(),Tape.Num(),Fight.trial.code(),FirstFrame,int32(bOpening),
      Cursor,Fight.result,Fight.parries,Fight.received,Fight.best);
#endif
}

bool AOboroDuel::TrialMenu(APlayerController* PC)
{
#if defined(PLATFORM_WASM) && PLATFORM_WASM
    const int32 Current=bPhoto?5:bMenu?3:bFinishWindow()?4:Fight.result?6:Fight.started?2:Fight.cinematic?7:1;
    // Only poll when an interactive panel can be on screen. Combat runs
    // without per-frame round trips to the browser's UI thread.
    if(Screen==Current&&!bPlayback&&(Current==2||Current==5||Current==6))return false;
    Screen=Current;
    const int Command=MAIN_THREAD_EM_ASM_INT({
        return window.oboroTrials?window.oboroTrials.tick($0,$1,$2,!!$3):0;
    },Current,Fight.trial.code(),Cursor,int32(bPlayback));
    if(bTrialHold!=(Command<0))
    {
        bTrialHold=Command<0;
        ApplyAudioPause();
        Queued=PrevHeld=0;
    }
    if(bTrialHold){TouchPress=TouchButtons=0;return true;}
    if(Command==1||Command==2||Command==3)
    {
        const bool bSeek=Command==3;
        if(bSeek&&!bPlayback)return false;
        const int Code=MAIN_THREAD_EM_ASM_INT({return window.oboroTrials.job.code;});
        bScrubbing=bSeek;
        BeginTrial(Code,Command!=1);
        bScrubbing=false;
        if(bPlayback)
        {
            if(!bSeek)
            {
                const int Count=MAIN_THREAD_EM_ASM_INT({return window.oboroTrials.job.controls.length;});
                if(Count<1||Count>Oboro::ReplayLimit){BeginTrial(Code,false);return true;}
                ExpectedResult=MAIN_THREAD_EM_ASM_INT({return window.oboroTrials.job.result;});
                Tape.SetNumUninitialized(Count);
                FirstFrame=float(MAIN_THREAD_EM_ASM_DOUBLE({return window.oboroTrials.job.clock;}));
                bOpening=MAIN_THREAD_EM_ASM_INT({
                    const job=window.oboroTrials.job;
                    HEAPU32.set(job.controls,Number($0)>>>2);
                    return job.opening?1:0;
                },Tape.GetData())!=0;
            }
            Fight.cinematic=bOpening;
            Fight.clock=FirstFrame;
            if(bSeek)
            {
                const int Target=MAIN_THREAD_EM_ASM_INT({return window.oboroTrials.job.at;});
                for(int32 I=0;I<FMath::Clamp(Target,0,Tape.Num())&&!Fight.result;++I)FixedStep(0);
                Fight.cues=0;
            }
        }
        Sample.build(Fight);Dress(0);View(0);Atmosphere(0);SyncScore();
        return true;
    }
    if(bPlayback)
    {
        PlayRate=Command==4?.5f:Command==5?2.f:1.f;
        // A successful replay must end on the recorded step and with the
        // recorded outcome. Never count a partial or imported run as a score.
        if((Cursor>0&&!Fight.started)||(Fight.result?
           (Cursor!=Tape.Num()||Fight.result!=ExpectedResult):Cursor>=Tape.Num()))
        {
            MAIN_THREAD_EM_ASM({window.oboroTrials.invalid();});
            BeginTrial(Fight.trial.code(),false);
            return true;
        }
        if(PC->WasInputKeyJustPressed(EKeys::M))ToggleSound();
    }
#else
    if(!bReview&&!bPhoto&&(!Fight.started||bMenu||bFinishWindow()))
    {
        const FKey Numbers[]={EKeys::One,EKeys::Two,EKeys::Three,EKeys::Four};
        for(int32 K=0;K<4;++K)
            if(PC->WasInputKeyJustPressed(Numbers[K]))
            {
                BeginTrial(K+4*Fight.trial.level,false);return true;
            }
        if(PC->WasInputKeyJustPressed(EKeys::Tab))
        {
            BeginTrial(Fight.trial.boss+4*((Fight.trial.level+1)%3),false);return true;
        }
    }
#endif
    return false;
}
