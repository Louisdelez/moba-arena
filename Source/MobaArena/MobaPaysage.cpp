#include "MobaPaysage.h"
#include "MobaArena.h"
#include "MobaData.h"
#include "MobaParticules.h"
#include "Async/Async.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/SkyLightComponent.h"
#include "Engine/DirectionalLight.h"
#include "Engine/ExponentialHeightFog.h"
#include "Engine/SkyLight.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/Texture2D.h"
#include "EngineUtils.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Misc/PackageName.h"
#include "ProceduralMeshComponent.h"

namespace
{
	constexpr int32 Anneau = 2, Tuiles = 8, CoteTex = FMobaDalle::Tx * Tuiles;

	/** Modele d'un objet ; tant qu'il n'est pas dans le jeu, un voisin le remplace. */
	UStaticMesh* Maille(const FString& Nom)
	{
		static TMap<FString, TWeakObjectPtr<UStaticMesh>> Vus; if (const TWeakObjectPtr<UStaticMesh>* X = Vus.Find(Nom)) { if (X->IsValid()) { return X->Get(); } }
		FString N = Nom; if (N.StartsWith(TEXT("SM_S_")) && !FPackageName::DoesPackageExist(TEXT("/Game/Moba/Meshes/") + N))
		{
			static const TPair<const TCHAR*, const TCHAR*> Voisins[] = { { TEXT("SM_S_RocNoir"), TEXT("SM_RockA") }, { TEXT("SM_S_Stalagmite"), TEXT("SM_Gravats0") }, { TEXT("SM_S_G"), TEXT("SM_RockC") }, { TEXT("SM_S_Cailloux"), TEXT("SM_K_Galet1") }, { TEXT("SM_S_Branche"), TEXT("SM_K_Racines0") }, { TEXT("SM_S_Herbes"), TEXT("SM_Tuft1") }, { TEXT("SM_S_Buisson"), TEXT("SM_Broad") }, { TEXT("SM_S_Champi"), TEXT("SM_Mushroom") }, { TEXT("SM_S_BoisMort"), TEXT("SM_Stump") }, { TEXT("SM_S_Souche"), TEXT("SM_Stump") }, { TEXT("SM_S_Dune"), TEXT("SM_Talus0") }, { TEXT("SM_S_Ruine"), TEXT("SM_MurB0") }, { TEXT("SM_S_Entree"), TEXT("SM_K_Falaise1") } };
			N.Reset(); for (const auto& V : Voisins) { if (Nom.StartsWith(V.Key)) { N = V.Value; break; } } UE_LOG(LogMoba, Warning, TEXT("PAYSAGE : %s manque, remplace par %s"), *Nom, *N);
		}
		else if (N.StartsWith(TEXT("SM_E_")) && !FPackageName::DoesPackageExist(TEXT("/Game/Moba/Meshes/") + N))
		{
			static const TPair<const TCHAR*, const TCHAR*> Voisins[] = { { TEXT("SM_E_Tribune"), TEXT("SM_Gradins") }, { TEXT("SM_E_RoseeO"), TEXT("SM_K_Remede") }, { TEXT("SM_E_RoseeF"), TEXT("SM_S_BuissonVide") }, { TEXT("SM_E_CardonO"), TEXT("SM_S_BuissonPlein") }, { TEXT("SM_E_CardonF"), TEXT("SM_S_BuissonVide") }, { TEXT("SM_E_PilierSol"), TEXT("SM_K_Colonne1") }, { TEXT("SM_E_Pilier"), TEXT("SM_K_Colonne0") }, { TEXT("SM_E_Passe"), TEXT("SM_K_Faille") }, { TEXT("SM_E_Metier"), TEXT("SM_S_Metier") }, { TEXT("SM_E_Porte"), TEXT("SM_Arche") }, { TEXT("SM_E_Echoppe"), TEXT("SM_K_Etal") }, { TEXT("SM_E_ForgeDons"), TEXT("SM_S_Four") }, { TEXT("SM_E_CoffreR"), TEXT("SM_K_CoffreR") }, { TEXT("SM_E_Bannerole"), TEXT("SM_K_Banniere0") }, { TEXT("SM_E_Vasque"), TEXT("SM_S_Brasero") }, { TEXT("SM_E_Menhir"), TEXT("SM_K_Stele") }, { TEXT("SM_E_Gerbe"), TEXT("SM_S_Ble3") }, { TEXT("SM_E_RideauT"), TEXT("SM_S_FilsPendus") }, { TEXT("SM_E_BlocGel"), TEXT("SM_K_Glacon0") }, { TEXT("SM_E_Bobine"), TEXT("SM_S_Tombe") }, { TEXT("SM_E_Colis"), TEXT("SM_K_Caisse0") }, { TEXT("SM_E_Faucheuse"), TEXT("SM_K_Charrette") }, { TEXT("SM_E_Canon"), TEXT("SM_K_Loco") }, { TEXT("SM_E_Fontaine"), TEXT("SM_K_Source") }, { TEXT("SM_E_Givrier"), TEXT("SM_K_PileGel") } };
			N.Reset(); for (const auto& V : Voisins) { if (Nom.StartsWith(V.Key)) { N = V.Value; break; } } UE_LOG(LogMoba, Warning, TEXT("PAYSAGE : %s manque, remplace par %s"), *Nom, *N);
		}
		UStaticMesh* S = N.IsEmpty() ? nullptr : Moba::Mesh(N); Vus.Add(Nom, S); return S;
	}
	FTransform Asseoit(UStaticMesh* S, const FVector& P, const FRotator& R, float Large)
	{
		float K = -Large; if (Large > 0) { const FVector B = S->GetBounds().BoxExtent * 2; K = FMath::Clamp(Large / FMath::Max(20.0, FMath::Max(B.X, B.Y)), 0.15, 4.5); } return FTransform(R, P, FVector(K));
	}
	bool Clignote(uint32 H) { return (H & 3) == 0; }
	/** Matiere qui s'efface entre la camera et le champion, pour tout ce qui est assez haut pour le cacher (memes noms que dans atelier.py). */
	FString Voile(const FString& Nom)
	{
		static TMap<FString, FString> Vus; if (const FString* X = Vus.Find(Nom)) { return *X; } FString R;
		for (const TCHAR* X : { TEXT("SM_Tree"), TEXT("SM_K_ArbreGeant"), TEXT("SM_K_Sapin"), TEXT("SM_K_Palmier"), TEXT("SM_K_Pommier"), TEXT("SM_K_Colonne"), TEXT("SM_K_Falaise"), TEXT("SM_S_Mur"), TEXT("SM_S_Porte"), TEXT("SM_S_Tour"), TEXT("SM_S_Ruine"), TEXT("SM_S_RocNoir"), TEXT("SM_S_EntreeGrotte"), TEXT("SM_S_SortieGrotte"), TEXT("SM_S_Statue"), TEXT("SM_S_AutelFils"), TEXT("SM_S_CampTente"), TEXT("SM_S_Puits"), TEXT("SM_S_Etai"), TEXT("SM_S_Stalagmite"), TEXT("SM_S_GrandCoffre"), TEXT("SM_S_Lampadaire"), TEXT("SM_S_Banniere"), TEXT("SM_E_Pilier"), TEXT("SM_E_Porte"), TEXT("SM_E_Tribune"), TEXT("SM_E_Menhir"), TEXT("SM_E_RideauT"), TEXT("SM_E_Bannerole"), TEXT("SM_E_Echoppe"), TEXT("SM_E_Metier"), TEXT("SM_E_ForgeDons"), TEXT("SM_E_Gerbe"), TEXT("SM_K_Muraille"), TEXT("SM_K_MurSable"), TEXT("SM_K_Haie"), TEXT("SM_K_Glacon"), TEXT("SM_K_PileGel"), TEXT("SM_K_Stele") })
		{
			if (!Nom.StartsWith(X)) { continue; } const FString Q = TEXT("MI_") + Nom.Mid(3) + TEXT("_T"); if (FPackageName::DoesPackageExist(TEXT("/Game/Moba/Materials/") + Q)) { R = Q; } else if (Nom.StartsWith(TEXT("SM_K_Sapin")) || Nom.StartsWith(TEXT("SM_K_Palmier")) || Nom.StartsWith(TEXT("SM_K_Pommier"))) { R = TEXT("M_LeafT"); } break;
		}
		Vus.Add(Nom, R); return R;
	}
}

