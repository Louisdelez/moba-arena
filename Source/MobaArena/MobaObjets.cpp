// Effets des objets : statistiques, attaques, sorts, defenses et actifs. Les nombres viennent de Scripts/objets.py.
#include "MobaHero.h"
#include "MobaMods.h"
#include "MobaSurvie.h"
#include "MobaEpreuve.h"
#include "MobaArena.h"
#include "MobaCartes.h"
#include "MobaCompagnons.h"
#include "MobaFx.h"
#include "MobaGameMode.h"
#include "MobaParticules.h"
#include "Components/CapsuleComponent.h"
#include "Engine/World.h"
#include "TimerManager.h"

namespace
{
	// Numeros des marques posees par les objets (voir AMobaUnit::Marquer) ; 900 et plus sont aux runes, 1000 et plus aux objets.
	enum { MRonge = 1001, MEntaille, MMaudit, MTrois, MRoi, MCiel, MEclipse, MHorizon, MChant, MMandat, MCoque, MCoeurC, MCoeurP, MTempete, MCrypte, MChojin, MOmbre };
	const FLinearColor Or(1, 0.82f, 0.4f), Bleu(0.4f, 0.75f, 1.2f), Rouge(1, 0.25f, 0.15f), Vert(0.4f, 1, 0.55f), Mauve(0.75f, 0.4f, 1.2f);
	/** Serment partage : le protege du porteur est son allie vivant le plus proche. */
	const AMobaHero* Jure(const AMobaHero* Q)
	{
		const AMobaHero* B = nullptr; float BD = 1000 * 1000; const AMobaGameMode* G = AMobaGameMode::Get(Q); if (!G) { return nullptr; }
		for (const AMobaHero* X : G->Heroes) { if (!X || X == Q || X->bDead || X->Team != Q->Team) { continue; } const float D = FVector::DistSquared2D(X->GetActorLocation(), Q->GetActorLocation()); if (D < BD) { BD = D; B = X; } } return B;
	}
}

int32 AMobaHero::NombreEn(int32 S) const { if (S == 6) { return BaliseN; } const int32 I = ObjetEn(S); const FEtat* E = I >= 0 ? Etat.Find(I) : nullptr; return E ? E->N : 0; }
int32 AMobaHero::Potions() const { int32 N = 0; for (int32 I : Items) { const FMobaItem& O = Moba::Items()[I]; if (O.Ef(EEff::Potion) || O.Ef(EEff::Gourde) || O.Ef(EEff::Biscuit)) { const FEtat* E = Etat.Find(I); N += E ? E->N : 0; } } return N; }
int32 AMobaHero::CaseEffet(EEff E) const { for (int32 s = 0; s < Items.Num(); ++s) { if (Moba::Items()[Items[s]].Ef(E) && PeutObjet(s)) { return s; } } return -1; }

/** Un objet offert (biscuit, recompense) rejoint l'inventaire s'il reste de la place. */
bool AMobaHero::Recoit(int32 I)
{
	const int32 Pile = Moba::Items()[I].Pile(); FEtat& E = Etat.FindOrAdd(I);
	if (Items.Contains(I)) { if (E.N < Pile) { ++E.N; } return true; }
	if (Items.Num() >= 6) { return false; } Items.Add(I); E.N = 1; E.CD = 0; bStats = true; return true;
}

/** Releve les effets portes : chaque effet ne compte qu'une fois, le plus fort l'emporte. */
void AMobaHero::CompteEffets()
{
	for (const float*& P : EffP) { P = nullptr; }
	for (int32 I : Items) { for (const FMobaEffet& X : Moba::Items()[I].Effets) { const float*& P = EffP[(int32)X.E]; if (!P || X.P[0] > P[0]) { P = X.P; } } }
	// Battle royale : une piece legendaire prete l'effet d'un grand objet
	if (const AMobaGameMode* G = GM(); G && G->Survie) { if (const AMobaSurvie::FCombattant* C = G->Survie->Trouve(this)) { for (int32 i = 0; i < 4; ++i) { if (C->Eq[i] < 3) { continue; } for (const FMobaEffet& X : Moba::Items()[G->Survie->ObjetLegende(this, i)].Effets) { const float*& P = EffP[(int32)X.E]; if (!P || X.P[0] > P[0]) { P = X.P; } } } } }
	bFantome = bFantomeInvo || Ef(EEff::Fantome) || EffT[(int32)EEff::Course] > 0 || TraverseT > 0;
	if (!Moba::Miroir()) { MobaMods::Reunit(this, Mods.L); Mods.Tour = MobaMods::Tour(); }
}

void AMobaHero::ObjetsStats(FMobaStats& S) const
{
	auto N = [this](EEff E) { return EffN[(int32)E]; }; auto T = [this](EEff E) { return EffT[(int32)E] > 0; };
	for (int32 I : Items) { S.Plus(Moba::Items()[I].Bonus); }
	if (const float* P = Ef(EEff::Veille)) { const float K = P[0] / 100; S.HP *= 1 + K; S.AD *= 1 + K; S.AP *= 1 + K; S.Hate *= 1 + K; }
	if (Ef(EEff::Larme)) { S.Mana += N(EEff::Larme); }
	if (const float* P = Ef(EEff::Ages)) { const float K = FMath::Min(10.f, N(EEff::Ages)) / 10; S.HP += P[0] * K; S.Mana += P[1] * K; S.AP += P[2] * K; }
	if (const float* P = Ef(EEff::ManaAP)) { S.AP += (S.Mana + Nu.Mana) * P[0] / 100; } if (const float* P = Ef(EEff::ManaAD)) { S.AD += (S.Mana + Nu.Mana) * P[0] / 100; } if (const float* P = Ef(EEff::ManaPV)) { S.HP += (S.Mana + Nu.Mana) * P[0] / 100; }
	if (const float* P = Ef(EEff::BaseAD)) { S.AD += Nu.AD * P[0] / 100; }
	if (const float* P = Ef(EEff::Gloire)) { S.AP += N(EEff::Gloire) * P[2]; if (P[1] > 20 && N(EEff::Gloire) >= 10) { S.MSPct += 0.10f; } }
	if (const float* P = Ef(EEff::BrasArmure)) { S.Armor += FMath::Min(P[1], N(EEff::BrasArmure) * P[0]); }
	S.HP += N(EEff::CoeurAcier);
	if (const float* P = Ef(EEff::Suzerain)) { S.AD += S.HP * P[0] / 100; S.AD *= 1 + 0.12f * FMath::Clamp((1 - HP / FMath::Max(1.f, Stats.HP)) / 0.7f, 0.f, 1.f); }
	if (const float* P = Ef(EEff::Orgueil)) { if (T(EEff::Orgueil)) { S.AD += P[0] + P[1] * N(EEff::Orgueil); } }
	if (const float* P = Ef(EEff::Fauve)) { S.Crit += FMath::Min(P[1], N(EEff::Fauve) * P[0]) / 100; if (T(EEff::Fauve)) { S.AS += 0.30f; } }
	if (Ef(EEff::Fureur) && T(EEff::Fureur)) { S.AS += 0.08f * N(EEff::Fureur); }
	if (Ef(EEff::Terminus) && T(EEff::Terminus)) { const float K = N(EEff::Terminus), Cl = FMath::Min(3.f, FMath::CeilToFloat(K / 2)), Ob = FMath::Min(3.f, FMath::FloorToFloat(K / 2)); S.Armor += 7 * Cl; S.MR += 7 * Cl; FMobaStats B; B.PenArm = B.PenMagPct = 0.10f * Ob; S.Plus(B); }
	if (T(EEff::Elixir)) { switch ((int32)N(EEff::Elixir)) { case 0: S.HP += 300; S.Tenacity += 0.25f; break; case 1: S.AP += 50; S.ManaRegen += Nu.ManaRegen * 0.15f; break; default: S.AD += 30; break; } }
	if (const float* P = Ef(EEff::Surtension)) { if (T(EEff::Surtension)) { S.AS += P[0] / 100; S.MSPct += P[1] / 100; } }
	if (const float* P = Ef(EEff::ForceNature)) { if (N(EEff::ForceNature) >= P[0] && T(EEff::ForceNature)) { S.MR += P[1]; S.MSPct += 0.06f; } }
	if (const float* P = Ef(EEff::Protee)) { if (CombatObjT > 5) { S.Armor *= 1 + P[0] / 100; S.MR *= 1 + P[0] / 100; } }
	if (const float* P = Ef(EEff::Faim)) { if (T(EEff::Faim)) { S.Omni += P[0] / 100; } }
	if (const float* P = Ef(EEff::Montee)) { if (P[2] > 0 && N(EEff::Montee) >= P[1]) { S.Omni += P[2] / 100; } }
	if (const float* P = Ef(EEff::Occasion)) { if (GetWorld()->GetTimeSeconds() - LastCombatTime > 5 || T(EEff::Occasion)) { S.Letalite += P[0]; } }
	if (const float* P = Ef(EEff::Aurore)) { S.SoinP += P[0] / 100 * S.ManaRegen; S.AP += P[1] * S.ManaRegen; }
	if (const float* P = Ef(EEff::FeuNoir)) { S.AP *= 1 + P[0] / 100 * FMath::Min(5.f, N(EEff::FeuNoir)); }
	if (const float* P = Ef(EEff::Coiffe)) { S.AP *= 1 + P[0] / 100; }
	S.Crit = FMath::Min(1.f, S.Crit); S.Tenacity = FMath::Min(0.8f, S.Tenacity);
}

float AMobaHero::ObjetsMS() const
{
	float V = 0; const bool bCalme = GetWorld()->GetTimeSeconds() - LastCombatTime > 5;
	if (const float* P = Ef(EEff::Marcheur)) { V += bCalme ? P[0] : 0; }
	if (const float* P = Ef(EEff::Rage)) { V += EffT[(int32)EEff::Rage] > 0 ? P[0] : 0; }
	if (const float* P = Ef(EEff::Elan)) { V += P[0] * EffN[(int32)EEff::Elan] / 100; } if (Ef(EEff::Pionnier)) { V += 20 * EffN[(int32)EEff::Pionnier] / 100; }
	if (const float* P = Ef(EEff::Cosmique)) { V += EffT[(int32)EEff::Cosmique] > 0 ? P[0] : 0; }
	return V / 340.f;
}

