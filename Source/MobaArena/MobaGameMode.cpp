#include "MobaGameMode.h"
#include "MobaBati.h"
#include "MobaMods.h"
#include "MobaMiroir.h"
#include "MobaEnLigne.h"
#include "MobaBeteAnim.h"
#include "Components/SkeletalMeshComponent.h"
#include "NavigationSystem.h"
#include "Materials/MaterialParameterCollection.h"
#include "Materials/MaterialParameterCollectionInstance.h"
#include "MobaArena.h"
#include "MobaCartes.h"
#include "MobaDomination.h"
#include "MobaCompagnons.h"
#include "MobaCreatures.h"
#include "MobaFx.h"
#include "MobaHUD.h"
#include "MobaHero.h"
#include "MobaClient.h"
#include "MobaReglages.h"
#include "MobaRunes.h"
#include "MobaPlayerController.h"
#include "MobaVision.h"
#include "MobaWorld.h"
#include "MobaStudio.h"
#include "MobaParticules.h"
#include "MobaSurvie.h"
#include "MobaPaysage.h"
#include "MobaTerres.h"
#include "MobaArene.h"
#include "MobaNuee.h"
#include "MobaSon.h"
#include "Engine/GameViewportClient.h"
#include "Engine/Texture2D.h"
#include "TextureResource.h"
#include "Engine/SkeletalMesh.h"
#include "UObject/UObjectIterator.h"
#include "AssetRegistry/AssetRegistryModule.h"
#include "AssetRegistry/IAssetRegistry.h"
#include "Engine/AssetManager.h"
#include "Engine/StreamableManager.h"
#include "Engine/World.h"
#include "Engine/Engine.h"
#include "EngineUtils.h"
#include "GameFramework/WorldSettings.h"
#include "HAL/PlatformMisc.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "UnrealClient.h"
#include "RHI.h"
#include "DeviceProfiles/DeviceProfile.h"
#include "DeviceProfiles/DeviceProfileManager.h"
#include "Engine/TextureLODSettings.h"
#include "DynamicRHI.h"
#if WITH_EDITOR
#include "ShaderCompiler.h"
#endif

AMobaGameMode::AMobaGameMode()
{
	PrimaryActorTick.bCanEverTick = true;
	DefaultPawnClass = AMobaCameraPawn::StaticClass();
	PlayerControllerClass = AMobaPlayerController::StaticClass();
	HUDClass = AMobaHUD::StaticClass();
}

AMobaGameMode* AMobaGameMode::Get(const UObject* Ctx)
{
	const UWorld* W = Ctx ? Ctx->GetWorld() : nullptr;
	return W ? W->GetAuthGameMode<AMobaGameMode>() : nullptr;
}

void AMobaGameMode::BeginPlay()
{
	Super::BeginPlay(); bEnLigne = Moba::Serveur() || Moba::Miroir();
	Moba::FixeCarte(GetWorld()); NextWave = Moba::Carte().PremiereVague; MobaMods::Batit(this); MobaMods::PoseCamps(this);
	GAreScreenMessagesEnabled = false; // pas de messages techniques du moteur a l'ecran
	for (TActorIterator<AMobaLane> It(GetWorld()); It; ++It) { Lanes.Add(*It); }
	int32 N = 0;
	for (TActorIterator<AMobaBrush> It(GetWorld()); It; ++It) { It->Id = N++; Brushes.Add(*It); }
	for (TActorIterator<AMobaCamp> It(GetWorld()); It; ++It) { Camps.Add(*It); }
	for (TActorIterator<AMobaAltar> It(GetWorld()); It; ++It) { Altars.Add(*It); }
	for (TActorIterator<AMobaShop> It(GetWorld()); It; ++It) { Shops.Add(*It); }
	for (TActorIterator<AMobaRelic> It(GetWorld()); It; ++It) { Relic = *It; Relics.Add(*It); }
	for (TActorIterator<AMobaPoint> It(GetWorld()); It; ++It) { Points.Add(*It); } Points.Sort([](const AMobaPoint& A, const AMobaPoint& B) { return A.Rang < B.Rang; });
	// En ligne, du cote rouge : chacun joue en bleu, les camps poses sur la carte sont retournes. Dans un jeu empaquete, les pieces de la carte se rhabillent ici.
	const bool bHabille = Moba::Envers() || FPlatformProperties::RequiresCookedData();
	for (TActorIterator<AMobaFountain> It(GetWorld()); It; ++It) { It->Team = Moba::Camp(It->Team); if (bHabille) { It->OnConstruction(It->GetActorTransform()); } }
	for (AMobaShop* X : Shops) { X->Team = Moba::Camp(X->Team); if (bHabille) { X->OnConstruction(X->GetActorTransform()); } }
	if (bHabille) { for (AMobaAltar* X : Altars) { X->OnConstruction(X->GetActorTransform()); } for (AMobaPoint* X : Points) { X->OnConstruction(X->GetActorTransform()); } }
	if (Moba::Carte().Regle == EMobaRegle::Terres) { Terres = AMobaTerres::Ouvre(this); } if (Moba::Carte().bEpreuve()) { Epreuve = AMobaEpreuve::Ouvre(this); }
	Vision = NewObject<UMobaVision>(this); Vision->Prepare(Brushes);
	Sources[0] = FountainOf(EMobaTeam::Blue); Sources[1] = FountainOf(EMobaTeam::Red);
	const bool bRoyale = Moba::Carte().Regle == EMobaRegle::Royale; if (bRoyale) { Survie = AMobaSurvie::Ouvre(this); }
	// Cinquante champions a la fois : leurs textures se contentent de la moitie du detail. La qualite des personnages les borne aussi, au chargement.
	if (UDeviceProfile* Pr = UDeviceProfileManager::Get().GetActiveProfile()) { if (UTextureLODSettings* Re = Pr->GetTextureLODSettings()) { static const int32 Cotes[5] = { 512, 1024, 2048, 4096, 4096 }; Re->GetTextureLODGroup(TEXTUREGROUP_Character).MaxLODSize = FMath::Min(bRoyale ? 2048 : 4096, Cotes[FMath::Clamp(MobaOpt::Num(EOpt::QPerso), 0, 4)]); } }
	UE_LOG(LogMoba, Display, TEXT("Carte : %d voies, %d herbes, %d camps, %d unites, %d autels, %d boutiques"), Lanes.Num(), Brushes.Num(), Camps.Num(), Units.Num(), Altars.Num(), Shops.Num());

	// Essais : chaque lecture du disque qui arrete le jeu en pleine partie se note au journal
	static bool bNote = false; if (!bNote && Moba::Essai()) { bNote = true; FCoreDelegates::OnSyncLoadPackage.AddLambda([](const FString& N) { const AMobaGameMode* G = GWorld ? GWorld->GetAuthGameMode<AMobaGameMode>() : nullptr; if (G && G->IsPlaying()) { UE_LOG(LogMoba, Display, TEXT("LU EN JEU : %s"), *N); } }); }
	const TCHAR* Cmd = FCommandLine::Get();
	bAuto = FParse::Value(Cmd, TEXT("MobaHero="), AutoHero);
	bAutoPlay = FParse::Param(Cmd, TEXT("MobaAutoPlay"));
	FParse::Value(Cmd, TEXT("MobaSpeed="), AutoSpeed);
	FParse::Value(Cmd, TEXT("MobaEnd="), AutoEnd);
	FParse::Value(Cmd, TEXT("MobaFocus="), AutoFocus);
	FParse::Value(Cmd, TEXT("MobaUI="), AutoUI);
	// Un essai qui passe des menus a une partie : la seconde carte a ses propres instants (-MobaShots2=, -MobaUI2=) et ses propres images
	static int32 Passe = 0; PassePhotos = Passe; if (FCString::Stristr(Cmd, TEXT("MobaShots="))) { ++Passe; } if (PassePhotos > 0) { FParse::Value(Cmd, TEXT("MobaUI2="), AutoUI); FParse::Value(Cmd, TEXT("MobaEnd2="), AutoEnd); }
	FString Shots; if ((PassePhotos > 0 && FParse::Value(Cmd, TEXT("MobaShots2="), Shots, false)) || FParse::Value(Cmd, TEXT("MobaShots="), Shots, false)) { TArray<FString> P; Shots.ParseIntoArray(P, TEXT("+")); for (const FString& S : P) { AutoShots.Add(FCString::Atof(*S)); } }

	bStudio = FString(Cmd).Contains(TEXT("MobaStudio="));
	SelectCamera = bRoyale ? FVector::ZeroVector : FountainOf(EMobaTeam::Blue); if (Terres) { SelectCamera = Terres->Regarde0(); } if (Epreuve) { SelectCamera = Epreuve->Regarde0(); }
	// Les menus sont peints : la carte n'est dessinee qu'a partir du chargement, une fois toutes ses donnees arrivees.
	if (UGameViewportClient* V = GetWorld()->GetGameViewport()) { V->bDisableWorldRendering = !bStudio; }
	UpdateProtection();
	Preload();
	if (UMobaEnLigne* L = UMobaEnLigne::Get(this)) { L->Niveau(this); }
}

/** Decor pose dans les niveaux : chaque carte appelle le sien en s'ouvrant, il n'a rien a faire dans la memoire des autres. */
static bool Decor(const FString& Nom, bool bTours, bool bTerres)
{
	for (const TCHAR* X : { TEXT("SM_E_"), TEXT("T_E_"), TEXT("MI_E_"), TEXT("T_UI_E_"), TEXT("T_UI_N_"), TEXT("SM_K_"), TEXT("T_K_"), TEXT("MI_K_"), TEXT("T_Sol"), TEXT("T_Zone"), TEXT("M_Sol"), TEXT("MI_Sol"), TEXT("M_Ground") }) { if (Nom.StartsWith(X)) { return true; } }
	if (!bTerres && (Nom.StartsWith(TEXT("SM_S_")) || Nom.StartsWith(TEXT("MI_S_")) || Nom.StartsWith(TEXT("M_Terres")))) { return true; }
	if (!bTours && (Nom.StartsWith(TEXT("SM_Turret")) || Nom.StartsWith(TEXT("SM_NexusBase")) || Nom.StartsWith(TEXT("SM_InhibBase")))) { return true; }
	const FString N = Nom.StartsWith(TEXT("SM_")) || Nom.StartsWith(TEXT("MI_")) ? Nom.RightChop(3) : FString(); if (N.IsEmpty()) { return false; }
	for (const TCHAR* X : { TEXT("Terrain"), TEXT("Terreau"), TEXT("Terrasse"), TEXT("GrandEsc"), TEXT("Grotte"), TEXT("Niche"), TEXT("Enceinte"), TEXT("Gradins"), TEXT("Portail"), TEXT("Statue"), TEXT("Stalactites"), TEXT("Source"), TEXT("TourSource"), TEXT("Fountain"), TEXT("Boutique"), TEXT("Marchand"), TEXT("Autel"), TEXT("AnneauRunes"), TEXT("Offrandes"), TEXT("Estrade"), TEXT("Ossuaire"), TEXT("Gibet"), TEXT("Chariot"), TEXT("Arche"), TEXT("Rempart"), TEXT("Bataille"), TEXT("Lame"), TEXT("Geant"),
		TEXT("Barriere"), TEXT("Pad"), TEXT("Pilier"), TEXT("Mur0"), TEXT("Mur1"), TEXT("MurB"), TEXT("Marche"), TEXT("Perron"), TEXT("Parvis"), TEXT("Sanctuaire"), TEXT("Dalle"), TEXT("Cliff"), TEXT("Tree"), TEXT("Rock"), TEXT("Talus"), TEXT("Gravats"), TEXT("Carcasse"), TEXT("Cocoon"), TEXT("Eggs"), TEXT("Grille"), TEXT("Ruin"), TEXT("Lantern") }) { if (N.StartsWith(X)) { return true; } }
	return false;
}

/** Effets, sons et modeles sont charges pendant l'accueil et gardes en memoire : rien ne se lit sur le disque en plein combat. */
void AMobaGameMode::Preload()
{
	IAssetRegistry& R = FModuleManager::LoadModuleChecked<FAssetRegistryModule>(TEXT("AssetRegistry")).Get();
	TArray<FString> Dirs = { TEXT("/Game/Moba/Meshes"), TEXT("/Game/Moba/Materials"), TEXT("/Game/Moba/Audio"), TEXT("/Game/Moba/Textures"), TEXT("/Game/Moba/Betes") };
	R.ScanPathsSynchronous(Dirs);
	TArray<FSoftObjectPath> Paths; const bool bTours = !Survie && !Terres && !Epreuve;
	// Survie et epreuves batissent leur decor en jeu : tout ce qu'elles iront chercher, avec les matieres qui s'effacent devant la camera
	TArray<FString> Veut; if (Epreuve || Terres) { Veut = AMobaPaysage::Besoins(); } if (Epreuve) { Epreuve->Besoins(Veut); } TSet<FString> Pour; for (const FString& M : Veut) { Pour.Add(M); if (M.StartsWith(TEXT("SM_"))) { Pour.Add(TEXT("MI_") + M.Mid(3) + TEXT("_T")); } }
	for (const FString& D : Dirs) { TArray<FAssetData> L; R.GetAssetsByPath(FName(*D), L, true); for (const FAssetData& A : L)
		{
			// Les corps des champions pesent lourd (textures 4K) : ils attendent de savoir qui joue. Le studio de photo les veut tous.
			const FString Nom = A.AssetName.ToString(); if (!bStudio && Nom.Len() > 4 && (Nom.StartsWith(TEXT("SK_H")) || Nom.StartsWith(TEXT("MI_H"))) && FChar::IsDigit(Nom[4])) { continue; }
			// Le decor reste sur le disque : le niveau ouvert appelle le sien. Les grandes images des menus sont l'affaire de l'interface.
			if (!Pour.Contains(Nom) && Decor(Nom, bTours, Terres != nullptr)) { continue; } if (Nom.StartsWith(TEXT("T_UI_F")) && Nom.Len() > 6 && FChar::IsDigit(Nom[6])) { continue; } if (Nom.StartsWith(TEXT("T_UI_K")) && Nom.Len() > 6 && FChar::IsDigit(Nom[6])) { continue; } if (Nom.StartsWith(TEXT("T_UI_Carte")) || Nom.StartsWith(TEXT("T_UI_NT"))) { continue; }
			Paths.Add(A.GetSoftObjectPath());
		} }
	for (const FString& M : Veut) { Paths.AddUnique(FSoftObjectPath(M.StartsWith(TEXT("T_")) ? FString::Printf(TEXT("/Game/Moba/Textures/%s.%s"), *M, *M) : FString::Printf(TEXT("/Game/Moba/Meshes/%s.%s"), *M, *M))); }
	if (Epreuve) { Paths.AddUnique(FSoftObjectPath(TEXT("/Game/Moba/Materials/M_Terres.M_Terres"))); }
	if (Terres || Survie) { for (const TCHAR* M : { TEXT("SM_Marchand"), TEXT("SM_K_Etal") }) { Paths.AddUnique(FSoftObjectPath(FString::Printf(TEXT("/Game/Moba/Meshes/%s.%s"), M, M))); } }
	for (const TCHAR* S : { TEXT("Plane"), TEXT("Sphere"), TEXT("Cylinder") }) { Paths.Add(FSoftObjectPath(FString::Printf(TEXT("/Engine/BasicShapes/%s.%s"), S, S))); }
	const double T0 = FPlatformTime::Seconds(); const int32 N = Paths.Num();
	Preloading = UAssetManager::GetStreamableManager().RequestAsyncLoad(MoveTemp(Paths), FStreamableDelegate::CreateLambda([T0, N]()
		{ UE_LOG(LogMoba, Display, TEXT("Prechargement : %d ressources en %.1f s"), N, FPlatformTime::Seconds() - T0); }));
}
bool AMobaGameMode::Preloaded() const
{
	auto Fini = [](const TSharedPtr<FStreamableHandle>& H) { return !H.IsValid() || H->HasLoadCompleted() || H->WasCanceled(); };
	return Fini(Preloading) && Fini(Corps);
}
/** Ce qu'un champion lit sur le disque pour entrer en jeu. */
static void PiecesDe(int32 Hero, TArray<FSoftObjectPath>& P)
{
	const FMobaHeroDef& D = Moba::Heroes()[Hero]; const int32 C = D.Corps(Hero); P.AddUnique(FSoftObjectPath(FString::Printf(TEXT("/Game/Moba/Meshes/SK_H%d.SK_H%d"), C, C))); if (Hero == 66) { P.AddUnique(FSoftObjectPath(TEXT("/Game/Moba/Meshes/SK_H66B.SK_H66B"))); }      // Magda a deux corps : marteau et canon
	const FString A = D.AttackAnim; if (!A.IsEmpty()) { P.AddUnique(FSoftObjectPath(FString::Printf(TEXT("/Game/Characters/Mannequins/Anims/%s.%s"), *A, *FPaths::GetBaseFilename(A)))); }
}
void AMobaGameMode::ChargeEquipes()
{
	if (Roster.Num() != Moba::Carte().Champions() || CorpsDe == Roster) { return; }
	CorpsDe = Roster; TArray<FSoftObjectPath> P; for (int32 i : Roster) { PiecesDe(i, P); }
	const double T0 = FPlatformTime::Seconds(); const TSharedPtr<FStreamableHandle> Avant = Corps;     // un champion deja charge le reste
	Corps = UAssetManager::GetStreamableManager().RequestAsyncLoad(MoveTemp(P), FStreamableDelegate::CreateLambda([T0]() { UE_LOG(LogMoba, Display, TEXT("Champions de la partie charges en %.1f s"), FPlatformTime::Seconds() - T0); }));
}

