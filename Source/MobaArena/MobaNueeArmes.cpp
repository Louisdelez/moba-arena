#include "MobaNuee.h"
#include "MobaArena.h"
#include "MobaBeteAnim.h"
#include "MobaFx.h"
#include "MobaGameMode.h"
#include "MobaHero.h"
#include "MobaParticules.h"
#include "MobaPaysage.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"

namespace
{
	FVector2D Dir2(float A) { return FVector2D(FMath::Cos(A), FMath::Sin(A)); }
	float Al(float A, float B) { return FMath::FRandRange(A, B); }
	float Cap2(const FVector2D& V) { return FMath::Atan2(V.Y, V.X); }
	enum EModT : uint8 { MCouteau, MLune, MPapillon, MCorbeau, MGivre, MMagie, MPlomb, MLame, MLuciole, MBalle };
	uint8 ModDe(const FMobaArmeN& A)
	{
		const FString& C = A.De >= 0 ? Moba::Nuee().Armes[A.De].Cle : A.Cle; if (C == TEXT("a_couteaux")) { return MCouteau; } if (C == TEXT("a_lune")) { return MLune; } if (C == TEXT("a_essaim")) { return MPapillon; } if (C == TEXT("a_corbeaux")) { return MCorbeau; } if (C == TEXT("a_lance")) { return MGivre; } if (C == TEXT("s_mage")) { return MMagie; } if (C == TEXT("s_tireur")) { return MPlomb; } if (C == TEXT("s_assassin")) { return MLame; } if (C == TEXT("s_soutien")) { return MLuciole; } return MBalle;
	}
	const FLinearColor KFeuA(1.f, 0.42f, 0.10f), KGivreA(0.50f, 0.85f, 1.f), KEncreA(0.35f, 0.18f, 0.60f), KRonceA(0.36f, 0.66f, 0.22f), KBronze(1.f, 0.74f, 0.36f), KFilA(0.95f, 0.85f, 1.f);
}

// ================================================================= Valeurs
AMobaNuee::FPar AMobaNuee::Vaut(const FJoueur& J, const FArme& A) const
{
	const FMobaNueeD& T = Moba::Nuee(); FPar P; P.D = A.bEvo ? &T.Evolutions[T.Armes[A.I].Evo] : &T.Armes[A.I]; const int32 n = FMath::Clamp<int32>(A.Niv, 1, 5) - 1; const FMobaArmeN& D = *P.D; const float Zo = FMath::Max(0.4f, 1 + J.V[EBon::Zone]);
	P.Deg = D.Degats[n] * (1 + J.V[EBon::Armes]) * FMath::Max(0.1f, 1 + J.V[EBon::Degats]) * (J.Faveur[0] > 0 ? 2.f : 1.f) * (1 + 0.012f * Niveau); P.Rech = D.Recharge[n] / FMath::Max(0.3f, 1 + J.V[EBon::Hate] + (J.Faveur[1] > 0 ? 0.4f : 0.f)); P.Duree = D.Duree[n] * (1 + J.V[EBon::Duree]); P.Orbite = D.Orbite[n] * (1 + J.V[EBon::Zone] * 0.4f);
	int32 Plus = FMath::RoundToInt(J.V[EBon::Nombre]); switch (D.Geste) { case EGesteArme::Trace: case EGesteArme::Arc: case EGesteArme::Onde: case EGesteArme::Aura: Plus = 0; break; case EGesteArme::Zone: case EGesteArme::Tourelle: case EGesteArme::Aspire: case EGesteArme::Rayon: Plus /= 2; break; default: break; } P.N = FMath::RoundToInt(D.Nombre[n]) + Plus;
	switch (D.Geste) { case EGesteArme::Tir: case EGesteArme::Suiveurs: case EGesteArme::Eventail: case EGesteArme::Tourelle: P.R = D.Rayon[n] * FMath::Lerp(1.f, Zo, 0.5f); break; default: P.R = D.Rayon[n] * Zo; break; } return P;
}

// ================================================================= Toucher
float AMobaNuee::Frappe(AMobaBete* B, float Deg, int32 Qui, int32 Arme, const FVector2D& De, float Pousse, float Etourdit)
{
	if (!B || B->bDead || !B->bLa || B->bInvulnerable) { return 0; } if (Moba::Miroir()) { B->FlashT = FMath::Max(B->FlashT, 0.22f); return 0; } FJoueur* J = Tous.IsValidIndex(Qui) ? &Tous[Qui] : nullptr; bool bCrit = false; if (J && J->V[EBon::Critique] > 0 && FMath::FRand() < J->V[EBon::Critique]) { Deg *= 1.8f; bCrit = true; } Deg *= Al(0.93f, 1.07f);
	B->HP -= Deg; B->FlashT = bCrit ? 0.42f : 0.24f; B->bEcran = true; if (J) { J->Donne += Deg; if (J->Armes.IsValidIndex(Arme)) { J->Armes[Arme].Donne += Deg; } } DegatsT += Deg; if (B->Grade) { B->TexteS += Deg; }
	if (Pousse > 0 || Etourdit > 0) { const float K = B->Grade == 0 ? 1.f : (B->Grade == 3 ? 0.f : 0.18f); if (Pousse > 0 && K > 0) { FVector2D V = (FVector2D(B->GetActorLocation()) - De).GetSafeNormal(); if (V.IsNearlyZero()) { V = Dir2(FMath::FRand() * 6.28f); } B->Elan += V * Pousse * 7 * K; } if (Etourdit > 0 && K > 0) { B->StunT = FMath::Max(B->StunT, Etourdit * (B->Grade ? 0.35f : 1.f)); } }
	if (B->HP <= 0) { Tombe(B, Qui); if (J && J->Armes.IsValidIndex(Arme) && J->Armes[Arme].bEvo && Moba::Nuee().Armes[J->Armes[Arme].I].Geste == EGesteArme::Ronde && Traits.Num() < 200) { FTrait T; T.P = FVector2D(B->GetActorLocation()); T.V = Dir2(FMath::FRand() * 6.28f) * 500; T.Genre = 3; T.Mod = MCorbeau; const FPar P = Vaut(*J, J->Armes[Arme]); T.R = P.R; T.Deg = P.Deg * 0.7f; T.Vie = 2.2f; T.Vol = 1100; T.Qui = (int8)Qui; T.Arme = (int8)Arme; if (FMath::FRand() < 0.35f) { Neufs.Add(T); } } } return Deg;
}
void AMobaNuee::Eclat(const FVector2D& P, float R, float Deg, int32 Qui, int32 Arme, float Pousse, float Etourdit) { Autour(P, R, [&](AMobaBete* B) { Frappe(B, Deg, Qui, Arme, P, Pousse, Etourdit); }); }
int32 AMobaNuee::PlusPres(const FVector2D& P, float R, int32) const { float Mi = 1e12f; int32 I = -1; const_cast<AMobaNuee*>(this)->Autour(P, R, [&](AMobaBete* B) { const float D = FVector2D::DistSquared(P, FVector2D(B->GetActorLocation())); if (D < Mi && !B->bInvulnerable) { Mi = D; I = B->Rang; } }); return I; }
int32 AMobaNuee::Proie(const FVector2D& P, float R, bool bBlesse) const
{
	int32 I = -1, n = 0; float Mi = 1e12f; const_cast<AMobaNuee*>(this)->Autour(P, R, [&](AMobaBete* B) { if (B->bInvulnerable) { return; } ++n; if (bBlesse) { const float V = B->HP / FMath::Max(1.f, B->Stats.HP) + Al(0.f, 0.5f); if (V < Mi) { Mi = V; I = B->Rang; } } else if (FMath::RandHelper(n) == 0) { I = B->Rang; } }); return I;
}
FVector2D AMobaNuee::Dense(const FVector2D& P, float R) const
{
	int32 Mx = -1; FVector2D O = P + Dir2(FMath::FRand() * 6.28f) * R * 0.5f; for (int32 e = 0; e < 7; ++e) { const int32 I = Proie(P, R, false); if (I < 0) { return O; } const FVector2D Q(Foule[I]->GetActorLocation()); int32 n = 0; const_cast<AMobaNuee*>(this)->Autour(Q, 210, [&](AMobaBete* B) { n += B->Grade ? 5 : 1; }); if (n > Mx) { Mx = n; O = Q; } } return O;
}

