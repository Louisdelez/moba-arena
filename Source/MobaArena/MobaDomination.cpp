#include "MobaDomination.h"
#include "MobaArena.h"
#include "MobaCartes.h"
#include "MobaCreatures.h"
#include "MobaFx.h"
#include "MobaGameMode.h"
#include "MobaMiroir.h"
#include "MobaHero.h"
#include "MobaParticules.h"
#include "MobaWorld.h"
#include "Components/CapsuleComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/World.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "NavAreas/NavArea_Null.h"

namespace
{
	UStaticMeshComponent* PieceD(AActor* A, const TCHAR* N)
	{
		UStaticMeshComponent* C = A->CreateDefaultSubobject<UStaticMeshComponent>(N); C->SetupAttachment(A->GetRootComponent()); C->SetCollisionEnabled(ECollisionEnabled::NoCollision); C->SetCanEverAffectNavigation(false); return C;
	}
	UPointLightComponent* LampeD(AActor* A, float R, float I)
	{
		UPointLightComponent* L = A->CreateDefaultSubobject<UPointLightComponent>(TEXT("Glow")); L->SetupAttachment(A->GetRootComponent()); L->IntensityUnits = ELightUnits::Candelas; L->SetIntensity(I); L->SetAttenuationRadius(R); L->SetCastShadows(false); return L;
	}
	const FLinearColor Libre(0.55f, 0.50f, 0.42f);
}

