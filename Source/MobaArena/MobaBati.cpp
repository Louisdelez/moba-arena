#include "MobaBati.h"
#include "MobaArena.h"
#include "AI/Navigation/NavigationRelevantData.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/PointLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "MobaGameMode.h"
#include "MobaHero.h"
#include "MobaMarche.h"
#include "MobaPlayerController.h"
#include "NavAreas/NavArea_Null.h"
#include "PhysicsEngine/BodySetup.h"

// ------------------------------------------------------------------ Le plan
const FMobaPlanBati* FMobaPlanBati::De(const FString& Nom)
{
	static TMap<FString, FMobaPlanBati> Tous; static bool bLu = false;
	if (!bLu)
	{
		bLu = true; TArray<FString> L; FMobaPlanBati* B = nullptr;
		if (!FFileHelper::LoadFileToStringArray(L, *(FPaths::ProjectContentDir() / TEXT("Moba/Donnees/batis.txt")))) { UE_LOG(LogMoba, Error, TEXT("Batiments : batis.txt est introuvable")); }
		for (const FString& S : L)
		{
			TArray<FString> V; S.TrimStartAndEnd().ParseIntoArray(V, TEXT("|")); if (V.Num() < 3) { continue; }
			auto N = [&V](int32 i) { return V.IsValidIndex(i) ? FCString::Atof(*V[i]) : 0.f; };
			if (V[0] == TEXT("bati")) { B = &Tous.Add(V[1]); B->Coupe = N(2); B->Murs = N(3); B->Haut = N(4); B->Demi = FVector2D(N(5), N(6)); }
			else if (!B) { continue; }
			else if (V[0] == TEXT("bloc")) { FBloc K; K.P = FVector2D(N(1), N(2)); K.E = FVector2D(N(3), N(4)); K.A = N(5); K.H = N(6); K.bMur = V.IsValidIndex(7) && V[7] == TEXT("m"); B->Blocs.Add(K); }
			else if (V[0] == TEXT("contour")) { for (int32 i = 1; i + 1 < V.Num(); i += 2) { B->Contour.Add(FVector2D(N(i), N(i + 1))); } }
			else if (V[0] == TEXT("porte")) { B->Portes.Add(FVector2D(N(1), N(2))); }
			else if (V[0] == TEXT("butin")) { B->Caisses.Add(FVector2D(N(1), N(2))); }
			else if (V[0] == TEXT("piece")) { B->Pieces.Add(FBox2D(FVector2D(N(1), N(3)), FVector2D(N(2), N(4)))); }
		}
	}
	return Tous.Find(Nom);
}

bool FMobaPlanBati::Dedans(const FVector2D& P) const
{
	bool b = false;
	for (int32 i = 0, j = Contour.Num() - 1; i < Contour.Num(); j = i++)
	{
		const FVector2D &A = Contour[i], &B = Contour[j];
		if ((A.Y > P.Y) != (B.Y > P.Y) && P.X < (B.X - A.X) * (P.Y - A.Y) / (B.Y - A.Y) + A.X) { b = !b; }
	}
	return b;
}

// ------------------------------------------------------------------ Les murs
UMobaMurs::UMobaMurs()
{
	SetMobility(EComponentMobility::Static); SetCanEverAffectNavigation(true); bHasCustomNavigableGeometry = EHasCustomNavigableGeometry::Yes; SetIgnoreStreamingManagerUpdate(true); bExcludeFromLightAttachmentGroup = true; SetGenerateOverlapEvents(false); CanCharacterStepUpOn = ECB_No;
	// Ils n'arretent que les champions et les betes : ni la souris, ni la recherche du sol, ni la camera ne les voient.
	SetCollisionProfileName(TEXT("BlockAllDynamic")); SetCollisionObjectType(ECC_WorldDynamic); SetCollisionResponseToAllChannels(ECR_Ignore); SetCollisionResponseToChannel(ECC_Pawn, ECR_Block); SetCollisionEnabled(ECollisionEnabled::QueryAndPhysics);
}

void UMobaMurs::OnRegister()
{
	const AMobaBati* A = Cast<AMobaBati>(GetOwner()); Plan = A ? FMobaPlanBati::De(A->Nom) : nullptr;
	if (Plan && !Corps)
	{
		Corps = NewObject<UBodySetup>(this, NAME_None, RF_Transient); Corps->CollisionTraceFlag = CTF_UseSimpleAsComplex; Corps->bNeverNeedsCookedCollisionData = true;
		for (const FMobaPlanBati::FBloc& K : Plan->Blocs) { const float H = FMath::Max(K.H, 150.f); /* personne ne grimpe sur un lit */ FKBoxElem E(K.E.X * 2, K.E.Y * 2, H + 60); E.Center = FVector(K.P, (H - 60) / 2); E.Rotation = FRotator(0, K.A, 0); Corps->AggGeom.BoxElems.Add(E); }
	}
	Super::OnRegister();
}

