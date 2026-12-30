#include "OboroFrostPlayer.h"
#include "OboroFrost.h"
#include "OboroSpace.h"
#include "Engine/SkeletalMesh.h"

namespace
{
using EThread=EFrostThread;
using FLink=FFrostLink;

struct FSuspension
{
    double Frequency,Damping,Cone,Gust,Weight;
};

// Natural angular frequency in radians/s, damping ratio, cone limit, breeze and
// weight. The authored rest direction already contains the principal gravity fold.
FSuspension Fabric(EThread Type,double R)
{
    switch(Type)
    {
    case EThread::Hair:   return {23.-11.*R,.67,11.+19.*R,.155,.064};
    case EThread::Fringe: return {31.-13.*R,.71,8.+16.*R,.084,.033};
    case EThread::Pony:   return {21.-10.*R,.63,13.+22.*R,.216,.073};
    case EThread::Wisp:   return {19.-9.*R,.57,13.+21.*R,.327,.031};
    case EThread::Sleeve: return {24.-12.*R,.71,14.+25.*R,.164,.135};
    case EThread::Hem:    return {28.-14.*R,.76,8.+18.*R,.133,.083};
    case EThread::Cord:   return {28.-9.*R,.63,12.+19.*R,.082,.153};
    case EThread::Bell:   return {22.,.49,34.,.043,.182};
    case EThread::Tassel: return {35.-9.*R,.58,14.+16.*R,.147,.125};
    }
    return {23.,.7,15.,.1,.1};
}
FVector ConstrainSwing(const FVector& Rest,const FVector& Axis,double Limit)
{
    const double Dot=FVector::DotProduct(Rest,Axis);
    if(Dot>=FMath::Cos(Limit))return Axis;
    const FVector Perp=(Axis-Rest*Dot).GetSafeNormal();
    if(Perp.IsNearlyZero())return Rest;
    return Rest*FMath::Cos(Limit)+Perp*FMath::Sin(Limit);
}
FVector RejectCapsule(FVector P,FVector A,FVector B,double Radius)
{
    const FVector AB=B-A;
    const double T=FMath::Clamp(FVector::DotProduct(P-A,AB)/FMath::Max(.001,AB.SizeSquared()),0.,1.);
    const FVector Centre=A+T*AB;
    const FVector V=P-Centre;
    if(V.SizeSquared()<Radius*Radius)return Centre+V.GetSafeNormal()*Radius;
    return P;
}
}

