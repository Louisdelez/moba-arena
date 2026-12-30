#include "MobaTerres.h"
#include "MobaSon.h"
#include "MobaBeteAnim.h"
#include "MobaClient.h"
#include "MobaEnLigne.h"
#include "MobaArena.h"
#include "MobaCartes.h"
#include "MobaFx.h"
#include "MobaGameMode.h"
#include "MobaHero.h"
#include "MobaMiroir.h"
#include "MobaParticules.h"
#include "MobaPaysage.h"
#include "MobaPlayerController.h"
#include "MobaSurvie.h"
#include "MobaTerresBetes.h"
#include "MobaVision.h"
#include "Animation/AnimSequence.h"
#include "Components/CapsuleComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "HAL/FileManager.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"

using namespace ETerre;

namespace
{
	const TCHAR* const KPalier[6] = { TEXT(""), TEXT("pierre"), TEXT("cuivre"), TEXT("fer"), TEXT("lunargent"), TEXT("étoilite") };
	const TCHAR* const KOutil[7] = { TEXT(""), TEXT("hache"), TEXT("pioche"), TEXT("houe"), TEXT("ciseaux"), TEXT("seau"), TEXT("canne à pêche") };
	constexpr int32 KId = 9000;
	int32 Rand(int32 A, int32 B) { return FMath::RandRange(A, B); }
	FMobaPile Pile(int32 O, int32 N) { FMobaPile P; P.O = (int16)O; P.N = (int16)N; return P; }
	/** Rayon et hauteur d'un gisement, pour la souris. */
	void Gabarit(int32 G, float& R, float& H) { switch (G) { case EGise::arbre_: R = 62; H = 330; break; case EGise::arbre_vieux_: R = 150; H = 520; break; case EGise::souche_: R = 75; H = 90; break; case EGise::rocher_: R = 80; H = 100; break; case EGise::buisson_: R = 68; H = 95; break; default: if (G >= EGise::g_charbon_ || G == EGise::argile_) { R = 78; H = 110; } else { R = 52; H = 45; } } }
	float Distance(const FVector& P, const FIntPoint& A, const FIntPoint& Fin) { const double X = FMath::Clamp(P.X, A.X * 100.0, Fin.X * 100.0), Y = FMath::Clamp(P.Y, A.Y * 100.0, Fin.Y * 100.0); return FVector2D::Distance(FVector2D(P), FVector2D(X, Y)); }
}

