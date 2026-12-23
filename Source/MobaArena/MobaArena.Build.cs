using UnrealBuildTool;
public class MobaArena : ModuleRules
{
	public MobaArena(ReadOnlyTargetRules Target) : base(Target)
	{
		PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
		bUseUnity = false;
		PublicDependencyModuleNames.AddRange(new string[] {
			"Core", "CoreUObject", "Engine", "InputCore", "AIModule", "NavigationSystem", "GameplayTasks", "Slate", "SlateCore", "RenderCore", "RHI", "AssetRegistry", "Sockets", "Json", "ImageWrapper", "ImageCore", "ApplicationCore", "ProceduralMeshComponent", "MeshDescription", "StaticMeshDescription"
		});
		// Atelier d'import des squelettes (MobaBetesOutil) : seulement dans l'editeur
		if (Target.bBuildEditor) { PrivateDependencyModuleNames.AddRange(new string[] { "UnrealEd", "SkeletalMeshDescription", "SkeletalMeshUtilitiesCommon", "AnimationCore" }); }
	}
}