using UnrealBuildTool;

public class Falls59EditorTarget : TargetRules
{
    public Falls59EditorTarget(TargetInfo Target) : base(Target)
    {
        Type = TargetType.Editor;
        DefaultBuildSettings = BuildSettingsVersion.Latest;
        IncludeOrderVersion = EngineIncludeOrderVersion.Latest;
        ExtraModuleNames.Add("Falls59");
    }
}
