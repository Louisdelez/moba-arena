#include "MobaArene.h"
#include "MobaArena.h"
#include "MobaCartes.h"
#include "MobaCompagnons.h"
#include "MobaFx.h"
#include "MobaGameMode.h"
#include "MobaHero.h"
#include "MobaMods.h"
#include "MobaParticules.h"
#include "MobaPaysage.h"
#include "MobaPlayerController.h"
#include "MobaVision.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/World.h"
#include "TimerManager.h"

namespace
{
	const FLinearColor KOrL(1.f, 0.82f, 0.42f), KSang(1.f, 0.32f, 0.26f), KRosee(0.45f, 0.95f, 0.72f);
	constexpr float KFleur0 = 15, KFleurR = 25, KCardon0 = 5, KCardonR = 20, KReleve = 3, KRayonR = 200;
	int32 De(int32 N) { return N > 0 ? FMath::RandRange(0, N - 1) : 0; }
}

const TCHAR* AMobaArene::NomDuo(int32 D) { static const TCHAR* N[NbDuos] = { TEXT("Fil d’or"), TEXT("Fil de sang"), TEXT("Fil d’azur"), TEXT("Fil de mousse"), TEXT("Fil de nacre"), TEXT("Fil de cuivre"), TEXT("Fil de nuit"), TEXT("Fil de givre") }; return N[FMath::Clamp(D, 0, NbDuos - 1)]; }
FLinearColor AMobaArene::CouleurDuo(int32 D) const
{
	static const FLinearColor C[NbDuos] = { FLinearColor(1.f, 0.74f, 0.22f), FLinearColor(0.95f, 0.20f, 0.20f), FLinearColor(0.22f, 0.55f, 1.f), FLinearColor(0.42f, 0.80f, 0.28f), FLinearColor(0.96f, 0.80f, 0.86f), FLinearColor(0.90f, 0.46f, 0.18f), FLinearColor(0.55f, 0.38f, 0.95f), FLinearColor(0.45f, 0.90f, 0.98f) };
	return C[TeinteDe[FMath::Clamp(D, 0, NbDuos - 1)]];
}

// ================================================================= Entrer
void AMobaArene::Prepare()
{
	Duos.SetNum(NbDuos); for (int32 i = NbDuos - 1; i > 0 && !Moba::Miroir(); --i) { Swap(TeinteDe[i], TeinteDe[De(i + 1)]); }
	const int32 N = Moba::Carte().Champions(); Tous.SetNum(N); for (int32 i = 0; i < N; ++i) { Tous[i].Duo = i / 2; Tous[i].Humeur = FMath::FRand() * 6; Tous[i].Relances = Moba::Lice().Relances; }
}
EMobaTeam AMobaArene::CampDe(int32 K) const { return K < 2 && !Moba::Serveur() ? EMobaTeam::Blue : (EMobaTeam)(3 + K / 2); }
FVector AMobaArene::Arrivee(int32 K)
{
	// Chaque duo a son coin du marche, autour des etals
	const float A = (K / 2) * 2 * PI / NbDuos + PI / 2; const FVector2D D(FMath::Cos(A), FMath::Sin(A)); return Pres(Zone(0).C + FVector2D(0, 330) + D * (K / 2 == 0 ? 130.f : 560.f) + FVector2D(-D.Y, D.X) * (K & 1 ? 85.f : -85.f), 900);
}
void AMobaArene::Besoins(TArray<FString>& L) const
{
	Super::Besoins(L); for (const TCHAR* M_ : { TEXT("SM_E_RoseeO"), TEXT("SM_E_RoseeF"), TEXT("SM_E_CardonO"), TEXT("SM_E_CardonF"), TEXT("SM_E_Pilier"), TEXT("SM_E_PilierSol"), TEXT("SM_E_Passe"), TEXT("SM_E_Herse"), TEXT("SM_E_Porte"), TEXT("SM_E_Couteau"), TEXT("SM_E_Fosse") }) { L.AddUnique(M_); }
}
void AMobaArene::Depart()
{
	AMobaGameMode* G = Jeu(); for (int32 i = 0; i < Tous.Num() && i < G->Heroes.Num(); ++i)
	{
		FLutteur& L = Tous[i]; AMobaHero* H = G->Heroes[i]; L.H = H; if (!H) { continue; } L.Force = FMath::Clamp(G->Difficulte + (FMath::FRand() < 0.25f ? FMath::RandRange(-1, 1) : 0), 0, 2); if (G->Difficulte == 0) { L.Force = 0; }
		if (Moba::Miroir()) { continue; } FMemory::Memzero(H->Runes); H->bRunes = false; H->Gold = 0; H->Balise = -1; H->BaliseN = 0; H->Items.Reset(); H->Etat.Reset(); H->DemandeStats();
	}
	if (Moba::Miroir()) { return; } Manche = 0; Moment = ELice::Marche; NouvelleManche();
}
AMobaArene::FLutteur* AMobaArene::Trouve(const AMobaHero* H) { if (!H) { return nullptr; } for (FLutteur& L : Tous) { if (L.H.Get() == H) { return &L; } } return nullptr; }
AMobaArene::FLutteur* AMobaArene::Equipier(const FLutteur& L) { const int32 i = (int32)(&L - Tous.GetData()) ^ 1; return Tous.IsValidIndex(i) ? &Tous[i] : nullptr; }
AMobaArene::FDuel* AMobaArene::DuelDe(const FLutteur& L) { const int32 i = Duos.IsValidIndex(L.Duo) ? Duos[L.Duo].Duel : -1; return Duels.IsValidIndex(i) ? &Duels[i] : nullptr; }
bool AMobaArene::Comptoir(const AMobaHero* H) const { const FLutteur* L = Trouve(H); return L && !EnCombat(*L) && Duos[L->Duo].Place == 0; }

