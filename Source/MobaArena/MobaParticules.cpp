#include "MobaParticules.h"
#include "MobaMiroir.h"
#include "MobaReglages.h"
#include "MobaVision.h"
#include "MobaGameMode.h"
#include "MobaArena.h"
#include "MobaCartes.h"
#include "MobaCreatures.h"
#include "MobaData.h"
#include "MobaHero.h"
#include "MobaWorld.h"
#include "Components/HierarchicalInstancedStaticMeshComponent.h"
#include "Components/PointLightComponent.h"
#include "Engine/PointLight.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Materials/MaterialInterface.h"
#include "Misc/App.h"

namespace
{
	float Al(float A, float B) { return FMath::FRandRange(A, B); }
	bool Chance(float P) { return FMath::FRand() < P; }
	FVector Rond(float R) { const float A = Al(0, UE_TWO_PI); return FVector(FMath::Cos(A) * R, FMath::Sin(A) * R, 0); }
	FLinearColor Teinte(const FLinearColor& C, float K) { return FLinearColor(C.R * K, C.G * K, C.B * K); }
	const FLinearColor Suie(0.030f, 0.026f, 0.026f), Terre(0.13f, 0.105f, 0.085f), Roc(0.21f, 0.20f, 0.22f), Violet(0.095f, 0.038f, 0.150f);

	UInstancedStaticMeshComponent* Lot(AActor* A, FName Nom, int32 Ordre)
	{
		UInstancedStaticMeshComponent* I = A->CreateDefaultSubobject<UInstancedStaticMeshComponent>(Nom);
		I->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		I->SetCanEverAffectNavigation(false);
		I->SetCastShadow(false);
		I->bReceivesDecals = false;
		I->bDisableCollision = true;
		I->TranslucencySortPriority = Ordre;
		I->SetupAttachment(A->GetRootComponent());
		return I;
	}
}

// ---------------------------------------------------------------- Moteur
AMobaParticules::AMobaParticules()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.TickGroup = TG_PostUpdateWork;
	RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
	Fixe = Lot(this, TEXT("Fixe"), 1);
	Vif = Lot(this, TEXT("Vif"), 2);
}

AMobaParticules* AMobaParticules::Get(const UObject* Ctx)
{
	static TWeakObjectPtr<AMobaParticules> Garde;
	UWorld* W = Ctx ? Ctx->GetWorld() : nullptr;
	if (!W || !W->IsGameWorld() || !FApp::CanEverRender()) { return nullptr; }
	if (Garde.IsValid() && Garde->GetWorld() == W) { return Garde.Get(); }
	for (TActorIterator<AMobaParticules> It(W); It; ++It) { Garde = *It; return *It; }
	Garde = W->SpawnActor<AMobaParticules>();
	return Garde.Get();
}

void AMobaParticules::BeginPlay()
{
	Super::BeginPlay();
	UStaticMesh* M = Moba::Mesh(TEXT("SM_Quad"));
	UMaterialInterface* Mat = Moba::Material(TEXT("M_Particule"));
	if (!M || !Mat) { UE_LOG(LogMoba, Warning, TEXT("particules : carre ou matiere introuvable")); return; }
	for (UInstancedStaticMeshComponent* I : { Vif.Get(), Fixe.Get() }) { I->SetStaticMesh(M); I->SetMaterial(0, Mat); I->SetNumCustomDataFloats(NF); }
	// Toutes les instances couvrent la carte entiere : leur vraie place est dans leurs donnees, le materiau les y porte
	TArray<FTransform> T; T.Init(FTransform(FQuat::Identity, FVector::ZeroVector, FVector(180, 150, 40)), MaxVif);
	Vif->AddInstances(T, false, false);
	bPret = true;
	Ambiance();
	const int32 N = Boucles.Num() / NF;
	if (N > 0)
	{
		T.SetNum(0); T.Init(FTransform(FQuat::Identity, FVector::ZeroVector, FVector(180, 150, 40)), N);
		Fixe->AddInstances(T, false, false);
		Fixe->SetCustomData(0, N - 1, Boucles, true);
	}
	UE_LOG(LogMoba, Display, TEXT("particules : %d en boucle, %d places vives ; lot fixe : mobilite %d, mesh %s, matiere %s, nombres %d, instances %d, rendu %d, etendue %s"), N, MaxVif, (int32)Fixe->Mobility, *GetNameSafe(Fixe->GetStaticMesh()), *GetNameSafe(Fixe->GetMaterial(0)), Fixe->NumCustomDataFloats, Fixe->GetInstanceCount(), Fixe->IsRenderStateCreated(), *Fixe->Bounds.BoxExtent.ToString());
}

void AMobaParticules::Ecrit(const FMobaGrain& G, TArray<float>& Out, bool bBoucle) const
{
	const float Naissance = bBoucle ? -Al(0, 1) * G.Vie : (float)GetWorld()->GetTimeSeconds() + G.Retard;
	// Chaque image remplit plus ou moins sa case : on ramene toutes les tailles a ce que l'oeil voit
	float K = 1, Long = 1;
	switch (G.Image)
	{
	case Img::Lueur: K = FMath::GetMappedRangeValueClamped(FVector2f(8, 40), FVector2f(2.5f, 1.f), FMath::Max(G.T0, G.T1)); break;
	case Img::Etoile: K = FMath::GetMappedRangeValueClamped(FVector2f(14, 60), FVector2f(1.9f, 1.f), FMath::Max(G.T0, G.T1)); break;
	case Img::Trait: K = 3.4f; Long = 0.55f; break;
	case Img::Eclat: case Img::Flamme: case Img::Feuille: case Img::Plume: K = 1.45f; break;
	default: break;
	}
	const float D[NF] = {
		(float)G.P.X, (float)G.P.Y, (float)G.P.Z, (float)G.V.X, (float)G.V.Y, (float)G.V.Z,
		Naissance, bBoucle ? -G.Vie : G.Vie, G.Grav, G.T0 * K, G.T1 * K, G.Frein, G.C.R, G.C.G, G.C.B,
		G.Image + FMath::Clamp(G.Add, 0.f, 1.f) * 0.9f, (float)G.Pose, G.Etire * Long, G.Rot, G.Tour, G.Opac, G.Remous, G.JeuXY, G.JeuZ };
	Out.Append(D, NF);
}

/** Un sort se lit a sa forme et a sa couleur, pas a son eclat : rien ne depasse la pleine lumiere, les halos retrecissent, les traits s'affinent sans raccourcir. */
bool AMobaParticules::Adoucit(FMobaGrain& G)
{
	if (G.Add < 0.3f) { G.Opac *= 0.70f; G.T0 *= 0.86f; G.T1 *= 0.86f; return true; }      // fumee, terre, encre
	const bool bMenu = FMath::Max(G.T0, G.T1) < 20; if (bMenu && G.Pose != Pose::Sol && (G.Image == Img::Trait || G.Image == Img::Etoile || G.Image == Img::Lueur) && Chance(0.34f)) { return false; }
	const float Mx = FMath::Max3(G.C.R, G.C.G, G.C.B), K = FMath::Min(1.f, 0.92f / (0.55f + 0.75f * Mx)), L = (G.C.R * 0.30f + G.C.G * 0.59f + G.C.B * 0.11f) * K;
	G.C = FLinearColor(FMath::Lerp(G.C.R * K, L, 0.10f), FMath::Lerp(G.C.G * K, L, 0.10f), FMath::Lerp(G.C.B * K, L, 0.10f)); float T = 1, O = 1;
	switch (G.Image)
	{
	case Img::Lueur: T = bMenu ? 0.72f : 0.66f; O = bMenu ? 0.80f : 0.42f; break;
	case Img::Etoile: T = bMenu ? 0.72f : 0.58f; O = bMenu ? 0.85f : 0.55f; break;
	case Img::Trait: case Img::Eclair: T = 0.58f; G.Etire /= 0.70f; O = G.Pose == Pose::Sol ? 0.42f : 0.80f; break;
	case Img::Flamme: T = 0.78f; O = 0.80f; break;
	case Img::Eclat: case Img::Feuille: case Img::Plume: T = 0.80f; O = 0.85f; break;
	case Img::Entaille: O = 0.55f; break;
	case Img::Onde: O = 0.70f; break;
	case Img::Fissure: O = 0.28f; break;
	case Img::Rune: case Img::Spirale: case Img::Cercle: T = bMenu ? 0.80f : 1.f; O = bMenu ? 0.75f : (G.Image == Img::Spirale ? 0.22f : 0.30f); break;
	default: O = 0.7f; break;
	}
	if (G.Pose == Pose::Sol && G.Image != Img::Onde) { O *= FMath::Clamp(190.f / FMath::Max3(1.f, G.T0, G.T1), 0.28f, 1.f); }      // un grand dessin a de gros traits : il palit
	if (G.Pose != Pose::Sol || G.Image == Img::Lueur) { G.T0 *= T; G.T1 *= T; } G.Opac *= O; return true;
}

void AMobaParticules::Jette(const FMobaGrain& Brut)
{
	if (!bPret || Tampon.Num() >= MaxVif * NF) { return; } FMobaGrain G0 = Brut; if (Doux > 0 && !Adoucit(G0)) { return; }
	if (const AMobaGameMode* Gm = AMobaGameMode::Get(this)) { if (Gm->IsPlaying() && Gm->Vision && !Gm->Vision->Eteinte() && !Gm->Vision->Voit(0, G0.P, true)) { return; } }
	if (Porte.IsNearlyZero()) { Ecrit(G0, Tampon, false); return; }
	FMobaGrain G = G0; G.V += Porte;
	if (G.Image == Img::Flamme) { G.Pose = Pose::Face; }        // une flamme reste droite meme si on court
	Ecrit(G, Tampon, false);
}
void AMobaParticules::Boucle(const FMobaGrain& G, const AActor* Foyer) { if (Foyer) { Foyers.FindOrAdd(Foyer).Add(Boucles.Num() / NF); } Ecrit(G, Boucles, true); }

void AMobaParticules::Allume(const AActor* Foyer, bool bAllume)
{
	const TArray<int32>* L = Foyers.Find(Foyer);
	if (!L || !bPret) { return; }
	for (int32 I : *L) { Fixe->SetCustomDataValue(I, 20, bAllume ? Boucles[I * NF + 20] : 0.f, false); }
	Fixe->MarkRenderStateDirty();
}

void AMobaParticules::Tick(float Dt)
{
	Super::Tick(Dt);
	if (Fixe->IsVisible() == MobaOpt::Oui(EOpt::SansAmbiance)) { Fixe->SetVisibility(!MobaOpt::Oui(EOpt::SansAmbiance)); }
	int32 N = Tampon.Num() / NF, De = 0;
	while (N > 0)
	{
		const int32 K = FMath::Min(N, MaxVif - Tete);
		Vif->SetCustomData(Tete, Tete + K - 1, MakeArrayView(Tampon.GetData() + De * NF, K * NF), false);
		Tete = (Tete + K) % MaxVif; De += K; N -= K;
	}
	if (De > 0) { Vif->MarkRenderInstancesDirty(); }
	Tampon.Reset();
	Vacille(Dt);
	static const bool bVitrine = FString(FCommandLine::Get()).Contains(TEXT("MobaVitrine"));
	if (bVitrine) { Vitrine(Dt); }
}

/** Essais (-MobaVitrine) : tous les effets cote a cote sur la voie du bas, une colonne par champion. */
void AMobaParticules::Vitrine(float Dt)
{
	VitrineT += Dt;
	static float Prochain = 0, File = 0; static int32 Tour = 0;
	const float T = VitrineT; const bool bBat = T > Prochain; if (bBat) { Prochain = T + 0.8f; ++Tour; }
	const bool bFile = T > File; if (bFile) { File = T + 0.026f; }
	static int32 Premier = 0; static const bool bLu = FParse::Value(FCommandLine::Get(), TEXT("MobaVitrine="), Premier);
	for (int32 k = 0; k < 6; ++k)
	{
		const int32 i = FMath::Min(Premier + k, Moba::Heroes().Num() - 1); const FLinearColor C = Moba::Heroes()[i].Abilities[0].Color; const float X = -1500 + k * 400.f; const FVector O(X, 2300, 0), Dir(0, -1, 0);
		if (bBat)
		{
			MobaFlux::Onde(this, i + 1, O + FVector(0, -330, 0), 165, C, Tour % 3 == 0);
			MobaFlux::Impact(this, i + 1, FVector(X - 90, 2360, Moba::FloorZ(this, O) + 90), Dir, C, 1.1f);
			MobaFlux::Coup(this, FVector(X + 90, 2360, Moba::FloorZ(this, O) + 90), Dir, Moba::Heroes()[i].Accent, 1.f);
			MobaFlux::Clic(this, FVector(X, 2830, 0), k % 2 ? FLinearColor(1, 0.13f, 0.07f) : FLinearColor(0.35f, 1.0f, 0.55f), 46);
		}
		if (bFile) { const float U = FMath::Fmod(T, 0.6f) / 0.6f; MobaFlux::Sillage(this, i + 1, FVector(X - 170 + 340 * U, 2620, Moba::FloorZ(this, O) + 90), FVector(1, 0, 0), C, 1.2f); }
	}
}

void AMobaParticules::Vacille(float Dt)
{
	VacilleT += Dt;
	if (VacilleT < 0.05f) { return; }
	VacilleT = 0;
	const float T = (float)GetWorld()->GetTimeSeconds();
	for (int32 i = 0; i < Feux.Num(); ++i)
	{
		if (Feux[i]) { Feux[i]->SetIntensity(Force[i] * (0.90f + 0.13f * FMath::PerlinNoise1D(T * 2.6f + i * 7.3f) + 0.11f * FMath::PerlinNoise1D(T * 7.5f + i * 3.1f))); }
	}
}

// ---------------------------------------------------------------- Ambiance de la carte
void AMobaParticules::Ambiance()
{
	FMath::RandInit(4711);
	UWorld* W = GetWorld();
	for (TActorIterator<AMobaScenery> It(W); It; ++It)
	{
		for (UHierarchicalInstancedStaticMeshComponent* B : It->Batches)
		{
			if (!B || !B->GetStaticMesh()) { continue; }
			const FString Nom = B->GetStaticMesh()->GetName(), Mat = B->GetMaterial(0) ? B->GetMaterial(0)->GetName() : FString();
			const bool bFeu = Nom == TEXT("SM_Flamme");
			if (!bFeu) { continue; }
			const FLinearColor Feu = Mat.Contains(TEXT("Bleu")) ? FLinearColor(0.10f, 0.42f, 1.5f) : (Mat.Contains(TEXT("Rouge")) ? FLinearColor(1.6f, 0.13f, 0.06f) : FLinearColor(1.7f, 0.52f, 0.10f));
			for (int32 i = 0; i < B->GetInstanceCount(); ++i)
			{
				FTransform T; B->GetInstanceTransform(i, T, true);
				const FVector P = T.GetLocation(); const float S = (float)T.GetScale3D().X;
				FMobaGrain G;
				G.P = P + FVector(0, 0, 34 * S); G.Vie = Al(0.9f, 1.4f); G.T0 = 60 * S; G.T1 = 76 * S; G.C = Teinte(Feu, 0.50f); G.Image = Img::Lueur; G.Opac = 0.38f;
				Boucle(G);                                       // halo qui respire
				for (int32 k = 0; k < 3; ++k)                    // trois braises, pas plus
				{
					G = FMobaGrain(); G.P = P + FVector(0, 0, 22 * S); G.V = FVector(Al(-16, 16), Al(-16, 16), Al(55, 110)) * S; G.Vie = Al(1.3f, 2.4f); G.Frein = 0.25f; G.Remous = Al(14, 30);
					G.T0 = Al(2.4f, 4.2f); G.T1 = 0.8f; G.C = Teinte(Feu, 3.0f); G.Image = Img::Lueur; G.JeuXY = 13 * S; G.JeuZ = 8;
					Boucle(G);
				}
			}
		}
	}
	// Brume basse dans la jungle : quelques nappes pales, rien d'autre ne flotte sur la carte
	int32 NBrume = 0;
	for (int32 i = 0; i < 900 && NBrume < 36; ++i)
	{
		const FVector Q(Al(-4300, 4300), Al(-3900, 3500), 300); const float Z = Moba::FloorZ(this, Q);
		if (Z < 60 || Z > 175) { continue; }
		++NBrume;
		FMobaGrain G; G.P = FVector(Q.X, Q.Y, Z + Al(28, 60)); G.V = FVector(Al(8, 20), Al(-8, 8), 0); G.Vie = Al(9, 15); G.T0 = Al(160, 210); G.T1 = Al(240, 330); G.C = FLinearColor(0.095f, 0.110f, 0.130f); G.Image = Img::Poussiere; G.Add = 0; G.Opac = Al(0.10f, 0.17f); G.Rot = Al(0, 6); G.Tour = Al(-0.06f, 0.06f); G.JeuXY = 120; G.Etire = 0.6f;
		Boucle(G);
	}
	// Ames egarees : lueurs pales qui errent dans le vide autour de la carte et au fond du gouffre
	for (int32 i = 0, n = 0; i < 900 && n < 14; ++i)
	{
		const FMobaCarte& Ca = Moba::Carte(); const FVector Q(Al(Ca.Min.X, Ca.Max.X), Al(Ca.Min.Y, Ca.Max.Y), 300); const float Z = Moba::FloorZ(this, Q);
		if (Z > -60) { continue; }
		++n;
		const FVector V = Rond(Al(26, 70)) + FVector(0, 0, Al(-4, 14)); const float Vie = Al(7, 13), Zame = Al(-170, -40);
		for (int32 k = 0; k < 3; ++k)                            // une tete et deux voiles qui la suivent
		{
			FMobaGrain G; G.P = FVector(Q.X, Q.Y, Zame) - V * k * 0.30f; G.V = V; G.Vie = Vie; G.T0 = k ? 30.f - k * 5 : 16.f; G.T1 = G.T0 * 0.8f; G.Pose = k ? Pose::File : Pose::Face; G.Etire = k ? 2.6f : 1.f; G.C = Q.X < 0 ? FLinearColor(0.16f, 0.95f, 0.80f) : FLinearColor(0.55f, 0.35f, 1.1f); G.Image = Img::Lueur; G.Opac = k ? 0.42f - 0.12f * k : 1.f;
			Boucle(G);
		}
	}
	// Les lampes chaudes sont des feux : elles vacillent
	for (TActorIterator<APointLight> It(W); It; ++It)
	{
		UPointLightComponent* L = Cast<UPointLightComponent>(It->GetLightComponent());
		const FLinearColor C = L ? FLinearColor(L->LightColor) : FLinearColor::Black;
		if (L && C.R > C.B * 1.8f && C.G > C.B) { Feux.Add(L); Force.Add(L->Intensity); }
	}
	const int32 NDecor = Boucles.Num() / NF;
	// Cristaux : poussiere de lumiere qui monte, couleur de l'equipe
	auto Cristal = [this](const AActor* A, const FVector& P, const FLinearColor& C, float R, float H, int32 N)
	{
		for (int32 k = 0; k < N; ++k)
		{
			FMobaGrain G; G.P = P + FVector(0, 0, H * 0.35f); G.V = FVector(0, 0, Al(0.35f, 0.75f) * H); G.Vie = Al(1.6f, 3.2f); G.Remous = R * 0.35f; G.T0 = Al(4.5f, 9.f); G.T1 = 1.6f; G.C = Teinte(C, Al(2.2f, 3.6f)) + FLinearColor(0.25f, 0.25f, 0.25f, 0); G.Image = k % 4 == 0 ? Img::Etoile : Img::Lueur; G.JeuXY = R; G.JeuZ = H * 0.45f;
			if (G.Image == Img::Etoile) { G.T0 *= 2.6f; G.Rot = Al(-0.3f, 0.3f); }
			Boucle(G, A);
		}
	};
	for (TActorIterator<AMobaStructure> It(W); It; ++It)
	{
		const bool bTour = It->Kind == EMobaKind::Turret, bNexus = It->Kind == EMobaKind::Nexus;
		Cristal(*It, It->Ground() + FVector(0, 0, bTour ? 330 : 70), Moba::TeamColor(It->Team), bNexus ? 120 : (bTour ? 46 : 62), bNexus ? 260 : 130, bNexus ? 9 : (bTour ? 2 : 4));
	}
	for (TActorIterator<AMobaFountain> It(W); It; ++It) { Cristal(*It, It->GetActorTransform().TransformPosition(FVector(-494, 0, 500)), Moba::TeamColor(It->Team), 70, 170, 4); }
	for (TActorIterator<AMobaAltar> It(W); It; ++It) { Cristal(*It, It->GetActorLocation() + FVector(0, 0, 110), FLinearColor(0.55f, 0.50f, 1.0f), 90, 220, 4); }
	for (TActorIterator<AMobaRelic> It(W); It; ++It) { Cristal(*It, It->GetActorLocation() + FVector(0, 0, 40), FLinearColor(0.25f, 1.0f, 0.55f), 80, 130, 5); }
	UE_LOG(LogMoba, Display, TEXT("particules : decor %d, cristaux %d, foyers %d, feux %d"), NDecor, Boucles.Num() / NF - NDecor, Foyers.Num(), Feux.Num());
	FMath::RandInit((int32)FPlatformTime::Cycles());
}