// ================================================================= Declencher
void AMobaNuee::Armes(float Dt)
{
	for (int32 q = 0; q < Tous.Num(); ++q)
	{
		Pour_(q); FJoueur& J = Tous[q]; AMobaHero* H = J.H.Get(); if (!H || H->bDead) { continue; } const FVector2D P(H->GetActorLocation()); const FVector2D Ve(H->GetVelocity()); FVector2D Bouge_ = P - J.Avant; if (J.Avant.IsNearlyZero() || Bouge_.Size() > 600) { Bouge_ = FVector2D::ZeroVector; } J.Avant = P; J.PasT += Bouge_.Size();
		for (int32 i = 0; i < J.Armes.Num(); ++i)
		{
			FArme& A = J.Armes[i]; const FPar V = Vaut(J, A); A.CD -= Dt;
			if (V.D->Geste == EGesteArme::Orbite) { A.A += Dt * (A.bEvo ? 2.9f : 2.5f); for (int32 k = 0; k < V.N; ++k) { const FVector2D Q = P + Dir2(A.A + k * 2 * PI / V.N) * V.Orbite; Autour(Q, V.R, [&](AMobaBete* B) { if (B->Mord[q & 3] > 0) { return; } B->Mord[q & 3] = V.Rech; Frappe(B, V.Deg, q, i, P, 30); }); } continue; }
			if (A.CD > 0) { continue; } A.CD = FMath::Max(A.CD + V.Rech, 0.03f); Declenche(q, i, V);
		}
	}
	Pour_(0);
}
void AMobaNuee::Declenche(int32 q, int32 i, const FPar& V)
{
	FJoueur& J = Tous[q]; FArme& A = J.Armes[i]; const FMobaArmeN& D = *V.D; const AMobaHero* H = J.H.Get(); const FVector2D P(H->GetActorLocation()); const FLinearColor Ac = H->Def().Accent; const FVector Pz = Sol(P); auto Vise = [&](float R, FVector2D& O) { const int32 I = PlusPres(P, R); if (I < 0) { O = FVector2D(H->GetActorForwardVector()); return false; } O = (FVector2D(Foule[I]->GetActorLocation()) - P).GetSafeNormal(); return true; };
	auto Lance = [&](const FVector2D& De, const FVector2D& Vers, uint8 Ge, float Vi, float Portee, float Deg) -> FTrait& { FTrait T; T.P = De; T.V = Vers * Vi; T.R = V.R; T.Deg = Deg; T.Genre = Ge; T.Mod = ModDe(D); T.Vie = Portee / FMath::Max(50.f, Vi); T.Cap = Cap2(Vers); T.Qui = (int8)q; T.Arme = (int8)i; T.Vol = Vi; T.Perce = 1; return Traits.Add_GetRef(T); };
	FVector2D O; const float Dg = V.Deg; switch (D.Geste)
	{
	case EGesteArme::Tir: { if (!Vise(D.Portee, O)) { A.CD = 0.12f; return; } for (int32 k = 0; k < V.N; ++k) { const float An = (k - (V.N - 1) * 0.5f) * (D.bClasse || D.De >= 0 ? 6.f : 9.f) + Al(-1.5f, 1.5f); FTrait& T = Lance(P + O * 30, O.GetRotated(An), 0, D.Vitesse * Al(0.96f, 1.04f), D.Portee, Dg); T.Perce = D.bPerce ? 4 : 1; } Moba::Sound(this, TEXT("Nu_lame"), Pz, 0.10f, Al(0.97f, 1.1f)); break; }
	case EGesteArme::Eventail: { if (!Vise(D.Portee + 60, O)) { A.CD = 0.12f; return; } const bool bRond = D.Angle > 300; for (int32 k = 0; k < V.N; ++k) { const float An = bRond ? k * 360.f / V.N : (k - (V.N - 1) * 0.5f) * D.Angle / FMath::Max(1, V.N - 1); FTrait& T = Lance(P, O.GetRotated(An), bRond ? 2 : 0, D.Vitesse, D.Portee, Dg); T.Perce = bRond ? 99 : 2; } Moba::Sound(this, bRond ? TEXT("Nu_retour") : TEXT("Nu_lame"), Pz, 0.12f, Al(0.97f, 1.1f)); break; }
	case EGesteArme::Traverse: { if (!Vise(D.Portee, O) && !D.bRond) { A.CD = 0.12f; return; } for (int32 k = 0; k < V.N; ++k) { const float An = D.bRond ? k * 360.f / V.N : (k - (V.N - 1) * 0.5f) * 13.f; FTrait& T = Lance(P + O * 20, O.GetRotated(An), 0, D.Vitesse, D.Portee, Dg); T.Perce = 99; T.Eclate = D.bEclate ? 210.f : 0.f; } Moba::Sound(this, TEXT("Nu_trait"), Pz, 0.10f, Al(0.97f, 1.1f)); break; }
	case EGesteArme::Retour: { Vise(1100, O); for (int32 k = 0; k < V.N; ++k) { const float An = V.N > 3 ? k * 360.f / V.N : (k - (V.N - 1) * 0.5f) * 38.f; FTrait& T = Lance(P, O.GetRotated(An), 2, D.Vitesse, D.Portee * (1 + J.V[EBon::Zone] * 0.4f), Dg); T.Perce = 99; T.Eclate = A.bEvo ? -1.f : 0.f; } Moba::Sound(this, TEXT("Nu_retour"), Pz, 0.15f, 0.9f); break; }
	case EGesteArme::Suiveurs: { if (PlusPres(P, D.Portee) < 0) { A.CD = 0.15f; return; } for (int32 k = 0; k < V.N && Traits.Num() < 240; ++k) { FTrait& T = Lance(P, Dir2(k * 2 * PI / V.N + Al(-0.4f, 0.4f)), 1, D.Vitesse, D.Vitesse * 2.6f, Dg); T.Eclate = D.bEclate ? 120.f * (1 + J.V[EBon::Zone]) : 0.f; T.Proie = Proie(P, D.Portee, false); if (D.bEclate) { T.R = 40; } } break; }
	case EGesteArme::Ronde: { if (PlusPres(P, D.Portee) < 0) { A.CD = 0.15f; return; } for (int32 k = 0; k < V.N && Traits.Num() < 240; ++k) { FTrait& T = Lance(P + Dir2(k * 2 * PI / V.N) * 70, Dir2(k * 2 * PI / V.N), 3, 1050, 1050 * 2.4f, Dg); T.Proie = Proie(P, D.Portee, true); } Moba::Sound(this, TEXT("Nu_corbeau"), Pz, 0.10f, 0.8f); break; }
	case EGesteArme::Foudre:
		for (int32 k = 0; k < V.N; ++k) { int32 I = Proie(P, D.Portee, false); if (I < 0) { A.CD = 0.2f; break; } FVector2D Q(Foule[I]->GetActorLocation()); MobaFlux::Foudre(this, Sol(Q) + FVector(Al(-160, 160), Al(-160, 160), 780), Sol(Q), KFilA); Grain(Sol(Q) + FVector(0, 0, 10), Img::Fissure, Pose::Sol, FLinearColor(0.6f, 0.75f, 1), V.R * 0.6f, V.R * 0.75f, 0.5f, 0.7f, 1, FMath::FRand() * 6); Eclat(Q, V.R, Dg, q, i, 0, 0.12f); for (int32 c = 0; c < D.Chaine; ++c) { const int32 N = Proie(Q, 480, false); if (N < 0) { break; } const FVector2D Q2(Foule[N]->GetActorLocation()); MobaFlux::Foudre(this, Sol(Q) + FVector(0, 0, 80), Sol(Q2) + FVector(0, 0, 70), KFilA); Frappe(Foule[N], Dg * 0.6f, q, i, Q); Q = Q2; } }
		Moba::Sound(this, TEXT("Nu_foudre"), Pz, 0.16f, Al(1.f, 1.2f)); break;
	case EGesteArme::Trace: { if (J.PasT < 70) { A.CD = 0.05f; return; } J.PasT = 0; FNappe X; X.P = P; X.R = V.R; X.Deg = Dg; X.Dure = V.Duree; X.Cadence = 0.45f; X.Genre = 0; X.Qui = (int8)q; X.Arme = (int8)i; X.Eclate = D.bEclate ? 1.f : 0.f; Nappes.Add(X); break; }
	case EGesteArme::Zone: { if (PlusPres(P, D.Portee) < 0) { A.CD = 0.2f; return; } for (int32 k = 0; k < V.N; ++k) { FNappe X; X.P = Dense(P, D.Portee); X.R = V.R; X.Deg = Dg; X.Dure = V.Duree; X.Cadence = 0.5f; X.Genre = 1; X.Ral = D.Ralentit; X.Vie = D.Vie; X.Qui = (int8)q; X.Arme = (int8)i; X.A = FMath::FRand() * 6; Nappes.Add(X); for (int32 r = 0; r < 12; ++r) { const FVector2D Q = X.P + Dir2(r * 0.52f) * X.R * Al(0.3f, 0.95f); Grain(Sol(Q) + FVector(0, 0, 10), Img::Feuille, Pose::Face, KRonceA, 14, 5, 0.6f, 0.9f, 0); } } Moba::Sound(this, TEXT("Nu_ronces"), Pz, 0.16f, 1.f); break; }
	case EGesteArme::Onde: for (int32 k = 0; k < V.N; ++k) { FChute C; C.P = P; C.R = V.R; C.T = C.T0 = 0.02f + 0.24f * k; C.Deg = Dg; C.Pousse = D.Pousse; C.Etourdit = D.Etourdit; C.Qui = (int8)q; C.Arme = (int8)i; C.bSuit = true; C.Style = 0; C.C = D.bClasse || D.De >= 16 ? Ac : KBronze; Chutes.Add(C); } break;
	case EGesteArme::Bombe: { if (PlusPres(P, D.Portee) < 0) { A.CD = 0.2f; return; } for (int32 k = 0; k < V.N; ++k) { FChute C; C.De = P; C.P = k == 0 ? Dense(P, D.Portee) : FVector2D(P + Dir2(FMath::FRand() * 6.28f) * Al(200, D.Portee)); if (k) { const int32 I = Proie(P, D.Portee, false); if (I >= 0) { C.P = FVector2D(Foule[I]->GetActorLocation()); } } C.R = V.R; C.T = C.T0 = (A.bEvo ? 0.55f : 0.60f) + 0.09f * k; C.Deg = Dg; C.Pousse = 60; C.Qui = (int8)q; C.Arme = (int8)i; C.Style = A.bEvo ? 2 : 1; C.C = KFeuA; Chutes.Add(C); } break; }
	case EGesteArme::Tourelle: for (int32 k = 0; k < V.N; ++k) { FNappe X; X.P = FVector2D(Pres(P + Dir2(k * 2 * PI / V.N + FMath::FRand()) * 150, 500)); X.R = V.R; X.Deg = Dg; X.Dure = V.Duree; X.Cadence = D.Cadence / FMath::Max(0.4f, 1 + J.V[EBon::Hate]); X.Portee = D.Portee; X.Genre = 3; X.Qui = (int8)q; X.Arme = (int8)i; Nappes.Add(X); Grain(Sol(X.P) + FVector(0, 0, 20), Img::Poussiere, Pose::Face, FLinearColor(0.4f, 0.33f, 0.25f), 30, 70, 0.4f, 0.5f, 0); } Moba::Sound(this, TEXT("Nu_automate"), Pz, 0.12f, 1.f); break;
	case EGesteArme::Arc:
	{
		if (!Vise(V.R * 1.25f, O)) { A.CD = 0.10f; return; } const float An = FMath::Cos(FMath::DegreesToRadians(FMath::Min(D.Angle, 359.f) * 0.5f)); const bool bRond = D.Angle > 300; int32 n = 0; for (int32 k = 0; k < (D.De >= 16 ? V.N : 1); ++k) { Autour(P, V.R, [&](AMobaBete* B) { if (!bRond && FVector2D::DotProduct((FVector2D(B->GetActorLocation()) - P).GetSafeNormal(), O) < An) { return; } Frappe(B, Dg, q, i, P, 45); ++n; }); } if (D.Vie > 0) { Rend(q, FMath::Min(n, 8) * D.Vie * 1.5f, false); }
		const FLinearColor C = D.bClasse || D.De >= 16 ? Ac : FLinearColor(0.85f, 0.92f, 0.80f); const int32 Nb = bRond ? 7 : 3; for (int32 k = 0; k < Nb; ++k) { const FVector2D W = bRond ? Dir2(A.A + k * 2 * PI / Nb) : O.GetRotated((k - 1) * D.Angle * 0.30f); Grain(Pz + FVector(W * V.R * 0.62f, 75), Img::Entaille, Pose::Sol, C, V.R * 0.34f, V.R * 0.46f, 0.18f + 0.03f * k, 0.44f, 1, Cap2(W) + PI / 2); } A.A += 0.6f; Moba::Sound(this, TEXT("Nu_faux"), Pz, 0.16f, Al(0.85f, 1.05f)); break;
	}
	case EGesteArme::Aspire: { if (PlusPres(P, D.Portee) < 0) { A.CD = 0.2f; return; } for (int32 k = 0; k < V.N; ++k) { FNappe X; X.P = Dense(P, D.Portee); X.R = V.R; X.Deg = Dg; X.Dure = V.Duree; X.Genre = 2; X.Qui = (int8)q; X.Arme = (int8)i; Nappes.Add(X); } break; }
	case EGesteArme::Aura: Autour(P, V.R, [&](AMobaBete* B) { Frappe(B, Dg, q, i, P); if (D.Ralentit > 0) { B->Ralentit(D.Ralentit, 0.6f); } }); break;
	case EGesteArme::Rayon: { FNappe X; X.P = P; X.R = V.R; X.Deg = Dg; X.Dure = V.Duree; X.Genre = 4; X.Eclate = (float)V.N; X.Portee = D.Portee; Vise(D.Portee, O); X.A = Cap2(O); X.Qui = (int8)q; X.Arme = (int8)i; Nappes.Add(X); Moba::Sound(this, TEXT("Nu_rayon"), Pz, 0.18f, 1.f); break; }
	default: break;
	}
}

