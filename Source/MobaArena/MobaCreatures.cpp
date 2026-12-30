#include "MobaCreatures.h"
#include "MobaMarche.h"
#include "MobaMods.h"
#include "MobaBeteAnim.h"
#include "Components/SkeletalMeshComponent.h"
#include "MobaReglages.h"
#include "MobaArena.h"
#include "MobaCartes.h"
#include "MobaDomination.h"
#include "MobaFx.h"
#include "MobaParticules.h"
#include "MobaGameMode.h"
#include "MobaHero.h"
#include "MobaSon.h"
#include "MobaWorld.h"
#include "Components/CapsuleComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "NavAreas/NavArea_Null.h"

// ============================================================ Creature
AMobaCreature::AMobaCreature(const FObjectInitializer& O) : Super(O.SetDefaultSubobjectClass<UMobaMarche>(ACharacter::CharacterMovementComponentName)) {}

void AMobaCreature::Tick(float Dt)
{
	Super::Tick(Dt);
	if (Moba::Serveur()) { FMuet M; Animate(Dt); } else { Animate(Dt); }      // chaque joueur anime chez lui
}

void AMobaCreature::Animate(float Dt)
{
	const float Base = -GetCapsuleComponent()->GetUnscaledCapsuleHalfHeight();
	if (UMobaBeteAnim* B = Bete())                 // vrai squelette : le code ne fait plus que placer le corps
	{
		if (AttackAnimT > 0) { AttackAnimT = FMath::Max(0.f, AttackAnimT - Dt); }
		Corps->bPauseAnims = StaseT > 0;
		float Z = Base + HoverZ + Haut;
		if (bDead) { const float U = GetWorld()->GetTimeSeconds() - DeathTime, L = B->Duree(GesteMort()); Z = Base + HoverZ * (1 - FMath::SmoothStep(0.f, L * 0.6f, U)) - FMath::Square(FMath::Clamp((U - L - 0.5f) / 0.9f, 0.f, 1.f)) * 130.f * BaseScale; }      // le corps reste un instant, puis la terre le reprend
		Model->SetRelativeLocation(FVector(0, 0, Z)); return;
	}
	if (bDead)
	{
		const float T = FMath::Clamp((GetWorld()->GetTimeSeconds() - DeathTime) / 0.45f, 0.f, 1.f);
		Model->SetRelativeRotation(FRotator(-85.f * T * T, 0, 0));
		Model->SetRelativeScale3D(FVector(BaseScale * (1.f - 0.5f * T)));
		return;
	}
	const bool bMove = IsMovingNow();
	BobT += Dt * (bMove ? BobSpeed : 2.5f);
	WalkK = FMath::FInterpTo(WalkK, bMove ? 1.f : 0.f, Dt, 9.f);
	for (UMaterialInstanceDynamic* D : ModelMats) { if (D) { D->SetScalarParameterValue(TEXT("Phase"), BobT); D->SetScalarParameterValue(TEXT("Walk"), WalkK); } }
	float Z = bMove ? FMath::Abs(FMath::Sin(BobT)) * BobAmp : FMath::Sin(BobT) * 1.5f;
	float Roll = bMove ? FMath::Sin(BobT) * 6.f : 0.f;
	float Fwd = 0, Pitch = bMove ? -5.f : 0.f;
	if (AttackAnimT > 0)
	{
		AttackAnimT -= Dt;
		const float T = 1.f - FMath::Max(0.f, AttackAnimT) / FMath::Max(0.05f, AttackAnimDur);
		const float K = T < 0.35f ? -T / 0.35f * 0.4f : FMath::Max(0.f, 1.f - (T - 0.35f) / 0.65f);
		Fwd = K * 24.f; Pitch = -K * 22.f;
	}
	Model->SetRelativeLocation(FVector(Fwd, 0, Base + HoverZ + Z + Haut));
	Model->SetRelativeRotation(FRotator(Pitch, 0, Roll));
}

EGeste AMobaCreature::GesteMort() const { return EGeste::Mort; }

void AMobaCreature::Die(AMobaUnit* Killer)
{
	if (bDead) { return; }
	Super::Die(Killer);
	SetActorEnableCollision(false);
	GetCharacterMovement()->DisableMovement();
	if (UMobaBeteAnim* B = Bete()) { const EGeste G = GesteMort(); B->Geste(G); SetLifeSpan(B->Duree(G) + 1.4f); } else { SetLifeSpan(0.6f); }
}

// ============================================================ Sbires
AMobaMinion::AMobaMinion()
{
	Kind = EMobaKind::Minion;
	GetCapsuleComponent()->InitCapsuleSize(30.f, 50.f);
	UnitRadius = 30;
}

void AMobaMinion::Setup(EMobaMinionType InType, EMobaTeam InTeam, int32 InLane, int32 Wave, int32 InRang)
{
	Type = InType; Team = InTeam; Lane = InLane; Rang = InRang;
	const AMobaGameMode* G = GM(); const float P = G ? G->PalierSbires() : 0, Temps = G ? G->MatchTime : 0;
	auto Monte = [P](float De, float A, float Forme) { return FMath::Lerp(De, A, FMath::Pow(FMath::Min(1.f, P / 28.f), Forme)); };      // du premier palier au dernier (42 minutes)
	Stats = FMobaStats();
	switch (Type)
	{
	case EMobaMinionType::Melee: Stats.HP = Monte(465, 1550, 1.15f); Stats.AD = Monte(12, 80, 1.3f); Stats.Armor = Monte(0, 20, 1); Stats.AS = 1.25f; Stats.Range = 62; DisplayName = TEXT("Sbire combattant"); BaseScale = 1.0f; break;
	case EMobaMinionType::Caster: Stats.HP = Monte(290, 600, 1.1f); Stats.AD = Monte(22, 125, 1.25f); Stats.AS = 0.667f; Stats.Range = 490; DisplayName = TEXT("Sbire mage"); BaseScale = 0.95f; break;
	case EMobaMinionType::Siege: Stats.HP = Monte(850, 5850, 1.7f); Stats.AD = Monte(38, 126, 1.1f); Stats.AS = 1.0f; Stats.Range = 330; DisplayName = TEXT("Sbire canon"); BaseScale = 1.15f; SetUnitRadius(48); break;
	case EMobaMinionType::Super: Stats.HP = Monte(1600, 7500, 1.2f); Stats.AD = Monte(185, 480, 1.1f); Stats.Armor = 100; Stats.MR = -30; Stats.AS = 0.85f; Stats.Range = 90; DisplayName = TEXT("Super-sbire"); BaseScale = 1.55f; SetUnitRadius(55); break;
	case EMobaMinionType::Belier: Stats.HP = Monte(4600, 9500, 1); Stats.AD = Monte(150, 320, 1); Stats.Armor = 55; Stats.MR = 45; Stats.AS = 0.42f; Stats.Range = 120; DisplayName = TEXT("Bélier des écluses"); BaseScale = 1; SetUnitRadius(105); break;
	}
	Stats.MS = Temps < 840 ? 325.f : FMath::Min(425.f, 350.f + 25.f * FMath::FloorToFloat((Temps - 840) / 320.f));
	// Les premieres vagues courent jusqu'a leur voie : l'elan se perd en 25 secondes et s'efface vague apres vague.
	Elan = Temps < 840 ? FMath::Max(0.f, 111.f - 4.5f * (Wave - 1)) : 0.f; ElanT = 25;
	HP = Stats.HP; Chute = FMath::RandBool() ? 1.f : -1.f; BobT = FMath::FRandRange(0.f, 6.f);
	static const TCHAR* Names[] = { TEXT("SM_MinionMelee"), TEXT("SM_MinionCaster"), TEXT("SM_MinionSiege"), TEXT("SM_MinionSuper"), TEXT("SM_C_Belier") };
	ApplyModel(Type == EMobaMinionType::Belier && !Moba::Mesh(Names[4]) ? Names[3] : Names[(int32)Type], BaseScale);
	Model->SetBoundsScale(1.7f);                                     // un marteau leve sort du volume d'origine
	// Points d'articulation, mesures par Art/soldats.py : epaules droite et gauche, hanches.
	static const FVector EpD[] = { FVector(-1.9f, 14.3f, 89.7f), FVector(-1.9f, 13.8f, 91.2f), FVector(-44, 10, 72), FVector(-2.2f, 16.3f, 106.3f), FVector::ZeroVector };
	Os(TEXT("EpD"), EpD[(int32)Type]); Os(TEXT("EpG"), EpD[(int32)Type] * FVector(1, -1, 1));
	for (UMaterialInstanceDynamic* D : ModelMats) { if (D) { D->SetScalarParameterValue(TEXT("Os"), 1); } }
	if (UMobaBeteAnim* B = Type == EMobaMinionType::Belier ? nullptr : Bete()) { if (Type == EMobaMinionType::Siege) { B->OsRoues = { TEXT("RoueAv_G"), TEXT("RoueAv_D"), TEXT("RoueAr_G"), TEXT("RoueAr_D") }; B->OsTord = TEXT("Servant"); } else { B->OsTord = TEXT("Torse"); } }
	Avant = GetActorLocation();
}

