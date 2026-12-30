#include "MobaHero.h"
#include "MobaBeteAnim.h"
#include "MobaArena.h"
#include "MobaCompagnons.h"
#include "MobaFx.h"
#include "MobaGameMode.h"
#include "MobaWorld.h"
#include "MobaParticules.h"
#include "Components/CapsuleComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/World.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "TimerManager.h"

// =====================================================================================
//  Ce que chaque champion a d'unique : capacite passive, sorts hors du commun, relances,
//  et la facon dont l'ordinateur s'en sert. Les sorts ordinaires restent dans MobaHero.cpp.
//  0 Kaldor 1 Sylve 2 Ignara 3 Gorn 4 Vesper 5 Elwen 6 Odile 7 Nerys 8 Tobrek 9 Xhal
//  10 Lior 11 Isaure 12 Brannoc 13 Ysra 14 Ravane 15 Corvan 16 Regnault 17 Aldrun 18 Marla 19 Silas
//  20 Zaia 21 Oubok 22 Hilda 23 Itzel 24 Ossian 25 Ormond 26 Cheneval 27 Arlo 28 Phalene 29 Oriel
// =====================================================================================
namespace
{
	/** Numeros des marques, bienfaits, brulures et objets poses par les champions. */
	enum : int32
	{
		KUne = 100, KFeu = 101, KPeste = 102, KFestin = 103, KVenin = 104, KSang = 105, KEpines = 110, KEtoile = 120, KBoulon = 125, KTresor = 130, KReflet = 131, KProie = 132, KMot = 133, KPlume = 134, KSceau = 135,
		KPasse = 136, KFaucon = 140, KArgent = 141, KNuit = 142, KSouffle = 145, KSaigne = 146, KFureur = 147, KDeuil = 148, KMaree = 149, KMareeFin = 150, KGarde = 151, KRuee = 152, KDore = 153, KRefrain = 154, KTombe = 160, KLanterne = 161, KDague = 162, KAme = 163, KCollet = 164, KSonde = 165
	};
	FVector Cote(const FVector& D) { return FVector(-D.Y, D.X, 0); }
	/** Un controle seul, sans degats ni effet en chaine. */
	FMobaHit Ctrl(float Stun) { FMobaHit H; H.bAbility = H.bRune = true; H.Stun = Stun; return H; }
	FMobaHit Coup(const AMobaHero* M, int32 S) { FMobaHit H = FMobaHit::De(M->Sort(S), M->AbilityDamage(S)); H.Sort = S; return H; }
	float Part(const AMobaUnit* U) { return U->HP / FMath::Max(1.f, U->Stats.HP); }
}

// ---------------------------------------------------------------- Outils
AMobaProjectile* AMobaHero::Trait(const FVector& De, const FVector& Dir, const FMobaHit& H, const FMobaAbility& Ab, FName Mod)
{
	AMobaProjectile* P = GetWorld()->SpawnActor<AMobaProjectile>(De + Dir * 45 + FVector(0, 0, 10), Dir.Rotation()); if (P) { P->InitLine(this, Dir, H, Ab, Mod); } return P;
}
AMobaProjectile* AMobaHero::Fleche(const FVector& De, AMobaUnit* T, const FMobaHit& H, float V, FName Mod, float Taille)
{
	if (!T) { return nullptr; } AMobaProjectile* P = GetWorld()->SpawnActor<AMobaProjectile>(De, FRotator::ZeroRotator); if (P) { P->InitHoming(this, T, H, V, Mod.IsNone() ? FName(TEXT("SM_Bolt")) : Mod, Def().Accent, Taille); } return P;
}
/** Ennemis sur une bande de terrain. */
TArray<AMobaUnit*> AMobaHero::Bande(const FVector& De, const FVector& Dir, float Long, float Demi) const
{
	TArray<AMobaUnit*> L; const FVector N = Cote(Dir);
	for (AMobaUnit* U : GM()->EnemiesInRadius(Team, De + Dir * Long * 0.5f, Long * 0.5f + Demi)) { const FVector V = U->GetActorLocation() - De; const float X = FVector::DotProduct(V, Dir), Y = FMath::Abs(FVector::DotProduct(V, N)), R = U->Radius(); if (!U->IsStructure() && X > -R && X < Long + R && Y < Demi + R) { L.Add(U); } }
	return L;
}
TArray<AMobaUnit*> AMobaHero::Eventail(const FVector& Dir, float Long, float Angle) const
{
	TArray<AMobaUnit*> L; const float K = FMath::Cos(FMath::DegreesToRadians(Angle * 0.5f));
	for (AMobaUnit* U : GM()->EnemiesInRadius(Team, GetActorLocation(), Long)) { if (!U->IsStructure() && (FVector::DotProduct((U->GetActorLocation() - GetActorLocation()).GetSafeNormal2D(), Dir) > K || EdgeDist(U) < 10)) { L.Add(U); } } return L;
}
/** Ennemi visible le plus proche d'un point ; les champions passent d'abord. */
AMobaUnit* AMobaHero::Proche(const FVector& P, float R, bool bHeros, const TArray<AMobaUnit*>* Sauf) const
{
	AMobaUnit* B = nullptr; float BD = 1e9f;
	for (AMobaUnit* U : GM()->EnemiesInRadius(Team, P, R)) { if (U->IsStructure() || (bHeros && !U->IsHero()) || !U->CanBeTargetedBy(this) || (Sauf && Sauf->Contains(U))) { continue; } const float D = FVector::Dist2D(U->GetActorLocation(), P) - (U->IsHero() ? 5000 : 0); if (D < BD) { BD = D; B = U; } }
	return B;
}
void AMobaHero::PlusTard(float T, TFunction<void(AMobaHero*)> Fn)
{
	TWeakObjectPtr<AMobaHero> M(this); FTimerHandle Th;
	GetWorldTimerManager().SetTimer(Th, FTimerDelegate::CreateLambda([M, Fn]() { AMobaHero* H = M.Get(); const AMobaGameMode* G = H ? H->GM() : nullptr; if (G && G->IsPlaying()) { Fn(H); } }), FMath::Max(0.01f, T), false);
}
/** Saute d'un ennemi a l'autre, une fois chacun. */
void AMobaHero::Rebond(AMobaUnit* De, const FMobaHit& H, int32 N, float R, FName Mod, TSharedPtr<TSet<uint32>> Vus)
{
	if (!De || N <= 0) { return; } if (!Vus) { Vus = MakeShared<TSet<uint32>>(); } Vus->Add(De->GetUniqueID());
	AMobaUnit* B = nullptr; float BD = 1e9f; for (AMobaUnit* U : GM()->EnemiesInRadius(Team, De->GetActorLocation(), R)) { if (U->IsStructure() || Vus->Contains(U->GetUniqueID()) || !U->CanBeTargetedBy(this)) { continue; } const float D = FVector::Dist2D(U->GetActorLocation(), De->GetActorLocation()) - (U->IsHero() ? 300 : 0); if (D < BD) { BD = D; B = U; } }
	if (!B) { return; } TWeakObjectPtr<AMobaHero> M(this);
	if (AMobaProjectile* P = Fleche(De->GetActorLocation() + FVector(0, 0, 25), B, H, 1500, Mod, 0.9f)) { P->Touche = [M, H, N, R, Mod, Vus](AMobaProjectile*, AMobaUnit* U) { if (M.IsValid()) { M->Rebond(U, H, N - 1, R, Mod, Vus); } }; }
}
void AMobaHero::Fonce(const FVector& Where, float Dist, float V, const FMobaAbility& Ab, TFunction<void(AMobaHero*)> Fin)
{
	const FVector Off(Where.X - GetActorLocation().X, Where.Y - GetActorLocation().Y, 0); FVector P; if (!Moba::ProjectToNav(this, Ground() + Off.GetClampedToMaxSize(Dist), P, 500)) { P = Ground(); }
	TWeakObjectPtr<AMobaHero> M(this); DashTo(P, V, [M, Fin]() { AMobaHero* H = M.Get(); if (H && !H->bDead && H->GM() && Fin) { Fin(H); } });
	ElanRuneT = 4; MobaFlux::Depart(this, Ab.Style, GetActorLocation(), -Off.GetSafeNormal2D(), Ab.Color); ElanStyle = Ab.Style; ElanC = Ab.Color; ElanT = 0; Moba::Sound(this, TEXT("S_Dash"), GetActorLocation(), 0.6f);
}
/** Le sort n'a servi a rien : mana et recharge rendues. */
void AMobaHero::Rembourse(int32 S, const TCHAR* Pourquoi)
{
	bRendu = true; Mana = FMath::Min(Stats.Mana, Mana + Paye); Cooldown[S] = 0.35f; if (Sort(S).Charges > 0) { ++Reserve[S]; }
	if (FMobaPour Pr(this); bPlayer) { GM()->AddFloatingText(this, Pourquoi, FLinearColor(0.78f, 0.78f, 0.74f), 0.9f); }
}
void AMobaHero::Enleve(int32 K) { for (int32 i = Posees.Num() - 1; i >= 0; --i) { AMobaZone* Z = Posees[i].Get(); if (!Z) { Posees.RemoveAt(i); } else if (Z->Code == K) { Z->Fin = nullptr; Z->Finit(); Z->Code = 0; Posees.RemoveAt(i); } } }
int32 AMobaHero::Compte(int32 K) const { int32 N = 0; for (const TWeakObjectPtr<AMobaZone>& Z : Posees) { N += Z.IsValid() && Z->Code == K && Z->Reste > 0; } return N; }

AMobaZone* AMobaHero::Etoile(const FVector& P, float Duree, float Delai)
{
	Posees.RemoveAll([](const TWeakObjectPtr<AMobaZone>& Z) { return !Z.IsValid() || Z->Reste <= 0; });
	if (Compte(KEtoile) >= 7) { for (const TWeakObjectPtr<AMobaZone>& Z : Posees) { if (Z->Code == KEtoile) { Z->Finit(); break; } } }
	AMobaZone* Z = AMobaZone::Pose(this, P, 45, Duree + Delai, Def().Accent, TEXT("SM_P_Etoile")); if (!Z) { return nullptr; }
	Z->Code = KEtoile; Z->Hauteur = 34; Z->Tourne = 70; Z->Modele->SetVisibility(Delai <= 0); const int32 St = Style();
	Z->Avance = [Delai, St, T = 0.f](AMobaZone* X, float Dt) mutable { if (X->Age < Delai) { return; } X->Modele->SetVisibility(true); if ((T -= Dt) <= 0) { T = 0.16f; MobaFlux::Sillage(X, St, X->GetActorLocation() + FVector(0, 0, X->Hauteur + 14), FVector(0, 0, 1), X->Couleur, 0.7f); } };
	Posees.Add(Z); return Z;
}
void AMobaHero::Maree(AMobaUnit* T)
{
	if (!T || !T->IsHero() || T->bDead || T->Marque(this, KMareeFin) > 0) { return; }
	MobaFlux::Impact(this, Style(), T->GetActorLocation() + FVector(0, 0, 60), FVector(0, 0, 1), Def().Accent, 0.6f);
	if (T->Marquer(this, KMaree, 5, 1, 4) >= 4) { T->Demarquer(this, KMaree); T->Marquer(this, KMareeFin, 8); T->TakeHit(this, Ctrl(1.4f)); FrappePlus(T, Par(30, 190), true); MobaFlux::Onde(this, Style(), T->GetActorLocation(), 130, Def().Accent, true); }
}
void AMobaHero::Saigne(AMobaUnit* T)
{
	if (!T || T->bDead || T->IsStructure()) { return; } const float N = PT[0] > 0 ? T->Marquer(this, KSaigne, 5, 5, 5) : T->Marquer(this, KSaigne, 5, 1, 5);
	T->BruleId(this, KSang, (13 + Level + 0.25f * Bonus.AD) * N, 5, false, false);
	if (N >= 5 && T->IsHero() && PT[0] <= 0) { PT[0] = 6; FMobaStats B; B.AD = Par(25, 150); Donne(KFureur, B, 6); MobaFlux::Onde(this, Style(), GetActorLocation(), 170, Def().Accent, true); if (FMobaPour Pr(this); bPlayer) { GM()->AddFloatingText(this, TEXT("Fureur !"), Def().Accent, 1.3f); } }
}
void AMobaHero::Tombe(const FVector& P)
{
	if (Compte(KTombe) >= 6) { return; } if (AMobaZone* Z = AMobaZone::Pose(this, P, 40, 60, Def().Accent, TEXT("SM_P_Tombe"), 1, FMath::FRandRange(-25.f, 25.f))) { Z->Code = KTombe; Posees.Add(Z); MobaFlux::Pas(this, P, 1.2f); }
}
/** Une dague tombe au sol ; Arlo la ramasse en passant et tranche autour de lui. */
void AMobaHero::Dague(const FVector& P, float Delai)
{
	AMobaZone* Z = AMobaZone::Pose(this, P, 45, 5 + Delai, Def().Accent, TEXT("SM_P_DagueSol"), 1, FMath::FRandRange(0.f, 360.f)); if (!Z) { return; } Z->Code = KDague; Z->Modele->SetVisibility(false); Posees.Add(Z); TWeakObjectPtr<AMobaHero> M(this);
	Z->Avance = [M, Delai, bLa = false](AMobaZone* X, float) mutable
	{
		AMobaHero* H = M.Get(); if (!H || X->Age < Delai || X->Reste <= 0) { return; }
		if (!bLa) { bLa = true; X->Modele->SetVisibility(true); MobaFlux::Impact(X, X->Style, X->GetActorLocation() + FVector(0, 0, 15), FVector(0, 0, 1), X->Couleur, 0.7f); }
		if (H->bDead || FVector::Dist2D(H->GetActorLocation(), X->GetActorLocation()) > 150) { return; }
		FMobaHit C; C.Damage = H->Par(68, 240) + 0.6f * H->Bonus.AD + 0.65f * H->Stats.AP; C.bMagic = C.bAbility = C.bZone = true; C.Sort = 0;
		for (AMobaUnit* U : H->GM()->EnemiesInRadius(H->Team, H->GetActorLocation(), 340)) { if (!U->IsStructure()) { U->TakeHit(H, C); } }
		MobaFlux::Onde(H, H->Style(), H->GetActorLocation(), 340, H->Def().Accent, true); Moba::Sound(H, TEXT("S_Slash"), H->GetActorLocation(), 0.7f); H->Cooldown[2] *= 0.3f; X->Finit(); X->Code = 0;
	};
}
void AMobaHero::Peste(AMobaUnit* T)
{
	if (!T || T->bDead) { return; } T->Marquer(this, KPeste, 4, 1, 1); T->BruleId(this, KPeste, AbilityDamage(2), 4, false); MobaFlux::Impact(this, Style(), T->GetActorLocation() + FVector(0, 0, 40), FVector(0, 0, 1), Def().Accent, 1.1f);
}
AMobaPet* AMobaHero::Faucon()
{
	AMobaPet* F = Premier(EPet::Faucon); if (!F) { F = AMobaPet::Invoque(this, EPet::Faucon, GetActorLocation(), -1); if (F) { F->Porteur = this; } } return F;
}
/** La hache du Nord : bondit, tranche, et peut recommencer si la cible tombe. */
void AMobaHero::VerdictNord(AMobaUnit* T, const FMobaHit& H, const FMobaAbility& Ab)
{
	FMobaHit C = H; C.bTrue = true; C.Damage *= 1 + 0.2f * T->Marque(this, KSaigne); TWeakObjectPtr<AMobaUnit> V(T); FaceTo(T->GetActorLocation(), 0); PlayAttackAnim(0.5f);
	const FVector Dir = (T->GetActorLocation() - GetActorLocation()).GetSafeNormal2D();
	Fonce(T->GetActorLocation() - Dir * (T->Radius() + Radius() + 20), 600, 1700, Ab, [V, C, Ab](AMobaHero* M)
	{
		AMobaUnit* U = V.Get(); if (!U || U->bDead) { return; } const bool bH = U->IsHero(); M->Saigne(U); U->TakeHit(M, C); MobaFlux::Onde(M, Ab.Style, U->GetActorLocation(), 170, Ab.Color, true); Moba::Sound(M, TEXT("S_Boom"), U->GetActorLocation(), 0.7f); M->GM()->ShakeCamera(U->GetActorLocation(), 0.7f);
		if (U->bDead && bH) { M->Ouvre(3, 1, 20); if (FMobaPour Pr(M); M->bPlayer) { M->GM()->AddFloatingText(M, TEXT("Encore !"), Ab.Color, 1.3f); } } else { M->PhaseT[3] = 0; }
	});
}
/** Petits tirs qui cherchent leur cible : des champions differents d'abord. */
void AMobaHero::Lucioles(const FVector& P, const FMobaHit& H, const FMobaAbility& Ab, int32 N, float R)
{
	TArray<AMobaUnit*> Pris; AMobaUnit* Un = nullptr;
	for (int32 i = 0; i < N; ++i)
	{
		AMobaUnit* T = Proche(P, R, false, &Pris); const bool bBis = !T; if (T) { Pris.Add(T); if (!Un) { Un = T; } } else { T = Un; } if (!T) { return; }
		FMobaHit C = H; if (bBis) { C.Damage *= 0.35f; } Fleche(P + FVector(0, 0, 40).RotateAngleAxis(i * 120.f, GetActorForwardVector()), T, C, Ab.Speed * (0.8f + 0.15f * i), NAME_None, 0.8f);
	}
}

