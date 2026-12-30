#include "OboroFrostPlayer.h"
#include "OboroFrost.h"
#include "OboroSpace.h"
#include "Animation/AnimationPoseData.h"
#include "Animation/AnimSequence.h"
#include "Animation/AttributesRuntime.h"
#include "Engine/SkeletalMesh.h"
#include "Materials/MaterialInstanceDynamic.h"

namespace
{
struct FFrostTake
{
    FName Name;
    float Frame;
};

FFrostTake FrostTake(const Oboro::Match& M)
{
    using namespace Oboro;
    const auto& A=M.oni;
    const float P=A.progress();
    if(!M.started&&M.cinematic&&M.clock<IntroLength)return {TEXT("Arrival"),60.f*M.clock};
    if(M.result<0)return {TEXT("Triumph"),144.f*sat(M.endTime/endingLength(-1))};
    static const FName Cuts[]={TEXT("Crescent"),TEXT("Return"),TEXT("Whitefall"),TEXT("Eclipse"),TEXT("Needle")};
    const FName Cut=Cuts[FMath::Clamp(A.variant,0,4)];
    switch(A.act)
    {
        case Windup:
        {
            const float Feint=M.feint?.202f*ease((P-.293f)/.152f)*(1-ease((P-.471f)/.208f)):0;
            return {Cut,60.f*(P+Feint)};
        }
        case Cleave:
        {
            const float Hit=cleaveAt(A.variant);
            return {Cut,A.time<Hit?60.f+9.f*sat(A.time/Hit):69.f+15.f*sat((A.time-Hit)/(A.duration-Hit))};
        }
        case Recover:
            if(A.previous.act==Oboro::Invoke)return {TEXT("Thaw"),60.f*P};
            return {Cut,84.f+36.f*P};
        case Oboro::Invoke:
            return {M.volley>1?TEXT("Whiteout"):M.volley?TEXT("Snow_L"):TEXT("Snow_R"),
                    60.f*P+13.f*sat((A.time-A.duration)/.215f)};
        case Ascend:return {M.mirror?TEXT("Mirror"):TEXT("Ascend"),144.f*P};
        case Stagger:
        {
            const float Tick=FMath::Min(.165f,A.duration*.33f);
            const float Frame=A.time<Tick?11.f*A.time/Tick:11.f+25.f*sat((A.time-Tick)/(A.duration-Tick));
            return {A.moveID&1?TEXT("Stagger_L"):TEXT("Stagger_R"),Frame};
        }
        case Kneel:return {TEXT("Kneel"),FMath::Min(120.f,60.f*A.time)};
        case Fallen:return {TEXT("Fallen"),96.f*P};
        default:break;
    }
    if(A.feet.walk>.186f)return {TEXT("Glide"),FMath::Fmod(A.step*9.3f,60.f)};
    return {TEXT("Vigil"),FMath::Fmod(M.clock*60.f,240.f)};
}
}

bool UOboroFrostPlayer::AttachToDuel(USceneComponent* Anchor)
{
    Library=LoadObject<UOboroFrost>(nullptr,TEXT("/Game/Oboro/Frost/DA_Frost.DA_Frost"));
    if(!Library||!Library->Body||Library->Dances.IsEmpty())return false;
    SetMobility(EComponentMobility::Movable);
    SetupAttachment(Anchor);
    SetCollisionEnabled(ECollisionEnabled::NoCollision);
    SetGenerateOverlapEvents(false);
    SetCanEverAffectNavigation(false);
    SetReceivesDecals(false);
    SetCastShadow(true);
    SetSkinnedAssetAndUpdate(Library->Body,true);
    SetBoundsScale(1.64f);
    RegisterComponent();
    SetComponentTickEnabled(false);
    for(int32 I=0;I<GetNumMaterials();++I)Layers.Add(CreateDynamicMaterialInstance(I));
    UE_LOG(LogTemp,Display,TEXT("OBORO FROST attached: %d bones, %d triangles, %d clips"),BoneSpaceTransforms.Num(),Library->Triangles,Library->Dances.Num());
    if(!RequiredBones.IsValid()||!BoneSpaceTransforms.Num())return false;
    Weave();
    return true;
}

void UOboroFrostPlayer::ResetPose()
{
    LastTime=-1;Playing=NAME_None;LastMove=-1;
    for(auto& Trail:Sweep)Trail.Reset();
}

bool UOboroFrostPlayer::SampleClip(FName Id,float Frame,TArray<FTransform>& Output)
{
    const auto* Entry=Library->Dances.Find(Id);
    if(!Entry||!*Entry)return false;
    FMemMark Mark(FMemStack::Get());
    FCompactPose Pose;
    Pose.SetBoneContainer(&RequiredBones);
    Pose.ResetToRefPose();
    FBlendedCurve Curve;
    Curve.InitFrom(RequiredBones);
    UE::Anim::FStackAttributeContainer Attributes;
    FAnimationPoseData Data(Pose,Curve,Attributes);
    const double Time=FMath::Clamp(double(Frame)/60.,0.,double((*Entry)->GetPlayLength()));
    (*Entry)->GetBonePose(Data,FAnimExtractContext(Time));
    Output.SetNumUninitialized(BoneSpaceTransforms.Num());
    for(auto I:Pose.ForEachBoneIndex())
    {
        const int32 K=RequiredBones.MakeMeshPoseIndex(I).GetInt();
        Output[K]=Pose[I];
    }
    return true;
}

