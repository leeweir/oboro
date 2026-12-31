#pragma once
#include "CoreMinimal.h"
#include "GameFramework/GameModeBase.h"
#include "GameFramework/HUD.h"
#include "GameFramework/Pawn.h"
#include "OboroAssembly.h"
#include "OboroBatch.h"
#include "BladeHistory.h"
#include "RainTrace.h"
#include "Sigils.h"
#include "Spirit.h"
#include "Ruins.h"
#include "OboroPhoto.h"
#include "OboroSoundState.h"
#include "OboroMode.generated.h"

class UOboroFrostPlayer;
class UOboroGuardian;
class UCameraComponent;
class UMaterialInstanceDynamic;
class UProceduralMeshComponent;
class UPointLightComponent;
class UDirectionalLightComponent;
class UExponentialHeightFogComponent;
class USceneCaptureComponent2D;
class UTextureRenderTarget2D;
class UAudioComponent;
class USoundWave;

UCLASS()
class OBORO_API AOboroMode : public AGameModeBase
{
    GENERATED_BODY()
public:
    AOboroMode();
};

struct FOboroSpark
{
    FVector Start = FVector::ZeroVector;
    FVector Velocity = FVector::ZeroVector;
    float Age = 0;
    float Life = 0;
    float Length = 0;
    FColor Color = FColor::White;
};

struct FOboroFoliage
{
    FVector Origin = FVector::ZeroVector;
    float Scale = 1;
    float Speed = 1;
    FColor Color = FColor::White;
};

struct FOboroBlade
{
    FVector Root = FVector::ZeroVector;
    FVector Tip = FVector::ZeroVector;
    float Age = 0;
};

UCLASS()
class OBORO_API AOboroDuel : public APawn
{
    GENERATED_BODY()
public:
    AOboroDuel();
    virtual void BeginPlay() override;
    virtual void Tick(float DeltaTime) override;
    virtual void EndPlay(const EEndPlayReason::Type Reason) override;

    virtual void SetupPlayerInputComponent(UInputComponent* PlayerInputComponent) override;
    Oboro::Match Fight;
    Oboro::Frame Sample{};
    bool bMenu = false;
    bool bPhoto = false, bClean = false;
    int32 Subject=0;
    bool bMuted = false;
    bool bControlsOnScreen = false, bPad = false;
    bool bSkipMovies = false;
    bool bPlayback = false;
    bool bPractice = false;
    int32 PracticeDrill = 0;
    bool bTrialHold = false;
    int32 ExpectedResult = 0;
#if WITH_EDITOR
    int32 FrostLens=0;
#endif
    bool bFinishWindow() const { return Fight.result && Fight.endTime > Oboro::endingLength(Fight.result); }
    FVector2D StickOffset = FVector2D::ZeroVector;
    int32 TouchButtons=0;
    bool bToolbarVisible=false;
    bool HidePhotoHUD();
    FVector LabelPosition() const;
    void RestartMatch();
    void TogglePause();
    void TogglePractice();
    void CyclePracticeDrill();
    void ToggleSound();

private:
    UPROPERTY() TObjectPtr<UCameraComponent> Lens;
    UPROPERTY() TObjectPtr<UProceduralMeshComponent> Sky;
    UPROPERTY() TObjectPtr<UProceduralMeshComponent> Tiles;
    UPROPERTY() TObjectPtr<UProceduralMeshComponent> Sparks;
    UPROPERTY() TObjectPtr<UProceduralMeshComponent> Leaves;
    UPROPERTY() TObjectPtr<UProceduralMeshComponent> Blur;
    UPROPERTY() TObjectPtr<USceneCaptureComponent2D> Mirror;
    UPROPERTY() TObjectPtr<UTextureRenderTarget2D> WaterImage;
    UPROPERTY() TObjectPtr<UDirectionalLightComponent> Moonlight;
    UPROPERTY() TObjectPtr<UDirectionalLightComponent> Fill;
    UPROPERTY() TObjectPtr<UExponentialHeightFogComponent> Haze;
    UPROPERTY() TObjectPtr<UMaterialInstanceDynamic> Air;
    UPROPERTY() TObjectPtr<UMaterialInstanceDynamic> Floor;
    UPROPERTY() TObjectPtr<UOboroFrostPlayer> Frost;
    UPROPERTY() TArray<TObjectPtr<USceneComponent>> Joints;
    UPROPERTY() TObjectPtr<UOboroGuardian> Swordsman;
    UPROPERTY() TObjectPtr<UOboroGuardian> Guardians[4];
    UPROPERTY() TObjectPtr<UOboroGuardian> Shade;
    UPROPERTY() TArray<TObjectPtr<USceneComponent>> Relics;
    UPROPERTY() TObjectPtr<UMaterialInstanceDynamic> Glass;
    Oboro::Frame Reflected{};
    Oboro::Ruins Ruins{};
    UPROPERTY() TArray<TObjectPtr<UMaterialInstanceDynamic>> Surfaces;
    UPROPERTY() TArray<TObjectPtr<UPointLightComponent>> Torches;
    UPROPERTY() TArray<TObjectPtr<USoundWave>> Sounds;
    UPROPERTY() TObjectPtr<UAudioComponent> Score;
    UPROPERTY() TObjectPtr<UAudioComponent> Ambience;
    OboroSFX::Timeline SoundState;