// ================================================================= Broderies
bool AMobaArene::Va(const AMobaHero* H, EPour P)
{
	const FMobaHeroDef& D = H->Def(); switch (P)
	{
	case EPour::Physique: return !H->Magique(); case EPour::Magie: return H->Magique(); case EPour::Melee: return !D.bRanged; case EPour::Distance: return D.bRanged;
	case EPour::Defense: return D.Role.StartsWith(TEXT("Tank")) || D.Role.StartsWith(TEXT("Comb")); case EPour::Soutien: return D.Role.StartsWith(TEXT("Sout")) || D.Role.StartsWith(TEXT("Tank")); default: return true;
	}
}
void AMobaArene::Additionne(FLutteur& L)
{
	const TArray<FMobaBroderie>& T = Moba::Lice().Brod; FSomme Q; float Ta = 1;
	for (int16 i : L.Brod)
	{
		const FMobaBroderie& B = T[i]; if (B.Fleurs > 0) { Q.Fleurs = FMath::Max(Q.Fleurs, B.Fleurs); } if (B.Invocateurs > 0) { Q.Invo *= B.Invocateurs; } Q.Garde += B.Garde; Q.Degats += B.Degats; Q.Loin += B.Loin; Q.TropPlein = FMath::Max(Q.TropPlein, B.TropPlein); Q.Partage = FMath::Max(Q.Partage, B.Partage); Q.Releve = FMath::Max(Q.Releve, B.Releve); Q.Acheve = FMath::Max(Q.Acheve, B.Acheve);
		Q.DonsOr += B.DonsOr; Q.Ralentis += B.Ralentis; Q.PvActuels += B.PvActuels; Q.Ensemble += B.Ensemble; Q.Traque = FMath::Max(Q.Traque, B.Traque); Q.Passeur = FMath::Max(Q.Passeur, B.Passeur); Q.Souffle = FMath::Max(Q.Souffle, B.Souffle); if (B.Secours > 0) { Q.Secours = B.Secours; } Ta *= B.Taille; Q.bLames |= B.bLames; Q.bBond |= B.bBond; Q.bVoile |= B.bVoile;
	}
	if (const FMobaDecret* D = LeDecret()) { Ta *= D->Taille; } Q.Taille = FMath::Clamp(Ta, 0.6f, 1.75f); L.Q = Q; if (AMobaHero* H = L.H.Get()) { Gabarit(H, Q.Taille); if (!Moba::Miroir()) { H->DemandeStats(); } }
}
void AMobaArene::Coud(FLutteur& L, int32 i)
{
	const TArray<FMobaBroderie>& T = Moba::Lice().Brod; AMobaHero* H = L.H.Get(); if (!T.IsValidIndex(i) || L.Brod.Contains(i) || !H) { return; } const FMobaBroderie& B = T[i]; L.Brod.Add((int16)i);
	L.Cumul.Add(B.Cumul >= 0 && B.bAvant ? FMath::Min(B.CumulMax, B.Cumul == 0 ? H->Kills : (B.Cumul == 1 ? L.Defaites : Manche)) : 0); L.Relances += B.Relances; if (B.Or > 0) { H->GainGold(B.Or, true); }
	Additionne(L); H->RecomputeStats(); if (!EnCombat(L)) { H->HP = H->Stats.HP; H->Mana = H->Stats.Mana; }
	for (int32 P : B.Tirage) { FOffre O; O.Sorte = 0; O.Palier = (uint8)P; Tire(L, O); if (O.C[0] >= 0) { Coud(L, O.C[0]); if (FMobaPour Pr(H); H->bPlayer) { Jeu()->Announce(T[O.C[0]].Nom, FMobaLice::Teinte(P), false); } } }
}
/** Trois cartes differentes, qui servent a ce champion. */
void AMobaArene::Tire(FLutteur& L, FOffre& O, int32 Seule)
{
	const FMobaLice& T = Moba::Lice(); const AMobaHero* H = L.H.Get(); if (!H) { return; } TArray<int32> Pris; for (int32 k = 0; k < 3; ++k) { if (O.C[k] >= 0) { Pris.Add(O.C[k]); } }
	for (int32 k = 0; k < 3; ++k)
	{
		if (Seule >= 0 && k != Seule) { continue; } TArray<TPair<int32, float>> Q; float Somme_ = 0; const int32 N = O.Sorte == 2 ? T.Forge.Num() : (O.Sorte == 3 ? T.Decrets.Num() : T.Brod.Num());
		for (int32 i = 0; i < N; ++i)
		{
			if (Pris.Contains(i)) { continue; } float W = 1; if (O.Sorte < 2) { const FMobaBroderie& B = T.Brod[i]; if (B.Palier != O.Palier || L.Brod.Contains(i)) { continue; } W = Va(H, B.Pour) ? (B.Pour == EPour::Tous ? 1.f : 1.35f) : (B.Pour == EPour::Defense || B.Pour == EPour::Soutien ? 0.25f : 0.f); } else if (O.Sorte == 2) { W = Va(H, T.Forge[i].Pour) ? 1.f : 0.f; } else if (i == Decret) { continue; }
			if (W > 0) { Q.Add({ i, W }); Somme_ += W; }
		}
		if (!Q.Num()) { if (Seule < 0) { O.C[k] = -1; } continue; } float R = FMath::FRand() * Somme_; int32 V = Q.Last().Key; for (const auto& X : Q) { R -= X.Value; if (R <= 0) { V = X.Key; break; } } O.C[k] = (int16)V; O.P[k] = O.Palier; Pris.Add(V);
	}
}
void AMobaArene::Ouvre(FLutteur& L, uint8 Sorte, uint8 Palier) { FOffre O; O.Sorte = Sorte; O.Palier = Palier; Tire(L, O); if (O.C[0] >= 0) { L.File.Add(O); L.bPret = false; if (L.OffreT <= 0) { L.OffreT = FMath::FRandRange(1.2f, 4.f); } } }
void AMobaArene::Prend(FLutteur& L, int32 i)
{
	if (!L.File.Num() || i < 0 || i > 2) { return; } const FOffre O = L.File[0]; if (O.C[i] < 0) { return; } L.File.RemoveAt(0); AMobaHero* H = L.H.Get(); if (!H) { return; }
	switch (O.Sorte) { case 0: case 1: Coud(L, O.C[i]); break; case 2: Moba::Lice().Forge[O.C[i]].Donne(L.Forge, O.P[i]); ++L.NForge; H->RecomputeStats(); if (!EnCombat(L)) { H->HP = H->Stats.HP; H->Mana = H->Stats.Mana; } break; default: L.Vote = O.C[i]; break; }
	if (FMobaPour Pr(H); H->bPlayer) { Moba::Sound2D(this, O.Sorte == 2 ? TEXT("Te_forge") : TEXT("U_carte"), 0.55f); } L.OffreT = FMath::FRandRange(0.8f, 2.f);
	// Ce qui a ete choisi change le reste de la file : une broderie deja portee ne se propose plus
	for (FOffre& X : L.File) { if (X.Sorte < 2) { for (int32 k = 0; k < 3; ++k) { if (L.Brod.Contains(X.C[k])) { X.C[k] = -1; Tire(L, X, k); } } } }
}
void AMobaArene::Carte(const FOffre& O, int32 i, FString& Nom, FString& Texte, FString& Image_, FLinearColor& C) const
{
	const FMobaLice& T = Moba::Lice(); const int32 V = O.C[i]; if (V < 0) { return; }
	if (O.Sorte < 2) { const FMobaBroderie& B = T.Brod[V]; Nom = B.Nom; Texte = B.Texte; if (B.Force > 0) { Texte += FString::Printf(TEXT(" +%d %s."), FMath::RoundToInt(Tous.Num() && Tous[0].H.IsValid() && Tous[0].H->Magique() ? B.Force : B.Force * 0.6f), Tous.Num() && Tous[0].H.IsValid() && Tous[0].H->Magique() ? TEXT("puissance") : TEXT("attaque")); } Image_ = TEXT("T_UI_E_") + B.Cle; C = FMobaLice::Teinte(B.Palier); }
	else if (O.Sorte == 2) { const FMobaDonForge& D = T.Forge[V]; Nom = D.Nom; Texte = D.Phrase(O.P[i]) + TEXT(", pour toute la partie."); Image_ = TEXT("T_UI_E_") + D.Cle; C = FMobaLice::Teinte(O.P[i]); }
	else { const FMobaDecret& D = T.Decrets[V]; Nom = D.Nom; Texte = D.Texte; Image_ = TEXT("T_UI_E_") + D.Cle; C = KOrL; }
}
void AMobaArene::Grandit(FLutteur& L, int32 Quand)
{
	const TArray<FMobaBroderie>& T = Moba::Lice().Brod; bool b = false; for (int32 i = 0; i < L.Brod.Num(); ++i) { const FMobaBroderie& B = T[L.Brod[i]]; if (B.Cumul == Quand && L.Cumul[i] < B.CumulMax) { ++L.Cumul[i]; b = true; } } if (b && L.H.IsValid()) { L.H->DemandeStats(); }
}
void AMobaArene::Stats(const AMobaHero* H, FMobaStats& S) const
{
	const FLutteur* L = Trouve(H); if (!L) { return; } const TArray<FMobaBroderie>& T = Moba::Lice().Brod; float F = 0, Pv = 0, Part_ = 0;
	for (int32 i = 0; i < L->Brod.Num(); ++i) { const FMobaBroderie& B = T[L->Brod[i]]; S.Plus(B.S); S.Plus(B.Niveau, H->Level); F += B.Force; Pv += B.PvPart; Part_ += B.StatsPart; if (B.Cumul >= 0 && L->Cumul[i] > 0) { S.Plus(B.CumulS, L->Cumul[i]); F += B.CumulForce * L->Cumul[i]; } }
	S.Plus(L->Forge); if (F > 0) { const float Ap = S.AP, Ad = S.AD * 1.67f; if (FMath::Abs(Ap - Ad) < 1 ? H->Def().Abilities[0].bMagic : Ap > Ad) { S.AP += F; } else { S.AD += F * 0.6f; } }
	if (Part_ > 0) { FMobaStats X = S; S.Plus(X, Part_); } if (const FMobaDecret* D = LeDecret()) { S.Hate += D->Hate; Pv += D->PvPart; } if (Pv > 0) { S.HP += (H->Nu.HP + S.HP) * Pv; }
}
void AMobaArene::Regles(const AMobaHero* H, TArray<const FMobaRegleMod*>& Out) const { if (const FLutteur* L = Trouve(H)) { for (int16 i : L->Brod) { for (const FMobaRegleMod& R : Moba::Lice().Brod[i].Regles) { if (R.Quand != EQuand::Actif) { Out.Add(&R); } } } } }
float AMobaArene::KInvo(const AMobaHero* H) const { const FLutteur* L = Trouve(H); return 0.35f * (L ? L->Q.Invo : 1.f); }
float AMobaArene::Paire(const FLutteur& L) const { const FLutteur* E = Equipier(L); if (!E || !L.H.IsValid() || !E->H.IsValid() || E->H->bDead || FVector::DistSquared2D(L.H->GetActorLocation(), E->H->GetActorLocation()) > 490000) { return 0; } return FMath::Max(L.Q.Ensemble, E->Q.Ensemble); }

// ================================================================= Coups
/** Moins que zero : ce coup n'existe pas, les deux ne se battent pas ensemble. */
float AMobaArene::Mesure(AMobaUnit* V, AMobaUnit* S, const FMobaHit& Hit)
{
	const AMobaHero* Vh = Cast<AMobaHero>(V); const FLutteur* B = Trouve(Vh ? Vh : AMobaGameMode::Auteur(V)); const FLutteur* A = S ? Trouve(AMobaGameMode::Auteur(S)) : nullptr; if (!B) { return 1; } if (!EnCombat(*B) || Moment != ELice::Combat) { return -1; }
	const FDuel* D = DuelDe(*B); if (!D || D->bFini) { return -1; } if (A && A->Duo != B->Duo && Duos[A->Duo].Duel != Duos[B->Duo].Duel) { return -1; } float K = 1;
	if (A && A != B)
	{
		K += A->Q.Degats; if (A->Q.Loin > 0) { K += A->Q.Loin * FMath::Clamp((FVector::Dist2D(V->GetActorLocation(), A->H->GetActorLocation()) - 250) / 550.f, 0.f, 1.f); } if (A->Q.Ralentis > 0 && (V->SlowT > 0 || V->Fige() || V->RootT > 0)) { K += A->Q.Ralentis; } K += Paire(*A);
	}
	if (Vh) { K *= (1 - FMath::Min(0.8f, B->Q.Garde)) * (1 - FMath::Min(0.8f, Paire(*B))); } return FMath::Max(0.f, K);
}
void AMobaArene::Blesse(AMobaUnit* V, AMobaUnit* S, float Total, const FMobaHit& Hit)
{
	AMobaHero* H = Cast<AMobaHero>(V); FLutteur* B = Trouve(H); FLutteur* A = S ? Trouve(AMobaGameMode::Auteur(S)) : nullptr; if (!B) { return; } B->Recu += Total;
	if (A && A != B && A->Duo != B->Duo) { A->Donne += Total; A->DonneR += Total; if (Hit.bAttaque && A->Q.PvActuels > 0 && V->HP > 1) { A->H->FrappePlus(V, V->HP * A->Q.PvActuels, false); if (V->bDead) { return; } } if (A->Q.Acheve > 0 && V->HP > 0 && V->HP < V->Stats.HP * A->Q.Acheve) { MobaFlux::Entaille(this, V->GetActorLocation(), (V->GetActorLocation() - S->GetActorLocation()).GetSafeNormal2D(), KSang, 1.6f); V->HP = 0; } }
	if (B->Q.Secours > 0 && B->SecoursT <= 0 && V->HP > 0 && V->HP < V->Stats.HP * 0.3f) { B->SecoursT = B->Q.Secours; V->AddShield(FMath::Lerp(80.f, 420.f, (V->Level - 1) / 17.f), 5); MobaFlux::Onde(this, 0, V->GetActorLocation(), 120, KOrL); }
}
void AMobaArene::Soigne(AMobaUnit* U, float Rendu, float Trop)
{
	FLutteur* L = Trouve(Cast<AMobaHero>(U)); if (!L || bPartage) { return; } L->Soins += Rendu; if (L->Q.TropPlein > 0 && Trop > 1 && U->Shield < U->Stats.HP * L->Q.TropPlein) { U->AddShield(FMath::Min(Trop, U->Stats.HP * L->Q.TropPlein - U->Shield), 6); }
	FLutteur* E = Equipier(*L); if (E && E->H.IsValid() && !E->H->bDead && EnCombat(*L)) { const float P = FMath::Max(L->Q.Partage, E->Q.Partage); if (P > 0 && Rendu + Trop > 2) { bPartage = true; E->H->Heal((Rendu + Trop) * P, false); bPartage = false; } }
}
bool AMobaArene::Pare(AMobaHero* H) { FLutteur* L = Trouve(H); if (!L || !L->bVoile || !EnCombat(*L)) { return false; } L->bVoile = false; return true; }
bool AMobaArene::Sauve(AMobaHero* H)
{
	FLutteur* L = Trouve(H); if (!L || L->bSouffle || L->Q.Souffle <= 0 || !EnCombat(*L)) { return false; } L->bSouffle = true; H->Purifie(true); H->HP = H->Stats.HP * L->Q.Souffle; H->IntouchT = 0.6f; MobaFlux::Onde(this, 6, H->GetActorLocation(), 230, KOrL); AMobaFx::Column(this, H->GetActorLocation(), 90, 560, KOrL, 0.9f); Moba::Sound(this, TEXT("S_Buff"), H->GetActorLocation(), 0.7f); return true;
}
bool AMobaArene::Bondit(AMobaHero* H, const FVector& Vers)
{
	const FLutteur* L = Trouve(H); if (!L || !L->Q.bBond || !EnCombat(*L)) { return false; } FVector D = Vers - H->GetActorLocation(); D.Z = 0; if (D.Size() < 30) { D = H->GetActorForwardVector(); } const FVector P = Pres(FVector2D(H->GetActorLocation() + D.GetSafeNormal() * 550), 400); const FLinearColor C = H->Def().Accent;
	H->IntouchT = FMath::Max(H->IntouchT, 0.5f); H->DashTo(P, 1900, nullptr); MobaFlux::Elan(this, H->Style(), H->GetActorLocation(), D.GetSafeNormal(), C); Moba::Sound(this, TEXT("S_Dash"), H->GetActorLocation(), 0.6f); return true;
}
void AMobaArene::Mort(AMobaUnit* V, AMobaHero* Par)
{
	AMobaHero* H = Cast<AMobaHero>(V); FLutteur* L = Trouve(H); if (!L) { return; } L->ReleveT = 0; if (FLutteur* K = Trouve(Par); K && K->Duo != L->Duo) { Grandit(*K, 0); }
	const FLutteur* E = Equipier(*L); L->RetourT = E && E->Q.Passeur > 0 && !L->bPasse ? E->Q.Passeur : 0;
}

