#include "MobaMods.h"
#include "MobaArena.h"
#include "MobaCartes.h"
#include "MobaDomination.h"
#include "MobaCreatures.h"
#include "MobaGameMode.h"
#include "MobaMiroir.h"
#include "MobaWorld.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "Components/HierarchicalInstancedStaticMeshComponent.h"
#include "Engine/DirectionalLight.h"
#include "Engine/ExponentialHeightFog.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/Texture2D.h"
#include "EngineUtils.h"
#include "HAL/FileManager.h"
#include "IImageWrapper.h"
#include "IImageWrapperModule.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "MeshDescription.h"
#include "Misc/App.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Modules/ModuleManager.h"
#include "ProceduralMeshComponent.h"
#include "NavigationSystem.h"
#include "StaticMeshAttributes.h"

namespace
{
	/** Ce qu'une couleur du plan veut dire. */
	enum ECase : uint8 { Mur, Voie, Base, Jungle, Herbe, Eau, Vide };
	struct FLegende { FColor C; ECase Q; };
	const FLegende Legende[] = { { FColor(0, 0, 0), Mur }, { FColor(255, 255, 255), Voie }, { FColor(128, 128, 128), Base }, { FColor(128, 96, 64), Jungle }, { FColor(0, 160, 0), Herbe }, { FColor(0, 96, 255), Eau }, { FColor(255, 0, 255), Vide } };

	bool Pixels(const FString& F, int32 Max, TArray64<uint8>& B, int32& X, int32& Y)
	{
		TArray<uint8> O; if (IFileManager::Get().FileSize(*F) > (8ll << 20) || !FFileHelper::LoadFileToArray(O, *F, FILEREAD_Silent) || O.Num() < 33 || O[0] != 0x89 || O[1] != 'P') { return false; } auto E = [&O](int32 i) { return ((uint32)O[i] << 24) | ((uint32)O[i + 1] << 16) | ((uint32)O[i + 2] << 8) | O[i + 3]; };
		if (E(16) < 8 || E(20) < 8 || E(16) > (uint32)Max || E(20) > (uint32)Max) { return false; } const TSharedPtr<IImageWrapper> W = FModuleManager::LoadModuleChecked<IImageWrapperModule>(TEXT("ImageWrapper")).CreateImageWrapper(EImageFormat::PNG);
		if (!W.IsValid() || !W->SetCompressed(O.GetData(), O.Num()) || !W->GetRaw(ERGBFormat::BGRA, 8, B)) { return false; } X = W->GetWidth(); Y = W->GetHeight(); return B.Num() == (int64)X * Y * 4;
	}