void UOboroFrostPlayer::Weave()
{
    const FReferenceSkeleton& Bones=GetSkinnedAsset()->GetRefSkeleton();
    const auto& Rest=Bones.GetRefBonePose();
    Silk.Reset(85);
    auto Chain=[&](EThread Type,const FString& Prefix,int32 Count,float Phase,bool bBell=false)
    {
        auto BoneAt=[&](int32 I){return GetBoneIndex(FName(*(Prefix+FString::FromInt(I))));};
        int32 Driver=INDEX_NONE;
        for(int32 J=0;J<Count;++J)
        {
            const int32 Bone=BoneAt(J);
            if(Bone==INDEX_NONE)return;
            const int32 Next=J+1<Count?BoneAt(J+1):bBell?GetBoneIndex(FName(*(TEXT("bell")+Prefix.Mid(3,2)))):INDEX_NONE;
            const FVector Axis=Rest[Next==INDEX_NONE?Bone:Next].GetLocation();
            FLink& Link=Silk.AddDefaulted_GetRef();
            Link.Bone=Bone;
            Link.Driver=Driver;
            Link.Parent=Bones.GetParentIndex(Bone);
            Link.Axis=Axis;
            Link.Phase=Phase;
            Link.Depth=float(J)/float(Count-1);
            Link.Type=Type;
            Driver=Silk.Num()-1;
            if(J==Count-1&&bBell&&Next!=INDEX_NONE)
            {
                FLink& Bell=Silk.AddDefaulted_GetRef();
                Bell.Bone=Next;Bell.Driver=Driver;Bell.Parent=Bone;
                Bell.Axis=FVector(0,0,-3.8);
                Bell.Phase=Phase;Bell.Depth=1;Bell.Type=EThread::Bell;
            }
        }
    };
    for(int32 I=0;I<3;++I)Chain(EThread::Hair,FString::Printf(TEXT("locks%d_"),I),5,I*.684f);
    Chain(EThread::Pony,TEXT("ponytail_"),5,1.49f);
    Chain(EThread::Wisp,TEXT("wisps_"),5,2.15f);
    Chain(EThread::Tassel,TEXT("tassel_"),2,.93f);
    for(int32 S=0;S<2;++S)
    {
        const FString Side=S?TEXT("_R"):TEXT("_L");
        Chain(EThread::Fringe,TEXT("temple")+Side+TEXT("_"),4,.61f+S*1.93f);
        Chain(EThread::Sleeve,TEXT("sleeve")+Side+TEXT("_"),5,1.88f+S*.78f);
        Chain(EThread::Cord,TEXT("tie")+Side+TEXT("_"),3,2.31f+S*1.09f,true);
        Thigh[S]=GetBoneIndex(FName(*(TEXT("thigh")+Side)));
        Calf[S]=GetBoneIndex(FName(*(TEXT("calf")+Side)));
        Ankle[S]=GetBoneIndex(FName(*(TEXT("foot")+Side)));
        FTransform Foot=FTransform::Identity;
        for(int32 I=Ankle[S];I>=0;I=Bones.GetParentIndex(I))Foot=Foot*Rest[I];
        RestAnkle[S]=Foot.GetTranslation();
    }
    for(int32 I=0;I<8;++I)Chain(EThread::Hem,FString::Printf(TEXT("hem%d_"),I),4,I*.785398f);
    Head=GetBoneIndex(TEXT("head"));Neck=GetBoneIndex(TEXT("neck"));Hips=GetBoneIndex(TEXT("pelvis"));
    WorldPose.SetNum(BoneSpaceTransforms.Num());
    Panel.Init(INDEX_NONE,Bones.GetNum());
    Compression.Init(0,Bones.GetNum());
    BindPoints.SetNum(Bones.GetNum());
    int32 Cut=-1;
    for(int32 K=0;K<Bones.GetNum();++K)
    {
        const int32 Parent=Bones.GetParentIndex(K);
        BindPoints[K]=Rest[K].GetLocation()+(Parent<0?FVector::ZeroVector:BindPoints[Parent]);
    }
    for(auto& Link:Silk)
    {
        if(Link.Type!=EThread::Hem&&Link.Type!=EThread::Sleeve)continue;
        if(Link.Driver<0)++Cut;
        Panel[Link.Bone]=Cut;
        Compression[Link.Bone]=FMath::Pow(Link.Depth,1.36);
    }
    check(Cut==9);
    UE_LOG(LogTemp,Display,TEXT("OBORO SILK %d articulated links, %d contour pins, %d sole samples"),Silk.Num(),Library->Contour.Num(),Library->LeftSole.Num()+Library->RightSole.Num());
}

