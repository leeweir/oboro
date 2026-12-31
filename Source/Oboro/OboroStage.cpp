#include "OboroMode.h"
#include "OboroGuardian.h"
#include "OboroFrostPlayer.h"
#include "OboroSpace.h"
#include "Framing.h"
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
    // Retain the two origin anchors for the floor and realm. All body
    // joints now live inside PoseableMesh; the fox keeps its own rig.
    Joints.SetNum(Oboro::SpiritStart);
    for(int32 I=0;I<2;++I)
    {
        auto* Pivot=NewObject<USceneComponent>(this);
        Pivot->SetMobility(EComponentMobility::Movable);
        Pivot->SetupAttachment(Anchor);Pivot->RegisterComponent();
        Joints[I*Oboro::BoneCount]=Pivot;
    }
    for(int32 K=0;K<Oboro::SpiritBones;++K)
    {
        auto* Pivot=NewObject<USceneComponent>(this);
        Pivot->SetMobility(EComponentMobility::Movable);
        int32 ParentIndex=Oboro::SpiritParent[K];
        Pivot->SetupAttachment(ParentIndex<0?Anchor:Joints[Oboro::SpiritStart+ParentIndex].Get());
        Pivot->RegisterComponent();Joints.Add(Pivot);
    }
    for(int32 K=0;K<Oboro::RuinCount;++K)
    {
        auto* Pivot=NewObject<USceneComponent>(this);
        Pivot->SetMobility(EComponentMobility::Movable);
        Pivot->SetupAttachment(Anchor);Pivot->RegisterComponent();Relics.Add(Pivot);
    }
    Glass=Surface(TEXT("M_Reflection"));
    Surfaces.SetNum(80);
    if(!EquipLord(Fight.trial.boss))
    {
        UE_LOG(LogTemp,Error,TEXT("Native mesh assets missing. Check the Oboro scenery, Frost and Guardians packages."));
        return;
    }
    for(const TCHAR* Name:OboroScenery::Assemblies)
    {
        if(LoadSculpt(Name))continue;
        UE_LOG(LogTemp,Error,TEXT("Missing or incompatible Oboro scenery package DA_%s."),Name);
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
    const bool bFrost=Frost&&Fight.trial.boss==Oboro::Yuki;
    UOboroGuardian* Enemy=Guardians[Fight.trial.boss];
    Swordsman->Advance(Fight,Sample);
    if(Enemy)Enemy->Advance(Fight,Sample);
    if(Fight.cues)
    {
        const Oboro::Frame::Edge Edges[2]={Swordsman->Edge(),Enemy?Enemy->Edge():Oboro::Frame::bladeEdge(Sample.pose[1],1)};
        const auto Impact=Sample.collision(Fight,Edges);
        Sample.stats[Stat::ContactX]=Impact.x;
        Sample.stats[Stat::ContactY]=Impact.y;
        Sample.stats[Stat::ContactZ]=Impact.z;
    }
    Swordsman->Follow(Fight,Sample);
    if(bFrost)Frost->Follow(Fight,S[Stat::Ash]);
    else Enemy->Follow(Fight,Sample);
    Joints[0]->SetWorldLocation(Swordsman->Point(Oboro::Ward::Hips));
    const auto& Root=Sample.pose[1][Oboro::Root];
    Joints[Oboro::BoneCount]->SetWorldLocation(bFrost?World(Root.x,Root.y*1.17,Root.z):Enemy->Point(Oboro::Ward::Hips));
    if(Shade)
    {
        const bool bGhost=Fight.shadowLive()&&Fight.trial.boss==Oboro::Akaki;
        if(Shade->IsVisible()!=bGhost)Shade->SetVisibility(bGhost);
        if(bGhost)
        {
            Reflected.buildEcho(Fight);
            Shade->Follow(Fight,Reflected,true);
            Glass->SetScalarParameterValue(TEXT("Age"),S[Stat::EchoT]);
        }
    }
    Ruins.build(Fight);
    for(int32 K=0;K<Relics.Num();++K)
    {
        const auto& Part=Ruins.parts[K];
        const bool bVisible=Part.scale>.004f;
        if(Relics[K]->IsVisible()!=bVisible)Relics[K]->SetVisibility(bVisible,true);
        if(!bVisible)continue;
        const auto& J=Part.transform;
        Relics[K]->SetRelativeTransform(FTransform(Turn(J.rx,J.ry,J.rz),World(J),FVector(Part.scale)));
    }
    const bool bWinter=Fight.trial.boss==Oboro::Yuki,bStorm=Fight.trial.boss==Oboro::Raijin;
    const float Phase=S[Stat::Eclipse],Dawn=S[Stat::Dawn];
    const float Realm=bWinter?.63f*Phase:bStorm?.284f*Phase:S[Stat::Realm];
    const float Blood=bWinter?0.f:bStorm?.428f*Phase:Phase*(1-Realm);
    const float Bolt=bStorm&&Fight.burstAge<.384f?
        Ramp(Fight.burstAge,0,.049f)*(1-Ramp(Fight.burstAge,.049f,.384f)):0;
    for(UMaterialInstanceDynamic* Layer:{Air.Get(),Floor.Get()})
    {
        Layer->SetScalarParameterValue(TEXT("Eclipse"),Blood);
        Layer->SetScalarParameterValue(TEXT("Realm"),Realm);
        Layer->SetScalarParameterValue(TEXT("Dawn"),Dawn);
        Layer->SetScalarParameterValue(TEXT("Tick"),S[Stat::Clock]);
    }
    Floor->SetScalarParameterValue(TEXT("Fracture"),Fight.mirror?Ramp(Fight.realmTime,.31f,1.88f):0.f);
    auto SkyLight=[&](FLinearColor Night,FLinearColor Red,FLinearColor Jade,FLinearColor Day)
    {return FMath::Lerp(FMath::Lerp(FMath::Lerp(Night,Red,Blood),Jade,Realm),Day,Dawn);};
    Haze->SetFogInscatteringColor(SkyLight(FLinearColor(.046f,.095f,.172f),FLinearColor(.241f,.071f,.042f),
        FLinearColor(.056f,.184f,.23f),FLinearColor(.567f,.413f,.263f)));
    Moonlight->SetLightColor(SkyLight(Hex(0xa1d5ff),Hex(0xff663b),Hex(0x8befe5),Hex(0xffdaa5)));
    if(bStorm)Moonlight->SetLightColor(SkyLight(Hex(0xa1d5ff),Hex(0x80b098),Hex(0x8affe7),Hex(0xffdaa5)));
    Moonlight->SetIntensity(3.67f+1.14f*Realm+4.863f*Dawn+Bolt*3.612f);
    Torches[1]->SetLightColor(Hex(bWinter?0x57beff:bStorm?0x40fbc6:0xff3518));
    Fill->SetLightColor(SkyLight(Hex(0xffc99d),Hex(0xffb88b),Hex(0x9bafff),Hex(0xffedd2)));
    Fill->SetIntensity(1.37f+S[Stat::Bars]*.912f+Dawn*1.52f);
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
        Material->SetScalarParameterValue(TEXT("Eclipse"),Blood);
        Material->SetScalarParameterValue(TEXT("Realm"),Realm);
        Material->SetScalarParameterValue(TEXT("Dawn"),Dawn);
        if(K==28)
        {
            const Oboro::V Velocity=Fight.you.act==Oboro::Dash?Fight.you.momentum:Fight.you.strideDir;
            const float Speed=Fight.you.act==Oboro::Dash?1.f:Fight.you.speed*.536f;
            Material->SetVectorParameterValue(TEXT("Wake"),FLinearColor(Velocity.z*Speed,-Velocity.x*Speed,Speed));
        }
        // The sword aura is a local response on lacquer. Never light the
        // entire garden with the actor's hit / moon-fox material parameter.
        if(K>=20)Material->SetVectorParameterValue(TEXT("Heat"),FLinearColor(
            Hit+(bEnemy?.073f*Charge:0),Hit*.43f+(bEnemy?0:Art*.039f),Hit*.24f+(bEnemy?0:Art*.086f)));
    }
    for(int32 K=0;K<2;++K)
    {
        const float Exposed=K?1-S[Stat::Ash]:S[Stat::BladeReveal];
        const float Shine=S[Stat::IntroTime]?Ramp(S[Stat::Clock],1.1f,1.4f):1.f;
        Torches[K]->SetWorldLocation(K&&bFrost?Frost->LightPoint(Fight):(K?Enemy:Swordsman.Get())->Point(Oboro::Ward::Tip_R));
        Torches[K]->SetIntensity(K?(2.55f+8.66f*Charge)*Exposed:(.42f+1.066f*Shine+6.32f*Art)*Exposed);
    }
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
    {
        const FVector Sole=I>=2&&bFrost?Frost->Point(I==2?TEXT("foot_L"):TEXT("foot_R")):
            (I>=2?Enemy:Swordsman.Get())->Point(I%2?Oboro::Ward::Ankle_R:Oboro::Ward::Ankle_L);
        Floor->SetVectorParameterValue(Foot[I],I>=2&&S[Stat::Ash]>.88f?FLinearColor(0,99,0):Vec(Sole,.01));
    }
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
    auto Shot=Oboro::Framing::fit(S,bPhoto?0.f:Aspect);
    if(!bPhoto&&Frost&&Fight.trial.boss==Oboro::Yuki&&Fight.cinematic&&Fight.clock>=1.65f&&Fight.clock<2.81f)
    {
        const float Reveal=Ramp(Fight.clock,1.65f,2.81f);
        Shot.back+=.47f-.184f*Reveal;
        Shot.side+=.084f;
        Shot.vertical+=2.8f;
    }
    // Cosmetic camera language layered on the deterministic framing. Dodges
    // weave, executions dip low, phase changes pull back, the finisher pushes in.
    float Roll=0.f,FovShift=0.f;
    const float Motion=bPhoto?0.f:1.f;
    if(Motion>0&&S[Stat::Started])
    {
        const float T=S[Stat::Clock];
        const int32 Act=int32(S[Stat::PlayerAction]);
        const float U=S[Stat::PlayerProgress];
        if(Act==Oboro::Dash)
        {
            const float K=FMath::Sin(U*UE_PI);
            Shot.back+=.25f*K;
            Shot.side+=(S[Stat::PlayerVariant]==2.f?-.22f:S[Stat::PlayerVariant]==3.f?.22f:0.f)*K;
            Roll+=(S[Stat::PlayerVariant]==1.f?.012f:0.f)*K;
        }
        if(Act==Oboro::Impale)
        {
            const float K=FMath::Sin(U*UE_PI);
            Shot.back-=.42f*K;Shot.side+=.04f*K;FovShift-=3.2f*K;Roll+=.015f*K;
        }
        else if(Act==Oboro::Iaido||Act==Oboro::StepCounter)FovShift-=2.1f*FMath::Sin(U*UE_PI);
        else if(Act==Oboro::Art)
        {
            const float K=FMath::Sin(U*UE_PI);
            Shot.back+=.32f*K;Roll-=.017f*K;FovShift+=2.7f*K;
        }
        if(Fight.change>0)
        {
            const float Q=FMath::Min(1.f,Fight.change/Fight.transformation()),K=FMath::Sin(Q*UE_PI);
            Shot.back+=.58f*K;FovShift+=4.1f*K;
            Shot.side+=.26f*FMath::Sin(Q*2.f*UE_PI)*K;
        }
        if(Fight.lastStand&&!Fight.result)
        {
            const float K=Ramp(S[Stat::JudgementAge],0.f,.52f);
            Shot.back-=.46f*K;FovShift-=3.4f*K;
        }
        const float Parry=FMath::Clamp(S[Stat::ParryFlash]/.612f,0.f,1.f);
        if(Parry>0)
        {
            FovShift-=2.6f*Parry;
            Roll+=FMath::Sin(T*61.f)*.0035f*Parry;
        }
    }
    float VFoV=Shot.vertical+FovShift;
    float Focus=(S[Stat::FocusDistance]+Shot.back)*100.f;
    if(Fight.cues&(Oboro::Hurt|Oboro::Parry|Oboro::Hit))Recoil=(Fight.cues&(Oboro::Hurt|Oboro::Parry))?7.46f:4.13f;
    Recoil=bPhoto?0.f:FMath::Max(0.f,Recoil-41.f*Dt);
    FRotator Angle=Turn(-S[Stat::CameraPitch],-S[Stat::CameraYaw],Random.FRandRange(-.00037f,.00037f)*Recoil+Roll);
    const FRotationMatrix Primary(Angle);
    FVector C=World(S[Stat::CameraX],S[Stat::CameraY],S[Stat::CameraZ])+Random.VRand()*Recoil*.627;
    if(Recoil>.001f)
    {
        const FVector Contact=World(S[Stat::ContactX],S[Stat::ContactY],S[Stat::ContactZ]);
        const FVector Away=(C-Contact).GetSafeNormal();
        if(!Away.IsNearlyZero())C+=Away*Recoil*1.75;
        VFoV-=Recoil*.3f;
    }
    C-=Primary.GetUnitAxis(EAxis::X)*double(Shot.back*100);
    C+=Primary.GetUnitAxis(EAxis::Y)*double(Shot.side*100);