FBoxSphereBounds UMobaMurs::CalcBounds(const FTransform& T) const
{
	if (!Plan) { return FBoxSphereBounds(T.GetLocation(), FVector(50), 50); }
	return FBoxSphereBounds(FBox(FVector(-Plan->Demi.X - 180, -Plan->Demi.Y - 180, -60), FVector(Plan->Demi.X + 180, Plan->Demi.Y + 180, 280))).TransformBy(T);
}

void UMobaMurs::GetNavigationData(FNavigationRelevantData& Data) const
{
	if (!Plan) { return; }
	for (const FMobaPlanBati::FBloc& K : Plan->Blocs) { Data.Modifiers.CreateAreaModifiers(FCollisionShape::MakeBox(FVector(K.E.X, K.E.Y, (K.H + 60) / 2)), FTransform(FRotator(0, K.A, 0), FVector(K.P, (K.H - 60) / 2)) * GetComponentTransform(), UNavArea_Null::StaticClass()); }
}

// ------------------------------------------------------------------ Le batiment
namespace
{
	TArray<TWeakObjectPtr<const AMobaBati>> GBatis;
	/** Le toit part en 0,2 s et revient en 0,35 s, une demi-seconde apres le dernier regard. Il part 0,3 s avant que le champion passe dessous, ou a six pas d'une porte ouverte. */
	constexpr float KOuvre = 1 / 0.2f, KFerme = 1 / 0.35f, KVite = 1 / 0.08f, KTarde = 0.5f, KAvance = 0.3f, KSeuil = 250;
}
bool AMobaBati::Mur(const UWorld* W, const FVector& A, const FVector& B)
{
	for (const TWeakObjectPtr<const AMobaBati>& X : GBatis)
	{
		const AMobaBati* M = X.Get(); if (!M || !M->Plan || M->GetWorld() != W || FVector::DistSquared2D(M->GetActorLocation(), A) > FMath::Square(M->Plan->Demi.Size() + 300)) { continue; }
		const FVector2D P(M->GetActorTransform().InverseTransformPosition(A)), Q(M->GetActorTransform().InverseTransformPosition(B));
		for (const FMobaPlanBati::FBloc& K : M->Plan->Blocs)
		{
			if (!K.bMur) { continue; } const FVector2D U = (P - K.P).GetRotated(-K.A), D = (Q - K.P).GetRotated(-K.A) - U; double T0 = 0, T1 = 1; bool b = true;
			for (int32 i = 0; i < 2 && b; ++i) { if (FMath::Abs(D[i]) < 1e-3) { b = FMath::Abs(U[i]) < K.E[i]; continue; } double S = (-K.E[i] - U[i]) / D[i], E = (K.E[i] - U[i]) / D[i]; if (S > E) { Swap(S, E); } T0 = FMath::Max(T0, S); T1 = FMath::Min(T1, E); b = T0 < T1; }
			if (b) { return true; }
		}
	}
	return false;
}

AMobaBati::AMobaBati()
{
	PrimaryActorTick.bCanEverTick = true;
	RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Racine")); RootComponent->SetMobility(EComponentMobility::Static);
	auto Mo = [this](const TCHAR* N) { UStaticMeshComponent* C = CreateDefaultSubobject<UStaticMeshComponent>(N); C->SetupAttachment(RootComponent); C->SetMobility(EComponentMobility::Static); C->SetCollisionEnabled(ECollisionEnabled::NoCollision); C->SetCanEverAffectNavigation(false); return C; };
	Bas = Mo(TEXT("Bas")); Haut = Mo(TEXT("Haut")); Dedans = Mo(TEXT("Dedans")); Dedans->SetVisibility(false);
	Murs = CreateDefaultSubobject<UMobaMurs>(TEXT("Murs")); Murs->SetupAttachment(RootComponent);
}