/** Sort Promotion : le sbire grandit et tient tete a toute une vague. */
void AMobaMinion::Promeut()
{
	bPromu = true; const float P = HP / FMath::Max(1.f, Stats.HP); const int32 L = GM() ? GM()->PalierSbires() : 0;
	Stats.HP = Stats.HP * 1.5f + 400 + 45 * L; Stats.AD *= 1.75f; Stats.Armor += 40; Stats.MR += 40; Stats.AS *= 1.25f; HP = Stats.HP * FMath::Max(P, 0.8f); BaseScale *= 1.32f; UnitRadius *= 1.2f;
	Model->SetRelativeScale3D(FVector(BaseScale)); AMobaFx::Column(this, GetActorLocation(), 90, 420, FLinearColor(1, 0.8f, 0.3f), 1.f); AMobaFx::Ring(this, GetActorLocation(), 170, FLinearColor(1, 0.8f, 0.3f), 0.9f);
}

void AMobaMinion::Os(FName Nom, const FVector& V) { for (UMaterialInstanceDynamic* D : ModelMats) { if (D) { D->SetVectorParameterValue(Nom, FLinearColor(V.X, V.Y, V.Z, 0)); } } }

int32 AMobaMinion::GoldValue() const { const int32 P = GM() ? GM()->PalierSbires() : 0; switch (Type) { case EMobaMinionType::Melee: return 20; case EMobaMinionType::Caster: return 14; default: return FMath::Min(90, 50 + P); } }
int32 AMobaMinion::XPValue() const { switch (Type) { case EMobaMinionType::Melee: return 62; case EMobaMinionType::Caster: return 31; default: return 75; } }

float AMobaMinion::AttackDamageVs(const AMobaUnit* T) const
{
	if (T->IsHero()) { return Stats.AD * 0.6f; }
	if (T->IsStructure() && Type == EMobaMinionType::Belier) { return T->Kind == EMobaKind::Turret ? FMath::Max(Stats.AD, T->Stats.HP * 0.26f) : Stats.AD * 1.5f; }      // front en porte d'ecluse : quatre coups pour une tour intacte
	if (T->IsStructure()) { return Stats.AD * (Type == EMobaMinionType::Siege && T->Kind == EMobaKind::Turret ? 0.84f : 0.6f); }
	if (T->Kind == EMobaKind::Minion) { static const float Part[] = { 0.02f, 0.035f, 0.05f, 0.05f, 0.25f }; return Stats.AD + T->HP * Part[(int32)Type]; }      // une part des PV restants
	return Stats.AD;
}
float AMobaMinion::Facteur(const AMobaUnit* T, const FMobaHit& H) const { return T->Kind == EMobaKind::Minion && GM() && (int32)Team < 2 ? 1 + GM()->PousseeDegats[(int32)Team] : 1.f; }
float AMobaMinion::Reduit(float Dmg, const AMobaUnit* Src, const FMobaHit& H)
{
	// Perce-carene : les sbires qui marchent pres du porteur tiennent mieux.
	if (const AMobaGameMode* G = GM()) { for (const AMobaHero* X : G->Heroes) { const float* P = X && !X->bDead && X->Team == Team ? X->Ef(EEff::BriseCoque) : nullptr; if (P && FVector::DistSquared2D(X->GetActorLocation(), GetActorLocation()) < 1000000) { Dmg *= 1 - P[1] / 100; break; } } }
	return Src && Src->Kind == EMobaKind::Minion && GM() && (int32)Team < 2 ? FMath::Max(Dmg * 0.5f, Dmg - GM()->PousseeGarde[(int32)Team]) : Dmg;
}

void AMobaMinion::Appel(AMobaUnit* A, int32 P)
{
	if (bDead || !A || A->Kind == EMobaKind::Monster || !A->CanBeTargetedBy(this)) { return; }
	AMobaUnit* T = EngagedTarget.Get();
	if (T == A) { Prio = FMath::Min(Prio, P); AppelT = 3.f; return; }
	if (T && (P >= Prio || (T->Kind == EMobaKind::Turret && EdgeDist(T) <= Stats.Range + 20))) { return; }      // un sbire qui frappe une tour n'ecoute plus rien
	if (EdgeDist(A) > (P == 1 ? 750.f : 500.f)) { return; }
	EngagedTarget = A; Prio = P; AppelT = 3.f;
}

void AMobaMinion::TickOrders(float Dt)
{
	AMobaGameMode* G = GM();
	ThinkT -= Dt; AppelT -= Dt;
	if (ElanT > 0) { ElanT -= Dt; BuffMS = FMath::Max(0.f, Elan * ElanT / 25.f) / Stats.MS; BuffMST = 0.2f; }
	AMobaUnit* T = EngagedTarget.Get();
	if (T && (!T->CanBeTargetedBy(this) || EdgeDist(T) > Stats.Range + 500 || (T->IsHero() && AppelT <= 0 && EdgeDist(T) > Stats.Range + 60))) { T = nullptr; EngagedTarget = nullptr; Prio = 9; }
	if (ThinkT <= 0 && WindupT <= 0)
	{
		ThinkT = FMath::FRandRange(0.22f, 0.32f);
		if (!T || (AppelT <= 0 && Prio >= 6))
		{
			// Plus rien ne presse : le sbire le plus proche, sinon le batiment a portee, sinon le champion le plus proche.
			AMobaUnit* Best = nullptr; float BestS = 1e9f; int32 BestP = 9;
			for (AMobaUnit* U : G->EnemiesInRadius(Team, GetActorLocation(), 640))
			{
				if (!U->CanBeTargetedBy(this) || U->Kind == EMobaKind::Monster || U->Kind == EMobaKind::Ward) { continue; }
				const float D = EdgeDist(U); if (D > FMath::Max(500.f, Stats.Range)) { continue; }
				const int32 P = U->IsHero() ? 7 : (U->IsStructure() ? 6 : 5); const float S = D + P * 5000.f;
				if (S < BestS) { BestS = S; Best = U; BestP = P; }
			}
			if (Best) { T = Best; EngagedTarget = Best; Prio = BestP; }
		}
	}
	if (WindupT > 0 || !CanAct()) { Super::TickOrders(Dt); return; }
	if (T) { Engage(T, Dt); return; }

	const AMobaLane* L = G->GetLane(Lane);
	if (!L || L->Points.Num() < 2) { return; }
	const int32 N = L->Points.Num(); const bool bAller = (Team == EMobaTeam::Blue) != bInverse; const int32 Step = bAller ? 1 : -1;
	if (Waypoint < 0) { Waypoint = bAller ? 0 : N - 1; }
	// Avance : on saute les points deja depasses.
	FVector Seg = GetActorForwardVector();
	while (true)
	{
		const FVector P = L->WorldPoint(Waypoint);
		const int32 Next = Waypoint + Step;
		if (Next < 0 || Next >= N) { break; }
		Seg = (L->WorldPoint(Next) - P).GetSafeNormal2D();
		if (FVector::Dist2D(P, GetActorLocation()) < 260 || FVector::DotProduct((GetActorLocation() - P).GetSafeNormal2D(), Seg) > 0.3f) { Waypoint = Next; } else { break; }
	}
	// Domination : arrives devant une tour deja a leur camp, les sbires repartent vers la suivante
	if (const int32 Np = G->Points.Num(); Np > 1 && Waypoint == (bAller ? N - 1 : 0) && FVector::Dist2D(L->WorldPoint(Waypoint), GetActorLocation()) < 420)
	{
		const int32 But = bAller ? (Lane + 1) % Np : Lane;
		for (const AMobaPoint* Q : G->Points) { if (Q && Q->Rang == But && Q->Camp == Team) { Lane = bAller ? (Lane + 1) % Np : (Lane - 1 + Np) % Np; Waypoint = -1; return; } }
	}
	// Formation : les combattants de front, les mages en ligne derriere, le canon et le colosse au milieu.
	const float Cote = Type == EMobaMinionType::Melee || Type == EMobaMinionType::Caster ? ((Rang % 3) - 1) * 52.f : 0.f;
	if (RootT <= 0) { RequestMove(L->WorldPoint(Waypoint) + FVector(-Seg.Y, Seg.X, 0) * Cote, 40); } else { HaltMove(); }
}

