#include "MobaTerresBetes.h"
#include "MobaArena.h"
#include "MobaBeteAnim.h"
#include "MobaFx.h"
#include "MobaGameMode.h"
#include "MobaHero.h"
#include "MobaMiroir.h"
#include "MobaParticules.h"
#include "MobaSon.h"
#include "MobaTerres.h"
#include "Components/CapsuleComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/World.h"
#include "TimerManager.h"

using namespace ETerre;

namespace
{
	struct FSorte { int32 G; const TCHAR* Nom; const TCHAR* Modele; const TCHAR* Secours; float PV, AD, Arm, RM, AS, Portee, MS, Taille, Rayon, Tete, Vue; int32 Or, XP; };
	const FSorte KSortes[] = {
		{ ESauv::Lainier, TEXT("Lainier"), TEXT("SM_C_Lainier"), TEXT("SM_C_Rapaceau"), 90, 0, 0, 0, 0.7f, 60, 200, 1, 40, 115, 0, 2, 8 },
		{ ESauv::Cornebrousse, TEXT("Cornebrousse"), TEXT("SM_C_Cornebrousse"), TEXT("SM_C_Brumeloup"), 180, 0, 5, 0, 0.7f, 60, 210, 1, 65, 165, 0, 3, 12 },
		{ ESauv::Caquet, TEXT("Caquet"), TEXT("SM_C_Caquet"), TEXT("SM_C_Rapaceau"), 35, 0, 0, 0, 0.7f, 60, 190, 1, 22, 75, 0, 1, 4 },
		{ ESauv::Fouisson, TEXT("Fouisson"), TEXT("SM_C_Fouisson"), TEXT("SM_C_Meulot"), 110, 0, 5, 0, 0.7f, 60, 220, 1, 42, 105, 0, 2, 9 },
		{ ESauv::Levraut, TEXT("Levraut"), TEXT("SM_C_Levraut"), TEXT("SM_C_Rapaceau"), 25, 0, 0, 0, 0.7f, 60, 380, 1, 20, 75, 0, 1, 4 },
		{ ESauv::Decousu, TEXT("Décousu"), TEXT("SM_C_Decousu"), TEXT("SM_C_Meulot"), 210, 21, 6, 0, 0.75f, 70, 265, 1, 35, 195, 1250, 6, 22 },
		{ ESauv::Flecheur, TEXT("Flécheur décousu"), TEXT("SM_C_Flecheur"), TEXT("SM_C_Meulot"), 150, 20, 2, 0, 0.60f, 620, 250, 1, 30, 195, 1350, 7, 24 },
		{ ESauv::Tisserelle, TEXT("Tisserelle"), TEXT("SM_C_Tisserelle"), TEXT("SM_C_Rapaceau"), 160, 18, 4, 0, 0.95f, 60, 345, 1, 42, 95, 1150, 6, 20 },
		{ ESauv::Suintant, TEXT("Suintant"), TEXT("SM_C_Suintant"), TEXT("SM_C_Vasard"), 260, 17, 0, 25, 0.7f, 60, 200, 1, 48, 120, 950, 6, 22 },
		{ ESauv::Nocturin, TEXT("Nocturin"), TEXT("SM_C_Nocturin"), TEXT("SM_C_Rapace"), 110, 15, 0, 0, 1.1f, 60, 400, 1, 34, 215, 1300, 5, 18 },
		{ ESauv::Taupard, TEXT("Taupard"), TEXT("SM_C_Taupard"), TEXT("SM_Golem"), 380, 27, 18, 8, 0.65f, 75, 270, 1, 46, 165, 1000, 10, 34 },
		{ ESauv::Loup, TEXT("Brumeloup"), TEXT("SM_C_Brumeloup"), TEXT("SM_Wolf"), 320, 24, 8, 0, 0.8f, 85, 385, 0.92f, 55, 170, 1150, 9, 30 },
		{ ESauv::Louvard, TEXT("Louvard"), TEXT("SM_C_Brumeloup"), TEXT("SM_Wolf"), 150, 13, 4, 0, 0.85f, 75, 390, 0.62f, 36, 120, 1150, 5, 16 },
		{ ESauv::Rapace, TEXT("Rapace grise"), TEXT("SM_C_Rapace"), TEXT("SM_Wolf"), 230, 22, 6, 0, 0.95f, 85, 410, 1.f, 44, 165, 1200, 8, 26 },
		{ ESauv::Vasard, TEXT("Vasard"), TEXT("SM_C_Vasard"), TEXT("SM_Golem"), 420, 24, 14, 12, 0.65f, 90, 260, 0.9f, 58, 135, 950, 10, 34 },
		{ ESauv::Roncier, TEXT("Roncier"), TEXT("SM_C_Roncier"), TEXT("SM_Golem"), 1050, 44, 16, 18, 0.6f, 120, 300, 0.95f, 85, 260, 850, 26, 90 },
		{ ESauv::Gardeau, TEXT("Gardeau"), TEXT("SM_C_Gardeau"), TEXT("SM_Golem"), 1150, 42, 22, 12, 0.55f, 125, 290, 0.95f, 90, 280, 850, 26, 90 },
		{ ESauv::Golem, TEXT("Golem de mine"), TEXT("SM_Golem"), TEXT("SM_Golem"), 900, 40, 30, 10, 0.55f, 105, 270, 1.05f, 60, 190, 850, 22, 75 },
		{ ESauv::Colosse, TEXT("Colosse des meules"), TEXT("SM_C_Meulier"), TEXT("SM_Golem"), 4600, 66, 30, 20, 0.5f, 190, 270, 1.9f, 150, 440, 1500, 350, 520 },
		{ ESauv::Filandiere, TEXT("Filandière"), TEXT("SM_Boss"), TEXT("SM_Boss"), 7400, 88, 30, 38, 0.6f, 210, 330, 1.65f, 165, 440, 1500, 500, 760 },
		{ ESauv::Silure, TEXT("Vieux Silure"), TEXT("SM_C_Silure"), TEXT("SM_Golem"), 11500, 120, 45, 45, 0.55f, 760, 1, 1.05f, 230, 580, 1700, 700, 1000 },
		{ ESauv::Vouivre, TEXT("Vouivre des cendres"), TEXT("SM_C_Vouivre"), TEXT("SM_Golem"), 15500, 150, 50, 50, 0.6f, 340, 340, 1.2f, 205, 470, 1600, 900, 1300 },
		{ ESauv::Ravaudeur, TEXT("Ravaudeur"), TEXT("SM_C_Ravaudeur"), TEXT("SM_C_Gardeau"), 26000, 200, 65, 65, 0.6f, 300, 330, 1.f, 140, 480, 1900, 1500, 2200 },
	};
	const FSorte* Sorte(int32 G) { for (const FSorte& S : KSortes) { if (S.G == G) { return &S; } } return nullptr; }
	FMobaTerreButin L1(int32 O, int32 A, int32 B, float P) { return { O, A, B, P }; }
	const FLinearColor KViolet(0.62f, 0.32f, 1.f), KTerre(0.72f, 0.55f, 0.32f), KFeu(1.f, 0.36f, 0.08f), KEau(0.2f, 0.6f, 0.85f), KFil(0.85f, 0.80f, 0.70f), KAube(1.f, 0.72f, 0.36f);
}

const TCHAR* AMobaSauvage::NomDe(int32 G) { const FSorte* S = Sorte(G); return S ? S->Nom : TEXT(""); }
bool AMobaSauvage::Existe(int32 G) { return Sorte(G) != nullptr; }
AMobaTerres* AMobaSauvage::Te() const { const AMobaGameMode* G = GM(); return G ? G->Terres.Get() : nullptr; }

