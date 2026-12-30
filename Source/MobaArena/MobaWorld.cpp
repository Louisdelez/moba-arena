#include "MobaWorld.h"
#include "MobaArena.h"
#include "MobaCreatures.h"
#include "MobaFx.h"
#include "MobaParticules.h"
#include "MobaGameMode.h"
#include "MobaMiroir.h"
#include "MobaHero.h"
#include "Components/BoxComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/HierarchicalInstancedStaticMeshComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "NavAreas/NavArea_Null.h"

namespace
{
	/** Piece de decor attachee a un acteur : ni collision, ni navigation. */
	UStaticMeshComponent* Piece(AActor* A, const TCHAR* Name, bool bShadow = true)
	{
		UStaticMeshComponent* M = A->CreateDefaultSubobject<UStaticMeshComponent>(Name);
		if (A->GetRootComponent()) { M->SetupAttachment(A->GetRootComponent()); } else { A->SetRootComponent(M); }
		M->SetCollisionEnabled(ECollisionEnabled::NoCollision); M->SetCanEverAffectNavigation(false); M->SetCastShadow(bShadow);
		return M;
	}
	UPointLightComponent* Lampe(AActor* A, const TCHAR* Name, float Radius, float Cd)
	{
		UPointLightComponent* L = A->CreateDefaultSubobject<UPointLightComponent>(Name);
		L->SetupAttachment(A->GetRootComponent()); L->SetCastShadows(false); L->SetAttenuationRadius(Radius); L->IntensityUnits = ELightUnits::Candelas; L->Intensity = Cd; L->SpecularScale = 0.5f;
		return L;
	}
	/** Change le maillage et rend ses matieres teintables ; la carte enregistree garderait sinon celles d'avant. */
	void Habille(UStaticMeshComponent* C, const TCHAR* MeshName, const FLinearColor& Col, TArray<TObjectPtr<UMaterialInstanceDynamic>>* Out = nullptr)
	{
		C->EmptyOverrideMaterials();
		if (UStaticMesh* M = Moba::Mesh(MeshName)) { C->SetStaticMesh(M); }
		for (int32 i = 0; i < C->GetNumMaterials(); ++i)
		{
			if (UMaterialInstanceDynamic* D = C->CreateDynamicMaterialInstance(i)) { D->SetVectorParameterValue(TEXT("TeamColor"), Col); if (Out) { Out->Add(D); } }
		}
	}
	const FLinearColor LuneLibre(0.50f, 0.42f, 0.95f);
}

