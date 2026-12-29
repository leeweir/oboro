#include "OboroMode.h"
#include "OboroSpace.h"
#include "ProceduralMeshComponent.h"
#include "Camera/CameraComponent.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "Components/SceneCaptureComponent2D.h"
#include "Engine/TextureRenderTarget2D.h"
#include "GameFramework/PlayerController.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Math/RotationMatrix.h"

using Oboro::Stat;

namespace
{
void Sheet(UProceduralMeshComponent* Mesh,TArray<FVector> Points,TArray<int32> Elements,UMaterialInstanceDynamic* Paint)
{
    TArray<FVector> Normals;
    TArray<FVector2D> UVs;
    TArray<FColor> Colors;
    TArray<FProcMeshTangent> Tangents;
    for(const FVector& P:Points)
    {
        Normals.Add(FVector::UpVector);
        UVs.Emplace(P.Y/700.,P.X/700.);
        Colors.Add(FColor::White);
        Tangents.Emplace(FVector::RightVector,true);
    }
    Mesh->CreateMeshSection(0,Points,Elements,Normals,UVs,Colors,Tangents,false);
    Mesh->SetMaterial(0,Paint);
}
}
void AOboroDuel::SetupStage()
{
    using namespace OboroSpace;
    USceneComponent* Anchor=GetRootComponent();
    for(int32 I=0;I<2*Oboro::BoneCount;++I)
    {
        int32 J=I%Oboro::BoneCount,Base=Oboro::Parent[J];
        USceneComponent* Pivot=NewObject<USceneComponent>(this);
        Pivot->SetMobility(EComponentMobility::Movable);
        Pivot->SetupAttachment(Base<0?Anchor:Joints[I-J+Base].Get());
        Pivot->RegisterComponent();
        if(I==Oboro::BoneCount)Pivot->SetRelativeScale3D(FVector(1.17));
        Joints.Add(Pivot);
    }
    for(int32 K=0;K<Oboro::SpiritBones;++K)
    {
        auto* Pivot=NewObject<USceneComponent>(this);
        Pivot->SetMobility(EComponentMobility::Movable);
        int32 ParentIndex=Oboro::SpiritParent[K];
        Pivot->SetupAttachment(ParentIndex<0?Anchor:Joints[Oboro::SpiritStart+ParentIndex].Get());
        Pivot->RegisterComponent();Joints.Add(Pivot);
    }
    Surfaces.SetNum(80);
    if(!LoadSculpt(TEXT("Warriors"))||!LoadSculpt(TEXT("Sanctuary"))||!LoadSculpt(TEXT("Spirit")))
    {
        UE_LOG(LogTemp,Error,TEXT("Native Oboro mesh assets missing. Run tools/unreal/import.sh"));
        return;
    }
    Air=Surface(TEXT("M_Sky"));
    Sky=NewMesh(Anchor,false);
    const double Q=7200.;
    Sheet(Sky,{{-Q,-Q,-Q},{Q,-Q,-Q},{Q,Q,-Q},{-Q,Q,-Q},{-Q,-Q,Q},{Q,-Q,Q},{Q,Q,Q},{-Q,Q,Q}},
        {0,2,1,0,3,2,4,5,6,4,6,7,0,1,5,0,5,4,1,2,6,1,6,5,2,3,7,2,7,6,3,0,4,3,4,7},Air);
    Floor=Surface(TEXT("M_WetSlate"));
    Tiles=NewMesh(Anchor,false);
    Sheet(Tiles,{{-1110,-1110,0},{-1110,1110,0},{1110,1110,0},{1110,-1110,0}},{0,1,2,0,2,3},Floor);

    WaterImage=NewObject<UTextureRenderTarget2D>(this);
    WaterImage->ClearColor=FLinearColor(.018f,.04f,.106f);
    WaterImage->RenderTargetFormat=RTF_RGBA16f;
    WaterImage->bAutoGenerateMips=false;
    WaterImage->InitAutoFormat(864,540);
    WaterImage->UpdateResourceImmediate(true);
    Mirror=NewObject<USceneCaptureComponent2D>(this);
    Mirror->SetupAttachment(Anchor);
    Mirror->TextureTarget=WaterImage;
    Mirror->CaptureSource=ESceneCaptureSource::SCS_SceneColorHDRNoAlpha;
    Mirror->bCaptureEveryFrame=false;
    Mirror->bCaptureOnMovement=false;
    Mirror->bAlwaysPersistRenderingState=false;
    Mirror->bUseCustomProjectionMatrix=false;
    Mirror->LODDistanceFactor=1.75f;
    Mirror->MaxViewDistanceOverride=16000;
    Mirror->ShowFlags.SetDynamicShadows(false);
    Mirror->ShowFlags.SetMotionBlur(false);
    Mirror->ShowFlags.SetTemporalAA(false);
    Mirror->ShowFlags.SetAmbientOcclusion(false);
    Mirror->HideComponent(Tiles);
    Mirror->RegisterComponent();
    Floor->SetTextureParameterValue(TEXT("Reflection"),WaterImage);

    // Only the distant garden and staircase lose contrast. The painted sky already
    // contains its own atmosphere, so keep it outside the fog's far plane.
    Haze=NewObject<UExponentialHeightFogComponent>(this);
    Haze->SetupAttachment(Anchor);
    Haze->SetMobility(EComponentMobility::Movable);
    Haze->SetFogDensity(.029f);
    Haze->SetFogHeightFalloff(.58f);
    Haze->SetFogMaxOpacity(.413f);
    Haze->SetFogInscatteringColor(FLinearColor(.046f,.095f,.172f));
    Haze->SetStartDistance(453);
    Haze->SetFogCutoffDistance(4275);
    Haze->RegisterComponent();

    auto Sun=[&](FVector Ray,uint32 Tint,float Lux,bool bShadows)
    {
        UDirectionalLightComponent* Light=NewObject<UDirectionalLightComponent>(this);
        Light->SetupAttachment(Anchor);
        Light->SetMobility(EComponentMobility::Movable);
        Light->SetRelativeRotation((-Ray).Rotation());
        Light->SetLightColor(Hex(Tint));
        Light->SetIntensity(Lux);
        Light->SetForwardShadingPriority(bShadows?2:Lux>1.f?1:0);
        Light->SetCastShadows(bShadows);
        Light->SetDynamicShadowDistanceMovableLight(3150.f);
        Light->SetDynamicShadowCascades(2);
        Light->RegisterComponent();
        return Light;
    };
    Moonlight=Sun(World(6,10,-9),0xa1d5ff,3.67f,true);
    Fill=Sun(World(-6,4,3),0xffc99d,1.37f,false);
    Sun(World(1,1,8),0xa8c3ff,.645f,false);
    auto Torch=[&](FVector Point,uint32 Hue,float Power,float Radius)
    {
        UPointLightComponent* Light=NewObject<UPointLightComponent>(this);
        Light->SetupAttachment(Anchor);
        Light->SetMobility(EComponentMobility::Movable);
        Light->SetRelativeLocation(Point);
        Light->SetIntensityUnits(ELightUnits::Candelas);
        Light->SetLightColor(Hex(Hue));
        Light->SetIntensity(Power);
        Light->SetAttenuationRadius(Radius);
        Light->SetSourceRadius(7.15f);
        Light->SetCastShadows(false);
        Light->RegisterComponent();
        Torches.Add(Light);
    };
    Torch(FVector::ZeroVector,0x68eaff,2.8f,342);
    Torch(FVector::ZeroVector,0xff3518,4.f,420);
    for(const FOboroLantern& Item:Lanterns)
    {
        FVector P=Item.Position;
        if((P.X>461&&P.X<1300)||FMath::Abs(P.X)<350)
            Torch(P-P.GetSafeNormal2D()*43.,0xff7435,16.72f*Item.Size,615);
    }

    auto& PP=Lens->PostProcessSettings;
    PP.bOverride_AutoExposureMethod=true;PP.AutoExposureMethod=AEM_Manual;
    PP.bOverride_AutoExposureApplyPhysicalCameraExposure=true;PP.AutoExposureApplyPhysicalCameraExposure=false;
    PP.bOverride_AutoExposureBias=true;PP.AutoExposureBias=-.316f;
    PP.bOverride_BloomIntensity=true;PP.BloomIntensity=.438f;
    PP.bOverride_BloomThreshold=true;PP.BloomThreshold=.795f;
    PP.bOverride_VignetteIntensity=true;PP.VignetteIntensity=.376f;
    PP.bOverride_MotionBlurAmount=true;PP.MotionBlurAmount=0;
    PP.bOverride_AmbientOcclusionIntensity=true;PP.AmbientOcclusionIntensity=.806f;
    PP.bOverride_AmbientOcclusionRadius=true;PP.AmbientOcclusionRadius=73.f;
    PP.bOverride_DepthOfFieldFocalDistance=true;
    PP.bOverride_DepthOfFieldFstop=true;
    PP.bOverride_ColorSaturation=true;
    PP.bOverride_ColorContrast=true;PP.ColorContrast=FVector4(1.,1.,1.,1.046);
    PP.bOverride_ColorGain=true;
    Sparks=NewMesh(Anchor,false);Sparks->SetMaterial(0,Surface(TEXT("M_Energy")));
    Leaves=NewMesh(Anchor,false);Leaves->SetMaterial(0,Surface(TEXT("M_Leaves")));
    Blur=NewMesh(Anchor,false);Blur->SetMaterial(0,Surface(TEXT("M_Glow")));
    Embers.Reserve(360);
    Fall.Reserve(174);
    for(int32 I=0;I<174;++I)
    {
        FOboroFoliage& Item=Fall.AddDefaulted_GetRef();
        Item.Origin=World(Random.FRandRange(0,22),Random.FRandRange(.1f,9),Random.FRandRange(-11,9));
        Item.Scale=Random.FRandRange(3.1f,9.14f);
        Item.Speed=Random.FRandRange(.43f,1.34f);
        Item.Color=I%4?FColor(211,39,14):FColor(252,109,31);
    }
    bLive=true;
}
void AOboroDuel::Dress(float Dt)
{
    using namespace OboroSpace;
    const float* S=Sample.stats;
    Messenger.build(Fight);
    USceneComponent* SpiritRoot=Joints[Oboro::SpiritStart];
    bool bExists=Messenger.glow>.001f;
    if(SpiritRoot->IsVisible()!=bExists)SpiritRoot->SetVisibility(bExists,true);
    if(bExists)
    {
        for(int32 K=0;K<Oboro::SpiritBones;++K)
        {
            const Oboro::Joint& J=Messenger.pose[K];
            Joints[Oboro::SpiritStart+K]->SetRelativeLocationAndRotation(World(J),Turn(J.rx,J.ry,J.rz));
        }
    }
    for(int32 K=0;K<Oboro::SpiritStart;++K)
    {
        const Oboro::Joint& J=Sample.pose[K/Oboro::BoneCount][K%Oboro::BoneCount];
        FVector Position=World(J);
        if(K==Oboro::BoneCount)Position.Z*=1.17;
        Joints[K]->SetRelativeLocationAndRotation(Position,Turn(J.rx,J.ry,J.rz));
    }
    USceneComponent* Disc=Joints[Oboro::BoneCount+Oboro::Aureole];
    USceneComponent* Demon=Joints[Oboro::BoneCount];
    if(Demon->IsVisible()!=(S[Stat::Ash]<.998f))Demon->SetVisibility(S[Stat::Ash]<.998f,true);
    const bool bUnfurled=S[Stat::Halo]>.002f;
    if(Disc->IsVisible()!=bUnfurled)Disc->SetVisibility(bUnfurled,true);
    const float Scale=S[Stat::Halo];
    Disc->SetRelativeScale3D(FVector(FMath::Max(.001f,Scale)));
    Air->SetScalarParameterValue(TEXT("Eclipse"),S[Stat::Eclipse]);
    Air->SetScalarParameterValue(TEXT("Tick"),S[Stat::Clock]);
    Haze->SetFogInscatteringColor(FMath::Lerp(FLinearColor(.046f,.095f,.172f),FLinearColor(.241f,.071f,.042f),S[Stat::Eclipse]));
    Moonlight->SetLightColor(FMath::Lerp(Hex(0xa1d5ff),Hex(0xff663b),S[Stat::Eclipse]));
    Fill->SetIntensity(1.37f+S[Stat::Bars]*.912f);
    const float Charge=int32(S[Stat::BossAction])==Oboro::Windup?S[Stat::BossProgress]:0,Art=int32(S[Stat::PlayerAction])==Oboro::Art?FMath::Sin(S[Stat::PlayerProgress]*UE_PI):0;
    for(int32 K=0;K<Surfaces.Num();++K)
    {
        UMaterialInstanceDynamic* Material=Surfaces[K];
        if(!Material)continue;
        if(K>=60)
        {
            Material->SetScalarParameterValue(TEXT("Manifest"),Messenger.glow);
            if(K==77)Material->SetScalarParameterValue(TEXT("Power"),.46f);
            continue;
        }
        const bool bEnemy=K>=40;
        if(bEnemy)Material->SetScalarParameterValue(TEXT("Ash"),S[Stat::Ash]);
        float Hit=K<20?0:FMath::Max(0.f,(bEnemy?S[Stat::BossFlash]:S[Stat::PlayerFlash])-.047f)*2.14f;
        Material->SetScalarParameterValue(TEXT("Tick"),S[Stat::Clock]);
        Material->SetScalarParameterValue(TEXT("Eclipse"),S[Stat::Eclipse]);
        // The sword aura is a local response on lacquer. Never light the
        // entire garden with the actor's hit / moon-fox material parameter.
        if(K>=20)Material->SetVectorParameterValue(TEXT("Heat"),FLinearColor(
            Hit+(bEnemy?.073f*Charge:0),Hit*.43f+(bEnemy?0:Art*.039f),Hit*.24f+(bEnemy?0:Art*.086f)));
    }
    for(int32 K=0;K<2;++K)
    {
        USceneComponent* Sword=Joints[K*Oboro::BoneCount+Oboro::Katana];
        const float Exposed=K?1-S[Stat::Ash]:S[Stat::BladeReveal];
        const float Shine=S[Stat::IntroTime]?Ramp(S[Stat::Clock],1.1f,1.4f):1.f;
        Torches[K]->SetWorldLocation(Sword->GetComponentTransform().TransformPosition(World((K?1.389:1.295)*Exposed,0,0)));
        Torches[K]->SetIntensity(K?(2.55f+8.66f*Charge)*Exposed:(.42f+1.066f*Shine+6.32f*Art)*Exposed);
    }
    Floor->SetScalarParameterValue(TEXT("Tick"),S[Stat::Clock]);
    Floor->SetScalarParameterValue(TEXT("Eclipse"),S[Stat::Eclipse]);
    Floor->SetVectorParameterValue(TEXT("Player"),Vec(Joints[0]->GetComponentLocation(),.01));
    Floor->SetVectorParameterValue(TEXT("Boss"),S[Stat::Ash]>.88f?FLinearColor(0,99,0):Vec(Joints[Oboro::BoneCount]->GetComponentLocation(),.01));
    FLinearColor Presence=FLinearColor::Black;
    if(bExists)
    {
        const auto& Fox=Messenger.pose[0];
        Presence=FLinearColor(Fox.x,Fox.z,Messenger.glow*FMath::Clamp((2.26f-Fox.y)*.71f,0.f,1.f));
        static const FName Paw[4]={TEXT("Paw0"),TEXT("Paw1"),TEXT("Paw2"),TEXT("Paw3")};
        for(int32 I=0;I<4;++I)
        {
            const auto& Pad=Joints[Oboro::SpiritStart+5+3*I]->GetComponentTransform();
            Floor->SetVectorParameterValue(Paw[I],Vec(Pad.TransformPosition(World(0,0,-.046)),.01));
        }
    }
    Floor->SetVectorParameterValue(TEXT("Kitsune"),Presence);
    Floor->SetVectorParameterValue(TEXT("Action"),FLinearColor(.022f+.44f*Art,.078f+.349f*Charge,0));
    static const FName Foot[4]={TEXT("Foot0"),TEXT("Foot1"),TEXT("Foot2"),TEXT("Foot3")};
    for(int32 I=0;I<4;++I)
        Floor->SetVectorParameterValue(Foot[I],I>=2&&S[Stat::Ash]>.88f?FLinearColor(0,99,0):Vec(Joints[Oboro::BoneCount*(I>>1)+Oboro::LFoot+(I%2)]->GetComponentLocation(),.01));
    static const FName Ripples[5]={TEXT("Step0"),TEXT("Step1"),TEXT("Step2"),TEXT("Step3"),TEXT("Wave")};
    for(int32 I=0;I<5;++I)
    {
        const auto& V=Rain.rings[I];
        Floor->SetVectorParameterValue(Ripples[I],FLinearColor(V.x,V.z,V.age));
    }
}
void AOboroDuel::View(float Dt)
{
    using namespace OboroSpace;
    const float* S=Sample.stats;
    int32 X=0,Y=0;
    if(APlayerController* PC=Cast<APlayerController>(GetController()))PC->GetViewportSize(X,Y);
    const float Aspect=(X>0&&Y>0)?float(X)/Y:1.6f;
    const float Mobile=bPhoto?0:FMath::Max(0.f,1.25f-Aspect)*(1-.88f*S[Stat::Bars]);
    const float VFoV=S[Stat::CameraFov]+Mobile*16;
    const float Range=FMath::Tan(FMath::DegreesToRadians(VFoV*.5f));
    const float HFoV=FMath::RadiansToDegrees(2.f*FMath::Atan(Aspect*Range));
    if(Fight.cues&(Oboro::Hurt|Oboro::Parry|Oboro::Hit))Recoil=(Fight.cues&(Oboro::Hurt|Oboro::Parry))?7.46f:4.13f;
    Recoil=bPhoto?0.f:FMath::Max(0.f,Recoil-41.f*Dt);
    FRotator Angle=Turn(-S[Stat::CameraPitch],-S[Stat::CameraYaw],Random.FRandRange(-.00037f,.00037f)*Recoil);
    FRotationMatrix Camera(Angle);
    FVector C=World(S[Stat::CameraX],S[Stat::CameraY],S[Stat::CameraZ])+Random.VRand()*Recoil*.627;
    C-=Camera.GetUnitAxis(EAxis::X)*double(Mobile*94);
    C-=Camera.GetUnitAxis(EAxis::Y)*double(Mobile*76);
    Lens->SetWorldLocationAndRotation(C,Angle);
    Lens->SetFieldOfView(HFoV);
    Lens->SetAspectRatio(Aspect);
    Sky->SetWorldLocation(C);
    auto& PP=Lens->PostProcessSettings;
    PP.DepthOfFieldFocalDistance=S[Stat::FocusDistance]*100.f;
    PP.DepthOfFieldFstop=FMath::Lerp(16.f,1.627f,S[Stat::Bars]);
    PP.BloomIntensity=.438f+.194f*S[Stat::ParryFlash]+.041f*S[Stat::Eclipse];
    const float Ink=Fight.result>0?1-Ramp(S[Stat::EndTime],.457f,.793f):0.f;
    PP.ColorSaturation=FVector4(1.,1.,1.,1.032-Ink*.918f);
    PP.ColorGain=FVector4(1.+Ink*.219,1.,1.03-Ink*.153,1.+S[Stat::ParryFlash]*.43f);
    if(!Mirror)return;
    FRotator Inverted(-Angle.Pitch,Angle.Yaw,-Angle.Roll);
    Mirror->SetWorldLocationAndRotation(FVector(C.X,C.Y,-C.Z),Inverted);
    Mirror->FOVAngle=HFoV;
    const float TangentX=Range*Aspect,TangentY=TangentX*540.f/864.f;
    Floor->SetVectorParameterValue(TEXT("ForwardDir"),Vec(Camera.GetUnitAxis(EAxis::X)));
    Floor->SetVectorParameterValue(TEXT("RightDir"),Vec(Camera.GetUnitAxis(EAxis::Y),.5/TangentX));
    Floor->SetVectorParameterValue(TEXT("UpDir"),Vec(Camera.GetUnitAxis(EAxis::Z),.5/TangentY));
    Mirror->CaptureSceneDeferred();
}
