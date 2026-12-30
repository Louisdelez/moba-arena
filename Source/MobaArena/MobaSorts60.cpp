#include "MobaSorts60.h"
#include "Engine/SkeletalMesh.h"
#include "MobaBeteAnim.h"
#include "Components/CapsuleComponent.h"

// =====================================================================================
//  Champions 30 a 89 : outils et capacites passives. Leurs sorts sont dans MobaSorts60b.cpp.
//  30 Tibalt 31 Morwenna 32 Kaoru 33 Thessaly 34 Balthazar 35 Perle 36 Grimald 37 Vauquelin 38 Anouk 39 Zephyrine 40 Nefret 41 Ombeline
//  42 Ferreol 43 Calixte 44 Rhodia 45 Tomoe 46 Basile 47 Vesna 48 Kwame 49 Lazare 50 Pepin
//  51 Noor 52 Cassien 53 Mireille 54 Ruadh 55 Shizue 56 Octave 57 Viperine 58 Dorian 59 Sixtine
//  60 Hagen 61 Bodil 62 Anatole 63 Jinpa 64 Esteban 65 Gwenael 66 Magda 67 Sabran 68 Ulrike 69 Azhar 70 Naima
//  71 Theodule 72 Olga 73 Boniface 74 Ferrante 75 Kahiko 76 Gudrun 77 Sigebert 78 Moussa 79 Nacre 80 Hector
//  81 Celestine 82 Bram 83 Yumeko 84 Florimond 85 Solveig 86 Nayeli 87 Absalon 88 Maelle 89 Tancrede
// =====================================================================================

// ---------------------------------------------------------------- Outils
/** Ou pointe la souris ; pour l'ordinateur, l'adversaire le plus proche. */
FVector AMobaHero::Curs() const
{
	if (bPlayer && !bBot && !Curseur.IsZero()) { return Curseur; } const AMobaUnit* U = Proche(GetActorLocation(), 1800, true); if (!U) { U = EngagedTarget.Get(); } return U ? U->GetActorLocation() : GetActorLocation() + GetActorForwardVector() * 500;
}
void AMobaHero::Eclate(const FVector& P, float R, const FMobaHit& H, const FLinearColor& C, bool bFort)
{
	for (AMobaUnit* U : GM()->EnemiesInRadius(Team, P, R)) { if (!U->IsStructure()) { U->TakeHit(this, H); } } MobaFlux::Onde(this, Style(), P, R, C, bFort); Moba::Sound(this, bFort ? TEXT("S_Boom") : TEXT("S_Impact"), P, 0.6f);
}
/** Bondit sur une cible, frappe a l'arrivee (toute la zone si Rayon > 0) et enchaine les attaques. */
void AMobaHero::Bondit(AMobaUnit* U, const FMobaHit& H, const FMobaAbility& Ab, float Rayon, TFunction<void(AMobaHero*, AMobaUnit*)> Fin)
{
	if (!U) { return; } TWeakObjectPtr<AMobaUnit> W(U); const FVector D = VersS(this, U); const float V = Ab.Speed > 200 ? Ab.Speed : 1600;
	Fonce(U->GetActorLocation() - D * (U->Radius() + Radius() + 15), 1600, V, Ab, [W, H, Rayon, Fin, Cl = Ab.Color](AMobaHero* X)
	{
		AMobaUnit* Q = W.Get(); if (!Q || Q->bDead) { return; }
		if (Rayon > 0) { X->Eclate(X->GetActorLocation(), Rayon, H, Cl, false); } else if (X->EdgeDist(Q) < 260) { Q->TakeHit(X, H); MobaFlux::Impact(X, X->Style(), Q->GetActorLocation() + FVector(0, 0, 20), VersS(X, Q), Cl, 1.2f); Moba::Sound(X, TEXT("S_Slash"), Q->GetActorLocation(), 0.6f); }
		if (Fin) { Fin(X, Q); } if (!Q->bDead && !X->Forme) { X->OrderAttack(Q); }
	});
}
/** Un objet lance en cloche. */
void AMobaHero::Lance(const FVector& De, const FVector& Vers, float Duree, float Sommet, const TCHAR* Mod, float Echelle, TFunction<void(AMobaHero*, const FVector&)> Fin)
{
	AMobaZone* Z = AMobaZone::Pose(this, De, 40, Duree, Def().Accent, ObjS(Mod), Echelle); if (!Z) { return; } TWeakObjectPtr<AMobaHero> M(this); const FVector A0(De.X, De.Y, 0), B0(Vers.X, Vers.Y, 0);
	Z->Tourne = 420; Z->Avance = [A0, B0, Duree, Sommet, T = 0.f](AMobaZone* X, float Dt) mutable
	{
		const float K = FMath::Clamp(X->Age / Duree, 0.f, 1.f); FVector P = FMath::Lerp(A0, B0, K); P.Z = Moba::FloorZ(X, P); X->SetActorLocation(P); X->Modele->SetRelativeLocation(FVector(0, 0, 60 * (1 - K) + Sommet * 4 * K * (1 - K)));
		if ((T -= Dt) <= 0) { T = 0.04f; MobaFlux::Sillage(X, X->Style, X->GetActorLocation() + FVector(0, 0, 70 * (1 - K) + Sommet * 4 * K * (1 - K)), (B0 - A0).GetSafeNormal(), X->Couleur, 0.9f); }
	};
	Z->Fin = [M, Vers, Fin](AMobaZone* X) { if (M.IsValid() && Fin) { FVector P = Vers; P.Z = Moba::FloorZ(X, P); Fin(M.Get(), P); } };
}
/** Un fil entre deux corps ; Fin n'a lieu que si la cible ne s'est pas eloignee. */
void AMobaHero::Lien(AMobaUnit* U, float Duree, float Max, TFunction<void(AMobaHero*, AMobaUnit*)> Fin)
{
	AMobaZone* Z = U ? AMobaZone::Pose(this, U->GetActorLocation(), 40, Duree, Def().Accent) : nullptr; if (!Z) { return; } TWeakObjectPtr<AMobaHero> M(this); TWeakObjectPtr<AMobaUnit> W(U); Z->Suit = U;
	Z->Avance = [M, W, Max, T = 0.f](AMobaZone* X, float Dt) mutable
	{
		AMobaHero* Me = M.Get(); AMobaUnit* Q = W.Get(); if (!Me || !Q || Me->bDead || Q->bDead || FVector::Dist2D(Me->GetActorLocation(), Q->GetActorLocation()) > Max + Q->Radius()) { X->Fin = nullptr; X->Finit(); return; }
		if ((T -= Dt) <= 0) { T = 0.11f; MobaFlux::Foudre(X, Me->GetActorLocation() + FVector(0, 0, 50), Q->GetActorLocation() + FVector(0, 0, 40), X->Couleur); }
	};
	Z->Fin = [M, W, Fin](AMobaZone*) { if (M.IsValid() && W.IsValid() && !W->bDead && Fin) { Fin(M.Get(), W.Get()); } };
}
/** Eclair instantane qui passe d'un corps au suivant. */
void AMobaHero::Chaine(AMobaUnit* T, const FMobaHit& H, int32 Nb, float Porte)
{
	TArray<AMobaUnit*> Vus = { T }; FVector P = T->GetActorLocation(); for (int32 i = 0; i < Nb; ++i) { AMobaUnit* U = Proche(P, Porte, false, &Vus); if (!U) { return; } Vus.Add(U); const FVector Q = U->GetActorLocation(); MobaFlux::Foudre(this, P + FVector(0, 0, 40), Q + FVector(0, 0, 40), Def().Accent); U->TakeHit(this, H); P = Q; }
}
/** Zone qui agit sur les ennemis a chaque periode. Un numero la range parmi les objets poses. */
AMobaZone* AMobaHero::Champ(const FVector& P, float R, float Duree, float Periode, TFunction<void(AMobaHero*, AMobaUnit*)> E, const TCHAR* Mod, int32 Code, bool bTrait)
{
	AMobaZone* Z = AMobaZone::Pose(this, P, R, Duree, Def().Accent, ObjS(Mod)); if (!Z) { return nullptr; } Z->Periode = Periode; Z->Code = Code; if (!bTrait) { Z->Trait->SetVisibility(false); }
	if (E) { TWeakObjectPtr<AMobaHero> M(this); Z->Ennemi = [M, E](AMobaZone*, AMobaUnit* U) { if (M.IsValid()) { E(M.Get(), U); } }; }
	if (Code) { Posees.RemoveAll([](const TWeakObjectPtr<AMobaZone>& X) { return !X.IsValid() || X->Reste <= 0; }); Posees.Add(Z); } return Z;
}
/** Un mur que l'autre camp ne franchit pas ; il arrete aussi les tirs si demande. */
AMobaZone* AMobaHero::Rempart(const FVector& P, const FVector& Axe, float Demi, float Duree, const TCHAR* Mod, bool bTirs)
{
	const int32 Nb = FMath::Max(1, FMath::RoundToInt(Demi * 2 / 120)); const TCHAR* Ob = ObjS(Mod); const float Lacet = LatS(Axe).Rotation().Yaw; AMobaZone* Z = AMobaZone::Pose(this, P, 40, Duree, Def().Accent, nullptr); if (!Z) { return nullptr; }
	if (Ob) { for (int32 i = 0; i < Nb; ++i) { AMobaZone::Pose(this, P + Axe * ((i - (Nb - 1) * 0.5f) * 120), 40, Duree, Def().Accent, Ob, 1, Lacet); } }
	Z->Axe = Axe; Z->DemiLong = Demi; Z->bArrete = bTirs; Z->Code = QMur;
	Z->Avance = [Demi, Lat = LatS(Axe), Axe, T = 0.f, bOb = Ob != nullptr](AMobaZone* X, float Dt) mutable
	{
		for (AMobaUnit* U : AMobaGameMode::Get(X)->EnemiesInRadius(X->Team, X->GetActorLocation(), Demi + 60))
		{
			if (U->IsStructure() || U->bFantome || (U->EnDash() && X->Age > 0.2f)) { continue; } const FVector D = U->GetActorLocation() - X->GetActorLocation(); const float Lo = FVector::DotProduct(D, Axe), Tr = FVector::DotProduct(D, Lat), Ep = 38 + U->Radius() * 0.6f; if (FMath::Abs(Lo) > Demi + 20 || FMath::Abs(Tr) > Ep) { continue; }
			U->AddActorWorldOffset(Lat * (Tr >= 0 ? 1 : -1) * FMath::Min(Ep - FMath::Abs(Tr), FMath::Max(14.f, 620 * Dt)));
		}
		if ((T -= Dt) <= 0) { T = bOb ? 0.14f : 0.05f; for (int32 k = 0; k < (bOb ? 1 : 3); ++k) { MobaFlux::Sillage(X, X->Style, X->GetActorLocation() + Axe * FMath::FRandRange(-Demi, Demi) + FVector(0, 0, FMath::FRandRange(15.f, 170.f)), FVector(0, 0, 1), X->Couleur, 1.3f); } }
	};
	return Z;
}
/** Coup venu du cote que le bouclier couvre. */
bool AMobaHero::Devant(const AMobaUnit* Src) const { return Src && FVector::DotProduct((Src->GetActorLocation() - GetActorLocation()).GetSafeNormal2D(), Lieux[0]) > 0.25f; }