// =====================================================================================
//  Capacites passives
// =====================================================================================
float AMobaHero::PassifMS() const
{
	switch (HeroIdx)
	{
	case 8: return PN[1] > 0 ? 0.20f : 0;
	case 13: return (PT[0] > 0 ? 0.15f : 0) + (PN[2] > 0 ? 0.15f : 0);
	case 18: return PT[0] > 0 ? 0.12f + 0.75f * PT[0] / 6 : 0;
	case 19: return PN[3];
	default: return MS60();
	}
}
float AMobaHero::PassifAS() const
{
	switch (HeroIdx)
	{
	case 10: return PT[0] > 0 ? 0.1f * PN[0] : 0;
	case 16: return Rank[1] > 0 && PN[4] > 0 ? 0.15f + 0.05f * Rank[1] : 0;
	case 18: return (PT[0] > 0 ? 0.25f : 0) + (!Allume[0] && PT[1] > 0 && Rank[0] > 0 ? PN[0] * (0.10f + 0.07f * (Rank[0] - 1)) : 0);
	case 21: return PT[1] > 0 ? 0.40f + 0.05f * Rank[0] : 0;
	case 23: return PT[2] > 0 ? 0.40f : 0;
	default: return AS60();
	}
}
void AMobaHero::PassifStats(FMobaStats& S) const
{
	switch (HeroIdx)
	{
	case 12: S.Armor += PN[0]; S.AP += PN[0]; break;
	case 22: if (Rank[2] > 0) { S.PenArm = 1 - (1 - S.PenArm) * (0.85f - 0.05f * (Rank[2] - 1)); } break;
	default: Stats60(S); break;
	}
}
/** Dernier mot, une fois les objets comptes. */
void AMobaHero::PassifFin(FMobaStats& S) const
{
	if (HeroIdx == 7 && PN[0] >= 120) { S.AP *= 1.15f; }
	if (HeroIdx == 15) { const float X = S.Crit * 2; S.Crit = FMath::Min(1.f, X); S.AD += FMath::Max(0.f, X - 1) * 50; }
	if (HeroIdx >= 30) { Fin60(S); }
}
float AMobaHero::PassifFacteur(const AMobaUnit* T, const FMobaHit& H) const
{
	switch (HeroIdx)
	{
	case 8: return H.Sort == 1 && T->Marque(this, KBoulon) > 0 ? (T->IsHero() ? 0.4f : 0.3f) : 1;
	case 9: return H.Sort == 0 && T->Marque(this, KUne) > 0 ? 0 : 1;
	case 14: return H.Sort == 0 && T->Marque(this, KPlume) > 0 ? 0.5f : 1;
	case 26: return H.Sort == 3 && T->Marque(this, KRuee) > 0 ? 0 : 1;      // cinq tirs qui se recouvrent : un seul blesse
	case 28: return !H.bRune && T->Marque(this, KDore) > 0 ? 1.15f : 1;
	default: return Facteur60(T, H);
	}
}
float AMobaHero::PassifReduit(float Dmg, const AMobaUnit* Src, const FMobaHit& H)
{
	switch (HeroIdx)
	{
	case 9:                                                          // Mue
		if (Src && Src->IsHero() && PT[0] <= 0 && PT[1] <= 0) { PT[1] = 0.3f; PT[0] = Par(26, 9); MobaFlux::Onde(this, Style(), GetActorLocation(), 120, Def().Accent, true); }
		if (PT[1] > 0) { InarretT = FMath::Max(InarretT, PT[1]); return Dmg * 0.1f; } break;
	case 15:                                                         // Panache
		if (Src && PN[0] >= 100 && (Src->IsHero() || Src->Kind == EMobaKind::Monster)) { PN[0] = 0; AddShield(Par(110, 480), 1.2f); MobaFlux::Onde(this, Style(), GetActorLocation(), 110, Def().Accent); } break;
	case 23: if (PT[3] > 0 && Src && FVector::Dist2D(Src->GetActorLocation(), GetActorLocation()) > 420) { return 0; } break;
	case 25: if (PT[2] > 0 && Src && FVector::DotProduct((Src->GetActorLocation() - GetActorLocation()).GetSafeNormal2D(), Lieux[0]) > 0.25f) { return Dmg * (0.65f - 0.05f * FMath::Max(1, Rank[2])); } break;
	default: return Reduit60(Dmg, const_cast<AMobaUnit*>(Src), H);
	}
	return Dmg;
}

void AMobaHero::PassifPrepare(AMobaUnit* T, FMobaHit& H)
{
	const bool bH = T->IsHero(), bVif = !T->IsStructure() && T->Kind != EMobaKind::Ward; const float AP = Stats.AP;
	switch (HeroIdx)
	{
	case 1: if (bH && PT[0] <= 0) { PT[0] = 12; H.Damage += Par(18, 110) + 0.15f * Stats.AD; T->VuT = 3; GainGold(8, true); } break;
	case 4: if (bH && PT[0] <= 0) { H.Damage += Par(15, 120) + 0.4f * Bonus.AD; H.SlowPct = 0.35f; H.SlowDur = 0.9f; MobaFlux::Entaille(this, T->GetActorLocation() + FVector(0, 0, 40), GetActorForwardVector(), Def().Accent, 1.6f); } if (bH) { PT[0] = 5; } break;
	case 11: if (bVif && T->Marque(this, KReflet) > 0) { T->Demarquer(this, KReflet); TWeakObjectPtr<AMobaHero> M(this); H.Suite = [M](AMobaUnit* U) { if (AMobaHero* X = M.Get()) { X->FrappePlus(U, X->Par(20, 190) + 0.2f * X->Stats.AP, true); MobaFlux::Impact(X, X->Style(), U->GetActorLocation() + FVector(0, 0, 30), FVector(0, 0, 1), X->Def().Accent, 1.2f); } }; } break;
	case 13: if (Forme && PN[0] > 0 && PT[1] > 0 && bVif) { PN[0] = 0; const bool bP = T->Marque(this, KProie) > 0; H.bMagic = true; H.Damage = AbilityDamage(0) * (1 + 1.25f * (1 - Part(T))) * (bP ? 1.4f : 1.f); MobaFlux::Entaille(this, T->GetActorLocation() + FVector(0, 0, 30), GetActorForwardVector(), Def().Accent, 1.5f); } break;
	case 14: if (bVif && Part(T) < 0.5f && T->Marque(this, KMot) <= 0) { T->Marquer(this, KMot, 10); FrappePlus(T, FMath::Min(T->Stats.HP * Par(0.06f, 0.10f), bH ? 9999.f : 300.f), true); MobaFlux::Entaille(this, T->GetActorLocation() + FVector(0, 0, 40), GetActorForwardVector(), Def().Accent, 1.5f); } break;
	case 16:                                                         // les pions frappent a sa place
	{
		PN[3] = 0; if (!bVif) { break; } FMobaHit L; L.Damage = Par(58, 160) + 14 * Rank[1] + 0.6f * AP; L.bMagic = L.bAbility = true; L.Sort = 1; TSet<AMobaUnit*> Deja; int32 N = 0;
		for (const TWeakObjectPtr<AMobaPet>& P : TArray<TWeakObjectPtr<AMobaPet>>(Compagnons))
		{
			if (!P.IsValid() || P->bDead || P->Type != EPet::Pion || P->bVole || P->EdgeDist(T) > P->Stats.Range || FVector::Dist2D(P->GetActorLocation(), GetActorLocation()) > 1000) { continue; } ++N; P->Frappe(T);
			const FVector D = (T->GetActorLocation() - P->GetActorLocation()).GetSafeNormal2D(); for (AMobaUnit* U : Bande(P->GetActorLocation(), D, 400, 45)) { FMobaHit X = L; if (Deja.Contains(U)) { X.Damage *= 0.25f; } Deja.Add(U); U->TakeHit(this, X); }
		}
		if (N) { PN[3] = 1; H.bAttaque = false; H.Damage = 0; } break;
	}
	case 17: { if (!bVif) { break; } PN[0] = PU[1] == T ? FMath::Min(PN[0] + 1, 6.f) : 0; PU[1] = T; FrappePlus(T, Par(8, 50) + 0.15f * AP + PN[0] * Par(3, 9), true); break; }
	case 18:
		if (Allume[0])
		{
			if (Mana < 20) { Allume[0] = false; break; } Mana -= 20; H.Damage *= 1.1f; const float D = H.Damage; TWeakObjectPtr<AMobaHero> M(this); TWeakObjectPtr<AMobaUnit> V(T);
			H.Suite = [M, D](AMobaUnit* U) { AMobaHero* X = M.Get(); if (!X) { return; } for (AMobaUnit* W : X->GM()->EnemiesInRadius(X->Team, U->GetActorLocation(), 190)) { if (W != U && !W->IsStructure()) { X->FrappePlus(W, D, false); } } MobaFlux::Onde(X, X->Style(), U->GetActorLocation(), 190, X->Def().Accent); };
		}
		else if (Rank[0] > 0) { PN[0] = PT[1] > 0 ? FMath::Min(3.f, PN[0] + 1) : 1; PT[1] = 2.5f; }
		break;
	case 19: if (PN[0] > 0 && PT[0] > 0) { PN[0] = 0; H.Damage += (0.7f + 0.06f * Rank[0]) * Stats.AD; MobaFlux::Depart(this, Style(), MuzzleLocation(), GetActorForwardVector(), Def().Accent); } break;
	case 21:
		if (PT[2] > 0 && bVif)
		{
			TWeakObjectPtr<AMobaHero> M(this); const FVector De = GetActorLocation(), Dir = (T->GetActorLocation() - De).GetSafeNormal2D(); const float D = H.Damage * 0.7f, L = Portee(T) + 350;
			H.Suite = [M, De, Dir, D, L](AMobaUnit* U) { AMobaHero* X = M.Get(); if (!X) { return; } for (AMobaUnit* W : X->Bande(De, Dir, L, 60)) { if (W != U) { X->FrappePlus(W, D, false); W->Marquer(X, KVenin, 6, 1, 6); } } MobaFlux::Impact(X, X->Style(), De + Dir * L * 0.9f, Dir, X->Def().Accent, 0.9f); };
		}
		break;
	case 22: if (PN[0] > 0 && PT[1] > 0) { PN[0] = 0; H.Damage += AbilityDamage(1); if (bVif) { H.SlowPct = 0.85f; H.SlowDur = 1.1f; } TWeakObjectPtr<AMobaHero> M(this); H.Suite = [M](AMobaUnit* U) { if (M.IsValid() && U->HP <= 0) { M->Mana += M->Sort(1).Mana; M->Cooldown[1] *= 0.5f; } }; MobaFlux::Entaille(this, T->GetActorLocation(), GetActorForwardVector(), Def().Accent, 1.7f); } break;
	case 23:
		if (++PN[0] >= 3) { PN[0] = 0; H.Damage *= 1.25f; Heal(Par(8, 60) + 0.45f * AP + 0.02f * Stats.HP); MobaFlux::Impact(this, Style(), GetActorLocation() + FVector(0, 0, 60), FVector(0, 0, 1), FLinearColor(0.4f, 1, 0.55f), 0.8f); }
		if (PN[1] > 0 && PT[1] > 0) { H.Damage += AbilityDamage(0); for (int32 i = 1; i < 4; ++i) { Cooldown[i] = FMath::Max(0.f, Cooldown[i] - 1); } if (--PN[1] <= 0 && bVif) { H.CC[ECC::Air] = 0.75f; } } break;
	case 24:
		if (PN[1] > 0 && PT[1] > 0) { PN[1] = 0; H.Damage += AbilityDamage(0); Heal(12 * Rank[0] + 0.05f * (Stats.HP - HP) + 8); TWeakObjectPtr<AMobaHero> M(this); H.Suite = [M, bVif](AMobaUnit* U) { if (M.IsValid() && bVif && U->HP <= 0) { M->Tombe(U->Ground()); } }; MobaFlux::Impact(this, Style(), T->GetActorLocation(), GetActorForwardVector(), Def().Accent, 1.4f); } break;
	case 26: if (PT[0] <= 0) { PT[0] = Par(28, 18); Heal(Par(15, 80) + Par(0.045f, 0.11f) * Stats.HP); MobaFlux::Impact(this, Style(), GetActorLocation() + FVector(0, 0, 60), FVector(0, 0, 1), FLinearColor(0.7f, 1, 0.3f), 1.2f); } break;
	case 29:
		if (PN[0] >= 3 && bVif) { PN[0] = 0; H.Damage += Par(20, 200) * (PN[1] == 0 ? 1.4f : 1.f) + 0.25f * AP; if (PN[1] == 1) { T->Faible = 0.25f; T->FaibleT = 3; } else if (PN[1] == 2) { H.SlowPct = 0.5f; H.SlowDur = 2; } MobaFlux::Onde(this, Style(), T->GetActorLocation(), 120, Def().Accent, true); } break;
	default: if (HeroIdx >= 30) { Prepare60(T, H); } break;
	}
}

void AMobaHero::PassifCoup(AMobaUnit* T, float Total, const FMobaHit& H)
{
	if (T->IsStructure()) { return; } const bool bH = T->IsHero(), bSort = H.bAbility && H.Sort >= 0;
	if (H.bAttaque && bH && !H.bFamilier) { for (AMobaHero* X : GM()->Heroes) { if (X && X != this && X->HeroIdx == 25 && X->Team == Team && T->Marque(X, KMaree) > 0) { X->Maree(T); } } }        // les allies d'Ormond continuent le compte
	switch (HeroIdx)
	{
	case 2:
		if (bSort) { T->BruleId(this, KFeu, Par(18, 70) + 0.15f * Stats.AP, 3, false); if (T->Marquer(this, KFeu, 4, 1, 3) >= 3) { T->Demarquer(this, KFeu); for (AMobaUnit* U : GM()->EnemiesInRadius(Team, T->GetActorLocation(), 260)) { FrappePlus(U, Par(35, 170) + 0.25f * Stats.AP, true); } MobaFlux::Onde(this, Style(), T->GetActorLocation(), 260, Def().Accent, true); } } break;
	case 4: if (bH) { PT[0] = 5; } break;
	case 5:
		if (bSort && PT[0] <= 0) { AMobaHero* B = nullptr; for (AMobaHero* X : GM()->Heroes) { if (X && !X->bDead && X->Team == Team && FVector::Dist2D(X->GetActorLocation(), GetActorLocation()) < 900 && Part(X) < 0.98f && (!B || Part(X) < Part(B))) { B = X; } } if (B) { PT[0] = 1; Soigne(B, Par(10, 45) + 0.08f * Stats.AP); MobaFlux::Impact(this, Style(), B->GetActorLocation() + FVector(0, 0, 60), FVector(0, 0, 1), Def().Accent, 0.7f); } } break;
	case 7:
		if (bSort && bH && T->Marque(this, KUne) <= 0) { T->Marquer(this, KUne, 0.5f); PN[0] += Level >= 11 ? 3 : (Level >= 6 ? 2 : 1); }
		if (H.Sort == 3 && bH && PN[0] >= 100 && T->HP > 0 && Part(T) < 0.15f) { FrappePlus(T, T->HP + T->Shield + 10, true, true); } break;
	case 8: if (H.Sort == 1) { T->Marquer(this, KBoulon, 0.7f); } break;
	case 9: if (H.Sort == 0) { T->Marquer(this, KUne, 0.7f); } if ((H.Sort == 0 || H.Sort == 3) && T->Marque(this, KPeste) > 0) { Peste(T); } break;
	case 10:
		if (bSort) { PN[0] = PT[0] > 0 ? FMath::Min(5.f, PN[0] + 1) : 1; PT[0] = 6; }
		if (H.Sort != 1 && T->Marque(this, KTresor) > 0) { T->Demarquer(this, KTresor); FrappePlus(T, AbilityDamage(1), true); Mana = FMath::Min(Stats.Mana, Mana + 60); MobaFlux::Onde(this, Style(), T->GetActorLocation(), 130, FLinearColor(1, 0.8f, 0.25f), true); } break;
	case 11:
		if (bSort) { if (H.Sort == 3 && T->Marque(this, KReflet) > 0) { FrappePlus(T, Par(20, 190) + 0.2f * Stats.AP, true); } T->Marquer(this, KReflet, 6, 1, 1); } break;
	case 14: if (H.Sort == 0) { T->Marquer(this, KPlume, 0.6f); } if (PU[0] == T && PT[2] > 0) { PN[2] += Total; } break;
	case 18: break;
	case 19:
		if (H.bAttaque && Rank[1] > 0) { const float N = T->Marquer(this, KArgent, 3.5f, 1, 3); if (N >= 3) { T->Demarquer(this, KArgent); const float D = FMath::Max(35 + 15.f * Rank[1], T->Stats.HP * (0.05f + 0.01f * Rank[1])); FrappePlus(T, bH ? D : FMath::Min(D, 200.f), false, true); MobaFlux::Impact(this, Style(), T->GetActorLocation() + FVector(0, 0, 30), FVector(0, 0, 1), FLinearColor(1, 1, 1), 1.2f); Moba::Sound(this, TEXT("C19_1"), T->GetActorLocation(), 0.5f); } } break;
	case 20:
		if (bH) { Accelere(0.15f, 1.5f); }
		if (H.bAttaque && !H.bFamilier && PT[1] > 0) { FMobaHit C; C.Damage = Total * 0.25f + Stats.AD * (0.2f + 0.05f * Rank[1]); C.bAbility = C.bRune = true; Rebond(T, C, 5, 480, TEXT("SM_P_Disque"), nullptr); } break;
	case 21: if (H.bAttaque && !H.bFamilier) { const float N = T->Marquer(this, KVenin, 6, 1, 6); T->BruleId(this, KVenin, (Par(1, 5) + 0.03f * Stats.AP) * N * 6, 6, true); } break;
	case 22: if ((H.bAttaque && !H.bFamilier)) { Saigne(T); } break;
	case 23: if (bH) { PU[0] = T; } break;
	case 25: if ((H.bAttaque && !H.bFamilier) || H.Sort == 0) { Maree(T); } break;
	case 26: if (H.Sort == 3) { T->Marquer(this, KRuee, 4, 1, 1); } break;
	case 28: if (bSort && ++PN[0] >= 9) { PN[0] = 0; Heal(Par(35, 95) + 0.2f * Stats.AP); MobaFlux::Impact(this, Style(), GetActorLocation() + FVector(0, 0, 70), FVector(0, 0, 1), Def().Accent, 1.f); } break;
	default: if (HeroIdx >= 30) { Coup60(T, Total, H); } break;
	}
}