// ---------------------------------------------------------------- Recettes
#define SORT MOTEUR; const AMobaParticules::FDoux Douceur(M);
#define MOTEUR if (Moba::GServeur || FMuet::N > 0) { return; } AMobaParticules* M = AMobaParticules::Get(Ctx); if (!M) { return; }

namespace
{
	void Flash(AMobaParticules* M, const FVector& P, const FLinearColor& C, float T, float Vie, float Opac = 1)
	{
		FMobaGrain G; G.P = P; G.C = C; G.T0 = T * 0.55f; G.T1 = T; G.Vie = Vie; G.Image = Img::Lueur; G.Opac = Opac; M->Jette(G);
	}
	/** Etincelles projetees ; Dir nul : dans tous les sens. */
	void Gerbe(AMobaParticules* M, const FVector& P, const FVector& Dir, int32 N, float Vit, const FLinearColor& C, float T, float Grav = 500)
	{
		for (int32 i = 0; i < N; ++i)
		{
			FMobaGrain G; G.P = P; G.V = (FVector(Al(-1, 1), Al(-1, 1), Al(-0.2f, 1.1f)).GetSafeNormal() + Dir * 1.3f).GetSafeNormal() * Vit * Al(0.45f, 1.15f);
			G.Vie = Al(0.22f, 0.5f); G.Grav = Grav; G.Frein = 2.6f; G.T0 = T * Al(0.7f, 1.2f); G.T1 = T * 0.2f; G.C = Teinte(C, 1.8f); G.Image = Img::Trait; G.Pose = Pose::File; G.Etire = 3.2f; M->Jette(G);
		}
	}
	void Bouffee(AMobaParticules* M, const FVector& P, const FVector& V, const FLinearColor& C, float T0, float T1, float Vie, float Opac, bool bDouce = false)
	{
		FMobaGrain G; G.P = P; G.V = V; G.C = C; G.T0 = T0; G.T1 = T1; G.Vie = Vie; G.Frein = 2.2f; G.Image = bDouce ? Img::Poussiere : Img::Fumee; G.Add = 0; G.Opac = Opac; G.Rot = Al(0, 6.28f); G.Tour = Al(-0.8f, 0.8f); M->Jette(G);
	}
	void Eclats(AMobaParticules* M, const FVector& P, int32 N, float R, float Vit, const FLinearColor& C, float T, float Add)
	{
		for (int32 i = 0; i < N; ++i)
		{
			const FVector D = Rond(1);
			FMobaGrain G; G.P = P + D * R * Al(0.2f, 1.f); G.V = D * Vit * Al(0.3f, 1.f) + FVector(0, 0, Vit * Al(0.7f, 1.5f)); G.Grav = 1150; G.Vie = Al(0.45f, 0.8f); G.T0 = T * Al(0.6f, 1.3f); G.T1 = G.T0 * 0.6f; G.C = Teinte(C, Al(0.7f, 1.3f)); G.Image = Img::Eclat; G.Add = Add; G.Rot = Al(0, 6.28f); G.Tour = Al(-9, 9); M->Jette(G);
		}
	}
	void Flammes(AMobaParticules* M, const FVector& P, int32 N, float R, const FLinearColor& C, float T, float Monte)
	{
		for (int32 i = 0; i < N; ++i)
		{
			FMobaGrain G; G.P = P + Rond(R * FMath::Sqrt(FMath::FRand())); G.V = FVector(Al(-20, 20), Al(-20, 20), Monte * Al(0.6f, 1.2f)); G.Vie = Al(0.28f, 0.55f); G.T0 = T * Al(0.7f, 1.2f); G.T1 = T * 0.25f; G.C = Teinte(C, 1.15f); G.Image = Img::Flamme; G.Pose = Pose::File; G.Etire = 1.35f; G.Add = 0.85f; M->Jette(G);
		}
	}
	void Scintille(AMobaParticules* M, const FVector& P, int32 N, float R, const FLinearColor& C, float T, float Monte)
	{
		for (int32 i = 0; i < N; ++i)
		{
			FMobaGrain G; G.P = P + Rond(R * FMath::Sqrt(FMath::FRand())) + FVector(0, 0, Al(0, 30)); G.V = FVector(0, 0, Monte * Al(0.4f, 1.2f)); G.Vie = Al(0.4f, 0.9f); G.Retard = Al(0, 0.15f); G.T0 = T * Al(0.6f, 1.3f); G.T1 = T * 0.15f; G.C = Teinte(C, 1.9f); G.Image = Img::Etoile; G.Rot = Al(-0.4f, 0.4f); G.Remous = 18; M->Jette(G);
		}
	}
	FMobaGrain Sol(const FVector& P, float R, const FLinearColor& C, int32 Image, float Vie, float Opac)
	{
		FMobaGrain G; G.P = FVector(P.X, P.Y, P.Z + 7); G.T0 = R * 0.35f; G.T1 = R; G.C = C; G.Image = Image; G.Pose = Pose::Sol; G.Vie = Vie; G.Opac = Opac; G.Rot = Al(0, 6.28f); return G;
	}
	/** Croissant de lame a plat, qui tourne d'un demi-tour. */
	void Lame(AMobaParticules* M, const FVector& P, float Cap, float R, const FLinearColor& C, float Vie, float Tour, float Retard = 0)
	{
		FMobaGrain G; G.P = P; G.C = Teinte(C, 1.7f); G.Image = Img::Entaille; G.Pose = Pose::Sol; G.T0 = R * 0.78f; G.T1 = R * 1.05f; G.Vie = Vie; G.Rot = Cap; G.Tour = Tour; G.Retard = Retard; M->Jette(G);
	}