void AMobaSauvage::Nait(int32 G, const FVector& P, int32 Niveau, bool bChef, float Taille)
{
	const FSorte* S = Sorte(G); if (!S) { return; } Genre = G; Type = (EMobaMonsterType)(Type0 + G); Home = P; Level = Niveau; bCampLeader = bChef || EstBoss(); Team = EMobaTeam::Neutral; const float L = Niveau - 1, Kc = bChef && !EstBoss() ? 2.4f : 1.f;
	Stats = FMobaStats(); Stats.HP = HP0 = S->PV * (1 + (EstBoss() ? 0.f : 0.24f) * L) * Kc * (Taille < 0.9f ? 0.45f : 1.f); Stats.AD = AD0 = S->AD * (1 + (EstBoss() ? 0.f : 0.135f) * L) * (bChef && !EstBoss() ? 1.35f : 1.f) * (Taille < 0.9f ? 0.6f : 1.f); Stats.Armor = S->Arm + (Paisible() ? 0 : 1.2f * L); Stats.MR = S->RM + (Paisible() ? 0 : 0.8f * L); Stats.AS = S->AS; Stats.Range = S->Portee; Stats.MS = MS0 = S->MS; if (Paisible()) { Stats.HP = HP0 = S->PV * 1.4f; Stats.MS = 1; }
	const TCHAR* Mo = Moba::Mesh(S->Modele) ? S->Modele : S->Secours; BaseScale = S->Taille * Taille * (bChef && !EstBoss() ? 1.25f : 1.f) * (Mo == S->Secours && EstBoss() ? 1.8f : 1.f); UnitRadius = S->Rayon * Taille * (bChef && !EstBoss() ? 1.2f : 1.f); Tete = S->Tete * Taille * (bChef && !EstBoss() ? 1.25f : 1.f); DisplayName = bChef && !EstBoss() ? FString::Printf(TEXT("%s, chef de camp"), S->Nom) : FString(S->Nom); HP = Stats.HP; ApplyModel(Mo, BaseScale);
	static const FLinearColor Co[5] = { FLinearColor(0.95f, 0.70f, 0.30f), FLinearColor(0.85f, 0.80f, 0.70f), FLinearColor(0.15f, 0.55f, 0.75f), FLinearColor(1, 0.22f, 0.04f), FLinearColor(1, 0.66f, 0.30f) }; if (EstBoss()) { for (UMaterialInstanceDynamic* D : ModelMats) { if (D) { D->SetVectorParameterValue(TEXT("TeamColor"), Co[G - 30]); } } } bMi = Moba::Miroir(); PouvT = FMath::FRandRange(3.f, 6.f);
}
void AMobaSauvage::Grandit(float Age) { const FSorte* S = Sorte(Genre); if (!S || !Paisible()) { return; } const float K = FMath::Lerp(0.5f, 1.f, FMath::Clamp(Age, 0.f, 1.f)); if (FMath::Abs(BaseScale - S->Taille * K) < 0.03f) { return; } BaseScale = S->Taille * K; UnitRadius = S->Rayon * K; Tete = S->Tete * K; bBebe = Age < 1; Model->SetRelativeScale3D(FVector(BaseScale)); }
void AMobaSauvage::PlieFiche(FMobaPli& A)
{
	Super::PlieFiche(A); A.Nb(BeteId); A.B(bAmie); A.B(bBebe); float T = BaseScale; A.Q8(T, 4); float Te = Tete; A.Q16(Te, 1); if (!A.bLit || !A.Bon()) { return; } Tete = Te; if (FMath::Abs(T - BaseScale) > 0.02f && T > 0.05f) { BaseScale = T; Model->SetRelativeScale3D(FVector(BaseScale)); }
}

int32 AMobaSauvage::GoldValue() const { const FSorte* S = Sorte(Genre); return S ? FMath::RoundToInt(S->Or * (EstBoss() ? 1 : (1 + 0.12f * (Level - 1)) * (bCampLeader ? 4 : 1))) : 0; }
int32 AMobaSauvage::XPValue() const { const FSorte* S = Sorte(Genre); return S ? FMath::RoundToInt(S->XP * (EstBoss() ? 1 : (1 + 0.10f * (Level - 1)) * (bCampLeader ? 3 : 1))) : 0; }
bool AMobaSauvage::bUsesProjectile() const { return Genre == ESauv::Flecheur || Genre == ESauv::Silure; }
FName AMobaSauvage::ProjectileMesh() const { return Genre == ESauv::Flecheur ? TEXT("SM_P_Carreau") : TEXT("SM_Bolt"); }
FLinearColor AMobaSauvage::ProjectileColor() const { return Genre == ESauv::Silure ? KEau * 0.7f : FLinearColor(0.32f, 0.22f, 0.45f); }
int32 AMobaSauvage::CoupSuivant() const { if (Genre == ESauv::Silure) { return AttackCount % 2; } if (EstBoss()) { return (AttackCount + 1) % 3 == 0 ? 1 : 0; } return -1; }

/** Rien ne blesse une bete apprivoisee par megarde : il faut la viser. */
float AMobaSauvage::TakeHit(AMobaUnit* Source, const FMobaHit& Hit)
{
	if (bDead) { return 0; } if (bAmie && Source && Source->IsHero() && (Hit.bAbility || Source->OrderTarget.Get() != this)) { return 0; } const float D = AMobaUnit::TakeHit(Source, Hit); if (bDead || D <= 0) { return D; }
	if (Paisible()) { FuiteT = 5; RetourT = 0; SuitT = 0; if (Source) { Suivi2 = Source; } return D; }
	if (Source && Source->Team != EMobaTeam::Neutral) { if (!EngagedTarget.IsValid()) { EngagedTarget = Source; } NePartT = 8; for (AMobaSauvage* U : Te()->Sauvages) { if (IsValid(U) && U != this && !U->bDead && !U->Paisible() && !U->EngagedTarget.IsValid() && FVector::DistSquared2D(U->GetActorLocation(), GetActorLocation()) < 700 * 700) { U->EngagedTarget = Source; } } } return D;
}
void AMobaSauvage::Die(AMobaUnit* Killer)
{
	const bool bScinde = !bDead && Genre == ESauv::Suintant && bFend && Killer; const FVector P = GetActorLocation(); const bool bAvant = bDead; AMobaCreature::Die(Killer); if (!bAvant) { MobaSon::Bete(this, 'm', EstBoss() ? 1.f : 0.4f); }
	if (bScinde) { if (AMobaTerres* T = Te()) { for (int32 k = 0; k < 2; ++k) { FVector Q = P + FVector(k ? 60 : -60, 30, 0); T->M->Proche(Q, 300, false, Q); if (AMobaSauvage* U = T->Lache(ESauv::Suintant, Q, Level, Lieu)) { U->Nait(ESauv::Suintant, Q, Level, false, 0.62f); U->bFend = false; U->EngagedTarget = Killer; } } } }
}

void AMobaSauvage::Zone(const FVector& P0, float R, float Delai, float Dg, float Slow, const FLinearColor& C)
{
	FVector P = P0; P.Z = Te()->M->Sol(P); MobaFlux::Prepare(this, 0, P, R, C, Delai); TWeakObjectPtr<AMobaSauvage> Moi(this); FTimerHandle Th; GetWorldTimerManager().SetTimer(Th, FTimerDelegate::CreateLambda([Moi, P, R, Dg, Slow, C]()
	{
		AMobaSauvage* S = Moi.Get(); if (!S || S->bDead) { return; } MobaFlux::Onde(S, 4, P, R, C, true); Moba::Sound(S, TEXT("S_Boom"), P, 0.5f); FMobaHit H; H.Damage = Dg; H.bMagic = true; H.bAbility = true; H.SlowPct = Slow; H.SlowDur = Slow > 0 ? 1.8f : 0; for (AMobaUnit* U : S->GM()->EnemiesInRadius(EMobaTeam::Neutral, P, R)) { U->TakeHit(S, H); }
	}), FMath::Max(0.05f, Delai), false);
}

