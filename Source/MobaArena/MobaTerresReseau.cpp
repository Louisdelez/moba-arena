#include "MobaTerres.h"
#include "MobaArena.h"
#include "MobaCartes.h"
#include "MobaCompagnons.h"
#include "MobaEnLigne.h"
#include "MobaGameMode.h"
#include "MobaHero.h"
#include "MobaMiroir.h"
#include "MobaPaysage.h"
#include "MobaPlayerController.h"
#include "MobaReseau.h"
#include "MobaTerresBetes.h"
#include "MobaVision.h"
#include "Components/CapsuleComponent.h"
#include "Engine/World.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"

using namespace ETerre;

/**
 * Le monde partage. Les unites, les coups et les effets voyagent avec le reste du jeu (MobaMiroir) ; ici passe ce que la terre a de change.
 * La terre vierge ne voyage jamais : chacun la refait depuis la graine. Le serveur n'envoie que les troncons changes autour de chaque personne,
 * et n'envoie rien deux fois.
 */
struct FMobaTerreSuivi
{
	/** Version deja envoyee de chaque troncon. */
	TMap<FIntPoint, uint32> Vus; TArray<uint8> Moi, Monde, Sacs, Phares; double HeureT = -1e9; int32 VuI = 0;
};

namespace
{
	enum ETr : uint8 { Gain = 0, Troncon, LeMien, LeMonde, LesSacs, LesPhares, LesCoups, LaCarte };
	constexpr int32 NbPoses = UE_ARRAY_COUNT(GTerrePoses), NbRecettes = UE_ARRAY_COUNT(GTerreRecettes);

	void PlieT(FMobaPli& A, FIntPoint& T) { A.Nb(T.X); A.Nb(T.Y); }
	int32 Compte2(FMobaPli& A, int32 N, int32 Max) { A.Nb(N); if (N < 0 || N > Max) { A.bErr = true; return 0; } return A.Bon() ? N : 0; }
	void PliePile(FMobaPli& A, FMobaPile& P)
	{
		int32 O = P.Vide() ? -1 : P.O, N = P.N; A.Nb(O); if (O < 0) { if (A.bLit) { P = FMobaPile(); } return; } A.Nb(N); if (A.bLit) { if (O < ETerre::NbObjets && N > 0) { P.O = (int16)O; P.N = (int16)FMath::Min(N, 999); } else { P = FMobaPile(); } }
	}
	void PliePiles2(FMobaPli& A, TArray<FMobaPile>& L) { const int32 N = Compte2(A, L.Num(), 256); if (A.bLit) { L.SetNum(N); } for (FMobaPile& P : L) { PliePile(A, P); } }
	/** Duree en secondes entieres : elle ne change, et ne repart, qu'une fois par seconde. */
	void Secondes(FMobaPli& A, float& T) { int32 I = FMath::CeilToInt(T); A.Nb(I); if (A.bLit) { T = I; } }
	/** Ce qu'une piece montre a tout le monde. Ce qu'elle contient ne part qu'a qui l'ouvre. */
	void PlieVue(FMobaPli& A, FMobaPiece& P)
	{
		A.Nb(P.Id); A.V(P.Genre); A.V(P.Cap); PlieT(A, P.T); int32 V = FMath::CeilToInt(P.PV); A.Nb(V); A.Txt(P.Texte, 60); if (A.bLit) { P.PV = V; P.Cap &= 3; if (P.Genre >= NbPoses || P.Id <= 0) { A.bErr = true; P.Genre = 0; } }
	}
	/** Un troncon tel qu'on l'a change. */
	struct FMorceau { FIntPoint C = FIntPoint(0, 0); TMap<uint16, uint8> Tuiles, Plants; TMap<uint16, double> Cueillis; TArray<FMobaPiece> P; TArray<TPair<uint16, FMobaSillon>> S; };
	void PlieMorceau(FMobaPli& A, FMorceau& Q)
	{
		PlieT(A, Q.C); auto Petit = [&A](TMap<uint16, uint8>& T) { const int32 N = Compte2(A, T.Num(), 1024); if (A.bLit) { for (int32 i = 0; i < N && A.Bon(); ++i) { uint16 K = 0; uint8 X = 0; A.V(K); A.V(X); T.Add(K & 1023, X); } } else { for (auto& X : T) { uint16 K = X.Key; A.V(K); A.V(X.Value); } } }; Petit(Q.Tuiles); Petit(Q.Plants);
		int32 N = Compte2(A, Q.Cueillis.Num(), 1024); if (A.bLit) { for (int32 i = 0; i < N && A.Bon(); ++i) { uint16 K = 0; int32 X = 0; A.V(K); A.Nb(X); Q.Cueillis.Add(K & 1023, X); } } else { for (auto& X : Q.Cueillis) { uint16 K = X.Key; int32 V = (int32)FMath::Min(2e9, X.Value); A.V(K); A.Nb(V); } }
		// Les proprietaires sont peu nombreux : une petite table, et chaque piece dit lequel
		TArray<uint64> Qui; if (!A.bLit) { for (const FMobaPiece& P : Q.P) { Qui.AddUnique(P.Qui); } } N = Compte2(A, Qui.Num(), 1024); if (A.bLit) { Qui.SetNumZeroed(N); } for (uint64& U : Qui) { uint64 X = A.bLit ? 0 : Moba::Alias(U); A.V(X); if (A.bLit) { U = X; } }
		N = Compte2(A, Q.P.Num(), 2048); if (A.bLit) { Q.P.SetNum(N); } for (FMobaPiece& P : Q.P) { PlieVue(A, P); int32 I = Qui.IndexOfByKey(P.Qui); A.Nb(I); if (A.bLit) { P.Qui = Qui.IsValidIndex(I) ? Qui[I] : 0; } if (!A.Bon()) { return; } }
		N = Compte2(A, Q.S.Num(), 1024); if (A.bLit) { Q.S.SetNum(N); } for (TPair<uint16, FMobaSillon>& X : Q.S) { A.V(X.Key); A.V(X.Value.Culture); A.Q8(X.Value.Pousse, 3.2f); bool bE = X.Value.Eau > 0; A.B(bE); A.B(X.Value.bEngrais); if (A.bLit) { X.Key &= 1023; X.Value.Eau = bE ? 1.f : 0.f; if (X.Value.Culture >= (int32)UE_ARRAY_COUNT(GTerreCultures)) { X.Value.Culture = -1; } } }
	}
	/** Entete commun : une chose de la terre, de telle sorte. */
	FMobaPli Lettre(uint8 Sorte) { FMobaPli A; EDit K = EDit::Terre; A.V(K); A.V(Sorte); return A; }
}