	/** Matiere propre a chacun des champions 6 a 89 (styles 7 a 90) : N grains autour de P, lances selon V. Fil, sable, encre, givre... c'est elle qui rend un sort reconnaissable. */
	void Matiere(AMobaParticules* M, int32 Style, const FVector& P, const FVector& V, const FLinearColor& C, int32 N, float R, float T)
	{
		for (int32 i = 0; i < N; ++i)
		{
			FMobaGrain G; G.P = P + Rond(R * FMath::Sqrt(FMath::FRand())) + FVector(0, 0, Al(-0.15f, 0.25f) * R); G.V = V * Al(0.5f, 1.2f) + FVector(Al(-1, 1), Al(-1, 1), Al(-0.2f, 1)) * (30 + V.Size() * 0.45f); G.Frein = 1.8f; G.Rot = Al(0, 6.28f); const float A = FMath::FRand();
			auto Fais = [&](int32 Im, const FLinearColor& Col, float T0, float T1, float Vie, float Add) { G.Image = Im; G.C = Col; G.T0 = T0 * T * Al(0.75f, 1.2f); G.T1 = T1 * T; G.Vie = Vie * Al(0.8f, 1.25f); G.Add = Add; };
			auto File = [&](float E) { G.Pose = Pose::File; G.Etire = E; };
			auto Nuage = [&](const FLinearColor& Col, float T0, float T1, float Vie, float Op) { Fais(Img::Poussiere, Col, T0, T1, Vie, 0); G.Opac = Op; G.V *= 0.5f; G.Tour = Al(-0.8f, 0.8f); };
			switch (Style)
			{
			case 7: if (A < 0.7f) { Fais(Img::Trait, FLinearColor(1.7f, 0.10f, 0.08f), 4.5f, 3, 0.45f, 0.9f); File(8); G.Remous = 26; } else { Fais(Img::Cercle, FLinearColor(1.1f, 0.75f, 0.25f), 6, 5, 0.6f, 0.6f); G.Grav = 500; } break;      // Odile : fil rouge et boutons
			case 8: if (A < 0.55f) { Fais(Img::Etoile, FLinearColor(1.5f, 1.35f, 0.8f), 13, 2, 0.7f, 1); G.V *= 0.6f; } else if (A < 0.8f) { Fais(Img::Trait, Teinte(C, 1.5f), 3.2f, 1, 0.5f, 1); File(7); } else { Nuage(FLinearColor(0.045f, 0.05f, 0.17f), 16, 44, 0.7f, 0.55f); } break;      // Nerys : constellations
			case 9: if (A < 0.55f) { Fais(Img::Trait, FLinearColor(2.0f, 0.95f, 0.25f), 4, 1, 0.4f, 1); File(3.5f); G.Grav = 700; } else if (A < 0.75f) { Fais(Img::Eclat, FLinearColor(0.42f, 0.24f, 0.12f), 7, 6, 0.6f, 0); G.Grav = 900; G.Tour = Al(-9, 9); } else { Nuage(FLinearColor(0.36f, 0.37f, 0.37f), 14, 46, 0.8f, 0.34f); G.V.Z += 50; } break;      // Tobrek : etincelles, rivets, vapeur
			case 10: if (A < 0.45f) { Nuage(FLinearColor(0.10f, 0.19f, 0.02f), 12, 40, 0.8f, 0.6f); } else if (A < 0.75f) { Fais(Img::Lueur, FLinearColor(0.95f, 1.7f, 0.16f), 6, 3, 0.6f, 1); G.Grav = 420; } else { Fais(Img::Eclat, FLinearColor(0.09f, 0.04f, 0.13f), 6, 5, 0.6f, 0); G.Remous = 60; G.Tour = Al(-8, 8); } break;      // Xhal : fiel et essaim
			case 11: if (A < 0.6f) { Fais(Img::Trait, FLinearColor(0.5f, 1.15f, 2.0f), 4, 1, 0.35f, 1); File(5); } else { Fais(Img::Eclat, FLinearColor(1.7f, 1.15f, 0.35f), 6, 3, 0.55f, 0.9f); G.Grav = 260; G.Tour = Al(-7, 7); } break;      // Lior : eclairs bleus, paillettes d'or
			case 12: { static const FLinearColor Verre[4] = { FLinearColor(1.5f, 0.22f, 0.16f), FLinearColor(0.25f, 0.65f, 1.6f), FLinearColor(1.6f, 1.15f, 0.25f), FLinearColor(0.3f, 1.3f, 0.55f) }; Fais(Img::Eclat, Verre[FMath::RandRange(0, 3)], 10, 6, 0.65f, 0.75f); G.Grav = 520; G.Tour = Al(-6, 6); break; }      // Isaure : eclats de vitrail
			case 13: if (A < 0.4f) { Fais(Img::Flamme, FLinearColor(0.25f, 1.35f, 0.62f), 13, 4, 0.6f, 0.9f); G.V = G.V * 0.4f + FVector(0, 0, 60); File(1.4f); } else if (A < 0.7f) { Nuage(FLinearColor(0.09f, 0.15f, 0.12f), 18, 56, 0.9f, 0.5f); } else { Fais(Img::Lueur, FLinearColor(0.4f, 0.75f, 0.7f), 4, 2, 0.6f, 0.8f); G.Grav = 700; } break;      // Brannoc : feux follets et eau noire
			case 14: if (A < 0.4f) { Fais(Img::Feuille, FLinearColor(0.45f, 0.62f, 0.55f), 8, 7, 0.9f, 0.2f); G.Remous = 34; G.Tour = Al(-4, 4); } else if (A < 0.75f) { Fais(Img::Lueur, FLinearColor(0.95f, 1.2f, 1.6f), 5, 1, 0.7f, 1); } else { Nuage(FLinearColor(0.26f, 0.32f, 0.38f), 14, 44, 0.7f, 0.35f); } break;      // Ysra : feuilles de lune
			case 15: if (A < 0.62f) { Fais(Img::Fumee, FLinearColor(0.012f, 0.010f, 0.014f), 11, 32, 0.55f, 0); G.Opac = 0.85f; G.Tour = Al(-1, 1); } else { Fais(Img::Eclat, A < 0.85f ? FLinearColor(0.02f, 0.015f, 0.02f) : FLinearColor(1.3f, 0.05f, 0.08f), 6, 3, 0.5f, A < 0.85f ? 0.f : 0.7f); G.Grav = 800; } break;      // Ravane : encre
			case 16: if (A < 0.7f) { Fais(Img::Trait, FLinearColor(0.85f, 1.15f, 1.5f), 3.5f, 1.5f, 0.4f, 0.8f); File(11); G.Remous = 30; } else { Fais(Img::Spirale, FLinearColor(0.55f, 0.75f, 1.0f), 17, 30, 0.4f, 0.6f); G.Opac = 0.5f; G.Tour = 9; } break;      // Corvan : vent
			case 17: if (A < 0.55f) { Fais(Img::Eclat, i % 2 ? FLinearColor(0.72f, 0.68f, 0.58f) : FLinearColor(0.06f, 0.06f, 0.07f), 9, 7, 0.65f, 0); G.Grav = 950; G.Tour = Al(-8, 8); } else if (A < 0.8f) { Nuage(FLinearColor(0.44f, 0.41f, 0.35f), 14, 48, 0.7f, 0.4f); } else { Fais(Img::Etoile, FLinearColor(1.7f, 1.2f, 0.4f), 10, 2, 0.5f, 1); } break;      // Regnault : marbre blanc et noir
			case 18: if (A < 0.55f) { Fais(Img::Plume, i % 3 ? FLinearColor(0.42f, 0.36f, 0.28f) : FLinearColor(0.25f, 1.2f, 0.85f), 10, 8, 0.95f, i % 3 ? 0.1f : 0.8f); G.Grav = 90; G.Remous = 26; G.Tour = Al(-4, 4); } else { Fais(Img::Trait, FLinearColor(0.35f, 1.5f, 1.05f), 3.4f, 1, 0.4f, 0.9f); File(9); } break;      // Aldrun : plumes et bourrasque
			case 19: if (A < 0.4f) { Fais(Img::Flamme, FLinearColor(1.8f, 0.45f, 0.24f), 13, 4, 0.35f, 0.9f); File(1.4f); } else if (A < 0.7f) { Fais(Img::Trait, FLinearColor(2.0f, 0.75f, 0.35f), 4, 1, 0.4f, 1); File(4); G.Grav = 500; } else { Nuage(FLinearColor(0.14f, 0.12f, 0.12f), 13, 46, 0.9f, 0.5f); G.V.Z += 40; } break;      // Marla : poudre a canon
			case 20: if (A < 0.55f) { Fais(Img::Etoile, FLinearColor(1.35f, 1.5f, 1.8f), 11, 2, 0.45f, 1); } else if (A < 0.8f) { Fais(Img::Eclat, FLinearColor(0.95f, 1.0f, 1.15f), 6, 4, 0.5f, 0.6f); G.Grav = 700; G.Tour = Al(-9, 9); } else { Nuage(FLinearColor(0.05f, 0.05f, 0.08f), 14, 42, 0.6f, 0.55f); } break;      // Silas : argent et nuit
			case 21: if (A < 0.55f) { Nuage(FLinearColor(0.42f, 0.29f, 0.14f), 10, 36, 0.6f, 0.42f); } else { Fais(Img::Lueur, FLinearColor(1.8f, 1.05f, 0.25f), 4, 1, 0.55f, 1); G.Grav = 200; G.Remous = 24; } break;      // Zaia : sable et or
			case 22: if (A < 0.45f) { Nuage(FLinearColor(0.24f, 0.22f, 0.02f), 11, 38, 0.8f, 0.5f); } else if (A < 0.75f) { Fais(Img::Cercle, FLinearColor(1.0f, 0.95f, 0.15f), 6, 9, 0.55f, 0.7f); G.V.Z += 40; } else { Fais(Img::Trait, FLinearColor(1.7f, 0.8f, 0.10f), 3.2f, 2, 0.4f, 0.8f); File(4); G.Grav = 400; } break;      // Oubok : bulles de venin
			case 23: if (A < 0.6f) { Fais(Img::Eclat, FLinearColor(0.65f, 1.15f, 1.45f), 10, 6, 0.6f, 0.65f); G.Grav = 650; G.Tour = Al(-7, 7); } else { Nuage(FLinearColor(0.42f, 0.50f, 0.56f), 14, 50, 0.8f, 0.36f); } break;      // Hilda : givre
			case 24: { static const FLinearColor Pl[3] = { FLinearColor(0.12f, 0.95f, 0.50f), FLinearColor(0.10f, 0.65f, 0.95f), FLinearColor(1.2f, 0.20f, 0.10f) }; if (A < 0.55f) { Fais(Img::Plume, Pl[FMath::RandRange(0, 2)], 10, 7, 0.75f, 0.45f); G.Grav = 160; G.Tour = Al(-5, 5); } else { Fais(Img::Lueur, FLinearColor(0.35f, 1.6f, 0.8f), 5, 1, 0.5f, 1); } break; }      // Itzel : plumes de quetzal, jade
			case 25: if (A < 0.4f) { Fais(Img::Flamme, FLinearColor(0.28f, 0.70f, 1.6f), 14, 4, 0.55f, 0.9f); G.V = G.V * 0.4f + FVector(0, 0, 60); File(1.4f); } else if (A < 0.75f) { Fais(Img::Eclat, FLinearColor(0.10f, 0.075f, 0.055f), 8, 6, 0.6f, 0); G.Grav = 900; G.Tour = Al(-7, 7); } else { Nuage(FLinearColor(0.12f, 0.10f, 0.14f), 16, 50, 0.8f, 0.5f); } break;      // Ossian : cierges bleus et terre de tombe
			case 26: if (A < 0.55f) { Fais(Img::Lueur, FLinearColor(0.45f, 1.3f, 1.35f), 5, 3, 0.6f, 0.8f); G.Grav = 850; G.V.Z += 90; } else if (A < 0.8f) { Nuage(FLinearColor(0.42f, 0.56f, 0.56f), 13, 42, 0.6f, 0.42f); } else { Fais(Img::Cercle, FLinearColor(0.5f, 1.1f, 1.15f), 5, 8, 0.7f, 0.6f); G.V.Z += 30; } break;      // Ormond : embruns et bulles
			case 27: if (A < 0.55f) { Fais(Img::Feuille, i % 2 ? FLinearColor(0.85f, 0.36f, 0.06f) : FLinearColor(0.30f, 0.34f, 0.07f), 10, 9, 0.95f, 0.1f); G.Grav = 120; G.Remous = 30; G.Tour = Al(-4, 4); } else if (A < 0.8f) { Fais(Img::Eclat, Terre, 8, 6, 0.6f, 0); G.Grav = 900; G.Tour = Al(-7, 7); } else { Fais(Img::Lueur, FLinearColor(1.7f, 0.85f, 0.22f), 5, 1, 0.8f, 1); } break;      // Cheneval : feuilles d'automne, seve d'ambre
			case 28: { static const FLinearColor Cf[4] = { FLinearColor(1.3f, 0.10f, 0.08f), FLinearColor(1.3f, 0.95f, 0.65f), FLinearColor(1.2f, 0.75f, 0.12f), FLinearColor(0.05f, 0.04f, 0.05f) }; Fais(Img::Eclat, Cf[FMath::RandRange(0, 3)], 6, 5, 0.75f, 0.25f); G.Grav = 260; G.Remous = 22; G.Tour = Al(-12, 12); break; }      // Arlo : confettis
			case 29: if (A < 0.4f) { Fais(Img::Plume, FLinearColor(0.95f, 0.85f, 1.15f), 8, 6, 0.9f, 0.45f); G.Remous = 36; G.Tour = Al(-3, 3); } else if (A < 0.8f) { Fais(Img::Etoile, FLinearColor(1.35f, 1.0f, 1.7f), 9, 1, 0.75f, 1); G.V *= 0.6f; } else { Nuage(FLinearColor(0.24f, 0.17f, 0.32f), 14, 42, 0.8f, 0.4f); } break;      // Phalene : poudre d'ailes
			case 30: if (A < 0.4f) { Fais(Img::Cercle, FLinearColor(1.5f, 1.15f, 0.35f), 7, 20, 0.5f, 0.8f); G.V *= 0.4f; } else if (A < 0.75f) { Fais(Img::Plume, FLinearColor(0.70f, 0.62f, 0.46f), 9, 7, 0.9f, 0.15f); G.Remous = 26; G.Tour = Al(-3, 3); } else { Fais(Img::Etoile, FLinearColor(1.7f, 1.35f, 0.5f), 9, 1, 0.6f, 1); } break;      // Oriel : ondes de la lyre et plumes
			case 31: if (A < 0.45f) { Fais(Img::Eclat, FLinearColor(0.95f, 0.62f, 0.22f), 8, 6, 0.65f, 0.15f); G.Grav = 800; G.Tour = Al(-9, 9); } else if (A < 0.75f) { Fais(Img::Cercle, FLinearColor(1.6f, 0.7f, 1.05f), 7, 13, 0.5f, 0.8f); G.Tour = 4; } else { Fais(Img::Trait, FLinearColor(1.8f, 0.9f, 1.2f), 3.4f, 1, 0.4f, 1); File(6); } break;      // Tibalt : dents de laiton et cadrans roses
			case 32: if (A < 0.6f) { Fais(Img::Plume, FLinearColor(0.018f, 0.022f, 0.02f), 12, 9, 1, 0); G.Opac = 0.95f; G.Remous = 40; G.Tour = Al(-5, 5); } else if (A < 0.85f) { Fais(Img::Lueur, FLinearColor(0.2f, 1.6f, 0.7f), 5, 2, 0.6f, 1); } else { Nuage(FLinearColor(0.03f, 0.09f, 0.055f), 14, 44, 0.8f, 0.5f); } break;      // Morwenna : plumes noires, lueur de poison vert
			case 33: if (A < 0.45f) { Fais(Img::Eclat, FLinearColor(0.92f, 0.9f, 0.82f), 10, 9, 0.9f, 0.1f); G.Grav = 90; G.Remous = 44; G.Tour = Al(-6, 6); } else if (A < 0.8f) { Fais(Img::Trait, FLinearColor(0.6f, 1.25f, 1.7f), 3.6f, 1.5f, 0.5f, 0.7f); File(10); G.Remous = 30; } else { Fais(Img::Spirale, FLinearColor(0.45f, 0.85f, 1.1f), 16, 30, 0.4f, 0.5f); G.Opac = 0.45f; G.Tour = 8; } break;      // Kaoru : papier plie et rubans de vent
			case 34: if (A < 0.5f) { Fais(Img::Trait, FLinearColor(1.5f, 1.05f, 2.2f), 4, 1, 0.3f, 1); File(7); } else if (A < 0.8f) { Fais(Img::Trait, FLinearColor(0.45f, 0.55f, 0.75f), 2.4f, 2, 0.4f, 0.4f); File(9); G.V = FVector(0, 0, -380); } else { Nuage(FLinearColor(0.11f, 0.1f, 0.16f), 16, 52, 0.8f, 0.5f); } break;      // Thessaly : eclairs violets et pluie
			case 35: if (A < 0.55f) { Fais(Img::Fumee, FLinearColor(0.012f, 0.011f, 0.014f), 12, 34, 0.6f, 0); G.Opac = 0.85f; G.Tour = Al(-1, 1); } else if (A < 0.8f) { Fais(Img::Eclat, FLinearColor(0.95f, 0.88f, 0.72f), 7, 5, 0.7f, 0.2f); G.Remous = 34; G.Tour = Al(-7, 7); } else { Fais(Img::Lueur, FLinearColor(1.6f, 1.3f, 0.8f), 7, 2, 0.5f, 1); } break;      // Balthazar : silhouettes d'encre et lumiere de lanterne
			case 36: if (A < 0.6f) { Fais(Img::Cercle, FLinearColor(1.2f, 0.85f, 0.95f), 6, 11, 0.75f, 0.7f); G.V.Z += 50; } else if (A < 0.85f) { Fais(Img::Lueur, FLinearColor(1.7f, 0.7f, 0.8f), 5, 2, 0.55f, 0.9f); G.Grav = 500; } else { Fais(Img::Etoile, FLinearColor(1.6f, 1.4f, 1.4f), 9, 1, 0.4f, 1); } break;      // Perle : bulles de verre et ecume corail
			case 37: if (A < 0.5f) { Nuage(FLinearColor(0.3f, 0.19f, 0.06f), 10, 38, 1, 0.45f); G.V.Z += 24; } else if (A < 0.85f) { Fais(Img::Lueur, FLinearColor(1.7f, 1, 0.22f), 4, 2, 1, 0.9f); G.Remous = 30; G.V *= 0.5f; } else { Fais(Img::Eclat, FLinearColor(0.1f, 0.07f, 0.04f), 7, 6, 0.6f, 0); G.Grav = 900; G.Tour = Al(-7, 7); } break;      // Grimald : spores et terre humide
			case 38: if (A < 0.5f) { Fais(Img::Etoile, FLinearColor(2, 0.55f, 0.75f), 10, 2, 0.55f, 1); G.Grav = 260; } else if (A < 0.75f) { Fais(Img::Trait, FLinearColor(2, 1.3f, 0.5f), 3.6f, 1, 0.45f, 1); File(6); G.Grav = 420; } else if (A < 0.9f) { Nuage(FLinearColor(0.17f, 0.14f, 0.15f), 13, 48, 0.9f, 0.42f); } else { Fais(Img::Eclat, FLinearColor(0.85f, 0.09f, 0.11f), 6, 5, 0.8f, 0.1f); G.Grav = 200; G.Remous = 26; G.Tour = Al(-10, 10); } break;      // Vauquelin : etincelles de fete et papier rouge
			case 39: if (A < 0.45f) { Fais(Img::Eclat, FLinearColor(0.35f, 1.05f, 1.35f), 12, 7, 0.65f, 0.55f); G.Grav = 620; G.Tour = Al(-6, 6); } else if (A < 0.8f) { Fais(Img::Lueur, FLinearColor(0.9f, 1.05f, 1.15f), 3.4f, 3, 1, 0.6f); G.Remous = 26; G.Grav = 60; } else { Nuage(FLinearColor(0.34f, 0.47f, 0.55f), 15, 54, 0.85f, 0.36f); } break;      // Anouk : glace bleue et neige
			case 40: if (A < 0.6f) { Fais(Img::Trait, FLinearColor(0.8f, 0.95f, 1.5f), 2.2f, 2, 0.55f, 0.9f); File(16); G.Remous = 22; } else if (A < 0.85f) { Fais(Img::Eclat, FLinearColor(0.3f, 0.13f, 0.07f), 6, 5, 0.7f, 0.05f); G.Grav = 700; G.Tour = Al(-9, 9); } else { Fais(Img::Etoile, FLinearColor(0.8f, 0.95f, 1.8f), 9, 1, 0.45f, 1); } break;      // Zephyrine : fils d'argent et copeaux de bois laque
			case 41: if (A < 0.5f) { Nuage(FLinearColor(0.46f, 0.32f, 0.14f), 10, 38, 0.7f, 0.45f); } else if (A < 0.8f) { Fais(Img::Rune, FLinearColor(0.25f, 1.35f, 1.25f), 9, 8, 0.7f, 0.85f); G.Tour = Al(-2, 2); } else { Fais(Img::Eclat, FLinearColor(0.52f, 0.36f, 0.17f), 7, 6, 0.6f, 0); G.Grav = 900; G.Tour = Al(-8, 8); } break;      // Nefret : sable et glyphes turquoise
			case 42: if (A < 0.6f) { Fais(Img::Eclat, FLinearColor(1.1f, 1, 1.25f), 12, 8, 0.65f, 0.7f); G.Grav = 480; G.Tour = Al(-7, 7); } else if (A < 0.85f) { Fais(Img::Etoile, FLinearColor(1.8f, 0.9f, 1.7f), 11, 1, 0.4f, 1); } else { Fais(Img::Cercle, FLinearColor(1.3f, 0.6f, 1.2f), 7, 16, 0.45f, 0.6f); } break;      // Ombeline : eclats de miroir
			case 43: if (A < 0.45f) { Nuage(FLinearColor(0.4f, 0.37f, 0.31f), 13, 50, 0.9f, 0.42f); G.V.Z += 26; } else if (A < 0.75f) { Fais(Img::Trait, FLinearColor(2, 1.55f, 0.5f), 4, 1, 0.35f, 1); File(6); } else { Fais(Img::Eclat, FLinearColor(0.85f, 0.62f, 0.2f), 6, 5, 0.7f, 0.2f); G.Grav = 950; G.Tour = Al(-12, 12); } break;      // Ferreol : poudre, douilles et vapeur de rail
			case 44: if (A < 0.65f) { Fais(Img::Eclat, FLinearColor(0.85f, 1.2f, 1.4f), 9, 5, 0.6f, 0.8f); G.Grav = 560; G.Tour = Al(-8, 8); } else if (A < 0.9f) { Fais(Img::Etoile, FLinearColor(1.2f, 1.6f, 1.9f), 9, 1, 0.4f, 1); } else { Nuage(FLinearColor(0.36f, 0.44f, 0.5f), 11, 34, 0.5f, 0.3f); } break;      // Calixte : verre souffle bleu pale
			case 45: if (A < 0.5f) { Fais(Img::Trait, FLinearColor(2.1f, 0.85f, 0.18f), 4, 1, 0.35f, 1); File(5); G.Grav = 600; } else if (A < 0.8f) { Nuage(FLinearColor(0.09f, 0.075f, 0.07f), 13, 48, 0.85f, 0.5f); G.V.Z += 34; } else { Fais(Img::Eclat, FLinearColor(0.7f, 0.4f, 0.16f), 6, 5, 0.7f, 0.15f); G.Grav = 950; G.Tour = Al(-12, 12); } break;      // Rhodia : metal rougi et fumee noire
			case 46: if (A < 0.5f) { Fais(Img::Feuille, FLinearColor(0.95f, 0.1f, 0.06f), 9, 8, 1, 0.2f); G.Grav = 80; G.Remous = 38; G.Tour = Al(-5, 5); } else if (A < 0.8f) { Fais(Img::Entaille, FLinearColor(1.7f, 0.45f, 0.25f), 15, 19, 0.22f, 0.9f); } else { Fais(Img::Eclat, FLinearColor(1.1f, 0.85f, 0.45f), 5, 4, 0.6f, 0.4f); G.Grav = 300; G.Tour = Al(-9, 9); } break;      // Tomoe : petales de papier rouge et tranchants
			case 47: if (A < 0.55f) { Fais(Img::Trait, FLinearColor(0.95f, 0.82f, 0.48f), 3.6f, 3, 0.5f, 0.25f); File(9); G.Grav = 420; } else if (A < 0.85f) { Fais(Img::Feuille, FLinearColor(0.32f, 0.3f, 0.07f), 9, 8, 0.9f, 0.05f); G.Grav = 130; G.Remous = 30; G.Tour = Al(-4, 4); } else { Nuage(FLinearColor(0.23f, 0.19f, 0.12f), 12, 38, 0.6f, 0.38f); } break;      // Basile : piquants et feuilles mortes
			case 48: if (A < 0.45f) { Fais(Img::Trait, FLinearColor(1.7f, 0.75f, 1.15f), 4, 1, 0.45f, 0.9f); File(9); } else if (A < 0.8f) { Fais(Img::Trait, FLinearColor(0.45f, 0.95f, 1.6f), 4, 1, 0.45f, 0.9f); File(9); } else { Fais(Img::Lueur, FLinearColor(1.3f, 0.8f, 1.3f), 8, 14, 0.5f, 0.5f); G.Opac = 0.5f; } break;      // Vesna : aurore rose et bleue
			case 49: if (A < 0.5f) { Fais(Img::Trait, FLinearColor(0.8f, 1, 2.2f), 4, 1, 0.3f, 1); File(8); } else if (A < 0.8f) { Nuage(FLinearColor(0.36f, 0.16f, 0.08f), 11, 42, 0.7f, 0.42f); } else { Fais(Img::Eclat, FLinearColor(0.14f, 0.13f, 0.14f), 6, 5, 0.55f, 0); G.Grav = 950; G.Tour = Al(-9, 9); } break;      // Kwame : foudre bleue et poussiere rouge
			case 50: if (A < 0.4f) { Fais(Img::Feuille, FLinearColor(0.42f, 0.02f, 0.035f), 9, 8, 1, 0.05f); G.Grav = 90; G.Remous = 28; G.Tour = Al(-4, 4); } else if (A < 0.7f) { Fais(Img::Lueur, FLinearColor(1.7f, 0.1f, 0.16f), 5, 3, 0.5f, 0.9f); G.Grav = 650; } else { Fais(Img::Eclat, FLinearColor(0.085f, 0.06f, 0.045f), 7, 6, 0.6f, 0); G.Grav = 950; G.Tour = Al(-7, 7); } break;      // Lazare : petales fanes, terre et sang sombre
			case 51: if (A < 0.55f) { Fais(Img::Lueur, FLinearColor(0.3f, 0.85f, 2), 6, 5, 0.55f, 0.9f); G.Grav = 900; G.V.Z += 80; } else if (A < 0.8f) { Fais(Img::Etoile, FLinearColor(0.9f, 1.3f, 2), 9, 1, 0.35f, 1); } else { Nuage(FLinearColor(0.33f, 0.28f, 0.2f), 10, 32, 0.5f, 0.35f); } break;      // Pepin : billes et etincelles bleues
			case 52: if (A < 0.45f) { Nuage(FLinearColor(0.5f, 0.36f, 0.16f), 11, 42, 0.7f, 0.42f); } else if (A < 0.8f) { Fais(Img::Trait, FLinearColor(2, 1.4f, 0.4f), 3, 1, 0.4f, 1); File(9); G.Remous = 24; } else { Fais(Img::Eclat, FLinearColor(1.4f, 1.1f, 0.5f), 6, 4, 0.5f, 0.6f); G.Grav = 300; G.Tour = Al(-8, 8); } break;      // Noor : mirage d'or et voile de sable
			case 53: if (A < 0.45f) { Fais(Img::Fumee, FLinearColor(0.035f, 0.035f, 0.06f), 13, 38, 0.55f, 0); G.Opac = 0.8f; } else if (A < 0.8f) { Fais(Img::Eclat, FLinearColor(1.4f, 0.55f, 0.25f), 8, 5, 0.5f, 0.6f); G.Grav = 600; G.Tour = Al(-11, 11); } else { Fais(Img::Trait, FLinearColor(2, 0.75f, 0.35f), 3.4f, 1, 0.35f, 1); File(7); } break;      // Cassien : cuivre et nuit
			case 54: if (A < 0.6f) { Fais(Img::Trait, FLinearColor(1.25f, 1.1f, 1.5f), 2, 2, 0.7f, 0.7f); File(18); G.Remous = 34; } else if (A < 0.85f) { Nuage(FLinearColor(0.52f, 0.46f, 0.58f), 12, 44, 0.8f, 0.3f); } else { Fais(Img::Plume, FLinearColor(0.9f, 0.84f, 0.95f), 8, 7, 0.9f, 0.15f); G.Grav = 60; G.Remous = 26; G.Tour = Al(-3, 3); } break;      // Mireille : soie blanche
			case 55: if (A < 0.45f) { Nuage(FLinearColor(0.2f, 0.34f, 0.08f), 13, 46, 0.7f, 0.5f); } else if (A < 0.8f) { Fais(Img::Eclat, FLinearColor(0.92f, 0.86f, 0.68f), 9, 8, 0.8f, 0.1f); G.Grav = 160; G.Remous = 30; G.Tour = Al(-11, 11); } else { Fais(Img::Etoile, FLinearColor(1, 1.9f, 0.5f), 9, 1, 0.4f, 1); } break;      // Ruadh : fumee verte et cartes
			case 56: if (A < 0.5f) { Fais(Img::Entaille, FLinearColor(1.5f, 0.25f, 0.45f), 13, 18, 0.2f, 0.85f); } else if (A < 0.8f) { Fais(Img::Feuille, FLinearColor(0.6f, 0.05f, 0.13f), 8, 7, 1, 0.1f); G.Grav = 70; G.Remous = 30; G.Tour = Al(-4, 4); } else { Nuage(FLinearColor(0.3f, 0.28f, 0.29f), 12, 40, 0.6f, 0.33f); } break;      // Shizue : cinabre et silence
			case 57: if (A < 0.55f) { Fais(Img::Fumee, FLinearColor(0.02f, 0.018f, 0.016f), 11, 34, 0.6f, 0); G.Opac = 0.85f; } else if (A < 0.8f) { Fais(Img::Eclat, FLinearColor(0.03f, 0.026f, 0.024f), 6, 5, 0.6f, 0); G.Grav = 800; G.Tour = Al(-9, 9); } else { Fais(Img::Trait, FLinearColor(2, 1.9f, 0.3f), 3.2f, 1, 0.35f, 1); File(7); } break;      // Octave : suie et lune jaune
			case 58: if (A < 0.55f) { Nuage(FLinearColor(0.16f, 0.34f, 0.03f), 13, 48, 0.95f, 0.55f); } else if (A < 0.8f) { Fais(Img::Cercle, FLinearColor(0.8f, 1.8f, 0.15f), 5, 9, 0.6f, 0.8f); G.V.Z += 46; } else { Fais(Img::Eclat, FLinearColor(0.55f, 0.85f, 0.4f), 7, 5, 0.55f, 0.4f); G.Grav = 800; G.Tour = Al(-9, 9); } break;      // Viperine : vapeur acide et verre
			case 59: if (A < 0.45f) { Fais(Img::Fumee, FLinearColor(0.03f, 0.045f, 0.1f), 13, 40, 0.7f, 0); G.Opac = 0.75f; } else if (A < 0.8f) { Fais(Img::Lueur, FLinearColor(0.6f, 1, 1.9f), 4, 2, 0.9f, 0.9f); G.Remous = 24; G.V *= 0.5f; } else { Fais(Img::Eclat, FLinearColor(0.75f, 0.72f, 0.66f), 6, 5, 0.7f, 0.1f); G.Grav = 700; G.Tour = Al(-8, 8); } break;      // Dorian : poussiere de scene et projecteur
			case 60: if (A < 0.4f) { Fais(Img::Cercle, FLinearColor(1.7f, 1.25f, 0.35f), 7, 7, 0.7f, 0.6f); G.Grav = 600; G.V.Z += 60; } else if (A < 0.7f) { Fais(Img::Eclat, FLinearColor(0.9f, 0.86f, 0.78f), 9, 8, 0.75f, 0.1f); G.Grav = 200; G.Remous = 24; G.Tour = Al(-11, 11); } else { Fais(Img::Eclat, FLinearColor(0.6f, 0.12f, 0.55f), 7, 6, 0.7f, 0.3f); G.Grav = 500; G.Tour = Al(-10, 10); } break;      // Sixtine : jetons, cartes et or
			case 61: if (A < 0.5f) { Fais(Img::Eclat, FLinearColor(0.55f, 0.02f, 0.015f), 7, 5, 0.55f, 0.15f); G.Grav = 950; G.Tour = Al(-8, 8); } else if (A < 0.8f) { Fais(Img::Eclat, FLinearColor(0.24f, 0.15f, 0.08f), 8, 6, 0.65f, 0); G.Grav = 900; G.Tour = Al(-9, 9); } else { Nuage(FLinearColor(0.16f, 0.05f, 0.04f), 13, 44, 0.6f, 0.45f); } break;      // Hagen : sang noir et copeaux de billot
			case 62: if (A < 0.45f) { Fais(Img::Eclat, FLinearColor(0.1f, 0.28f, 0.52f), 9, 7, 0.65f, 0.1f); G.Grav = 900; G.Tour = Al(-9, 9); } else if (A < 0.75f) { Nuage(FLinearColor(0.36f, 0.44f, 0.5f), 12, 42, 0.6f, 0.4f); } else { Fais(Img::Trait, FLinearColor(0.6f, 1.2f, 2), 3.6f, 1, 0.35f, 1); File(6); } break;      // Bodil : eclats de bois peint et embruns
			case 63: if (A < 0.5f) { Nuage(FLinearColor(0.42f, 0.41f, 0.4f), 12, 46, 0.6f, 0.45f); } else if (A < 0.8f) { Fais(Img::Etoile, FLinearColor(2, 0.7f, 0.6f), 14, 4, 0.28f, 1); } else { Fais(Img::Eclat, FLinearColor(0.3f, 0.2f, 0.13f), 6, 5, 0.55f, 0); G.Grav = 950; G.Tour = Al(-9, 9); } break;      // Anatole : vapeur de piston et poussiere de quai
			case 64: if (A < 0.5f) { Nuage(FLinearColor(0.5f, 0.28f, 0.08f), 11, 44, 0.7f, 0.42f); } else if (A < 0.8f) { Fais(Img::Trait, FLinearColor(1.9f, 1.15f, 0.4f), 3.2f, 1, 0.5f, 0.8f); File(12); G.Remous = 26; } else { Fais(Img::Cercle, FLinearColor(1.6f, 1, 0.35f), 7, 20, 0.5f, 0.7f); G.V *= 0.3f; } break;      // Jinpa : poussiere safran et souffle
			case 65: if (A < 0.5f) { Fais(Img::Trait, FLinearColor(1.3f, 0.1f, 0.2f), 7, 5, 0.5f, 0.5f); File(5); G.Remous = 34; } else if (A < 0.8f) { Fais(Img::Etoile, FLinearColor(1.8f, 1.35f, 0.5f), 8, 1, 0.5f, 1); } else { Nuage(FLinearColor(0.42f, 0.3f, 0.17f), 12, 42, 0.6f, 0.42f); } break;      // Esteban : cape cramoisie et paillettes d'or
			case 66: if (A < 0.55f) { Fais(Img::Feuille, FLinearColor(0.18f, 0.48f, 0.1f), 11, 9, 0.95f, 0.1f); G.Grav = 110; G.Remous = 32; G.Tour = Al(-4, 4); } else if (A < 0.8f) { Fais(Img::Lueur, FLinearColor(1.1f, 1.6f, 0.5f), 4, 1, 0.9f, 1); G.Remous = 26; } else { Fais(Img::Eclat, FLinearColor(0.17f, 0.11f, 0.06f), 7, 6, 0.6f, 0); G.Grav = 900; G.Tour = Al(-7, 7); } break;      // Gwenael : feuilles vertes et pollen
			case 67: if (A < 0.6f) { Fais(Img::Trait, FLinearColor(2.1f, 1.25f, 0.35f), 4, 1, 0.4f, 1); File(4); G.Grav = 750; } else if (A < 0.85f) { Fais(Img::Eclat, FLinearColor(0.09f, 0.08f, 0.08f), 7, 6, 0.6f, 0); G.Grav = 950; G.Tour = Al(-9, 9); } else { Nuage(FLinearColor(0.38f, 0.36f, 0.34f), 13, 48, 0.75f, 0.38f); G.V.Z += 40; } break;      // Magda : battitures de forge
			case 68: if (A < 0.45f) { Nuage(FLinearColor(0.44f, 0.27f, 0.13f), 12, 44, 0.65f, 0.42f); } else if (A < 0.8f) { Fais(Img::Trait, FLinearColor(1.9f, 1.05f, 0.45f), 3.6f, 1, 0.38f, 1); File(8); } else { Fais(Img::Eclat, FLinearColor(0.36f, 0.42f, 0.26f), 6, 5, 0.55f, 0.2f); G.Grav = 900; G.Tour = Al(-9, 9); } break;      // Sabran : poussiere de bronze au couchant
			case 69: if (A < 0.5f) { Fais(Img::Trait, FLinearColor(0.95f, 0.7f, 0.24f), 3.4f, 3, 0.8f, 0.1f); File(7); G.Grav = 240; G.Remous = 26; } else if (A < 0.8f) { Fais(Img::Fumee, FLinearColor(0.028f, 0.024f, 0.022f), 12, 36, 0.55f, 0); G.Opac = 0.75f; } else { Fais(Img::Lueur, FLinearColor(1.8f, 1.35f, 0.45f), 5, 1, 0.7f, 1); } break;      // Ulrike : ble coupe et ombre
			case 70: if (A < 0.45f) { Fais(Img::Flamme, FLinearColor(0.35f, 0.85f, 2), 15, 4, 0.5f, 0.9f); G.V = G.V * 0.5f + FVector(0, 0, 70); File(1.4f); } else if (A < 0.75f) { Nuage(FLinearColor(0.42f, 0.28f, 0.14f), 12, 42, 0.65f, 0.42f); } else { Fais(Img::Eclat, FLinearColor(0.4f, 0.2f, 0.09f), 8, 6, 0.6f, 0.05f); G.Grav = 850; G.Tour = Al(-9, 9); } break;      // Azhar : braise bleue et ecailles
			case 71: if (A < 0.55f) { Fais(Img::Eclat, FLinearColor(0.03f, 0.025f, 0.035f), 11, 8, 0.6f, 0.1f); G.Grav = 800; G.Tour = Al(-10, 10); } else if (A < 0.8f) { Fais(Img::Trait, FLinearColor(1.9f, 0.8f, 0.6f), 3.2f, 1, 0.35f, 1); File(8); } else { Fais(Img::Lueur, FLinearColor(1, 0.95f, 0.9f), 3, 2, 0.6f, 0.6f); G.Grav = 700; } break;      // Naima : obsidienne et sel
			case 72: if (A < 0.5f) { Fais(Img::Cercle, FLinearColor(0.75f, 0.95f, 0.85f), 6, 12, 0.85f, 0.6f); G.V.Z += 70; G.V *= 0.6f; } else if (A < 0.8f) { Nuage(FLinearColor(0.13f, 0.2f, 0.16f), 14, 50, 0.85f, 0.5f); } else { Fais(Img::Lueur, FLinearColor(1.7f, 1.35f, 0.5f), 6, 2, 0.6f, 0.9f); } break;      // Theodule : bulles lourdes et vase
			case 73: if (A < 0.45f) { Fais(Img::Trait, FLinearColor(0.95f, 0.13f, 0.11f), 4, 3, 0.8f, 0.15f); File(8); G.Remous = 34; } else if (A < 0.8f) { Nuage(FLinearColor(0.42f, 0.43f, 0.46f), 13, 46, 0.65f, 0.42f); } else { Fais(Img::Eclat, FLinearColor(0.16f, 0.1f, 0.07f), 8, 7, 0.6f, 0); G.Grav = 900; G.Tour = Al(-7, 7); } break;      // Olga : laine rouge et neige sale
			case 74: if (A < 0.5f) { Fais(Img::Lueur, FLinearColor(1.5f, 0.95f, 0.25f), 6, 4, 0.6f, 0.6f); G.Grav = 850; G.V.Z += 80; } else if (A < 0.8f) { Fais(Img::Cercle, FLinearColor(1.1f, 1, 0.75f), 5, 8, 0.7f, 0.5f); G.V.Z += 24; } else { Nuage(FLinearColor(0.52f, 0.46f, 0.34f), 12, 38, 0.6f, 0.45f); } break;      // Boniface : mousse et biere
			case 75: if (A < 0.45f) { Fais(Img::Flamme, FLinearColor(0.95f, 0.4f, 1.9f), 15, 4, 0.55f, 0.9f); G.V = G.V * 0.4f + FVector(0, 0, 66); File(1.4f); } else if (A < 0.8f) { Fais(Img::Eclat, FLinearColor(0.17f, 0.11f, 0.1f), 9, 7, 0.6f, 0); G.Grav = 900; G.Tour = Al(-8, 8); } else { Nuage(FLinearColor(0.09f, 0.06f, 0.14f), 14, 46, 0.7f, 0.5f); } break;      // Ferrante : flamme violette et rouille
			case 76: if (A < 0.45f) { Fais(Img::Eclat, FLinearColor(0.05f, 0.042f, 0.04f), 13, 10, 0.7f, 0); G.Grav = 950; G.Tour = Al(-7, 7); } else if (A < 0.8f) { Fais(Img::Lueur, FLinearColor(2.1f, 0.65f, 0.1f), 7, 3, 0.6f, 1); G.Grav = 700; G.V.Z += 60; } else { Nuage(FLinearColor(0.11f, 0.09f, 0.085f), 16, 60, 1, 0.5f); G.V.Z += 46; } break;      // Kahiko : basalte et lave
			case 77: if (A < 0.6f) { Fais(Img::Eclat, FLinearColor(0.38f, 0.39f, 0.41f), 13, 10, 0.65f, 0); G.Grav = 980; G.Tour = Al(-7, 7); } else if (A < 0.88f) { Nuage(FLinearColor(0.4f, 0.4f, 0.4f), 15, 56, 0.75f, 0.45f); } else { Fais(Img::Trait, FLinearColor(0.8f, 1.25f, 1.8f), 3.4f, 1, 0.3f, 1); File(5); } break;      // Gudrun : pierre de taille
			case 78: if (A < 0.5f) { Nuage(FLinearColor(0.24f, 0.18f, 0.11f), 14, 52, 0.7f, 0.48f); } else if (A < 0.8f) { Fais(Img::Eclat, FLinearColor(1.2f, 0.85f, 0.22f), 7, 5, 0.6f, 0.35f); G.Grav = 850; G.Tour = Al(-9, 9); } else { Fais(Img::Plume, FLinearColor(0.7f, 0.66f, 0.6f), 8, 7, 0.8f, 0.05f); G.Grav = 120; G.Remous = 24; G.Tour = Al(-4, 4); } break;      // Sigebert : hermine crottee et or
			case 79: if (A < 0.55f) { Fais(Img::Trait, FLinearColor(0.6f, 1.15f, 2.2f), 3.8f, 1, 0.3f, 1); File(7); } else if (A < 0.8f) { Fais(Img::Eclat, FLinearColor(0.95f, 0.48f, 0.18f), 7, 5, 0.55f, 0.3f); G.Grav = 800; G.Tour = Al(-9, 9); } else { Fais(Img::Cercle, FLinearColor(0.45f, 0.85f, 1.6f), 9, 26, 0.4f, 0.6f); G.V *= 0.2f; } break;      // Moussa : etincelles de laine et tambour
			case 80: if (A < 0.45f) { Fais(Img::Lueur, FLinearColor(1, 1.35f, 1.2f), 6, 5, 0.7f, 0.6f); G.Grav = 700; } else if (A < 0.8f) { Nuage(FLinearColor(0.32f, 0.5f, 0.44f), 13, 46, 0.75f, 0.42f); } else { Fais(Img::Cercle, FLinearColor(0.8f, 1.5f, 1.2f), 7, 15, 0.6f, 0.7f); G.V.Z += 30; } break;      // Nacre : perles et ecume verte
			case 81: if (A < 0.5f) { Fais(Img::Trait, FLinearColor(0.66f, 0.46f, 0.17f), 3.4f, 3, 0.85f, 0.03f); File(7); G.Grav = 260; G.Remous = 24; } else if (A < 0.75f) { Fais(Img::Plume, FLinearColor(0.02f, 0.018f, 0.02f), 11, 8, 0.9f, 0); G.Opac = 0.95f; G.Remous = 38; G.Tour = Al(-5, 5); } else { Fais(Img::Flamme, FLinearColor(1.9f, 0.85f, 0.12f), 11, 3, 0.5f, 0.9f); G.V = G.V * 0.4f + FVector(0, 0, 60); File(1.3f); } break;      // Hector : paille, toile et corbeaux
			case 82: if (A < 0.5f) { Fais(Img::Lueur, FLinearColor(1.8f, 1.15f, 0.25f), 4, 3, 0.85f, 1); G.Remous = 85; G.V *= 0.7f; } else if (A < 0.8f) { Fais(Img::Lueur, FLinearColor(1.2f, 0.72f, 0.1f), 8, 6, 0.7f, 0.3f); G.Grav = 520; } else { Nuage(FLinearColor(0.42f, 0.38f, 0.3f), 13, 50, 0.9f, 0.36f); } break;      // Celestine : abeilles et miel
			case 83: if (A < 0.45f) { Fais(Img::Flamme, FLinearColor(1.9f, 0.55f, 0.14f), 14, 4, 0.45f, 0.9f); G.V = G.V * 0.5f + FVector(0, 0, 70); File(1.4f); } else if (A < 0.75f) { Nuage(FLinearColor(0.56f, 0.52f, 0.44f), 12, 42, 0.7f, 0.4f); } else { Fais(Img::Eclat, FLinearColor(0.95f, 0.09f, 0.04f), 6, 5, 0.65f, 0.1f); G.Grav = 850; G.Tour = Al(-10, 10); } break;      // Bram : piment, farine et feu de cuisine
			case 84: if (A < 0.4f) { Fais(Img::Etoile, FLinearColor(1.25f, 1.05f, 1.8f), 10, 1, 1, 1); G.V *= 0.45f; } else if (A < 0.75f) { Fais(Img::Plume, FLinearColor(0.72f, 0.66f, 0.95f), 9, 8, 1.1f, 0.2f); G.Remous = 30; G.Tour = Al(-3, 3); } else { Nuage(FLinearColor(0.16f, 0.13f, 0.34f), 16, 52, 1, 0.45f); } break;      // Yumeko : etoiles de sommeil et duvet
			case 85: if (A < 0.5f) { Fais(Img::Trait, FLinearColor(0.5f, 1.7f, 1), 3, 2, 0.7f, 0.8f); File(12); G.Remous = 44; } else if (A < 0.8f) { Fais(Img::Etoile, FLinearColor(1, 1.8f, 1.2f), 9, 1, 0.6f, 1); G.V.Z += 40; } else { Fais(Img::Feuille, FLinearColor(0.3f, 0.46f, 0.18f), 8, 7, 0.9f, 0.05f); G.Grav = 90; G.Remous = 28; G.Tour = Al(-4, 4); } break;      // Florimond : notes de lumiere verte
			case 86: if (A < 0.5f) { Fais(Img::Flamme, FLinearColor(1.9f, 1.1f, 0.45f), 15, 4, 0.5f, 0.9f); G.V = G.V * 0.5f + FVector(0, 0, 80); File(1.4f); } else if (A < 0.8f) { Fais(Img::Trait, FLinearColor(1.9f, 1.3f, 0.6f), 3.2f, 1, 0.5f, 1); File(3); G.V.Z += 60; } else { Fais(Img::Eclat, FLinearColor(0.6f, 0.95f, 1.25f), 7, 4, 0.6f, 0.5f); G.Grav = 500; G.Tour = Al(-6, 6); } break;      // Solveig : flamme d'or et de glace
			case 87: if (A < 0.5f) { Fais(Img::Feuille, FLinearColor(0.95f, 0.1f, 0.52f), 10, 8, 0.95f, 0.2f); G.Grav = 90; G.Remous = 32; G.Tour = Al(-4, 4); } else if (A < 0.8f) { Fais(Img::Feuille, FLinearColor(0.16f, 0.4f, 0.09f), 9, 8, 0.8f, 0.05f); G.Grav = 160; G.Remous = 22; G.Tour = Al(-4, 4); } else { Fais(Img::Lueur, FLinearColor(1.7f, 1.2f, 0.35f), 4, 2, 0.7f, 0.9f); G.Grav = 300; } break;      // Nayeli : petales fuchsia et graines
			case 88: if (A < 0.45f) { Fais(Img::Flamme, FLinearColor(0.35f, 1.55f, 1.35f), 13, 4, 0.7f, 0.85f); G.V = G.V * 0.35f + FVector(0, 0, 50); G.Remous = 24; File(1.6f); } else if (A < 0.8f) { Fais(Img::Cercle, FLinearColor(0.17f, 0.17f, 0.18f), 7, 6, 0.65f, 0); G.Grav = 950; G.Tour = Al(-9, 9); } else { Nuage(FLinearColor(0.05f, 0.12f, 0.12f), 15, 50, 0.9f, 0.5f); } break;      // Absalon : ames et maillons
			case 89: if (A < 0.55f) { Fais(Img::Lueur, FLinearColor(0.35f, 1.2f, 1.6f), 6, 3, 0.6f, 0.8f); G.Grav = 850; G.V.Z += 100; } else if (A < 0.8f) { Nuage(FLinearColor(0.34f, 0.56f, 0.62f), 13, 44, 0.6f, 0.42f); } else { Fais(Img::Cercle, FLinearColor(0.45f, 1.25f, 1.5f), 7, 18, 0.55f, 0.7f); } break;      // Maelle : eau de lagon
			case 90: if (A < 0.45f) { Fais(Img::Trait, FLinearColor(1.9f, 1.6f, 0.8f), 3.6f, 1, 0.45f, 1); File(8); } else if (A < 0.8f) { Fais(Img::Etoile, FLinearColor(1.8f, 1.5f, 0.8f), 10, 2, 0.55f, 1); } else { Nuage(FLinearColor(0.52f, 0.49f, 0.42f), 12, 40, 0.55f, 0.33f); } break;      // Tancrede : soleil pale
			default: return;
			}
			M->Jette(G);
		}
	}
	/** Grande signature d'une zone, en plus de l'onde commune. */
	void Sceau(AMobaParticules* M, int32 Style, const FVector& P, float R, const FLinearColor& C, bool bFort)
	{
		Matiere(M, Style, P + FVector(0, 0, 24), FVector(0, 0, bFort ? 190 : 120), C, FMath::Clamp(FMath::RoundToInt(R / 15), 8, bFort ? 30 : 18), R * 0.85f, bFort ? 1.7f : 1.35f);
		auto Fend = [&](const FLinearColor& Col, float Vie, float Add) { FMobaGrain G = Sol(P, R * 0.92f, Col, Img::Fissure, bFort ? Vie * 1.5f : Vie, 0.9f); G.T0 = R * 0.72f; G.Add = Add; M->Jette(G); };
		auto Cadran = [&](int32 Im, const FLinearColor& Col, float K, float Vie, float Tour) { FMobaGrain G = Sol(P, R * K, Col, Im, Vie, 0.75f); G.T0 = R * K * 0.86f; G.Tour = Tour; M->Jette(G); };
		switch (Style)
		{
		case 7: for (int32 i = 0; i < 7; ++i) { const FVector D = Rond(1); FMobaGrain G; G.P = P + D * R * 0.5f + FVector(0, 0, 14); G.V = D * 6; G.T0 = 5; G.T1 = 3; G.Etire = R / 11; G.Vie = 0.45f; G.Retard = i * 0.02f; G.C = FLinearColor(1.7f, 0.10f, 0.08f); G.Image = Img::Trait; G.Pose = Pose::File; M->Jette(G); } break;      // fils tendus
		case 8: Cadran(Img::Rune, Teinte(C, 1.1f), 0.9f, 0.9f, 0.6f); break;                                     // cercle d'observatoire
		case 9: Fend(FLinearColor(0.02f, 0.018f, 0.016f), 1.2f, 0); Flash(M, P + FVector(0, 0, 40), FLinearColor(1.6f, 0.7f, 0.2f), R * 0.6f, 0.16f); break;
		case 10: Cadran(Img::Spirale, FLinearColor(0.45f, 0.9f, 0.08f), 0.95f, 0.8f, -3); break;
		case 11: Cadran(Img::Cercle, FLinearColor(1.5f, 1.0f, 0.3f), 0.7f, 0.4f, 2); break;
		case 12: Cadran(Img::Rune, FLinearColor(1.5f, 1.25f, 0.6f), 0.95f, 0.7f, 0.3f); break;                      // rosace
		case 13: for (int32 i = 0; i < 5; ++i) { Bouffee(M, P + Rond(R * 0.7f) + FVector(0, 0, 20), Rond(30), FLinearColor(0.06f, 0.12f, 0.095f), 40, 100, 1.f, 0.5f, true); } break;
		case 14: Lame(M, P + FVector(0, 0, 46), Al(0, 6), R, FLinearColor(0.75f, 0.95f, 1.3f), 0.28f, 9); break;
		case 15: for (int32 i = 0; i < (bFort ? 4 : 2); ++i) { FMobaGrain G; G.P = P + FVector(0, 0, 40 + 12 * i); G.C = FLinearColor(0.012f, 0.01f, 0.014f); G.Add = 0; G.Image = Img::Entaille; G.Pose = Pose::Sol; G.T0 = R * 0.7f; G.T1 = R * 1.1f; G.Vie = 0.36f; G.Rot = Al(0, 6.28f); G.Tour = i % 2 ? 9 : -9; M->Jette(G); } Fend(FLinearColor(0.012f, 0.01f, 0.014f), 0.9f, 0); break;      // coups de pinceau
		case 16: Cadran(Img::Spirale, FLinearColor(0.65f, 0.9f, 1.3f), 1.0f, 0.5f, 12); Lame(M, P + FVector(0, 0, 60), Al(0, 6), R, FLinearColor(0.7f, 0.95f, 1.35f), 0.26f, 14); break;
		case 17: Fend(FLinearColor(0.02f, 0.018f, 0.018f), 1.4f, 0); break;
		case 18: Cadran(Img::Spirale, FLinearColor(0.2f, 0.95f, 0.7f), 1.0f, 0.6f, -9); break;
		case 19: Fend(FLinearColor(0.02f, 0.016f, 0.016f), 1.3f, 0); Flammes(M, P, bFort ? 14 : 7, R * 0.7f, FLinearColor(1.7f, 0.42f, 0.2f), bFort ? 46 : 30, 170); break;
		case 20: Cadran(Img::Cercle, FLinearColor(0.95f, 1.1f, 1.4f), 0.85f, 0.45f, 0); break;
		case 21: Cadran(Img::Cercle, FLinearColor(1.5f, 0.95f, 0.25f), 0.95f, 0.5f, 3); break;
		case 22: Cadran(Img::Lueur, FLinearColor(0.35f, 0.38f, 0.03f), 1.0f, 1.0f, 0); break;
		case 23: Fend(FLinearColor(0.55f, 0.95f, 1.25f), 1.2f, 0.6f); if (bFort) { Lame(M, P + FVector(0, 0, 60), Al(0, 6), R, FLinearColor(0.7f, 1.1f, 1.4f), 0.32f, 12); } break;
		case 24: Cadran(Img::Spirale, FLinearColor(0.15f, 1.1f, 0.6f), 0.95f, 0.55f, 6); break;
		case 25: Fend(FLinearColor(0.18f, 0.45f, 1.1f), 1.3f, 0.7f); break;
		case 26: for (int32 i = 0; i < 2; ++i) { FMobaGrain G = Sol(P, R * (0.75f + 0.25f * i), FLinearColor(0.55f, 1.05f, 1.05f), Img::Onde, 0.7f, 0.7f); G.Retard = 0.12f * (i + 1); M->Jette(G); } break;      // ressac
		case 27: Fend(FLinearColor(0.03f, 0.022f, 0.014f), 1.7f, 0); break;
		case 28: for (int32 i = 0; i < 3; ++i) { Lame(M, P + FVector(0, 0, 44 + i * 12), i * 2.1f, R * 0.95f, FLinearColor(1.4f, 0.16f, 0.12f), 0.22f, i % 2 ? 12 : -12, i * 0.04f); } break;
		case 29: Cadran(Img::Rune, FLinearColor(1.0f, 0.7f, 1.35f), 0.85f, 0.7f, -0.8f); break;
		case 30: for (int32 i = 0; i < 2; ++i) { FMobaGrain G = Sol(P, R * (0.7f + 0.3f * i), FLinearColor(1.4f, 1.05f, 0.3f), Img::Cercle, 0.6f, 0.7f); G.T0 = 12; G.Retard = 0.13f * (i + 1); M->Jette(G); } break;      // l'onde de la corde
		case 31: { Cadran(Img::Rune, FLinearColor(1.5f, 0.8f, 1), 0.92f, 0.9f, 1.6f); Cadran(Img::Cercle, FLinearColor(1.2f, 0.8f, 0.3f), 0.6f, 0.7f, -2); break; }
		case 32: { for (int32 i = 0; i < 5; ++i) { Bouffee(M, P + Rond(R * 0.65f) + FVector(0, 0, 22), Rond(R * 0.3f) + FVector(0, 0, 16), FLinearColor(0.03f, 0.07f, 0.045f), 40, 104, Al(0.7f, 1.1f), 0.46f, true); } Cadran(Img::Spirale, FLinearColor(0.12f, 1.1f, 0.5f), 0.95f, 0.7f, -6); break; }
		case 33: { Cadran(Img::Spirale, FLinearColor(0.55f, 1.05f, 1.4f), 1, 0.55f, 10); break; }
		case 34: { Fend(FLinearColor(1.1f, 0.75f, 1.8f), 0.8f, 0.8f); break; }
		case 35: { for (int32 i = 0; i < 7; ++i) { Bouffee(M, P + Rond(R * 0.65f) + FVector(0, 0, 22), Rond(R * 0.3f) + FVector(0, 0, 16), FLinearColor(0.014f, 0.013f, 0.016f), 40, 104, Al(0.7f, 1.1f), 0.46f, true); } break; }
		case 36: { for (int32 i = 0; i < 2; ++i) { FMobaGrain G = Sol(P, R * (0.6f + 0.2f * i), FLinearColor(1.2f, 0.7f, 0.8f), Img::Onde, 0.65f, 0.7f); G.Retard = 0.12f * (i + 1); M->Jette(G); } break; }
		case 37: { for (int32 i = 0; i < 6; ++i) { Bouffee(M, P + Rond(R * 0.65f) + FVector(0, 0, 22), Rond(R * 0.3f) + FVector(0, 0, 16), FLinearColor(0.26f, 0.17f, 0.06f), 40, 104, Al(0.7f, 1.1f), 0.46f, true); } Cadran(Img::Lueur, FLinearColor(0.5f, 0.3f, 0.05f), 0.9f, 0.9f, 0); break; }
		case 38: { Cadran(Img::Etoile, FLinearColor(1.6f, 0.4f, 0.55f), 0.95f, 0.35f, 1); Fend(FLinearColor(0.02f, 0.017f, 0.016f), 1, 0); break; }
		case 39: { Fend(FLinearColor(0.45f, 1, 1.3f), 1.4f, 0.6f); break; }
		case 40: { for (int32 i = 0; i < 9; ++i) { const FVector D = Rond(1); FMobaGrain G; G.P = P + D * R * 0.5f + FVector(0, 0, 14); G.V = D * 6; G.T0 = 5; G.T1 = 3; G.Etire = R / 11; G.Vie = 0.45f; G.Retard = i * 0.02f; G.C = FLinearColor(0.8f, 0.95f, 1.6f); G.Image = Img::Trait; G.Pose = Pose::File; M->Jette(G); } break; }
		case 41: { Cadran(Img::Rune, FLinearColor(0.25f, 1.3f, 1.2f), 0.9f, 0.8f, 0.5f); break; }
		case 42: { Cadran(Img::Cercle, FLinearColor(1.3f, 0.7f, 1.25f), 0.8f, 0.45f, 0); Eclats(M, P, 9, R * 0.6f, 280, FLinearColor(1.1f, 1.0f, 1.25f), 10, 0.8f); break; }
		case 43: { Fend(FLinearColor(0.02f, 0.017f, 0.016f), 1.2f, 0); for (int32 i = 0; i < 4; ++i) { Bouffee(M, P + Rond(R * 0.65f) + FVector(0, 0, 22), Rond(R * 0.3f) + FVector(0, 0, 16), FLinearColor(0.4f, 0.37f, 0.31f), 40, 104, Al(0.7f, 1.1f), 0.46f, true); } break; }
		case 44: { Eclats(M, P, 12, R * 0.6f, 300, FLinearColor(0.85f, 1.2f, 1.4f), 9, 0.8f); break; }
		case 45: { Fend(FLinearColor(0.02f, 0.017f, 0.016f), 1.3f, 0); Flammes(M, P, bFort ? 16 : 8, R * 0.75f, FLinearColor(1.8f, 0.6f, 0.14f), bFort ? 48 : 32, 170); break; }
		case 46: { for (int32 i = 0; i < 3; ++i) { Lame(M, P + FVector(0, 0, 46 + i * 12), i * 2.1f + Al(0, 0.6f), R, FLinearColor(1.5f, 0.35f, 0.2f), 0.26f, i % 2 ? -10 : 10, i * 0.04f); } break; }
		case 47: { for (int32 i = 0; i < 11; ++i) { const FVector D = Rond(1); FMobaGrain G; G.P = P + D * R * 0.5f + FVector(0, 0, 14); G.V = D * 6; G.T0 = 5; G.T1 = 3; G.Etire = R / 11; G.Vie = 0.45f; G.Retard = i * 0.02f; G.C = FLinearColor(0.95f, 0.82f, 0.48f); G.Image = Img::Trait; G.Pose = Pose::File; M->Jette(G); } break; }
		case 48: { Cadran(Img::Cercle, FLinearColor(1.5f, 0.7f, 1.05f), 0.9f, 0.5f, 2); Cadran(Img::Cercle, FLinearColor(0.45f, 0.9f, 1.5f), 0.65f, 0.5f, -2); break; }
		case 49: { Fend(FLinearColor(0.55f, 0.75f, 1.8f), 0.8f, 0.8f); break; }
		case 50: { Cadran(Img::Lueur, FLinearColor(0.45f, 0.02f, 0.04f), 0.95f, 1, 0); Fend(FLinearColor(0.02f, 0.017f, 0.016f), 1.4f, 0); break; }
		case 51: { Cadran(Img::Etoile, FLinearColor(0.4f, 0.8f, 1.8f), 0.7f, 0.3f, 1); break; }
		case 52: { Cadran(Img::Cercle, FLinearColor(1.5f, 1.05f, 0.35f), 0.95f, 0.5f, 4); break; }
		case 53: { for (int32 i = 0; i < 2; ++i) { Lame(M, P + FVector(0, 0, 46 + i * 12), i * 2.1f + Al(0, 0.6f), R, FLinearColor(1.5f, 0.5f, 0.25f), 0.26f, i % 2 ? -10 : 10, i * 0.04f); } for (int32 i = 0; i < 4; ++i) { Bouffee(M, P + Rond(R * 0.65f) + FVector(0, 0, 22), Rond(R * 0.3f) + FVector(0, 0, 16), FLinearColor(0.03f, 0.03f, 0.05f), 40, 104, Al(0.7f, 1.1f), 0.46f, true); } break; }
		case 54: { for (int32 i = 0; i < 12; ++i) { const FVector D = Rond(1); FMobaGrain G; G.P = P + D * R * 0.5f + FVector(0, 0, 14); G.V = D * 6; G.T0 = 5; G.T1 = 3; G.Etire = R / 11; G.Vie = 0.45f; G.Retard = i * 0.02f; G.C = FLinearColor(1.2f, 1.05f, 1.5f); G.Image = Img::Trait; G.Pose = Pose::File; M->Jette(G); } break; }
		case 55: { for (int32 i = 0; i < 5; ++i) { Bouffee(M, P + Rond(R * 0.65f) + FVector(0, 0, 22), Rond(R * 0.3f) + FVector(0, 0, 16), FLinearColor(0.18f, 0.32f, 0.07f), 40, 104, Al(0.7f, 1.1f), 0.46f, true); } break; }
		case 56: { for (int32 i = 0; i < 2; ++i) { Lame(M, P + FVector(0, 0, 46 + i * 12), i * 2.1f + Al(0, 0.6f), R, FLinearColor(1.3f, 0.25f, 0.45f), 0.26f, i % 2 ? -10 : 10, i * 0.04f); } break; }
		case 57: { for (int32 i = 0; i < 6; ++i) { Bouffee(M, P + Rond(R * 0.65f) + FVector(0, 0, 22), Rond(R * 0.3f) + FVector(0, 0, 16), FLinearColor(0.018f, 0.016f, 0.015f), 40, 104, Al(0.7f, 1.1f), 0.46f, true); } break; }
		case 58: { for (int32 i = 0; i < 7; ++i) { Bouffee(M, P + Rond(R * 0.65f) + FVector(0, 0, 22), Rond(R * 0.3f) + FVector(0, 0, 16), FLinearColor(0.15f, 0.33f, 0.03f), 40, 104, Al(0.7f, 1.1f), 0.46f, true); } Cadran(Img::Lueur, FLinearColor(0.25f, 0.5f, 0.03f), 1, 1, 0); break; }
		case 59: { Cadran(Img::Cercle, FLinearColor(0.55f, 0.9f, 1.7f), 0.95f, 0.7f, 0); for (int32 i = 0; i < 4; ++i) { Bouffee(M, P + Rond(R * 0.65f) + FVector(0, 0, 22), Rond(R * 0.3f) + FVector(0, 0, 16), FLinearColor(0.03f, 0.045f, 0.1f), 40, 104, Al(0.7f, 1.1f), 0.46f, true); } break; }
		case 60: { Cadran(Img::Rune, FLinearColor(1.5f, 1.1f, 0.35f), 0.8f, 0.6f, 2.5f); break; }
		case 61: { Fend(FLinearColor(0.02f, 0.017f, 0.016f), 1.6f, 0); for (int32 i = 0; i < 1; ++i) { Lame(M, P + FVector(0, 0, 46 + i * 12), i * 2.1f + Al(0, 0.6f), R, FLinearColor(1.2f, 0.15f, 0.08f), 0.26f, i % 2 ? -10 : 10, i * 0.04f); } break; }
		case 62: { Fend(FLinearColor(0.02f, 0.017f, 0.016f), 1.2f, 0); for (int32 i = 0; i < 1; ++i) { FMobaGrain G = Sol(P, R * (0.6f + 0.2f * i), FLinearColor(0.35f, 0.75f, 1.3f), Img::Onde, 0.65f, 0.7f); G.Retard = 0.12f * (i + 1); M->Jette(G); } break; }
		case 63: { for (int32 i = 0; i < 2; ++i) { FMobaGrain G = Sol(P, R * (0.6f + 0.2f * i), FLinearColor(1.2f, 0.5f, 0.4f), Img::Onde, 0.65f, 0.7f); G.Retard = 0.12f * (i + 1); M->Jette(G); } break; }
		case 64: { Cadran(Img::Cercle, FLinearColor(1.5f, 0.85f, 0.25f), 0.9f, 0.6f, 1); for (int32 i = 0; i < 3; ++i) { Bouffee(M, P + Rond(R * 0.65f) + FVector(0, 0, 22), Rond(R * 0.3f) + FVector(0, 0, 16), FLinearColor(0.48f, 0.27f, 0.08f), 40, 104, Al(0.7f, 1.1f), 0.46f, true); } break; }
		case 65: { for (int32 i = 0; i < 3; ++i) { Lame(M, P + FVector(0, 0, 46 + i * 12), i * 2.1f + Al(0, 0.6f), R, FLinearColor(1.3f, 0.12f, 0.22f), 0.26f, i % 2 ? -10 : 10, i * 0.04f); } break; }
		case 66: { Cadran(Img::Spirale, FLinearColor(0.5f, 1.2f, 0.35f), 0.95f, 0.6f, 5); Fend(FLinearColor(0.03f, 0.024f, 0.012f), 1.4f, 0); break; }
		case 67: { Fend(FLinearColor(1.6f, 0.7f, 0.18f), 1, 0.9f); break; }
		case 68: { for (int32 i = 0; i < 1; ++i) { Lame(M, P + FVector(0, 0, 46 + i * 12), i * 2.1f + Al(0, 0.6f), R, FLinearColor(1.5f, 0.85f, 0.35f), 0.26f, i % 2 ? -10 : 10, i * 0.04f); } for (int32 i = 0; i < 4; ++i) { Bouffee(M, P + Rond(R * 0.65f) + FVector(0, 0, 22), Rond(R * 0.3f) + FVector(0, 0, 16), FLinearColor(0.44f, 0.27f, 0.13f), 40, 104, Al(0.7f, 1.1f), 0.46f, true); } break; }
		case 69: { for (int32 i = 0; i < 2; ++i) { Lame(M, P + FVector(0, 0, 46 + i * 12), i * 2.1f + Al(0, 0.6f), R, FLinearColor(1.3f, 0.95f, 0.35f), 0.26f, i % 2 ? -10 : 10, i * 0.04f); } for (int32 i = 0; i < 3; ++i) { Bouffee(M, P + Rond(R * 0.65f) + FVector(0, 0, 22), Rond(R * 0.3f) + FVector(0, 0, 16), FLinearColor(0.03f, 0.025f, 0.022f), 40, 104, Al(0.7f, 1.1f), 0.46f, true); } break; }
		case 70: { Flammes(M, P, bFort ? 16 : 8, R * 0.75f, FLinearColor(0.35f, 0.8f, 1.8f), bFort ? 48 : 32, 170); Fend(FLinearColor(0.02f, 0.017f, 0.016f), 1.5f, 0); break; }
		case 71: { for (int32 i = 0; i < 3; ++i) { Lame(M, P + FVector(0, 0, 46 + i * 12), i * 2.1f + Al(0, 0.6f), R, FLinearColor(1.5f, 0.6f, 0.45f), 0.26f, i % 2 ? -10 : 10, i * 0.04f); } break; }
		case 72: { for (int32 i = 0; i < 2; ++i) { FMobaGrain G = Sol(P, R * (0.6f + 0.2f * i), FLinearColor(0.7f, 1, 0.8f), Img::Onde, 0.65f, 0.7f); G.Retard = 0.12f * (i + 1); M->Jette(G); } for (int32 i = 0; i < 3; ++i) { Bouffee(M, P + Rond(R * 0.65f) + FVector(0, 0, 22), Rond(R * 0.3f) + FVector(0, 0, 16), FLinearColor(0.13f, 0.2f, 0.16f), 40, 104, Al(0.7f, 1.1f), 0.46f, true); } break; }
		case 73: { Fend(FLinearColor(0.02f, 0.017f, 0.016f), 1.4f, 0); for (int32 i = 0; i < 4; ++i) { Bouffee(M, P + Rond(R * 0.65f) + FVector(0, 0, 22), Rond(R * 0.3f) + FVector(0, 0, 16), FLinearColor(0.42f, 0.43f, 0.46f), 40, 104, Al(0.7f, 1.1f), 0.46f, true); } break; }
		case 74: { for (int32 i = 0; i < 2; ++i) { FMobaGrain G = Sol(P, R * (0.6f + 0.2f * i), FLinearColor(1.2f, 0.8f, 0.3f), Img::Onde, 0.65f, 0.7f); G.Retard = 0.12f * (i + 1); M->Jette(G); } Cadran(Img::Lueur, FLinearColor(0.7f, 0.42f, 0.08f), 0.9f, 0.8f, 0); break; }
		case 75: { Flammes(M, P, bFort ? 16 : 8, R * 0.75f, FLinearColor(0.9f, 0.38f, 1.8f), bFort ? 48 : 32, 170); Cadran(Img::Rune, FLinearColor(0.75f, 0.35f, 1.4f), 0.9f, 0.8f, -0.5f); break; }
		case 76: { Fend(FLinearColor(1.9f, 0.5f, 0.08f), 2, 0.9f); for (int32 i = 0; i < 4; ++i) { Bouffee(M, P + Rond(R * 0.65f) + FVector(0, 0, 22), Rond(R * 0.3f) + FVector(0, 0, 16), FLinearColor(0.1f, 0.085f, 0.08f), 40, 104, Al(0.7f, 1.1f), 0.46f, true); } break; }
		case 77: { Fend(FLinearColor(0.02f, 0.017f, 0.016f), 1.8f, 0); Eclats(M, P, bFort ? 16 : 8, R * 0.7f, 340, FLinearColor(0.38f, 0.39f, 0.41f), 13, 0); break; }
		case 78: { Fend(FLinearColor(0.02f, 0.017f, 0.016f), 1.6f, 0); for (int32 i = 0; i < 5; ++i) { Bouffee(M, P + Rond(R * 0.65f) + FVector(0, 0, 22), Rond(R * 0.3f) + FVector(0, 0, 16), FLinearColor(0.24f, 0.18f, 0.11f), 40, 104, Al(0.7f, 1.1f), 0.46f, true); } break; }
		case 79: { Cadran(Img::Cercle, FLinearColor(0.45f, 0.8f, 1.5f), 0.95f, 0.35f, 0); Cadran(Img::Cercle, FLinearColor(0.45f, 0.8f, 1.5f), 0.6f, 0.5f, 0); break; }
		case 80: { for (int32 i = 0; i < 3; ++i) { FMobaGrain G = Sol(P, R * (0.6f + 0.2f * i), FLinearColor(0.6f, 1.3f, 1.05f), Img::Onde, 0.65f, 0.7f); G.Retard = 0.12f * (i + 1); M->Jette(G); } break; }
		case 81: { for (int32 i = 0; i < 5; ++i) { Bouffee(M, P + Rond(R * 0.65f) + FVector(0, 0, 22), Rond(R * 0.3f) + FVector(0, 0, 16), FLinearColor(0.02f, 0.018f, 0.02f), 40, 104, Al(0.7f, 1.1f), 0.46f, true); } Cadran(Img::Spirale, FLinearColor(1.4f, 0.65f, 0.08f), 0.9f, 0.6f, -7); break; }
		case 82: { Cadran(Img::Lueur, FLinearColor(0.9f, 0.55f, 0.1f), 0.95f, 1, 0); for (int32 i = 0; i < 3; ++i) { Bouffee(M, P + Rond(R * 0.65f) + FVector(0, 0, 22), Rond(R * 0.3f) + FVector(0, 0, 16), FLinearColor(0.42f, 0.38f, 0.3f), 40, 104, Al(0.7f, 1.1f), 0.46f, true); } break; }
		case 83: { Flammes(M, P, bFort ? 16 : 8, R * 0.75f, FLinearColor(1.8f, 0.5f, 0.12f), bFort ? 48 : 32, 170); break; }
		case 84: { Cadran(Img::Rune, FLinearColor(0.9f, 0.75f, 1.4f), 0.85f, 1, 0.5f); Scintille(M, P, 10, R * 0.8f, FLinearColor(1.2f, 1.0f, 1.8f), 15, 70); break; }
		case 85: { Cadran(Img::Cercle, FLinearColor(0.45f, 1.4f, 0.85f), 0.9f, 0.6f, 0); Cadran(Img::Spirale, FLinearColor(0.35f, 1.1f, 0.7f), 0.7f, 0.6f, 5); break; }
		case 86: { Flammes(M, P, bFort ? 16 : 8, R * 0.75f, FLinearColor(1.8f, 1, 0.4f), bFort ? 48 : 32, 170); Cadran(Img::Cercle, FLinearColor(1.4f, 0.95f, 0.4f), 0.9f, 0.6f, 0); break; }
		case 87: { Fend(FLinearColor(0.035f, 0.045f, 0.015f), 1.6f, 0); Cadran(Img::Spirale, FLinearColor(1.1f, 0.15f, 0.6f), 0.8f, 0.5f, 4); break; }
		case 88: { Cadran(Img::Rune, FLinearColor(0.25f, 1.2f, 1.05f), 0.95f, 1, -0.4f); for (int32 i = 0; i < 8; ++i) { const FVector D = Rond(1); FMobaGrain G; G.P = P + D * R * 0.5f + FVector(0, 0, 14); G.V = D * 6; G.T0 = 5; G.T1 = 3; G.Etire = R / 11; G.Vie = 0.45f; G.Retard = i * 0.02f; G.C = FLinearColor(0.14f, 0.15f, 0.16f); G.Image = Img::Trait; G.Pose = Pose::File; M->Jette(G); } break; }
		case 89: { for (int32 i = 0; i < 3; ++i) { FMobaGrain G = Sol(P, R * (0.6f + 0.2f * i), FLinearColor(0.4f, 1.1f, 1.4f), Img::Onde, 0.65f, 0.7f); G.Retard = 0.12f * (i + 1); M->Jette(G); } break; }
		case 90: { Cadran(Img::Etoile, FLinearColor(1.4f, 1.15f, 0.5f), 1, 0.5f, 0.4f); Cadran(Img::Cercle, FLinearColor(1.4f, 1.15f, 0.5f), 0.9f, 0.6f, 0); break; }
		default: Eclats(M, P, FMath::Clamp(FMath::RoundToInt(R / 36), 4, 10), R * 0.4f, 300, C, 9, 1); break;
		}
	}
}

