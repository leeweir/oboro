#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "OboroPreview.generated.h"

class AOboroDuel;
class ACameraActor;

// A scrubber in the editor. Rendering actors are transient and will never be baked into the map.
UCLASS()
class OBORO_API AOboroPreview : public AActor
{
    GENERATED_BODY()
public:
    AOboroPreview();
#if WITH_EDITOR
    virtual void PostRegisterAllComponents() override;
    virtual void PostUnregisterAllComponents() override;
    virtual void Destroyed() override;
    void SyncPreview();
    FDelegateHandle PreviewBinding;
#endif
#if WITH_EDITORONLY_DATA
    UPROPERTY(EditAnywhere,Category="Oboro",meta=(ClampMin="0",ClampMax="1718",UIMin="0",UIMax="1718",DisplayName="Preview frame (30 fps)"))
    int32 FrameNumber=145;
    UPROPERTY(EditAnywhere,Category="Oboro")
    TObjectPtr<ACameraActor> Shot;
    UPROPERTY(Transient) TObjectPtr<AOboroDuel> Tableau;
    int32 LastFrame=-1;
#endif
};