bool AMobaGameMode::CorpsPret(int32 Hero)
{
	if (!Moba::Heroes().IsValidIndex(Hero)) { return false; } const int32 C = Moba::Heroes()[Hero].Corps(Hero); TSharedPtr<FStreamableHandle>& P = CorpsEnPlus.FindOrAdd(C); if (!P.IsValid()) { TArray<FSoftObjectPath> L; PiecesDe(Hero, L); P = UAssetManager::GetStreamableManager().RequestAsyncLoad(MoveTemp(L)); } return !P.IsValid() || P->HasLoadCompleted() || P->WasCanceled();
}
EMobaTeam AMobaGameMode::CampDe(int32 K) const { return Epreuve ? Epreuve->CampDe(K) : Terres ? EMobaTeam::Blue : Survie ? (K == 0 && !Moba::Serveur() ? EMobaTeam::Blue : (EMobaTeam)(3 + K)) : (K < Moba::Carte().Equipe ? EMobaTeam::Blue : EMobaTeam::Red); }
bool AMobaGameMode::Peuple(int32 N) { while (N-- > 0 && Heroes.Num() < Roster.Num()) { SpawnHero(Heroes.Num()); } return Heroes.Num() >= Roster.Num(); }
/** Rien ne s'affiche ici (serveur, essai sans image) : les images et la peau des corps, lues avec les modeles, attendraient pour toujours la carte graphique. Huit cents megaoctets sur mille quatre cents. Celles que le jeu dessine lui-meme restent. */
static void Deleste()
{
#if !WITH_EDITOR
	for (TObjectIterator<UTexture2D> It; It; ++It)
	{
		FTexturePlatformData* D = It->GetPlatformData(); if (!D || It->GetPackage() == GetTransientPackage()) { continue; }
		for (FTexture2DMipMap& M : D->Mips) { if (M.BulkData.IsBulkDataLoaded() && !M.BulkData.IsLocked()) { M.BulkData.RemoveBulkData(); } }
	}
	for (TObjectIterator<USkeletalMesh> It; It; ++It) { It->ReleaseCPUResources(); }
#endif
}
AMobaArene* AMobaGameMode::Arene() const { return Cast<AMobaArene>(Epreuve.Get()); }
AMobaNuee* AMobaGameMode::Nuee() const { return Cast<AMobaNuee>(Epreuve.Get()); } int32 AMobaGameMode::NiveauDe(const AMobaHero* H) const { const AMobaNuee* N = Nuee(); return Survie ? Survie->Puissance(H) : N ? N->Niveau : H->Level; }
AMobaHero* AMobaGameMode::SpawnHero(int32 K)
{
	const int32 Idx = Roster[K]; const EMobaTeam Team = CampDe(K); const bool bPlayer = Moba::Miroir() ? K == 0 : (Tenus.IsValidIndex(K) ? Tenus[K] >= 0 : K == 0), bGens = Gens.IsValidIndex(K);
	const FVector F = FountainOf(Team);
	const FMobaCarte& Ca = Moba::Carte(); const float A0 = K * 2 * PI / Ca.Equipe;
	const FVector P = Epreuve ? Epreuve->Arrivee(K) + FVector(0, 0, 100) : Terres ? Terres->Arrivee(K) + FVector(0, 0, 100) : Survie ? FVector((K % 10 - 4.5f) * 220, (K / 10 - 2) * 220, 1900) : F + FVector(FMath::Cos(A0), FMath::Sin(A0), 0) * (Ca.Equipe > 3 ? 230.f : 170.f) + FVector(0, 0, 110);
	AMobaHero* H = GetWorld()->SpawnActor<AMobaHero>(P, FRotator(0, FMath::RadiansToDegrees(FMath::Atan2(Ca.Axe.Y, Ca.Axe.X)) + (Team == EMobaTeam::Blue ? 0 : 180), 0));
	H->bPlayer = bPlayer; H->bBot = !Moba::Miroir() && (!bPlayer || bAutoPlay); H->BotRole = Postes[K];
	H->Chroma = bGens ? Gens[K].Chroma : (bPlayer ? FMobaProfil::Moi().Chroma[Idx] : 0); if (bGens) { H->Personne = Gens[K].Nom; }
	H->Setup(Idx, Team, Epreuve ? P : F); if (Epreuve) { Epreuve->Remplit(Sorts[K]); }
	if (bGens) { H->Equipe(Gens[K].Page, Sorts[K][0], Sorts[K][1]); } else if (bPlayer) { H->Equipe(MobaPages::Pour(Idx), Sorts[0][0], Sorts[0][1]); } else { H->Equipe(MobaPages::Conseil(Idx), Sorts[K][0], Sorts[K][1]); }
	H->Gold += Ca.OrDepart; for (int32 n = 1; n < Ca.NiveauDepart; ++n) { H->GainXP(AMobaHero::XPForLevel(H->Level) - H->XP + 0.5f); }
	Heroes.Add(H); H->GetMesh()->PrestreamTextures(20.f, true);
	return H;
}

/** Un autre champion prend une place deja tenue, la ou elle se trouve. */
AMobaHero* AMobaGameMode::Change(int32 K, int32 Idx)
{
	if (!Heroes.IsValidIndex(K) || !Heroes[K] || !Moba::Heroes().IsValidIndex(Idx)) { return nullptr; } AMobaHero* Av = Heroes[K]; const bool bMoi = Av == PlayerHero; const FVector P = Av->GetActorLocation(); const FRotator R = Av->GetActorRotation(); Roster[K] = Idx; Heroes[K] = nullptr; Av->Destroy();
	AMobaHero* H = SpawnHero(K); if (!H) { return nullptr; } Heroes.Pop(); Heroes[K] = H; H->SetActorLocationAndRotation(P, R); if (bMoi) { PlayerHero = H; if (AMobaPlayerController* PC = Cast<AMobaPlayerController>(GetWorld()->GetFirstPlayerController())) { PC->OnMatchStarted(H); } } return H;
}

/** Champion choisi : les equipes sont tirees et l'ecran de chargement s'affiche. */
void AMobaGameMode::StartMatch(int32 Idx)
{
	if (Phase != EMobaPhase::Select || PendingHero >= 0) { return; }
	const int32 NbR = Moba::Carte().Champions(); if (Roster.Num() != NbR || Roster[0] != Idx) { ComposeTeams(Idx); }
	FString Eq; if (FParse::Value(FCommandLine::Get(), TEXT("MobaEquipe="), Eq, false))          // essais : les six champions sont imposes
	{
		TArray<FString> P; Eq.ParseIntoArray(P, TEXT("+")); for (int32 i = 0; i < FMath::Min(NbR, P.Num()); ++i) { Roster[i] = FMath::Clamp(FCString::Atoi(*P[i]), 0, Moba::Heroes().Num() - 1); if (i) { MobaPages::SortsConseil(Roster[i], Postes[i] == EMobaRole::Jungle, Sorts[i]); } } Idx = Roster[0];
	}
	const FMobaProfil& P = FMobaProfil::Moi(); Sorts[0][0] = P.Sorts[0]; Sorts[0][1] = P.Sorts[1]; Difficulte = P.Difficulte; FParse::Value(FCommandLine::Get(), TEXT("MobaDiff="), Difficulte); Difficulte = FMath::Clamp(Difficulte, 0, 2);
	PendingHero = Idx; LoadT = 0; WarmFrames = Prets = 0; ChargeEquipes(); if (UMobaCentral* C = UMobaCentral::Moi()) { C->SoloDebut(UMobaEnLigne::NomCarte(Moba::CarteIci())); }
}
int32 AMobaGameMode::Convient(int32 Hero, int32 Poste)
{
	const FMobaHeroDef& D = Moba::Heroes()[Hero]; auto Est = [&D](const TCHAR* R) { return D.Role.StartsWith(R); };
	const bool bTir = Est(TEXT("Tir")), bMage = Est(TEXT("Mage")), bAss = Est(TEXT("Assas")), bCom = Est(TEXT("Comb")), bTank = Est(TEXT("Tank")), bSou = Est(TEXT("Sout"));
	switch (Poste)
	{
	case 0: return bCom ? 3 : (bTank ? 3 : (bAss || bMage ? 1 : 0));
	case 1: return bTir ? 3 : (bMage ? 1 : 0);
	case 2: return D.bRanged || bSou ? 0 : (bAss || bCom ? 3 : 2);
	case 3: return bMage ? 3 : (bAss ? 3 : (bTir ? 1 : 0));
	default: return bSou ? 3 : (bTank ? 2 : (bMage ? 1 : 0));
	}
}
/** Compose deux equipes sans doublon : le joueur, puis les autres champions, chacun a un poste qui lui va. Allies : champions deja verrouilles. */
void AMobaGameMode::ComposeTeams(int32 Idx, const TArray<int32>& Allies)
{
	const FMobaCarte& C = Moba::Carte(); const int32 E = C.Equipe;
	TArray<int32> Pool; for (int32 i = 0; i < Moba::Heroes().Num(); ++i) { if (i != Idx) { Pool.Add(i); } }
	for (int32 i = Pool.Num() - 1; i > 0; --i) { Pool.Swap(i, FMath::RandRange(0, i)); }
	int32 Moi = FMobaProfil::Moi().Poste; if (!C.Postes.Contains(Moi)) { Moi = C.Postes[0]; }
	TArray<int32> Ordre = C.Postes; Ordre.RemoveSingle(Moi); Ordre.Insert(Moi, 0);
	Postes.Reset(); for (int32 P : Ordre) { Postes.Add((EMobaRole)P); } for (int32 P : C.Postes) { Postes.Add((EMobaRole)P); } if (C.Total > 0) { Postes.Init(EMobaRole::Milieu, C.Total); }
	Roster = { Idx };
	for (int32 i = 1; i < C.Champions(); ++i)
	{
		int32 H = i < E && Allies.IsValidIndex(i - 1) && Pool.Contains(Allies[i - 1]) ? Allies[i - 1] : -1;
		if (H < 0 && C.Regle == EMobaRegle::Classique) { for (int32 Mini = 3; Mini > 0 && H < 0; --Mini) { for (int32 K : Pool) { if (!Allies.Contains(K) && Convient(K, (int32)Postes[i]) >= Mini) { H = K; break; } } } }
		if (H < 0) { H = Pool[0]; }
		Pool.RemoveSingle(H); Roster.Add(H);
	}
	for (int32 i = 1; i < Roster.Num(); ++i) { MobaPages::SortsConseil(Roster[i], Postes[i] == EMobaRole::Jungle && C.Regle == EMobaRegle::Classique, Sorts[i]); }
}
float AMobaGameMode::LoadProgress() const { return FMath::Clamp((Preloading.IsValid() ? Preloading->GetProgress() : 1.f) * 0.25f + (Corps.IsValid() ? Corps->GetProgress() : 1.f) * 0.30f + FMath::Min(1.f, WarmFrames / 60.f) * 0.1f + FMath::Min(1.f, (float)Heroes.Num() / FMath::Max(1, Roster.Num())) * 0.15f + FMath::Min(1.f, LoadT / 3.4f) * 0.2f, 0.f, 1.f); }

void AMobaGameMode::LaunchMatch()
{
	PendingHero = -1;
	Phase = EMobaPhase::Playing;
	MatchTime = 0;
	Peuple(MAX_int32); PlayerHero = Moba::Serveur() ? nullptr : Heroes[0].Get();
	if (Survie) { Survie->Depart(); } if (Terres) { Terres->Depart(); } if (Epreuve) { Epreuve->Depart(); }
	for (AMobaHero* H : Heroes) { if (H) { H->Mods.Joue(H, EQuand::Apparait, nullptr); } }
	if (AMobaPlayerController* PC = Cast<AMobaPlayerController>(GetWorld()->GetFirstPlayerController()); PC && PlayerHero) { PC->OnMatchStarted(PlayerHero); }
	if (!Moba::Serveur()) { Announce(Moba::Carte().Accueil, FLinearColor(1, 0.85f, 0.5f)); Moba::Sound2D(this, TEXT("J_debut"), 0.7f); }
	UE_LOG(LogMoba, Display, TEXT("Partie lancee avec %s"), *Heroes[0]->DisplayName);
}

void AMobaGameMode::Restart(bool bPick)
{
	AMobaHUD::bDirectPick = bPick;
	UGameplayStatics::OpenLevel(this, FName(*UGameplayStatics::GetCurrentLevelName(this)));
}

void AMobaGameMode::FocusPlayerCamera()
{
	if (Moba::Serveur()) { FMobaCapte::Recentre(); return; }
	if (AMobaPlayerController* PC = Cast<AMobaPlayerController>(GetWorld()->GetFirstPlayerController())) { PC->CenterOnHero(); }
}
void AMobaGameMode::ShakeCamera(const FVector& At, float Strength)
{
	if (Moba::Serveur()) { FMobaCapte::Secousse(At, Strength); return; }
	if (AMobaPlayerController* PC = Cast<AMobaPlayerController>(GetWorld()->GetFirstPlayerController())) { PC->AddShake(At, Strength); }
}

int32 AMobaGameMode::AltarsOf(EMobaTeam T) const { int32 N = 0; for (const AMobaAltar* A : Altars) { N += A && A->Holder == T; } return N; }

