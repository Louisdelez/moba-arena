using UnrealBuildTool;
public class MobaArenaTarget : TargetRules
{
	public MobaArenaTarget(TargetInfo Target) : base(Target)
	{
		Type = TargetType.Game;
		DefaultBuildSettings = BuildSettingsVersion.V8;
		IncludeOrderVersion = EngineIncludeOrderVersion.Unreal5_9;
		ExtraModuleNames.Add("MobaArena");
		// Le jeu n'emporte que ce qui lui sert : sur les 254 modules qu'Unreal joint d'office, une dizaine suffit. L'editeur, lui, garde tout.
		ApplyTrimProfile("DesktopMinimal"); bWithServerCode = true;
		EnablePlugins.Remove("GameplayStateTree"); EnablePlugins.AddRange(new string[] { "ProceduralMeshComponent", "WindowsDeviceProfileSelector" });
	}
}