AMobaPet* AMobaHero::Pantin()
{
	AMobaPet* E = Premier(EPet::Pantin); if (!E) { E = AMobaPet::Invoque(this, EPet::Pantin, GetActorLocation() + GetActorForwardVector().RotateAngleAxis(70, FVector::UpVector) * 110, -1); } return E;
}
void AMobaHero::Lame45(const FVector& P)
{
	if (Compte(QLame) >= 18) { for (const TWeakObjectPtr<AMobaZone>& Z : Posees) { if (Z.IsValid() && Z->Code == QLame) { Z->Code = 0; Z->Finit(); break; } } }
	if (AMobaZone* Z = Champ(P, 40, 7, 1, nullptr, TEXT("SM_P_EventailLame"), QLame)) { Z->bEffets = false; Z->SetActorRotation(FRotator(0, FMath::FRandRange(0.f, 360.f), 0)); if (!Z->Modele->GetStaticMesh()) { Z->Avance = [T = 0.f](AMobaZone* X, float Dt) mutable { if ((T -= Dt) <= 0) { T = 0.2f; MobaFlux::Sillage(X, X->Style, X->GetActorLocation() + FVector(0, 0, 22), FVector(0, 0, 1), X->Couleur, 0.8f); } }; } }
}
void AMobaHero::Venin57(AMobaUnit* T, float Nb)
{
	if (!T || T->bDead || T->IsStructure()) { return; } const float K = T->Marquer(this, QVenin, 6, Nb, 6); T->BruleId(this, QVenin, (Par(7, 32) + 0.07f * Stats.AP) * K, 6, false);
}
/** Points faibles d'un champion : un bit par cote. */
void AMobaHero::Point64(AMobaUnit* U, int32 Cotes, float Duree)
{
	U->Demarquer(this, QFaible); U->Marquer(this, QFaible, Duree, Cotes, 15); AMobaZone* Z = AMobaZone::Pose(this, U->GetActorLocation(), 40, Duree, Def().Accent); if (!Z) { return; } TWeakObjectPtr<AMobaHero> M(this); TWeakObjectPtr<AMobaUnit> W(U); Z->Suit = U;
	Z->Avance = [M, W, T = 0.f](AMobaZone* X, float Dt) mutable
	{
		const int32 B = M.IsValid() && W.IsValid() ? (int32)W->Marque(M.Get(), QFaible) : 0; if (B <= 0) { X->Finit(); return; } if ((T -= Dt) > 0) { return; } T = 0.12f;
		for (int32 i = 0; i < 4; ++i) { if (B & (1 << i)) { const FVector D = FVector(1, 0, 0).RotateAngleAxis(i * 90.f + 45, FVector::UpVector); for (int32 k = -1; k <= 1; ++k) { MobaFlux::Sillage(X, X->Style, X->GetActorLocation() + D.RotateAngleAxis(k * 24.f, FVector::UpVector) * 82 + FVector(0, 0, 14), D, X->Couleur, 0.55f); } } }
	};
}
/** Les trois coupes d'Ulrike : une bande, un arc, un rond ; le bout de la lame souleve. */
void AMobaHero::Coupe68(int32 K, const FVector& Dir)
{
	const FMobaAbility& Ab = Def().Abilities[0]; const FVector Ici = GetActorLocation(); const FLinearColor C = Ab.Color; FaceTo(Ici + Dir * 100, 0); PlayAttackAnim(0.55f);
	MobaFlux::Prepare(this, Style(), Ici + Dir * (K == 0 ? 460 : (K == 1 ? 340 : 200)), K == 2 ? 200 : 110, C, 0.5f);
	PlusTard(0.32f, [K, Dir, C](AMobaHero* X)
	{
		const FVector P = X->GetActorLocation(); FMobaHit H = CoupS(X, 0); for (float& Q : H.CC) { Q = 0; } H.Damage *= 1 + 0.25f * K; H.bZone = true;
		TArray<AMobaUnit*> L = K == 0 ? X->Bande(P, Dir, 600, 90) : (K == 1 ? X->Eventail(Dir, 430, 95) : X->GM()->EnemiesInRadius(X->Team, P + Dir * 200, 210));
		for (AMobaUnit* U : L)
		{
			if (U->IsStructure()) { continue; } const float D = FVector::Dist2D(U->GetActorLocation(), K == 2 ? P + Dir * 200 : P); const bool bBout = K == 0 ? D > 400 : (K == 1 ? D > 270 : D < 105); FMobaHit Y = H; if (bBout) { Y.Damage *= 1.6f; Y.CC[ECC::Air] = 0.45f; X->PT[0] = FMath::Max(0.f, X->PT[0] - 2); } U->TakeHit(X, Y);
		}
		if (K == 2) { MobaFlux::Onde(X, X->Style(), P + Dir * 200, 200, C, true); } else { for (int32 k = 1; k < 5; ++k) { for (int32 j = -K; j <= K; ++j) { MobaFlux::Entaille(X, P + Dir.RotateAngleAxis(j * 34.f, FVector::UpVector) * k * (K ? 100 : 140) + FVector(0, 0, 25), Dir, C, 0.8f + 0.2f * k); } } } Moba::Sound(X, TEXT("S_Slash"), P, 0.8f);
	});
}
/** Magda montre le marteau ou le canon. */
void AMobaHero::Arme66()
{
	USkeletalMesh* SK = LoadObject<USkeletalMesh>(nullptr, Forme ? TEXT("/Game/Moba/Meshes/SK_H66B.SK_H66B") : TEXT("/Game/Moba/Meshes/SK_H66.SK_H66"), nullptr, LOAD_NoWarn | LOAD_Quiet); if (!SK || SK == GetMesh()->GetSkeletalMeshAsset()) { return; }
	GetMesh()->EmptyOverrideMaterials(); GetMesh()->SetSkeletalMeshAsset(SK); BodyMats.Reset();
	for (int32 i = 0; i < GetMesh()->GetNumMaterials(); ++i) { if (UMaterialInstanceDynamic* D = GetMesh()->CreateDynamicMaterialInstance(i)) { D->SetVectorParameterValue(TEXT("Accent"), Def().Accent); D->SetVectorParameterValue(TEXT("TeamColor"), Moba::TeamColor(Team)); D->SetScalarParameterValue(TEXT("Ghost"), bGhost ? 1.f : 0.f); BodyMats.Add(D); } }
	TeinteChroma();
}
/** Un double de Yumeko, ou elle-meme : qui recoit ses soins. */
AMobaUnit* AMobaHero::Hote83() { AMobaUnit* U = PU[0].Get(); return PN[0] > 0 && U && !U->bDead ? U : this; }

// =====================================================================================
//  Statistiques
// =====================================================================================
float AMobaHero::MS60() const
{
	switch (HeroIdx)
	{
	case 34: case 40: case 58: return PN[0] > 0 ? 0.32f : 0;
	case 61: return PT[0] > 0 ? 0.04f * PN[0] : 0;
	case 65: return PT[1] > 0 ? 0.20f + 0.65f * (1 - PT[1] / 4) : 0;
	case 69: return Forme ? 0.12f : 0;
	case 74: return PT[1] > 0 ? 0.12f : 0;
	case 78: return PT[0] > 0 ? 0.20f + 0.65f * (1 - PT[0] / 6) : 0;
	default: return 0;
	}
}
float AMobaHero::AS60() const
{
	switch (HeroIdx)
	{
	case 44: return PT[1] > 0 ? 0.70f : (PT[2] > 0 ? -0.35f : (Allume[0] ? -0.10f : (Rank[0] > 0 ? 0.10f + 0.05f * Rank[0] : 0)));
	case 49: return PN[0] == 1 ? 0.12f : 0;
	case 56: return PN[0] > 0 && PT[0] > 0 ? 0.90f : 0;
	case 59: return Rank[2] > 0 ? 0.05f + 0.05f * Rank[2] : 0;
	case 62: return PN[0] > 0 ? 0.45f : 0;
	case 63: return PN[0] > 0 && PT[0] > 0 ? 0.45f : 0;
	case 64: return PN[1] > 0 && PT[1] > 0 ? 0.60f : 0;
	case 66: return Forme && PN[0] > 0 && PT[0] > 0 ? 2.0f : 0;
	case 70: return PT[0] > 0 ? 0.09f * PN[0] : 0;
	case 89: return PN[0] > 0 && PT[0] > 0 ? 0.55f : 0;
	default: return 0;
	}
}
void AMobaHero::Stats60(FMobaStats& S) const
{
	switch (HeroIdx)
	{
	case 31: S.HP += PN[0]; break;
	case 46: if (PT[1] > 0) { S.Armor += 30 + 12 * Rank[1]; S.MR += 20 + 10 * Rank[1]; } break;
	case 61: if (Rank[2] > 0) { if (Allume[2]) { S.Armor += 8 + 6 * Rank[2]; S.MR += 6 + 5 * Rank[2]; S.LifeSteal += 0.06f + 0.02f * Rank[2]; } else { S.AD += 5 + 6 * Rank[2]; } } break;
	case 66: if (Forme) { S.AS += 0.10f; } else { S.Armor += 6 + Level; S.MR += 6 + Level; } break;
	case 69: { const AMobaGameMode* G = GM(); const float K = Level * 0.9f + (G && (int32)Team < 2 ? 5.f * (G->Vouivres[(int32)Team].Num() + G->Vasards[(int32)Team]) : 0.f) + (Forme ? 25.f : 0.f); S.Armor += K; S.MR += K; if (Forme) { S.HP += 200 + 120 * Rank[3]; } break; }
	case 77: if (PT[0] <= 0 || PT[1] > 0) { S.Armor += 12 + 2.2f * Level; S.MR += 12 + 2.2f * Level; } break;
	default: break;
	}
}
void AMobaHero::Fin60(FMobaStats& S) const
{
	switch (HeroIdx)
	{
	case 65: S.AD += 0.12f * FMath::Clamp(MoveSpeed() - Nu.MS, 0.f, 320.f); break;
	case 68: if (PT[1] > 0) { S.AD += 20 + 15 * Rank[3] + 0.12f * (Nu.AD + S.AD); } break;
	case 78: S.AD += 0.13f * (Nu.Armor + S.Armor); break;
	default: break;
	}
}
float AMobaHero::Facteur60(const AMobaUnit* T, const FMobaHit& H) const
{
	switch (HeroIdx)
	{
	case 34: return H.Sort == 0 && T->Marque(this, QScene) > 0 ? 0.35f : (H.Sort == 3 && T->Marque(this, QRangee) > 0 ? 0.f : 1.f);
	case 35: return !H.bRune && T->CCt[ECC::Endormi] > 0 ? 2.f : 1.f;
	case 37: return H.Sort == 2 && T->Marque(this, QMine) > 0 ? 0.4f : 1.f;
	case 38: return H.Sort == 2 && T->Marque(this, QGel) > 0 ? 2.f : 1.f;
	case 40: return H.Sort == 0 && T->Marque(this, QTesson) > 0 ? 0.6f : 1.f;
	case 43: return H.Sort == 1 && T->Marque(this, QVolee) > 0 ? 0.f : 1.f;
	case 45: return H.Sort == 2 ? FMath::Max(0.3f, 1 - 0.1f * T->Marque(this, QRappelN)) : 1.f;
	case 52: return H.Sort == 0 && T->Marque(this, QEtoile) > 0 ? 0.4f : 1.f;
	case 65: return H.Sort == 3 && T->Marque(this, QHarde) > 0 ? 0.f : 1.f;
	case 71: return H.Sort == 2 && T->Marque(this, QRemous) > 0 ? 0.5f : 1.f;
	case 80: return H.Sort == 0 && T->Marque(this, QPeurR) > 0 ? 2.f : 1.f;
	default: return 1;
	}
}
/** Avant tout le reste : la tortue d'un allie prend une part du coup. */
float AMobaHero::Garde60(float Dmg, AMobaUnit* Src, const FMobaHit& H)
{
	for (AMobaHero* X : GM()->Heroes) { if (X && X != this && X->HeroIdx == 79 && X->Team == Team && !X->bDead && X->PT[0] > 0 && FVector::Dist2D(X->GetActorLocation(), GetActorLocation()) < 650) { FMobaHit Y; Y.Damage = Dmg * 0.12f; Y.bTrue = Y.bRune = true; X->TakeHit(Src, Y); return Dmg * 0.65f; } } return Dmg;
}
float AMobaHero::Reduit60(float Dmg, AMobaUnit* Src, const FMobaHit& H)
{
	switch (HeroIdx)
	{
	case 55: return PN[1] > 0 && CanalT > 0 ? Dmg * (0.45f - 0.04f * Rank[1]) : Dmg;
	case 61: if (PT[1] > 0 && Devant(Src)) { if (!H.bRune) { FrappePlus(Src, Dmg * (0.35f + 0.05f * Rank[1]), true); MobaFlux::Impact(this, Style(), GetActorLocation() + Lieux[0] * 60 + FVector(0, 0, 40), Lieux[0], Def().Accent, 0.8f); } return Dmg * 0.15f; } return Dmg;
	case 64: return PT[0] > 0 ? 0 : Dmg;
	case 67: return PT[1] > 0 && Devant(Src) ? 0 : Dmg;
	case 70: return PT[1] > 0 ? Dmg * 0.5f : Dmg;
	case 73: return PT[1] > 0 ? Dmg * (0.80f - 0.04f * Rank[1]) : Dmg;
	case 79: return PT[0] > 0 ? Dmg * 0.35f : Dmg;
	default: return Dmg;
	}
}
bool AMobaHero::Pare60(const FMobaHit& H)
{
	if (HeroIdx == 58 && PT[7] > 0) { PT[7] = 0; Cadence(0.4f + 0.05f * Rank[1], 5); MobaFlux::Onde(this, Style(), GetActorLocation(), 120, Def().Accent, true); return true; }        // le voile du souffleur
	if (HeroIdx == 64 && PT[0] > 0) { if (H.Fige()) { PN[0] = 1; } return true; }                                    // la cape d'Esteban
	return false;
}
float AMobaHero::Portee60(float R, const AMobaUnit* T) const
{
	switch (HeroIdx)
	{
	case 42: return T && T->Marque(this, QPris) > 0 ? R + 600 : R;
	case 44: return Allume[0] ? R + 150 + 25 * Rank[0] : R;
	case 46: return PT[2] > 0 ? R + 400 : R;
	case 49: return PN[0] == 0 ? R + 125 : R;
	case 50: return R + FMath::Min(150.f, 9.f * (Level - 1));
	case 51: return PN[0] == 2 ? R + 140 : R;
	case 52: return PN[1] > 0 && PT[1] > 0 ? R + 250 : R;
	case 56: return PN[1] > 0 && PT[1] > 0 ? 780 : (BrushId >= 0 || IsStealthed() ? 620 : R);
	case 66: return Forme ? 525 : R;
	case 68: return PT[0] <= 0 ? R + 60 : R;
	default: return R;
	}
}