void AMobaGameMode::RegisterUnit(AMobaUnit* U) { Units.AddUnique(U); if (Moba::Serveur() && !U->NumR) { U->NumR = ++DernierNum; } }
void AMobaGameMode::UnregisterUnit(AMobaUnit* U) { Units.Remove(U); }

FVector AMobaGameMode::FountainOf(EMobaTeam T) const
{
	if (Terres) { return Terres->Naissance(); } if (Epreuve) { return Epreuve->Naissance(); }
	for (TActorIterator<AMobaFountain> It(GetWorld()); It; ++It) { if (It->Team == T) { const FVector P = It->GetActorLocation(); return FVector(P.X, P.Y, Moba::FloorZ(this, P)); } }
	const FVector2D Q = Moba::Carte().Axe * (T == EMobaTeam::Blue ? -6700 : 6700); return FVector(Q.X, Q.Y, 0);
}

const AMobaLane* AMobaGameMode::GetLane(int32 Id) const
{
	for (const AMobaLane* L : Lanes) { if (L && L->LaneId == Id) { return L; } }
	return Lanes.Num() ? Lanes[0].Get() : nullptr;
}

TArray<AMobaUnit*> AMobaGameMode::EnemiesInRadius(EMobaTeam Team, const FVector& At, float R) const
{
	TArray<AMobaUnit*> Out;
	for (AMobaUnit* U : Units)
	{
		if (!IsValid(U) || U->Team == Team || U->bDead) { continue; } const double S = R + U->Radius(); if (S < 0 || FVector::DistSquared2D(U->GetActorLocation(), At) > S * S) { continue; }
		if (!U->bInvulnerable && U->Kind != EMobaKind::Ward && U->IntouchT <= 0 && U->Vol <= 0) { Out.Add(U); }
	}
	return Out;
}

AMobaUnit* AMobaGameMode::ParNum(uint32 N) const { if (N) { for (AMobaUnit* U : Units) { if (IsValid(U) && U->NumR == N) { return U; } } } return nullptr; }
AMobaUnit* AMobaGameMode::NearestEnemy(const AMobaUnit* For, float Range) const
{
	AMobaUnit* Best = nullptr; float BD = Range;
	for (AMobaUnit* U : Units)
	{
		if (!IsValid(U) || U->Paisible() || U->Team == For->Team || U->Kind == EMobaKind::Ward || !U->CanBeTargetedBy(For)) { continue; }
		const float D = For->EdgeDist(U);
		if (D < BD) { BD = D; Best = U; }
	}
	return Best;
}

AMobaUnit* AMobaGameMode::NearestEnemyStructure(const AMobaUnit* For, float Range) const
{
	AMobaUnit* Best = nullptr; float BD = Range;
	for (AMobaUnit* U : Units)
	{
		if (!IsValid(U) || !U->IsStructure() || U->Team == For->Team || !U->CanBeTargetedBy(For)) { continue; }
		const float D = For->EdgeDist(U);
		if (D < BD) { BD = D; Best = U; }
	}
	return Best;
}

AMobaUnit* AMobaGameMode::UnderEnemyTurret(const AMobaUnit* For, const FVector& At) const
{
	for (AMobaUnit* U : Units)
	{
		if (IsValid(U) && U->Kind == EMobaKind::Turret && !U->bDead && U->Team != For->Team && FVector::Dist2D(U->GetActorLocation(), At) < AMobaStructure::TurretRange + 60) { return U; }
	}
	return nullptr;
}

bool AMobaGameMode::TurretHasMinionTank(const AMobaUnit* T) const
{
	if (!T) { return false; }
	const AMobaUnit* E = T->EngagedTarget.Get();
	return (!E || !E->IsHero()) && AlliedMinionsNear(Moba::Enemy(T->Team), T->GetActorLocation(), AMobaStructure::TurretRange - 60) >= 2;
}

int32 AMobaGameMode::AlliedMinionsNear(EMobaTeam Team, const FVector& At, float R) const
{
	int32 N = 0;
	for (const AMobaUnit* U : Units) { if (IsValid(U) && U->Kind == EMobaKind::Minion && !U->bDead && U->Team == Team && FVector::Dist2D(U->GetActorLocation(), At) < R) { ++N; } }
	return N;
}

FVector AMobaGameMode::LaneFrontline(int32 LaneId, EMobaTeam Team, const AMobaHero* For) const
{
	const AMobaLane* L = GetLane(LaneId);
	if (!L) { return FountainOf(Team); }
	if (Moba::Carte().bSansSbires)
	{
		// Sans sbires, rien n'amene les deux camps l'un vers l'autre : ils visent le meme endroit, un autre toutes les 35 secondes.
		TArray<FVector> Lieux; for (const AMobaLane* V : Lanes) { if (V) { Lieux.Add(V->PointAt(V->Length() * 0.5f)); } } for (const AMobaAltar* A : Altars) { if (A) { Lieux.Add(A->GetActorLocation()); } } for (const AMobaRelic* R : Relics) { if (R) { Lieux.Add(R->GetActorLocation()); } }
		if (Lieux.Num()) { const FVector Q = Lieux[(int32)(MatchTime / 35.f) % Lieux.Num()]; return Q + (FountainOf(Team) - Q).GetSafeNormal2D().RotateAngleAxis(For ? -50.f + 50.f * (For->GetUniqueID() % 3) : 0.f, FVector::UpVector) * 220.f; }
	}
	const float Len = L->Length(); const float Sign = Team == EMobaTeam::Blue ? 1.f : -1.f;
	float Front = -1;
	auto Consider = [&](const FVector& P) { float D = 0; const float At = L->Project(P, &D); if (D > 600) { return; } const float Prog = Sign > 0 ? At : Len - At; Front = FMath::Max(Front, Prog); };
	for (const AMobaUnit* U : Units) { if (IsValid(U) && !U->bDead && U->Team == Team && U->Kind == EMobaKind::Minion) { Consider(U->GetActorLocation()); } }
	if (Front < 0)
	{
		// Pas de sbires : on attend a la tour la plus avancee.
		for (const AMobaUnit* U : Units) { if (IsValid(U) && !U->bDead && U->Team == Team && U->Kind == EMobaKind::Turret) { Consider(U->GetActorLocation()); } }
	}
	if (Front < 0) { Front = 900; }
	Front = FMath::Clamp(Front - (For && For->Stats.Range > 300 ? 420.f : 200.f), 300.f, Len - 300.f);
	const float Side = ((For ? (int32)(For->GetUniqueID() % 3) : 1) - 1) * 110.f;
	return L->PointAt(Sign > 0 ? Front : Len - Front) + FVector(0, Side, 0);
}

AMobaMonster* AMobaGameMode::LivingBoss() const
{
	for (AMobaUnit* U : Units) { AMobaMonster* M = Cast<AMobaMonster>(U); if (IsValid(M) && !M->bDead && M->Grand()) { return M; } }
	return nullptr;
}

void AMobaGameMode::UpdateBossCall(float Dt)
{
	for (float& T : BossCallT) { T = FMath::Max(0.f, T - Dt); }
	BossThinkT -= Dt;
	if (BossThinkT > 0) { return; }
	BossThinkT = 5.f;
	if (MatchTime < 400 || !LivingBoss()) { BossCallT[0] = BossCallT[1] = 0; return; }
	for (int32 T = 0; T < 2; ++T)
	{
		if (BossCallT[T] > 0) { continue; }
		int32 Fit = 0;
		for (const AMobaHero* H : Heroes) { if (H && H->bBot && !H->bDead && (int32)H->Team == T && H->Level >= 7 && H->HP > H->Stats.HP * 0.7f) { ++Fit; } }
		if (Fit >= 2 && FMath::FRand() < 0.10f)
		{
			BossCallT[T] = 90;
			PourChacun([&](AMobaHero*, EMobaTeam Nous) { if ((int32)Nous == T) { Announce(FString::Printf(TEXT("Vos alliés partent affronter %s"), *LivingBoss()->NomPropre()), FLinearColor(0.6f, 1, 0.3f)); } });
		}
	}
}

AMobaMonster* AMobaGameMode::BestCampFor(const AMobaHero* H) const
{
	AMobaMonster* Best = nullptr; float BS = 1e9f;
	for (AMobaUnit* U : Units)
	{
		AMobaMonster* M = Cast<AMobaMonster>(U);
		if (!IsValid(M) || M->bDead || !M->bCampLeader) { continue; }
		if (M->Grand()) { continue; } // voir UpdateBossCall
		// Ne va pas dans la jungle adverse au debut.
		const float Side = Moba::Carte().Cote(M->Home) * (H->Team == EMobaTeam::Blue ? 1.f : -1.f);
		if (Side > 600 && MatchTime < 420) { continue; }
		const float S = FVector::Dist2D(M->Home, H->GetActorLocation()) + FMath::Max(0.f, Side) * 0.5f;
		if (S < BS) { BS = S; Best = M; }
	}
	return Best;
}

AMobaUnit* AMobaGameMode::UnitUnderCursor(const FVector& O, const FVector& D, bool bEnemiesFirst, bool bChampions) const
{
	AMobaUnit* Best = nullptr; float BS = 1e9f; const bool bCoup = PlayerHero && !PlayerHero->bDead && MobaOpt::Oui(EOpt::DernierCoup);
	for (AMobaUnit* U : Units)
	{
		if (!IsValid(U) || U->bDead || U->IsHidden() || (bChampions && !U->IsHero())) { continue; }
		// Distance entre le rayon de la souris et l'axe vertical de l'unite.
		const float H = U->IsStructure() ? U->HeadHeight() * 0.75f : U->HeadHeight() * 0.8f;
		const FVector A = U->Ground() + FVector(0, 0, 10), B = A + FVector(0, 0, H);
		FVector P1, P2; FMath::SegmentDistToSegmentSafe(O, O + D * 10000, A, B, P1, P2);
		const float Dist = FVector::Dist(P1, P2);
		const float R = U->Radius() * 1.15f + (U->IsHero() ? 28.f : 16.f);
		if (Dist > R) { continue; }
		float S = Dist / R; if (U->IsHero()) { S -= 0.6f; } if (bEnemiesFirst && U->Team == EMobaTeam::Blue) { S += 3; } else if (bCoup && U->Kind == EMobaKind::Minion && PlayerHero->Acheverait(U)) { S -= 0.25f; }      // deux sbires se chevauchent : celui qu'un coup acheve
		if (S < BS) { BS = S; Best = U; }
	}
	return Best;
}

void AMobaGameMode::AddFloatingText(AMobaUnit* On, const FString& Text, const FLinearColor& Color, float Size, bool bOr)
{
	if (Moba::Serveur()) { FMobaCapte::Texte(On, Text, Color, Size); return; }
	if (!On || Floating.Num() > 60 || On->IsHidden()) { return; }
	FMobaFloatText F; F.Loc = On->GetActorLocation() + FVector(0, 0, On->HeadHeight() * 0.45f); F.Text = Text; F.Color = Color; F.Size = Size; F.DriftX = FMath::FRandRange(-35.f, 35.f);
	if (bOr && On != PlayerHero) { F.Loc.Z += 55; F.DriftX = 0; F.Vie = 1.25f; MobaFlux::Or(this, On->GetActorLocation() + FVector(0, 0, On->HeadHeight() * 0.4f)); }      // l'or d'une prise : au-dessus d'elle, droit, plus haut que les degats
	Floating.Add(F);
}

void AMobaGameMode::Announce(const FString& Text, const FLinearColor& Color, bool bSound)
{
	if (Moba::Serveur()) { FMobaDit::Annonce(Text, Color, bSound); if (!FMobaPour::Qui) { UE_LOG(LogMoba, Display, TEXT("[%5.0f s] %s"), MatchTime, *Text); } return; }
	FMobaFeed F; F.Text = Text; F.Color = Color; Announcements.Add(F);
	if (Announcements.Num() > 4) { Announcements.RemoveAt(0); }
	MobaSon::Annonce(this, Text, bSound);
	UE_LOG(LogMoba, Display, TEXT("[%5.0f s] %s"), MatchTime, *Text);
}

AMobaHero* AMobaGameMode::Auteur(AMobaUnit* U) { if (AMobaPet* P = Cast<AMobaPet>(U)) { return P->Maitre.Get(); } return Cast<AMobaHero>(U); }
void AMobaGameMode::Regarde(EMobaTeam Team, const FVector& At, float R, float Duree, bool bRevele) { if (Moba::Serveur()) { FMobaCapte::Regard(Team, At, R, Duree, bRevele); } Regards.Add({ Team, At, R, Duree, bRevele }); VisionT = 0; }
void AMobaGameMode::Ligne(const FMobaKillLine& L) { if (Moba::Serveur()) { FMobaDit::Ligne(L.Killer, L.Victim, L.KC, L.VC); } else { KillFeed.Add(L); } }
AMobaZone* AMobaGameMode::MurSur(EMobaTeam Team, const FVector& A, const FVector& B) const
{
	for (const TWeakObjectPtr<AMobaZone>& Z : Zones) { if (Z.IsValid() && Z->bArrete && Z->Team != Team && Z->Coupe(A, B)) { return Z.Get(); } } return nullptr;
}

void AMobaGameMode::NotifyDamage(AMobaUnit* V, AMobaUnit* S, float Amount, const FMobaHit& Hit)
{
	if (Survie) { Survie->Blesse(V, S, Amount); } if (Terres) { Terres->Blesse(V, S, Hit.bAttaque); }
	AMobaHero *De = S ? Auteur(S) : nullptr, *Sur = Cast<AMobaHero>(V); auto Ici = [this](const AMobaHero* H) { return H && (Moba::Serveur() ? H->bPlayer : H == PlayerHero); };
	if (De && De != Sur && (Sur || Nuee())) { De->DegatsFaits += FMath::Max(0.f, Amount); }
	if (Nuee() && V->Kind == EMobaKind::Minion) { return; }      // la foule : aucun chiffre, sinon on ne voit plus qu'eux
	if (Ici(De) && Amount >= 1 && MobaOpt::Oui(EOpt::TxDegats))
	{
		FMobaPour Pr(De); const bool bCrit = Hit.bCrit;
		AddFloatingText(V, FString::FromInt(FMath::RoundToInt(Amount)) + (bCrit ? TEXT(" !") : TEXT("")), bCrit ? FLinearColor(1, 0.42f, 0.10f) : Hit.bTrue ? FLinearColor(1, 1, 0.92f) : Hit.bAbility ? (Hit.bMagic ? FLinearColor(0.55f, 0.65f, 1) : FLinearColor(1, 0.6f, 0.2f)) : FLinearColor(1, 1, 1), FMath::Clamp(0.9f + Amount / 400.f, 0.9f, 1.7f) * (Hit.bRune ? 0.78f : (bCrit ? 1.35f : 1.f)));
	}
	if (Sur != De && Ici(Sur) && Amount >= 1 && MobaOpt::Oui(EOpt::TxDegatsEnnemis)) { FMobaPour Pr(Sur); AddFloatingText(V, FString::Printf(TEXT("-%d"), FMath::RoundToInt(Amount)), FLinearColor(1, 0.2f, 0.15f), 0.95f); }

	// Frapper un champion attire les sbires et la tour adverses.
	if (S && S->IsHero() && V->IsHero())
	{
		for (AMobaUnit* U : Units)
		{
			if (!IsValid(U) || U->Team != V->Team || U->bDead) { continue; }
			if (AMobaMinion* M = Cast<AMobaMinion>(U)) { M->Appel(S, 1); }
			else if (AMobaStructure* T = Cast<AMobaStructure>(U)) { T->SwitchTargetTo(S); }
		}
	}
	else if (S && !Hit.bAbility && (S->Kind == EMobaKind::Minion || S->Kind == EMobaKind::Turret) && (V->IsHero() || V->Kind == EMobaKind::Minion))
	{
		const int32 P = V->IsHero() ? (S->Kind == EMobaKind::Minion ? 2 : 9) : (S->Kind == EMobaKind::Minion ? 3 : 4);
		if (P < 9) { for (AMobaUnit* U : Units) { if (IsValid(U) && U != V && U->Team == V->Team && U->Kind == EMobaKind::Minion && !U->bDead && FVector::DistSquared2D(U->GetActorLocation(), V->GetActorLocation()) < 360000) { static_cast<AMobaMinion*>(U)->Appel(S, P); } } }
	}
}

