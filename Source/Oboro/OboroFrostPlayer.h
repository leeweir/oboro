#pragma once
#include "CoreMinimal.h"
#include "Components/PoseableMeshComponent.h"
#include "OboroFrostPlayer.generated.h"

namespace Oboro { struct Match; }
class UOboroFrost;
class UMaterialInstanceDynamic;

enum class EFrostThread : uint8 { Hair, Fringe, Pony, Wisp, Sleeve, Hem, Cord, Bell, Tassel };
struct FFrostLink
{
    EFrostThread Type;
    int32 Bone,Parent,Driver;
    FVector Axis;
    float Phase,Depth;
    FVector End=FVector::ZeroVector;
    FVector Velocity=FVector::ZeroVector;
    FVector PriorRoot=FVector::ZeroVector;
    FVector PriorAxis=FVector::ZeroVector;
    FVector SolvedAxis=FVector::ZeroVector;
    FQuat Result=FQuat::Identity;
};

struct FFrostTrace
{
    FVector Base,Tip;
    float Time;
    int32 Stroke;
};

// Native animation sampling with a combat-driven time remap. This component never
// advances the match or feeds data back into hit tests, the verifier or the replay.
UCLASS()
class OBORO_API UOboroFrostPlayer final : public UPoseableMeshComponent
{
    GENERATED_BODY()
public:
    bool AttachToDuel(USceneComponent* Anchor);
    void ResetPose();
    void Follow(const Oboro::Match& Match,float Ash);
    FVector Point(FName Bone) const;
    FVector FanTip(bool bLeft) const;
    FVector LightPoint(const Oboro::Match& Match) const;
    TArray<FFrostTrace> Sweep[2];

private:
    UPROPERTY() TObjectPtr<UOboroFrost> Library;
    UPROPERTY() TArray<TObjectPtr<UMaterialInstanceDynamic>> Layers;
    TArray<FTransform> PreviousPose,TargetPose,PrimaryPose,WorldPose;
    TArray<FFrostLink> Silk;
    FVector PreviousOrigin=FVector::ZeroVector;
    FQuat PreviousRotation=FQuat::Identity;
    int32 Thigh[2]{},Calf[2]{},Ankle[2]{},Neck=0,Hips=0,Head=0;
    FVector RestAnkle[2]{};
    TArray<int32> Panel;
    TArray<double> Compression;
    TArray<FVector> BindPoints;
    double Fold[10]{};
    void GatherHem(float Dt,bool bReset);
    void Weave();
    void FootContact(const Oboro::Match& Match,float Dt,bool bReset);
    void Trails(const Oboro::Match& Match,bool bReset);
    FName Playing;
    float LastTime=-1,BlendAge=0,BlendLength=0,HeldFrame=0,Plant=0;
    FVector Planted[2]{};
    int32 LastMove=-1;
    bool SampleClip(FName Id,float Frame,TArray<FTransform>& Output);
    void Secondary(const Oboro::Match& Match,float Dt,bool bReset);
};