// =====================================================================================
//  Combat
// =====================================================================================
void AMobaHero::Prepare60(AMobaUnit* T, FMobaHit& H)
{
	const bool bH = T->IsHero(), bVif = !T->IsStructure() && T->Kind != EMobaKind::Ward; const float AP = Stats.AP; TWeakObjectPtr<AMobaHero> M(this); const FVector Ici = GetActorLocation(), Lui = T->GetActorLocation(); const FLinearColor C = Def().Accent; const int32 St = Style();
	auto Eclat = [&](float K) { MobaFlux::Impact(this, St, Lui + FVector(0, 0, 30), GetActorForwardVector(), C, K); };
	switch (HeroIdx)
	{
	case 35:
		if (PN[0] > 0 && PT[0] > 0) { PN[0] = 0; const float D = Par(16, 120) + 0.3f * AP; H.Suite = [M, D](AMobaUnit* U) { AMobaHero* X = M.Get(); if (!X) { return; } const FVector P = U->GetActorLocation(); for (AMobaUnit* W : X->GM()->EnemiesInRadius(X->Team, P, 200)) { if (!W->IsStructure()) { X->FrappePlus(W, D, true); } } MobaFlux::Onde(X, X->Style(), P, 200, X->Def().Accent); }; } break;
	case 37: if (PT[0] <= 0) { PT[0] = 12; H.Damage += (Par(25, 160) + 0.5f * AP) * (T->IsStructure() ? 1.8f : 1.f); Eclat(1.6f); Moba::Sound(this, TEXT("S_Boom"), Lui, 0.4f); } break;
	case 39: if (AMobaPet* E = Premier(EPet::Pantin)) { if (bVif && !E->bVole && E->EdgeDist(T) < 330) { E->Frappe(T); H.Suite = [M](AMobaUnit* U) { if (M.IsValid()) { M->FrappePlus(U, M->Par(14, 110) + 0.25f * M->Stats.AP, true); } }; } } break;
	case 42:
	{
		const bool bPris = T->Marque(this, QPris) > 0; if (bPris) { T->Demarquer(this, QPris); } else if (++PN[0] < 6) { break; } else { PN[0] = 0; }
		H.Damage *= 1.6f + 0.6f * Stats.Crit; Eclat(1.7f); MobaFlux::Depart(this, St, MuzzleLocation(), GetActorForwardVector(), C); Moba::Sound(this, TEXT("S_Boom"), Ici, 0.35f); break;
	}
	case 43: if (bVif) { H.SlowPct = Par(0.14f, 0.26f) * (H.bCrit ? 2 : 1); H.SlowDur = 2; } if (PT[1] > 0) { H.Damage *= 1.10f + 0.05f * Rank[0]; Eclat(0.7f); } break;
	case 44:
		if (PN[0] > 50 || PT[1] > 0) { H.Damage += Par(6, 45) + 0.08f * Stats.AD; }
		if (Allume[0]) { const float D = H.Damage; H.Suite = [M, D](AMobaUnit* U) { AMobaHero* X = M.Get(); if (!X) { return; } const FVector P = U->GetActorLocation(); for (AMobaUnit* W : X->GM()->EnemiesInRadius(X->Team, P, 200)) { if (W != U && !W->IsStructure()) { X->FrappePlus(W, D * 0.8f, false); } } MobaFlux::Onde(X, X->Style(), P, 200, X->Def().Accent); }; } break;
	case 45:
		if (PN[0] > 0 && PT[0] > 0) { --PN[0]; const FVector D = VersS(this, T); const float K = H.Damage * 0.4f; H.Suite = [M, D, K](AMobaUnit* U) { AMobaHero* X = M.Get(); if (!X) { return; } const FVector P = U->GetActorLocation(); for (AMobaUnit* W : X->Bande(P, D, 300, 55)) { if (W != U) { X->FrappePlus(W, K, false); } } X->Lame45(P + D * 230); }; } break;
	case 46: if (PT[2] > 0) { const FVector D = VersS(this, T); const float K = H.Damage * 0.5f; H.Suite = [M, D, K](AMobaUnit* U) { AMobaHero* X = M.Get(); if (!X) { return; } const FVector P = U->GetActorLocation(); for (AMobaUnit* W : X->Bande(P, D, 420, 130)) { if (W != U) { X->FrappePlus(W, K, false); } } for (int32 j = -2; j <= 2; ++j) { MobaFlux::Impact(X, X->Style(), P + D.RotateAngleAxis(j * 14.f, FVector::UpVector) * 240, D, X->Def().Accent, 0.8f); } }; } break;
	case 47:
		if (PN[0] > 0 && PT[0] > 0) { PN[0] = 0; Cooldown[2] = FMath::Max(0.f, Cooldown[2] - 1.5f); TWeakObjectPtr<AMobaUnit> W(T); PlusTard(0.13f, [W](AMobaHero* X) { AMobaUnit* U = W.Get(); if (!U || U->bDead || X->bDead) { return; } FMobaHit Y; Y.Damage = X->Stats.AD * (U->IsHero() ? 0.55f : 1.f); Y.bSurCoup = Y.bAbility = !U->IsStructure(); if (AMobaProjectile* P = X->Fleche(X->MuzzleLocation(), U, Y, 2300, NAME_None, 0.7f)) { P->bAuto = true; } Moba::Sound(X, TEXT("S_Shoot"), X->GetActorLocation(), 0.4f); }); } break;
	case 51: if (PN[0] == 2) { PN[0] = 0; H.Damage += Par(40, 180) + 0.5f * AP + 0.5f * Bonus.AD; Eclat(1.5f); } break;
	case 52:
		if (bVif && PvS(T) < 0.5f && T->Marque(this, QGrace) <= 0) { T->Marquer(this, QGrace, 10); H.Damage += FMath::Min(Par(12, 90) + 0.06f * T->Stats.HP, bH ? 9999.f : 220.f); Eclat(1.2f); }
		if (PN[1] > 0 && PT[1] > 0 && bVif) { PN[1] = 0; H.Damage += Par(25, 150) + 0.6f * Bonus.AD; if (EdgeDist(T) > 90) { MobaFlux::Impact(this, St, Ici, FVector(0, 0, 1), C, 1.2f); SautEclair(Lui + VersS(this, T) * (T->Radius() + 45), 900); FaceTo(Lui, 0); } Eclat(1.6f); } break;
	case 53: if (PN[0] > 0 && PT[0] > 0 && bVif) { PN[0] = 0; H.Damage += 15 + 15 * Rank[1] + 0.3f * AP; if (T->Marque(this, QCousu) > 0) { H.Root = 1 + 0.1f * Rank[1]; } Eclat(1.3f); } break;
	case 54:
	{
		if (bVif && FVector::DotProduct(T->GetActorForwardVector(), VersS(this, T)) > 0.35f) { H.Damage = H.Damage * 1.2f + Par(8, 45); if (bH && PT[0] <= 0) { PT[0] = 3; GainGold(6, true); } Eclat(1.1f); }
		if (PN[0] > 0 && PT[1] > 0) { PN[0] = 0; H.Damage += AbilityDamage(0); if (bVif) { T->BruleId(this, QMoisi, 20 + 20 * Rank[0] + 0.3f * AP, 3, false); H.SlowPct = 0.3f; H.SlowDur = 2; } Accelere(0.3f, 2); Eclat(1.5f); } break;
	}
	case 55: if (++PN[0] >= 4) { PN[0] = 0; const float D = Stats.AD * 0.6f; H.Suite = [M, D](AMobaUnit* U) { AMobaHero* X = M.Get(); if (!X || U->HP <= 0) { return; } FMobaHit Y; Y.Damage = D; Y.bAbility = Y.bSurCoup = !U->IsStructure(); U->TakeHit(X, Y); MobaFlux::Entaille(X, U->GetActorLocation() + FVector(0, 0, 30), X->GetActorForwardVector(), X->Def().Accent, 1.3f); }; } break;
	case 56:
	{
		if (EdgeDist(T) > 170) { const FVector D = VersS(this, T); Fonce(Lui - D * (T->Radius() + 45), 900, 2600, Sort(2), nullptr); H.Damage += Par(8, 60); }
		if (PN[1] > 0 && PT[1] > 0 && bVif) { PN[1] = 0; H.Damage += AbilityDamage(3); Eclat(1.8f); } CamoT = StealthT = 0;
		if (PN[0] > 0 && PT[0] > 0) { --PN[0]; H.Damage += AbilityDamage(0); Eclat(1.f); } break;
	}
	case 58:
		if (PT[0] <= 0 && bVif) { PT[0] = 10; const float D = H.Damage * 0.6f; Heal(Par(20, 120) + 0.3f * Bonus.AD); H.Suite = [M, D](AMobaUnit* U) { AMobaHero* X = M.Get(); if (!X) { return; } for (AMobaUnit* W : X->GM()->EnemiesInRadius(X->Team, X->GetActorLocation(), 240)) { if (W != U && !W->IsStructure()) { X->FrappePlus(W, D, false); } } MobaFlux::Onde(X, X->Style(), X->GetActorLocation(), 240, X->Def().Accent); }; } break;
	case 59:
		if (Rank[2] > 0 && ++PN[2] >= 4) { PN[2] = 0; H.Damage += AbilityDamage(2) * (T->IsStructure() ? 0.5f : 1.f); Eclat(1.2f); Moba::Sound(this, TEXT("C59_2"), T->GetActorLocation(), 0.45f); }
		if (PN[1] > 0 && PT[0] > 0)
		{
			const int32 K = (int32)PN[1]; PN[1] = 0; H.Damage += AbilityDamage(1) * (K == 1 ? 1.2f : (K == 2 ? 1.f : 0.75f)); if (K == 1) { Mana = FMath::Min(Stats.Mana, Mana + 50 + 25 * Rank[1]); } if (K == 3 && bVif) { H.Stun = 0.9f + 0.15f * Rank[1]; }
			if (K == 2) { const float D = AbilityDamage(1) * 0.8f; H.Suite = [M, D](AMobaUnit* U) { AMobaHero* X = M.Get(); if (!X) { return; } const FVector P = U->GetActorLocation(); for (AMobaUnit* W : X->GM()->EnemiesInRadius(X->Team, P, 220)) { if (W->IsStructure()) { continue; } W->Ralentit(0.35f, 2.5f); if (W != U) { X->FrappePlus(W, D, true); } } MobaFlux::Onde(X, X->Style(), P, 220, FLinearColor(1, 0.25f, 0.18f), true); }; } Eclat(1.6f);
		}
		break;
	case 60: if (PN[0] > 0 && PT[0] > 0) { PN[0] = 0; H.Damage += AbilityDamage(1); if (bVif) { H.SlowPct = 0.85f; H.SlowDur = 1.1f; H.CC[ECC::Desarme] = 1; } Eclat(1.6f); } break;
	case 62: PN[0] = PN[0] > 0 ? 0 : 1; if (PN[0] <= 0) { H.Damage += Par(6, 50) + 0.15f * Stats.AD; } if (PN[1] > 0 && PT[0] > 0) { --PN[1]; H.Damage += AbilityDamage(0) + (bVif ? FMath::Min(0.02f * T->Stats.HP, bH ? 999.f : 120.f) : 0); Eclat(1.4f); } break;
	case 64:
		if (PN[1] > 0 && PT[1] > 0) { if (PN[1] >= 2) { if (bVif) { H.SlowPct = 0.4f; H.SlowDur = 1.2f; } } else if (!H.bCrit) { H.bCrit = true; H.Damage *= 1.55f + 0.05f * Rank[2]; } --PN[1]; Eclat(1.2f); } break;
	case 65: if (PN[1] > 0 && PT[1] > 0) { const float K = FMath::Min(1.f, PN[2] / 1500); PN[1] = 0; PT[1] = 0; H.Damage += AbilityDamage(2) * (1 + K); if (bVif) { H.Pousse = 160 + 240 * K; } Eclat(1.8f); Moba::Sound(this, TEXT("S_Boom"), Lui, 0.5f); } break;
	case 66: if (Forme && PN[0] > 0 && PT[0] > 0) { --PN[0]; H.Damage *= 0.85f + 0.06f * Rank[1]; Eclat(0.9f); } break;
	case 67: if (PN[2] > 0 && PT[2] > 0) { --PN[2]; const float D = Stats.AD * 0.4f; H.Suite = [M, D](AMobaUnit* U) { if (M.IsValid() && U->HP > 0) { M->FrappePlus(U, D * 2, false); MobaFlux::Entaille(M.Get(), U->GetActorLocation() + FVector(0, 0, 40), M->GetActorForwardVector(), M->Def().Accent, 1.4f); } }; } break;
	case 68: if (PT[0] <= 0 && bVif) { PT[0] = Par(15, 9); const float D = FMath::Min(T->Stats.HP * Par(0.05f, 0.09f), bH ? 9999.f : 200.f); H.Damage += D; Heal(D * 0.8f + Par(6, 30)); Eclat(1.5f); } break;
	case 69:
		if (PN[0] > 0 && PT[0] > 0) { PN[0] = 0; const float D = AbilityDamage(0); H.Suite = [M, D, bVif](AMobaUnit* U) { AMobaHero* X = M.Get(); if (!X || U->HP <= 0) { return; } FMobaHit Y; Y.Damage = D + 0.5f * X->Stats.AD; Y.bAbility = bVif; Y.bSurCoup = true; Y.Sort = 0; U->TakeHit(X, Y); MobaFlux::Entaille(X, U->GetActorLocation() + FVector(0, 0, 40), X->GetActorForwardVector(), X->Def().Accent, 1.6f); }; }
		if (Forme && bVif) { const float D = H.Damage * 0.6f; for (AMobaUnit* U : GM()->EnemiesInRadius(Team, Lui, 230)) { if (U != T && !U->IsStructure()) { FrappePlus(U, D, false); } } } break;
	case 71: if (bVif && T->Marque(this, QPlomb) <= 0) { T->Marquer(this, QPlomb, bH ? 7 : 4); H.Damage += Par(10, 90); H.Root = Par(0.6f, 1.2f); Eclat(1.3f); } break;
	case 72: if (PN[0] > 0 && PT[2] > 0) { PN[0] = 0; H.Damage += AbilityDamage(0); if (bVif) { const FVector D = VersS(this, T); H.Suite = [M, D](AMobaUnit* U) { if (M.IsValid() && !U->bDead) { U->Projette(M->Ground() - D * 170, 1100); U->TakeHit(M.Get(), CtrlCC(ECC::Air, 0.55f)); } }; } Eclat(1.5f); } break;
	case 73:
		if (PN[1] > 0 && PT[2] > 0) { PN[1] = 0; H.Damage += AbilityDamage(1) + (bVif ? FMath::Min(0.06f * T->Stats.HP, bH ? 9999.f : 220.f) : 0); const float D = H.Damage * 0.7f; H.Suite = [M, D](AMobaUnit* U) { AMobaHero* X = M.Get(); if (!X) { return; } const FVector P = U->GetActorLocation(); for (AMobaUnit* W : X->GM()->EnemiesInRadius(X->Team, P, 220)) { if (W != U && !W->IsStructure()) { X->FrappePlus(W, D, true); } } MobaFlux::Onde(X, X->Style(), P, 220, X->Def().Accent, true); }; } break;
	case 84: if (PN[2] > 0) { PN[2] = 0; if (bVif) { FrappePlus(T, Par(20, 200) + 0.25f * AP, true); if (PN[0] == 3) { T->Ralentit(0.4f, 2); } else if (PN[0] == 2) { T->Faible = 0.2f; T->FaibleT = 3; } } Eclat(1.5f); } break;
	case 87: if (PN[0] >= 3 && bVif) { PN[0] = 0; H.Stun = 1.1f; Heal(Par(50, 220) + 0.2f * AP); Eclat(1.7f); } break;
	case 89: if (PN[0] > 0 && PT[0] > 0) { --PN[0]; H.Damage += Par(18, 110); for (float& X : Cooldown) { X = FMath::Max(0.f, X - 1); } Eclat(1.f); } break;
	default: break;
	}
}