void AMobaGameMode::NotifyDeath(AMobaUnit* V, AMobaUnit* Killer)
{
	const float Now = GetWorld()->GetTimeSeconds();
	AMobaHero* KH = Auteur(Killer);
	if (KH && !KH->bDead && AltarsOf(KH->Team) >= 2) { KH->Heal(KH->Stats.HP * 0.02f); } // faveur des deux autels
	if (Terres)
	{
		if (V->IsHero()) { V->LastCombatTime = -100; } else if (KH && V->Kind == EMobaKind::Monster) { KH->Acheve(V); KH->GainGold(V->GoldValue(), true); int32 N = 0; for (const AMobaHero* H : Heroes) { N += H && !H->bDead && H->Team == KH->Team && FVector::DistSquared2D(H->GetActorLocation(), V->GetActorLocation()) < 6250000; } for (AMobaHero* H : Heroes) { if (H && !H->bDead && H->Team == KH->Team && (H == KH || FVector::DistSquared2D(H->GetActorLocation(), V->GetActorLocation()) < 6250000)) { H->GainXP(V->XPValue() * (N > 1 ? 0.75f : 1.f)); } } }
		Terres->Mort(V, KH); return;
	}

	if (Epreuve && (!Arene() || !V->IsHero())) { if (KH && !V->IsHero()) { KH->Acheve(V); } Epreuve->Mort(V, KH); return; }
	if (AMobaHero* VH = Cast<AMobaHero>(V))
	{
		const bool bLice = Epreuve != nullptr; if (!KH)
		{
			// Acheve par une tour ou un sbire : le dernier champion a l'avoir touche recoit l'elimination.
			float Best = Now - 10; for (const auto& P : VH->RecentAttackers) { if (P.Key.IsValid() && P.Value > Best) { Best = P.Value; KH = P.Key.Get(); } }
		}
		++VH->Deaths;
		const int32 Bounty = VH->GoldValue();
		if (KH)
		{
			if (Moba::Carte().Regle == EMobaRegle::Domination) { PerdScore(VH->Team, Score[(int32)VH->Team] > 100 ? 2.f : 0.5f); }
			KH->Elimination(VH, true); ++KH->Kills; ++KH->Streak; if ((int32)KH->Team < 2) { ++TeamKills[(int32)KH->Team]; }
			if (!Survie && !bLice) { KH->GainGold(Bounty, true); KH->GainXP(VH->XPValue()); }
			for (const auto& P : VH->RecentAttackers)
			{
				AMobaHero* A = P.Key.Get();
				if (A && A != KH && A->Team == KH->Team && Now - P.Value < 10) { A->Elimination(VH, false); ++A->Assists; if (!bLice) { A->GainGold(Bounty * 0.5f, true); A->GainXP(VH->XPValue() * 0.6f); } }
			}
			KH->MultiKill = Now - KH->LastKillTime < 11 ? KH->MultiKill + 1 : 1; KH->LastKillTime = Now;
			FMobaKillLine L; L.Killer = KH->DisplayName; L.Victim = VH->DisplayName; L.KC = Moba::TeamColor(KH->Team); L.VC = Moba::TeamColor(VH->Team); Ligne(L);
			const bool bSang = !bFirstBlood && !Survie && !bLice; if (bSang) { bFirstBlood = true; KH->GainGold(100); }
			PourChacun([&](AMobaHero* Moi, EMobaTeam Nous)
			{
				const FLinearColor C = KH->Team == Nous ? FLinearColor(0.35f, 0.65f, 1) : FLinearColor(1, 0.3f, 0.25f);
				if ((Survie && KH != Moi && VH != Moi) || (bLice && KH->Team != Nous && VH->Team != Nous)) {}
				else if (bSang) { Announce(FString::Printf(TEXT("Premier sang pour %s !"), *KH->DisplayName), C); }
				else if (KH->MultiKill == 2) { Announce(FString::Printf(TEXT("Doublé de %s !"), *KH->DisplayName), C); }
				else if (KH->MultiKill >= 3) { static const TCHAR* Suites[3] = { TEXT("TRIPLÉ"), TEXT("QUADRUPLÉ"), TEXT("QUINTUPLÉ") }; Announce(FString::Printf(TEXT("%s DE %s !"), Suites[FMath::Min(KH->MultiKill, 5) - 3], *Maj(KH->DisplayName)), C); }
				else if (VH == Moi) { Announce(TEXT("Vous êtes à terre"), FLinearColor(1, 0.3f, 0.25f)); }
				else if (KH == Moi) { Announce(FString::Printf(TEXT("Vous avez éliminé %s"), *VH->DisplayName), C); }
				else { Announce(FString::Printf(TEXT("%s a éliminé %s"), *KH->DisplayName, *VH->DisplayName), C, false); }
			});
		}
		else
		{
			if (!Survie && !bLice) { ++TeamKills[(int32)Moba::Enemy(VH->Team)]; }
			PourChacun([&](AMobaHero* Moi, EMobaTeam) { if ((!Survie && !bLice) || VH == Moi) { Announce(FString::Printf(TEXT("%s : éliminé"), VH == Moi ? TEXT("Vous") : *VH->DisplayName), Moba::TeamColor(Moba::Enemy(VH->Team)), VH == Moi); } });
		}
		VH->Streak = 0; VH->RecentAttackers.Reset(); if (Survie) { Survie->Mort(VH, KH); } if (Epreuve) { Epreuve->Mort(VH, KH); }
		if (FMobaPour Pr(VH); VH->bPlayer) { Moba::Sound2D(this, TEXT("S_Death"), 0.7f); }
		return;
	}

	if (V->Kind == EMobaKind::Pet && (!Killer || !V->GoldValue())) { return; }      // un compagnon arrive au bout de son temps ne rapporte rien
	// Or du dernier coup + experience partagee entre champions proches.
	if (KH) { KH->Acheve(V); if (!Survie) { KH->GainGold(V->GoldValue(), true, V); } if (V->Kind == EMobaKind::Minion) { ++KH->CS; } }
	{
		const EMobaTeam Side = V->Team == EMobaTeam::Neutral || Survie ? (Killer ? Killer->Team : EMobaTeam::Neutral) : Moba::Enemy(V->Team);
		TArray<AMobaHero*> Near;
		for (AMobaHero* H : Heroes) { if (H && !H->bDead && H->Team == Side && FVector::Dist2D(H->GetActorLocation(), V->GetActorLocation()) < 1500) { Near.Add(H); } }
		static const float Part[4] = { 1.f, 1.f, 0.65f, 0.433f };
		for (AMobaHero* H : Near) { if (!V->IsStructure() && V->Kind != EMobaKind::Ward) { H->MortProche(V); } H->GainXP(V->XPValue() * Part[FMath::Min(3, Near.Num())]); }
	}

	if (AMobaMonster* M = Cast<AMobaMonster>(V))
	{
		if (Survie)
		{
			Survie->Mort(M, KH); if (!KH || !M->bCampLeader) { return; }
			if (M->Grand()) { KH->bBossBuff = true; KH->BossBuffT = 120; } else if (M->Camp.IsValid() && M->Camp->Crest != EMobaBuff::None) { KH->Crest = M->Camp->Crest; KH->CrestT = 100; KH->RecomputeStats(); }
			return;
		}
		if (KH && M->Type == EMobaMonsterType::Vasard) { const int32 N = ++Vasards[(int32)KH->Team]; if (N == 1 || N == 3) { PourChacun([&](AMobaHero*, EMobaTeam Nous) { Announce(FString::Printf(TEXT("%s entame%s la vase des tours"), KH->Team == Nous ? TEXT("Votre équipe") : TEXT("L’ennemi"), N == 3 ? TEXT(" profondément") : TEXT("")), Moba::TeamColor(KH->Team), false); }); } }
		if (KH && M->bCampLeader)
		{
			if (M->Type == EMobaMonsterType::Vouivre)
			{
				const bool bVieille = Element == 4; if (!bVieille) { Vouivres[(int32)KH->Team].Add(FMath::Max(0, Element)); } Element = -1; const int32 Nb = Vouivres[(int32)KH->Team].Num();
				for (AMobaHero* H : Heroes) { if (H && H->Team == KH->Team) { H->GainGold(bVieille ? 150 : 40, true); if (bVieille && !H->bDead) { H->bBossBuff = true; H->BossBuffT = 150; } H->RecomputeStats(); } }
				PourChacun([&](AMobaHero*, EMobaTeam Nous) { Announce(FString::Printf(TEXT("L'équipe %s a terrassé %s"), KH->Team == Nous ? TEXT("bleue") : TEXT("rouge"), *M->NomPropre()), Moba::TeamColor(KH->Team)); });
				if (Nb == 4 && !bVieille) { PourChacun([&](AMobaHero*, EMobaTeam Nous) { Announce(KH->Team == Nous ? TEXT("Votre équipe porte l’âme des vouivres") : TEXT("L’ennemi porte l’âme des vouivres"), Moba::TeamColor(KH->Team)); }); }
			}
			else if (M->Type == EMobaMonsterType::Belier)
			{
				for (AMobaHero* H : Heroes) { if (H && H->Team == KH->Team) { H->GainGold(60, true); } }
				PourChacun([&](AMobaHero*, EMobaTeam Nous) { Announce(KH->Team == Nous ? TEXT("Le Bélier des écluses combat pour votre équipe") : TEXT("Le Bélier des écluses combat pour l’ennemi"), Moba::TeamColor(KH->Team)); });
				TWeakObjectPtr<AMobaGameMode> Moi(this); const EMobaTeam Eq = KH->Team; const FVector Ici = M->GetActorLocation(); FTimerHandle Th;
				GetWorldTimerManager().SetTimer(Th, FTimerDelegate::CreateLambda([Moi, Eq, Ici]() { if (Moi.IsValid() && Moi->IsPlaying()) { Moi->ReveilleBelier(Eq, Ici); } }), 4.f, false);
			}
			else if (M->Grand())
			{
				for (AMobaHero* H : Heroes) { if (H && H->Team == KH->Team) { if (!H->bDead) { H->bBossBuff = true; H->BossBuffT = 150; } H->GainGold(M->Type == EMobaMonsterType::Silure ? 250 : 120, true); } }
				PourChacun([&](AMobaHero*, EMobaTeam Nous) { Announce(FString::Printf(TEXT("L'équipe %s a terrassé %s"), KH->Team == Nous ? TEXT("bleue") : TEXT("rouge"), *M->NomPropre()), FLinearColor(0.6f, 1, 0.3f)); });
			}
			else if (M->Type == EMobaMonsterType::Crabe) { Regarde(KH->Team, M->GetActorLocation(), 900, 75, false); KH->Accelere(0.25f, 3); }
			else if (M->Camp.IsValid() && M->Camp->Crest != EMobaBuff::None)
			{
				KH->Crest = M->Camp->Crest; KH->CrestT = 100; KH->RecomputeStats();
			}
		}
		return;
	}

	if (AMobaStructure* B = Cast<AMobaStructure>(V))
	{
		const EMobaTeam By = Moba::Enemy(B->Team);
		if (B->Kind == EMobaKind::Turret) { ++TeamTowers[(int32)By]; PourChacun([&](AMobaHero*, EMobaTeam Nous) { Announce(By == Nous ? TEXT("Une tour ennemie est tombée") : TEXT("Votre équipe a perdu une tour"), By == Nous ? FLinearColor(0.35f, 0.65f, 1) : FLinearColor(1, 0.3f, 0.25f)); }); }
		else if (B->Kind == EMobaKind::Inhibitor) { PourChacun([&](AMobaHero*, EMobaTeam Nous) { Announce(By == Nous ? TEXT("Inhibiteur ennemi détruit : des super-sbires arrivent") : TEXT("Votre inhibiteur est détruit"), By == Nous ? FLinearColor(0.35f, 0.65f, 1) : FLinearColor(1, 0.3f, 0.25f)); }); }
		for (AMobaHero* H : Heroes) { if (H && H->Team == By) { H->GainGold(B->Kind == EMobaKind::Turret ? 120 : 50, true); } }
		UpdateProtection();
		if (B->Kind == EMobaKind::Nexus) { EndMatch(By, B->GetActorLocation()); }
	}
}

void AMobaGameMode::EndMatch(EMobaTeam By, const FVector& At)
{
	if (Phase == EMobaPhase::Ended) { return; }
	Phase = EMobaPhase::Ended; Winner = By; FinEn = At; if (!Moba::Serveur()) { FMobaProfil::Moi().FinDePartie(this); }
	UE_LOG(LogMoba, Display, TEXT("FIN : equipe %s gagne a %.0f s"), By == EMobaTeam::Blue ? TEXT("bleue") : TEXT("rouge"), MatchTime); AutoLogT = 0;
	if (AMobaPlayerController* PC = Cast<AMobaPlayerController>(GetWorld()->GetFirstPlayerController()); PC && !Moba::Serveur()) { PC->LookAt(At); }
}

/** Sur chaque voie, une tour protege la suivante, puis l'inhibiteur ; un inhibiteur tombe ouvre les tours du Nexus, qui le gardent jusqu'a la derniere. */
void AMobaGameMode::UpdateProtection()
{
	auto Debout = [this](const AMobaStructure* De, EMobaKind K, int32 AvantRang)
	{
		for (AMobaUnit* U : Units) { const AMobaStructure* S = Cast<AMobaStructure>(U); if (S && !S->bDead && S->Team == De->Team && S->Kind == K && S->Lane == (De->Kind == EMobaKind::Nexus ? -1 : De->Lane) && S->Tier < AvantRang) { return true; } }
		return false;
	};
	bool bOuvert[2] = { false, false };
	for (AMobaUnit* U : Units) { const AMobaStructure* S = Cast<AMobaStructure>(U); if (S && S->Kind == EMobaKind::Inhibitor && S->bDead && (int32)S->Team < 2) { bOuvert[(int32)S->Team] = true; } }
	for (AMobaUnit* U : Units)
	{
		AMobaStructure* S = Cast<AMobaStructure>(U); if (!S || (int32)S->Team > 1) { continue; }
		const bool bBase = bOuvert[(int32)S->Team];
		if (S->Kind == EMobaKind::Turret) { S->bInvulnerable = S->Lane < 0 ? !bBase : Debout(S, EMobaKind::Turret, S->Tier); }
		else if (S->Kind == EMobaKind::Inhibitor) { S->bInvulnerable = Debout(S, EMobaKind::Turret, 99); }
		else { S->bInvulnerable = Moba::Carte().Regle == EMobaRegle::Domination || !bBase || Debout(S, EMobaKind::Turret, 99); }
	}
}

