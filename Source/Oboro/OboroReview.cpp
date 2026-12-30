#include "OboroMode.h"
#include "OboroFrostPlayer.h"
#include "Misc/Paths.h"
#include "HAL/FileManager.h"
#include "HAL/PlatformMisc.h"
#include "UnrealClient.h"
#if WITH_EDITOR
#include "Engine/GameViewportClient.h"
#include "Misc/Parse.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "ImageCore.h"
#include "ImageUtils.h"

// Capture the final game viewport, including HUD compositing, exactly once per
// simulated frame. The cue sheet is emitted by the same calls that play the game.
void AOboroDuel::StartFilm()
{
    int32 Slot=0;
    FParse::Value(FCommandLine::Get(),TEXT("OboroFilmSlot="),Slot);
    const FString Folder=Slot>0?FString::Printf(TEXT("Film-%d"),Slot):TEXT("Film");
    FilmDirectory=FPaths::ConvertRelativePathToFull(FPaths::ProjectSavedDir()/Folder);
    IFileManager::Get().MakeDirectory(*FilmDirectory,true);
    FParse::Value(FCommandLine::Get(),TEXT("OboroFrames="),FilmLength);
    FilmLength=FMath::Clamp(FilmLength,1,7200);
    FParse::Value(FCommandLine::Get(),TEXT("OboroFrostLens="),FrostLens);
    bFrostCheck=FParse::Param(FCommandLine::Get(),TEXT("OboroFrostCheck"));
    CaptureBinding=UGameViewportClient::OnScreenshotCaptured().AddUObject(this,&AOboroDuel::FilmFrame);
    bFilm=true;
}
// Editor-only inspection lenses. They ride the same live replay, with no
// substitution of actors, lighting, input, collision or combat time.
void AOboroDuel::ReviewLens(float Dt,FVector& CameraPos,FRotator& CameraAngle,float& Field,float& Focus)
{
    const float T=FilmIndex/60.f;
    const auto& B=Fight.oni;
    const float Yaw=B.feet.ready?B.feet.heading:B.facing;
    const FVector Pivot=Frost->GetComponentLocation();
    const FVector Target=Pivot+FVector(0,0,124);
    if(!bPortraitReady)
    {
        PortraitBase=Target;PortraitYaw=Yaw;bPortraitReady=true;
    }
    PortraitBase=FMath::Lerp(PortraitBase,Target,1.-FMath::Exp(-18.*Dt));
    PortraitBase=Target+(PortraitBase-Target).GetClampedToMaxSize(47.);
    PortraitYaw+=Oboro::angleDiff(PortraitYaw,Yaw)*(1.f-FMath::Exp(-6.2f*Dt));
    const float Sweep=Oboro::ease(T/4.9f);
    const bool bTight=FrostLens==2;
    const bool bOrbit=FrostLens==3;
    const bool bSpine=FrostLens==5;
    const float Azimuth=bTight?33.f-51.f*Sweep:bOrbit?174.f-214.f*Sweep:
        bSpine?-131.f+27.f*FMath::Sin(T*.67f):
        (FrostLens==4?-1.f:1.f)*(53.f+19.f*FMath::Sin(T*.62f));
    const float Heading=PortraitYaw+FMath::DegreesToRadians(Azimuth);
    const FVector View(FMath::Cos(Heading),FMath::Sin(Heading),0);
    const double Distance=bTight?187.+82.*Sweep:bOrbit?374.+61.*FMath::Cos(T):bSpine?458.+19.*FMath::Cos(.79*T):452.+27.*FMath::Cos(T*.53);
    const double Height=bTight?194.-31.*Sweep:bOrbit?137.-43.*FMath::Sin(T*.76):bSpine?157.+37.*FMath::Cos(.93*T):133.+34.*FMath::Cos(.53*T);
    const float Rise=B.act==Oboro::Ascend?FMath::Sin(UE_PI*B.progress()):0.f;
    const FVector Aim=PortraitBase+FVector(0,0,bTight?67.-27.*Sweep:bOrbit?-.5:3.+9.*Rise);
    CameraPos=PortraitBase+View*Distance+FVector(0,0,Height-124.);
    CameraAngle=(Aim-CameraPos).Rotation();
    Focus=FVector::Dist(CameraPos,bTight?Frost->Point(TEXT("head")):Aim);
    Field=bTight?22.5f+7.f*Sweep:bOrbit?38.3f:bSpine?36.9f:34.9f+Rise*2.f;
}