void AMobaMinion::RejointVoie()
{
	const AMobaLane* L = GM() ? GM()->GetLane(Lane) : nullptr; if (!L) { return; }
	float B = 1e18f; for (int32 i = 0; i < L->Points.Num(); ++i) { const float D = FVector::DistSquared2D(L->WorldPoint(i), GetActorLocation()); if (D < B) { B = D; Waypoint = i; } }
}

FVector AMobaMinion::MuzzleLocation() const
{
	const FVector F = GetActorForwardVector(), D = GetActorRightVector(), B = Ground();
	if (Type == EMobaMinionType::Siege) { return B + (F * 46 + FVector(0, 0, 73)) * BaseScale; }                 // gueule du canon
	if (Type == EMobaMinionType::Caster) { return B + (F * 62 + D * 4 + FVector(0, 0, 112)) * BaseScale; }        // cristal du baton, tendu vers l'avant
	return Super::MuzzleLocation();
}

void AMobaMinion::OnAttackLaunched(AMobaUnit* T)
{
	++Coups;
	if (Type == EMobaMinionType::Super && bShown && Coups % 3 != 0)      // le marteau fend le sol (le balayage, lui, passe a mi-hauteur)
	{
		const FVector P = Ground() + GetActorForwardVector() * 95;
		MobaFlux::Onde(this, 243, P, 92, Moba::TeamColor(Team), false);
		Moba::Sound(this, TEXT("S_Impact"), GetActorLocation(), 0.35f);
	}
}

void AMobaMinion::Die(AMobaUnit* Killer)
{
	if (bDead) { return; }
	Super::Die(Killer); MobaSon::Bete(this, 'm', 0.16f);
	SetLifeSpan(Bete() ? Bete()->Duree(GesteMort()) + 0.95f : 1.7f);
}

/** Combattant : un coup d'ecu sur trois. Colosse : un balayage sur trois. */
int32 AMobaMinion::CoupSuivant() const { return Coups % 3 == 2 ? 1 : 0; }
/** A la renverse ou face contre terre, selon le hasard de chacun. */
EGeste AMobaMinion::GesteMort() const { const UMobaBeteAnim* B = Bete(); return Chute > 0 && B && B->A(EGeste::Mort2) ? EGeste::Mort2 : EGeste::Mort; }

/** Tout le corps est anime en code : la matiere fait tourner jambes, bras, buste, roues et canon autour de leurs articulations. */
void AMobaMinion::Animate(float Dt)
{
	const bool bCanon = Type == EMobaMinionType::Siege, bGrand = Type == EMobaMinionType::Super;
	const float Base = -GetCapsuleComponent()->GetUnscaledCapsuleHalfHeight(), Pas = (float)FVector::Dist2D(GetActorLocation(), Avant); Avant = GetActorLocation();
	Route += FMath::Min(Pas, 60.f);
	const bool bMove = !bDead && IsMovingNow();
	WalkK = FMath::FInterpTo(WalkK, bMove ? 1.f : 0.f, Dt, 9.f);
	if (AttackAnimT > 0) { AttackAnimT -= Dt; }
	if (UMobaBeteAnim* B = Bete())                 // squelette : pas, coups et chutes viennent des mouvements ; restent les roues, l'etourdissement et la poussiere
	{
		Corps->bPauseAnims = StaseT > 0;
		if (!bShown) { return; }
		float Z = Base + Haut;
		if (bDead) { Z -= FMath::Square(FMath::Clamp((GetWorld()->GetTimeSeconds() - DeathTime - B->Duree(GesteMort()) - 0.2f) / 0.75f, 0.f, 1.f)) * 62.f * BaseScale; }
		else
		{
			PasT += Pas; if ((bCanon || bGrand) && PasT > (bGrand ? 105 : 70)) { PasT = 0; MobaFlux::Pas(this, Ground() - GetActorForwardVector() * (bCanon ? 40 : 0), bGrand ? 1.5f : 0.9f); }
			B->Roue = FMath::Fmod(Route / (24.4f * BaseScale), 2 * UE_PI);
			B->Tord = FMath::RInterpTo(B->Tord, StunT > 0 ? FRotator(-16, 0, 6 * FMath::Sin(GetWorld()->GetTimeSeconds() * 6)) : FRotator::ZeroRotator, Dt, 9.f);
		}
		Model->SetRelativeLocation(FVector(0, 0, Z)); return;
	}
	if (!bShown) { return; }
	BobT += bMove ? FMath::Min(Pas, 60.f) * PI / (68.f * BaseScale) : Dt * 2.2f;
	const float S = FMath::Sin(BobT), C2 = FMath::Abs(FMath::Cos(BobT));
	FVector BrasD(0.05f * S, 0, 0), BrasG(-0.05f * S, 0, 0), Buste(0.02f * S, 0, bGrand ? 68.1f : 58.f), Roue(Route / (24.4f * BaseScale), 0, 0);
	float Z = 0, Fwd = 0, Pitch = 0, Roll = 0;

	if (bDead)
	{
		// Tombe en avant ou a la renverse, reste un instant, puis s'enfonce dans le sol.
		const float A = GetWorld()->GetTimeSeconds() - DeathTime, T = FMath::Clamp(A / (bGrand ? 0.65f : 0.42f), 0.f, 1.f), E = T * T, Fond = FMath::Clamp((A - 0.95f) / 0.7f, 0.f, 1.f);
		if (bCanon) { Pitch = 9 * E; Roll = Chute * 24 * E; Roue.Y = 14 * E; Z = -16 * E * BaseScale; }
		else { Pitch = Chute * 84 * E; Z = (Chute > 0 ? 9 : 14) * E * BaseScale; BrasD = FVector(-1.7f * E, 0.5f * E, 0); BrasG = FVector(-1.3f * E, -0.6f * E, 0); }
		Z -= Fond * Fond * 70 * BaseScale;
		for (UMaterialInstanceDynamic* D : ModelMats) { if (D) { D->SetScalarParameterValue(TEXT("Walk"), 0.35f * E); D->SetScalarParameterValue(TEXT("Phase"), 1.1f); } }
	}
	else
	{
		for (UMaterialInstanceDynamic* D : ModelMats) { if (D) { D->SetScalarParameterValue(TEXT("Phase"), BobT); D->SetScalarParameterValue(TEXT("Walk"), WalkK); } }
		if (bCanon)
		{
			Z = WalkK * 1.6f * FMath::PerlinNoise1D(Route * 0.05f); Pitch = WalkK * 1.5f * FMath::PerlinNoise1D(Route * 0.031f + 7); Roll = WalkK * 1.8f * FMath::PerlinNoise1D(Route * 0.027f + 31);
		}
		else
		{
			// Marche : balancier des bras, epaules opposees aux hanches, corps penche.
			const float B = bGrand ? 0.7f : 1.f;
			BrasD.X += WalkK * S * 0.30f * B; BrasG.X -= WalkK * S * 0.24f * B; Buste.Y += WalkK * S * 0.13f; Buste.X += WalkK * (0.10f + 0.04f * C2);
			Z = WalkK * C2 * (bGrand ? 5.f : 7.f) * BaseScale; Roll = WalkK * S * (bGrand ? 3.5f : 2.5f);
		}
		if (AttackAnimT > 0)
		{
			const float T = 1.f - AttackAnimT / FMath::Max(0.05f, AttackAnimDur), Th = FMath::Clamp(WindupTotal / FMath::Max(0.05f, AttackAnimDur), 0.15f, 0.6f);
			const float Leve = FMath::SmoothStep(0.f, Th * 0.62f, T) * (1 - FMath::SmoothStep(Th * 0.70f, Th * 1.02f, T));      // elan
			const float Frappe = FMath::SmoothStep(Th * 0.72f, Th * 1.04f, T) * (1 - FMath::SmoothStep(Th * 1.35f, 0.95f, T));      // coup, puis retour
			switch (Type)
			{
			case EMobaMinionType::Melee:
				if (Coups % 3 == 2)                                  // un coup sur trois : l'ecu en avant
				{
					BrasG += FVector(-0.55f * Leve - 0.75f * Frappe, 0.35f * Frappe, 0); BrasD.X -= 0.5f * Leve; Buste += FVector(-0.10f * Leve + 0.30f * Frappe, -0.30f * Leve + 0.55f * Frappe, 0); Fwd = -6 * Leve + 17 * Frappe;
				}
				else { BrasD += FVector(-2.35f * Leve + 0.40f * Frappe, -0.25f * Leve + 0.45f * Frappe, 0); BrasG.X += 0.25f * Leve; Buste += FVector(-0.16f * Leve + 0.34f * Frappe, 0.42f * Leve - 0.50f * Frappe, 0); Fwd = -4 * Leve + 13 * Frappe; }
				break;
			case EMobaMinionType::Caster:
				BrasD += FVector(-0.95f * Leve - 0.30f * Frappe, 0, 0); BrasG += FVector(-1.25f * Leve - 0.75f * Frappe, -0.45f * Leve + 0.2f * Frappe, 0); Buste += FVector(-0.18f * Leve + 0.26f * Frappe, 0.16f * Leve - 0.22f * Frappe, 0); Z += 3 * Leve; Fwd = -3 * Leve + 8 * Frappe;
				break;
			case EMobaMinionType::Siege:
				{ const float Recul = T < Th ? 0.f : FMath::Exp(-(T - Th) * 7.f); Roue.Y = 15 * Recul - 3 * Leve; Fwd = -9 * Recul; Pitch += 5.5f * Recul - 1.5f * Leve; }
				break;
			case EMobaMinionType::Super:
				BrasD += FVector(-2.55f * Leve + 0.55f * Frappe, -0.15f * Leve + 0.35f * Frappe, 0); BrasG += FVector(-2.1f * Leve + 0.25f * Frappe, 0.3f * Leve, 0); Buste += FVector(-0.22f * Leve + 0.46f * Frappe, 0.20f * Leve - 0.26f * Frappe, 0); Z += (12 * Leve - 4 * Frappe) * BaseScale; Fwd = 16 * Frappe;
				break;
			}
		}
		if (StunT > 0) { Buste.X += 0.22f; BrasD.X += 0.3f; Roll += 4 * FMath::Sin(GetWorld()->GetTimeSeconds() * 7); }
		// Traces du passage : poussiere sous les roues et les bottes de fer, fumee du canon qui vient de tirer.
		PasT += Pas;
		if ((bCanon || bGrand) && PasT > (bGrand ? 105 : 70)) { PasT = 0; MobaFlux::Pas(this, Ground() - GetActorForwardVector() * (bCanon ? 40 : 0), bGrand ? 1.5f : 0.9f); }
	}
	if (!bCanon) { Os(TEXT("BrasD"), BrasD); Os(TEXT("BrasG"), BrasG); Os(TEXT("Buste"), Buste); }
	else { Os(TEXT("Roue"), Roue); Os(TEXT("Buste"), FVector(0, 0, 500)); }
	Model->SetRelativeLocation(FVector(Fwd, 0, Base + Z + Haut));
	Model->SetRelativeRotation(FRotator(Pitch, 0, Roll));
}