// ================================================================= Voir
bool AMobaArene::Voit(const AMobaUnit* Qui, const AMobaUnit* Cible) const
{
	if (Qui->Team == Cible->Team) { return true; } const FLutteur* A = Trouve(AMobaGameMode::Auteur(const_cast<AMobaUnit*>(Qui))); const FLutteur* B = Trouve(AMobaGameMode::Auteur(const_cast<AMobaUnit*>(Cible))); if (!A || !B || !EnCombat(*A) || Duos[A->Duo].Duel != Duos[B->Duo].Duel) { return false; } return Super::Voit(Qui, Cible);
}
float AMobaArene::Regard(const AMobaUnit*) const { const FMobaDecret* D = LeDecret(); return D && D->bNuit ? 640.f : 1400.f; }
int32 AMobaArene::ZoneVue() const { const FLutteur* L = Tous.Num() ? (Moba::Serveur() ? nullptr : &Tous[0]) : nullptr; return L && EnCombat(*L) ? DuelDe(*L)->Zone : 0; }
bool AMobaArene::Cercle(FVector2D& C, float& R) const { const FLutteur* L = Tous.Num() && !Moba::Serveur() ? &Tous[0] : nullptr; const FDuel* D = L && EnCombat(*L) ? DuelDe(*L) : nullptr; if (!D || D->T < FeuT() || Moment != ELice::Combat) { return false; } C = D->C0; R = D->R; return true; }

