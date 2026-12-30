using UnrealBuildTool;
public class MobaArena : ModuleRules
{
	public MobaArena(ReadOnlyTargetRules Target) : base(Target)
	{
		PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
		bUseUnity = false;
		PublicDependencyModuleNames.AddRange(new string[] {
			"Core", "CoreUObject", "Engine", "InputCore", "AIModule", "NavigationSystem", "GameplayTasks", "Slate", "SlateCore", "RenderCore", "RHI", "AssetRegistry", "Sockets", "WebSockets", "Json", "ImageWrapper", "ImageCore", "ApplicationCore", "AudioMixer", "ProceduralMeshComponent", "MeshDescription", "StaticMeshDescription", "MobaDessin"
		});
		// La signature du compte Epicube (MobaEpicube.cpp)
		AddEngineThirdPartyPrivateStaticDependencies(Target, "OpenSSL");
		// Atelier d'import des squelettes (MobaBetesOutil) : seulement dans l'editeur
		if (Target.bBuildEditor) { PrivateDependencyModuleNames.AddRange(new string[] { "UnrealEd", "SkeletalMeshDescription", "SkeletalMeshUtilitiesCommon", "AnimationCore" }); }
	}
}