/** Ce que chacun sait faire en plus de frapper. Vrai : le tour est pris. */
bool AMobaSauvage::Pouvoir(AMobaUnit* T, float Dt)
{
	PouvT -= Dt; Pouv2T -= Dt; if (WindupT > 0) { return false; } const FVector Ici = GetActorLocation(), La = T->GetActorLocation(); const float D = EdgeDist(T), Part = HP / Stats.HP; AMobaTerres* Tr = Te(); auto Geste = [this](EGeste G, float Du) { ++NbGestes; if (UMobaBeteAnim* B = Bete()) { B->Geste(G, Du); } };
	auto Appelle = [&](int32 G, int32 N, float R) { for (int32 k = 0; k < N; ++k) { const float A = FMath::FRand() * 6.28f; FVector Q = Ici + FVector(FMath::Cos(A), FMath::Sin(A), 0) * R; if (Tr->M->Proche(Q, 600, false, Q)) { if (AMobaSauvage* U = Tr->Lache(G, Q, EstBoss() ? FMath::Max(1, Level - 3) : Level, Lieu)) { U->EngagedTarget = T; U->bFend = false; } } } };
	auto Tous = [&](TFunctionRef<void(AMobaUnit*)> F) { for (AMobaHero* H : GM()->Heroes) { if (H && !H->bDead && FVector::Dist2D(H->GetActorLocation(), Ici) < 1700) { F(H); } } };
	switch (Genre)
	{
	case ESauv::Tisserelle: if (PouvT <= 0 && D > 180 && D < 560 && CanMove() && Tr->M->Libre(FVector2D(Ici), FVector2D(La), 30, false)) { PouvT = FMath::FRandRange(6.f, 9.f); Geste(EGeste::Bond, 0.55f); DashTo(La + (Ici - La).GetSafeNormal2D() * (UnitRadius + T->Radius() + 10), 950, nullptr); return true; } break;
	case ESauv::Taupard: if (PouvT <= 0 && D < 160) { PouvT = 7; Geste(EGeste::Attaque2, 0.9f); Zone(Ici + GetActorForwardVector() * 60, 210, 0.45f, AD0 * 1.3f, 0.35f, KTerre); return true; } break;
	case ESauv::Decousu: if (bCampLeader && PouvT <= 0 && D < 900) { PouvT = 15; Geste(EGeste::Appel, 1.1f); Appelle(ESauv::Decousu, 2, 260); return true; } break;
	case ESauv::Roncier: case ESauv::Gardeau: case ESauv::Golem: if (PouvT <= 0 && D < 260) { PouvT = 8; Zone(La, 190, 0.7f, AD0 * 1.2f, 0.4f, Genre == ESauv::Roncier ? FLinearColor(0.45f, 0.8f, 0.3f) : KTerre); } break;
	case ESauv::Colosse:
		if (PouvT <= 0) { PouvT = Part < 0.5f ? 5.5f : 8; Tous([&](AMobaUnit* U) { Zone(U->GetActorLocation(), 210, 1.05f, AD0 * 1.7f, 0.4f, KTerre); if (Part < 0.5f) { Zone(U->GetActorLocation() + FMath::VRand() * 320, 210, 1.35f, AD0 * 1.7f, 0.4f, KTerre); } }); }
		if (Pouv2T <= 0 && Part < 0.7f) { Pouv2T = 22; Appelle(ESauv::Golem, 1, 420); } break;
	case ESauv::Filandiere:
		if (PouvT <= 0) { PouvT = 7; Tous([&](AMobaUnit* U) { Zone(U->GetActorLocation() + U->GetVelocity().GetSafeNormal2D() * 140, 260, 0.95f, AD0 * 1.1f, 0.6f, KFil); }); }
		if (Pouv2T <= 0) { Pouv2T = Part < 0.5f ? 13 : 19; Appelle(ESauv::Tisserelle, Part < 0.5f ? 4 : 3, 380); } break;
	case ESauv::Silure:
		if (PouvT <= 0) { PouvT = 6; const FVector V = (La - Ici).GetSafeNormal2D(); for (int32 k = 1; k <= 5; ++k) { Zone(Ici + V * (220 + k * 230), 190, 0.7f + 0.14f * k, AD0 * 1.5f, 0.45f, KEau); } }
		if (Pouv2T <= 0) { Pouv2T = 16; Tous([&](AMobaUnit* U) { Zone(U->GetActorLocation(), 300, 1.3f, AD0 * 1.8f, 0.3f, KEau); }); Appelle(ESauv::Vasard, 2, 520); } break;
	case ESauv::Vouivre:
		if (PouvT <= 0) { PouvT = 6.5f; const FVector V = (La - Ici).GetSafeNormal2D(), N(-V.Y, V.X, 0); for (int32 k = 0; k < 3; ++k) { for (int32 j = -1; j <= 1; ++j) { Zone(Ici + V * (300 + k * 260) + N * (j * (90 + 110 * k)), 170, 0.75f + 0.15f * k, AD0 * 1.2f, 0, KFeu); } } return false; }
		if (Pouv2T <= 0 && D > 250 && D < 1300 && CanMove()) { Pouv2T = 14; const float Dg = AD0 * 1.8f; MobaFlux::Prepare(this, 0, La, 320, KFeu, 0.75f); TWeakObjectPtr<AMobaSauvage> Moi(this); DashTo(La, FMath::Max(700.f, D / 0.75f), [Moi, Dg]() { if (AMobaSauvage* S = Moi.Get()) { MobaFlux::Onde(S, 4, S->GetActorLocation(), 320, KFeu, true); Moba::Sound(S, TEXT("S_Boom"), S->GetActorLocation(), 0.8f); FMobaHit H; H.Damage = Dg; H.bMagic = H.bAbility = true; H.SlowPct = 0.4f; H.SlowDur = 1.2f; for (AMobaUnit* U : S->GM()->EnemiesInRadius(EMobaTeam::Neutral, S->GetActorLocation(), 320)) { U->TakeHit(S, H); } } }); return true; } break;
	case ESauv::Ravaudeur:
	{
		if (PouvT > 0) { break; } const int32 K = Tour++ % (Part < 0.66f ? 4 : 3); PouvT = Part < 0.33f ? 4.2f : 6.f;
		if (K == 0) { Geste(EGeste::Attaque2, 1.2f); Tous([&](AMobaUnit* U) { const FVector V = (U->GetActorLocation() - Ici).GetSafeNormal2D(); for (int32 k = 1; k <= 6; ++k) { Zone(Ici + V * (k * 230), 150, 0.55f + 0.12f * k, AD0 * 1.3f, 0.4f, KAube); } }); }
		else if (K == 1) { Geste(EGeste::Appel, 1.5f); for (int32 j = 0; j < 8; ++j) { const float A = j * 0.785f + Tour; for (int32 k = 1; k <= 4; ++k) { Zone(Ici + FVector(FMath::Cos(A), FMath::Sin(A), 0) * (150 + k * 260), 140, 0.9f + 0.1f * k, AD0 * 1.2f, 0.3f, KAube); } } }
		else if (K == 2 && CanMove() && D > 120) { Geste(EGeste::Bond, 1.f); const float Dg = AD0 * 2; MobaFlux::Prepare(this, 0, La, 360, KAube, 0.9f); TWeakObjectPtr<AMobaSauvage> Moi(this); DashTo(La, FMath::Max(600.f, D / 0.9f), [Moi, Dg]() { if (AMobaSauvage* S = Moi.Get()) { MobaFlux::Onde(S, 4, S->GetActorLocation(), 360, KAube, true); Moba::Sound(S, TEXT("S_Boom"), S->GetActorLocation(), 0.9f); FMobaHit H; H.Damage = Dg; H.bMagic = H.bAbility = true; H.SlowPct = 0.5f; H.SlowDur = 1.5f; for (AMobaUnit* U : S->GM()->EnemiesInRadius(EMobaTeam::Neutral, S->GetActorLocation(), 360)) { U->TakeHit(S, H); } } }); }
		else { Geste(EGeste::Appel, 1.2f); Appelle(ESauv::Decousu, Part < 0.33f ? 4 : 3, 500); Appelle(ESauv::Flecheur, 1, 600); } return true;
	}
	default: break;
	} return false;
}
void AMobaSauvage::OnAttackLaunched(AMobaUnit* Target)
{
	++AttackCount; if (!Target) { return; } if (Genre == ESauv::Tisserelle) { Target->BruleId(this, 9030, AD0 * 0.6f, 2, false); } else if (Genre == ESauv::Suintant) { Target->Ralentit(0.25f, 1.2f); }
	if (EstBoss() && AttackCount % 3 == 0 && Genre != ESauv::Silure) { const FVector A = GetActorLocation(), V = (Target->GetActorLocation() - A).GetSafeNormal2D(); FMobaHit H; H.Damage = AD0 * 0.8f; H.bAbility = true; H.SlowPct = 0.35f; H.SlowDur = 1.f; for (AMobaUnit* U : GM()->EnemiesInRadius(EMobaTeam::Neutral, A, UnitRadius + 330)) { if (U != Target && FVector::DotProduct((U->GetActorLocation() - A).GetSafeNormal2D(), V) > 0.2f) { U->TakeHit(this, H); } } MobaFlux::Onde(this, 4, A + V * (UnitRadius + 90), 230, Genre == ESauv::Vouivre ? KFeu : (Genre == ESauv::Filandiere ? KFil : (Genre == ESauv::Ravaudeur ? KAube : KTerre)), true); }
}