void AMobaBati::BeginPlay()
{
	Super::BeginPlay(); Plan = FMobaPlanBati::De(Nom);
	if (!Plan) { UE_LOG(LogMoba, Error, TEXT("Batiment sans plan : %s"), *Nom); SetActorTickEnabled(false); return; }
	GBatis.RemoveAll([](const TWeakObjectPtr<const AMobaBati>& X) { return !X.IsValid(); }); GBatis.Add(this);
	FMobaSol::Ici().Oublie(GetActorLocation(), Plan->Demi.Size() + 200);
	static const bool bEssai = FString(FCommandLine::Get()).Contains(TEXT("MobaVisiteBati=entre"));
	if (IsRunningDedicatedServer() || (!FApp::CanEverRender() && !bEssai)) { SetActorTickEnabled(false); return; }
	Debord = Plan->Demi; if (const UStaticMesh* M = Haut->GetStaticMesh()) { const FBox B = M->GetBoundingBox(); Debord = FVector2D(FMath::Max3(Debord.X, B.Max.X, -B.Min.X), FMath::Max3(Debord.Y, B.Max.Y, -B.Min.Y)); }
	Entier = Haut->GetMaterial(0); Tranche = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Moba/Materials/M_BatiCoupe.M_BatiCoupe"));
	// Le toit porte un instant la matiere qui s'efface : la carte graphique la prepare maintenant, pas au premier passage de porte
	if (Tranche) { Haut->SetCustomPrimitiveDataFloat(0, 1); Haut->SetMaterial(0, Tranche); bCoupe = true; Prep = 2; }
}

bool AMobaBati::Contient(const FVector& P, float Marge) const
{
	if (!Plan) { return false; }
	const FVector2D L(GetActorTransform().InverseTransformPosition(P)); if (FMath::Abs(L.X) > Plan->Demi.X + Marge || FMath::Abs(L.Y) > Plan->Demi.Y + Marge) { return false; }
	return Plan->Dedans(L) || (Marge > 0 && (Plan->Dedans(L + FVector2D(Marge, 0)) || Plan->Dedans(L - FVector2D(Marge, 0)) || Plan->Dedans(L + FVector2D(0, Marge)) || Plan->Dedans(L - FVector2D(0, Marge))));
}

/** Le haut du batiment passe-t-il entre l'oeil et ce point ? Les murs jusqu'a l'egout du toit, puis un toit plus etroit. */
bool AMobaBati::Cache(const FVector& P, const FVector& Oeil) const
{
	const FTransform& T = GetActorTransform(); const FVector A = T.InverseTransformPosition(P), D = T.InverseTransformPosition(Oeil) - A;
	auto Coupe = [&A, &D](float X, float Y, float Z0, float Z1)
	{
		float T0 = 0, T1 = 1; const float Mi[3] = { -X, -Y, Z0 }, Ma[3] = { X, Y, Z1 };
		for (int32 i = 0; i < 3; ++i) { if (FMath::Abs(D[i]) < 1e-3) { if (A[i] < Mi[i] || A[i] > Ma[i]) { return false; } continue; } float U = (Mi[i] - A[i]) / D[i], V = (Ma[i] - A[i]) / D[i]; if (U > V) { Swap(U, V); } T0 = FMath::Max(T0, U); T1 = FMath::Min(T1, V); if (T0 >= T1) { return false; } }
		return true;
	};
	const float X = Plan->Demi.X, Y = Plan->Demi.Y;
	if (FMath::Abs(A.X) < Debord.X && FMath::Abs(A.Y) < Debord.Y) { return true; }
	return Coupe(X, Y, Plan->Coupe, Plan->Murs) || Coupe(Debord.X, Debord.Y, Plan->Murs - 90, Plan->Murs + 20) || Coupe(X * 0.55f, Y * 0.55f, Plan->Murs, FMath::Lerp(Plan->Murs, Plan->Haut, 0.8f));
}

bool AMobaBati::Entrevoit(const FVector& P) const
{
	const FTransform& T = GetActorTransform(); const FVector2D L(T.InverseTransformPosition(P)); if (FMath::Abs(L.X) > Plan->Demi.X + KSeuil || FMath::Abs(L.Y) > Plan->Demi.Y + KSeuil) { return false; }
	for (const FVector2D& Q : Plan->Portes) { if (FVector2D::DistSquared(L, Q) < KSeuil * KSeuil && !Mur(GetWorld(), P, T.TransformPosition(FVector(Q, 0)))) { return true; } }
	return false;
}

