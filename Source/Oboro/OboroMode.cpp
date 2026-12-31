#include "OboroMode.h"
#include "OboroGuardian.h"
#include "OboroFrostPlayer.h"
#include "OboroLayout.h"
#include "OboroSpace.h"
#include "AudioDevice.h"
#include "Camera/CameraComponent.h"
#include "Components/AudioComponent.h"
#include "Components/SceneComponent.h"
#include "Components/InputComponent.h"
#include "Engine/Engine.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "InputCoreTypes.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "UnrealClient.h"
#if WITH_EDITOR
#include "AssetCompilingManager.h"
#endif
#if defined(PLATFORM_WASM) && PLATFORM_WASM
#include <emscripten/emscripten.h>
#elif PLATFORM_MAC
#include "IPixelStreaming2Module.h"
#include "IPixelStreaming2Streamer.h"
#endif

AOboroMode::AOboroMode()
{
    DefaultPawnClass=AOboroDuel::StaticClass();
    HUDClass=AOboroCanvas::StaticClass();
    bStartPlayersAsSpectators=false;
}
AOboroDuel::AOboroDuel()
{
    PrimaryActorTick.bCanEverTick=true;
    PrimaryActorTick.TickGroup=TG_PostPhysics;
    USceneComponent* Anchor=CreateDefaultSubobject<USceneComponent>(TEXT("Sanctuary"));
    SetRootComponent(Anchor);
    Lens=CreateDefaultSubobject<UCameraComponent>(TEXT("CinemaCamera"));
    Lens->SetupAttachment(Anchor);
    Lens->bConstrainAspectRatio=false;
    Lens->bUsePawnControlRotation=false;
    Lens->PostProcessBlendWeight=1.f;
    bUseControllerRotationYaw=false;
    bUseControllerRotationPitch=false;
    SetCanBeDamaged(false);
}
void AOboroDuel::BeginPlay()
{
    Super::BeginPlay();
    SetActorLocationAndRotation(FVector::ZeroVector,FRotator::ZeroRotator);
    bSkipMovies=FParse::Param(FCommandLine::Get(),TEXT("OboroQuick"));
    bControlsOnScreen=FParse::Param(FCommandLine::Get(),TEXT("OboroTouch"));
#if !UE_BUILD_SHIPPING
    bReview=FParse::Param(FCommandLine::Get(),TEXT("OboroReview"));
    bTestReplay=FParse::Param(FCommandLine::Get(),TEXT("OboroReplay"))||bReview;
    bTestHold=FParse::Param(FCommandLine::Get(),TEXT("OboroHold"));
    if(bTestHold)bTestReplay=false;
#endif
#if WITH_EDITOR
    if(bReview&&FParse::Param(FCommandLine::Get(),TEXT("OboroFilm")))StartFilm();
#endif
    bMuted=!bFilm&&FParse::Param(FCommandLine::Get(),TEXT("NoSound"));
    bStream=FParse::Param(FCommandLine::Get(),TEXT("OboroStream"));
    bWaitForViewer=bStream;
    if(bStream&&GEngine)GEngine->SetMaxFPS(60.f);
#if defined(PLATFORM_WASM) && PLATFORM_WASM
    bWaitForViewer=true;
    bControlsOnScreen=MAIN_THREAD_EM_ASM_INT({
        return window.matchMedia('(pointer: coarse)').matches ? 1 : 0;
    })!=0;
#endif
    int32 Code=0;
    FParse::Value(FCommandLine::Get(),TEXT("OboroTrial="),Code);
    Fight=Oboro::Match(Oboro::Trial::decode(Code));
    Fight.cinematic=!bSkipMovies;
    SetupStage();
    SetupAudio();
    Sample.build(Fight);
    if(bLive){Dress(0);View(0);Atmosphere(0);}
    if(APlayerController* PC=Cast<APlayerController>(GetController()))Configure(PC);
    UE_LOG(LogTemp,Display,TEXT("OBORO READY live=%d joints=%d lights=%d"),bLive,Joints.Num(),Lanterns.Num());
}
void AOboroDuel::SetupPlayerInputComponent(UInputComponent* PlayerInputComponent)
{
    Super::SetupPlayerInputComponent(PlayerInputComponent);
    PlayerInputComponent->BindTouch(IE_Pressed,this,&AOboroDuel::OnFingerDown);
}
void AOboroDuel::OnFingerDown(ETouchIndex::Type Finger,FVector Position)
{
    // Both ends of a short tap can arrive between two game ticks. Preserve
    // the edge even if GetInputTouchState already reports the finger up.
    const int32 Index=int32(Finger);
    if(bWaitForViewer||Index<0||Index>=5)return;
    TouchStart[Index]=FVector2D(Position.X,Position.Y);
    TouchPress|=1<<Index;
    bControlsOnScreen=true;
}
void AOboroDuel::Configure(APlayerController* PC)
{
    PC->bShowMouseCursor=true;
    PC->bEnableClickEvents=false;
    PC->bEnableTouchEvents=true;
    FInputModeGameAndUI Mode;
    Mode.SetLockMouseToViewportBehavior(EMouseLockMode::DoNotLock);
    Mode.SetHideCursorDuringCapture(false);
    PC->SetInputMode(Mode);
    PC->SetViewTarget(this);
    bPrepared=true;
}
void AOboroDuel::EndPlay(const EEndPlayReason::Type Reason)
{
    if(Ambience)Ambience->Stop();
    if(Score)Score->Stop();
    if(bMixSilenced)SetMixMuted(false);
#if WITH_EDITOR
    if(bFilm)EndFilm();
#endif
    Super::EndPlay(Reason);
}
FVector AOboroDuel::LabelPosition() const
{
    if(Frost&&Fight.trial.boss==Oboro::Yuki)
        return Frost->GetComponentLocation()+FVector(0,0,258);
    if(const auto* Model=Guardians[Fight.trial.boss].Get())
        return Model->Point(Oboro::Ward::Skull)+FVector(0,0,Fight.trial.boss==Oboro::Tengu?49:67);
    return Joints.IsValidIndex(Oboro::BoneCount)?
        Joints[Oboro::BoneCount]->GetComponentLocation()+FVector(0,0,152):FVector::ZeroVector;
}
void AOboroDuel::RestartMatch()
{
#if defined(PLATFORM_WASM) && PLATFORM_WASM
    if(!bPlayback&&!bPractice)MAIN_THREAD_ASYNC_EM_ASM({window.dispatchEvent(new CustomEvent('oboro-duel',{detail:'restart'}));});
#endif
    Fight=Oboro::Match(Fight.trial);Fight.cinematic=false;Fight.practice=bPractice;Fight.practiceDrill=PracticeDrill;
    if(Frost)Frost->ResetPose();
    if(Swordsman)Swordsman->ResetPose();
    if(Guardians[Fight.trial.boss])Guardians[Fight.trial.boss]->ResetPose();
    if(Shade){Shade->ResetPose();Shade->SetVisibility(false);}
    Cursor=0;Screen=-1;
    if(!bScrubbing)Tape.Reset();
    Remainder=Recoil=Flash=ReplayLock=0;
    Queued=PrevHeld=0;bMenu=bPhoto=bClean=false;
    Sample.build(Fight);
    Embers.Reset();History=Oboro::BladeHistory{};Rain=Oboro::RainTrace{};
    if(Score){Score->Stop();Score=nullptr;}
    SoundState=OboroSFX::Timeline{};
    if(Ambience)Ambience->SetVolumeMultiplier(bMuted?0.f:SoundState.rainLevel());
    ApplyAudioPause();
    UE_LOG(LogTemp,Display,TEXT("OBORO RESTART"));
}
void AOboroDuel::TogglePause()
{
    if(Fight.result)return;
    bMenu=!bMenu;
    ApplyAudioPause();
    Queued=0;PrevHeld=0;
}
void AOboroDuel::TogglePractice()
{
    if(bPlayback||Fight.result)return;
    bPractice=!bPractice;
    if(!bPractice)PracticeDrill=0;
    RestartMatch();
}
void AOboroDuel::CyclePracticeDrill()
{
    if(!bPractice||bPlayback||Fight.result)return;
    const bool bWasMenu=bMenu;
    PracticeDrill=(PracticeDrill+1)%4;
    RestartMatch();
    if(bWasMenu){bMenu=true;ApplyAudioPause();}
}
void AOboroDuel::ToggleSound()
{
    bMuted=!bMuted;
    SetMixMuted(bMuted);
    // The result screen doesn't advance the simulation or call Audio().
    SyncScore();
    ApplyAudioPause();
}
void AOboroDuel::SetMixMuted(bool bSilent)
{
    // A paused voice can emit its stop ramp when a phase change retires it.
    // Mute the standalone game's mix, including fading voices and effects.
    // In PIE the audio device can be shared with the editor.
    if(GetWorld()->WorldType==EWorldType::Game)
    {
        if(FAudioDevice* Device=GetWorld()->GetAudioDeviceRaw())
        {
            Device->SetTransientPrimaryVolume(bSilent?0.f:1.f);
            bMixSilenced=bSilent;
            if(bSilent)return;
        }
    }
    if(Score)Score->SetVolumeMultiplier(bSilent?0.f:SoundState.musicLevel());
    if(Ambience)Ambience->SetVolumeMultiplier(bSilent?0.f:SoundState.rainLevel());
}
void AOboroDuel::RequestFullscreen(APlayerController* PC)
{
#if defined(PLATFORM_WASM) && PLATFORM_WASM
    MAIN_THREAD_ASYNC_EM_ASM({window.dispatchEvent(new Event('oboro-fullscreen'));});
#else
    if(!bStream){PC->ConsoleCommand(TEXT("fullscreen"),false);return;}
#if PLATFORM_MAC
    if(IPixelStreaming2Module::IsAvailable())
    {
        IPixelStreaming2Module& Module=IPixelStreaming2Module::Get();
        if(auto Streamer=Module.FindStreamer(Module.GetDefaultStreamerID()))
            Streamer->SendAllPlayersMessage(TEXT("Response"),TEXT("oboro-fullscreen"));
    }
#endif
#endif
}
void AOboroDuel::Input(APlayerController* PC,float& Side,float& Forward,int32& Held)
{
    auto Down=[PC](const FKey& Key){return PC->IsInputKeyDown(Key);};
    auto Click=[PC](const FKey& Key){return PC->WasInputKeyJustPressed(Key);};
    auto Action=[&](const FKey& Key,int32 Bit)
    {
        if(Down(Key))Held|=Bit;
        if(Click(Key)){Queued|=Bit;bPad=Key.IsGamepadKey();}
    };
    if(!bMenu&&!bFinishWindow()&&(Click(EKeys::C)||Click(EKeys::Gamepad_Special_Left))){TogglePhoto();return;}
    if(Click(EKeys::P)||Click(EKeys::Escape)||Click(EKeys::Gamepad_Special_Right))TogglePause();
    if(Click(EKeys::M))ToggleSound();
#if !defined(PLATFORM_WASM) || !PLATFORM_WASM
    if(!bStream&&Click(EKeys::F))PC->ConsoleCommand(TEXT("fullscreen"),false);
#endif
    if(Click(EKeys::Enter))
    {
        if(bMenu)TogglePause();
        else if(bFinishWindow())RestartMatch();
        else Fight.cinematic=false;
    }
    if((bMenu||bFinishWindow())&&(Click(EKeys::R)||Click(EKeys::Gamepad_FaceButton_Bottom)))RestartMatch();
    if(bMenu&&Click(EKeys::T))TogglePractice();
    if(bMenu&&bPractice&&Click(EKeys::G))CyclePracticeDrill();
    int32 Width=0,Height=0;
    PC->GetViewportSize(Width,Height);
    const FOboroLayout Layout(float(FMath::Max(Width,1)),float(FMath::Max(Height,1)),bControlsOnScreen);
    TouchButtons=0;
    StickOffset=FVector2D::ZeroVector;
    auto Pointer=[&](FVector2D Position,bool bPressed,bool bTouch)
    {
        if(bPressed)bPad=false;
        if(bMenu||bFinishWindow())
        {
            if(!bPressed)return;
            FVector2D Mid(Width*.5,Height*.5);
            float dx=float(FMath::Abs(Position.X-Mid.X))/Layout.Scale;
            float dy=float(Position.Y-Mid.Y)/Layout.Scale;
            if(dx<173)
            {
                if(bMenu&&dy>70&&dy<153)TogglePause();
                else if((bMenu&&dy>=153&&dy<237)||(bFinishWindow()&&dy>52&&dy<166))RestartMatch();
                else if(bMenu&&dy>=237&&dy<321)TogglePractice();
                else if(bMenu&&bPractice&&dy>=321&&dy<405)CyclePracticeDrill();
            }
            return;
        }
        if(Fight.result||bPhoto)return;
        if(Fight.lastStand)
        {
            Held|=Oboro::Strike;
            if(bPressed)Queued|=Oboro::Strike;
            return;
        }
        if(Fight.cinematic&&Position.X>Width*.776&&Position.Y>Height*.79)
        {
            if(bPressed)Fight.cinematic=false;
            return;
        }
        // Only the toolbar actually painted on the last HUD frame is clickable.
        for(int32 K=0;bToolbarVisible&&K<4;++K)
        {
            if(Layout.On(Position,Layout.Option(K),bControlsOnScreen?37.f:26.f))
            {
                if(bPressed)
                {
                    if(K==0)TogglePause();
                    else if(K==1)RequestFullscreen(PC);
                    else if(K==2)ToggleSound();
                    else if(!bMenu)
                    {
                        TogglePhoto();
                        bWaitForPhotoRelease=true;
                    }
                }
                return;
            }
        }
        constexpr int32 Abilities[]={Oboro::Strike,Oboro::Deflect,Oboro::Evade,Oboro::Special,Oboro::Heavy};
        for(int32 K=0;K<5;++K)
        {
            if(Layout.On(Position,Layout.Skill(K),Layout.SkillRadius(K)))
            {
                TouchButtons|=1<<K;
                Held|=Abilities[K];
                if(bPressed)Queued|=Abilities[K];
                return;
            }
        }
        if((bTouch||bControlsOnScreen)&&Position.X<Width*.44)
        {
            const FVector2D Vector=(Position-Layout.Stick())/(72.*Layout.Scale);
            StickOffset=Vector/FMath::Max(1.,Vector.Size());
            Side+=float(StickOffset.X);
            Forward-=float(StickOffset.Y);
        }
        else
        {
            Held|=Oboro::Strike;
            if(bPressed)Queued|=Oboro::Strike;
        }
    };
    for(int32 I=0;I<5;++I)
    {
        float X=0,Y=0;
        bool bTouch=false;
        PC->GetInputTouchState(ETouchIndex::Type(I),X,Y,bTouch);
        int32 Mask=1<<I;
        if(TouchPress&Mask)Pointer(TouchStart[I],true,true);
        else if(bTouch){bControlsOnScreen=true;Pointer(FVector2D(X,Y),!(TouchState&Mask),true);}
        if(bTouch)TouchState|=Mask;
        else TouchState&=~Mask;
    }
    const bool bLeft=Click(EKeys::LeftMouseButton);
    if(!TouchPress&&!TouchState&&(bLeft||Down(EKeys::LeftMouseButton)))
    {
        float X=0,Y=0;
        if(PC->GetMousePosition(X,Y))Pointer(FVector2D(X,Y),bLeft,false);
    }
    if(bMenu||bPhoto||Fight.result)return;
    Action(EKeys::J,Oboro::Strike);Action(EKeys::K,Oboro::Deflect);Action(EKeys::RightMouseButton,Oboro::Deflect);
    Action(EKeys::SpaceBar,Oboro::Evade);Action(EKeys::LeftShift,Oboro::Evade);Action(EKeys::RightShift,Oboro::Evade);
    Action(EKeys::Q,Oboro::Special);Action(EKeys::L,Oboro::Heavy);
    Action(EKeys::Gamepad_RightShoulder,Oboro::Heavy);
    Action(EKeys::Gamepad_FaceButton_Left,Oboro::Strike);Action(EKeys::Gamepad_LeftShoulder,Oboro::Deflect);
    Action(EKeys::Gamepad_FaceButton_Bottom,Oboro::Evade);Action(EKeys::Gamepad_FaceButton_Top,Oboro::Special);
    Side+=float(Down(EKeys::D)||Down(EKeys::Right))-float(Down(EKeys::A)||Down(EKeys::Left));
    Forward+=float(Down(EKeys::W)||Down(EKeys::Up))-float(Down(EKeys::S)||Down(EKeys::Down));
    const float StickX=PC->GetInputAnalogKeyState(EKeys::Gamepad_LeftX);
    const float StickY=PC->GetInputAnalogKeyState(EKeys::Gamepad_LeftY);
    if(FMath::Abs(StickX)+FMath::Abs(StickY)>.1f)bPad=true;
    else if(Side!=0||Forward!=0)bPad=false;
    Side+=StickX;Forward+=StickY;
    Queued|=Held&~PrevHeld;
    PrevHeld=Held;
}
void AOboroDuel::Rehearse(float Step,int32& Held,float& X,float& Y)
{
    if(!(bTestReplay||bTestHold)||Fight.cinematic||Fight.clock<=4.94f)return;
    Held=Oboro::Strike;X=Y=0;
    if(bTestHold)return;
    const auto& B=Fight.oni;
    const float TimeToHit=Fight.casting()?Fight.timeToBurst():B.act==Oboro::Windup?B.duration-B.time+Oboro::cleaveAt(B.variant):
        B.act==Oboro::Cleave&&!B.landed?Oboro::cleaveAt(B.variant)-B.time:-1;
    ReplayLock-=Step;
    const bool bReady=TimeToHit>0&&TimeToHit<=FMath::Min(.193f,Fight.trial.parry()-.033f);
    const int32 Frame=FMath::RoundToInt(Fight.elapsed*120);
    if(Fight.lastStand)
    {
        Held=0;
        if(Fight.judgementAge>.974f&&Fight.finalTime==0)Queued=Oboro::Strike;
    }
    else if(Fight.casting()&&Fight.trial.boss!=Oboro::Raijin)
    {
        const float T=Fight.warning();
        if(T>=0)
        {
            X=Fight.centreMark.dot(Fight.markLine.right())>0?1.f:-1.f;
            if(T>.12f&&T<.88f)Held=0;
            if(T>.235f&&T<.47f&&Fight.cooldown<=0&&Fight.energy>=24)Queued=Oboro::Evade;
        }
    }
    else if(Fight.shadowLive()&&Fight.echoAge<=Oboro::ShadowDelay)
    {
        Held=0;
        const float T=Fight.echoAge/Oboro::ShadowDelay;
        if(T>.199f&&T<.611f)
            X=Fight.echoTarget.dot(Fight.echoAxis.right())>0?1.f:-1.f;
        if(T>.31f&&T<.46f&&Fight.cooldown<=0&&Fight.energy>=24)Queued=Oboro::Evade;
    }
    else if(bReady&&ReplayLock<=0)
    {
        Queued=B.variant==Oboro::BloodMoon||B.variant==Oboro::Spear?Oboro::Evade:Oboro::Deflect;
        if(B.variant==Oboro::Spear||Fight.casting())Y=1;
        ReplayLock=.46f;
    }
    else if(Fight.breakTime>0&&Fight.breakTime<1.36f)
    {
        Held=0;
        if(Frame%14==0)Queued=Oboro::Strike;
    }
    else if(!Fight.draws&&Fight.elapsed<2)
    {
        if(Fight.you.act==Oboro::Idle)Queued=Oboro::Heavy;
        Held=Fight.chargeLevel()>=1?0:Oboro::Heavy;
    }
    else if(!bReady&&Fight.focus>=100&&!Fight.change&&Frame%12==0)Queued=Oboro::Special;
}
void AOboroDuel::Tick(float DeltaTime)
{
    Super::Tick(DeltaTime);
    APlayerController* PC=Cast<APlayerController>(GetController());
    if(!PC||!PC->IsLocalController()||!bLive)return;
    if(!bPrepared)Configure(PC);
#if defined(PLATFORM_WASM) && PLATFORM_WASM
    // StartMode=Click loads and warms the level underneath the cover. Keep the
    // opening shot at frame zero until the cover has actually left the screen.
    if(bWaitForViewer)
    {
        const int Entered=MAIN_THREAD_EM_ASM_INT({
            return !document.body || document.body.dataset.cover === 'lifted'
                || new URL(location.href).searchParams.get('harness') === '1' ? 1 : 0;
        });
        if(!Entered)return;
        bWaitForViewer=false;
        return;
    }
#endif
    if(bStream)
    {
        // First video + data channel are ready. Don't spend the prologue negotiating WebRTC.
        if(PC->WasInputKeyJustPressed(EKeys::I)||PC->IsInputKeyDown(EKeys::I))
        {
            if(bWaitForViewer)UE_LOG(LogTemp,Display,TEXT("OBORO VIEWER READY"));
            bWaitForViewer=false;
        }
        if(bWaitForViewer)return;
        if(PC->WasInputKeyJustPressed(EKeys::U)&&Fight.started&&!bPhoto&&!bMenu&&!Fight.result)TogglePause();
    }
    if(TrialMenu(PC))return;
    float X=0,Y=0;
    int32 Held=0;
    if(bPhoto){Photograph(PC,DeltaTime);TouchPress=0;return;}
#if WITH_EDITOR
    // The editor can still be resolving default grid materials on the first
    // tick. Let the render thread draw a few fully resident frames to settle
    // temporal AA, shadows and the secondary reflection before recording.
    if(bReview&&ReviewWarmup>0)
    {
        if(ReviewWarmup==16)FAssetCompilingManager::Get().FinishAllCompilation();
        --ReviewWarmup;
        View(0);
        return;
    }
    if(bFilm&&FScreenshotRequest::IsScreenshotRequested())return;
#endif
    if(!bReview&&!bPlayback)Input(PC,X,Y,Held);
    TouchPress=0;
    if(bPhoto)return;
    if(bFinishWindow()&&bReview){Review();return;}
    if(bMenu||bFinishWindow())return;
    float Dt=bReview?1.f/60.f:FMath::Min(DeltaTime,.1f);
    Dt*=PlayRate;
    Remainder+=Dt;
    constexpr float Step=1.f/120;
#if defined(PLATFORM_WASM) && PLATFORM_WASM
    const bool bHadStarted=Fight.started;
#endif
    while(Remainder>=Step)
    {
#if !UE_BUILD_SHIPPING
        Rehearse(Step,Held,X,Y);
#endif
        FixedStep(Oboro::packInput(X,Y,Queued,Held));
        Remainder-=Step;Queued=0;
    }
    Sample.build(Fight);
    const int32 Events=Fight.cues;
#if defined(PLATFORM_WASM) && PLATFORM_WASM
    // UI milestones only. Announce state changes once after the fixed steps.
    // No network calls, input events or timing data leave the game thread.
    if(!bPlayback&&!bPractice)
    {
    if(!bHadStarted&&Fight.started)
        MAIN_THREAD_ASYNC_EM_ASM({window.dispatchEvent(new CustomEvent('oboro-duel',{detail:'start'}));});
    if(Events&Oboro::Enrage)
        MAIN_THREAD_ASYNC_EM_ASM({window.dispatchEvent(new CustomEvent('oboro-duel',{detail:'blood-moon'}));});
    if(Events&Oboro::Rift)
        MAIN_THREAD_ASYNC_EM_ASM({window.dispatchEvent(new CustomEvent('oboro-duel',{detail:'mirror'}));});
    if(Events&Oboro::Judgement)
        MAIN_THREAD_ASYNC_EM_ASM({window.dispatchEvent(new CustomEvent('oboro-duel',{detail:'finisher'}));});
    if(Events&Oboro::Finish)
        MAIN_THREAD_ASYNC_EM_ASM({window.dispatchEvent(new CustomEvent('oboro-duel',{detail:$0>0?'win':'loss'}));},Fight.result);
    }
#endif
    if(Events&Oboro::Rift)UE_LOG(LogTemp,Display,TEXT("OBORO MIRROR time=%.2f arms=%d"),Fight.elapsed,Fight.armMask);
    if(Events&Oboro::Judgement)UE_LOG(LogTemp,Display,TEXT("OBORO FINISHER time=%.2f seals=%d"),Fight.elapsed,Fight.seals);
    if(Events&Oboro::Enrage)UE_LOG(LogTemp,Display,TEXT("OBORO ECLIPSE time=%.2f"),Fight.elapsed);
    if(Events&Oboro::Finish)
    {
        SaveRun();
        UE_LOG(LogTemp,Display,TEXT("OBORO END result=%d time=%.2f hp=%.0f parries=%d evades=%d"),Fight.result,Fight.elapsed,Fight.you.hp,Fight.parries,Fight.evades);
    }
    Dress(Dt);View(Dt);Atmosphere(Dt);Audio();
    if(bReview)Review();
    Fight.cues=0;++RenderCount;
}