// ================================================================= Manches
void AMobaArene::NouvelleManche()
{
	AMobaGameMode* G = Jeu(); const FMobaLice& T = Moba::Lice(); ++Manche; Moment = ELice::Marche; Dure = Reste = Manche == 1 ? T.Marche + 5 : T.Marche; Duels.Reset(); AttenteT = 0; for (FDuo& D : Duos) { D.Duel = -1; }
	const FMobaDon Don = T.Dons.Num() ? (T.Dons.IsValidIndex(Manche - 1) ? T.Dons[Manche - 1] : T.Dons.Last()) : FMobaDon(); const float De_ = FMath::FRand(); PalierR = De_ < 0.34f ? 0 : (De_ < 0.78f ? 1 : 2); const int32 Niv = T.Niveaux.Num() ? T.Niveaux[FMath::Min(Manche - 1, T.Niveaux.Num() - 1)] : 18;
	bVote = Manche == 2 || Manche == 8; VoteT = 16; if (bVote) { FOffre O; O.Sorte = 3; if (Tous.Num()) { Tire(Tous[0], O); } for (int32 k = 0; k < 3; ++k) { Votes[k] = O.C[k]; } }
	const FMobaDecret* D = LeDecret(); if (Manche > 1) { for (const FLutteur& L : Tous) { if (AMobaHero* H = L.H.Get()) { if (FMobaPour Pr(H); H->bPlayer) { Moba::Sound2D(this, TEXT("Li_marche"), 0.5f); } } } }
	for (int32 i = 0; i < Tous.Num(); ++i)
	{
		FLutteur& L = Tous[i]; AMobaHero* H = L.H.Get(); if (!H || Duos[L.Duo].Place) { continue; } L.bPret = false; L.Vote = -1; L.AchatT = FMath::FRandRange(2.f, 9.f); Neuf(H); Mene(H, Arrivee(i), false); H->Home = H->Ground();
		while (H->Level < Niv) { H->GainXP(AMobaHero::XPForLevel(H->Level) - H->XP + 0.5f); } if (bVote) { FOffre O; O.Sorte = 3; for (int32 k = 0; k < 3; ++k) { O.C[k] = (int16)Votes[k]; } if (O.C[0] >= 0) { L.File.Add(O); L.OffreT = FMath::FRandRange(1.f, 6.f); } }
		const float Or = Don.Or * (1 + L.Q.DonsOr) + (D ? D->Or : 0.f); if (Or > 0) { H->GainGold(FMath::RoundToFloat(Or), true); } for (int32 k = 0; k < Don.Broderie; ++k) { Ouvre(L, 0, PalierR); } for (int32 k = 0; k < Don.Relique; ++k) { Ouvre(L, 1, 3); } for (int32 k = 0; k < Don.Forge; ++k) { Ouvre(L, 2, Hasard2()); } L.Relances += Don.Relances;
		if (Manche > 1) { Grandit(L, 2); } if (Mercerie.Contains(Manche)) { Ouvre(L, 0, 0); } H->RecomputeStats(); H->HP = H->Stats.HP; H->Mana = H->Stats.Mana;
	}
	Apparie(); UE_LOG(LogMoba, Display, TEXT("LICE manche %d : %d duos, %d duels, a %.0f s"), Manche, EnVie(), Duels.Num(), G->MatchTime);
}
uint8 AMobaArene::Hasard2() const { const float R = FMath::FRand() - FMath::Min(0.25f, Manche * 0.02f); return R < 0.10f ? 2 : (R < 0.42f ? 1 : 0); }
/** Qui affronte qui : on evite les retrouvailles, et la derniere arene de chacun. */
void AMobaArene::Apparie()
{
	TArray<int32> V; for (int32 i = 0; i < Duos.Num(); ++i) { if (!Duos[i].Place) { V.Add(i); } } TArray<int32> Mieux; float Note = 1e9f;
	for (int32 Essai = 0; Essai < 60; ++Essai)
	{
		for (int32 i = V.Num() - 1; i > 0; --i) { V.Swap(i, De(i + 1)); } float N = 0; for (int32 k = 0; k + 1 < V.Num(); k += 2) { const TArray<int8>& C = Duos[V[k]].Contre; for (int32 j = 0; j < C.Num(); ++j) { if (C[j] == V[k + 1]) { N += 1.f + 6.f * FMath::Max(0.f, 3.f - (C.Num() - 1 - j)); } } } if (V.Num() & 1) { N += Duos[V.Last()].Repos * 4.f; }
		if (N < Note) { Note = N; Mieux = V; if (N <= 0) { break; } }
	}
	TArray<int32> Libres; for (int32 z = 1; z < M->G->Zones.Num(); ++z) { Libres.Add(z); } Duels.Reset(); int32 Force = -1; FParse::Value(FCommandLine::Get(), TEXT("MobaLice="), Force);
	for (int32 k = 0; k + 1 < Mieux.Num(); k += 2)
	{
		FDuel D; D.A = Mieux[k]; D.B = Mieux[k + 1]; if (D.B == 0) { Swap(D.A, D.B); } int32 z = Libres[De(Libres.Num())]; for (int32 e = 0; e < 12 && (z == Duos[D.A].Zone || z == Duos[D.B].Zone); ++e) { z = Libres[De(Libres.Num())]; } if (Force > 0 && D.A == 0 && Libres.Contains(Force)) { z = Force; }
		Libres.Remove(z); D.Zone = z; const int32 i = Duels.Add(D); Duos[D.A].Duel = Duos[D.B].Duel = i;
	}
	if (Mieux.Num() & 1) { ++Duos[Mieux.Last()].Repos; }
	// La personne qui joue passe d'abord : son arene ne doit pas etre deja prise
	if (Force > 0 && Duos[0].Duel >= 0 && Duels[Duos[0].Duel].Zone != Force) { for (FDuel& X : Duels) { if (X.Zone == Force) { X.Zone = Duels[Duos[0].Duel].Zone; } } Duels[Duos[0].Duel].Zone = Force; }
}
void AMobaArene::Tranche()
{
	bVote = false; int32 N[3] = { 0, 0, 0 }; for (FLutteur& L : Tous) { L.File.RemoveAll([](const FOffre& O) { return O.Sorte == 3; }); if (Duos[L.Duo].Place) { continue; } for (int32 k = 0; k < 3; ++k) { N[k] += Votes[k] >= 0 && L.Vote == Votes[k]; } } int32 G_ = 0; for (int32 k = 1; k < 3; ++k) { if (N[k] > N[G_] || (N[k] == N[G_] && FMath::RandBool())) { G_ = k; } } if (Votes[G_] < 0) { return; }
	Decret = Votes[G_]; const FMobaDecret& D = Moba::Lice().Decrets[Decret]; if (D.bDons) { Mercerie = { Manche + 4 }; } for (FLutteur& L : Tous) { AMobaHero* H = L.H.Get(); if (!H || Duos[L.Duo].Place) { continue; } Additionne(L); if (D.Or > 0) { H->GainGold(D.Or, true); } if (D.bDons) { Ouvre(L, 0, 0); } H->RecomputeStats(); H->HP = H->Stats.HP; if (FMobaPour Pr(H); H->bPlayer) { Jeu()->Announce(FString::Printf(TEXT("Décret : %s"), *D.Nom), KOrL); } }
}
void AMobaArene::Commence()
{
	if (bVote) { Tranche(); } AMobaGameMode* G = Jeu(); const FMobaDecret* Dec = LeDecret(); for (FLutteur& L : Tous) { if (!Duos[L.Duo].Place) { for (int32 n = 0; L.File.Num() && n < 12; ++n) { Prend(L, De(3)); if (L.File.Num() && L.File[0].C[0] < 0) { L.File.RemoveAt(0); } } } }
	Moment = ELice::Entree; Dure = Reste = Moba::Lice().Entree;
	for (FDuel& D : Duels)
	{
		const FMobaGraine::FZone& Z = Zone(D.Zone); D.bFini = D.bRentre = false; D.Gagne = -1; D.T = 0; D.C0 = Z.C; D.R0 = D.R = Z.R + 260; D.PilierT = 9; D.LaveT = 7; D.LaveE = 0; D.Fleurs.Reset(); D.Cardons.Reset(); D.Piliers.Reset();
		auto Seme = [&](const TArray<FVector2D>& L, TArray<FPlante>& O, float T0) { for (const FVector2D& P : L) { for (int32 k = 0; k < (Dec ? Dec->Fleurs : 1); ++k) { FPlante X; const float A = FMath::FRand() * 2 * PI; X.P = k ? Pres(P + FVector2D(FMath::Cos(A), FMath::Sin(A)) * FMath::FRandRange(450.f, 900.f), 500) : Sol(P); X.T = T0; O.Add(X); } } }; Seme(Z.Fleurs, D.Fleurs, KFleur0); Seme(Z.Cardons, D.Cardons, KCardon0);
		for (const FVector2D& P : Z.Piliers) { FPilier X; X.P = Sol(P); D.Piliers.Add(X); Debout(D.Piliers.Last(), true); }
		for (int32 Cote = 0; Cote < 2; ++Cote)
		{
			const int32 Du = Cote ? D.B : D.A; Duos[Du].Zone = D.Zone; Duos[Du].Contre.Add((int8)(Cote ? D.A : D.B)); const FVector2D E = Z.Portes[Cote], V = (Z.C - E).GetSafeNormal();
			for (int32 k = 0; k < 2; ++k)
			{
				FLutteur& L = Tous[Du * 2 + k]; AMobaHero* H = L.H.Get(); if (!H) { continue; } Neuf(H); Mene(H, Pres(E + FVector2D(-V.Y, V.X) * (k ? 95 : -95), 600), true); H->FaceTo(FVector(Z.C, 0), 0); H->Home = H->Ground(); L.bReleve = L.bPasse = L.bSouffle = false; L.bVoile = L.Q.bVoile; L.ReleveT = L.RetourT = L.SecoursT = L.LamesT = L.PasseT = L.CardonT = 0; L.FoudreT = 6; L.DonneR = 0; L.Vu = nullptr; L.VuT = L.FuiteT = L.DetourT = L.FixeT = 0; L.Fixe = 0; L.FixeP = H->Ground();
				for (int32 s = 0; s < 2; ++s) { if (H->Invo[s] == Invo::Eclair && L.EclairR == Manche - 1) { H->InvoCD[s] = 600; } }
			}
		}
	}
	for (FLutteur& L : Tous) { AMobaHero* H = L.H.Get(); if (!H || Duos[L.Duo].Place) { continue; } if (FMobaPour Pr(H); H->bPlayer) { const FDuel* D = DuelDe(L); if (D) { G->Announce(Moba::Lice().Terrain.IsValidIndex(D->Zone - 1) ? Moba::Lice().Terrain[D->Zone - 1] : FString(), KOrL); } else { G->Announce(TEXT("Vous êtes au repos pour cette manche"), KOrL); } } }
}
void AMobaArene::Avance(float Dt)
{
	if (bFinie) { return; } AMobaGameMode* G = Jeu(); Reste -= Dt; static const bool bVite = FParse::Param(FCommandLine::Get(), TEXT("MobaVite"));
	for (FLutteur& L : Tous) { AMobaHero* H = L.H.Get(); if (!H || Duos[L.Duo].Place) { continue; } if (!EnCombat(L)) { H->ProtegeT = FMath::Max(H->ProtegeT, 0.3f); if (H->bDead) { Neuf(H); } if (H->HP < H->Stats.HP * 0.999f) { H->HP = H->Stats.HP; } H->Mana = H->Stats.Mana; } }
	for (FDuo& D : Duos) { D.DerT = FMath::Max(0.f, D.DerT - Dt); }
	if (Moment == ELice::Marche)
	{
		if (bVote) { VoteT -= Dt; bool bTous = true; for (const FLutteur& L : Tous) { bTous &= Duos[L.Duo].Place > 0 || L.Vote >= 0; } if (bTous || VoteT <= 0) { Tranche(); } }
		bool bPrets = true, bGens = false; for (const FLutteur& L : Tous) { if (L.H.IsValid() && L.H->bPlayer && !Duos[L.Duo].Place) { bGens |= !L.H->bBot; bPrets &= L.bPret; } } if (((bGens && bPrets) || (!bGens && Dure - Reste > (bVite ? 4.f : 20.f))) && !bVote) { Reste = FMath::Min(Reste, 4.f); } if (Reste <= 0) { Commence(); } return;
	}
	if (Moment == ELice::Entree)
	{
		for (FLutteur& L : Tous) { AMobaHero* H = L.H.Get(); if (H && EnCombat(L)) { H->RootT = FMath::Max(H->RootT, 0.15f); H->ProtegeT = FMath::Max(H->ProtegeT, 0.2f); if (H->Order == EMobaOrder::Move) { H->HaltMove(); } } } if (Reste > 0) { return; }
		Moment = ELice::Combat; Dure = 1; const TArray<FMobaBroderie>& T = Moba::Lice().Brod;
		for (FLutteur& L : Tous) { AMobaHero* H = L.H.Get(); if (!H || !EnCombat(L)) { continue; } H->RootT = 0; H->ProtegeT = 0; for (int32 k = 0; k < 4; ++k) { H->Cooldown[k] = 0; } H->HP = H->Stats.HP; H->Mana = H->Stats.Mana; H->Mods.E.Reset(); H->Mods.Joue(H, EQuand::Apparait, nullptr); for (int16 b : TArray<int16>(L.Brod)) { MobaMods::Fais(H, T[b].Debut, nullptr, H->Ground(), H->Level); } if (FMobaPour Pr(H); H->bPlayer) { Moba::Sound2D(this, TEXT("Li_manche"), 0.55f); } }
	}
	bool bReste = false, bGensLa = false; for (FDuel& D : Duels) { Lutte(D, Dt); if (bFinie || !G->IsPlaying()) { return; } bReste |= !D.bRentre; if (!D.bRentre) { for (int32 Du : { D.A, D.B }) { for (int32 k = 0; k < 2; ++k) { const AMobaHero* H = Tous[Du * 2 + k].H.Get(); bGensLa |= H && H->bPlayer; } } } }
	// Plus personne a attendre : les duels des seuls ordinateurs se tranchent bientot
	if (bReste && !bGensLa) { AttenteT += Dt; if (AttenteT > 14) { for (FDuel& D : Duels) { if (!D.bFini) { auto Vaut = [this](int32 Du) { float V = 0; for (int32 k = 0; k < 2; ++k) { const AMobaHero* H = Tous[Du * 2 + k].H.Get(); V += H && !H->bDead ? 0.25f + H->HP / H->Stats.HP : 0; } return V; }; Finit(D, Vaut(D.A) >= Vaut(D.B) ? D.A : D.B); if (bFinie) { return; } } D.FinT = FMath::Min(D.FinT, 0.2f); } } }
	if (!bReste) { NouvelleManche(); }
}
FVector AMobaArene::Dans(const FDuel& D, const FVector2D& P) const { FVector2D V = P - D.C0; const float Rm = FMath::Max(60.f, D.R - 140); if (V.Size() > Rm) { V = V.GetSafeNormal() * Rm; } return Pres(D.C0 + V, 700); }