/** Un mur barre la route : ce qui gene le plus est mis en pieces. */
bool AMobaSauvage::Force2(const FVector& But, float Dt)
{
	AMobaTerres* Tr = Te(); const FVector Ici = GetActorLocation(); const FIntPoint C = FMobaMonde::Case(Ici); FMobaPiece* Mieux = nullptr; double Bd = 1e18; const int32 R = EstBoss() ? 3 : 2;
	for (int32 b = -R; b <= R; ++b) { for (int32 a = -R; a <= R; ++a) { FMobaPiece* P = Tr->M->PieceEn(C + FIntPoint(a, b)); if (!P || P->Def().Passe == 1) { continue; } const FVector Q = FMobaMonde::Milieu(C + FIntPoint(a, b)); if (FVector::Dist2D(Q, Ici) > UnitRadius + 125) { continue; } const double D = FVector::Dist2D(Q, But) + FVector::Dist2D(Q, Ici) * 0.5; if (D < Bd) { Bd = D; Mieux = P; } } } if (!Mieux) { return false; }
	HaltMove(); FaceTo(FVector(Mieux->Centre(), 0), Dt); if ((CasseT -= Dt) <= 0) { CasseT = 1.f / FMath::Max(0.3f, Stats.AS); PlayAttackAnim(0.8f); Tr->Frappe(*Mieux, AD0 * (EstBoss() ? 3.f : 1.f)); } return true;
}

void AMobaSauvage::Promene(float Dt)
{
	RetourT -= Dt; if (RetourT > 0 || !CanMove()) { return; } RetourT = FMath::FRandRange(3.5f, 9.f); if (FMath::FRand() < 0.35f) { return; } const float A = FMath::FRand() * 6.28f, R = FMath::FRandRange(120.f, bAmie ? 380.f : 750.f); FVector P = Home + FVector(FMath::Cos(A), FMath::Sin(A), 0) * R; if (Te()->M->Proche(P, 250, false, P)) { RequestMove(P, 30); }
}

void AMobaSauvage::TickOrders(float Dt)
{
	AMobaTerres* Tr = Te(); if (!Tr) { return; } if (!CanAct()) { AMobaUnit::TickOrders(Dt); return; } const FVector Ici = GetActorLocation(); NePartT -= Dt;
	if (Paisible())
	{
		FuiteT -= Dt; SuitT -= Dt; Stats.MS = FuiteT > 0 ? MS0 * 1.9f : (SuitT > 0 ? 330.f : 1.f); const AMobaUnit* S = Suivi2.Get();
		if (FuiteT > 0) { RetourT -= Dt; if (RetourT <= 0) { RetourT = 0.8f; FVector P = Ici + (S ? (Ici - S->GetActorLocation()).GetSafeNormal2D() : FMath::VRand()).RotateAngleAxis(FMath::FRandRange(-35.f, 35.f), FVector::UpVector) * 650; if (Tr->M->Proche(P, 400, false, P)) { RequestMove(P, 30); } } if (!bAmie) { Home = Ici; } return; }
		if (SuitT > 0 && S && !S->bDead && FVector::Dist2D(S->GetActorLocation(), Ici) < 2000) { if (EdgeDist(S) > 110) { RequestMove(S->Ground(), 60); } else { HaltMove(); } Home = Ici; return; } Promene(Dt); return;
	}
	// Le jour defait les Decousus
	if ((Genre == ESauv::Decousu || Genre == ESauv::Flecheur) && Lieu < 0 && !FMobaGraine::SousTerre(FMobaMonde::Case(Ici)) && Tr->Jour() > 0.26f && Tr->Jour() < 0.74f) { HP -= Stats.HP * 0.12f * Dt; if ((BrulT -= Dt) <= 0) { BrulT = 0.35f; MobaFlux::Entaille(this, Ici + FVector(0, 0, 40), FVector(0, 0, 1), KViolet, 0.7f); } if (HP <= 0) { Die(nullptr); return; } }
	if (Genre == ESauv::Silure && FVector::Dist2D(Ici, Home) > 1) { SetActorLocation(FVector(Home.X, Home.Y, Ici.Z)); }
	if (WindupT > 0) { AMobaUnit::TickOrders(Dt); if (WindupT > 0) { return; } }
	const FSorte* So = Sorte(Genre); AMobaUnit* T = EngagedTarget.Get(); const float Loin = T ? FVector::Dist2D(T->GetActorLocation(), Ici) : 1e9f; const bool bLieu = Lieu >= 0;
	if (bResetting) { HP = FMath::Min(Stats.HP, HP + Stats.HP * 0.12f * Dt); if (FVector::Dist2D(Ici, Home) < 90 || Genre == ESauv::Silure) { if (HP >= Stats.HP * 0.99f || !EstBoss()) { bResetting = false; HaltMove(); } } else { RequestMove(Home, 20); } return; }
	if (T && (!T->CanBeTargetedBy(this) || Loin > (EstBoss() ? 2300.f : 1900.f) || (bLieu && FVector::Dist2D(Ici, Home) > (EstBoss() ? 1900.f : 1700.f)))) { EngagedTarget = T = nullptr; }
	if (T && T->IsHero() && T->BrushId >= 0 && T->BrushId != BrushId && Loin > 330 && NePartT <= 0) { if ((PerduT += Dt) > 1.6f) { PerduT = 0; Home = bLieu ? Home : T->GetActorLocation(); EngagedTarget = T = nullptr; } } else { PerduT = 0; }
	if (!T && (SensT -= Dt) <= 0)
	{
		SensT = FMath::FRandRange(0.3f, 0.5f); const float Vue = So->Vue * (EstBoss() ? 0.75f : 1.f); float Bd = Vue; for (AMobaUnit* U : GM()->Units) { if (!IsValid(U) || U->Team == EMobaTeam::Neutral || U->Kind == EMobaKind::Ward || !U->CanBeTargetedBy(this)) { continue; } const float D = FVector::Dist2D(U->GetActorLocation(), Ici); if (D > Bd || (U->BrushId >= 0 && U->BrushId != BrushId && D > 260) || !Tr->M->Vue(Ici, U->GetActorLocation())) { continue; } Bd = D; T = U; } EngagedTarget = T;
		if (!T && EstBoss() && (HP < Stats.HP || FVector::Dist2D(Ici, Home) > 200)) { bResetting = true; AnnuleElan(); return; }
	}
	if (T)
	{
		if (Pouvoir(T, Dt) || EnDash()) { return; } const float Bord = EdgeDist(T); const bool bLoin2 = Bord > Stats.Range + 40 && (!Route.Num() || FVector2D::Distance(Route.Last(), FVector2D(T->GetActorLocation())) > Stats.Range + UnitRadius + 170); BarreT = bLoin2 ? BarreT + Dt : 0; if (BarreT > 0.5f && Force2(T->GetActorLocation(), Dt)) { return; }
		if (Genre == ESauv::Flecheur && Bord < Stats.Range && !Tr->M->Vue(Ici, T->GetActorLocation())) { RequestMove(T->Ground(), 60); return; } Engage(T, Dt); return;
	}
	if (bRaid) { if (FVector::Dist2D(Ici, Home) > 260) { if (BarreT > 0.6f && (CheminT -= Dt) > 0 && Force2(Home, Dt)) { return; } CheminT = FMath::FRandRange(0.8f, 1.3f); RequestMove(Home, 60); BarreT = !Route.Num() || FVector2D::Distance(Route.Last(), FVector2D(Home)) > 330 ? BarreT + Dt : 0; if (BarreT > 0.6f) { Force2(Home, Dt); } } else { Force2(Home, Dt); } return; }
	if (bLieu && FVector::Dist2D(Ici, Home) > 520) { RequestMove(Home, 40); return; } if (Genre != ESauv::Silure) { Promene(Dt); }
}