	/** Le plan, ramene a des cases de 25 cm : le haut de l'image est au nord (Y negatif), comme sur la mini-carte. */
	struct FGrille
	{
		static constexpr float Pas = 25; int32 N = 0; float Cote = 0; TArray<uint8> Q; TArray<float> Haut, DMur, DPas; bool bBon = false;
		FGrille(const FMobaPlanMod& P)
		{
			Cote = P.Cote; N = FMath::RoundToInt(Cote / Pas); TArray64<uint8> B; int32 X = 0, Y = 0; if (!Pixels(P.Dossier / P.Plan, 4096, B, X, Y)) { return; } Q.SetNumUninitialized(N * N);
			for (int32 y = 0; y < N; ++y) { for (int32 x = 0; x < N; ++x) { const int64 k = ((int64)(((y + 0.5) / N) * Y) * X + (int64)(((x + 0.5) / N) * X)) * 4; int32 Mieux = MAX_int32; uint8 V = Mur; for (const FLegende& L : Legende) { const int32 D = FMath::Square(L.C.B - B[k]) + FMath::Square(L.C.G - B[k + 1]) + FMath::Square(L.C.R - B[k + 2]); if (D < Mieux) { Mieux = D; V = L.Q; } } if (x < 4 || y < 4 || x >= N - 4 || y >= N - 4) { V = V == Vide ? Vide : Mur; } Q[y * N + x] = V; } }
			Haut.Init(0, N * N); if (!P.Hauteurs.IsEmpty() && Pixels(P.Dossier / P.Hauteurs, 4096, B, X, Y)) { for (int32 y = 0; y < N; ++y) { for (int32 x = 0; x < N; ++x) { Haut[y * N + x] = B[((int64)(((y + 0.5) / N) * Y) * X + (int64)(((x + 0.5) / N) * X)) * 4 + 1] / 255.f * P.HautMax; } } Flou(Haut, 3); }
			Distance(DPas, [this](int32 i) { return Passe(Q[i]); }); Distance(DMur, [this](int32 i) { return !Passe(Q[i]); }); bBon = true;
		}
		static bool Passe(uint8 V) { return V != Mur && V != Vide; }
		/** Distance (en cm) a la case la plus proche qui repond oui. */
		void Distance(TArray<float>& D, TFunctionRef<bool(int32)> F) const
		{
			D.SetNumUninitialized(N * N); for (int32 i = 0; i < N * N; ++i) { D[i] = F(i) ? 0 : 1e6f; } const float A = Pas, B = Pas * 1.4142f;
			for (int32 y = 0; y < N; ++y) { for (int32 x = 0; x < N; ++x) { float& V = D[y * N + x]; if (x) { V = FMath::Min(V, D[y * N + x - 1] + A); } if (y) { V = FMath::Min(V, D[(y - 1) * N + x] + A); if (x) { V = FMath::Min(V, D[(y - 1) * N + x - 1] + B); } if (x < N - 1) { V = FMath::Min(V, D[(y - 1) * N + x + 1] + B); } } } }
			for (int32 y = N - 1; y >= 0; --y) { for (int32 x = N - 1; x >= 0; --x) { float& V = D[y * N + x]; if (x < N - 1) { V = FMath::Min(V, D[y * N + x + 1] + A); } if (y < N - 1) { V = FMath::Min(V, D[(y + 1) * N + x] + A); if (x) { V = FMath::Min(V, D[(y + 1) * N + x - 1] + B); } if (x < N - 1) { V = FMath::Min(V, D[(y + 1) * N + x + 1] + B); } } } }
		}
		void Flou(TArray<float>& A, int32 R) const
		{
			TArray<float> T; T.SetNumUninitialized(A.Num()); for (int32 k = 0; k < 2; ++k)
			{
				for (int32 y = 0; y < N; ++y) { float S = 0; for (int32 x = -R; x <= R; ++x) { S += A[y * N + FMath::Clamp(x, 0, N - 1)]; } for (int32 x = 0; x < N; ++x) { T[y * N + x] = S / (2 * R + 1); S += A[y * N + FMath::Min(x + R + 1, N - 1)] - A[y * N + FMath::Max(x - R, 0)]; } }
				for (int32 x = 0; x < N; ++x) { float S = 0; for (int32 y = -R; y <= R; ++y) { S += T[FMath::Clamp(y, 0, N - 1) * N + x]; } for (int32 y = 0; y < N; ++y) { A[y * N + x] = S / (2 * R + 1); S += T[FMath::Min(y + R + 1, N - 1) * N + x] - T[FMath::Max(y - R, 0) * N + x]; } }
			}
		}
		int32 I(float X, float Y) const { return FMath::Clamp(FMath::FloorToInt((Y + Cote / 2) / Pas), 0, N - 1) * N + FMath::Clamp(FMath::FloorToInt((X + Cote / 2) / Pas), 0, N - 1); }
		static float Lisse(float A, float B, float X) { const float T = FMath::Clamp((X - A) / (B - A), 0.f, 1.f); return T * T * (3 - 2 * T); }
		static float Bruit(float X, float Y) { return FMath::PerlinNoise2D(FVector2D(X, Y)) * 0.6f + FMath::PerlinNoise2D(FVector2D(X * 2.3 + 7, Y * 2.3 + 3)) * 0.4f; }
		/** Hauteur ou l'on marche. */
		float Sol(int32 i) const { return Haut[i] + (Q[i] == Eau ? -52.f * Lisse(0, 130, DBord(i)) : 0); }
		float DBord(int32 i) const { return DEau.Num() ? DEau[i] : 200; }
		TArray<float> DEau; void Rives() { Distance(DEau, [this](int32 i) { return Q[i] != Eau && Passe(Q[i]); }); }
		/** Hauteur montree : les murs montent en talus irregulier, les trous plongent. */
		float Relief(int32 x, int32 y) const
		{
			const int32 i = y * N + x; const float H = Sol(i); if (Passe(Q[i])) { return H; } const float D = DPas[i], X = x * Pas, Y = y * Pas; if (Q[i] == Vide) { return H - 900 * Lisse(0, 260, D); }
			return H + (165 + 95 * Bruit(X / 420, Y / 420) + 70 * Bruit(X / 130, Y / 130)) * Lisse(-10, 130 + 60 * Bruit(X / 300 + 9, Y / 300), D) + 60 * Lisse(200, 900, D);
		}
	};

	UTexture2D* Peint(int32 X, int32 Y, const TArray<FColor>& C, bool bCouleur)
	{
		UTexture2D* T = UTexture2D::CreateTransient(X, Y, PF_B8G8R8A8); if (!T) { return nullptr; } T->SRGB = bCouleur; T->NeverStream = true; T->Filter = TF_Bilinear; T->AddressX = T->AddressY = TA_Clamp; void* D = T->GetPlatformData()->Mips[0].BulkData.Lock(LOCK_READ_WRITE); FMemory::Memcpy(D, C.GetData(), C.Num() * 4); T->GetPlatformData()->Mips[0].BulkData.Unlock(); T->UpdateResource(); return T;
	}
	uint8 Oct(float V) { return (uint8)FMath::Clamp(FMath::RoundToInt(V * 255), 0, 255); }

	/** Actrice posee avec ses reglages avant de se construire. */
	template<class T> T* Place(UWorld* W, const FVector& P, float Cap, TFunctionRef<void(T*)> F, float K = 1)
	{
		const FTransform Tr(FRotator(0, Cap, 0), P, FVector(K)); T* A = W->SpawnActorDeferred<T>(T::StaticClass(), Tr, nullptr, nullptr, ESpawnActorCollisionHandlingMethod::AlwaysSpawn); if (A) { F(A); A->FinishSpawning(Tr); } return A;
	}