// ================================================================= Un duel
void AMobaArene::Lutte(FDuel& D, float Dt)
{
	if (D.bRentre) { return; } if (D.bFini) { D.FinT -= Dt; if (D.FinT <= 0) { Rentre(D); } return; }
	D.T += Dt; const float F = FeuT(); if (D.T >= F && D.T - Dt < F) { Moba::Sound(this, TEXT("Li_anneau"), FVector(D.C0, 0), 0.7f); } D.R = D.T < F ? D.R0 : (D.T < F + 32 ? FMath::Lerp(D.R0, 360.f, (D.T - F) / 32) : FMath::Lerp(360.f, 0.f, FMath::Clamp((D.T - F - 32) / 26, 0.f, 1.f))); int32 V[2] = { 0, 0 };
	for (int32 c = 0; c < 2; ++c)
	{
		const int32 Du = c ? D.B : D.A;
		for (int32 k = 0; k < 2; ++k)
		{
			FLutteur& L = Tous[Du * 2 + k]; AMobaHero* H = L.H.Get(); if (!H) { continue; }
			if (!H->bDead) { Effets(L, D, Dt); if (D.bFini) { return; } V[c] += !H->bDead; if (H->bDead) { continue; } if (D.T >= F && FVector2D::Distance(FVector2D(H->GetActorLocation()), D.C0) > D.R) { L.FeuT -= Dt; if (L.FeuT <= 0) { L.FeuT = 0.5f; const float Co = H->LastCombatTime; FMobaHit X; X.bTrue = X.bRune = X.bAbility = true; X.Damage = H->Stats.HP * (0.03f + 0.0016f * (D.T - F)); H->TakeHit(nullptr, X); if (H->bDead) { --V[c]; } else { H->LastCombatTime = Co; } } } continue; }
			// A terre : l'equipier peut le relever une fois, ou la lanterne s'en charge
			FLutteur& E = Tous[Du * 2 + 1 - k]; AMobaHero* A = E.H.Get(); if (!A || A->bDead) { continue; } if (L.RetourT > 0 && (L.RetourT -= Dt) <= 0) { L.bPasse = true; Ranime(H, 0.4f, 0.75f); ++V[c]; continue; } if (L.bReleve) { continue; }
			const FVector Ici = H->GetActorLocation(); const float Pr = FVector::Dist2D(Ici, A->GetActorLocation()); bool bGene = false; for (int32 q = 0; q < 2; ++q) { const AMobaHero* O = Tous[(c ? D.A : D.B) * 2 + q].H.Get(); bGene |= O && !O->bDead && FVector::Dist2D(O->GetActorLocation(), Ici) < KRayonR; }
			if (Pr < KRayonR) { if (!bGene) { L.ReleveT += Dt * E.Q.Releve; } } else { L.ReleveT = FMath::Max(0.f, L.ReleveT - Dt * 0.7f); }
			if (L.ReleveT >= KReleve) { L.ReleveT = 0; L.bReleve = true; Ranime(H, E.Q.Releve > 1.5f ? 0.75f : 0.4f, 0.75f); Moba::Sound(this, TEXT("Il_releve"), H->GetActorLocation(), 0.8f); ++V[c]; }
		}
	}
	Plantes(D, Dt); Machines(D, Dt);
	if (!V[0] || !V[1]) { int32 G_ = V[0] ? D.A : (V[1] ? D.B : -1); if (G_ < 0) { auto Tard = [this](int32 Du) { return FMath::Max(Tous[Du * 2].H.IsValid() ? Tous[Du * 2].H->DeathTime : 0.f, Tous[Du * 2 + 1].H.IsValid() ? Tous[Du * 2 + 1].H->DeathTime : 0.f); }; G_ = Tard(D.A) >= Tard(D.B) ? D.A : D.B; } Finit(D, G_); }
}
void AMobaArene::Effets(FLutteur& L, FDuel& D, float Dt)
{
	AMobaHero* H = L.H.Get(); const FVector P = H->GetActorLocation(); const FLutteur* E = Equipier(L); const AMobaHero* A = E ? E->H.Get() : nullptr; const FMobaDecret* Dec = LeDecret(); const int32 Autre = L.Duo == D.A ? D.B : D.A;
	L.SecoursT = FMath::Max(0.f, L.SecoursT - Dt); L.PasseT = FMath::Max(0.f, L.PasseT - Dt); L.CardonT = FMath::Max(0.f, L.CardonT - Dt); const float Ax = L.Q.bLames ? FMath::Lerp(22.f, 110.f, (H->Level - 1) / 17.f) : 0;
	if (Ax > 0 && (L.LamesT -= Dt) <= 0) { L.LamesT = 0.5f; for (AMobaUnit* U : Jeu()->EnemiesInRadius(H->Team, P, 235)) { if (!U->IsStructure()) { H->FrappePlus(U, Ax, H->Magique()); if (H->bDead) { return; } } } }
	if (L.Q.Traque > 0) { const FVector V = H->GetVelocity().GetSafeNormal2D(); for (int32 k = 0; k < 2; ++k) { AMobaHero* O = Tous[Autre * 2 + k].H.Get(); if (!O || O->bDead) { continue; } O->VuT = FMath::Max(O->VuT, 0.4f); if (!V.IsNearlyZero() && FVector::DotProduct(V, (O->GetActorLocation() - P).GetSafeNormal2D()) > 0.7f && H->BuffMST < 0.2f) { H->Accelere(L.Q.Traque, 0.4f); } } }
	if (Dec && Dec->bLien && A && !A->bDead) { const float Q = FVector::Dist2D(P, A->GetActorLocation()); if (Q < 600) { if (H->BuffMST < 0.2f) { H->Accelere(0.15f, 0.4f); } } else if (Q > 1100) { H->Ralentit(0.2f, 0.3f); } }
	if (Dec && Dec->bFoudre && (L.FoudreT -= Dt) <= 0)
	{
		L.FoudreT = FMath::FRandRange(4.6f, 5.4f); const float An = FMath::FRand() * 2 * PI; const FVector Ou = Sol(FVector2D(H->Ground() + H->GetVelocity() * 0.5f) + FVector2D(FMath::Cos(An), FMath::Sin(An)) * FMath::FRandRange(0.f, 170.f)); const FLinearColor C(0.62f, 0.72f, 1.f); MobaFlux::Prepare(this, 0, Ou, 170, C, 0.85f); TWeakObjectPtr<AMobaArene> Moi(this); const float Dg = 70 + 13 * H->Level; const int32 Ma = Manche; FTimerHandle Tm;
		GetWorldTimerManager().SetTimer(Tm, FTimerDelegate::CreateLambda([Moi, Ou, Dg, Ma, C]() { if (!Moi.IsValid() || Moi->Manche != Ma || Moi->Moment != ELice::Combat) { return; } MobaFlux::Foudre(Moi.Get(), Ou + FVector(60, 40, 900), Ou, C); Moba::Sound(Moi.Get(), TEXT("B_foudre"), Ou, 0.45f, 1.5f); for (FLutteur& X : Moi->Tous) { AMobaHero* Q = X.H.Get(); if (Q && !Q->bDead && FVector::Dist2D(Q->GetActorLocation(), Ou) < 170) { FMobaHit T; T.Damage = Dg; T.bMagic = T.bAbility = T.bRune = true; Q->TakeHit(nullptr, T); } } }), 0.85f, false);
	}
	// Un passage de la Forge : on entre par un anneau, on sort par l'autre
	const FMobaGraine::FZone& Z = Zone(D.Zone); if (L.PasseT <= 0 && !H->EnDash() && H->RootT <= 0) { for (int32 i = 0; i + 1 < Z.Passes.Num(); i += 2) { for (int32 k = 0; k < 2; ++k) { if (FVector2D::Distance(FVector2D(P), Z.Passes[i + k]) < 85) { const FVector2D S = Z.Passes[i + 1 - k]; const FVector2D V = (Z.C - S).GetSafeNormal(); L.PasseT = 2.5f; MobaFlux::Onde(this, 2, P, 120, FLinearColor(0.4f, 0.75f, 1)); const EMobaOrder Or = H->Order; const TWeakObjectPtr<AMobaUnit> Ci = H->OrderTarget; Mene(H, Pres(S + V * 190, 400), true); if (Or == EMobaOrder::Attack && Ci.IsValid()) { H->OrderAttack(Ci.Get()); } Moba::Sound(this, TEXT("S_Dash"), H->GetActorLocation(), 0.6f, 0.7f); return; } } } }
}
void AMobaArene::Plantes(FDuel& D, float Dt)
{
	const FMobaDecret* Dec = LeDecret(); const float Kr = Dec && Dec->Fleurs > 1 ? 10.f : 0.f;
	for (FPlante& X : D.Fleurs)
	{
		if (X.T > 0) { X.T -= Dt; X.bOuverte = X.T <= 0; if (!X.bOuverte) { continue; } } for (int32 Du : { D.A, D.B }) { for (int32 k = 0; k < 2 && X.bOuverte; ++k)
		{
			FLutteur& L = Tous[Du * 2 + k]; AMobaHero* H = L.H.Get(); if (!H || H->bDead || H->HP > H->Stats.HP * 0.985f || FVector::Dist2D(H->GetActorLocation(), X.P) > 105) { continue; } X.bOuverte = false; X.T = Kr > 0 ? Kr : KFleurR; const float S = (0.08f * H->Stats.HP + 30 + 6 * H->Level) * L.Q.Fleurs; H->Heal(S); H->Mana = FMath::Min(H->Stats.Mana, H->Mana + H->Stats.Mana * 0.1f);
			if (L.Q.Fleurs > 1) { if (FLutteur* E = Equipier(L); E && E->H.IsValid() && !E->H->bDead) { E->H->Heal(S); } } MobaFlux::Onde(this, 5, X.P, 130, KRosee); Moba::Sound(this, TEXT("Li_rosee"), X.P, 0.4f, 1.4f);
		} }
	}
	for (FPlante& X : D.Cardons)
	{
		if (X.Vu > 0)
		{
			if ((X.Vu -= Dt) > 0) { continue; } X.bOuverte = false; X.T = Kr > 0 ? Kr : KCardonR; const FLinearColor C(0.72f, 0.42f, 1.f); MobaFlux::Onde(this, 1, X.P, 350, C, true); Moba::Sound(this, TEXT("B_nature"), X.P, 0.5f, 1.3f);
			for (int32 Du : { D.A, D.B }) { for (int32 k = 0; k < 2; ++k) { AMobaHero* H = Tous[Du * 2 + k].H.Get(); if (!H || H->bDead || H->InarretT > 0) { continue; } const FVector V = H->Ground() - X.P; if (V.Size2D() > 350) { continue; } const FVector U = V.Size2D() < 25 ? H->GetActorForwardVector() : V.GetSafeNormal2D(); H->Projette(X.P + U * 640, 1700); H->CCt[ECC::Air] = FMath::Max(H->CCt[ECC::Air], 0.f); } } continue;
		}
		if (X.T > 0) { X.T -= Dt; X.bOuverte = X.T <= 0; } if (!X.bOuverte) { continue; } for (int32 Du : { D.A, D.B }) { for (int32 k = 0; k < 2 && X.Vu <= 0; ++k) { FLutteur& L = Tous[Du * 2 + k]; const AMobaHero* H = L.H.Get(); if (H && !H->bDead && !H->EnDash() && FVector::Dist2D(H->GetActorLocation(), X.P) < 85) { X.Vu = 0.25f; } } }
	}
}
void AMobaArene::Debout(FPilier& P, bool bOui)
{
	auto Bord = [&](const FVector2D& A, const FVector2D& B, uint8 F) { const FIntPoint Ca(FMath::FloorToInt32((A.X + 22) / 100), FMath::FloorToInt32((A.Y + 22) / 100)), Cb(FMath::FloorToInt32((B.X - 22) / 100), FMath::FloorToInt32((B.Y - 22) / 100)); for (int32 y = Ca.Y; y <= Cb.Y; ++y) { for (int32 x = Ca.X; x <= Cb.X; ++x) { M->Bouche(FIntPoint(x, y), F); } } };
	const FVector2D C(P.P); if (bOui) { if (P.Etat == 2) { const FVector2D V = FVector2D(FMath::Cos(FMath::DegreesToRadians(P.Cap)), FMath::Sin(FMath::DegreesToRadians(P.Cap))); const FVector2D A = C + V * 70, B = C + V * 600, W(FMath::Abs(V.Y) * 85, FMath::Abs(V.X) * 85); Bord(FVector2D(FMath::Min(A.X, B.X), FMath::Min(A.Y, B.Y)) - W, FVector2D(FMath::Max(A.X, B.X), FMath::Max(A.Y, B.Y)) + W, 0); } P.Etat = 0; P.T = 0; Bord(C - FVector2D(75, 75), C + FVector2D(75, 75), EBloc::Piece | EBloc::Opaque); return; }
	Bord(C - FVector2D(75, 75), C + FVector2D(75, 75), EBloc::Piece); const FVector2D V = FVector2D(FMath::Cos(FMath::DegreesToRadians(P.Cap)), FMath::Sin(FMath::DegreesToRadians(P.Cap))); const FVector2D A = C + V * 70, B = C + V * 600, W(FMath::Abs(V.Y) * 85, FMath::Abs(V.X) * 85); Bord(FVector2D(FMath::Min(A.X, B.X), FMath::Min(A.Y, B.Y)) - W, FVector2D(FMath::Max(A.X, B.X), FMath::Max(A.Y, B.Y)) + W, EBloc::Piece); P.Etat = 2;
}
/** Le pilier s'abat : il assomme ceux qui sont dessous, puis barre le passage. */
void AMobaArene::Couche(FDuel& D, FPilier& P)
{
	const float A = FMath::DegreesToRadians(P.Cap); const FVector2D V(FMath::Cos(A), FMath::Sin(A)), N(-V.Y, V.X), C(P.P);
	for (int32 Du : { D.A, D.B }) { for (int32 k = 0; k < 2; ++k) { AMobaHero* H = Tous[Du * 2 + k].H.Get(); if (!H || H->bDead) { continue; } const FVector2D Q = FVector2D(H->GetActorLocation()) - C; const float X = FVector2D::DotProduct(Q, V), Y = FVector2D::DotProduct(Q, N); if (X < 30 || X > 640 || FMath::Abs(Y) > 130) { continue; } FMobaHit T; T.Damage = H->Stats.HP * 0.14f; T.bTrue = T.bAbility = T.bRune = true; T.Stun = 0.9f; H->TakeHit(nullptr, T); if (!H->bDead) { const FVector2D S = C + V * X + N * (Y < 0 ? -190 : 190); FVector O; if (M->Proche(FVector(S, 0), 300, true, O)) { H->SetActorLocation(FVector(O.X, O.Y, H->GetActorLocation().Z)); H->HaltMove(); } } } }
	Debout(P, false); for (int32 i = 1; i < 5; ++i) { MobaFlux::Ruine(this, Sol(C + V * i * 130), FLinearColor(0.75f, 0.52f, 0.34f), 110); } Moba::Sound(this, TEXT("Li_piston"), P.P, 0.8f, 0.8f); if (Zone(D.Zone).C == Zone(ZoneVue()).C && !Moba::Serveur()) { Jeu()->ShakeCamera(P.P, 0.5f); }
}
void AMobaArene::Machines(FDuel& D, float Dt)
{
	const FMobaGraine::FZone& Z = Zone(D.Zone);
	if (D.Piliers.Num())
	{
		for (FPilier& P : D.Piliers) { if (P.Etat == 1 && (P.T -= Dt) <= 0) { Couche(D, P); } } D.PilierT -= Dt; if (D.PilierT > 0) { return; } D.PilierT = FMath::FRandRange(6.5f, 9.f);
		// Le pilier debout le plus proche d'un combattant, vers lui
		FPilier* B = nullptr; float Bd = 1e9f; FVector2D Vers = FVector2D::ZeroVector; for (FPilier& P : D.Piliers) { if (P.Etat) { continue; } for (int32 Du : { D.A, D.B }) { for (int32 k = 0; k < 2; ++k) { const AMobaHero* H = Tous[Du * 2 + k].H.Get(); if (!H || H->bDead) { continue; } const float Q = FVector::Dist2D(H->GetActorLocation(), P.P) + FMath::FRandRange(0.f, 500.f); if (Q < Bd) { Bd = Q; B = &P; Vers = FVector2D(H->GetActorLocation() - P.P); } } } }
		if (B) { B->Etat = 1; B->T = 1.5f; B->Cap = FMath::Abs(Vers.X) > FMath::Abs(Vers.Y) ? (Vers.X > 0 ? 0.f : 180.f) : (Vers.Y > 0 ? 90.f : 270.f); const float A = FMath::DegreesToRadians(B->Cap); for (int32 i = 1; i < 5; ++i) { MobaFlux::Prepare(this, 0, B->P + FVector(FMath::Cos(A), FMath::Sin(A), 0) * (i * 135), 95, FLinearColor(1, 0.42f, 0.2f), 1.5f); } Moba::Sound(this, TEXT("S_Warning"), B->P, 0.4f, 0.8f); }
		return;
	}
	if (!Z.Laves.Num()) { return; } D.LaveT -= Dt;
	if (D.LaveE == 2) { D.LaveM -= Dt; if (D.LaveM <= 0) { D.LaveM = 0.25f; for (int32 q = 0; q < Z.Laves.Num(); q += 1) { if (q % 2 != D.LaveN % 2) { continue; } for (int32 Du : { D.A, D.B }) { for (int32 k = 0; k < 2; ++k) { AMobaHero* H = Tous[Du * 2 + k].H.Get(); if (H && !H->bDead && FVector2D::Distance(FVector2D(H->GetActorLocation()), Z.Laves[q]) < 300) { FMobaHit T; T.Damage = H->Stats.HP * 0.022f; T.bTrue = T.bAbility = T.bRune = true; H->TakeHit(nullptr, T); } } } } } }
	if (D.LaveT > 0) { return; } const FLinearColor C(1, 0.36f, 0.08f);
	if (D.LaveE == 0) { ++D.LaveN; D.LaveE = 1; D.LaveT = 1.4f; for (int32 q = 0; q < Z.Laves.Num(); ++q) { if (q % 2 == D.LaveN % 2) { MobaFlux::Prepare(this, 1, Sol(Z.Laves[q]), 300, C, 1.4f); } } } else if (D.LaveE == 1) { D.LaveE = 2; D.LaveT = 3.2f; D.LaveM = 0; for (int32 q = 0; q < Z.Laves.Num(); ++q) { if (q % 2 == D.LaveN % 2) { AMobaFx::Column(this, Sol(Z.Laves[q]), 190, 520, C, 3.0f); MobaFlux::Onde(this, 1, Sol(Z.Laves[q]), 300, C, true); Moba::Sound(this, TEXT("Li_lave"), Sol(Z.Laves[q]), 0.5f, 0.9f); } } } else { D.LaveE = 0; D.LaveT = FMath::FRandRange(4.f, 6.f); }
}
void AMobaArene::Finit(FDuel& D, int32 Gagne)
{
	if (D.bFini) { return; } D.bFini = true; D.Gagne = Gagne; D.FinT = 3; const int32 Perdu = Gagne == D.A ? D.B : D.A; FDuo& W = Duos[Gagne]; FDuo& X = Duos[Perdu]; ++W.Victoires; W.Suite = FMath::Max(1, W.Suite + 1); X.Suite = FMath::Min(-1, X.Suite - 1); const int32 U = Usure(); X.Vie = FMath::Max(0, X.Vie - U); X.Der = U; X.DerT = 5;
	UE_LOG(LogMoba, Display, TEXT("LICE manche %d, arene %d : duo %d bat duo %d en %.0f s (reste %d)"), Manche, D.Zone, Gagne, Perdu, D.T, X.Vie);
	for (int32 Du : { D.A, D.B }) { for (int32 k = 0; k < 2; ++k) { FLutteur& L = Tous[Du * 2 + k]; AMobaHero* H = L.H.Get(); if (!H) { continue; } for (int32 s = 0; s < 2; ++s) { if (H->Invo[s] == Invo::Eclair && H->InvoCD[s] > 0 && L.EclairR != Manche - 1) { L.EclairR = Manche; } } if (Du == Perdu) { ++L.Defaites; Grandit(L, 1); } H->ProtegeT = 4; H->OrderStop(); if (FMobaPour Pr(H); H->bPlayer) { if (Du == Gagne) { Jeu()->Announce(TEXT("Manche gagnée"), KOrL); } else { Jeu()->Announce(X.Vie > 0 ? FString::Printf(TEXT("Manche perdue : votre fil perd %d"), U) : FString(TEXT("Votre fil est rompu")), KSang); } } } }
	if (X.Vie <= 0) { Classe(Perdu, EnVie()); }
}
void AMobaArene::Rentre(FDuel& D)
{
	D.bRentre = true; for (FPilier& P : D.Piliers) { if (P.Etat) { Debout(P, true); } } for (int32 Du : { D.A, D.B }) { for (int32 k = 0; k < 2; ++k) { FLutteur& L = Tous[Du * 2 + k]; AMobaHero* H = L.H.Get(); if (!H) { continue; } if (Duos[Du].Place) { Eteint(L); continue; } Neuf(H); Mene(H, Arrivee(Du * 2 + k), false); H->Home = H->Ground(); L.AchatT = FMath::FRandRange(1.f, 4.f); } }
	if (!bFinie && Duos[0].Place && !Moba::Serveur()) { bFinie = true; MaPlace = Duos[0].Place; Jeu()->EndMatch(EMobaTeam::Red, FVector(Zone(D.Zone).C, 0)); return; }
	// Serveur : plus personne ne joue, l'ordinateur ne se bat pas pour rien
	if (!bFinie && Moba::Serveur() && GensSortis) { bool bGens = false; for (const FLutteur& L : Tous) { bGens |= !Duos[L.Duo].Place && L.H.IsValid() && L.H->bPlayer; } while (!bGens && EnVie() > 1) { int32 B = -1; for (int32 i = 0; i < Duos.Num(); ++i) { if (!Duos[i].Place && (B < 0 || Duos[i].Vie < Duos[B].Vie)) { B = i; } } Classe(B, EnVie()); } }
	if (!bFinie && EnVie() <= 1) { int32 W = 0; for (int32 i = 0; i < Duos.Num(); ++i) { if (!Duos[i].Place) { W = i; } } Classe(W, 1); bFinie = true; MaPlace = Duos[0].Place; const AMobaHero* H = Tous[W * 2].H.Get(); Jeu()->EndMatch(Moba::Serveur() ? (H ? H->Team : EMobaTeam::Neutral) : (W == 0 ? EMobaTeam::Blue : EMobaTeam::Red), H ? H->GetActorLocation() : Naissance()); }
}
void AMobaArene::Classe(int32 Du, int32 Place)
{
	Duos[Du].Place = FMath::Max(1, Place); UE_LOG(LogMoba, Display, TEXT("LICE duo %d (%s, %s) : place %d, %d victoires, manche %d"), Du, Tous[Du * 2].H.IsValid() ? *Tous[Du * 2].H->DisplayName : TEXT("?"), Tous[Du * 2 + 1].H.IsValid() ? *Tous[Du * 2 + 1].H->DisplayName : TEXT("?"), Place, Duos[Du].Victoires, Manche);
	if (Moba::Serveur() && Place > 1) { for (int32 k = 0; k < 2; ++k) { AMobaHero* H = Tous[Du * 2 + k].H.Get(); if (H && H->bPlayer) { ++GensSortis; FMobaDit::Fini(H, Place); } } }
}
/** Un duo vaincu quitte la Lice : ses champions s'effacent. */
void AMobaArene::Eteint(FLutteur& L) { AMobaHero* H = L.H.Get(); if (!H) { return; } L.File.Reset(); const FString Nom = H->Personne; H->Absente(); H->Personne = Nom; H->SetActorLocation(FVector(Zone(0).C, 0) + FVector(0, 0, -3000)); }
void AMobaArene::Acheve(bool bGagne)
{
	if (bFinie) { return; } int32 Reste_ = EnVie(); for (int32 i = Duos.Num() - 1; i > 0 && bGagne; --i) { if (!Duos[i].Place) { Classe(i, Reste_--); } } if (!bGagne) { Classe(0, Reste_); } else { Classe(0, 1); } bFinie = true; MaPlace = Duos[0].Place; Jeu()->EndMatch(bGagne ? EMobaTeam::Blue : EMobaTeam::Red, Jeu()->PlayerHero ? Jeu()->PlayerHero->GetActorLocation() : Naissance());
}

