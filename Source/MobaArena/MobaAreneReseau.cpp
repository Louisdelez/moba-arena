// La Lice en ligne. Le serveur mene les manches ; chacun recoit l'etat de tous les duos, et le detail de son seul duel.
// Chez un joueur son duo est toujours le premier : les duos sont echanges par paires de places (voir MobaEnLigne.cpp).
#include "MobaArene.h"
#include "MobaArena.h"
#include "MobaGameMode.h"
#include "MobaHero.h"
#include "MobaMiroir.h"

namespace
{
	int32 Compte(FMobaPli& A, int32 N, int32 Max) { A.Nb(N); return A.Bon() ? FMath::Clamp(N, 0, Max) : 0; }
	void Lieu2(FMobaPli& A, FVector& P, const AMobaEpreuve* E) { float X = P.X, Y = P.Y; A.Q16(X, 1.f); A.Q16(Y, 1.f); if (A.bLit) { P = E->Sol(FVector2D(X, Y)); } }
	/** Un duo, tel que ce poste le numerote. */
	int32 DuoIci(int32 D) { return D < 0 ? D : FMath::Clamp(Moba::Place(D * 2) / 2, 0, AMobaArene::NbDuos - 1); }
	void PlieDuo(FMobaPli& A, int32& D) { A.Nb(D); if (A.bLit) { D = DuoIci(FMath::Clamp(D, -1, AMobaArene::NbDuos - 1)); } }
}