void AMobaHero::PassifRecu(AMobaUnit* Src, float Total, const FMobaHit& H)
{
	// De a coudre d'Odile : qui frappe son protege se pique.
	if (Src && Src->Team != Team && Shield > 0) { for (AMobaHero* X : GM()->Heroes) { if (X && X->HeroIdx == 6 && X->Team == Team && Marque(X, KEpines) > 0) { X->FrappePlus(Src, 14 + 10 * X->Rank[2] + 0.2f * X->Stats.AP, true); } } }
	switch (HeroIdx)
	{
	case 3: PT[0] = 10; break;
	case 9: if (Src && Src->IsHero()) { PT[0] = FMath::Max(PT[0], Par(26, 9)); } break;
	case 26: if (H.bAbility && Src && Src->IsHero()) { PT[0] = FMath::Max(0.f, PT[0] - 4); } break;
	default: if (HeroIdx >= 30) { Recu60(Src, Total, H); } break;
	}
}
void AMobaHero::PassifAttaque(AMobaUnit* T)
{
	if (HeroIdx == 21 && StealthT > 0) { StealthT = 0; } if (HeroIdx >= 30) { Attaque60(T); }
}
void AMobaHero::PassifSort(int32 S)
{
	switch (HeroIdx)
	{
	case 6: if (PN[0] >= 4 && S != 2) { PN[0] = 0; PN[1] = 1; } else { PN[0] = FMath::Min(4.f, PN[0] + 1); } break;
	case 7: if (S == 0 && PN[0] >= 40) { Cooldown[0] *= 0.65f; } break;
	case 9: if (S != 1) { PN[2] = FMath::Min(2.f, PN[2] + 1); } break;
	case 15: if (S == 0) { Cooldown[0] = FMath::Max(1.33f, 4.f / FMath::Max(1.f, AttackSpeed() / FMath::Max(0.1f, Nu.AS))); } break;
	case 26: PT[0] = FMath::Max(0.f, PT[0] - 4); break;
	case 29: PN[0] = FMath::Min(3.f, PN[0] + 1); PN[1] = FMath::Min(S, 2); break;
	default: if (HeroIdx >= 30) { Apres60(S); } break;
	}
}
void AMobaHero::PassifElimination(AMobaHero* V, bool bTue)
{
	switch (HeroIdx)
	{
	case 9: PassifMortProche(V); break;
	case 18: PT[0] = 6; break;
	case 24: if (Combien(EPet::Revenant) < 6) { Tombe(V->Ground()); } break;
	case 27: for (float& X : Cooldown) { X = FMath::Max(0.f, X - 15); } break;
	case 28: Heal(Par(75, 165) + 0.25f * Stats.AP); if (Rank[3] > 0 && PhaseT[3] > 0) { PN[1] = FMath::Min(3.f, PN[1] + 1); PhaseT[3] = FMath::Max(PhaseT[3], 10.f); } break;
	default: if (HeroIdx >= 30) { Elimination60(V, bTue); } break;
	}
}
void AMobaHero::PassifAcheve(AMobaUnit* V)
{
	if (HeroIdx == 18 && V->IsStructure()) { PT[0] = 6; } if (HeroIdx >= 30) { Acheve60(V); }
}
void AMobaHero::PassifMortProche(AMobaUnit* V)
{
	const FVector P = V->GetActorLocation(); const float D = FVector::Dist2D(P, GetActorLocation()); const AMobaMinion* Sb = Cast<AMobaMinion>(V); const bool bGros = V->Kind != EMobaKind::Minion || (Sb && (Sb->Type == EMobaMinionType::Siege || Sb->Type == EMobaMinionType::Super));
	switch (HeroIdx)
	{
	case 9:                                                          // la peste saute sur la voisine
		if (V->Marque(this, KPeste) > 0) { V->Demarquer(this, KPeste); Mana = FMath::Min(Stats.Mana, Mana + 0.03f * Stats.Mana); TArray<AMobaUnit*> Sauf = { V }; if (AMobaUnit* T = Proche(P, 520, false, &Sauf)) { MobaFlux::Foudre(this, P + FVector(0, 0, 40), T->GetActorLocation() + FVector(0, 0, 40), Def().Accent); Peste(T); } } break;
	case 12:
		if (V->Kind != EMobaKind::Pet && D < 1300 && (bGros || FMath::FRand() < 0.34f))
		{
			if (AMobaZone* Z = AMobaZone::Pose(this, P, 45, 9, Def().Accent))
			{
				TWeakObjectPtr<AMobaHero> M(this);
				Z->Avance = [M, T = 0.f](AMobaZone* X, float Dt) mutable { AMobaHero* H = M.Get(); if (!H || X->Reste <= 0) { return; } if ((T -= Dt) <= 0) { T = 0.13f; MobaFlux::Sillage(X, X->Style, X->GetActorLocation() + FVector(0, 0, 55 + 10 * FMath::Sin(X->Age * 3)), FVector(0, 0, 1), X->Couleur, 0.9f); } if (!H->bDead && FVector::Dist2D(H->GetActorLocation(), X->GetActorLocation()) < 190) { ++H->PN[0]; H->DemandeStats(); MobaFlux::Impact(H, X->Style, H->GetActorLocation() + FVector(0, 0, 60), FVector(0, 0, 1), X->Couleur, 0.7f); X->Finit(); } };
			}
		}
		break;
	case 24: if (V->Kind != EMobaKind::Pet && D < 1000 && (bGros || ++PN[0] >= 3)) { if (!bGros) { PN[0] = 0; } Tombe(V->Ground()); } break;
	default: if (HeroIdx >= 30) { MortProche60(V); } break;
	}
}

void AMobaHero::PassifMort()
{
	GetMesh()->SetVisibility(true, true); CanalT = 0;
	// Les effets s'arretent, les recharges continuent : seul PT[0] en est une, et seulement chez ces champions.
	{
		static const TSet<int32> Recharge = { 1, 3, 4, 5, 9, 16, 26, 32, 37, 41, 46, 54, 58, 68, 72, 73, 75, 77, 81, 83, 86 }; for (int32 i = Recharge.Contains(HeroIdx) ? 1 : 0; i < 8; ++i) { PT[i] = 0; }
		static const TSet<int32> Avec0 = { 10, 43, 51, 61, 63, 65, 66, 67, 70, 89 }; if (Avec0.Contains(HeroIdx)) { PN[0] = 0; } if (HeroIdx == 15 || HeroIdx == 56) { PN[1] = 0; }      // compteurs qui finissent avec leur duree
	}
	switch (HeroIdx)
	{
	case 6: if (AMobaPet* O = Premier(EPet::Ours)) { O->Duree = FMath::Min(O->Duree, 8.f); } break;                 // Bastien venge sa maitresse, puis tombe
	case 7: PZ[0] = nullptr; if (PU[1].IsValid()) { PU[1]->CCt[ECC::Supprime] = 0; PU[1] = nullptr; } break;
	case 9: PN[3] = 0; if (PU[0].IsValid()) { PU[0]->CCt[ECC::Supprime] = 0; } break;
	case 14: PT[2] = 0; break;
	case 18: Allume[0] = false; break;
	default: if (HeroIdx >= 30) { Mort60(); } break;
	}
}

void AMobaHero::TickPassif(float Dt)
{
	bool Echu[8]; for (int32 i = 0; i < 8; ++i) { Echu[i] = PT[i] > 0 && PT[i] <= Dt; PT[i] = FMath::Max(0.f, PT[i] - Dt); }
	AMobaGameMode* G = GM(); const FVector Ici = GetActorLocation(); const FLinearColor C = Def().Accent; const int32 St = Style(); const float Now = GetWorld()->GetTimeSeconds();
	const bool bPas = FMath::FloorToInt(Now * 4) != FMath::FloorToInt((Now - Dt) * 4);                 // quatre fois par seconde
	if (!bCorps) { const bool bVoit = EstompeT <= 0; if (GetMesh()->IsVisible() != bVoit) { GetMesh()->SetVisibility(bVoit, true); } }
	switch (HeroIdx)
	{
	case 0: if (Now - LastHeroHitTime > 8) { HP = FMath::Min(Stats.HP, HP + (0.006f * Stats.HP + 0.018f * (Stats.HP - HP)) * Dt); } break;
	case 3: if (PN[0] > 0 && Shield <= 0) { PN[0] = 0; } if (PT[0] <= 0 && PN[0] <= 0) { PN[0] = 1; AddShield(Stats.HP * 0.1f, 99999); MobaFlux::Onde(this, St, Ici, 110, C); } break;
	case 6:
	{
		AMobaPet* O = Premier(EPet::Ours); if (PhaseT[3] > 0 && !O) { PhaseT[3] = 0; }
		if (O && FMath::FloorToInt(Now * 2) != FMath::FloorToInt((Now - Dt) * 2)) { for (AMobaUnit* U : G->EnemiesInRadius(Team, O->GetActorLocation(), 230)) { if (!U->IsStructure()) { FrappePlus(U, 5 + 5 * Rank[3] + 0.05f * Stats.AP, true); } } } break;
	}
	case 7:
	{
		if (PN[1] < Level) { PN[0] += PN[1] > 0 ? 5 * (Level - PN[1]) : 0; PN[1] = Level; bStats = true; }
		AMobaUnit* U = PU[1].Get(); if (U && PhaseT[1] > 0 && !U->bDead) { U->SetActorLocation(Ici - GetActorForwardVector() * 60 + FVector(0, 0, 150)); }
		else if (U) { U->CCt[ECC::Supprime] = 0; PU[1] = nullptr; }
		if (PZ[0].IsValid() && PhaseT[1] <= 0) { PZ[0]->Suit = nullptr; PZ[0]->Hauteur = 34; PZ[0] = nullptr; } break;
	}
	case 8:
		if (bPas) { PN[1] = 0; for (AMobaUnit* U : G->Units) { if (IsValid(U) && !U->bDead && U->Team == Team && FVector::Dist2D(U->GetActorLocation(), Ici) < (U->Kind == EMobaKind::Turret ? 420 : 300)) { const AMobaPet* P = Cast<AMobaPet>(U); if (U->Kind == EMobaKind::Turret || (P && P->Type == EPet::Tourelle)) { PN[1] = 1; break; } } } } break;
	case 9:
		if (PN[3] > 0)
		{
			AMobaUnit* U = PU[0].Get();
			if (CanalT <= 0 || !U || U->bDead) { PN[3] = 0; CanalT = 0; if (U) { U->CCt[ECC::Supprime] = 0; U->Feux.RemoveAll([](const FFeu& F) { return F.Id == KFestin; }); } }
			else if (FMath::FloorToInt(Now * 9) != FMath::FloorToInt((Now - Dt) * 9)) { FaceTo(U->GetActorLocation(), Dt); MobaFlux::Foudre(this, Ici + FVector(0, 0, 55), U->GetActorLocation() + FVector(0, 0, 35), C); MobaFlux::Sillage(this, St, U->GetActorLocation() + FVector(0, 0, 30), FVector(0, 0, 1), C, 1.6f); }
		}
		break;
	case 10: if (Echu[0]) { PN[0] = 0; } break;
	case 13:
	{
		for (int32 i = 4; i < 7; ++i) { PN[i] = FMath::Max(0.f, PN[i] - Dt); } if (BrushId >= 0) { PT[0] = 2; }
		if (bPas) { PN[2] = 0; for (const AMobaHero* X : G->Heroes) { if (X && !X->bDead && X->Marque(this, KProie) > 0 && FVector::Dist2D(X->GetActorLocation(), Ici) < 1600) { PN[2] = 1; } } }
		if (Forme)                                                   // marche, bond et coup de patte du lynx
		{
			if (AttackAnimT > 0) { AttackAnimT = FMath::Max(0.f, AttackAnimT - Dt); }
			Model->SetRelativeLocation(FVector(0, 0, -GetCapsuleComponent()->GetUnscaledCapsuleHalfHeight() + Haut));
			if (UMobaBeteAnim* B = Bete())
			{
				Corps->bPauseAnims = StaseT > 0;
				if (bDashing && PN[7] <= 0 && CCt[ECC::Air] <= 0) { B->Geste(EGeste::Bond, FMath::Clamp((float)FVector::Dist2D(DashDest, GetActorLocation()) / FMath::Max(200.f, DashSpeed) + 0.16f, 0.30f, 0.9f), 0, 0.05f); }
				PN[7] = bDashing ? 1 : 0;
			}
			for (UMaterialInstanceDynamic* D : ModelMats) { if (D) { D->SetScalarParameterValue(TEXT("Opaque"), Opaque); D->SetScalarParameterValue(TEXT("Ghost"), IsStealthed() ? 1.f : 0.f); } }
		}
		break;
	}
	case 14:
		if (Echu[2]) { AMobaUnit* U = PU[0].Get(); if (U && !U->bDead) { MobaFlux::Onde(this, St, U->GetActorLocation(), 190, C, true); Moba::Sound(this, TEXT("S_Boom"), U->GetActorLocation(), 0.7f); FrappePlus(U, AbilityDamage(3) + PN[2] * (0.20f + 0.12f * FMath::Max(1, Rank[3])), false); } PN[2] = 0; }
		else if (PT[2] > 0 && bPas) { if (AMobaUnit* U = PU[0].Get()) { MobaFlux::Impact(this, St, U->GetActorLocation() + FVector(0, 0, U->HeadHeight() * 0.8f), FVector(0, 0, 1), C, 0.35f); } } break;
	case 15:
	{
		const FVector D = Ici - Lieux[1]; if (Lieux[1].IsZero()) { Lieux[1] = Ici; } else { if (D.Size2D() < 400) { PN[0] = FMath::Min(100.f, PN[0] + D.Size2D() / 30.f); } Lieux[1] = Ici; } Mana = FMath::Min(Stats.Mana, PN[0]);
		if (PN[1] > 0 && Echu[1]) { PN[1] = 0; } break;
	}
	case 16:
	{
		if (bPas) { PN[4] = Combien(EPet::Pion); }
		if (PT[0] <= 0 && !IsMovingNow())                              // releve une tour en ruine
		{
			const AMobaUnit* Rn = nullptr; for (const AMobaUnit* U : G->Units) { if (IsValid(U) && U->Kind == EMobaKind::Turret && U->bDead && FVector::Dist2D(U->GetActorLocation(), Ici) < 260) { Rn = U; break; } }
			if (!Rn) { PN[2] = 0; } else if ((PN[2] += Dt) >= 2) { PN[2] = 0; PT[0] = 180; AMobaPet::Invoque(this, EPet::Tour, Rn->GetActorLocation(), 45, FMath::Max(1, Rank[3])); G->ShakeCamera(Ici, 0.8f); Moba::Sound(this, TEXT("S_Boom"), Ici, 0.8f); }
			else if (bPas) { MobaFlux::Prepare(this, St, Rn->Ground(), 170, C, PN[2] / 2); }
		}
		else { PN[2] = 0; }
		break;
	}
	case 17:
	{
		AMobaPet* F = Faucon(); if (!F) { break; }
		if (!F->bVole && F->Porteur != this && FVector::Dist2D(F->GetActorLocation(), Ici) > 1250) { F->Porteur = this; }
		if (bPas) { if (AMobaHero* P = Cast<AMobaHero>(F->Porteur.Get())) { if (P != this && Rank[2] > 0) { FMobaStats B; B.Armor = B.MR = 4 + 6 * Rank[2]; if (!P->AEffet(KFaucon) || FMath::FRand() < 0.4f) { P->Donne(KFaucon, B, 1.2f); } } } }
		break;
	}
	case 19:
		if (bPas) { PN[3] = 0; if (IsMovingNow()) { const FVector V = GetVelocity().GetSafeNormal2D(); for (const AMobaHero* X : G->Heroes) { if (X && !X->bDead && X->Team != Team && X->bVisibleToEnemy) { const FVector D = X->GetActorLocation() - Ici; if (D.Size2D() < 1500 && FVector::DotProduct(D.GetSafeNormal2D(), V) > 0.6f) { PN[3] = PT[2] > 0 ? 0.26f : 0.09f; } } } } } break;
	case 21: if (StealthT > 0) { PN[1] = 1; } else if (PN[1] > 0) { PN[1] = 0; PT[1] = 5; } break;
	case 27:                                                          // Grand final : dagues en rafale
		if (PN[3] > 0)
		{
			if (CanalT <= 0) { PN[3] = 0; break; } SetActorRotation(FRotator(0, GetActorRotation().Yaw + 900 * Dt, 0));
			if ((PN[4] -= Dt) <= 0)
			{
				PN[4] = 0.166f; const FMobaAbility& Ab = Def().Abilities[3]; TArray<AMobaUnit*> Pris; FMobaHit H = Coup(this, 3); H.bZone = true;
				for (int32 i = 0; i < 3; ++i) { AMobaUnit* T = Proche(Ici, Ab.Radius, true, &Pris); if (!T) { break; } Pris.Add(T); T->SoinT = FMath::Max(T->SoinT, 1.f); Fleche(Ici + FVector(0, 0, 40), T, H, 2300, TEXT("SM_Bolt"), 0.7f); }
				MobaFlux::Entaille(this, Ici + FVector(0, 0, 20), GetActorForwardVector(), C, 1.8f); Moba::Sound(this, TEXT("S_Slash"), Ici, 0.3f);
			}
		}
		break;
	default: if (HeroIdx >= 30) { Tick60(Dt, Echu, bPas); } break;
	}
}