/** Un coup porte par un champion peut toucher la marque d'un de ses allies. */
void AMobaHero::Allies60(AMobaUnit* T, const FMobaHit& H)
{
	if (T->IsStructure() || H.bFamilier) { return; }
	for (AMobaHero* X : GM()->Heroes)
	{
		if (!X || X->bDead || X->Team != Team || X->HeroIdx < 30) { continue; }
		switch (X->HeroIdx)
		{
		case 47: if (T->Marque(X, QCroix) > 0) { Accelere(0.22f, 1.2f); } break;
		case 48:                                                         // deux amis sur la meme cible
			if (X == this || X->PU[0] == this)
			{
				const bool bMoi = X == this; T->Marquer(X, bMoi ? QSerMoi : QSerLui, 2, 1, 1);
				if (X->Rank[1] > 0 && T->Marque(X, bMoi ? QSerLui : QSerMoi) > 0 && T->Marque(X, QSerCD) <= 0) { T->Marquer(X, QSerCD, 8); X->FrappePlus(T, FMath::Min(T->Stats.HP * (0.05f + 0.01f * X->Rank[1]), T->IsHero() ? 9999.f : 120.f), true); MobaFlux::Onde(X, X->Style(), T->GetActorLocation(), 120, X->Def().Accent, true); }
			}
			break;
		case 76:                                                         // chaque coup d'un allie compte pour moitie
			if (X != this && H.bAttaque && T->Marque(X, QLourd) > 0 && T->Marquer(X, QLourd, 4, 0.5f, 4) >= 4) { X->Lourd76(T); } break;
		case 77: if (X != this && H.bAttaque && X->Rank[2] > 0 && Stats.Range < 250 && FVector::Dist2D(X->GetActorLocation(), T->GetActorLocation()) < 900 && T->Marque(X, QGlaceFin) <= 0) { T->Marquer(X, QGlace, 5, 1, 3); } break;
		case 82: if (Marque(X, QPiment) > 0) { T->BruleId(X, QPiment, X->AbilityDamage(2), 2, false); } break;
		case 85: if (X != this && T->Marque(X, QBraise) > 0) { T->Demarquer(X, QBraise); X->Soigne(this, X->Par(12, 70) + 0.15f * X->Stats.AP); MobaFlux::Impact(X, X->Style(), T->GetActorLocation() + FVector(0, 0, 50), FVector(0, 0, 1), X->Def().Accent, 0.8f); } break;
		case 88: { const float K = Marque(X, QBenit); if (H.bAttaque && K > 0) { Demarquer(X, QBenit); if (K > 1) { Marquer(X, QBenit, 6, K - 1); } X->FrappePlus(T, X->AbilityDamage(2), true); T->Ralentit(0.2f + 0.02f * X->Rank[2], 1); MobaFlux::Impact(X, X->Style(), T->GetActorLocation() + FVector(0, 0, 30), FVector(0, 0, 1), X->Def().Accent, 0.8f); } break; }
		default: break;
		}
	}
}
void AMobaHero::Lourd76(AMobaUnit* T)
{
	T->Demarquer(this, QLourd); if (T->Marque(this, QLourdFin) > 0) { return; } T->Marquer(this, QLourdFin, 8); T->TakeHit(this, CtrlS(Par(1, 1.5f))); FrappePlus(T, Par(25, 200), true); MobaFlux::Onde(this, Style(), T->GetActorLocation(), 140, Def().Accent, true); Moba::Sound(this, TEXT("S_Impact"), T->GetActorLocation(), 0.8f);
}