// =====================================================================================
//  Serveur : qui est la
// =====================================================================================
/** Quelqu'un arrive : son champion prend place la ou il s'etait arrete, ou pres du depart. */
AMobaHero* AMobaTerres::Arrive(int32 K, uint64 Id, const FString& Nom, int32 Hero)
{
	AMobaGameMode* G = Jeu(); if (!G->Heroes.IsValidIndex(K) || !Id) { return nullptr; } if (Sieges.Num() < G->Heroes.Num()) { Sieges.SetNumZeroed(G->Heroes.Num()); } Suivis.SetNum(Sieges.Num());
	Sieges[K] = Id; const FVector P = Arrivee(K); AMobaHero* H = G->Change(K, Hero); if (!H) { Sieges[K] = 0; return nullptr; } H->Personne = Nom; H->bBot = false; H->bPlayer = true; Loge(K); H->OrderStop();
	H->SetActorLocation(P + FVector(0, 0, H->GetCapsuleComponent()->GetScaledCapsuleHalfHeight() + 2)); Suivis[K] = MakeShared<FMobaTerreSuivi>(); G->VisionT = 0; UE_LOG(LogMoba, Display, TEXT("TERRES : %s arrive, place %d, %s niveau %d, en %.0f %.0f"), *Nom, K, *H->DisplayName, H->Level, P.X, P.Y); return H;
}
/** Quelqu'un s'en va : son sac et sa place l'attendent, son champion disparait. */
void AMobaTerres::Part(int32 K)
{
	AMobaGameMode* G = Jeu(); AMobaHero* H = G->Heroes.IsValidIndex(K) ? G->Heroes[K].Get() : nullptr; FMobaHabitant* B = AuSiege(K);
	if (H) { Descend(H, false); Montures.Remove(H); } if (B) { Sauve(); B->H = nullptr; B->bLa = false; B->Ouvert = 0; B->Canal = 0; B->bDort = false; B->Tache = FMobaHabitant::FTache(); } if (Sieges.IsValidIndex(K)) { Sieges[K] = 0; } if (Suivis.IsValidIndex(K)) { Suivis[K].Reset(); } if (H) { H->Absente(); }
}
bool AMobaTerres::Quelquun() const { for (const auto& B : Habitants) { if (B->H.IsValid()) { return true; } } return false; }