void UOboroFrostPlayer::FootContact(const Oboro::Match& M,float Dt,bool bReset)
{
    const auto& Feet=M.oni.feet;
    const float TargetPlant=M.oni.act==Oboro::Idle?1.f:0.f;
    Plant=bReset?TargetPlant:FMath::Lerp(Plant,TargetPlant,1.f-FMath::Exp(-13.f*Dt));
    const bool bEnding=M.oni.act==Oboro::Fallen||M.result;
    const bool bSkip=!Feet.ready||!M.started;
    const auto Scale=GetComponentScale();
    auto Support=[&](int32 I,const FQuat& Rotation)
    {
        double Z=GetComponentLocation().Z;
        const auto& Contour=I?Library->RightSole:Library->LeftSole;
        for(const auto& Pt:Contour)
            Z=FMath::Max(Z,GetComponentLocation().Z+.049-Rotation.RotateVector((Pt-RestAnkle[I])*Scale).Z);
        return Z;
    };
    if(bSkip)
    {
        for(int32 I=0;I<2;++I)
        {
            auto& Heel=WorldPose[Ankle[I]];
            const double Z=Support(I,Heel.GetRotation());
            if(Z>Heel.GetLocation().Z)
            {
                const auto& Parent=WorldPose[Calf[I]];
                Heel.AddToTranslation(FVector(0,0,Z-Heel.GetLocation().Z));
                BoneSpaceTransforms[Ankle[I]].SetTranslation(Parent.InverseTransformPosition(Heel.GetLocation()));
            }
            Planted[I]=GetComponentTransform().InverseTransformPosition(Heel.GetLocation());
        }
        return;
    }
    const FReferenceSkeleton& Bones=GetSkinnedAsset()->GetRefSkeleton();
    const auto Front=Oboro::dir(Feet.heading);
    for(int32 I=0;I<2;++I)
    {
        const auto Rest=Oboro::Footwork::rest(I,1.17f,Feet.walk,M.oni.act==Oboro::Kneel,false);
        const auto Normal=M.oni.p+(Front.right()*(Rest.x*.536f)-Front*(Rest.z*(.61f+.39f*.536f)))*1.17f;
        const auto Offset=Feet.sole[I]-Normal;
        const int32 A=Thigh[I],B=Calf[I],C=Ankle[I];
        const FVector Hip=WorldPose[A].GetLocation(),Knee=WorldPose[B].GetLocation(),Heel=WorldPose[C].GetLocation();
        const FVector Anchor=GetComponentTransform().TransformPosition(RestAnkle[I]);
        const double Lift=bEnding?0.:Feet.height[I]*95.;
        const double Pull=.43+.52*Plant;
        const FVector Reach=bEnding?FVector::ZeroVector:OboroSpace::World(Offset.x,0,Offset.z).GetClampedToMaxSize(24.);
        FVector Goal=Heel+Reach*(Pull*Feet.grounded);
        Goal=FMath::Lerp(Goal,Anchor+Reach,.85*Plant);
        Goal.Z=FMath::Max(Goal.Z,Anchor.Z+Lift);
        const FVector LocalGoal=GetComponentTransform().InverseTransformPosition(Goal);
        Planted[I]=bReset?LocalGoal:Planted[I]+(LocalGoal-Planted[I]).GetClampedToMaxSize(372.*Dt);
        Goal=GetComponentTransform().TransformPosition(Planted[I]);
        // A local-space blend across a bent knee can sink the heel, even if
        // both source clips are planted. Sample the real sandal under its
        // final rotation, including the recovery after the player falls.
        const FQuat Twist=bEnding?FQuat::Identity:
            FQuat(GetRightVector(),-.57*Feet.roll[I])*FQuat(FVector::UpVector,Oboro::angleDiff(Feet.heading,Feet.yaw[I])*.51);
        const FQuat FootRotation=Twist*WorldPose[C].GetRotation();
        const double MinHeight=FMath::Max(Anchor.Z,Support(I,FootRotation));
        if(Goal.Z<MinHeight)
        {
            Goal.Z=MinHeight;
            Planted[I]=GetComponentTransform().InverseTransformPosition(Goal);
        }
        const double L1=(Hip-Knee).Size(),L2=(Knee-Heel).Size();
        const FVector Axis=(Goal-Hip).GetSafeNormal();
        const double Length=FMath::Clamp((Goal-Hip).Size(),FMath::Abs(L1-L2)+.5,L1+L2-.05);
        const double Along=(L1*L1-L2*L2+Length*Length)/(2.*Length);
        const FVector Pole=GetForwardVector()+GetRightVector()*(I?.36:-.36);
        const FVector Bend=(Pole-Axis*FVector::DotProduct(Pole,Axis)).GetSafeNormal();
        const FVector Target=Hip+Axis*Along+Bend*FMath::Sqrt(FMath::Max(0.,L1*L1-Along*Along));
        const FQuat Rotations[]={
            FQuat::FindBetweenNormals((Knee-Hip).GetSafeNormal(),(Target-Hip).GetSafeNormal())*WorldPose[A].GetRotation(),
            FQuat::FindBetweenNormals((Heel-Knee).GetSafeNormal(),(Goal-Target).GetSafeNormal())*WorldPose[B].GetRotation(),
            FootRotation
        };
        int32 J=0;
        for(int32 K:{A,B,C})
        {
            const auto& Parent=WorldPose[Bones.GetParentIndex(K)];
            auto& Local=BoneSpaceTransforms[K];
            Local.SetRotation((Parent.GetRotation().Inverse()*Rotations[J++]).GetNormalized());
            if(K==C)Local.SetTranslation(Parent.InverseTransformPosition(Goal));
            WorldPose[K]=Local*Parent;
        }
    }
}