void AMobaHero::Coup60(AMobaUnit* T, float Total, const FMobaHit& H)
{
	const bool bH = T->IsHero(), bSort = H.bAbility && H.Sort >= 0, bAt = H.bAttaque && !H.bFamilier; const int32 St = Style(); const FVector Lui = T->GetActorLocation(); const float AP = Stats.AP; const FLinearColor C = Def().Accent;
	switch (HeroIdx)
	{
	case 31: if (bSort && H.Sort == 1 && bH && T->Marque(this, QTarif) <= 0) { T->Marquer(this, QTarif, 2); PN[0] += 6; bStats = true; } break;
	case 33:
		if (bSort && T->Marque(this, QChargeS + H.Sort) <= 0 && T->Marque(this, QChargeFin) <= 0)      // trois sorts differents
		{
			T->Marquer(this, QChargeS + H.Sort, 5, 1, 1); if (T->Marquer(this, QCharge, 5, 1, 3) < 3) { break; }
			T->Demarquer(this, QCharge); for (int32 i = 0; i < 4; ++i) { T->Demarquer(this, QChargeS + i); } T->Marquer(this, QChargeFin, 6); T->TakeHit(this, CtrlS(0.9f)); FrappePlus(T, Par(30, 170) + 0.25f * AP, true);
			MobaFlux::Foudre(this, Lui + FVector(0, 0, 700), Lui, C); MobaFlux::Onde(this, St, Lui, 130, C, true); Moba::Sound(this, TEXT("S_Boom"), Lui, 0.6f);
		}
		break;
	case 34: if (H.Sort == 0) { T->Marquer(this, QScene, 0.6f); } else if (H.Sort == 3) { T->Marquer(this, QRangee, 1); } break;
	case 36: if (bAt && Rank[2] > 0) { if (!T->IsStructure() && !T->Feux.ContainsByPredicate([this](const FFeu& F) { return F.Id == QMoisi && F.Src == this; })) { Moba::Sound(this, TEXT("C36_2"), Lui, 0.4f); } FrappePlus(T, AbilityDamage(2), true); T->BruleId(this, QMoisi, 24.f * Rank[2] + 0.4f * AP, 4, false); } break;      // le bruit : quand la moisissure prend, pas a chaque coup
	case 37: if (H.Sort == 2) { T->Marquer(this, QMine, 1); } break;
	case 38: if (bSort) { T->Marquer(this, QGel, 3, 1, 1); } break;
	case 40: if (H.Sort == 0) { T->Marquer(this, QTesson, 0.7f); } break;
	case 41:
		if (bSort && H.Sort == 0) { T->Marquer(this, QEclat, 4, 1, 1); } else if (bSort && T->Marque(this, QEclat) > 0) { T->Demarquer(this, QEclat); FrappePlus(T, 40 + 26 * Rank[0] + 0.42f * AP, true); MobaFlux::Onde(this, St, Lui, 120, C, true); } break;
	case 43: if (H.Sort == 1) { T->Marquer(this, QVolee, 0.5f); } break;
	case 45: if (H.Sort == 2) { T->Marquer(this, QRappelN, 1, 1, 9); } if (bAt && PT[1] > 0) { FMobaHit Y; Y.Damage = Total * 0.45f; Y.bAbility = Y.bRune = true; Rebond(T, Y, 1, 420, ModS(TEXT("SM_P_EventailLame")), nullptr); } break;
	case 46: if (bAt && Rank[0] > 0) { T->Marquer(this, QPiquant, 6, 1, 8); } break;
	case 48: if (bAt && Rank[2] > 0) { T->Marquer(this, QJavelot, 5); } break;
	case 49:
		if (bAt) { if (PN[0] == 1) { Heal(4 + Level + Total * 0.12f, false); } else if (PN[0] == 2) { T->Ralentit(0.22f, 1.5f); T->Marquer(this, QLune, 3, 1, 1); } } break;
	case 50: if (bAt && T == PU[0].Get() && PT[0] > 0) { if (++PN[0] >= 4) { PT[0] = 0; Cooldown[1] = 0; if (PZ[0].IsValid()) { PZ[0]->Finit(); } } } break;
	case 51:
		if (bSort && bH && PT[0] <= 0 && PN[0] <= 0) { PT[0] = 3.5f; PN[0] = 1; Lieux[1] = Lui; if (AMobaZone* Z = AMobaZone::Pose(this, Lui, 320, 3.5f, C)) { Z->bEffets = false; PZ[1] = Z; } } break;
	case 52:
		if (H.Sort == 0) { T->Marquer(this, QEtoile, 0.5f); }
		if (T == PU[1].Get() && PT[2] > 0 && (bAt || bSort) && T->HP > 0)
		{
			const bool bFin = PvS(T) < 0.2f; if (++PN[2] < 3 && !bFin) { break; } PT[2] = 0; MobaFlux::Onde(this, St, Lui, 170, C, true); Moba::Sound(this, TEXT("S_Boom"), Lui, 0.7f); if (bFin) { FrappePlus(T, T->HP + T->Shield + 10, true, true); } else { FrappePlus(T, AbilityDamage(3), false); }
		}
		break;
	case 53: if (!H.bRune && T->Marque(this, QCousu) > 0) { for (AMobaUnit* U : GM()->EnemiesInRadius(Team, Lui, 950)) { if (U != T && U->Marque(this, QCousu) > 0) { FrappePlus(U, Total * 0.3f, true); MobaFlux::Foudre(this, Lui + FVector(0, 0, 40), U->GetActorLocation() + FVector(0, 0, 40), C); } } } break;
	case 55: if (bAt && PT[0] > 0 && Rank[2] > 0) { FrappePlus(T, AbilityDamage(2), true, true); } break;
	case 57: if (bAt) { Venin57(T, 1); } break;
	case 60: if (bAt || bSort) { const float K = T->Marquer(this, QPlaie, 6, 1, 5); T->BruleId(this, QPlaie, (Par(8, 34) + 0.12f * Bonus.AD) * K, 5, false, false); T->SoinT = FMath::Max(T->SoinT, 2.f); if (bAt) { Heal(4 + 0.6f * Level + Total * 0.05f * K, false); } } break;
	case 64:
		if ((bAt || H.Sort == 0) && bH)
		{
			const int32 B = (int32)T->Marque(this, QFaible); const FVector D = (GetActorLocation() - Lui).GetSafeNormal2D(); for (int32 i = 0; i < 4; ++i)
			{
				if (!(B & (1 << i)) || FVector::DotProduct(FVector(1, 0, 0).RotateAngleAxis(i * 90.f + 45, FVector::UpVector), D) < 0.6f) { continue; }
				const int32 Re = B & ~(1 << i); T->Demarquer(this, QFaible); if (Re) { T->Marquer(this, QFaible, FMath::Max(1.f, PT[2]), Re, 15); } else { T->Marquer(this, QFaibleCD, 2.5f); }
				FrappePlus(T, T->Stats.HP * (0.025f + 0.0003f * Bonus.AD) + Par(8, 50), false, true); Heal(Par(35, 110)); Accelere(0.25f, 1.5f); MobaFlux::Onde(this, St, Lui, 110, C, true);
				if (T == PU[1].Get() && PT[2] > 0) { ++PN[2]; if (!Re) { PT[2] = 0; Faena64(Lui); } } break;
			}
		}
		break;
	case 65: if (H.Sort == 1) { Heal(Total * 0.35f, false); } else if (H.Sort == 3) { T->Marquer(this, QHarde, 2); } break;
	case 66: if (bAt && !Forme) { Mana = FMath::Min(Stats.Mana, Mana + 6 + 2 * Rank[1]); } break;
	case 67: if (bAt) { PN[0] = FMath::Min(5.f, PN[0] + 1); PT[0] = 9; } break;
	case 68: if (bSort && Rank[2] > 0) { Heal(Total * (0.10f + 0.03f * Rank[2]) * (PT[1] > 0 ? 1.5f : 1.f), false); } break;
	case 69: if (bAt && T->Marque(this, QBrule) > 0) { FrappePlus(T, 10 + 8 * Rank[2] + 0.1f * Bonus.AD + 0.1f * AP, true); } break;
	case 70: if (bAt && PN[0] >= 4 && PT[0] > 0) { FrappePlus(T, Par(10, 50) + 0.1f * Bonus.AD + 0.1f * AP, true); } break;
	case 71: if (H.Sort == 2) { T->Marquer(this, QRemous, 0.9f); } if (bAt && PT[0] > 0 && Shield > 0) { const float D = AbilityDamage(1); for (AMobaUnit* U : GM()->EnemiesInRadius(Team, Lui, 220)) { if (!U->IsStructure()) { FrappePlus(U, D, true); } } MobaFlux::Onde(this, St, Lui, 200, C); } break;
	case 72: if (bAt && PT[3] > 0) { FMobaHit Y; Y.Damage = AbilityDamage(3); Y.bMagic = Y.bAbility = Y.bRune = true; FrappePlus(T, Y.Damage, true); Chaine(T, Y, 4, 430); } break;
	case 74:
		if (bAt || bSort) { PN[1] = FMath::Min(PN[1] + Total * 0.35f, Stats.HP * 0.25f); if (bH || GrosS(T)) { if (PT[1] > 0) { PT[1] = 4; } else { PN[0] = PT[0] > 0 ? PN[0] + 1 : 1; PT[0] = 5; if (PN[0] >= 3) { PN[0] = 0; PT[1] = 4; MobaFlux::Onde(this, St, GetActorLocation(), 260, C, true); } } } } break;
	case 75: if (bAt && PT[1] > 0) { FMobaHit Y; Y.Damage = AbilityDamage(1); Y.bMagic = Y.bAbility = Y.bRune = true; const FVector D = VersS(this, T); for (AMobaUnit* U : Eventail(D, Sort(1).Range, Sort(1).Angle)) { U->TakeHit(this, Y); } MobaFlux::Onde(this, St, GetActorLocation() + D * 170, 140, C); } break;
	case 76: if (bAt && T->Marquer(this, QLourd, 4, 1, 4) >= 4) { Lourd76(T); } break;
	case 77: if (bAt && Rank[2] > 0 && T->Marque(this, QGlaceFin) <= 0) { T->Marquer(this, QGlace, 5, 1, 3); } break;
	case 83: if ((bAt || bSort) && bH && PT[0] <= 0) { PT[0] = 8; const float K = Par(45, 170) + 0.2f * AP; Protege(this, K, 3); if (Hote83() != this) { Protege(Hote83(), K, 3); } } break;
	case 85: if (bAt || bSort) { T->Marquer(this, QBraise, 4, 1, 1); } break;
	default: break;
	}
}
/** Les quatre points sont touches : l'arene soigne le camp d'Esteban. */
void AMobaHero::Faena64(const FVector& P)
{
	const FMobaAbility& Ab = Def().Abilities[3]; const float K = Ab.Heal + Ab.HealPerLevel * (FMath::Max(1, Rank[3]) - 1) + 0.4f * Bonus.AD; TWeakObjectPtr<AMobaHero> M(this); PU[1] = nullptr;
	if (AMobaZone* Z = Champ(P, 450, 5, 1, nullptr)) { Z->Allie = [M, K](AMobaZone*, AMobaUnit* U) { if (M.IsValid() && U->IsHero()) { M->Soigne(U, K); U->Accelere(0.2f, 1.2f); } }; } MobaFlux::Onde(this, Style(), P, 450, Def().Accent, true); Moba::Sound(this, TEXT("S_Buff"), P, 0.9f);
}

