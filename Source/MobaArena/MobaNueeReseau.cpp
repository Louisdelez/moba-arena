// La Nuee en ligne. Le serveur mene la foule et compte les coups ; chez chacun, les armes tirent pour l'oeil,
// et la foule est posee la ou le serveur la dit, dix fois par seconde, puis glisse d'une position a l'autre.
#include "MobaNuee.h"
#include "MobaArena.h"
#include "MobaGameMode.h"
#include "MobaHero.h"
#include "MobaMiroir.h"
#include "MobaParticules.h"
#include "Engine/World.h"
#include "GameFramework/WorldSettings.h"
#include "Materials/MaterialInstanceDynamic.h"

namespace
{
	constexpr float KSuite = 0.115f;      // temps pour rejoindre la derniere position recue
	int32 Compte(FMobaPli& A, int32 N, int32 Max) { A.Nb(N); return A.Bon() ? FMath::Clamp(N, 0, Max) : 0; }
	void Lieu2(FMobaPli& A, FVector2D& P) { float X = P.X, Y = P.Y; A.Q16(X, 1.f); A.Q16(Y, 1.f); if (A.bLit) { P = FVector2D(X, Y); } }
	/** Duree en secondes entieres : elle ne change qu'une fois par seconde, et s'ecoule ici entre-temps. */
	void Secondes(FMobaPli& A, float& T) { int32 S = T <= 0 ? 0 : FMath::CeilToInt(T); A.Nb(S); if (A.bLit && (S == 0 || FMath::Abs(S - 0.5f - T) > 0.8f)) { T = (float)S; } }
	FVector2D Dir2(float A) { return FVector2D(FMath::Cos(A), FMath::Sin(A)); }
	void PlieCarte(FMobaPli& A, AMobaNuee::FCarteN& C)
	{
		uint8 I = (uint8)C.I; A.V(C.Sorte); A.V(I); A.V(C.Niv); if (!A.bLit) { return; } const FMobaNueeD& T = Moba::Nuee(); C.I = I; C.Niv = (uint8)FMath::Clamp<int32>(C.Niv, 1, 5); const int32 N = C.Sorte == 1 ? T.Passifs.Num() : C.Sorte == 3 ? T.Pactes.Num() : T.Armes.Num(); if (C.Sorte > 5 || (C.Sorte < 4 && C.I >= N)) { C = AMobaNuee::FCarteN(); }
	}
}

