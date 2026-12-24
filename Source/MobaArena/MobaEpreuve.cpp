#include "MobaEpreuve.h"
#include "MobaArena.h"
#include "MobaArene.h"
#include "MobaCartes.h"
#include "MobaCompagnons.h"
#include "MobaFx.h"
#include "MobaGameMode.h"
#include "MobaHero.h"
#include "MobaNuee.h"
#include "MobaParticules.h"
#include "MobaPaysage.h"
#include "MobaVision.h"
#include "Components/CapsuleComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"

AMobaEpreuve::AMobaEpreuve() { PrimaryActorTick.bCanEverTick = false; RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root")); }
AMobaGameMode* AMobaEpreuve::Jeu() const { return AMobaGameMode::Get(this); }

AMobaEpreuve* AMobaEpreuve::Ouvre(AMobaGameMode* G)
{
	UWorld* W = G->GetWorld(); AMobaEpreuve* E = nullptr; if (Moba::Carte().Regle == EMobaRegle::Nuee) { AMobaNuee* N = W->SpawnActor<AMobaNuee>(); if (N) { N->Terre = FMath::Clamp(AMobaNuee::TerreChoisie, 0, 3); FParse::Value(FCommandLine::Get(), TEXT("MobaTerre="), N->Terre); } E = N; } else { E = W->SpawnActor<AMobaArene>(); } if (!E) { return nullptr; }
	const double T0 = FPlatformTime::Seconds(); E->M = MakeUnique<FMobaMonde>(7, E->Genre()); Moba::GMonde = E->M.Get();
	if (FApp::CanEverRender()) { E->Paysage = W->SpawnActor<AMobaPaysage>(); if (E->Paysage) { E->Paysage->bTout = true; E->Paysage->Prepare(E->M.Get()); } }
	E->Prepare(); UE_LOG(LogMoba, Display, TEXT("EPREUVE genre %d : %d zones, en %.0f ms"), E->Genre(), E->M->G->Zones.Num(), (FPlatformTime::Seconds() - T0) * 1000); return E;
}
void AMobaEpreuve::EndPlay(const EEndPlayReason::Type R) { if (Moba::GMonde == M.Get()) { Moba::GMonde = nullptr; } Super::EndPlay(R); }
void AMobaEpreuve::Approche(float Dt) { if (Paysage) { Paysage->Suit(Regarde0(), Dt); Paysage->Ciel(Zone(ZoneVue()).Jour, false, Dt); } }
bool AMobaEpreuve::Pret() const { return !Paysage || (Paysage->Pret() && Paysage->Part() > 0.99f); }
float AMobaEpreuve::Part() const { return Paysage ? Paysage->Part() : 1.f; }
void AMobaEpreuve::Besoins(TArray<FString>& L) const { for (const FMobaGraine::FZone& Z : M->G->Zones) { for (const FMobaGraine::FMeuble& X : Z.Meubles) { L.AddUnique(X.Modele); } } }

void AMobaEpreuve::Remplit(int32 (&S)[2]) const
{
	// La fuite est offerte a tout le monde ; l'autre sort est le premier des deux choisis qui serve ici
	auto Sert = [](int32 I) { switch (I) { case Invo::Soin: case Invo::Eclair: case Invo::Egide: case Invo::Fatigue: case Invo::Brulure: case Invo::Delivrance: case Invo::Clarte: case Invo::Neige: case Invo::Sursaut: case Invo::Ralliement: case Invo::Etouffement: return true; default: return false; } };
	const int32 X = Sert(S[1]) ? S[1] : (Sert(S[0]) ? S[0] : (int32)Invo::Eclair); S[0] = Invo::Celerite; S[1] = X;
}

// ================================================================= Voir
/** Meme regle pour tout le monde : une ligne de vue, et les hautes herbes qui cachent. */
bool AMobaEpreuve::Voit(const AMobaUnit* Qui, const AMobaUnit* Cible) const
{
	if (Qui->Team == Cible->Team) { return true; } const bool bRev = Cible->RevealT > 0 || Cible->VuT > 0; if (Cible->IsStealthed() && !bRev) { return false; } const float R = Regard(Qui);
	if (Cible->VuT > 0.31f) { return true; } if (FVector::DistSquared2D(Qui->GetActorLocation(), Cible->GetActorLocation()) > R * R) { return false; }
	if (!bRev && Cible->BrushId >= 0 && Cible->BrushId != Qui->BrushId) { return false; } return M->Vue(Qui->GetActorLocation(), Cible->GetActorLocation());
}
void AMobaEpreuve::Vision()
{
	AMobaGameMode* G = Jeu(); UMobaVision* V = G->Vision; for (AMobaUnit* U : G->Units) { if (IsValid(U)) { U->BrushId = U->bDead ? -1 : M->Touffe(U->GetActorLocation()); } }
	for (const AMobaGameMode::FRegard& R : G->Regards) { if (R.bRevele) { for (AMobaUnit* U : G->Units) { if (IsValid(U) && U->Team != R.Team && FVector::DistSquared2D(U->GetActorLocation(), R.At) < R.R * R.R) { U->VuT = FMath::Max(U->VuT, 0.4f); } } } }
	for (AMobaUnit* U : G->Units) { if (IsValid(U) && !U->bDead && U->CamoT > 0 && U->StealthT <= 0) { for (const AMobaHero* H : G->Heroes) { if (H && !H->bDead && H->Team != U->Team && FVector::DistSquared2D(H->GetActorLocation(), U->GetActorLocation()) < 490.f * 490.f) { U->VuT = FMath::Max(U->VuT, 0.4f); break; } } } }
	if (Moba::Serveur() || !V || !G->PlayerHero) { return; }
	const FVector Ici = G->PlayerHero->GetActorLocation(); V->Recentre(Ici, *M); V->Efface(); TMap<AMobaUnit*, int32> Rang; for (AMobaUnit* U : G->Units) { if (IsValid(U) && !U->bDead) { Rang.Add(U, V->HerbeEn(U->GetActorLocation())); } }
	const int32 Zi = ZoneVue(); auto Ailleurs = [this, Zi](const FVector& P) { return M->G->ZoneDe(FVector2D(P)) != Zi; };
	for (const AMobaUnit* U : G->Units) { if (IsValid(U) && U->Team == EMobaTeam::Blue && (!U->bDead || U->IsHero()) && !Ailleurs(U->GetActorLocation())) { const int32* R = Rang.Find(const_cast<AMobaUnit*>(U)); V->Eclaire(0, U->GetActorLocation(), U->bDead ? 500.f : (U->IsHero() ? Regard(U) : (U->Kind == EMobaKind::Ward ? 900.f : 700.f)), R ? *R : -1); } }
	for (const AMobaGameMode::FRegard& R : G->Regards) { if (R.Team == EMobaTeam::Blue) { V->Eclaire(0, R.At, R.R, V->HerbeEn(R.At)); } }
	const bool bPaix = Comptoir(G->PlayerHero); if (bPaix) { V->Eclaire(0, FVector(Zone(Zi).C, 0), Zone(Zi).R + 200, -1); }
	V->Puis([G, V, Ailleurs, bPaix] { for (AMobaUnit* U : G->Units)
	{
		if (!IsValid(U)) { continue; } if (Moba::Miroir() && U->Team != EMobaTeam::Blue && !U->Suivi.bLa) { U->bVisibleToEnemy = false; U->SetVisibleForPlayer(false); continue; } const FVector P = U->GetActorLocation(); if (Ailleurs(P)) { U->bVisibleToEnemy = U->Team == EMobaTeam::Blue; U->SetVisibleForPlayer(false); continue; } if (U->Team == EMobaTeam::Blue || bPaix) { U->bVisibleToEnemy = true; U->SetVisibleForPlayer(true); continue; }
		const bool bRev = U->RevealT > 0 || U->VuT > 0, bVu = !(U->IsStealthed() && !bRev) && (U->VuT > 0.31f || V->Voit(0, P, bRev)); if (bVu && !U->bDead) { V->Halo(P, U->Radius() + 90.f); } U->bVisibleToEnemy = bVu; U->SetVisibleForPlayer(bVu);
	} });
}
void AMobaEpreuve::Image(float Dt)
{
	Montre(Dt); if (!Paysage) { return; } AMobaGameMode* G = Jeu(); const AMobaHero* H = G->PlayerHero; const APlayerController* PC = GetWorld()->GetFirstPlayerController(); const APawn* Cam = PC ? PC->GetPawn() : nullptr; const FVector Ici = H ? H->GetActorLocation() : Naissance(); FVector C = Cam ? Cam->GetActorLocation() : Ici; if (FVector::Dist2D(C, Ici) > 5000) { C = Ici; }
	if (Paysage->Nuit > 0.25f) { for (const AMobaHero* X : G->Heroes) { if (X && !X->bDead && X->Montre()) { FMobaLueur U; U.P = X->GetActorLocation() + FVector(0, 0, 70); U.R = 620; U.Force = 0.5f * FMath::Clamp(Paysage->Nuit * 1.4f - 0.3f, 0.f, 1.f); U.C = FLinearColor(0.60f, 0.70f, 1); U.bFlamme = false; Paysage->Mobiles.Add(U); } } }
	Paysage->Suit(C, Dt); Paysage->Ciel(Zone(ZoneVue()).Jour, false, Dt); Paysage->Mobiles.Reset(); if (G->Vision) { G->Vision->Soleil(FMath::Max(0.32f, 1 - Paysage->Nuit)); G->Vision->Sombre(FMath::Lerp(0.52f, 0.36f, Paysage->Nuit)); }
}
void AMobaEpreuve::CadreVue(FVector& L) const
{
	const FMobaGraine::FZone& Z = Zone(ZoneVue()); const FVector2D D = FVector2D(L) - Z.C; const double Rm = Z.R + (Z.bSauvage ? 0 : 150); if (D.Size() > Rm) { const FVector2D Q = Z.C + D.GetSafeNormal() * Rm; L.X = Q.X; L.Y = Q.Y; }
}

// ================================================================= Gestes
void AMobaEpreuve::Demande(int32 Quoi, int32 A) { if (FMobaOrdre::Part(EOrdre::Epreuve, Quoi, nullptr, nullptr, A)) { return; } if (AMobaGameMode* G = Jeu(); G && G->PlayerHero && G->IsPlaying()) { Fait(G->PlayerHero, Quoi, A); } }
void AMobaEpreuve::Mene(AMobaHero* H, const FVector& P, bool bEffet, bool bVue)
{
	if (!H) { return; } FVector Q = P; M->Proche(P, 1500, true, Q); if (bEffet) { AMobaFx::Column(this, H->GetActorLocation(), 60, 420, H->Def().Accent, 0.5f); }
	H->bDashing = false; H->DashEnd = nullptr; H->OrderStop(); H->HaltMove(); H->GetCharacterMovement()->SetMovementMode(MOVE_Walking); H->SetActorLocation(Q + FVector(0, 0, H->GetCapsuleComponent()->GetScaledCapsuleHalfHeight() + 2)); H->Trace.Reset();
	if (bEffet) { AMobaFx::Column(this, Q, 60, 420, H->Def().Accent, 0.6f); } for (const TWeakObjectPtr<AMobaPet>& X : H->Compagnons) { if (X.IsValid() && !X->bDead) { X->SetActorLocation(Q + FVector(FMath::FRandRange(-120.f, 120.f), FMath::FRandRange(-120.f, 120.f), 60)); } }
	if (bVue) { if (FMobaPour Pr(H); H->bPlayer) { Jeu()->FocusPlayerCamera(); } } Jeu()->VisionT = 0;
}
void AMobaEpreuve::Neuf(AMobaHero* H, bool bRecharges)
{
	if (!H) { return; } if (H->bDead) { const FVector Chez = H->Home; H->Home = H->Ground(); H->Respawn(); H->Home = Chez; }
	for (const TWeakObjectPtr<AMobaPet>& Q : TArray<TWeakObjectPtr<AMobaPet>>(H->Compagnons)) { if (Q.IsValid()) { Q->Destroy(); } } H->Compagnons.Reset(); for (const TWeakObjectPtr<AMobaBalise>& Q : TArray<TWeakObjectPtr<AMobaBalise>>(H->Balises)) { if (Q.IsValid()) { Q->Destroy(); } } H->Balises.Reset();
	for (const TWeakObjectPtr<AMobaZone>& Q : TArray<TWeakObjectPtr<AMobaZone>>(H->Posees)) { if (Q.IsValid()) { Q->Destroy(); } } H->Posees.Reset();
	H->bDashing = false; H->DashEnd = nullptr; H->GetCharacterMovement()->SetMovementMode(MOVE_Walking); H->PendingSlot = H->ApprocheS = -1; H->OrderStop(); H->Purifie(true); if (H->Forme) { H->ChangeForme(0); }
	H->StunT = H->RootT = H->SlowT = H->BuffMST = H->BuffAST = H->StealthT = H->FaibleT = H->SoinT = H->DelivreT = H->CamoT = H->StaseT = H->IntouchT = H->InarretT = H->BriseArmT = H->BriseRMT = H->DuelT = H->VuT = H->RevealT = H->CanalT = H->CeleriteT = H->PotionT = H->SoinLT = 0; H->RenaitT = H->PlancherT = H->TraverseT = 0; H->bFantomeInvo = false;
	for (float& T : H->CCt) { T = 0; } H->Feux.Reset(); H->Boucliers.Reset(); H->Shield = 0; H->Bienfaits.Reset(); H->Haut = 0; H->Marques.Reset(); H->Mods.E.Reset(); H->RecentAttackers.Reset(); H->LastCombatTime = H->LastHeroHitTime = -100; H->bRetreating = false;
	if (bRecharges)
	{
		for (int32 i = 0; i < 4; ++i) { H->Cooldown[i] = 0; H->Phase[i] = 0; H->PhaseT[i] = 0; H->ReserveT[i] = 0; H->Allume[i] = false; if (H->Rank[i] > 0) { H->Reserve[i] = H->Sort(i).Charges; } }
		for (auto& X : H->Etat) { X.Value.CD = 0; } for (float& C : H->EffCD) { C = 0; } for (float& C : H->InvoCD) { C = 0; }
	}
	H->RecomputeStats(); H->HP = H->Stats.HP; H->Mana = H->Stats.Mana;
}
void AMobaEpreuve::Ranime(AMobaHero* H, float Part_, float Intouche)
{
	if (!H || !H->bDead) { return; } const FVector Chez = H->Home, Ici = H->Ground(); H->Home = Ici; H->Respawn(); H->Home = Chez; H->SetActorLocation(Ici + FVector(0, 0, H->GetCapsuleComponent()->GetScaledCapsuleHalfHeight() + 2)); H->HP = FMath::Max(1.f, H->Stats.HP * FMath::Clamp(Part_, 0.05f, 1.f)); H->IntouchT = Intouche;
	MobaFlux::Onde(this, 6, Ici, 240, H->Def().Accent); AMobaFx::Column(this, Ici, 90, 620, FLinearColor(1, 0.86f, 0.55f), 1.0f); Moba::Sound(this, TEXT("S_LevelUp"), Ici, 0.7f);
}
void AMobaEpreuve::Gabarit(AMobaHero* H, float K)
{
	if (!H || FMath::IsNearlyEqual((float)H->GetActorScale3D().Z, K, 0.004f)) { return; } const float Z = H->FeetZ(); H->SetActorScale3D(FVector(K)); FVector P = H->GetActorLocation(); P.Z = Z + H->GetCapsuleComponent()->GetScaledCapsuleHalfHeight(); H->SetActorLocation(P); H->SetUnitRadius(45 * FMath::Lerp(1.f, K, 0.7f));
}

UStaticMeshComponent* AMobaEpreuve::Chose(TArray<TObjectPtr<UStaticMeshComponent>>& L, int32 i, const TCHAR* Mod, const FVector& P, const FRotator& R, float K)
{
	while (L.Num() <= i) { UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(this); C->SetupAttachment(RootComponent); C->SetCollisionEnabled(ECollisionEnabled::NoCollision); C->SetCanEverAffectNavigation(false); C->SetMobility(EComponentMobility::Movable); C->SetRenderCustomDepth(true); C->SetCustomDepthStencilValue(2); C->RegisterComponent(); L.Add(C); }
	UStaticMeshComponent* C = L[i]; UStaticMesh* S = Moba::Mesh(Mod); if (!S) { C->SetVisibility(false); return nullptr; } if (C->GetStaticMesh() != S) { C->EmptyOverrideMaterials(); C->SetStaticMesh(S); } C->SetWorldLocationAndRotation(P, R); C->SetWorldScale3D(FVector(K)); C->SetVisibility(true); return C;
}
void AMobaEpreuve::Cache(TArray<TObjectPtr<UStaticMeshComponent>>& L, int32 Des) { for (int32 i = Des; i < L.Num(); ++i) { if (L[i] && L[i]->IsVisible()) { L[i]->SetVisibility(false); } } }