void MobaFlux::Depart(const UObject* Ctx, int32 Style, const FVector& P, const FVector& Dir, const FLinearColor& C)
{
	if (FMobaCapte::Prend(EEvt::Depart, Style, P, Dir, C)) { return; }
	SORT;
	if (Style == 240)                                             // cristal du sbire mage : une lueur et trois eclats
	{
		Flash(M, P, C, 34, 0.18f, 0.9f); Scintille(M, P - FVector(0, 0, 12), 2, 9, C, 9, 30); return;
	}
	if (Style == 241)                                             // canon : eclair chaud, langue de feu, fumee qui roule
	{
		const FLinearColor Feu(1.6f, 0.62f, 0.16f); Flash(M, P, Feu, 62, 0.12f); Gerbe(M, P, Dir * 1.6f, 7, 520, Feu, 4.2f, 260);
		FMobaGrain G; G.P = P + Dir * 14; G.V = Dir * 170; G.Frein = 5; G.Vie = 0.16f; G.T0 = 20; G.T1 = 34; G.Etire = 1.7f; G.C = Teinte(Feu, 1.2f); G.Image = Img::Flamme; G.Pose = Pose::File; M->Jette(G);
		for (int32 i = 0; i < 4; ++i) { Bouffee(M, P + Dir * i * 9, Dir * Al(60, 170) + FVector(Al(-26, 26), Al(-26, 26), Al(18, 60)), FLinearColor(0.16f, 0.15f, 0.15f), 13, Al(38, 56), Al(0.6f, 1.1f), 0.44f, i % 2 == 0); }
		return;
	}
	if (Style == 242) { Flash(M, P, C, 92, 0.16f); Gerbe(M, P, Dir, 8, 560, C, 5, 200); return; }
	Flash(M, P, C, 74, 0.16f);
	Gerbe(M, P, Dir, 7, 520, C, 5, 250);
	switch (Style)
	{
	case 2: Bouffee(M, P, Dir * 90, FLinearColor(0.22f, 0.27f, 0.26f), 22, 62, 0.5f, 0.35f, true); break;
	case 3: Flammes(M, P, 4, 14, C, 24, 90); break;
	case 4: Eclats(M, P, 4, 14, 210, Roc, 8, 0); Bouffee(M, P, Dir * 60, Terre, 22, 60, 0.5f, 0.4f, true); break;
	case 5: Bouffee(M, P, Dir * 40, Violet, 26, 58, 0.45f, 0.65f); break;
	case 6: Scintille(M, P, 5, 26, C, 13, 60); break;
	default: Matiere(M, Style, P, Dir * 170, C, 6, 16, 1.2f); break;
	}
}