// ================================================================= Ce qui vole
void AMobaNuee::Vole(float Dt)
{
	for (int32 i = Traits.Num() - 1; i >= 0; --i)
	{
		FTrait& T = Traits[i]; Pour_(T.Qui); T.T += Dt; T.Vie -= Dt; const AMobaHero* H = Tous.IsValidIndex(T.Qui) ? Tous[T.Qui].H.Get() : nullptr; bool bFin = !H || (T.Genre != 2 && T.Vie <= 0); if (bFin && H && T.Eclate > 0 && T.Genre == 0) { Eclat(T.P, T.Eclate, T.Deg * 0.6f, T.Qui, T.Arme, 0, 0.3f); Grain(Sol(T.P) + FVector(0, 0, 60), Img::Eclat, Pose::Face, KGivreA, T.Eclate * 0.4f, T.Eclate * 0.9f, 0.3f, 0.8f); }
		if (!bFin && (T.Genre == 1 || T.Genre == 3))
		{
			AMobaBete* B = Foule.IsValidIndex(T.Proie) ? Foule[T.Proie].Get() : nullptr; if (!B || !B->bLa || B->bDead) { T.Proie = Proie(T.P, 700, T.Genre == 3); B = Foule.IsValidIndex(T.Proie) ? Foule[T.Proie].Get() : nullptr; if (!B) { T.Vie -= Dt * 2; } } if (B) { const FVector2D W = (FVector2D(B->GetActorLocation()) - T.P).GetSafeNormal(); const float K = 1 - FMath::Exp(-Dt * (3 + T.T * 9)); T.V = FMath::Lerp(T.V.GetSafeNormal(), W, K).GetSafeNormal() * T.Vol; }
		}
		else if (!bFin && T.Genre == 2)
		{
			const float De = 0.62f; if (!T.bRetour) { T.V = T.V.GetSafeNormal() * T.Vol * FMath::Max(0.06f, 1.45f * (1 - T.T / De)); if (T.T >= De) { T.bRetour = true; T.Touches.Reset(); } } else { const FVector2D W = FVector2D(H->GetActorLocation()) - T.P; const float L = W.Size(); T.V = W.GetSafeNormal() * FMath::Min(T.Vol * 1.5f, (T.T - De) * T.Vol * 3.2f); if (L < FMath::Max(60.f, T.V.Size() * Dt) || T.T > 4) { bFin = true; } if (T.Eclate < 0) { T.R += Dt * 60; } }
		}
		if (!bFin)
		{
			const FVector2D Pas = T.V * Dt; const int32 Nb = FMath::Clamp(FMath::CeilToInt32(Pas.Size() / (T.R + 34)), 1, 8); const FMobaArmeN* D = nullptr; if (Tous[T.Qui].Armes.IsValidIndex(T.Arme)) { const FArme& A = Tous[T.Qui].Armes[T.Arme]; const FMobaNueeD& Nd = Moba::Nuee(); D = A.bEvo ? &Nd.Evolutions[Nd.Armes[A.I].Evo] : &Nd.Armes[A.I]; }
			for (int32 k = 0; k < Nb && !bFin; ++k)
			{
				T.P += Pas / Nb; const FVector2D P = T.P; AMobaBete* Vu = nullptr; Autour(P, T.R, [&](AMobaBete* B) { if (bFin || T.Touches.Contains((int16)B->Rang)) { return; } if (T.Genre == 3 && B->Rang != T.Proie && T.T < 0.25f) { return; } T.Touches.Add((int16)B->Rang); Vu = B; if ((T.Genre == 1 && T.Eclate > 0) || T.Genre == 3) { bFin = true; return; } Frappe(B, T.Deg, T.Qui, T.Arme, P - T.V * 0.02f, T.Genre == 0 && T.Perce < 50 ? 14.f : 0.f, D ? D->Etourdit : 0.f); if (D && D->Vie > 0) { Rend(T.Qui, D->Vie * 3, D->bEquipe); } if (--T.Perce <= 0 && T.Genre != 2) { bFin = true; } });
				if (Vu) { const FVector Z = Sol(P) + FVector(0, 0, 75); if (T.Mod == MPlomb || T.Mod == MCouteau || T.Mod == MLame || T.Mod == MBalle) { Grain(Z, Img::Eclat, Pose::Face, FLinearColor(1, 0.8f, 0.5f), 10, 22, 0.12f, 0.6f); } if (bFin && ((T.Genre == 1 && T.Eclate > 0) || T.Genre == 3)) { const float R = T.Genre == 3 ? T.R : T.Eclate; Eclat(P, R, T.Deg, T.Qui, T.Arme, 20, 0); Grain(Z, T.Genre == 3 ? Img::Plume : Img::Etoile, Pose::Face, T.Genre == 3 ? FLinearColor(0.10f, 0.09f, 0.14f) : KFilA, R * 0.35f, R * 0.8f, 0.28f, 0.75f, T.Genre == 3 ? 0.f : 1.f, FMath::FRand() * 6); } }
			}
			if (T.P.Size() > Zone(0).R + 900) { bFin = true; }
		}
		if (bFin) { Traits.RemoveAtSwap(i); }
	}
	Pour_(0);      // Les tirs d'en face
	for (int32 i = Balles.Num() - 1; i >= 0; --i)
	{
		FBalle& X = Balles[i]; X.P += X.V * Dt; X.Vie -= Dt; bool bFin = X.Vie <= 0 || (X.Mod == 0 && Bouche(X.P)); if (!Moba::Miroir()) { for (const FJoueur& J : Tous) { AMobaHero* H = J.H.Get(); if (bFin || !H || H->bDead || FVector2D::DistSquared(FVector2D(H->GetActorLocation()), X.P) > FMath::Square(X.R + H->Radius() * 0.75f)) { continue; } const FMobaParle Pa; FMobaHit Q; Q.Damage = X.Deg; Q.bMagic = X.Mod == 1; Recu[3] += H->TakeHit(LeBoss(), Q); MobaFlux::Impact(this, 0, Sol(X.P) + FVector(0, 0, 80), FVector(X.V.GetSafeNormal(), 0), FLinearColor(1, 0.3f, 0.2f), 0.6f); bFin = true; } } if (bFin) { Balles.RemoveAtSwap(i); }
	}
}
// ================================================================= Ce qui dure
void AMobaNuee::Nappent(float Dt)
{
	for (int32 i = Nappes.Num() - 1; i >= 0; --i)
	{
		FNappe& X = Nappes[i]; Pour_(X.Qui); X.T += Dt; X.Tic -= Dt; const AMobaHero* H = Tous.IsValidIndex(X.Qui) ? Tous[X.Qui].H.Get() : nullptr; const int32 q = X.Qui, a = X.Arme; switch (X.Genre)
		{
		case 0: if (X.Tic <= 0) { X.Tic = X.Cadence; Autour(X.P, X.R, [&](AMobaBete* B) { if (B->Flaque[q & 3] > 0) { return; } B->Flaque[q & 3] = X.Cadence * 0.9f; Frappe(B, X.Deg, q, a, X.P); }); } break;
		case 1: if (X.Tic <= 0) { X.Tic = X.Cadence; int32 n = 0; Autour(X.P, X.R, [&](AMobaBete* B) { B->Ralentit(X.Ral, 0.7f); Frappe(B, X.Deg, q, a, X.P); ++n; }); if (X.Vie > 0) { Rend(q, FMath::Min(n, 6) * X.Vie, false); } } break;
		case 2: Autour(X.P, X.R * 1.7f, [&](AMobaBete* B) { if (B->Grade == 3) { return; } const FVector2D D = X.P - FVector2D(B->GetActorLocation()); if (D.Size() > 40) { B->Elan += D.GetSafeNormal() * (B->Grade ? 700 : 2300) * Dt; } }); break;
		case 3: if (X.Tic <= 0) { const int32 I = PlusPres(X.P, X.Portee); if (I < 0) { X.Tic = 0.15f; break; } X.Tic = X.Cadence; const FVector2D V = (FVector2D(Foule[I]->GetActorLocation()) - X.P).GetSafeNormal(); X.A = Cap2(V); FTrait T; T.P = X.P + V * 40; T.V = V * 1700; T.R = X.R; T.Deg = X.Deg; T.Vie = X.Portee / 1700; T.Mod = MBalle; T.Cap = X.A; T.Qui = X.Qui; T.Arme = X.Arme; Traits.Add(T); Grain(Sol(X.P) + FVector(V * 48, 78), Img::Eclat, Pose::Face, FLinearColor(1, 0.8f, 0.45f), 12, 20, 0.07f, 0.8f); } break;
		case 4:
			if (!H || H->bDead) { X.T = X.Dure + 1; break; } X.P = FVector2D(H->GetActorLocation()); X.A += Dt * 1.05f; if (X.Tic <= 0) { X.Tic = 0.2f; const int32 Nb = FMath::Max(1, (int32)X.Eclate); for (int32 k = 0; k < Nb; ++k) { const FVector2D V = Dir2(X.A + k * 2 * PI / Nb); Autour(X.P + V * X.Portee * 0.5f, X.Portee * 0.5f + 40, [&](AMobaBete* B) { const FVector2D D = FVector2D(B->GetActorLocation()) - X.P; const float L = FVector2D::DotProduct(D, V); if (L > 0 && L < X.Portee + B->Radius() && FMath::Abs(FVector2D::CrossProduct(D, V)) < X.R * 0.7f + B->Radius()) { Frappe(B, X.Deg, q, a, X.P); } }); } } break;
		default: break;
		}
		if (X.T < X.Dure) { continue; } const FNappe Y = X; Nappes.RemoveAtSwap(i);
		if (Y.Genre == 2) { Eclat(Y.P, Y.R, Y.Deg, q, a, 0, 0); MobaFlux::Onde(this, 0, Sol(Y.P), Y.R, KEncreA); Grain(Sol(Y.P) + FVector(0, 0, 50), Img::Fumee, Pose::Face, FLinearColor(0.05f, 0.03f, 0.09f), Y.R * 0.35f, Y.R * 0.9f, 0.5f, 0.75f, 0); Moba::Sound(this, TEXT("Nu_encre"), Sol(Y.P), 0.18f, 1.f); }
		else if (Y.Genre == 0 && Y.Eclate > 0) { Eclat(Y.P, Y.R, Y.Deg * 2, q, a, 0, 0); for (int32 k = 0; k < 4; ++k) { Grain(Sol(Y.P + Dir2(FMath::FRand() * 6) * Y.R * 0.4f) + FVector(0, 0, 30), Img::Flamme, Pose::Dresse, KFeuA, 55, 90, 0.35f, 0.8f); } }
	}
	Pour_(0);
}
// ================================================================= Ce qui tombe