// ================================================================= Tour de conquete
AMobaPoint::AMobaPoint()
{
	PrimaryActorTick.bCanEverTick = true;
	UCapsuleComponent* C = CreateDefaultSubobject<UCapsuleComponent>(TEXT("Corps")); RootComponent = C;
	C->InitCapsuleSize(130.f, 200.f); C->SetCollisionProfileName(TEXT("BlockAll")); C->SetCollisionResponseToAllChannels(ECR_Ignore); C->SetCollisionResponseToChannel(ECC_Pawn, ECR_Block); C->SetCanEverAffectNavigation(true); C->bDynamicObstacle = true; C->SetAreaClassOverride(UNavArea_Null::StaticClass());
	Mesh = PieceD(this, TEXT("Mesh")); Runes = PieceD(this, TEXT("Runes"));
	Glow = LampeD(this, 900, 9); Glow->SetRelativeLocation(FVector(0, 0, 420));
}
void AMobaPoint::OnConstruction(const FTransform& T)
{
	Super::OnConstruction(T);
	if (UStaticMesh* M = Moba::Mesh(TEXT("SM_K_Tour"))) { Mesh->SetStaticMesh(M); }
	if (UStaticMesh* M = Moba::Mesh(TEXT("SM_RunesAutel"))) { Runes->SetStaticMesh(M); }
	Runes->SetRelativeScale3D(FVector(1.55f, 1.55f, 1)); Runes->SetCastShadow(false);
}
void AMobaPoint::BeginPlay()
{
	Super::BeginPlay();
	Camp = Moba::Camp(Depart);
	for (int32 i = 0; i < Mesh->GetNumMaterials(); ++i) { if (UMaterialInstanceDynamic* D = Mesh->CreateDynamicMaterialInstance(i)) { Mats.Add(D); } }
	for (int32 i = 0; i < Runes->GetNumMaterials(); ++i) { if (UMaterialInstanceDynamic* D = Runes->CreateDynamicMaterialInstance(i)) { RunesMats.Add(D); } }
	Montre = Camp == EMobaTeam::Neutral ? Libre : Moba::TeamColor(Camp); Peint(Montre);
}
void AMobaPoint::Peint(const FLinearColor& C)
{
	for (UMaterialInstanceDynamic* D : Mats) { if (D) { D->SetVectorParameterValue(TEXT("TeamColor"), C); } }
	Glow->SetLightColor(C);
}
void AMobaPoint::Tick(float Dt)
{
	Super::Tick(Dt);
	AMobaGameMode* G = AMobaGameMode::Get(this);
	Tourne += Dt;
	const FLinearColor Voulu = Camp == EMobaTeam::Neutral ? Libre : Moba::TeamColor(Camp);
	if (!Montre.Equals(Voulu, 0.004f)) { Montre = FMath::CInterpTo(Montre, Voulu, Dt, 3.5f); Peint(Montre); }
	const FLinearColor CR = Avance > 0 ? Moba::TeamColor(Preneur) : Montre;
	for (UMaterialInstanceDynamic* D : RunesMats) { if (D) { D->SetVectorParameterValue(TEXT("TeamColor"), CR); D->SetScalarParameterValue(TEXT("Avance"), Avance); D->SetScalarParameterValue(TEXT("Vif"), Avance > 0 ? 1.f : 0.f); } }
	Glow->SetIntensity(7 + 14 * Avance + FMath::Sin(Tourne * 1.7f));
	if (!G || !G->IsPlaying()) { return; }
	if (Moba::Miroir()) { if (Avance > 0 && !bDispute && (FluxT -= Dt) <= 0) { FluxT = 0.12f; if (AMobaHero* P = G->PlayerHero; P && FVector::Dist2D(P->GetActorLocation(), GetActorLocation()) < 2600) { MobaFlux::Impact(this, 0, GetActorLocation() + FVector(FMath::FRandRange(-60.f, 60.f), FMath::FRandRange(-60.f, 60.f), 260), FVector::UpVector, Moba::TeamColor(Preneur), 0.35f); } } return; }

	// --- Prise : les champions au pied, immobiles ou non, mais pas sous les coups ; les sbires aident un peu
	float Force[2] = { 0, 0 }; const float Now = GetWorld()->GetTimeSeconds();
	for (const AMobaUnit* U : G->Units)
	{
		if (!IsValid(U) || U->bDead || (int32)U->Team > 1 || !Contient(U->GetActorLocation())) { continue; }
		if (const AMobaHero* H = Cast<AMobaHero>(U)) { if (Now - H->CoupRecu() > 1.4f && !H->IsStealthed() && H->Order != EMobaOrder::Attack) { Force[(int32)U->Team] += 1; } }
		else if (U->Kind == EMobaKind::Minion) { Force[(int32)U->Team] += 0.22f; }
	}
	auto Vit = [](float F) { return F <= 0 ? 0.f : FMath::Min(2.2f, F < 1 ? F : 1 + (F - 1) * 0.4f); };
	bDispute = Force[0] > 0.9f && Force[1] > 0.9f;
	const EMobaTeam Fort = Force[0] > Force[1] ? EMobaTeam::Blue : EMobaTeam::Red;
	if (bDispute || (Force[0] <= 0 && Force[1] <= 0)) { if (!bDispute && Avance > 0) { Avance = FMath::Max(0.f, Avance - Dt * 0.18f); } }
	else if (Fort == Camp) { Avance = FMath::Max(0.f, Avance - Dt * 0.5f); }
	else
	{
		if (Preneur != Fort) { Avance = FMath::Max(0.f, Avance - Dt * 0.8f); if (Avance <= 0) { Preneur = Fort; } }
		else { Avance += Dt * Vit(Force[(int32)Fort]) / Duree; }
		FluxT -= Dt; if (FluxT <= 0) { FluxT = 0.12f; if (AMobaHero* P = G->PlayerHero; P && FVector::Dist2D(P->GetActorLocation(), GetActorLocation()) < 2600) { MobaFlux::Impact(this, 0, GetActorLocation() + FVector(FMath::FRandRange(-60.f, 60.f), FMath::FRandRange(-60.f, 60.f), 260), FVector::UpVector, Moba::TeamColor(Fort), 0.35f); } }
		if (Avance >= 1)
		{
			Avance = 0; const bool bLibre = Camp != EMobaTeam::Neutral; const EMobaTeam Avant = Camp; Camp = bLibre ? EMobaTeam::Neutral : Fort; Cible = nullptr; Chaleur = 0;
			for (AMobaHero* H : G->Heroes) { if (H && !H->bDead && H->Team == Fort && Contient(H->GetActorLocation())) { H->GainGold(bLibre ? 40 : 70, true); H->GainXP(bLibre ? 60 : 110); ++H->NbPrises; } }
			const FLinearColor C = Moba::TeamColor(Fort);
			AMobaFx::Column(this, GetActorLocation(), 120, 760, C, 1.f); Moba::Sound(this, TEXT("J_autel"), GetActorLocation(), 0.8f);
			G->PourChacun([&](AMobaHero*, EMobaTeam Nous) { const bool bNous = Fort == Nous;
			if (bLibre) { const FString De = Nom.Left(1).ToUpper() + Nom.Mid(1); G->Announce(bNous ? De + TEXT(" n’appartient plus à l’ennemi") : TEXT("Nous perdons ") + Nom, C, false); } else { G->Announce((bNous ? TEXT("Votre équipe tient ") : TEXT("L’ennemi tient ")) + Nom, C); } });
			UE_LOG(LogMoba, Display, TEXT("POINT %d : camp %d -> %d a %.0f s"), Rang, (int32)Avant, (int32)Camp, G->MatchTime);
		}
	}

	// --- Tir : une tour tenue foudroie les adversaires, de plus en plus fort sur un meme champion ; personne ne la neutralise sous son feu sans allie
	TirT -= Dt; if (Camp == EMobaTeam::Neutral || Avance > 0.05f || TirT > 0) { return; }
	AMobaUnit* T = Cible.Get(); if (T && (T->bDead || !T->bVisibleToEnemy || FVector::Dist2D(T->GetActorLocation(), GetActorLocation()) > Portee)) { T = nullptr; }
	if (!T) { Chaleur = 0; float BS = 1e9f; for (AMobaUnit* U : G->EnemiesInRadius(Camp, GetActorLocation(), Portee)) { if (U->Team == EMobaTeam::Neutral || !U->bVisibleToEnemy) { continue; } const float Sc = FVector::Dist2D(U->GetActorLocation(), GetActorLocation()) + (U->IsHero() ? 2000 : 0); if (Sc < BS) { BS = Sc; T = U; } } Cible = T; }
	if (!T) { return; }
	TirT = 1.15f; const FVector De = GetActorLocation() + FVector(0, 0, 215), To = T->GetActorLocation(); const FLinearColor C = Moba::TeamColor(Camp);
	MobaFlux::Foudre(this, De, To, C); MobaFlux::Impact(this, 0, To, (To - De).GetSafeNormal(), C, 0.8f); Moba::Sound(this, TEXT("S_Turret"), De, 0.4f);
	FMobaHit H; H.Damage = T->IsHero() ? (62 + 9 * G->MatchTime / 60) * (1 + Chaleur) : T->Stats.HP * 0.34f; H.bMagic = false; T->TakeHit(nullptr, H); Chaleur = FMath::Min(1.5f, Chaleur + 0.25f);
}