float AMobaHero::ObjetsFacteur(const AMobaUnit* T, const FMobaHit& H) const
{
	float F = 1; const bool bH = T->IsHero();
	if (const float* P = Ef(EEff::Jungle)) { if (T->Kind == EMobaKind::Monster) { F += P[1] / 100; } }
	if (const float* P = Ef(EEff::Montee)) { F += FMath::Min(P[1], EffN[(int32)EEff::Montee]) / 100; }
	if (const float* P = Ef(EEff::TueGeant)) { if (bH) { F += P[0] / 100 * FMath::Clamp((T->Stats.HP - Stats.HP) / 1500.f, 0.f, 1.f); } }
	if (const float* P = Ef(EEff::Optique)) { if (H.bAttaque) { F += P[0] / 100 * FMath::Clamp(EdgeDist(T) / 600.f, 0.f, 1.f); } }
	if (const float* P = Ef(EEff::FlammeOmbre)) { if ((H.bMagic || H.bTrue) && T->HP < T->Stats.HP * 0.4f) { F += P[0] / 100; } }
	if (const float* P = Ef(EEff::Horizon)) { if (T->Marque(this, MHorizon) > 0) { F += P[0] / 100; } }
	if (const float* P = Ef(EEff::Actualise)) { if (H.bAbility && EffT[(int32)EEff::Actualise] > 0) { F += P[0] / 100; } }
	if (const float* P = Ef(EEff::Chojin)) { if (H.bAbility && !H.bRune && EffT[(int32)EEff::Chojin] > 0) { F += P[0] / 100 * EffN[(int32)EEff::Chojin]; } }
	if (T->Marque(nullptr, MChant) > 0) { F += 0.10f; }
	return F;
}

/** Derniere etape avant les boucliers : defenses des objets, puis lignes de vie. */
float AMobaHero::ObjetsReduit(float D, const AMobaUnit* Src, const FMobaHit& H)
{
	const bool bH = Src && Src->IsHero();
	if (H.bAttaque) { if (const float* P = Ef(EEff::MoinsAttaque)) { D *= 1 - P[0] / 100; } if (const float* P = Ef(EEff::Bloque)) { D = FMath::Max(D * 0.6f, D - P[0]); } }
	if (H.bCrit) { if (const float* P = Ef(EEff::Granit)) { D *= 1 - P[0] / 100; } }
	if (const float* P = Ef(EEff::Celeste)) { if (bH) { if (EffetPret(EEff::Celeste, P[1])) { EffT[(int32)EEff::Celeste] = 2; } if (EffT[(int32)EEff::Celeste] > 0) { D *= 1 - P[0] / 100; } } }
	if (ReveT > 0 && bH) { D = FMath::Max(D * 0.2f, D - ReveD); ReveT = 0; }
	// Un allie qui a prete serment prend une part des coups.
	if (bH && !H.bRune) { for (AMobaHero* Q : GM()->Heroes) { const float* P = Q && Q != this && !Q->bDead && Q->Team == Team ? Q->Ef(EEff::Serment) : nullptr; if (P && Q->HP > Q->Stats.HP * 0.3f && Jure(Q) == this) { const float V = D * P[0] / 100; D -= V; Q->HP -= FMath::Min(V, Q->HP - 1); break; } } }
	if (const float* P = Ef(EEff::Sursis)) { if (bH && !H.bRune) { const float V = D * P[0] / 100; D -= V; SursisReste += V; } }
	// Lignes de vie : le bouclier se leve avant que le coup ne porte.
	const float Apres = HP + Shield - D;
	if (Apres < Stats.HP * 0.3f && D > 1)
	{
		if (const float* P = Ef(EEff::LigneVie))
		{
			const int32 G = (int32)P[2]; if ((G != 1 || H.bMagic) && EffetPret(EEff::LigneVie, 90)) { Protege(this, G == 2 ? Bonus.HP * P[0] / 100 : (G == 3 ? Stats.Mana * P[1] / 100 + 100 : Par(P[0], P[1])), G == 2 ? 4.5f : 3.f, G == 1); AMobaFx::Ring(this, GetActorLocation(), 130, G == 1 ? Mauve : Rouge, 0.8f); }
		}
		if (const float* P = Ef(EEff::Harnais)) { if (EffetPret(EEff::Harnais, 120)) { RegainT = 5; RegainPS = Par(P[0], P[1]) / 5; FMobaStats B; B.Tenacity = 0.25f; Donne(1101, B, 5); AMobaFx::Column(this, GetActorLocation(), 70, 320, Vert, 0.8f); } }
	}
	return D;
}

/** Effets qui partent a chaque attaque qui porte, et avec les sorts qui comptent comme une attaque. K : force. */
void AMobaHero::EffetsAttaque(AMobaUnit* T, float K, const FMobaHit& H)      // un effet constant ajoute ici s'ajoute aussi dans CoupPrevu
{
	if (!T || T->bDead) { return; }
	const bool bH = T->IsHero(), bB = T->IsStructure(); const FVector P0 = T->GetActorLocation(); AMobaGameMode* G = GM();
	auto N = [this](EEff E) -> float& { return EffN[(int32)E]; };
	auto Autour = [&](float D, float R) { for (AMobaUnit* U : G->EnemiesInRadius(Team, P0, R)) { if (U != T && !U->IsStructure()) { FrappePlus(U, D, false); } } MobaFlux::Entaille(this, P0 + FVector(0, 0, 10), GetActorForwardVector(), Rouge, 1.3f); };
	float Phys = 0, Mag = 0;
	if (const float* P = Ef(EEff::CoupPhys)) { Phys += P[0]; } if (const float* P = Ef(EEff::CoupMag)) { Mag += P[0]; } if (const float* P = Ef(EEff::DentNachor)) { Mag += P[0] + Stats.AP * P[1] / 100; } if (EncensT > 0) { Mag += EncensD; }
	if (const float* P = Ef(EEff::RoiDechu)) { if (!bB) { Phys += FMath::Min(T->HP * P[Def().bRanged ? 1 : 0] / 100, bH ? 1e9f : 100.f); if (bH && T->Marquer(this, MRoi, 6, 1, 3) >= 3 && EffetPret(EEff::RoiDechu, 15)) { T->Demarquer(this, MRoi); T->Ralentit(0.3f, 1); Accelere(0.3f, 1.5f); } } }
	if (const float* P = Ef(EEff::Fureur)) { EffT[(int32)EEff::Fureur] = 3; float& F = N(EEff::Fureur); if (F < 4) { ++F; bStats = true; } Mag += P[0]; }
	if (const float* P = Ef(EEff::Terminus)) { EffT[(int32)EEff::Terminus] = 5; float& F = N(EEff::Terminus); if (F < 6) { ++F; bStats = true; } Mag += P[0]; }
	if (const float* P = Ef(EEff::Titan)) { Phys += Stats.HP * P[1] / 100; if (!bB) { Autour(Stats.HP * 0.03f * (Def().bRanged ? 0.5f : 1.f), 260); } if (N(EEff::Titan) > 0) { N(EEff::Titan) = 0; Phys += Stats.HP * 0.04f; Autour(Stats.HP * 0.09f, 380); } }
	if (const float* P = Ef(EEff::Trois)) { if (T->Marquer(this, MTrois, 3) >= 3) { T->Demarquer(this, MTrois); Phys += Par(P[0], P[1]) * (Def().bRanged ? 0.8f : 1.f) * (1 + 0.75f * (1 - T->HP / FMath::Max(1.f, T->Stats.HP))); MobaFlux::Impact(this, 0, P0 + FVector(0, 0, 30), FVector(0, 0, 1), Or, 1.f); } }
	if (const float* P = Ef(EEff::Couperet)) { if (!bB) { Autour(Stats.AD * P[0] / 100 * (Def().bRanged ? 0.5f : 1.f), 330); } }
	if (const float* P = Ef(EEff::Energie))
	{
		float& E = N(EEff::Energie);
		if (E >= 100)
		{
			E = 0; const int32 G2 = (int32)P[1]; Mag += P[0]; MobaFlux::Foudre(this, P0 + FVector(0, 0, 320), P0, G2 == 3 ? Rouge : Or);
			if (G2 == 1) { Accelere(0.45f, 1.5f); } else if (G2 == 3) { T->Ralentit(0.99f, 0.75f); }
		}
		else { E = FMath::Min(100.f, E + 6 + (G && Ef(EEff::Statique) ? 0 : 0)); }
	}
	if (const float* P = Ef(EEff::Statique))
	{
		float& E = N(EEff::Statique); if (E <= 0 && EffCD[(int32)EEff::Statique] <= 0) { E = 3; EffetPret(EEff::Statique, 10); }
		if (E > 0) { --E; AMobaUnit* De = T; int32 k = 0; for (AMobaUnit* U : G->EnemiesInRadius(Team, P0, 480)) { if (U->IsStructure() || k++ >= (int32)P[1]) { continue; } MobaFlux::Foudre(this, De->GetActorLocation() + FVector(0, 0, 40), U->GetActorLocation() + FVector(0, 0, 30), Bleu); FrappePlus(U, P[0] * (U->IsHero() ? 1.f : 1.4f), true); De = U; } }
	}
	if (const float* P = Ef(EEff::LameSort))
	{
		if (EffT[(int32)EEff::LameSort] > 0)
		{
			EffT[(int32)EEff::LameSort] = 0; EffCD[(int32)EEff::LameSort] = 1.5f; const int32 G2 = (int32)P[2];
			(G2 == 1 || P[1] > 0 ? Mag : Phys) += Nu.AD * P[0] / 100 + Stats.AP * P[1] / 100; MobaFlux::Impact(this, 0, P0 + FVector(0, 0, 25), GetActorForwardVector(), Bleu, 1.1f);
			if (G2 == 1) { Heal((Nu.AD * 0.4f + Stats.AP * 0.1f) * FacteurSoin(this)); Phys += Stats.AD * 0.5f; }
			else if (G2 == 2) { MobaFlux::Onde(this, 6, P0, 240, Bleu); for (AMobaUnit* U : G->EnemiesInRadius(Team, P0, 240)) { U->Ralentit(0.25f, 1.5f); if (U != T) { FrappePlus(U, Nu.AD * P[0] / 200, false); } } }
			else if (G2 == 3) { Mana = FMath::Min(Stats.Mana, Mana + 25 + 0.02f * Stats.Mana); }
			else if (G2 == 4) { T->Marquer(nullptr, MChant, 5, 1, 1); }
		}
	}
	if (const float* P = Ef(EEff::Elan)) { float& E = N(EEff::Elan); if (E > 0) { Phys += P[1] * E / 100 + Nu.AD * 0.6f * E / 100; if (E >= 100 && !Def().bRanged) { T->Ralentit(0.5f, 1); } E = 0; } }
	if (const float* P = Ef(EEff::Pionnier)) { float& E = N(EEff::Pionnier); if (E >= 100 && !bB) { T->Ralentit(P[0] / 100, 1); Phys += 40 + Nu.AD; } E = 0; }
	if (bH && Ef(EEff::CoeurAcier) && T->Marque(this, MCoeurP) >= 3) { const float* P = Ef(EEff::CoeurAcier); T->Demarquer(this, MCoeurP); T->Marquer(this, MCoeurC, 30); const float D = P[0] + Stats.HP * P[1] / 100; Phys += D; N(EEff::CoeurAcier) += D * 0.10f; bStats = true; MobaFlux::Onde(this, 4, P0, 170, Rouge); Moba::Sound(this, TEXT("I_acier"), P0, 0.4f); }
	if (const float* P = Ef(EEff::BriseCoque)) { if (bH || bB) { if (T->Marquer(this, MCoque, 8, 1, 5) >= 5) { T->Demarquer(this, MCoque); Phys += Nu.AD * P[0] / 100 + Stats.HP * 0.05f; MobaFlux::Impact(this, 4, P0, GetActorForwardVector(), Or, 1.4f); } } }
	if (const float* P = Ef(EEff::Bastion)) { if (T->Kind == EMobaKind::Turret && EffT[(int32)EEff::Bastion] > 0) { EffT[(int32)EEff::Bastion] = 0; FrappePlus(T, P[0] + Bonus.AD, false, true); } }
	if (const float* P = Ef(EEff::VieCoup)) { Heal(P[0], false); }
	if (const float* P = Ef(EEff::Vivacite)) { for (int32 i = 0; i < 3; ++i) { Cooldown[i] *= 1 - P[0] / 100; } }
	if (Ef(EEff::Rage)) { EffT[(int32)EEff::Rage] = 2; }
	if (const float* P = Ef(EEff::Fauve)) { float& F = N(EEff::Fauve); if (F * P[0] < P[1]) { ++F; bStats = true; } if (bH && EffetPret(EEff::Fauve, 40)) { EffT[(int32)EEff::Fauve] = 6; bStats = true; } EffCD[(int32)EEff::Fauve] -= H.bCrit ? 2 : 1; }
	if (ReveC > 0 && bH) { Mag += ReveC; ReveC = 0; }
	if (Phys > 0) { FrappePlus(T, Phys * K, false); } if (Mag > 0) { FrappePlus(T, Mag * K, true); }
	// Rage fantome : une attaque sur trois declenche deux fois ses effets.
	if (Ef(EEff::Fureur) && N(EEff::Fureur) >= 4 && !bRond) { static const int32 Tour = (int32)EEff::Premier; if (++EffN[Tour] >= 3) { EffN[Tour] = 0; bRond = true; EffetsAttaque(T, K, H); bRond = false; } }
}