void AMobaBati::Tick(float Dt)
{
	if (Prep > 0) { Prep -= Dt; if (Prep > 0) { return; } Haut->SetMaterial(0, Entier); bCoupe = false; }
	const AMobaGameMode* G = GetWorld()->GetAuthGameMode<AMobaGameMode>(); const APlayerCameraManager* Cam = UGameplayStatics::GetPlayerCameraManager(this, 0); if (!G || !Cam) { return; }
	const FVector Ici = GetActorLocation(), Oeil = Cam->GetCameraLocation(); const float Loin = Plan->Demi.Size();
	bool b = false, bDessous = false; const AMobaPlayerController* PC = Cast<AMobaPlayerController>(Cam->GetOwningPlayerController());
	if (FVector::DistSquared2D(Ici, Oeil) < FMath::Square(6000.f + Loin))
	{
		for (const AMobaHero* H : G->Heroes)
		{
			if (!H || H->bDead || H->Vol == 1 || !(H == G->PlayerHero || H->Montre())) { continue; }
			// Du ciel, le toit s'ouvre quand on va passer au travers
			if (H->Vol == 2) { if (H->GetActorLocation().Z < Ici.Z + Plan->Haut + 500 && Contient(H->GetActorLocation(), 60)) { b = true; break; } continue; }
			const FVector P = H->GetActorLocation(); if (FVector::DistSquared2D(P, Ici) > FMath::Square(Loin + 1200)) { continue; }
			// Avant qu'il y soit : ou sera-t-il dans un instant ? L'oeil le suit, si la camera est verrouillee.
			const bool bMien = H == G->PlayerHero; const FVector V = H->GetVelocity().GetClampedToMaxSize2D(1500) * FVector(1, 1, 0);
			for (int32 i = 0; i < 4 && !b; ++i) { const FVector D = V * (KAvance * i / 3), Q = P + D; b = Cache(Q, bMien && PC && PC->bCamLocked ? Oeil + D : Oeil) || (Contient(Q, 35) && (i == 0 || !Mur(GetWorld(), P, Q))); if (b && bMien && i == 0) { bDessous = true; } }
			if (b || (bMien && Entrevoit(P))) { b = true; break; }
		}
	}
	Reste = b ? KTarde : Reste - Dt;
	const float But = Reste > 0 ? 1.f : 0.f; if (Ouvert != But) { Montre(FMath::FInterpConstantTo(Ouvert, But, Dt, But > 0 ? (bDessous ? KVite : KOuvre) : KFerme)); }
}

/** Le haut s'efface d'un bloc ; les lampes du dedans s'allument. */
void AMobaBati::Montre(float O)
{
	const float Avant = Ouvert; Ouvert = O; const bool bMilieu = O > 0 && O < 1;
	if (Avant <= 0 && O > 0)
	{
		Dedans->SetVisibility(true);
		if (!Lampes.Num())
		{
			TArray<FBox2D> P = Plan->Pieces; P.Sort([](const FBox2D& A, const FBox2D& B) { return A.GetArea() > B.GetArea(); });
			for (int32 i = 0; i < FMath::Min(P.Num(), 5); ++i)
			{
				const FVector2D C = P[i].GetCenter(), E = P[i].GetExtent(); if (E.GetMin() < 90) { continue; }
				UPointLightComponent* L = NewObject<UPointLightComponent>(this); L->SetupAttachment(RootComponent); L->SetMobility(EComponentMobility::Movable); L->SetRelativeLocation(FVector(C, 235)); L->SetAttenuationRadius(FMath::Clamp(E.Size() * 1.25f + 160, 380, 950)); L->SetIntensityUnits(ELightUnits::Candelas); L->SetIntensity(0); L->SetLightColor(FLinearColor(1, 0.66f, 0.34f)); L->SetSpecularScale(0.5f); L->SetCastShadows(false); L->RegisterComponent(); Lampes.Add(L);
			}
		}
		for (UPointLightComponent* L : Lampes) { L->SetVisibility(true); }
	}
	if (bMilieu != bCoupe && Tranche) { Haut->SetMaterial(0, bMilieu ? Tranche.Get() : Entier.Get()); bCoupe = bMilieu; }
	if (Haut->GetVisibleFlag() != (O < 1)) { Haut->SetVisibility(O < 1); }
	if (bMilieu) { Haut->SetCustomPrimitiveDataFloat(0, 1 - FMath::Sin(O * UE_HALF_PI)); }
	for (UPointLightComponent* L : Lampes) { L->SetIntensity(24.f * O * O); }
	if (O <= 0) { Dedans->SetVisibility(false); for (UPointLightComponent* L : Lampes) { L->SetVisibility(false); } }
}