int32 AMobaHero::CompteurPassif() const
{
	switch (HeroIdx)
	{
	case 1: case 9: return PT[0] > 0 ? FMath::CeilToInt(PT[0]) : -1;
	case 6: case 7: case 12: case 23: case 24: case 28: return (int32)PN[0];
	case 8: return Combien(EPet::Tourelle);
	case 10: return PT[0] > 0 ? (int32)PN[0] : 0;
	case 15: return (int32)PN[0];
	case 16: return PT[0] > 0 ? FMath::CeilToInt(PT[0]) : -1;
	case 26: return FMath::CeilToInt(PT[0]);
	case 29: return FMath::Min(3, (int32)PN[0]);
	default: return Compteur60();
	}
}

/** Ysra passe d'une peau a l'autre, Magda du marteau au canon, Azhar devient dragon. Les deux premieres gardent des recharges a part pour chaque forme. */
void AMobaHero::ChangeForme(int32 F)
{
	if (Forme == F || (HeroIdx != 13 && HeroIdx != 66 && HeroIdx != 69)) { return; } Forme = F; AnnuleElan(); bStats = true;
	if (HeroIdx != 69) { for (int32 i = 0; i < 3; ++i) { Swap(Cooldown[i], PN[4 + i]); } PN[0] = 0; }
	if (HeroIdx == 66) { Arme66(); }
	else
	{
		const TCHAR* Mod = HeroIdx == 13 ? TEXT("SM_C_Lynx") : TEXT("SM_C_Dragon");
		if (ModelMats.Num() == 0 && Moba::Mesh(Mod)) { ApplyModel(Mod, 1.f); for (UMaterialInstanceDynamic* D : ModelMats) { if (D) { D->SetVectorParameterValue(TEXT("Accent"), Def().Accent); } } Contour(0); }
		if (ModelMats.Num()) { bCorps = F == 1 && Corps; Model->SetVisibility(F == 1, true); GetMesh()->SetVisibility(F == 0, true); }
	}
	if (!bDead) { MobaFlux::Onde(this, Style(), GetActorLocation(), HeroIdx == 69 ? 260 : 130, Def().Accent, true); Moba::Sound(this, HeroIdx == 69 ? TEXT("S_Boom") : TEXT("S_Buff"), GetActorLocation(), 0.6f); }
}

/** Un allie clique sur la lanterne : elle le ramene jusqu'a Brannoc. */
bool AMobaHero::PrendLanterne(const FVector& Where)
{
	AMobaGameMode* G = GM(); if (!G || bDead || !CanMove()) { return false; }
	if (Moba::Miroir())
	{
		if (HeroIdx != 12) { for (const TWeakObjectPtr<AMobaZone>& W : G->Zones) { const AMobaZone* Z = W.Get(); if (Z && Z->Code == KLanterne && Z->Team == Team && Z->Reste > 0 && FVector::Dist2D(Z->GetActorLocation(), Where) <= 170 && FVector::Dist2D(Z->GetActorLocation(), GetActorLocation()) <= 420) { return FMobaOrdre::Part(EOrdre::Lanterne, 0, &Where); } } }
		return false;
	}
	for (const TWeakObjectPtr<AMobaZone>& W : G->Zones)
	{
		AMobaZone* Z = W.Get(); AMobaHero* B = Z ? Cast<AMobaHero>(Z->Source.Get()) : nullptr;
		if (!B || Z->Code != KLanterne || Z->Team != Team || B == this || B->bDead || Z->Reste <= 0 || FVector::Dist2D(Z->GetActorLocation(), Where) > 170 || FVector::Dist2D(Z->GetActorLocation(), GetActorLocation()) > 420) { continue; }
		Z->Finit(); Fonce(B->GetActorLocation(), 2500, 1700, B->Sort(1), nullptr); return true;
	}
	return false;
}