void AMobaHero::Recu60(AMobaUnit* Src, float Total, const FMobaHit& H)
{
	const int32 St = Style(); const FLinearColor C = Def().Accent; const bool bE = Src && Src->Team != Team;
	switch (HeroIdx)
	{
	case 41: if (bE && PT[0] <= 0 && PvS(this) < 0.4f && HP > 0) { PT[0] = 60; StealthT = 1.4f; if (AMobaPet* E = AMobaPet::Invoque(this, EPet::Clone, GetActorLocation(), 5)) { E->VaA(GetActorLocation() + VersS(Src, this).RotateAngleAxis(FMath::RandBool() ? 55.f : -55.f, FVector::UpVector) * 900, MoveSpeed()); } MobaFlux::Impact(this, St, GetActorLocation(), FVector(0, 0, 1), C, 1.6f); } break;
	case 46: if (bE && H.bAttaque && PT[0] <= 0 && EdgeDist(Src) < 260) { PT[0] = 1; FrappePlus(Src, Par(14, 95) + 0.15f * Stats.AD, false); MobaFlux::Impact(this, St, GetActorLocation() + FVector(0, 0, 30), VersS(this, Src), C, 1.f); } break;
	case 56: PN[2] += Total; break;
	case 62: PN[2] = FMath::Min(PN[2] + Total * 0.5f, Stats.HP * 0.35f); break;
	case 72: if (PT[0] <= 0 && PvS(this) < 0.33f && HP > 0) { PT[0] = 120; PT[1] = 6; MobaFlux::Onde(this, St, GetActorLocation(), 180, C, true); Moba::Sound(this, TEXT("S_Buff"), GetActorLocation(), 0.8f); if (FMobaPour Pr(this); bPlayer) { GM()->AddFloatingText(this, TEXT("Instinct !"), C, 1.3f); } } break;
	case 74: PN[1] = FMath::Min(PN[1] + Total * 0.15f, Stats.HP * 0.25f); break;
	case 75:
		if (bE && !H.bRune && PT[0] <= 0)
		{
			PT[0] = 0.15f; PN[0] += Src->IsHero() ? 1 : (Src->Kind == EMobaKind::Minion ? 0.34f : 0.7f); if (PN[0] < 10) { break; } PN[0] = 0; FMobaHit Y; Y.Damage = Par(45, 210) + 0.3f * Stats.AP + 0.3f * Stats.Armor; Y.bMagic = Y.bAbility = Y.bRune = Y.bZone = true; Eclate(GetActorLocation(), 380, Y, C, true); AddShield(0.09f * Stats.HP + Par(20, 90), 5);
		}
		break;
	case 77: if (bE) { if (PT[0] <= 0 && PT[1] <= 0) { PT[1] = 2; } PT[0] = 8; bStats = true; } break;
	case 78: if (bE && PT[1] > 0 && H.bAttaque) { FrappePlus(Src, AbilityDamage(1), true); MobaFlux::Foudre(this, GetActorLocation() + FVector(0, 0, 40), Src->GetActorLocation() + FVector(0, 0, 40), C); } break;
	default: break;
	}
}
void AMobaHero::Attaque60(AMobaUnit* T)
{
	switch (HeroIdx)
	{
	case 43: PN[0] = PT[1] > 0 ? 0 : FMath::Min(4.f, PN[0] + 1); PT[0] = 4; break;
	case 44: if (PT[1] <= 0) { PN[0] += Allume[0] ? 17 : 9; PT[0] = 2; if (PN[0] >= 100) { PN[0] = 100; PT[1] = 3; if (FMobaPour Pr(this); bPlayer) { GM()->AddFloatingText(this, TEXT("Surchauffe !"), Def().Accent, 1.2f); } } } break;
	case 48:                                                             // un bond apres chaque javelot
	{
		if (RootT > 0) { break; } FVector D; if (bPlayer && !bBot) { if (FVector::Dist2D(Curs(), T->GetActorLocation()) < T->Radius() + 70) { break; } D = Curs() - GetActorLocation(); } else { const float L = EdgeDist(T); D = VersS(this, T) * (L < 330 ? -1.f : (L > 480 ? 1.f : 0.f)) + LatS(VersS(this, T)) * (FMath::RandBool() ? 0.8f : -0.8f); }
		D = D.GetSafeNormal2D(); FVector P; if (!D.IsNearlyZero() && Moba::ProjectToNav(this, Ground() + D * (190 + 0.15f * MoveSpeed()), P, 200)) { DashTo(P, 1050, nullptr); ElanStyle = Style(); ElanC = Def().Accent; ElanT = 0; } break;
	}
	case 49: if (--PN[1] <= 0) { PN[0] = FMath::Fmod(PN[0] + 1, 3.f); PN[1] = 40; if (FMobaPour Pr(this); bPlayer) { static const TCHAR* Nm[3] = { TEXT("Canon d'os"), TEXT("Canon de sang"), TEXT("Canon de lune") }; GM()->AddFloatingText(this, Nm[(int32)PN[0]], Def().Accent, 1.f); } } break;
	case 51: PT[2] = 0.9f; StealthT = 0; break;
	case 55: Cooldown[0] = FMath::Max(0.f, Cooldown[0] - 1); break;
	case 61: PN[0] = PT[0] > 0 ? FMath::Min(5.f, PN[0] + 1) : 1; PT[0] = 4; break;
	case 63: if (PN[0] > 0 && PT[0] > 0) { --PN[0]; Mana = FMath::Min(Stats.Mana, Mana + 20); } break;
	case 69: Cooldown[0] = FMath::Max(0.f, Cooldown[0] - 0.8f); if (PT[1] > 0) { PT[1] = FMath::Min(4.f, PT[1] + 0.5f); } break;
	case 86: for (const TWeakObjectPtr<AMobaPet>& P : Compagnons) { if (P.IsValid() && !P->bDead && P->EdgeDist(T) < P->Stats.Range) { P->Proie = T; } } break;
	default: break;
	}
}
void AMobaHero::Apres60(int32 S)
{
	switch (HeroIdx)
	{
	case 35: PN[0] = 1; PT[0] = 6; break;
	case 37: PT[0] = FMath::Max(0.f, PT[0] - 4); break;
	case 45: PN[0] = 3; PT[0] = 6; break;
	case 47: if (S != 3) { PN[0] = 1; PT[0] = 5; } break;
	case 51: if (S != 1) { PT[2] = 0.9f; } break;
	case 60: HP = FMath::Max(1.f, HP - 0.045f * HP - 10); break;
	case 63: PN[0] = 2; PT[0] = 3.5f; break;
	case 67: PN[1] = 0; if (PN[0] >= 5 && S < 3) { PN[0] = 0; PN[1] = 1; if (FMobaPour Pr(this); bPlayer) { GM()->AddFloatingText(this, TEXT("Volonté !"), Def().Accent, 1.1f); } } else { PN[0] = FMath::Min(5.f, PN[0] + 1); PT[0] = 9; } break;
	case 70: PN[0] = PT[0] > 0 ? FMath::Min(4.f, PN[0] + 1) : 1; PT[0] = 6; break;
	case 73: if (PT[0] <= 0) { PT[0] = 8; Heal(0.045f * Stats.HP + 10); MobaFlux::Impact(this, Style(), GetActorLocation() + FVector(0, 0, 60), FVector(0, 0, 1), Def().Accent, 0.8f); } break;
	case 84: if (S < 3) { PN[0] = S + 1; if (++PN[1] >= 3) { PN[1] = 0; PN[2] = 1; } } break;
	case 89: PN[0] = 2; PT[0] = 5; break;
	default: break;
	}
}
void AMobaHero::Elimination60(AMobaHero* V, bool bTue)
{
	switch (HeroIdx)
	{
	case 30: for (float& X : Cooldown) { X *= 0.8f; } break;
	case 50: Cooldown[1] = 0; break;
	case 52: if (V == PU[1].Get()) { Cooldown[3] *= 0.5f; Mana = Stats.Mana; } break;
	case 53: for (int32 i = 0; i < 3; ++i) { Cooldown[i] = 0; } break;
	case 55: if (PT[1] > 0) { PT[1] += 4; BuffMST = FMath::Max(BuffMST, PT[1]); BuffAST = FMath::Max(BuffAST, PT[1]); } break;
	case 68: if (PT[1] > 0) { PT[1] += 5; BuffMST = FMath::Max(BuffMST, PT[1]); } break;
	default: break;
	}
}
void AMobaHero::Acheve60(AMobaUnit* V)
{
	if (HeroIdx == 59 && V->Kind == EMobaKind::Minion) { GainGold(FMath::RandRange(1, 6), true); }
}
void AMobaHero::MortProche60(AMobaUnit* V)
{
	const float D = FVector::Dist2D(V->GetActorLocation(), GetActorLocation()); if (V->Kind == EMobaKind::Pet || V->Kind == EMobaKind::Ward || V->IsStructure()) { return; }
	switch (HeroIdx)
	{
	case 31: if (D < 1200) { PN[0] += V->IsHero() ? 14 : (GrosS(V) ? 5 : 1.5f); bStats = true; if (V->IsHero() || GrosS(V)) { MobaFlux::Foudre(this, V->GetActorLocation() + FVector(0, 0, 40), GetActorLocation() + FVector(0, 0, 40), Def().Accent); } } break;
	case 35:
		if (D < 900 && Rank[1] > 0 && FMath::FRand() < 0.14f)
		{
			TWeakObjectPtr<AMobaHero> M(this); if (AMobaZone* Z = Champ(V->GetActorLocation(), 45, 14, 1, nullptr, TEXT("SM_P_BulleEau"), QTrouve)) { Z->Hauteur = 45; Z->Avance = [M](AMobaZone* X, float) { AMobaHero* Me = M.Get(); if (Me && !Me->bDead && X->Reste > 0 && FVector::Dist2D(Me->GetActorLocation(), X->GetActorLocation()) < 130) { Me->Cooldown[1] = 0; Me->Accelere(0.25f, 2); MobaFlux::Onde(X, X->Style, X->GetActorLocation(), 90, X->Couleur, true); X->Finit(); } }; }
		}
		break;
	case 87: if (D < 900 && (GrosS(V) || FMath::FRand() < 0.4f)) { PN[0] = FMath::Min(3.f, PN[0] + (V->IsHero() ? 3 : 1)); MobaFlux::Foudre(this, V->GetActorLocation() + FVector(0, 0, 40), GetActorLocation() + FVector(0, 0, 50), Def().Accent); } break;
	default: break;
	}
}
void AMobaHero::Mort60()
{
	switch (HeroIdx)
	{
	case 32: case 73: PZ[0] = nullptr; break;
	case 41: Vole = -1; break;
	case 44: PN[0] = 0; break;
	case 55: case 80: PN[1] = 0; break;
	case 57: PT[2] = 0; break;
	case 74: if (AMobaUnit* U = Duel.Get()) { U->DuelT = 0; } DuelT = 0; break;
	case 83: PN[0] = 0; PU[0] = nullptr; bFantome = false; break;
	default: break;
	}
}