void MobaFlux::Sillage(const UObject* Ctx, int32 Style, const FVector& P, const FVector& Dir, const FLinearColor& C, float T)
{
	if (FMobaCapte::Prend(EEvt::Sillage, Style, P, Dir, C, T)) { return; }
	SORT;
	if (Style == 240)                                             // trait du mage : comete courte et une etincelle
	{
		FMobaGrain G; G.P = P; G.V = Dir * 20; G.C = Teinte(C, 1.5f); G.T0 = 15; G.T1 = 4; G.Etire = 2.0f; G.Pose = Pose::File; G.Vie = 0.20f; G.Image = Img::Lueur; G.Opac = 0.9f; M->Jette(G);
		if (Chance(0.45f)) { G = FMobaGrain(); G.P = P + FVector(Al(-4, 4), Al(-4, 4), Al(-4, 4)); G.V = -Dir * 30 + FVector(0, 0, 14); G.C = Teinte(C, 1.7f); G.T0 = 7; G.T1 = 1; G.Vie = 0.32f; G.Image = Img::Etoile; M->Jette(G); }
		return;
	}
	if (Style == 241)                                             // boulet : braise et ruban de fumee
	{
		FMobaGrain G; G.P = P; G.C = FLinearColor(1.7f, 0.60f, 0.14f); G.T0 = 17; G.T1 = 4; G.Vie = 0.18f; G.Image = Img::Lueur; M->Jette(G);
		if (Chance(0.75f)) { Bouffee(M, P, FVector(Al(-10, 10), Al(-10, 10), 16), FLinearColor(0.13f, 0.12f, 0.12f), 7, 24, 0.55f, 0.36f, true); }
		return;
	}
	FMobaGrain G; G.P = P; G.V = -Dir * 40; G.C = Teinte(C, 1.25f); G.T0 = 26 * T; G.T1 = 6 * T; G.Vie = 0.24f; G.Image = Img::Lueur; G.Opac = 0.75f; M->Jette(G);
	G = FMobaGrain(); G.P = P + FVector(Al(-9, 9), Al(-9, 9), Al(-9, 9)) * T; G.V = -Dir * Al(120, 260); G.C = Teinte(C, 1.7f); G.T0 = 4.5f * T; G.T1 = 1; G.Vie = Al(0.2f, 0.36f); G.Image = Img::Trait; G.Pose = Pose::File; G.Etire = 4; M->Jette(G);
	const FVector Q = P + FVector(Al(-8, 8), Al(-8, 8), Al(-6, 10)) * T;
	switch (Style)
	{
	case 1: if (Chance(0.5f)) { Flammes(M, Q, 1, 4, C, 13 * T, 40); } break;
	case 2:
		if (Chance(0.55f)) { Bouffee(M, Q, -Dir * 30, FLinearColor(0.20f, 0.25f, 0.24f), 9 * T, 30 * T, 0.55f, 0.28f, true); }
		if (Chance(0.22f)) { G = FMobaGrain(); G.P = Q; G.V = FVector(Al(-60, 60), Al(-60, 60), 30); G.Vie = 0.7f; G.Grav = 90; G.Frein = 1.5f; G.T0 = 7 * T; G.T1 = 5 * T; G.C = Teinte(C, 0.8f); G.Image = Img::Plume; G.Add = 0.4f; G.Rot = Al(0, 6); G.Tour = Al(-4, 4); M->Jette(G); }
		break;
	case 3:
		Flammes(M, Q, 1, 7 * T, C, 21 * T, 70);
		if (Chance(0.35f)) { Bouffee(M, Q, FVector(0, 0, 40), Suie, 12 * T, 36 * T, 0.7f, 0.42f); }
		break;
	case 4:
		if (Chance(0.6f)) { Bouffee(M, Q, -Dir * 20, Terre, 10 * T, 30 * T, 0.5f, 0.38f, true); }
		if (Chance(0.45f)) { Eclats(M, Q, 1, 4, 90, Roc, 7 * T, 0); }
		break;
	case 5: Bouffee(M, Q, -Dir * 24, Violet, 12 * T, 27 * T, 0.42f, 0.6f); break;
	case 6: if (Chance(0.65f)) { Scintille(M, Q, 1, 10 * T, C, 11 * T, 14); } break;
	default: if (Chance(0.6f)) { Matiere(M, Style, Q, -Dir * 45, C, 1, 6 * T, T); } break;
	}
}

