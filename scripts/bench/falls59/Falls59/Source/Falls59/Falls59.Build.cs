using UnrealBuildTool;

public class Falls59 : ModuleRules
{
    public Falls59(ReadOnlyTargetRules Target) : base(Target)
    {
        PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
        PrivateDependencyModuleNames.AddRange(new [] { "RenderCore", "RHI" });
        PublicDependencyModuleNames.AddRange(new [] { "Core", "CoreUObject", "Engine", "Json", "ProceduralMeshComponent", "Niagara" });
    }
}
