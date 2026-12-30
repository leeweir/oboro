using UnrealBuildTool;

public class Oboro : ModuleRules
{
    public Oboro(ReadOnlyTargetRules Target) : base(Target)
    {
        PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
        PublicDependencyModuleNames.AddRange(new[] {
            "Core", "CoreUObject", "Engine", "InputCore", "ProceduralMeshComponent"
        });
        PrivateDependencyModuleNames.AddRange(new[] { "RenderCore", "RHI" });
        if (Target.Platform == UnrealTargetPlatform.Mac)
            PrivateDependencyModuleNames.AddRange(new[] { "PixelStreaming2", "PixelStreaming2Core" });
        if (Target.bBuildEditor)
            PrivateDependencyModuleNames.AddRange(new[] { "ImageCore", "AssetRegistry", "MeshDescription", "StaticMeshDescription", "SkeletalMeshDescription", "AnimationCore" });
    }
}