    TArray<FOboroLantern> Lanterns;
    TArray<FOboroSpark> Embers;
    FOboroBatch EnergyBatch,GlowBatch,LeafBatch;
    TArray<FOboroFoliage> Fall;
    Oboro::BladeHistory History{};
    Oboro::RainTrace Rain{};
    Oboro::Sigils Casting{};
    Oboro::SpiritFrame Messenger{};
    FRandomStream Random{501739};
    float Remainder=0, Recoil=0, Flash=0, ReplayLock=0;
    float LastStep[4]{};
    bool bStepSeen=false;
    int32 Queued=0, PrevHeld=0, TouchState=0, RenderCount=0;
    bool bPrepared=false, bLive=false, bTestReplay=false, bTestHold=false;
    Oboro::Orbit Orbit;
    FIntPoint PhotoViewport=FIntPoint::ZeroValue;
    int32 ShotSerial=0, PendingShot=0;
    bool bCleanFrameDrawn=false, bShotSent=false;
    double ShotDeadline=0;
    void RequestPhoto();
    void CancelPhotoRequest();
    bool bPhotoDrag=false,bWaitForPhotoRelease=false;
    float PinchSpan=0;
    int32 TouchPress=0;
    FVector2D TouchStart[5]{};
    void OnFingerDown(ETouchIndex::Type Finger,FVector Position);
    FVector2D LastPointer=FVector2D::ZeroVector;
    void TogglePhoto();
    void Photograph(APlayerController* PC, float Dt);
    bool bReview=false, bStream=false, bWaitForViewer=false;
    int32 ReviewMask=0,ReviewTail=0;
    void Review();
    bool bFilm=false;
#if WITH_EDITOR
    void StartFilm();
    void EndFilm();
    void FilmFrame(int32 Width,int32 Height,const TArray<FColor>& Pixels);
    FString CueSheet,FilmDirectory;
    bool bFrostCheck=false;
    TArray<float> FrostReport;
    FVector PortraitBase=FVector::ZeroVector;
    float PortraitYaw=0;
    bool bPortraitReady=false;
    void ReviewLens(float Dt,FVector& CameraPos,FRotator& CameraAngle,float& Field,float& Focus);
    int32 FilmIndex=0,FilmLength=3480,ReviewWarmup=16;
    FDelegateHandle CaptureBinding;
#endif
    friend class AOboroPreview;
    // Runtime web bridge. A recording contains fixed-step controls only.
    TArray<int32> Tape;
    float FirstFrame=0,PlayRate=1;
    int32 Cursor=0,Screen=-1;
    bool bOpening=false,bScrubbing=false;
    bool TrialMenu(APlayerController* PC);
    void BeginTrial(int32 Code,bool bWatch);
    void FixedStep(int32 Keys);
    void TracePose();
    void SaveRun();
    void Rehearse(float Step,int32& Held,float& X,float& Y);
    void SetupStage();
    UProceduralMeshComponent* NewMesh(USceneComponent* Attach, bool bShadow);
    UMaterialInstanceDynamic* Surface(const FString& Name);
    bool LoadSculpt(const FString& File);
    bool EquipLord(int32 LordID);
    int32 Dressed=-1;
    UMaterialInstanceDynamic* Pigment(int32 Joint,int32 Mat);
    void View(float Dt);
    void Dress(float Dt);
    void Atmosphere(float Dt);
    void Refraction(float Dt);
    void Audio();
    OboroSFX::Timeline::Transition SyncScore();
    void ApplyAudioPause();
    void SetMixMuted(bool bSilent);
    bool bMixSilenced=false;
    void SetupAudio();
    void Configure(APlayerController* PC);
    void RequestFullscreen(APlayerController* PC);
    void Input(APlayerController* PC, float& Side, float& Forward, int32& Held);
    void Burst(const FVector& Point, int32 Count, FColor Tint);
};

UCLASS()
class OBORO_API AOboroCanvas : public AHUD
{
    GENERATED_BODY()
public:
    virtual void BeginPlay() override;
    virtual void DrawHUD() override;
private:
    UPROPERTY() TObjectPtr<UTexture2D> Atlas;
    float LastNotice=0,DamageLife=0,DamageTaken=0,SettlementAge=0;
    int32 Notice=-1,Damage=0;
};