// =====================================================================================
//  A chaque image
// =====================================================================================
void AMobaHero::Tick60(float Dt, const bool* Echu, bool bPas)
{
	AMobaGameMode* G = GM(); const FVector Ici = GetActorLocation(); const FLinearColor C = Def().Accent; const int32 St = Style(); const float Now = GetWorld()->GetTimeSeconds();
	const bool bDemi = FMath::FloorToInt(Now * 2) != FMath::FloorToInt((Now - Dt) * 2), bUne = FMath::FloorToInt(Now) != FMath::FloorToInt(Now - Dt);
	{ const bool bTient = (HeroIdx == 44 && PT[3] > 0) || ((HeroIdx == 46 || HeroIdx == 47 || HeroIdx == 53 || HeroIdx == 67) && PT[1] > 0) || (HeroIdx == 79 && PT[0] > 0); if (bTient) { AttackCD = FMath::Max(AttackCD, 0.1f); WindupT = 0; } }
	switch (HeroIdx)
	{
	case 31:                                                             // Reine noire
		if (PT[0] > 0 && bDemi) { FMobaHit H = CoupS(this, 3); H.Damage /= 24; H.bZone = true; for (AMobaUnit* U : G->EnemiesInRadius(Team, Ici, Sort(3).Radius)) { if (U->IsStructure()) { continue; } U->TakeHit(this, H); Heal(H.Damage * (U->IsHero() ? 0.7f : 0.25f), false); MobaFlux::Sillage(this, St, U->GetActorLocation() + FVector(0, 0, 50), VersS(U, this), C, 1.3f); } }
		if (PT[0] > 0 && bPas) { for (int32 i = 0; i < 4; ++i) { const float A0 = Now * 160 + i * 90; MobaFlux::Sillage(this, St, Ici + FVector(230, 0, 60).RotateAngleAxis(A0, FVector::UpVector), FVector(0, 1, 0).RotateAngleAxis(A0, FVector::UpVector), C, 1.4f); } } break;
	case 32: PN[0] = IsMovingNow() ? PN[0] + Dt : 0; if (PN[0] > 4 && PT[0] <= 0) { PT[0] = 12; PN[0] = 0; AddShield(Par(60, 230) + 0.2f * Stats.AP, 4); MobaFlux::Onde(this, St, Ici, 110, C); } break;
	case 34:
		for (const TWeakObjectPtr<AMobaPet>& P : Compagnons) { if (P.IsValid() && P->Type == EPet::Figurant && P->bDead && P->Rang >= 0) { P->Rang = -1; Champ(P->GetActorLocation(), 170, 5, 1, nullptr, nullptr, QRideau); } }
		if (bPas) { PN[0] = 0; for (const TWeakObjectPtr<AMobaZone>& Z : Posees) { if (Z.IsValid() && Z->Code == QRideau && FVector::Dist2D(Z->GetActorLocation(), Ici) < 190) { PN[0] = 1; } } } break;
	case 36: PN[0] = IsMovingNow() || bDashing || Now - LastCombatTime < 1.5f || PendingSlot >= 0 ? 0 : PN[0] + Dt; if (PN[0] > 1.5f) { StealthT = FMath::Max(StealthT, 0.25f); } break;
	case 39: if (AMobaPet* E = Pantin()) { if (!E->bVole && FVector::Dist2D(E->GetActorLocation(), Ici) > 1250) { E->Croise = nullptr; E->Arrive = nullptr; E->VaA(Ici - GetActorForwardVector() * 100, 1800); } } break;
	case 40:
		if (bPas) { PN[0] = 0; if (IsMovingNow() && Now - LastCombatTime > 4) { const FVector L = LatS(GetVelocity().GetSafeNormal2D()); for (float S : { 1.f, -1.f }) { FVector P; const FVector Q = Ground() + L * S * 200; if (!Moba::ProjectToNav(this, Q, P, 60) || FVector::Dist2D(P, Q) > 45) { PN[0] = 1; MobaFlux::Pas(this, Ground(), 1.2f); } } } } break;
	case 43: if (Echu[0]) { PN[0] = 0; } break;
	case 44:
		if (PT[0] <= 0 && PT[1] <= 0) { PN[0] = FMath::Max(0.f, PN[0] - 28 * Dt); } if (Echu[1]) { PN[0] = 0; PT[2] = 2.5f; } if ((PN[0] > 50 || PT[1] > 0) && bPas) { MobaFlux::Sillage(this, St, MuzzleLocation(), FVector(0, 0, 1), C, PT[1] > 0 ? 1.4f : 0.7f); }
		if (PT[3] > 0)                                                   // tir de suppression
		{
			FaceTo(Ici + Lieux[0] * 300, Dt, 30); if (bPas) { FMobaHit H = CoupS(this, 1); H.bZone = true; for (AMobaUnit* U : Bande(Ici, Lieux[0], Sort(1).Range, Sort(1).Radius)) { U->TakeHit(this, H); } PN[0] = FMath::Min(99.f, PN[0] + 4); Moba::Sound(this, TEXT("S_Shoot"), Ici, 0.5f); }
			if ((PN[4] -= Dt) <= 0) { PN[4] = 0.05f; const FVector P = Ici + Lieux[0] * FMath::FRandRange(80.f, Sort(1).Range) + LatS(Lieux[0]) * FMath::FRandRange(-80.f, 80.f); MobaFlux::Sillage(this, St, P + FVector(0, 0, 30), Lieux[0], C, 1.5f); MobaFlux::Pas(this, P, 0.7f); }
		}
		break;
	case 46:
		if (Echu[1]) { bStats = true; }
		if (PT[1] > 0) { FMobaHit H = CoupS(this, 1); for (AMobaUnit* U : G->EnemiesInRadius(Team, Ici, Sort(1).Radius)) { if (!U->IsStructure() && U->Marque(this, QBoule) <= 0) { U->Marquer(this, QBoule, 1.2f); U->TakeHit(this, H); MobaFlux::Impact(this, St, U->GetActorLocation(), VersS(this, U), C, 1.f); } } if (bPas) { MobaFlux::Pas(this, Ground(), 1.4f); } }
		if (PT[2] > 0) { RootT = FMath::Max(RootT, 0.15f); } if (Echu[2]) { PhaseT[3] = 0; } break;
	case 47:
		if (PT[1] > 0) { FaceTo(Ici + Lieux[0] * 300, Dt, 30); if ((PN[1] -= Dt) <= 0) { PN[1] = 0.12f; FMobaHit H = CoupS(this, 3); Trait(Ici + LatS(Lieux[0]) * (PN[2] = -PN[2]), Lieux[0], H, Def().Abilities[3]); Moba::Sound(this, TEXT("S_Shoot"), Ici, 0.35f); } } break;
	case 48: if (Rank[1] > 0 && bUne && PU[0].IsValid() && !PU[0]->bDead && FVector::Dist2D(PU[0]->GetActorLocation(), Ici) < 900) { MobaFlux::Impact(this, St, PU[0]->GetActorLocation() + FVector(0, 0, 110), FVector(0, 0, 1), C, 0.25f); } break;
	case 49: if (PN[1] <= 0) { PN[1] = 40; } break;
	case 51:
		if (PN[0] == 1) { if (FVector::Dist2D(Ici, Lieux[1]) > 320) { PN[0] = 2; PT[1] = 5; Accelere(0.3f, 1.8f); if (PZ[1].IsValid()) { PZ[1]->Finit(); } MobaFlux::Impact(this, St, Ici, FVector(0, 0, 1), C, 1.f); } else if (Echu[0]) { PN[0] = 0; } } else if (PN[0] == 2 && Echu[1]) { PN[0] = 0; }
		if (PT[2] <= 0 && Compte(QSpectre)) { for (const TWeakObjectPtr<AMobaZone>& Z : Posees) { if (Z.IsValid() && Z->Code == QSpectre && FVector::Dist2D(Z->GetActorLocation(), Ici) < 370) { StealthT = FMath::Max(StealthT, 0.2f); } } } break;
	case 52: if (StealthT > 0) { PN[3] = 1; } else if (PN[3] > 0) { PN[3] = 0; PN[1] = 1; PT[1] = 4; } if (PT[2] > 0 && bPas) { if (AMobaUnit* U = PU[1].Get()) { MobaFlux::Impact(this, St, U->GetActorLocation() + FVector(0, 0, U->HeadHeight() * 0.8f), FVector(0, 0, 1), C, 0.35f); } } break;
	case 53:
		if (PT[1] > 0)                                                   // la valse
		{
			SetActorRotation(FRotator(0, GetActorRotation().Yaw + 800 * Dt, 0)); if (!bPas) { break; } FMobaHit H = CoupS(this, 3); H.bZone = true;
			for (AMobaUnit* U : G->EnemiesInRadius(Team, Ici, Sort(3).Radius)) { if (U->IsStructure()) { continue; } if (U->Marque(this, QCousu) > 0) { H.Pousse = -75; } else { H.Pousse = -35; } U->TakeHit(this, H); MobaFlux::Foudre(this, Ici + FVector(0, 0, 50), U->GetActorLocation() + FVector(0, 0, 40), C); } MobaFlux::Entaille(this, Ici + FVector(0, 0, 30), GetActorForwardVector(), C, 2.f); Moba::Sound(this, TEXT("S_Slash"), Ici, 0.35f);
		}
		break;
	case 55:
		if (PN[1] > 0) { if (CanalT <= 0) { PN[1] = 0; } else if (bPas) { const FMobaAbility& Ab = Sort(1); Heal((Ab.Heal + Ab.HealPerLevel * (Rank[1] - 1) + Ab.APRatio * Stats.AP) * 0.5f * (2 - PvS(this)), false); MobaFlux::Impact(this, St, Ici + FVector(0, 0, 60), FVector(0, 0, 1), C, 0.4f); } }
		if (PT[1] > 0) { SlowT = 0; } break;
	case 56:
		PN[2] = FMath::Max(0.f, PN[2] - PN[2] * 0.3f * Dt); if (PT[1] > 0 && bDemi) { AMobaHero* B = nullptr; float BD = 2600; for (AMobaHero* X : G->Heroes) { if (X && !X->bDead && X->Team != Team) { const float D = FVector::Dist2D(X->GetActorLocation(), Ici); if (D < BD) { BD = D; B = X; } } } if (B) { B->VuT = FMath::Max(B->VuT, 0.7f); } } if (Echu[1]) { PN[1] = 0; } break;
	case 57:
		if (PT[0] > 0) { FMobaHit H = CoupS(this, 0); for (AMobaUnit* U : G->EnemiesInRadius(Team, Ici, Sort(0).Radius)) { if (!U->IsStructure() && U->Marque(this, QVapeur) <= 0) { U->Marquer(this, QVapeur, 1.2f); Venin57(U, 3); U->TakeHit(this, H); } } if ((PN[4] -= Dt) <= 0) { PN[4] = 0.03f; for (int32 i = 0; i < 2; ++i) { MobaFlux::Sillage(this, St, Ici + FVector(FMath::FRandRange(-40.f, 40.f), FMath::FRandRange(-40.f, 40.f), FMath::FRandRange(-40.f, 60.f)), FVector(0, 0, 1), C, 1.9f); } } }
		if (PT[2] > 0 && (PN[3] -= Dt) <= 0) { PN[3] = 0.32f; Champ(Ici, 130, 2.6f, 0.25f, [](AMobaHero* X, AMobaUnit* U) { if (U->Marque(X, QTrainee) <= 0) { U->Marquer(X, QTrainee, 0.5f); FMobaHit H = CoupS(X, 3); H.Damage *= 0.5f; H.bZone = true; U->TakeHit(X, H); X->Venin57(U, 0.5f); } }, nullptr, 0, false); } break;
	case 58:
		if (bPas) { PN[0] = 0; for (const TWeakObjectPtr<AMobaZone>& Z : Posees) { if (Z.IsValid() && Z->Code == QTrainD && FVector::Dist2D(Z->GetActorLocation(), Ici) < 130) { PN[0] = 1; } } if (PN[0] > 0) { FMobaStats B; B.AD = 8 + 8 * Rank[0]; Donne(QTrainD, B, 0.5f); } } break;
	case 59:
		if (PhaseT[1] > 0 && PZ[0].IsValid()) { static const FLinearColor De[3] = { FLinearColor(0.2f, 0.5f, 1), FLinearColor(1, 0.2f, 0.15f), FLinearColor(1, 0.78f, 0.2f) }; const int32 K = FMath::FloorToInt(Now * 1.7f) % 3; if ((int32)PN[3] != K) { PN[3] = K; for (int32 i = 0; i < PZ[0]->Modele->GetNumMaterials(); ++i) { if (UMaterialInstanceDynamic* D = Cast<UMaterialInstanceDynamic>(PZ[0]->Modele->GetMaterial(i))) { D->SetVectorParameterValue(TEXT("Accent"), De[K]); } } MobaFlux::Impact(this, 0, Ici + FVector(0, 0, 130), FVector(0, 0, 1), De[K], 0.8f); } }
		if (Echu[1] && CanalT > 0) { CanalT = 0; MobaFlux::Impact(this, St, Ici, FVector(0, 0, 1), C, 1.6f); SautEclair(Lieux[0], 9000); MobaFlux::Onde(this, St, GetActorLocation(), 170, C, true); if (FMobaPour Pr(this); bPlayer) { G->FocusPlayerCamera(); } } else if (PT[1] > 0) { if (CanalT <= 0) { PT[1] = 0; } else if (bPas) { MobaFlux::Prepare(this, St, Lieux[0], 120, C, 1 - PT[1] / 1.5f); MobaFlux::Prepare(this, St, Ground(), 120, C, 1 - PT[1] / 1.5f); } } break;
	case 61:
		if (Echu[0]) { PN[0] = 0; } if (PT[1] > 0) { FaceTo(Ici + Lieux[0] * 300, Dt, 30); }
		if (PT[2] > 0) { for (AMobaHero* X : G->Heroes) { if (X && !X->bDead && X->Team == Team && X->AEffet(QClan)) { X->SlowT = 0; } } } break;
	case 62: PN[2] = FMath::Max(0.f, PN[2] - 0.02f * Stats.HP * Dt * (Now - LastHeroHitTime > 3 ? 3 : 0.5f)); break;
	case 63: if (Echu[0]) { PN[0] = 0; } break;
	case 64:
		if (bPas) { for (AMobaHero* X : G->Heroes) { if (!X || X->bDead || X->Team == Team || !X->bVisibleToEnemy || FVector::Dist2D(X->GetActorLocation(), Ici) > 850 || X->Marque(this, QFaible) > 0 || X->Marque(this, QFaibleCD) > 0) { continue; } Point64(X, 1 << FMath::RandRange(0, 3), 9); } }
		if (AMobaUnit* U = PU[1].Get()) { if (PT[2] > 0 && U->bDead && PN[2] > 0) { PT[2] = 0; Faena64(U->GetActorLocation()); } } break;
	case 65: bFantome = true; if (PT[1] > 0) { PN[2] += GetVelocity().Size2D() * Dt; if (bPas) { MobaFlux::Pas(this, Ground(), 1.5f); } } else if (PN[1] > 0) { PN[1] = 0; } if (Echu[0]) { PN[0] = 0; } if (bPas) { bStats = true; } break;
	case 66: for (int32 i = 4; i < 7; ++i) { PN[i] = FMath::Max(0.f, PN[i] - Dt); } if (Echu[0]) { PN[0] = 0; } break;
	case 67:
		if (Echu[0]) { PN[0] = 0; }
		if (PT[1] > 0) { FaceTo(Ici + Lieux[0] * 300, Dt, 30); if (bPas) { FMobaHit H = CoupS(this, 2); H.bZone = true; for (AMobaUnit* U : Eventail(Lieux[0], Sort(2).Range, Sort(2).Angle)) { U->TakeHit(this, H); } for (int32 j = -1; j <= 1; ++j) { const FVector D = Lieux[0].RotateAngleAxis(j * 24.f + FMath::FRandRange(-8.f, 8.f), FVector::UpVector); MobaFlux::Entaille(this, Ici + D * 260 + FVector(0, 0, 40), D, C, 1.1f); } Moba::Sound(this, TEXT("S_Slash"), Ici, 0.4f); } } break;
	case 68: if (Echu[1]) { bStats = true; } if (PT[1] > 0 && (PN[4] -= Dt) <= 0) { PN[4] = 0.05f; const float A0 = Now * 300; MobaFlux::Sillage(this, St, Ici + FVector(120, 0, 110).RotateAngleAxis(A0, FVector::UpVector), FVector(0, 1, 0).RotateAngleAxis(A0, FVector::UpVector), C, 1.3f); } break;
	case 69:
	{
		if (Echu[2]) { ChangeForme(0); } const float Rr = Forme ? 330 : Sort(1).Radius;
		if (PT[1] > 0) { if (bPas) { FMobaHit H = CoupS(this, 1); H.Damage *= Forme ? 0.7f : 0.5f; H.bZone = true; for (AMobaUnit* U : G->EnemiesInRadius(Team, Ici, Rr)) { if (!U->IsStructure()) { U->TakeHit(this, H); } } } if ((PN[4] -= Dt) <= 0) { PN[4] = 0.04f; const FVector D = FVector(1, 0, 0).RotateAngleAxis(FMath::FRandRange(0.f, 360.f), FVector::UpVector); MobaFlux::Sillage(this, St, Ici + D * Rr * 0.8f - FVector(0, 0, 50), LatS(D), C, 1.6f); } }
		if (Forme && bCorps)                                             // battement d'ailes, bond et morsure du dragon
		{
			if (AttackAnimT > 0) { AttackAnimT = FMath::Max(0.f, AttackAnimT - Dt); } Model->SetRelativeLocation(FVector(0, 0, -GetCapsuleComponent()->GetUnscaledCapsuleHalfHeight() + Haut));
			if (UMobaBeteAnim* B = Bete()) { Corps->bPauseAnims = StaseT > 0; if (bDashing && PN[7] <= 0) { B->Geste(EGeste::Bond, 0.7f, 0, 0.05f); } PN[7] = bDashing ? 1 : 0; }
			for (UMaterialInstanceDynamic* D : ModelMats) { if (D) { D->SetScalarParameterValue(TEXT("Opaque"), Opaque); D->SetScalarParameterValue(TEXT("Ghost"), IsStealthed() ? 1.f : 0.f); } }
		}
		break;
	}
	case 70: if (Echu[0]) { PN[0] = 0; } break;
	case 72: if (PT[1] > 0) { HP = FMath::Min(Stats.HP, HP + (0.035f + 0.001f * Level) * Stats.HP * Dt); if (bPas) { MobaFlux::Impact(this, St, Ici + FVector(0, 0, 60), FVector(0, 0, 1), C, 0.5f); } } if (PT[3] > 0 && bPas) { MobaFlux::Impact(this, St, Ici + FVector(FMath::FRandRange(-40.f, 40.f), FMath::FRandRange(-40.f, 40.f), 60), FVector(0, 0, 1), C, 0.5f); } break;
	case 74:
		if (PT[1] > 0) { if (bDemi) { for (AMobaUnit* U : G->EnemiesInRadius(Team, Ici, 325)) { if (!U->IsStructure()) { FrappePlus(U, Par(6, 26) + 0.1f * Stats.AP + FMath::Min(0.006f * U->Stats.HP, 40.f), true); } } } if ((PN[4] -= Dt) <= 0) { PN[4] = 0.05f; const FVector D = FVector(1, 0, 0).RotateAngleAxis(Now * 420, FVector::UpVector); MobaFlux::Sillage(this, St, Ici + D * 290 - FVector(0, 0, 30), LatS(D), C, 1.4f); } }
		if (DuelT > 0) { AMobaUnit* U = Duel.Get(); if (!U || U->bDead) { DuelT = 0; if (PZ[0].IsValid()) { PZ[0]->Finit(); } } } break;
	case 77: if (Echu[0] || Echu[1]) { bStats = true; } break;
	case 78:
		if (PT[0] > 0)
		{
			if ((PN[4] -= Dt) <= 0) { PN[4] = 0.05f; MobaFlux::Sillage(this, St, Ici + FVector(FMath::FRandRange(-50.f, 50.f), FMath::FRandRange(-50.f, 50.f), 0), FVector(0, 0, 1), C, 1.5f); MobaFlux::Pas(this, Ground(), 1.2f); }
			const AMobaUnit* Pr = nullptr; for (AMobaUnit* U : G->EnemiesInRadius(Team, Ici, 75)) { if (!U->IsStructure() && U->Kind != EMobaKind::Minion && U->Kind != EMobaKind::Ward) { Pr = U; } } if (Pr) { const float K = 1 - PT[0] / 6; PT[0] = 0; PhaseT[0] = 0; FMobaHit H = CoupS(this, 0); H.Damage *= 0.7f + 0.6f * K; H.PousseDe = Ici; H.bZone = true; Eclate(Ici, Sort(0).Radius, H, C, true); G->ShakeCamera(Ici, 0.6f); }
		}
		break;
	case 80:
		if (PN[0] > 0) { if (CanalT <= 0) { PN[0] = 0; } else if (bPas) { FMobaHit H = CoupS(this, 1); H.Damage /= 8; H.bZone = true; for (AMobaUnit* U : G->EnemiesInRadius(Team, Ici, Sort(1).Radius)) { if (U->IsStructure()) { continue; } U->TakeHit(this, H); Heal(H.Damage * (U->IsHero() ? 0.6f : 0.35f), false); MobaFlux::Foudre(this, U->GetActorLocation() + FVector(0, 0, 40), Ici + FVector(0, 0, 60), C); } } }
		if (PT[0] > 0 && bDemi) { FMobaHit H = CoupS(this, 3); for (float& Q : H.CC) { Q = 0; } H.Damage *= 0.5f; H.bZone = true; for (AMobaUnit* U : G->EnemiesInRadius(Team, Ici, Sort(3).Radius)) { if (!U->IsStructure()) { U->TakeHit(this, H); } } }
		if (PT[0] > 0 && (PN[4] -= Dt) <= 0) { PN[4] = 0.03f; const float A0 = FMath::FRandRange(0.f, 360.f), Rr = Sort(3).Radius * FMath::FRandRange(0.3f, 1.f); MobaFlux::Sillage(this, St, Ici + FVector(Rr, 0, FMath::FRandRange(0.f, 130.f)).RotateAngleAxis(A0, FVector::UpVector), FVector(0, 1, 0).RotateAngleAxis(A0, FVector::UpVector), C, 1.7f); }
		if (bPas) { for (const TWeakObjectPtr<AMobaBalise>& B : Balises) { if (!B.IsValid() || B->bDead) { continue; } for (AMobaUnit* U : G->EnemiesInRadius(Team, B->GetActorLocation(), 190)) { if (U->IsHero() && U->Marque(this, QPeurB) <= 0) { U->Marquer(this, QPeurB, 25); U->Marquer(this, QPeurR, 5); U->VuT = FMath::Max(U->VuT, 2.f); U->TakeHit(this, CtrlCC(ECC::Peur, 0.6f)); MobaFlux::Onde(this, St, B->GetActorLocation(), 170, C, true); } } } } break;
	case 81:
		if (PT[0] <= 0)
		{
			PT[0] = 10; if (G->MatchTime < 20) { break; } GainGold(5 + Level / 3, true); AMobaHero* B = nullptr; for (AMobaHero* X : G->Heroes) { if (X && !X->bDead && X->Team == Team && FVector::Dist2D(X->GetActorLocation(), Ici) < 900 && PvS(X) < 0.98f && (!B || PvS(X) < PvS(B))) { B = X; } } if (B) { Soigne(B, Par(16, 75) + 0.1f * Stats.AP); MobaFlux::Impact(this, St, B->GetActorLocation() + FVector(0, 0, 60), FVector(0, 0, 1), C, 0.8f); }
		}
		break;
	case 82: if (bUne) { for (AMobaHero* X : G->Heroes) { if (X && !X->bDead && X->Team == Team && FVector::Dist2D(X->GetActorLocation(), Ici) < 800) { X->HP = FMath::Min(X->Stats.HP, X->HP + 2 + 0.3f * Level + 0.012f * (X->Stats.HP - X->HP)); } } } break;
	case 83:
		if (PN[0] > 0)                                                   // posee sur l'epaule d'un allie
		{
			AMobaUnit* U = PU[0].Get(); if (!U || U->bDead || Fige() || Force()) { PN[0] = 0; PU[0] = nullptr; bFantome = false; PhaseT[1] = 0; Cooldown[1] = AbilityCD(1); break; }
			IntouchT = FMath::Max(IntouchT, 0.15f); bFantome = true; PhaseT[1] = 600; if (Order != EMobaOrder::Idle) { OrderStop(); } SetActorLocation(U->GetActorLocation() - U->GetActorForwardVector() * 45 + LatS(U->GetActorForwardVector()) * 40 + FVector(0, 0, 105 + 8 * FMath::Sin(Now * 2.6f))); SetActorRotation(U->GetActorRotation());
			if (bPas) { MobaFlux::Sillage(this, St, GetActorLocation() - FVector(0, 0, 60), FVector(0, 0, -1), C, 0.8f); }
		}
		break;
	case 84:
		if (bDemi && PN[0] > 0)
		{
			const int32 K = (int32)PN[0], R = FMath::Max(1, Rank[K - 1]); FMobaStats B; B.AD = 3 + 3 * R; B.AP = 5 + 5 * R; for (AMobaHero* X : G->Heroes) { if (!X || X->bDead || X->Team != Team || FVector::Dist2D(X->GetActorLocation(), Ici) > 700) { continue; } if (K == 1) { X->Donne(QChanson, B, 1.1f); } else if (K == 2) { X->HP = FMath::Min(X->Stats.HP, X->HP + 2 + 2 * R + 0.015f * Stats.AP); } else { X->Accelere(0.05f + 0.012f * R, 0.8f); } }
			MobaFlux::Impact(this, St, Ici + FVector(FMath::FRandRange(-60.f, 60.f), FMath::FRandRange(-60.f, 60.f), 90), FVector(0, 0, 1), K == 1 ? FLinearColor(1, 0.75f, 0.3f) : (K == 2 ? FLinearColor(0.4f, 1, 0.5f) : C), 0.35f);
		}
		break;
	case 86: if (Rank[1] + Rank[0] > 0 && PT[0] <= 0) { PT[0] = 13 - 0.35f * Level; if (Compte(QGraine) < 6 && !InFountain()) { Graine86(Ici + FVector(FMath::FRandRange(190.f, 330.f), 0, 0).RotateAngleAxis(FMath::FRandRange(0.f, 360.f), FVector::UpVector)); } } break;
	case 87: for (AMobaHero* X : G->Heroes) { if (X && !X->bDead && X->Marque(this, QNoir) > 0) { if (X->Boucliers.ContainsByPredicate([](const FBouclier& B) { return B.bMagie && B.V > 0; })) { X->InarretT = FMath::Max(X->InarretT, 0.12f); if (bPas) { MobaFlux::Impact(this, St, X->GetActorLocation() + FVector(0, 0, 30), FVector(0, 0, 1), C, 0.4f); } } else { X->Demarquer(this, QNoir); } } } break;
	case 89: if (Echu[0]) { PN[0] = 0; } if (PT[1] > 0 && bPas) { if (AMobaUnit* U = PU[0].Get()) { if (U->bDead || U == this) { PT[1] = 0; } else if (FVector::Dist2D(U->GetActorLocation(), Ici) < 1100) { MobaFlux::Foudre(this, Ici + FVector(0, 0, 50), U->GetActorLocation() + FVector(0, 0, 50), C); } } } break;
	default: break;
	}
}
/** Une graine attend dans l'herbe. */
void AMobaHero::Graine86(const FVector& P)
{
	FVector Q; if (!Moba::ProjectToNav(this, P, Q, 200)) { return; } if (Compte(QGraine) >= 8) { for (const TWeakObjectPtr<AMobaZone>& Z : Posees) { if (Z.IsValid() && Z->Code == QGraine) { Z->Code = 0; Z->Finit(); break; } } }
	if (AMobaZone* Z = Champ(Q, 45, 35, 1, nullptr, TEXT("SM_P_Graine"), QGraine)) { Z->bEffets = false; Z->Arme = 1; Z->Piege = [](AMobaZone* X, AMobaUnit* U) { if (!U->IsHero()) { return false; } U->VuT = FMath::Max(U->VuT, 3.f); X->Code = 0; return true; }; }
}