// ============================================================ Monstres
AMobaMonster::AMobaMonster()
{
	Kind = EMobaKind::Monster; Team = EMobaTeam::Neutral;
	GetCapsuleComponent()->InitCapsuleSize(40.f, 60.f);
}

void AMobaMonster::Setup(EMobaMonsterType InType, AMobaCamp* InCamp, const FVector& InHome, int32 InLevel, bool bLeader)
{
	Type = InType; Camp = InCamp; Home = InHome; Level = InLevel; bCampLeader = bLeader; Team = EMobaTeam::Neutral;
	const float L = InLevel - 1;
	Stats = FMobaStats(); Stats.MS = 380;
	FString M;
	switch (Type)
	{
	case EMobaMonsterType::Wolf: Stats.HP = (bLeader ? 760 : 330) + 60 * L; Stats.AD = (bLeader ? 24 : 11) + 2.2f * L; Stats.Armor = 9; Stats.AS = 0.75f; Stats.Range = 80; M = TEXT("SM_Wolf"); BaseScale = bLeader ? 1.35f : 0.95f; UnitRadius = bLeader ? 55 : 38; DisplayName = bLeader ? TEXT("Vieux loup") : TEXT("Loup"); BobAmp = 14; break;
	case EMobaMonsterType::Golem: Stats.HP = (bLeader ? 1350 : 420) + 110 * L; Stats.AD = (bLeader ? 44 : 14) + 3.2f * L; Stats.Armor = 18; Stats.AS = 0.6f; Stats.Range = 110; M = TEXT("SM_Golem"); BaseScale = bLeader ? 1.3f : 0.7f; UnitRadius = bLeader ? 70 : 38; DisplayName = bLeader ? TEXT("Golem moussu") : TEXT("Golemite"); BobSpeed = 7; break;
	case EMobaMonsterType::Wisp: Stats.HP = (bLeader ? 720 : 260) + 50 * L; Stats.AD = (bLeader ? 22 : 10) + 2.f * L; Stats.Armor = 5; Stats.AS = 0.8f; Stats.Range = 400; M = TEXT("SM_Wisp"); BaseScale = bLeader ? 1.35f : 0.85f; UnitRadius = 40; DisplayName = bLeader ? TEXT("Grand feu follet") : TEXT("Feu follet"); HoverZ = 35; break;
	case EMobaMonsterType::Boss: Stats.HP = 3000 + 140 * L; Stats.AD = 95 + 4.5f * L; Stats.Armor = 30; Stats.MR = 40; Stats.AS = 0.55f; Stats.Range = 190; Stats.MS = 340; M = TEXT("SM_Boss"); BaseScale = 1.5f; UnitRadius = 150; DisplayName = TEXT("Filandre"); BobSpeed = 6; BobAmp = 12; break;
	case EMobaMonsterType::Gardeau: Stats.HP = 1650 + 125 * L; Stats.AD = 52 + 3.6f * L; Stats.Armor = 20; Stats.MR = 12; Stats.AS = 0.55f; Stats.Range = 130; M = TEXT("SM_C_Gardeau"); BaseScale = 1; UnitRadius = 95; Tete = 290; DisplayName = TEXT("Gardeau"); break;
	case EMobaMonsterType::Roncier: Stats.HP = 1650 + 125 * L; Stats.AD = 56 + 3.8f * L; Stats.Armor = 14; Stats.MR = 18; Stats.AS = 0.6f; Stats.Range = 125; M = TEXT("SM_C_Roncier"); BaseScale = 1; UnitRadius = 90; Tete = 270; DisplayName = TEXT("Roncier"); break;
	case EMobaMonsterType::Crapaud: Stats.HP = 1500 + 115 * L; Stats.AD = 48 + 3.4f * L; Stats.Armor = 6; Stats.MR = 26; Stats.AS = 0.62f; Stats.Range = 210; M = TEXT("SM_C_Crapaud"); BaseScale = 1; UnitRadius = 90; Tete = 200; DisplayName = TEXT("Crapaud des lueurs"); break;
	case EMobaMonsterType::Rapace: Stats.HP = (bLeader ? 820 : 300) + (bLeader ? 70 : 30) * L; Stats.AD = (bLeader ? 26 : 11) + 1.9f * L; Stats.Armor = 8; Stats.AS = 0.9f; Stats.Range = 90; Stats.MS = 420; M = TEXT("SM_C_Rapace"); BaseScale = bLeader ? 1.25f : 0.72f; UnitRadius = bLeader ? 52 : 34; Tete = bLeader ? 190 : 120; DisplayName = bLeader ? TEXT("Rapace grise") : TEXT("Rapacette"); break;
	case EMobaMonsterType::Crabe: Stats.HP = 780 + 70 * L; Stats.Armor = 30; Stats.MR = 30; Stats.MS = 250; Stats.Range = 60; M = TEXT("SM_C_Crabe"); BaseScale = 1; UnitRadius = 58; Tete = 130; DisplayName = TEXT("Crabe-lanterne"); break;
	case EMobaMonsterType::Vouivre: { Stats.HP = 3400 + 260 * L; Stats.AD = 78 + 5.f * L; Stats.Armor = 28; Stats.MR = 34; Stats.AS = 0.55f; Stats.Range = 330; M = TEXT("SM_C_Vouivre"); BaseScale = 1; UnitRadius = 175; Tete = 400;
		static const TCHAR* Noms[4] = { TEXT("Vouivre de braise"), TEXT("Vouivre d’onde"), TEXT("Vouivre de roche"), TEXT("Vouivre de vent") }; AMobaGameMode* G = GM(); const bool bVieille = G && (Moba::Miroir() ? G->Element == 4 : G->Ame(EMobaTeam::Blue) || G->Ame(EMobaTeam::Red)); if (G && !Moba::Miroir()) { G->Element = bVieille ? 4 : FMath::RandRange(0, 3); }
		if (bVieille) { Stats.HP *= 1.7f; Stats.AD *= 1.5f; BaseScale = 1.22f; UnitRadius = 205; Tete = 480; } DisplayName = bVieille ? TEXT("Vouivre ancienne") : Noms[G ? FMath::Clamp(G->Element, 0, 3) : 0]; break; }
	case EMobaMonsterType::Silure: Stats.HP = 9000 + 180 * L; Stats.AD = 190 + 6.f * L; Stats.Armor = 60; Stats.MR = 60; Stats.AS = 0.6f; Stats.Range = 420; Stats.MS = 1; M = TEXT("SM_C_Silure"); BaseScale = 1; UnitRadius = 230; Tete = 560; DisplayName = TEXT("Silure des moulins"); break;
	case EMobaMonsterType::Brumeloup: Stats.HP = (bLeader ? 980 : 330) + (bLeader ? 80 : 32) * L; Stats.AD = (bLeader ? 30 : 12) + 2.2f * L; Stats.Armor = 10; Stats.AS = 0.75f; Stats.Range = 90; Stats.MS = 420; M = TEXT("SM_C_Brumeloup"); BaseScale = bLeader ? 1.f : 0.62f; UnitRadius = bLeader ? 60 : 38; Tete = bLeader ? 180 : 120; DisplayName = bLeader ? TEXT("Brumeloup") : TEXT("Louvard"); break;
	case EMobaMonsterType::Meulier: Stats.HP = (bLeader ? 1280 : 420) + (bLeader ? 105 : 36) * L; Stats.AD = (bLeader ? 46 : 13) + 3.f * L; Stats.Armor = bLeader ? 22 : 10; Stats.AS = bLeader ? 0.58f : 0.8f; Stats.Range = bLeader ? 115 : 80; M = bLeader ? TEXT("SM_C_Meulier") : TEXT("SM_C_Meulot"); BaseScale = 1; UnitRadius = bLeader ? 82 : 38; Tete = bLeader ? 240 : 110; DisplayName = bLeader ? TEXT("Meulier") : TEXT("Meulot"); break;
	case EMobaMonsterType::Vasard: Stats.HP = 900 + 75 * L; Stats.AD = 22 + 2.6f * L; Stats.Armor = 12; Stats.MR = 12; Stats.AS = 0.7f; Stats.Range = 100; Stats.MS = 300; M = TEXT("SM_C_Vasard"); BaseScale = 1; UnitRadius = 62; Tete = 140; DisplayName = TEXT("Vasard"); break;
	case EMobaMonsterType::Belier: Stats.HP = 5200 + 210 * L; Stats.AD = 95 + 5.f * L; Stats.Armor = 45; Stats.MR = 45; Stats.AS = 0.45f; Stats.Range = 190; Stats.MS = 330; M = TEXT("SM_C_Belier"); BaseScale = 1; UnitRadius = 150; Tete = 340; DisplayName = TEXT("Bélier des écluses"); break;
	}
	const FMobaMonstreMod* Mo = MobaMods::Monstre((int32)Type);
	if (Mo)
	{
		Stats = Mo->Base; Stats.Plus(Mo->ParNiveau, L); Stats.HP = FMath::Max(20.f, Stats.HP); Stats.AS = FMath::Clamp(Stats.AS, 0.1f, 4.f); Stats.MS = FMath::Max(1.f, Stats.MS); Stats.Range = FMath::Max(50.f, Stats.Range); M = Mo->Modele; BaseScale = Mo->Echelle; UnitRadius = Mo->Rayon; Tete = Mo->Tete; DisplayName = Mo->Nom;
		if (!bLeader) { Stats.HP *= Mo->Petit; Stats.AD *= Mo->Petit; Stats.AP *= Mo->Petit; BaseScale *= 0.62f; UnitRadius *= 0.65f; Tete *= 0.65f; }
		Mods.L.Reset(); for (const FMobaRegleMod& X : Mo->Regles) { if (X.Quand != EQuand::Actif) { Mods.L.Add(&X); } } Mods.Tour = MobaMods::Tour();
	}
	if (Type == EMobaMonsterType::Rapace && !bLeader && Moba::Mesh(TEXT("SM_C_Rapaceau"))) { M = TEXT("SM_C_Rapaceau"); BaseScale = 1; Tete = 115; }
	if (!Moba::Mesh(*M)) { const bool bLoup = Type == EMobaMonsterType::Brumeloup; M = bLoup ? TEXT("SM_Wolf") : TEXT("SM_Golem"); BaseScale = bLoup ? (bLeader ? 1.35f : 0.95f) : (bLeader && Type != EMobaMonsterType::Vasard ? (Grand() ? 2.f : 1.3f) : 0.7f); }
	if (Type == EMobaMonsterType::Boss) { Tete = 420; } else if (Type == EMobaMonsterType::Golem) { Tete = 230; }
	HP = Stats.HP;
	ApplyModel(M, BaseScale);
	if (Type == EMobaMonsterType::Vouivre && GM()) { static const FLinearColor El[5] = { FLinearColor(1, 0.22f, 0.04f), FLinearColor(0.05f, 0.42f, 0.95f), FLinearColor(0.62f, 0.44f, 0.18f), FLinearColor(0.45f, 0.95f, 0.75f), FLinearColor(0.62f, 0.30f, 1.f) }; for (UMaterialInstanceDynamic* D : ModelMats) { if (D) { D->SetVectorParameterValue(TEXT("TeamColor"), El[FMath::Clamp(GM()->Element, 0, 4)]); } } }
	if (Type == EMobaMonsterType::Belier) { for (UMaterialInstanceDynamic* D : ModelMats) { if (D) { D->SetVectorParameterValue(TEXT("TeamColor"), FLinearColor(0.45f, 0.85f, 0.55f)); } } }
	if (Mo && Mo->bCouleur) { for (UMaterialInstanceDynamic* D : ModelMats) { if (D) { D->SetVectorParameterValue(TEXT("TeamColor"), Mo->Couleur); D->SetVectorParameterValue(TEXT("Accent"), Mo->Couleur); } } }
	if (Mo) { Mods.Joue(this, EQuand::Apparait, nullptr); }
}
bool AMobaMonster::Grand() const { if (const FMobaMonstreMod* Mo = MobaMods::Monstre((int32)Type)) { return Mo->bGrand; } return Type == EMobaMonsterType::Boss || Type == EMobaMonsterType::Vouivre || Type == EMobaMonsterType::Silure || Type == EMobaMonsterType::Belier; }