/** Memes calculs que TakeHit et EffetsAttaque, sans rien declencher. Le hasard (critiques) et les coups comptes n'y sont pas : ce qui est promis est toujours tenu. */
float AMobaHero::CoupPrevu(const AMobaUnit* T) const
{
	if (!T || T->bInvulnerable || CCt[ECC::Aveugle] > 0) { return 0; }
	const bool bB = T->IsStructure(); FMobaHit H, R; H.Damage = AttackDamageVs(T); H.bAttaque = true; R.bRune = true; R.bAbility = !bB; float Phys = 0, Mag = 0;
	if (HeroIdx == 16 && !bB)      // ses pions frappent a sa place
	{
		int32 N = 0; for (const TWeakObjectPtr<AMobaPet>& P : Compagnons) { if (P.IsValid() && !P->bDead && P->Type == EPet::Pion && !P->bVole && P->EdgeDist(T) <= P->Stats.Range && FVector::Dist2D(P->GetActorLocation(), GetActorLocation()) <= 1000) { ++N; } }
		if (N) { H.Damage = Par(58, 160) + 14 * Rank[1] + 0.6f * Stats.AP; H.bMagic = H.bAbility = true; H.bAttaque = false; H.Sort = 1; }
	}
	if (HeroIdx == 39 && !bB) { for (const TWeakObjectPtr<AMobaPet>& P : Compagnons) { if (P.IsValid() && !P->bDead && P->Type == EPet::Pantin && !P->bVole && P->EdgeDist(T) < 330) { Mag += Par(14, 110) + 0.25f * Stats.AP; break; } } }      // son pantin frappe avec elle
	if (HeroIdx == 17 && !bB) { Mag += Par(8, 50) + 0.15f * Stats.AP; }
	if (HeroIdx == 18 && Allume[0] && Mana >= 20) { H.Damage *= 1.1f; } if (HeroIdx == 66 && Forme && PN[0] > 0 && PT[0] > 0) { H.Damage *= 0.85f + 0.06f * Rank[1]; }
	if (H.bAttaque)
	{
		if (const float* P = Ef(EEff::CoupPhys)) { Phys += P[0]; } if (const float* P = Ef(EEff::CoupMag)) { Mag += P[0]; } if (const float* P = Ef(EEff::DentNachor)) { Mag += P[0] + Stats.AP * P[1] / 100; }
		if (const float* P = Ef(EEff::Fureur)) { Mag += P[0]; } if (const float* P = Ef(EEff::Terminus)) { Mag += P[0]; } if (const float* P = Ef(EEff::Titan)) { Phys += Stats.HP * P[1] / 100; }
		if (const float* P = Ef(EEff::Energie)) { if (EffN[(int32)EEff::Energie] >= 100) { Mag += P[0]; } }
		if (const float* P = Ef(EEff::LameSort)) { if (EffT[(int32)EEff::LameSort] > 0.1f) { const int32 G2 = (int32)P[2]; (G2 == 1 || P[1] > 0 ? Mag : Phys) += Nu.AD * P[0] / 100 + Stats.AP * P[1] / 100; if (G2 == 1) { Phys += Stats.AD * 0.5f; } } }
	}
	float D = H.Damage * Facteur(T, H) * T->Passe(this, H.bMagic);
	if (const float* P = Ef(EEff::RoiDechu)) { if (!bB && H.bAttaque) { Phys += FMath::Min(FMath::Max(0.f, T->HP - D) * P[Def().bRanged ? 1 : 0] / 100, T->IsHero() ? 1e9f : 100.f); } }      // sur la vie qui reste
	if (Phys > 0 || Mag > 0) { D += (Phys * T->Passe(this, false) + Mag * T->Passe(this, true)) * Facteur(T, R); }
	D *= Moba::Carte().KDegats * (bBossBuff ? 1.15f : 1.f) * (Crest == EMobaBuff::Ember ? 1.08f : 1.f); if (FaibleT > 0) { D *= 1 - (Moba::Miroir() ? FMath::Max(Faible, 0.25f) : Faible); }
	return T->Kind == EMobaKind::Minion ? const_cast<AMobaUnit*>(T)->Reduit(D, this, H) : D;
}

/** Ralentir ou immobiliser un champion. */
void AMobaHero::ObjetsImmobilise(AMobaUnit* T, bool bFige)
{
	AMobaGameMode* G = GM();
	if (Ef(EEff::Mandat)) { T->Marquer(this, MMandat, 4, 1, 1); }
	if (const float* P = Ef(EEff::HiverBouclier)) { if (EffetPret(EEff::HiverBouclier, 8)) { Protege(this, P[0] + Mana * 0.05f, 3); } }
	if (const float* P = Ef(EEff::Flutes)) { if (EffetPret(EEff::Flutes, 1)) { for (AMobaHero* H : G->Heroes) { if (H && !H->bDead && H->Team == Team && FVector::Dist2D(H->GetActorLocation(), GetActorLocation()) < 1000) { H->Accelere(P[0] / 100, 4); H->Cadence(P[1] / 100, 4); } } MobaFlux::Onde(this, 5, GetActorLocation(), 300, Or); } }
	if (const float* P = Ef(EEff::Traineau)) { if (EffetPret(EEff::Traineau, P[1])) { Heal(P[0]); Accelere(0.2f, 3); AMobaHero* B = nullptr; for (AMobaHero* H : G->Heroes) { if (H && H != this && !H->bDead && H->Team == Team && FVector::Dist2D(H->GetActorLocation(), GetActorLocation()) < 1200 && (!B || H->HP / H->Stats.HP < B->HP / B->Stats.HP)) { B = H; } } if (B) { B->Heal(P[0]); B->Accelere(0.2f, 3); AMobaFx::Column(this, B->GetActorLocation(), 60, 260, Bleu, 0.7f); } } }
}