float AMobaGameMode::DelaiVague() const { const float V = Moba::Carte().Vague; return V > 0 ? FMath::Max(5.f, V) : (MatchTime < 840 ? 30.f : (MatchTime < 1800 ? 25.f : 20.f)); }
void AMobaGameMode::VictoireMod()
{
	const FMobaCarte& Ca = Moba::Carte(); if (Survie || Phase != EMobaPhase::Playing || (Ca.ButElim <= 0 && Ca.Temps <= 0)) { return; }
	for (int32 T = 0; T < 2 && Ca.ButElim > 0; ++T) { if (TeamKills[T] >= Ca.ButElim) { EndMatch((EMobaTeam)T, FountainOf(Moba::Enemy((EMobaTeam)T))); return; } }
	if (Ca.Temps <= 0 || MatchTime < Ca.Temps) { return; } float Or[2] = { 0, 0 }; for (const AMobaHero* H : Heroes) { if (H && (int32)H->Team < 2) { Or[(int32)H->Team] += H->Gold + H->Kills * 100; } }      // a egalite partout, l'or departage
	const int32 D = TeamKills[0] != TeamKills[1] ? TeamKills[0] - TeamKills[1] : (TeamTowers[0] != TeamTowers[1] ? TeamTowers[0] - TeamTowers[1] : (Or[0] >= Or[1] ? 1 : -1)); const EMobaTeam G = D > 0 ? EMobaTeam::Blue : EMobaTeam::Red; EndMatch(G, FountainOf(Moba::Enemy(G)));
}

/** Prepare une vague : super-sbires, trois combattants, le canon, trois mages. Chacun sort 0,8 s apres le precedent. */
void AMobaGameMode::SpawnWave()
{
	++WaveNum;
	if (WaveNum == 1) { Announce(TEXT("Les sbires sont en route"), FLinearColor(1, 0.85f, 0.5f)); }
	const bool bCanon = MatchTime < 840 ? WaveNum % 3 == 0 : (MatchTime < 1500 ? WaveNum % 2 == 0 : true);
	for (int32 T = 0; T < 2; ++T)
	{
		// Un super-sbire sur la voie dont l'inhibiteur adverse est tombe, deux partout si les deux sont tombes ; ils s'arretent deux vagues avant son retour.
		bool bOuvert[4] = { false, false, false, false }; int32 Tombes = 0;
		for (AMobaUnit* U : Units) { const AMobaStructure* S = Cast<AMobaStructure>(U); if (S && S->Kind == EMobaKind::Inhibitor && S->bDead && S->Team == Moba::Enemy((EMobaTeam)T)) { ++Tombes; if (S->Lane >= 0 && S->Lane < 4) { bOuvert[S->Lane] = S->RebuildT > DelaiVague() * 2; } } }
		for (int32 LaneId = 0; LaneId < FMath::Min(4, Lanes.Num()); ++LaneId)
		{
			TArray<EMobaMinionType> Wave; const int32 Super = bOuvert[LaneId] ? (Tombes >= 2 && Tombes >= Lanes.Num() ? 2 : 1) : 0; const bool bSiege = bCanon && !Super;
			for (int32 i = 0; i < Super; ++i) { Wave.Add(EMobaMinionType::Super); } if (Super && AutoEnd > 0) { UE_LOG(LogMoba, Display, TEXT("SUPER : %d dans la voie %d a %.0f s"), Super, LaneId, MatchTime); }
			for (int32 i = 0; i < (bSiege && MatchTime >= 840 ? 2 : 3); ++i) { Wave.Add(EMobaMinionType::Melee); }
			if (bSiege) { Wave.Add(EMobaMinionType::Siege); }
			for (int32 i = 0; i < (MatchTime >= 1800 ? 2 : 3); ++i) { Wave.Add(EMobaMinionType::Caster); }
			for (int32 i = 0; i < Wave.Num(); ++i) { Sorties.Add({ MatchTime + i * 0.8f + LaneId * 0.2f + ((T + WaveNum) & 1) * 0.1f, Wave[i], (EMobaTeam)T, LaneId, i }); }      // jamais toutes les voies dans la meme image ; le camp servi d'abord change a chaque vague
		}
	}
}

/** Le Belier vaincu se releve pour ses vainqueurs et charge la voie la plus proche ou une tour ennemie tient encore. */
void AMobaGameMode::ReveilleBelier(EMobaTeam T, const FVector& Ici)
{
	int32 Voie = -1; float B = 1e18f;
	for (const AMobaLane* L : Lanes)
	{
		if (!L) { continue; } bool bTour = false; for (AMobaUnit* U : Units) { const AMobaStructure* S = Cast<AMobaStructure>(U); bTour |= S && !S->bDead && S->Kind == EMobaKind::Turret && S->Team == Moba::Enemy(T) && S->Lane == L->LaneId; }
		for (int32 i = 0; i < L->Points.Num(); ++i) { const float D = FVector::DistSquared2D(L->WorldPoint(i), Ici) + (bTour ? 0.f : 1e12f); if (D < B) { B = D; Voie = L->LaneId; } }
	}
	if (Voie < 0) { return; }
	FVector N; if (!Moba::ProjectToNav(this, Ici, N)) { N = Ici; }
	if (AMobaMinion* M = GetWorld()->SpawnActor<AMobaMinion>(N + FVector(0, 0, 90), FRotator::ZeroRotator)) { M->Setup(EMobaMinionType::Belier, T, Voie, WaveNum, 0); M->RejointVoie(); AMobaFx::Column(this, N, 170, 700, Moba::TeamColor(T), 1.2f); Moba::Sound(this, TEXT("J_belier"), N, 0.7f); }
	if (AutoEnd > 0) { UE_LOG(LogMoba, Display, TEXT("BELIER : camp %d, voie %d a %.0f s"), (int32)T, Voie, MatchTime); }
}

void AMobaGameMode::Sort(const FSortie& S)
{
	const AMobaLane* L = GetLane(S.Lane); if (!L || L->Points.Num() < 2) { return; }
	const bool bAller = (S.Team == EMobaTeam::Blue) != S.bInverse; const int32 A = bAller ? 0 : L->Points.Num() - 1, B = bAller ? 1 : A - 1;
	const FVector P0 = L->WorldPoint(A), Dir = (L->WorldPoint(B) - P0).GetSafeNormal2D();
	FVector N; if (!Moba::ProjectToNav(this, P0 + FVector(-Dir.Y, Dir.X, 0) * ((S.Rang % 3) - 1) * 45.f, N)) { N = P0; }
	if (AMobaMinion* M = GetWorld()->SpawnActor<AMobaMinion>(N + FVector(0, 0, 60), Dir.Rotation())) { M->bInverse = S.bInverse; M->Setup(S.Type, S.Team, S.Lane, WaveNum, S.Rang); }
}

/** L'equipe qui domine voit ses sbires frapper plus fort et mieux tenir contre ceux d'en face, a partir de 3:30. */
void AMobaGameMode::UpdatePoussee()
{
	float Niv[2] = { 0, 0 }, N[2] = { 0, 0 }; int32 Tours[2] = { 0, 0 };
	for (const AMobaHero* H : Heroes) { if (H && (int32)H->Team < 2) { Niv[(int32)H->Team] += H->Level; ++N[(int32)H->Team]; } }
	for (AMobaUnit* U : Units) { if (IsValid(U) && U->Kind == EMobaKind::Turret && !U->bDead && (int32)U->Team < 2) { ++Tours[(int32)U->Team]; } }
	for (int32 T = 0; T < 2; ++T)
	{
		const float Ecart = FMath::Clamp(Niv[T] / FMath::Max(1.f, N[T]) - Niv[1 - T] / FMath::Max(1.f, N[1 - T]), 0.f, 3.f); const int32 Av = FMath::Max(0, Tours[T] - Tours[1 - T]);
		const bool bActif = MatchTime > 210 && Ecart > 0;
		PousseeDegats[T] = bActif ? (0.05f + 0.05f * Av) * Ecart : 0; PousseeGarde[T] = bActif ? 1 + Av * Ecart : 0;
	}
}

/** Battle royale : chaque combattant a sa propre vue. */
bool AMobaGameMode::VoitRoyale(const AMobaUnit* Qui, const AMobaUnit* Cible) const
{
	if (Qui->Team == EMobaTeam::Blue) { return Cible->bVisibleToEnemy; }
	if (const AMobaHero* H = Moba::Serveur() ? Cast<AMobaHero>(Qui) : nullptr; H && H->bPlayer) { return FMobaRegie::Voit(this, H, Cible); }      // ses balises et ses compagnons voient pour elle
	const bool bRev = Cible->RevealT > 0 || Cible->VuT > 0; if ((Cible->IsStealthed() && !bRev) || FVector::DistSquared2D(Qui->GetActorLocation(), Cible->GetActorLocation()) > (Qui->NoirH > 0 ? 450.f * 450.f : 1250.f * 1250.f)) { return false; }
	if (!bRev && Cible->BrushId >= 0 && Cible->BrushId != Qui->BrushId) { return false; } return Vision->Ligne(Qui->GetActorLocation(), Cible->GetActorLocation());
}
void AMobaGameMode::VisionRoyale()
{
	for (AMobaUnit* U : Units) { if (IsValid(U)) { U->BrushId = U->bDead || U->Vol > 0 ? -1 : Vision->HerbeEn(U->GetActorLocation()); } }
	Vision->Efface(); const bool bAir = PlayerHero && !PlayerHero->bDead && (PlayerHero->Vol == 1 || PlayerHero->Vol == 2); const FVector Moi = PlayerHero ? PlayerHero->GetActorLocation() : FVector::ZeroVector;
	for (const AMobaUnit* V : Units)
	{
		if (!IsValid(V) || V->bDead || V->Team != EMobaTeam::Blue || (V->Kind == EMobaKind::Ward && static_cast<const AMobaBalise*>(V)->EteintT > 0)) { continue; }
		Vision->Eclaire(0, V->GetActorLocation(), V->IsHero() ? (V->Vol > 0 ? 2400.f : (V->NoirH > 0 ? 450.f : 1250.f)) : (V->Kind == EMobaKind::Ward ? 900.f : 700.f), V->BrushId);
	}
	for (const FRegard& R : Regards) { if (R.Team == EMobaTeam::Blue) { Vision->Eclaire(0, R.At, R.R, Vision->HerbeEn(R.At)); } if (R.bRevele) { for (AMobaUnit* U : Units) { if (IsValid(U) && U->Team != R.Team && FVector::DistSquared2D(U->GetActorLocation(), R.At) < R.R * R.R) { U->VuT = FMath::Max(U->VuT, 0.3f); } } } }
	for (AMobaUnit* D : Units)
	{
		if (!IsValid(D) || D->bDead || (D->Kind != EMobaKind::Ward && D->Kind != EMobaKind::Hero)) { continue; }
		const AMobaBalise* C = Cast<AMobaBalise>(D); const AMobaHero* L = Cast<AMobaHero>(D); const float R = C && C->Type == 1 ? 900.f : (L && L->LentilleT > 0 ? 750.f : 0.f); if (R <= 0) { continue; }
		for (AMobaUnit* U : Units) { if (!IsValid(U) || U->bDead || U->Team == D->Team || FVector::DistSquared2D(U->GetActorLocation(), D->GetActorLocation()) > R * R) { continue; } if (AMobaBalise* B = Cast<AMobaBalise>(U)) { if (B->Type != 1 || !C) { B->VuT = B->EteintT = 0.4f; } } else if (U->CamoT > 0) { U->VuT = FMath::Max(U->VuT, 0.4f); } }
		for (const TWeakObjectPtr<AMobaZone>& Z : Zones) { if (Z.IsValid() && Z->bCache && Z->Team != D->Team && FVector::DistSquared2D(Z->GetActorLocation(), D->GetActorLocation()) < R * R) { Z->VuT = 0.4f; } }
	}
	for (AMobaUnit* U : Units) { if (IsValid(U) && !U->bDead && U->CamoT > 0 && U->StealthT <= 0) { for (const AMobaHero* H : Heroes) { if (H && !H->bDead && H->Team != U->Team && FVector::DistSquared2D(H->GetActorLocation(), U->GetActorLocation()) < 490.f * 490.f) { U->VuT = FMath::Max(U->VuT, 0.3f); break; } } } }
	Vision->Puis([this, bAir, Moi] { for (AMobaUnit* U : Units)
	{
		if (!IsValid(U)) { continue; } if (U->Team == EMobaTeam::Blue) { U->bVisibleToEnemy = true; U->SetVisibleForPlayer(true); continue; }
		const FVector P = U->GetActorLocation(); const float D = FVector::DistSquared2D(P, Moi);
		const bool bSeen = bAir ? D < 5200.f * 5200.f : (U->Vol == 1 || U->Vol == 2 ? D < 3000.f * 3000.f : !(U->IsStealthed() && U->RevealT <= 0 && U->VuT <= 0) && ((U->VuT > 0.31f && D < 1600.f * 1600.f) || Vision->Voit(0, P, U->RevealT > 0 || U->VuT > 0)));
		if (bSeen && !U->bDead && U->Vol == 0) { Vision->Halo(P, U->Radius() + 90.f); } U->bVisibleToEnemy = bSeen; U->SetVisibleForPlayer(bSeen);
	} });
}