void MobaFlux::Impact(const UObject* Ctx, int32 Style, const FVector& P, const FVector& Dir, const FLinearColor& C, float T)
{
	if (FMobaCapte::Prend(EEvt::Impact, Style, P, Dir, C, T)) { return; }
	SORT;
	if (Style == 240)
	{
		Flash(M, P, C, 30, 0.14f); Gerbe(M, P, Dir * 0.4f, 4, 230, C, 3.2f, 380);
		FMobaGrain E; E.P = P; E.C = Teinte(C, 1.5f); E.T0 = 10; E.T1 = 30; E.Vie = 0.2f; E.Image = Img::Onde; E.Opac = 0.8f; M->Jette(E); return;
	}
	if (Style == 241)                                             // le boulet eclate : feu bref, terre et fumee
	{
		const FLinearColor Feu(1.6f, 0.60f, 0.15f); const FVector S(P.X, P.Y, Moba::FloorZ(Ctx, P));
		Flash(M, P, Feu, 72, 0.14f); Gerbe(M, P, FVector(0, 0, 0.6f), 8, 420, Feu, 4.2f, 620); M->Jette(Sol(S, 74, Teinte(C, 1.1f), Img::Onde, 0.32f, 0.8f)); Eclats(M, S + FVector(0, 0, 14), 5, 16, 230, Roc, 7, 0);
		for (int32 i = 0; i < 3; ++i) { Bouffee(M, P + Rond(18), Rond(50) + FVector(0, 0, 50), i ? Terre : Suie, 18, Al(50, 74), Al(0.45f, 0.8f), 0.42f, i > 0); }
		return;
	}
	Flash(M, P, C, 58 * T, 0.15f);
	FMobaGrain G; G.P = P; G.C = Teinte(C, 1.8f); G.T0 = 30 * T; G.T1 = 62 * T; G.Vie = 0.16f; G.Image = Img::Etoile; G.Rot = Al(0, 1.57f); M->Jette(G);
	Gerbe(M, P, Dir * 0.5f, FMath::RoundToInt(5 + 5 * T), 430 * FMath::Sqrt(T), C, 4.4f * FMath::Sqrt(T));
	if (T < 0.65f) { return; }
	switch (Style)
	{
	case 1: Lame(M, P, Al(0, 6.28f), 74 * T, C, 0.2f, 5); break;
	case 2: Bouffee(M, P, Dir * 60, FLinearColor(0.20f, 0.25f, 0.24f), 20 * T, 58 * T, 0.5f, 0.35f, true); break;
	case 3: Flammes(M, P, 5, 24 * T, C, 27 * T, 120); Bouffee(M, P, FVector(0, 0, 60), Suie, 24 * T, 62 * T, 0.8f, 0.45f); break;
	case 4: Eclats(M, P, 6, 18, 260, Roc, 9 * T, 0); Bouffee(M, P, FVector(0, 0, 30), Terre, 26 * T, 70 * T, 0.6f, 0.45f, true); break;
	case 5: Lame(M, P, Al(0, 6.28f), 70 * T, C, 0.2f, -6); Bouffee(M, P, FVector(0, 0, 30), Violet, 24 * T, 56 * T, 0.5f, 0.65f); break;
	case 6: Scintille(M, P, 6, 34 * T, C, 15 * T, 70); Eclats(M, P, 3, 14, 200, C, 9 * T, 1); break;
	case 14: case 15: case 16: case 20: case 23: case 28: case 46: case 52: case 53: case 56: case 61: case 62: case 65: case 68: case 69: case 71: Lame(M, P, Al(0, 6.28f), 70 * T, Style == 15 ? FLinearColor(0.75f, 0.05f, 0.07f) : C, 0.2f, 6); [[fallthrough]];      // ceux qui tranchent
	default: Matiere(M, Style, P, Dir * 60 + FVector(0, 0, 90), C, FMath::RoundToInt(4 + 5 * T), 18 * T, 1.15f * FMath::Sqrt(T)); break;
	}
}