// ---------------------------------------------------------------- Voie
AMobaLane::AMobaLane() { RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root")); }

float AMobaLane::Length() const
{
	float L = 0; for (int32 i = 1; i < Points.Num(); ++i) { L += FVector::Dist2D(WorldPoint(i - 1), WorldPoint(i)); } return L;
}
float AMobaLane::Project(const FVector& P, float* OutDist) const
{
	float Best = 1e18f, At = 0, Acc = 0;
	for (int32 i = 1; i < Points.Num(); ++i)
	{
		const FVector A = WorldPoint(i - 1), B = WorldPoint(i);
		const FVector2D AB(B.X - A.X, B.Y - A.Y), AP(P.X - A.X, P.Y - A.Y);
		const float Len = AB.Size(); const float T = Len > 0 ? FMath::Clamp(FVector2D::DotProduct(AP, AB) / (Len * Len), 0.0, 1.0) : 0.f;
		const float D = (AP - AB * T).SizeSquared();
		if (D < Best) { Best = D; At = Acc + Len * T; }
		Acc += Len;
	}
	if (OutDist) { *OutDist = FMath::Sqrt(Best); }
	return At;
}
FVector AMobaLane::PointAt(float Dist) const
{
	for (int32 i = 1; i < Points.Num(); ++i)
	{
		const FVector A = WorldPoint(i - 1), B = WorldPoint(i); const float L = FVector::Dist2D(A, B);
		if (Dist <= L) { return FMath::Lerp(A, B, L > 0 ? FMath::Max(0.f, Dist / L) : 0.f); }
		Dist -= L;
	}
	return WorldPoint(Points.Num() - 1);
}

// ---------------------------------------------------------------- Fontaine
AMobaFountain::AMobaFountain()
{
	PrimaryActorTick.bCanEverTick = true;
	Mesh = Piece(this, TEXT("Mesh"));
	Tower = Piece(this, TEXT("Tower"));
	Tower->SetRelativeLocation(FVector(-494, 0, 2));
	Crystal = Piece(this, TEXT("Crystal"), false); Crystal->bRenderCustomDepth = true; Crystal->CustomDepthStencilValue = 1;
	Halo = Piece(this, TEXT("Halo"));
	Glow = Lampe(this, TEXT("Glow"), 900, 12);
	Glow->SetRelativeLocation(FVector(-440, 0, 560));
}
void AMobaFountain::OnConstruction(const FTransform& T)
{
	Super::OnConstruction(T);
	const FLinearColor C = Moba::TeamColor(Team);
	Habille(Mesh, TEXT("SM_Fountain"), C);
	Habille(Tower, TEXT("SM_TourSource"), C);
	Habille(Crystal, TEXT("SM_Crystal"), C);
	Habille(Halo, TEXT("SM_AnneauRunes"), C);
	Crystal->SetRelativeLocation(FVector(-494, 0, 456)); Crystal->SetRelativeScale3D(FVector(0.92f));
	Halo->SetRelativeLocation(FVector(-494, 0, 520)); Halo->SetRelativeScale3D(FVector(1.45f));
	Glow->SetLightColor(C);
}
void AMobaFountain::Tick(float Dt)
{
	Super::Tick(Dt);
	// Le cristal respire et l'anneau tourne ; tout s'emballe quand un intrus approche.
	Fury = FMath::FInterpTo(Fury, ZapT > 0 ? 1.f : 0.f, Dt, 4.f);
	Spin += Dt * (1 + 7 * Fury);
	Crystal->SetRelativeLocationAndRotation(FVector(-494, 0, 456 + FMath::Sin(Spin * 1.3f) * 7), FRotator(0, Spin * 26, 0));
	Halo->SetRelativeLocationAndRotation(FVector(-494, 0, 520 + FMath::Sin(Spin * 0.9f) * 10), FRotator(FMath::Sin(Spin * 0.7f) * 11, -Spin * 34, FMath::Cos(Spin * 0.6f) * 11));
	Glow->SetIntensity(12 + 30 * Fury);
	AMobaGameMode* G = AMobaGameMode::Get(this);
	if (!G || !G->IsPlaying() || Moba::Miroir()) { return; }
	ZapT -= Dt;
	if (ZapT > 0) { return; }
	ZapT = 0;
	const FLinearColor C = Moba::TeamColor(Team);
	const FVector From = Crystal->GetComponentLocation() + FVector(0, 0, 60);
	for (AMobaUnit* U : G->EnemiesInRadius(Team, GetActorLocation(), Range))
	{
		if (!IsValid(U) || U->bDead || U->Team == EMobaTeam::Neutral || U->IsStructure()) { continue; }
		const FVector To = U->GetActorLocation(), D = To - From;
		// Rayon : un trait de lumiere tendu du cristal jusqu'a la cible
		MobaFlux::Foudre(this, From, To, C);
		MobaFlux::Impact(this, 0, To, D.GetSafeNormal(), C, 1.5f);
		FMobaHit H; H.Damage = 420; H.bTrue = true;
		if (Fury < 0.05f) { UE_LOG(LogMoba, Display, TEXT("SOURCE : la tourelle du spawn %d foudroie %s a %.0f s"), (int32)Team, *U->GetName(), G->MatchTime); }
		U->TakeHit(nullptr, H);
		ZapT = 0.4f;
	}
	if (ZapT > 0) { Moba::Sound(this, TEXT("J_fontaine"), From, 0.7f); }
}

// ---------------------------------------------------------------- Autel
AMobaAltar::AMobaAltar()
{
	PrimaryActorTick.bCanEverTick = true;
	RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
	Mesh = Piece(this, TEXT("Mesh"));
	Crystal = Piece(this, TEXT("Crystal"), false); Crystal->bRenderCustomDepth = true; Crystal->CustomDepthStencilValue = 1;
	Runes = Piece(this, TEXT("Runes"), false);
	Glow = Lampe(this, TEXT("Glow"), 620, 6);
	Glow->SetRelativeLocation(FVector(0, 0, 170));
	for (int32 i = 0; i < 4; ++i) // les quatre crocs barrent le passage
	{
		UCapsuleComponent* C = CreateDefaultSubobject<UCapsuleComponent>(*FString::Printf(TEXT("Croc%d"), i));
		C->SetupAttachment(RootComponent); C->InitCapsuleSize(54, 160);
		const float A = FMath::DegreesToRadians(45.f + 90.f * i);
		C->SetRelativeLocation(FVector(FMath::Cos(A) * 312, FMath::Sin(A) * 312, 90));
		C->SetCollisionProfileName(TEXT("BlockAll")); C->SetCollisionResponseToAllChannels(ECR_Ignore); C->SetCollisionResponseToChannel(ECC_Pawn, ECR_Block);
		C->SetCanEverAffectNavigation(true); C->bDynamicObstacle = true; C->SetAreaClassOverride(UNavArea_Null::StaticClass());
		Pillars.Add(C);
	}
}
void AMobaAltar::OnConstruction(const FTransform& T)
{
	Super::OnConstruction(T);
	Mats.Reset();
	Habille(Mesh, TEXT("SM_AutelLune"), LuneLibre, &Mats);
	Habille(Crystal, TEXT("SM_Crystal"), LuneLibre, &Mats);
	RunesMats.Reset(); Habille(Runes, TEXT("SM_RunesAutel"), LuneLibre, &RunesMats);
	Crystal->SetRelativeLocation(FVector(0, 0, 96)); Crystal->SetRelativeScale3D(FVector(0.80f));
	Glow->SetLightColor(LuneLibre);
}
void AMobaAltar::BeginPlay()
{
	Super::BeginPlay();
	Paint();
}
void AMobaAltar::Paint()
{
	const FLinearColor C = Holder == EMobaTeam::Neutral ? LuneLibre : Moba::TeamColor(Holder);
	if (C.Equals(Shown)) { return; }
	Shown = C;
	for (UMaterialInstanceDynamic* D : Mats) { if (D) { D->SetVectorParameterValue(TEXT("TeamColor"), C); } }
	Glow->SetLightColor(C);
}
void AMobaAltar::Cercle(const FLinearColor& C, float Avance, float Vif, float Eclat)
{
	for (UMaterialInstanceDynamic* D : RunesMats)
	{
		if (!D) { continue; }
		D->SetVectorParameterValue(TEXT("TeamColor"), C); D->SetScalarParameterValue(TEXT("Avance"), Avance); D->SetScalarParameterValue(TEXT("Vif"), Vif); D->SetScalarParameterValue(TEXT("Eclat"), Eclat);
	}
}
void AMobaAltar::Tick(float Dt)
{
	Super::Tick(Dt);
	Spin += Dt * (IsOpen() ? 1.f : 0.4f);
	// Un champion au centre : le cristal se retire dans la pierre pour ne pas cacher sa tete.
	bool bAuCentre = false; if (const AMobaGameMode* GM = AMobaGameMode::Get(this)) { for (const AMobaHero* H : GM->Heroes) { if (H && !H->bDead && FVector::DistSquared2D(H->GetActorLocation(), GetActorLocation()) < FMath::Square(150.f)) { bAuCentre = true; break; } } }
	Retrait = FMath::FInterpTo(Retrait, bAuCentre ? 1.f : 0.f, Dt, 5.f);
	Crystal->SetRelativeLocationAndRotation(FVector(0, 0, FMath::Lerp(96.f + FMath::Sin(Spin * 1.4f) * 5, 10.f, Retrait)), FRotator(0, Spin * 16, 0));
	Crystal->SetRelativeScale3D(FVector(0.80f * FMath::Max(0.02f, 1 - Retrait))); Crystal->SetVisibility(Retrait < 0.97f);
	const FLinearColor Camp = Holder == EMobaTeam::Neutral ? LuneLibre : Moba::TeamColor(Holder);
	// Prise : les runes s'allument une a une ; pris : le cercle entier, puis il s'eteint rune par rune jusqu'a la prochaine prise possible.
	const bool bPrise = Progress > 0, bTenu = Holder != EMobaTeam::Neutral && LockT > 0;
	VifMontre = FMath::FInterpTo(VifMontre, bPrise ? 1.f : 0.f, Dt, 5.f); EclatMontre = FMath::FInterpTo(EclatMontre, bPrise ? (bContested ? 0.55f : 1.f) : (bTenu ? 0.34f : (IsOpen() ? 0.13f : 0.f)), Dt, 4.f);
	Cercle(bPrise ? Moba::TeamColor(Taker) : Camp, bPrise ? Progress : (bTenu ? LockT / LockTime : 1.f), VifMontre, EclatMontre);
	Glow->SetIntensity(4.f + 7 * Progress);
	FluxT -= Dt;
	if (FluxT <= 0) { FluxT = 0.08f; MobaFlux::Autel(this, GetActorLocation(), Camp, IsOpen(), Holder != EMobaTeam::Neutral, Progress, Moba::TeamColor(Taker)); }
	AMobaGameMode* G = AMobaGameMode::Get(this);
	if (!G || !G->IsPlaying() || Moba::Miroir()) { return; }

	if (LockT > 0)
	{
		LockT -= Dt; Progress = 0; Taker = EMobaTeam::Neutral;
		if (LockT <= 0 && Holder == EMobaTeam::Neutral && G->Altars.Num() && G->Altars[0] == this) { G->Announce(TEXT("Les autels de la jungle s'éveillent"), FLinearColor(0.72f, 0.62f, 1)); }
		return;
	}
	int32 N[2] = { 0, 0 };
	for (const AMobaHero* H : G->Heroes) { if (H && !H->bDead && Contains(H->GetActorLocation())) { ++N[(int32)H->Team]; } }
	bContested = N[0] > 0 && N[1] > 0;
	const EMobaTeam On = bContested || N[0] + N[1] == 0 ? EMobaTeam::Neutral : (N[0] > 0 ? EMobaTeam::Blue : EMobaTeam::Red);
	if (On != EMobaTeam::Neutral && On != Holder)
	{
		if (Taker != On) { Progress -= Dt / CaptureTime * 2; if (Progress <= 0) { Taker = On; Progress = 0; } } // d'abord effacer l'effort adverse
		else { Progress += Dt / CaptureTime * (1 + 0.5f * (N[(int32)On] - 1)); }
	}
	else if (!bContested) { Progress = FMath::Max(0.f, Progress - Dt / CaptureTime); }
	if (Progress <= 0 && On == EMobaTeam::Neutral && !bContested) { Taker = EMobaTeam::Neutral; }

	if (Progress >= 1)
	{
		Holder = Taker; Taker = EMobaTeam::Neutral; Progress = 0; LockT = LockTime; EclatMontre = 1.6f; Paint();
		const FLinearColor C = Moba::TeamColor(Holder);
		AMobaFx::Column(this, GetActorLocation(), 60, 420, C, 0.8f);
		Moba::Sound(this, TEXT("J_autel"), GetActorLocation(), 0.8f);
		for (AMobaHero* H : G->Heroes) { if (H && !H->bDead && H->Team == Holder && Contains(H->GetActorLocation())) { H->GainGold(50, true); H->GainXP(60); } }
		const bool bBoth = G->AltarsOf(Holder) >= 2;
		G->PourChacun([&](AMobaHero*, EMobaTeam Nous) { const bool bUs = Holder == Nous; G->Announce(bBoth ? (bUs ? TEXT("Les deux autels sont à vous") : TEXT("Les deux autels sont à l'ennemi")) : *FString::Printf(TEXT("%s l'autel %s"), bUs ? TEXT("Votre équipe tient") : TEXT("L'ennemi a pris"), *Side), bUs ? FLinearColor(0.35f, 0.65f, 1) : FLinearColor(1, 0.3f, 0.25f)); });
		UE_LOG(LogMoba, Display, TEXT("AUTEL %s : equipe %d a %.0f s"), *Side, (int32)Holder, G->MatchTime);
	}
}

// ---------------------------------------------------------------- Boutique
AMobaShop::AMobaShop()
{
	PrimaryActorTick.bCanEverTick = true;
	RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
	Mesh = Piece(this, TEXT("Mesh"));
	Keeper = Piece(this, TEXT("Keeper"));
	Lamp = Lampe(this, TEXT("Lamp"), 620, 14);
	Lamp->SetRelativeLocation(FVector(90, 0, 190)); Lamp->SetLightColor(FLinearColor(1, 0.58f, 0.22f));
	Block = CreateDefaultSubobject<UBoxComponent>(TEXT("Block"));
	Block->SetupAttachment(RootComponent); Block->InitBoxExtent(FVector(180, 204, 260)); Block->SetRelativeLocation(FVector(2, 0, 0));
	Block->SetCollisionProfileName(TEXT("BlockAll")); Block->SetCollisionResponseToAllChannels(ECR_Ignore); Block->SetCollisionResponseToChannel(ECC_Pawn, ECR_Block);
	Block->SetCanEverAffectNavigation(true); Block->bDynamicObstacle = true; Block->SetAreaClassOverride(UNavArea_Null::StaticClass());
}
void AMobaShop::OnConstruction(const FTransform& T)
{
	Super::OnConstruction(T);
	const FLinearColor C = Moba::TeamColor(Team);
	Habille(Mesh, TEXT("SM_Boutique"), C);
	Habille(Keeper, TEXT("SM_Marchand"), C);
	Keeper->SetRelativeLocation(FVector(58, 12, 1));
}
void AMobaShop::Tick(float Dt)
{
	Super::Tick(Dt);
	T0 += Dt;
	// Le marchand se dandine, se tourne vers les clients ; la lanterne vacille.
	const float Look = FMath::Sin(T0 * 0.37f) * 16 + FMath::Sin(T0 * 0.91f) * 7, Breath = 1 + 0.014f * FMath::Sin(T0 * 2.1f);
	Keeper->SetRelativeLocationAndRotation(FVector(58, 12 + 5 * FMath::Sin(T0 * 0.8f), 1), FRotator(1.6f * FMath::Sin(T0 * 1.05f), Look, 2.2f * FMath::Sin(T0 * 0.8f)));
	Keeper->SetRelativeScale3D(FVector(1.22f, 1.22f, 1.22f * Breath));
	Lamp->SetIntensity(FMath::Square(GetActorScale3D().X) * 1.25f * (bHover ? 26.f : 14.f) + 1.8f * FMath::Sin(T0 * 11) + 1.2f * FMath::Sin(T0 * 17.3f));
}
bool AMobaShop::UnderCursor(const FVector& O, const FVector& D) const
{
	const FBox B = FBox(FVector(-150, -190, -30), FVector(165, 190, 330));
	const FTransform X = GetActorTransform();
	const FVector P = X.InverseTransformPosition(O), V = X.InverseTransformVector(D * 9000);
	return FMath::LineBoxIntersection(B, P, P + V, V);
}

// ---------------------------------------------------------------- Camp
AMobaCamp::AMobaCamp()
{
	PrimaryActorTick.bCanEverTick = true;
	RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
}
bool AMobaCamp::IsAlive() const
{
	if (Moba::Miroir()) { return bVivantR; }
	for (const AMobaMonster* M : Monsters) { if (IsValid(M) && !M->bDead) { return true; } }
	return false;
}
void AMobaCamp::AggroAll(AMobaUnit* On)
{
	for (AMobaMonster* M : Monsters) { if (IsValid(M) && !M->bDead) { M->Aggro(On); } }
}
void AMobaCamp::Tick(float Dt)
{
	Super::Tick(Dt);
	const AMobaGameMode* G = AMobaGameMode::Get(this);
	if (!G || !G->IsPlaying() || Moba::Miroir()) { return; }
	if (Timer < 0 && !bSpawnedOnce) { Timer = FirstSpawn; }
	if (Fin > 0 && G->MatchTime >= Fin)
	{
		bool bCombat = false; for (const AMobaMonster* M : Monsters) { bCombat |= IsValid(M) && !M->bDead && M->Occupe(); }
		if (!bCombat) { for (AMobaMonster* M : Monsters) { if (IsValid(M) && !M->bDead) { M->Destroy(); } } Monsters.Reset(); SetActorTickEnabled(false); }
		return;
	}
	// Une bete par image, tous camps confondus : a la minute ou la jungle se peuple, rien ne saccade.
	if (Reste > 0) { static uint64 Image = 0; if (Image != GFrameCounter) { Image = GFrameCounter; Nait(Helpers + 1 - Reste); --Reste; } return; }
	if (IsAlive()) { return; }
	if (Monsters.Num() > 0) { Monsters.Reset(); Timer = RespawnTime; if (RespawnTime <= 0) { SetActorTickEnabled(false); return; } }
	Timer -= Dt;
	if (Timer <= 0) { bSpawnedOnce = true; Reste = Helpers + 1; }
}
void AMobaCamp::Essaime(const FVector& Ici, int32 N, int32 Niveau, AMobaUnit* Contre)
{
	for (int32 i = 0; i < N; ++i)
	{
		const FVector D = GetActorRightVector() * (i % 2 ? 95.f : -95.f); FVector P; if (!Moba::ProjectToNav(this, Ici + D, P)) { P = Ici; }
		FVector Chez; if (!Moba::ProjectToNav(this, GetActorLocation() + D * 1.4f, Chez)) { Chez = GetActorLocation(); }
		if (AMobaMonster* M = GetWorld()->SpawnActor<AMobaMonster>(P + FVector(0, 0, 80), GetActorRotation())) { M->Setup(Type, this, Chez, Niveau, false); Monsters.Add(M); if (Contre) { M->Aggro(Contre); } }
	}
	MobaFlux::Pas(this, Ici, 1.8f);
}
void AMobaCamp::SpawnCamp() { bSpawnedOnce = true; for (int32 i = 0; i <= Helpers; ++i) { Nait(i); } }
void AMobaCamp::Nait(int32 i)
{
	const AMobaGameMode* G = AMobaGameMode::Get(this);
	const int32 Lv = 1 + FMath::FloorToInt(G->MatchTime / 60.f);
	const FVector Facing = GetActorForwardVector();                                       // dos au mur, face au passage
	// Le chef contre le mur, les autres devant lui, de part et d'autre.
	const FVector P = GetActorLocation() + (i == 0 ? FVector::ZeroVector : Facing.RotateAngleAxis(i % 2 ? 48.f : -48.f, FVector::UpVector) * 165.f);
	const float Z = Moba::FloorZ(this, P);
	if (AMobaMonster* M = GetWorld()->SpawnActor<AMobaMonster>(FVector(P.X, P.Y, Z + 80), Facing.IsNearlyZero() ? GetActorRotation() : Facing.Rotation()))
	{
		M->Setup(Type, this, FVector(P.X, P.Y, Z), Lv, i == 0);
		Monsters.Add(M);
	}
}

// ---------------------------------------------------------------- Hautes herbes
AMobaBrush::AMobaBrush() { RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root")); }
bool AMobaBrush::Contains(const FVector& P) const
{
	const FVector L = GetActorTransform().InverseTransformPosition(FVector(P.X, P.Y, GetActorLocation().Z));
	return FMath::Square(FMath::Square(L.X / Extent.X)) + FMath::Square(FMath::Square(L.Y / Extent.Y)) <= 1.0; // rectangle arrondi
}

// ---------------------------------------------------------------- Relique
AMobaRelic::AMobaRelic()
{
	PrimaryActorTick.bCanEverTick = true;
	RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
	Mesh = Piece(this, TEXT("Mesh")); Mesh->bRenderCustomDepth = true; Mesh->CustomDepthStencilValue = 1;
	Glow = Lampe(this, TEXT("Glow"), 700, 10);
	Glow->SetRelativeLocation(FVector(0, 0, 130)); Glow->SetLightColor(FLinearColor(0.22f, 1, 0.42f));
}
void AMobaRelic::BeginPlay()
{
	Super::BeginPlay();
	Timer = Premier; UStaticMesh* Coupe = Forme == 1 ? Moba::Mesh(TEXT("SM_K_Remede")) : nullptr; Mesh->SetStaticMesh(Coupe ? Coupe : Moba::Mesh(TEXT("SM_Relic")));
	if (Forme) { Glow->SetLightColor(Forme == 1 ? FLinearColor(0.35f, 0.85f, 1) : FLinearColor(0.75f, 0.45f, 1)); if (Forme == 2) { for (int32 i = 0; i < Mesh->GetNumMaterials(); ++i) { if (UMaterialInstanceDynamic* D = Mesh->CreateDynamicMaterialInstance(i)) { D->SetVectorParameterValue(TEXT("TeamColor"), FLinearColor(0.6f, 0.3f, 1)); } } } }
	Mesh->SetVisibility(false);
}
void AMobaRelic::Tick(float Dt)
{
	Super::Tick(Dt);
	AMobaGameMode* G = AMobaGameMode::Get(this);
	if (!G || !G->IsPlaying()) { return; }
	Spin += Dt; Grow = FMath::FInterpTo(Grow, bReady ? 1.f : 0.f, Dt, 5.f);
	// Le fruit pousse au-dessus du bassin, toujours a peu pres de face : la croix se lit d'un coup d'oeil.
	Mesh->SetRelativeLocationAndRotation(FVector(0, 0, (Forme == 1 ? 34 : 118) + FMath::Sin(Spin * 2) * 12), FRotator(Forme == 1 ? 0 : 26, 90 + FMath::Sin(Spin * 0.9f) * 24, 0));
	Mesh->SetRelativeScale3D(FVector(FMath::Max(0.01f, Grow) * 1.35f));
	Glow->SetIntensity(6 + 24 * Grow + 3 * FMath::Sin(Spin * 2.4f));
	if (Moba::Miroir()) { return; }
	if (!bReady) { Timer -= Dt; if (Timer <= 0) { bReady = true; Mesh->SetVisibility(true); AMobaFx::Ring(this, GetActorLocation(), 230, FLinearColor(0.25f, 1, 0.45f), 0.9f); } return; }
	for (AMobaHero* H : G->Heroes)
	{
		if (!H || H->bDead || FVector::Dist2D(H->GetActorLocation(), GetActorLocation()) > 125) { continue; }
		if (Forme == 2) { H->AddShield(220 + 28 * H->Level, 30); H->bBossBuff = true; H->BossBuffT = FMath::Max(H->BossBuffT, 30.f); }
		H->Heal(H->Stats.HP * Soin); H->Mana = FMath::Min(H->Stats.Mana, H->Mana + H->Stats.Mana * Soin * (Forme == 1 ? 1.6f : 1.f));
		H->Accelere(0.3f, 2.5f);
		AMobaFx::Column(this, GetActorLocation(), 90, 420, FLinearColor(0.3f, 1, 0.5f), 0.8f);
		AMobaFx::Ring(this, GetActorLocation(), 260, FLinearColor(0.3f, 1, 0.5f), 0.6f);
		Moba::Sound(this, TEXT("J_soin"), GetActorLocation(), 0.6f);
		UE_LOG(LogMoba, Display, TEXT("SOIN pris par %s a %.0f s"), *H->DisplayName, G->MatchTime);
		bReady = false; Timer = Retour; Mesh->SetVisibility(false);
		break;
	}
}

// ---------------------------------------------------------------- Decor
AMobaScenery::AMobaScenery()
{
	RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
	RootComponent->SetMobility(EComponentMobility::Static);
}
void AMobaScenery::AddBatch(UStaticMesh* InMesh, const TArray<FTransform>& Transforms, bool bCastShadow, float CullDistance)
{
	if (!InMesh || Transforms.Num() == 0) { return; }
	Modify();
	UHierarchicalInstancedStaticMeshComponent* C = NewObject<UHierarchicalInstancedStaticMeshComponent>(this, NAME_None, RF_Transactional);
	C->SetMobility(EComponentMobility::Static);
	C->SetStaticMesh(InMesh);
	C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	C->SetCanEverAffectNavigation(false);
	C->SetCastShadow(bCastShadow);
	if (CullDistance > 0) { C->SetCullDistances(CullDistance * 0.8f, CullDistance); }
	C->SetupAttachment(RootComponent);
	AddInstanceComponent(C);
	C->RegisterComponent();
	C->AddInstances(Transforms, false, true);
	Batches.Add(C);
}
void AMobaScenery::BeginPlay() { Super::BeginPlay(); Separe(); }
void AMobaScenery::Separe()
{
	const TArray<TObjectPtr<UHierarchicalInstancedStaticMeshComponent>> Tous = Batches; int32 Nb = 0;
	for (UHierarchicalInstancedStaticMeshComponent* C : Tous)
	{
		if (!C || !C->GetStaticMesh() || C->GetRelativeScale3D().X < 0) { continue; } TArray<int32> Qui; TArray<FTransform> Ou; const FMatrix Tourne = FScaleMatrix(FVector(-1, 1, 1));
		for (int32 i = 0; i < C->PerInstanceSMData.Num(); ++i) { const FMatrix M(C->PerInstanceSMData[i].Transform); if (M.Determinant() < 0) { Qui.Add(i); Ou.Add(FTransform(M * Tourne)); } }
		if (!Qui.Num()) { continue; }
		UHierarchicalInstancedStaticMeshComponent* N = NewObject<UHierarchicalInstancedStaticMeshComponent>(this, NAME_None, RF_Transient); N->SetMobility(C->Mobility); N->SetStaticMesh(C->GetStaticMesh()); for (int32 i = 0; i < C->GetNumMaterials(); ++i) { N->SetMaterial(i, C->GetMaterial(i)); }
		N->SetCollisionEnabled(ECollisionEnabled::NoCollision); N->SetCanEverAffectNavigation(false); N->SetCastShadow(C->CastShadow); N->SetCullDistances(C->InstanceStartCullDistance, C->InstanceEndCullDistance);
		N->SetupAttachment(RootComponent); N->SetRelativeScale3D(FVector(-1, 1, 1)); N->RegisterComponent(); N->AddInstances(Ou, false, false); C->RemoveInstances(Qui); Batches.Add(N); Nb += Qui.Num();
	}
	if (Nb) { UE_LOG(LogMoba, Display, TEXT("DECOR : %d exemplaires en miroir mis a part"), Nb); }
}