// =====================================================================================
//  Ce qui nait, ce qui meurt
// =====================================================================================
AMobaSauvage* AMobaTerres::Lache(int32 G, const FVector& P, int32 Niveau, int32 Lieu, FMobaBete* B)
{
	if (!AMobaSauvage::Existe(G)) { return nullptr; } FActorSpawnParameters Pa; Pa.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn; AMobaSauvage* U = GetWorld()->SpawnActor<AMobaSauvage>(FVector(P.X, P.Y, M->Sol(P) + 62), FRotator(0, FMath::FRand() * 360, 0), Pa); if (!U) { return nullptr; }
	U->Lieu = Lieu; if (B) { U->BeteId = B->Id; U->bAmie = B->bAmie; } U->Nait(G, FVector(P.X, P.Y, 0), Niveau, false); if (B) { U->Grandit(B->Age); if (B->bAmie) { U->HP = U->Stats.HP * FMath::Clamp(B->PV, 0.05f, 1.f); } B->U = U; } Sauvages.Add(U); return U;
}

void AMobaTerres::BeteMorte(AMobaSauvage* U, AMobaHero* KH)
{
	const FVector P = U->GetActorLocation(); if (U->BeteId) { const int32 I = U->BeteId; Betes.RemoveAll([I](const FMobaBete& X) { return X.Id == I; }); } FMobaHabitant* B = De(KH); if (B) { ++B->Tues; if (B->Port[4].O == tal_bourse_) { KH->GainGold(U->GoldValue()); } }
	const float Da = M->G->Danger(P.X, P.Y); const int32 Et = FMobaGraine::EtageDe(FMobaMonde::Case(P)); TArray<FMobaTerreButin> L; const bool bChef = U->bCampLeader;
	if (U->Paisible()) { if (!U->bBebe && B) { Butin(*B, GTerreBetes[U->Genre].Butin, P); } }
	else if (!U->EstBoss() && B)
	{
		switch (U->Genre)
		{
		case ESauv::Decousu: L = { L1(os_, 1, 2, 0.75f), L1(tissu_, 1, 1, 0.16f), L1(corde_, 1, 1, 0.12f) }; break; case ESauv::Flecheur: L = { L1(os_, 1, 2, 0.8f), L1(plume_, 1, 2, 0.4f), L1(corde_, 1, 1, 0.25f) }; break; case ESauv::Tisserelle: L = { L1(soie_, 1, 2, 0.8f), L1(venin_, 1, 1, 0.35f) }; break;
		case ESauv::Suintant: L = { L1(gelee_, 1, 2, 0.75f), L1(m_cuivre_, 1, 1, 0.12f) }; break; case ESauv::Nocturin: L = { L1(peau_, 1, 1, 0.45f), L1(essence_, 1, 1, 0.10f) }; break; case ESauv::Taupard: L = { L1(charbon_, 1, 3, 0.6f), L1(m_fer_, 1, 2, 0.35f), L1(gemme_, 1, 1, 0.07f) }; break;
		case ESauv::Loup: L = { L1(peau_, 1, 2, 0.9f), L1(viande_, 1, 2, 0.7f), L1(os_, 1, 1, 0.4f) }; break; case ESauv::Louvard: L = { L1(peau_, 1, 1, 0.6f), L1(viande_, 1, 1, 0.5f) }; break; case ESauv::Rapace: L = { L1(plume_, 1, 3, 0.9f), L1(viande_, 1, 1, 0.5f) }; break; case ESauv::Vasard: L = { L1(argile_, 1, 3, 0.8f), L1(gelee_, 1, 1, 0.5f) }; break;
		case ESauv::Roncier: L = { L1(bois_, 4, 9, 1), L1(essence_, 1, 2, 0.8f), L1(pousse_, 1, 2, 0.6f) }; break; case ESauv::Gardeau: L = { L1(essence_, 1, 2, 0.8f), L1(gemme_, 1, 1, 0.35f), L1(m_cuivre_, 2, 5, 0.7f) }; break; case ESauv::Golem: L = { L1(pierre_, 4, 9, 1), L1(m_fer_, 1, 4, 0.7f), L1(gemme_, 1, 1, 0.25f) }; break; default: break;
		}
		if (FMath::FRand() < (Da + Et * 0.2f) * 0.10f) { L.Add(L1(Et >= 3 || Da > 0.8f ? etoile_ : (Et >= 2 || Da > 0.5f ? lune_ : fer_), 1, 1, 1)); } if (bChef) { L.Append({ L1(fer_, 1, 3, 0.5f + Da), L1(cuivre_, 2, 5, 1), L1(p_vie_, 1, 2, 0.8f), L1(gemme_, 1, 2, 0.4f), L1(tissu_, 2, 4, 0.7f), L1(carte_, 1, 1, 0.3f) }); } Butin(*B, L, P);
	}
	if (U->EstBoss())
	{
		static const int32 Fil[5] = { fil_meule_, fil_soie_, fil_eau_, fil_ciel_, fil_aube_ }, Bel[5] = { arme_colosse_, arme_filandiere_, arme_silure_, arme_vouivre_, etoile_ }, Mat[5] = { m_fer_, soie_, perle_, ecaille_, etoile_ }, NbM[5] = { 12, 16, 4, 8, 10 }; const int32 k = U->Genre - ESauv::Colosse; Vaincus |= 1 << k; if (U->Lieu >= 0) { Abattus.Add(U->Lieu, M->Heure + DureeJour * 3); }
		for (const auto& X : Habitants) { AMobaHero* H = X->H.Get(); if (!H || FVector::Dist2D(H->GetActorLocation(), P) > 4500) { continue; } ++X->Boss; TArray<FMobaTerreButin> Lb = { L1(Fil[k], 1, 1, 1), L1(Bel[k], 1, 1, k == 4 ? 1 : 0.6f), L1(Mat[k], NbM[k], NbM[k] + 4, 1), L1(gemme_, 2, 4, 1), L1(p_vie_, 2, 3, 1) }; Butin(*X, Lb, P); if (H != KH) { H->GainGold(U->GoldValue(), true); } }
		const FString Nom = U->DisplayName; Jeu()->PourChacun([&](AMobaHero*, EMobaTeam) { Jeu()->Announce(k == 4 ? FString(TEXT("Le Ravaudeur est tombé. Avec le fil d’aube, le monde peut être recousu")) : FString::Printf(TEXT("%s est à terre : %s"), *Nom, GTerreObjets[Fil[k]].Nom), FLinearColor(1, 0.8f, 0.4f)); }); Sauve(false);
	}
	if (U->Lieu >= 0 && !U->EstBoss() && M->G->Lieux[U->Lieu].Sorte == ELieu::Camp && !Sauvages.ContainsByPredicate([U](const AMobaSauvage* X) { return IsValid(X) && X != U && !X->bDead && X->Lieu == U->Lieu; }))
	{
		const int32 I = U->Lieu; Vides.Add(I, M->Heure + DureeJour * 4); const float D = M->G->Lieux[I].Dan; if (B) { Butin(*B, { L1(cuivre_, 2, 6, 1), L1(fer_, 1, 4, D + 0.2f), L1(p_vie_, 1, 3, 1), L1(torche_, 4, 9, 0.8f), L1(gemme_, 1, 2, 0.3f + D), L1(m_lune_, 2, 5, FMath::Max(0.f, D - 0.4f)) }, P); KH->GainGold(60 + 140 * D, true); KH->GainXP(60 + 90 * D); } Jeu()->PourChacun([&](AMobaHero* Moi2, EMobaTeam) { if (FVector::Dist2D(Moi2 ? Moi2->GetActorLocation() : P, P) < 4000) { Jeu()->Announce(TEXT("Camp nettoyé"), FLinearColor(1, 0.8f, 0.4f)); } });
	}
}