void MobaFlux::Onde(const UObject* Ctx, int32 Style, const FVector& P0, float R, const FLinearColor& C, bool bFort)
{
	if (FMobaCapte::Prend(EEvt::Onde, Style, P0, FVector::ZeroVector, C, R, 0, 0, bFort)) { return; }
	SORT;
	const FVector P(P0.X, P0.Y, Moba::FloorZ(Ctx, P0)), Mi = P + FVector(0, 0, 45);
	if (Style == 243)                                             // marteau du super-sbire : dalle fendue, gravats, poussiere
	{
		FMobaGrain F = Sol(P, R, FLinearColor(0.020f, 0.017f, 0.016f), Img::Fissure, 0.9f, 0.7f); F.Add = 0; F.T0 = R * 0.8f; M->Jette(F);
		Eclats(M, P + FVector(0, 0, 8), 4, R * 0.35f, 210, Roc, 8, 0);
		for (int32 i = 0; i < 3; ++i) { const FVector D = Rond(1); Bouffee(M, P + D * R * 0.4f + FVector(0, 0, 16), D * R * 0.9f + FVector(0, 0, 26), Terre, 20, 56, Al(0.45f, 0.7f), 0.30f, true); }
		return;
	}
	FMobaGrain G = Sol(P, R, Teinte(C, 1.5f), Img::Onde, bFort ? 0.62f : 0.42f, 0.95f); M->Jette(G);
	G = Sol(P, R * 0.72f, C, Img::Lueur, 0.30f, 0.45f); G.T0 = R * 0.5f; M->Jette(G);
	Flash(M, Mi, C, FMath::Min(R * 0.55f, 210.f), 0.18f, 0.8f);
	const int32 N = FMath::Clamp(FMath::RoundToInt(R / 18), 8, bFort ? 34 : 20);
	for (int32 i = 0; i < N; ++i)                                // traits qui suivent le bord de l'onde
	{
		const float A = (i + Al(0, 0.8f)) * UE_TWO_PI / N; const FVector D(FMath::Cos(A), FMath::Sin(A), 0);
		G = FMobaGrain(); G.P = P + D * R * 0.35f + FVector(0, 0, Al(14, 40)); G.V = D * R * Al(1.7f, 2.9f) + FVector(0, 0, Al(20, 150)); G.Grav = 420; G.Frein = 2.4f; G.Vie = Al(0.3f, 0.55f); G.T0 = Al(4, 7); G.T1 = 1.5f; G.C = Teinte(C, 1.8f); G.Image = Img::Trait; G.Pose = Pose::File; G.Etire = 3.6f; M->Jette(G);
	}
	switch (Style)
	{
	case 1:                                                      // Kaldor : la lame balaie tout le tour
		Lame(M, P + FVector(0, 0, 70), Al(0, 6.28f), R, C, 0.30f, 13); Lame(M, P + FVector(0, 0, 58), Al(0, 6.28f), R * 0.8f, Teinte(C, 0.8f), 0.30f, 13, 0.05f);
		if (bFort) { G = Sol(P, R * 0.9f, C, Img::Fissure, 1.5f, 0.9f); G.T0 = R * 0.7f; M->Jette(G); Flammes(M, P, 14, R * 0.8f, C, 34, 150); Eclats(M, P, 8, R * 0.5f, 330, Roc, 11, 0); }
		break;
	case 2:                                                      // Sylve : traits qui se plantent, brume et plumes
		for (int32 i = 0; i < 12; ++i) { G = FMobaGrain(); G.P = P + Rond(R * FMath::Sqrt(FMath::FRand())) + FVector(0, 0, 420); G.V = FVector(120, 0, -2100); G.Vie = 0.2f; G.Retard = Al(0, 0.16f); G.T0 = 8; G.T1 = 8; G.C = Teinte(C, 1.8f); G.Image = Img::Trait; G.Pose = Pose::File; G.Etire = 9; M->Jette(G); }
		for (int32 i = 0; i < 5; ++i) { Bouffee(M, P + Rond(R * 0.6f) + FVector(0, 0, 24), Rond(40), FLinearColor(0.20f, 0.25f, 0.24f), 40, 105, 0.8f, 0.28f, true); }
		break;
	case 3:                                                      // Ignara : couronne de flammes, sol brule
		Flammes(M, P, FMath::RoundToInt(N * (bFort ? 1.6f : 1.1f)), R * 0.92f, C, bFort ? 62 : 40, bFort ? 300 : 190);
		G = Sol(P, R * 0.8f, Teinte(C, 0.9f), Img::Fissure, bFort ? 2.2f : 1.3f, 0.85f); G.T0 = R * 0.6f; M->Jette(G);
		for (int32 i = 0; i < (bFort ? 9 : 4); ++i) { Bouffee(M, P + Rond(R * 0.55f) + FVector(0, 0, 50), Rond(60) + FVector(0, 0, 120), Suie, 44, bFort ? 150 : 95, Al(0.8f, 1.3f), 0.5f); }
		break;
	case 4:                                                      // Gorn : le sol eclate
		G = Sol(P, R * 0.95f, FLinearColor(0.018f, 0.015f, 0.014f), Img::Fissure, bFort ? 2.6f : 1.6f, 0.95f); G.Add = 0; G.T0 = R * 0.75f; M->Jette(G);
		Eclats(M, P, bFort ? 26 : 13, R * 0.8f, bFort ? 460 : 320, Roc, bFort ? 17 : 12, 0);
		for (int32 i = 0; i < (bFort ? 12 : 7); ++i) { const FVector D = Rond(1); Bouffee(M, P + D * R * 0.6f + FVector(0, 0, 26), D * R * 0.8f + FVector(0, 0, 40), Terre, 46, bFort ? 150 : 100, Al(0.7f, 1.1f), 0.42f, true); }
		break;
	case 5:                                                      // Vesper : croisement de lames dans l'ombre
		for (int32 i = 0; i < (bFort ? 5 : 3); ++i) { Lame(M, P + FVector(0, 0, 50 + i * 12), i * 2.1f + Al(0, 0.6f), R * Al(0.75f, 1.05f), C, 0.24f, i % 2 ? 9 : -9, i * 0.045f); }
		for (int32 i = 0; i < 7; ++i) { const FVector D = Rond(1); Bouffee(M, P + D * R * 0.4f + FVector(0, 0, 40), D * R * 0.9f, Violet, 34, 84, Al(0.5f, 0.8f), 0.62f); }
		break;
	case 6:                                                      // Elwen : pluie d'etoiles
		Scintille(M, P, bFort ? 26 : 13, R * 0.9f, C, 20, 130); Eclats(M, P, 6, R * 0.5f, 260, C, 11, 1);
		break;
	default: Sceau(M, Style, P, R, C, bFort); break;
	}
}

void MobaFlux::Elan(const UObject* Ctx, int32 Style, const FVector& P, const FVector& Dir, const FLinearColor& C)
{
	SORT;
	for (int32 i = 0; i < 2; ++i) { FMobaGrain G; G.P = P + FVector(Al(-26, 26), Al(-26, 26), Al(-60, 50)); G.V = -Dir * Al(80, 220); G.Vie = Al(0.22f, 0.4f); G.T0 = Al(5, 8); G.T1 = 2; G.C = Teinte(C, 1.5f); G.Image = Img::Trait; G.Pose = Pose::File; G.Etire = 7; M->Jette(G); }
	if (Style == 5) { Bouffee(M, P, -Dir * 30, Violet, 42, 66, 0.45f, 0.6f); }
	else if (Style == 1) { Flammes(M, P + FVector(0, 0, -50), 2, 24, C, 24, 60); }
	else { Bouffee(M, P + FVector(0, 0, -70), -Dir * 30, Terre, 22, 58, 0.5f, 0.35f, true); if (Style > 6 && Style < 91) { Matiere(M, Style, P + FVector(0, 0, -30), -Dir * 60, C, 1, 26, 1.2f); } }
}

void MobaFlux::Prepare(const UObject* Ctx, int32 Style, const FVector& P, float R, const FLinearColor& C, float T)
{
	if (FMobaCapte::Prend(EEvt::Prepare, Style, P, FVector::ZeroVector, C, R, T)) { return; }
	SORT;
	const FVector Q = P + Rond(R * 0.95f) + FVector(0, 0, 8);
	FMobaGrain G; G.P = Q; G.V = (P - Q) * 0.9f + FVector(0, 0, 60 + 120 * T); G.Vie = 0.5f; G.T0 = 5; G.T1 = 1; G.C = Teinte(C, 1.7f); G.Image = Style == 6 ? Img::Etoile : Img::Lueur; M->Jette(G);
	if (Style == 3) { Flammes(M, Q, 1, 6, C, 15 + 12 * T, 70); }
	else if (Style == 4) { Eclats(M, Q, 1, 5, 120, Roc, 6, 0); }
	else if (Style > 6 && Style < 91 && Chance(0.5f)) { Matiere(M, Style, Q, (P - Q) * 0.5f, C, 1, 6, 1); }
}

void MobaFlux::Colonne(const UObject* Ctx, const FVector& P0, float R, float H, const FLinearColor& C, float Vie)
{
	if (FMobaCapte::Prend(EEvt::Colonne, 0, P0, FVector::ZeroVector, C, R, H, Vie)) { return; }
	SORT;
	const FVector P(P0.X, P0.Y, Moba::FloorZ(Ctx, P0));
	FMobaGrain G; G.P = P; G.C = Teinte(C, 0.9f); G.T0 = R * 1.5f; G.T1 = R * 0.7f; G.Etire = H / (R * 2.2f); G.Vie = Vie; G.Image = Img::Lueur; G.Pose = Pose::Dresse; G.Opac = 0.55f; M->Jette(G);
	M->Jette(Sol(P, R * 1.6f, C, Img::Onde, Vie * 0.7f, 0.42f));
	for (int32 i = 0; i < 12; ++i)
	{
		G = FMobaGrain(); G.P = P + Rond(R * Al(0.5f, 1.2f)) + FVector(0, 0, Al(0, 40)); G.V = FVector(0, 0, H * Al(0.5f, 1.1f)); G.Frein = 1.2f; G.Vie = Vie * Al(0.6f, 1.1f); G.Retard = Al(0, 0.15f); G.T0 = i % 3 == 0 ? 13.f : 5.f; G.T1 = 1; G.C = Teinte(C, 1.7f); G.Image = i % 3 == 0 ? Img::Etoile : Img::Trait; G.Pose = i % 3 == 0 ? Pose::Face : Pose::File; G.Etire = i % 3 == 0 ? 1.f : 3.f; M->Jette(G);
	}
}

void MobaFlux::Coup(const UObject* Ctx, const FVector& P, const FVector& Dir, const FLinearColor& C, float T)
{
	if (FMobaCapte::Prend(EEvt::Coup, 0, P, Dir, C, T)) { return; }
	SORT;
	Lame(M, P - Dir * 34 * T, (float)FMath::Atan2(Dir.Y, Dir.X) - 0.7f, 84 * T, C, 0.17f, 8);
	Gerbe(M, P, Dir, 4, 330, C, 3.6f * T);
}

void MobaFlux::Entaille(const UObject* Ctx, const FVector& P, const FVector& Dir, const FLinearColor& C, float T)
{
	if (FMobaCapte::Prend(EEvt::Entaille, 0, P, Dir, C, T)) { return; }
	MOTEUR;
	Lame(M, P - Dir * 26 * T, (float)FMath::Atan2(Dir.Y, Dir.X) - 0.6f, 52 * T, Teinte(C, 0.7f) + FLinearColor(0.35f, 0.32f, 0.30f, 0), 0.14f, 9);
	Gerbe(M, P, -Dir * 0.3f, 3, 260, FLinearColor(1.3f, 0.86f, 0.42f), 2.8f, 700);
}

// Attaques de base : couleur eteinte, un ou deux grains, jamais d'eclair ni d'onde.
namespace { FLinearColor Mate(const FLinearColor& C, float K) { const float L = C.R * 0.30f + C.G * 0.59f + C.B * 0.11f; return FLinearColor(FMath::Lerp(C.R, L, 0.35f) * K, FMath::Lerp(C.G, L, 0.35f) * K, FMath::Lerp(C.B, L, 0.35f) * K); } }

void MobaFlux::TirDepart(const UObject* Ctx, int32 Style, const FVector& P, const FVector& Dir, const FLinearColor& C)
{
	if (FMobaCapte::Prend(EEvt::TirDepart, Style, P, Dir, C)) { return; }
	MOTEUR;
	if (Style == 241)                                             // canon : une bouffee de poudre
	{
		Flash(M, P, FLinearColor(0.70f, 0.27f, 0.08f), 24, 0.09f, 0.6f);
		for (int32 i = 0; i < 2; ++i) { Bouffee(M, P + Dir * i * 9, Dir * Al(50, 110) + FVector(0, 0, Al(12, 36)), FLinearColor(0.16f, 0.15f, 0.15f), 9, Al(24, 34), Al(0.45f, 0.7f), 0.30f, true); }
		return;
	}
	Flash(M, P, Mate(C, 0.6f), Style == 240 ? 12.f : 17.f, 0.10f, 0.5f);
}

void MobaFlux::TirVol(const UObject* Ctx, int32 Style, const FVector& P, const FVector& Dir, const FLinearColor& C)
{
	MOTEUR;
	if (Style == 241) { if (Chance(0.5f)) { Bouffee(M, P, FVector(Al(-8, 8), Al(-8, 8), 12), FLinearColor(0.13f, 0.12f, 0.12f), 5, 14, 0.4f, 0.24f, true); } return; }
	FMobaGrain G; G.P = P; G.V = Dir * 20; G.C = Mate(C, 0.65f); G.T0 = Style == 240 ? 6.5f : 9.f; G.T1 = 2; G.Etire = 2.2f; G.Pose = Pose::File; G.Vie = 0.13f; G.Image = Img::Lueur; G.Opac = 0.5f; M->Jette(G);
}

void MobaFlux::TirChoc(const UObject* Ctx, int32 Style, const FVector& P, const FVector& Dir, const FLinearColor& C)
{
	if (FMobaCapte::Prend(EEvt::TirChoc, Style, P, Dir, C)) { return; }
	MOTEUR;
	if (Style == 241)                                             // le boulet : un peu de terre et de fumee
	{
		const FVector S(P.X, P.Y, Moba::FloorZ(Ctx, P));
		Flash(M, P, FLinearColor(0.70f, 0.26f, 0.08f), 28, 0.10f, 0.6f); Eclats(M, S + FVector(0, 0, 14), 3, 12, 170, Roc, 5, 0); Bouffee(M, P, Rond(30) + FVector(0, 0, 34), Terre, 13, 38, 0.5f, 0.32f, true);
		return;
	}
	Flash(M, P, Mate(C, 0.6f), Style == 240 ? 12.f : 19.f, 0.10f, 0.55f);
	Gerbe(M, P, Dir * 0.4f, Style == 240 ? 2 : 3, 210, Mate(C, 0.5f), 2.4f);
}

void MobaFlux::Frappe(const UObject* Ctx, const FVector& P, const FVector& Dir, const FLinearColor& C, float T)
{
	if (FMobaCapte::Prend(EEvt::Frappe, 0, P, Dir, C, T)) { return; }
	MOTEUR;
	Lame(M, P - Dir * 26 * T, (float)FMath::Atan2(Dir.Y, Dir.X) - 0.65f, 52 * T, Mate(C, 0.42f) + FLinearColor(0.06f, 0.055f, 0.05f, 0), 0.13f, 8);
	Gerbe(M, P, Dir * 0.3f, 2, 220, FLinearColor(0.55f, 0.38f, 0.20f), 2.2f, 700);
}

void MobaFlux::Pas(const UObject* Ctx, const FVector& P, float T)
{
	if (FMobaCapte::Prend(EEvt::Pas, 0, P, FVector::ZeroVector, FLinearColor::White, T)) { return; }
	MOTEUR;
	Bouffee(M, P + Rond(16) + FVector(0, 0, 8), FVector(0, 0, 14), Teinte(Terre, 1.25f), 12 * T, 40 * T, 0.6f, 0.30f, true);
}

void MobaFlux::Foudre(const UObject* Ctx, const FVector& A, const FVector& B, const FLinearColor& C)
{
	if (FMobaCapte::Prend(EEvt::Foudre, 0, A, B, C)) { return; }
	SORT;
	const FVector D = B - A; const float L = (float)D.Size();
	for (int32 i = 0; i < 2; ++i) { FMobaGrain G; G.P = (A + B) * 0.5f; G.V = D.GetSafeNormal() * (i ? -0.1f : 0.1f); G.T0 = 120; G.T1 = 90; G.Etire = L / 2 / 105; G.Vie = 0.20f; G.Retard = i * 0.07f; G.C = Teinte(C, 2.4f); G.Image = Img::Eclair; G.Pose = Pose::File; M->Jette(G); }
	FMobaGrain G; G.P = (A + B) * 0.5f; G.V = D.GetSafeNormal() * 0.1f; G.T0 = 46; G.T1 = 20; G.Etire = L / 2 / 33; G.Vie = 0.22f; G.C = C; G.Image = Img::Lueur; G.Pose = Pose::File; G.Opac = 0.7f; M->Jette(G);
	Flash(M, A, C, 90, 0.2f);
}

void MobaFlux::Mort(const UObject* Ctx, const FVector& P, const FLinearColor& C, float R, bool bChampion)
{
	if (FMobaCapte::Prend(EEvt::Mort, 0, P, FVector::ZeroVector, C, R, 0, 0, bChampion)) { return; }
	SORT;
	for (int32 i = 0; i < (bChampion ? 6 : 3); ++i) { Bouffee(M, P + Rond(R * 0.6f) + FVector(0, 0, 24), Rond(60) + FVector(0, 0, 24), Terre, R * 0.45f, R * 1.35f, Al(0.5f, 0.9f), 0.36f, true); }
	for (int32 i = 0; i < (bChampion ? 12 : 3); ++i) { FMobaGrain G; G.P = P + Rond(R * 0.5f) + FVector(0, 0, Al(20, 80)); G.V = FVector(0, 0, Al(70, 170)); G.Vie = Al(0.7f, 1.4f); G.Remous = 40; G.T0 = Al(4, 8); G.T1 = 1; G.C = Teinte(C, 1.6f); G.Image = Img::Lueur; M->Jette(G); }
	if (bChampion) { FMobaGrain G; G.P = P; G.C = Teinte(C, 0.8f); G.T0 = 60; G.T1 = 26; G.Etire = 4.5f; G.Vie = 1.1f; G.Pose = Pose::Dresse; G.Opac = 0.5f; M->Jette(G); }
}