AMobaPaysage::AMobaPaysage() { RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root")); PrimaryActorTick.bCanEverTick = false; }

FString AMobaPaysage::Modele(const FMobaNoeud& N, uint8 Bio, bool bCueilli, float& Large)
{
	const int32 V = N.V; const float K = 0.85f + 0.32f * ((V >> 3) & 31) / 31.f; Large = -K; auto Un = [V](const TCHAR* Base, int32 Nb) { return FString::Printf(TEXT("%s%d"), Base, V % Nb); };
	switch (N.G)
	{
	case EGise::arbre_:
		switch (Bio) { case EBio::Givre: return Un(TEXT("SM_K_Sapin"), 3); case EBio::Sables: return Un(TEXT("SM_K_Palmier"), 2); case EBio::Lande: return V % 5 == 0 ? FString(TEXT("SM_TreeDead")) : Un(TEXT("SM_TreeR"), 2); case EBio::Marais: return V % 4 == 0 ? FString(TEXT("SM_TreeDead")) : Un(TEXT("SM_TreeN"), 4); case EBio::Prairie: return V % 7 == 0 ? FString(TEXT("SM_K_Pommier")) : Un(TEXT("SM_TreeT"), 4); default: return V & 4 ? Un(TEXT("SM_TreeT"), 4) : Un(TEXT("SM_TreeN"), 4); }
	case EGise::arbre_vieux_: Large = -0.8f; return Un(TEXT("SM_K_ArbreGeant"), 2);
	case EGise::souche_: return Bio == EBio::Cendres || Bio == EBio::Effiloche ? FString(TEXT("SM_TreeDead")) : FString(TEXT("SM_S_BoisMort"));
	case EGise::rocher_: Large = -K * 1.1f; return Un(TEXT("SM_S_GPierre"), 2);
	case EGise::cailloux_: return TEXT("SM_S_Cailloux"); case EGise::branche_: return TEXT("SM_S_Branche"); case EGise::herbes_: return TEXT("SM_S_Herbes");
	case EGise::buisson_: return bCueilli ? TEXT("SM_S_BuissonVide") : TEXT("SM_S_BuissonPlein");
	case EGise::champignons_: return TEXT("SM_S_Champignons"); case EGise::carottes_: return TEXT("SM_S_CarottesSauvages"); case EGise::argile_: return TEXT("SM_S_GArgile"); case EGise::dune_: return TEXT("SM_S_Dune");
	case EGise::g_charbon_: return Un(TEXT("SM_S_GCharbon"), 2); case EGise::g_cuivre_: return Un(TEXT("SM_S_GCuivre"), 2); case EGise::g_fer_: return Un(TEXT("SM_S_GFer"), 2); case EGise::g_lune_: return Un(TEXT("SM_S_GLune"), 2); case EGise::g_etoile_: return Un(TEXT("SM_S_GEtoile"), 2); case EGise::g_gemme_: return Un(TEXT("SM_S_GGemme"), 2);
	case EGise::cristal_: return Un(TEXT("SM_S_GCristal"), 2); default: return FString();
	}
}

/** Tout ce que ce mode ira chercher : charge pendant l'accueil, pour que rien ne se lise sur le disque en marchant. */
TArray<FString> AMobaPaysage::Besoins()
{
	TArray<FString> L; for (const FMobaGraine::FDecor& D : FMobaGraine::Decors()) { L.Add(D.Nom); } for (int32 G = 0; G < EGise::Nb; ++G) { for (int32 B = 0; B < EBio::Nb; ++B) { for (int32 V = 0; V < 60; ++V) { FMobaNoeud N; N.G = (uint8)G; N.V = (uint8)V; float K; L.AddUnique(Modele(N, (uint8)B, false, K)); L.AddUnique(Modele(N, (uint8)B, true, K)); } } }
	for (int32 i = 0; i < 3; ++i) { L.Add(FString::Printf(TEXT("SM_Haute%d"), i)); } for (const TCHAR* X : { TEXT("SM_K_Colonne0"), TEXT("SM_K_Colonne1"), TEXT("SM_K_CoffreC"), TEXT("SM_K_CoffreR") }) { L.AddUnique(X); } L.Remove(FString()); return L;
}

void AMobaPaysage::Prepare(FMobaMonde* InM)
{
	M = InM;
	for (int32 i = 0; i < 4; ++i)
	{
		UTexture2D* T = UTexture2D::CreateTransient(CoteTex, CoteTex, PF_B8G8R8A8); T->SRGB = false; T->NeverStream = true; T->Filter = TF_Bilinear; T->AddressX = T->AddressY = TA_Wrap; void* D = T->GetPlatformData()->Mips[0].BulkData.Lock(LOCK_READ_WRITE); FMemory::Memzero(D, CoteTex * CoteTex * 4); T->GetPlatformData()->Mips[0].BulkData.Unlock(); T->UpdateResource(); Images.Add(T);
	}
	if (UMaterialInterface* Mo = Moba::Material(TEXT("M_Terres"))) { Mat = UMaterialInstanceDynamic::Create(Mo, this); static const TCHAR* N[4] = { TEXT("Sol"), TEXT("Zone"), TEXT("Bio"), TEXT("Bio2") }; for (int32 i = 0; i < 4; ++i) { Mat->SetTextureParameterValue(N[i], Images[i]); } }
	for (TActorIterator<ADirectionalLight> It(GetWorld()); It; ++It) { Soleil = Cast<UDirectionalLightComponent>(It->GetLightComponent()); if (Soleil) { Lune0 = Soleil->Intensity; } }
	for (TActorIterator<ASkyLight> It(GetWorld()); It; ++It) { Voute = It->GetLightComponent(); if (Voute) { Voute0 = Voute->Intensity; } }
	for (TActorIterator<AExponentialHeightFog> It(GetWorld()); It; ++It) { Brume = It->GetComponent(); }
	for (TActorIterator<AStaticMeshActor> It(GetWorld()); It; ++It) { It->GetStaticMeshComponent()->SetMobility(EComponentMobility::Movable); Vide = *It; }
	for (int32 i = 0; i < 16; ++i)
	{
		UPointLightComponent* C = NewObject<UPointLightComponent>(this); C->SetupAttachment(RootComponent); C->SetMobility(EComponentMobility::Movable); C->SetIntensityUnits(ELightUnits::Candelas); C->SetCastShadows(i == 0); C->SetSpecularScale(0.5f); C->SetVisibility(false); C->RegisterComponent(); Lampes.Add(C);
	}
}

int32 AMobaPaysage::Lot(const FString& Nom, const FString& Ma, bool bOmbre, uint8 Pochoir)
{
	const FString Cle = Nom + TEXT("|") + Ma + (Pochoir ? TEXT("*") : TEXT("")); if (const int32* I = LotDe.Find(Cle)) { return *I; } UStaticMesh* S = Maille(Nom); if (!S) { LotDe.Add(Cle, -1); return -1; }
	UInstancedStaticMeshComponent* C = NewObject<UInstancedStaticMeshComponent>(this); C->SetupAttachment(RootComponent); C->SetMobility(EComponentMobility::Movable); C->SetStaticMesh(S); C->SetCollisionEnabled(ECollisionEnabled::NoCollision); C->SetCanEverAffectNavigation(false); C->SetCastShadow(bOmbre); C->bReceivesDecals = false;
	if (Pochoir) { C->SetRenderCustomDepth(true); C->SetCustomDepthStencilValue(Pochoir); } if (!Ma.IsEmpty()) { if (UMaterialInterface* X = Moba::Material(Ma)) { C->SetMaterial(0, X); } } C->RegisterComponent(); const int32 I = Lots.Add(C); LotDe.Add(Cle, I); return I;
}
void AMobaPaysage::Met(TArray<FPoses>& L, int32 I, const TArray<FTransform>& T) { if (I < 0 || !T.Num()) { return; } FPoses P; P.Lot = I; P.Ids = Lots[I]->AddInstancesById(T, true, false); L.Add(MoveTemp(P)); }
void AMobaPaysage::Enleve(TArray<FPoses>& L) { for (const FPoses& P : L) { if (Lots.IsValidIndex(P.Lot) && P.Ids.Num()) { Lots[P.Lot]->RemoveInstancesById(P.Ids, false); } } L.Reset(); }
void AMobaPaysage::Oublie(FVue& V) { Enleve(V.Decor); Enleve(V.Objets); if (V.Sol) { V.Sol->SetVisibility(false); Reserve.Add(V.Sol); V.Sol = nullptr; } }

void AMobaPaysage::Lance(const FIntPoint& C)
{
	TSharedPtr<FTravail, ESPMode::ThreadSafe> T = MakeShared<FTravail, ESPMode::ThreadSafe>(); T->Tour = ++Tours; Travaux.Add(C, T); const TSharedRef<const FMobaGraine, ESPMode::ThreadSafe> G = M->G; TMap<FIntPoint, uint8> Ch = M->Autour(C); const bool bTronc = !M->Charge(C);
	Async(EAsyncExecution::ThreadPool, [T, G, C, Ch = MoveTemp(Ch), bTronc]() { if (bTronc) { T->T = MakeUnique<FMobaTroncon>(); G->Genere(C, *T->T); } G->Dalle(C, Ch, T->D); T->bFini = true; });
}

void AMobaPaysage::Recoit(FTravail& T)
{
	const FIntPoint C = T.D.C; if (T.T.IsValid()) { M->Recoit(MoveTemp(T.T)); } FVue& V = Vues.FindOrAdd(C); V.C = C;
	if (!V.Sol)
	{
		if (Reserve.Num()) { V.Sol = Reserve.Pop(); } else { V.Sol = NewObject<UProceduralMeshComponent>(this); V.Sol->SetupAttachment(RootComponent); V.Sol->SetCollisionEnabled(ECollisionEnabled::NoCollision); V.Sol->SetCanEverAffectNavigation(false); V.Sol->RegisterComponent(); }
		V.Sol->SetWorldLocation(FVector(C.X * 3200.0, C.Y * 3200.0, 0)); V.Sol->SetVisibility(true);
	}
	V.Sol->CreateMeshSection_LinearColor(0, T.D.V, T.D.Tr, T.D.Nr, T.D.Uv, TArray<FLinearColor>(), TArray<FProcMeshTangent>(), false); if (Mat) { V.Sol->SetMaterial(0, Mat); }
	constexpr int32 Tx = FMobaDalle::Tx; for (int32 i = 0; i < 4; ++i)
	{
		uint8* D = (uint8*)FMemory::Malloc(Tx * Tx * 4); FMemory::Memcpy(D, T.D.Tex[i].GetData(), Tx * Tx * 4); FUpdateTextureRegion2D* R = new FUpdateTextureRegion2D((C.X & (Tuiles - 1)) * Tx, (C.Y & (Tuiles - 1)) * Tx, 0, 0, Tx, Tx);
		Images[i]->UpdateTextureRegions(0, 1, R, Tx * 4, 4, D, [](uint8* Src, const FUpdateTextureRegion2D* Q) { FMemory::Free(Src); delete Q; });
	}
	// Decor : les tailles voulues deviennent des echelles
	Enleve(V.Decor); const TArray<FMobaGraine::FDecor>& De = FMobaGraine::Decors(); const FVector O(C.X * 3200.0, C.Y * 3200.0, 0); V.Lueurs.Reset();
	for (const auto& X : T.D.Lots)
	{
		const FMobaGraine::FDecor& D = De[X.Key]; UStaticMesh* S = Maille(D.Nom); const int32 I = Lot(D.Nom, Voile(D.Nom), D.bOmbre, 0); if (!S || I < 0) { continue; } TArray<FTransform> Tr; Tr.Reserve(X.Value.Num()); const bool bLum = FCString::Strstr(D.Nom, TEXT("ChampiLum")) != nullptr;
		for (const FTransform& Q : X.Value) { Tr.Add(Asseoit(S, O + Q.GetLocation(), Q.Rotator(), Q.GetScale3D().X)); if (bLum && Clignote(FMobaGraine::Mele((int32)Q.GetLocation().X, (int32)Q.GetLocation().Y, 3))) { FMobaLueur U; U.P = O + Q.GetLocation() + FVector(0, 0, 60); U.R = 420; U.Force = 0.55f; U.C = FLinearColor(0.25f, 0.85f, 0.80f); U.bFlamme = false; V.Lueurs.Add(U); } } Met(V.Decor, I, Tr);
	}
	V.bSol = true; Objets(V);
}

/** Ce qui se recolte, ce qui est bati, ce qui pousse. */
void AMobaPaysage::Objets(FVue& V)
{
	Enleve(V.Objets); V.Lueurs.RemoveAll([](const FMobaLueur& U) { return U.bFlamme || U.R > 430; }); FMobaTroncon& X = M->Troncon(V.C); struct FLigne { TArray<FTransform> T; bool bOmbre = true; uint8 Po = 0; }; TMap<FString, FLigne> L;
	auto Ajoute = [&](const FString& N, const FVector& P, const FRotator& R, float Large, bool bOmbre, uint8 Po, const FString& Ma = FString()) { UStaticMesh* S = N.IsEmpty() ? nullptr : Maille(N); if (!S) { return; } FLigne& Q = L.FindOrAdd(N + TEXT("|") + (Ma.IsEmpty() ? Voile(N) : Ma)); Q.bOmbre = bOmbre; Q.Po = Po; Q.T.Add(Asseoit(S, P, R, Large)); };
	auto Lueur = [&](const FVector& P, float R, float F, const FLinearColor& C, bool bFl) { FMobaLueur U; U.P = P; U.R = R; U.Force = F; U.C = C; U.bFlamme = bFl; V.Lueurs.Add(U); };
	for (const FMobaNoeud& N : X.Noeuds)
	{
		const FIntPoint T = FMobaMonde::Hors(X.C, N.I); const bool bC = M->Cueilli(T); if (bC && N.G != EGise::buisson_) { const FMobaMarques* Qm = M->Marques.Find(X.C); if (!Qm || !Qm->Plants.Contains(N.I) || Qm->Tuiles.Contains(N.I)) { continue; } const double Re = Qm->Cueillis.FindRef(N.I) - M->Heure; FVector P = FMobaMonde::Milieu(T); P.Z = M->Sol(P) - 2; Ajoute(Re > 360 ? TEXT("SM_S_Pousse") : TEXT("SM_S_Pousse2"), P, FRotator(0, (FMobaGraine::Mele(T.X, T.Y, 77) >> 10) % 360, 0), -1, true, 2); continue; } if (!bC && !M->Noeud(T)) { continue; } const uint32 H = FMobaGraine::Mele(T.X, T.Y, 77); FVector P = FMobaMonde::Milieu(T) + FVector((H & 31) - 15.5, ((H >> 5) & 31) - 15.5, 0); P.Z = M->Sol(P) - 3; float Large; const FString Mo = Modele(N, X.B[N.I], bC, Large);
		const bool bFilon = N.G >= EGise::g_charbon_ || N.G == EGise::rocher_ || N.G == EGise::argile_; Ajoute(Mo, P, FRotator(0, (H >> 10) % 360, 0), Large, N.G <= EGise::rocher_ || bFilon, 2);
		if (N.G == EGise::g_lune_ || N.G == EGise::g_etoile_ || N.G == EGise::cristal_ || N.G == EGise::g_gemme_) { Lueur(P + FVector(0, 0, 90), 440, 0.6f, N.G == EGise::g_lune_ ? FLinearColor(0.45f, 0.65f, 1) : (N.G == EGise::g_etoile_ ? FLinearColor(1, 0.85f, 0.45f) : FLinearColor(0.65f, 0.40f, 1)), false); }
	}
	// Hautes herbes : les memes que sur les autres cartes, avec leur transparence
	for (const FMobaTouffe& T : X.Touffes)
	{
		FRandomStream R((int32)FMobaGraine::Mele((int32)T.P.X, (int32)T.P.Y, 78)); const FString Ma = FString::Printf(TEXT("MI_Buisson%d"), T.No); for (int32 k = 0; k < T.Ex * T.Ey / 340; ++k) { const float U = R.FRandRange(-1, 1), W = R.FRandRange(-1, 1), Q = FMath::Pow(FMath::Pow(U, 4) + FMath::Pow(W, 4), 0.25f); if (Q > 0.98f) { continue; } const FVector2D O = T.P + FVector2D(U * T.Ex, W * T.Ey).GetRotated(T.Cap); const FString N = FString::Printf(TEXT("SM_Haute%d"), R.RandHelper(3)); Ajoute(N, FVector(O.X, O.Y, M->Sol(O.X, O.Y) - 2), FRotator(R.FRandRange(-3, 3), R.FRandRange(0, 360), R.FRandRange(-3, 3)), -R.FRandRange(0.82f, 1.12f) * (1.04f - 0.22f * Q * Q), false, 0, Ma); }
	}
	// Lieux dont le coeur est dans ce troncon
	for (int32 I : M->G->LieuxPres(V.C)) { const FMobaLieu& Li = M->G->Lieux[I]; if (FMobaMonde::De(Li.T) != V.C) { continue; } TArray<FMobaGraine::FMeuble> Me; M->G->Meubles(I, Me); for (const FMobaGraine::FMeuble& Q : Me) { Ajoute(Q.Modele, FVector(Q.P.X, Q.P.Y, M->Sol(Q.P.X, Q.P.Y) - 2 + Q.Haut), FRotator(0, Q.Cap, 0), Q.Large, true, 2); }
		if (M->G->Genre) { for (const FMobaGraine::FFeu& U : M->G->Zones[I].Feux) { Lueur(FVector(U.P.X, U.P.Y, M->Sol(U.P.X, U.P.Y) + U.Z), FMath::Max(431.f, U.R), U.F, U.C, U.bFlamme); } continue; }
		const FVector P(Li.P().X, Li.P().Y, M->Sol(Li.P().X, Li.P().Y)); if (Li.Sorte == ELieu::Entree || (Li.Sorte == ELieu::Filandiere && !Li.Prof)) { Lueur(P + FVector(150, 170, 190), 620, 1.1f, FLinearColor(1, 0.55f, 0.22f), true); } else if (Li.Sorte == ELieu::Sortie) { Lueur(P + FVector(0, 0, 260), 760, 1.4f, FLinearColor(0.72f, 0.82f, 1), false); } else if (Li.Sorte == ELieu::Descente) { Lueur(P + FVector(0, 0, 60), 520, 0.8f, FLinearColor(0.35f, 0.6f, 1), false); } else if (Li.Sorte == ELieu::Camp) { Lueur(P + FVector(0, 0, 70), 800, 1.3f, FLinearColor(0.75f, 0.30f, 1), true); } else if (Li.Sorte == ELieu::Sanctuaire) { Lueur(P + FVector(0, 0, 150), 700, 1.2f, FLinearColor(0.35f, 0.75f, 1), false); } }
	// Constructions et cultures
	if (const FMobaMarques* Q = M->Marques.Find(V.C)) { for (int32 I : Q->Pieces)
	{
		const FMobaPiece* P = M->Pieces.Find(I); if (!P) { continue; } const FMobaTerrePose& D = P->Def(); const FVector2D Ce = P->Centre(); const FVector O(Ce.X, Ce.Y, M->Sol(Ce.X, Ce.Y)); const FString N = FString(TEXT("SM_")) + D.Modele; const FRotator R(0, P->Cap * 90.f, 0); const uint32 H = FMobaGraine::Mele(P->T.X, P->T.Y, 79);
		if (D.Genre == EPose::Mur)
		{
			Ajoute(N + TEXT("_P"), O, FRotator(0, (H & 3) * 90.f, 0), -1, true, 2); static const FIntPoint Vo[4] = { FIntPoint(1, 0), FIntPoint(0, 1), FIntPoint(-1, 0), FIntPoint(0, -1) }; for (int32 k = 0; k < 4; ++k) { const FMobaPiece* Y = M->PieceEn(P->T + Vo[k]); if (Y && (Y->Def().Genre == EPose::Mur || Y->Def().Genre == EPose::Porte)) { Ajoute(N + TEXT("_B"), O, FRotator(0, k * 90.f, 0), -1, true, 2); } }
		}
		else if (D.Genre == EPose::Porte) { Ajoute(N + TEXT("_C"), O, R, -1, true, 2); const FVector Go = O + R.RotateVector(FVector(0, -45, 0)); Ajoute(N + TEXT("_V"), Go, R + FRotator(0, P->bOuvert ? -100.f : 0.f, 0), -1, true, 2); }
		else if (D.Genre == EPose::Sol || D.Genre == EPose::Eau) { const bool bDeux = N.EndsWith(TEXT("SolBois")) || N.EndsWith(TEXT("SolPierre")) || N.EndsWith(TEXT("Chemin")); Ajoute(bDeux ? N + FString::FromInt(H & 1) : N, O - FVector(0, 0, 6), R, -1, false, 0); }
		else { Ajoute(N, O, R, -1, true, 2); }
		if (D.Lum > 0) { const bool bFeu = D.Genre != EPose::Foyer && D.Genre != EPose::Balise && D.Genre != EPose::Autel; Lueur(O + FVector(0, 0, D.Genre == EPose::Lumiere ? 150 : 70), D.Lum, FMath::Clamp(D.Lum / 700.f, 0.7f, 1.7f) * (bFeu ? 1.f : 0.62f), bFeu ? FLinearColor(1, 0.55f, 0.22f) : FLinearColor(1, 0.66f, 0.32f), bFeu); }
	} }
	if (M->Sillons.Num()) { for (int32 i = 0; i < 1024; ++i) { if (!(X.F[i] & EBloc::Champ)) { continue; } const FIntPoint T = FMobaMonde::Hors(X.C, i); const FMobaSillon* Q = M->Sillons.Find(T); if (!Q) { continue; } FVector P = FMobaMonde::Milieu(T); P.Z = M->Sol(P); Ajoute(Q->Eau > 0 ? TEXT("SM_S_LabourHumide") : TEXT("SM_S_LabourSec"), P - FVector(0, 0, 3), FRotator(0, 0, 0), -1, false, 0); if (Q->Culture >= 0) { Ajoute(FString::Printf(TEXT("SM_%s%d"), GTerreCultures[Q->Culture].Modele, FMath::Clamp((int32)Q->Pousse, 0, 3)), P, FRotator(0, (FMobaGraine::Mele(T.X, T.Y, 80) & 3) * 90.f, 0), -1, true, 2); } } }
	for (const auto& Y : L) { FString N, Ma; Y.Key.Split(TEXT("|"), &N, &Ma); Met(V.Objets, Lot(N, Ma, Y.Value.bOmbre, Y.Value.Po), Y.Value.T); }
}

void AMobaPaysage::Suit(const FVector& Centre, float Dt)
{
	if (!M) { return; } Vu = Centre; const FIntPoint C = FMobaMonde::De(FMobaMonde::Case(Centre)); if (Vide) { Vide->SetActorLocation(FVector(FMath::RoundToDouble(Centre.X / 5000) * 5000, FMath::RoundToDouble(Centre.Y / 5000) * 5000, -540)); }
	if (bTout)      // epreuves : soixante-quatre dalles, faites une fois pour toutes, les plus proches d'abord
	{
		TArray<FIntPoint> Reste2; for (int32 y = -4; y < 4; ++y) { for (int32 x = -4; x < 4; ++x) { const FIntPoint Q(x, y); const FVue* V = Vues.Find(Q); if (!(V && V->bSol)) { Reste2.Add(Q); } } } bPret = !Reste2.Num(); Reste2.Sort([&C](const FIntPoint& A, const FIntPoint& B) { return (A - C).SizeSquared() < (B - C).SizeSquared(); }); for (const FIntPoint& Q : Reste2) { if (Travaux.Num() >= 14) { break; } if (!Travaux.Contains(Q)) { Lance(Q); } }
	}
	else {
	// Rendre ce qui est loin
	for (auto It = Vues.CreateIterator(); It; ++It) { const FIntPoint D = It->Key - C; if (FMath::Max(FMath::Abs(D.X), FMath::Abs(D.Y)) > Anneau + 1) { Oublie(It->Value); It.RemoveCurrent(); } } for (auto It = Travaux.CreateIterator(); It; ++It) { const FIntPoint D = It->Key - C; if (FMath::Max(FMath::Abs(D.X), FMath::Abs(D.Y)) > Anneau + 1) { It.RemoveCurrent(); } }
	// Demander ce qui manque, du plus pres au plus loin
	bPret = true; for (int32 r = 0; r <= Anneau; ++r) { for (int32 y = -r; y <= r; ++y) { for (int32 x = -r; x <= r; ++x) { if (FMath::Max(FMath::Abs(x), FMath::Abs(y)) != r) { continue; } const FIntPoint Q = C + FIntPoint(x, y); const FVue* V = Vues.Find(Q); if (V && V->bSol) { continue; } if (r <= 1) { bPret = false; } if (!Travaux.Contains(Q) && Travaux.Num() < 10) { Lance(Q); } } } }
	}
	for (const FIntPoint& Q : TArray<FIntPoint>(M->SaleSol.Array())) { M->SaleSol.Remove(Q); if (Vues.Contains(Q)) { Lance(Q); } }
	// Un seul troncon pose par image, sauf au premier regard
	int32 Reste = bPret ? 1 : 3; TArray<FIntPoint> Finis; for (const auto& X : Travaux) { if (X.Value->bFini) { Finis.Add(X.Key); } } Finis.Sort([&C](const FIntPoint& A, const FIntPoint& B) { return (A - C).SizeSquared() < (B - C).SizeSquared(); }); for (const FIntPoint& Q : Finis) { if (Reste-- <= 0) { break; } TSharedPtr<FTravail, ESPMode::ThreadSafe> T = Travaux.FindAndRemoveChecked(Q); Recoit(*T); M->SaleObjets.Remove(Q); }
	for (const FIntPoint& Q : TArray<FIntPoint>(M->SaleObjets.Array())) { if (FVue* V = Vues.Find(Q); V && V->bSol && !Travaux.Contains(Q)) { Objets(*V); } M->SaleObjets.Remove(Q); }
	Touffes.RemoveAll([this](const FTouffe& T) { for (const auto& X : Vues) { for (int32 k = 0; k < FMobaMonde::MaxTouffes; ++k) { if (FMobaMonde::IdTouffe(X.Key, k) == T.Id) { return false; } } } return true; });
	for (const auto& X : Vues) { if (const FMobaTroncon* T = M->Charge(X.Key)) { for (int32 k = 0; k < T->Touffes.Num(); ++k) { const int32 Id = FMobaMonde::IdTouffe(X.Key, k); if (!Touffes.ContainsByPredicate([Id](const FTouffe& Q) { return Q.Id == Id; })) { FTouffe N; N.Id = Id; N.No = T->Touffes[k].No; Touffes.Add(N); } } } }
	LumT -= Dt; Lumieres(); Bascule(Dt);
}

TArray<FMobaLueur> AMobaPaysage::Autour(const FVector& P, float R) const { TArray<FMobaLueur> L; const double R2 = (double)R * R; for (const auto& X : Vues) { for (const FMobaLueur& U : X.Value.Lueurs) { if (FVector::DistSquared2D(U.P, P) < R2) { L.Add(U); } } } for (const FMobaLueur& U : Mobiles) { L.Add(U); } return L; }
void AMobaPaysage::Tombe(const FIntPoint& T, const FVector& De)
{
	const FMobaNoeud* N = M->Noeud(T); if (!N || Troncs.Num() > 12) { return; } const FMobaTroncon& X = M->Troncon(FMobaMonde::De(T)); const uint32 H = FMobaGraine::Mele(T.X, T.Y, 77); FVector P = FMobaMonde::Milieu(T) + FVector((H & 31) - 15.5, ((H >> 5) & 31) - 15.5, 0); P.Z = M->Sol(P) - 3; float Large; const FString Mo = Modele(*N, X.B[N->I], false, Large); UStaticMesh* S = Mo.IsEmpty() ? nullptr : Maille(Mo); if (!S) { return; }
	UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(this); C->SetupAttachment(RootComponent); C->SetStaticMesh(S); C->SetCollisionEnabled(ECollisionEnabled::NoCollision); C->SetCanEverAffectNavigation(false); C->SetRenderCustomDepth(true); C->SetCustomDepthStencilValue(2); C->RegisterComponent(); FChute Q; Q.De = Asseoit(S, P, FRotator(0, (H >> 10) % 360, 0), Large); C->SetWorldTransform(Q.De); const FVector V = (P - De).GetSafeNormal2D(); Q.Axe = FVector(-V.Y, V.X, 0); Q.bArbre = N->G <= EGise::arbre_vieux_; Chutes.Add(Q); Troncs.Add(C);
}
void AMobaPaysage::Bascule(float Dt)
{
	for (int32 i = Chutes.Num() - 1; i >= 0; --i)
	{
		FChute& Q = Chutes[i]; const float Av = Q.T; Q.T += Dt; UStaticMeshComponent* C = Troncs[i]; const float Du = Q.bArbre ? 1.75f : 0.22f; if (!C || Q.T > Du) { if (C) { C->DestroyComponent(); } Chutes.RemoveAt(i); Troncs.RemoveAt(i); continue; } FTransform T = Q.De;
		if (Q.bArbre) { const float K = FMath::Min(1.f, Q.T / 0.95f), An = 86 * K * K * K; T.SetRotation(FQuat(Q.Axe, FMath::DegreesToRadians(An)) * Q.De.GetRotation()); if (Q.T > 1.2f) { T.AddToTranslation(FVector(0, 0, -140 * (Q.T - 1.2f) / 0.55f)); } if (Av < 0.95f && Q.T >= 0.95f) { const FVector V(Q.Axe.Y, -Q.Axe.X, 0); for (int32 k = 1; k < 4; ++k) { MobaFlux::Pas(this, Q.De.GetLocation() + V * (110 * k), 1.5f); } } } else { T.SetScale3D(Q.De.GetScale3D() * (1 - Q.T / Du)); }
		C->SetWorldTransform(T);
	}
}

void AMobaPaysage::Lumieres()
{
	TArray<const FMobaLueur*> L; for (const auto& X : Vues) { for (const FMobaLueur& U : X.Value.Lueurs) { L.Add(&U); } } for (const FMobaLueur& U : Mobiles) { L.Add(&U); } const FVector Ici = Vu; L.Sort([&Ici](const FMobaLueur& A, const FMobaLueur& B) { return FVector::DistSquared2D(A.P, Ici) < FVector::DistSquared2D(B.P, Ici); });
	const float T = GetWorld()->GetTimeSeconds(), Jour = 1 - 0.72f * (1 - Nuit); int32 n = 1; for (const FMobaLueur* U : L)
	{
		if (n >= Lampes.Num() || FVector::Dist2D(U->P, Vu) > 3600) { break; } UPointLightComponent* C = Lampes[n++]; const float Va = U->bFlamme ? 0.86f + 0.09f * FMath::Sin(T * 9.1f + U->P.X) + 0.07f * FMath::Sin(T * 15.7f + U->P.Y) : 1.f; C->SetWorldLocation(U->P); C->SetLightColor(U->C); C->SetAttenuationRadius(U->R * 1.25f); C->SetIntensity(16.f * U->Force * Va * Jour); C->SetVisibility(true);
	}
	for (; n < Lampes.Num(); ++n) { Lampes[n]->SetVisibility(false); }
	// Flammes et fumees : quelques grains par foyer, douze fois par seconde
	if (LumT > 0) { return; } LumT = 0.08f; AMobaParticules* Pa = AMobaParticules::Get(this); if (!Pa) { return; }
	for (const FMobaLueur* U : L)
	{
		if (!U->bFlamme || FVector::Dist2D(U->P, Vu) > 2400) { continue; } const bool bViolet = U->C.B > U->C.R * 0.9f; FMobaGrain G; G.P = U->P + FVector(FMath::FRandRange(-9.f, 9.f), FMath::FRandRange(-9.f, 9.f), -14); G.V = FVector(0, 0, FMath::FRandRange(60.f, 110.f)); G.Vie = FMath::FRandRange(0.35f, 0.6f); G.T0 = FMath::FRandRange(15.f, 22.f); G.T1 = 4; G.Image = Img::Flamme; G.C = bViolet ? FLinearColor(0.75f, 0.25f, 1.5f) : FLinearColor(2.0f, 0.75f, 0.16f); G.Opac = 0.75f; G.Rot = FMath::FRandRange(-0.3f, 0.3f); Pa->Jette(G);
		if (FMath::FRand() < 0.12f) { FMobaGrain F; F.P = U->P + FVector(0, 0, 25); F.V = FVector(12, 0, 70); F.Vie = 1.6f; F.T0 = 12; F.T1 = 46; F.Image = Img::Fumee; F.C = FLinearColor(0.05f, 0.05f, 0.055f); F.Add = 0; F.Opac = 0.20f; Pa->Jette(F); }
		if (FMath::FRand() < 0.18f) { FMobaGrain E; E.P = G.P; E.V = FVector(FMath::FRandRange(-30.f, 30.f), FMath::FRandRange(-30.f, 30.f), FMath::FRandRange(90.f, 170.f)); E.Vie = 0.9f; E.T0 = 2.2f; E.T1 = 0.5f; E.Image = Img::Lueur; E.C = G.C; E.Remous = 14; Pa->Jette(E); }
	}
}

void AMobaPaysage::Ciel(float J, bool bG, float Dt)
{
	bSousTerre = bG; CielT -= Dt; auto L = [](float A, float B, float X) { return FMobaGraine::Lisse(A, B, X); };
	const float Lever = L(0.19f, 0.27f, J) * (1 - L(0.73f, 0.81f, J)); Nuit = bG ? 1.f : 1 - Lever; if (CielT > 0) { return; } CielT = 0.10f;
	const float Haut = L(0.22f, 0.42f, J) * (1 - L(0.58f, 0.78f, J)), Dore = Lever * (1 - Haut);
	if (Soleil)
	{
		const bool bLune = Lever < 0.04f; const float Part = FMath::Clamp((J - 0.2f) / 0.6f, 0.f, 1.f), F = bLune ? 0.34f * (1 - Lever / 0.04f) : FMath::Lerp(0.f, 1.30f, L(0.04f, 0.75f, Lever));
		Soleil->SetWorldRotation(bLune ? FRotator(-52, -118, 0) : FRotator(FMath::Lerp(-30.f, -56.f, Haut), FMath::Lerp(-160.f, -76.f, Part), 0)); Soleil->SetIntensity(bG ? 0.f : Lune0 * F);
		Soleil->SetLightColor(bLune ? FLinearColor(0.42f, 0.56f, 1.f) : FMath::Lerp(FLinearColor(1.f, 0.95f, 0.88f), FLinearColor(1.f, 0.52f, 0.24f), Dore));
	}
	if (Voute) { Voute->SetIntensity(Voute0 * (bG ? 0.72f : FMath::Lerp(0.42f, 1.05f, Lever))); Voute->SetLightColor(bG ? FLinearColor(0.72f, 0.74f, 1.f) : FMath::Lerp(FLinearColor(0.50f, 0.62f, 1.f), FLinearColor(1.f, 0.78f, 0.58f), Lever)); }
	if (Brume) { Brume->SetFogInscatteringColor(bG ? FLinearColor(0.0005f, 0.0008f, 0.0015f) : FMath::Lerp(FLinearColor(0.0015f, 0.0035f, 0.0090f), FMath::Lerp(FLinearColor(0.012f, 0.022f, 0.032f), FLinearColor(0.050f, 0.024f, 0.016f), Dore), Lever)); }
}