// =====================================================================================
//  Sorts
// =====================================================================================
bool AMobaHero::SortSpecial(int32 Slot, const FVector& Where, AMobaUnit* Vise, FMobaHit& H, const FMobaAbility& Ab)
{
	AMobaGameMode* G = GM(); const FVector Ici = GetActorLocation(), Off(Where.X - Ici.X, Where.Y - Ici.Y, 0); FVector Dir = Off.GetSafeNormal2D(); if (Dir.IsNearlyZero()) { Dir = GetActorForwardVector().GetSafeNormal2D(); }
	FVector Sol = Ground() + Off.GetClampedToMaxSize(Ab.Range); Sol.Z = Moba::FloorZ(this, Sol); const FVector N = Cote(Dir), Haut3(0, 0, 1); const int32 R = FMath::Max(1, Rank[Slot]), St = Ab.Style; const float AP = Stats.AP; const FLinearColor C = Ab.Color; TWeakObjectPtr<AMobaHero> M(this); TWeakObjectPtr<AMobaUnit> V(Vise);
	auto Son = [&](const TCHAR* Nom, float Fort = 0.6f) { Moba::Sound(this, Nom, Ici, Fort); };
	auto Benit = [&](AMobaUnit* T) { AMobaFx::Column(this, T->GetActorLocation(), 55, 260, C, 0.6f); MobaFlux::Depart(this, St, T->GetActorLocation(), Haut3, C); };
	const float Bouclier = (Ab.Shield + Ab.ShieldPerLevel * (R - 1) + 0.25f * AP + 0.03f * Stats.HP) * (Slot == 3 && A(2, 3) ? 1.12f : 1.f);
	auto Pluie = [&](const FVector& P, const FMobaAbility& X, const FMobaHit& Y) { if (AMobaArea* Z = GetWorld()->SpawnActor<AMobaArea>(FVector(P.X, P.Y, Moba::FloorZ(this, P)), FRotator::ZeroRotator)) { Z->Init(this, X, Y); } };
	// Un trait de lumiere pose d'un coup sur le sol
	auto Rayon = [&](const FVector& De, const FVector& D, float L, float W, float K) { for (float X = 60; X < L; X += 190) { MobaFlux::Impact(this, St, De + D * X + FVector(0, 0, 25), D, C, K); } for (int32 i = -1; i <= 1; ++i) { MobaFlux::Foudre(this, De + Cote(D) * W * 0.45f * i + FVector(0, 0, 40), De + D * L + Cote(D) * W * 0.45f * i + FVector(0, 0, 40), C); } };
	if (HeroIdx == 6 && PN[1] > 0 && Slot != 2) { PN[1] = 0; H.Stun = Par(1.25f, 1.75f); }                   // le fil tendu d'Odile

	switch (HeroIdx * 10 + Slot)
	{
	// ----------------------------------------------------------------- Odile
	case 60: H.Suite = [M](AMobaUnit* U) { if (M.IsValid() && U->HP <= 0) { M->Mana = FMath::Min(M->Stats.Mana, M->Mana + M->Sort(0).Mana); M->Cooldown[0] *= 0.5f; } }; return false;
	case 62: { AMobaUnit* T = Vise ? Vise : this; Protege(T, Bouclier, Ab.BuffDur); T->Accelere(Ab.BuffMS, 1.5f); T->Marquer(this, KEpines, Ab.BuffDur, 1, 1); Benit(T); Son(TEXT("S_Buff")); return true; }
	case 63:
		if (AMobaPet* O = Premier(EPet::Ours)) { O->Destroy(); } Pluie(Sol, Ab, H); Son(TEXT("S_Boom")); G->ShakeCamera(Sol, 1.f);
		PlusTard(0.12f, [Sol, R](AMobaHero* X) { AMobaPet::Invoque(X, EPet::Ours, Sol, 45, R); X->Ouvre(3, 1, 45); }); return true;

	// ----------------------------------------------------------------- Nerys
	case 70: Etoile(Sol, 6, Ab.Delay); return false;
	case 71:
	{
		AMobaZone* Zm = nullptr; float BD = 1e9f; for (const TWeakObjectPtr<AMobaZone>& Z : Posees) { if (Z.IsValid() && Z->Code == KEtoile && Z->Reste > 0) { const float D = FVector::Dist2D(Z->GetActorLocation(), Where) - 200; if (FVector::Dist2D(Z->GetActorLocation(), Ici) < Ab.Range + 60 && D < BD) { BD = D; Zm = Z.Get(); } } }
		AMobaUnit* Um = nullptr; for (AMobaUnit* U : G->EnemiesInRadius(Team, Ici, Ab.Range)) { const float D = FVector::Dist2D(U->GetActorLocation(), Where); if ((U->Kind == EMobaKind::Minion || (U->Kind == EMobaKind::Monster && U->Stats.HP < 2500)) && U->CanBeTargetedBy(this) && D < BD) { BD = D; Um = U; } }
		if (Um) { PU[1] = Um; Um->CCt[ECC::Supprime] = 5; } else if (Zm) { PZ[0] = Zm; Zm->Suit = this; Zm->Hauteur = 215; Zm->Reste = FMath::Max(Zm->Reste, 7.f); } else { Rembourse(1, TEXT("Rien à attraper")); return true; }
		MobaFlux::Foudre(this, Ici + FVector(0, 0, 60), Um ? Um->GetActorLocation() : Zm->GetActorLocation(), C); Ouvre(1, 1, 5); Son(TEXT("S_Cast")); return true;
	}
	case 72:
	{
		const float Ang = Ab.Angle * (PN[0] >= 80 ? 1.5f : 1.f); H.PousseDe = Ici - Dir * 250; for (AMobaUnit* U : Eventail(Dir, Ab.Range, Ang)) { U->Marquer(this, KSonde, 0.8f); U->TakeHit(this, H); }
		for (const TWeakObjectPtr<AMobaZone>& Z : Posees)
		{
			if (!Z.IsValid() || Z->Code != KEtoile || Z->Suit.IsValid()) { continue; } const FVector Ve = Z->GetActorLocation() - Ici, D = Ve.GetSafeNormal2D(); if (Ve.Size2D() > Ab.Range + 120 || (FVector::DotProduct(D, Dir) < FMath::Cos(FMath::DegreesToRadians(Ang * 0.5f + 8)) && Ve.Size2D() > 120)) { continue; }
			FMobaHit E = H; E.Pousse = 0; E.Stun = 1.25f; TSharedPtr<TSet<AMobaUnit*>> Deja = MakeShared<TSet<AMobaUnit*>>(); Z->Reste = FMath::Max(Z->Reste, 3.f); const FVector Ds = D.IsNearlyZero() ? Dir : D;
			Z->Avance = [M, E, Ds, Deja, L = 750.f, T = 0.f](AMobaZone* X, float Dt) mutable
			{
				if ((T -= Dt) <= 0) { T = L > 0 ? 0.03f : 0.16f; MobaFlux::Sillage(X, X->Style, X->GetActorLocation() + FVector(0, 0, 48), L > 0 ? Ds : FVector(0, 0, 1), X->Couleur, L > 0 ? 1.5f : 0.7f); } if (L <= 0 || !M.IsValid()) { return; }
				const float P = FMath::Min(L, 2300 * Dt); L -= P; FVector Q = X->GetActorLocation() + Ds * P; Q.Z = Moba::FloorZ(X, Q); X->SetActorLocation(Q);
				for (AMobaUnit* U : AMobaGameMode::Get(X)->EnemiesInRadius(X->Team, Q, 95)) { if (U->IsStructure() || Deja->Contains(U)) { continue; } Deja->Add(U); FMobaHit Y = E; if (U->Marque(M.Get(), KSonde) > 0) { Y.Damage = 1; } U->TakeHit(M.Get(), Y); MobaFlux::Impact(X, X->Style, U->GetActorLocation(), Ds, X->Couleur, 1.2f); }
			};
		}
		for (int32 k = 1; k < 6; ++k) { for (int32 j = -2; j <= 2; ++j) { const FVector D = Dir.RotateAngleAxis(j * Ang * 0.22f, Haut3); MobaFlux::Sillage(this, St, Ici + D * Ab.Range * k * 0.19f, D, C, 1.2f); } }
		MobaFlux::Onde(this, St, Ici + Dir * 120, 170, C); Son(TEXT("S_Slash"), 0.7f); return true;
	}
	case 73:
	{
		if (!Vise) { return true; } TArray<FVector> Ps; for (const TWeakObjectPtr<AMobaZone>& Z : Posees) { if (Z.IsValid() && Z->Code == KEtoile && Z->Reste > 0) { Ps.Add(Z->GetActorLocation() + FVector(0, 0, 50)); } } Enleve(KEtoile); PZ[0] = nullptr;
		for (int32 i = 0; Ps.Num() < 3; ++i) { Ps.Add(Ici + N * (i - 1) * 90 + FVector(0, 0, 90)); } int32 i = 0; for (const FVector& P : Ps) { Fleche(P, Vise, H, Ab.Speed + 130 * i++, TEXT("SM_P_Etoile"), 1.f); }
		const FVector T = Vise->Ground(); PlusTard(0.7f, [T](AMobaHero* X) { for (int32 k = 0; k < 3; ++k) { X->Etoile(T + FVector(130, 0, 0).RotateAngleAxis(k * 120.f + 30, FVector::UpVector), 5, 0); } }); Son(TEXT("S_Boom"), 0.6f); G->ShakeCamera(Ici, 0.8f); return true;
	}

	// ----------------------------------------------------------------- Tobrek
	case 80:
	{
		const bool bSur = PN[0] > 0; if (bSur) { PN[0] = 0; Allume[3] = false; } while (Combien(EPet::Tourelle) >= 3) { if (AMobaPet* O = Premier(EPet::Tourelle)) { Compagnons.Remove(O); O->Destroy(); } }
		if (AMobaPet* T = AMobaPet::Invoque(this, EPet::Tourelle, Sol, bSur ? 10 : -1, R)) { if (bSur) { T->Stats.HP *= 3; T->HP = T->Stats.HP; T->Stats.AD *= 2.3f; T->Stats.AS = 1.5f; T->SetActorScale3D(FVector(1.5f)); } } Son(TEXT("S_Impact")); return true;
	}
	case 81:
	{
		const bool bSur = PN[0] > 0; if (bSur) { PN[0] = 0; Allume[3] = false; H.Damage *= 0.8f; }
		for (int32 k = 0; k < (bSur ? 4 : 1); ++k) { PlusTard(0.02f + 0.16f * k, [Dir, H, Ab](AMobaHero* X) { for (int32 i = 0; i < Ab.Count; ++i) { X->Trait(X->GetActorLocation(), Dir.RotateAngleAxis((i - (Ab.Count - 1) * 0.5f) * Ab.Angle / (Ab.Count - 1), FVector::UpVector), H, Ab, TEXT("SM_P_Boulon")); } Moba::Sound(X, TEXT("S_Cast"), X->GetActorLocation(), 0.5f); }); } return true;
	}
	case 82:
	{
		const bool bSur = PN[0] > 0; if (bSur) { PN[0] = 0; Allume[3] = false; }
		for (int32 k = 0; k < (bSur ? 3 : 1); ++k) { const FVector P = Sol + Dir * 240 * k; FMobaAbility X = Ab; X.Delay = Ab.Delay + 0.35f * k; FMobaHit Y = H; Y.Suite = [M, P](AMobaUnit* U) { if (M.IsValid() && FVector::Dist2D(U->GetActorLocation(), P) < 115) { U->TakeHit(M.Get(), Ctrl(1.25f)); } }; Pluie(P, X, Y); } MobaFlux::Depart(this, St, Ici + Dir * 40 + FVector(0, 0, 50), Haut3, C); Son(TEXT("S_Cast")); return true;
	}
	case 83: PN[0] = 1; Allume[3] = true; Benit(this); Son(TEXT("S_Buff")); return true;

	// ----------------------------------------------------------------- Xhal
	case 90:
	{
		FMobaAbility X = Ab; X.Range = Ab.Radius; X.Radius = 95; X.Speed = 900; X.bPierce = true; for (int32 s = -1; s <= 1; s += 2) { const FVector P = Sol + N * s * Ab.Radius; AMobaZone::Pose(this, P, 95, 0.8f, C); Trait(P + FVector(0, 0, 80), -N * s, H, X); } Son(TEXT("S_Cast")); return true;
	}
	case 91: for (int32 i = 0; i < 1 + (int32)PN[2] && Combien(EPet::Rampant) < 8; ++i) { AMobaPet::Invoque(this, EPet::Rampant, Sol + FVector(55, 0, 0).RotateAngleAxis(i * 120.f, Haut3), 9, R); } PN[2] = 0; Son(TEXT("S_Impact")); return true;
	case 92: if (Vise) { H.Damage = 1; H.Suite = [M](AMobaUnit* U) { if (M.IsValid()) { M->Peste(U); } }; MobaFlux::Foudre(this, Ici + FVector(0, 0, 50), Vise->GetActorLocation() + FVector(0, 0, 40), C); Vise->TakeHit(this, H); Son(TEXT("S_Cast")); } return true;
	case 93: if (Vise) { OrderStop(); const float D = H.Damage; H.Damage = 1; Vise->TakeHit(this, H); Vise->BruleId(this, KFestin, D, 2.5f, false); if (Vise->Marque(this, KPeste) > 0) { Peste(Vise); } CanalT = 2.5f; PN[3] = 1; PU[0] = Vise; Son(TEXT("S_Boom"), 0.6f); } return true;

	// ----------------------------------------------------------------- Lior
	case 100: H.Suite = [M](AMobaUnit*) { if (M.IsValid()) { for (float& X : M->Cooldown) { X = FMath::Max(0.f, X - 1.5f); } } }; return false;
	case 101: H.Damage = 1; H.Suite = [M](AMobaUnit* U) { if (M.IsValid()) { U->Marquer(M.Get(), KTresor, 4, 1, 1); } }; if (AMobaProjectile* P = Trait(Ici, Dir, H, Ab)) { P->bHerosSeul = true; } Son(TEXT("S_Cast")); return true;
	case 102:
	{
		SautEclair(Where, Ab.Range); AMobaUnit* T = nullptr; for (AMobaHero* X : G->Heroes) { if (X && X->Marque(this, KTresor) > 0 && X->CanBeTargetedBy(this) && EdgeDist(X) < 800) { T = X; } } if (!T) { T = Proche(GetActorLocation(), 750, false); }
		if (T) { FaceTo(T->GetActorLocation(), 0); Fleche(GetActorLocation() + FVector(0, 0, 40), T, H, 1900); } return true;
	}

	// ----------------------------------------------------------------- Isaure
	case 111:
	{
		const float B = Bouclier, Du = Ab.BuffDur; H.Damage = 0; FMobaAbility X = Ab; X.bPierce = true; Protege(this, B, Du);
		if (AMobaProjectile* P = Trait(Ici, Dir, H, X)) { P->bRetour = true; P->Croise = [M, B, Du, St, C](AMobaProjectile*, AMobaUnit* U) { if (M.IsValid()) { M->Protege(U, B, Du); MobaFlux::Impact(M.Get(), St, U->GetActorLocation() + FVector(0, 0, 40), FVector(0, 0, 1), C, 0.8f); } }; P->Fin = [M, B, Du](AMobaProjectile*) { if (M.IsValid()) { M->Protege(M.Get(), B, Du); } }; } Son(TEXT("S_Buff")); return true;
	}
	case 112:
		if (AMobaZone* Z = AMobaZone::Pose(this, Sol, Ab.Radius, 5, C))
		{
			const float Sl = Ab.SlowPct; H.SlowDur = 1; Z->Periode = 0.25f; Z->Ennemi = [Sl](AMobaZone*, AMobaUnit* U) { U->Ralentit(Sl, 0.4f); U->VuT = FMath::Max(U->VuT, 0.4f); };
			Z->Fin = [M, H, Ab](AMobaZone* X) { AMobaHero* Me = M.Get(); if (!Me) { return; } Me->PhaseT[2] = 0; for (AMobaUnit* U : Me->GM()->EnemiesInRadius(Me->Team, X->GetActorLocation(), Ab.Radius)) { U->TakeHit(Me, H); } MobaFlux::Onde(Me, Ab.Style, X->GetActorLocation(), Ab.Radius, Ab.Color, true); Moba::Sound(Me, TEXT("S_Impact"), X->GetActorLocation(), 0.8f); };
			PZ[0] = Z; Ouvre(2, 1, 5); MobaFlux::Depart(this, St, Ici + Dir * 40 + FVector(0, 0, 50), Dir, C); Son(TEXT("S_Cast"));
		}
		return true;
	case 113: for (AMobaUnit* U : Bande(Ici, Dir, Ab.Range, Ab.Radius)) { U->TakeHit(this, H); } Rayon(Ici, Dir, Ab.Range, Ab.Radius, 1.7f); G->Regarde(Team, Ici + Dir * Ab.Range * 0.5f, 600, 1.2f, false); Son(TEXT("S_Boom"), 0.9f); G->ShakeCamera(Ici, 1.2f); return true;

	// ----------------------------------------------------------------- Brannoc
	case 120: H.Suite = [M](AMobaUnit* U) { if (M.IsValid()) { M->PU[0] = U; M->Ouvre(0, 1, 1.7f); } }; Trait(Ici, Dir, H, Ab, TEXT("SM_P_Ancre")); Son(TEXT("S_Cast"), 0.8f); return true;
	case 121:
		Enleve(KLanterne);
		if (AMobaZone* Z = AMobaZone::Pose(this, Sol, Ab.Radius, 6, C, TEXT("SM_P_Lanterne")))
		{
			Z->Code = KLanterne; Z->Hauteur = 45; Z->Periode = 0.2f; Posees.Add(Z); const float B = Bouclier, Du = Ab.BuffDur; G->Regarde(Team, Sol, 500, 6, false);
			Z->Allie = [M, B, Du, bPris = false](AMobaZone* X, AMobaUnit* U) mutable { AMobaHero* Al = Cast<AMobaHero>(U); if (!Al || !M.IsValid() || Al == M.Get()) { return; } if (!bPris) { bPris = true; M->Protege(Al, B, Du); M->Protege(M.Get(), B, Du); } if (Al->bBot && Part(Al) < 0.4f && Al->CanMove()) { Al->PrendLanterne(X->GetActorLocation()); } };
		}
		Son(TEXT("S_Buff")); return true;
	case 122: H.PousseDe = Ici - Dir * 3000; for (AMobaUnit* U : Bande(Ici - Dir * 230, Dir, 230 + Ab.Range, Ab.Radius)) { U->TakeHit(this, H); } for (int32 k = -1; k < 4; ++k) { MobaFlux::Entaille(this, Ici + Dir * (k * 140 + 40) + FVector(0, 0, 25), Dir, C, 1.7f); } Son(TEXT("S_Slash"), 0.8f); return true;
	case 123:
	{
		TSharedPtr<TSet<AMobaUnit*>> Deja = MakeShared<TSet<AMobaUnit*>>();
		for (int32 i = 0; i < 5; ++i)
		{
			const FVector Ve = Dir.RotateAngleAxis(i * 72.f, Haut3), P = Ici + Ve * Ab.Radius * 0.81f, Ax = Cote(Ve); AMobaZone* Z = AMobaZone::Pose(this, P, 40, 5, C); if (!Z) { continue; }
			Z->Avance = [M, H, Ve, Ax, Deja, T = 0.f](AMobaZone* X, float Dt) mutable
			{
				if ((T -= Dt) <= 0) { T = 0.05f; for (int32 k = 0; k < 3; ++k) { MobaFlux::Sillage(X, X->Style, X->GetActorLocation() + Ax * FMath::FRandRange(-245.f, 245.f) + FVector(0, 0, FMath::FRandRange(10.f, 130.f)), FVector(0, 0, 1), X->Couleur, 1.5f); } }
				for (AMobaUnit* U : AMobaGameMode::Get(X)->EnemiesInRadius(X->Team, X->GetActorLocation(), 260))
				{
					const FVector D = U->GetActorLocation() - X->GetActorLocation(); if (!U->IsHero() || FMath::Abs(FVector::DotProduct(D, Ve)) > 45 + U->Radius() * 0.3f || FMath::Abs(FVector::DotProduct(D, Ax)) > 250 || !M.IsValid()) { continue; }
					FMobaHit Y = H; if (Deja->Contains(U)) { Y.Damage = 1; Y.SlowDur *= 0.5f; } Deja->Add(U); U->TakeHit(M.Get(), Y); MobaFlux::Onde(X, X->Style, X->GetActorLocation(), 220, X->Couleur, true); Moba::Sound(X, TEXT("S_Impact"), X->GetActorLocation(), 0.8f); X->Finit(); break;
				}
			};
		}
		Son(TEXT("S_Boom"), 0.8f); G->ShakeCamera(Ici, 1.f); return true;
	}

	// ----------------------------------------------------------------- Ysra
	case 130:
		if (Forme) { PN[0] = 1; PT[1] = 6; AttackCD = 0; MobaFlux::Depart(this, St, Ici, Haut3, C); Son(TEXT("S_Buff"), 0.5f); return true; }
		else
		{
			const float B = H.Damage; H.Damage = 1; H.Suite = [M, B, Ici](AMobaUnit* U)
			{
				AMobaHero* X = M.Get(); if (!X) { return; } FMobaHit Y; Y.bMagic = Y.bAbility = true; Y.Sort = 0; Y.Damage = B * (1 + 2 * FMath::Clamp(((float)FVector::Dist2D(U->GetActorLocation(), Ici) - 350) / 900, 0.f, 1.f)); U->Marquer(X, KProie, 5, 1, 1); U->VuT = FMath::Max(U->VuT, 5.f); U->TakeHit(X, Y);
			};
			Trait(Ici, Dir, H, Ab, TEXT("SM_P_Javelot")); Son(TEXT("S_Cast")); return true;
		}
	case 131:
		if (Forme)
		{
			AMobaUnit* T = nullptr; for (AMobaUnit* U : G->EnemiesInRadius(Team, Where, 260)) { if (U->Marque(this, KProie) > 0 && U->CanBeTargetedBy(this)) { T = U; break; } } const float Ra = Ab.Radius;
			if (T) { T->Demarquer(this, KProie); } Fonce(T ? T->GetActorLocation() - (T->GetActorLocation() - Ici).GetSafeNormal2D() * 60 : Where, T ? 760 : Ab.Range, Ab.Speed, Ab, [H, Ab, Ra](AMobaHero* X) { for (AMobaUnit* U : X->GM()->EnemiesInRadius(X->Team, X->GetActorLocation(), Ra)) { U->TakeHit(X, H); } MobaFlux::Onde(X, Ab.Style, X->GetActorLocation(), Ra, Ab.Color); }); return true;
		}
		if (Compte(KCollet) >= 4) { for (const TWeakObjectPtr<AMobaZone>& Z : Posees) { if (Z.IsValid() && Z->Code == KCollet) { Z->Code = 0; Z->Finit(); break; } } }
		if (AMobaZone* Z = AMobaZone::Pose(this, Sol, 60, 120, C, TEXT("SM_P_Collet")))
		{
			Z->Code = KCollet; Z->bCache = true; Z->Arme = 1.2f; Posees.Add(Z); const float D = H.Damage; H.Damage = 1;
			Z->Piege = [M, H, D](AMobaZone* X, AMobaUnit* U) { AMobaHero* Me = M.Get(); if (!Me) { return true; } U->TakeHit(Me, H); U->BruleId(Me, KCollet, D, 4, false); U->Marquer(Me, KProie, 5, 1, 1); U->VuT = 5; MobaFlux::Onde(X, X->Style, X->GetActorLocation(), 90, X->Couleur, true); Moba::Sound(X, TEXT("S_Impact"), X->GetActorLocation(), 0.6f); return true; };
		}
		MobaFlux::Pas(this, Sol, 1.f); return true;
	case 132:
		if (Forme) { return false; } { AMobaUnit* T = Vise ? Vise : this; Soigne(T, (Ab.Heal + Ab.HealPerLevel * (R - 1) + Ab.APRatio * AP) * (2 - Part(T))); T->Cadence(Ab.BuffAS + 0.05f * R, Ab.BuffDur); Benit(T); Son(TEXT("S_Buff")); } return true;
	case 133: ChangeForme(Forme ? 0 : 1); return true;

	// ----------------------------------------------------------------- Ravane
	case 140:
		Trait(Ici, Dir, H, Ab, TEXT("SM_P_PlumeLame")); for (const TWeakObjectPtr<AMobaPet>& P : Compagnons) { if (P.IsValid() && !P->bDead && P->Type == EPet::Clone) { const FVector D = (Where - P->GetActorLocation()).GetSafeNormal2D(); Trait(P->GetActorLocation(), D.IsNearlyZero() ? Dir : D, H, Ab, TEXT("SM_P_PlumeLame")); P->PlayAttackAnim(0.45f); } } Son(TEXT("S_Slash"), 0.6f); return true;
	case 141: if (AMobaPet* E = AMobaPet::Invoque(this, EPet::Clone, Ici, 5.4f, R)) { E->VaA(Sol, Ab.Speed); PU[1] = E; Ouvre(1, 1, 5); } Son(TEXT("S_Dash"), 0.6f); return true;
	case 142:
	{
		TSet<AMobaUnit*> Deja; auto Tranche = [&](const FVector& P, bool bLent) { FMobaHit Y = H; if (bLent) { Y.SlowPct = 0.3f + 0.05f * R; Y.SlowDur = 1.5f; } for (AMobaUnit* U : G->EnemiesInRadius(Team, P, Ab.Radius)) { if (Deja.Contains(U)) { if (bLent && !U->IsStructure()) { U->Ralentit(0.6f, 1.5f); } } else { Deja.Add(U); U->TakeHit(this, Y); } } MobaFlux::Onde(this, St, P, Ab.Radius, C); };
		Tranche(Ici, false); for (const TWeakObjectPtr<AMobaPet>& P : TArray<TWeakObjectPtr<AMobaPet>>(Compagnons)) { if (P.IsValid() && !P->bDead && P->Type == EPet::Clone) { P->PlayAttackAnim(0.4f); Tranche(P->GetActorLocation(), true); } } Son(TEXT("S_Slash"), 0.7f); return true;
	}
	case 143:
		if (Vise)
		{
			if (AMobaPet* E = AMobaPet::Invoque(this, EPet::Clone, Ici, 6.2f, R)) { PU[2] = E; E->bVole = false; } PU[0] = Vise; PN[2] = 0; IntouchT = EstompeT = 0.7f; Vise->Marquer(this, KSceau, 3.7f); Ouvre(3, 1, 6);
			PlusTard(0.55f, [V](AMobaHero* X) { AMobaUnit* U = V.Get(); if (!U || X->bDead) { return; } FVector P; if (Moba::ProjectToNav(X, U->Ground() + (U->GetActorLocation() - X->GetActorLocation()).GetSafeNormal2D() * 110, P, 300)) { MobaFlux::Impact(X, X->Style(), P + FVector(0, 0, 70), FVector(0, 0, 1), X->Def().Accent, 1.6f); X->SetActorLocation(P + FVector(0, 0, 94)); } X->PT[2] = 3; if (!U->bDead) { X->OrderAttack(U); } });
			MobaFlux::Impact(this, St, Ici, Haut3, C, 1.6f); Son(TEXT("S_Dash"), 0.8f);
		}
		return true;

	// ----------------------------------------------------------------- Corvan
	case 150:
	{
		if (FMath::FRand() < Stats.Crit) { H.bCrit = true; H.Damage *= 1.5f + Stats.DegCrit; }
		if (PN[1] >= 2) { PN[1] = 0; FMobaAbility X = Ab; X.Range = 1000; X.Radius = 95; X.bPierce = true; H.CC[ECC::Air] = 0.95f; Trait(Ici, Dir, H, X); MobaFlux::Onde(this, St, Ici + Dir * 60, 120, C); Son(TEXT("S_Dash"), 0.8f); return true; }
		int32 K = 0; for (AMobaUnit* U : Bande(Ici, Dir, Ab.Range, Ab.Radius)) { FMobaHit Y = H; Y.bSurCoup = K++ == 0; U->TakeHit(this, Y); } if (K) { ++PN[1]; PT[1] = 6; if (PN[1] >= 2 && bPlayer) { G->AddFloatingText(this, TEXT("Tourbillon prêt"), C, 0.9f); } }
		for (int32 k = 1; k <= 4; ++k) { MobaFlux::Entaille(this, Ici + Dir * k * 105 + FVector(0, 0, 25), Dir, C, 0.75f); } Son(TEXT("S_Slash"), 0.6f); return true;
	}
	case 151:
		if (AMobaZone* Z = AMobaZone::Pose(this, Ici + Dir * 130, 45, 4, C))
		{
			Z->bArrete = true; Z->Axe = N; Z->DemiLong = 140 + 25 * R;
			Z->Avance = [Dir, T = 0.f](AMobaZone* X, float Dt) mutable { X->SetActorLocation(X->GetActorLocation() + Dir * 45 * Dt * (X->Age < 0.4f ? 12 : 1)); if ((T -= Dt) <= 0) { T = 0.045f; for (int32 k = 0; k < 4; ++k) { MobaFlux::Sillage(X, X->Style, X->GetActorLocation() + X->Axe * FMath::FRandRange(-X->DemiLong, X->DemiLong) + FVector(0, 0, FMath::FRandRange(20.f, 210.f)), X->Axe * (k & 1 ? 1 : -1), X->Couleur, 1.4f); } } };
		}
		Son(TEXT("S_Dash"), 0.7f); return true;
	case 152:
		if (!Vise || Vise->Marque(this, KPasse) > 0) { Rembourse(2, TEXT("Déjà traversé")); return true; }
		{
			Vise->Marquer(this, KPasse, FMath::Max(5.f, 9.f - R)); const FVector D = (Vise->GetActorLocation() - Ici).GetSafeNormal2D(); PN[2] = PT[3] > 0 ? FMath::Min(4.f, PN[2] + 1) : 0; PT[3] = 5; H.Damage *= 1 + 0.12f * PN[2];
			Fonce(Ici + D * Ab.Range, Ab.Range, 950 + 0.5f * MoveSpeed(), Ab, nullptr); Vise->TakeHit(this, H); MobaFlux::Entaille(this, Vise->GetActorLocation() + FVector(0, 0, 20), D, C, 1.2f);
		}
		return true;
	case 153:
	{
		AMobaHero* T = nullptr; float BD = 1e9f; for (AMobaHero* X : G->Heroes) { if (X && !X->bDead && X->Team != Team && X->CCt[ECC::Air] > 0 && X->CanBeTargetedBy(this) && EdgeDist(X) < Ab.Range) { const float D = FVector::Dist2D(X->GetActorLocation(), Where); if (D < BD) { BD = D; T = X; } } }
		if (!T) { Rembourse(3, TEXT("Il faut un champion en l'air")); return true; }
		const FVector P0 = T->Ground() - (T->GetActorLocation() - Ici).GetSafeNormal2D() * 110; FVector P; if (Moba::ProjectToNav(this, P0, P, 300)) { SetActorLocation(P + FVector(0, 0, 94)); } FaceTo(T->GetActorLocation(), 0); InarretT = 1.1f; PN[0] = 100; const FVector Lieu = T->GetActorLocation();
		TArray<TWeakObjectPtr<AMobaUnit>> L; for (AMobaUnit* U : G->EnemiesInRadius(Team, Lieu, Ab.Radius)) { if (U->IsHero() && U->CCt[ECC::Air] > 0) { FMobaHit Y = Ctrl(0); Y.CC[ECC::Air] = 1.05f; U->TakeHit(this, Y); L.Add(U); } }
		PlayAttackAnim(1.f); for (int32 k = 0; k < 6; ++k) { PlusTard(0.05f + 0.15f * k, [Lieu, k, C](AMobaHero* X) { MobaFlux::Entaille(X, Lieu + FVector(0, 0, 120), FVector(1, 0, 0).RotateAngleAxis(k * 67.f, FVector::UpVector), C, 2.f); Moba::Sound(X, TEXT("S_Slash"), Lieu, 0.4f); }); }
		H.CC[ECC::Air] = 0; PlusTard(0.95f, [L, H, C, Lieu](AMobaHero* X) { for (const TWeakObjectPtr<AMobaUnit>& U : L) { if (U.IsValid() && !U->bDead) { U->TakeHit(X, H); } } MobaFlux::Onde(X, X->Style(), Lieu, 260, C, true); X->GM()->ShakeCamera(Lieu, 1.f); }); Son(TEXT("S_Boom"), 0.7f); return true;
	}

	// ----------------------------------------------------------------- Regnault
	case 160:
	{
		int32 i = 0; TSharedPtr<TSet<AMobaUnit*>> Deja = MakeShared<TSet<AMobaUnit*>>(); const int32 Nb = Combien(EPet::Pion); if (!Nb) { Rembourse(0, TEXT("Aucun pion")); return true; }
		for (const TWeakObjectPtr<AMobaPet>& P : Compagnons) { if (!P.IsValid() || P->bDead || P->Type != EPet::Pion) { continue; } P->VaA(Sol + N * ((i++) - (Nb - 1) * 0.5f) * 95, Ab.Speed); P->Croise = [M, H, Deja](AMobaPet* X, AMobaUnit* U) { if (M.IsValid() && !Deja->Contains(U)) { Deja->Add(U); U->TakeHit(M.Get(), H); MobaFlux::Impact(X, X->StyleTir(), U->GetActorLocation(), X->GetActorForwardVector(), M->Def().Accent, 1.f); } }; }
		Son(TEXT("S_Cast")); return true;
	}
	case 161: AMobaPet::Invoque(this, EPet::Pion, Sol, 10, R); Son(TEXT("S_Impact")); return true;
	case 162:
	{
		AMobaPet* B = nullptr; float BD = 1e9f; for (const TWeakObjectPtr<AMobaPet>& P : Compagnons) { if (P.IsValid() && !P->bDead && P->Type == EPet::Pion && FVector::Dist2D(P->GetActorLocation(), Ici) < Ab.Range) { const float D = FVector::Dist2D(P->GetActorLocation(), Where); if (D < BD) { BD = D; B = P.Get(); } } }
		if (!B) { Rembourse(2, TEXT("Aucun pion à portée")); return true; } const FVector Pp = B->GetActorLocation(); Protege(this, Bouclier, Ab.BuffDur);
		B->VaA(Ici, 2600); B->Croise = nullptr; Fonce(Pp, Ab.Range + 50, Ab.Speed, Ab, [H, Ab](AMobaHero* X) { MobaFlux::Onde(X, Ab.Style, X->GetActorLocation(), 130, Ab.Color); }); return true;
	}
	case 163:
	{
		TSharedPtr<TSet<AMobaUnit*>> Deja = MakeShared<TSet<AMobaUnit*>>(); const int32 Nb = 5 + (R > 1); H.PousseDe = Ici - Dir * 900;
		for (int32 i = 0; i < Nb; ++i)
		{
			AMobaZone* Z = AMobaZone::Pose(this, Ici - Dir * 170 + N * (i - (Nb - 1) * 0.5f) * 118, 55, 5.5f, C, TEXT("SM_P_TourRoque"), 1, Dir.Rotation().Yaw); if (!Z) { continue; }
			Z->Avance = [M, H, Dir, Deja, L = 760.f](AMobaZone* X, float Dt) mutable
			{
				const bool bVa = L > 0; if (bVa) { const float P = FMath::Min(L, 1500 * Dt); L -= P; FVector Q = X->GetActorLocation() + Dir * P; Q.Z = Moba::FloorZ(X, Q); X->SetActorLocation(Q); MobaFlux::Pas(X, Q, 1.f); } if (!M.IsValid()) { return; }
				for (AMobaUnit* U : AMobaGameMode::Get(X)->EnemiesInRadius(X->Team, X->GetActorLocation(), 62))
				{
					if (U->IsStructure()) { continue; } if (bVa) { if (!Deja->Contains(U)) { Deja->Add(U); U->TakeHit(M.Get(), H); } }
					else if (!U->EnDash()) { const float Cote1 = FVector::DotProduct(U->GetActorLocation() - X->GetActorLocation(), Dir) >= 0 ? 1 : -1; U->AddActorWorldOffset(Dir * Cote1 * FMath::Min(14.f, 500 * Dt)); }        // le rang barre le passage
				}
			};
		}
		Son(TEXT("S_Boom"), 0.9f); G->ShakeCamera(Ici, 1.2f); return true;
	}

	// ----------------------------------------------------------------- Aldrun
	case 170: if (AMobaPet* F = Faucon()) { F->VaA(Sol, Ab.Speed); TSharedPtr<TSet<AMobaUnit*>> Deja = MakeShared<TSet<AMobaUnit*>>(); F->Croise = [M, H, Deja](AMobaPet* X, AMobaUnit* U) { if (M.IsValid() && !Deja->Contains(U)) { Deja->Add(U); U->TakeHit(M.Get(), H); } }; F->Arrive = [M, H, Ab, Deja](AMobaPet* X) { AMobaHero* Me = M.Get(); if (!Me) { return; } for (AMobaUnit* U : Me->GM()->EnemiesInRadius(Me->Team, X->GetActorLocation(), Ab.Radius)) { if (!Deja->Contains(U)) { Deja->Add(U); U->TakeHit(Me, H); } } MobaFlux::Onde(Me, Ab.Style, X->GetActorLocation(), Ab.Radius, Ab.Color); }; } Son(TEXT("S_Cast")); return true;
	case 171:
		if (AMobaPet* F = Faucon())
		{
			const FVector P = F->GetActorLocation(); for (AMobaUnit* U : G->EnemiesInRadius(Team, P, Ab.Radius)) { U->TakeHit(this, H); } MobaFlux::Onde(this, St, P, Ab.Radius, C, true); const float Ms = Ab.BuffMS, Sl = Ab.SlowPct;
			if (AMobaZone* Z = AMobaZone::Pose(this, P, Ab.Radius, 3, C)) { Z->Periode = 0.3f; Z->Allie = [Ms](AMobaZone*, AMobaUnit* U) { U->Accelere(Ms, 1.f); }; Z->Ennemi = [Sl](AMobaZone*, AMobaUnit* U) { U->Ralentit(Sl, 0.6f); }; }
		}
		Son(TEXT("S_Slash"), 0.6f); return true;
	case 172:
		if (AMobaPet* F = Faucon())
		{
			AMobaUnit* T = Vise ? Vise : this; TWeakObjectPtr<AMobaUnit> W(T); const float B = Bouclier + 0.2f * AP, Du = Ab.BuffDur; F->VaA(T->GetActorLocation(), Ab.Speed); F->Croise = [M, H](AMobaPet* X, AMobaUnit* U) { if (M.IsValid()) { U->TakeHit(M.Get(), H); } };
			F->Arrive = [M, W, B, Du](AMobaPet* X) { if (M.IsValid() && W.IsValid() && !W->bDead) { M->Protege(W.Get(), B, Du); X->Porteur = W; MobaFlux::Onde(X, X->StyleTir(), W->GetActorLocation(), 110, M->Def().Accent); } };
		}
		Son(TEXT("S_Buff")); return true;
	case 173:
		if (AMobaPet* F = Faucon()) { H.PousseDe = F->GetActorLocation(); if (AMobaZone* Z = AMobaZone::Pose(this, H.PousseDe, Ab.Radius, Ab.Delay, C)) { Z->Fin = [M, H, Ab](AMobaZone* X) { AMobaHero* Me = M.Get(); if (!Me) { return; } for (AMobaUnit* U : Me->GM()->EnemiesInRadius(Me->Team, X->GetActorLocation(), Ab.Radius)) { U->TakeHit(Me, H); } MobaFlux::Onde(Me, Ab.Style, X->GetActorLocation(), Ab.Radius, Ab.Color, true); Me->GM()->ShakeCamera(X->GetActorLocation(), 1.2f); Moba::Sound(Me, TEXT("S_Boom"), X->GetActorLocation(), 0.9f); }; } } Son(TEXT("S_Cast"), 0.8f); return true;

	// ----------------------------------------------------------------- Marla
	case 180: Allume[0] = !Allume[0]; PN[0] = 0; Son(TEXT("S_Impact"), 0.4f); if (FMobaPour Pr(this); bPlayer) { G->AddFloatingText(this, Allume[0] ? TEXT("Boulets") : TEXT("Grenaille"), C, 0.9f); } return true;
	case 181: H.Suite = [](AMobaUnit* U) { U->VuT = FMath::Max(U->VuT, 2.f); }; return false;
	case 182:
		for (int32 i = -1; i <= 1; ++i)
		{
			if (AMobaZone* Z = AMobaZone::Pose(this, Sol + N * i * 125, Ab.Radius, 5, C, TEXT("SM_P_Machoire"), 1, Dir.Rotation().Yaw)) { Z->Arme = 0.6f; Z->bEffets = false; Z->Piege = [M, H](AMobaZone* X, AMobaUnit* U) { if (!U->IsHero() || !M.IsValid()) { return false; } U->TakeHit(M.Get(), H); MobaFlux::Onde(X, X->Style, X->GetActorLocation(), 110, X->Couleur, true); Moba::Sound(X, TEXT("S_Impact"), X->GetActorLocation(), 0.7f); return true; }; }
		}
		Son(TEXT("S_Cast")); return true;
	case 183: { const float D = H.Damage; H.Damage *= 0.35f; if (AMobaProjectile* P = Trait(Ici, Dir, H, Ab)) { for (int32 k = 1; k <= 4; ++k) { TWeakObjectPtr<AMobaProjectile> W(P); PlusTard(0.2f * k, [W, D, k](AMobaHero*) { if (W.IsValid()) { W->Hit.Damage = D * (0.35f + 0.1625f * k); } }); } } Son(TEXT("S_Boom"), 0.9f); G->ShakeCamera(Ici, 0.8f); return true; }

	// ----------------------------------------------------------------- Silas
	case 190: Fonce(Where, Ab.Range, Ab.Speed, Ab, nullptr); PN[0] = 1; PT[0] = 7; AttackCD = 0; if (PT[2] > 0) { StealthT = 1.f; } return true;
	case 192:
		H.Suite = [M, De = Ici](AMobaUnit* U)
		{
			AMobaHero* X = M.Get(); if (!X) { return; } const FVector D = (U->GetActorLocation() - De).GetSafeNormal2D(), Vers = U->Ground() + D * 460; FVector P; const bool bMur = !Moba::ProjectToNav(X, Vers, P, 60) || FVector::Dist2D(P, Vers) > 45;
			if (bMur) { X->FrappePlus(U, X->AbilityDamage(2), false); X->PlusTard(0.22f, [W = TWeakObjectPtr<AMobaUnit>(U)](AMobaHero* Y) { if (W.IsValid() && !W->bDead) { W->TakeHit(Y, Ctrl(1.5f)); MobaFlux::Onde(Y, Y->Style(), W->GetActorLocation(), 130, Y->Def().Accent, true); } }); }
		};
		return false;
	case 193: { const float Du = Ab.BuffDur + 1 * (R - 1); PT[2] = Du; FMobaStats B; B.AD = 20 + 15 * R; Donne(KNuit, B, Du); Benit(this); Son(TEXT("S_Boom"), 0.5f); return true; }

	// ----------------------------------------------------------------- Zaia
	case 200:
		if (AMobaProjectile* P = Trait(Ici, Dir, H, Ab, TEXT("SM_P_Disque"))) { P->bRetour = true; P->Tourne = 1100; const float Mini = H.Damage * 0.45f; P->Touche = [Mini](AMobaProjectile* X, AMobaUnit*) { X->Hit.Damage = FMath::Max(Mini, X->Hit.Damage * 0.92f); }; } Son(TEXT("S_Slash"), 0.6f); return true;
	case 201: PT[1] = Ab.BuffDur; Cadence(Ab.BuffAS + 0.05f * R, Ab.BuffDur); Benit(this); Son(TEXT("S_Buff"), 0.5f); return true;
	case 202: PT[7] = Ab.BuffDur; MobaFlux::Onde(this, St, Ici, 95, C); Son(TEXT("S_Buff")); return true;
	case 203: for (AMobaHero* X : G->Heroes) { if (X && !X->bDead && X->Team == Team && FVector::Dist2D(X->GetActorLocation(), Ici) < Ab.Radius) { X->Accelere(Ab.BuffMS + 0.06f * (R - 1), Ab.BuffDur); Benit(X); } } MobaFlux::Onde(this, St, Ici, 420, C, true); Son(TEXT("S_Boom"), 0.5f); return true;

	// ----------------------------------------------------------------- Oubok
	case 211:
		if (AMobaZone* Z = AMobaZone::Pose(this, Sol, Ab.Radius, 3, C))
		{
			const float Sl = Ab.SlowPct + 0.04f * (R - 1), Du = Ab.SlowDur; Z->Periode = 0.5f; Z->Ennemi = [M, Sl, Du, K = 0](AMobaZone* X, AMobaUnit* U) mutable { AMobaHero* Me = M.Get(); if (!Me) { return; } U->Ralentit(Sl, Du); if (U->Marque(Me, KSonde) <= 0) { U->Marquer(Me, KSonde, 0.9f); const float Nb = U->Marquer(Me, KVenin, 6, 1, 6); U->BruleId(Me, KVenin, (Me->Par(1, 5) + 0.03f * Me->Stats.AP) * Nb * 6, 6, true); } };
		}
		MobaFlux::Onde(this, St, Sol, Ab.Radius * 0.7f, C); Son(TEXT("S_Impact")); return true;
	case 212:
	{
		int32 K = 0; for (AMobaUnit* U : G->EnemiesInRadius(Team, Ici, Ab.Radius)) { const float Nb = U->Marque(this, KVenin); if (Nb <= 0) { continue; } ++K; FMobaHit Y = H; Y.Damage = H.Damage + Nb * (10 + 6 * R + 0.35f * Bonus.AD + 0.3f * AP); MobaFlux::Onde(this, St, U->GetActorLocation(), 60 + 14 * Nb, C, Nb >= 5); U->TakeHit(this, Y); }
		if (!K) { Rembourse(2, TEXT("Personne n'est empoisonné")); return true; } Son(TEXT("S_Impact"), 0.8f); return true;
	}
	case 213: { PT[2] = Ab.BuffDur; FMobaStats B; B.AD = 30 + 15 * R; B.Range = 250; Donne(KSouffle, B, Ab.BuffDur); Benit(this); Son(TEXT("S_Boom"), 0.6f); return true; }

	// ----------------------------------------------------------------- Hilda
	case 220:
		if (AMobaZone* Z = AMobaZone::Pose(this, Ici, Ab.Radius, Ab.Delay, C))
		{
			Z->Suit = this; Z->Avance = [T = 0.f, An = 0.f](AMobaZone* X, float Dt) mutable { An += 720 * Dt; if ((T -= Dt) <= 0) { T = 0.03f; const FVector D = FVector(1, 0, 0).RotateAngleAxis(An, FVector::UpVector); MobaFlux::Sillage(X, X->Style, X->GetActorLocation() + D * X->Rayon * 0.82f + FVector(0, 0, 50), Cote(D), X->Couleur, 1.5f); } };
			Z->Fin = [M, H, Ab](AMobaZone* X)
			{
				AMobaHero* Me = M.Get(); if (!Me || Me->bDead) { return; } int32 Nh = 0; for (AMobaUnit* U : Me->GM()->EnemiesInRadius(Me->Team, Me->GetActorLocation(), Ab.Radius)) { if (U->IsStructure()) { continue; } const bool bBord = FVector::Dist2D(U->GetActorLocation(), Me->GetActorLocation()) + U->Radius() > 235; FMobaHit Y = H; if (!bBord) { Y.Damage *= 0.35f; } else { Me->Saigne(U); Nh += U->IsHero(); } U->TakeHit(Me, Y); }
				if (Nh) { Me->Heal((Me->Stats.HP - Me->HP) * 0.13f * FMath::Min(3, Nh)); } MobaFlux::Onde(Me, Ab.Style, Me->GetActorLocation(), Ab.Radius, Ab.Color, true); Moba::Sound(Me, TEXT("S_Slash"), Me->GetActorLocation(), 0.9f);
			};
		}
		PlayAttackAnim(0.8f); return true;
	case 221: PN[0] = 1; PT[1] = 5; AttackCD = 0; MobaFlux::Depart(this, St, Ici, Haut3, C); Son(TEXT("S_Buff"), 0.4f); return true;
	case 222: H.Damage = 1; return false;
	case 223: if (Vise) { VerdictNord(Vise, H, Ab); } return true;

	// ----------------------------------------------------------------- Itzel
	case 230: PN[1] = 3; PT[1] = 5; AttackCD = 0; MobaFlux::Depart(this, St, Ici, Haut3, C); Son(TEXT("S_Buff"), 0.4f); return true;
	case 231: { bool bT = false; for (AMobaUnit* U : Bande(Ici, Dir, Ab.Range, Ab.Radius)) { U->TakeHit(this, H); bT |= U->IsHero(); } for (float X = 90; X < Ab.Range; X += 130) { MobaFlux::Impact(this, St, Ici + Dir * X + FVector(0, 0, 25), Dir, C, 0.8f); } if (bT) { Cadence(Ab.BuffAS, Ab.BuffDur); } Son(TEXT("S_Slash"), 0.7f); return true; }
	case 232:
		if (Vise) { const FVector D = (Vise->GetActorLocation() - Ici).GetSafeNormal2D(); Fonce(Vise->GetActorLocation() - D * (Vise->Radius() + 45), 800, Ab.Speed, Ab, [H, Ab, V](AMobaHero* X) { for (AMobaUnit* U : X->GM()->EnemiesInRadius(X->Team, X->GetActorLocation(), Ab.Radius)) { U->TakeHit(X, H); } X->PT[2] = 5; MobaFlux::Onde(X, Ab.Style, X->GetActorLocation(), Ab.Radius, Ab.Color); if (V.IsValid() && !V->bDead) { X->OrderAttack(V.Get()); } }); } return true;
	case 233:
		for (AMobaUnit* U : G->EnemiesInRadius(Team, Ici, Ab.Radius)) { FMobaHit Y = H; if (U == PU[0].Get()) { Y.Pousse = 0; Y.Stun = 0; } U->TakeHit(this, Y); } PT[3] = 3 + 0.5f * (R - 1);
		if (AMobaZone* Z = AMobaZone::Pose(this, Ici, 420, PT[3], C)) { Z->Suit = this; } MobaFlux::Onde(this, St, Ici, Ab.Radius, C, true); Son(TEXT("S_Boom"), 0.8f); G->ShakeCamera(Ici, 1.f); return true;

	// ----------------------------------------------------------------- Ossian
	case 240:
	{
		PN[1] = 1; PT[1] = 10; AttackCD = 0; int32 K = 0;
		for (const TWeakObjectPtr<AMobaZone>& Z : Posees) { if (Z.IsValid() && Z->Code == KTombe && Z->Reste > 0 && FVector::Dist2D(Z->GetActorLocation(), Ici) < 900 && Combien(EPet::Revenant) < 6) { AMobaPet::Invoque(this, EPet::Revenant, Z->GetActorLocation(), 24, R); Z->Code = 0; Z->Finit(); ++K; } }
		MobaFlux::Depart(this, St, Ici, Haut3, C); Son(K ? TEXT("S_Boom") : TEXT("S_Buff"), 0.5f); return true;
	}
	case 241:
		for (int32 i = 0; i < 9; ++i) { AMobaZone::Pose(this, Sol + FVector(Ab.Radius, 0, 0).RotateAngleAxis(i * 40.f, Haut3), 45, 4.4f, C, TEXT("SM_P_Tombe"), 1, i * 40.f + 90); }
		if (AMobaZone* Z = AMobaZone::Pose(this, Sol, Ab.Radius - 10, 4.4f, C))
		{
			Z->Avance = [Rr = Ab.Radius](AMobaZone* X, float Dt) { if (X->Age < 0.4f) { return; } for (AMobaUnit* U : AMobaGameMode::Get(X)->EnemiesInRadius(X->Team, X->GetActorLocation(), Rr)) { if (U->IsStructure() || U->EnDash() || U->InarretT > 0) { continue; } const FVector D = U->GetActorLocation() - X->GetActorLocation(); const float L = D.Size2D(), Mx = Rr - 45; if (L > Mx && L < Rr + 10) { U->AddActorWorldOffset(-D.GetSafeNormal2D() * FMath::Min(L - Mx, 700 * Dt)); } } };
		}
		Son(TEXT("S_Impact"), 0.8f); return true;
	case 242: H.Suite = [M](AMobaUnit* U) { AMobaHero* X = M.Get(); if (!X) { return; } U->Marquer(X, KDeuil, 8, 1, 1); for (const TWeakObjectPtr<AMobaPet>& P : X->Compagnons) { if (P.IsValid() && !P->bDead && (P->Type == EPet::Revenant || P->Type == EPet::Dame)) { P->Proie = U; if (P->Type == EPet::Revenant && P->EdgeDist(U) < 900 && P->EdgeDist(U) > 90) { P->DashTo(U->Ground() + (P->GetActorLocation() - U->GetActorLocation()).GetSafeNormal2D() * 80, 1300, nullptr); } } } }; return false;
	case 243:
		if (AMobaPet* O = Premier(EPet::Dame)) { Compagnons.Remove(O); O->Destroy(); } AMobaPet::Invoque(this, EPet::Dame, Sol, -1, R); for (int32 i = 0; i < 1 + R && Combien(EPet::Revenant) < 6; ++i) { AMobaPet::Invoque(this, EPet::Revenant, Sol + FVector(120, 0, 0).RotateAngleAxis(i * 90.f, Haut3), 30, R); } Son(TEXT("S_Boom"), 0.8f); G->ShakeCamera(Sol, 0.8f); return true;

	// ----------------------------------------------------------------- Ormond
	case 251:
	{
		AMobaUnit* T = Vise ? Vise : this; FMobaStats B; B.Armor = B.MR = 12 + 5 * R + 0.12f * Bonus.Armor; Donne(KGarde, B, Ab.BuffDur); if (T != this) { T->Donne(KGarde, B, Ab.BuffDur); FVector D = (T->GetActorLocation() - Ici).GetSafeNormal2D(); if (AMobaUnit* E = Proche(T->GetActorLocation(), 900, true)) { D = (E->GetActorLocation() - T->GetActorLocation()).GetSafeNormal2D(); } Fonce(T->GetActorLocation() + D * 95, 900, Ab.Speed, Ab, nullptr); } Benit(T); Son(TEXT("S_Buff")); return true;
	}
	case 252:
	{
		const float Du = Ab.BuffDur + 0.25f * (R - 1); Lieux[0] = Dir; PT[2] = Du;
		if (AMobaZone* Z = AMobaZone::Pose(this, Ici, 50, Du, C)) { Z->bArrete = true; Z->Axe = N; Z->DemiLong = 150; Z->Suit = this; Z->Avance = [Dir, T = 0.f](AMobaZone* X, float Dt) mutable { X->SetActorLocation(X->GetActorLocation() + Dir * 95); if ((T -= Dt) <= 0) { T = 0.06f; for (int32 k = 0; k < 3; ++k) { MobaFlux::Sillage(X, X->Style, X->GetActorLocation() + X->Axe * FMath::FRandRange(-140.f, 140.f) + FVector(0, 0, FMath::FRandRange(20.f, 180.f)), FVector(0, 0, 1), X->Couleur, 1.2f); } } }; } Son(TEXT("S_Buff"), 0.8f); return true;
	}
	case 253: for (int32 k = 1; k <= 7; ++k) { const FVector P = Ici + Dir * k * 175; PlusTard(0.12f * k, [P, C](AMobaHero* X) { if (AMobaZone* Z = AMobaZone::Pose(X, P, 130, 4, C)) { Z->Ennemi = [](AMobaZone*, AMobaUnit* U) { U->Ralentit(0.5f, 0.7f); }; } }); } G->ShakeCamera(Ici, 1.2f); return false;

	// ----------------------------------------------------------------- Cheneval
	case 261:
		if (Vise)
		{
			const FVector D = (Vise->GetActorLocation() - Ici).GetSafeNormal2D(); const float T = FVector::Dist2D(Vise->GetActorLocation(), Ici) / Ab.Speed; IntouchT = T + 0.05f; Fonce(Vise->GetActorLocation() - D * (Vise->Radius() + 60), 700, Ab.Speed, Ab, [V, H, Ab](AMobaHero* X) { X->IntouchT = 0; if (V.IsValid() && !V->bDead && X->EdgeDist(V.Get()) < 220) { V->TakeHit(X, H); MobaFlux::Onde(X, Ab.Style, V->GetActorLocation(), 120, Ab.Color, true); X->OrderAttack(V.Get()); } });
		}
		return true;
	case 262:
	{
		bool bB = false; for (const AMobaBrush* B : G->Brushes) { if (B && B->Contains(Sol)) { bB = true; break; } } FMobaHit Y = H; if (bB) { Y.Damage *= 2; } if (Combien(EPet::Gland) >= 5) { if (AMobaPet* O = Premier(EPet::Gland)) { Compagnons.Remove(O); O->Destroy(); } }
		MobaFlux::Depart(this, St, Ici + FVector(0, 0, 60), Dir + Haut3, C); PlusTard(Ab.Delay, [Sol, Y, bB, R](AMobaHero* X) { if (AMobaPet* E = AMobaPet::Invoque(X, EPet::Gland, Sol, bB ? 50 : 30, R)) { E->Charge = Y; } }); Son(TEXT("S_Cast")); return true;
	}
	case 263: for (int32 i = -2; i <= 2; ++i) { if (AMobaProjectile* P = Trait(Ici - Dir * 60 + N * i * 170, Dir, H, Ab)) { P->bHerosSeul = true; } } Son(TEXT("S_Boom"), 0.9f); G->ShakeCamera(Ici, 1.f); return true;

	// ----------------------------------------------------------------- Arlo
	case 270:
		if (Vise)
		{
			const FMobaHit Y = H; if (AMobaProjectile* P = Fleche(MuzzleLocation(), Vise, H, Ab.Speed)) { P->Tourne = 1200; P->Touche = [M, Y, Ici](AMobaProjectile*, AMobaUnit* U) { AMobaHero* X = M.Get(); if (!X) { return; } X->Dague(U->Ground() + (U->GetActorLocation() - Ici).GetSafeNormal2D() * 190, 0.5f); X->Rebond(U, Y, 2, 420, NAME_None, nullptr); }; } Son(TEXT("S_Slash"), 0.5f);
		}
		return true;
	case 271: Dague(Ground(), 1.f); Accelere(Ab.BuffMS + 0.08f * (R - 1), Ab.BuffDur); MobaFlux::Depart(this, St, Ici + FVector(0, 0, 60), Haut3, C); Son(TEXT("S_Dash"), 0.5f); return true;
	case 272:
	{
		// Pres d'une dague, d'un ennemi ou d'un allie : le plus proche du curseur.
		FVector But = FVector::ZeroVector; float BD = 420; bool bOk = false; auto Voit = [&](const FVector& P, float Bonus1) { const float D = FVector::Dist2D(P, Where) - Bonus1; if (FVector::Dist2D(P, Ici) < Ab.Range + 80 && D < BD) { BD = D; But = P; bOk = true; } };
		for (const TWeakObjectPtr<AMobaZone>& Z : Posees) { if (Z.IsValid() && Z->Code == KDague && Z->Reste > 0) { Voit(Z->GetActorLocation(), 120); } }
		for (AMobaUnit* U : G->Units) { if (IsValid(U) && U != this && !U->bDead && !U->IsStructure() && U->Kind != EMobaKind::Ward && (U->Team == Team || U->CanBeTargetedBy(this))) { Voit(U->GetActorLocation(), U->IsHero() ? 60 : 0); } }
		if (!bOk) { Rembourse(2, TEXT("Personne à rejoindre")); return true; } const FVector Vers = (Where - But).GetClampedToMaxSize2D(130); SautEclair(But + (Vers.Size2D() > 30 ? Vers : Dir * 60), Ab.Range + 200); AttackCD = 0;
		if (AMobaUnit* T = Proche(GetActorLocation(), 260, false)) { FaceTo(T->GetActorLocation(), 0); H.bSurCoup = true; T->TakeHit(this, H); MobaFlux::Entaille(this, T->GetActorLocation() + FVector(0, 0, 30), (T->GetActorLocation() - GetActorLocation()).GetSafeNormal2D(), C, 1.2f); OrderAttack(T); } return true;
	}
	case 273: OrderStop(); CanalT = 2.5f; PN[3] = 1; PN[4] = 0; Son(TEXT("S_Slash"), 0.8f); return true;

	// ----------------------------------------------------------------- Phalene
	case 280: if (AMobaProjectile* P = Trait(Ici, Dir, H, Ab, TEXT("SM_P_LuneJouet"))) { P->bRetour = true; P->Demi = [](AMobaProjectile* X) { X->Hit.bTrue = true; X->Speed *= 1.15f; }; } Son(TEXT("S_Cast")); return true;
	case 281: Accelere(Ab.BuffMS, Ab.BuffDur); PlusTard(0.35f, [H, Ab](AMobaHero* X) { X->Lucioles(X->GetActorLocation(), H, Ab, 3, Ab.Radius); }); MobaFlux::Depart(this, St, Ici, Haut3, C); Son(TEXT("S_Buff"), 0.5f); return true;
	case 282: H.Suite = [M](AMobaUnit* U) { if (M.IsValid()) { U->Marquer(M.Get(), KDore, 3, 1, 1); } }; return false;
	case 283: PN[1] = 2; Ouvre(3, 1, 12); Fonce(Where, Ab.Range, Ab.Speed, Ab, [H, Ab](AMobaHero* X) { X->Lucioles(X->GetActorLocation(), H, Ab, 3, Ab.Radius); }); return true;

	// ----------------------------------------------------------------- Oriel
	case 290:
	{
		TArray<AMobaUnit*> Pris; for (int32 i = 0; i < 2; ++i) { if (AMobaUnit* T = Proche(Ici, Ab.Radius, false, &Pris)) { Pris.Add(T); Fleche(Ici + FVector(0, 0, 60), T, H, 1500, NAME_None, 1.f); } }
		FMobaStats B; B.AD = 6 + 4 * R; B.AP = 10 + 6 * R; for (AMobaHero* X : G->Heroes) { if (X && !X->bDead && X->Team == Team && FVector::Dist2D(X->GetActorLocation(), Ici) < 600) { X->Donne(KRefrain, B, 5); if (X != this) { MobaFlux::Depart(this, St, X->GetActorLocation(), Haut3, C); } } } MobaFlux::Onde(this, St, Ici, 300, C); Son(TEXT("S_Buff"), 0.6f); return true;
	}
	case 291:
	{
		AMobaHero* B = nullptr; for (AMobaHero* X : G->Heroes) { if (X && !X->bDead && X != this && X->Team == Team && FVector::Dist2D(X->GetActorLocation(), Ici) < Ab.Radius && (!B || Part(X) < Part(B))) { B = X; } } const float So = Ab.Heal + Ab.HealPerLevel * (R - 1) + 0.25f * AP; Soigne(this, So * (1.5f - 0.5f * Part(this))); if (B) { Soigne(B, So * (1.5f - 0.5f * Part(B))); Benit(B); }
		for (AMobaHero* X : G->Heroes) { if (X && !X->bDead && X->Team == Team && FVector::Dist2D(X->GetActorLocation(), Ici) < 550) { Protege(X, Bouclier, Ab.BuffDur); } } Benit(this); MobaFlux::Onde(this, St, Ici, 550, C); Son(TEXT("S_Buff")); return true;
	}
	case 292: for (AMobaHero* X : G->Heroes) { if (X && !X->bDead && X->Team == Team && FVector::Dist2D(X->GetActorLocation(), Ici) < Ab.Radius) { X->Accelere(Ab.BuffMS + 0.02f * (R - 1), Ab.BuffDur); MobaFlux::Depart(this, St, X->GetActorLocation(), Haut3, C); } } MobaFlux::Onde(this, St, Ici, 500, C); Son(TEXT("S_Buff"), 0.6f); return true;
	default: return HeroIdx >= 30 && Sort60(Slot, Where, Vise, H, Ab);
	}
}