/** Sans ecran, personne n'eclaire la carte : une bete se voit de pres, si rien ne la cache. */
void AMobaTerres::VisionServeur()
{
	AMobaGameMode* G = Jeu(); for (AMobaUnit* U : G->Units) { if (IsValid(U)) { U->BrushId = U->bDead ? -1 : M->Touffe(U->GetActorLocation()); } }
	for (const AMobaGameMode::FRegard& R : G->Regards) { if (R.bRevele) { for (AMobaUnit* U : G->Units) { if (IsValid(U) && U->Team != R.Team && FVector::DistSquared2D(U->GetActorLocation(), R.At) < R.R * R.R) { U->VuT = FMath::Max(U->VuT, 0.3f); } } } }
	for (AMobaUnit* U : G->Units)
	{
		if (!IsValid(U) || U->bDead) { continue; } if (U->Team == EMobaTeam::Blue) { U->bVisibleToEnemy = true; continue; } const FVector P = U->GetActorLocation(); const bool bRev = U->RevealT > 0 || U->VuT > 0; bool b = false;
		if (!U->IsStealthed() || bRev) { for (const AMobaHero* H : G->Heroes) { if (!H || H->bDead) { continue; } const double D = FVector::DistSquared2D(H->GetActorLocation(), P); if (D > 2200.0 * 2200.0) { continue; } if ((U->VuT > 0.31f && D < 1600.0 * 1600.0) || ((bRev || U->BrushId < 0 || U->BrushId == H->BrushId) && M->Vue(H->GetActorLocation(), P))) { b = true; break; } } } U->bVisibleToEnemy = b;
	}
}

// =====================================================================================
//  Serveur : ce qui part
// =====================================================================================
void AMobaTerres::PlieMien(FMobaPli& A, FMobaHabitant& B)
{
	for (FMobaPile& P : B.Sac) { PliePile(A, P); } for (FMobaPile& P : B.Port) { PliePile(A, P); }
	A.Q8(B.Faim, 100); A.Nb(B.Lit); MobaMiroir::Lieu(A, B.LitP); A.Nb(B.Repas); Secondes(A, B.RepasT); Secondes(A, B.NuitT); Secondes(A, B.ForceT); Secondes(A, B.GardeT); Secondes(A, B.VentT); A.Nb(B.Ouvert); A.B(B.bDort); A.Nb(B.Canal); A.Q8(B.CanalT, 6); A.Nb(B.Morts);
	A.V(B.Tache.Sorte); PlieT(A, B.Tache.T); A.Nb(B.Tache.Id); float Av = A.bLit ? 0.f : Avancement(B); A.Q8(Av, 1); if (A.bLit) { AvanceR = Av; B.Tache.Id = FMath::Max(0, B.Tache.Id); if (B.Repas >= ETerre::NbObjets) { B.Repas = -1; } }
	// Le coffre ou le poste ouvert, avec ce qu'il contient
	FMobaPiece* P = B.Ouvert > 0 ? M->Pieces.Find(B.Ouvert) : nullptr; bool bP = P != nullptr; A.B(bP); if (!A.bLit && !bP) { return; } if (!bP) { return; } FMobaPiece Rien; FMobaPiece& Q = P ? *P : Rien;
	PliePiles2(A, Q.Cases); const int32 N = Compte2(A, Q.File.Num(), 16); if (A.bLit) { Q.File.SetNum(N); } for (FMobaPiece::FOuvrage& O : Q.File) { A.V(O.Recette); A.V(O.N); A.Q16(O.Reste, 0.25f); if (A.bLit) { O.Recette = (int16)FMath::Clamp<int32>(O.Recette, 0, NbRecettes - 1); } }
}