// ================================================================= Ce qui voyage
void AMobaNuee::PlieEtat(FMobaPli& A)
{
	float T = Temps, Px = XP / FMath::Max(0.01f, Besoin), Pa = PauseT; A.Q16(T, 0.25f); A.Nb(Niveau); A.Nb(Tues); A.Q8(Px, 1); A.R(Besoin); A.B(bPause); A.Q8(Pa, 32); A.Nb(Boss);
	A.V(Defi.Genre); if (Defi.Genre >= 0) { Lieu2(A, Defi.P); Secondes(A, Defi.T); A.R(Defi.But); float F = Defi.Fait; A.Q8(F, FMath::Max(1.f, Defi.But)); A.Nb(Defi.Proie); if (A.bLit) { Defi.Fait = F; } }
	for (FMachine& X : Machines) { Secondes(A, X.CD); float C = X.Charge, Ac = X.Actif; A.Q8(C, 1.2f); A.Q8(Ac, 6.4f); if (A.bLit) { X.Charge = C; if (X.Actif <= 0 && Ac > 0) { X.A = X.TicT = 0; } X.Actif = Ac; } }
	const int32 N = Compte(A, Caisses.Num(), 32); TArray<FCaisse> Av; if (A.bLit) { Av = MoveTemp(Caisses); Caisses.SetNum(N); } for (int32 i = 0; i < N; ++i) { FCaisse& C = Caisses[i]; A.Nb(C.Id); Lieu2(A, C.P); if (A.bLit) { const FCaisse* O = Av.FindByPredicate([&](const FCaisse& Q) { return Q.Id == C.Id; }); C.Vu = O ? O->Vu : 0; } }
	if (!A.bLit || !A.Bon()) { return; } if (FMath::Abs(T - Temps) > 0.5f) { Temps = T; } XP = Px * Besoin; PauseT = Pa;
}
void AMobaNuee::PlieJoueur(FMobaPli& A, int32 i)
{
	if (!Tous.IsValidIndex(i)) { return; } FJoueur& J = Tous[i]; const FMobaNueeD& T = Moba::Nuee(); const bool b = A.bLit;
	{
		const TArray<FArme> Av = J.Armes; const int32 N = Compte(A, J.Armes.Num(), 12); if (b) { J.Armes.SetNum(N); }
		for (int32 k = 0; k < N; ++k) { FArme& X = J.Armes[k]; uint8 I = (uint8)X.I, V = X.Niv | (X.bEvo ? 128 : 0); A.V(I); A.V(V); A.Nb(X.Dit); if (!b) { continue; } const int32 Di = X.Dit; X = FArme(); X.Dit = Di; X.Donne = Di * 100.f; if (const FArme* O = Av.FindByPredicate([I](const FArme& Q) { return Q.I == I; })) { X.CD = O->CD; X.A = O->A; } X.I = (int16)FMath::Clamp<int32>(I, 0, T.Armes.Num() - 1); X.Niv = (uint8)FMath::Clamp<int32>(V & 127, 1, 5); X.bEvo = (V & 128) != 0 && T.Evolutions.IsValidIndex(T.Armes[X.I].Evo); }
	}
	{ const int32 N = Compte(A, J.Passifs.Num(), 12); if (b) { J.Passifs.SetNum(N); } for (int32 k = 0; k < N; ++k) { uint8 I = (uint8)J.Passifs[k].I; A.V(I); A.V(J.Passifs[k].Niv); if (b) { J.Passifs[k].I = (int16)FMath::Clamp<int32>(I, 0, T.Passifs.Num() - 1); } } }
	{ const int32 N = Compte(A, J.Pactes.Num(), 16); if (b) { J.Pactes.SetNum(N); } for (int32 k = 0; k < N; ++k) { uint8 I = (uint8)J.Pactes[k]; A.V(I); if (b) { J.Pactes[k] = (int16)FMath::Clamp<int32>(I, 0, T.Pactes.Num() - 1); } } }
	for (uint8& X : J.Atelier) { A.V(X); } A.B(J.bPacte); A.Nb(J.AChoisir); A.Nb(J.PactesDus); A.Nb(J.Relances); A.Nb(J.Vies); A.Nb(J.Chutes); A.Nb(J.Tues);
	{ const int32 N = Compte(A, J.Offre.Num(), 4); if (b) { J.Offre.SetNum(N); } for (FCarteN& C : J.Offre) { PlieCarte(A, C); } }
	{ const int32 N = Compte(A, J.Butin.Num(), 4); if (b) { J.Butin.SetNum(N); } for (FCarteN& C : J.Butin) { PlieCarte(A, C); } Secondes(A, J.ButinT); }
	for (float& F : J.Faveur) { Secondes(A, F); } A.Q8(J.ReleveT, 2.3f); A.Q8(J.ATerre, 60); float Re = J.RetourT; A.Q16(Re, 0.25f); if (b) { J.RetourT = Re; } bool bFil = J.ContactT > 0; A.B(bFil); if (b) { J.ContactT = bFil ? 1.f : 0.f; }
	int32 Do = FMath::RoundToInt(J.Donne / 250), Or_ = FMath::RoundToInt(J.Or); A.Nb(Do); A.Nb(Or_); if (!b || !A.Bon()) { return; } J.Donne = Do * 250.f; if (!bFinie) { J.Or = (float)Or_; } Additionne(J);
}
/** Le butin est range en huit paniers : ramasser une perle n'en renvoie qu'un. */
void AMobaNuee::PlieButin(FMobaPli& A, int32 Bloc)
{
	if (!A.bLit)
	{
		TArray<const FRamasse*> L; for (const FRamasse& X : Sol_) { if (X.Id % NbButins == Bloc) { L.Add(&X); } } L.Sort([](const FRamasse& X, const FRamasse& Y) { return X.Id < Y.Id; }); int32 N = L.Num(), Av = 0; A.Nb(N);
		for (const FRamasse* X : L) { int32 D = X->Id - Av; Av = X->Id; A.Nb(D); uint8 S = X->Sorte | (X->Vers >= 0 ? 16 | ((X->Vers & 3) << 5) : 0); A.V(S); if (X->Vers < 0) { FVector2D P = X->P; Lieu2(A, P); } } return;
	}
	const int32 N = Compte(A, 0, 512); TArray<int32, TInlineAllocator<64>> Vus; int32 Id = 0; const FVector Ici = Jeu()->PlayerHero ? Jeu()->PlayerHero->GetActorLocation() : Naissance();
	for (int32 i = 0; i < N && A.Bon(); ++i)
	{
		int32 D = 0; uint8 S = 0; FVector2D P = FVector2D::ZeroVector; A.Nb(D); Id += D; A.V(S); const bool bVol = (S & 16) != 0; if (!bVol) { Lieu2(A, P); } if (!A.Bon()) { return; } Vus.Add(Id); FRamasse* X = Sol_.FindByPredicate([Id](const FRamasse& Q) { return Q.Id == Id; });
		if (!X) { if (bVol) { continue; } FRamasse Q; Q.Id = Id; Q.P = P; X = &Sol_.Add_GetRef(Q); } X->Sorte = FMath::Min<uint8>(S & 15, NbRam - 1); if (!bVol) { X->Vers = -1; X->P = P; } else if (X->Vers < 0) { X->Vers = (int8)Moba::Place(S >> 5); X->Vi = X->Sorte <= Piece ? -260 : 400; }
	}
	for (int32 i = Sol_.Num() - 1; i >= 0; --i)
	{
		const FRamasse& X = Sol_[i]; if (X.Id % NbButins != Bloc || Vus.Contains(X.Id)) { continue; }
		if (X.Vers >= 0 && X.Sorte <= Perle3 && Tous.IsValidIndex(X.Vers) && Tous[X.Vers].H.IsValid() && FVector::DistSquared2D(Ici, Tous[X.Vers].H->GetActorLocation()) < 2600.0 * 2600.0) { Grain(Tous[X.Vers].H->GetActorLocation() + FVector(0, 0, 20), Img::Etoile, Pose::Face, FLinearColor(0.35f, 0.85f, 1.f), 16, 4, 0.2f, 0.7f); } Sol_.RemoveAtSwap(i);
	}
}
/** Tirs d'en face, en quatre paniers ; le cinquieme porte les coups qui vont tomber. Un tir va tout droit : son depart suffit. */
void AMobaNuee::PlieTirs(FMobaPli& A, int32 Bloc)
{
	const float Mt = Jeu()->MatchTime;
	if (Bloc == NbTirs - 1)
	{
		if (!A.bLit) { int32 N = 0; for (const FChute& C : Chutes) { N += C.bNous; } A.Nb(N); for (FChute& C : Chutes) { if (C.bNous) { A.Nb(C.Id); FVector2D P = C.P; Lieu2(A, P); A.Q16(C.R, 1.f); float Q = C.Quand; A.R(Q); } } return; }
		const int32 N = Compte(A, 0, 300); int32 Mx = DerChute; for (int32 i = 0; i < N && A.Bon(); ++i) { FChute C; A.Nb(C.Id); Lieu2(A, C.P); A.Q16(C.R, 1.f); A.R(C.Quand); if (!A.Bon() || C.Id <= DerChute) { continue; } Mx = FMath::Max(Mx, C.Id); C.De = C.P; C.T = C.T0 = FMath::Clamp(C.Quand - Mt, 0.02f, 4.f); C.bNous = true; Chutes.Add(C); } DerChute = Mx; return;
	}
	if (!A.bLit) { int32 N = 0; for (const FBalle& X : Balles) { N += (X.Id & 3) == Bloc; } A.Nb(N); for (FBalle& X : Balles) { if ((X.Id & 3) == Bloc) { A.Nb(X.Id); FVector2D P = X.De, V = X.V; Lieu2(A, P); Lieu2(A, V); A.V(X.Mod); float Q = X.Ne; A.R(Q); } } return; }
	const int32 N = Compte(A, 0, 400); TArray<int32, TInlineAllocator<64>> Vus; int32 Mx = DerVue[Bloc];
	for (int32 i = 0; i < N && A.Bon(); ++i) { FBalle X; A.Nb(X.Id); Lieu2(A, X.De); Lieu2(A, X.V); A.V(X.Mod); A.R(X.Ne); if (!A.Bon()) { return; } Vus.Add(X.Id); if (Balles.ContainsByPredicate([&](const FBalle& Q) { return Q.Id == X.Id; }) || X.Id <= DerVue[Bloc]) { continue; } Mx = FMath::Max(Mx, X.Id); X.P = X.De + X.V * FMath::Clamp(Mt - X.Ne, 0.f, 4.f); X.Vie = 6; X.R = X.Mod ? 34 : 24; Balles.Add(X); }
	DerVue[Bloc] = FMath::Max(DerVue[Bloc], Mx); Balles.RemoveAll([&](const FBalle& X) { return (X.Id & 3) == Bloc && !Vus.Contains(X.Id); });
}
/** Vingt-huit betes : une marque pour celles qui vivent, puis leur corps, leur place et leur sens. */
void AMobaNuee::PlieFoule(FMobaPli& A, int32 Bloc)
{
	uint32 Vifs = 0; if (!A.bLit) { for (int32 k = 0; k < ParBloc; ++k) { const int32 i = Bloc * ParBloc + k; if (Foule.IsValidIndex(i) && Foule[i] && Foule[i]->bLa && !Foule[i]->bDead) { Vifs |= 1u << k; } } } A.Var(Vifs); if (!A.Bon()) { return; }
	for (int32 k = 0; k < ParBloc; ++k)
	{
		const int32 i = Bloc * ParBloc + k; AMobaBete* B = Foule.IsValidIndex(i) ? Foule[i].Get() : nullptr; if (!(Vifs >> k & 1)) { if (A.bLit && B && B->bLa && !B->bDead) { TombeIci(B); } continue; }
		uint8 S = 0, Y = 0, Co = 0, Ge = 0; uint16 Pv = 0; FVector2D P = FVector2D::ZeroVector; if (!A.bLit) { S = (uint8)(B->Sorte | (B->Grade << 5) | (B->Bouge == 3 ? 128 : 0)); P = FVector2D(B->GetActorLocation()); Y = (uint8)(FMath::RoundToInt(FRotator::ClampAxis(B->GetActorRotation().Yaw) * 256 / 360) & 255); Co = (B->NbCoups & 7) | ((B->NbGestes & 7) << 3) | (B->bInvulnerable ? 64 : 0); Ge = B->GesteQ; Pv = (uint16)FMath::Clamp(FMath::CeilToInt(B->HP / FMath::Max(1.f, B->Stats.HP) * 60000), 1, 60000); }
		A.V(S); Lieu2(A, P); A.V(Y); const uint8 Gr = (S >> 5) & 3; if (Gr) { A.V(Pv); A.V(Co); A.V(Ge); } if (!A.bLit) { continue; } if (!A.Bon()) { return; }
		while (Foule.Num() <= i) { AMobaBete* X = GetWorld()->SpawnActorDeferred<AMobaBete>(AMobaBete::StaticClass(), FTransform(FVector(0, 0, -3000))); if (!X) { return; } X->Rang = Foule.Num(); X->FinishSpawning(FTransform(FVector(0, 0, -3000))); Foule.Add(X); } B = Foule[i]; const int32 So = S & 31; const float La = Y * 360.f / 256;
		if (!B->bLa || B->bDead || B->Sorte != So || B->Grade != Gr) { if (B->bLa) { B->Range(); } B->Nait(So, Gr, Sol(P), this); B->SetActorRotation(FRotator(0, La, 0)); B->Vers = FVector2D::ZeroVector; B->NbCoups = Co & 7; B->NbGestes = (Co >> 3) & 7; B->Model->SetVisibility(true, true); }
		const FVector2D D = P - FVector2D(B->GetActorLocation()); if (D.SizeSquared() > 520 * 520) { B->SetActorLocation(Sol(P) + FVector(0, 0, 50)); B->Vers = FVector2D::ZeroVector; } else { B->Vers = D / KSuite; } B->CibleR = P; B->LacetR = La; B->PenseT = 0; B->Bouge = S & 128 ? 3 : 0; B->Level = Niveau; B->Stats.HP = 60000; B->HP = Gr ? Pv : 60000.f;
		if (!Gr) { continue; } if (B->NbCoups != (Co & 7)) { B->NbCoups = Co & 7; if (UMobaBeteAnim* An = B->Bete()) { An->Coup(0.8f, 0.05f); } } if (B->NbGestes != ((Co >> 3) & 7)) { B->NbGestes = (Co >> 3) & 7; if (UMobaBeteAnim* An = B->Bete()) { const EGeste Q = (EGeste)Ge; An->Geste(Ge < (uint8)EGeste::Nb && An->A(Q) ? Q : EGeste::Attaque, 1.0f); } }
		if (B->bInvulnerable != ((Co & 64) != 0)) { B->bInvulnerable = (Co & 64) != 0; B->Model->SetVisibility(!B->bInvulnerable, true); }
	}
}