void AMobaGameMode::UpdateVision()
{
	if (Survie) { VisionRoyale(); return; } if (Terres) { Terres->Vision(); return; } if (Epreuve) { Epreuve->Vision(); return; }
	for (AMobaUnit* U : Units)
	{
		if (!IsValid(U)) { continue; }
		U->BrushId = -1;
		if (!U->IsStructure()) { for (const AMobaBrush* B : Brushes) { if (B->Contains(U->GetActorLocation())) { U->BrushId = B->Id; break; } } }
	}
	// Chaque camp eclaire la carte depuis ses unites. Les murs arretent la vue, pour les bots comme pour le joueur.
	Vision->Efface(); static TArray<UMobaVision::FRegardU> Yeux; Yeux.Reset();
	for (const AMobaUnit* V : Units)
	{
		if (!IsValid(V) || V->bDead || V->Team == EMobaTeam::Neutral) { continue; }
		if (V->Kind == EMobaKind::Ward && static_cast<const AMobaBalise*>(V)->EteintT > 0) { continue; }
		if ((int32)V->Team < 2) { Yeux.Add({ (int32)V->Team, V->GetActorLocation(), (V->IsHero() ? 1250.f : (V->IsStructure() ? 1150.f : (V->Kind == EMobaKind::Ward ? 900.f : (V->Kind == EMobaKind::Pet ? 700.f : 1000.f)))) * (NoirT[(int32)V->Team] > 0 ? (V->IsHero() ? 0.36f : 0.2f) : 1.f), V->BrushId, V->GetUniqueID() }); }
	}
	for (int32 T = 0; T < 2; ++T) { Yeux.Add({ T, Sources[T], 1100.f, -1, (uint32)T }); } Vision->EclaireTout(Yeux);
	for (const FRegard& R : Regards)
	{
		int32 Bu = -1; for (const AMobaBrush* B : Brushes) { if (B->Contains(R.At)) { Bu = B->Id; break; } }
		Vision->Eclaire((int32)R.Team, R.At, R.R, Bu); if (R.bRevele) { for (AMobaUnit* U : Units) { if (IsValid(U) && U->Team != R.Team && FVector::Dist2D(U->GetActorLocation(), R.At) < R.R) { U->VuT = FMath::Max(U->VuT, 0.3f); } } }
	}
	// Balises de controle et lentilles : elles devoilent et eteignent les balises et les pieges d'en face, et demasquent les camoufles.
	for (AMobaUnit* D : Units)
	{
		if (!IsValid(D) || D->bDead) { continue; }
		const AMobaBalise* C = Cast<AMobaBalise>(D); const AMobaHero* L = Cast<AMobaHero>(D); const float R = C && C->Type == 1 ? 900.f : (L && L->LentilleT > 0 ? 750.f : 0.f); if (R <= 0) { continue; }
		for (AMobaUnit* U : Units)
		{
			if (!IsValid(U) || U->bDead || U->Team == D->Team || FVector::DistSquared2D(U->GetActorLocation(), D->GetActorLocation()) > R * R) { continue; }
			if (AMobaBalise* B = Cast<AMobaBalise>(U)) { if (B->Type == 1 && C) { continue; } B->VuT = 0.4f; B->EteintT = 0.4f; } else if (U->CamoT > 0) { U->VuT = FMath::Max(U->VuT, 0.4f); }
		}
		for (const TWeakObjectPtr<AMobaZone>& Z : Zones) { if (Z.IsValid() && Z->bCache && Z->Team != D->Team && FVector::DistSquared2D(Z->GetActorLocation(), D->GetActorLocation()) < R * R) { Z->VuT = 0.4f; } }
	}
	for (AMobaUnit* U : Units)       // de tout pres, un camouflage ne trompe plus personne
	{
		if (IsValid(U) && !U->bDead && U->CamoT > 0 && U->StealthT <= 0) { for (const AMobaHero* H : Heroes) { if (H && !H->bDead && H->Team != U->Team && FVector::DistSquared2D(H->GetActorLocation(), U->GetActorLocation()) < 490.f * 490.f) { U->VuT = FMath::Max(U->VuT, 0.3f); break; } } }
	}
	Vision->Puis([this] { for (AMobaUnit* U : Units)
	{
		if (!IsValid(U)) { continue; }
		if (U->IsStructure()) { U->bVisibleToEnemy = true; continue; }
		// Monstres : seule la vue du joueur compte.
		const bool bSeen = !(U->IsStealthed() && U->RevealT <= 0 && U->VuT <= 0) && (U->VuT > 0.31f || Vision->Voit(U->Team == EMobaTeam::Blue ? 1 : 0, U->GetActorLocation(), U->RevealT > 0 || U->VuT > 0));
		if (bSeen && U->Team != EMobaTeam::Blue && !U->bDead) { Vision->Halo(U->GetActorLocation(), U->Radius() + 90.f); }
		U->bVisibleToEnemy = bSeen || U->Team == EMobaTeam::Neutral;
		const AMobaMonster* AsMonster = Cast<AMobaMonster>(U); // l'araignee geante se voit de partout
		if (Moba::Serveur())
		{
			const bool bRev = U->RevealT > 0 || U->VuT > 0, bTous = Phase == EMobaPhase::Ended || (AsMonster && AsMonster->Type == EMobaMonsterType::Boss); U->VuPar = 0;
			for (int32 c = 0; c < 2; ++c) { if ((int32)U->Team == c || bTous || (!(U->IsStealthed() && !bRev) && (U->VuT > 0.31f || Vision->Voit(c, U->GetActorLocation(), bRev)))) { U->VuPar |= 1 << c; } }
			continue;
		}
		U->SetVisibleForPlayer(U->Team == EMobaTeam::Blue || bSeen || Phase == EMobaPhase::Ended || (AsMonster && AsMonster->Type == EMobaMonsterType::Boss));
	} });
}

/** Les hautes herbes s'ecartent autour des champions visibles, et d'eux seuls : elles ne trahissent jamais un ennemi cache. */
void AMobaGameMode::UpdateHerbe(float Dt)
{
	static TWeakObjectPtr<UMaterialParameterCollection> Coll;
	if (!Coll.IsValid()) { Coll = LoadObject<UMaterialParameterCollection>(nullptr, TEXT("/Game/Moba/Materials/MPC_Herbe.MPC_Herbe")); }
	UMaterialParameterCollectionInstance* I = Coll.IsValid() ? GetWorld()->GetParameterCollectionInstance(Coll.Get()) : nullptr; if (!I) { return; }
	static const FName Noms[10] = { TEXT("H0"), TEXT("H1"), TEXT("H2"), TEXT("H3"), TEXT("H4"), TEXT("H5"), TEXT("H6"), TEXT("H7"), TEXT("H8"), TEXT("H9") };
	// Dix places pour les herbes qui s'ecartent : une par champion, ou, a cinquante, une a chaque champion montre dans un buisson
	for (int32 i = 0; i < 10; ++i) { if (!Survie) { HerbeDe[i] = Heroes.IsValidIndex(i) ? Heroes[i].Get() : nullptr; } else if (const AMobaHero* H = HerbeDe[i].Get(); H && Herbe[i] <= 0 && (H->bDead || !H->Montre() || H->BrushId < 0)) { HerbeDe[i] = nullptr; } }
	if (Survie) { for (AMobaHero* H : Heroes) { if (!H || H->bDead || !H->Montre() || H->BrushId < 0) { continue; } int32 Libre = -1; for (int32 i = 0; i < 10; ++i) { if (HerbeDe[i].Get() == H) { Libre = -1; break; } if (!HerbeDe[i].IsValid() && Libre < 0) { Libre = i; } } if (Libre >= 0 && !HerbeDe[Libre].IsValid()) { bool bDeja = false; for (const auto& X : HerbeDe) { bDeja |= X.Get() == H; } if (!bDeja) { HerbeDe[Libre] = H; } } } }
	for (int32 i = 0; i < 10; ++i)
	{
		const AMobaHero* H = HerbeDe[i].Get(); if (!H) { continue; }
		const float Avant = Herbe[i]; Herbe[i] = FMath::FInterpTo(Avant, !H->bDead && H->Montre() && H->BrushId >= 0 ? (H->IsMovingNow() ? 1.f : 0.6f) : 0.f, Dt, 7.f);
		if (Herbe[i] < 0.01f) { Herbe[i] = 0; } if (Herbe[i] <= 0 && Avant <= 0) { continue; }
		const FVector P = H->GetActorLocation(); I->SetVectorParameterValue(Noms[i], FLinearColor(P.X, P.Y, P.Z, Herbe[i]));
	}
	if (Terres || Epreuve) { const AMobaHero* H = PlayerHero; const bool bLa = H && !H->bDead; const FVector P = bLa ? H->GetActorLocation() : FVector::ZeroVector; I->SetVectorParameterValue(TEXT("Moi"), FLinearColor(P.X, P.Y, P.Z, bLa ? 1.f : 0.f)); }
	// Un champion ou une balise allumee de l'equipe du joueur est dans un buisson : le buisson entier devient transparent, on voit tout ce qu'il cache.
	float Vue[36] = {}; bool bChange = false; TArray<int32, TInlineAllocator<8>> Occupes;
	for (const AMobaHero* H : Heroes)
	{
		if (!H || H->Team != EMobaTeam::Blue) { continue; } if (!H->bDead && H->BrushId >= 0) { Occupes.AddUnique(H->BrushId); }
		for (const TWeakObjectPtr<AMobaBalise>& Q : H->Balises) { if (Q.IsValid() && !Q->bDead && Q->EteintT <= 0 && Q->BrushId >= 0) { Occupes.AddUnique(Q->BrushId); } }      // les balises restent quand leur maitre meurt
	}
	for (AMobaBrush* B : Brushes)
	{
		if (!B) { continue; }
		const bool bDedans = Occupes.Contains(B->Id);
		const float Avant = B->Ouvert; B->Ouvert = FMath::FInterpConstantTo(Avant, bDedans ? 1.f : 0.f, Dt, 5.f); bChange |= Avant != B->Ouvert;
		if (B->Numero >= 0 && B->Numero < 36) { Vue[B->Numero] = FMath::Max(Vue[B->Numero], B->Ouvert); }
	}
	if (AMobaPaysage* Pa = Terres ? Terres->Paysage.Get() : (Epreuve ? Epreuve->Paysage.Get() : nullptr))
	{
		for (AMobaPaysage::FTouffe& T : Pa->Touffes) { const float Avant = T.Ouvert; T.Ouvert = FMath::FInterpConstantTo(Avant, Occupes.Contains(T.Id) ? 1.f : 0.f, Dt, 5.f); if (T.No >= 0 && T.No < 36) { Vue[T.No] = FMath::Max(Vue[T.No], T.Ouvert); } } bChange = true;
	}
	static const FName Buissons[12] = { TEXT("B0"), TEXT("B1"), TEXT("B2"), TEXT("B3"), TEXT("B4"), TEXT("B5"), TEXT("B6"), TEXT("B7"), TEXT("B8"), TEXT("B9"), TEXT("B10"), TEXT("B11") };
	if (bChange) { for (int32 i = 0; i < 12; ++i) { I->SetVectorParameterValue(Buissons[i], FLinearColor(Vue[i * 3], Vue[i * 3 + 1], Vue[i * 3 + 2], 0)); } }
}

void AMobaGameMode::Tick(float Dt)
{
	Super::Tick(Dt);
	// Rien ne tombe ni ne roule dans ce jeu : la physique ne sert qu'a connaitre les murs, et elle range ses corps dix fois par seconde au lieu de deux cent quarante.
	{ const double T = FPlatformTime::Seconds(); const bool b = T >= PhysiqueA || !IsPlaying(); if (b) { PhysiqueA = T + 0.1; } GetWorld()->bShouldSimulatePhysics = b; }
	if (!FApp::CanEverRender()) { const double T = FPlatformTime::Seconds(); if (T >= LesteA) { LesteA = T + (Preloaded() ? 5 : 0.05); Deleste(); } }
	if (Phase == EMobaPhase::Select)
	{
		const float Real = FMath::Min(0.1f, (float)FApp::GetDeltaTime()); MenuT += Real;
		if (bStudio) { if (MenuT > 1.5f && Preloaded() && Moba::Studio(GetWorld())) { return; } }
		else if (UGameViewportClient* V = GetWorld()->GetGameViewport())
		{
			// Pendant le chargement, la carte se dessine derriere l'ecran : textures, ombres et matieres sont pretes au lever de rideau.
			const bool bWorld = Loading() && Preloaded(); V->bDisableWorldRendering = !bWorld; if (bWorld) { ++WarmFrames; }
			if (bWorld && bAuto && WarmFrames <= 24) { UE_LOG(LogMoba, Display, TEXT("CHAUFFE image %d : carte graphique %.0f ms, processeur %.0f ms"), WarmFrames, FPlatformTime::ToMilliseconds(RHIGetGPUFrameCycles()), FApp::GetDeltaTime() * 1000); }
		}
		if (Loading())
		{
			// Terres : l'autre ciel (celui des grottes) se dessine aussi quelques images derriere l'ecran. Sans soleil, sa brume est une variante de plus, qui arretait le jeu 48 ms a la premiere descente.
			LoadT += Real; bool bReady = true; if (Terres) { Terres->Approche(Real, WarmFrames > 2 && WarmFrames < 12); bReady = Terres->Pret(); } if (Epreuve) { Epreuve->Approche(Real); bReady = Epreuve->Pret(); }
#if WITH_EDITOR
			// Au premier lancement, les matieres se preparent encore.
			bReady &= LoadT > 120.f || !GShaderCompilingManager || !GShaderCompilingManager->IsCompiling();
#endif
			// Les champions entrent un a un derriere l'ecran de chargement, et se dessinent quelques images : rien ne saccade au lever de rideau.
			if (bReady && Preloaded() && (WarmFrames > 4 || !FApp::CanEverRender()) && Peuple(1)) { ++Prets; }
			if (bReady && !bHoldLoad && Preloaded() && Prets > (Survie ? 40 : 15) && WarmFrames > (bAuto && AutoHero >= 0 ? 15 : 60) && LoadT > (bAuto && AutoHero >= 0 ? 1.f : 3.4f)) { bPret = true; if (!bEnLigne || bGo) { LaunchMatch(); } }
		}
	}

	if (Vision) { Vision->Suite(); }
	for (FMobaFloatText& F : Floating) { F.Age += Dt; }
	Floating.RemoveAll([](const FMobaFloatText& F) { return F.Age > F.Vie; });
	for (FMobaFeed& F : Announcements) { F.Age += Dt; }
	Announcements.RemoveAll([](const FMobaFeed& F) { return F.Age > 3.8f; });
	for (FMobaKillLine& F : KillFeed) { F.Age += Dt; }
	KillFeed.RemoveAll([](const FMobaKillLine& F) { return F.Age > 9.f; });

	if (IsPlaying() && Moba::Miroir())          // la partie se joue chez le serveur : ici, la vue, les herbes et l'heure
	{
		MatchTime += Dt; UpdateHerbe(Dt); if (Survie) { Survie->AvanceMiroir(Dt); } if (Terres) { Terres->AvanceMiroir(Dt); } if (Epreuve) { Epreuve->AvanceMiroir(Dt); }
		VisionT -= Dt; for (FRegard& R : Regards) { R.T -= Dt; } Regards.RemoveAll([](const FRegard& R) { return R.T <= 0; }); if (VisionT <= 0) { VisionT = 0.12f; VisionMiroir(); }
	}
	else if (IsPlaying())
	{
		MatchTime += Dt; for (float& N : NoirT) { N = FMath::Max(0.f, N - Dt); }
	// -MobaEndAt=N : termine la partie au bout de N secondes (victoire, puis defaite), pour tester l'ecran de fin.
	static float EndAt = -1; static int32 EndCount = 0;
	if (EndAt < 0) { EndAt = 0; FParse::Value(FCommandLine::Get(), TEXT("MobaEndAt="), EndAt); }
	if (EndAt > 0 && MatchTime > EndAt)
	{
		const EMobaTeam Lost = EndCount++ % 2 == 0 ? EMobaTeam::Red : EMobaTeam::Blue; if (Survie) { EndMatch(Moba::Enemy(Lost), PlayerHero ? PlayerHero->GetActorLocation() : FVector::ZeroVector); return; } if (Epreuve) { Epreuve->Acheve(Lost == EMobaTeam::Red); return; }
		for (AMobaUnit* Unit : Units) { const AMobaStructure* B = Cast<AMobaStructure>(Unit); if (B && B->Kind == EMobaKind::Nexus && B->Team == Lost) { EndMatch(Moba::Enemy(Lost), B->GetActorLocation()); break; } }
		return;
	}
		const bool bDom = Moba::Carte().Regle == EMobaRegle::Domination;
		if (Survie) { Survie->Avance(Dt); if (!IsPlaying()) { return; } } if (Terres) { Terres->Avance(Dt); } if (Epreuve) { Epreuve->Avance(Dt); if (!IsPlaying()) { return; } }
		VictoireMod(); if (!Survie && !Moba::Carte().bSansSbires && MatchTime >= NextWave) { NextWave += DelaiVague(); if (bDom) { VagueDomination(); } else { SpawnWave(); } }
		if (bDom) { TickDomination(Dt); if (!IsPlaying()) { return; } }
		for (int32 i = 0; i < Sorties.Num(); ) { if (Sorties[i].T <= MatchTime) { const FSortie So = Sorties[i]; Sorties.RemoveAt(i); Sort(So); } else { ++i; } }
		if (!Survie && !Terres && !Epreuve) { UpdateBossCall(Dt); } UpdateHerbe(Dt);
		VisionT -= Dt;
		for (FRegard& R : Regards) { R.T -= Dt; } Regards.RemoveAll([](const FRegard& R) { return R.T <= 0; });
		if (VisionT <= 0) { VisionT = 0.12f; UpdateVision(); }
		static float ProtT = 0; ProtT -= Dt; if (ProtT <= 0 && !Survie && !Terres && !Epreuve) { ProtT = 1.f; UpdateProtection(); UpdatePoussee(); }
	}
	if (Epreuve && Phase != EMobaPhase::Select && FApp::CanEverRender()) { Epreuve->Image(Dt); }
	if (Vision && FApp::CanEverRender())
	{
		// Vues d'essai d'un modele ou de la carte entiere (-MobaCam, -MobaVitrine) : sans ombre.
		static const bool bPlein = FString(FCommandLine::Get()).Contains(TEXT("MobaCam=")) || FParse::Param(FCommandLine::Get(), TEXT("MobaVitrine"));
		if (!bVisionBranchee) { if (APlayerController* PC = GetWorld()->GetFirstPlayerController()) { if (AMobaCameraPawn* C = Cast<AMobaCameraPawn>(PC->GetPawn())) { bVisionBranchee = true; Vision->Branche(C->Camera); } } }
		const bool bAir = Survie && PlayerHero && (PlayerHero->Vol == 1 || PlayerHero->Vol == 2);      // du ciel, on voit toute l'ile
		Vision->Avance(Dt, IsPlaying() && !bPlein && !bAir && !(Epreuve && Epreuve->Clair()) ? 1.f : 0.f); if (Survie) { Vision->Toile(Survie->C0, Survie->R0, IsPlaying() && !bPlein ? 1.f : 0.f); }
		if (Epreuve) { FVector2D C; float R = 0; const bool bC = Epreuve->Cercle(C, R); if (bC) { ToileC = C; ToileR = R; } Vision->Toile(ToileC, ToileR, bC && IsPlaying() && !bPlein ? 1.f : 0.f); }
	}
	HandleAutomation(Dt);
}