void AMobaHero::ObjetsCoup(AMobaUnit* T, float Total, const FMobaHit& H)
{
	AMobaGameMode* G = GM(); const bool bH = T->IsHero(), bB = T->IsStructure(), bSort = H.bAbility && !H.bRune; const FVector P0 = T->GetActorLocation();
	// Vol de vie : attaques ; omnivampirisme : tout, moins sur les zones et les compagnons.
	float Vie = 0; if (H.bAttaque || H.bSurCoup) { Vie += Total * Stats.LifeSteal; } if (Stats.Omni > 0 && !bB) { Vie += Total * Stats.Omni * (H.bZone || H.bFamilier ? 0.33f : 1.f); }
	if (EffT[(int32)EEff::Elixir] > 0 && EffN[(int32)EEff::Elixir] == 2 && bH && !H.bMagic) { Vie += Total * 0.12f; }
	if (Vie > 0) { const float Trop = HP + Vie - Stats.HP; Heal(Vie, false); if (const float* P = Ef(EEff::SangTrop)) { if (Trop > 0 && Shield < Par(P[0], P[1])) { AddShield(FMath::Min(Trop, Par(P[0], P[1]) - Shield), 20); } } }
	if (bB) { if (H.bAttaque) { EffetsAttaque(T, 1, H); } return; }
	if (bH) { CombatObjT = FMath::Max(CombatObjT, 0.01f); EffT[(int32)EEff::ManaCombat] = 10; }
	if (bH) { for (AMobaHero* Q : G->Heroes) { const float* P = Q && Q != this && !Q->bDead && Q->Team == Team ? Q->Ef(EEff::Serment) : nullptr; if (P && Jure(Q) == this) { Q->Heal(Total * P[1] / 100, false); } } }
	if (bH && PotionT > 0 && PotionId == 40 && (H.bAttaque || bSort)) { T->BruleId(this, 1040, Par(15, 45), 3, false); }      // Fiole trouble

	// Marques qui grandissent a chaque coup
	if (!H.bTrue && !H.bMagic) { if (const float* P = Ef(EEff::Entaille)) { const float N = T->Marquer(this, MEntaille, 6, 1, P[1]); T->BriseArm = FMath::Max(T->BriseArmT > 0 ? T->BriseArm : 0.f, N * P[0] / 100); T->BriseArmT = 6; } }
	if (H.bMagic) { if (const float* P = Ef(EEff::SangMaudit)) { if (bH) { const float N = T->Marquer(this, MMaudit, 6, 1, P[1]); T->BriseRM = FMath::Max(T->BriseRMT > 0 ? T->BriseRM : 0.f, N * P[0] / 100); T->BriseRMT = 6; } } }
	for (int32 I : Items) { if (const float* P = Moba::Items()[I].Ef(EEff::Plaie)) { if (H.bMagic == (P[0] > 0)) { T->SoinT = FMath::Max(T->SoinT, 3.f); } } }
	if (Ef(EEff::RongeBouclier)) { T->Marquer(nullptr, MRonge, 3, 1, 1); for (FBouclier& B : T->Boucliers) { if (T->Marquer(this, MRonge, 3, 1, 9) <= 1) { B.V *= 0.5f; } } }
	if (H.bAttaque || H.bSurCoup) { EffetsAttaque(T, H.bSurCoup && !H.bAttaque ? 1.f : 1.f, H); if (T->bDead) { return; } }

	if (bSort)
	{
		for (int32 I : Items) { if (const float* P = Moba::Items()[I].Ef(EEff::Brulure)) { const float D = P[0] + FMath::Min(T->Stats.HP * P[1] / 100, bH ? 1e9f : 60.f); T->BruleId(this, 1000 + I, D * (T->Kind == EMobaKind::Monster ? 2.f : 1.f), 3, false); } }
		if (const float* P = Ef(EEff::SortLent)) { T->Ralentit(P[0] / 100, 1); }
		if (const float* P = Ef(EEff::Rancune)) { if (T->HP < T->Stats.HP * 0.5f) { T->Ralentit(P[0] / 100, 1); } }
		if (const float* P = Ef(EEff::Larme)) { float& N = EffN[(int32)EEff::Larme]; if (N < P[1] && EffetPret(EEff::Larme, 1.5f)) { N = FMath::Min(P[1], N + P[0] * (bH ? 2 : 1)); bStats = true; } }
		if (const float* P = Ef(EEff::Echo)) { if (EffetPret(EEff::Echo, P[1])) { int32 K = 0; FrappePlus(T, P[0] + 0.05f * Stats.AP, true); for (AMobaUnit* U : G->EnemiesInRadius(Team, P0, 550)) { if (U != T && !U->IsStructure() && K++ < 2) { MobaFlux::Foudre(this, P0 + FVector(0, 0, 40), U->GetActorLocation() + FVector(0, 0, 30), Bleu); FrappePlus(U, (P[0] + 0.05f * Stats.AP) * 0.75f, true); } } } }
		if (bH)
		{
			if (Ef(EEff::Cosmique)) { EffT[(int32)EEff::Cosmique] = 4; }
			if (Ef(EEff::Horizon) && FVector::Dist2D(GetActorLocation(), P0) > 600) { T->Marquer(this, MHorizon, 6, 1, 1); T->VuT = FMath::Max(T->VuT, 6.f); }
			if (Ef(EEff::Chojin)) { float& N = EffN[(int32)EEff::Chojin]; N = EffT[(int32)EEff::Chojin] > 0 ? FMath::Min(4.f, N + 1) : 1; EffT[(int32)EEff::Chojin] = 6; }
			if (const float* P = Ef(EEff::Malveillance)) { if (H.Sort == 3 && EffetPret(EEff::Malveillance, 3)) { const float RM = P[0]; if (AMobaZone* Z = AMobaZone::Pose(this, P0, 250, 3, Mauve)) { Z->Ennemi = [RM](AMobaZone* Me, AMobaUnit* U) { if (AMobaHero* M = Cast<AMobaHero>(Me->Source.Get())) { M->FrappePlus(U, 15 + 0.012f * M->Stats.AP, true); U->BriseRM = FMath::Max(U->BriseRMT > 0 ? U->BriseRM : 0.f, RM / FMath::Max(20.f, U->Stats.MR)); U->BriseRMT = 1; } }; } } }
			if (const float* P = Ef(EEff::Zak)) { if (EffetPret(EEff::Zak, P[1])) { MobaFlux::Onde(this, 9, P0, 220, Mauve); for (AMobaUnit* U : G->EnemiesInRadius(Team, P0, 220)) { if (!U->IsStructure()) { FrappePlus(U, P[0] + 0.2f * Stats.AP + U->Stats.HP * 0.03f, true); } } } }
			if (EffT[(int32)EEff::Elixir] > 0 && EffN[(int32)EEff::Elixir] == 1 && EffCD[(int32)EEff::Elixir] <= 0) { EffCD[(int32)EEff::Elixir] = 5; FrappePlus(T, 25, true, true); }
		}
	}
	if (bH && !H.bRune)
	{
		if (const float* P = Ef(EEff::Mouramana)) { FrappePlus(T, Stats.Mana * P[0] / 100 * (H.bAttaque ? 1.f : 2.2f), false); }
		if (const float* P = Ef(EEff::Premier)) { if (EffetPret(EEff::Premier, P[1])) { FrappePlus(T, P[0], true); MobaFlux::Impact(this, 0, P0 + FVector(0, 0, 30), FVector(0, 0, 1), Bleu, 1.f); } else if (H.bAttaque) { EffCD[(int32)EEff::Premier] -= 1; } }
		if (const float* P = Ef(EEff::Tempete)) { if (T->Marquer(this, MTempete, 2.5f, Total) >= T->Stats.HP * 0.25f && EffetPret(EEff::Tempete, P[1])) { Accelere(0.35f, 1.5f); MobaFlux::Foudre(this, P0 + FVector(0, 0, 500), P0, Bleu); FrappePlus(T, P[0] + 0.15f * Stats.AP, true); } }
		if (const float* P = Ef(EEff::Eclipse)) { if (T->Marquer(this, MEclipse, 2) >= 2 && EffetPret(EEff::Eclipse, 6)) { T->Demarquer(this, MEclipse); const float K = Def().bRanged ? 0.5f : 1.f; FrappePlus(T, T->Stats.HP * P[0] / 100 * (Def().bRanged ? 0.65f : 1.f), false); Protege(this, (P[1] + 0.4f * Bonus.AD) * K, 2); } }
		if (const float* P = Ef(EEff::CielFendu)) { if (H.bAttaque && T->Marque(this, MCiel) <= 0) { T->Marquer(this, MCiel, 8); Heal(Nu.AD * P[0] / 100 + (Stats.HP - HP) * P[1] / 100); } }
		if (Ef(EEff::Helia)) { float& N = EffN[(int32)EEff::Helia]; if (EffCD[(int32)EEff::Helia] <= 0) { N = FMath::Min(2.f, N + 1); EffCD[(int32)EEff::Helia] = 0.8f; } }
		if (Ef(EEff::Quete) && EffCD[(int32)EEff::Quete] <= 0) { EffCD[(int32)EEff::Quete] = 7; EffN[(int32)EEff::Quete] += 28; GainGold(28, true); }
		if (const float* P = Ef(EEff::Jungle)) { if (JungleN >= 40 && P[0] == 0) { T->Ralentit(0.3f, 1.5f); T->BruleId(this, 1090, T->Stats.HP * 0.03f, 3, false); } }
		if (H.SlowDur > 0 || H.Fige()) { ObjetsImmobilise(T, H.Fige()); }
		if (Ef(EEff::Crypte)) { T->Marquer(this, MCrypte, 4, 1, 1); }
	}
	// La marque du Mandat eclate sous le coup d'un allie.
	if (bH) { for (AMobaHero* Q : G->Heroes) { if (Q && Q != this && Q->Team == Team && T->Marque(Q, MMandat) > 0) { T->Demarquer(Q, MMandat); if (const float* P = Q->Ef(EEff::Mandat)) { Q->FrappePlus(T, T->Stats.HP * P[0] / 100, true); MobaFlux::Impact(this, 0, P0 + FVector(0, 0, 40), FVector(0, 0, 1), Or, 1.4f); } } } }
	if (T->Kind == EMobaKind::Monster && Ef(EEff::Jungle)) { T->BruleId(this, 1091, 45 + 0.02f * Bonus.HP + 0.1f * Bonus.AD + 0.12f * Stats.AP, 5, false); EffT[(int32)EEff::Jungle] = 2; }
	if (const float* P = Ef(EEff::Execute)) { if (bH && !T->bDead && T->HP > 0 && T->HP < T->Stats.HP * P[0] / 100) { T->HP = 0; MobaFlux::Impact(this, 0, P0 + FVector(0, 0, 40), FVector(0, 0, 1), Or, 1.6f); } }
}

