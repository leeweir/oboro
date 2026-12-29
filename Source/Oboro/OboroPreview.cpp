#include "OboroPreview.h"
#include "OboroMode.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Components/SceneComponent.h"
#include "Engine/World.h"
#if WITH_EDITOR
#include "Misc/CoreDelegates.h"
#endif

AOboroPreview::AOboroPreview()
{
#if WITH_EDITORONLY_DATA
    bIsEditorOnlyActor=true;
    PrimaryActorTick.bCanEverTick=false;
#endif
    SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("Shot")));
}
#if WITH_EDITOR
// Editor worlds stop ticking when viewport realtime is off. A frame delegate
// also runs in a paused viewport and keeps construction out of map loading.
void AOboroPreview::PostRegisterAllComponents()
{
    Super::PostRegisterAllComponents();
    if(!PreviewBinding.IsValid()&&!IsRunningCommandlet()&&GIsEditor&&!IsTemplate())
        PreviewBinding=FCoreDelegates::OnEndFrame.AddUObject(this,&AOboroPreview::SyncPreview);
}
void AOboroPreview::PostUnregisterAllComponents()
{
    if(PreviewBinding.IsValid())
    {
        FCoreDelegates::OnEndFrame.Remove(PreviewBinding);
        PreviewBinding.Reset();
    }
    Super::PostUnregisterAllComponents();
}
void AOboroPreview::Destroyed()
{
    if(IsValid(Tableau))Tableau->Destroy();
    Super::Destroyed();
}
void AOboroPreview::SyncPreview()
{
    if(IsEngineExitRequested()||IsActorBeingDestroyed()||!IsValid(Shot))return;
    UWorld* World=GetWorld();
    if(!World||World->WorldType!=EWorldType::Editor||World->bIsTearingDown||!World->Scene)return;
    if(!IsValid(Tableau))
    {
        FActorSpawnParameters Options;
        Options.Owner=this;
        Options.ObjectFlags=RF_Transient|RF_TextExportTransient|RF_DuplicateTransient;
        Options.bTemporaryEditorActor=true;
        Options.bHideFromSceneOutliner=true;
        Tableau=GetWorld()->SpawnActor<AOboroDuel>(FVector::ZeroVector,FRotator::ZeroRotator,Options);
        if(!Tableau)return;
        Tableau->bIsEditorOnlyActor=true;
        Tableau->SetupStage();
        LastFrame=-1;
    }
    if(!Tableau->bLive||LastFrame==FrameNumber)return;
    AOboroDuel& D=*Tableau;
    D.RestartMatch();
    D.bTestReplay=true;
    D.Fight.cinematic=true;
    D.Random.Initialize(501739);
    constexpr float Step=1.f/120.f;
    for(int32 I=0;I<4*FrameNumber;++I)
    {
        int32 Held=0;
        float X=0,Y=0;
        D.Rehearse(Step,Held,X,Y);
        D.Fight.step(Step,X,Y,D.Queued,Held);
        D.Queued=0;
        D.History.record(D.Fight);D.Rain.record(D.Fight);
        D.Fight.cues=0;
    }
    D.Sample.build(D.Fight);D.Dress(0);D.View(0);D.Atmosphere(0);
    if(IsValid(Shot))
    {
        Shot->SetActorLocationAndRotation(D.Lens->GetComponentLocation(),D.Lens->GetComponentRotation());
        UCameraComponent* Capture=Shot->GetCameraComponent();
        Capture->SetAspectRatio(D.Lens->AspectRatio);
        Capture->SetFieldOfView(D.Lens->FieldOfView);
        Capture->PostProcessSettings=D.Lens->PostProcessSettings;
    }
    LastFrame=FrameNumber;
}
#endif