void AOboroDuel::FilmFrame(int32 Width,int32 Height,const TArray<FColor>& Pixels)
{
    const FString Path=FilmDirectory/FString::Printf(TEXT("%05d.jpg"),FilmIndex);
    const FImageView Shot(Pixels.GetData(),Width,Height);
    if(!FImageUtils::SaveImageByExtension(*Path,Shot,98))
    {
        UE_LOG(LogTemp,Error,TEXT("OBORO FILM could not save frame %d"),FilmIndex);
        FPlatformMisc::RequestExit(false);
        return;
    }
    if(FilmIndex%120==0)
        UE_LOG(LogTemp,Display,TEXT("OBORO FILM frame=%d %.3fs %dx%d"),FilmIndex,Fight.clock,Width,Height);
    if(bFrostCheck&&Frost&&Fight.trial.boss==Oboro::Yuki)
    {
        const auto& B=Fight.oni;
        FrostReport.Append({Fight.clock,Fight.elapsed,float(B.act),float(B.variant),B.time,B.duration,
            float(B.moveID),float(Fight.volley),float(Fight.result),B.hp,Fight.you.hp,float(Fight.cues),Fight.slow});
        for(const auto& Bone:Frost->GetComponentSpaceTransforms())
        {
            const auto P=Bone.GetLocation();const auto R=Bone.GetRotation();
            FrostReport.Append({float(P.X),float(P.Y),float(P.Z),float(R.X),float(R.Y),float(R.Z),float(R.W)});
        }
    }
    ++FilmIndex;
}
void AOboroDuel::EndFilm()
{
    UGameViewportClient::OnScreenshotCaptured().Remove(CaptureBinding);
    CueSheet.Appendf(TEXT("end,%d,60\n"),FilmIndex);
    FFileHelper::SaveStringToFile(CueSheet,*(FilmDirectory/TEXT("sound.csv")),FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
    UE_LOG(LogTemp,Display,TEXT("OBORO FILM complete %d/%d"),FilmIndex,FilmLength);
    if(!FrostReport.IsEmpty())
    {
        FFileHelper::SaveArrayToFile(TArrayView<const uint8>(reinterpret_cast<const uint8*>(FrostReport.GetData()),
            FrostReport.Num()*sizeof(float)),*(FilmDirectory/TEXT("frost.f32")));
        FrostReport.Empty();
    }
    bFilm=false;
}
#endif

void AOboroDuel::Review()
{
#if !UE_BUILD_SHIPPING
    if(!bReview)return;
#if WITH_EDITOR
    if(bFilm)
    {
        if(FilmIndex>=FilmLength)
        {
            EndFilm();bReview=false;
            FPlatformMisc::RequestExit(false);
        }
        else FScreenshotRequest::RequestScreenshot(false,true);
        return;
    }
#endif
    using Oboro::Stat;
    const float* S=Sample.stats;
    auto Frame=[&](int32 N,const TCHAR* Name,bool bReady)
    {
        const int32 Bit=1<<N;
        if(!bReady||(ReviewMask&Bit)!=0||FScreenshotRequest::IsScreenshotRequested())return;
        const FString Directory=FPaths::ConvertRelativePathToFull(FPaths::ProjectSavedDir()/
            (Fight.trial.code()!=4?FString::Printf(TEXT("Trial-%d"),Fight.trial.code()):FString(bTestHold?TEXT("ReviewLoss"):TEXT("Review"))));
        IFileManager::Get().MakeDirectory(*Directory,true);
        const FString File=Directory/FString::Printf(TEXT("%02d-%s.png"),N,Name);
        FScreenshotRequest::RequestScreenshot(File,false,false);
        UE_LOG(LogTemp,Display,TEXT("OBORO FRAME %s frame=%d clock=%.3f"),*File,RenderCount,S[Stat::Clock]);
        ReviewMask|=Bit;
    };
    Frame(0,TEXT("Draw"),S[Stat::IntroTime]>.645f);
    Frame(1,TEXT("Fox"),S[Stat::IntroTime]>1.39f);
    Frame(2,TEXT("Oni"),S[Stat::IntroTime]>2.19f);
    Frame(3,TEXT("Shrine"),!Fight.started&&!Fight.cinematic&&S[Stat::Clock]>4.704f);
    Frame(4,TEXT("Spirit"),Fight.you.act==Oboro::Art&&S[Stat::PlayerProgress]>.454f);
    Frame(5,TEXT("Slash"),Fight.you.act==Oboro::Cut&&S[Stat::PlayerProgress]>.424f);
    Frame(6,TEXT("Warning"),Fight.oni.act==Oboro::Windup&&S[Stat::BossProgress]>.71f);
    Frame(7,TEXT("Counter"),Fight.parryFX>0&&Fight.parryFX<.537f);
    Frame(8,TEXT("Asura"),S[Stat::ChangeTime]>1.223f);
    Frame(9,TEXT("Peril"),Fight.oni.act==Oboro::Windup&&Fight.oni.variant==Oboro::BloodMoon&&S[Stat::BossProgress]>.618f);
    Frame(10,TEXT("Finish"),S[Stat::EndTime]>.241f);
    Frame(11,TEXT("Resolve"),S[Stat::EndTime]>1.43f);
    Frame(13,TEXT("Sheathe"),S[Stat::Result]>0&&S[Stat::EndTime]>2.416f);
    Frame(14,TEXT("Bow"),S[Stat::Result]>0&&S[Stat::EndTime]>3.478f);
    Frame(15,TEXT("Iaido"),Fight.you.act==Oboro::Prepare&&Fight.chargeLevel()>.928f);
    Frame(16,TEXT("Sever"),Fight.severAge>.07f&&Fight.severAge<.138f);
    Frame(17,TEXT("Impale"),Fight.you.act==Oboro::Impale&&Fight.you.progress()>.417f);
    Frame(18,TEXT("Mirror"),Fight.mirror&&Fight.change>1.979f);
    Frame(19,TEXT("Echo"),S[Stat::EchoT]>.664f);
    Frame(20,TEXT("Still"),Fight.lastStand&&Fight.judgementAge>.71f);
    Frame(21,TEXT("Judgement"),Fight.finalTime>Oboro::LastImpact+.073f);
    Frame(22,TEXT("Mikiri"),Fight.stepAge>.029f&&Fight.stepAge<.091f);
    Frame(23,TEXT("Realm"),Fight.mirror&&Fight.change==0&&Fight.oni.act==Oboro::Windup);
    Frame(24,TEXT("Break"),Fight.breakTime>0&&Fight.breakTime<1.44f);
    Frame(25,TEXT("Lane"),S[Stat::EchoT]>.38f);
    Frame(27,TEXT("Signature"),S[Stat::SpellT]>.57f);
    Frame(28,TEXT("Impact"),Fight.burstAge>.042f&&Fight.burstAge<.12f);
    Frame(29,TEXT("Flurry"),Fight.volley>0&&S[Stat::SpellT]>.72f);
    Frame(30,TEXT("Descent"),S[Stat::SpellT]>.93f);
    Frame(26,TEXT("Unsealed"),Fight.mirror&&Fight.seals>=2&&!Fight.lastStand);
    if(bFinishWindow())
    {
        ++ReviewTail;
        Frame(12,TEXT("Result"),ReviewTail>31);
    }
    if(ReviewTail>38||RenderCount>60*100)
    {
        UE_LOG(LogTemp,Display,TEXT("OBORO REVIEW COMPLETE mask=%d rendered=%d result=%d"),ReviewMask,RenderCount,Fight.result);
        UE_LOG(LogTemp,Display,TEXT("OBORO FX create/update energy=%d/%d glow=%d/%d leaves=%d/%d"),
            EnergyBatch.Creates,EnergyBatch.Updates,GlowBatch.Creates,GlowBatch.Updates,LeafBatch.Creates,LeafBatch.Updates);
        bReview=false;
        FPlatformMisc::RequestExit(false);
    }
#endif
}