void AMobaHero::ObjetsRecu(AMobaUnit* Src, float Total, const FMobaHit& H)
{
	const bool bH = Src && Src->IsHero(); if (!Src || Src->IsStructure()) { return; }
	if (H.bAttaque) { if (const float* P = Ef(EEff::Ronces)) { FrappePlus(Src, P[0] + Bonus.Armor * P[1] / 100, true); if (bH) { Src->SoinT = FMath::Max(Src->SoinT, 3.f); } } }
	if (H.bMagic) { EffT[(int32)EEff::Rook] = Ef(EEff::Rook) ? Ef(EEff::Rook)[1] : 15.f; }
	if (!bH) { return; }
	if (const float* P = Ef(EEff::Regain)) { if (RegainT <= 0 || RegainPS <= P[0] / 8) { RegainT = 8; RegainPS = P[0] / 8 * (Def().bRanged ? 0.66f : 1.f); } }
	if (H.bAbility && !H.bRune) { if (const float* P = Ef(EEff::ForceNature)) { float& N = EffN[(int32)EEff::ForceNature]; N = FMath::Min(P[0], N + (H.Fige() ? 2 : 1)); EffT[(int32)EEff::ForceNature] = 7; bStats = true; } }
	if (Ef(EEff::Eternite)) { Mana = FMath::Min(Stats.Mana, Mana + Total * 0.07f); }
	if (const float* P = Ef(EEff::BouclierPas)) { if ((P[1] > 0) == H.bMagic && !H.bTrue && EffetPret(EEff::BouclierPas, 15)) { Protege(this, Stats.HP * P[0] / 100 + 10 * Level, 5); } }
	if (Ef(EEff::Voile) && EffN[(int32)EEff::Voile] > 0) { EffCD[(int32)EEff::Voile] = FMath::Max(EffCD[(int32)EEff::Voile], Ef(EEff::Voile)[0]); }
}

/** Un sort vient d'etre lance. */
void AMobaHero::ObjetsSort(int32 S)
{
	if (Ef(EEff::LameSort) && EffCD[(int32)EEff::LameSort] <= 0) { EffT[(int32)EEff::LameSort] = 10; }
	if (Ef(EEff::Eternite)) { Heal(FMath::Min(25.f, Sort(S).Mana * 0.25f), false); }
	if (S != 3) { return; }
	if (Ef(EEff::Surtension)) { EffT[(int32)EEff::Surtension] = 8; bStats = true; }
	if (const float* P = Ef(EEff::Chasseur)) { if (EffetPret(EEff::Chasseur, P[1])) { EffN[(int32)EEff::Chasseur] = P[0]; EffT[(int32)EEff::Chasseur] = 8; } }
	if (const float* P = Ef(EEff::Zek)) { if (EffetPret(EEff::Zek, 30)) { const float D = P[0]; if (AMobaZone* Z = AMobaZone::Pose(this, GetActorLocation(), 400, P[1], Bleu)) { Z->Suit = this; Z->Style = 6; Z->Ennemi = [D](AMobaZone* Me, AMobaUnit* U) { if (AMobaHero* M = Cast<AMobaHero>(Me->Source.Get())) { M->FrappePlus(U, D * Me->Periode, true); U->Ralentit(0.3f, 0.8f); } }; } } }
}

void AMobaHero::ObjetsElimination(AMobaHero* V, bool bTue)
{
	auto T = [this](EEff E, float D) { EffT[(int32)E] = D; };
	if (const float* P = Ef(EEff::Gloire)) { float& N = EffN[(int32)EEff::Gloire]; N = FMath::Min(P[1], N + (bTue ? P[0] : FMath::Max(1.f, P[0] * 0.5f))); }
	if (const float* P = Ef(EEff::Rapace)) { Heal(P[0]); GainGold(P[1]); }
	if (const float* P = Ef(EEff::Execute)) { if (bTue) { GainGold(P[1]); } }
	if (const float* P = Ef(EEff::Orgueil)) { ++EffN[(int32)EEff::Orgueil]; T(EEff::Orgueil, P[2]); }
	if (Ef(EEff::Occasion)) { T(EEff::Occasion, 3); Accelere(0.3f, 2); } if (Ef(EEff::Faim)) { T(EEff::Faim, 8); } if (Ef(EEff::Bastion)) { T(EEff::Bastion, 45); } if (Ef(EEff::Optique)) { T(EEff::Optique, 8); }
	if (const float* P = Ef(EEff::Axiome)) { Cooldown[3] -= AbilityCD(3) * P[0] / 100; }
	if (Ef(EEff::Sursis)) { SursisReste = 0; RegainT = 2; RegainPS = 0.75f * Bonus.AD / 2; }
	if (const float* P = Ef(EEff::Crypte)) { if (V->Marque(this, MCrypte) > 0 || bTue) { const float S = P[0] + 0.2f * Stats.AP; AMobaFx::Column(this, V->GetActorLocation(), 120, 420, Vert, 1.2f); for (AMobaHero* H : GM()->Heroes) { if (H && !H->bDead && H->Team == Team && FVector::Dist2D(H->GetActorLocation(), V->GetActorLocation()) < 900) { H->Heal(S * FacteurSoin(H)); } } } }
}

void AMobaHero::ObjetsAcheve(AMobaUnit* V)
{
	if (const float* P = Ef(EEff::BrasArmure)) { float& N = EffN[(int32)EEff::BrasArmure]; if (N * P[0] < P[1]) { ++N; bStats = true; } }
	if (V->Kind == EMobaKind::Minion) { if (const float* P = Ef(EEff::Glaneur)) { float& N = EffN[(int32)EEff::Glaneur]; if (N < P[0]) { GainGold(1); if (++N >= P[0]) { GainGold(P[1], true); } } } }
	if (V->Kind == EMobaKind::Monster && Ef(EEff::Jungle)) { const float Av = JungleN; JungleN += 1; GainXP(15); GainGold(8); if (FMobaPour Pr(this); Av < 40 && JungleN >= 40 && bPlayer) { GM()->Announce(TEXT("Votre compagnon de jungle est adulte"), Or); } }
	if (const float* P = Ef(EEff::Immole)) { if (P[2] > 0 && !V->IsStructure()) { MobaFlux::Onde(this, 0, V->GetActorLocation(), 260, FLinearColor(0.8f, 0.9f, 1.2f)); for (AMobaUnit* U : GM()->EnemiesInRadius(Team, V->GetActorLocation(), 260)) { if (U != V && !U->IsStructure()) { FrappePlus(U, 20 + Bonus.HP * 0.03f, true); } } } }
}

void AMobaHero::Soigne(AMobaUnit* T, float PV)
{
	if (!T || T->bDead || PV <= 0) { return; }
	PV *= FacteurSoin(T); SoinsFaits += FMath::Clamp(PV, 0.f, FMath::Max(0.f, T->Stats.HP - T->HP)); T->Heal(PV); AMobaHero* H = Cast<AMobaHero>(T); if (!H || Transmis > 0) { return; }
	++Transmis;
	auto Etend = [&](AMobaHero* X) { if (const float* P = Ef(EEff::Encens)) { X->Cadence(P[0] / 100, 6); X->EncensD = P[1]; X->EncensT = 6; } if (const float* P = Ef(EEff::EauxVives)) { FMobaStats B; B.AP = P[0]; B.Hate = P[1]; X->Donne(1102, B, 6); } };
	Etend(H); if (H != this) { Etend(this); }
	if (H != this) { if (const float* P = Ef(EEff::Reves)) { H->ReveT = 3; H->ReveD = P[0]; H->ReveC = P[1]; } if (RunePrete(2, 0, 3)) { H->AddShield((Par(30, 100) + 0.1f * Stats.AP) * FacteurSoin(H), 2); } if (Ef(EEff::Quete) && EffCD[(int32)EEff::Quete] <= 0) { EffCD[(int32)EEff::Quete] = 7; EffN[(int32)EEff::Quete] += 28; GainGold(28, true); } }
	if (const float* P = Ef(EEff::Helia)) { float& N = EffN[(int32)EEff::Helia]; if (N > 0) { const float K = N; N = 0; H->Heal(P[0] * K * 0.9f); AMobaUnit* Pire = nullptr; float BD = 850; for (AMobaHero* E : GM()->Heroes) { if (E && !E->bDead && E->Team != Team && E->bVisibleToEnemy) { const float D = FVector::Dist2D(E->GetActorLocation(), H->GetActorLocation()); if (D < BD) { BD = D; Pire = E; } } } if (Pire) { MobaFlux::Foudre(this, H->GetActorLocation() + FVector(0, 0, 50), Pire->GetActorLocation() + FVector(0, 0, 40), Bleu); FrappePlus(Pire, P[0] * K, true); } } }
	if (const float* P = Ef(EEff::Rebond)) { if (H != this) { AMobaHero* B = nullptr; for (AMobaHero* X : GM()->Heroes) { if (X && X != H && !X->bDead && X->Team == Team && FVector::Dist2D(X->GetActorLocation(), H->GetActorLocation()) < 850 && (!B || X->HP / X->Stats.HP < B->HP / B->Stats.HP)) { B = X; } } if (B) { B->Heal(PV * P[0] / 100); } } }
	--Transmis;
}
void AMobaHero::Protege(AMobaUnit* T, float PV, float Duree, bool bMagie)
{
	if (!T || T->bDead || PV <= 0) { return; }
	T->AddShield(PV * FacteurSoin(T) * (T->Marque(nullptr, MRonge) > 0 ? 0.5f : 1.f), Duree, bMagie); if (T->IsHero() && T != this) { Soigne(T, 0.01f); }
}