/** Filandre se cabre pour l'onde de choc (une attaque sur quatre), et mord le reste du temps. */
int32 AMobaMonster::CoupSuivant() const { if (Type == EMobaMonsterType::Silure) { return (AttackCount + 1) % 5 == 0 ? 2 : (AttackCount % 2); } if (Type == EMobaMonsterType::Vouivre) { return (AttackCount + 1) % 4 == 0 ? 1 : 0; } if (Type == EMobaMonsterType::Belier) { return (AttackCount + 1) % 3 == 0 ? 1 : 0; } return Type != EMobaMonsterType::Boss ? -1 : ((AttackCount + 1) % 4 == 0 ? 0 : 1); }

int32 AMobaMonster::GoldValue() const { if (const FMobaMonstreMod* Mo = MobaMods::Monstre((int32)Type)) { return bCampLeader ? Mo->Or : FMath::RoundToInt(Mo->Or * Mo->Petit * 0.5f); } switch (Type) { case EMobaMonsterType::Boss: return 150; case EMobaMonsterType::Vouivre: return 100; case EMobaMonsterType::Silure: return 300; case EMobaMonsterType::Gardeau: case EMobaMonsterType::Roncier: return 90; case EMobaMonsterType::Crapaud: return 80; case EMobaMonsterType::Crabe: return 60; case EMobaMonsterType::Rapace: return bCampLeader ? 40 : 10; case EMobaMonsterType::Golem: return bCampLeader ? 65 : 15; case EMobaMonsterType::Meulier: return bCampLeader ? 58 : 14; case EMobaMonsterType::Vasard: return 35; case EMobaMonsterType::Belier: return 120; default: return bCampLeader ? 42 : 14; } }
int32 AMobaMonster::XPValue() const { if (const FMobaMonstreMod* Mo = MobaMods::Monstre((int32)Type)) { return bCampLeader ? Mo->XP : FMath::RoundToInt(Mo->XP * Mo->Petit * 0.5f); } switch (Type) { case EMobaMonsterType::Boss: return 500; case EMobaMonsterType::Vouivre: return 320; case EMobaMonsterType::Silure: return 700; case EMobaMonsterType::Gardeau: case EMobaMonsterType::Roncier: return 210; case EMobaMonsterType::Crapaud: return 200; case EMobaMonsterType::Crabe: return 130; case EMobaMonsterType::Rapace: return bCampLeader ? 120 : 20; case EMobaMonsterType::Golem: return bCampLeader ? 230 : 50; case EMobaMonsterType::Meulier: return bCampLeader ? 180 : 40; case EMobaMonsterType::Vasard: return 85; case EMobaMonsterType::Belier: return 340; default: return bCampLeader ? 170 : 45; } }