/** Cinq fois par seconde : a chacun ce qui a change autour de lui. */
void AMobaTerres::Repand(float Dt)
{
	if ((RepandT += Dt) < 0.2f) { return; } RepandT = 0; AMobaGameMode* G = Jeu(); M->SaleReseau.Reset();
	// Foyers et balises se voient de partout, sur la carte
	if (--PharesN <= 0)
	{
		PharesN = 5; FMobaPli A = Lettre(LesPhares); TArray<const FMobaPiece*> L; for (const auto& X : M->Pieces) { const int32 Ge = X.Value.Def().Genre; if (Ge == EPose::Foyer || Ge == EPose::Balise) { L.Add(&X.Value); } } L.Sort([](const FMobaPiece& P, const FMobaPiece& Q) { return P.Id < Q.Id; }); int32 N = FMath::Min(L.Num(), 2000); A.Nb(N);
		for (int32 i = 0; i < N; ++i) { FMobaPiece P; P.Id = L[i]->Id; P.Genre = L[i]->Genre; P.Cap = L[i]->Cap; P.T = L[i]->T; P.PV = L[i]->PV; P.Texte = L[i]->Texte; P.Qui = Moba::Alias(L[i]->Qui); PlieVue(A, P); A.V(P.Qui); } PharesO = MoveTemp(A.O);
	}
	TMap<int32, float> Cp = MoveTemp(Coups); Coups.Reset();
	for (int32 K = 0; K < Suivis.Num(); ++K)
	{
		FMobaHabitant* B = AuSiege(K); AMobaHero* H = B ? B->H.Get() : nullptr; if (!H || !Suivis[K].IsValid()) { continue; } FMobaTerreSuivi& S = *Suivis[K]; const FVector Ici = H->GetActorLocation();
		auto SiNeuf = [&](TArray<uint8>& Av, FMobaPli& A) { if (Av == A.O) { return; } Av = A.O; FMobaDit::Envoie(H, A); };
		{ FMobaPli A = Lettre(LeMien); PlieMien(A, *B); SiNeuf(S.Moi, A); }
		{
			FMobaPli A = Lettre(LeMonde); PlieEtat(A); const bool bHeure = M->Heure - S.HeureT > 4 || M->Heure < S.HeureT; if (bHeure || S.Monde != A.O) { S.Monde = A.O; S.HeureT = M->Heure; A.V(M->Heure); FMobaDit::Envoie(H, A); }
		}
		if (S.Phares != PharesO) { S.Phares = PharesO; FMobaPli A; A.O = PharesO; FMobaDit::Envoie(H, A); }
		// Ce que cette personne avait deja explore, par morceaux d'un kilo-octet, une seule fois
		if (S.VuI < 8) { constexpr int32 N = FMobaHabitant::CoteVu * FMobaHabitant::CoteVu / 64; const int32 i = S.VuI++; if (B->Vu.Num() >= (i + 1) * N) { TArray<uint8> T; T.Append(B->Vu.GetData() + i * N, N); if (T.ContainsByPredicate([](uint8 X) { return X != 0; })) { FMobaPli A = Lettre(LaCarte); int32 I = i; A.Nb(I); A.Tab(T, N); FMobaDit::Envoie(H, A); } } }
		// Les sacs au sol pres d'ici, et les siens ou qu'ils soient
		{
			TArray<const FMobaSac*> L; for (const FMobaSac& X : Sacs) { if ((X.bTombe && X.Qui == B->Id) || FVector::DistSquared2D(X.P, Ici) < 6000.0 * 6000.0) { L.Add(&X); } } FMobaPli A = Lettre(LesSacs); int32 N = FMath::Min(L.Num(), 200); A.Nb(N);
			for (int32 i = 0; i < N; ++i) { FMobaSac X; X.Id = L[i]->Id; X.P = L[i]->P; X.Nom = L[i]->Nom; X.bTombe = L[i]->bTombe; bool bMien = L[i]->Qui == B->Id; A.Nb(X.Id); MobaMiroir::Lieu(A, X.P); A.Txt(X.Nom, 40); A.B(X.bTombe); A.B(bMien); } SiNeuf(S.Sacs, A);
		}
		// Les troncons changes, les plus proches d'abord
		const FIntPoint Ce = FMobaMonde::De(FMobaMonde::Case(Ici)); TArray<TPair<int32, FIntPoint>> L; for (int32 b = -4; b <= 4; ++b) { for (int32 a = -4; a <= 4; ++a) { const FIntPoint C = Ce + FIntPoint(a, b); const FMobaMarques* Q = M->Marques.Find(C); if (Q && Q->Version != S.Vus.FindRef(C)) { L.Add({ a * a + b * b, C }); } } }
		L.Sort([](const TPair<int32, FIntPoint>& X, const TPair<int32, FIntPoint>& Y) { return X.Key < Y.Key; }); for (int32 i = 0; i < FMath::Min(8, L.Num()); ++i) { const FIntPoint C = L[i].Value; S.Vus.Add(C, M->Marques[C].Version); DitTroncon(H, C); }
		if (Cp.Num()) { FMobaPli A = Lettre(LesCoups); TArray<TPair<int32, float>> Q; for (const auto& X : Cp) { const FMobaPiece* P = M->Pieces.Find(X.Key); if (P && FVector2D::DistSquared(P->Centre(), FVector2D(Ici)) < 6000.0 * 6000.0) { Q.Add({ X.Key, P->PV }); } } if (int32 N = Q.Num(); N > 0) { A.Nb(N); for (auto& X : Q) { int32 V = FMath::CeilToInt(X.Value); A.Nb(X.Key); A.Nb(V); } FMobaDit::Envoie(H, A); } }
	}
}
/** L'etat du monde, sans l'heure. */
void AMobaTerres::PlieEtat(FMobaPli& A)
{
	A.Nb(Difficulte); A.B(bGarde); A.B(bProtege); A.Nb(Fils); A.Nb(Vaincus); auto Cles = [&A](TMap<int32, double>& T) { TArray<int32> L; if (!A.bLit) { T.GetKeys(L); L.Sort(); } const int32 N = Compte2(A, L.Num(), 20000); if (A.bLit) { L.SetNumZeroed(N); T.Reset(); } int32 Av = 0; for (int32& K : L) { int32 D = K - Av; A.Nb(D); if (A.bLit) { K = Av + D; T.Add(K, 1e18); } Av = K; } }; Cles(Vides); Cles(Abattus);
}
void AMobaTerres::DitTroncon(AMobaHero* H, const FIntPoint& C)
{
	const FMobaMarques& Q = M->Marques[C]; FMorceau X; X.C = C; X.Tuiles = Q.Tuiles; X.Plants = Q.Plants; X.Cueillis = Q.Cueillis;
	for (int32 I : Q.Pieces) { if (const FMobaPiece* P = M->Pieces.Find(I)) { FMobaPiece& N = X.P.AddDefaulted_GetRef(); N.Id = P->Id; N.Genre = P->Genre; N.Cap = P->Cap; N.T = P->T; N.PV = P->PV; N.Qui = P->Qui; N.Texte = P->Texte; } }
	if (M->Sillons.Num()) { for (int32 i = 0; i < 1024; ++i) { if (const FMobaSillon* S = M->Sillons.Find(FMobaMonde::Hors(C, i))) { X.S.Add({ (uint16)i, *S }); } } } FMobaPli A = Lettre(Troncon); PlieMorceau(A, X); FMobaDit::Envoie(H, A);
}