bool AMobaHero::Pare(AMobaUnit* Src, const FMobaHit& H)
{
	if (PT[7] > 0 && HeroIdx == 20) { PT[7] = 0; Mana = FMath::Min(Stats.Mana, Mana + 80); return true; }        // Voile du sort de Zaia
	if (HeroIdx >= 30 && Pare60(H)) { return true; } if (AMobaGameMode* Ge = GM(); Ge && Ge->Epreuve && Ge->Epreuve->Pare(this)) { return true; }
	if (const float* P = Ef(EEff::Voile)) { if (EffN[(int32)EEff::Voile] > 0) { EffN[(int32)EEff::Voile] = 0; EffCD[(int32)EEff::Voile] = P[0]; return true; } }
	return false;
}
bool AMobaHero::Sauve(AMobaUnit* Killer)
{
	if (PlancherT > 0) { HP = FMath::Max(1.f, FMath::Min(PlancherPV, Stats.HP)); return true; } if (AMobaGameMode* Ge = GM(); Ge && Ge->Epreuve && Ge->Epreuve->Sauve(this)) { return true; }
	if (RenaitT > 0)                                                 // un allie a prevu le coup : il se releve
	{
		RenaitT = 0; HP = 1; StaseT = 2.2f; Purifie(true); PendingSlot = -1; OrderStop(); AMobaFx::Column(this, GetActorLocation(), 90, 560, Or, 2.2f); const float PV = FMath::Min(RenaitPV, Stats.HP); TWeakObjectPtr<AMobaHero> Moi(this); FTimerHandle Tm;
		GetWorldTimerManager().SetTimer(Tm, [Moi, PV]() { if (Moi.IsValid() && !Moi->bDead) { Moi->HP = FMath::Max(Moi->HP, PV); MobaFlux::Onde(Moi.Get(), 6, Moi->GetActorLocation(), 220, Or); } }, 2.2f, false); return true;
	}
	if (const float* P = Ef(EEff::Ange))
	{
		if (EffetPret(EEff::Ange, P[1]))
		{
			HP = 1; StaseT = 4; Purifie(true); PendingSlot = -1; OrderStop(); AMobaFx::Column(this, GetActorLocation(), 90, 560, Or, 4.f); const float PV = Nu.HP * P[0] / 100; TWeakObjectPtr<AMobaHero> Moi(this); FTimerHandle Tm;
			GetWorldTimerManager().SetTimer(Tm, [Moi, PV]() { if (Moi.IsValid() && !Moi->bDead) { Moi->HP = FMath::Max(Moi->HP, PV); Moi->Mana = FMath::Max(Moi->Mana, Moi->Stats.Mana * 0.3f); MobaFlux::Onde(Moi.Get(), 6, Moi->GetActorLocation(), 220, Or); } }, 4.f, false);
			return true;
		}
	}
	return false;
}

// =====================================================================================
//  A chaque image
// =====================================================================================
void AMobaHero::TickObjets(float Dt)
{
	AMobaGameMode* G = GM(); const float Now = GetWorld()->GetTimeSeconds();
	for (int32 i = 0; i < (int32)EEff::Nb; ++i) { EffCD[i] = FMath::Max(0.f, EffCD[i] - Dt); if (EffT[i] > 0 && (EffT[i] -= Dt) <= 0) { EffT[i] = 0; const EEff E = (EEff)i; if (E == EEff::Fureur || E == EEff::Terminus || E == EEff::ForceNature || E == EEff::Chojin) { EffN[i] = 0; } if (E == EEff::Celeste) { MobaFlux::Onde(this, 0, GetActorLocation(), 400, Bleu); for (AMobaUnit* U : G->EnemiesInRadius(Team, GetActorLocation(), 400)) { U->Ralentit(0.7f, 1.5f); } } if (E == EEff::Course) { CompteEffets(); } bStats = true; } }
	for (TPair<int32, FEtat>& P : Etat) { P.Value.CD = FMath::Max(0.f, P.Value.CD - Dt); }
	for (float* T : { &LentilleT, &ReveT, &EncensT, &NoirH }) { *T = FMath::Max(0.f, *T - Dt); }
	// Balises gratuites : elles se rechargent, plus vite avec le niveau et les trophees de la rune.
	const int32 BMax = Balise == 49 ? 1 : 2; if (BaliseN < BMax && (BaliseCD -= Dt * (1 + 0.012f * RN[Moba::Ix(1, 7)] * (A(1, 7) ? 1 : 0))) <= 0) { ++BaliseN; BaliseCD = RechargeObjet(6, nullptr) > 0 ? 0 : 0; BaliseCD = Balise == 47 ? Par(210, 120) : (Balise == 48 ? Par(160, 100) : Par(198, 99)); }
	if (PotionT > 0) { const float D = FMath::Min(Dt, PotionT); PotionT -= Dt; HP = FMath::Min(Stats.HP, HP + PotionPV * D * (SoinT > 0 ? 0.6f : 1.f)); Mana = FMath::Min(Stats.Mana, Mana + PotionMana * D); }
	if (RegainT > 0) { RegainT -= Dt; HP = FMath::Min(Stats.HP, HP + RegainPS * Dt * (SoinT > 0 ? 0.6f : 1.f)); }
	if (SursisReste > 0) { const float D = FMath::Min(SursisReste, FMath::Max(SursisReste / 3, Stats.HP * 0.02f) * Dt); SursisReste -= D; HP = FMath::Max(1.f, HP - D); }
	const float V = GetVelocity().Size2D() * Dt;
	if (Ef(EEff::Energie)) { float& N = EffN[(int32)EEff::Energie]; N = FMath::Min(100.f, N + V * 0.042f); }
	if (Ef(EEff::Elan)) { float& N = EffN[(int32)EEff::Elan]; N = FMath::Clamp(N + (V > 0.1f ? 28.f : -60.f) * Dt, 0.f, 100.f); } if (Ef(EEff::Pionnier)) { float& N = EffN[(int32)EEff::Pionnier]; N = FMath::Clamp(N + (V > 0.1f ? 28.f : -60.f) * Dt, 0.f, 100.f); }
	if (Ef(EEff::Voile) && EffCD[(int32)EEff::Voile] <= 0) { EffN[(int32)EEff::Voile] = 1; }

	if ((ObjT -= Dt) > 0) { return; } const float Pas = 0.5f; ObjT = Pas;
	const bool bCombat = Now - LastCombatTime < 5; bool bFoe = false; const FVector Ici = GetActorLocation();
	TArray<AMobaUnit*> Pres = G->EnemiesInRadius(Team, Ici, 700); for (AMobaUnit* U : Pres) { bFoe |= U->IsHero(); }
	CombatObjT = bCombat && bFoe ? CombatObjT + Pas : 0;
	if (Ef(EEff::Protee)) { bStats = true; }
	if (const float* P = Ef(EEff::Montee)) { float& N = EffN[(int32)EEff::Montee]; N = bCombat && bFoe ? FMath::Min(P[1], N + P[0] * Pas) : 0; }
	if (const float* P = Ef(EEff::Immole)) { if (bCombat) { for (AMobaUnit* U : Pres) { if (!U->IsStructure() && EdgeDist(U) < 300) { FrappePlus(U, (P[0] + Bonus.HP * P[1] / 100) * Pas * (U->IsHero() ? 1.f : 1.25f), true); } } } }
	if (const float* P = Ef(EEff::CoeurGele)) { for (AMobaUnit* U : Pres) { if (U->IsHero()) { FMobaStats B; B.AS = -P[0] / 100; U->Donne(1103, B, 0.8f); } } }
	if (const float* P = Ef(EEff::Abyssal)) { for (AMobaUnit* U : Pres) { if (U->IsHero() && EdgeDist(U) < 550) { U->BriseRM = FMath::Max(U->BriseRMT > 0 ? U->BriseRM : 0.f, P[0] / 100); U->BriseRMT = 0.8f; } } }
	if (Ef(EEff::CoeurAcier)) { for (AMobaUnit* U : Pres) { if (U->IsHero() && U->Marque(this, MCoeurC) <= 0) { U->Marquer(this, MCoeurP, 6, Pas, 3); } } }
	if (const float* P = Ef(EEff::Desespoir)) { if (bCombat && bFoe && EffetPret(EEff::Desespoir, 4)) { MobaFlux::Onde(this, 9, Ici, 600, Mauve); for (AMobaUnit* U : Pres) { if (U->IsHero() && EdgeDist(U) < 600) { const float D = P[0] + Bonus.HP * 0.03f; FrappePlus(U, D, true); Heal(D * 2.5f); } } } }
	if (const float* P = Ef(EEff::Rook)) { if (EffT[(int32)EEff::Rook] <= 0) { bool b = false; for (const FBouclier& B : Boucliers) { b |= B.bMagie && B.T > 1000; } if (!b) { AddShield(Stats.HP * P[0] / 100, 9999, true); } } }
	if (const float* P = Ef(EEff::Titanesque)) { if (Bonus.HP > 1500 && Now - DernierRecu > 8) { Heal(Stats.HP * P[0] / 100 * Pas, false); } }
	if (const float* P = Ef(EEff::ManaCombat)) { Mana = FMath::Min(Stats.Mana, Mana + P[0] * Pas * (EffT[(int32)EEff::ManaCombat] > 0 ? 2.f : 1.f)); }
	if (const float* P = Ef(EEff::Diademe)) { if (bCombat && EffetPret(EEff::Diademe, 4)) { AMobaHero* B = nullptr; for (AMobaHero* H : G->Heroes) { if (H && H != this && !H->bDead && H->Team == Team && FVector::Dist2D(H->GetActorLocation(), Ici) < 800 && H->HP < H->Stats.HP && (!B || H->HP / H->Stats.HP < B->HP / B->Stats.HP)) { B = H; } } if (B) { ++Transmis; Soigne(B, P[0]); --Transmis; } } }
	if (Ef(EEff::FeuNoir)) { int32 N = 0; for (AMobaUnit* U : Pres) { for (const FFeu& F : U->Feux) { if (F.Src == this && F.Id >= 1000) { ++N; break; } } } if (N != EffN[(int32)EEff::FeuNoir]) { EffN[(int32)EEff::FeuNoir] = N; bStats = true; } }
	if (Ef(EEff::Ages)) { float& N = EffN[(int32)EEff::Ages]; const float Av = N; N = FMath::Min(10.f, N + Pas / 60); if (FMath::FloorToInt(Av) != FMath::FloorToInt(N)) { bStats = true; if (N >= 10 && Level < 18) { GainXP(XPForLevel(Level) - XP); } } }
	if (Ef(EEff::Occasion) || Ef(EEff::Suzerain)) { bStats = true; }
	if (const float* P = Ef(EEff::Pionnier)) { if (EffN[(int32)EEff::Pionnier] >= 100) { for (AMobaHero* H : G->Heroes) { if (H && H != this && !H->bDead && H->Team == Team && FVector::Dist2D(H->GetActorLocation(), Ici) < 700) { H->Accelere(P[1] / 100, 0.8f); } } } }
	if (const float* P = Ef(EEff::Jungle)) { if (EffT[(int32)EEff::Jungle] > 0) { Heal((4 + Level) * Pas * 2, false); Mana = FMath::Min(Stats.Mana, Mana + 6 * Pas); } if (JungleN >= 40 && P[0] == 1 && BrushId >= 0 && EffetPret(EEff::Jungle, 6)) { Accelere(0.3f, 2); } if (JungleN >= 40 && P[0] == 2 && !bCombat && Shield < 1 && EffetPret(EEff::Jungle, 10)) { AddShield(Par(200, 350), 9999); } }
	if (Ef(EEff::Ombre)) { for (AMobaUnit* U : G->Units) { if (IsValid(U) && U->Kind == EMobaKind::Ward && U->Team != Team && !U->bDead && FVector::Dist2D(U->GetActorLocation(), Ici) < 700) { U->VuT = 0.8f; } } }
	// Larme pleine : l'objet se transforme.
	if (const float* P = Ef(EEff::Larme)) { if (P[2] > 0 && EffN[(int32)EEff::Larme] >= P[1]) { const int32 K = Items.IndexOfByPredicate([](int32 I) { return Moba::Items()[I].Ef(EEff::Larme) != nullptr; }); if (K != INDEX_NONE) { const int32 Neuf = (int32)P[2]; Items[K] = Neuf; EffN[(int32)EEff::Larme] = 0; CompteEffets(); bStats = true; AMobaFx::Column(this, Ici, 80, 460, Bleu, 1.f); if (FMobaPour Pr(this); bPlayer) { G->Announce(FString::Printf(TEXT("%s s'éveille"), *Moba::Items()[Neuf].Name), Bleu); } } } }
	// A la fontaine : gourdes pleines, balises de la quete.
	if (InFountain())
	{
		for (int32 I : Items) { if (const float* P = Moba::Items()[I].Ef(EEff::Gourde)) { Etat.FindOrAdd(I).N = (int32)P[2]; } }
		if (const float* P = Ef(EEff::Quete)) { if (QueteN() >= P[0]) { Etat.FindOrAdd(54).N = 4; } }
		if (Ef(EEff::QueteFin)) { for (int32 I : Items) { if (Moba::Items()[I].Ef(EEff::QueteFin)) { Etat.FindOrAdd(I).N = 4; } } }
	}
	if (Ef(EEff::Quete)) { EffN[(int32)EEff::Quete] += 1.5f * Pas; Gold += 0.8f * Pas; }
}