// ================================================================= Dalle de vitesse
AMobaVitesse::AMobaVitesse()
{
	PrimaryActorTick.bCanEverTick = true; RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
	Mesh = PieceD(this, TEXT("Mesh")); Glow = LampeD(this, 420, 4); Glow->SetRelativeLocation(FVector(0, 0, 60)); Glow->SetLightColor(FLinearColor(0.25f, 0.85f, 1));
}
void AMobaVitesse::BeginPlay() { Super::BeginPlay(); if (UStaticMesh* M = Moba::Mesh(TEXT("SM_K_Vitesse"))) { Mesh->SetStaticMesh(M); } }
void AMobaVitesse::Tick(float Dt)
{
	Super::Tick(Dt); AMobaGameMode* G = AMobaGameMode::Get(this); if (!G || !G->IsPlaying() || Moba::Miroir()) { return; }
	for (AMobaHero* H : G->Heroes) { if (H && !H->bDead && FVector::Dist2D(H->GetActorLocation(), GetActorLocation()) < 150 && (H->BuffMST <= 0 || (H->BuffMST < 1.6f && H->BuffMS <= 0.32f))) { H->Accelere(0.32f, 2.4f); Moba::Sound(this, TEXT("S_Dash"), GetActorLocation(), 0.3f); } }
}

// ================================================================= Regle du jeu
int32 AMobaGameMode::PointsDe(EMobaTeam T) const { int32 N = 0; for (const AMobaPoint* P : Points) { N += P && P->Camp == T; } return N; }

void AMobaGameMode::TickDomination(float Dt)
{
	// Le camp qui tient le plus de tours vide le Nexus adverse, d'autant plus vite que l'ecart est grand.
	const int32 A = PointsDe(EMobaTeam::Blue), B = PointsDe(EMobaTeam::Red), Ecart = FMath::Abs(A - B);
	if (Ecart && MatchTime > 20) { static const float Debit[6] = { 0, 0.42f, 0.62f, 0.85f, 1.35f, 2.2f }; PerdScore(A > B ? EMobaTeam::Red : EMobaTeam::Blue, Debit[FMath::Min(5, Ecart)] * Dt); }
	if (Meneur != (A > B ? 0 : (B > A ? 1 : -1))) { Meneur = A > B ? 0 : (B > A ? 1 : -1); if (Meneur >= 0 && MatchTime > 40) { PourChacun([&](AMobaHero*, EMobaTeam Nous) { Announce(Meneur == (int32)Nous ? TEXT("Votre équipe domine le cratère") : TEXT("L’ennemi domine le cratère"), Moba::TeamColor((EMobaTeam)Meneur), false); }); } }
}
void AMobaGameMode::PerdScore(EMobaTeam T, float N)
{
	const int32 i = (int32)T; if (i > 1 || !IsPlaying()) { return; }
	const float Avant = Score[i]; Score[i] = FMath::Max(0.f, Avant - N);
	for (int32 Seuil : { 250, 100, 50 }) { if (Avant > Seuil && Score[i] <= Seuil) { PourChacun([&](AMobaHero*, EMobaTeam Nous) { Announce(FString::Printf(TEXT("Il reste %d points %s"), Seuil, T != Nous ? TEXT("au Nexus ennemi") : TEXT("à votre Nexus")), Moba::TeamColor(Moba::Enemy(T))); }); } }
	if (Score[i] <= 0) { EndMatch(Moba::Enemy(T), FountainOf(T)); }
}