void AMobaGameMode::HandleAutomation(float Dt)
{
	RealT += FApp::GetDeltaTime(); if (bAuto) { MobaVisiteBatis(this); }
	// Tests : bilan de toutes les images de la partie, pas seulement de celles du journal.
	if (AutoEnd > 0 && SinceStart > 2.f)
	{
		static int32 N = 0, Slow = 0, Bad = 0; static double Sum = 0, Mark = 0; const double D = FApp::GetDeltaTime(); ++N; Sum += D; Slow += D > 1.0 / 30; Bad += D > 0.1;
		if (D > 1.0 / 30) { UE_LOG(LogMoba, Display, TEXT("LENTE %.0f ms a t=%.1f"), D * 1000, MatchTime); }
		if (Sum - Mark > 10) { Mark = Sum; UE_LOG(LogMoba, Display, TEXT("IMAGES %d en %.0f s : moyenne %.0f/s, %d sous 30/s, %d au-dessus de 100 ms"), N, Sum, N / Sum, Slow, Bad); }
	}
	// Avec -MobaMatchClock, les captures sont datees depuis le debut de la partie.
	static const bool bMatchClock = FParse::Param(FCommandLine::Get(), TEXT("MobaMatchClock"));
	if (Phase != EMobaPhase::Select) { SinceStart += FApp::GetDeltaTime(); }
	const float ShotClock = bMatchClock ? SinceStart : RealT;
	if (bAuto && Phase == EMobaPhase::Select && !Loading() && MenuT > 0.6f && AutoHero >= 0)
	{
		StartMatch(FMath::Clamp(AutoHero, 0, Moba::Heroes().Num() - 1));
		GetWorldSettings()->SetTimeDilation(AutoSpeed);
	}
	if (!AutoFocus.IsEmpty() && Phase == EMobaPhase::Playing)
	{
		// MobaFocus=x1/y1+x2/y2... : une position de camera par capture
		TArray<FString> Spots; AutoFocus.ParseIntoArray(Spots, TEXT("+"));
		FString X, Y;
		if (Spots.Num() && Spots[FMath::Min(ShotIdx, Spots.Num() - 1)].Split(TEXT("/"), &X, &Y))
		{
			if (AMobaPlayerController* PC = Cast<AMobaPlayerController>(GetWorld()->GetFirstPlayerController())) { PC->bCamLocked = false; PC->LookAt(FVector(FCString::Atof(*X), FCString::Atof(*Y), 0)); }
		}
	}
	// MobaPose=numero/x/y+... : champions poses la, immobiles, pour photographier un autel ou un buisson
	static FString Pose; static const bool bPose = FParse::Value(FCommandLine::Get(), TEXT("MobaPose="), Pose); static bool bPosee = false;
	if (bPose && !bPosee && Phase == EMobaPhase::Playing && MatchTime > 1)
	{
		bPosee = true; TArray<FString> L; Pose.ParseIntoArray(L, TEXT("+"));
		for (const FString& S : L)
		{
			TArray<FString> V; S.ParseIntoArray(V, TEXT("/")); if (V.Num() < 3 || !Heroes.IsValidIndex(FCString::Atoi(*V[0]))) { continue; }
			AMobaHero* H = Heroes[FCString::Atoi(*V[0])]; FVector P; H->bBot = false; H->bAuRepos = true; if (Moba::ProjectToNav(this, FVector(FCString::Atof(*V[1]), FCString::Atof(*V[2]), 0), P)) { H->SetActorLocation(P + FVector(0, 0, 100)); H->OrderStop(); }
		}
	}
	// MobaBalises=numero/x/y+... (trois par champion) : balises de guet posees la par ces champions a 12 secondes, pour photographier un buisson avant et apres
	static FString Guets; static bool bGuets = FParse::Value(FCommandLine::Get(), TEXT("MobaBalises="), Guets);
	if (bGuets && Phase == EMobaPhase::Playing && MatchTime > 12)
	{
		bGuets = false; TArray<FString> L; Guets.ParseIntoArray(L, TEXT("+"));
		for (const FString& S : L) { TArray<FString> V; S.ParseIntoArray(V, TEXT("/")); FVector P; if (V.Num() == 3 && Heroes.IsValidIndex(FCString::Atoi(*V[0])) && Moba::ProjectToNav(this, FVector(FCString::Atof(*V[1]), FCString::Atof(*V[2]), 0), P)) { AMobaBalise::Plante(Heroes[FCString::Atoi(*V[0])], 0, P); UE_LOG(LogMoba, Display, TEXT("BALISE de %s en %.0f/%.0f"), *V[0], P.X, P.Y); } }
	}
	// MobaDemo=x/y : chaque champion de la partie passe a son tour sur la scene et lance ses quatre sorts sur un adversaire immobile (2,4 s par sort, des 4 s)
	static FString Demo; static const bool bDemo = FParse::Value(FCommandLine::Get(), TEXT("MobaDemo="), Demo); static int32 DemoN = -1, DemoPas = 0; static FVector Scene = FVector::ZeroVector;
	if (bDemo && Phase == EMobaPhase::Playing && SinceStart > 3 && Heroes.Num() > 1)
	{
		const int32 Moitie = Heroes.Num() / 2;
		if (DemoN < 0 && DemoPas == 0)
		{
			DemoPas = 9; NextWave = 1e9f; FString A, B; if (Demo.Split(TEXT("/"), &A, &B)) { Scene = FVector(FCString::Atof(*A), FCString::Atof(*B), 0); }
			for (AMobaHero* H : Heroes) { H->bBot = false; H->bAuRepos = true; H->OrderStop(); H->GainXP(50000); H->SkillPoints = 0; for (int32 k = 0; k < 4; ++k) { H->Rank[k] = k == 3 ? 3 : 5; } H->RecomputeStats(); }
		}
		const float Td = SinceStart - 4; const int32 Nd = FMath::FloorToInt(Td / 2.4f), Kd = Nd / 4, Sd = Nd % 4; const float Ud = Td - Nd * 2.4f;
		if (Td >= 0 && Kd < Heroes.Num())
		{
			AMobaHero* Qui = Heroes[Kd]; AMobaHero* But = Heroes[(Kd + Moitie) % Heroes.Num()]; const FVector Pb = Scene + FVector(430, 0, 0);
			if (Nd != DemoN)
			{
				DemoN = Nd; DemoPas = 0;
				if (Sd == 0) { for (TActorIterator<AMobaPet> It(GetWorld()); It; ++It) { if (!It->bDead) { It->Die(nullptr); } } for (AMobaHero* H : Heroes) { if (H != Qui && H != But) { H->OrderStop(); H->SetActorLocation(H->Home + FVector(0, 0, 100)); } } }
				for (AMobaHero* H : { Qui, But })
				{
					FVector P; H->OrderStop(); for (float& V : H->CCt) { V = 0; } H->Stats.HP = H->HP = 30000; H->Stats.Mana = H->Mana = 5000; for (float& V : H->Cooldown) { V = 0; }
					if (Moba::ProjectToNav(this, H == Qui ? Scene : Pb, P)) { H->SetActorLocation(P + FVector(0, 0, 100)); } H->SetActorRotation(FRotator(0, H == Qui ? 0 : 180, 0));
				}
			}
			if ((DemoPas == 0 && Ud > 0.3f) || (DemoPas == 1 && Ud > 1.15f && Qui->PhaseT[Sd] > 0))
			{
				const EMobaCast Tc = Qui->Sort(Sd).Type; FString Raison; Qui->Cooldown[Sd] = 0; const bool bOk = Qui->CastSpell(Sd, But->Ground(), Tc == EMobaCast::Ally ? (AMobaUnit*)Qui : (AMobaUnit*)But, &Raison); ++DemoPas;
				UE_LOG(LogMoba, Display, TEXT("DEMO %d %s sort %d « %s » passe %d : %s %s"), Qui->HeroIdx, *Qui->Def().Name, Sd, *Qui->Sort(Sd).Name, DemoPas, bOk ? TEXT("lance") : TEXT("REFUSE"), *Raison);
			}
		}
	}
	// MobaRappel (avec MobaPose=0/x/y) : le heros du joueur revient a la base, pour juger l'effet au sol
	static const bool bRappel = FParse::Param(FCommandLine::Get(), TEXT("MobaRappel"));
	if (bRappel && MatchTime > 2.5f && Heroes.Num() && Heroes[0]->RecallT <= 0) { Heroes[0]->OrderStop(); Heroes[0]->StartRecall(); }
	// MobaInvo=numero : le heros du joueur lance ce sort d'invocateur a 4 secondes
	static int32 InvoT = -1; static const bool bInvoT = FParse::Value(FCommandLine::Get(), TEXT("MobaInvo="), InvoT); static bool bInvoque = false;
	if (bInvoT && !bInvoque && MatchTime > 4 && Heroes.Num()) { bInvoque = true; AMobaHero* H = Heroes[0]; H->Invo[0] = InvoT; H->InvoCD[0] = 0; FString Raison; const bool bOk = H->CastInvo(0, H->GetActorLocation() + FVector(300, 0, 0), nullptr, &Raison); UE_LOG(LogMoba, Display, TEXT("INVO %d lance %d %s"), InvoT, bOk ? 1 : 0, *Raison); }
	// MobaPets=type+type... (avec MobaPose et MobaSbires) : invocations posees autour du heros, face a une vraie vague
	static FString Pets; static const bool bPets = FParse::Value(FCommandLine::Get(), TEXT("MobaPets="), Pets); static bool bAppeles = false;
	if (bPets && !bAppeles && MatchTime > 6 && Heroes.Num())
	{
		bAppeles = true; TArray<FString> L; Pets.ParseIntoArray(L, TEXT("+")); AMobaHero* H = Heroes[0];
		for (int32 i = 0; i < L.Num(); ++i) { const EPet T = (EPet)FCString::Atoi(*L[i]); if (AMobaPet* P = AMobaPet::Invoque(H, T, H->Ground() + FVector(130 + 130 * (i / 4), (i % 4 - 1.5f) * 130, 0), 60, 2)) { P->Stats.HP *= 4; P->HP = P->Stats.HP; if (T == EPet::Faucon) { P->Porteur = H; } if (T == EPet::Clone) { P->Duree = 5; P->VaA(H->Ground() + FVector(700, -60, 0), 420); } } }
	}
	// MobaSolCarte=fichier : ou le jeu accepte de poser quelqu'un, une case de cinquante centimetres par octet
	static FString SolF; static bool bSolF = FParse::Value(FCommandLine::Get(), TEXT("MobaSolCarte="), SolF); if (bSolF && MatchTime > 1) { bSolF = false; const FMobaCarte& Cs = Moba::Carte(); const int32 Lg = FMath::RoundToInt((Cs.Max.X - Cs.Min.X) / 50), Ht = FMath::RoundToInt((Cs.Max.Y - Cs.Min.Y) / 50); TArray<uint8> Oct; Oct.SetNumZeroed(Lg * Ht); for (int32 iy = 0; iy < Ht; ++iy) { for (int32 ix = 0; ix < Lg; ++ix) { const FVector Pt(Cs.Min.X + (ix + 0.5f) * 50, Cs.Min.Y + (iy + 0.5f) * 50, 0); FVector Nv; Oct[iy * Lg + ix] = Moba::ProjectToNav(this, Pt, Nv, 60) && FVector::DistSquared2D(Pt, Nv) < 45 * 45 ? 1 : 0; } } FFileHelper::SaveArrayToFile(Oct, *SolF); UE_LOG(LogMoba, Display, TEXT("SOL %d x %d ecrit"), Lg, Ht); }
	// MobaTousCamps : tous les camps sont la des le debut et personne ne bouge, pour photographier les monstres chez eux
	static const bool bTousCamps = FParse::Param(FCommandLine::Get(), TEXT("MobaTousCamps")); static bool bCampsFaits = false;
	if (bTousCamps && !bCampsFaits && Phase == EMobaPhase::Playing && MatchTime > 1.5f)
	{
		bCampsFaits = true; NextWave = 1e9f; for (AMobaHero* H : Heroes) { H->bBot = false; H->OrderStop(); }
		for (AMobaCamp* X : Camps) { if (X && X->Type != EMobaMonsterType::Vasard && X->Type != EMobaMonsterType::Belier && !X->IsAlive()) { X->SpawnCamp(); } if (X) { Regarde(EMobaTeam::Blue, X->GetActorLocation(), 1200, 9999, true); } }
	}
	// MobaCamp=type : l'equipe bleue attaque un camp de ce type, recule pour se faire poursuivre, puis revient l'achever
	static int32 CampType = -1; static const bool bCampT = FParse::Value(FCommandLine::Get(), TEXT("MobaCamp="), CampType); static int32 CampPas = 0; static TWeakObjectPtr<AMobaCamp> CampV;
	if (bCampT && Heroes.Num() > 2 && MatchTime > 2)
	{
		if (CampPas == 0)
		{
			CampPas = 1; for (AMobaCamp* X : Camps) { if (X && (int32)X->Type == CampType) { CampV = X; break; } }
			if (AMobaCamp* X = CampV.Get()) { if (!X->IsAlive()) { X->SpawnCamp(); } for (int32 i = 0; i < 3; ++i) { FVector P; AMobaHero* H = Heroes[i]; H->bBot = false; H->Stats.HP = H->HP = 30000; if (Moba::ProjectToNav(this, X->GetActorLocation() + X->GetActorForwardVector().RotateAngleAxis((i - 1) * 40.f, FVector::UpVector) * 480, P)) { H->SetActorLocation(P + FVector(0, 0, 100)); H->OrderStop(); } } }
		}
		AMobaCamp* X = CampV.Get(); AMobaUnit* Chef = nullptr; if (X) { for (AMobaMonster* M : X->Monsters) { if (IsValid(M) && !M->bDead) { Chef = M; break; } } }
		if (CampPas == 1 && MatchTime > 4 && Chef) { CampPas = 2; for (int32 i = 0; i < 3; ++i) { Heroes[i]->OrderAttack(Chef); } }
		if (CampPas == 2 && MatchTime > 9 && X) { CampPas = 3; for (int32 i = 0; i < 3; ++i) { Heroes[i]->OrderMove(X->GetActorLocation() + X->GetActorForwardVector() * 700); } }
		if (CampPas == 3 && MatchTime > 12) { CampPas = 4; }
		static TWeakObjectPtr<AMobaUnit> Visee; if (CampPas == 4 && Chef && Visee != Chef) { Visee = Chef; for (int32 i = 0; i < 3; ++i) { AMobaHero* H = Heroes[i]; H->Stats.AD = CampType == 3 ? 420 : 140; H->OrderAttack(Chef); } }
	}
	// MobaSbires : une vague complete de chaque camp face a face sur la voie du bas, pour juger modeles et animations
	static const bool bSbires = FParse::Param(FCommandLine::Get(), TEXT("MobaSbires")); static float SbiresT = 1;
	if (bSbires && Phase == EMobaPhase::Playing && MatchTime > SbiresT)
	{
		SbiresT = MatchTime + 14; static const EMobaMinionType Ty[] = { EMobaMinionType::Super, EMobaMinionType::Melee, EMobaMinionType::Melee, EMobaMinionType::Melee, EMobaMinionType::Siege, EMobaMinionType::Caster, EMobaMinionType::Caster, EMobaMinionType::Caster };
		for (int32 T = 0; T < 2; ++T) { for (int32 i = 0; i < 8; ++i)
		{
			const float X = -(i == 0 ? 330.f : (i < 4 ? 300.f : (i == 4 ? 520.f : 660.f))), Y = i == 0 ? 190.f : (i == 4 ? 150.f : ((i - 1) % 4 - 1) * 95.f - 60.f); FVector N;
			if (Moba::ProjectToNav(this, FVector(T ? -X : X, 2420 + Y, 0), N)) { if (AMobaMinion* M = GetWorld()->SpawnActor<AMobaMinion>(N + FVector(0, 0, 60), FRotator(0, T ? 180 : 0, 0))) { M->Setup(Ty[i], (EMobaTeam)T, 1, 30, i); } }
		} }
	}
	// MobaBetes=Wolf+C_Ours... : les creatures defilent sur la voie du bas (repos, marche, course, coups, bond, mort), pour juger leurs squelettes
	static FString Betes; static const bool bBetes = FParse::Value(FCommandLine::Get(), TEXT("MobaBetes="), Betes); struct FDefile { TWeakObjectPtr<AActor> A; FVector P; float V = 380; int32 Etape = -1; }; static TArray<FDefile> Defile; static float BetesT = 0;
	if (bBetes && Phase == EMobaPhase::Playing && MatchTime > 3)
	{
		if (Defile.Num() == 0)
		{
			TArray<FString> L; Betes.ParseIntoArray(L, TEXT("+"));
			for (int32 i = 0; i < L.Num(); ++i)
			{
				FString Court; USkeletalMesh* SK = UMobaBeteAnim::Corps(L[i], Court); AActor* A = SK ? GetWorld()->SpawnActor<AActor>() : nullptr; if (!A) { UE_LOG(LogMoba, Error, TEXT("Creature absente : %s"), *L[i]); continue; }
				USkeletalMeshComponent* K = NewObject<USkeletalMeshComponent>(A); A->SetRootComponent(K); K->SetSkeletalMeshAsset(SK); K->SetAnimInstanceClass(UMobaBeteAnim::StaticClass()); K->SetCollisionEnabled(ECollisionEnabled::NoCollision); K->SetBoundsScale(1.6f); Moba::Marque(K); K->RegisterComponent();
				if (UMobaBeteAnim* B = Cast<UMobaBeteAnim>(K->GetAnimInstance())) { B->Prepare(Court); }
				FDefile D; D.A = A; D.P = FVector((i % 3 - (FMath::Min(3, L.Num()) - 1) * 0.5f) * 400.f, 2330 + (i / 3) * 250.f, 0); D.P.Z = Moba::FloorZ(this, D.P) + (L[i] == TEXT("C_Faucon") ? 120 : (L[i] == TEXT("Wisp") ? 35 : (L[i] == TEXT("C_Dame") ? 25 : 0))); Defile.Add(D);
			}
		}
		BetesT += Dt;
		for (FDefile& D : Defile)
		{
			AActor* A = D.A.Get(); if (!A) { continue; } UMobaBeteAnim* B = Cast<UMobaBeteAnim>(CastChecked<USkeletalMeshComponent>(A->GetRootComponent())->GetAnimInstance()); if (!B) { continue; }
			// 0-1 naissance ou repos, 1-3 marche, 3-4 course, 4-5 et 5-6 coups, 6-6,6 bond, 8 mort
			const float T = BetesT; float X = -90; if (T > 1 && T < 3) { X = -90 + 90 * (T - 1); } else if (T >= 3 && T < 4) { X = 90 - 380 * (T - 3) + 0; } else if (T >= 4) { X = -290; }
			A->SetActorLocationAndRotation(D.P + FVector(X + (T >= 4 ? 200 : 0), 0, 0), FRotator(0, T >= 3 && T < 4 ? 180 : 0, 0));
			const int32 E = T < 1 ? 0 : (T < 4 ? 1 : (T < 5 ? 2 : (T < 6 ? 3 : (T < 8 ? 4 : 5)))); if (E == D.Etape) { continue; } D.Etape = E;
			switch (E) { case 0: B->Geste(EGeste::Appel, 0, 0, 0); break; case 2: B->Coup(0.9f, 0.32f, 0); break; case 3: B->Coup(0.9f, 0.32f, 1); break; case 4: B->Geste(EGeste::Bond); break; case 5: B->Geste(EGeste::Mort); break; default: break; }
		}
	}
	// MobaCam=inclinaison/distance/hauteur : vue rapprochee, sans interface, pour juger un modele
	static FString AutoCam; static const bool bCam = FParse::Value(FCommandLine::Get(), TEXT("MobaCam="), AutoCam);
	if (bCam && Phase == EMobaPhase::Playing)
	{
		// MobaCam=a/b/c+d/e/f... : une vue par capture, la derniere sert pour les suivantes
		TArray<FString> Vues, V; AutoCam.ParseIntoArray(Vues, TEXT("+")); if (Vues.Num()) { Vues[FMath::Min(ShotIdx, Vues.Num() - 1)].ParseIntoArray(V, TEXT("/")); }
		if (APlayerController* PC = GetWorld()->GetFirstPlayerController())
		{
			if (AMobaCameraPawn* C = Cast<AMobaCameraPawn>(PC->GetPawn()); C && V.Num() == 3) { C->SetView(FCString::Atof(*V[0]), FCString::Atof(*V[1]), FCString::Atof(*V[2]), true); }
			if (PC->GetHUD()) { PC->GetHUD()->bShowHUD = false; }
		}
	}
	if (!AutoUI.IsEmpty())
	{
		TArray<FString> U; AutoUI.ParseIntoArray(U, TEXT("+"));
		if (AMobaPlayerController* PC = Cast<AMobaPlayerController>(GetWorld()->GetFirstPlayerController()))
		{
			const FString Now = U.IsValidIndex(ShotIdx) ? U[ShotIdx] : TEXT("none");
			if (ShotIdx != AutoUIIdx)
			{
				AutoUIIdx = ShotIdx; if (Survie && PlayerHero && Now == TEXT("shop") && Survie->Etals.Num()) { PlayerHero->Gold = 900; PlayerHero->bBot = false; PlayerHero->SetActorLocation(Survie->Etals[0].P + FVector(220, 60, 110)); PlayerHero->OrderStop(); }      // essais : devant un marchand
				PC->bShopOpen = Now.StartsWith(TEXT("shop")); PC->bForceScore = Now == TEXT("score"); PC->bForceStats = Now == TEXT("stats");
				if (AMobaHUD* H = Cast<AMobaHUD>(PC->GetHUD())) { H->Auto(Now); }
				if (Phase == EMobaPhase::Playing && (Now == TEXT("win") || Now == TEXT("lose"))) // ecran de fin, pour les tests
				{
					const EMobaTeam Lost = Now == TEXT("win") ? EMobaTeam::Red : EMobaTeam::Blue; if (Survie) { EndMatch(Moba::Enemy(Lost), PlayerHero->GetActorLocation()); }
					for (AMobaUnit* Unit : Units) { const AMobaStructure* B = Cast<AMobaStructure>(Unit); if (B && B->Kind == EMobaKind::Nexus && B->Team == Lost) { EndMatch(Moba::Enemy(Lost), B->GetActorLocation()); break; } }
				}
				if (Phase != EMobaPhase::Select) { PC->SetGamePaused(Now == TEXT("pause") || Now.StartsWith(TEXT("settings"))); }
			}
		}
	}
	if (Phase == EMobaPhase::Ended && AutoEnd > 0)
	{
		EndT += FApp::GetDeltaTime();
		if (EndT > 3 && EndT < 90) { EndT = 100; FString OutDir = FPaths::ProjectSavedDir(); FParse::Value(FCommandLine::Get(), TEXT("MobaOut="), OutDir); const FString Cmd1 = FCommandLine::Get(); const bool bChain = Cmd1.Contains(TEXT("MobaEndAt=")) || Cmd1.Contains(TEXT("MobaMort=")); FScreenshotRequest::RequestScreenshot(OutDir / (bChain ? (Winner == EMobaTeam::Blue ? TEXT("Shots/fin_victoire.png") : TEXT("Shots/fin_defaite.png")) : TEXT("Shots/shot_end.png")), true, false); if (!bChain) { AutoEnd = FMath::Min(AutoEnd, ShotClock + 2.f); } }
	}
	if (ShotIdx < AutoShots.Num() && ShotClock > AutoShots[ShotIdx])
	{
		static const bool bMem = FParse::Param(FCommandLine::Get(), TEXT("MobaMem")); if (bMem && ShotIdx == 0 && GEngine) { for (const TCHAR* K : { TEXT("ListTextures NonVT"), TEXT("rhi.DumpResourceMemory 60"), TEXT("rhi.DumpMemory") }) { GEngine->Exec(GetWorld(), K); } }
		FString OutDir = FPaths::ProjectSavedDir(); FParse::Value(FCommandLine::Get(), TEXT("MobaOut="), OutDir);
		FScreenshotRequest::RequestScreenshot(OutDir / (PassePhotos ? FString::Printf(TEXT("Shots/shot%d_%02d.png"), PassePhotos + 1, ShotIdx) : FString::Printf(TEXT("Shots/shot_%02d.png"), ShotIdx)), true, false);
		++ShotIdx;
	}
	if (AutoEnd > 0)
	{
		AutoLogT -= FApp::GetDeltaTime();
		if (AutoLogT <= 0 && Phase != EMobaPhase::Select)
		{
			AutoLogT = 5;
			FString S = FString::Printf(TEXT("t=%.0f boss=%.0f appel=%.0f/%.0f unites=%d kills=%d-%d tours=%d-%d fps=%.0f |"), MatchTime, LivingBoss() ? LivingBoss()->HP : 0.f, BossCallT[0], BossCallT[1], Units.Num(), TeamKills[0], TeamKills[1], TeamTowers[0], TeamTowers[1], 1.f / FMath::Max(0.0001f, (float)FApp::GetDeltaTime()));
			for (const AMobaHero* H : Heroes) { S += FString::Printf(TEXT(" %s%s N%d %d/%d/%d cs%d or%d pv%d (%.0f,%.0f) |"), H->Team == EMobaTeam::Blue ? TEXT("B:") : TEXT("R:"), *H->DisplayName, H->Level, H->Kills, H->Deaths, H->Assists, H->CS, (int32)H->Gold, (int32)H->HP, H->GetActorLocation().X, H->GetActorLocation().Y); }
			UE_LOG(LogMoba, Display, TEXT("%s"), *S);
			if (Phase == EMobaPhase::Ended && FParse::Param(FCommandLine::Get(), TEXT("nullrhi"))) { AutoEnd = FMath::Min(AutoEnd, ShotClock); }
			// Essais : on tente de traverser le gouffre a pied, en ligne droite, sur toute sa longueur.
			static bool bGouffre = false;
			if (!bGouffre && MatchTime > 3 && Moba::CarteIci() == 0)
			{
				bGouffre = true; int32 Essais = 0, Hors = 0; FString Ouverts;
				for (int32 Sg = -1; Sg <= 1; Sg += 2) { for (int32 Y = -2300; Y <= 2300; Y += 25)
				{
					FVector A, B, Hit; const bool bA = Moba::ProjectToNav(this, FVector(Sg * 5000.f, Y, 150), A), bB = Moba::ProjectToNav(this, FVector(Sg * (FMath::Abs(Y) > 1500 ? 4000.f : 3150.f), Y, 100), B);
					if (!bA || !bB || FMath::Abs(A.Y - Y) > 60 || FMath::Abs(B.Y - Y) > 60) { ++Hors; continue; }
					++Essais; if (!UNavigationSystemV1::NavigationRaycast(this, A, B, Hit)) { Ouverts += FString::Printf(TEXT(" (%d,%d)"), Sg, Y); }
				} }
				UE_LOG(LogMoba, Display, TEXT("GOUFFRE : %d essais, %d hors du sol, passages ouverts :%s"), Essais, Hors, Ouverts.IsEmpty() ? TEXT(" aucun") : *Ouverts);
			}
			// Essais : un sbire sans cible qui n'a pas bouge en cinq secondes est bloque par le decor.
			static TMap<TWeakObjectPtr<AMobaUnit>, FVector> Avant; TMap<TWeakObjectPtr<AMobaUnit>, FVector> Ici; static float AvantT = 0; const bool bPlein = MatchTime - AvantT > 4.f;
			for (AMobaUnit* U : Units)
			{
				if (!IsValid(U) || U->bDead || U->Kind != EMobaKind::Minion) { continue; }
				const FVector P = U->GetActorLocation(); const FVector* Q = Avant.Find(U);
				if (bPlein && Q && FVector::Dist2D(*Q, P) < 25 && !U->OrderTarget.IsValid() && !U->EngagedTarget.IsValid()) { UE_LOG(LogMoba, Display, TEXT("BLOQUE : sbire %s en (%.0f,%.0f) a t=%.0f"), U->Team == EMobaTeam::Blue ? TEXT("bleu") : TEXT("rouge"), P.X, P.Y, MatchTime); }
				Ici.Add(U, P);
			}
			Avant = MoveTemp(Ici); AvantT = MatchTime;
		}
		if (ShotClock > AutoEnd) { FPlatformMisc::RequestExit(false); AutoEnd = 0; }
	}
}