// =====================================================================================
//  Joueur : ce qui arrive
// =====================================================================================
void AMobaTerres::Entend(FMobaPli& A)
{
	uint8 S = 255; A.V(S); FMobaHabitant* B = Moi(); if (!A.Bon() || !B) { return; }
	switch (S)
	{
	case Gain: { int32 O = 0, N = 0; A.Nb(O); A.Nb(N); if (A.Bon() && O >= 0 && O < ETerre::NbObjets) { Gagne(*B, O, N); } return; }
	case Troncon:
	{
		FMorceau Q; PlieMorceau(A, Q); if (!A.Bon()) { UE_LOG(LogMoba, Warning, TEXT("TERRES : troncon illisible")); return; } const FIntPoint C = Q.C; const bool bVu = Cousus.Contains(C); Cousus.Add(C); bool bSol = false;
		{
			FMobaMarques& D = M->Marques.FindOrAdd(C);
			// Ce qu'on vient de recolter tombe sous les yeux de chacun
			if (bVu && Paysage && M->Charge(C)) { for (const auto& X : Q.Cueillis) { if (D.Cueillis.Contains(X.Key)) { continue; } const FIntPoint T = FMobaMonde::Hors(C, X.Key); const FVector P = FMobaMonde::Milieu(T); FVector De0 = P + FVector(0, 100, 0); double Bd = 1e18; for (const AMobaHero* H : Jeu()->Heroes) { if (H && !H->bDead) { const double K = FVector::DistSquared2D(H->GetActorLocation(), P); if (K < Bd) { Bd = K; De0 = H->GetActorLocation(); } } } Paysage->Tombe(T, De0); } }
			bSol = D.Tuiles.Num() != Q.Tuiles.Num(); if (!bSol) { for (const auto& X : Q.Tuiles) { const uint8* V = D.Tuiles.Find(X.Key); if (!V || *V != X.Value) { bSol = true; break; } } } D.Tuiles = Q.Tuiles; D.Plants = Q.Plants; D.Cueillis = Q.Cueillis;
		}
		{ TMap<uint16, FMobaSillon> N; for (const TPair<uint16, FMobaSillon>& X : Q.S) { N.Add(X.Key, X.Value); } if (M->Sillons.Num() || N.Num()) { for (int32 i = 0; i < 1024; ++i) { const FIntPoint T = FMobaMonde::Hors(C, i); const FMobaSillon* X = N.Find((uint16)i); const bool bA = M->Sillons.Contains(T); bSol |= bA != (X != nullptr); if (X) { M->Sillons.Add(T, *X); } else if (bA) { M->Sillons.Remove(T); } } } }
		// Les pieces : seulement ce qui differe
		{
			TSet<int32> Ids; for (const FMobaPiece& P : Q.P) { Ids.Add(P.Id); } for (int32 I : TArray<int32>(M->Marques.FindOrAdd(C).Pieces)) { if (!Ids.Contains(I)) { M->Retire(I); } }
			for (const FMobaPiece& P : Q.P) { FMobaPiece* E = M->Pieces.Find(P.Id); if (E && (E->Genre != P.Genre || E->T != P.T || E->Cap != P.Cap)) { M->Retire(P.Id); E = nullptr; } if (!E) { E = M->Pose(P.Genre, P.T, P.Cap, P.Qui, P.Id); } if (E) { E->PV = P.PV; E->Qui = P.Qui; E->Texte = P.Texte; } }
		}
		M->Touche(FMobaMonde::Hors(C, 0), false); if (bSol) { for (int32 b = -1; b <= 1; ++b) { for (int32 a = -1; a <= 1; ++a) { M->SaleSol.Add(C + FIntPoint(a, b)); } } } ++Recousus; return;
	}
	case LeMien: PlieMien(A, *B); ++B->Version; return;
	case LeMonde: { PlieEtat(A); double T = 0; A.V(T); if (A.Bon() && FMath::IsFinite(T)) { M->Heure = FMath::Abs(T - M->Heure) > 2 ? T : FMath::Lerp(M->Heure, T, 0.3); } return; }
	case LesSacs:
	{
		const int32 N = Compte2(A, 0, 200); TArray<FMobaSac> L; for (int32 i = 0; i < N && A.Bon(); ++i) { FMobaSac X; bool bMien = false; A.Nb(X.Id); MobaMiroir::Lieu(A, X.P); A.Txt(X.Nom, 40); A.B(X.bTombe); A.B(bMien); X.Qui = bMien ? B->Id : 0; X.Fin = 1e18; L.Add(X); } if (A.Bon()) { Sacs = MoveTemp(L); } return;
	}
	case LesPhares:
	{
		const int32 N = Compte2(A, 0, 2000); TSet<int32> Ids; TArray<FMobaPiece> L; for (int32 i = 0; i < N && A.Bon(); ++i) { FMobaPiece P; PlieVue(A, P); A.V(P.Qui); L.Add(P); Ids.Add(P.Id); } if (!A.Bon()) { return; }
		TArray<int32> Vieux; for (const auto& X : M->Pieces) { const int32 Ge = X.Value.Def().Genre; if ((Ge == EPose::Foyer || Ge == EPose::Balise) && !Ids.Contains(X.Key)) { Vieux.Add(X.Key); } } for (int32 I : Vieux) { M->Retire(I); }
		for (const FMobaPiece& P : L) { FMobaPiece* E = M->Pieces.Find(P.Id); if (!E) { E = M->Pose(P.Genre, P.T, P.Cap, P.Qui, P.Id); } if (E) { E->Texte = P.Texte; E->Qui = P.Qui; } } return;
	}
	case LesCoups: { const int32 N = Compte2(A, 0, 4000); for (int32 i = 0; i < N && A.Bon(); ++i) { int32 I = 0, V = 0; A.Nb(I); A.Nb(V); if (FMobaPiece* P = M->Pieces.Find(I)) { P->PV = V; P->Frappe = M->Heure; } } return; }
	case LaCarte: { constexpr int32 N = FMobaHabitant::CoteVu * FMobaHabitant::CoteVu / 64; int32 I = -1; TArray<uint8> T; A.Nb(I); A.Tab(T, N); if (A.Bon() && I >= 0 && I < 8 && T.Num() == N && B->Vu.Num() >= (I + 1) * N) { for (int32 i = 0; i < N; ++i) { B->Vu[I * N + i] |= T[i]; } } return; }
	default: return;
	}
}

