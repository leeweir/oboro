#pragma once
#include "CoreMinimal.h"
#include "Engine/DataAsset.h"
#include "OboroFrost.generated.h"

class UAnimSequence;
class USkeletalMesh;

/** Low contour of the actual weighted garment, sampled once at import. */
USTRUCT()
struct FOboroSilkPin
{
    GENERATED_BODY()
    UPROPERTY() FVector Position=FVector::ZeroVector;
    UPROPERTY() int32 Index[4]{};
    UPROPERTY() float Weight[4]{};
};

/** Native skin and in-place choreography. Combat timing and root travel remain owned by Duel. */
UCLASS(BlueprintType)
class OBORO_API UOboroFrost : public UDataAsset
{
    GENERATED_BODY()
public:
    UPROPERTY(VisibleAnywhere,Category="Frost") TObjectPtr<USkeletalMesh> Body;
    UPROPERTY(VisibleAnywhere,Category="Frost") TMap<FName,TObjectPtr<UAnimSequence>> Dances;
    UPROPERTY(VisibleAnywhere,Category="Frost") int32 Triangles=0;
    UPROPERTY() TArray<FOboroSilkPin> Contour;
    UPROPERTY() TArray<FVector> LeftSole;
    UPROPERTY() TArray<FVector> RightSole;

    UFUNCTION(BlueprintCallable,Category="Frost",meta=(DevelopmentOnly))
    static UOboroFrost* BakeFrost(bool bMotionOnly=false);

    /** Editor-only FSK1 import for the four procedurally animated combatants. */
    UFUNCTION(BlueprintCallable,Category="Oboro",meta=(DevelopmentOnly))
    static USkeletalMesh* BakeGuardian(const FString& Role);
};