AMobaTerres::AMobaTerres() { PrimaryActorTick.bCanEverTick = false; RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root")); }
AMobaGameMode* AMobaTerres::Jeu() const { return AMobaGameMode::Get(this); }

AMobaTerres* AMobaTerres::Ouvre(AMobaGameMode* G)
{
	AMobaTerres* T = G->GetWorld()->SpawnActor<AMobaTerres>(); if (!T) { return nullptr; } FMobaChoixMonde& C = Moba::GChoixMonde; FString Nm, Gr; if (!Moba::Miroir()) { if (FParse::Value(FCommandLine::Get(), TEXT("MobaMonde="), Nm)) { C.Nom = Nm; } if (FParse::Value(FCommandLine::Get(), TEXT("MobaGraine="), Gr)) { C.Graine = Moba::GraineDe(Gr); } } int64 Graine = C.Graine ? C.Graine : 1;
	const double T0 = FPlatformTime::Seconds(); T->NomMonde = C.Nom; T->Difficulte = C.Difficulte; T->bGarde = C.bGarde; T->bJcJ = C.bJcJ; T->bProtege = C.bProtege; FString Non; Moba::GSouciMonde.Reset(); if (C.Nom.IsEmpty() || Moba::Miroir() || !T->Charge(C.Nom, &Non)) { T->M = MakeUnique<FMobaMonde>(Graine); T->NomMonde = C.Nom; } Graine = T->M->G->Graine; Moba::GMonde = T->M.Get();
	// Un monde qui existe mais ne se lit pas ne s'ouvre pas : celui-ci n'est qu'un decor, sans nom, qui ne sera jamais ecrit
	if (!Non.IsEmpty()) { UE_LOG(LogMoba, Error, TEXT("MONDE « %s » refuse : %s"), *C.Nom, *Non); Moba::GSouciMonde = Non; T->NomMonde.Reset(); T->Habitants.Reset(); T->Libere(); if (!Moba::Serveur()) { C = FMobaChoixMonde(); Moba::OuvreCarte(G, 0); } }
	// Un monde ou une seule personne a vecu reste le sien, meme si le jeu a oublie qui elle etait
	if (!Moba::Serveur() && !Moba::Miroir() && T->Habitants.Num() == 1 && T->Habitants[0]->Id != Moba::MonIdentite()) { T->Rebaptise(T->Habitants[0]->Id, Moba::MonIdentite()); }
	 float J = -1; if (FParse::Value(FCommandLine::Get(), TEXT("MobaJour="), J)) { T->M->Heure = (J < 0.27f ? J + 0.73f : J - 0.27f) * DureeJour; }
	if (FApp::CanEverRender()) { T->Paysage = G->GetWorld()->SpawnActor<AMobaPaysage>(); if (T->Paysage) { T->Paysage->Prepare(T->M.Get()); } }
	UE_LOG(LogMoba, Display, TEXT("TERRES graine %lld : %d lieux, %d grottes, en %.0f ms"), Graine, T->M->G->Lieux.Num(), T->M->G->NbGrottes, (FPlatformTime::Seconds() - T0) * 1000); return T;
}
void AMobaTerres::Rebaptise(uint64 Av, uint64 Id) { FMobaHabitant* B = ParId(Av); if (!B || Av == Id || !Id) { return; } B->Id = Id; for (auto& X : M->Pieces) { if (X.Value.Qui == Av) { X.Value.Qui = Id; M->Touche(X.Value.T, false); } } for (FMobaSac& X : Sacs) { if (X.Qui == Av) { X.Qui = Id; } } Quittes.AddUnique(Av); }      // son ancien fichier ne part qu'une fois le nouveau ecrit : voir Sauve
void AMobaTerres::EndPlay(const EEndPlayReason::Type R) { if (bParti && !Essai) { Sauve(true); } Libere(); if (Moba::GMonde == M.Get()) { Moba::GMonde = nullptr; } Super::EndPlay(R); }

// =====================================================================================
//  Arriver
// =====================================================================================
FVector AMobaTerres::Naissance() const { for (const FMobaLieu& L : M->G->Lieux) { if (L.Sorte == ELieu::Depart) { FVector P(L.P(), 0); M->Proche(P, 1500, true, P); return P; } } return FVector::ZeroVector; }
FVector AMobaTerres::Regarde0() { return Arrivee(0); }
FVector AMobaTerres::Arrivee(int32 K)
{
	FVector P = Naissance(); if (Moba::Miroir()) { if (K == 0 && Moba::GChoixMonde.bIci) { P = Moba::GChoixMonde.Ici; M->Proche(P, 3000, true, P); } return P; } bool bLa = false; FString S; if (FParse::Value(FCommandLine::Get(), TEXT("MobaIci="), S) && S.Contains(TEXT("/"))) { FString L, R; S.Split(TEXT("/"), &L, &R); P = FVector(FCString::Atof(*L), FCString::Atof(*R), 0); }
	else { int32 Li = -1; if (FParse::Value(FCommandLine::Get(), TEXT("MobaLieu="), Li)) { const FMobaLieu* Mieux = nullptr; double Bd = 1e18; for (const FMobaLieu& L : M->G->Lieux) { const double D = FVector2D::Distance(L.P(), FVector2D(P)); if (L.Sorte == Li && D < Bd) { Bd = D; Mieux = &L; } } if (Mieux) { P = FVector(Mieux->P() + FVector2D(0, 420), 0); } } }
	if (!Moba::Serveur() && !Moba::Miroir() && !Sieges.Num()) { Sieges.Add(Moba::MonIdentite()); } if (const FMobaHabitant* B = AuSiege(K); B && B->bP) { P = B->P; bLa = true; } const float A = K * 2.4f; M->Proche(P + FVector(FMath::Cos(A), FMath::Sin(A), 0) * (K && !bLa ? 180 + 30 * (K % 12) : 0), 3000, true, P); return P;
}
void AMobaTerres::Approche(float Dt, bool bAutre) { if (Paysage) { const FVector P = Arrivee(0); Paysage->Suit(P, Dt); Paysage->Ciel(Jour(), FMobaGraine::SousTerre(FMobaMonde::Case(P)) != bAutre, Dt); } }
bool AMobaTerres::Pret() const { return !Paysage || Paysage->Pret(); }

void AMobaTerres::Depart()
{
	AMobaGameMode* G = Jeu();
	if (Moba::Miroir())      // chez un joueur en ligne : son sac et le monde arrivent du serveur
	{
		Habitants.Reset(); Habitants.Add(MakeUnique<FMobaHabitant>()); FMobaHabitant& B = *Habitants[0]; B.Id = Moba::GMoiIci; B.H = G->PlayerHero; B.bLa = true; B.Vu.SetNumZeroed(FMobaHabitant::CoteVu * FMobaHabitant::CoteVu / 8); if (G->PlayerHero) { B.Hero = G->PlayerHero->HeroIdx; }
		for (int32 K = 1; K < G->Heroes.Num(); ++K) { if (G->Heroes[K] && (!G->Tenus.IsValidIndex(K) || G->Tenus[K] < 0)) { G->Heroes[K]->Absente(); } } return;
	}
	bParti = true; if (Moba::Serveur()) { Sieges.SetNumZeroed(G->Heroes.Num()); Suivis.SetNum(G->Heroes.Num()); for (AMobaHero* H : G->Heroes) { if (H) { H->Absente(); } } return; }
	if (!Sieges.Num()) { Sieges.Add(Moba::MonIdentite()); } for (int32 K = 0; K < FMath::Min(1, G->Heroes.Num()); ++K) { Loge(K); } if (!Avertit.IsEmpty()) { G->Announce(Avertit, FLinearColor(1, 0.72f, 0.35f)); Avertit.Reset(); }
}
/** Un champion prend ce que son habitant avait garde : niveau, sac, objets, sante. */
void AMobaTerres::Loge(int32 K)
{
	AMobaGameMode* G = Jeu(); bool bNeuf = false;
	{
		AMobaHero* H = G->Heroes[K]; if (!H) { return; } if (!AuSiege(K)) { Habitants.Add(MakeUnique<FMobaHabitant>()); Habitants.Last()->Id = Sieges[K]; bNeuf = true; }
		FMobaHabitant& B = *AuSiege(K); B.Hero = H->HeroIdx; if (!H->Personne.IsEmpty()) { B.Nom = H->Personne; } else if (B.Nom.IsEmpty() && !Moba::Serveur()) { B.Nom = FMobaProfil::Moi().Nom; } B.H = H; B.bLa = true; if (!B.Vu.Num()) { B.Vu.SetNumZeroed(FMobaHabitant::CoteVu * FMobaHabitant::CoteVu / 8); } H->Gold = B.Or; if (!B.bP) { B.LitP = Naissance(); B.P = B.LitP; } B.bP = true; H->Home = B.LitP;
		if (B.Niveau > 1 || B.XP > 0) { H->Level = B.Niveau; H->XP = B.XP; H->SkillPoints = B.Points; for (int32 i = 0; i < 4; ++i) { H->Rank[i] = B.Rang[i]; } } for (const FString& Nm : B.Objets) { const int32 It = Moba::Items().IndexOfByPredicate([&Nm](const FMobaItem& X) { return X.Name == Nm; }); if (It >= 0) { H->Items.Add(It); } } H->RecomputeStats(); H->HP = B.PV > 0 ? FMath::Min(B.PV, H->Stats.HP) : H->Stats.HP; if (B.Mana >= 0) { H->Mana = FMath::Min(B.Mana, H->Stats.Mana); }
	}
	// Tests : un sac deja rempli (-MobaSac=bois:40+pierre:30)
	FString S; if (FParse::Value(FCommandLine::Get(), TEXT("MobaSac="), S) && (bNeuf || !Moba::Serveur())) { TArray<FString> L; S.ParseIntoArray(L, TEXT("+")); for (const FString& X : L) { FString Cle, N; if (!X.Split(TEXT(":"), &Cle, &N)) { Cle = X; N = TEXT("1"); } for (int32 i = 0; i < ETerre::NbObjets; ++i) { if (Cle == GTerreObjets[i].Cle) { Donne(*AuSiege(K), i, FCString::Atoi(*N), false); } } } }
}

void AMobaTerres::Revient(AMobaHero* H)
{
	FMobaHabitant* B = De(H); if (!B) { H->Home = Naissance(); return; } const FMobaPiece* L = B->Lit ? M->Pieces.Find(B->Lit) : nullptr; if (B->Lit && !L) { B->Lit = 0; B->LitP = Naissance(); Dit(H, TEXT("Votre lit n’est plus là")); }
	H->Home = B->LitP.IsZero() ? Naissance() : B->LitP; B->Faim = FMath::Max(B->Faim, 45.f); B->Tache = FMobaHabitant::FTache(); B->Ouvert = 0; B->Canal = 0; ++B->Version;
}

// =====================================================================================
//  Le sac
// =====================================================================================
FMobaHabitant* AMobaTerres::De(const AMobaHero* H) const { if (H) { for (const auto& B : Habitants) { if (B->H.Get() == H) { return B.Get(); } } } return nullptr; }
FMobaHabitant* AMobaTerres::Moi() const { const AMobaGameMode* G = Jeu(); return G ? De(G->PlayerHero) : nullptr; }
FMobaHabitant* AMobaTerres::ParId(uint64 Id) const { for (const auto& B : Habitants) { if (B->Id == Id) { return B.Get(); } } return nullptr; }
FMobaPile* AMobaTerres::Case(FMobaHabitant& B, int32 i, FMobaPiece* P)
{
	if (i >= 0 && i < FMobaHabitant::NbSac) { return &B.Sac[i]; } if (i >= FMobaHabitant::Eq0 && i < FMobaHabitant::Eq0 + 5) { return &B.Port[i - FMobaHabitant::Eq0]; } i -= FMobaHabitant::Coffre0; return P && P->Cases.IsValidIndex(i) ? &P->Cases[i] : nullptr;
}
int32 AMobaTerres::Compte(const FMobaHabitant& B, int32 O) { int32 N = 0; for (const FMobaPile& P : B.Sac) { if (P.O == O) { N += P.N; } } return N; }
int32 AMobaTerres::Donne(FMobaHabitant& B, int32 O, int32 N, bool bAvis)
{
	if (O < 0 || O >= ETerre::NbObjets || N <= 0) { return 0; } const int32 Max = GTerreObjets[O].Pile, N0 = N; for (FMobaPile& P : B.Sac) { if (N > 0 && P.O == O && P.N > 0 && P.N < Max) { const int32 K = FMath::Min(N, Max - P.N); P.N += (int16)K; N -= K; } }
	// Ce qui sert dans la main va d'abord dans la barre, le reste dans le sac
	const int32 F = GTerreObjets[O].Fam; const bool bBarre = F == 1 || (F >= 7 && F <= 10); for (int32 T = 0; T < 2 && N > 0; ++T) { for (int32 i = bBarre || T ? 0 : FMobaHabitant::NbBarre; i < FMobaHabitant::NbSac && N > 0; ++i) { FMobaPile& P = B.Sac[i]; if (P.Vide()) { const int32 K = FMath::Min(N, Max); P = Pile(O, K); N -= K; } } }
	if (N < N0) { ++B.Version; if (bAvis) { Gagne(B, O, N0 - N); } } return N;
}
bool AMobaTerres::Retire(FMobaHabitant& B, int32 O, int32 N)
{
	if (Compte(B, O) < N) { return false; } for (int32 i = FMobaHabitant::NbSac - 1; i >= 0 && N > 0; --i) { FMobaPile& P = B.Sac[i]; if (P.O != O || P.N <= 0) { continue; } const int32 K = FMath::Min<int32>(N, P.N); P.N -= (int16)K; N -= K; if (P.N <= 0) { P = FMobaPile(); } } ++B.Version; return true;
}
float AMobaTerres::Outil(const FMobaHabitant& B, int32 Sorte, int32& Palier)
{
	Palier = 0; float V = 7; for (const FMobaPile& P : B.Sac) { if (P.Vide()) { continue; } const FMobaTerreObjet& O = GTerreObjets[P.O]; if (O.Outil == Sorte && O.Palier >= Palier) { Palier = O.Palier; V = FMath::Max(V, O.V); } } return V;
}
void AMobaTerres::Gagne(FMobaHabitant& B, int32 O, int32 N)
{
	if (&B != Moi()) { if (Moba::Serveur()) { FMobaPli A; EDit K = EDit::Terre; A.V(K); uint8 Q = 0; A.V(Q); A.Nb(O); A.Nb(N); FMobaDit::Envoie(B.H.Get(), A); } return; }
	if (FAvis* X = Avis.FindByPredicate([O](const FAvis& Y) { return Y.O == O && Y.Age < 2.5f; })) { X->N += N; X->Age = FMath::Min(X->Age, 0.25f); return; } if (Avis.Num() > 6) { Avis.RemoveAt(0); } FAvis X; X.O = O; X.N = N; Avis.Add(X);
}
void AMobaTerres::Dit(AMobaHero* H, const FString& T) { if (!H) { return; } if (Moba::Serveur()) { FMobaDit::Refus(H, T); return; } if (H == Jeu()->PlayerHero) { if (AMobaPlayerController* PC = Cast<AMobaPlayerController>(GetWorld()->GetFirstPlayerController())) { PC->Say(T); } } }

void AMobaTerres::Jette(const FVector& P, const TArray<FMobaPile>& C, uint64 Qui, const FString& Nom, bool bTombe)
{
	TArray<FMobaPile> L; for (const FMobaPile& X : C) { if (!X.Vide()) { L.Add(X); } } if (!L.Num()) { return; }
	if (!bTombe) { for (FMobaSac& S : Sacs) { if (!S.bTombe && FVector::Dist2D(S.P, P) < 90 && S.C.Num() + L.Num() <= 12) { S.C.Append(L); S.Fin = M->Heure + 300; return; } } }
	FMobaSac S; S.Id = ProchainSac++; S.P = P; S.P.Z = M->Sol(P); S.C = MoveTemp(L); S.Fin = M->Heure + (bTombe ? 2400 : 300); S.Qui = Qui; S.Nom = Nom; S.bTombe = bTombe; Sacs.Add(MoveTemp(S));
}

// =====================================================================================
//  Ce que l'equipement, les repas et les potions changent
// =====================================================================================
void AMobaTerres::Stats(const AMobaHero* H, FMobaStats& S) const
{
	const FMobaHabitant* B = De(H); if (!B) { return; } float F = 0;
	for (const FMobaPile& P : B->Port) { if (P.Vide()) { continue; } const FMobaTerreObjet& O = GTerreObjets[P.O]; F += O.Force; S.AS += O.VA; S.HP += O.PV; S.Armor += O.Armure; S.MR += O.RM; S.MS += O.MS; }
	if (H->Magique()) { S.AP += F * 1.5f; S.AD += F * 0.35f; } else { S.AD += F; }
	if (B->RepasT > 0) { if (B->Repas == omelette_ || B->Repas == festin_) { S.MSPct += B->Repas == festin_ ? 0.12f : 0.08f; } if (B->Repas == soupe_) { S.HP += H->Def().Base.HP * 0.15f + 60; } else if (B->Repas == festin_) { S.HP += H->Def().Base.HP * 0.12f + 60; } } if (B->VentT > 0) { S.MSPct += 0.30f; } if (B->Faim <= 0) { S.MSPct -= 0.12f; }
}
float AMobaTerres::Regain(const AMobaHero* H) const { const FMobaHabitant* B = De(H); return !B ? 1.f : (B->Faim > 70 ? 2.4f : (B->Faim > 25 ? 1.f : 0.15f)); }
float AMobaTerres::Garde(const AMobaHero* H) const { const FMobaHabitant* B = De(H); return B && B->GardeT > 0 ? 0.75f : 1.f; }
float AMobaTerres::Colere(const AMobaHero* H) const { const FMobaHabitant* B = De(H); return !B ? 1.f : (B->ForceT > 0 ? 1.2f : 1.f) * (B->RepasT > 0 && (B->Repas == ragout_ || B->Repas == festin_) ? 1.12f : 1.f); }
void AMobaTerres::Touche(AMobaHero* H, AMobaUnit* V)      // effets des armes de boss
{
	const FMobaHabitant* B = De(H); if (!B || !V || V->bDead || B->Port[0].Vide()) { return; }
	switch (B->Port[0].O) { case arme_filandiere_: V->BruleId(H, 9010, 30, 3, false, false); break; case arme_silure_: V->Ralentit(0.25f, 1.5f); break; case arme_vouivre_: V->BruleId(H, 9011, FMath::Min(V->Stats.HP * 0.04f, 160.f), 3, false, true); break; default: break; }
}

// =====================================================================================
//  Designer
// =====================================================================================
FMobaVisee AMobaTerres::Vise(const FVector& O, const FVector& D) const
{
	FMobaVisee V; FVector S; if (!M->Rayon(O, D, S)) { return V; } float Bs = 1e9f; V.P = S; V.T = FMobaMonde::Case(S);
	auto Essaie = [&](const FVector& Pied, float R, float H, float Malus) { FVector P1, P2; FMath::SegmentDistToSegmentSafe(O, O + D * 9000, Pied + FVector(0, 0, 8), Pied + FVector(0, 0, H), P1, P2); const float K = FVector::Dist(P1, P2) / R; if (K > 1 || K + Malus >= Bs) { return false; } Bs = K + Malus; return true; };
	for (const FMobaSac& Q : Sacs) { if (FVector::DistSquared2D(Q.P, S) < 160000 && Essaie(Q.P, 55, 60, -0.5f)) { V.Sorte = EVise::Sac; V.Id = Q.Id; V.P = Q.P; V.T = FMobaMonde::Case(Q.P); V.Nom = Q.bTombe ? FString::Printf(TEXT("Le sac de %s"), *Q.Nom) : FString(TEXT("Butin")); } }
	// Du sol vise vers la camera : ce qui est devant cache ce qui est derriere
	const FVector2D Vers = -FVector2D(D).GetSafeNormal(); TSet<int32> Pieces; for (int32 b = -3; b <= 8; ++b) { for (int32 a = -4; a <= 4; ++a)
	{
		const FIntPoint T = V.T + FIntPoint(a, b); if (FVector2D::DotProduct(FVector2D(a, b), Vers) < -3.2f) { continue; }
		if (const FMobaNoeud* N = M->Noeud(T)) { float R, H; Gabarit(N->G, R, H); FVector P = FMobaMonde::Milieu(T); P.Z = M->Sol(P); if (Essaie(P, R, H, 0)) { V.Sorte = EVise::Noeud; V.Id = N->G; V.P = P; V.T = T; V.Nom = GTerreGisements[N->G].Nom; } }
		if (const FMobaPiece* Q = M->PieceEn(T)) { const FMobaTerrePose& Po = Q->Def(); if (Pieces.Contains(Q->Id) || (Po.Genre == EPose::Mur && !bDemonte)) { continue; } Pieces.Add(Q->Id); const FVector2D C = Q->Centre(); const FIntPoint Ta = Q->Taille(); const float R = 38.f + 22.f * FMath::Max(Ta.X, Ta.Y); if (Essaie(FVector(C, M->Sol(C.X, C.Y)), R, Po.Genre == EPose::Tour ? 300 : 110, -0.15f)) { V.Sorte = EVise::Piece; V.Id = Q->Id; V.P = FVector(C, M->Sol(C.X, C.Y)); V.T = Q->T; V.Nom = GTerreObjets[Po.Objet].Nom; } }
	} }
	if (bDemonte && V.Sorte == EVise::Rien) { if (const FMobaPiece* Q = M->PieceEn(FMobaMonde::Case(S), true)) { V.Sorte = EVise::Piece; V.Id = Q->Id; V.T = Q->T; V.P = FVector(Q->Centre(), S.Z); V.Nom = GTerreObjets[Q->Def().Objet].Nom; } }
	for (int32 I : M->G->LieuxPres(FMobaMonde::De(FMobaMonde::Case(S)))) { const FMobaLieu& L = M->G->Lieux[I]; const bool bPorte = L.Sorte == ELieu::Entree || L.Sorte == ELieu::Sortie || L.Sorte == ELieu::Descente || (L.Sorte == ELieu::Filandiere && !L.Prof); const bool bCoffre = L.Sorte == ELieu::Coffre || L.Sorte == ELieu::Ruine; if ((!bPorte && !bCoffre) || (bCoffre && Vides.Contains(I))) { continue; } const FVector P(L.P(), M->Sol(L.P().X, L.P().Y)); if (FVector::DistSquared2D(P, S) < 490000 && Essaie(P, bPorte ? 210 : 65, bPorte ? 330 : 90, -0.6f)) { V.Sorte = EVise::Lieu; V.Id = I; V.P = P; V.T = L.T; V.Nom = bCoffre ? TEXT("Coffre oublié") : (L.Sorte == ELieu::Sortie ? TEXT("Sortie") : (L.Sorte == ELieu::Descente ? TEXT("Descente") : (L.Sorte == ELieu::Filandiere ? TEXT("Antre de la Filandière") : TEXT("Entrée de grotte")))); } }
	for (int32 I : M->G->LieuxPres(FMobaMonde::De(FMobaMonde::Case(S)))) { const FMobaLieu& L = M->G->Lieux[I]; if (L.Sorte == ELieu::Depart) { const FVector P = Marchand(); if (FVector::DistSquared2D(P, S) < 250000 && Essaie(P, 120, 210, -0.6f)) { V.Sorte = EVise::Lieu; V.Id = I; V.P = P - FVector(0, 0, 60); V.T = FMobaMonde::Case(P); V.Nom = TEXT("Marchand"); } } else if (L.Sorte == ELieu::Sanctuaire && !Vides.Contains(I)) { const FVector P(L.P(), M->Sol(L.P().X, L.P().Y)); if (FVector::DistSquared2D(P, S) < 250000 && Essaie(P, 130, 240, -0.4f)) { V.Sorte = EVise::Lieu; V.Id = I; V.P = P; V.T = L.T; V.Nom = TEXT("Sanctuaire"); } } }
	if (V.Sorte == EVise::Rien) { const FIntPoint T = FMobaMonde::Case(S); if (const FMobaSillon* Q = M->Sillons.Find(T); Q && Q->Culture >= 0 && Q->Pousse >= 3) { V.Sorte = EVise::Culture; V.T = T; V.P = FMobaMonde::Milieu(T); V.P.Z = S.Z; V.Nom = TEXT("À récolter"); } else if (M->Tuile(T) == ETui::Roche) { V.Sorte = EVise::Roche; V.T = T; V.P = FMobaMonde::Milieu(T); V.P.Z = S.Z; V.Nom = TEXT("Roche"); } }
	return V;
}

/** La place libre la plus proche de quelqu'un, contre un rectangle de cases. */
bool AMobaTerres::Abord(const FVector& Pa, const FIntPoint& A, const FIntPoint& Fin, FVector& Out) const
{
	double Bd = 1e18; for (int32 r = 1; r <= 2; ++r) { for (int32 y = A.Y - r; y <= Fin.Y - 1 + r; ++y) { for (int32 x = A.X - r; x <= Fin.X - 1 + r; ++x) { if (x != A.X - r && x != Fin.X - 1 + r && y != A.Y - r && y != Fin.Y - 1 + r) { continue; } const FIntPoint T(x, y); if (!M->Passe(T, true)) { continue; } const FVector P = FMobaMonde::Milieu(T); const double D = FVector::DistSquared2D(P, Pa); if (D < Bd) { Bd = D; Out = P; } } } if (Bd < 1e17) { return true; } } return false;
}
bool AMobaTerres::Va(FMobaHabitant& B, uint8 Sorte, const FIntPoint& T, int32 Id)
{
	AMobaHero* H = B.H.Get(); if (!H || H->bDead) { return false; } FMobaHabitant::FTache N; N.Sorte = Sorte; N.T = T; N.Id = Id; N.CoupT = B.Tache.Sorte ? B.Tache.CoupT : 0.05f; B.Tache = N; B.Canal = 0; H->CancelRecall(); H->OrderStop(); return true;
}
bool AMobaTerres::Clic(AMobaHero* H, const FMobaVisee& V, bool bPremier)
{
	if (V.Sorte == EVise::Rien) { return false; } if (!bPremier) { return true; } if (V.Sorte == EVise::Piece) { const FMobaPiece* P = M->Pieces.Find(V.Id); const int32 G = P ? P->Def().Genre : 0; if (G == EPose::Porte || G == EPose::Mur || G == EPose::Decor || G == EPose::Lumiere || G == EPose::Puits || G == EPose::Epouvantail || G == EPose::Piege || G == EPose::Sol || G == EPose::Eau || G == EPose::Tour) { return false; } }
	const FVector P(V.T.X * 100.0 + 50, V.T.Y * 100.0 + 50, 0); return Fait(H, EFait::Vise, V.Sorte, V.Id, &P);
}

// =====================================================================================
//  Demandes
// =====================================================================================
bool AMobaTerres::Fait(AMobaHero* H, uint8 Quoi, int32 A, int32 C, const FVector* P)
{
	if (!H) { return false; } if (FMobaOrdre::Part(EOrdre::Terres, Quoi | (A << 8), P, nullptr, C)) { return true; }
	FMobaHabitant* Bp = De(H); if (!Bp) { return false; } FMobaHabitant& B = *Bp; const FVector Ou = P ? *P : H->GetActorLocation(); FMobaPiece* Pi = B.Ouvert > 0 ? M->Pieces.Find(B.Ouvert) : nullptr; if (H->bDead && Quoi != EFait::Deplace && Quoi != EFait::Range && Quoi != EFait::Ferme) { return false; }
	switch (Quoi)
	{
	case EFait::Vise: { if (A <= EVise::Rien || A > EVise::Bete) { return false; } const FIntPoint T = FMobaMonde::Case(Ou); if (FVector::Dist2D(Ou, H->GetActorLocation()) > 9000) { return false; } return Va(B, (uint8)A, T, C); }
	case EFait::Deplace: return FaitDeplace(B, A & 255, (A >> 8) & 255, C);
	case EFait::Transfere: return FaitTransfere(B, A);
	case EFait::Fabrique: return FaitFabrique(B, A, FMath::Clamp(C, 1, 99));
	case EFait::Pose: return FaitPose(B, A, FMobaMonde::Case(Ou), C & 3);
	case EFait::Demonte: { const FMobaPiece* Q = M->Pieces.Find(C); if (!Q) { return false; } if (FVector2D::Distance(Q->Centre(), FVector2D(H->GetActorLocation())) > 1000) { Dit(H, TEXT("C’est trop loin")); return false; } if (Protege(Q->T, B.Id)) { Dit(H, TEXT("Cette terre est à quelqu’un d’autre")); return false; } if (Q->Def().Genre == EPose::Coffre && Q->Cases.ContainsByPredicate([](const FMobaPile& X) { return !X.Vide(); })) { Dit(H, TEXT("Videz-le d’abord")); return false; } Detruit(C, true, &B); return true; }
	case EFait::Utilise: return FaitUtilise(B, A, Ou);
	case EFait::Jette: { FMobaPile* X = Case(B, A, Pi); if (!X || X->Vide()) { return false; } const int32 N = FMath::Clamp(C, 1, (int32)X->N); FVector Q = H->Ground() + H->GetActorForwardVector() * 130; M->Proche(Q, 300, true, Q); Jette(Q, { Pile(X->O, N) }, 0); X->N -= (int16)N; if (X->N <= 0) { *X = FMobaPile(); } ++B.Version; if (A >= FMobaHabitant::Eq0) { H->RecomputeStats(); } return true; }
	case EFait::Range:
	{
		TArray<FMobaPile> L; for (int32 i = FMobaHabitant::NbBarre; i < FMobaHabitant::NbSac; ++i) { if (!B.Sac[i].Vide()) { FMobaPile X = B.Sac[i]; const int32 Mx = GTerreObjets[X.O].Pile; for (FMobaPile& Y : L) { if (Y.O == X.O && Y.N < Mx) { const int32 K = FMath::Min(Mx - Y.N, (int32)X.N); Y.N += (int16)K; X.N -= (int16)K; } } if (X.N > 0) { L.Add(X); } } B.Sac[i] = FMobaPile(); }
		L.StableSort([](const FMobaPile& X, const FMobaPile& Y) { const int32 Fx = GTerreObjets[X.O].Fam, Fy = GTerreObjets[Y.O].Fam; return Fx != Fy ? Fx < Fy : X.O < Y.O; }); for (int32 i = 0; i < L.Num(); ++i) { B.Sac[FMobaHabitant::NbBarre + i] = L[i]; } ++B.Version; return true;
	}
	case EFait::Ferme: B.Ouvert = 0; return true;
	case EFait::Voyage: { const FMobaPiece* Q = M->Pieces.Find(C); if (!Pi || !Q || Q->Id == Pi->Id || Q->Def().Genre != EPose::Balise || Pi->Def().Genre != EPose::Balise) { return false; } B.Canal = 1; B.CanalT = 2.2f; B.CanalP = FVector(Q->Centre(), 0); B.Ouvert = 0; H->OrderStop(); Moba::Sound(this, TEXT("Te_portail"), H->GetActorLocation(), 0.55f); return true; }
	case EFait::Rentre: B.Canal = 2; B.CanalT = 5.f; B.CanalP = B.LitP; H->OrderStop(); return true;
	case EFait::Achete: { const TArray<FOffre> L = Offres(); if (!L.IsValidIndex(A) || !PresMarchand(H)) { return false; } const FOffre& X = L[A]; if (X.bVend) { if (H->Gold < X.Prix) { Dit(H, TEXT("Pas assez d’or")); return false; } if (const int32 Tr = Donne(B, X.O, X.N); Tr > 0) { Jette(H->Ground() + H->GetActorForwardVector() * 110, { Pile(X.O, Tr) }); Dit(H, TEXT("Le sac est plein")); } H->Gold -= X.Prix; } else { if (!Retire(B, X.O, X.N)) { Dit(H, FString::Printf(TEXT("Il en faut %d"), X.N)); return false; } H->GainGold(X.Prix, true); } ++B.Version; if (FMobaPour Pr(H); true) { Moba::Sound2D(this, TEXT("U_achat"), 0.5f); } return true; }
	case EFait::Champion: { if (!Pi || Pi->Def().Genre != EPose::Autel || A < 0 || A >= Moba::Heroes().Num() || A == H->HeroIdx) { return false; } if (GetWorld()->GetTimeSeconds() - H->LastCombatTime < 5) { Dit(H, TEXT("Pas en plein combat")); return false; } B.VeutHero = A; return true; }
	case EFait::Appelle:
	{
		if (!Pi || Pi->Def().Genre != EPose::Autel || A < 0 || A > 4 || !(Vaincus >> A & 1)) { return false; } if (Compte(B, essence_) < PrixEssence || Compte(B, gemme_) < PrixGemme) { Dit(H, FString::Printf(TEXT("Il faut %d essences et %d gemmes"), PrixEssence, PrixGemme)); return false; } Retire(B, essence_, PrixEssence); Retire(B, gemme_, PrixGemme);
		FVector Q(Pi->Centre() + FVector2D(0, 900), 0); M->Proche(Q, 1600, false, Q); B.Ouvert = 0; if (AMobaSauvage* U = Lache(ESauv::Colosse + A, Q, FMath::Max(H->Level + 1, 4 + 3 * A))) { Jeu()->PourChacun([&](AMobaHero*, EMobaTeam) { Jeu()->Announce(FString::Printf(TEXT("%s répond à l’appel"), *U->DisplayName), FLinearColor(0.8f, 0.45f, 1)); }); } return true;
	}
	case EFait::Annule: B.Tache = FMobaHabitant::FTache(); B.Canal = 0; return true;
	default: return false;
	}
}

bool AMobaTerres::FaitDeplace(FMobaHabitant& B, int32 A, int32 C, int32 N)
{
	FMobaPiece* Pi = B.Ouvert > 0 ? M->Pieces.Find(B.Ouvert) : nullptr; FMobaPile *X = Case(B, A, Pi), *Y = Case(B, C, Pi); if (!X || !Y || X == Y || X->Vide()) { return false; }
	auto Va2 = [&](int32 Place, int32 O) { if (O < 0) { return true; } if (Place >= FMobaHabitant::Coffre0) { return !Pi || Pi->Def().Genre != EPose::Poste; } return Place < FMobaHabitant::Eq0 || GTerreObjets[O].Fam == 2 + Place - FMobaHabitant::Eq0; }; if (!Va2(C, X->O)) { return false; }
	N = N <= 0 ? X->N : FMath::Min(N, (int32)X->N); const int32 Mx = GTerreObjets[X->O].Pile;
	if (Y->Vide()) { *Y = Pile(X->O, N); X->N -= (int16)N; } else if (Y->O == X->O && Mx > 1) { const int32 K = FMath::Min(N, Mx - Y->N); Y->N += (int16)K; X->N -= (int16)K; } else { if (N < X->N || !Va2(A, Y->O)) { return false; } Swap(*X, *Y); }
	if (X->N <= 0) { *X = FMobaPile(); } ++B.Version;
	if (A >= FMobaHabitant::Eq0 || C >= FMobaHabitant::Eq0) { if (AMobaHero* H = B.H.Get()) { H->RecomputeStats(); } } return true;
}
bool AMobaTerres::FaitTransfere(FMobaHabitant& B, int32 A)
{
	FMobaPiece* Pi = B.Ouvert > 0 ? M->Pieces.Find(B.Ouvert) : nullptr; FMobaPile* X = Case(B, A, Pi); if (!X || X->Vide()) { return false; } const int32 F = GTerreObjets[X->O].Fam;
	auto Vers = [&](int32 I0, int32 I1) { for (int32 T = 0; T < 2; ++T) { for (int32 i = I0; i < I1 && !X->Vide(); ++i) { const FMobaPile* Y = Case(B, i, Pi); if (Y && Y != X && (T ? Y->Vide() : (Y->O == X->O && Y->N < GTerreObjets[X->O].Pile))) { FaitDeplace(B, A, i, 0); } } } };
	if (A >= FMobaHabitant::Coffre0 || (A >= FMobaHabitant::Eq0)) { Vers(FMobaHabitant::NbBarre, FMobaHabitant::NbSac); Vers(0, FMobaHabitant::NbBarre); return true; }
	if (Pi && Pi->Cases.Num() && Pi->Def().Genre != EPose::Poste) { Vers(FMobaHabitant::Coffre0, FMobaHabitant::Coffre0 + Pi->Cases.Num()); return true; }
	if (F >= 2 && F <= 6) { return FaitDeplace(B, A, FMobaHabitant::Eq0 + F - 2, 0); } if (A < FMobaHabitant::NbBarre) { Vers(FMobaHabitant::NbBarre, FMobaHabitant::NbSac); } else { Vers(0, FMobaHabitant::NbBarre); } return true;
}

// =====================================================================================
//  Fabriquer
// =====================================================================================
int32 AMobaTerres::PostePres(const AMobaHero* H, int32 Poste) const
{
	if (!H) { return 0; } const FIntPoint C = FMobaMonde::De(FMobaMonde::Case(H->GetActorLocation())); int32 Mieux = 0; double Bd = 560; for (int32 b = -1; b <= 1; ++b) { for (int32 a = -1; a <= 1; ++a) { const FMobaMarques* Q = M->Marques.Find(C + FIntPoint(a, b)); if (!Q) { continue; } for (int32 I : Q->Pieces) { const FMobaPiece* P = M->Pieces.Find(I); if (!P || P->Def().Poste != Poste) { continue; } const double D = FVector2D::Distance(P->Centre(), FVector2D(H->GetActorLocation())) + P->File.Num() * 60; if (D < Bd) { Bd = D; Mieux = I; } } } } return Mieux;
}
bool AMobaTerres::Connue(const FMobaHabitant& B, int32 R) const { for (const FMobaTerreLot& L : GTerreRecettes[R].De) { if (Compte(B, L.O) > 0) { return true; } } return false; }
int32 AMobaTerres::Possible(const FMobaHabitant& B, int32 R, FString* Why) const
{
	const FMobaTerreRecette& X = GTerreRecettes[R]; int32 N = 99; for (const FMobaTerreLot& L : X.De) { N = FMath::Min(N, Compte(B, L.O) / L.N); }
	if (X.Poste == 3) { const int32 Feu = Compte(B, charbon_) + (Compte(B, bois_) - (X.De.Num() && X.De[0].O == bois_ ? X.De[0].N * N : 0)) / 2; if (Feu < N) { N = FMath::Max(0, Feu); if (!N && Why) { *Why = TEXT("Le four demande du charbon ou du bois"); } } }
	for (int32 F : X.Fils) { const int32 Bit = F - fil_meule_; if (!(Fils >> Bit & 1) && Compte(B, F) <= 0) { if (Why) { *Why = FString::Printf(TEXT("Il manque le %s"), *FString(GTerreObjets[F].Nom).ToLower()); } return 0; } }
	if (X.Poste > 0 && !PostePres(B.H.Get(), X.Poste)) { if (Why) { static const TCHAR* const Q[8] = { TEXT(""), TEXT("d’un feu"), TEXT("d’un établi"), TEXT("d’un four"), TEXT("d’une enclume"), TEXT("d’une marmite"), TEXT("d’un alambic"), TEXT("d’un métier à tisser") }; *Why = FString::Printf(TEXT("À faire près %s"), Q[X.Poste]); } return 0; } return N;
}
bool AMobaTerres::FaitFabrique(FMobaHabitant& B, int32 R, int32 N)
{
	AMobaHero* H = B.H.Get(); if (R < 0 || R >= (int32)UE_ARRAY_COUNT(GTerreRecettes) || !H) { return false; } const FMobaTerreRecette& X = GTerreRecettes[R]; FString Why; N = FMath::Min(N, Possible(B, R, &Why)); if (N <= 0) { Dit(H, Why.IsEmpty() ? TEXT("Il manque des matériaux") : *Why); return false; }
	FMobaPiece* P = X.T > 0 ? M->Pieces.Find(PostePres(H, X.Poste)) : nullptr; if (P && P->File.Num() >= 5) { Dit(H, TEXT("Il y a déjà beaucoup à faire ici")); return false; }
	for (const FMobaTerreLot& L : X.De) { Retire(B, L.O, L.N * N); } if (X.Poste == 3) { for (int32 k = 0; k < N; ++k) { if (!Retire(B, charbon_, 1)) { Retire(B, bois_, 2); } } }
	for (int32 F : X.Fils) { const int32 Bit = 1 << (F - fil_meule_); if (!(Fils & Bit) && Retire(B, F, 1)) { Fils |= Bit; Jeu()->PourChacun([&](AMobaHero*, EMobaTeam) { Jeu()->Announce(FString::Printf(TEXT("%s brûle dans l’âtre"), GTerreObjets[F].Nom), FLinearColor(1, 0.72f, 0.35f)); }); } }
	if (P) { FMobaPiece::FOuvrage O; O.Recette = (int16)R; O.N = (int16)N; O.Reste = X.T; P->File.Add(O); }
	else { const int32 Tr = Donne(B, X.Objet, X.N * N); if (Tr > 0) { Jette(H->Ground() + H->GetActorForwardVector() * 110, { Pile(X.Objet, Tr) }); Dit(H, TEXT("Le sac est plein")); } } H->GainXP(1); Moba::Sound(this, X.Poste == 5 || X.Poste == 1 ? TEXT("Te_marmite") : X.Poste == 3 || X.Poste == 4 ? TEXT("Te_forge") : TEXT("Te_fabrique"), H->GetActorLocation(), 0.5f); return true;
}

// =====================================================================================
//  Batir
// =====================================================================================
bool AMobaTerres::Protege(const FIntPoint& T, uint64 Qui) const
{
	if (!bProtege) { return false; } for (const auto& X : M->Pieces) { if (X.Value.Def().Genre == EPose::Foyer && X.Value.Qui != Qui && X.Value.Qui) { const FIntPoint D = T - X.Value.T; if (FMath::Max(FMath::Abs(D.X), FMath::Abs(D.Y)) <= 24) { return true; } } } return false;
}
const FMobaPiece* AMobaTerres::FoyerDe(uint64 Qui) const { for (const auto& X : M->Pieces) { if (X.Value.Def().Genre == EPose::Foyer && X.Value.Qui == Qui) { return &X.Value; } } return nullptr; }
bool AMobaTerres::PresFoyer(const AMobaHero* H) const { const FMobaHabitant* B = De(H); const FMobaPiece* F = B ? FoyerDe(B->Id) : nullptr; return F && !H->bDead && FVector2D::Distance(F->Centre(), FVector2D(H->GetActorLocation())) < 900; }
float AMobaTerres::Avancement(const FMobaHabitant& B) const { const uint8 So = B.Tache.Sorte; if (So != EVise::Noeud && So != EVise::Roche) { return 0; } if (Moba::Miroir()) { return AvanceR; } const TPair<float, double>* E = Entames.Find(B.Tache.T); return E && E->Value > M->Heure ? FMath::Clamp(E->Key / (So == EVise::Roche ? 95.f : FMath::Max(1.f, GTerreGisements[FMath::Clamp(B.Tache.Id, 0, EGise::Nb - 1)].PV)), 0.f, 1.f) : 0; }
bool AMobaTerres::Eclairee(const FVector& P) const
{
	const FIntPoint C = FMobaMonde::De(FMobaMonde::Case(P)); for (int32 b = -1; b <= 1; ++b) { for (int32 a = -1; a <= 1; ++a) { const FMobaMarques* Q = M->Marques.Find(C + FIntPoint(a, b)); if (Q) { for (int32 I : Q->Pieces) { const FMobaPiece* X = M->Pieces.Find(I); if (X && X->Def().Lum > 0 && FVector2D::Distance(X->Centre(), FVector2D(P)) < X->Def().Lum * 1.1f) { return true; } } } } } return false;
}
FIntPoint AMobaTerres::CasePose(const FVector& S, int32 Genre, int32 Cap) const { FMobaPiece P; P.Genre = (uint8)Genre; P.Cap = (uint8)Cap; const FIntPoint T = P.Taille(); return FIntPoint(FMath::RoundToInt32(S.X / 100 - T.X * 0.5), FMath::RoundToInt32(S.Y / 100 - T.Y * 0.5)); }
bool AMobaTerres::FaitPose(FMobaHabitant& B, int32 Slot, const FIntPoint& T, int32 Cap)
{
	AMobaHero* H = B.H.Get(); if (Slot < 0 || Slot >= FMobaHabitant::NbSac || B.Sac[Slot].Vide() || !H) { return false; } const int32 O = B.Sac[Slot].O, Ge = GTerreObjets[O].Pose; if (Ge < 0) { return false; }
	FMobaPiece X; X.Genre = (uint8)Ge; X.Cap = (uint8)Cap; const FVector2D C = X.Centre() + FVector2D(T) * 100; if (FVector2D::Distance(C, FVector2D(H->GetActorLocation())) > 1000) { Dit(H, TEXT("C’est trop loin")); return false; }
	if (Protege(T, B.Id)) { Dit(H, TEXT("Cette terre est à quelqu’un d’autre")); return false; } const int32 G = X.Def().Genre; if (G == EPose::Foyer && FoyerDe(B.Id)) { Dit(H, TEXT("Vous avez déjà un foyer")); return false; }
	FString Why; if (!M->PeutPoser(Ge, T, Cap, &Why)) { Dit(H, Why); return false; }
	// Rien ne se pose sur quelqu'un
	if (X.Def().Passe != 1) { const FIntPoint Ta = X.Taille(); for (const AMobaUnit* U : Jeu()->Units) { if (IsValid(U) && !U->bDead && Distance(U->GetActorLocation(), T, T + Ta) < 24) { Dit(H, U == H ? TEXT("Vous êtes dessus") : TEXT("Il y a quelqu’un")); return false; } } }
	if (--B.Sac[Slot].N <= 0) { B.Sac[Slot] = FMobaPile(); } ++B.Version; ++B.Poses; FMobaPiece* P = M->Pose(Ge, T, Cap, B.Id); if (P && G == EPose::Foyer) { P->Texte = B.Nom; } if (P && G == EPose::Balise) { P->Texte = FString::Printf(TEXT("Balise de %s"), B.Nom.IsEmpty() ? *H->DisplayName : *B.Nom); }
	const FVector Pi(C, M->Sol(C.X, C.Y)); Moba::Sound(this, G == EPose::Foyer ? TEXT("Te_foyer") : TEXT("Te_construit"), Pi, 0.55f); MobaFlux::Pas(this, Pi, 1.2f); return true;
}
void AMobaTerres::Detruit(int32 Id, bool bRend, FMobaHabitant* B)
{
	FMobaPiece* P = M->Pieces.Find(Id); if (!P) { return; } const FVector C(P->Centre(), M->Sol(P->Centre().X, P->Centre().Y)); TArray<FMobaPile> L; for (const FMobaPile& X : P->Cases) { if (!X.Vide()) { L.Add(X); } } for (const FMobaPiece::FOuvrage& O : P->File) { for (const FMobaTerreLot& X : GTerreRecettes[O.Recette].De) { L.Add(Pile(X.O, X.N * O.N)); } } if (bRend) { L.Add(Pile(P->Def().Objet, 1)); }
	M->Retire(Id); if (B) { TArray<FMobaPile> Re; for (const FMobaPile& X : L) { if (const int32 N = Donne(*B, X.O, X.N); N > 0) { Re.Add(Pile(X.O, N)); } } L = Re; } FVector Q = C; M->Proche(C, 400, true, Q); Jette(Q, L); Moba::Sound(this, TEXT("Te_demolit"), C, 0.55f); MobaFlux::Pas(this, C, 1.6f);
}
void AMobaTerres::Frappe(FMobaPiece& P, float D) { P.PV -= D; P.Frappe = M->Heure; const FVector C(P.Centre(), M->Sol(P.Centre().X, P.Centre().Y) + 80); MobaFlux::Frappe(this, C, FVector(0, 1, 0), FLinearColor(0.55f, 0.42f, 0.28f), 0.8f); if (Moba::Serveur()) { Coups.Add(P.Id, P.PV); } if (P.PV <= 0) { Detruit(P.Id, false, nullptr); } }

// =====================================================================================
//  Se servir de ce que l'on tient
// =====================================================================================
bool AMobaTerres::FaitUtilise(FMobaHabitant& B, int32 Slot, const FVector& Ou)
{
	AMobaHero* H = B.H.Get(); if (Slot < 0 || Slot >= FMobaHabitant::NbSac || !H || B.Sac[Slot].Vide()) { return false; } FMobaPile& X = B.Sac[Slot]; const FMobaTerreObjet& O = GTerreObjets[X.O]; const int32 Ob = X.O; const FVector Ici = H->GetActorLocation(); const FIntPoint T = FMobaMonde::Case(Ou); const float D = FVector::Dist2D(Ou, Ici);
	auto Use = [&]() { if (--X.N <= 0) { X = FMobaPile(); } ++B.Version; }; if (O.Fam >= 2 && O.Fam <= 6) { return FaitTransfere(B, Slot) || FaitDeplace(B, Slot, FMobaHabitant::Eq0 + O.Fam - 2, 0); }
	// Une bete sous la souris : la nourrir, la tondre, la traire
	if (O.Fam == 7 || O.Fam == 9 || O.Outil == 4 || O.Outil == 5) { for (AMobaSauvage* U : Sauvages) { if (IsValid(U) && !U->bDead && U->Paisible() && FVector::Dist2D(U->GetActorLocation(), Ou) < U->Radius() + 45) { return Nourrit(B, U, Slot); } } }
	const int32 Cu = [Ob]() { for (int32 i = 0; i < (int32)UE_ARRAY_COUNT(GTerreCultures); ++i) { if (GTerreCultures[i].Graine == Ob) { return i; } } return -1; }(); const FMobaSillon* Si = D < 700 ? M->Sillons.Find(T) : nullptr; const bool bSeme = Si && Si->Culture < 0 && (Cu >= 0 || Ob == baies_);
	if (O.Fam == 7 && (O.Faim > 0 || O.Soin > 0) && !bSeme)
	{
		if (B.Faim >= 99.5f && O.Soin <= 0) { Dit(H, TEXT("Vous n’avez plus faim")); return false; } B.Faim = FMath::Min(100.f, B.Faim + O.Faim); if (O.Soin > 0) { H->Heal(O.Soin); }
		float Du = 0; switch (Ob) { case omelette_: case soupe_: Du = 300; break; case ragout_: case tarte_: Du = 360; break; case festin_: Du = 600; break; case lait_: H->Feux.Reset(); break; default: break; } if (Du > 0) { B.Repas = Ob; B.RepasT = Du; H->RecomputeStats(); } Use(); Moba::Sound(this, Ob == lait_ ? TEXT("Te_boit") : TEXT("Te_mange"), Ici, 0.5f); return true;
	}
	if (O.Fam == 8)
	{
		switch (Ob) { case p_vie_: H->BruleId(nullptr, 9020, 0, 0.1f, false); H->Heal(H->Stats.HP * 0.12f); H->SoinLent(H->Stats.HP * 0.33f, 4); break; case p_mana_: H->Mana = FMath::Min(H->Stats.Mana, H->Mana + H->Stats.Mana * 0.6f); break; case p_vitesse_: B.VentT = 60; break; case p_nuit_: B.NuitT = 300; break; case p_force_: B.ForceT = 90; break; case p_garde_: B.GardeT = 60; break; default: break; }
		Use(); H->RecomputeStats(); AMobaFx::Column(this, Ici, 40, 260, FLinearColor(0.35f, 0.9f, 0.6f), 0.5f); Moba::Sound(this, TEXT("J_soin"), Ici, 0.45f); return true;
	}
	if (O.Outil == 3)
	{
		if (D > 700) { Dit(H, TEXT("C’est trop loin")); return false; } const int32 R = O.Palier >= 5 ? 1 : 0, L3 = O.Palier >= 3 && O.Palier < 5 ? 1 : 0; const bool bOuest = FMath::Abs(Ou.X - Ici.X) < FMath::Abs(Ou.Y - Ici.Y); int32 N = 0; FString Why;
		for (int32 b = -FMath::Max(R, bOuest ? 0 : L3); b <= FMath::Max(R, bOuest ? 0 : L3); ++b) { for (int32 a = -FMath::Max(R, bOuest ? L3 : 0); a <= FMath::Max(R, bOuest ? L3 : 0); ++a) { const FIntPoint Q = T + FIntPoint(a, b); const uint8 F = M->Flags(Q); if (M->Tuile(Q) != ETui::Sol || (F & (EBloc::Noeud | EBloc::Piece | EBloc::Porte | EBloc::Plancher | EBloc::Champ | EBloc::Terrain))) { Why = TEXT("Rien à labourer ici"); continue; } const uint8 Bi = M->Troncon(FMobaMonde::De(Q)).B[FMobaMonde::Dans(Q)]; if (Bi == EBio::Grotte || Bi == EBio::Cendres || Bi == EBio::Effiloche) { Why = TEXT("Rien ne poussera dans cette terre"); continue; } if (Protege(Q, B.Id)) { Why = TEXT("Cette terre est à quelqu’un d’autre"); continue; } M->Laboure(Q, true); ++N; } }
		if (!N) { Dit(H, Why); return false; } H->FaceTo(Ou, 0); H->PlayAttackAnim(0.5f); Moba::Sound(this, TEXT("Te_creuse"), Ou, 0.5f); MobaFlux::Pas(this, Ou, 1.1f); H->GainXP(N); return true;
	}
	if (O.Outil == 5) { FMobaSillon* S = M->Sillons.Find(T); if (!S || D > 700) { Dit(H, TEXT("Visez une culture, ou une bête à traire")); return false; } for (int32 b = -1; b <= 1; ++b) { for (int32 a = -1; a <= 1; ++a) { if (FMobaSillon* Q = M->Sillons.Find(T + FIntPoint(a, b))) { Q->Eau = 1; M->Touche(T + FIntPoint(a, b), false); } } } MobaFlux::Impact(this, 40, Ou, FVector(0, 0, 1), FLinearColor(0.15f, 0.45f, 0.75f), 0.5f); return true; }
	if (O.Outil == 6) { const uint8 V = M->Tuile(T); if ((V != ETui::Eau && V != ETui::Profond) || D > 800) { Dit(H, TEXT("Visez l’eau, de plus près")); return false; } H->OrderStop(); H->FaceTo(Ou, 0); H->PlayAttackAnim(0.7f); B.Tache = FMobaHabitant::FTache(); B.Tache.Sorte = 100; B.Tache.T = T; B.PecheT = FMath::FRandRange(3.5f, 8.f); return true; }
	if ((Cu >= 0 || Ob == baies_ || Ob == pousse_) && D <= 700 && Protege(T, B.Id)) { Dit(H, TEXT("Cette terre est à quelqu’un d’autre")); return false; }
	if (Cu >= 0) { FMobaSillon* S = M->Sillons.Find(T); if (!S || S->Culture >= 0) { Dit(H, S ? TEXT("Il pousse déjà quelque chose ici") : TEXT("Il faut une terre labourée")); return false; } if (D > 700) { Dit(H, TEXT("C’est trop loin")); return false; } S->Culture = (int8)Cu; S->Pousse = 0; S->bEngrais = false; M->Touche(T, false); Use(); Moba::Sound(this, TEXT("Te_seme"), Ou, 0.45f); return true; }
	if (Ob == baies_ || Ob == pousse_)
	{
		if (const FMobaMarques* Q = M->Marques.Find(FMobaMonde::De(T)); Q && D <= 700) { const uint16 i = FMobaMonde::Dans(T); if (Q->Plants.Contains(i)) { Dit(H, TEXT("Il pousse déjà quelque chose ici")); return false; } if (Q->Tuiles.Contains(i)) { Dit(H, TEXT("Rien ne prendra racine ici")); return false; } }      // la roche creusee ne garde pas une pousse
		if (bSeme && Ob == baies_) { M->Laboure(T, false); } const uint8 F = M->Flags(T); if (M->Tuile(T) != ETui::Sol || (F & ~EBloc::Opaque) || D > 700 || FMobaGraine::SousTerre(T)) { Dit(H, D > 700 ? TEXT("C’est trop loin") : TEXT("Rien ne prendra racine ici")); return false; } M->Plante(T, Ob == pousse_ ? EGise::arbre_ : EGise::buisson_, M->Heure + (Ob == pousse_ ? 720 : 300)); Use(); return true;
	}
	if (Ob == engrais_) { FMobaSillon* S = M->Sillons.Find(T); if (!S || S->Culture < 0 || S->Pousse >= 3 || D > 700) { Dit(H, TEXT("Visez une culture qui pousse encore")); return false; } S->Pousse = FMath::Min(3.f, S->Pousse + 1); M->Touche(T, false); Use(); MobaFlux::Impact(this, 2, Ou, FVector(0, 0, 1), FLinearColor(0.35f, 0.85f, 0.25f), 0.5f); return true; }
	if (Ob == selle_) { if (H->bMonte) { Descend(H, false); return true; } if (FMobaGraine::SousTerre(FMobaMonde::Case(Ici))) { Dit(H, TEXT("Pas de monture sous terre")); return false; } if (GetWorld()->GetTimeSeconds() - H->LastCombatTime < 3) { Dit(H, TEXT("Pas en plein combat")); return false; } EnSelle(H); return true; }
	if (Ob == carte_) { if (FMobaGraine::SousTerre(FMobaMonde::Case(Ici)) || true) { Use(); Teleporte(B, B.LitP); } return true; }
	if (O.Pose >= 0) { return FaitPose(B, Slot, CasePose(Ou, O.Pose, 1), 1); } return false;
}

// =====================================================================================
//  Le travail : ce que l'on est alle faire quelque part
// =====================================================================================
void AMobaTerres::Butin(FMobaHabitant& B, const TArray<FMobaTerreButin>& L, const FVector& P, float K)
{
	TArray<FMobaPile> Re; for (const FMobaTerreButin& X : L) { if (FMath::FRand() > X.P) { continue; } const int32 N = FMath::Max(1, FMath::RoundToInt(Rand(X.Min, X.Max) * K)); if (const int32 R = Donne(B, X.O, N); R > 0) { Re.Add(Pile(X.O, R)); } } if (Re.Num()) { FVector Q = P; M->Proche(P, 300, true, Q); Jette(Q, Re); Dit(B.H.Get(), TEXT("Le sac est plein")); }
}
void AMobaTerres::Coup(FMobaHabitant& B, const FVector& P, const FLinearColor& C, const TCHAR* Bruit)
{
	AMobaHero* H = B.H.Get(); H->FaceTo(P, 0); H->PlayAttackAnim(0.5f); H->LastCombatTime = FMath::Max(H->LastCombatTime, -100.f); const FVector D = (P - H->GetActorLocation()).GetSafeNormal2D(); MobaFlux::Frappe(this, P - D * 30 + FVector(0, 0, 70), D, C, 0.9f); Moba::Sound(this, Bruit, P, 0.5f);
}
void AMobaTerres::Teleporte(FMobaHabitant& B, const FVector& P)
{
	AMobaHero* H = B.H.Get(); if (!H) { return; } FVector Q = P; M->Proche(P, 2500, true, Q); AMobaFx::Column(this, H->GetActorLocation(), 60, 420, FLinearColor(0.45f, 0.65f, 1), 0.6f); H->OrderStop(); H->SetActorLocation(Q + FVector(0, 0, H->GetCapsuleComponent()->GetScaledCapsuleHalfHeight() + 2)); B.Tache = FMobaHabitant::FTache(); B.Ouvert = 0; B.Canal = 0; if (FMobaPour Pr(H); true) { Jeu()->FocusPlayerCamera(); } Moba::Sound(this, TEXT("Te_portail"), Q, 0.6f); AMobaFx::Column(this, Q, 60, 420, FLinearColor(0.45f, 0.65f, 1), 0.6f); if (Jeu()->VisionT > 0) { Jeu()->VisionT = 0; }
}
/** Un autre champion prend la place : le niveau reste, les points de sort se redonnent. */
void AMobaTerres::Devient(FMobaHabitant& B, int32 Hero)
{
	AMobaGameMode* G = Jeu(); AMobaHero* H = B.H.Get(); const int32 K = G->Heroes.IndexOfByKey(H); if (K < 0) { return; } const int32 Ni = H->Level; const float XP = H->XP, Or = H->Gold, F = H->HP / FMath::Max(1.f, H->Stats.HP); const TArray<int32> It = H->Items; const FVector Lit = H->Home; const int32 Mo = H->Kills, De2 = H->Deaths; Descend(H, false); Montures.Remove(H);
	AMobaFx::Column(this, H->GetActorLocation(), 90, 520, FLinearColor(0.75f, 0.45f, 1), 0.9f); AMobaHero* N = G->Change(K, Hero); if (!N) { return; } B.H = N; B.Hero = Hero; B.Ouvert = 0; B.Tache = FMobaHabitant::FTache(); ++B.Version;
	N->Level = Ni; N->XP = XP; N->Gold = Or; N->Home = Lit; N->Kills = Mo; N->Deaths = De2; int32 Pris = 0; for (int32 R : N->Rank) { Pris += R; } N->SkillPoints = FMath::Max(0, Ni - Pris); N->Items = It; N->RecomputeStats(); N->HP = N->Stats.HP * F; N->Mana = N->Stats.Mana; Moba::Sound(this, TEXT("J_retour"), N->GetActorLocation(), 0.7f);
}
void AMobaTerres::Entre(FMobaHabitant& B, int32 I) { const FMobaLieu& L = M->G->Lieux[I]; if (L.But == FIntPoint(0, 0) && L.Grotte < 0) { return; } Teleporte(B, FMobaMonde::Milieu(L.But)); }

void AMobaTerres::Travaille(FMobaHabitant& B, float Dt)
{
	AMobaHero* H = B.H.Get(); FMobaHabitant::FTache& Ta = B.Tache; if (!Ta.Sorte) { return; } const FVector Ici = H->GetActorLocation();
	if (H->bDead || H->Fige()) { Ta = FMobaHabitant::FTache(); return; } if (H->Order != EMobaOrder::Idle && !(H->Order == EMobaOrder::Move && Ta.bVa && H->OrderLoc.Equals(Ta.Loc, 2))) { Ta = FMobaHabitant::FTache(); return; }      // un autre ordre est passe
	if (Ta.Sorte == 100) { if ((B.PecheT -= Dt) > 0) { return; } const bool bPrise = FMath::FRand() < 0.85f; FVector P = FMobaMonde::Milieu(Ta.T); P.Z = 10; MobaFlux::Impact(this, 40, P, FVector(0, 0, 1), FLinearColor(0.2f, 0.5f, 0.8f), 0.6f); if (bPrise) { const float R = FMath::FRand(); const int32 O = R < 0.84f ? poisson_ : (R < 0.90f ? corde_ : (R < 0.95f ? resine_ : (R < 0.985f ? gemme_ : perle_))); if (Donne(B, O, 1)) { Jette(H->Ground(), { Pile(O, 1) }); } H->GainXP(8); } H->PlayAttackAnim(0.5f); B.PecheT = FMath::FRandRange(3.5f, 9.f); return; }
	// Le rectangle de cases vise, et la distance ou l'on peut agir
	FIntPoint A = Ta.T, Fin = Ta.T + FIntPoint(1, 1); float Portee = 115; const FMobaPiece* Pi = nullptr;
	if (Ta.Sorte == EVise::Piece) { Pi = M->Pieces.Find(Ta.Id); if (!Pi) { Ta = FMobaHabitant::FTache(); return; } A = Pi->T; Fin = Pi->T + Pi->Taille(); Portee = 130; } else if (Ta.Sorte == EVise::Lieu) { if (!M->G->Lieux.IsValidIndex(Ta.Id)) { Ta = FMobaHabitant::FTache(); return; } const FMobaLieu& L = M->G->Lieux[Ta.Id]; A = L.Sorte == ELieu::Depart ? FMobaMonde::Case(Marchand()) : L.T; Fin = A + FIntPoint(1, 1); Portee = L.Sorte == ELieu::Depart || L.Sorte == ELieu::Sanctuaire ? 280 : L.Sorte == ELieu::Entree || L.Sorte == ELieu::Filandiere ? 330 : 170; } else if (Ta.Sorte == EVise::Sac) { const int32 I = Ta.Id; const FMobaSac* X = Sacs.FindByPredicate([I](const FMobaSac& Y) { return Y.Id == I; }); if (!X) { Ta = FMobaHabitant::FTache(); return; } A = FMobaMonde::Case(X->P); Fin = A + FIntPoint(1, 1); } else if (Ta.Sorte == EVise::Noeud && Ta.Id == EGise::arbre_vieux_) { Portee = 150; } else if (Ta.Sorte == EVise::Bete) { const AMobaSauvage* U = nullptr; for (const AMobaSauvage* X : Sauvages) { if (IsValid(X) && X->BeteId == Ta.Id) { U = X; } } if (!U || U->bDead) { Ta = FMobaHabitant::FTache(); return; } A = FMobaMonde::Case(U->GetActorLocation()); Fin = A + FIntPoint(1, 1); Portee = 150 + U->Radius(); }
	if (Distance(Ici, A, Fin) > Portee)
	{
		if (Ta.bVa && H->Order == EMobaOrder::Move) { if (Ta.Sorte != EVise::Bete) { return; } } else if (Ta.bVa && Ta.Sorte != EVise::Bete) { Ta = FMobaHabitant::FTache(); return; }      // arrive aussi pres que possible : ce n'est pas assez
		FVector Q; if (!Abord(Ici, A, Fin, Q)) { Ta = FMobaHabitant::FTache(); return; } Q.Z = M->Sol(Q); if (Ta.bVa && FVector::Dist2D(Q, Ta.Loc) < 60 && H->Order == EMobaOrder::Move) { return; } Ta.Loc = Q; Ta.bVa = true; const FMobaHabitant::FTache Garde2 = Ta; H->OrderMove(Q); Ta = Garde2; return;
	}
	if (H->Order == EMobaOrder::Move) { H->OrderStop(); } const FVector But = FVector((A.X + Fin.X) * 50.0, (A.Y + Fin.Y) * 50.0, M->Sol((A.X + Fin.X) * 50.0, (A.Y + Fin.Y) * 50.0)); H->FaceTo(But, Dt, 14); Ta.CoupT -= Dt; const float Vite = 1.f / ((B.Port[4].O == tal_mineur_ ? 1.3f : 1.f) * (B.RepasT > 0 && (B.Repas == tarte_ || B.Repas == festin_) ? 1.25f : 1.f));
	switch (Ta.Sorte)
	{
	case EVise::Noeud:
	{
		const FMobaNoeud* N = M->Noeud(Ta.T); if (!N) { Ta = FMobaHabitant::FTache(); return; } if (Ta.CoupT > 0) { return; } const int32 Ge = N->G; const FMobaTerreGisement& G = GTerreGisements[Ge]; if (Protege(Ta.T, B.Id)) { Dit(H, TEXT("Cette terre est à quelqu’un d’autre")); Ta = FMobaHabitant::FTache(); return; }
		int32 Pal = 0; const float V = G.Outil ? Outil(B, G.Outil, Pal) : 100.f; if (Pal < G.Palier) { Dit(H, FString::Printf(TEXT("Il faut une %s de %s"), KOutil[G.Outil], KPalier[G.Palier])); Ta = FMobaHabitant::FTache(); return; }
		static const FLinearColor Cb(0.42f, 0.28f, 0.16f), Cp(0.42f, 0.42f, 0.46f), Cv(0.20f, 0.36f, 0.14f); Coup(B, But, G.Outil == 1 ? Cb : (G.Outil == 2 ? Cp : Cv), G.Outil == 1 ? TEXT("Te_bois") : (G.Outil == 2 ? (G.Palier > 1 ? TEXT("Te_minerai") : TEXT("Te_pierre")) : TEXT("Te_plante"))); Ta.CoupT = (G.PV <= 1 ? 0.30f : 0.55f) * Vite; TPair<float, double>& E = Entames.FindOrAdd(Ta.T); if (E.Value < M->Heure) { E.Key = 0; } E.Value = M->Heure + 40; E.Key += V * (B.Port[0].O == arme_colosse_ && G.Outil == 2 ? 2 : 1); if (E.Key < G.PV) { return; }
		Entames.Remove(Ta.T); const FIntPoint Tn = Ta.T; if (Ge == EGise::arbre_ || Ge == EGise::arbre_vieux_) { Moba::Sound(this, TEXT("Te_arbre"), But, 0.6f); } if (Paysage) { Paysage->Tombe(Tn, H->GetActorLocation()); } M->Cueille(Tn, M->Heure + G.Repousse); Butin(B, G.Butin, But); H->GainXP(G.XP); Ta = FMobaHabitant::FTache();
		// Le meme travail continue sur ce qui est tout pres
		FIntPoint Suite(0, 0); double Bd = G.PV <= 1 ? 520 : 460; for (int32 b = -5; b <= 5; ++b) { for (int32 a = -5; a <= 5; ++a) { const FIntPoint Q = Tn + FIntPoint(a, b); const FMobaNoeud* S = M->Noeud(Q); if (!S || S->G != Ge) { continue; } const double D = FVector::Dist2D(FMobaMonde::Milieu(Q), Ici); FVector X; if (D < Bd && Abord(Ici, Q, Q + FIntPoint(1, 1), X)) { Bd = D; Suite = Q; } } } if (Suite != FIntPoint(0, 0)) { Ta.Sorte = EVise::Noeud; Ta.T = Suite; Ta.Id = Ge; Ta.CoupT = 0.15f; } return;
	}
	case EVise::Roche:
	{
		if (M->Tuile(Ta.T) != ETui::Roche) { Ta = FMobaHabitant::FTache(); return; } if (Ta.CoupT > 0) { return; } int32 Pal = 0; const float V = Outil(B, 2, Pal); if (Pal < 1) { Dit(H, TEXT("Il faut une pioche")); Ta = FMobaHabitant::FTache(); return; } if (Protege(Ta.T, B.Id)) { Dit(H, TEXT("Cette terre est à quelqu’un d’autre")); Ta = FMobaHabitant::FTache(); return; }
		if (M->G->LieuxPres(FMobaMonde::De(Ta.T)).ContainsByPredicate([&](int32 I) { const FMobaLieu& L = M->G->Lieux[I]; return L.Sorte >= ELieu::Colosse && FVector2D::Distance(L.P(), FVector2D(But)) < L.R + 300; })) { Dit(H, TEXT("Cette roche ne bouge pas")); Ta = FMobaHabitant::FTache(); return; }
		Coup(B, But, FLinearColor(0.42f, 0.42f, 0.46f), TEXT("Te_pierre")); Ta.CoupT = 0.55f * Vite; TPair<float, double>& E = Entames.FindOrAdd(Ta.T); if (E.Value < M->Heure) { E.Key = 0; } E.Value = M->Heure + 40; E.Key += V * (B.Port[0].O == arme_colosse_ ? 2 : 1); if (E.Key < 95) { return; }
		Entames.Remove(Ta.T); const bool bG = FMobaGraine::SousTerre(Ta.T); const int32 Et = FMobaGraine::EtageDe(Ta.T); TArray<FMobaTerreButin> L = { { pierre_, 1, 3, 1.f }, { silex_, 1, 1, 0.14f }, { charbon_, 1, 1, bG ? 0.10f : 0.05f } }; if (bG && Pal >= 2) { L.Add({ m_fer_, 1, 1, 0.05f }); } if (Et >= 2 && Pal >= 3) { L.Add({ m_lune_, 1, 1, 0.05f }); L.Add({ gemme_, 1, 1, 0.02f }); } if (Et >= 3 && Pal >= 4) { L.Add({ m_etoile_, 1, 1, 0.05f }); } const FIntPoint Tn = Ta.T; M->Mine(Tn, ETui::Sol); Moba::Sound(this, TEXT("Te_casse"), But, 0.5f); MobaFlux::Pas(this, But, 1.8f); Butin(B, L, But); H->GainXP(2); Ta = FMobaHabitant::FTache(); return;
	}
	case EVise::Culture:
	{
		// Toute la planche mure a portee de main vient d'un geste
		if (Ta.CoupT > 0) { return; } if (Protege(Ta.T, B.Id)) { Dit(H, TEXT("Cette terre est à quelqu’un d’autre")); Ta = FMobaHabitant::FTache(); return; } int32 N = 0; for (int32 b = -1; b <= 1; ++b) { for (int32 a = -1; a <= 1; ++a) { const FIntPoint Q = Ta.T + FIntPoint(a, b); FMobaSillon* S = M->Sillons.Find(Q); if (!S || S->Culture < 0 || S->Pousse < 3 || Protege(Q, B.Id)) { continue; } const FMobaTerreCulture& C = GTerreCultures[S->Culture]; Butin(B, C.Butin, But); S->Culture = -1; S->Pousse = 0; M->Touche(Q, false); ++N; } } if (N) { H->PlayAttackAnim(0.5f); H->GainXP(3 * N); Moba::Sound(this, TEXT("Te_recolte"), But, 0.5f); }
		FIntPoint Suite(0, 0); double Bd = 420; for (int32 b = -4; b <= 4; ++b) { for (int32 a = -4; a <= 4; ++a) { const FIntPoint Q = Ta.T + FIntPoint(a, b); const FMobaSillon* S = M->Sillons.Find(Q); if (!S || S->Culture < 0 || S->Pousse < 3 || Protege(Q, B.Id)) { continue; } const double D = FVector::Dist2D(FMobaMonde::Milieu(Q), Ici); if (D < Bd) { Bd = D; Suite = Q; } } } Ta = FMobaHabitant::FTache(); if (Suite != FIntPoint(0, 0)) { Ta.Sorte = EVise::Culture; Ta.T = Suite; Ta.CoupT = 0.35f; } return;
	}
	case EVise::Sac: { const int32 I = Ta.Id; Ta = FMobaHabitant::FTache(); FMobaSac* S = Sacs.FindByPredicate([I](const FMobaSac& X) { return X.Id == I; }); if (!S) { return; } TArray<FMobaPile> Re; for (const FMobaPile& X : S->C) { if (const int32 N = Donne(B, X.O, X.N); N > 0) { Re.Add(Pile(X.O, N)); } } S->C = Re; if (!Re.Num()) { S->Fin = 0; } else { Dit(H, TEXT("Le sac est plein")); } return; }
	case EVise::Bete: { const int32 I = Ta.Id; Ta = FMobaHabitant::FTache(); for (AMobaSauvage* X : Sauvages) { if (IsValid(X) && X->BeteId == I) { Soigne(B, X); break; } } return; }
	case EVise::Lieu:
	{
		const int32 I = Ta.Id; Ta = FMobaHabitant::FTache(); const FMobaLieu& L = M->G->Lieux[I]; if (L.Sorte == ELieu::Depart) { B.Ouvert = -1; ++B.Version; return; } if (L.Sorte == ELieu::Sanctuaire) { if (Vides.Contains(I)) { return; } Vides.Add(I, M->Heure + DureeJour); H->Heal(H->Stats.HP); H->Mana = H->Stats.Mana; B.Faim = FMath::Max(B.Faim, 80.f); B.GardeT = FMath::Max(B.GardeT, 120.f); B.ForceT = FMath::Max(B.ForceT, 120.f); H->RecomputeStats(); AMobaFx::Column(this, H->GetActorLocation(), 70, 460, FLinearColor(0.45f, 0.95f, 1), 0.8f); Moba::Sound(this, TEXT("J_autel"), Ici, 0.7f, 0.8f); Dit(H, TEXT("Le sanctuaire veille sur vous")); return; } if (L.Sorte == ELieu::Entree || L.Sorte == ELieu::Sortie || L.Sorte == ELieu::Descente || L.Sorte == ELieu::Filandiere) { Entre(B, I); return; }
		if ((L.Sorte == ELieu::Coffre || L.Sorte == ELieu::Ruine) && !Vides.Contains(I)) { Vides.Add(I, M->Heure + DureeJour * 6); const float Da = FMath::Max(L.Dan, L.Prof * 0.22f); TArray<FMobaTerreButin> T = { { baies_, 2, 6, 0.4f }, { pain_, 1, 2, 0.35f }, { torche_, 3, 8, 0.5f }, { corde_, 1, 3, 0.4f }, { g_ble_, 2, 5, 0.3f }, { g_courge_, 1, 3, 0.25f }, { g_lin_, 1, 3, 0.25f }, { charbon_, 3, 8, 0.4f }, { m_cuivre_, 2, 5, 0.5f }, { p_vie_, 1, 2, 0.3f }, { m_fer_, 2, 5, Da * 1.2f }, { gemme_, 1, 2, Da * 0.6f }, { m_lune_, 1, 4, FMath::Max(0.f, Da - 0.35f) }, { m_etoile_, 1, 3, FMath::Max(0.f, Da - 0.6f) }, { carte_, 1, 1, 0.12f }, { p_force_, 1, 1, Da * 0.4f }, { essence_, 1, 3, Da * 0.6f } }; Butin(B, T, But); H->GainGold(20 + 120 * Da, true); H->GainXP(20 + 60 * Da); Moba::Sound(this, TEXT("Te_tresor"), But, 0.6f); AMobaFx::Column(this, But, 60, 380, FLinearColor(1, 0.8f, 0.35f), 0.7f); } return;
	}
	case EVise::Piece:
	{
		const int32 I = Ta.Id; Ta = FMobaHabitant::FTache(); FMobaPiece* P = M->Pieces.Find(I); if (!P) { return; } const FMobaTerrePose& D = P->Def();
			if (P->Cases.Num() && Protege(P->T, B.Id)) { Dit(H, TEXT("Ce n’est pas à vous")); return; }      // coffres, nids, postes et mangeoires d'une terre gardee
		if (D.Genre == EPose::Lit) { FVector Q; if (Abord(Ici, P->T, P->T + P->Taille(), Q)) { Q.Z = M->Sol(Q); B.LitP = Q; if (B.Lit != I) { B.Lit = I; Dit(H, TEXT("Vous reviendrez ici")); } } H->Home = B.LitP; ++B.Version; if (FaitNuit() || Jour() > 0.74f) { B.bDort = true; } else { Dit(H, TEXT("On ne dort que la nuit")); } return; }
		if (D.Genre == EPose::Nid) { FMobaPile& X = P->Cases.Num() ? P->Cases[0] : P->Cases.AddDefaulted_GetRef(); if (X.Vide()) { Dit(H, TEXT("Le nid est vide")); return; } const int32 Re = Donne(B, X.O, X.N); if (Re > 0) { X.N = (int16)Re; } else { X = FMobaPile(); } M->Touche(P->T, false); return; }
		if (D.Genre == EPose::Poste) { for (FMobaPile& X : P->Cases) { if (!X.Vide()) { const int32 Re = Donne(B, X.O, X.N); if (Re > 0) { X.N = (int16)Re; } else { X = FMobaPile(); } } } }
		B.Ouvert = I; ++B.Version; return;
	}
	default: Ta = FMobaHabitant::FTache(); return;
	}
}

// =====================================================================================
//  Vivre
// =====================================================================================
void AMobaTerres::Explore(FMobaHabitant& B)
{
	const FVector P = B.H->GetActorLocation(); if (FMobaGraine::SousTerre(FMobaMonde::Case(P))) { return; } const int32 X = FMath::FloorToInt32(P.X / 1600) + FMobaHabitant::CoteVu / 2, Y = FMath::FloorToInt32(P.Y / 1600) + FMobaHabitant::CoteVu / 2;
	for (int32 b = -2; b <= 2; ++b) { for (int32 a = -2; a <= 2; ++a) { const int32 x = X + a, y = Y + b; if (a * a + b * b > 5 || x < 0 || y < 0 || x >= FMobaHabitant::CoteVu || y >= FMobaHabitant::CoteVu) { continue; } B.Vu[(y * FMobaHabitant::CoteVu + x) >> 3] |= 1 << (x & 7); } }
}

void AMobaTerres::Vit(FMobaHabitant& B, float Dt)
{
	AMobaHero* H = B.H.Get(); if (!H) { return; } B.Temps += Dt; B.Or = H->Gold; B.Niveau = H->Level; B.XP = H->XP; B.Points = H->SkillPoints; for (int32 i = 0; i < 4; ++i) { B.Rang[i] = H->Rank[i]; }
	bool bStats = false; auto Use = [&](float& T) { if (T > 0) { T -= Dt; if (T <= 0) { T = 0; bStats = true; } } }; Use(B.RepasT); Use(B.NuitT); Use(B.ForceT); Use(B.GardeT); Use(B.VentT);
	if (H->bDead) { return; } B.PV = H->HP; B.Mana = H->Mana; B.P = H->GetActorLocation(); const float Avant = B.Faim; const bool bCombat = GetWorld()->GetTimeSeconds() - H->LastCombatTime < 6;
	B.Faim = FMath::Max(0.f, B.Faim - Dt * 100.f / 1320.f * (B.Port[4].O == tal_ventre_ ? 0.5f : 1.f) * (bCombat ? 1.5f : 1.f) * (B.bDort ? 0.4f : 1.f)); if ((Avant > 25 && B.Faim <= 25) || (Avant > 0 && B.Faim <= 0)) { Dit(H, B.Faim <= 0 ? TEXT("Vous mourez de faim") : TEXT("Vous avez faim")); bStats = true; }
	if (B.Faim <= 0) { H->HP = FMath::Max(H->Stats.HP * 0.05f, H->HP - H->Stats.HP * 0.012f * Dt); } if (B.Port[4].O == tal_racine_ && !bCombat) { H->HP = FMath::Min(H->Stats.HP, H->HP + H->Stats.HP * 0.01f * Dt); } if (bStats) { H->RecomputeStats(); }
	Travaille(B, Dt); if (B.Ouvert > 0) { const FMobaPiece* P = M->Pieces.Find(B.Ouvert); if (!P || Distance(B.P, P->T, P->T + P->Taille()) > 420) { B.Ouvert = 0; } } if (B.Ouvert < 0 && !PresMarchand(H)) { B.Ouvert = 0; }
	if (B.Canal) { if (H->IsMovingNow() || H->Order != EMobaOrder::Idle || H->Fige()) { B.Canal = 0; } else if ((B.CanalT -= Dt) <= 0) { Teleporte(B, B.CanalP); } } if (B.bDort && (H->Order != EMobaOrder::Idle || bCombat || !(FaitNuit() || Jour() > 0.74f))) { B.bDort = false; }
	// Les sacs se ramassent en passant dessus
	for (FMobaSac& S : Sacs) { if (S.Fin <= M->Heure || FVector::DistSquared2D(S.P, B.P) > 110 * 110) { continue; } bool bPris = false; TArray<FMobaPile> Re; for (const FMobaPile& X : S.C) { const int32 N = Donne(B, X.O, X.N); bPris |= N < X.N; if (N > 0) { Re.Add(Pile(X.O, N)); } } S.C = Re; if (!Re.Num()) { S.Fin = 0; } if (bPris) { Moba::Sound(this, TEXT("Te_ramasse"), S.P, 0.4f); } }
	Explore(B);
}

void AMobaTerres::Mort(AMobaUnit* V, AMobaHero* KH)
{
	AMobaGameMode* G = Jeu(); if (AMobaHero* H = Cast<AMobaHero>(V))
	{
		++H->Deaths; H->RespawnT = FMath::Min(20.f, 5.f + H->Level * 0.6f); FMobaHabitant* B = De(H); if (!B) { return; } ++B->Morts; B->PV = -1; B->P = B->LitP.IsZero() ? Naissance() : B->LitP; B->Ouvert = 0; B->Canal = 0; B->bDort = false; B->RepasT = B->NuitT = B->ForceT = B->GardeT = B->VentT = 0;
		if (!bGarde) { TArray<FMobaPile> L; for (FMobaPile& P : B->Sac) { if (!P.Vide()) { L.Add(P); P = FMobaPile(); } } Jette(H->Ground(), L, B->Id, B->Nom.IsEmpty() ? H->DisplayName : B->Nom, true); ++B->Version; } if (KH && KH != H) { ++KH->Kills; }
		G->PourChacun([&](AMobaHero* Moi, EMobaTeam) { G->Announce(H == Moi ? (bGarde ? FString(TEXT("Vous êtes à terre")) : FString(TEXT("Vous êtes à terre. Votre sac est resté là-bas"))) : FString::Printf(TEXT("%s est à terre"), H->Personne.IsEmpty() ? *H->DisplayName : *H->Personne), FLinearColor(1, 0.3f, 0.25f), H == Moi); }); return;
	}
	if (AMobaSauvage* U = Cast<AMobaSauvage>(V)) { BeteMorte(U, KH); }
}

void AMobaTerres::Blesse(AMobaUnit* V, AMobaUnit* S, bool bAttaque)
{
	if (AMobaHero* H = Cast<AMobaHero>(V)) { if (S && S != V) { Descend(H, true); if (FMobaHabitant* B = De(H)) { B->Canal = 0; B->bDort = false; } } } if (AMobaHero* H = Cast<AMobaHero>(S)) { if (V != S) { Descend(H, false); if (bAttaque) { Touche(H, V); } } }
}
void AMobaTerres::Harnache(AMobaHero* H, bool bMonte) { if (!Assis) { Assis = UMobaBeteAnim::Cavalier(); } AMobaSurvie::Selle(H, bMonte, Montures, Assis); }
void AMobaTerres::EnSelle(AMobaHero* H) { if (!H || H->bDead || H->bMonte) { return; } H->bMonte = true; Harnache(H, true); MobaFlux::Pas(this, H->Ground(), 2); Moba::Sound(this, TEXT("Te_monte"), H->GetActorLocation(), 0.4f); }
void AMobaTerres::Descend(AMobaHero* H, bool bChoc) { if (!H || !H->bMonte) { return; } H->bMonte = false; Harnache(H, false); MobaFlux::Pas(this, H->Ground(), 1.6f); if (bChoc) { H->Ralentit(0.3f, 1.f); } }
void AMobaTerres::AvanceMiroir(float Dt)
{
	M->Maintenant = GetWorld()->GetTimeSeconds(); M->Heure += Dt; for (FAvis& A : Avis) { A.Age += Dt; } Avis.RemoveAll([](const FAvis& A) { return A.Age > 4.5f; }); if (Habitants.Num()) { Habitants[0]->H = Jeu()->PlayerHero; } if ((PorteT -= Dt) <= 0) { PorteT = 0.1f; Portes(); } Image(Dt); if (FMobaHabitant* B = Moi()) { if (B->H.IsValid() && !B->H->bDead && B->Vu.Num()) { Explore(*B); } } static double Menage = 0; if (M->Maintenant - Menage > 5 || M->Maintenant < Menage) { Menage = M->Maintenant; M->Oublie(M->Maintenant); M->SaleReseau.Reset(); Sauvages.RemoveAll([](const AMobaSauvage* U) { return !IsValid(U); }); }
}

void AMobaTerres::Avance(float Dt)
{
	if (Moba::Serveur()) { if (!Quelquun()) { if (!bVideDit) { bVideDit = true; SauveT = -1; Sauve(); UE_LOG(LogMoba, Display, TEXT("TERRES : personne, le monde attend")); } else if (SauveRatee()) { SauveT = 30; } else if (SauveT >= 0 && (SauveT += Dt) > 60) { SauveT = -1; Sauve(); } return; } bVideDit = false; Repand(Dt); }
	Essaie(Dt); Visite(Dt); M->Maintenant = GetWorld()->GetTimeSeconds(); M->Heure += Dt; for (FAvis& A : Avis) { A.Age += Dt; } Avis.RemoveAll([](const FAvis& A) { return A.Age > 4.5f; });
	for (const auto& B : Habitants) { if (B->VeutHero >= 0 && Jeu()->CorpsPret(B->VeutHero)) { const int32 A = B->VeutHero; B->VeutHero = -1; if (B->H.IsValid() && !B->H->bDead) { Devient(*B, A); } } if (B->H.IsValid()) { Vit(*B, Dt); } } Sacs.RemoveAll([this](const FMobaSac& S) { return S.Fin <= M->Heure; }); Machines(Dt); Cultures(Dt); Nature(Dt); Elevage(Dt); Repos(Dt); Image(Dt);
	static double Menage = 0; if (M->Maintenant - Menage > 5 || M->Maintenant < Menage) { Menage = M->Maintenant; for (const auto& X : TArray<FIntPoint>([this]() { TArray<FIntPoint> L; M->Troncons.GetKeys(L); return L; }())) { M->Repousse(X); } M->Oublie(M->Maintenant); for (auto It = Vides.CreateIterator(); It; ++It) { if (It->Value < M->Heure) { It.RemoveCurrent(); } } for (auto It = Entames.CreateIterator(); It; ++It) { if (It->Value.Value < M->Heure) { It.RemoveCurrent(); } } }
	if ((SauveT += Dt) > 60) { SauveT = 0; Sauve(); } if (SauveRatee()) { SauveT = 30; Jeu()->PourChacun([&](AMobaHero*, EMobaTeam) { Jeu()->Announce(TEXT("Le monde n’a pas pu être sauvé : vérifiez la place sur le disque"), FLinearColor(1, 0.35f, 0.25f)); }); }
}

/** Dormir : quand tout le monde est couche, la nuit passe. */
void AMobaTerres::Repos(float Dt)
{
	int32 N = 0, D = 0; for (const auto& B : Habitants) { if (B->H.IsValid() && !B->H->bDead) { ++N; D += B->bDort; } } if (!N || D < N) { ReposT = 0; } else if ((ReposT += Dt) > 2.5f) { ReposT = 0; const double J = Jour(), Saut = (J > 0.5 ? 1.25 - J : 0.25 - J) * DureeJour; M->Heure += Saut; for (FMobaSac& S : Sacs) { S.Fin += Saut; }      // ce qui est au sol n'a pas vieilli d'une nuit
		 for (const auto& B : Habitants) { if (B->bDort) { B->bDort = false; if (AMobaHero* H = B->H.Get()) { H->Heal(H->Stats.HP * 0.5f, false); } } } Jeu()->PourChacun([&](AMobaHero*, EMobaTeam) { Jeu()->Announce(TEXT("Le jour se lève"), FLinearColor(1, 0.85f, 0.5f)); }); }
	const bool bNuit = FaitNuit(); if (bNuit != bNuitDite) { bNuitDite = bNuit; if (bNuit && M->Heure > 5) { const bool bDec = NuitDecousue(); Jeu()->PourChacun([&](AMobaHero*, EMobaTeam) { Jeu()->Announce(bDec ? TEXT("Nuit décousue : ils marchent sur les foyers") : TEXT("La nuit tombe"), bDec ? FLinearColor(0.8f, 0.45f, 1) : FLinearColor(0.55f, 0.65f, 1)); }); } }
}

// =====================================================================================
//  Portes, postes, tours et pieges
// =====================================================================================
/** Une porte s'ouvre devant quelqu'un et se referme derriere lui. Chacun le voit pour soi : rien ne voyage. */
void AMobaTerres::Portes()
{
	TSet<int32> L; for (const AMobaHero* H : Jeu()->Heroes) { if (!H || H->bDead || (Moba::Miroir() && H != Jeu()->PlayerHero && !H->Suivi.bLa)) { continue; } const FVector P = H->GetActorLocation(); const FIntPoint C = FMobaMonde::De(FMobaMonde::Case(P)); for (int32 b = -1; b <= 1; ++b) { for (int32 a = -1; a <= 1; ++a) { const FMobaMarques* Q = M->Marques.Find(C + FIntPoint(a, b)); if (!Q) { continue; } for (int32 I : Q->Pieces) { const FMobaPiece* X = M->Pieces.Find(I); if (X && X->Def().Genre == EPose::Porte && FVector2D::DistSquared(FVector2D(P), X->Centre()) < 170 * 170) { L.Add(I); } } } } }
	for (int32 I : L) { if (FMobaPiece* X = M->Pieces.Find(I); X && !X->bOuvert) { X->bOuvert = true; MobaSon::Ici(this, TEXT("Te_porte"), FVector(X->Centre(), 0), 0.4f); M->Touche(X->T, false, false); } } for (int32 I : Ouvertes) { if (FMobaPiece* X = L.Contains(I) ? nullptr : M->Pieces.Find(I)) { X->bOuvert = false; M->Touche(X->T, false, false); } } Ouvertes = MoveTemp(L);
}
void AMobaTerres::Machines(float Dt)
{
	if ((MachT += Dt) < 0.1f) { return; } const float D = MachT; MachT = 0; AMobaGameMode* G = Jeu(); Portes();
	if (ActivesDe != M->Pieces.Num() * 4096 + M->ProchainePiece % 4096) { ActivesDe = M->Pieces.Num() * 4096 + M->ProchainePiece % 4096; Actives.Reset(); for (const auto& X : M->Pieces) { const int32 Ge = X.Value.Def().Genre; if (Ge == EPose::Porte || Ge == EPose::Poste || Ge == EPose::Tour || Ge == EPose::Piege) { Actives.Add(X.Key); } } }
	for (int32 I : TArray<int32>(Actives))
	{
		FMobaPiece* P = M->Pieces.Find(I); if (!P) { continue; } const FMobaTerrePose& Q = P->Def(); const FVector2D C = P->Centre();
		if (Q.Genre == EPose::Porte) { continue; }
		else if (Q.Genre == EPose::Poste)
		{
			if (!P->File.Num()) { continue; } FMobaPiece::FOuvrage& O = P->File[0]; if ((O.Reste -= D) > 0) { continue; } const FMobaTerreRecette& R = GTerreRecettes[O.Recette]; int32 N = R.N, Place = 0; const int32 Mx = GTerreObjets[R.Objet].Pile; for (const FMobaPile& X : P->Cases) { Place += X.Vide() ? Mx : (X.O == R.Objet ? FMath::Max(0, Mx - X.N) : 0); } if (Place < R.N) { O.Reste = 1; continue; }      // il attend d'avoir la place de tout poser
			for (int32 T = 0; T < 2; ++T) { for (FMobaPile& X : P->Cases) { if (N > 0 && (T ? X.Vide() : (X.O == R.Objet && X.N < Mx))) { if (X.Vide()) { X = Pile(R.Objet, 0); } const int32 K = FMath::Min(N, Mx - X.N); X.N += (int16)K; N -= K; } } }
			O.Reste = R.T; if (--O.N <= 0) { P->File.RemoveAt(0); }
		}
		else if (Q.Genre == EPose::Tour)
		{
			if ((P->Tir -= D) > 0) { continue; } P->Tir = 0.3f; const FVector A(C, M->Sol(C.X, C.Y) + (Q.Poste, Q.Deg > 100 ? 470 : (Q.Deg > 50 ? 420 : 380))); AMobaSauvage* Mieux = nullptr; double Bd = Q.Portee; for (AMobaSauvage* U : Sauvages) { if (!IsValid(U) || U->bDead || U->Paisible()) { continue; } const double X = FVector::Dist2D(U->GetActorLocation(), A) - U->Radius(); if (X < Bd && M->Vue(A, U->GetActorLocation())) { Bd = X; Mieux = U; } } if (!Mieux) { continue; }
			P->Tir = 1.05f; const FVector T = Mieux->GetActorLocation() + FVector(0, 0, 20); const FLinearColor Co = Q.Deg > 100 ? FLinearColor(0.75f, 0.85f, 1) : FLinearColor(1, 0.75f, 0.4f); FMobaHit H; H.Damage = Q.Deg; if (AMobaProjectile* Pr = GetWorld()->SpawnActor<AMobaProjectile>(A, (T - A).Rotation())) { Pr->bAuto = false; Pr->InitHoming(nullptr, Mieux, H, 1500, Q.Deg > 100 ? TEXT("SM_Bolt") : TEXT("SM_P_Carreau"), Co, 1.1f, 0); } Moba::Sound(this, TEXT("Te_baliste"), A, 0.4f);
		}
		else if (Q.Genre == EPose::Piege) { if ((P->Tir -= D) > 0) { continue; } P->Tir = 0.6f; for (AMobaSauvage* U : Sauvages) { if (IsValid(U) && !U->bDead && !U->Paisible() && FVector2D::DistSquared(FVector2D(U->GetActorLocation()), C) < FMath::Square(58 + U->Radius() * 0.5)) { FMobaHit H; H.Damage = 14 + U->Stats.HP * 0.02f; H.SlowPct = 0.35f; H.SlowDur = 0.8f; U->TakeHit(nullptr, H); P->PV -= 2; } } if (P->PV <= 0) { Detruit(I, false, nullptr); } }
	}
}

void AMobaTerres::Cultures(float Dt)
{
	if ((CultT += Dt) < 1) { return; } const float D = CultT; CultT = 0; if (!M->Sillons.Num()) { return; } TArray<FVector2D> Puits; for (const auto& X : M->Pieces) { if (X.Value.Def().Genre == EPose::Puits) { Puits.Add(X.Value.Centre()); } } TArray<FIntPoint> Seche;
	for (auto& X : M->Sillons)
	{
		FMobaSillon& S = X.Value; const bool bAvant = S.Eau > 0; const int32 E0 = (int32)S.Pousse; S.Eau = FMath::Max(0.f, S.Eau - D / 420.f); const FVector2D P(X.Key.X * 100.0 + 50, X.Key.Y * 100.0 + 50); if (S.Eau < 0.3f) { bool b = false; for (const FVector2D& Q : Puits) { if (FVector2D::DistSquared(P, Q) < 850.0 * 850.0) { b = true; break; } } for (int32 k = 0; k < 16 && !b; ++k) { const float A = k * 0.3927f; const FIntPoint T = X.Key + FIntPoint(FMath::RoundToInt(FMath::Cos(A) * (k & 1 ? 4 : 2)), FMath::RoundToInt(FMath::Sin(A) * (k & 1 ? 4 : 2))); if (const FMobaTroncon* Tr = M->Charge(FMobaMonde::De(T))) { const uint8 V = Tr->T[FMobaMonde::Dans(T)]; b = V == ETui::Eau || V == ETui::Profond; } } if (b) { S.Eau = 1; } }
		if (S.Culture >= 0 && S.Pousse < 3) { S.Pousse = FMath::Min(3.f, S.Pousse + D / GTerreCultures[S.Culture].Etat * (S.Eau > 0 ? 1.f : 0.3f)); } if ((S.Eau > 0) != bAvant || (int32)S.Pousse != E0) { Seche.Add(X.Key); }
	}
	for (const FIntPoint& T : Seche) { M->Touche(T, false); }
}

// =====================================================================================
//  Le marchand du depart : son etal change chaque jour
// =====================================================================================
FVector AMobaTerres::Marchand() const { for (const FMobaLieu& L : M->G->Lieux) { if (L.Sorte == ELieu::Depart) { return FVector(L.P() + FVector2D(520, -380), M->Sol(L.P().X + 520, L.P().Y - 380)); } } return FVector(0, 0, -9000); }
bool AMobaTerres::PresMarchand(const AMobaHero* H) const { return H && !H->bDead && FVector::Dist2D(H->GetActorLocation(), Marchand()) < 420; }
TArray<AMobaTerres::FOffre> AMobaTerres::Offres() const
{
	struct FVente { int32 O, N, Prix; }; static const FVente V[] = { { g_ble_, 4, 20 }, { g_courge_, 3, 30 }, { g_lin_, 3, 30 }, { pousse_, 3, 25 }, { torche_, 8, 25 }, { pain_, 2, 30 }, { p_vie_, 1, 45 }, { p_mana_, 1, 40 }, { corde_, 4, 25 }, { carte_, 1, 120 }, { cuivre_, 3, 90 }, { ciseaux_, 1, 80 }, { lanterne_, 1, 260 }, { p_vitesse_, 1, 60 }, { p_nuit_, 1, 60 }, { gemme_, 1, 220 }, { selle_, 1, 600 }, { engrais_, 6, 40 } }, A[] = { { bois_, 40, 20 }, { pierre_, 40, 20 }, { laine_, 6, 30 }, { peau_, 6, 35 }, { ble_, 10, 30 }, { fromage_, 3, 45 }, { oeuf_, 6, 30 }, { poisson_, 5, 30 }, { os_, 10, 35 }, { soie_, 6, 50 }, { gelee_, 6, 45 }, { gemme_, 1, 110 } };
	TArray<FOffre> L; FRandomStream R((int32)(M->G->S + NumJour() * 7919)); auto Tire = [&](const FVente* T, int32 Nb, int32 K, bool bVend) { TArray<int32> I; for (int32 i = 0; i < Nb; ++i) { I.Add(i); } for (int32 k = 0; k < K; ++k) { const int32 j = R.RandHelper(I.Num()); FOffre O; O.O = T[I[j]].O; O.N = T[I[j]].N; O.Prix = T[I[j]].Prix; O.bVend = bVend; L.Add(O); I.RemoveAt(j); } }; Tire(V, UE_ARRAY_COUNT(V), 6, true); Tire(A, UE_ARRAY_COUNT(A), 4, false); return L;
}

// =====================================================================================
//  Montrer
// =====================================================================================
/** Le decor suit la camera, le ciel suit l'heure. */
void AMobaTerres::Image(float Dt)
{
	if (!Paysage) { return; } AMobaGameMode* G = Jeu(); const AMobaHero* H = G->PlayerHero; const APlayerController* PC = GetWorld()->GetFirstPlayerController(); const APawn* Cam = PC ? PC->GetPawn() : nullptr; const FVector Ici = H ? H->GetActorLocation() : Naissance(); FVector C = Cam ? Cam->GetActorLocation() : Ici; if (FVector::Dist2D(C, Ici) > 4000) { C = Ici; }
	const bool bG = FMobaGraine::SousTerre(FMobaMonde::Case(Ici)); Paysage->Mobiles.Reset();
	if (H && !H->bDead) { const FMobaHabitant* B = Moi(); const bool bLan = B && Compte(*B, lanterne_) > 0; if (Paysage->Nuit > 0.25f) { FMobaLueur U; U.P = H->GetActorLocation() + FVector(0, 0, 70); U.R = bLan ? 1250 : (bG ? 1050 : 620); U.Force = (bLan ? 1.45f : (bG ? 1.15f : 0.55f)) * FMath::Clamp(Paysage->Nuit * 1.4f - 0.3f, 0.f, 1.f); U.C = bLan || bG ? FLinearColor(1, 0.68f, 0.38f) : FLinearColor(0.60f, 0.70f, 1); U.bFlamme = false; Paysage->Mobiles.Add(U); } }
	if (Paysage->Nuit > 0.25f) { for (const AMobaHero* X : G->Heroes) { if (X && X != H && !X->bDead && X->Montre()) { FMobaLueur U; U.P = X->GetActorLocation() + FVector(0, 0, 70); U.R = 620; U.Force = 0.55f * FMath::Clamp(Paysage->Nuit * 1.4f - 0.3f, 0.f, 1.f); U.C = FLinearColor(0.60f, 0.70f, 1); U.bFlamme = false; Paysage->Mobiles.Add(U); } } }
	Paysage->Suit(C, Dt); Paysage->Ciel(Jour(), bG, Dt); if (G->Vision) { G->Vision->Soleil(bG ? 0.55f : FMath::Max(0.32f, 1 - Paysage->Nuit)); G->Vision->Sombre(FMath::Lerp(0.52f, bG ? 0.18f : 0.34f, Paysage->Nuit)); } MontreSacs();
}
void AMobaTerres::MontreSacs()
{
	if (!Etal && !FMobaGraine::SousTerre(FIntPoint(0, 0))) { auto Fait2 = [this](const TCHAR* N, const FVector& P, float Y, float K) { UStaticMesh* S = Moba::Mesh(N); if (!S) { return (UStaticMeshComponent*)nullptr; } UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(this); C->SetupAttachment(RootComponent); C->SetStaticMesh(S); C->SetCollisionEnabled(ECollisionEnabled::NoCollision); C->SetWorldLocationAndRotation(P, FRotator(0, Y, 0)); C->SetWorldScale3D(FVector(K)); C->SetRenderCustomDepth(true); C->SetCustomDepthStencilValue(2); C->RegisterComponent(); return C; }; const FVector P = Marchand(); Etal = Fait2(TEXT("SM_K_Etal"), P, 90, 1); Vendeur = Fait2(TEXT("SM_Marchand"), P + FVector(0, 10, 2), 90, 1.15f); }
	int32 n = 0; for (const FMobaSac& S : Sacs) { if (!CorpsSacs.IsValidIndex(n)) { UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(this); C->SetupAttachment(RootComponent); C->SetCollisionEnabled(ECollisionEnabled::NoCollision); C->SetRenderCustomDepth(true); C->SetCustomDepthStencilValue(2); C->RegisterComponent(); CorpsSacs.Add(C); } UStaticMeshComponent* C = CorpsSacs[n++]; UStaticMesh* Me = Moba::Mesh(TEXT("SM_S_Tombe")); if (!Me || !S.bTombe) { Me = Moba::Mesh(TEXT("SM_K_Largage")) ? Moba::Mesh(TEXT("SM_K_Largage")) : Me; } if (C->GetStaticMesh() != Me) { C->SetStaticMesh(Me); } C->SetWorldLocationAndRotation(S.P, FRotator(0, S.Id * 77, 0)); C->SetWorldScale3D(FVector(S.bTombe ? 1.f : 0.4f)); C->SetVisibility(Jeu()->RegardVoit(EMobaTeam::Blue, S.P)); } for (; n < CorpsSacs.Num(); ++n) { CorpsSacs[n]->SetVisibility(false); }
}
void AMobaTerres::MontrePose(const FVector& Sol, bool bMontre)
{
	const FMobaHabitant* B = Moi(); const int32 Ge = bMontre && B && PoseSlot >= 0 && !B->Sac[PoseSlot].Vide() ? GTerreObjets[B->Sac[PoseSlot].O].Pose : -1; if (Ge < 0) { for (UStaticMeshComponent* C : Fantomes) { C->SetVisibility(false); } return; }
	FMobaPiece P; P.Genre = (uint8)Ge; P.Cap = (uint8)PoseCap; const FIntPoint T = CasePose(Sol, Ge, PoseCap); P.T = T; const FMobaTerrePose& D = P.Def(); const FVector2D C = P.Centre(); const bool bOk = M->PeutPoser(Ge, T, PoseCap) && FVector2D::Distance(C, FVector2D(Jeu()->PlayerHero->GetActorLocation())) < 1000 && !Protege(T, B->Id);
	const FString N = FString(TEXT("SM_")) + D.Modele; TArray<FString> L; if (D.Genre == EPose::Mur) { L = { N + TEXT("_P") }; } else if (D.Genre == EPose::Porte) { L = { N + TEXT("_C"), N + TEXT("_V") }; } else if (D.Genre == EPose::Sol && (N.EndsWith(TEXT("SolBois")) || N.EndsWith(TEXT("SolPierre")) || N.EndsWith(TEXT("Chemin")))) { L = { N + TEXT("0") }; } else { L = { N }; }
	for (int32 i = 0; i < 2; ++i) { if (!Fantomes.IsValidIndex(i)) { UStaticMeshComponent* K = NewObject<UStaticMeshComponent>(this); K->SetupAttachment(RootComponent); K->SetCollisionEnabled(ECollisionEnabled::NoCollision); K->SetCastShadow(false); K->RegisterComponent(); Fantomes.Add(K); } UStaticMeshComponent* K = Fantomes[i]; UStaticMesh* S = L.IsValidIndex(i) ? Moba::Mesh(L[i]) : nullptr; if (!S && i == 0) { S = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cylinder.Cylinder")); } K->SetVisibility(S != nullptr); if (!S) { continue; } if (K->GetStaticMesh() != S) { K->SetStaticMesh(S); K->EmptyOverrideMaterials(); } if (UMaterialInterface* Mt = Moba::Material(TEXT("M_FxSolid"))) { for (int32 j = 0; j < K->GetNumMaterials(); ++j) { UMaterialInstanceDynamic* X = Cast<UMaterialInstanceDynamic>(K->GetMaterial(j)); if (!X) { X = UMaterialInstanceDynamic::Create(Mt, this); K->SetMaterial(j, X); } X->SetVectorParameterValue(TEXT("Color"), bOk ? FLinearColor(0.10f, 0.55f, 0.28f) : FLinearColor(0.75f, 0.07f, 0.05f)); X->SetScalarParameterValue(TEXT("Opacity"), 0.45f); } }
		const FRotator R(0, PoseCap * 90.f, 0); K->SetWorldLocationAndRotation(FVector(C, M->Sol(C.X, C.Y) + 1) + (i ? R.RotateVector(FVector(0, -45, 0)) : FVector::ZeroVector), R); }
}

void AMobaTerres::Vision()
{
	if (Moba::Serveur()) { VisionServeur(); return; } AMobaGameMode* G = Jeu(); UMobaVision* V = G->Vision; if (!V) { return; } const bool bMi = Moba::Miroir(); const AMobaHero* Mo = G->PlayerHero; auto Loin = [bMi, Mo](const AMobaUnit* U) { return bMi && U != Mo && !U->Suivi.bLa; }; if (!Mo) { return; } const FVector Ici = Mo->GetActorLocation(); V->Recentre(Ici, *M); const float Nuit = Paysage ? Paysage->Nuit : 0; const bool bG = FMobaGraine::SousTerre(FMobaMonde::Case(Ici));
	TMap<AMobaUnit*, int32> Rang; for (AMobaUnit* U : G->Units) { if (IsValid(U)) { const int32 R = U->bDead ? -1 : V->HerbeEn(U->GetActorLocation()); U->BrushId = V->TouffeDe(R); Rang.Add(U, R); } }
	const FMobaHabitant* B = Moi(); const bool bVoit = B && (B->NuitT > 0 || B->Port[4].O == tal_aube_), bLan = B && Compte(*B, lanterne_) > 0; V->Efface(); const float R0 = bVoit ? 1350.f : (bG ? 960.f : FMath::Lerp(1400.f, 800.f, Nuit)) + (bLan ? 260.f * Nuit : 0.f);
	for (const AMobaUnit* U : G->Units) { if (IsValid(U) && !U->bDead && U->Team == EMobaTeam::Blue && !Loin(U)) { V->Eclaire(0, U->GetActorLocation(), U->IsHero() ? R0 : 700.f, Rang.FindRef(U)); } }
	if (Paysage && Nuit > 0.2f) { for (const FMobaLueur& L : Paysage->Autour(Ici, 5200)) { V->Eclaire(0, L.P, L.R * 0.95f, -1); } }
	for (const AMobaGameMode::FRegard& R : G->Regards) { if (R.Team == EMobaTeam::Blue) { V->Eclaire(0, R.At, R.R, V->HerbeEn(R.At)); } if (R.bRevele) { for (AMobaUnit* U : G->Units) { if (IsValid(U) && U->Team != R.Team && FVector::DistSquared2D(U->GetActorLocation(), R.At) < R.R * R.R) { U->VuT = FMath::Max(U->VuT, 0.3f); } } } }
	V->Puis([G, V, Loin, Ici] { for (AMobaUnit* U : G->Units)
	{
		if (!IsValid(U)) { continue; } if (Loin(U)) { U->bVisibleToEnemy = false; U->SetVisibleForPlayer(false); continue; } if (U->Team == EMobaTeam::Blue) { U->bVisibleToEnemy = true; U->SetVisibleForPlayer(true); continue; } const FVector P = U->GetActorLocation();
		const bool bVu = !(U->IsStealthed() && U->RevealT <= 0 && U->VuT <= 0) && ((U->VuT > 0.31f && FVector::DistSquared2D(P, Ici) < 1600.f * 1600.f) || V->Voit(0, P, U->RevealT > 0 || U->VuT > 0)); if (bVu && !U->bDead) { V->Halo(P, U->Radius() + 90.f); } U->bVisibleToEnemy = bVu; U->SetVisibleForPlayer(bVu);
	} });
}