	/** Decor d'un theme : au bord des murs, puis au coeur des massifs. */
	struct FTheme { TArray<const TCHAR*> Bord, Coeur, Pied; float Neige, Herbe; };
	const FTheme& Decor(const FString& N)
	{
		static const FTheme F = { { TEXT("SM_RockA"), TEXT("SM_RockB"), TEXT("SM_RockC"), TEXT("SM_Talus0"), TEXT("SM_Talus1") }, { TEXT("SM_TreeT0"), TEXT("SM_TreeT1"), TEXT("SM_TreeT2"), TEXT("SM_TreeT3"), TEXT("SM_TreeN0"), TEXT("SM_TreeN1") }, { TEXT("SM_Fern"), TEXT("SM_Tuft0"), TEXT("SM_Tuft1"), TEXT("SM_Mushroom") }, 0, 1 };
		static const FTheme Ne = { { TEXT("SM_K_RocheG0"), TEXT("SM_K_RocheG1"), TEXT("SM_K_Congere0"), TEXT("SM_K_Congere1") }, { TEXT("SM_K_Sapin0"), TEXT("SM_K_Sapin1"), TEXT("SM_K_Sapin2") }, { TEXT("SM_K_Glacon0"), TEXT("SM_K_Galet0"), TEXT("SM_K_Congere2") }, 1, 0 };
		static const FTheme De = { { TEXT("SM_K_Falaise0"), TEXT("SM_K_Falaise1"), TEXT("SM_K_Falaise2"), TEXT("SM_RockB") }, { TEXT("SM_TreeDead"), TEXT("SM_K_Falaise1"), TEXT("SM_RockC") }, { TEXT("SM_Gravats0"), TEXT("SM_Gravats1"), TEXT("SM_K_Galet1") }, 0, 0.12f };
		static const FTheme Ru = { { TEXT("SM_RockA"), TEXT("SM_MurB0"), TEXT("SM_MurB1"), TEXT("SM_RockB"), TEXT("SM_K_Colonne1") }, { TEXT("SM_TreeN2"), TEXT("SM_TreeN3"), TEXT("SM_TreeDead"), TEXT("SM_Ruin"), TEXT("SM_K_Colonne0") }, { TEXT("SM_Gravats0"), TEXT("SM_Gravats2"), TEXT("SM_Tuft0") }, 0, 0.55f };
		return N == TEXT("neige") ? Ne : (N == TEXT("desert") ? De : (N == TEXT("ruines") ? Ru : F));
	}
}

/** Mini-carte dessinee d'apres le plan, aux couleurs des autres. */
UTexture2D* MobaMods::Mini(const FMobaPlanMod& P)
{
	const FGrille G(P); if (!G.bBon) { return nullptr; } constexpr int32 T = 768; TArray<FColor> C; C.SetNumUninitialized(T * T); const FTheme& Th = Decor(P.Theme); FRandomStream R(7);
	static const FLinearColor Co[] = { FLinearColor(0.020f, 0.030f, 0.030f), FLinearColor(0.20f, 0.17f, 0.13f), FLinearColor(0.14f, 0.145f, 0.17f), FLinearColor(0.075f, 0.088f, 0.070f), FLinearColor(0.035f, 0.12f, 0.055f), FLinearColor(0.03f, 0.13f, 0.17f), FLinearColor(0.006f, 0.008f, 0.014f) };
	for (int32 y = 0; y < T; ++y) { for (int32 x = 0; x < T; ++x) { const int32 a = FMath::Min(G.N - 1, x * G.N / T), b = FMath::Min(G.N - 1, y * G.N / T), i = b * G.N + a; FLinearColor V = Co[G.Q[i]]; if (Th.Neige > 0 && G.Q[i] != Eau && G.Q[i] != Vide) { V = FLinearColor::LerpUsingHSV(V, FLinearColor(0.30f, 0.35f, 0.44f), G.Q[i] == Mur ? 0.25f : 0.55f); } const float H = G.Relief(a, b) - G.Relief(FMath::Max(0, a - 2), FMath::Max(0, b - 2)); V *= FMath::Clamp(1 + H * 0.006f, 0.55f, 1.7f) * (0.92f + 0.16f * FGrille::Bruit(x / 9.f, y / 9.f)); if (FGrille::Passe(G.Q[i])) { V *= FMath::Lerp(0.62f, 1.f, FGrille::Lisse(0, 90, G.DMur[i])); } V.A = 1; C[y * T + x] = V.ToFColor(true); } }
	return Peint(T, T, C, true);
}