void AMobaMonster::Aggro(AMobaUnit* On)
{
	if (bDead || bResetting || !On) { return; }
	if (Type == EMobaMonsterType::Crabe) { FuiteT = 5; return; }
	if (!EngagedTarget.IsValid()) { EngagedTarget = On; MobaSon::Bete(this, 'c', Grand() ? 0.9f : 0.35f); }
}

float AMobaMonster::TakeHit(AMobaUnit* Source, const FMobaHit& Hit)
{
	if (bResetting) { return 0; }
	const float D = Super::TakeHit(Source, Hit);
	if (Source && Camp.IsValid()) { Camp->AggroAll(Source); }
	return D;
}

/** Le Meulier se fend en mourant : deux Meulots sortent de la meule. */
void AMobaMonster::Die(AMobaUnit* Killer)
{
	const bool bFend = !bDead && Type == EMobaMonsterType::Meulier && bCampLeader; const FVector Ici = GetActorLocation();
	Super::Die(Killer); if (GetClass() == AMobaMonster::StaticClass()) { MobaSon::Bete(this, 'm', Grand() ? 1.f : 0.4f); }
	if (bFend && Camp.IsValid()) { Camp->Essaime(Ici, 2, Level, Killer); }
}

void AMobaMonster::OnAttackLaunched(AMobaUnit* Target)
{
	if (Type == EMobaMonsterType::Vouivre || Type == EMobaMonsterType::Silure)      // souffle ou coup de gueule : tout ce qui est devant
	{
		const bool bSilure = Type == EMobaMonsterType::Silure; if (++AttackCount % (bSilure ? 5 : 4) || !Target) { return; }
		const FVector A = GetActorLocation(), V = (Target->GetActorLocation() - A).GetSafeNormal2D(); static const FLinearColor El[5] = { FLinearColor(1, 0.35f, 0.08f), FLinearColor(0.1f, 0.5f, 1), FLinearColor(0.75f, 0.55f, 0.25f), FLinearColor(0.5f, 1, 0.8f), FLinearColor(0.7f, 0.4f, 1) };
		FMobaHit H; H.Damage = Stats.AD * (bSilure ? 1.4f : 1.1f); H.bMagic = true; H.bAbility = true; if (bSilure) { H.SlowPct = 0.4f; H.SlowDur = 1.5f; }
		for (AMobaUnit* U : GM()->EnemiesInRadius(EMobaTeam::Neutral, A, bSilure ? 820 : 640)) { if (FVector::DotProduct((U->GetActorLocation() - A).GetSafeNormal2D(), V) > 0.55f) { U->TakeHit(this, H); } }
		MobaFlux::Onde(this, 4, A + V * 320, bSilure ? 420 : 300, bSilure ? FLinearColor(0.2f, 0.6f, 0.5f) : El[FMath::Clamp(GM()->Element, 0, 4)], true); Moba::Sound(this, TEXT("S_Boom"), A, 0.6f); return;
	}
	if (Type == EMobaMonsterType::Belier && Target && ++AttackCount % 3 == 0)      // coup de front : tout ce qui est devant recule
	{
		const FVector A = GetActorLocation(), V = (Target->GetActorLocation() - A).GetSafeNormal2D(); FMobaHit H; H.Damage = Stats.AD * 0.9f; H.bAbility = true; H.SlowPct = 0.5f; H.SlowDur = 1.f;
		for (AMobaUnit* U : GM()->EnemiesInRadius(EMobaTeam::Neutral, A, 430)) { if (U != Target && FVector::DotProduct((U->GetActorLocation() - A).GetSafeNormal2D(), V) > 0.4f) { U->TakeHit(this, H); } }
		MobaFlux::Onde(this, 4, A + V * 210, 220, FLinearColor(0.55f, 0.75f, 0.6f), true); Moba::Sound(this, TEXT("S_Boom"), A, 0.5f); return;
	}
	if (Type != EMobaMonsterType::Boss) { return; }
	if (++AttackCount % 4 == 0)
	{
		// Attaque de zone periodique du boss.
		FMobaHit H; H.Damage = Stats.AD * 0.8f; H.bMagic = true; H.bAbility = true; H.SlowPct = 0.35f; H.SlowDur = 1.5f;
		for (AMobaUnit* U : GM()->EnemiesInRadius(EMobaTeam::Neutral, GetActorLocation(), 480)) { if (U->IsHero()) { U->TakeHit(this, H); } }
		MobaFlux::Onde(this, 4, GetActorLocation(), 480, FLinearColor(0.75f, 0.42f, 1.0f), true);
		Moba::Sound(this, TEXT("S_Boom"), GetActorLocation(), 0.7f);
	}
}