// =====================================================================================
//  Actifs et consommables
// =====================================================================================
float AMobaHero::RechargeObjet(int32 S, float* Tot) const
{
	const float K = A(4, 9) ? 100 / 110.f : 1.f;
	if (S == 6) { const float T = Balise == 47 ? Par(210, 120) : (Balise == 48 ? Par(160, 100) : Par(198, 99)); if (Tot) { *Tot = T; } return BaliseN > 0 ? 0 : BaliseCD; }
	const int32 I = ObjetEn(S); if (I < 0) { return 0; } if (Tot) { *Tot = FMath::Max(1.f, Moba::Items()[I].ActifCD * K); } const FEtat* E = Etat.Find(I); return E ? E->CD : 0;
}
bool AMobaHero::PeutObjet(int32 S, FString* Why) const
{
	auto No = [Why](const TCHAR* T) { if (Why) { *Why = T; } return false; };
	const int32 I = ObjetEn(S); if (I < 0 || bDead) { return No(TEXT("")); } const FMobaItem& O = Moba::Items()[I]; const bool bSoutien = I == 54 || O.Ef(EEff::QueteFin);
	if (!O.Active() && !bSoutien) { return No(TEXT("")); }
	if ((S == 6 || O.Conso() || bSoutien) && NombreEn(S) <= 0) { return No(S == 6 ? TEXT("Balise en recharge") : TEXT("Vide : retournez à la boutique")); }
	if (RechargeObjet(S) > 0) { return No(TEXT("Objet en recharge")); }
	if (Vol > 0 || StaseT > 0 || CCt[ECC::Air] > 0 || CCt[ECC::Supprime] > 0) { return No(TEXT("Impossible pour le moment")); }
	if (O.Ef(EEff::Purge)) { return true; }
	if ((O.Ef(EEff::Potion) || O.Ef(EEff::Gourde) || O.Ef(EEff::Biscuit)) && PotionT > 0 && PotionId == I) { return No(TEXT("Déjà en train de boire")); }
	if (Fige() || Force()) { return No(TEXT("Impossible pour le moment")); } if (O.Ef(EEff::Fusees) && (RootT > 0 || CCt[ECC::Cloue] > 0)) { return No(TEXT("Immobilisé")); }
	return true;
}
bool AMobaHero::Consomme(int32 S)
{
	const int32 I = ObjetEn(S); FEtat& E = Etat.FindOrAdd(I); --E.N; if (E.N <= 0 && !Moba::Items()[I].Ef(EEff::Gourde) && I != 54 && !Moba::Items()[I].Ef(EEff::QueteFin)) { Items.RemoveAt(S); Etat.Remove(I); bStats = true; } Achats.Reset(); return true;
}
bool AMobaHero::BoitPotion() { for (int32 s = 0; s < Items.Num(); ++s) { const FMobaItem& O = Moba::Items()[Items[s]]; if ((O.Ef(EEff::Potion) || O.Ef(EEff::Gourde) || O.Ef(EEff::Biscuit)) && PotionT <= 0 && PeutObjet(s)) { return UtiliseObjet(s, GetActorLocation(), nullptr); } } return false; }