void MobaMods::Batit(AMobaGameMode* Jeu)
{
	const FMobaCarte& Ca = Moba::Carte(); if (!Ca.Plan.IsValid()) { return; } FMobaPlanMod& P = *Ca.Plan; UWorld* W = Jeu->GetWorld(); const double T0 = FPlatformTime::Seconds(); FGrille G(P); if (!G.bBon) { UE_LOG(LogMoba, Error, TEXT("MODS : le plan de cette carte est illisible")); return; }
	G.Rives(); const int32 N = G.N; const float De = -P.Cote / 2, Pas = FGrille::Pas; const FTheme& Th = Decor(P.Theme); FRandomStream R(GetTypeHash(P.Plan) ^ 1234); auto Sol = [&](const FVector2D& O) { return G.Sol(G.I(O.X, O.Y)); };

	// Le sol ou l'on marche : invisible, et lui seul porte les pas et les chemins
	AActor* A = W->SpawnActor<AActor>(); USceneComponent* Ra = NewObject<USceneComponent>(A, TEXT("Racine")); A->SetRootComponent(Ra); Ra->SetMobility(EComponentMobility::Movable); Ra->RegisterComponent();
	{
		constexpr int32 E = 2; const int32 M = N / E; TArray<FVector> V, Nr; TArray<int32> Tr; TArray<int32> Ix; Ix.Init(-1, (M + 1) * (M + 1)); TArray<FVector2D> Uv; TArray<FLinearColor> Cl; TArray<FProcMeshTangent> Ta;
		auto S = [&](int32 x, int32 y) { int32& k = Ix[y * (M + 1) + x]; if (k < 0) { const int32 a = FMath::Min(x * E, N - 1), b = FMath::Min(y * E, N - 1); k = V.Add(FVector(De + x * E * Pas, De + y * E * Pas, G.Sol(b * N + a))); Nr.Add(FVector::UpVector); } return k; };
		for (int32 y = 0; y < M; ++y) { for (int32 x = 0; x < M; ++x) { if (!FGrille::Passe(G.Q[(y * E + E / 2) * N + x * E + E / 2])) { continue; } const int32 a = S(x, y), b = S(x + 1, y), c = S(x, y + 1), d = S(x + 1, y + 1); Tr.Append({ a, c, b, b, c, d }); } }
		UProceduralMeshComponent* C = NewObject<UProceduralMeshComponent>(A, TEXT("Marche")); C->SetupAttachment(Ra); C->bUseComplexAsSimpleCollision = true; C->bUseAsyncCooking = false; C->SetCollisionProfileName(TEXT("BlockAll")); C->SetCanEverAffectNavigation(true); C->SetVisibility(false); C->SetHiddenInGame(true); C->CreateMeshSection_LinearColor(0, V, Tr, Nr, Uv, Cl, Ta, true); C->RegisterComponent(); FNavigationSystem::UpdateComponentData(*C);      // la forme d'abord : enregistre vide, le sol resterait inconnu des chemins
	}
	// Ce qui arrete la vue
	P.MW = P.MH = FMath::RoundToInt(P.Cote / 50); P.Murs.SetNumZeroed(P.MW * P.MH); for (int32 y = 0; y < P.MH; ++y) { for (int32 x = 0; x < P.MW; ++x) { P.Murs[y * P.MW + x] = G.Q[FMath::Min(y * 2 + 1, N - 1) * N + FMath::Min(x * 2 + 1, N - 1)] == Mur ? 1 : 0; } }

	// Buissons : chaque tache verte devient un rectangle arrondi qui la suit au mieux
	struct FHerbe { FVector2D O; float Ex, Ey, An; int32 No; }; TArray<FHerbe> Hs; { TArray<uint8> Vu; Vu.SetNumZeroed(N * N); for (int32 i = 0; i < N * N && Hs.Num() < 60; ++i)
	{
		if (Vu[i] || G.Q[i] != Herbe) { continue; } TArray<int32> F = { i }; Vu[i] = 1; for (int32 k = 0; k < F.Num(); ++k) { const int32 x = F[k] % N, y = F[k] / N; for (const FIntPoint& D : { FIntPoint(1, 0), FIntPoint(-1, 0), FIntPoint(0, 1), FIntPoint(0, -1) }) { const int32 a = x + D.X, b = y + D.Y, j = b * N + a; if (a >= 0 && b >= 0 && a < N && b < N && !Vu[j] && G.Q[j] == Herbe) { Vu[j] = 1; F.Add(j); } } } if (F.Num() < 12) { continue; }
		FVector2D Mo(0, 0); for (int32 j : F) { Mo += FVector2D(j % N, j / N); } Mo /= F.Num(); double Xx = 0, Yy = 0, Xy = 0; for (int32 j : F) { const FVector2D D = FVector2D(j % N, j / N) - Mo; Xx += D.X * D.X; Yy += D.Y * D.Y; Xy += D.X * D.Y; } const double An = 0.5 * FMath::Atan2(2 * Xy, Xx - Yy); double Mu = 0, Mv = 0; for (int32 j : F) { const FVector2D D = (FVector2D(j % N, j / N) - Mo).GetRotated(-FMath::RadiansToDegrees(An)); Mu += D.X * D.X; Mv += D.Y * D.Y; }
		FHerbe H; H.O = FVector2D(De, De) + (Mo + FVector2D(0.5, 0.5)) * Pas; H.Ex = FMath::Max(60.0, FMath::Sqrt(3 * Mu / F.Num()) * Pas); H.Ey = FMath::Max(60.0, FMath::Sqrt(3 * Mv / F.Num()) * Pas); H.An = FMath::RadiansToDegrees(An); H.No = Hs.Num() % 36; Hs.Add(H);
	} }
	for (const FHerbe& H : Hs) { Place<AMobaBrush>(W, FVector(H.O.X, H.O.Y, Sol(H.O)), H.An, [&](AMobaBrush* B) { B->Extent = FVector2D(H.Ex, H.Ey); B->Numero = H.No; }); }

	// Voies, batiments, camps
	for (int32 i = 0; i < P.Voies.Num(); ++i) { Place<AMobaLane>(W, FVector::ZeroVector, 0, [&](AMobaLane* L) { L->LaneId = i; L->Points.Reset(); for (const FVector2D& Q : P.Voies[i]) { L->Points.Add(FVector(Q.X, Q.Y, Sol(Q))); } }); }
	int32 Rang = 0;
	for (const FMobaPlanMod::FPiece& X : P.Pieces)
	{
		const FVector O(X.Ou.X, X.Ou.Y, Sol(X.Ou) + X.Haut); const EMobaTeam Eq = X.Camp == 0 ? EMobaTeam::Blue : (X.Camp == 1 ? EMobaTeam::Red : EMobaTeam::Neutral);
		if (X.Quoi == TEXT("fontaines")) { Place<AMobaFountain>(W, O, X.Angle, [&](AMobaFountain* F) { F->Team = Eq; }); }
		else if (X.Quoi == TEXT("boutiques")) { Place<AMobaShop>(W, O, X.Angle, [&](AMobaShop* F) { F->Team = Eq; }); }
		else if (X.Quoi == TEXT("nexus") || X.Quoi == TEXT("tours") || X.Quoi == TEXT("inhibiteurs")) { const EMobaKind K = X.Quoi == TEXT("nexus") ? EMobaKind::Nexus : (X.Quoi == TEXT("tours") ? EMobaKind::Turret : EMobaKind::Inhibitor); Place<AMobaStructure>(W, O, X.Angle, [&](AMobaStructure* F) { F->StructureKind = K; F->StructureTeam = Eq; F->Lane = K == EMobaKind::Nexus || (K == EMobaKind::Turret && X.Rang >= 3) ? -1 : X.Voie; F->Tier = FMath::Max(1, X.Rang); }); }
		else if (X.Quoi == TEXT("autels")) { Place<AMobaAltar>(W, O, X.Angle, [&](AMobaAltar* F) { F->Side = X.Ou.X < 0 ? TEXT("de l'ouest") : TEXT("de l'est"); }); }
		else if (X.Quoi == TEXT("sources")) { Place<AMobaRelic>(W, O, X.Angle, [](AMobaRelic*) {}); }
		else if (X.Quoi == TEXT("points")) { const int32 k = Rang++; Place<AMobaPoint>(W, O, X.Angle, [&](AMobaPoint* F) { static const TCHAR* Ns[] = { TEXT("la première tour"), TEXT("la deuxième tour"), TEXT("la troisième tour"), TEXT("la quatrième tour"), TEXT("la cinquième tour") }; F->Rang = k; F->Nom = Ns[k % 5]; F->Depart = Eq; }); }
		else if (!Moba::Serveur())
		{
			const FString M = X.Quoi.StartsWith(TEXT("SM_")) ? X.Quoi : TEXT("SM_") + X.Quoi; FString Mal; UStaticMesh* S = nullptr; if (X.Quoi.EndsWith(TEXT(".obj")) && !X.Quoi.Contains(TEXT("..")) && !X.Quoi.Contains(TEXT(":"))) { static TMap<FString, TWeakObjectPtr<UStaticMesh>> Deja; const FString F = P.Dossier / X.Quoi; S = Deja.FindRef(F).Get(); if (!S) { S = LitObj(F, Mal); Deja.Add(F, S); } } else { S = Moba::Mesh(M); }
			if (!S) { UE_LOG(LogMoba, Warning, TEXT("MODS : décor « %s » inconnu %s"), *X.Quoi, *Mal); continue; } if (AStaticMeshActor* D = W->SpawnActor<AStaticMeshActor>(O, FRotator(0, X.Angle, 0))) { UStaticMeshComponent* C = D->GetStaticMeshComponent(); C->SetMobility(EComponentMobility::Movable); C->SetStaticMesh(S); C->SetCollisionEnabled(ECollisionEnabled::NoCollision); C->SetCanEverAffectNavigation(false); D->SetActorScale3D(FVector(X.Echelle)); }
		}
	}
	auto Camp = [&](const FMobaCampMod& X) { const int32 T = TypeMonstre(X.Monstre); if (T < 0) { UE_LOG(LogMoba, Warning, TEXT("MODS : monstre « %s » inconnu"), *X.Monstre); return; } Place<AMobaCamp>(W, FVector(X.Ou.X, X.Ou.Y, Sol(X.Ou)), X.Angle, [&](AMobaCamp* C) { C->Type = (EMobaMonsterType)T; C->Helpers = X.Petits; C->FirstSpawn = X.Premier; C->RespawnTime = X.Retour; if (const FMobaMonstreMod* M = Monstre(T)) { C->Crest = M->Embleme; } }); }; for (const FMobaCampMod& X : P.Camps) { Camp(X); }
	if (Moba::Serveur() || !FApp::CanEverRender()) { UE_LOG(LogMoba, Display, TEXT("MODS : carte bâtie en %.1f s, %d buissons, %d pièces"), FPlatformTime::Seconds() - T0, Hs.Num(), P.Pieces.Num()); return; }

	// Le relief montre : une case de 50 cm, decoupe en dalles pour que la camera n'en dessine qu'une partie
	UMaterialInstanceDynamic* Mat = nullptr;
	{
		const int32 S = FMath::Min(N, 1024); TArray<FColor> C1, C2; C1.SetNumUninitialized(S * S); C2.SetNumUninitialized(S * S); TArray<float> Dal, Ter, Ba, Ju, Ea, Bo; for (TArray<float>* X : { &Dal, &Ter, &Ba, &Ju, &Ea, &Bo }) { X->SetNumZeroed(N * N); }
		for (int32 i = 0; i < N * N; ++i) { const uint8 Q = G.Q[i]; Dal[i] = Q == Voie || Q == Base ? 1 : (Q == Jungle ? 0.30f : 0); Ter[i] = Q == Jungle ? 0.85f : (Q == Eau ? 0.8f : (Q == Herbe ? 0.5f : 0)); Ba[i] = Q == Base; Ju[i] = Q == Jungle || Q == Eau || (Q == Herbe && G.DMur[i] < 400) || Q == Mur ? 1 : 0; Ea[i] = Q == Eau; Bo[i] = Q == Mur; } G.Flou(Dal, 2); G.Flou(Ter, 2); G.Flou(Ba, 3); G.Flou(Ju, 6); G.Flou(Ea, 4); G.Flou(Bo, 3);
		for (int32 y = 0; y < S; ++y) { for (int32 x = 0; x < S; ++x) { const int32 i = (y * N / S) * N + x * N / S; const float Pied = FGrille::Lisse(170, 0, G.DMur[i]) * (FGrille::Passe(G.Q[i]) ? 1 : 0.6f), X = x * P.Cote / S, Y = y * P.Cote / S; const float Usure = FGrille::Lisse(-0.1f, 0.5f, FGrille::Bruit(X / 260, Y / 260)); C1[y * S + x] = FColor(Oct(FMath::Max(Ter[i], Pied * 0.55f) + Usure * Dal[i] * 0.35f), Oct(Dal[i] * (1 - Pied * 0.35f)), Oct(Pied), Oct(FMath::Lerp(1.f, 0.55f, Pied * 0.8f))); C2[y * S + x] = FColor(Oct(Ba[i]), Oct(Ju[i]), Oct(Ea[i] * 1.6f), Oct(Bo[i])); } }
		if (UMaterialInterface* Mo = Moba::Material(TEXT("M_SolMod"))) { Mat = UMaterialInstanceDynamic::Create(Mo, A); Mat->SetTextureParameterValue(TEXT("Sol"), Peint(S, S, C1, false)); Mat->SetTextureParameterValue(TEXT("Zone"), Peint(S, S, C2, false)); Mat->SetVectorParameterValue(TEXT("Coin"), FLinearColor(De, De, 0)); Mat->SetVectorParameterValue(TEXT("Cote"), FLinearColor(P.Cote, P.Cote, 0)); Mat->SetScalarParameterValue(TEXT("Neige"), Th.Neige); Mat->SetScalarParameterValue(TEXT("Herbe"), Th.Herbe); Mat->SetVectorParameterValue(TEXT("Teinte"), P.Theme == TEXT("desert") ? FLinearColor(1.5f, 1.12f, 0.78f) : FLinearColor::White); }
		constexpr int32 E = 2; const int32 M = N / E, L = 48; TArray<float> Hh; Hh.SetNumUninitialized((M + 1) * (M + 1)); for (int32 y = 0; y <= M; ++y) { for (int32 x = 0; x <= M; ++x) { Hh[y * (M + 1) + x] = G.Relief(FMath::Min(x * E, N - 1), FMath::Min(y * E, N - 1)); } } auto Hp = [&](int32 x, int32 y) { return Hh[FMath::Clamp(y, 0, M) * (M + 1) + FMath::Clamp(x, 0, M)]; };
		for (int32 dy = 0; dy < M; dy += L) { for (int32 dx = 0; dx < M; dx += L)
		{
			const int32 Lx = FMath::Min(L, M - dx), Ly = FMath::Min(L, M - dy); TArray<FVector> V, Nr; TArray<int32> Tr; TArray<FVector2D> Uv; TArray<FLinearColor> Cl; TArray<FProcMeshTangent> Ta;
			for (int32 y = 0; y <= Ly; ++y) { for (int32 x = 0; x <= Lx; ++x) { const int32 a = dx + x, b = dy + y; V.Add(FVector(De + a * E * Pas, De + b * E * Pas, Hp(a, b))); Nr.Add(FVector(Hp(a - 1, b) - Hp(a + 1, b), Hp(a, b - 1) - Hp(a, b + 1), 4 * Pas).GetSafeNormal()); Uv.Add(FVector2D((float)a / M, (float)b / M)); } }
			for (int32 y = 0; y < Ly; ++y) { for (int32 x = 0; x < Lx; ++x) { const int32 a = y * (Lx + 1) + x, b = a + 1, c = a + Lx + 1, d = c + 1; if (FMath::Abs(V[a].Z - V[d].Z) < FMath::Abs(V[b].Z - V[c].Z)) { Tr.Append({ a, c, d, a, d, b }); } else { Tr.Append({ a, c, b, b, c, d }); } } }
			UProceduralMeshComponent* C = NewObject<UProceduralMeshComponent>(A); C->SetupAttachment(Ra); C->SetCollisionEnabled(ECollisionEnabled::NoCollision); C->SetCanEverAffectNavigation(false); C->RegisterComponent(); C->CreateMeshSection_LinearColor(0, V, Tr, Nr, Uv, Cl, Ta, false); if (Mat) { C->SetMaterial(0, Mat); }
		} }
	}

	// Le decor : roches au bord des murs, arbres au coeur, herbes et cailloux au pied
	TMap<FString, TArray<FTransform>> Lots; auto Met = [&](const TCHAR* M, const FVector2D& O, float Large, float Cap, float Enfonce) { UStaticMesh* S = Moba::Mesh(M); if (!S) { return; } const FVector B = S->GetBounds().BoxExtent * 2; const float K = Large > 0 ? FMath::Clamp(Large / FMath::Max(20.0, FMath::Max(B.X, B.Y)), 0.2, 4.0) : -Large; const int32 x = FMath::Clamp(FMath::FloorToInt((O.X - De) / Pas), 0, N - 1), y = FMath::Clamp(FMath::FloorToInt((O.Y - De) / Pas), 0, N - 1); Lots.FindOrAdd(M).Add(FTransform(FRotator(R.FRandRange(-4, 4), Cap, R.FRandRange(-4, 4)), FVector(O.X, O.Y, G.Relief(x, y) - Enfonce), FVector(K, K, K * R.FRandRange(0.9f, 1.15f)))); };
	TArray<FVector2D> Pris; auto Libre = [&Pris](const FVector2D& O, float D) { for (int32 i = Pris.Num() - 1, n = 0; i >= 0 && n < 6000; --i, ++n) { if (FVector2D::DistSquared(Pris[i], O) < D * D) { return false; } } Pris.Add(O); return true; };
	const int32 Essais = FMath::Min(60000, N * N / 6);
	for (int32 i = 0; i < Essais; ++i) { const FVector2D O(R.FRandRange(De, -De), R.FRandRange(De, -De)); const int32 k = G.I(O.X, O.Y); if (G.Q[k] != Mur) { continue; } const float D = G.DPas[k]; if (D > 40 && D < 110 && Libre(O, 165)) { Met(Th.Bord[R.RandHelper(Th.Bord.Num())], O, R.FRandRange(190, 330), R.FRandRange(0, 360), 35); } }
	Pris.Reset(); for (int32 i = 0; i < Essais; ++i) { const FVector2D O(R.FRandRange(De, -De), R.FRandRange(De, -De)); const int32 k = G.I(O.X, O.Y); if (G.Q[k] != Mur) { continue; } const float D = G.DPas[k]; const bool bSud = FGrille::Passe(G.Q[G.I(O.X, O.Y - 260)]); if (D > (bSud ? 260 : 170) && Libre(O, D > 700 ? 420 : 270)) { Met(Th.Coeur[R.RandHelper(Th.Coeur.Num())], O, -R.FRandRange(0.8f, 1.2f), R.FRandRange(0, 360), 18); } }
	Pris.Reset(); for (int32 i = 0; i < Essais; ++i) { const FVector2D O(R.FRandRange(De, -De), R.FRandRange(De, -De)); const int32 k = G.I(O.X, O.Y); if (!FGrille::Passe(G.Q[k]) || G.Q[k] == Eau) { continue; } if (G.DMur[k] < 75 && Libre(O, 95)) { Met(Th.Pied[R.RandHelper(Th.Pied.Num())], O, R.FRandRange(45, 95), R.FRandRange(0, 360), 4); } }
	AMobaScenery* Sc = W->SpawnActor<AMobaScenery>(); int32 Nb = 0; for (const auto& X : Lots) { const bool bPlante = X.Key.Contains(TEXT("Tuft")) || X.Key.Contains(TEXT("Fern")); Sc->AddBatch(Moba::Mesh(X.Key), X.Value, !bPlante, 0); Nb += X.Value.Num(); }
	for (const FHerbe& H : Hs)
	{
		TArray<FTransform> Tr[3]; for (int32 k = 0; k < H.Ex * H.Ey / 340; ++k) { const float U = R.FRandRange(-1, 1), V = R.FRandRange(-1, 1), Q = FMath::Pow(FMath::Pow(U, 4) + FMath::Pow(V, 4), 0.25f); if (Q > 0.98f) { continue; } const FVector2D O = H.O + FVector2D(U * H.Ex, V * H.Ey).GetRotated(H.An); if (!FGrille::Passe(G.Q[G.I(O.X, O.Y)])) { continue; } Tr[R.RandHelper(3)].Add(FTransform(FRotator(R.FRandRange(-3, 3), R.FRandRange(0, 360), R.FRandRange(-3, 3)), FVector(O.X, O.Y, Sol(O) - 2), FVector(R.FRandRange(0.82f, 1.12f) * (1.04f - 0.22f * Q * Q)))); }
		for (int32 k = 0; k < 3; ++k) { const int32 Av = Sc->Batches.Num(); Sc->AddBatch(Moba::Mesh(FString::Printf(TEXT("SM_Haute%d"), k)), Tr[k], false, 0); if (Sc->Batches.Num() > Av) { if (UMaterialInterface* Mo = Moba::Material(FString::Printf(TEXT("MI_Buisson%d"), H.No))) { Sc->Batches.Last()->SetMaterial(0, Mo); } } }
	}
	Sc->Separe();
	for (TActorIterator<ADirectionalLight> It(W); It; ++It) { if (UDirectionalLightComponent* C = Cast<UDirectionalLightComponent>(It->GetLightComponent())) { C->SetLightColor(P.Soleil); C->SetIntensity(C->Intensity * P.Lumiere); } }
	for (TActorIterator<AExponentialHeightFog> It(W); It; ++It) { It->GetComponent()->SetFogInscatteringColor(P.Brume * 0.25f); }
	UE_LOG(LogMoba, Display, TEXT("MODS : carte bâtie en %.1f s, %d buissons, %d pièces de décor"), FPlatformTime::Seconds() - T0, Hs.Num(), Nb);
}