// =====================================================================================
//  Deuxieme temps des sorts
// =====================================================================================
bool AMobaHero::Relance(int32 Slot, const FVector& Where, AMobaUnit* Vise)
{
	AMobaGameMode* G = GM(); const FMobaAbility& Ab = Sort(Slot); const FVector Ici = GetActorLocation(), Off(Where.X - Ici.X, Where.Y - Ici.Y, 0); const FLinearColor C = Ab.Color; TWeakObjectPtr<AMobaHero> M(this);
	auto Echange = [&](AMobaUnit* U) { if (!U || U->bDead) { return false; } const FVector P = U->GetActorLocation(); FVector Q; if (!Moba::ProjectToNav(this, P, Q, 300)) { return false; } U->SetActorLocation(Ici); HaltMove(); SetActorLocation(Q + FVector(0, 0, 94)); MobaFlux::Impact(this, Ab.Style, Ici, FVector(0, 0, 1), C, 1.4f); MobaFlux::Impact(this, Ab.Style, P, FVector(0, 0, 1), C, 1.4f); Moba::Sound(this, TEXT("S_Dash"), P, 0.7f); if (Order == EMobaOrder::Move) { OrderStop(); } return true; };
	switch (HeroIdx * 10 + Slot)
	{
	case 63: { AMobaPet* O = Premier(EPet::Ours); AMobaUnit* T = Vise && Vise->Team != Team ? Vise : Proche(Where, 320, false); if (!O || !T) { return false; } O->Proie = T; AMobaFx::Ring(this, T->GetActorLocation(), 90, C, 0.5f); return true; }
	case 71:
	{
		FVector P = Ground() + Off.GetClampedToMaxSize(Ab.Range); P.Z = Moba::FloorZ(this, P); FMobaHit H = Coup(this, 1); H.bZone = true; if (PN[0] >= 60) { const float D = H.Damage * 0.12f; H.Suite = [M, D](AMobaUnit* U) { if (M.IsValid()) { M->FrappePlus(U, D, true, true); } }; }
		if (AMobaArea* Z = GetWorld()->SpawnActor<AMobaArea>(P, FRotator::ZeroRotator)) { Z->Init(this, Ab, H); } PhaseT[1] = 0; Phase[1] = 0; FaceTo(Where, 0);
		if (AMobaUnit* U = PU[1].Get()) { PU[1] = nullptr; U->CCt[ECC::Supprime] = 0; if (!U->bDead) { U->Projette(P, FMath::Max(600.f, (float)FVector::Dist2D(P, Ici) / 0.3f)); } } else if (AMobaZone* S = PZ[0].Get()) { PZ[0] = nullptr; S->Suit = nullptr; S->Code = 0; S->Finit(); Etoile(P, 6, 0.3f); }
		Moba::Sound(this, TEXT("S_Cast"), Ici, 0.6f); return true;
	}
	case 112: if (PZ[0].IsValid()) { PZ[0]->Finit(); } PhaseT[2] = 0; return true;
	case 120: { AMobaUnit* U = PU[0].Get(); PhaseT[0] = 0; if (!U || U->bDead || RootT > 0) { return false; } const FVector D = (U->GetActorLocation() - Ici).GetSafeNormal2D(); Fonce(U->GetActorLocation() - D * 70, 1200, 1800, Ab, nullptr); return true; }
	case 141: if (!Echange(PU[1].Get())) { return false; } PhaseT[1] = 0; return true;
	case 143: if (!Echange(PU[2].Get())) { return false; } PhaseT[3] = 0; return true;
	case 223: { AMobaUnit* T = CibleSort(3, Where, Vise); if (!T || EdgeDist(T) > Ab.Range + 60) { return false; } PhaseT[3] = 0; VerdictNord(T, Coup(this, 3), Ab); return true; }
	case 283:
	{
		if (RootT > 0 || PN[1] <= 0) { return false; } if (--PN[1] <= 0) { PhaseT[3] = 0; } const FMobaHit H = Coup(this, 3); const FMobaAbility X = Ab; Fonce(Where, X.Range, X.Speed, X, [H, X](AMobaHero* Y) { Y->Lucioles(Y->GetActorLocation(), H, X, 3, X.Radius); }); return true;
	}
	default: return HeroIdx >= 30 && Relance60(Slot, Where, Vise);
	}
}

