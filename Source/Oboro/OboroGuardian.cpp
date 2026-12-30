#include "OboroGuardian.h"
#include "OboroSpace.h"
#include "Engine/SkeletalMesh.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Math/RotationMatrix.h"

namespace
{
FVector ToStage(Oboro::P V){return OboroSpace::World(V.x,V.y,V.z);}
FTransform ToStage(const Oboro::Ward::Transform& Pose)
{
    // Artist forward is -Z and up is Y. Convert both axes before composing
    // local bone transforms so mirroring does not invert an elbow or blade.
    const FQuat Q=FRotationMatrix::MakeFromXZ(-ToStage(Pose.q.z),ToStage(Pose.q.y)).ToQuat();
    return FTransform(Q,ToStage(Pose.p),FVector(Pose.scale));
}
}

bool UOboroGuardian::AttachToDuel(USceneComponent* Anchor,Oboro::Ward::Kind Kind,UMaterialInstanceDynamic* Echo)
{
    static const TCHAR* Names[]={TEXT("Sakuya"),TEXT("Akaki"),TEXT("Tengu"),TEXT("Raijin")};
    const TCHAR* Role=Names[int32(Kind)];
    const FString Path=FString::Printf(TEXT("/Game/Oboro/Guardians/SK_%s.SK_%s"),Role,Role);
    auto* Skin=LoadObject<USkeletalMesh>(nullptr,*Path);
    if(!Skin)return false;
    Rig.init(Kind);
    SetMobility(EComponentMobility::Movable);
    SetupAttachment(Anchor);
    SetCollisionEnabled(ECollisionEnabled::NoCollision);
    SetGenerateOverlapEvents(false);
    SetCanEverAffectNavigation(false);
    SetReceivesDecals(false);
    SetCastShadow(!Echo);
    SetSkinnedAssetAndUpdate(Skin,true);
    SetBoundsScale(1.72f);
    if(Echo)SetVisibility(false);
    RegisterComponent();
    SetComponentTickEnabled(false);
    if(!RequiredBones.IsValid()||BoneSpaceTransforms.Num()!=Rig.rig.count)return false;
    const auto& Skeleton=Skin->GetRefSkeleton();
    Solved.SetNum(Rig.rig.count);
    for(int32 I=0;I<Rig.rig.count;++I)
    {
        const int32 Id=Rig.rig.order[I],Base=Rig.rig.parent[Id];
        const int32 Index=Map[Id]=GetBoneIndex(FName(ANSI_TO_TCHAR(Rig.rig.names[Id])));
        const auto Rest=Rig.rig.ref[Id]-(Base<0?Oboro::P{}:Rig.rig.ref[Base]);
        if(Index<0||Skeleton.GetParentIndex(Index)!=(Base<0?INDEX_NONE:Map[Base])||
           !Skeleton.GetRefBonePose()[Index].GetLocation().Equals(ToStage(Rest),.005))
        {
            UE_LOG(LogTemp,Error,TEXT("OBORO GUARDIAN incompatible bind %s pin %d"),Role,Id);
            return false;
        }
    }
    for(int32 I=0;I<GetNumMaterials();++I)
    {
        if(Echo)SetMaterial(I,Echo);
        else Layers.Add(CreateDynamicMaterialInstance(I));
    }
    UE_LOG(LogTemp,Display,TEXT("OBORO GUARDIAN %s ready: %d bones, %d slots, echo %d"),
        Role,Rig.rig.count,GetNumMaterials(),Echo!=nullptr);
    return true;
}

FVector UOboroGuardian::Point(int32 Pin)const
{
    return ToStage(Rig.point(Pin));
}
void UOboroGuardian::ResetPose()
{
    Rig.air.reset();
}
Oboro::V UOboroGuardian::Plant(int32 Side)const
{
    const int32 Id=Side?Oboro::Ward::Ankle_R:Oboro::Ward::Ankle_L;
    const auto V=Rig.point(Id)+Rig.world.q*(Rig.pose[Id].q*Oboro::P{0,0,-.044f});
    return {V.x,V.z};
}
void UOboroGuardian::Advance(const Oboro::Match& Match,const Oboro::Frame& Sample,bool bEcho)
{
    if(Rig.air.last==Match.clock)return;
    const bool bHero=Rig.rig.kind==Oboro::Ward::Kind::Sakuya;
    const float Reveal=bHero?Sample.stats[Oboro::Stat::BladeReveal]:1.f;
    const float Halo=bEcho?0:Sample.stats[Oboro::Stat::Halo];
    Rig.solve(Sample.pose[bHero?0:1],Match,Reveal,Halo,bEcho);
}
void UOboroGuardian::Follow(const Oboro::Match& Match,const Oboro::Frame& Sample,bool bEcho)
{
    using namespace OboroSpace;
    using Oboro::Stat;
    using Oboro::Ward::Kind;
    const bool bHero=Rig.rig.kind==Kind::Sakuya;
    const auto& Fighter=bHero?Match.you:Match.oni;
    const float* S=Sample.stats;
    const float Ash=bHero||bEcho?0:S[Stat::Ash];
    if(IsVisible()!=(Ash<.998f))SetVisibility(Ash<.998f);
    Advance(Match,Sample,bEcho);
    SetRelativeTransform(ToStage(Rig.world));
    for(int32 I=0;I<Rig.rig.count;++I)
    {
        const int32 Id=Rig.rig.order[I],Base=Rig.rig.parent[Id],Index=Map[Id];
        Solved[Index]=ToStage(Rig.pose[Id]);
        BoneSpaceTransforms[Index]=Base<0?Solved[Index]:Solved[Index].GetRelativeTransform(Solved[Map[Base]]);
    }
    RefreshBoneTransforms(nullptr);
    if(bEcho)return;
    const float U=Fighter.progress();
    const float Intensity=bHero?(Fighter.act==Oboro::Art?FMath::Sin(U*UE_PI):
        Fighter.act==Oboro::Prepare?Match.chargeLevel():FMath::Min(1.f,Match.parryFX*2.1f)):
        Fighter.act==Oboro::Windup||Fighter.act==Oboro::Invoke?U:
        Fighter.act==Oboro::Cleave?1-.87f*U:Fighter.act==Oboro::Ascend?.76f:0;
    const float Hurt=FMath::Max(0.f,Fighter.flash-.028f)*1.93f;
    const FVector Contact=World(S[Stat::ContactX],S[Stat::ContactY],S[Stat::ContactZ]);
    const auto Aura=bHero?FLinearColor(.21f,.74f,1.33f):
        Rig.rig.kind==Kind::Raijin?FLinearColor(.109f,1.43f,.79f):FLinearColor(1.71f,.245f,.064f);
    for(UMaterialInstanceDynamic* Layer:Layers)
    {
        if(!Layer)continue;
        Layer->SetScalarParameterValue(TEXT("Focus"),Intensity);
        Layer->SetScalarParameterValue(TEXT("Ash"),Ash);
        if(Hurt>0)Layer->SetVectorParameterValue(TEXT("ImpactPoint"),Vec(Contact));
        Layer->SetVectorParameterValue(TEXT("Hit"),FLinearColor(Hurt,.47f*Hurt,.29f*Hurt));
        Layer->SetVectorParameterValue(TEXT("Aura"),Aura);
    }
}