void AMobaArene::PlieEtat(FMobaPli& A)
{
	const int32 AvD = Decret, AvM = Manche; float R = Reste, Du = Dure; A.Nb(Manche); A.V(Moment); A.Q16(R, 0.25f); A.Q16(Du, 0.25f); A.Nb(Decret); for (int32& V : Votes) { A.Nb(V); } A.B(bVote);
	for (int32 k = 0; k < NbDuos; ++k) { uint8 T = (uint8)TeinteDe[k]; A.V(T); if (A.bLit) { TeinteDe[DuoIci(k)] = T & 7; } }
	if (!A.bLit || !A.Bon()) { return; } if (Moment > ELice::Combat) { Moment = ELice::Marche; } Dure = Du; if (AvM != Manche || FMath::Abs(R - Reste) > 0.35f) { Reste = R; } if (Decret != AvD) { for (FLutteur& L : Tous) { Additionne(L); } }
}
void AMobaArene::PlieDuos(FMobaPli& A)
{
	for (int32 k = 0; k < NbDuos; ++k) { FDuo& D = Duos[DuoIci(k)]; A.Nb(D.Vie); A.Nb(D.Place); A.Nb(D.Victoires); A.Nb(D.Suite); A.Nb(D.Der); A.Nb(D.Zone); A.Nb(D.Duel); bool b = D.DerT > 0; A.B(b); if (A.bLit) { if (!b) { D.DerT = 0; } else if (D.DerT <= 0) { D.DerT = 5; } } }
	const int32 N = Compte(A, Duels.Num(), NbDuos / 2); if (A.bLit) { for (int32 i = N; i < Duels.Num(); ++i) { Vide(Duels[i]); } Duels.SetNum(N); }
	for (FDuel& X : Duels)
	{
		int32 Da = X.A, Db = X.B, Zo = X.Zone, Ga = X.Gagne; float T = X.T; PlieDuo(A, Da); PlieDuo(A, Db); A.Nb(Zo); PlieDuo(A, Ga); A.Q16(T, 0.25f); bool bF = X.bFini, bR = X.bRentre; A.B(bF); A.B(bR); if (!A.bLit || !A.Bon()) { continue; }
		Zo = FMath::Clamp(Zo, 1, M->G->Zones.Num() - 1); if (X.Zone != Zo || X.A != Da || X.B != Db || (T < 1 && X.T > 5)) { Vide(X); X = FDuel(); X.Zone = Zo; X.C0 = Zone(Zo).C; X.R0 = X.R = Zone(Zo).R + 260; } X.A = Da; X.B = Db; X.Gagne = Ga; X.bFini = bF; if (bR && !X.bRentre) { Vide(X); } X.bRentre = bR; if (FMath::Abs(T - X.T) > 0.4f) { X.T = T; }
	}
}
/** Ce que tout le monde sait d'un combattant. */
void AMobaArene::PlieLutteur(FMobaPli& A, int32 i)
{
	if (!Tous.IsValidIndex(i)) { return; } FLutteur& L = Tous[i]; const TArray<int16> Av = L.Brod; const int32 N = Compte(A, L.Brod.Num(), 60), Nt = Moba::Lice().Brod.Num(); if (A.bLit) { L.Brod.SetNumZeroed(N); } for (int16& X : L.Brod) { int32 V = X; A.Nb(V); if (A.bLit) { X = (int16)FMath::Clamp(V, 0, Nt - 1); } }
	A.B(L.bReleve); A.Q8(L.ReleveT, 3.2f); A.Q8(L.RetourT, 20); A.Nb(L.Defaites); int32 V[3] = { FMath::RoundToInt(L.Donne / 25), FMath::RoundToInt(L.Recu / 25), FMath::RoundToInt(L.Soins / 25) }; for (int32& X : V) { A.Nb(X); }
	if (!A.bLit || !A.Bon()) { return; } L.Donne = V[0] * 25.f; L.Recu = V[1] * 25.f; L.Soins = V[2] * 25.f; L.Cumul.SetNumZeroed(L.Brod.Num()); if (Av != L.Brod) { Additionne(L); }
}
/** Ce qui n'appartient qu'a une personne : ses cartes a choisir, ses relances, ce que valent ses broderies. */
void AMobaArene::PlieMoi(FMobaPli& A, AMobaHero* H)
{
	FLutteur* L = Trouve(H); FLutteur Rien; if (!L) { L = &Rien; } A.Nb(L->Relances); A.Nb(L->Vote); A.Nb(L->NForge); A.B(L->bPret); int32 N = Compte(A, L->Cumul.Num(), 60); if (A.bLit) { L->Cumul.SetNumZeroed(FMath::Max(N, L->Brod.Num())); } for (int32 k = 0; k < N; ++k) { int32 V = FMath::RoundToInt(L->Cumul[k]); A.Nb(V); if (A.bLit) { L->Cumul[k] = V; } }
	N = Compte(A, L->File.Num(), 20); if (A.bLit) { L->File.SetNum(N); } const FMobaLice& T = Moba::Lice();
	for (FOffre& O : L->File) { A.V(O.Sorte); A.V(O.Palier); if (A.bLit) { O.Sorte = FMath::Min<uint8>(O.Sorte, 3); O.Palier = FMath::Min<uint8>(O.Palier, 3); } const int32 Mx = O.Sorte == 2 ? T.Forge.Num() : O.Sorte == 3 ? T.Decrets.Num() : T.Brod.Num(); for (int32 k = 0; k < 3; ++k) { int32 V = O.C[k]; A.Nb(V); A.V(O.P[k]); if (A.bLit) { O.C[k] = (int16)(V < Mx ? FMath::Max(-1, V) : -1); O.P[k] = FMath::Min<uint8>(O.P[k], 3); } } }
}
/** Fleurs, cardons, piliers et feu de l'arene ou il se bat. */
void AMobaArene::PlieDuel(FMobaPli& A, AMobaHero* H)
{
	const FLutteur* L = Trouve(H); int32 I = L && Duos.IsValidIndex(L->Duo) && EnCombat(*L) ? Duos[L->Duo].Duel : -1; A.Nb(I); if (I < 0 || !A.Bon()) { return; } FDuel Rien; FDuel& D = Duels.IsValidIndex(I) ? Duels[I] : Rien; A.V(D.LaveE); A.Nb(D.LaveN);
	for (TArray<FPlante>* Q : { &D.Fleurs, &D.Cardons }) { const int32 N = Compte(A, Q->Num(), 40); if (A.bLit) { Q->SetNum(N); } for (FPlante& X : *Q) { Lieu2(A, X.P, this); uint8 E = (X.bOuverte ? 1 : 0) | (X.Vu > 0 ? 2 : 0); A.V(E); if (A.bLit) { X.bOuverte = (E & 1) != 0; X.Vu = E & 2 ? 0.2f : 0.f; } } }
	const int32 N = Compte(A, D.Piliers.Num(), 24); if (A.bLit && D.Piliers.Num() != N) { Vide(D); D.Piliers.SetNum(N); }
	for (FPilier& X : D.Piliers)
	{
		FVector P = X.P; uint8 E = X.Etat; Lieu2(A, P, this); A.V(E); float C = X.Cap; A.Q16(C, 1.f); if (!A.bLit || !A.Bon()) { continue; } const bool bNeuf = !X.P.Equals(P, 3); if (bNeuf) { if (X.Etat == 2) { Debout(X, true); } X = FPilier(); X.P = P; Debout(X, true); } if (E == X.Etat) { continue; }
		if (E == 0) { Debout(X, true); } else { X.Cap = C; if (E == 1) { X.Etat = 1; X.T = 1.5f; } else { Debout(X, false); if (!bNeuf) { Jeu()->ShakeCamera(X.P, 0.5f); } } }
	}
}
/** Les piliers couches rendent le passage. */
void AMobaArene::Vide(FDuel& D) { for (FPilier& P : D.Piliers) { if (P.Etat) { Debout(P, true); } } D.Piliers.Reset(); D.Fleurs.Reset(); D.Cardons.Reset(); }