// ================================================================= Demandes
void AMobaArene::Fait(AMobaHero* H, int32 Quoi, int32 A)
{
	FLutteur* L = Trouve(H); if (!L || bFinie || Duos[L->Duo].Place) { return; } const FMobaLice& T = Moba::Lice();
	switch (Quoi)
	{
	case EVeut::Choix: Prend(*L, A); break;
	case EVeut::Relance: if (L->File.Num() && L->File[0].Sorte < 3 && L->Relances > 0 && A >= 0 && A < 3) { FOffre& O = L->File[0]; const int16 Av = O.C[A]; Tire(*L, O, A); if (O.C[A] != Av) { --L->Relances; if (FMobaPour Pr(H); H->bPlayer) { Moba::Sound2D(this, TEXT("U_relance"), 0.4f); } } } break;
	case EVeut::Forge: if (Comptoir(H) && H->Gold >= T.PrixForge) { H->Gold -= T.PrixForge; H->Achats.Reset(); Ouvre(*L, 2, Hasard2()); if (FMobaPour Pr(H); H->bPlayer) { Moba::Sound2D(this, TEXT("U_achat"), 0.5f); } } break;
	case EVeut::Relique: if (Comptoir(H) && H->Gold >= T.PrixRelique) { H->Gold -= T.PrixRelique; H->Achats.Reset(); Ouvre(*L, 1, 3); if (FMobaPour Pr(H); H->bPlayer) { Moba::Sound2D(this, TEXT("U_achat"), 0.5f); } } break;
	case EVeut::Pret: if (Moment == ELice::Marche) { L->bPret = !L->bPret; } break;
	default: break;
	}
}