void UOboroFrostPlayer::Secondary(const Oboro::Match& M,float Dt,bool bReset)
{
    const FReferenceSkeleton& Bones=GetSkinnedAsset()->GetRefSkeleton();
    for(int32 I=0;I<BoneSpaceTransforms.Num();++I)
    {
        const int32 Parent=Bones.GetParentIndex(I);
        WorldPose[I]=BoneSpaceTransforms[I]*(Parent<0?GetComponentTransform():WorldPose[Parent]);
    }
    FootContact(M,Dt,bReset);
    const int32 Steps=FMath::Clamp(FMath::CeilToInt(Dt*120.f-.0001f),1,24);
    const double H=Dt/Steps;
    const float Clock=M.clock;
    const FVector Hip=WorldPose[Hips].GetLocation();
    const FVector Collar=WorldPose[Neck].GetLocation();
    const FVector Skull=WorldPose[Head].TransformPosition(FVector(0,0,14.5));
    const double Burst=M.oni.act==Oboro::Cleave?1.-M.oni.progress():
        M.oni.act==Oboro::Invoke?FMath::Square(double(M.oni.progress())):
        M.oni.act==Oboro::Ascend?FMath::Sin(M.oni.progress()*UE_PI):0.;
    const double Gale=.57+.21*M.rage+.81*Burst;
    // Carry the excess root motion in component space. Fast lunges, retargets
    // between volleys and the cut into the finisher may move the anchor much
    // further than textile inertia should travel in a single simulation step.
    if(!bReset)
    {
        const FVector Delta=GetComponentLocation()-PreviousOrigin;
        const FVector Carry=Delta-Delta.GetClampedToMaxSize(278.*Dt);
        const FQuat DeltaR=(GetComponentQuat()*PreviousRotation.Inverse()).GetNormalized();
        const double Theta=FQuat::Identity.AngularDistance(DeltaR);
        const double Blend=Theta>.00001?FMath::Clamp(1.-4.1*Dt/Theta,0.,1.):0.;
        if(Blend>0||!Carry.IsNearlyZero())
        {
            const FQuat R=FQuat::Slerp(FQuat::Identity,DeltaR,Blend);
            for(auto& Link:Silk)
            {
                Link.End=PreviousOrigin+Carry+R.RotateVector(Link.End-PreviousOrigin);
                Link.PriorRoot=PreviousOrigin+Carry+R.RotateVector(Link.PriorRoot-PreviousOrigin);
                Link.PriorAxis=R.RotateVector(Link.PriorAxis);
                Link.SolvedAxis=R.RotateVector(Link.SolvedAxis);
                Link.Velocity=R.RotateVector(Link.Velocity);
            }
        }
    }
    for(int32 Step=1;Step<=Steps;++Step)
    {
        const double Alpha=double(Step)/Steps;
        const double T=Clock-Dt+Step*H;
        const FVector Wind=FVector(-.49+.32*FMath::Cos(T*2.04),.43+.47*FMath::Sin(T*1.96+.87),.106*FMath::Sin(T*4.2))*Gale;
        for(auto& Link:Silk)
        {
            const auto& Pose=WorldPose[Link.Bone];
            const FVector GoalAxis=Pose.TransformVector(Link.Axis);
            const double Length=FMath::Max(1.,GoalAxis.Size());
            const bool bDriven=Link.Driver!=INDEX_NONE;
            const FVector Now=Pose.GetLocation();
            const FVector Origin=bDriven?Silk[Link.Driver].End:(bReset?Now:FMath::Lerp(Link.PriorRoot,Now,Alpha));
            const FVector Rest=(bReset?GoalAxis:FMath::Lerp(Link.PriorAxis,GoalAxis,Alpha)).GetSafeNormal(.00001,FVector::DownVector);
            const auto Law=Fabric(Link.Type,Link.Depth);
            const bool bHem=Link.Type==EThread::Hem,bSleeve=Link.Type==EThread::Sleeve;
            const double Ripple=FMath::Sin(T*3.3+Link.Phase-Link.Depth*2.19)+.44*FMath::Sin(T*6.26-Link.Phase*3.-Link.Depth*1.73);
            const FVector Cross=FVector(-Rest.Y,Rest.X,.47*Ripple);
            const FVector Gust=Wind+(.26*Ripple)*GetRightVector()+Cross*(.36*Ripple);
            const double Exposure=Law.Gust*(.32+.84*Link.Depth);
            const FVector RestDir=(Rest+Gust*Exposure-FVector::UpVector*Law.Weight).GetSafeNormal();
            if(bReset)
            {
                Link.End=Origin+RestDir*Length;
                Link.Velocity=FVector::ZeroVector;
            }
            const FVector Last=Link.End;
            // Semi-implicit damped spring. Reproject after every substep, preserving
            // bone length and the cone about the dancer's authored direction.
            const FVector To=Origin+RestDir*Length;
            Link.Velocity+=(To-Link.End)*(H*Law.Frequency*Law.Frequency);
            Link.Velocity*=FMath::Exp(-2.*H*Law.Damping*Law.Frequency);
            FVector P=Link.End+Link.Velocity*H;
            if(bHem)
            {
                for(int32 I=0;I<2;++I)P=RejectCapsule(P,WorldPose[Calf[I]].GetLocation(),WorldPose[Ankle[I]].GetLocation(),9.8);
            }
            else if(Link.Type!=EThread::Tassel)
            {
                P=RejectCapsule(P,Hip,Collar,bSleeve?25.:17.8);
                P=RejectCapsule(P,Collar,Skull,bSleeve?18.:11.96);
            }
            FVector Axis=ConstrainSwing(Rest,(P-Origin).GetSafeNormal(.00001,Rest),FMath::DegreesToRadians(Law.Cone));
            if(!bReset&&(bHem||bSleeve))
            {
                // Limit the angular speed of a fold, without letting the lag
                // accumulate through the body on a sudden reversal.
                const double Rate=(bHem?4.35:5.9)+Link.Depth*(bHem?1.8:2.3);
                Axis=ConstrainSwing(Link.SolvedAxis,Axis,H*Rate);
                Axis=ConstrainSwing(Rest,Axis,FMath::DegreesToRadians(Law.Cone+(bHem?6.:13.)));
            }
            const double Floor=bHem?4.7:bSleeve?6.9:1.9;
            const double MinZ=FMath::Clamp((Floor-Origin.Z)/Length,-1.,1.);
            if(Axis.Z<MinZ)
            {
                FVector Radial=FVector(Axis.X,Axis.Y,0).GetSafeNormal(.00001,GetRightVector());
                Axis=Radial*FMath::Sqrt(1.-MinZ*MinZ)+FVector::UpVector*MinZ;
            }
            Link.SolvedAxis=Axis;
            Link.End=Origin+Axis*Length;
            if(H>.000001)Link.Velocity=((Link.End-Last)/H).GetClampedToMaxSize(870.);
            if(Step==Steps)
            {
                Link.Result=FQuat::FindBetweenNormals(Rest,Axis)*Pose.GetRotation();
                const FQuat Base=bDriven?Silk[Link.Driver].Result:WorldPose[Link.Parent].GetRotation();
                BoneSpaceTransforms[Link.Bone].SetRotation((Base.Inverse()*Link.Result).GetNormalized());
                Link.PriorRoot=Now;Link.PriorAxis=GoalAxis;
            }
        }
    }
    GatherHem(Dt,bReset);
}