void MobaFlux::Ruine(const UObject* Ctx, const FVector& P, const FLinearColor& C, float R)
{
	if (FMobaCapte::Prend(EEvt::Ruine, 0, P, FVector::ZeroVector, C, R)) { return; }
	SORT;
	Onde(Ctx, 4, P, R, C, true); Flash(M, P + FVector(0, 0, 200), C, R * 0.9f, 0.3f);
	Eclats(M, P + FVector(0, 0, 160), 14, 60, 420, C, 17, 1);
	for (int32 i = 0; i < 16; ++i) { Bouffee(M, P + Rond(R * 0.4f) + FVector(0, 0, Al(20, 260)), Rond(130) + FVector(0, 0, Al(40, 150)), i % 3 ? Terre : Suie, 80, Al(180, 260), Al(1.2f, 2.4f), 0.55f, i % 2 == 0); }
}

void MobaFlux::Or(const UObject* Ctx, const FVector& P)
{
	MOTEUR;
	for (int32 i = 0; i < 6; ++i)
	{
		FMobaGrain G; G.P = P + Rond(16) + FVector(0, 0, Al(0, 14)); G.V = Rond(70) + FVector(0, 0, Al(170, 270)); G.Grav = 430; G.Frein = 0.6f; G.Vie = Al(0.40f, 0.62f); G.T0 = Al(3.6f, 5.2f); G.T1 = 1.f;
		G.C = FLinearColor(1.7f, 1.05f, 0.28f); G.Image = Img::Eclat; G.Tour = Al(-9, 9); M->Jette(G);
	}
	FMobaGrain G; G.P = P; G.Vie = 0.18f; G.T0 = 20; G.T1 = 30; G.C = FLinearColor(0.9f, 0.55f, 0.15f); G.Opac = 0.5f; G.Image = Img::Lueur; M->Jette(G);
}

void MobaFlux::Clic(const UObject* Ctx, const FVector& P0, const FLinearColor& C, float R)
{
	SORT;
	const FVector P(P0.X, P0.Y, Moba::FloorZ(Ctx, P0) + 8); const float Q0 = Al(0, 0.5f);
	for (int32 i = 0; i < 4; ++i)
	{
		const float A = UE_HALF_PI * i + 0.785f; const FVector D(FMath::Cos(A), FMath::Sin(A), 0);
		FMobaGrain G; G.P = P + D * R * 1.35f; G.V = -D * R * 4.6f; G.Frein = 4.6f; G.Vie = 0.42f; G.T0 = R * 0.34f; G.T1 = R * 0.20f; G.Etire = 1.15f; G.C = Teinte(C, 1.5f); G.Image = Img::Eclat; G.Pose = Pose::Sol; G.Rot = (float)FMath::Atan2(D.X, -D.Y); M->Jette(G);
	}
	FMobaGrain G = Sol(P - FVector(0, 0, 7), R * 0.30f, Teinte(C, 1.4f), Img::Onde, 0.34f, 0.9f); G.T0 = R * 1.05f; M->Jette(G);
	G = Sol(P - FVector(0, 0, 7), R * 0.9f, C, Img::Lueur, 0.30f, 0.45f); M->Jette(G);
	for (int32 i = 0; i < 5; ++i) { G = FMobaGrain(); G.P = P + Rond(R * 0.5f); G.V = FVector(0, 0, Al(60, 150)); G.Frein = 1.5f; G.Vie = Al(0.3f, 0.55f); G.Retard = Q0 * 0.2f; G.T0 = 4.2f; G.T1 = 0.6f; G.C = Teinte(C, 1.9f); G.Image = Img::Lueur; M->Jette(G); }
}

void MobaFlux::Autel(const UObject* Ctx, const FVector& P, const FLinearColor& C, bool bEveille, bool bTenu, float Prise, const FLinearColor& CPrise)
{
	MOTEUR;
	if (Prise > 0)                                               // la derniere rune allumee lache quelques etincelles vers le cristal
	{
		const float A = -UE_HALF_PI + Prise * UE_TWO_PI; const FVector Q = P + FVector(FMath::Cos(A), FMath::Sin(A), 0) * 196 + FVector(0, 0, 20);
		if (Chance(0.75f)) { FMobaGrain G; G.P = Q; G.V = FVector(0, 0, Al(40, 110)) + (P - Q) * 0.25f; G.Remous = 18; G.Vie = Al(0.6f, 1.1f); G.T0 = Al(3, 6); G.T1 = 1; G.C = Teinte(CPrise, 1.4f); G.Image = Img::Lueur; M->Jette(G); }
	}
	else if (bEveille || bTenu)                                  // au repos : une braise de temps en temps
	{
		if (Chance(0.05f)) { FMobaGrain G; G.P = P + Rond(Al(60, 190)) + FVector(0, 0, 20); G.V = FVector(0, 0, Al(20, 50)); G.Remous = 14; G.Vie = Al(1.6f, 2.6f); G.T0 = Al(3, 5); G.T1 = 1; G.C = Teinte(C, 1.0f); G.Image = Img::Lueur; G.Opac = 0.7f; M->Jette(G); }
	}
}

/** Ce que chaque champion degage en permanence : discret, mais reconnaissable. */
static void Presence(AMobaParticules* M, const AMobaHero* H)
{
	const FVector P = H->GetActorLocation(), Pieds = H->Ground(), Cote = H->GetActorRightVector(), Face = H->GetActorForwardVector(); const bool bBouge = H->IsMovingNow(); const FLinearColor C = H->Def().Accent;
	auto Lueurs = [&](int32 N, const FVector& O, float R, float Monte, float T, float K, int32 Image, float Vie)
	{
		for (int32 i = 0; i < N; ++i) { FMobaGrain G; G.P = O + Rond(R * FMath::Sqrt(FMath::FRand())) + FVector(0, 0, Al(-30, 40)); G.V = FVector(0, 0, Monte * Al(0.6f, 1.4f)); G.Remous = 24; G.Vie = Vie * Al(0.7f, 1.2f); G.T0 = T * Al(0.7f, 1.2f); G.T1 = G.T0 * 0.5f; G.C = Teinte(C, K); G.Image = Image; G.Rot = Al(-0.3f, 0.3f); M->Jette(G); }
	};
	if (bBouge && Chance(0.18f)) { Bouffee(M, Pieds + Rond(12) + FVector(0, 0, 10), FVector(0, 0, 16), Teinte(Terre, 1.35f), 12, 42, 0.6f, 0.34f, true); }      // poussiere des pas
	M->Porte = H->GetVelocity() * 0.62f;
	switch (H->HeroIdx)
	{
	case 0:                                                      // Kaldor : la lame du crepuscule seme des braises
		if (Chance(0.40f)) { Lueurs(1, P + Cote * 42 + Face * 20, 30, 70, 6.0f, 2.2f, Img::Lueur, 0.7f); }
		if (Chance(0.18f)) { Flammes(M, P + Cote * 46 + Face * Al(0, 50) + FVector(0, 0, Al(-20, 10)), 1, 4, C, 17, 60); }
		break;
	case 1:                                                      // Sylve : brume aux pieds, feuilles et lucioles
		if (Chance(bBouge ? 0.20f : 0.10f)) { Bouffee(M, Pieds + Rond(34) + FVector(0, 0, 16), Rond(12) + FVector(0, 0, 8), FLinearColor(0.20f, 0.29f, 0.27f), 24, 68, 1.1f, 0.30f, true); }
		if (Chance(0.14f)) { Lueurs(1, P, 52, 24, 5.0f, 1.8f, Img::Lueur, 1.3f); }
		if (Chance(0.05f)) { FMobaGrain G; G.P = P + Rond(46) + FVector(0, 0, 60); G.V = FVector(Al(-26, 26), Al(-26, 26), -40); G.Remous = 30; G.Vie = 1.4f; G.T0 = G.T1 = 7.5f; G.Add = 0.35f; G.C = Teinte(C, 0.8f); G.Image = Img::Feuille; G.Tour = Al(-3, 3); G.Rot = Al(0, 6); M->Jette(G); }
		break;
	case 2:                                                      // Ignara : flammeches aux epaules, braises, chaleur au sol
		Flammes(M, P + Cote * (Chance(0.5f) ? 34 : -34) + FVector(0, 0, Al(-10, 46)), 1, 10, C, 21, 80);
		Lueurs(2, P, 50, 95, 6.0f, 2.4f, Img::Lueur, 1.0f);
		if (bBouge && Chance(0.6f)) { Flammes(M, Pieds + Rond(16) + FVector(0, 0, 8), 1, 5, C, 15, 40); }
		break;
	case 3:                                                      // Gorn : gravats qui tremblent, runes tiedes sur la pierre
		if (bBouge && Chance(0.7f)) { Eclats(M, Pieds + Rond(24) + FVector(0, 0, 6), 1, 6, 130, Roc, 8, 0); }
		if (Chance(0.40f)) { Lueurs(1, P + FVector(0, 0, 30), 44, 40, 6.5f, 1.8f, Img::Lueur, 0.9f); }
		if (!bBouge && Chance(0.10f)) { FMobaGrain G; G.P = Pieds + Rond(56) + FVector(0, 0, 4); G.V = FVector(0, 0, 70); G.Grav = 60; G.Vie = 1.5f; G.T0 = G.T1 = 6; G.C = Roc; G.Image = Img::Eclat; G.Add = 0; G.Tour = Al(-3, 3); M->Jette(G); }
		break;
	case 4:                                                      // Vesper : l'ombre colle a ses pas
		Bouffee(M, P + Rond(22) + FVector(0, 0, Al(-60, 40)), FVector(0, 0, 30), Violet, 17, 40, 0.7f, 0.55f);
		if (Chance(0.45f)) { Lueurs(1, P, 40, 50, 5.0f, 2.0f, Img::Lueur, 0.8f); }
		break;
	case 5:                                                      // Elwen : eclats de lune
		if (Chance(0.65f)) { Lueurs(1, P + FVector(0, 0, 40), 54, -26, 11.0f, 1.8f, Img::Etoile, 1.0f); }
		if (Chance(0.50f)) { Lueurs(1, P, 46, 30, 5.0f, 2.0f, Img::Lueur, 1.1f); }
		break;
	case 7: if (Chance(0.35f)) { Lueurs(1, P + FVector(0, 0, 60), 58, 10, 9.f, 1.7f, Img::Etoile, 1.3f); } break;      // une etoile suit Nerys
	case 8: if (Chance(0.30f)) { Bouffee(M, P - Face * 26 + FVector(0, 0, 60), FVector(0, 0, 60), FLinearColor(0.34f, 0.35f, 0.35f), 8, 30, 0.9f, 0.30f, true); } break;      // la vapeur du sac de Tobrek
	case 12: if (Chance(0.45f)) { FMobaGrain G; G.P = P + Cote * 44 + FVector(0, 0, -10); G.V = FVector(0, 0, 46); G.Vie = 0.6f; G.T0 = 12; G.T1 = 4; G.C = FLinearColor(0.25f, 1.3f, 0.6f); G.Image = Img::Flamme; G.Pose = Pose::File; G.Etire = 1.4f; M->Jette(G); } break;      // sa lanterne
	case 15: if (bBouge && Chance(0.35f)) { Matiere(M, 16, P + FVector(0, 0, -20), -H->GetVelocity() * 0.2f, C, 1, 30, 0.9f); } break;
	default: if (H->HeroIdx > 5 && Chance(bBouge ? 0.24f : 0.13f)) { Matiere(M, H->Style(), P + FVector(0, 0, Al(-40, 40)), FVector(0, 0, 14), C, 1, 40, 0.85f); } break;
	}
	M->Porte = FVector::ZeroVector;
}

void MobaFlux::Aura(const AMobaHero* H)
{
	const UObject* Ctx = H; SORT;
	const FVector P = H->GetActorLocation(), Pieds = H->Ground(); const float Temps = (float)H->GetWorld()->GetTimeSeconds();
	if (H->StunT > 0)                                            // etoiles qui tournent autour de la tete
	{
		for (int32 i = 0; i < 2; ++i) { const float A = Temps * 6 + i * UE_PI; FMobaGrain G; G.P = Pieds + FVector(FMath::Cos(A) * 34, FMath::Sin(A) * 34, H->HeadHeight() + 8); G.Vie = 0.28f; G.T0 = 15; G.T1 = 6; G.C = FLinearColor(2.0f, 1.5f, 0.4f); G.Image = Img::Etoile; M->Jette(G); }
	}
	if (H->RootT > 0) { FMobaGrain G; G.P = Pieds + Rond(38); G.V = FVector(0, 0, 60); G.Vie = 0.45f; G.T0 = 15; G.T1 = 9; G.Etire = 1.5f; G.C = FLinearColor(0.75f, 0.95f, 1.5f); G.Image = Img::Eclat; G.Pose = Pose::File; G.Add = 0.6f; M->Jette(G); }
	const FVector Tete3 = Pieds + FVector(0, 0, H->HeadHeight() + 6);
	auto Bulle = [&](int32 Im, const FLinearColor& Col, float T, float Monte, float P1) { if (Chance(P1)) { FMobaGrain G; G.P = Tete3 + Rond(16); G.V = FVector(0, 0, Monte); G.Vie = 0.8f; G.T0 = T; G.T1 = T * 0.5f; G.C = Col; G.Image = Im; G.Remous = 14; G.Rot = Al(-0.4f, 0.4f); M->Jette(G); } };
	if (H->CCt[ECC::Charme] > 0) { Bulle(Img::Plume, FLinearColor(1.7f, 0.55f, 1.3f), 11, 46, 0.55f); }
	if (H->CCt[ECC::Endormi] > 0) { Bulle(Img::Cercle, FLinearColor(0.75f, 0.70f, 1.5f), 9, 50, 0.35f); }
	if (H->CCt[ECC::Peur] > 0) { Bulle(Img::Fumee, FLinearColor(0.20f, 0.06f, 0.28f), 18, 40, 0.7f); }
	if (H->CCt[ECC::Provoque] > 0) { Bulle(Img::Eclat, FLinearColor(1.9f, 0.22f, 0.10f), 11, 40, 0.5f); }
	if (H->CCt[ECC::Silence] > 0 || H->CCt[ECC::Aveugle] > 0) { Bulle(Img::Spirale, FLinearColor(0.60f, 0.55f, 1.2f), 13, 8, 0.4f); }
	if (H->CCt[ECC::Supprime] > 0) { FMobaGrain G; G.P = P + Rond(46) + FVector(0, 0, Al(-40, 60)); G.V = (P - G.P) * 1.6f; G.Vie = 0.45f; G.T0 = 7; G.T1 = 2; G.Etire = 5; G.C = FLinearColor(1.6f, 0.25f, 1.2f); G.Image = Img::Trait; G.Pose = Pose::File; M->Jette(G); }
	if (H->FaibleT > 0 && Chance(0.3f)) { FMobaGrain G; G.P = P + Rond(30) + FVector(0, 0, 30); G.V = FVector(0, 0, -60); G.Vie = 0.7f; G.T0 = 6; G.T1 = 2; G.C = FLinearColor(0.55f, 0.35f, 0.9f); G.Image = Img::Eclat; M->Jette(G); }
	if (H->StaseT > 0) { FMobaGrain G; G.P = P + Rond(34) + FVector(0, 0, Al(-70, 70)); G.V = FVector(0, 0, 10); G.Vie = 0.6f; G.T0 = 9; G.T1 = 3; G.C = FLinearColor(1.9f, 1.4f, 0.4f); G.Image = Img::Etoile; M->Jette(G); }
	if (H->IsStealthed()) { if (Chance(0.4f)) { Bouffee(M, Pieds + Rond(20) + FVector(0, 0, 14), FVector(0, 0, 10), Violet, 16, 34, 0.5f, 0.35f); } return; }
	Presence(M, H);
	if (H->SlowT > 0 && Chance(0.5f)) { Bouffee(M, Pieds + Rond(24) + FVector(0, 0, 10), FVector::ZeroVector, FLinearColor(0.10f, 0.16f, 0.24f), 12, 32, 0.5f, 0.4f, true); }
	if (H->Shield > 0) { const FVector D = FVector(Al(-1, 1), Al(-1, 1), Al(-0.6f, 1)).GetSafeNormal(); FMobaGrain G; G.P = P + D * 66; G.V = FVector(0, 0, 24); G.Vie = 0.4f; G.T0 = 13; G.T1 = 3; G.C = FLinearColor(1.7f, 1.25f, 0.5f); G.Image = Chance(0.5f) ? Img::Eclat : Img::Etoile; G.Rot = Al(0, 6); M->Jette(G); }
	if (H->BuffAST > 0) { FMobaGrain G; G.P = Pieds + Rond(30) + FVector(0, 0, 20); G.V = FVector(0, 0, 220); G.Frein = 2; G.Vie = 0.4f; G.T0 = 4.5f; G.T1 = 1; G.Etire = 4; G.C = FLinearColor(2.0f, 1.7f, 0.5f); G.Image = Img::Trait; G.Pose = Pose::File; M->Jette(G); }
	if (H->BuffMST > 0 && H->IsMovingNow()) { const FVector D = H->GetVelocity().GetSafeNormal2D(); FMobaGrain G; G.P = P + Rond(26) + FVector(0, 0, Al(-60, 40)); G.V = -D * 160; G.Vie = 0.32f; G.T0 = 4; G.T1 = 1; G.Etire = 8; G.C = FLinearColor(0.7f, 1.1f, 1.3f); G.Image = Img::Trait; G.Pose = Pose::File; G.Opac = 0.7f; M->Jette(G); }
	if (H->PotionT > 0 && Chance(0.5f)) { FMobaGrain G; G.P = Pieds + Rond(28) + FVector(0, 0, Al(10, 80)); G.V = FVector(0, 0, 70); G.Vie = 0.8f; G.T0 = 6; G.T1 = 1; G.C = FLinearColor(0.3f, 1.8f, 0.6f); G.Image = Img::Lueur; M->Jette(G); }
	if (H->Crest != EMobaBuff::None && Chance(0.45f)) { FMobaGrain G; G.P = Pieds + Rond(34) + FVector(0, 0, 8); G.V = FVector(0, 0, Al(40, 90)); G.Remous = 16; G.Vie = 0.8f; G.T0 = 5; G.T1 = 1; G.C = H->Crest == EMobaBuff::Ember ? FLinearColor(2.0f, 0.55f, 0.12f) : FLinearColor(0.2f, 0.9f, 1.9f); G.Image = Img::Lueur; M->Jette(G); }
	if (H->RecallT > 0)
	{
		// Retour a la base : quelques lueurs menues qui montent autour du champion, jamais un rideau de lumiere
		const float K = 1 - H->RecallT / H->DureeRappel(), B = Temps * 2.6f + (Chance(0.5f) ? UE_PI : 0.f);
		if (Chance(0.45f + 0.3f * K)) { FMobaGrain G; G.P = Pieds + FVector(FMath::Cos(B) * 50, FMath::Sin(B) * 50, 5); G.V = FVector(0, 0, 45 + 70 * K); G.Vie = 0.9f; G.T0 = 2.6f + 1.2f * K; G.T1 = 0.5f; G.C = FLinearColor(0.25f, 0.55f, 1.15f); G.Opac = 0.55f; G.Image = Img::Lueur; M->Jette(G); }
	}
}