void AMobaNuee::Tombent(float Dt)
{
	for (int32 i = Chutes.Num() - 1; i >= 0; --i)
	{
		FChute& X = Chutes[i]; Pour_(X.bNous ? 0 : X.Qui); X.T -= Dt; if (X.bSuit && Tous.IsValidIndex(X.Qui) && Tous[X.Qui].H.IsValid()) { X.P = FVector2D(Tous[X.Qui].H->GetActorLocation()); } if (X.T > 0) { continue; } const FChute C = X; Chutes.RemoveAtSwap(i); const FVector Z = Sol(C.P);
		if (C.bNous)
		{
			if (!Moba::Miroir()) { for (const FJoueur& J : Tous) { AMobaHero* H = J.H.Get(); if (H && !H->bDead && FVector2D::DistSquared(FVector2D(H->GetActorLocation()), C.P) < FMath::Square(C.R + H->Radius() * 0.4f)) { const FMobaParle Pa; FMobaHit Q; Q.Damage = C.Deg; Q.bMagic = true; Q.SlowPct = 0.25f; Q.SlowDur = 0.8f; Recu[2] += H->TakeHit(LeBoss(), Q); } } }
			Grain(Z + FVector(0, 0, 12), Img::Fissure, Pose::Sol, FLinearColor(1, 0.34f, 0.12f), C.R * 0.7f, C.R * 0.85f, 0.45f, 0.75f, 1, FMath::FRand() * 6); for (int32 k = 0; k < 4; ++k) { Grain(Z + FVector(Dir2(FMath::FRand() * 6) * C.R * 0.5f, 30), Img::Fumee, Pose::Face, FLinearColor(0.12f, 0.08f, 0.07f), 35, 80, 0.5f, 0.45f, 0); } Moba::Sound(this, TEXT("Nu_bombe"), Z, C.R > 300 ? 0.45f : 0.18f, Al(0.9f, 1.1f)); continue;
		}
		Eclat(C.P, C.R, C.Deg, C.Qui, C.Arme, C.Pousse, C.Etourdit);
		if (C.Style == 0) { Grain(Z + FVector(0, 0, 22), Img::Onde, Pose::Sol, C.C, C.R * 0.25f, C.R * 1.02f, 0.34f, 0.50f); Grain(Z + FVector(0, 0, 16), Img::Cercle, Pose::Sol, C.C, C.R * 0.3f, C.R, 0.30f, 0.45f); Moba::Sound(this, TEXT("Nu_onde"), Z, 0.12f, 1.05f); }
		else { Grain(Z + FVector(0, 0, 14), Img::Fissure, Pose::Sol, C.C, C.R * 0.6f, C.R * 0.8f, 0.45f, 0.6f, 1, FMath::FRand() * 6); for (int32 k = 0; k < 5; ++k) { const FVector2D W = Dir2(k * 1.26f + FMath::FRand()) * C.R * 0.45f; Grain(Z + FVector(W, 40), Img::Flamme, Pose::Dresse, C.C, C.R * 0.15f, C.R * 0.26f, Al(0.22f, 0.36f), 0.5f); Grain(Z + FVector(W * 1.2f, 45), Img::Fumee, Pose::Face, FLinearColor(0.10f, 0.08f, 0.07f), C.R * 0.2f, C.R * 0.42f, 0.55f, 0.42f, 0); } Moba::Sound(this, TEXT("Nu_bombe"), Z, C.Style == 1 ? 0.16f : 0.26f, Al(0.95f, 1.15f)); }
	}
	Pour_(0);
}