// =====================================================================================
//  Comment l'ordinateur s'en sert. Vrai : ce sort a ete examine ici ; bFait : il a ete lance.
// =====================================================================================
bool AMobaHero::BotSpecial(int32 S, AMobaHero* Foe, float D, bool& bFait)
{
	if (HeroIdx >= 30) { return Bot60(S, Foe, D, bFait); }
	AMobaGameMode* G = GM(); const FMobaAbility& Ab = Sort(S); const FVector Ici = GetActorLocation(), F = Foe->GetActorLocation(), Dir = (F - Ici).GetSafeNormal2D(); const float Moi = Part(this), Lui = Part(Foe);
	auto Va = [&](const FVector& P, AMobaUnit* T = nullptr) { bFait = CastSpell(S, P, T); return true; };
	const FVector Avant = F + Foe->GetVelocity() * FMath::FRandRange(0.25f, 0.6f), Fuite = Ici + (Home - Ici).GetSafeNormal2D() * 600;
	AMobaHero* Al = nullptr; for (AMobaHero* X : G->Heroes) { if (X && !X->bDead && X != this && X->Team == Team && EdgeDist(X) < 900 && (!Al || Part(X) < Part(Al))) { Al = X; } }
	if (PhaseT[S] > 0)
	{
		switch (HeroIdx * 10 + S)
		{
		case 71: return D < Ab.Range ? Va(Avant) : true;
		case 112: if (PZ[0].IsValid() && FVector::Dist2D(PZ[0]->GetActorLocation(), F) < Ab.Radius * 0.8f && PZ[0]->Age > 0.5f) { return Va(F); } return true;
		case 120: if (Moi > 0.45f && !G->UnderEnemyTurret(this, F)) { return Va(F); } return true;
		case 141: if ((Moi < 0.35f && PU[1].IsValid() && PU[1]->EdgeDist(Foe) > D) || (Lui < 0.4f && PU[1].IsValid() && PU[1]->EdgeDist(Foe) < D - 200)) { return Va(F); } return true;
		case 143: if (Moi < 0.3f) { return Va(F); } return true;
		case 223: if (D < Ab.Range) { return Va(F, Foe); } return true;
		case 283: if (D < 800) { return Va(Moi < 0.3f ? Fuite : F + Cote(Dir) * 200); } return true;
		default: return true;
		}
	}
	switch (HeroIdx * 10 + S)
	{
	case 71: return D < Ab.Range - 50 && (Compte(KEtoile) > 0 || Proche(Ici, 700, false)) ? Va(Ici) : true;
	case 72: if (D < Ab.Range * 0.85f && (Compte(KEtoile) > 0 || D < 260)) { return Va(F); } return true;
	case 73: return Lui < 0.55f && D < Ab.Range ? Va(F, Foe) : true;
	case 80: return D < 800 && Combien(EPet::Tourelle) < 3 ? Va(Ici + Dir * 220) : true;
	case 83: return D < 900 && Lui < 0.7f ? Va(F) : true;
	case 91: return D < 700 ? Va(Ici + Dir * 350) : true;
	case 111: return Moi < 0.7f || (Al && Part(Al) < 0.6f && Al->Order == EMobaOrder::Attack) ? Va(Al ? Al->GetActorLocation() : F) : true;
	case 121: if (Al && Part(Al) < 0.45f) { return Va(Al->GetActorLocation()); } return Moi < 0.5f ? Va(Ici) : true;
	case 123: return D < 330 ? Va(F) : true;
	case 130: if (Forme) { return D < 260 ? Va(F) : true; } return D < Ab.Range * 0.9f ? Va(Avant) : true;
	case 131: if (Forme) { return D < (Foe->Marque(this, KProie) > 0 ? 740 : 420) && Moi > 0.35f ? Va(F) : true; } return D < 700 ? Va(F + Foe->GetVelocity() * 0.7f) : true;
	case 132: if (Forme) { return D < 300 ? Va(F) : true; } if (Moi < 0.6f) { return Va(Ici, this); } return Al && Part(Al) < 0.6f ? Va(Al->GetActorLocation(), Al) : true;
	case 133: if (!Forme) { return Moi > 0.4f && ((Foe->Marque(this, KProie) > 0 && D < 760) || D < 280) ? Va(F) : true; } return (D > 620 || Moi < 0.35f) ? Va(F) : true;
	case 141: return D > 200 && D < 720 && (Cooldown[0] < 1 || Cooldown[2] < 1) ? Va(F + Dir * 90) : true;
	case 142: { bool bP = D < Ab.Radius; for (const TWeakObjectPtr<AMobaPet>& P : Compagnons) { bP |= P.IsValid() && !P->bDead && P->Type == EPet::Clone && FVector::Dist2D(P->GetActorLocation(), F) < Ab.Radius; } return bP ? Va(F) : true; }
	case 143: return Lui < 0.7f && Moi > 0.3f && D < Ab.Range && !G->UnderEnemyTurret(this, F) ? Va(F, Foe) : true;
	case 150: return D < (PN[1] >= 2 ? 900 : Ab.Range * 0.95f) ? Va(Avant) : true;
	case 151: return D < 750 && Foe->Stats.Range > 250 && Moi < 0.8f ? Va(F) : true;
	case 152: return D < Ab.Range && Foe->Marque(this, KPasse) <= 0 && Moi > 0.35f && (Lui < 0.8f || PN[1] >= 2) && !G->UnderEnemyTurret(this, F) ? Va(F, Foe) : true;
	case 153: return Foe->CCt[ECC::Air] > 0.1f && D < Ab.Range && Moi > 0.25f ? Va(F, Foe) : true;
	case 160: return PN[4] > 0 && D < 1000 && D > 250 ? Va(Avant) : true;
	case 161: if (Moi < 0.45f && D < 600 && Rank[2] > 0 && Cooldown[2] <= 0) { return Va(Ici - Dir * 480); } return D < 850 ? Va(Ici + Dir * FMath::Min(Ab.Range, FMath::Max(100.f, D - 130))) : true;
	case 162:                                                        // n'echange sa place qu'avec un pion plus loin de l'adversaire que lui
	{
		AMobaPet* B = nullptr; float BD = 1e9f; for (const TWeakObjectPtr<AMobaPet>& P : Compagnons) { if (P.IsValid() && !P->bDead && P->Type == EPet::Pion && FVector::Dist2D(P->GetActorLocation(), Ici) < Ab.Range) { const float L = FVector::Dist2D(P->GetActorLocation(), Fuite); if (L < BD) { BD = L; B = P.Get(); } } }
		return Moi < 0.5f && B && FVector::Dist2D(B->GetActorLocation(), F) > FVector::Dist2D(Ici, F) + 200 ? Va(Fuite) : true;
	}
	case 163: return D < 420 && (Moi < 0.45f || Lui < 0.5f) ? Va(F) : true;
	case 171: { const AMobaPet* P = Premier(EPet::Faucon); return P && FVector::Dist2D(P->GetActorLocation(), F) < Ab.Radius ? Va(F) : true; }
	case 172: if (Moi < 0.6f) { return Va(Ici, this); } return Al && Part(Al) < 0.65f && EdgeDist(Al) < Ab.Range ? Va(Al->GetActorLocation(), Al) : true;
	case 173: { const AMobaPet* P = Premier(EPet::Faucon); return P && FVector::Dist2D(P->GetActorLocation(), F) < 330 && Lui < 0.75f ? Va(F) : true; }
	case 180: { const bool bVeut = D > 560 && Mana > Stats.Mana * 0.35f; return bVeut != Allume[0] ? Va(F) : true; }
	case 182: return D < 650 ? Va(F + Foe->GetVelocity() * 0.6f) : true;
	case 183: return Lui < 0.4f && D > 350 ? Va(Avant) : true;
	case 190: return D < Stats.Range + 220 ? Va(Ici + (D < 330 ? -Dir : Dir * 0.5f) * 200 + Cote(Dir) * (FMath::RandBool() ? 200 : -200)) : true;
	case 192: { FVector P; const FVector W = F + Dir * 440; const bool bMur = !Moba::ProjectToNav(this, W, P, 60) || FVector::Dist2D(P, W) > 45; return D < Ab.Range && (bMur || D < 230) ? Va(F, Foe) : true; }
	case 193: return D < 750 ? Va(F) : true;
	case 200: return D < Ab.Range * 0.8f ? Va(Avant) : true;
	case 201: return D < Stats.Range + 60 ? Va(F) : true;
	case 202: return D < 750 && (Foe->Arme() || FMath::FRand() < 0.12f) && Moi < 0.9f ? Va(F) : true;
	case 203: return D < 1000 && (Lui < 0.6f || Moi < 0.35f) ? Va(F) : true;
	case 210: return D > 650 && D < 1200 && Moi > 0.6f ? Va(F) : true;
	case 212: { const float Nb = Foe->Marque(this, KVenin); return Nb >= 5 || (Nb >= 2 && Foe->HP < (Ab.Damage + Nb * (10 + 6 * Rank[2] + 0.35f * Bonus.AD)) * Foe->Passe(this, false)) ? Va(F) : true; }
	case 213: return D < Stats.Range + 280 ? Va(F) : true;
	case 220: return D < Ab.Radius ? Va(F) : true;
	case 221: return D < 260 ? Va(F) : true;
	case 223: return D < Ab.Range && Foe->HP + Foe->Shield < AbilityDamage(3) * (1 + 0.2f * Foe->Marque(this, KSaigne)) ? Va(F, Foe) : true;
	case 230: return D < 300 ? Va(F) : true;
	case 233: return D < 380 && Moi < 0.65f ? Va(F) : true;
	case 240: return D < 280 || Compte(KTombe) >= 2 ? Va(F) : true;
	case 243: return D < 900 ? Va(Ici + Dir * 200) : true;
	case 251: return Al && Part(Al) < 0.55f && EdgeDist(Al) < Ab.Range ? Va(Al->GetActorLocation(), Al) : true;
	case 252: return D < 800 && Foe->Stats.Range > 250 ? Va(F) : true;
	case 253: return D < 900 ? Va(Avant) : true;
	case 263: return D < 1100 ? Va(Avant) : true;
	case 271: return D < 550 ? Va(F) : true;
	case 272: return D < Ab.Range && Moi > 0.4f && !G->UnderEnemyTurret(this, F) ? Va(F, Foe) : true;
	case 273: return D < 400 && Lui < 0.65f ? Va(F) : true;
	case 291: return Moi < 0.75f || (Al && Part(Al) < 0.7f) ? Va(Ici) : true;
	case 292: return D > 450 || Moi < 0.35f ? Va(F) : true;
	default: return false;
	}
}