// ================================================================= Chez le joueur
/** Une bete que le serveur ne montre plus : elle s'affaisse ici. */
void AMobaNuee::TombeIci(AMobaBete* B)
{
	B->bDead = true; B->HP = 0; B->Chute = B->Grade ? 1.5f : 0.42f; B->Tangue = FMath::RandBool() ? 1.f : -1.f; if (UMobaBeteAnim* An = B->Bete()) { An->Geste(EGeste::Mort, 1.1f); }
	if (!B->Grade) { const FVector S = Sol(FVector2D(B->GetActorLocation())); Grain(S + FVector(0, 0, 55), Img::Fumee, Pose::Face, FLinearColor(0.10f, 0.08f, 0.12f), 26, 62, 0.42f, 0.55f, 0); Grain(S + FVector(0, 0, 60), Img::Eclat, Pose::Face, FLinearColor(0.75f, 0.35f, 0.30f), 16, 30, 0.22f, 0.65f); }
}
/** Ce que les machines du terrain montrent pendant qu'elles tournent. */
void AMobaNuee::MontreMachines(float Dt)
{
	for (FMachine& X : Machines)
	{
		if (X.CD > 0) { X.CD = FMath::Max(0.f, X.CD - Dt); } if (X.Actif <= 0) { continue; } X.Actif -= Dt; X.TicT -= Dt; X.A += Dt; if (X.TicT > 0) { continue; }
		if (Terre == 0) { X.TicT = 0.25f; const float R = 420 + 620 * FMath::Min(1.f, X.A / 2.2f); for (int32 k = 0; k < 6; ++k) { const float A = X.A * 5 + k * PI / 3; Grain(Sol(X.P + Dir2(A) * R * 0.8f) + FVector(0, 0, 60), Img::Entaille, Pose::Sol, FLinearColor(1, 0.85f, 0.5f), 120, 170, 0.28f, 0.7f, 1, A); } }
		else if (Terre == 1) { X.TicT = 0.30f; FChute C; C.P = Dense(X.P, 2100); C.De = X.P; C.R = 330; C.T = C.T0 = 0.75f; C.Deg = 0; C.Qui = 0; C.Arme = -1; C.Style = 4; C.C = FLinearColor(1, 0.6f, 0.25f); Chutes.Add(C); }
		else { X.TicT = 0.5f; if (Terre == 2) { Grain(Sol(X.P) + FVector(0, 0, 14), Img::Onde, Pose::Sol, FLinearColor(0.4f, 0.95f, 0.75f), 200, 980, 0.9f, 0.45f); } }
	}
}
void AMobaNuee::AvanceMiroir(float Dt)
{
	const bool bArret = bPause && !bFinie; if (bArret != bPauseVue) { bPauseVue = bArret; GetWorldSettings()->SetTimeDilation(bArret ? 0.0005f : 1.f); } if (bArret || bFinie) { return; } Dt = FMath::Min(Dt, 0.1f); if (Boss < 0) { Temps += Dt; }
	for (FJoueur& J : Tous) { for (float& F : J.Faveur) { F = FMath::Max(0.f, F - Dt); } J.ButinT = FMath::Max(0.f, J.ButinT - Dt); } if (Defi.Genre >= 0) { Defi.T = FMath::Max(0.1f, Defi.T - Dt); } for (FCaisse& C : Caisses) { C.Vu += Dt; }
	for (AMobaBete* B : Foule)
	{
		if (!B || !B->bLa) { continue; } if (B->bDead) { Affaisse(B, Dt); continue; }
		if (B->FlashT > 0 || B->FlashV > 0) { B->FlashT = FMath::Max(0.f, B->FlashT - Dt * 5); if (FMath::Abs(B->FlashT - B->FlashV) > 0.02f || B->FlashT <= 0) { B->FlashV = B->FlashT; for (UMaterialInstanceDynamic* D : B->ModelMats) { if (D) { D->SetScalarParameterValue(TEXT("Flash"), B->FlashT * 0.5f); } } } }
		B->SlowT = 0; B->Elan = FVector2D::ZeroVector; B->PenseT += Dt; const FVector2D P(B->GetActorLocation()); FVector2D N = P; if (B->PenseT < KSuite + 0.10f) { N = P + B->Vers * Dt; } const float La = FMath::FixedTurn(B->GetActorRotation().Yaw, B->LacetR, Dt * (B->Grade ? 300 : 620)); FVector Z = Sol(N); Z.Z += 50; B->SetActorLocationAndRotation(Z, FRotator(0, La, 0));
	}
	Quadrille(); Armes(Dt); Vole(Dt); Nappent(Dt); Tombent(Dt); Traits.Append(Neufs); Neufs.Reset(); MontreMachines(Dt);
	for (FRamasse& X : Sol_)
	{
		X.T += Dt; const AMobaHero* H = X.Vers >= 0 && Tous.IsValidIndex(X.Vers) ? Tous[X.Vers].H.Get() : nullptr; if (!H || H->bDead) { continue; }
		const FVector2D D = FVector2D(H->GetActorLocation()) - X.P; const float L = D.Size(); X.Vi += 3400 * Dt; if (L > 40) { X.P += D / L * FMath::Min(X.Vi * Dt, L - 30.f); }
	}
}
void AMobaNuee::Clot(bool bG) { bFinie = true; bGagne = bG; bPause = bPauseVue = false; GetWorldSettings()->SetTimeDilation(1.f); }
FString AMobaNuee::Resume() const
{
	int32 V = 0; for (const AMobaBete* B : Foule) { V += B && B->bLa && !B->bDead; } FString L; const FMobaNueeD& T = Moba::Nuee(); if (Tous.Num()) { for (const FArme& A : Tous[0].Armes) { L += FString::Printf(TEXT(" %s%d%s"), *T.Armes[A.I].Cle.RightChop(2), A.Niv, A.bEvo ? TEXT("*") : TEXT("")); } L += FString::Printf(TEXT(" | %d outils, %d cartes a choisir, or %.0f"), Tous[0].Passifs.Num(), Tous[0].Offre.Num(), Tous[0].Or); }
	return FString::Printf(TEXT("NUEE %.0f s : niveau %d, %d en vie, %d tuees, %d au sol, %d tirs, %d des miens, pause %d, boss %d |%s"), Temps, Niveau, V, Tues, Sol_.Num(), Balles.Num(), Traits.Num(), bPause, Boss, *L);
}
