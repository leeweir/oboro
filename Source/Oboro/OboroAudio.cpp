#include "OboroMode.h"
#include "Components/AudioComponent.h"
#include "Kismet/GameplayStatics.h"
#include "Sound/SoundWave.h"
#include "Engine/World.h"

namespace OboroSFX
{
enum Cue { Unsheathe=Resolve+1, Cut, Deflect, Impact, Dodge, Step, Sever, Ring, Thunder, Spark, Eaves, PuddleA, PuddleB, PuddleC, PuddleD, Splash, Chime, Count };
static const TCHAR* Names[Count]={
    TEXT("Mist"),TEXT("Moon"),TEXT("Blood"),TEXT("Mirror"),TEXT("Resolve"),TEXT("Unsheathe"),TEXT("Cut"),TEXT("Deflect"),
    TEXT("Impact"),TEXT("Dodge"),TEXT("Step"),TEXT("Sever"),TEXT("Ring"),TEXT("Thunder"),TEXT("Spark"),
    TEXT("Eaves"),TEXT("PuddleA"),TEXT("PuddleB"),TEXT("PuddleC"),TEXT("PuddleD"),TEXT("Splash"),TEXT("Chime")
};
}
void AOboroDuel::SetupAudio()
{
    for(const TCHAR* Label:OboroSFX::Names)
    {
        USoundWave* Wave=LoadObject<USoundWave>(nullptr,*FString::Printf(TEXT("/Game/Oboro/Sound/%s.%s"),Label,Label));
        Sounds.Add(Wave);
    }
}
void AOboroDuel::ApplyAudioPause()
{
    const bool bPause=bPhoto||bMenu||bTrialHold;
    if(Score)Score->SetPaused(bPause);
    if(Ambience)Ambience->SetPaused(bPause);
}
OboroSFX::Timeline::Transition AOboroDuel::SyncScore()
{
    using namespace OboroSFX;
    const bool bAudible=!bMuted&&!bPhoto&&!bMenu&&!bTrialHold;
    const auto Transition=SoundState.sync(Fight,bAudible);
    if(Transition.changed&&Score)
    {
        if(bAudible)Score->FadeOut(.426f,0);
        else Score->Stop();
        Score=nullptr;
    }
    if(!bAudible)return Transition;
    if(Transition.level)
    {
#if WITH_EDITOR
        if(bFilm)CueSheet.Appendf(TEXT("quiet,%d,%d\n"),FilmIndex,SoundState.still?1:0);
#endif
        if(Score)Score->SetVolumeMultiplier(SoundState.musicLevel());
        if(Ambience)Ambience->SetVolumeMultiplier(SoundState.rainLevel());
    }
    if(!bFilm&&!Ambience&&Sounds[Eaves])
    {
        Ambience=UGameplayStatics::CreateSound2D(this,Sounds[Eaves],SoundState.rainLevel(),1.f,0.f,nullptr,false,false);
        if(Ambience)Ambience->FadeIn(.661f);
    }
    if(Transition.start)
    {
        const int32 Next=SoundState.phase;
#if WITH_EDITOR
        if(bFilm)CueSheet.Appendf(TEXT("song,%d,%s\n"),FilmIndex,Names[Next]);
#endif
        if(!bFilm&&Sounds[Next])
        {
            USoundWave* Song=Sounds[Next];
            Score=UGameplayStatics::CreateSound2D(this,Song,SoundState.musicLevel(),1.f,0.f,nullptr,false,true);
            if(Score)Score->FadeIn(.189f);
        }
    }
    return Transition;
}
void AOboroDuel::Audio()
{
    using namespace OboroSFX;
    const auto Transition=SyncScore();
    const int32 Contacts=SoundState.contacts(Rain);
    if(bMuted)return;
    const int32 Events=Fight.cues;
#if WITH_EDITOR
    if(bFilm&&(Events&(Oboro::Parry|Oboro::Cast|Oboro::Enrage|Oboro::Perfect|Oboro::Finish)))
        CueSheet.Appendf(TEXT("dip,%d,0\n"),FilmIndex);
#endif
    auto Play=[&](int32 Id,float Gain,float Pitch=1.f)
    {
#if WITH_EDITOR
        if(bFilm)
        {
            CueSheet.Appendf(TEXT("fx,%d,%s,%.6f,%.6f,%.5f\n"),FilmIndex,Names[Id],Gain,Pitch,
                Id==Cut||Id==Unsheathe?-.09f:Id==Impact||Id==Deflect?.085f:0.f);
            return;
        }
#endif
        if(Sounds[Id])UGameplayStatics::PlaySound2D(this,Sounds[Id],Gain*.708f,Pitch);
    };
    if(Transition.draw)Play(Unsheathe,.5f,1.068f);
    if(Transition.shadow)Play(Chime,.72f,1.41f);
    if(Transition.level&&SoundState.still)Play(Chime,.81f,.786f);
    if(Events&Oboro::Quickdraw)Play(Unsheathe,.827f,Fight.lastStand?.712f:.971f);
    if(Events&Oboro::Sever){Play(Ring,.74f,.64f);Play(Spark,.59f,.792f);}
    if(Events&Oboro::Mikiri){Play(Splash,.65f,1.24f);Play(Step,.91f,.73f);}
    if(Events&Oboro::BreakGuard)Play(Impact,.668f,.619f);
    if(Events&Oboro::Rift){Play(Splash,.549f,.548f);Play(Thunder,.553f,.59f);}
    if(Events&Oboro::EchoStrike)Play(Cut,.74f,.64f);
    if(Events&Oboro::Judgement){Play(Sever,1.01f,1.199f);Play(Impact,.79f,.672f);}
    const float Rate=Random.FRandRange(.925f,1.059f);
    if(Events&Oboro::Sheathe){Play(Ring,.49f,.849f);Play(Step,.53f,.82f);}
    if(Events&Oboro::Draw)Play(Unsheathe,.87f);
    if(Events&Oboro::Slash)Play(Cut,.63f,Rate*(Fight.oni.act==Oboro::Cleave?.744f:1.03f));
    if(Events&Oboro::Parry)
    {
        Play(Deflect,1.064f);Play(Impact,.744f,.803f);
    }
    else if(Events&Oboro::Block)Play(Ring,.642f,.744f);
    else if(Events&Oboro::Hit)
    {
        Play(Impact,.657f,Rate*(Fight.you.variant==2?.811f:1.073f));Play(Ring,.305f,Rate*1.157f);
    }
    else if(Events&Oboro::Hurt)Play(Impact,.841f,Rate*.671f);
    if(Events&Oboro::Dodge)Play(Dodge,.89f,1.102f);
    if(Events&Oboro::Perfect)Play(Unsheathe,.66f,.821f);
    if(Events&Oboro::Tell)Play(Fight.oni.variant==Oboro::BloodMoon?Thunder:Dodge,.422f,.88f);
    if(Events&Oboro::Glint)
    {
        if(Fight.feint)Play(Cut,.34f,1.42f);
        else if(Fight.oni.variant==Oboro::BloodMoon)Play(Thunder,.5f,1.44f);
        else Play(Spark,.68f,1.28f);
    }
    if(Events&Oboro::Cast)Play(Sever,.962f,.987f);
    if(Events&(Oboro::Enrage|Oboro::Finish))Play(Thunder,.913f,Events&Oboro::Finish?.69f:.783f);
    if(Events&Oboro::Emerge)Play(Unsheathe,.625f,.729f);
    for(int32 I=0;I<Oboro::RainTrace::Count;++I)
    {
        if((Contacts&(1<<I))&&Fight.started&&!Fight.result)
        {
            if(I==4)Play(Splash,.396f,Rate*(Fight.you.act==Oboro::Dash?1.266f:.96f));
            else
            {
                Play(PuddleA+I,I>=2?.197f:.249f,Rate*(I>=2?.872f:1.083f));
                Play(Step,I>=2?.22f:.186f,Rate*(I>=2?.784f:1.117f));
            }
        }
    }
    // Footsteps follow the actual swing of each foot, not a timer.
    if(Fight.started&&!Fight.result)
    {
        for(int32 I=0;I<4;++I)
        {
            const bool Enemy=I>=2;
            const float H=(Enemy?Fight.oni:Fight.you).feet.height[I%2];
            if(bStepSeen&&LastStep[I]>.012f&&H<=.012f)
                Play(Step,Enemy?.26f:.21f,Rate*(Enemy?.82f:1.07f));
            LastStep[I]=H;
        }
        bStepSeen=true;
    }
    else bStepSeen=false;
}