// ================================================================= Montrer
void AMobaNuee::Grain(const FVector& P, int32 Image_, int32 Pose_, const FLinearColor& C, float T0, float T1, float Vie, float Opac, float Add, float Rot, float Tour) const
{
	AMobaParticules* Pa = AMobaParticules::Get(this); if (!Pa) { return; } FMobaGrain G; G.P = P; G.Image = Image_; G.Pose = Pose_; G.C = C; G.T0 = T0; G.T1 = T1; G.Vie = Vie; G.Opac = Opac * Voile_; G.Add = Add; G.Rot = Rot; G.Tour = Tour; if (Pose_ == Pose::Sol) { const AMobaParticules::FDoux Do(Pa); Pa->Jette(G); } else { Pa->Jette(G); }
}
void AMobaNuee::Met(const TCHAR* Modele, const FVector& P, const FRotator& R, float K) { Lots.FindOrAdd(FName(Modele)).T.Emplace(R, P, FVector(K)); }
void AMobaNuee::Flusse()
{
	for (auto& X : Lots)
	{
		FLot& L = X.Value; TObjectPtr<UInstancedStaticMeshComponent>& C = LotsC.FindOrAdd(X.Key); if (!C) { FString Nom_ = X.Key.ToString(); int32 Teinte = -1; if (int32 q; Nom_.FindChar(TCHAR(35), q)) { Teinte = FCString::Atoi(*Nom_.Mid(q + 1)); Nom_.LeftInline(q); } UStaticMesh* S = Moba::Mesh(Nom_); if (!S) { L.T.Reset(); continue; } C = NewObject<UInstancedStaticMeshComponent>(this); C->SetStaticMesh(S); C->SetupAttachment(RootComponent); C->SetMobility(EComponentMobility::Movable); C->SetCollisionEnabled(ECollisionEnabled::NoCollision); C->SetCanEverAffectNavigation(false); C->SetRenderCustomDepth(true); C->SetCustomDepthStencilValue(1); C->SetCastShadow(false); C->RegisterComponent(); if (Teinte >= 0) { static const FLinearColor Te[3] = { FLinearColor(0.10f, 0.42f, 1.0f), FLinearColor(0.08f, 0.80f, 0.42f), FLinearColor(0.72f, 0.22f, 1.0f) }; if (UMaterialInstanceDynamic* D = C->CreateDynamicMaterialInstance(0)) { D->SetVectorParameterValue(TEXT("TeamColor"), Te[Teinte % 3]); } } }
		if (L.T.Num() == 0 && L.Vu == 0) { continue; } const int32 N = C->GetInstanceCount(); if (L.T.Num() == N && N > 0) { C->BatchUpdateInstancesTransforms(0, L.T, true, true, true); } else { C->ClearInstances(); if (L.T.Num()) { C->AddInstances(L.T, false, true); } } L.Vu = L.T.Num(); L.T.Reset();
	}
}
/** Cinq meneurs marchent et un frappe, pour chaque sorte : toute la foule les imite. */
void AMobaNuee::Habille(AMobaBete* B)
{
	if (!FApp::CanEverRender() || !B->bCorps || !B->Corps) { return; } if (B->Grade) { if (B->Corps->LeaderPoseComponent.IsValid()) { B->Corps->SetLeaderPoseComponent(nullptr); } B->Corps->VisibilityBasedAnimTickOption = EVisibilityBasedAnimTickOption::OnlyTickPoseWhenRendered; B->Corps->SetComponentTickEnabled(true); if (!B->Corps->GetAnimInstance()) { B->Corps->SetAnimInstanceClass(UMobaBeteAnim::StaticClass()); } if (UMobaBeteAnim* An = B->Bete()) { FString Co; UMobaBeteAnim::Corps(TEXT("SM_") + B->Corps->GetSkeletalMeshAsset()->GetName().RightChop(3), Co); An->Prepare(Co); } return; }
	const int32 K = B->Bouge == 3 ? 5 : B->Rang % 5, Cle = B->Sorte * 6 + K; int32* M_ = MeneurDe.Find(Cle); if (!M_)
	{
		USkeletalMeshComponent* C = NewObject<USkeletalMeshComponent>(this); C->SetupAttachment(RootComponent); C->SetCollisionEnabled(ECollisionEnabled::NoCollision); C->VisibilityBasedAnimTickOption = EVisibilityBasedAnimTickOption::AlwaysTickPoseAndRefreshBones; C->SetSkeletalMeshAsset(B->Corps->GetSkeletalMeshAsset()); C->SetAnimInstanceClass(UMobaBeteAnim::StaticClass()); C->SetWorldScale3D(FVector(B->BaseScale)); C->SetVisibility(false); C->SetCastShadow(false); C->RegisterComponent();
		if (UMobaBeteAnim* An = Cast<UMobaBeteAnim>(C->GetAnimInstance())) { FString Co; UMobaBeteAnim::Corps(TEXT("SM_") + C->GetSkeletalMeshAsset()->GetName().RightChop(3), Co); An->Prepare(Co); An->Force = K == 5 ? B->Vit * 0.3f : B->Vit; An->Decale(K * 0.2f + B->Sorte * 0.07f); } M_ = &MeneurDe.Add(Cle, Meneurs.Add(C));
	}
	USkeletalMeshComponent* L = Meneurs[*M_]; if (B->Corps->LeaderPoseComponent.Get() == L) { return; } if (B->Corps->GetAnimInstance()) { B->Corps->SetAnimInstanceClass(nullptr); B->Corps->SetComponentTickEnabled(false); B->Corps->SetCastShadow(true); } B->Corps->VisibilityBasedAnimTickOption = EVisibilityBasedAnimTickOption::AlwaysTickPoseAndRefreshBones; B->Corps->SetLeaderPoseComponent(L);
}
void AMobaNuee::Anime(float Dt)
{
	MeneurT -= Dt; if (MeneurT <= 0) { MeneurT = 0.62f; for (const auto& X : MeneurDe) { if (X.Key % 6 == 5 && Meneurs[X.Value]) { if (UMobaBeteAnim* An = Cast<UMobaBeteAnim>(Meneurs[X.Value]->GetAnimInstance())) { An->Coup(0.62f, 0.22f); } } } }
	// Essai -MobaPas : ce que font vraiment les jambes, chiffres a l'appui
	static const bool bPas = FParse::Param(FCommandLine::Get(), TEXT("MobaPas")); static float PasT = 0; static TMap<const USkeletalMeshComponent*, TArray<FVector>> Vus;
	if (bPas && (PasT -= Dt) <= 0)
	{
		PasT = 0.1f; auto Bouge = [](const USkeletalMeshComponent* K, const USkeletalMeshComponent* De) { const TArray<FTransform>& T = De->GetComponentSpaceTransforms(); TArray<FVector>& A = Vus.FindOrAdd(K); float M = 0; if (A.Num() == T.Num()) { for (int32 i = 0; i < T.Num(); ++i) { M = FMath::Max(M, (float)FVector::Dist(A[i], T[i].GetLocation())); } } A.Reset(); for (const FTransform& X : T) { A.Add(X.GetLocation()); } return M; };
		for (AMobaBete* B : Foule) { if (B && B->bLa && !B->bDead && B->Grade && B->Corps && B->Corps->WasRecentlyRendered(0.2f)) { UE_LOG(LogMoba, Display, TEXT("PAS chef %d (%s) : grade %d, anim %d, os le plus mobile %.1f cm"), B->Rang, *B->DisplayName, B->Grade, B->Bete() ? 1 : 0, Bouge(B->Corps, B->Corps)); } } int32 n = 0; for (AMobaBete* B : Foule) { if (B && B->bLa && !B->bDead && !B->Grade && B->Corps && B->Corps->WasRecentlyRendered(0.2f)) { const USkeletalMeshComponent* L = Cast<USkeletalMeshComponent>(B->Corps->LeaderPoseComponent.Get()); const UMobaBeteAnim* An = L ? Cast<UMobaBeteAnim>(L->GetAnimInstance()) : nullptr; UE_LOG(LogMoba, Display, TEXT("PAS bete %d : meneur %d, anim %d, os le plus mobile %.1f cm, os %d, bouge %d"), B->Rang, L ? 1 : 0, An ? 1 : 0, L ? Bouge(L, L) : -1.f, L ? L->GetComponentSpaceTransforms().Num() : 0, B->Bouge); if (++n >= 2) { break; } } }
	}
	// Les corps qui suivent un meneur ne battent pas seuls : sans cet appel, ils glissent, figes dans leur derniere pose
	for (AMobaBete* B : Foule) { if (B && B->bLa && !B->Grade && B->bCorps && B->Corps) { if (!B->bDead) { Habille(B); } if (B->Corps->LeaderPoseComponent.IsValid() && B->Corps->WasRecentlyRendered(0.3f)) { B->Corps->UpdateFollowerComponent(); } } }
}
void AMobaNuee::Montre(float Dt)
{
	if (bPause) { return; } Anime(Dt); const float T = GetWorld()->GetTimeSeconds(); VueT -= Dt; const bool bVue = VueT <= 0; if (bVue) { VueT = 0.055f; } AuraT -= Dt; const bool bAura = AuraT <= 0; if (bAura) { AuraT = 0.45f; }
	const FVector Ici = Jeu()->PlayerHero ? Jeu()->PlayerHero->GetActorLocation() : Naissance(); auto Loin = [&](const FVector2D& P) { return FVector2D::DistSquared(P, FVector2D(Ici)) > 2600.0 * 2600.0; };
	// Butin
	static const TCHAR* Mo[NbRam] = { TEXT("SM_E_Perle#0"), TEXT("SM_E_Perle#1"), TEXT("SM_E_Perle#2"), TEXT("SM_E_Piece"), TEXT("SM_E_SoinP"), TEXT("SM_E_AimantP"), TEXT("SM_E_MineP"), TEXT("SM_P_Etoile"), TEXT("SM_P_Etoile"), TEXT("SM_P_Etoile"), TEXT("SM_P_Etoile"), TEXT("SM_E_ColisR"), TEXT("SM_E_Bobine") }; static const float Ec[NbRam] = { 0.62f, 0.85f, 1.2f, 0.9f, 1, 1, 1, 1.4f, 1.4f, 1.4f, 1.4f, 1, 1 };
	for (const FRamasse& R : Sol_) { if (Loin(R.P)) { continue; } const float Ph = R.Id * 1.7f; Met(Mo[R.Sorte], Sol(R.P) + FVector(0, 0, R.Sorte == Coffre ? 0.f : 16 + 7 * FMath::Sin(T * 3 + Ph)), FRotator(0, R.Sorte == Coffre ? 20.f : T * 90 + Ph * 57, 0), Ec[R.Sorte]); if (bAura && R.Sorte >= Soin && R.Sorte != Bobine) { static const FLinearColor Cf[4] = { FLinearColor(1, 0.35f, 0.15f), FLinearColor(0.5f, 0.95f, 0.8f), FLinearColor(0.75f, 0.7f, 0.6f), FLinearColor(0.5f, 0.8f, 1) }; Grain(Sol(R.P) + FVector(0, 0, 55), Img::Etoile, Pose::Face, R.Sorte == Coffre ? FLinearColor(1, 0.8f, 0.35f) : R.Sorte >= Fureur && R.Sorte <= Appel ? Cf[R.Sorte - Fureur] : FLinearColor(0.9f, 0.9f, 0.8f), 10, 34, 0.5f, 0.5f, 1, 0, 1); } }
	for (const FCaisse& C : Caisses) { if (!Loin(C.P)) { Met(TEXT("SM_E_Colis"), Sol(C.P), FRotator(0, C.Id * 47, 0), FMath::Min(1.f, C.Vu * 4)); } }
	// Traits
	for (const FTrait& X : Traits)
	{
		if (Loin(X.P)) { continue; } Pour_(X.Qui); const FVector Z = Sol(X.P); const float Cp = FMath::RadiansToDegrees(Cap2(X.V)); switch (X.Mod)
		{
		case MCouteau: Met(TEXT("SM_E_Couteau"), Z + FVector(0, 0, 85), FRotator(0, Cp, 0), 1); break;
		case MLune: Met(TEXT("SM_E_Croissant"), Z + FVector(0, 0, 75), FRotator(0, X.T * 900, 0), FMath::Min(1.0f, X.R / 125)); break;
		case MPapillon: Met(TEXT("SM_E_Papillon"), Z + FVector(0, 0, 105 + 16 * FMath::Sin(X.T * 13)), FRotator(18 * FMath::Sin(X.T * 26), Cp, 0), 1); break;
		case MCorbeau: Met(TEXT("SM_E_Corbeau"), Z + FVector(0, 0, 90 + 90 * FMath::Exp(-X.T * 3)), FRotator(-14, Cp, 12 * FMath::Sin(X.T * 9)), 1); break;
		case MGivre: Met(TEXT("SM_E_LanceG"), Z + FVector(0, 0, 70), FRotator(0, Cp, 0), 1); if (bVue) { Grain(Z + FVector(0, 0, 80), Img::Etoile, Pose::Face, KGivreA, 18, 4, 0.26f, 0.6f); } break;
		case MLame: Met(TEXT("SM_P_Dague"), Z + FVector(0, 0, 80), FRotator(0, Cp, 0), 1); break;
		case MPlomb: Met(TEXT("SM_P_Carreau"), Z + FVector(0, 0, 85), FRotator(0, Cp, 0), 0.9f); break;
		default: if (bVue) { const FLinearColor C = X.Mod == MBalle ? FLinearColor(1, 0.75f, 0.4f) : Tous.IsValidIndex(X.Qui) && Tous[X.Qui].H.IsValid() ? Tous[X.Qui].H->Def().Accent : FLinearColor::White; const float K = X.Mod == MMagie ? X.R * 0.75f : X.Mod == MLuciole ? 20.f : 13.f; Grain(Z + FVector(0, 0, X.Mod == MLuciole ? 105 : 80), X.Mod == MLuciole ? Img::Etoile : Img::Lueur, Pose::Face, C, K, K * 0.45f, 0.10f + (X.Mod == MMagie ? 0.08f : 0.f), 0.85f); if (X.Mod == MMagie) { Grain(Z + FVector(0, 0, 80), Img::Spirale, Pose::Face, FLinearColor(1, 1, 1), K * 0.7f, K * 0.5f, 0.09f, 0.55f, 1, X.T * 12); } } break;
		}
	}
	Pour_(0); for (const FBalle& X : Balles) { if (Loin(X.P)) { continue; } const FVector Z = Sol(X.P) + FVector(0, 0, 85); if (X.Mod == 0) { Met(TEXT("SM_P_Carreau"), Z, FRotator(0, FMath::RadiansToDegrees(Cap2(X.V)), 0), 1.15f); } if (bVue) { Grain(Z, Img::Lueur, Pose::Face, FLinearColor(1, 0.22f, 0.12f), X.Mod ? 34 : 15, X.Mod ? 22 : 6, 0.10f, X.Mod ? 0.95f : 0.5f); if (X.Mod) { Grain(Z, Img::Cercle, Pose::Face, FLinearColor(1, 0.75f, 0.55f), 20, 18, 0.08f, 0.8f); } } }
	// Ce qui dure
	for (const FNappe& X : Nappes)
	{
		if (Loin(X.P)) { continue; } Pour_(X.Qui); const FVector Z = Sol(X.P); const float F = FMath::Clamp(FMath::Min(X.T * 5, (X.Dure - X.T) * 3), 0.f, 1.f); switch (X.Genre)
		{
		case 0: if (bVue && FMath::FRand() < 0.55f) { const FVector2D W = Dir2(FMath::FRand() * 6.28f) * X.R * FMath::Sqrt(FMath::FRand()) * 0.85f; Grain(Sol(X.P + W) + FVector(0, 0, 22), Img::Flamme, Pose::Dresse, KFeuA, Al(16, 30), Al(20, 42), Al(0.25f, 0.4f), 0.55f * F); } if (bAura) { Grain(Z + FVector(0, 0, 8), Img::Lueur, Pose::Sol, FLinearColor(1, 0.25f, 0.05f), X.R, X.R * 0.9f, 0.55f, 0.30f * F); } break;
		case 1: for (int32 k = 0; k < 6; ++k) { const float A = X.A + k * 2.4f, D = k ? X.R * (0.42f + 0.34f * FMath::Frac(k * 0.618f)) : 0.f; Met(TEXT("SM_E_Ronce"), Sol(X.P + Dir2(A) * D) + FVector(0, 0, -45 + 45 * F), FRotator(5 * FMath::Sin(T * 5 + k), A * 57.3f, 0), X.R / 190 * (0.85f + 0.25f * FMath::Frac(k * 0.37f)) * FMath::Max(0.05f, F)); } if (bAura) { Grain(Z + FVector(0, 0, 9), Img::Cercle, Pose::Sol, KRonceA, X.R, X.R, 0.55f, 0.22f * F); } break;
		case 2: if (bVue) { Grain(Z + FVector(0, 0, 12), Img::Spirale, Pose::Sol, KEncreA, X.R * 1.1f, X.R * 0.75f, 0.16f, 0.62f * F, 0.3f, -X.T * 6); const FVector2D W = Dir2(FMath::FRand() * 6.28f); AMobaParticules* Pa = AMobaParticules::Get(this); if (Pa) { FMobaGrain G; G.P = Z + FVector(W * X.R * 1.5f, 40); G.V = FVector(W * -X.R * 3.2f, 0); G.Vie = 0.42f; G.T0 = 12; G.T1 = 3; G.C = KEncreA * 1.6f; G.Image = Img::Lueur; G.Pose = Pose::File; G.Etire = 2.6f; Pa->Jette(G); } } break;
		case 3: Met(TEXT("SM_E_Automate"), Z, FRotator(0, FMath::RadiansToDegrees(X.A), 0), FMath::Max(0.05f, F)); break;
		case 4: Met(TEXT("SM_E_Prisme"), Z + FVector(0, 0, 45 + 8 * FMath::Sin(T * 3)), FRotator(0, FMath::RadiansToDegrees(X.A), 0), 1.15f * FMath::Max(0.05f, F)); if (bVue) { AMobaParticules* Pa = AMobaParticules::Get(this); if (Pa) { const int32 Nb = FMath::Max(1, (int32)X.Eclate); for (int32 k = 0; k < Nb; ++k) { const float A = X.A + k * 2 * PI / Nb; const FVector2D W = Dir2(A); for (int32 e = 0; e < 3; ++e) { FMobaGrain G; G.P = Z + FVector(W * X.Portee * (0.17f + 0.32f * e), 80); G.V = FVector(W * 30, 0); G.Vie = 0.10f; G.T0 = X.R * 0.30f; G.T1 = X.R * 0.24f; G.Etire = X.Portee * 0.20f / FMath::Max(10.f, X.R * 0.30f); G.C = FLinearColor(0.9f, 0.72f, 0.38f); G.Image = Img::Trait; G.Pose = Pose::File; G.Opac = 0.42f * F * Voile_; Pa->Jette(G); } } } } break;
		default: break;
		}
	}
	// Ce qui tombe : pots, cometes, obus
	for (const FChute& C : Chutes) { if (C.bNous || C.Style == 0 || Loin(C.P)) { continue; } Pour_(C.Qui); const float U = 1 - FMath::Clamp(C.T / FMath::Max(0.01f, C.T0), 0.f, 1.f); if (C.Style == 2) { const FVector Z = Sol(C.P) + FVector(-380 * (1 - U), 220 * (1 - U), 1150 * (1 - U)); Met(TEXT("SM_E_Comete"), Z, FRotator(T * 400, 0, 0), 1); if (bVue) { Grain(Z, Img::Flamme, Pose::Face, KFeuA, 50, 12, 0.22f, 0.8f); } } else { const FVector2D Q = FMath::Lerp(C.De, C.P, U); const FVector Z = Sol(Q) + FVector(0, 0, 70 + (C.Style == 4 ? 700 : 330) * 4 * U * (1 - U)); Met(C.Style == 4 ? TEXT("SM_P_Boulet") : TEXT("SM_E_PotFeu"), Z, FRotator(T * 540, C.R, 0), C.Style == 4 ? 1.6f : 1.f); if (bVue) { Grain(Z, Img::Etoile, Pose::Face, KFeuA, 14, 3, 0.2f, 0.8f); } } }
	// Meules et auras de chacun
	for (const FJoueur& J : Tous)
	{
		Pour_((int32)(&J - Tous.GetData())); const AMobaHero* H = J.H.Get(); if (!H || H->bDead) { continue; } const FVector2D P(H->GetActorLocation()); if (Loin(P)) { continue; } for (const FArme& A : J.Armes)
		{
			const FPar V = Vaut(J, A); if (V.D->Geste == EGesteArme::Orbite) { for (int32 k = 0; k < V.N; ++k) { const float An = A.A + k * 2 * PI / V.N; const FVector2D Q = P + Dir2(An) * V.Orbite; Met(TEXT("SM_E_Meule"), Sol(Q) + FVector(0, 0, 55), FRotator(0, FMath::RadiansToDegrees(An) + T * 420, 0), V.R / 75); } }
			else if (V.D->Geste == EGesteArme::Aura && bAura) { Grain(Sol(P) + FVector(0, 0, 10), Img::Cercle, Pose::Sol, A.bEvo ? FLinearColor(0.55f, 0.65f, 1) : FLinearColor(0.7f, 0.5f, 0.85f), V.R, V.R, 0.55f, 0.09f); if (A.bEvo) { for (int32 k = 0; k < 3; ++k) { const FVector2D W = Dir2(FMath::FRand() * 6.28f) * V.R * 0.9f; Grain(Sol(P + W) + FVector(0, 0, 60), Img::Eclair, Pose::Dresse, KFilA, 40, 55, 0.14f, 0.7f); } } }
		}
		if (bVue && (J.Faveur[0] > 0 || J.Faveur[1] > 0 || J.Faveur[2] > 0) && FMath::FRand() < 0.5f) { Grain(H->GetActorLocation() + FVector(Dir2(FMath::FRand() * 6) * 40, Al(-60, 60)), Img::Etoile, Pose::Face, J.Faveur[0] > 0 ? FLinearColor(1, 0.35f, 0.15f) : J.Faveur[1] > 0 ? FLinearColor(0.5f, 0.95f, 0.8f) : FLinearColor(0.8f, 0.75f, 0.65f), 9, 2, 0.4f, 0.8f); }
	}
	Pour_(0); if (bAura)
	{
		if (Defi.Genre == 0) { const float K = FMath::Clamp(Defi.Fait / Defi.But, 0.f, 1.f); Grain(Sol(Defi.P) + FVector(0, 0, 12), Img::Cercle, Pose::Sol, FLinearColor(1, 0.78f, 0.35f), 340, 340, 0.56f, 0.40f); if (K > 0.01f) { Grain(Sol(Defi.P) + FVector(0, 0, 11), Img::Lueur, Pose::Sol, FLinearColor(1, 0.65f, 0.25f), 340 * K, 340 * K, 0.56f, 0.28f); } }
		for (const FJoueur& J : Tous) { const AMobaHero* H = J.H.Get(); if (H && H->bDead && Tous.Num() > 1) { Grain(Sol(FVector2D(H->GetActorLocation())) + FVector(0, 0, 12), Img::Cercle, Pose::Sol, FLinearColor(0.5f, 0.75f, 1), 215, 215, 0.56f, 0.30f); } }
		for (const FMachine& X : Machines) { if (X.CD <= 0 && !Loin(X.P)) { Grain(Sol(X.P) + FVector(0, 0, 12), Img::Cercle, Pose::Sol, FLinearColor(0.95f, 0.75f, 0.4f), 300, 300, 0.56f, 0.13f + 0.4f * X.Charge); } }
	}
	if (Paysage) { for (const FJoueur& J : Tous) { const AMobaHero* H = J.H.Get(); if (H && !H->bDead) { FMobaLueur U; U.P = H->GetActorLocation() + FVector(0, 0, 90); U.R = 850; U.Force = 0.22f; U.C = FLinearColor(0.95f, 0.93f, 0.88f); U.bFlamme = false; Paysage->Mobiles.Add(U); } } }
	Flusse();
}