void AMobaMonster::TickOrders(float Dt)
{
	const float FromHome = FVector::Dist2D(GetActorLocation(), Home);
	if (Type == EMobaMonsterType::Crabe)      // il se promene dans la riviere, et detale quand on le frappe
	{
		FuiteT -= Dt; RetourT -= Dt; if (RetourT <= 0 && CanAct())
		{
			RetourT = FuiteT > 0 ? 0.9f : FMath::FRandRange(3.f, 6.f); FVector P = Home + FMath::VRand() * 520; FVector N;
			if (FuiteT > 0) { AMobaUnit* E = nullptr; float B = 1e9f; for (AMobaHero* H : GM()->Heroes) { if (H && !H->bDead) { const float D = FVector::Dist2D(H->GetActorLocation(), GetActorLocation()); if (D < B) { B = D; E = H; } } } if (E) { P = GetActorLocation() + (GetActorLocation() - E->GetActorLocation()).GetSafeNormal2D() * 420; if (FVector::Dist2D(P, Home) > 1100) { P = Home; } } }
			if (Moba::ProjectToNav(this, P, N)) { RequestMove(N, 30); }
		}
		return;
	}
	if (Type == EMobaMonsterType::Silure && FromHome > 1) { SetActorLocation(FVector(Home.X, Home.Y, GetActorLocation().Z)); }
	if (bResetting)
	{
		HP = FMath::Min(Stats.HP, HP + Stats.HP * 0.3f * Dt);
		// Point de retour hors du sol praticable : apres un moment sans avancer, elle est rentree, pour ne pas rester intouchable.
		if (CanMove() && !IsMovingNow()) { RetourT += Dt; } else { RetourT = 0; }
		if (FromHome < 70 || RetourT > 1.5f)
		{
			bResetting = false; HaltMove(); FVector P; if (FromHome > 400 && Moba::ProjectToNav(this, Home, P, 800)) { SetActorLocation(P + FVector(0, 0, GetCapsuleComponent()->GetScaledCapsuleHalfHeight() + 4)); }
		}
		else { RequestMove(Home, 20); }
		return;
	}
	AMobaUnit* T = EngagedTarget.Get();
	const float Leash = Grand() ? 950.f : 750.f;
	if (T && (!T->CanBeTargetedBy(this) || FromHome > Leash || FVector::Dist2D(T->GetActorLocation(), Home) > Leash + 350))
	{
		// Change de cible si un autre champion est encore la, sinon rentre.
		AMobaUnit* Other = nullptr;
		if (FromHome <= Leash) { for (AMobaUnit* U : GM()->EnemiesInRadius(EMobaTeam::Neutral, Home, 650)) { if (U->IsHero() && U != T && U->CanBeTargetedBy(this)) { Other = U; break; } } }
		EngagedTarget = Other; T = Other;
		if (!Other) { bResetting = true; RetourT = 0; AnnuleElan(); return; }
	}
	if (WindupT > 0 || !CanAct()) { Super::TickOrders(Dt); return; }
	if (T) { Engage(T, Dt); }
	else if (FromHome > 70) { RequestMove(Home, 20); }
}

// ============================================================ Batiments
AMobaStructure::AMobaStructure()
{
	Kind = EMobaKind::Turret;
	GetCapsuleComponent()->InitCapsuleSize(100.f, 200.f);
	GetCharacterMovement()->GravityScale = 0;
	GetCharacterMovement()->SetComponentTickEnabled(false);
	AutoPossessAI = EAutoPossessAI::Disabled;
	Model->SetRelativeLocation(FVector(0, 0, -200));

	Crystal = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Crystal"));
	Crystal->SetupAttachment(GetCapsuleComponent());
	Crystal->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Crystal->SetCanEverAffectNavigation(false);

	RangeRing = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("RangeRing"));
	RangeRing->SetupAttachment(GetCapsuleComponent());
	RangeRing->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	RangeRing->SetCanEverAffectNavigation(false);
	RangeRing->SetCastShadow(false);
	RangeRing->SetVisibility(false);

	Glow = CreateDefaultSubobject<UPointLightComponent>(TEXT("Glow"));
	Glow->SetupAttachment(GetCapsuleComponent());
	Glow->SetCastShadows(false);
	Glow->SetAttenuationRadius(900);
	Glow->IntensityUnits = ELightUnits::Candelas;
}

void AMobaStructure::ApplyKind()
{
	Kind = StructureKind; Team = Moba::Camp(StructureTeam);      // en ligne, chacun joue en bleu
	const bool bTurret = Kind == EMobaKind::Turret, bNexus = Kind == EMobaKind::Nexus;
	UnitRadius = bTurret ? 150 : (bNexus ? 215 : 135);
	GetCapsuleComponent()->SetCapsuleSize(FMath::Min(UnitRadius, 200.f), 200.f);
	ModelScale = bTurret ? 1.32f : 1.15f;
	ApplyModel(bTurret ? TEXT("SM_Turret") : (bNexus ? TEXT("SM_NexusBase") : TEXT("SM_InhibBase")), ModelScale);
	Crystal->EmptyOverrideMaterials(); // la carte enregistree garderait la matiere d'avant
	if (UStaticMesh* C = Moba::Mesh(TEXT("SM_Crystal"))) { Crystal->SetStaticMesh(C); }
	CrystalAt = FVector(0, 0, bTurret ? 513.f : (bNexus ? 74.f : 38.f));
	CrystalAt.Z -= 200.f;
	Crystal->SetRelativeLocation(CrystalAt);
	Crystal->SetRelativeScale3D(FVector(bTurret ? 0.80f : (bNexus ? 2.1f : 1.1f)));
	CrystalMats.Reset();
	for (int32 i = 0; i < Crystal->GetNumMaterials(); ++i)
	{
		if (UMaterialInstanceDynamic* D = Crystal->CreateDynamicMaterialInstance(i)) { D->SetVectorParameterValue(TEXT("TeamColor"), Moba::TeamColor(Team)); CrystalMats.Add(D); }
	}
	Crystal->SetVisibility(!bTurret);          // la tour tire de sa statue ; seules les sources gardent cristal et anneau
	Glow->SetRelativeLocation(CrystalAt + FVector(0, 0, bNexus ? 150 : 60));
	Glow->SetLightColor(Moba::TeamColor(Team));
	Glow->SetIntensity(bNexus ? 24 : (bTurret ? 7 : 13));
}

void AMobaStructure::OnConstruction(const FTransform& T)
{
	Super::OnConstruction(T);
	ApplyKind();
}