void UOboroFrostPlayer::GatherHem(float Dt,bool bReset)
{
    // Endpoints alone miss the corners of broad, bias-cut panels. Skin the lower
    // contour against the solved pose, then compress the last folds towards the cuff.
    const auto& Bones=GetSkinnedAsset()->GetRefSkeleton();
    for(const auto& Link:Silk)
        WorldPose[Link.Bone]=BoneSpaceTransforms[Link.Bone]*WorldPose[Bones.GetParentIndex(Link.Bone)];
    double Required[10]{};
    for(const auto& Pin:Library->Contour)
    {
        double Height=0,Factor=0;
        for(int32 J=0;J<4;++J)
        {
            if(!Pin.Weight[J])continue;
            const int32 K=Pin.Index[J];
            Factor+=Pin.Weight[J]*Compression[K];
            Height+=Pin.Weight[J]*WorldPose[K].TransformPosition(Pin.Position-BindPoints[K]).Z;
        }
        // Leave clearance for corners between contour samples, especially
        // if a final collapse folds the middle of a sleeve under its cuff.
        constexpr double Clearance=2.12;
        if(Height>=Clearance||Factor<.094)continue;
        const double Rise=FMath::Min(39.,(Clearance-Height)/Factor);
        for(int32 J=0;J<4;++J)
        {
            const int32 Cut=Panel[Pin.Index[J]];
            if(Cut>=0&&Pin.Weight[J]>.018)Required[Cut]=FMath::Max(Required[Cut],Rise);
        }
    }
    for(int32 I=0;I<10;++I)
        Fold[I]=bReset?Required[I]:FMath::Max(Required[I],Fold[I]*FMath::Exp(-12.*Dt));
    for(const auto& Link:Silk)
    {
        const int32 Cut=Panel[Link.Bone];
        if(Cut<0)continue;
        const auto& Parent=WorldPose[Link.Parent];
        const double Depth=Compression[Link.Bone]-Compression[Link.Parent];
        BoneSpaceTransforms[Link.Bone].AddToTranslation(Parent.InverseTransformVector(FVector(0,0,Fold[Cut]*Depth)));
    }
}