/** Entre deux tours voisines tenues par des camps opposes, chacune envoie ses sbires a l'assaut de l'autre. */
void AMobaGameMode::VagueDomination()
{
	++WaveNum; const int32 N = Points.Num(); if (N < 2) { return; }
	for (const AMobaLane* L : Lanes)
	{
		if (!L) { continue; }
		const AMobaPoint* P[2] = { nullptr, nullptr }; for (const AMobaPoint* Q : Points) { if (Q->Rang == L->LaneId) { P[0] = Q; } if (Q->Rang == (L->LaneId + 1) % N) { P[1] = Q; } }
		if (!P[0] || !P[1] || P[0]->Camp == P[1]->Camp) { continue; }
		for (int32 k = 0; k < 2; ++k)
		{
			if (P[k]->Camp == EMobaTeam::Neutral) { continue; }
			TArray<EMobaMinionType> W = { EMobaMinionType::Melee, EMobaMinionType::Melee, EMobaMinionType::Caster, EMobaMinionType::Caster }; if (WaveNum % 4 == 0) { W.Insert(EMobaMinionType::Siege, 2); }
			for (int32 i = 0; i < W.Num(); ++i) { Sorties.Add({ MatchTime + i * 0.8f + (L->LaneId % 4) * 0.2f + ((k + WaveNum) & 1) * 0.1f, W[i], P[k]->Camp, L->LaneId, i, (P[k]->Camp == EMobaTeam::Blue) == (k == 1) }); }
		}
	}
}

/** Bots : chacun choisit la tour la plus utile, selon la distance, le danger et ce que font deja ses allies. */
bool AMobaHero::BotConquete(AMobaHero* Foe, float FoeD, float HPf)
{
	AMobaGameMode* G = GM(); if (!G->Points.Num()) { return false; }
	ButT -= 0.23f; AMobaPoint* But = ButPoint.Get();
	if (!But || ButT <= 0 || (But->Camp == Team && But->Avance <= 0 && ButT < 5))
	{
		ButT = FMath::FRandRange(7.f, 11.f); float BS = -1e9f; But = nullptr;
		for (AMobaPoint* P : G->Points)
		{
			const float D = FVector::Dist2D(P->GetActorLocation(), GetActorLocation()); int32 Amis = 0, Ennemis = 0;
			for (const AMobaHero* H : G->Heroes) { if (!H || H->bDead || H == this) { continue; } if (H->Team == Team) { Amis += H->ButPoint.Get() == P; } else if (H->bVisibleToEnemy && FVector::Dist2D(H->GetActorLocation(), P->GetActorLocation()) < 1100) { ++Ennemis; } }
			float Sc = -D / 900.f - Amis * 1.9f + FMath::FRandRange(0.f, 1.6f);
			if (P->Camp == Team) { Sc += P->Avance > 0 || Ennemis ? 5.f : -3.5f; } else { Sc += P->Camp == EMobaTeam::Neutral ? 4.5f : 3.5f; Sc -= FMath::Max(0, Ennemis - Amis - 1) * 2.f; }
			if (Sc > BS) { BS = Sc; But = P; }
		}
		ButPoint = But;
	}
	if (!But) { return false; }
	const FVector C = But->GetActorLocation(); const float D = FVector::Dist2D(C, GetActorLocation());
	// Arrive : rester au pied, du cote d'ou l'on vient, chacun a sa place
	const FVector Place = C + (Home - C).GetSafeNormal2D().RotateAngleAxis(-60.f + 30.f * (GetUniqueID() % 5), FVector::UpVector) * 265.f;
	if (But->Camp == Team && But->Avance <= 0)
	{
		if (D < 1100) { for (AMobaUnit* U : G->EnemiesInRadius(Team, GetActorLocation(), Stats.Range + 380)) { if (U->Kind == EMobaKind::Minion && U->CanBeTargetedBy(this)) { BotVoie(U); OrderAttack(U); return true; } } }
	}
	else if (D < AMobaPoint::Rayon * 0.92f) { if (Order != EMobaOrder::Idle && FVector::Dist2D(Place, GetActorLocation()) < 130) { OrderStop(); } else if (Order == EMobaOrder::Idle && FVector::Dist2D(Place, GetActorLocation()) > 240) { OrderMove(Place); } else if (Order == EMobaOrder::Attack) { OrderMove(Place); } return true; }
	if (FVector::Dist2D(Place, GetActorLocation()) > 130) { OrderMove(Place); }
	return true;
}
