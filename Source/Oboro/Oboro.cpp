#include "Modules/ModuleManager.h"

#if WITH_EDITOR
#include "OboroAssembly.h"
#include "UObject/ICookInfo.h"

class FOboroGameModule final : public FDefaultGameModuleImpl
{
public:
    virtual void StartupModule() override
    {
        FDefaultGameModuleImpl::StartupModule();
        // These data assets hold hard references to the live static meshes.
        // Cooking all of Sculpts would also ship every retired rigid fighter.
        CookHandle=UE::Cook::FDelegates::ModifyCook.AddLambda(
            [](UE::Cook::ICookInfo&,TArray<UE::Cook::FPackageCookRule>& Rules)
        {
            for(const TCHAR* Name:OboroScenery::Assemblies)
            {
                auto& Rule=Rules.AddDefaulted_GetRef();
                Rule.PackageName=FName(*FString::Printf(TEXT("/Game/Oboro/Sculpts/DA_%s"),Name));
                Rule.InstigatorName=TEXT("OboroScenery");
                Rule.CookRule=UE::Cook::EPackageCookRule::AddToCook;
            }
        });
    }

    virtual void ShutdownModule() override
    {
        UE::Cook::FDelegates::ModifyCook.Remove(CookHandle);
        FDefaultGameModuleImpl::ShutdownModule();
    }
private:
    FDelegateHandle CookHandle;
};
#else
using FOboroGameModule=FDefaultGameModuleImpl;
#endif

IMPLEMENT_PRIMARY_GAME_MODULE(FOboroGameModule, Oboro, "Oboro");