void UOboroFrostPlayer::Follow(const Oboro::Match& M,float Ash)
{
    using namespace Oboro;
    using namespace OboroSpace;
    const Fighter& A=M.oni;
    const float Dt=M.clock-LastTime;
    const bool bReset=LastTime<0||Dt<-.0001f||Dt>.19f||LastMove>A.moveID;
    if(IsVisible()!=(Ash<.998f))SetVisibility(Ash<.998f);
    SetRelativeTransform(FTransform(Turn(0,-(A.feet.ready?A.feet.heading:A.facing),0),World(A.p.x,0,A.p.z),FVector(1.17)));
    if(!bReset&&Dt==0&&LastMove==A.moveID)return;
    FFrostTake Take=FrostTake(M);
    // A second break can renew the kneeling state without a rise in between.
    // Keep advancing this pose instead of starting the descent over from standing.
    if(!bReset&&A.act==Kneel&&Playing==Take.Name)
        Take.Frame=FMath::Min(120.f,HeldFrame+60.f*Dt);
    HeldFrame=Take.Frame;
    if(!SampleClip(Take.Name,Take.Frame,TargetPose))
        SampleClip(TEXT("Vigil"),FMath::Fmod(M.clock*60.f,240.f),TargetPose);
    if(TargetPose.Num()!=BoneSpaceTransforms.Num())return;
    if(bReset){BlendAge=1;BlendLength=0;}
    else if(Playing!=Take.Name||(LastMove!=A.moveID&&(A.act==Oboro::Invoke||A.act==Stagger)))
    {
        PreviousPose=PrimaryPose;
        BlendAge=0;
        BlendLength=A.act==Stagger?(A.previous.act==Kneel?.169f:.119f):
            A.act==Oboro::Invoke?.145f:A.act==Windup?.139f:A.act==Idle?.192f:.152f;
    }
    LastTime=M.clock;LastMove=A.moveID;Playing=Take.Name;
    BlendAge+=FMath::Max(0.f,Dt);
    if(BlendAge<BlendLength)
    {
        const float Alpha=ease(BlendAge/BlendLength);
        for(int32 K=0;K<BoneSpaceTransforms.Num();++K)
            BoneSpaceTransforms[K].Blend(PreviousPose[K],TargetPose[K],Alpha);
    }
    else BoneSpaceTransforms=TargetPose;
    PrimaryPose=BoneSpaceTransforms;
    const bool bCut=bReset||FVector::DistSquared(GetComponentLocation(),PreviousOrigin)>265.*265.;
    Secondary(M,FMath::Max(0.f,Dt),bCut);
    PreviousOrigin=GetComponentLocation();
    PreviousRotation=GetComponentQuat();
    RefreshBoneTransforms(nullptr);
    Trails(M,bCut);
    const float Strength=A.act==Windup||A.act==Oboro::Invoke?A.progress():A.act==Cleave?1.f-.87f*A.progress():A.act==Ascend?.7f:0;
    const float Hurt=FMath::Max(0.f,A.flash-.028f)*1.93f;
    const FVector Contact=World(M.contact.x,1.37,M.contact.z);
    for(UMaterialInstanceDynamic* Layer:Layers)
    {
        if(!Layer)continue;
        Layer->SetScalarParameterValue(TEXT("Focus"),Strength);
        Layer->SetScalarParameterValue(TEXT("Ash"),Ash);
        Layer->SetScalarParameterValue(TEXT("Winter"),M.rage?1.f:0.f);
        if(Hurt>0)Layer->SetVectorParameterValue(TEXT("ImpactPoint"),Vec(Contact));
        Layer->SetVectorParameterValue(TEXT("Hit"),FLinearColor(Hurt,.47f*Hurt,.29f*Hurt));
    }
}

FVector UOboroFrostPlayer::Point(FName Bone) const
{
    return GetBoneTransform(GetBoneIndex(Bone)).GetLocation();
}
FVector UOboroFrostPlayer::FanTip(bool bLeft) const
{
    // Centre ray of the large and small blade, before pose rotation, in centimetres.
    const FTransform Pivot=GetBoneTransform(GetBoneIndex(bLeft?TEXT("fan_L"):TEXT("fan_R")));
    return Pivot.TransformPosition(bLeft?FVector(4.4,-6.7,-19.1):FVector(-8.1,-5.5,29.0));
}
FVector UOboroFrostPlayer::LightPoint(const Oboro::Match& M) const
{
    return FanTip(M.oni.act==Oboro::Invoke?M.volley==1:M.oni.variant==Oboro::Backcut);
}