int32 AMobaHero::Compteur60() const
{
	switch (HeroIdx)
	{
	case 31: return (int32)PN[0];
	case 32: case 37: case 58: case 68: case 81: return FMath::CeilToInt(PT[0]);
	case 34: return Combien(EPet::Figurant);
	case 42: return 6 - (int32)PN[0];
	case 41: case 72: return PT[0] > 0 ? FMath::CeilToInt(PT[0]) : -1;
	case 43: case 61: case 63: case 67: case 70: case 87: return (int32)PN[0];
	case 44: return (int32)PN[0];
	case 45: return Compte(QLame);
	case 49: return (int32)PN[1];
	case 62: return (int32)PN[2];
	case 74: return (int32)PN[1];
	case 75: return (int32)PN[0];
	case 84: return (int32)PN[1];
	case 86: return Compte(QGraine);
	default: return -1;
	}
}
FName AMobaHero::Tir60() const
{
	switch (HeroIdx)
	{
	case 43: return ModS(TEXT("SM_P_FlecheVerre"));
	case 45: return ModS(TEXT("SM_P_EventailLame"));
	case 46: return ModS(TEXT("SM_P_Piquant"));
	case 48: return ModS(TEXT("SM_P_JavelotFer"));
	case 50: return ModS(TEXT("SM_P_Bille"));
	case 59: return ModS(TEXT("SM_P_CarteJeu"));
	default: return NAME_None;
	}
}