/** Fait vivre les environs de chacun : gibier le jour, Decousus la nuit, monstres des grottes, camps et antres. */
void AMobaTerres::Nature(float Dt)
{
	Sauvages.RemoveAll([](const AMobaSauvage* U) { return !IsValid(U) || U->bDead; }); if ((NatT += Dt) < 0.8f) { return; } NatT = 0; AMobaGameMode* G = Jeu(); TArray<AMobaHero*> Hs; for (const auto& B : Habitants) { if (B->H.IsValid()) { Hs.Add(B->H.Get()); } } if (!Hs.Num()) { return; }
	auto PresDe = [&](const FVector& P) { float D = 1e9f; for (const AMobaHero* H : Hs) { D = FMath::Min(D, (float)FVector::Dist2D(H->GetActorLocation(), P)); } return D; };
	// Ce qui est trop loin n'existe plus
	for (AMobaSauvage* U : TArray<AMobaSauvage*>(Sauvages)) { if (PresDe(U->GetActorLocation()) < (U->EstBoss() ? 6500.f : 5200.f)) { continue; } if (U->BeteId) { const int32 I = U->BeteId; if (FMobaBete* B = Betes.FindByPredicate([I](const FMobaBete& X) { return X.Id == I; })) { if (B->bAmie) { B->P = U->GetActorLocation(); B->PV = U->HP / U->Stats.HP; B->U = nullptr; } else { Betes.RemoveAll([I](const FMobaBete& X) { return X.Id == I; }); } } } Sauvages.Remove(U); U->Destroy(); }
	// Un boss s'endurcit pour ceux qui viennent vraiment le combattre, au fur et a mesure qu'ils arrivent
	for (AMobaSauvage* U : Sauvages) { if (!U->EstBoss() || U->Lieu < 0) { continue; } int32 N = 0; for (const AMobaHero* H : Hs) { N += FVector::DistSquared2D(H->GetActorLocation(), U->GetActorLocation()) < 4200.0 * 4200.0; } const float K = 1 + 0.55f * FMath::Max(0, N - 1); if (K > U->Renfort) { const float Q = K / U->Renfort; U->Renfort = K; U->Stats.HP *= Q; U->HP *= Q; } }
	static const bool bSans = FParse::Param(FCommandLine::Get(), TEXT("MobaSansBetes")); if (bSans) { return; } const bool bNuit = FaitNuit(), bDec = bNuit && NuitDecousue(); const float Dif = Difficulte == 0 ? 0.6f : (Difficulte == 2 ? 1.4f : 1.f);
	for (int32 h = 0; h < Hs.Num(); ++h)
	{
		const AMobaHero* H = Hs[h]; if (H->bDead) { continue; } const FVector Ici = H->GetActorLocation(); const FIntPoint Ta = FMobaMonde::Case(Ici); const int32 Et = FMobaGraine::EtageDe(Ta); const float Da = Et ? FMath::Min(1.f, 0.15f + 0.22f * Et) : M->G->Danger(Ici.X, Ici.Y); int32 Gibier = 0, Hostile = 0; for (const AMobaSauvage* U : Sauvages) { if (FVector::Dist2D(U->GetActorLocation(), Ici) < 4200) { (U->Paisible() ? Gibier : Hostile) += U->Paisible() ? (U->bAmie ? 0 : 1) : (U->Lieu >= 0 ? 0 : 1); } }
		// Les lieux
		for (int32 b = -1; b <= 1; ++b) { for (int32 a = -1; a <= 1; ++a) { for (int32 I : M->G->LieuxPres(FMobaMonde::De(Ta) + FIntPoint(a, b)))
		{
			const FMobaLieu& L = M->G->Lieux[I]; const float D = FVector2D::Distance(L.P(), FVector2D(Ici)); if (D > (L.Sorte >= ELieu::Colosse ? 3600.f : 2900.f)) { continue; }
			if (L.Sorte == ELieu::Camp) { if (Vides.Contains(I) || Sauvages.ContainsByPredicate([I](const AMobaSauvage* U) { return U->Lieu == I; }) || D < 900) { continue; } const int32 Nv = 1 + FMath::RoundToInt(L.Dan * 13), N = 3 + FMath::RoundToInt(L.Dan * 3); for (int32 k = 0; k < N; ++k) { const float A = k * 6.28f / N; FVector P(L.P() + FVector2D(FMath::Cos(A), FMath::Sin(A)) * 280, 0); M->Proche(P, 500, false, P); if (AMobaSauvage* U = Lache(k % 3 == 2 ? ESauv::Flecheur : ESauv::Decousu, P, Nv, I)) { if (!k) { U->Nait(ESauv::Decousu, P, Nv, true); } } } }
			else if (L.Sorte >= ELieu::Colosse && (L.Sorte != ELieu::Filandiere || L.Prof > 0)) { if (Sauvages.ContainsByPredicate([I](const AMobaSauvage* U) { return U->Lieu == I && U->EstBoss(); })) { continue; } if (const double* R = Abattus.Find(I)) { if (*R > M->Heure) { continue; } Abattus.Remove(I); } static const int32 Nv[5] = { 5, 8, 11, 14, 18 }; const int32 k = L.Sorte - ELieu::Colosse; FVector P(L.P(), 0); M->Proche(P, 900, false, P); if (AMobaSauvage* U = Lache(ESauv::Colosse + k, P, Nv[k], I)) { U->Stats.HP *= Dif; U->HP = U->Stats.HP; UE_LOG(LogMoba, Display, TEXT("BOSS %s au lieu %d"), *U->DisplayName, I); } }
		} } }
		// Un essai par seconde et par personne
		auto Place = [&](float R0, float R1, bool bCache, FVector& P) { for (int32 k = 0; k < 6; ++k) { const float A = FMath::FRand() * 6.28f, R = FMath::FRandRange(R0, R1); P = Ici + FVector(FMath::Cos(A), FMath::Sin(A), 0) * R; const FIntPoint T = FMobaMonde::Case(P); if (FMobaGraine::SousTerre(T) != (Et > 0) || !M->Passe(T, false) || (M->Flags(T) & (EBloc::Eau | EBloc::Plancher | EBloc::Champ)) || PresDe(P) < R0 * 0.95f) { continue; } if (bCache && !bDec && (Eclairee(P) || Protege(T, 0))) { continue; } P.Z = M->Sol(P); return true; } return false; };
		const uint8 Bi = M->Troncon(FMobaMonde::De(Ta)).B[FMobaMonde::Dans(Ta)]; FVector P;
		if (!Et && !bNuit && Gibier < 7 && FMath::FRand() < 0.16f && Bi != EBio::Cendres && Bi != EBio::Effiloche && Place(1900, 3400, false, P))
		{
			static const int32 Ge[5][4] = { { ESauv::Lainier, ESauv::Cornebrousse, ESauv::Caquet, ESauv::Levraut }, { ESauv::Fouisson, ESauv::Caquet, ESauv::Levraut, ESauv::Fouisson }, { ESauv::Fouisson, ESauv::Caquet, ESauv::Cornebrousse, ESauv::Levraut }, { ESauv::Lainier, ESauv::Lainier, ESauv::Levraut, ESauv::Cornebrousse }, { ESauv::Levraut, ESauv::Levraut, ESauv::Caquet, ESauv::Cornebrousse } }; const int32 Li = Bi == EBio::Prairie ? 0 : (Bi == EBio::Foret ? 1 : (Bi == EBio::Marais ? 2 : (Bi == EBio::Lande || Bi == EBio::Givre ? 3 : 4))), Q = Ge[Li][FMath::RandHelper(4)], N = Q == ESauv::Levraut ? 1 : FMath::RandRange(2, 3);
			for (int32 k = 0; k < N; ++k) { FVector Pk = P + FVector(FMath::FRandRange(-190.f, 190.f), FMath::FRandRange(-190.f, 190.f), 0); if (!M->Proche(Pk, 200, false, Pk)) { continue; } FMobaBete Be; Be.Id = ProchaineBete++; Be.Genre = (uint8)Q; Be.P = Pk; Be.Age = FMath::FRand() < 0.15f ? 0.4f : 1.f; const int32 J = Betes.Add(Be); Lache(Q, Pk, 1, -1, &Betes[J]); }
		}
		const FVector Fo = [&]() { const FMobaHabitant* B = De(H); const FMobaPiece* F = B ? FoyerDe(B->Id) : nullptr; return F && FVector2D::Distance(F->Centre(), FVector2D(Ici)) < 4200 ? FVector(F->Centre(), 0) : FVector::ZeroVector; }(); const bool bAssaut = bDec && !Et && !Fo.IsZero();
		const float Max = (Et ? 7 + Et * 2 : (bNuit ? 5 + Da * 6 + (bAssaut ? 7 : 0) : 1 + Da * 6)) * Dif; const float Ch = (Et ? 0.30f : (bNuit ? 0.30f : 0.10f + 0.12f * Da)) * (bAssaut ? 2 : 1); if (Hostile >= Max || M->Heure < 40 || FMath::FRand() > Ch || !Place(Et ? 1300 : 1500, Et ? 2700 : 3200, true, P)) { continue; }
		const int32 Nv = FMath::Clamp(1 + FMath::RoundToInt((Et ? 1.5f + Et * 3.2f : Da * 14) + FMath::Min(NumJour() * 0.12f, 2.f)), 1, 18); const float R = FMath::FRand(); int32 Q, N = 1;
		if (Et) { Q = R < 0.26f ? ESauv::Tisserelle : (R < 0.48f ? ESauv::Suintant : (R < 0.66f ? ESauv::Nocturin : (R < 0.84f ? ESauv::Taupard : (R < 0.94f || Et < 2 ? ESauv::Decousu : ESauv::Golem)))); if (Q == ESauv::Nocturin) { N = 2; } }
		else if (bNuit) { Q = R < 0.60f ? ESauv::Decousu : (R < 0.82f ? ESauv::Flecheur : (R < 0.93f ? ESauv::Nocturin : ESauv::Tisserelle)); if (bAssaut) { N = 2; } }
		else { const bool bGros = R > 0.90f && Da > 0.2f; switch (Bi) { case EBio::Marais: Q = bGros ? ESauv::Gardeau : ESauv::Vasard; break; case EBio::Lande: case EBio::Sables: Q = bGros ? ESauv::Gardeau : ESauv::Rapace; N = 2; break; case EBio::Cendres: case EBio::Effiloche: Q = R < 0.5f ? ESauv::Decousu : (bGros ? ESauv::Golem : ESauv::Rapace); break; default: Q = bGros ? ESauv::Roncier : (R < 0.45f ? ESauv::Loup : ESauv::Louvard); if (Q == ESauv::Louvard) { N = FMath::RandRange(2, 3); } } if (Da < 0.06f && FMath::FRand() < 0.6f) { continue; } }
		for (int32 k = 0; k < N; ++k) { FVector Pk = P + FVector(k * 90, (k & 1) * 70, 0); if (!M->Proche(Pk, 200, false, Pk)) { continue; } if (AMobaSauvage* U = Lache(Q, Pk, Nv)) { if (bAssaut) { U->bRaid = true; U->Home = Fo; } } }
	}
	(void)G;
}