/** Camps ajoutes par des mods sur une carte du jeu, et monstres remplaces. */
void MobaMods::PoseCamps(AMobaGameMode* Jeu)
{
	const FMobaCarte& Ca = Moba::Carte(); UWorld* W = Jeu->GetWorld(); if (Ca.Plan.IsValid()) { return; }
	for (TActorIterator<AMobaCamp> It(W); It; ++It) { const int32 T = Remplace((int32)It->Type); if (T >= 0) { It->Type = (EMobaMonsterType)T; if (const FMobaMonstreMod* M = Monstre(T); M && M->Embleme != EMobaBuff::None) { It->Crest = M->Embleme; } } }
	for (const FMobaCampMod& X : Camps())
	{
		if (!X.Carte.IsEmpty() && !X.Carte.Equals(Ca.Niveau, ESearchCase::IgnoreCase) && !X.Carte.Equals(Ca.Nom, ESearchCase::IgnoreCase)) { continue; } const int32 T = TypeMonstre(X.Monstre); if (T < 0) { continue; }
		const FVector O(X.Ou.X, X.Ou.Y, Moba::FloorZ(W, FVector(X.Ou.X, X.Ou.Y, 0))); Place<AMobaCamp>(W, O, X.Angle, [&](AMobaCamp* C) { C->Type = (EMobaMonsterType)T; C->Helpers = X.Petits; C->FirstSpawn = X.Premier; C->RespawnTime = X.Retour; if (const FMobaMonstreMod* M = Monstre(T)) { C->Crest = M->Embleme; } });
	}
}