// ================================================================= Chez le joueur
void AMobaArene::AvanceMiroir(float Dt)
{
	if (bFinie) { return; } Reste = FMath::Max(0.f, Reste - Dt); for (FDuo& D : Duos) { D.DerT = FMath::Max(0.f, D.DerT - Dt); }
	for (FDuel& D : Duels)
	{
		if (D.bFini || Moment != ELice::Combat) { continue; } D.T += Dt; const float F = FeuT(); D.R = D.T < F ? D.R0 : (D.T < F + 32 ? FMath::Lerp(D.R0, 360.f, (D.T - F) / 32) : FMath::Lerp(360.f, 0.f, FMath::Clamp((D.T - F - 32) / 26, 0.f, 1.f))); for (FPilier& P : D.Piliers) { if (P.Etat == 1) { P.T = FMath::Max(0.01f, P.T - Dt); } }
	}
	// Un duo vaincu quitte la Lice, une fois son dernier combat montre
	for (int32 i = 1; i < Duos.Num(); ++i) { const FDuo& D = Duos[i]; if (D.Place <= 1 || (Duels.IsValidIndex(D.Duel) && !Duels[D.Duel].bRentre)) { continue; } for (int32 k = 0; k < 2; ++k) { FLutteur& L = Tous[i * 2 + k]; if (L.H.IsValid() && !L.H->bAbsent) { Eteint(L); } } }
	if (SortieT > 0 && (SortieT -= Dt) <= 0) { bFinie = true; Jeu()->EndMatch(EMobaTeam::Red, Jeu()->PlayerHero ? Jeu()->PlayerHero->GetActorLocation() : Naissance()); }
}
void AMobaArene::Sort(int32 Place) { if (!bFinie) { MaPlace = Place; Duos[0].Place = Place; SortieT = 2.6f; } }
void AMobaArene::Clot(bool bG) { bFinie = true; if (bG) { MaPlace = 1; Duos[0].Place = 1; } else if (!MaPlace) { MaPlace = Duos[0].Place > 0 ? Duos[0].Place : 2; } }
FString AMobaArene::Resume() const
{
	const FLutteur& L = Tous[0]; const FDuel* D = DuelDe(L); int32 V = 0; for (const AMobaHero* H : Jeu()->Heroes) { V += H && H->Montre(); } return FString::Printf(TEXT("LICE manche %d, moment %d, reste %.0f s : fil %d, %d duos, %d duels, zone %d, T %.0f, %d fleurs, %d piliers, %d broderies, %d offres, or %.0f, %d champions vus"), Manche, (int32)Moment, Reste, Duos[0].Vie, EnVie(), Duels.Num(), D ? D->Zone : 0, D ? D->T : 0.f, D ? D->Fleurs.Num() : 0, D ? D->Piliers.Num() : 0, L.Brod.Num(), L.File.Num(), L.H.IsValid() ? L.H->Gold : 0.f, V);
}