bool AMobaHero::UtiliseObjet(int32 S, const FVector& Where, AMobaUnit* Vise, FString* Why)
{
	if (!PeutObjet(S, Why)) { return false; } if (FMobaOrdre::Part(EOrdre::Objet, S, &Where, Vise)) { return true; }
	auto No = [Why](const TCHAR* T) { if (Why) { *Why = T; } return false; };
	const int32 I = ObjetEn(S); const FMobaItem& O = Moba::Items()[I]; AMobaGameMode* G = GM(); const FVector Ici = GetActorLocation(); const FVector Vers = FVector(Where.X - Ici.X, Where.Y - Ici.Y, 0);
	auto Recharge = [&]() { Etat.FindOrAdd(I).CD = O.ActifCD * (A(4, 9) ? 100 / 110.f : 1.f); };
	auto Boit = [&](float PV, float Mn, float D) { if (A(4, 7)) { Heal(PV * 0.3f); Mana = FMath::Min(Stats.Mana, Mana + Mn * 0.3f); PV *= 0.7f; Mn *= 0.7f; } PotionT = D; PotionPV = PV / D; PotionMana = Mn / D; PotionId = I; MobaFlux::Depart(this, 0, Ici, FVector(0, 0, 1), Rouge); Moba::Sound(this, TEXT("J_potion"), Ici, 0.35f); };
	auto Plante = [&](int32 Type, float Portee) -> bool
	{
		FVector P; if (!Moba::ProjectToNav(this, Ground() + Vers.GetClampedToMaxSize(Portee), P, 300)) { No(TEXT("Impossible à cet endroit")); return false; }
		return AMobaBalise::Plante(this, Type, P) != nullptr;
	};
	if (S == 6)
	{
		if (Balise == 48) { LentilleT = 8; AMobaFx::Ring(this, Ici, 750, Rouge, 1.2f); Moba::Sound(this, TEXT("J_balise"), Ici, 0.5f); } else if (!Plante(Balise == 49 ? 2 : 0, Balise == 49 ? 4000.f : 600.f)) { return false; }
		float T = 0; RechargeObjet(6, &T); if (BaliseN >= (Balise == 49 ? 1 : 2)) { BaliseCD = T; } --BaliseN; return true;
	}
	if (const FMobaRegleMod* Ac = O.Regles.FindByPredicate([](const FMobaRegleMod& X) { return X.Quand == EQuand::Actif; }))      // objet de mod
	{
		AMobaUnit* T = nullptr; const float Po = O.ActifPortee > 0 ? O.ActifPortee : 600; if (O.ActifCible == 1 || O.ActifCible == 3)
		{
			const bool bAmi = O.ActifCible == 3; auto Bon = [&](AMobaUnit* U) { return IsValid(U) && !U->bDead && (bAmi ? U->Team == Team && U->IsHero() : U->Team != Team && !U->IsStructure() && U->CanBeTargetedBy(this)); };
			T = Bon(Vise) ? Vise : nullptr; if (!T) { float BD = 260; for (AMobaUnit* U : G->Units) { if (Bon(U) && FVector::Dist2D(U->GetActorLocation(), Where) < BD) { BD = FVector::Dist2D(U->GetActorLocation(), Where); T = U; } } }
			if (!T && bAmi) { T = this; } if (!T) { return No(TEXT("Visez une cible")); } if (T != this && EdgeDist(T) > Po) { return No(TEXT("Trop loin")); }
		}
		MobaMods::Fais(this, Ac->Faire, T, Ground() + Vers.GetClampedToMaxSize(Po), Level); Recharge(); return O.Rang == 0 ? Consomme(S) : true;
	}
	if (const float* P = O.Ef(EEff::Potion)) { if (Moba::Carte().Regle == EMobaRegle::Royale) { Boit(Stats.HP * 0.5f, Stats.Mana * 0.25f, 5); } else { Boit(P[0], 0, P[1]); } return Consomme(S); }
	if (const float* P = O.Ef(EEff::Gourde)) { Boit(P[0], P[3], P[1]); return Consomme(S); }
	if (const float* P = O.Ef(EEff::Biscuit)) { Boit((Stats.HP - HP) * P[0] / 100 + 20, (Stats.Mana - Mana) * P[0] / 100, P[1]); return Consomme(S); }
	if (const float* P = O.Ef(EEff::Elixir)) { EffN[(int32)EEff::Elixir] = P[0]; EffT[(int32)EEff::Elixir] = 180; bStats = true; AMobaFx::Column(this, Ici, 70, 360, P[0] == 0 ? Or : (P[0] == 1 ? Bleu : Rouge), 0.8f); Moba::Sound(this, TEXT("J_potion"), Ici, 0.6f); return Consomme(S); }
	if (O.Ef(EEff::BaliseC)) { return Plante(1, 600) && Consomme(S); }
	if (I == 54 || O.Ef(EEff::QueteFin)) { return Plante(0, 600) && Consomme(S); }
	if (const float* P = O.Ef(EEff::Stase)) { StaseT = P[0]; PendingSlot = -1; HaltMove(); OrderStop(); AMobaFx::Column(this, Ici, 80, 420, Or, P[0]); AMobaFx::Ring(this, Ici, 120, Or, P[0]); Moba::Sound(this, TEXT("J_stase"), Ici, 0.7f); Recharge(); if (P[1] > 0) { Items.RemoveAt(S); Etat.Remove(I); } return true; }
	if (O.Ef(EEff::Purge)) { Purifie(true); if (O.Rang == 5) { Accelere(0.5f, 1); } AMobaFx::Ring(this, Ici, 130, FLinearColor(0.85f, 0.95f, 1.1f), 0.7f); Moba::Sound(this, TEXT("J_purge"), Ici, 0.7f); Recharge(); return true; }
	if (const float* P = O.Ef(EEff::Course)) { Accelere(P[0] / 100, P[1]); EffT[(int32)EEff::Course] = P[1]; CompteEffets(); MobaFlux::Depart(this, 0, Ici, FVector(0, 0, 1), Bleu); Moba::Sound(this, TEXT("J_fantome"), Ici, 0.7f); Recharge(); return true; }
	if (O.Ef(EEff::Titan)) { EffN[(int32)EEff::Titan] = 1; AttackCD = 0; Recharge(); return true; }
	if (O.Ef(EEff::Couperet) || O.Ef(EEff::Balayage))
	{
		const float* P = O.Ef(EEff::Balayage); const float K = P ? P[0] : O.Ef(EEff::Couperet)[1]; MobaFlux::Onde(this, 1, Ici, 450, Rouge);
		for (AMobaUnit* U : G->EnemiesInRadius(Team, Ici, 450)) { if (U->IsStructure()) { continue; } FMobaHit H; H.Damage = Stats.AD * K / 100; H.bAbility = H.bRune = true; if (P) { U->Ralentit(P[1] / 100, 3); Accelere(0.2f, 3); } const float D = U->TakeHit(this, H); Heal(D * Stats.LifeSteal, false); }
		Moba::Sound(this, TEXT("J_lame"), Ici, 0.8f); Recharge(); return true;
	}
	if (O.Ef(EEff::Granit)) { MobaFlux::Onde(this, 4, Ici, 450, Or, true); for (AMobaUnit* U : G->EnemiesInRadius(Team, Ici, 450)) { U->Ralentit(0.7f, 2); } Moba::Sound(this, TEXT("J_objet"), Ici, 0.6f); Recharge(); return true; }
	if (const float* P = O.Ef(EEff::Actualise)) { EffT[(int32)EEff::Actualise] = P[1]; AMobaFx::Ring(this, Ici, 130, Bleu, 1); Moba::Sound(this, TEXT("J_objet"), Ici, 0.6f); Recharge(); return true; }
	if (const float* P = O.Ef(EEff::Fusees))
	{
		const FVector Dir = Vers.IsNearlyZero() ? GetActorForwardVector() : Vers.GetSafeNormal(); FVector D; if (!Moba::ProjectToNav(this, Ground() + Dir * 275, D, 250)) { return No(TEXT("Impossible à cet endroit")); }
		const float Dg = P[0] + 0.1f * Stats.AP; TWeakObjectPtr<AMobaHero> Moi(this); ElanStyle = 3; ElanC = Or; ElanRuneT = 4;
		DashTo(D, 1500, [Moi, Dir, Dg]() { if (!Moi.IsValid()) { return; } for (int32 i = -3; i <= 3; ++i) { FMobaAbility Ab; Ab.Range = 650; Ab.Radius = 40; Ab.Speed = 1600; Ab.Style = 3; Ab.Color = FLinearColor(1, 0.5f, 0.2f); FMobaHit H; H.Damage = FMath::Abs(i) > 1 ? Dg * 0.35f : Dg * 0.6f; H.bMagic = H.bAbility = true; const FVector V = Dir.RotateAngleAxis(i * 9.f, FVector::UpVector); if (AMobaProjectile* Pr = Moi->GetWorld()->SpawnActor<AMobaProjectile>(Moi->GetActorLocation() + V * 50, V.Rotation())) { Pr->InitLine(Moi.Get(), V, H, Ab); } } });
		Moba::Sound(this, TEXT("J_elan"), Ici, 0.7f); Recharge(); return true;
	}
	if (const float* P = O.Ef(EEff::Egide)) { for (AMobaHero* H : G->Heroes) { if (H && !H->bDead && H->Team == Team && FVector::Dist2D(H->GetActorLocation(), Ici) < 800) { Protege(H, FMath::Lerp(P[0], P[1], (H->Level - 1) / 17.f), 2.5f); AMobaFx::Sphere(this, H->GetActorLocation(), 90, Or, 0.5f); } } AMobaFx::Ring(this, Ici, 800, Or, 0.8f); Moba::Sound(this, TEXT("J_bouclier"), Ici, 0.8f); Recharge(); return true; }
	if (const float* P = O.Ef(EEff::Chant)) { for (AMobaHero* H : G->Heroes) { if (H && !H->bDead && H->Team == Team && FVector::Dist2D(H->GetActorLocation(), Ici) < 1000) { H->Accelere(P[0] / 100, P[1]); MobaFlux::Depart(this, 5, H->GetActorLocation(), FVector(0, 0, 1), Vert); } } AMobaFx::Ring(this, Ici, 900, Vert, 0.9f); Moba::Sound(this, TEXT("J_cor"), Ici, 0.4f); Recharge(); return true; }
	if (const float* P = O.Ef(EEff::Mikael))
	{
		AMobaHero* T = Cast<AMobaHero>(Vise); if (!T || T->Team != Team) { T = nullptr; float BD = 300; for (AMobaHero* H : G->Heroes) { if (H && !H->bDead && H->Team == Team && FVector::Dist2D(H->GetActorLocation(), Where) < BD) { BD = FVector::Dist2D(H->GetActorLocation(), Where); T = H; } } } if (!T || T->bDead) { T = this; }
		if (FVector::Dist2D(T->GetActorLocation(), Ici) > O.ActifPortee + 60) { return No(TEXT("Trop loin")); } T->Purifie(false); Soigne(T, FMath::Lerp(P[0], P[1], (T->Level - 1) / 17.f)); AMobaFx::Column(this, T->GetActorLocation(), 70, 360, Bleu, 0.8f); Moba::Sound(this, TEXT("J_soigne"), T->GetActorLocation(), 0.8f); Recharge(); return true;
	}
	if (const float* P = O.Ef(EEff::Redemption))
	{
		const FVector At = Ground() + Vers.GetClampedToMaxSize(O.ActifPortee); const float V0 = P[0], V1 = P[1]; if (AMobaZone* Z = AMobaZone::Pose(this, At, 550, 2.5f, Or))
		{ Z->Fin = [V0, V1](AMobaZone* Me) { AMobaHero* M = Cast<AMobaHero>(Me->Source.Get()); AMobaGameMode* Gm = AMobaGameMode::Get(Me); if (!M || !Gm) { return; } const FVector C = Me->GetActorLocation(); AMobaFx::Column(Me, C, 260, 1100, FLinearColor(1, 0.9f, 0.6f), 1.1f); MobaFlux::Onde(Me, 6, C, 550, FLinearColor(1, 0.9f, 0.6f), true); for (AMobaHero* H : Gm->Heroes) { if (H && !H->bDead && FVector::Dist2D(H->GetActorLocation(), C) < 580) { if (H->Team == M->Team) { M->Soigne(H, FMath::Lerp(V0, V1, (H->Level - 1) / 17.f)); } else { M->FrappePlus(H, H->Stats.HP * 0.10f, true, true); } } } Moba::Sound(Me, TEXT("B_lumiere"), C, 0.5f); }; }
		Recharge(); return true;
	}
	return No(TEXT(""));
}