#if WITH_EDITOR
    if(FrostLens>0&&Frost&&bFilm)ReviewLens(Dt,C,Angle,VFoV,Focus);
#endif
    const FRotationMatrix Camera(Angle);
    const float Range=FMath::Tan(FMath::DegreesToRadians(VFoV*.5f));
    const float HFoV=FMath::RadiansToDegrees(2.f*FMath::Atan(Aspect*Range));
    Lens->SetWorldLocationAndRotation(C,Angle);
    Lens->SetFieldOfView(HFoV);
    Lens->SetAspectRatio(Aspect);
    Sky->SetWorldLocation(C);
    auto& PP=Lens->PostProcessSettings;
    PP.DepthOfFieldFocalDistance=Focus;
    PP.DepthOfFieldFstop=FMath::Lerp(16.f,1.627f,S[Stat::Bars]);
#if WITH_EDITOR
    if(FrostLens>0)PP.DepthOfFieldFstop=FrostLens==2?1.8f:2.8f;
#endif
    PP.BloomIntensity=.438f+.194f*S[Stat::ParryFlash]+.041f*S[Stat::Eclipse];
    const float Ink=S[Stat::Monochrome];
    const float Parry=FMath::Clamp(S[Stat::ParryFlash]/.612f,0.f,1.f)*Motion;
    const float Hit=FMath::Clamp(FMath::Max(S[Stat::PlayerFlash],S[Stat::BossFlash])*3.6f,0.f,1.f)*Motion;
    const float Slice=Fight.finalTime>0?Ramp(Fight.finalTime,.59f,.64f)*(1-Ramp(Fight.finalTime,.642f,.868f)):0;
    PP.BloomIntensity+=.082f*S[Stat::Realm]+.253f*Slice+Parry*.42f+Hit*.22f;
    PP.VignetteIntensity=.376f+.207f*Ink-.124f*S[Stat::Dawn]+Hit*.115f+(Fight.lastStand?Ink*.06f:0.f);
    PP.SceneFringeIntensity=.58f+Parry*3.35f+Hit*1.85f;
    PP.ColorSaturation=FVector4(1.,1.,1.,1.032-Ink*1.032f);
    PP.ColorGain=FVector4(1.+Ink*.041+Hit*.052,1.,1.03-Ink*.043+Hit*.041,1.+S[Stat::ParryFlash]*.43f+Slice*.294f);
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
