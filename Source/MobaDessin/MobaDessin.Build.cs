using UnrealBuildTool;
/** Dessin groupe de l'interface. Module a part : le moteur doit connaitre ses programmes graphiques avant de demarrer (PostConfigInit). */
public class MobaDessin : ModuleRules
{
	public MobaDessin(ReadOnlyTargetRules Target) : base(Target)
	{
		PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
		bUseUnity = false;
		PublicIncludePaths.Add(ModuleDirectory);
		PublicDependencyModuleNames.AddRange(new string[] { "Core", "CoreUObject", "Engine", "RenderCore", "RHI", "SlateCore" });
	}
}