/** Essais en ligne : un joueur automatique recolte, batit, et dit ce qu'il voit du monde partage. */
void AMobaTerres::EssaiMiroir(float Dt)
{
	AMobaGameMode* G = Jeu(); AMobaHero* H = G->PlayerHero; FMobaHabitant* B = Moi(); if (!H || !B) { return; } EssaiMT -= Dt; EssaiMJ -= Dt;
	if (EssaiMJ <= 0)
	{
		EssaiMJ = 6; int32 Np = 0, Nc = 0, Ns = 0, Na = 0, Nb = 0; for (const auto& X : M->Pieces) { ++Np; } for (const auto& X : M->Marques) { Nc += X.Value.Cueillis.Num() + X.Value.Tuiles.Num(); } for (const FMobaPile& X : B->Sac) { Ns += X.Vide() ? 0 : X.N; } FString Am; for (const AMobaHero* X : G->Heroes) { if (X && X != H && !X->bAbsent) { ++Na; Am += FString::Printf(TEXT(" [%s %s niv %d, %s, a %.0f m]"), *X->Personne, *X->DisplayName, X->Level, X->Montre() ? TEXT("vu") : TEXT("loin"), FVector::Dist2D(X->GetActorLocation(), H->GetActorLocation()) / 100); } } for (const AMobaSauvage* U : Sauvages) { Nb += IsValid(U) && !U->bDead; }
		UE_LOG(LogMoba, Display, TEXT("TERRES VUES graine %lld jour %d %.2f : %d pieces, %d marques, %d troncons recus, sac %d objets, faim %.0f, %d betes, %d sacs au sol, tache %d/%d %.0f %%, %d autres%s"), M->G->Graine, NumJour(), Jour(), Np, Nc, Recousus, Ns, B->Faim, Nb, Sacs.Num(), (int32)B->Tache.Sorte, B->Tache.Id, AvanceR * 100, Na, *Am);
	}
	if (EssaiMT > 0 || H->bDead) { return; } EssaiMT = 1.2f; ++EssaiMN; const FIntPoint Ici = FMobaMonde::Case(H->GetActorLocation());
	// Batir ce que l'on a dans la barre
	if (EssaiMN % 5 == 0) { for (int32 i = 0; i < FMobaHabitant::NbSac; ++i) { const int32 Ge = B->Sac[i].Vide() ? -1 : GTerreObjets[B->Sac[i].O].Pose; if (Ge < 0) { continue; } for (int32 k = 0; k < 40; ++k) { const FIntPoint T = Ici + FIntPoint(FMath::RandRange(-6, 6), FMath::RandRange(-6, 6)); if (FMath::Max(FMath::Abs(T.X - Ici.X), FMath::Abs(T.Y - Ici.Y)) > 2 && M->PeutPoser(Ge, T, 1)) { const FVector P = FMobaMonde::Milieu(T); Fait(H, EFait::Pose, i, 1, &P); return; } } } }
	if (B->Tache.Sorte) { return; }
	// Recolter ce qui est le plus pres
	FIntPoint Mieux(0, 0); int32 Ge = -1; double Bd = 1e18; for (int32 b = -22; b <= 22; ++b) { for (int32 a = -22; a <= 22; ++a) { const FIntPoint T = Ici + FIntPoint(a, b); const FMobaNoeud* N = M->Noeud(T); if (!N || GTerreGisements[N->G].Palier > 0) { continue; } const double D = a * a + b * b + FMath::FRandRange(0.f, 30.f); if (D < Bd) { Bd = D; Mieux = T; Ge = N->G; } } }
	if (Ge >= 0) { const FVector P = FMobaMonde::Milieu(Mieux); Fait(H, EFait::Vise, EVise::Noeud, Ge, &P); } else { FVector P = H->GetActorLocation() + FVector(FMath::FRandRange(-1500.f, 1500.f), FMath::FRandRange(-1500.f, 1500.f), 0); M->Proche(P, 1500, true, P); H->OrderMove(P); }
}