/** Modele .obj : sommets, normales et images. Une texture .png du meme nom l'habille. L'avant regarde vers +X, la hauteur est en Z, en centimetres. */
UStaticMesh* MobaMods::LitObj(const FString& F, FString& Pourquoi)
{
	FString T; if (IFileManager::Get().FileSize(*F) > (8ll << 20)) { Pourquoi = TEXT("plus de 8 Mo"); return nullptr; } if (!FFileHelper::LoadFileToString(T, *F)) { Pourquoi = TEXT("fichier introuvable"); return nullptr; }
	TArray<FVector3f> P, N; TArray<FVector2f> U; struct FCoin { int32 P, U, N; }; TArray<FCoin> Tri; TArray<FString> Li, M; T.ParseIntoArrayLines(Li); auto R = [](const TArray<FString>& X, int32 i) { return X.IsValidIndex(i) ? FMath::Clamp(FCString::Atof(*X[i]), -100000.f, 100000.f) : 0.f; };
	for (const FString& L : Li)
	{
		M.Reset(); L.ParseIntoArrayWS(M); if (!M.Num()) { continue; } if (M[0] == TEXT("v")) { P.Add(FVector3f(R(M, 1), R(M, 2), R(M, 3))); } else if (M[0] == TEXT("vt")) { U.Add(FVector2f(R(M, 1), 1 - R(M, 2))); } else if (M[0] == TEXT("vn")) { N.Add(FVector3f(R(M, 1), R(M, 2), R(M, 3)).GetSafeNormal()); }
		else if (M[0] == TEXT("f"))
		{
			TArray<FCoin> C; for (int32 i = 1; i < M.Num() && i < 65; ++i) { TArray<FString> X; M[i].ParseIntoArray(X, TEXT("/"), false); auto Ix = [&X](int32 k, int32 Nb) { if (!X.IsValidIndex(k) || X[k].IsEmpty()) { return -1; } const int32 V = FCString::Atoi(*X[k]); const int32 W = V < 0 ? Nb + V : V - 1; return W >= 0 && W < Nb ? W : -1; }; const FCoin Q{ Ix(0, P.Num()), Ix(1, U.Num()), Ix(2, N.Num()) }; if (Q.P < 0) { Pourquoi = TEXT("une face montre un sommet qui n’existe pas"); return nullptr; } C.Add(Q); }
			for (int32 i = 2; i < C.Num(); ++i) { Tri.Append({ C[0], C[i], C[i - 1] }); } if (Tri.Num() > 300000) { Pourquoi = TEXT("plus de 100 000 triangles"); return nullptr; }
		}
	}
	if (Tri.Num() < 3) { Pourquoi = TEXT("aucune face"); return nullptr; }
	FMeshDescription D; FStaticMeshAttributes A(D); A.Register(); D.ReserveNewVertices(P.Num()); for (const FVector3f& X : P) { A.GetVertexPositions()[D.CreateVertex()] = X; } const FPolygonGroupID G = D.CreatePolygonGroup(); A.GetPolygonGroupMaterialSlotNames()[G] = TEXT("Corps");
	for (int32 i = 0; i + 2 < Tri.Num(); i += 3)
	{
		const FVector3f Pl = FVector3f::CrossProduct(P[Tri[i + 2].P] - P[Tri[i].P], P[Tri[i + 1].P] - P[Tri[i].P]).GetSafeNormal(); if (Tri[i].P == Tri[i + 1].P || Tri[i].P == Tri[i + 2].P || Tri[i + 1].P == Tri[i + 2].P || Pl.IsNearlyZero()) { continue; }
		FVertexInstanceID V[3]; for (int32 k = 0; k < 3; ++k) { const FCoin& C = Tri[i + k]; V[k] = D.CreateVertexInstance(FVertexID(C.P)); const FVector3f Nn = C.N >= 0 ? N[C.N] : Pl; A.GetVertexInstanceNormals()[V[k]] = Nn; FVector3f X, Y; Nn.FindBestAxisVectors(X, Y); A.GetVertexInstanceTangents()[V[k]] = X; A.GetVertexInstanceBinormalSigns()[V[k]] = 1; A.GetVertexInstanceUVs().Set(V[k], 0, C.U >= 0 ? U[C.U] : FVector2f(0, 0)); A.GetVertexInstanceColors()[V[k]] = FVector4f(1, 1, 1, 1); } D.CreateTriangle(G, { V[0], V[1], V[2] });
	}
	if (!D.Triangles().Num()) { Pourquoi = TEXT("aucune face utilisable"); return nullptr; }
	UStaticMesh* S = NewObject<UStaticMesh>(GetTransientPackage(), NAME_None, RF_Transient); S->AddToRoot(); S->NeverStream = true; UMaterialInterface* Mo = Moba::Material(TEXT("M_Unit")); FString Mal; UTexture2D* Im = Charge(FPaths::ChangeExtension(F, TEXT("png")), 4096, Mal);
	if (Mo) { UMaterialInstanceDynamic* X = UMaterialInstanceDynamic::Create(Mo, S); if (Im) { X->SetTextureParameterValue(TEXT("TexC"), Im); } if (UTexture* Pl = LoadObject<UTexture>(nullptr, TEXT("/Engine/EngineMaterials/DefaultNormal.DefaultNormal"), nullptr, LOAD_NoWarn | LOAD_Quiet)) { X->SetTextureParameterValue(TEXT("TexN"), Pl); } if (UTexture* No = LoadObject<UTexture>(nullptr, TEXT("/Engine/EngineResources/Black.Black"), nullptr, LOAD_NoWarn | LOAD_Quiet)) { X->SetTextureParameterValue(TEXT("TexM"), No); } Mo = X; }
	S->GetStaticMaterials().Add(FStaticMaterial(Mo, TEXT("Corps"))); UStaticMesh::FBuildMeshDescriptionsParams B; B.bBuildSimpleCollision = false; B.bFastBuild = true; B.bMarkPackageDirty = false; const bool bOk = S->BuildFromMeshDescriptions({ &D }, B); if (!bOk) { S->RemoveFromRoot(); Pourquoi = TEXT("modèle refusé"); return nullptr; } return S;
}