// ================================================================= L'ordinateur
void AMobaArene::AuMarche(FLutteur& C, AMobaHero* H)
{
	C.OffreT -= C.Ecoule; C.AchatT -= C.Ecoule; C.BaladeT -= C.Ecoule; const FMobaLice& T = Moba::Lice();
	if (C.File.Num() && C.OffreT <= 0)
	{
		const FOffre& O = C.File[0]; int32 B = 0; float N = -1; for (int32 k = 0; k < 3; ++k) { if (O.C[k] < 0) { continue; } float V = FMath::FRand() * (C.Force == 0 ? 4.f : 1.6f); if (O.Sorte < 2) { const FMobaBroderie& X = T.Brod[O.C[k]]; V += X.Pour != EPour::Tous && Va(H, X.Pour) ? 1.2f : 0.5f; } else if (O.Sorte == 2) { V += T.Forge[O.C[k]].Pour != EPour::Tous ? 1.f : 0.4f; } if (V > N) { N = V; B = k; } } Prend(C, B);
	}
	if (C.AchatT <= 0)
	{
		C.AchatT = FMath::FRandRange(1.2f, 2.5f); H->BotShop(); if (!C.File.Num() && (H->PlanFini() || H->Items.Num() >= 6) && Moment == ELice::Marche) { int32 Nr = 0; for (int16 i : C.Brod) { Nr += T.Brod[i].Palier == 3; } if (H->Gold >= T.PrixRelique && Nr < 4) { Fait(H, EVeut::Relique, 0); } else if (H->Gold >= T.PrixForge && (Nr >= 4 || H->Gold < T.PrixRelique * 0.6f || C.Humeur < 2)) { Fait(H, EVeut::Forge, 0); } }
	}
	if (C.BaladeT <= 0) { C.BaladeT = FMath::FRandRange(3.f, 9.f); const float A = FMath::FRand() * 2 * PI; H->OrderMove(Pres(Zone(0).C + FVector2D(FMath::Cos(A), FMath::Sin(A)) * FMath::FRandRange(250.f, 1250.f), 900)); }
}
bool AMobaArene::Bloque(FLutteur& C, AMobaHero* H)
{
	const FVector P = H->GetActorLocation(); C.FixeT += C.Ecoule; if (C.FixeT > 1.4f) { const float Q = FVector::Dist2D(P, C.FixeP); C.FixeP = P; C.FixeT = 0; if (Q < 70 && H->CanMove()) { if (++C.Fixe >= 2) { C.Fixe = 0; C.DetourT = 1.6f; C.Detour = Pres(FVector2D(P) + FVector2D(FMath::FRandRange(-600.f, 600.f), FMath::FRandRange(-600.f, 600.f)), 700); } } else { C.Fixe = 0; } }
	if (C.DetourT > 0) { C.DetourT -= C.Ecoule; H->OrderMove(C.Detour); return true; } return false;
}
void AMobaArene::Pense(AMobaHero* H)
{
	FLutteur* X = Trouve(H); if (!X || H->bDead || Duos[X->Duo].Place || bFinie) { return; } const float T = Jeu()->MatchTime; X->Ecoule = X->Pense > 0 ? FMath::Clamp(float(T - X->Pense), 0.02f, 1.5f) : 0.2f; X->Pense = T; if (EnCombat(*X)) { if (Moment == ELice::Combat && !DuelDe(*X)->bFini) { Conduite(*X, H); } else if (H->Order != EMobaOrder::Idle) { H->OrderStop(); } } else { AuMarche(*X, H); }
}
void AMobaArene::Conduite(FLutteur& C, AMobaHero* H)
{
	AMobaGameMode* G = Jeu(); FDuel& D = *DuelDe(C); const FVector P = H->Ground(); const float HPf = H->HP / H->Stats.HP; FLutteur* E = Equipier(C); AMobaHero* A = E ? E->H.Get() : nullptr; const bool bSeul = !A || A->bDead; const int32 Autre = C.Duo == D.A ? D.B : D.A;
	AMobaHero* Foe = nullptr; AMobaHero* Loin = nullptr; float Note = 1e9f, Dl = 1e9f; int32 Nb = 0; for (int32 k = 0; k < 2; ++k)
	{
		AMobaHero* O = Tous[Autre * 2 + k].H.Get(); if (!O || O->bDead) { continue; } const float Q = FVector::Dist2D(P, O->GetActorLocation()); if (Q < Dl) { Dl = Q; Loin = O; } if (!O->CanBeTargetedBy(H)) { continue; } ++Nb;
		// L'equipier et lui frappent la meme cible quand elle est a portee
		float S = Q * (0.45f + O->HP / O->Stats.HP) + (O->ProtegeT > 0 ? 900 : 0); if (A && !A->bDead && C.Force > 0 && (A->OrderTarget.Get() == O || A->EngagedTarget.Get() == O)) { S *= 0.75f; } if (C.Vu.Get() == O) { S *= 0.88f; } if (S < Note) { Note = S; Foe = O; }
	}
	const float FoeD = Foe ? FVector::Dist2D(P, Foe->GetActorLocation()) : 1e9f; if (Foe != C.Vu.Get()) { C.Vu = Foe; C.VuT = Foe ? FMath::FRandRange(0.35f, 0.6f) - 0.15f * C.Force : 0; } C.VuT -= C.Ecoule; C.FuiteT -= C.Ecoule;
	if (Nb || HPf < 0.9f) { if (C.Force > 0 || FMath::FRand() < 0.3f) { H->BotInvo(Foe, FoeD); H->BotObjets(Foe, FoeD); } }
	// La toile, les piliers qui penchent, les bouches de feu
	const float Dc = FVector2D::Distance(FVector2D(P), D.C0); if (D.T > FeuT() - 2.5f && Dc > D.R - 170) { if (Dc > D.R - 40 || !Foe || FoeD > 700) { H->OrderMove(Pres(D.C0 + (FVector2D(P) - D.C0).GetSafeNormal() * FMath::Max(0.f, D.R * 0.45f), 700)); return; } }
	if (C.Force > 0) { for (const FPilier& X : D.Piliers) { if (X.Etat != 1) { continue; } const float An = FMath::DegreesToRadians(X.Cap); const FVector2D V(FMath::Cos(An), FMath::Sin(An)), N(-V.Y, V.X), Q = FVector2D(P - X.P); const float Lx = FVector2D::DotProduct(Q, V), Ly = FVector2D::DotProduct(Q, N); if (Lx > -30 && Lx < 660 && FMath::Abs(Ly) < 160) { H->OrderMove(Pres(FVector2D(P) + N * (Ly < 0 ? -260 : 260), 500)); return; } }
		const FMobaGraine::FZone& Z = Zone(D.Zone); if (D.LaveE > 0) { for (int32 q = 0; q < Z.Laves.Num(); ++q) { if (q % 2 == D.LaveN % 2 && FVector2D::Distance(FVector2D(P), Z.Laves[q]) < 330) { H->OrderMove(Pres(Z.Laves[q] + (FVector2D(P) - Z.Laves[q]).GetSafeNormal() * 480, 600)); return; } } } }
	// Relever l'equipier, si l'on a de quoi tenir
	if (A && A->bDead && !E->bReleve && (E->RetourT <= 0 || E->RetourT > 3))
	{
		float Dm = 1e9f; for (int32 k = 0; k < 2; ++k) { const AMobaHero* O = Tous[Autre * 2 + k].H.Get(); if (O && !O->bDead) { Dm = FMath::Min(Dm, (float)FVector::Dist2D(O->GetActorLocation(), A->GetActorLocation())); } } const float Da = FVector::Dist2D(P, A->GetActorLocation());
		if (Dm > KRayonR && ((Dm > 750 && Da < 1600) || (E->ReleveT > 1.2f && HPf > 0.2f) || (Da < 450 && HPf > 0.45f))) { if (Da > KRayonR - 60) { H->OrderMove(A->Ground()); } else if (Foe && H->EdgeDist(Foe) < H->Stats.Range) { H->OrderAttack(Foe); } else if (Foe && C.Force > 0 && H->BotFight(Foe)) {} else if (H->Order != EMobaOrder::Idle) { H->OrderStop(); } return; }
	}
	// Une fleur ouverte, si elle est plus proche que l'ennemi
	if (HPf < 0.72f) { const FPlante* B = nullptr; float Bd = HPf < 0.4f ? 1500.f : 800.f; for (const FPlante& X : D.Fleurs) { const float Q = FVector::Dist2D(P, X.P); if ((X.bOuverte || X.T < Q / 420) && Q < Bd && (!Foe || FVector::Dist2D(Foe->GetActorLocation(), X.P) > Q * 0.8f) && FVector2D::Distance(FVector2D(X.P), D.C0) < D.R - 100) { Bd = Q; B = &X; } } if (B && (C.FuiteT > 0 || HPf < 0.45f || FoeD > 600)) { H->OrderMove(B->P); return; } }
	if (Foe && C.VuT <= 0)
	{
		const float Fp = Foe->HP / Foe->Stats.HP; if (C.FuiteT <= -5 && HPf < 0.26f && Fp > HPf + 0.12f && !bSeul && FoeD < 700 && C.Force > 0) { C.FuiteT = 2.2f; }
		const FVector V = (P - Foe->Ground()).GetSafeNormal2D(); const float Po = H->Stats.Range; if (C.FuiteT > 0) { if (FMath::FRand() < 0.45f && H->BotFight(Foe)) { return; } H->OrderMove(Dans(D, FVector2D(P + V * 520 + (A ? (A->Ground() - P).GetSafeNormal2D() * 260 : FVector::ZeroVector)))); return; }
		if ((C.Force > 0 || FMath::FRand() < 0.5f) && H->BotFight(Foe)) { return; }
		if (H->Def().bRanged && !H->PretAFrapper() && !H->Arme()) { if (FoeD < Po * 0.55f && !Foe->Def().bRanged) { H->OrderMove(Dans(D, FVector2D(P + V * 360))); return; } if (C.Force == 2) { const float Cote = FMath::Fmod(G->MatchTime + C.Humeur, 3.f) < 1.5f ? 1.f : -1.f; H->OrderMove(Dans(D, FVector2D(P + FVector(-V.Y, V.X, 0) * Cote * 190 + V * (FoeD < Po * 0.8f ? 60 : -60)))); return; } }
		H->OrderAttack(Foe); return;
	}
	if (Bloque(C, H)) { return; } if (Loin) { const FVector Vers = Loin->Ground() + FVector(FMath::Cos(C.Humeur), FMath::Sin(C.Humeur), 0) * 180; H->OrderMove(Dans(D, FVector2D(Vers))); }
}