// =====================================================================================
//  Elever
// =====================================================================================
bool AMobaTerres::Nourrit(FMobaHabitant& B, AMobaSauvage* U, int32 Slot)
{
	AMobaHero* H = B.H.Get(); FMobaBete* X = Betes.FindByPredicate([U](const FMobaBete& Y) { return Y.Id == U->BeteId; }); if (!X || !H || Slot < 0 || Slot >= FMobaHabitant::NbSac || B.Sac[Slot].Vide()) { return false; } const int32 O = B.Sac[Slot].O; const FMobaTerreObjet& Ob = GTerreObjets[O]; const FVector P = U->GetActorLocation(); if (FVector::Dist2D(P, H->GetActorLocation()) > 420) { Dit(H, TEXT("Approchez-vous")); return false; }
	auto Rend = [&](int32 Quoi, int32 N) { FMobaPile Q; Q.O = (int16)Quoi; Q.N = (int16)N; Jette(H->Ground() + H->GetActorForwardVector() * 110, { Q }); Dit(H, TEXT("Le sac est plein")); };
	if (Ob.Outil == 4) { if (U->Genre != ESauv::Lainier || X->Age < 1) { Dit(H, TEXT("Il n’y a rien à tondre")); return false; } if (X->Produit > 0) { Dit(H, TEXT("Sa laine n’a pas repoussé")); return false; } if (const int32 Tr = Donne(B, laine_, FMath::RandRange(2, 4)); Tr > 0) { Rend(laine_, Tr); } X->Produit = 420; H->PlayAttackAnim(0.5f); H->GainXP(4); Moba::Sound(this, TEXT("Te_tond"), P, 0.5f); return true; }
	if (Ob.Outil == 5) { if (U->Genre != ESauv::Cornebrousse || X->Age < 1) { Dit(H, TEXT("Il n’y a rien à traire")); return false; } if (X->Produit > 0) { Dit(H, TEXT("Elle n’a plus de lait pour l’instant")); return false; } if (const int32 Tr = Donne(B, lait_, 1); Tr > 0) { Rend(lait_, Tr); } X->Produit = 240; H->GainXP(4); Moba::Sound(this, TEXT("Te_trait"), P, 0.5f); return true; }
	if (O != GTerreBetes[U->Genre].Mange) { Dit(H, GTerreBetes[U->Genre].Mange < 0 ? FString(TEXT("Il se sauve toujours")) : FString::Printf(TEXT("%s veut : %s"), GTerreBetes[U->Genre].Nom, *FString(GTerreObjets[GTerreBetes[U->Genre].Mange].Nom).ToLower())); return false; }
	Retire(B, O, 1); U->SuitT = 30; U->Suivi2 = H; U->Heal(U->Stats.HP * 0.4f, false); Moba::Sound(this, X->bAmie ? TEXT("Te_nourrit") : TEXT("Te_apprivoise"), P, 0.5f); MobaFlux::Impact(this, 2, P + FVector(0, 0, 70), FVector(0, 0, 1), FLinearColor(0.9f, 0.35f, 0.45f), 0.35f);
	if (!X->bAmie) { X->Amour += 1; if (X->Amour >= 3 || X->Age < 1) { X->bAmie = U->bAmie = true; X->Amour = 0; X->Nom = B.Nom; H->GainXP(15); Dit(H, FString::Printf(TEXT("%s vous suit maintenant"), GTerreBetes[U->Genre].Nom)); } }
	else if (X->Age < 1) { X->Age = FMath::Min(1.f, X->Age + 0.12f); } else if (X->Repos <= 0) { X->Amour = 60; } ++M->Marques.FindOrAdd(FMobaMonde::De(FMobaMonde::Case(P))).Version; return true;
}
void AMobaTerres::Soigne(FMobaHabitant& B, AMobaSauvage* U)
{
	const FMobaBete* X = Betes.FindByPredicate([U](const FMobaBete& Y) { return Y.Id == U->BeteId; }); AMobaHero* H = B.H.Get(); if (!X || !H) { return; } auto Ou = [&](TFunctionRef<bool(const FMobaTerreObjet&, int32)> F) { for (int32 i = 0; i < FMobaHabitant::NbSac; ++i) { if (!B.Sac[i].Vide() && F(GTerreObjets[B.Sac[i].O], B.Sac[i].O)) { return i; } } return -1; };
	if (X->Produit <= 0 && X->Age >= 1 && (U->Genre == ESauv::Lainier || U->Genre == ESauv::Cornebrousse)) { const int32 Q = U->Genre == ESauv::Lainier ? 4 : 5, i = Ou([Q](const FMobaTerreObjet& O, int32) { return O.Outil == Q; }); if (i >= 0) { Nourrit(B, U, i); return; } }
	const int32 Ma = GTerreBetes[U->Genre].Mange, i = Ou([Ma](const FMobaTerreObjet&, int32 O) { return O == Ma; }); if (i >= 0) { Nourrit(B, U, i); return; } if (Ma < 0) { Dit(H, TEXT("Il se sauve toujours")); return; } if (X->bAmie) { U->SuitT = 25; U->Suivi2 = H; Dit(H, FString::Printf(TEXT("%s vous suit un moment"), GTerreBetes[U->Genre].Nom)); } else { Dit(H, FString::Printf(TEXT("%s veut : %s"), GTerreBetes[U->Genre].Nom, *FString(GTerreObjets[Ma].Nom).ToLower())); }
}
void AMobaTerres::Elevage(float Dt)
{
	if ((ElevT += Dt) < 1) { return; } const float D = ElevT; ElevT = 0; if (!Betes.Num()) { return; } TArray<FMobaPiece*> Auges, Nids; for (auto& X : M->Pieces) { const int32 G = X.Value.Def().Genre; if (G == EPose::Mangeoire) { Auges.Add(&X.Value); } else if (G == EPose::Nid) { Nids.Add(&X.Value); } } TArray<FMobaBete> Nees; auto Loin = [this](const FVector& P) { float R = 1e9f; for (const auto& B : Habitants) { if (B->H.IsValid()) { R = FMath::Min(R, (float)FVector::Dist2D(B->H->GetActorLocation(), P)); } } return R; };
	Betes.RemoveAll([](const FMobaBete& B) { return !B.bAmie && !B.U.IsValid(); });
	for (int32 i = 0; i < Betes.Num(); ++i)
	{
		FMobaBete& B = Betes[i]; if (AMobaSauvage* U = B.U.Get()) { B.P = U->GetActorLocation(); B.PV = U->HP / FMath::Max(1.f, U->Stats.HP); if (B.Age < 1) { U->Grandit(B.Age + D / 480.f); } } else if (B.bAmie && Loin(B.P) < 4300) { Lache(B.Genre, B.P, 1, -1, &B); }
		B.Age = FMath::Min(1.f, B.Age + D / 480.f); B.Produit = FMath::Max(0.f, B.Produit - D); B.Repos = FMath::Max(0.f, B.Repos - D); if (!B.bAmie || B.Age < 1) { continue; } const float Am = B.Amour; B.Amour = FMath::Max(0.f, B.Amour - D);
		if (B.Produit <= 0 && (B.Genre == ESauv::Caquet || B.Genre == ESauv::Fouisson))
		{
			B.Produit = B.Genre == ESauv::Caquet ? 200 : 280; bool bMis = false; if (B.Genre == ESauv::Caquet) { for (FMobaPiece* N : Nids) { if (FVector2D::Distance(N->Centre(), FVector2D(B.P)) < 950) { FMobaPile& X = N->Cases.Num() ? N->Cases[0] : N->Cases.AddDefaulted_GetRef(); if (X.Vide() || (X.O == oeuf_ && X.N < 12)) { const int32 Nb = X.Vide() ? 1 : X.N + 1; X.O = (int16)oeuf_; X.N = (int16)Nb; M->Touche(N->T, false); bMis = true; break; } } } }
			if (!bMis && B.U.IsValid()) { FMobaPile X; X.O = (int16)(B.Genre == ESauv::Caquet ? oeuf_ : (FMath::FRand() < 0.06f ? gemme_ : champignon_)); X.N = 1; Jette(B.P, { X }); }
		}
		// Mangeoire garnie : les betes se debrouillent
		if (Am <= 0 && B.Repos <= 0) { for (FMobaPiece* A : Auges) { if (FVector2D::Distance(A->Centre(), FVector2D(B.P)) > 950) { continue; } int32 Nb = 0; for (const FMobaBete& Y : Betes) { Nb += Y.bAmie && FVector::Dist2D(Y.P, FVector(A->Centre(), 0)) < 950; } if (Nb >= 16) { continue; } FMobaPile* F = A->Cases.FindByPredicate([&](const FMobaPile& Y) { return !Y.Vide() && Y.O == GTerreBetes[B.Genre].Mange; }); if (F) { if (--F->N <= 0) { *F = FMobaPile(); } B.Amour = 60; break; } } }
		if (B.Amour > 0 && B.Repos <= 0) { for (int32 j = 0; j < i; ++j) { FMobaBete& C = Betes[j]; if (C.bAmie && C.Genre == B.Genre && C.Amour > 0 && C.Repos <= 0 && C.Age >= 1 && FVector::Dist2D(C.P, B.P) < 700) { FMobaBete N; N.Id = ProchaineBete++; N.Genre = B.Genre; N.P = (B.P + C.P) * 0.5; N.bAmie = true; N.Age = 0; N.Nom = B.Nom; Nees.Add(N); B.Amour = C.Amour = 0; B.Repos = C.Repos = 400; break; } } }
	}
	for (FMobaBete& N : Nees) { const int32 J = Betes.Add(N); if (Loin(N.P) < 4300) { Lache(N.Genre, N.P, 1, -1, &Betes[J]); MobaFlux::Impact(this, 2, N.P + FVector(0, 0, 60), FVector(0, 0, 1), FLinearColor(0.9f, 0.35f, 0.45f), 0.5f); } }
}