void AMobaStructure::BeginPlay()
{
	ApplyKind();
	Stats = FMobaStats();
	if (Kind == EMobaKind::Turret)
	{
		const bool bPont = Moba::Carte().Regle == EMobaRegle::Melee; Stats.HP = (Tier == 1 ? 2500 : (Tier == 2 ? 2900 : (Tier == 3 ? 3100 : 2700))) * (bPont ? 0.8f : 1.f); Stats.AD = Tier == 1 ? 155 : 180; Stats.AS = 0.83f; Stats.Range = TurretRange - UnitRadius - 45; Stats.Armor = 45; Stats.MR = 45;
		DisplayName = Lane < 0 ? TEXT("Tour du Nexus") : TEXT("Tour");
	}
	else if (Kind == EMobaKind::Inhibitor) { Stats.HP = 2600; Stats.HPRegen = 6; Stats.Armor = 20; DisplayName = TEXT("Inhibiteur"); }
	else { Stats.HP = 4800; Stats.HPRegen = 5; Stats.Armor = 20; DisplayName = TEXT("Nexus"); }
	HP = Stats.HP;

	// Les batiments bloquent le chemin et creusent la navigation.
	UCapsuleComponent* Cap = GetCapsuleComponent();
	Cap->SetCollisionResponseToChannel(ECC_Pawn, ECR_Block);
	Cap->SetCanEverAffectNavigation(true);
	Cap->bDynamicObstacle = true;
	Cap->SetAreaClassOverride(UNavArea_Null::StaticClass());

	if (Kind == EMobaKind::Turret)
	{
		RangeRing->SetStaticMesh(LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Plane.Plane")));
		RangeRing->SetRelativeLocation(FVector(0, 0, -190));
		RangeRing->SetRelativeScale3D(FVector(TurretRange * 2 / 100, TurretRange * 2 / 100, 1));
		if (UMaterialInterface* M = Moba::Material(TEXT("M_FxRing")))
		{
			UMaterialInstanceDynamic* D = UMaterialInstanceDynamic::Create(M, this);
			D->SetVectorParameterValue(TEXT("Color"), FLinearColor(1, 0.15f, 0.08f));
			D->SetScalarParameterValue(TEXT("Opacity"), 0.30f);
			D->SetScalarParameterValue(TEXT("Thin"), 1.f);
			RangeRing->SetMaterial(0, D);
		}
	}
	Super::BeginPlay();
}

FVector AMobaStructure::MuzzleLocation() const { return Crystal->GetComponentLocation() + FVector(0, 0, 55); }

float AMobaStructure::AttackDamageVs(const AMobaUnit* T) const
{
	const float Late = GM() ? FMath::Min(1.5f, GM()->MatchTime / 1500.f) : 0.f;
	if (T->Kind == EMobaKind::Minion)
	{
		const EMobaMinionType MT = Cast<AMobaMinion>(T)->Type;
		const float Part = MT == EMobaMinionType::Melee ? 0.45f : (MT == EMobaMinionType::Caster ? 0.70f : (MT == EMobaMinionType::Super ? 0.07f : (Tier == 1 ? 0.14f : (Tier == 2 ? 0.11f : 0.08f))));
		return T->Stats.HP * Part * (100.f + FMath::Max(0.f, T->Stats.Armor)) / 100.f;
	}
	return Stats.AD * (1 + Late) * (1 + Heat);
}

void AMobaStructure::SwitchTargetTo(AMobaUnit* A)
{
	if (Kind != EMobaKind::Turret || bDead || !A || EdgeDist(A) > Stats.Range) { return; }
	if (EngagedTarget != A) { EngagedTarget = A; WindupT = 0; }
}

void AMobaStructure::TickOrders(float Dt)
{
	if (Kind != EMobaKind::Turret) { return; }
	AMobaUnit* T = EngagedTarget.Get();
	if (T && (!T->CanBeTargetedBy(this) || EdgeDist(T) > Stats.Range)) { T = nullptr; EngagedTarget = nullptr; WindupT = 0; }
	if (!T)
	{
		AMobaUnit* Best = nullptr; float BS = 1e9f;
		for (AMobaUnit* U : GM()->EnemiesInRadius(Team, GetActorLocation(), Stats.Range + UnitRadius + 80))
		{
			if (!U->CanBeTargetedBy(this) || U->Kind == EMobaKind::Monster || EdgeDist(U) > Stats.Range) { continue; }
			float S = EdgeDist(U) + (U->IsHero() ? 5000.f : 0.f);          // canons et super-sbires d'abord, puis combattants, puis mages, les champions en dernier
			if (const AMobaMinion* M = Cast<AMobaMinion>(U)) { S += M->Type == EMobaMinionType::Melee ? 1000.f : (M->Type == EMobaMinionType::Caster ? 2000.f : 0.f); }
			if (S < BS) { BS = S; Best = U; }
		}
		T = Best; EngagedTarget = Best;
		if (AMobaHero* Q = Cast<AMobaHero>(T); Q && Q->bPlayer) { FMobaPour Pr(Q); Moba::Sound2D(this, TEXT("S_Warning"), 0.6f); }
	}
	if (WindupT > 0)
	{
		WindupT -= Dt;
		if (WindupT <= 0)
		{
			AMobaUnit* W = WindupTarget.Get();
			if (W && W->IsHero()) { Heat = LastShot == W ? FMath::Min(1.2f, Heat + 0.4f) : 0.f; } else { Heat = 0; }
			LastShot = W;
			FireAttack();
		}
		return;
	}
	if (T && AttackCD <= 0) { AttackCD += 1.f / AttackSpeed(); WindupT = 0.12f; WindupTarget = T; }
}

float AMobaStructure::TakeHit(AMobaUnit* Source, const FMobaHit& Hit)
{
	FMobaHit H = Hit;
	// Sans sbires a proximite, une tour resiste beaucoup mieux.
	if (Source && Source->IsHero() && Kind == EMobaKind::Turret && GM() && GM()->AlliedMinionsNear(Source->Team, GetActorLocation(), 900) == 0) { H.Damage *= 0.35f; }
	// Les tours sont fortifiees pendant les cinq premieres minutes.
	if (GM() && GM()->MatchTime < 300 && Moba::Carte().Regle == EMobaRegle::Classique) { H.Damage *= 0.5f; }
	return Super::TakeHit(Source, H);
}

void AMobaStructure::SetRuined(bool bRuined)
{
	const FString Base = Kind == EMobaKind::Turret ? TEXT("SM_Turret") : (Kind == EMobaKind::Nexus ? TEXT("SM_NexusBase") : TEXT("SM_InhibBase"));
	ApplyModel(bRuined && Kind == EMobaKind::Turret ? TEXT("SM_TurretRuin") : Base, ModelScale);
	Crystal->SetVisibility(!bRuined && Kind != EMobaKind::Turret);
	Glow->SetVisibility(!bRuined);
	if (HasActorBegunPlay()) { if (AMobaParticules* M = AMobaParticules::Get(this)) { M->Allume(this, !bRuined); } }
	if (Kind == EMobaKind::Turret)
	{
		// Une tour detruite libere le passage.
		GetCapsuleComponent()->SetCollisionResponseToChannel(ECC_Pawn, bRuined ? ECR_Ignore : ECR_Block);
		GetCapsuleComponent()->SetCanEverAffectNavigation(!bRuined); FMobaSol::Ici().Oublie(GetActorLocation(), GetCapsuleComponent()->GetScaledCapsuleRadius());
	}
}

void AMobaStructure::Die(AMobaUnit* Killer)
{
	if (bDead) { return; }
	Super::Die(Killer);
	SetRuined(true);
	RangeRing->SetVisibility(false);
	MobaFlux::Ruine(this, Ground(), Moba::TeamColor(Team), 420);
	AMobaFx::Column(this, GetActorLocation(), 200, 900, Moba::TeamColor(Team), 1.2f);
	Moba::Sound(this, TEXT("S_Boom"), GetActorLocation(), 1.f);
	if (AMobaGameMode* G = GM()) { G->ShakeCamera(GetActorLocation(), 1.6f); }
	if (Kind == EMobaKind::Inhibitor) { RebuildT = 300; }
}

void AMobaStructure::Tick(float Dt)
{
	Super::Tick(Dt);
	Spin += Dt * 25.f;
	if (Crystal->IsVisible() && Crystal->WasRecentlyRendered(0.5f)) { Crystal->SetRelativeLocationAndRotation(CrystalAt + FVector(0, 0, FMath::Sin(Spin * 0.05f) * (Kind == EMobaKind::Turret ? 4.f : 10.f)), FRotator(0, Spin, 0)); }      // hors de l'image, il ne tourne pour personne
	if (FlashT != FlashVu) { FlashVu = FlashT; for (UMaterialInstanceDynamic* D : CrystalMats) { if (D) { D->SetScalarParameterValue(TEXT("Flash"), FlashT); } } }

	AMobaGameMode* G = GM();
	if (!G) { return; }
	if (bDead)
	{
		if (Kind == EMobaKind::Inhibitor && G->IsPlaying() && !Moba::Miroir())
		{
			RebuildT -= Dt;
			if (RebuildT <= 0) { bDead = false; HP = Stats.HP; SetRuined(false); G->PourChacun([&](AMobaHero*, EMobaTeam Nous) { G->Announce(FString::Printf(TEXT("Un inhibiteur %s est réapparu"), Team == Nous ? TEXT("bleu") : TEXT("rouge")), Moba::TeamColor(Team)); }); }
		}
		return;
	}
	if (Kind == EMobaKind::Turret)
	{
		// Portee des tours : seulement si le joueur l'a demandee dans les reglages, et d'un trait fin.
		const AMobaHero* P = G->PlayerHero;
		RangeRing->SetVisibility(MobaOpt::Oui(EOpt::PorteeTours) && P && !P->bDead && P->Team != Team && FVector::Dist2D(P->GetActorLocation(), GetActorLocation()) < TurretRange + 420);
	}
}
