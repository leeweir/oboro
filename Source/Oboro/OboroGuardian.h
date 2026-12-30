#pragma once
#include "CoreMinimal.h"
#include "Components/PoseableMeshComponent.h"
#include "GuardianMotion.h"
#include "OboroGuardian.generated.h"

class UMaterialInstanceDynamic;

/** One skin, in-place retargeting, and secondary motion per equipped combatant. */
UCLASS(Transient)
class OBORO_API UOboroGuardian : public UPoseableMeshComponent
{
    GENERATED_BODY()
public:
    bool AttachToDuel(USceneComponent* Anchor,Oboro::Ward::Kind Kind,UMaterialInstanceDynamic* Echo=nullptr);
    void ResetPose();
    void Follow(const Oboro::Match& Match,const Oboro::Frame& Sample,bool bEcho=false);
    void Advance(const Oboro::Match& Match,const Oboro::Frame& Sample,bool bEcho=false);
    Oboro::Frame::Edge Edge() const{return Rig.blade();}
    Oboro::V Plant(int32 Side)const;
    FVector Point(int32 Pin) const;
private:
    UPROPERTY() TArray<TObjectPtr<UMaterialInstanceDynamic>> Layers;
    Oboro::Ward::Motion Rig;
    int32 Map[Oboro::Ward::PinCount]{};
    TArray<FTransform> Solved;
};
