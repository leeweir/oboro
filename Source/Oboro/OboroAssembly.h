#pragma once
#include "CoreMinimal.h"
#include "Engine/DataAsset.h"
#include "OboroAssembly.generated.h"

class UStaticMesh;

// The cook and the stage share this list. Old rigid versions of the five
// combatants remain editable, but are no longer needed by UE players.
namespace OboroScenery
{
    inline constexpr const TCHAR* Assemblies[]={TEXT("Sanctuary"),TEXT("Spirit"),TEXT("Ruins")};
}

USTRUCT()
struct FOboroLantern
{
    GENERATED_BODY()
    UPROPERTY(VisibleAnywhere,Category="Lantern") FVector Position = FVector::ZeroVector;
    UPROPERTY(VisibleAnywhere,Category="Lantern") float Size = 1;
};

USTRUCT()
struct FOboroPiece
{
    GENERATED_BODY()
    UPROPERTY(EditAnywhere,Category="Sculpt") TObjectPtr<UStaticMesh> Mesh = nullptr;
    UPROPERTY(VisibleAnywhere,Category="Sculpt") TArray<int32> Paint;
    UPROPERTY(VisibleAnywhere,Category="Sculpt") int32 Joint = -1;
    UPROPERTY(VisibleAnywhere,Category="Sculpt") bool bShadow = false;
};

UCLASS(BlueprintType)
class OBORO_API UOboroAssembly : public UDataAsset
{
    GENERATED_BODY()
public:
    UPROPERTY(EditAnywhere,Category="Oboro") TArray<FOboroPiece> Pieces;
    UPROPERTY(VisibleAnywhere,Category="Oboro") TArray<FOboroLantern> Lanterns;
    UPROPERTY(VisibleAnywhere,Category="Oboro") int32 Triangles=0;
    UFUNCTION(BlueprintCallable,Category="Oboro",meta=(DevelopmentOnly))
    static UOboroAssembly* BakeSculpt(const FString& SourceName);
};