/** En voie et en jungle : ce que l'ordinateur pose ou allume sans adversaire en face. */
void AMobaHero::BotVoie(AMobaUnit* Any)
{
	if (!Any || PendingSlot >= 0 || Mana < Stats.Mana * 0.35f) { return; } const float D = EdgeDist(Any); const FVector P = Any->GetActorLocation(), Ici = GetActorLocation(), Dir = (P - Ici).GetSafeNormal2D();
	switch (HeroIdx)
	{
	case 8: if (D < 700 && Combien(EPet::Tourelle) < 3 && CanCast(0)) { CastSpell(0, Ici + Dir * 200); } break;
	case 9: if (D < 600 && Any->HP < 260 && CanCast(2)) { CastSpell(2, P, Any); } else if (D < 600 && CanCast(1) && FMath::FRand() < 0.4f) { CastSpell(1, Ici + Dir * 300); } break;
	case 13: if (Any->Kind == EMobaKind::Monster && !Forme && D < 400 && CanCast(3)) { CastSpell(3, P); } else if (Forme && D < 200) { for (int32 S : { 0, 2 }) { if (CanCast(S)) { CastSpell(S, P); break; } } } break;
	case 16: if (D < 700 && Combien(EPet::Pion) < 2 && CanCast(1)) { CastSpell(1, Ici + Dir * FMath::Min(500.f, FMath::Max(80.f, D - 60))); } break;
	case 18: { const bool bV = GM()->EnemiesInRadius(Team, P, 190).Num() >= 3 && Mana > Stats.Mana * 0.6f; if (bV != Allume[0] && CanCast(0)) { CastSpell(0, P); } break; }
	case 22: if (D < 60 && CanCast(1)) { CastSpell(1, P); } break;
	case 23: if (D < 60 && CanCast(0)) { CastSpell(0, P); } break;
	case 24: if ((D < 60 || Compte(KTombe) >= 3) && CanCast(0)) { CastSpell(0, P); } break;
	case 27: if (D < 550 && CanCast(0)) { CastSpell(0, P, Any); } break;
	default: if (HeroIdx >= 30) { Voie60(Any); } break;
	}
}