// ================================================================= Montrer
void AMobaArene::Montre(float Dt)
{
	const FLutteur* L = Tous.Num() && !Moba::Serveur() ? &Tous[0] : nullptr; const FDuel* D = L && EnCombat(*L) ? DuelDe(*L) : nullptr; if (Moment == ELice::Entree && MomentVu != Moment && D) { if (AMobaPlayerController* PC = Cast<AMobaPlayerController>(GetWorld()->GetFirstPlayerController())) { PC->bShopOpen = false; } } MomentVu = Moment; LamesA += Dt * 260; int32 nF = 0, nC = 0, nP = 0, nQ = 0, nH = 0, nL = 0;
	if (D)
	{
		const FMobaGraine::FZone& Z = Zone(D->Zone); for (const FPlante& X : D->Fleurs) { Chose(VFleurs, nF, X.bOuverte ? TEXT("SM_E_RoseeO") : TEXT("SM_E_RoseeF"), X.P, FRotator(0, nF * 137, 0)); ++nF; if (X.bOuverte && Paysage) { FMobaLueur U; U.P = X.P + FVector(0, 0, 80); U.R = 380; U.Force = 0.7f; U.C = KRosee; U.bFlamme = false; Paysage->Mobiles.Add(U); } }
		for (const FPlante& X : D->Cardons) { Chose(VCardons, nC, X.bOuverte ? TEXT("SM_E_CardonO") : TEXT("SM_E_CardonF"), X.P, FRotator(0, nC * 97, 0), X.Vu > 0 ? 1.15f : 1.f); ++nC; }
		for (const FPilier& X : D->Piliers) { if (X.Etat == 2) { const float A = FMath::DegreesToRadians(X.Cap); Chose(VPiliers, nP, TEXT("SM_E_PilierSol"), X.P + FVector(FMath::Cos(A), FMath::Sin(A), 0) * 335, FRotator(0, X.Cap, 0)); } else { const float K = X.Etat == 1 ? FMath::Clamp(1 - X.T / 1.5f, 0.f, 1.f) : 0; const FRotator Ax(-90 * K * K * K, X.Cap, 0); Chose(VPiliers, nP, TEXT("SM_E_Pilier"), X.P, (Ax.Quaternion() * FRotator(0, -X.Cap, 0).Quaternion()).Rotator()); } ++nP; }
		for (const FVector2D& P : Z.Passes) { const FVector2D V = Z.C - P; Chose(VPasses, nQ, TEXT("SM_E_Passe"), Sol(P), FRotator(0, V.X > 0 ? 0 : 180, 0)); ++nQ; }
		HerseH = Moment == ELice::Entree ? 0 : FMath::FInterpConstantTo(HerseH, 340, Dt, 520); if (HerseH < 335) { for (int32 c = 0; c < 2; ++c) { const FVector2D E = Z.Portes[c], V = (Z.C - E).GetSafeNormal(); Chose(VHerses, nH, TEXT("SM_E_Herse"), Sol(E + V * 230) - FVector(0, 0, HerseH), FRotator(0, FMath::RadiansToDegrees(FMath::Atan2(V.Y, V.X)), 0)); ++nH; } }
		for (const FLutteur& X : Tous) { const AMobaHero* H = X.H.Get(); if (!H || H->bDead || !X.Q.bLames || !H->Montre()) { continue; } for (int32 k = 0; k < 3; ++k) { const float A = FMath::DegreesToRadians(LamesA + k * 120); Chose(VLames, nL, TEXT("SM_E_Couteau"), H->Ground() + FVector(FMath::Cos(A) * 190, FMath::Sin(A) * 190, 95), FRotator(0, LamesA + k * 120 + 90, 0), 1.2f); ++nL; } }
	}
	else { HerseH = 0; }
	Cache(VFleurs, nF); Cache(VCardons, nC); Cache(VPiliers, nP); Cache(VPasses, nQ); Cache(VHerses, nH); Cache(VLames, nL);
	// L'anneau de releve autour d'un corps
	LueurT -= Dt; if (D && LueurT <= 0) { LueurT = 0.5f; for (int32 Du : { D->A, D->B }) { for (int32 k = 0; k < 2; ++k) { const FLutteur& X = Tous[Du * 2 + k]; const AMobaHero* H = X.H.Get(); const AMobaHero* A = Tous[Du * 2 + 1 - k].H.Get(); if (H && H->bDead && A && !A->bDead && (!X.bReleve || X.RetourT > 0) && !D->bFini) { AMobaFx::Ring(this, H->GetActorLocation(), KRayonR, Du == 0 ? FLinearColor(0.30f, 0.52f, 0.75f) : FLinearColor(0.75f, 0.28f, 0.2f), 0.55f, 0.22f); } } } }
}