void UOboroFrostPlayer::Trails(const Oboro::Match& M,bool bReset)
{
    const auto& A=M.oni;
    for(int32 I=0;I<2;++I)
    {
        auto& Track=Sweep[I];
        if(bReset)Track.Reset();
        while(Track.Num()&&M.clock-Track.Last().Time>.191f)Track.Pop(EAllowShrinking::No);
        const bool bBoth=A.variant==Oboro::BloodMoon||A.act==Oboro::Ascend||(A.act==Oboro::Invoke&&M.volley==2);
        const bool bLeft=A.act==Oboro::Invoke?M.volley==1:A.variant==Oboro::Backcut;
        const bool bStrike=A.act==Oboro::Cleave&&A.time<.342f;
        const bool bCast=A.act==Oboro::Invoke&&A.progress()>.69f&&A.time-A.duration<.169f;
        const bool bRise=A.act==Oboro::Ascend&&A.progress()>.27f&&A.progress()<.56f;
        if(!(bStrike||bCast||bRise)||(!bBoth&&bool(I)!=bLeft))continue;
        const FVector Pivot=Point(I?TEXT("fan_L"):TEXT("fan_R"));
        FVector End=FanTip(I!=0);
        if(bStrike)
        {
            const double Reach=A.variant==Oboro::BloodMoon?2.78:A.variant==Oboro::HelmSplitter?2.41:1.96;
            End=Pivot+(End-Pivot)*Reach;
        }
        if(Track.Num()&&FVector::DistSquared(End,Track[0].Tip)<.12)continue;
        if(Track.Num()>=32)Track.Pop(EAllowShrinking::No);
        Track.Insert(FFrostTrace{Pivot,End,M.clock,A.moveID},0);
    }
}
