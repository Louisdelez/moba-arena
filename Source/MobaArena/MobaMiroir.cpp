#include "MobaMiroir.h"
#include "MobaHeroAnim.h"
#include "MobaTerres.h"
#include "MobaArene.h"
#include "MobaEpreuve.h"
#include "MobaNuee.h"
#include "MobaMods.h"
#include "MobaArena.h"
#include "MobaBeteAnim.h"
#include "MobaCartes.h"
#include "MobaCompagnons.h"
#include "MobaCreatures.h"
#include "MobaDomination.h"
#include "MobaFx.h"
#include "MobaGameMode.h"
#include "MobaHero.h"
#include "MobaParticules.h"
#include "MobaPlayerController.h"
#include "MobaPrevu.h"
#include "MobaReglages.h"
#include "MobaSurvie.h"
#include "MobaTerresBetes.h"
#include "MobaVision.h"
#include "MobaWorld.h"
#include "Animation/AnimInstance.h"
#include "Animation/AnimSequence.h"
#include "Components/CapsuleComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Math/Float16.h"
#include "Misc/App.h"

namespace Moba
{
	bool GServeur = false, GMiroir = false; EMobaTeam GCampMoi = EMobaTeam::Blue; TArray<int32> GVers;
}
int32 FMuet::N = 0;
AMobaHero* FMobaPour::Qui = nullptr;
TFunction<void(const TSharedPtr<TArray<uint8>>&, const FVector*, const AMobaUnit*, EMobaTeam)> FMobaCapte::Part;
TFunction<void(AMobaHero*, const TArray<uint8>&)> FMobaCapte::Dit;
uint8 FMobaCapte::Reglage = 255;
double FMobaSuivi::Quand = 0;

namespace
{
	/** Familles de donnees. Leur ordre est celui de la lecture : d'abord l'etat du jeu, puis les fiches, puis les mouvements. */
	enum EGenre : uint8 { GHeure = 1, GJeu, GFiche, GAutel, GRelique, GPoint, GCampJ, GSurvie, GLieux, GCoffres, GCombattant, GAmis, GNuee, GButin, GJoueurN, GFoule, GTirs, GVif = 20, GLice, GDuos, GLutteur, GProjectile = 30, GAire, GZone, GSol = 38, GMoi = 40, GMoiFiche, GMoiStats, GMoiSurvie, GMonLutteur, GMonDuel, GMarche };
	constexpr uint32 Num24 = 0xFFFFFF;

	uint16 Demi16(float X) { return FFloat16(X).Encoded; }
	void Demi(FMobaPli& A, float& X) { uint16 U = Demi16(X); A.V(U); if (A.bLit) { FFloat16 F; F.Encoded = U; X = F.GetFloat(); if (!FMath::IsFinite(X)) { X = 0; } } }
	void Sens(FMobaPli& A, FVector& D) { const FVector N = D.GetClampedToMaxSize(1); int8 X = (int8)FMath::RoundToInt(N.X * 126), Y = (int8)FMath::RoundToInt(N.Y * 126), Z = (int8)FMath::RoundToInt(N.Z * 126); A.V(X); A.V(Y); A.V(Z); if (A.bLit) { D = FVector(X, Y, Z) / 126.0; } }
	void Lacet(FMobaPli& A, float& Y) { uint16 U = (uint16)(FMath::RoundToInt(FRotator::ClampAxis(Y) * 65536.f / 360.f) & 0xFFFF); A.V(U); if (A.bLit) { Y = U * 360.f / 65536.f; } }

	const TCHAR* const Sons[] = { TEXT("S_Announce"), TEXT("S_Boom"), TEXT("S_Buff"), TEXT("S_Cast"), TEXT("S_Click"), TEXT("S_Dash"), TEXT("S_Death"), TEXT("S_Defeat"), TEXT("S_Gold"), TEXT("S_Hit"), TEXT("S_Horn"), TEXT("S_Impact"), TEXT("S_Kill"), TEXT("S_LevelUp"), TEXT("S_Recall"), TEXT("S_Shoot"), TEXT("S_Slash"), TEXT("S_Turret"), TEXT("S_Victory"), TEXT("S_Warning") };

	/** Ce que porte chaque effet : 1 style, 2 lieu, 4 direction, 8 second lieu, 16 couleur, 32 64 128 trois mesures, 256 un oui ou non. */
	const uint16 Format[(int32)EEvt::Nb] = { 1 | 2 | 4 | 16, 1 | 2 | 4 | 16 | 32, 1 | 2 | 4 | 16 | 32, 1 | 2 | 16 | 32 | 256, 1 | 2 | 16 | 32 | 64, 2 | 16 | 32 | 64 | 128, 2 | 4 | 16 | 32, 2 | 4 | 16 | 32, 1 | 2 | 4 | 16, 1 | 2 | 4 | 16, 2 | 4 | 16 | 32, 2 | 32, 2 | 8 | 16, 2 | 16 | 32 | 256, 2 | 16 | 32, 2 | 16 | 32 | 64 | 128 };

	template<class T> void Trie(TArray<TObjectPtr<T>>& L) { L.Sort([](const T& A, const T& B) { return A.GetName() < B.GetName(); }); }
	TArray<AMobaStructure*> Batis(const AMobaGameMode* G)
	{
		TArray<AMobaStructure*> L; for (TActorIterator<AMobaStructure> It(G->GetWorld()); It; ++It) { L.Add(*It); } L.Sort([](const AMobaStructure& A, const AMobaStructure& B) { return A.GetName() < B.GetName(); }); return L;
	}
}

// =====================================================================================
//  Ecriture commune
// =====================================================================================
float MobaMiroir::Pas() { return Moba::Carte().Total > 0 && !Moba::Carte().bEpreuve() ? 0.8f : 0.5f; }
void MobaMiroir::Lieu(FMobaPli& A, FVector& P) { if (Moba::Carte().Regle == EMobaRegle::Terres) { int32 X = FMath::RoundToInt32(P.X * 4), Y = FMath::RoundToInt32(P.Y * 4); float Z = P.Z; A.V(X); A.V(Y); A.Q16(Z, 1.f); if (A.bLit) { P = FVector(X * 0.25, Y * 0.25, Z); } return; } const float K = Pas(); float X = P.X, Y = P.Y, Z = P.Z; A.Q16(X, K); A.Q16(Y, K); A.Q16(Z, 1.f); if (A.bLit) { P = FVector(X, Y, Z); } }
void MobaMiroir::Pose(FMobaPli& A, FVector& P, float& Y) { Lieu(A, P); Lacet(A, Y); }
void MobaMiroir::Camp(FMobaPli& A, EMobaTeam& T) { A.V(T); if (A.bLit) { T = Moba::Camp(T); } }
void MobaMiroir::Temps(FMobaPli& A, float& T) { uint8 B = T <= 0 ? 0 : (uint8)FMath::Clamp(FMath::CeilToInt(FMath::Sqrt(FMath::Min(T, 160.f) / 160.f) * 255.f - 0.001f), 1, 255); A.V(B); if (A.bLit) { T = FMath::Square(B / 255.f) * 160.f; } }
void MobaMiroir::Stats(FMobaPli& A, FMobaStats& S)
{
	static_assert(sizeof(FMobaStats) % sizeof(float) == 0, "que des nombres"); float* F = (float*)&S; const int32 N = sizeof(FMobaStats) / sizeof(float); for (int32 i = 0; i < N; ++i) { A.R(F[i]); }
}
void MobaMiroir::Couleur(FMobaPli& A, FLinearColor& C)
{
	uint8 E = 0; float K = FMath::Max3(C.R, C.G, C.B);
	if (!A.bLit && K > 1e-4f)      // chez le serveur, TeamColor marque sa couleur dans l'opacite : 1 + (camp + 1) / 1024
	{
		const int32 T = FMath::RoundToInt((C.A / K - 1) * 1024) - 1;
		if (T >= 0 && T < 60) { const FLinearColor B = Moba::TeamColor((EMobaTeam)T); const float Kb = FMath::Max3(B.R, B.G, B.B); if (FMath::Abs(B.R / Kb - C.R / K) < 0.004f && FMath::Abs(B.G / Kb - C.G / K) < 0.004f && FMath::Abs(B.B / Kb - C.B / K) < 0.004f) { E = (uint8)(T + 1); K /= Kb; } }
	}
	A.V(E);
	if (E) { Demi(A, K); if (A.bLit) { C = Moba::TeamColor(Moba::Camp((EMobaTeam)(E - 1))); C.R *= K; C.G *= K; C.B *= K; } return; }
	float* V[3] = { &C.R, &C.G, &C.B }; for (float* X : V) { uint8 B = (uint8)FMath::Clamp(FMath::RoundToInt(FMath::Sqrt(FMath::Max(0.f, *X) / 4.f) * 255.f), 0, 255); A.V(B); if (A.bLit) { *X = FMath::Square(B / 255.f) * 4.f; } }
	if (A.bLit) { C.A = 1; }
}
TArray<FName> MobaMiroir::Noms;
uint16 MobaMiroir::Numero(FName N) { if (N.IsNone()) { return 0; } int32 i = Noms.Find(N); if (i == INDEX_NONE) { i = Noms.Add(N); } return (uint16)(i + 1); }
FName MobaMiroir::Nom(uint16 N) { return N > 0 && Noms.IsValidIndex(N - 1) ? Noms[N - 1] : FName(NAME_None); }
namespace { struct FMobaMouvement : public UCharacterMovementComponent { static void Met(UCharacterMovementComponent* M, const FVector& A) { M->*(&FMobaMouvement::Acceleration) = A; } }; }
void MobaMiroir::Avance(UCharacterMovementComponent* M, const FVector& V) { if (M) { if (M->MovementMode == MOVE_Falling) { M->MovementMode = MOVE_Walking; } M->Velocity = V; FMobaMouvement::Met(M, V.GetSafeNormal2D() * M->MaxAcceleration); } }      // sans ca, l'animation le croit en chute et ses jambes se figent

void FMobaSuivi::Vise(const FVector& P, float Y, double T)
{
	P1 = P; Y1 = Y; T1 = T; const double D = (T1 - T0) / 1000; const FVector E = P1 - P0; const bool bSaut = E.SizeSquared2D() > 620.0 * 620.0;
	const FVector N = D > 0.002 && !bSaut ? E / D : FVector::ZeroVector; V = V.SizeSquared2D() > 400 && FVector::DotProduct(V, N) > 0 ? FMath::Lerp(V, N, 0.45) : N;      // l'arrondi des positions ne doit pas faire trembler les jambes
}
FVector FMobaSuivi::Ici(float& Y) const
{
	const double K = T1 > T0 ? FMath::Clamp((Quand - T0) / (T1 - T0), 0.0, 1.0) : 1.0;
	Y = Y0 + FRotator::NormalizeAxis(Y1 - Y0) * K; if (T1 > T0 && (P1 - P0).SizeSquared2D() > 620.0 * 620.0) { return K < 1 ? P0 : P1; }
	return FMath::Lerp(P0, P1, K);
}

// =====================================================================================
//  Effets, sons et textes
// =====================================================================================
bool FMobaCapte::Prend(EEvt K, int32 Style, const FVector& P, const FVector& Q, const FLinearColor& C, float T1, float T2, float T3, bool bF)
{
	if (FMuet::N > 0) { return true; } if (!Moba::GServeur) { return false; } if (!Part) { return true; }
	FMobaPli A; uint8 G = (uint8)K, St = (uint8)Style, Fb = bF; FVector Pp = P, Qq = Q; FLinearColor Cc = C; const uint16 F = Format[G]; A.V(G);
	if (F & 1) { A.V(St); } if (F & 2) { MobaMiroir::Lieu(A, Pp); } if (F & 4) { Sens(A, Qq); } if (F & 8) { MobaMiroir::Lieu(A, Qq); } if (F & 16) { MobaMiroir::Couleur(A, Cc); }
	if (F & 32) { Demi(A, T1); } if (F & 64) { Demi(A, T2); } if (F & 128) { Demi(A, T3); } if (F & 256) { A.V(Fb); }
	Part(MakeShared<TArray<uint8>>(MoveTemp(A.O)), &P, nullptr, EMobaTeam::Neutral); return true;
}
bool FMobaCapte::Son(const FString& Nom, const FVector* P, float Vol, float Hauteur)
{
	if (FMuet::N > 0) { return true; } if (!Moba::GServeur) { return false; }
	if (!Part || Vol <= 0.01f || (!P && !FMobaPour::Qui)) { return true; }
	uint8 G = (uint8)(P ? EEvt::Son : EEvt::Son2D), N = 255; for (uint8 i = 0; i < UE_ARRAY_COUNT(Sons); ++i) { if (Nom == Sons[i]) { N = i; break; } }
	FMobaPli A; A.V(G); A.V(N); if (N == 255) { FString S = Nom; A.Txt(S, 48); } A.Q8(Vol, 2.f); A.Q8(Hauteur, 3.f); FVector Pp = P ? *P : FVector::ZeroVector; if (P) { MobaMiroir::Lieu(A, Pp); }
	Part(MakeShared<TArray<uint8>>(MoveTemp(A.O)), P, nullptr, EMobaTeam::Neutral); return true;
}
void FMobaCapte::Texte(const AMobaUnit* U, const FString& T, const FLinearColor& C, float Taille)
{
	uint8 Re = Reglage; Reglage = 255; if (!Part || !U || FMuet::N > 0) { return; }
	FMobaPli A; uint8 G = (uint8)EEvt::Texte; uint32 N = U->NumR; FString S = T; FLinearColor Cc = C; A.V(G); A.Var(N); A.V(Re); A.Q8(Taille, 3.f); MobaMiroir::Couleur(A, Cc); A.Txt(S, 60);
	Part(MakeShared<TArray<uint8>>(MoveTemp(A.O)), nullptr, U, EMobaTeam::Neutral);
}
void FMobaCapte::Regard(EMobaTeam Team, const FVector& P, float R, float Duree, bool bRevele)
{
	if (!Part) { return; } FMobaPli A; uint8 G = (uint8)EEvt::Regard; FVector Pp = P; A.V(G); MobaMiroir::Lieu(A, Pp); Demi(A, R); Demi(A, Duree); A.B(bRevele); Part(MakeShared<TArray<uint8>>(MoveTemp(A.O)), nullptr, nullptr, Team);
}
void FMobaCapte::Secousse(const FVector& P, float Force)
{
	if (!Part || FMuet::N > 0) { return; } FMobaPli A; uint8 G = (uint8)EEvt::Secousse; FVector Pp = P; A.V(G); MobaMiroir::Lieu(A, Pp); A.Q8(Force, 4.f); Part(MakeShared<TArray<uint8>>(MoveTemp(A.O)), &P, nullptr, EMobaTeam::Neutral);
}
void FMobaCapte::Recentre() { if (!Part || !FMobaPour::Qui) { return; } FMobaPli A; uint8 G = (uint8)EEvt::Recentre; A.V(G); Part(MakeShared<TArray<uint8>>(MoveTemp(A.O)), nullptr, nullptr, EMobaTeam::Neutral); }

void FMobaCapte::Joue(AMobaGameMode* G, FMobaPli& A)
{
	uint8 K = 255; A.V(K); if (!A.Bon() || K >= (uint8)EEvt::Nb) { return; } const EEvt E = (EEvt)K;
	switch (E)
	{
	case EEvt::Son: case EEvt::Son2D:
	{
		uint8 N = 0; A.V(N); FString S; if (N == 255) { A.Txt(S, 48); } else if (N < UE_ARRAY_COUNT(Sons)) { S = Sons[N]; } float Vol = 0, H = 1; A.Q8(Vol, 2.f); A.Q8(H, 3.f); FVector P = FVector::ZeroVector; if (E == EEvt::Son) { MobaMiroir::Lieu(A, P); }
		if (!A.Bon() || S.IsEmpty()) { return; } if (E == EEvt::Son) { Moba::Sound(G, S, P, Vol, H); } else { Moba::Sound2D(G, S, Vol); } return;
	}
	case EEvt::Texte:
	{
		uint32 N = 0; uint8 Re = 255; float Taille = 1; FLinearColor C; FString S; A.Var(N); A.V(Re); A.Q8(Taille, 3.f); MobaMiroir::Couleur(A, C); A.Txt(S, 60); if (!A.Bon() || (Re < (uint8)EOpt::Nb && !MobaOpt::Oui((EOpt)Re))) { return; }
		for (AMobaUnit* U : G->Units) { if (IsValid(U) && U->NumR == N) { G->AddFloatingText(U, S, C, Taille); break; } } return;
	}
	case EEvt::Regard: { FVector P; float R = 0, D = 0; bool b = false; MobaMiroir::Lieu(A, P); Demi(A, R); Demi(A, D); A.B(b); if (A.Bon()) { G->Regarde(EMobaTeam::Blue, P, R, D, b); } return; }
	case EEvt::Secousse: { FVector P; float F = 0; MobaMiroir::Lieu(A, P); A.Q8(F, 4.f); if (A.Bon()) { G->ShakeCamera(P, F); } return; }
	case EEvt::Recentre: G->FocusPlayerCamera(); return;
	default: break;
	}
	const uint16 F = Format[K]; uint8 St = 0, Fb = 0; FVector P = FVector::ZeroVector, Q = FVector::ZeroVector; FLinearColor C = FLinearColor::White; float T1 = 0, T2 = 0, T3 = 0;
	if (F & 1) { A.V(St); } if (F & 2) { MobaMiroir::Lieu(A, P); } if (F & 4) { Sens(A, Q); } if (F & 8) { MobaMiroir::Lieu(A, Q); } if (F & 16) { MobaMiroir::Couleur(A, C); }
	if (F & 32) { Demi(A, T1); } if (F & 64) { Demi(A, T2); } if (F & 128) { Demi(A, T3); } if (F & 256) { A.V(Fb); } if (!A.Bon()) { return; }
	switch (E)
	{
	case EEvt::Depart: MobaFlux::Depart(G, St, P, Q, C); break;
	case EEvt::Sillage: MobaFlux::Sillage(G, St, P, Q, C, T1); break;
	case EEvt::Impact: MobaFlux::Impact(G, St, P, Q, C, T1); break;
	case EEvt::Onde: MobaFlux::Onde(G, St, P, T1, C, Fb != 0); break;
	case EEvt::Prepare: MobaFlux::Prepare(G, St, P, T1, C, T2); break;
	case EEvt::Colonne: MobaFlux::Colonne(G, P, T1, T2, C, T3); break;
	case EEvt::Coup: MobaFlux::Coup(G, P, Q, C, T1); break;
	case EEvt::Entaille: MobaFlux::Entaille(G, P, Q, C, T1); break;
	case EEvt::TirDepart: MobaFlux::TirDepart(G, St, P, Q, C); break;
	case EEvt::TirChoc: MobaFlux::TirChoc(G, St, P, Q, C); break;
	case EEvt::Frappe: MobaFlux::Frappe(G, P, Q, C, T1); break;
	case EEvt::Pas: MobaFlux::Pas(G, P, T1); break;
	case EEvt::Foudre: MobaFlux::Foudre(G, P, Q, C); break;
	case EEvt::Mort: MobaFlux::Mort(G, P, C, T1, Fb != 0); break;
	case EEvt::Ruine: MobaFlux::Ruine(G, P, C, T1); break;
	case EEvt::Cercle: AMobaFx::Ring(G, P, T1, C, T2, T3); break;
	default: break;
	}
}

// =====================================================================================
//  Messages surs et ordres
// =====================================================================================
/** Textes flottants : le serveur les envoie tous, avec le reglage qui les commande. */
bool MobaOpt::Oui(EOpt O) { if (Moba::GServeur) { if (O >= EOpt::TxDegats && O <= EOpt::TxExperience) { FMobaCapte::Reglage = (uint8)O; return true; } return Val(O) > 0.5f; } return Val(O) > 0.5f; }

void FMobaDit::Envoie(AMobaHero* H, FMobaPli& A) { if (FMobaCapte::Dit) { FMobaCapte::Dit(H, A.O); } }
void FMobaDit::Annonce(const FString& T, const FLinearColor& C, bool bSon) { FMobaPli A; uint8 K = (uint8)EDit::Annonce; FString S = T; FLinearColor Cc = C; A.V(K); A.Txt(S, 160); MobaMiroir::Couleur(A, Cc); A.B(bSon); Envoie(FMobaPour::Qui, A); }
void FMobaDit::Ligne(const FString& Kr, const FString& Vi, const FLinearColor& KC, const FLinearColor& VC) { FMobaPli A; uint8 K = (uint8)EDit::Ligne; FString S = Kr, T = Vi; FLinearColor C = KC, D = VC; A.V(K); A.Txt(S, 60); A.Txt(T, 60); MobaMiroir::Couleur(A, C); MobaMiroir::Couleur(A, D); Envoie(FMobaPour::Qui, A); }
void FMobaDit::Fini(AMobaHero* H, int32 Place) { FMobaPli A; uint8 K = (uint8)EDit::Fini; A.V(K); A.Nb(Place); Envoie(H, A); }
void FMobaDit::Refus(AMobaHero* H, const FString& T) { FMobaPli A; uint8 K = (uint8)EDit::Refus; FString S = T; A.V(K); A.Txt(S, 90); Envoie(H, A); }
void FMobaDit::Entend(AMobaGameMode* G, FMobaPli& A)
{
	uint8 K = 255; A.V(K); if (!G || !A.Bon()) { return; }
	switch ((EDit)K)
	{
	case EDit::Annonce: { FString S; FLinearColor C; bool b = false; A.Txt(S, 160); MobaMiroir::Couleur(A, C); A.B(b); if (A.Bon()) { G->Announce(S, C, b); } return; }
	case EDit::Ligne: { FMobaKillLine L; A.Txt(L.Killer, 60); A.Txt(L.Victim, 60); MobaMiroir::Couleur(A, L.KC); MobaMiroir::Couleur(A, L.VC); if (A.Bon()) { G->Ligne(L); } return; }
	case EDit::Avis: { AMobaSurvie::FAvis V; uint8 Ty = 0, Ra = 0; A.V(Ty); A.V(Ra); A.Nb(V.B.N); A.Txt(V.T, 80); V.B.Type = FMath::Min<int32>(Ty, ETrouv::Or); V.B.Rar = FMath::Min<int32>(Ra, 3); if (A.Bon() && G->Survie) { G->Survie->Trouvaille(V); } return; }
	case EDit::Refus: { FString S; A.Txt(S, 90); if (A.Bon() && G->PlayerHero) { G->AddFloatingText(G->PlayerHero, S, FLinearColor(0.78f, 0.78f, 0.74f), 0.9f); } return; }
	case EDit::Terre: if (G->Terres) { G->Terres->Entend(A); } return;
	default: return;      // Fini : lu par la partie en ligne
	}
}

TFunction<void(EOrdre, const TArray<uint8>&)> FMobaOrdre::Envoie; uint16 FMobaOrdre::No = 0;
bool FMobaOrdre::Part(EOrdre K, int32 A, const FVector* P, const AMobaUnit* U, int32 B)
{
	if (!Moba::GMiroir) { return false; } if (!Envoie) { return true; }
	FMobaPli W; W.V(K); W.Nb(A); uint8 F = (P ? 1 : 0) | (U && U->NumR ? 2 : 0) | (B ? 4 : 0); W.V(F); if (P) { FVector L = *P; MobaMiroir::Lieu(W, L); } if (F & 2) { uint32 N = U->NumR; W.Var(N); } if (B) { W.Nb(B); }
	if (K != EOrdre::Curseur && K != EOrdre::Reglages) { ++No; W.V(No); } Envoie(K, W.O); return true;
}
void FMobaOrdre::Joue(AMobaGameMode* G, AMobaHero* H, FMobaPli& W)
{
	EOrdre K = EOrdre::Nb; int32 A = 0, B = 0; uint8 F = 0; FVector P = FVector::ZeroVector; AMobaUnit* U = nullptr; W.V(K); W.Nb(A); W.V(F); if (F & 1) { MobaMiroir::Lieu(W, P); } if (F & 2) { uint32 N = 0; W.Var(N); for (AMobaUnit* X : G->Units) { if (IsValid(X) && X->NumR == N) { U = X; break; } } } if (F & 4) { W.Nb(B); }
	uint16 Num = 0; const bool bNum = W.Reste() >= 2; if (bNum) { W.V(Num); } if (!W.Bon() || !H) { return; } if (bNum) { H->OrdreN = Num; H->OrdreAge = 0; }
	if (!G->IsPlaying() || P.ContainsNaN()) { return; } FString Why; const bool bAir = G->Survie && H->Vol > 0; FVector N;
	if (U && U->Team != H->Team && !FMobaRegie::Voit(G, H, U)) { U = nullptr; if (K == EOrdre::Attaque) { return; } }      // on ne vise pas ce qu'on ne voit pas
	auto Refuse = [&]() { if (!Why.IsEmpty()) { FMobaDit::Refus(H, Why); } };
	switch (K)
	{
	case EOrdre::Va: if (bAir) { return; } H->CancelRecall(); H->OrderMove(P); return;
	case EOrdre::AttaqueVers: if (bAir) { return; } H->CancelRecall(); H->OrderAttackMove(P); if (U) { H->EngagedTarget = U; } return;
	case EOrdre::Attaque: if (U && !bAir) { H->CancelRecall(); H->OrderAttack(U); } return;
	case EOrdre::Stop: if (bAir) { return; } if (A) { H->CancelRecall(); } H->OrderStop(); if (A) { H->bAuRepos = true; } return;
	case EOrdre::Tenir: H->bTenu = A != 0; return;
	case EOrdre::Rappel: H->StartRecall(); return;
	case EOrdre::Sort: if (A >= 0 && A < 4) { H->Curseur = P; if (!H->CastSpell(A, P, U, &Why)) { Refuse(); } } return;
	case EOrdre::Invo: if (A >= 0 && A < 2 && !H->CastInvo(A, P, U, &Why)) { Refuse(); } return;
	case EOrdre::Objet: if (A >= 0 && A < 7 && !H->UtiliseObjet(A, P, U, &Why)) { Refuse(); } return;
	case EOrdre::Rang: H->RankUp(A); return;
	case EOrdre::Achat: if (Moba::Items().IsValidIndex(A)) { H->Buy(A); } return;
	case EOrdre::Vente: H->Sell(A); return;
	case EOrdre::Annule: H->UndoBuy(); return;
	case EOrdre::Echange: if (A >= 0 && A < 2 && !H->EchangeInvo(A, B, &Why)) { Refuse(); } return;
	case EOrdre::Clic: if (G->Survie) { if (H->Vol == 0) { H->CancelRecall(); } if (!G->Survie->Clic(H, P, A != 0) && Moba::ProjectToNav(H, P, N, 1500)) { H->CancelRecall(); H->OrderMove(N); } } return;
	case EOrdre::Lanterne: H->PrendLanterne(P); return;
	case EOrdre::Etal: if (G->Survie) { G->Survie->Achete(H, A); } return;
	case EOrdre::Choix: if (G->Survie && A >= 0 && A < 4) { G->Survie->Choisi(H, A); } return;
	case EOrdre::Curseur: H->Curseur = P; H->Regarde = FVector(A * 10.0, B * 10.0, 0); return;
	case EOrdre::Reglages: H->bRiposte = (A & 1) != 0; return;
	case EOrdre::Epreuve: if (G->Epreuve) { G->Epreuve->Fait(H, A, B); } return;
	case EOrdre::Terres: if (G->Terres) { G->Terres->Fait(H, (uint8)(A & 255), A >> 8, B, F & 1 ? &P : nullptr); } return;
	default: return;
	}
}
void AMobaGameMode::PourChacun(TFunctionRef<void(AMobaHero*, EMobaTeam)> Fa)
{
	if (!Moba::GServeur) { if (!Moba::GMiroir) { Fa(PlayerHero, EMobaTeam::Blue); } return; }
	for (AMobaHero* H : Heroes) { if (H && H->bPlayer) { FMobaPour Pr(H); Fa(H, H->Team); } }
}
bool AMobaGameMode::RegardVoit(EMobaTeam T, const FVector& P) const { for (const FRegard& R : Regards) { if (R.Team == T && FVector::DistSquared2D(R.At, P) < FMath::Square((double)R.R)) { return true; } } return false; }

// =====================================================================================
//  Unites
// =====================================================================================
void AMobaUnit::Durees(TArray<float*, TInlineAllocator<32>>& L)
{
	L.Append({ &StunT, &RootT, &SlowT, &StaseT, &IntouchT, &InarretT, &CamoT, &StealthT, &BuffMST, &BuffAST, &FaibleT, &ProtegeT, &RevealT, &VuT, &SoinT, &DuelT, &CrestT, &BossBuffT }); for (float& T : CCt) { L.Add(&T); }
}
void AMobaHero::Durees(TArray<float*, TInlineAllocator<32>>& L) { Super::Durees(L); L.Append({ &RecallT, &EstompeT, &PotionT, &LentilleT }); }

void AMobaUnit::PlieFiche(FMobaPli& A)
{
	A.Nb(Level); int32 V[11] = { FMath::CeilToInt(Stats.HP), FMath::RoundToInt(Stats.Mana), FMath::RoundToInt(Stats.AD), FMath::RoundToInt(Stats.AP), FMath::RoundToInt(Stats.Armor), FMath::RoundToInt(Stats.MR), FMath::RoundToInt((IsHero() ? AttackSpeed() : Stats.AS) * 100), FMath::RoundToInt(IsHero() ? MoveSpeed() : Stats.MS), FMath::RoundToInt(Stats.Range), FMath::RoundToInt(Stats.Crit * 100), FMath::RoundToInt(UnitRadius) };
	for (int32& X : V) { A.Nb(X); } float Ech = GetActorScale3D().X; A.Q8(Ech, 4.f);
	if (!A.bLit || !A.Bon()) { return; }
	CadR = V[6] / 100.f; VitR = V[7]; if (!GM() || GM()->PlayerHero != this) { Stats.HP = FMath::Max(1, V[0]); Stats.Mana = V[1]; Stats.AD = V[2]; Stats.AP = V[3]; Stats.Armor = V[4]; Stats.MR = V[5]; Stats.AS = CadR; Stats.MS = VitR; Stats.Range = V[8]; Stats.Crit = V[9] / 100.f; }      // les siennes arrivent entieres par PlieMoi
	UnitRadius = FMath::Clamp(V[10], 5, 400);
	if (FMath::Abs(Ech - GetActorScale3D().X) > 0.03f) { SetActorScale3D(FVector(Ech)); }
}
void AMobaHero::PlieFiche(FMobaPli& A)
{
	Super::PlieFiche(A);
	A.Nb(Kills); A.Nb(Deaths); A.Nb(Assists); A.Nb(CS); A.Nb(Streak); A.Nb(NbPrises); int32 Fo = Forme, Rs = FMath::CeilToInt(RespawnT); A.Nb(Fo); A.Nb(Rs); A.Nb(Vole); A.Nb(Invo[0]); A.Nb(Invo[1]); A.Nb(Balise);
	bool bM = bDead; A.B(bM); uint8 N = (uint8)FMath::Min(12, Items.Num()); A.V(N); TArray<int32> L; for (int32 i = 0; i < N; ++i) { int32 X = A.bLit ? 0 : Items[i]; A.Nb(X); L.Add(X); }
	if (!A.bLit || !A.Bon()) { return; }
	RespawnT = Rs; Vole = FMath::Clamp(Vole, -1, Moba::Heroes().Num() - 1); for (int32& I : Invo) { I = FMath::Clamp(I, 0, Moba::Invocateurs().Num() - 1); } L.RemoveAll([](int32 X) { return !Moba::Items().IsValidIndex(X); });
	if (!Moba::Items().IsValidIndex(Balise)) { Balise = 47; } if (L != Items) { Items = L; CompteEffets(); }
	if (Fo != Forme) { FMuet M; ChangeForme(Fo); }
	if (bM != bDead) { if (bM) { TombeMiroir(); } else { ReleveMiroir(); } }
}

void AMobaUnit::PlieVif(FMobaPli& A)
{
	const bool bNeuf = !bConnu; const float PvAvant = HP; const uint8 CoupsAvant = NbCoups, GestesAvant = NbGestes;
	int32 Pv = FMath::CeilToInt(HP), Ma = FMath::CeilToInt(Mana), Bo = FMath::CeilToInt(Shield); A.Nb(Pv); A.Nb(Ma); A.Nb(Bo);
	const bool bCorpsVu = !IsHero() || GetMesh()->IsVisible(); const AMobaBalise* Ba = Kind == EMobaKind::Ward ? static_cast<const AMobaBalise*>(this) : nullptr;
	uint16 F = (bDead ? 1 : 0) | (bInvulnerable ? 2 : 0) | (bDashing ? 4 : 0) | (bMonte ? 8 : 0) | ((Vol & 3) << 4) | (bCorpsVu ? 64 : 0) | (bBossBuff ? 128 : 0) | (((int32)Crest & 3) << 8) | (Haut > 0.5f ? 1024 : 0) | (Ba && Ba->EteintT > 0 ? 2048 : 0) | (EngagedTarget.IsValid() ? 4096 : 0) | (NoirH > 0 ? 8192 : 0); A.V(F);
	TArray<float*, TInlineAllocator<32>> L; Durees(L); uint32 M = 0; if (!A.bLit) { for (int32 i = 0; i < L.Num(); ++i) { if (*L[i] > 0) { M |= 1u << i; } } } A.Var(M); for (int32 i = 0; i < L.Num(); ++i) { if (M & (1u << i)) { MobaMiroir::Temps(A, *L[i]); } else if (A.bLit) { *L[i] = 0; } }
	A.V(NbCoups); A.Q8(DurCoup, 1.6f); A.Q8(ArmeCoup, 1.f); A.V(QuelCoup); A.V(NbGestes); float Hh = Haut; if (F & 1024) { A.Q16(Hh, 0.5f); }
	if (!A.bLit || !A.Bon()) { return; }
	bConnu = true; NoirH = F & 8192 ? 0.5f : 0.f; HP = Pv; Mana = Ma; Shield = Bo; Haut = F & 1024 ? Hh : 0; bInvulnerable = (F & 2) != 0; bBossBuff = (F & 128) != 0; Crest = (EMobaBuff)FMath::Min(2, (F >> 8) & 3); Vol = (F >> 4) & 3;
	if (AMobaBalise* B2 = Cast<AMobaBalise>(this)) { B2->EteintT = F & 2048 ? 1.f : 0.f; }
	if (!bNeuf && HP < PvAvant - 0.5f) { FlashT = 0.2f; }
	const bool bElan = (F & 4) != 0; if (bElan && !bDashing && !bNeuf) { if (UMobaBeteAnim* B = Bete()) { B->Geste(EGeste::Bond, 0.55f, 0, 0.05f); } } bDashing = bElan;
	const bool bMo = (F & 8) != 0; if (bMo != bMonte) { bMonte = bMo; if (AMobaGameMode* G = GM(); G && G->Survie) { G->Survie->Harnache(Cast<AMobaHero>(this), bMo); } else if (G && G->Terres) { G->Terres->Harnache(Cast<AMobaHero>(this), bMo); } }
	const bool bMort = (F & 1) != 0; if (bMort != bDead) { if (bMort) { TombeMiroir(); } else { ReleveMiroir(); } }
	if (IsHero() && !bCorps && GetMesh()->IsVisible() != ((F & 64) != 0)) { GetMesh()->SetVisibility((F & 64) != 0, true); }
	if (!bNeuf && !bDead) { if (NbCoups != CoupsAvant) { JoueCoup(); } else if (NbGestes != GestesAvant) { JoueGeste(); } }
}

void AMobaUnit::JoueCoup()
{
	AttackAnimT = AttackAnimDur = DurCoup; if (Moba::Miroir()) { WindupTotal = ArmeCoup; }
	if (UMobaBeteAnim* B = Bete()) { B->Coup(DurCoup, ArmeCoup, QuelCoup); return; }
	if (AttackAnimSeq && GetMesh()->GetSkeletalMeshAsset()) { if (UAnimInstance* AI = GetMesh()->GetAnimInstance()) { AI->PlaySlotAnimationAsDynamicMontage(AttackAnimSeq, UMobaHeroAnim::Emplacement(AI), 0.06f, 0.15f, FMath::Clamp(FMath::Max(0.1f, AttackAnimSeq->GetPlayLength()) / FMath::Max(0.25f, DurCoup), 0.8f, 3.5f)); } }
}
void AMobaHero::JoueGeste()
{
	if (UMobaBeteAnim* B = Bete()) { B->Coup(0.5f, 0.2f, -1); return; }
	UAnimSequence* Sq = AttackAnimSeq ? AttackAnimSeq : CastAnim; if (Sq && GetMesh()->GetAnimInstance()) { GetMesh()->GetAnimInstance()->PlaySlotAnimationAsDynamicMontage(Sq, UMobaHeroAnim::Emplacement(GetMesh()->GetAnimInstance()), 0.05f, 0.2f, 1.7f); }
}

void AMobaUnit::TombeMiroir()
{
	if (bDead) { return; } bDead = true; HP = 0; WindupT = 0; DeathTime = GetWorld()->GetTimeSeconds(); bDashing = false; Haut = 0; AttackAnimT = 0; Order = EMobaOrder::Idle; OrderTarget = nullptr; EngagedTarget = nullptr; Contour(0);
}
void AMobaUnit::ReleveMiroir() { bDead = false; }
void AMobaCreature::TombeMiroir() { if (bDead) { return; } Super::TombeMiroir(); if (UMobaBeteAnim* B = Bete()) { B->Geste(GesteMort()); } }
void AMobaStructure::TombeMiroir() { if (bDead) { return; } Super::TombeMiroir(); SetRuined(true); RangeRing->SetVisibility(false); }
void AMobaStructure::ReleveMiroir() { Super::ReleveMiroir(); SetRuined(false); }
void AMobaBalise::TombeMiroir() { Super::TombeMiroir(); Model->SetVisibility(false); }
void AMobaHero::TombeMiroir()
{
	if (bDead) { return; } Super::TombeMiroir(); RecallT = 0; TeamRing->SetVisibility(false); CercleA = 0; if (!GetMesh()->IsVisible() && !bCorps) { GetMesh()->SetVisibility(true, true); } if (DeathAnim) { GetMesh()->PlayAnimation(DeathAnim, false); }
}
void AMobaHero::ReleveMiroir()
{
	Super::ReleveMiroir(); RespawnT = 0; GetMesh()->SetAnimationMode(EAnimationMode::AnimationBlueprint); if (Suivi.bLa) { SetActorLocation(Suivi.P0); }
	if (AMobaGameMode* G = bPlayer ? GM() : nullptr) { if (MobaOpt::Oui(EOpt::CamRevie)) { G->FocusPlayerCamera(); } }
}

void AMobaUnit::TickPantin(float Dt)
{
	if (IsStructure() || !Suivi.bLa) { return; }
	float Y = 0; const FVector P = Suivi.Ici(Y); SetActorLocationAndRotation(P, FRotator(0, Y, 0));
	FVector V(Suivi.V.X, Suivi.V.Y, 0); if (bDead || bDashing || Vol > 0 || V.SizeSquared() < 400 || FMobaSuivi::Quand > Suivi.T1 + 120) { V = FVector::ZeroVector; }
	MobaMiroir::Avance(GetCharacterMovement(), V);
}

/** Tout ce que la personne sait de son propre champion, et elle seule. */
void AMobaHero::PlieMoi(FMobaPli& A, int32 Quoi)
{
	auto Epars = [&A](float* T, int32 N, float Pas)       // seules les cases non nulles partent
	{
		uint8 K = 0; if (!A.bLit) { for (int32 i = 0; i < N; ++i) { K += T[i] != 0; } A.V(K); for (int32 i = 0; i < N; ++i) { if (T[i] != 0) { uint8 I = (uint8)i; A.V(I); if (Pas > 0) { float X = T[i]; A.Q16(X, Pas); } else { A.R(T[i]); } } } return; }
		A.V(K); for (int32 i = 0; i < N; ++i) { T[i] = 0; } for (int32 i = 0; i < K && A.Bon(); ++i) { uint8 I = 0; float X = 0; A.V(I); if (Pas > 0) { A.Q16(X, Pas); } else { A.R(X); } if (I < N) { T[I] = X; } }
	};
	if (Quoi == 0)
	{
		uint8 Al = 0; for (int32 i = 0; i < 4; ++i) { Al |= Allume[i] ? 1 << i : 0; } A.V(Al);
		for (int32 i = 0; i < 4; ++i) { A.Q16(Cooldown[i], 0.02f); A.Q16(ReserveT[i], 0.05f); A.Q16(PhaseT[i], 0.02f); int8 Re = (int8)Reserve[i], Ph = (int8)Phase[i]; A.V(Re); A.V(Ph); if (A.bLit) { Reserve[i] = Re; Phase[i] = Ph; Allume[i] = (Al >> i) & 1; } }
		for (int32 i = 0; i < 2; ++i) { A.Q16(InvoCD[i], 0.05f); A.Q16(InvoGarde[i], 0.05f); }
		int8 Pe = (int8)PendingSlot; A.V(Pe); if (A.bLit) { PendingSlot = Pe; } A.Q16(CanalT, 0.02f); A.Q16(BaliseCD, 0.05f); A.Q16(FoudreT, 0.05f); A.Q16(RespawnT, 0.05f);
		int32 Go = FMath::FloorToInt(Gold), Ex = FMath::FloorToInt(XP); A.Nb(Go); A.Nb(Ex); if (A.bLit) { Gold = Go; XP = Ex; }
		Epars(EffCD, (int32)EEff::Nb, 0.05f); Epars(EffT, (int32)EEff::Nb, 0.05f); Epars(RCd, Moba::NbRunes, 0.05f); Epars(PT, 8, 0.05f);
		uint8 N = (uint8)FMath::Min(40, Etat.Num()); A.V(N);
		if (!A.bLit) { int32 k = 0; for (TPair<int32, FEtat>& E : Etat) { if (k++ >= N) { break; } uint16 I = (uint16)E.Key; A.V(I); A.Q16(E.Value.CD, 0.05f); A.Nb(E.Value.N); } }
		else { TMap<int32, FEtat> L; for (int32 k = 0; k < N && A.Bon(); ++k) { uint16 I = 0; FEtat E; A.V(I); A.Q16(E.CD, 0.05f); A.Nb(E.N); if (Moba::Items().IsValidIndex(I)) { L.Add(I, E); } } Etat = MoveTemp(L); }
	}
	else if (Quoi == 1)
	{
		for (int32& R : Rank) { A.Nb(R); } A.Nb(SkillPoints); A.Nb(BaliseN); A.Nb(PotionId); A.Nb(Foudres); A.R(JungleN); for (float& P : PN) { A.R(P); } Epars(EffN, (int32)EEff::Nb, 0); Epars(RN, Moba::NbRunes, 0);
		int32 N = Achats.Num(); A.Nb(N); if (A.bLit) { Achats.SetNum(FMath::Clamp(N, 0, 200)); }
	}
	else { MobaMiroir::Stats(A, Stats); MobaMiroir::Stats(A, Nu); MobaMiroir::Stats(A, Bonus); }
}

// =====================================================================================
//  Projectiles, zones et lieux
// =====================================================================================
/** Tout sauf la pose. */
void AMobaProjectile::Plie(FMobaPli& A)
{
	uint16 N = A.bLit ? 0 : MobaMiroir::Numero(NomModele); A.V(N); FLinearColor C = Color; MobaMiroir::Couleur(A, C); float T = Size, Ech = GetActorScale3D().X; uint8 St = (uint8)Style; A.Q8(T, 6.f); ::Demi(A, Ech); A.V(St); A.Q16(Tourne, 1.f);
	uint8 F = (bHoming ? 1 : 0) | (bAuto ? 2 : 0) | (IsHidden() ? 4 : 0); A.V(F); if (!A.bLit || !A.Bon()) { return; }
	const FName M = MobaMiroir::Nom(N); bAuto = (F & 2) != 0; bHoming = (F & 1) != 0; Style = St; if (M != NomModele || !C.Equals(Color, 0.01f)) { SetupMesh(M.IsNone() ? FName(TEXT("SM_Bolt")) : M, C, 1.f); NomModele = M; } Size = T; Ech = FMath::Clamp(Ech, 0.05f, 12.f); SetActorScale3D(!bAuto && NomModele == FName(TEXT("SM_Bolt")) ? FVector(Ech, Ech * 0.494f, Ech * 0.494f) : FVector(Ech)); if (IsHidden() != ((F & 4) != 0)) { SetActorHiddenInGame((F & 4) != 0); }
}
void AMobaArea::Plie(FMobaPli& A)
{
	FLinearColor C = Ability.Color; float R = Ability.Radius, D = Ability.Delay, Ag = FMath::FloorToFloat(Age * 2) * 0.5f; uint8 St = (uint8)Ability.Style; EMobaTeam Te = Team; MobaMiroir::Camp(A, Te); MobaMiroir::Couleur(A, C); Demi(A, R); Demi(A, D); A.V(St); A.Q8(Ag, 10.f);
	if (!A.bLit || !A.Bon() || Mat) { return; } FMobaAbility Ab; Ab.Color = C; Ab.Radius = R; Ab.Delay = D; Ab.Style = St; Init(nullptr, Ab, FMobaHit()); Age = Ag; Team = Te; AvT = Te == EMobaTeam::Blue ? 0.f : FMath::Min(FMobaPrevu::Avance, 0.12f);
}
void AMobaZone::Plie(FMobaPli& A)
{
	MobaMiroir::Camp(A, Team); Demi(A, Rayon); float Re = FMath::CeilToFloat(FMath::Min(Reste, 1000.f) * 2) * 0.5f; Demi(A, Re); uint8 St = (uint8)Style; A.V(St); A.Nb(Code); MobaMiroir::Couleur(A, Couleur);
	uint16 N = A.bLit || !Modele->GetStaticMesh() ? 0 : MobaMiroir::Numero(Modele->GetStaticMesh()->GetFName()); A.V(N);
	const bool bLibre = Hauteur == 0, bFixe = Tourne == 0; uint8 F = (Modele->GetVisibleFlag() ? 1 : 0) | (Trait->GetVisibleFlag() ? 2 : 0) | (bEffets ? 4 : 0) | (bCache ? 8 : 0) | (bArrete ? 16 : 0) | (IsHidden() ? 32 : 0) | (bLibre ? 64 : 0) | (bFixe ? 128 : 0); A.V(F);
	float Ec = Modele->GetRelativeScale3D().X, Tr = Trait->GetRelativeScale3D().X; Demi(A, Ec); Demi(A, Tr); A.Q16(Hauteur, 0.5f); A.Q16(Tourne, 1.f);
	FVector L = Modele->GetRelativeLocation(); FRotator R = Modele->GetRelativeRotation(); if (F & 64) { float X = L.X, Y = L.Y, Z = L.Z; A.Q16(X, 0.5f); A.Q16(Y, 0.5f); A.Q16(Z, 0.5f); L = FVector(X, Y, Z); } if (F & 128) { float X = R.Pitch, Y = R.Yaw, Z = R.Roll; Lacet(A, X); Lacet(A, Y); Lacet(A, Z); R = FRotator(X, Y, Z); }
	if (!A.bLit || !A.Bon()) { return; }
	Style = St; bEffets = (F & 4) != 0; bCache = (F & 8) != 0; bArrete = (F & 16) != 0; if (Age <= 0 || FMath::Abs(Re - Reste) > 0.8f) { Reste = Re; }
	const FName M = MobaMiroir::Nom(N); if (M != NomModele || (!TraitMat && Rayon > 60)) { NomModele = M; Monte(M.IsNone() ? nullptr : *M.ToString(), Ec); }
	Modele->SetRelativeScale3D(FVector(Ec)); if (Tr > 0.01f) { Trait->SetRelativeScale3D(FVector(Tr, Tr, 1)); } if (F & 64) { Modele->SetRelativeLocation(L); } if (F & 128) { Modele->SetRelativeRotation(R); }
	if (Modele->GetVisibleFlag() != ((F & 1) != 0)) { Modele->SetVisibility((F & 1) != 0); } if (Trait->GetVisibleFlag() != ((F & 2) != 0)) { Trait->SetVisibility((F & 2) != 0); } if (IsHidden() != ((F & 32) != 0)) { SetActorHiddenInGame((F & 32) != 0); }
}
void AMobaAltar::Plie(FMobaPli& A) { const EMobaTeam Av = Holder; MobaMiroir::Camp(A, Holder); MobaMiroir::Camp(A, Taker); A.Q8(Progress, 1.f); A.Q16(LockT, 0.25f); A.B(bContested); if (A.bLit) { if (Holder != Av && Holder != EMobaTeam::Neutral) { EclatMontre = 1.6f; } Paint(); } }
void AMobaRelic::Plie(FMobaPli& A) { A.B(bReady); int32 T = FMath::CeilToInt(Timer); A.Nb(T); if (A.bLit) { Timer = T; Mesh->SetVisibility(bReady); } }
void AMobaPoint::Plie(FMobaPli& A) { MobaMiroir::Camp(A, Camp); MobaMiroir::Camp(A, Preneur); A.Q8(Avance, 1.f); A.B(bDispute); }
void AMobaCamp::Plie(FMobaPli& A) { bool bV = IsAlive(); int32 T = FMath::CeilToInt(Timer); A.B(bV); A.Nb(T); A.B(bSpawnedOnce); if (A.bLit) { bVivantR = bV; Timer = T; } }

void AMobaGameMode::PlieJeu(FMobaPli& A)
{
	for (int32& N : TeamKills) { A.Nb(N); } for (int32& N : TeamTowers) { A.Nb(N); } for (int32& N : Vasards) { A.Nb(N); } for (float& S : Score) { A.Q16(S, 0.1f); } for (float& N : NoirT) { MobaMiroir::Temps(A, N); }
	A.Nb(Meneur); A.Nb(Element); A.Nb(WaveNum); for (TArray<int32>& V : Vouivres) { int32 N = V.Num(); A.Nb(N); N = FMath::Clamp(N, 0, 20); if (A.bLit) { V.SetNumZeroed(N); } for (int32& X : V) { A.Nb(X); } }
	if (A.bLit && Moba::Envers()) { Swap(TeamKills[0], TeamKills[1]); Swap(TeamTowers[0], TeamTowers[1]); Swap(Vasards[0], Vasards[1]); Swap(Score[0], Score[1]); Swap(NoirT[0], NoirT[1]); Swap(Vouivres[0], Vouivres[1]); if (Meneur >= 0) { Meneur = 1 - Meneur; } }
}

/** Chez un joueur : le brouillard s'ouvre autour de son equipe. Ce qui est cache ne lui a meme pas ete envoye. */
void AMobaGameMode::VisionMiroir()
{
	if (Terres) { Terres->Vision(); return; } if (Epreuve) { Epreuve->Vision(); return; }
	if (Survie) { for (AMobaUnit* U : Units) { if (IsValid(U)) { U->BrushId = U->bDead || U->Vol > 0 ? -1 : Vision->HerbeEn(U->GetActorLocation()); } } }
	else { for (AMobaUnit* U : Units) { if (!IsValid(U)) { continue; } U->BrushId = -1; if (!U->IsStructure()) { for (const AMobaBrush* B : Brushes) { if (B->Contains(U->GetActorLocation())) { U->BrushId = B->Id; break; } } } } }
	Vision->Efface(); const float Noir = NoirT[0] > 0 ? 0.2f : 1.f; static TArray<UMobaVision::FRegardU> Yeux; Yeux.Reset();
	for (const AMobaUnit* V : Units)
	{
		if (!IsValid(V) || V->bDead || V->Team != EMobaTeam::Blue || (V->Kind == EMobaKind::Ward && static_cast<const AMobaBalise*>(V)->EteintT > 0)) { continue; }
		Yeux.Add({ 0, V->GetActorLocation(), V->IsHero() ? (V->Vol > 0 ? 2400.f : 1250.f) * (NoirT[0] > 0 || V->NoirH > 0 ? 0.36f : 1.f) : (V->IsStructure() ? 1150.f : (V->Kind == EMobaKind::Ward ? 900.f : (V->Kind == EMobaKind::Pet ? 700.f : 1000.f))) * Noir, V->BrushId, V->GetUniqueID() });
	}
	Vision->EclaireTout(Yeux);
	for (const FRegard& R : Regards) { int32 Bu = -1; if (Survie) { Bu = Vision->HerbeEn(R.At); } else { for (const AMobaBrush* B : Brushes) { if (B->Contains(R.At)) { Bu = B->Id; break; } } } Vision->Eclaire(0, R.At, R.R, Bu); }
	if (!Survie) { Vision->Eclaire(0, Sources[0], 1100.f, -1); }
	Vision->Puis([this] { for (AMobaUnit* U : Units) { if (!IsValid(U)) { continue; } U->bVisibleToEnemy = U->Team == EMobaTeam::Blue || U->Montre(); if (U->Team != EMobaTeam::Blue && !U->IsStructure() && U->Montre() && !U->bDead && U->Vol == 0) { Vision->Halo(U->GetActorLocation(), U->Radius() + 90.f); } } });
}

// =====================================================================================
//  Serveur : la photographie
// =====================================================================================
TSharedPtr<TArray<uint8>> FMobaRegie::Range(uint32 Id, FMobaPli& A)
{
	FAvant& V = Avant.FindOrAdd(Id); V.Tour = Tour; if (!V.O.IsValid() || *V.O != A.O) { V.O = MakeShared<TArray<uint8>>(MoveTemp(A.O)); } return V.O;
}

void FMobaRegie::Photo(AMobaGameMode* G, int32 Cadence)
{
	++Tour; Vues.Reset(); UWorld* W = G->GetWorld();
	auto Met = [this](uint8 Genre, uint32 N, FMobaPli& A) -> FVue& { FVue& V = Vues.AddDefaulted_GetRef(); V.Id = ((uint32)Genre << 24) | (N & Num24); V.Genre = Genre; V.O = Range(V.Id, A); return V; };
	{ FMobaPli A; A.R(G->MatchTime); Met(GHeure, 0, A).bTous = true; }
	{ FMobaPli A; G->PlieJeu(A); Met(GJeu, 0, A).bTous = true; }
	static TWeakObjectPtr<AMobaGameMode> Ou; static TMap<const AMobaUnit*, int32> Rangs; if (Ou.Get() != G) { Ou = G; Rangs.Reset(); int32 n = 0; for (AMobaStructure* S : Batis(G)) { Rangs.Add(S, n++); } }
	for (AMobaUnit* U : G->Units)
	{
		if (!IsValid(U) || !U->NumR || U->IsA<AMobaBete>()) { continue; }
		// La fiche d'un sbire ou d'une tour ne change presque jamais : on la relit une photo sur quatre
		const uint32 IdF = ((uint32)GFiche << 24) | (U->NumR & Num24); if (FAvant* Av = U->IsHero() ? nullptr : Avant.Find(IdF); Av && Av->O.IsValid() && (Tour + U->NumR) % 4) { Av->Tour = Tour; FVue& V = Vues.AddDefaulted_GetRef(); V.Id = IdF; V.Genre = GFiche; V.O = Av->O; V.U = U; V.bTous = U->IsStructure(); continue; }
		FMobaPli A; uint8 K = (uint8)U->Kind; A.V(K); EMobaTeam T = U->Team; MobaMiroir::Camp(A, T); uint8 Ty = 0, Ma = 255, Pl = 0; int32 La = 0;
		if (const AMobaHero* H = Cast<AMobaHero>(U)) { Pl = (uint8)G->Heroes.Find(const_cast<AMobaHero*>(H)); if (G->Terres) { La = H->HeroIdx; Ma = H->bAbsent ? 1 : 0; } }
		else if (const AMobaMinion* M = Cast<AMobaMinion>(U)) { Ty = (uint8)M->Type; La = M->Lane; Pl = M->bPromu; }
		else if (const AMobaMonster* Mo = Cast<AMobaMonster>(U)) { Ty = (uint8)Mo->Type; Pl = Mo->bCampLeader; if (G->Terres) { La = Mo->Level; } }
		else if (const AMobaPet* P = Cast<AMobaPet>(U)) { Ty = (uint8)P->Type; Pl = (uint8)P->Rang; Ma = (uint8)G->Heroes.Find(P->Maitre.Get()); }
		else if (const AMobaBalise* B = Cast<AMobaBalise>(U)) { Ty = (uint8)B->Type; Ma = (uint8)G->Heroes.Find(B->Maitre.Get()); }
		else { const int32* R = Rangs.Find(U); if (!R) { continue; } Pl = (uint8)*R; }
		A.V(Ty); A.V(Ma); A.V(Pl); A.Nb(La); U->PlieFiche(A); FVue& V = Met(GFiche, U->NumR, A); V.U = U; V.bTous = U->IsHero() || U->IsStructure();
	}
	for (int32 i = 0; i < G->Altars.Num(); ++i) { FMobaPli A; G->Altars[i]->Plie(A); Met(GAutel, i, A).bTous = true; }
	for (int32 i = 0; i < G->Relics.Num(); ++i) { FMobaPli A; G->Relics[i]->Plie(A); Met(GRelique, i, A).bTous = true; }
	for (int32 i = 0; i < G->Points.Num(); ++i) { FMobaPli A; G->Points[i]->Plie(A); Met(GPoint, i, A).bTous = true; }
	for (int32 i = 0; i < G->Camps.Num(); ++i) { FMobaPli A; G->Camps[i]->Plie(A); Met(GCampJ, i, A).bTous = true; }
	if (AMobaSurvie* S = G->Survie)
	{
		{ FMobaPli A; S->PlieToile(A); Met(GSurvie, 0, A).bTous = true; } { FMobaPli A; S->PlieLieux(A); Met(GLieux, 0, A).bTous = true; } { FMobaPli A; S->PlieCoffres(A); Met(GCoffres, 0, A).bTous = true; }
		for (int32 i = 0; i < S->Tous.Num(); ++i) { FMobaPli A; S->PlieCombattant(A, i); Met(GCombattant, i, A).bTous = true; }
	}
	if (AMobaNuee* Nu = G->Nuee())
	{
		{ FMobaPli A; Nu->PlieEtat(A); Met(GNuee, 0, A).bTous = true; } for (int32 i = 0; i < Nu->Tous.Num(); ++i) { FMobaPli A; Nu->PlieJoueur(A, i); Met(GJoueurN, i, A).bTous = true; } for (int32 i = 0; i < AMobaNuee::NbButins; ++i) { FMobaPli A; Nu->PlieButin(A, i); Met(GButin, i, A).bTous = true; } for (int32 i = 0; i < AMobaNuee::NbTirs; ++i) { FMobaPli A; Nu->PlieTirs(A, i); Met(GTirs, i, A).bTous = true; }
		static TArray<uint8> Blocs[AMobaNuee::NbBlocs]; for (int32 i = 0; i < AMobaNuee::NbBlocs; ++i) { if ((Tour + i) % (3 * Cadence) == 0 || !Blocs[i].Num()) { FMobaPli A; Nu->PlieFoule(A, i); Blocs[i] = MoveTemp(A.O); } FMobaPli A; A.O = Blocs[i]; Met(GFoule, i, A).bTous = true; }
	}
	if (AMobaArene* Ar = G->Arene()) { { FMobaPli A; Ar->PlieEtat(A); Met(GLice, 0, A).bTous = true; } { FMobaPli A; Ar->PlieDuos(A); Met(GDuos, 0, A).bTous = true; } for (int32 i = 0; i < Ar->Tous.Num(); ++i) { FMobaPli A; Ar->PlieLutteur(A, i); Met(GLutteur, i, A).bTous = true; } }
	if (G->Terres)      // les amis au loin : ou ils en sont, trois fois par seconde
	{
		if (Tour % (10 * Cadence) == 1 || !Amis.Num()) { FMobaPli A; int32 N = 0; for (const AMobaHero* H : G->Heroes) { N += H && !H->bAbsent; } A.Nb(N); for (int32 i = 0; i < G->Heroes.Num(); ++i) { const AMobaHero* H = G->Heroes[i]; if (!H || H->bAbsent) { continue; } uint8 I = (uint8)i; int32 X = FMath::RoundToInt(H->GetActorLocation().X / 100), Y = FMath::RoundToInt(H->GetActorLocation().Y / 100); float V = H->HP / FMath::Max(1.f, H->Stats.HP); A.V(I); A.Nb(X); A.Nb(Y); A.Q8(V, 1); } Amis = MoveTemp(A.O); }
		FMobaPli A; A.O = Amis; Met(GAmis, 0, A).bTous = true;
	}
	for (AMobaUnit* U : G->Units)
	{
		if (!IsValid(U) || !U->NumR || U->IsA<AMobaBete>()) { continue; } if ((G->Terres || G->Epreuve) && U->IsHero() && static_cast<const AMobaHero*>(U)->bAbsent) { continue; } FMobaPli A; FVector P = U->GetActorLocation(); float Y = U->GetActorRotation().Yaw; MobaMiroir::Pose(A, P, Y); U->PlieVif(A); FVue& V = Met(GVif, U->NumR, A); V.U = U; V.P = P; V.bTous = U->IsStructure();
		if (!V.bTous) { FAvant& Av = Avant.FindChecked(V.Id); if (!Av.Lent.IsValid() || (Tour + U->NumR) % (6 * Cadence) == 0) { Av.Lent = V.O; } V.Lent = Av.Lent; }
	}
	static uint32 Compte = 0;
	for (TActorIterator<AMobaProjectile> It(W); It; ++It)
	{
		AMobaProjectile* X = *It; if (!IsValid(X)) { continue; } if (!X->NumR) { X->NumR = ++Compte; } FMobaPli A; FVector P = X->GetActorLocation(); float Y = X->GetActorRotation().Yaw; MobaMiroir::Pose(A, P, Y); X->Plie(A); FVue& V = Met(GProjectile, X->NumR, A); V.P = P; V.Team = X->Camp();
	}
	for (TActorIterator<AMobaArea> It(W); It; ++It)
	{
		AMobaArea* X = *It; if (!IsValid(X)) { continue; } if (!X->NumR) { X->NumR = ++Compte; } FMobaPli A; FVector P = X->GetActorLocation(); float Y = 0; MobaMiroir::Pose(A, P, Y); X->Plie(A); FVue& V = Met(GAire, X->NumR, A); V.P = P; V.Team = X->Camp();
	}
	for (const TWeakObjectPtr<AMobaZone>& Z : G->Zones)
	{
		AMobaZone* X = Z.Get(); if (!IsValid(X)) { continue; } if (!X->NumR) { X->NumR = ++Compte; } FMobaPli A; FVector P = X->GetActorLocation(); float Y = X->GetActorRotation().Yaw; MobaMiroir::Pose(A, P, Y); X->Plie(A); FVue& V = Met(GZone, X->NumR, A); V.P = P; V.Team = X->Team; V.bCache = X->bCache && X->VuT <= 0;
	}
	Vues.Sort([](const FVue& A, const FVue& B) { return A.Id < B.Id; });
	if (Tour % 64 == 0) { for (auto It = Avant.CreateIterator(); It; ++It) { if (Tour - It->Value.Tour > 64) { It.RemoveCurrent(); } } }
}

bool FMobaRegie::VoitLieu(const AMobaGameMode* G, const AMobaHero* H, const FVector& P)
{
	if (G->Terres) { return FVector::DistSquared2D(H->GetActorLocation(), P) < 3000.0 * 3000.0; }
	if (G->Epreuve)
	{
		if (G->Nuee()) { return FVector::DistSquared2D(H->GetActorLocation(), P) < 2900.0 * 2900.0; } const AMobaEpreuve* E = G->Epreuve; const FVector Ici = H->GetActorLocation(); const int32 Z = E->M->G->ZoneDe(FVector2D(Ici)); if (Z != E->M->G->ZoneDe(FVector2D(P))) { return false; } if (E->Comptoir(H)) { return true; }
		for (const AMobaHero* X : G->Heroes) { if (X && X->Team == H->Team && !X->bDead && FVector::DistSquared2D(X->GetActorLocation(), P) < FMath::Square(E->Regard(X) + 150.0) && E->M->Vue(X->GetActorLocation(), P)) { return true; } } return G->RegardVoit(H->Team, P);
	}
	if (G->Survie) { const float R = H->Vol == 1 || H->Vol == 2 ? 5200.f : 2700.f; return FVector::DistSquared2D(H->GetActorLocation(), P) < R * R; }
	return (int32)H->Team < 2 && G->Vision && G->Vision->Voit((int32)H->Team, P, true);
}
bool FMobaRegie::Voit(const AMobaGameMode* G, const AMobaHero* H, const AMobaUnit* U)
{
	// Monde partage : tout ce qui est pres part, et chacun fait sa propre ombre, avec ses lampes
	if (G->Terres) { if (U == H) { return true; } const double D = FVector::DistSquared2D(H->GetActorLocation(), U->GetActorLocation()); return D < (U->IsHero() ? 3900.0 * 3900.0 : 3000.0 * 3000.0) && (U->Team == H->Team || !U->IsStealthed() || U->RevealT > 0 || U->VuT > 0); }
	if (U->Team == H->Team || U->IsStructure()) { return true; }
	if (G->Epreuve)      // la Nuee montre tout ; dans la Lice, seulement son arene, et ce qu'un des deux voit
	{
		const AMobaEpreuve* E = G->Epreuve; if (G->Nuee()) { return !U->IsStealthed() || U->RevealT > 0; } if (E->M->G->ZoneDe(FVector2D(H->GetActorLocation())) != E->M->G->ZoneDe(FVector2D(U->GetActorLocation()))) { return false; } if (E->Comptoir(H)) { return true; }
		for (const AMobaHero* X : G->Heroes) { if (!X || X->Team != H->Team) { continue; } if (!X->bDead && E->Voit(X, U)) { return true; } for (const TWeakObjectPtr<AMobaPet>& Q : X->Compagnons) { if (Q.IsValid() && !Q->bDead && E->Voit(Q.Get(), U)) { return true; } } for (const TWeakObjectPtr<AMobaBalise>& Q : X->Balises) { if (Q.IsValid() && !Q->bDead && Q->EteintT <= 0 && E->Voit(Q.Get(), U)) { return true; } } }
		return G->RegardVoit(H->Team, U->GetActorLocation()) && (!U->IsStealthed() || U->RevealT > 0 || U->VuT > 0);
	}
	if (!G->Survie) { return (int32)H->Team < 2 && (U->VuPar & (1 << (int32)H->Team)); }
	const double D = FVector::DistSquared2D(H->GetActorLocation(), U->GetActorLocation()); const bool bAir = H->Vol == 1 || H->Vol == 2; if (bAir) { return D < 5200.0 * 5200.0; } if (U->Vol == 1 || U->Vol == 2) { return D < 3000.0 * 3000.0; }
	const bool bRev = U->RevealT > 0 || U->VuT > 0; if (U->IsStealthed() && !bRev) { return false; } if (U->VuT > 0.31f && D < 1600.0 * 1600.0) { return true; }
	const FVector P = U->GetActorLocation(); auto Oeil = [&](const FVector& De, double R, int32 Bu) { return FVector::DistSquared2D(De, P) < R * R && (bRev || U->BrushId < 0 || U->BrushId == Bu) && G->Vision->Ligne(De, P); };
	if (Oeil(H->GetActorLocation(), H->NoirH > 0 ? 450 : 1250, H->BrushId)) { return true; }
	for (const TWeakObjectPtr<AMobaPet>& Q : H->Compagnons) { if (Q.IsValid() && !Q->bDead && Oeil(Q->GetActorLocation(), 700, Q->BrushId)) { return true; } }
	for (const TWeakObjectPtr<AMobaBalise>& Q : H->Balises) { if (Q.IsValid() && !Q->bDead && Q->EteintT <= 0 && Oeil(Q->GetActorLocation(), 900, Q->BrushId)) { return true; } }
	return G->RegardVoit(H->Team, P);
}
void FMobaRegie::Pour(AMobaGameMode* G, AMobaHero* H, TArray<FMobaEntite>& Out)
{
	// Chacun recoit vite ce qui est pres de lui ou de l'endroit qu'il regarde ; le reste, qu'il ne voit que sur la petite carte, cinq fois par seconde. En vol au-dessus de l'ile, la vue porte plus loin
	Out.Reset(Vues.Num() + 4); static uint32 Cle = 0; ++Cle; const FVector Ici = H->GetActorLocation(), La = H->Regarde.IsZero() ? Ici : H->Regarde; const double Pres = FMath::Square(G->Survie && H->Vol > 0 ? 4500.0 : 2700.0);
	for (const FVue& V : Vues)
	{
		if (!V.bTous)
		{
			if (V.U) { if (V.U->VuCle != Cle) { V.U->VuCle = Cle; V.U->bVuCle = Voit(G, H, V.U); } if (!V.U->bVuCle) { continue; } }
			else if (V.Team != H->Team && (V.bCache || !VoitLieu(G, H, V.P))) { continue; } else if (G->Terres && !VoitLieu(G, H, V.P)) { continue; }
		}
		Out.Add({ V.Id, V.Lent.IsValid() && V.U != H && FVector::DistSquared2D(V.P, Ici) > Pres && FVector::DistSquared2D(V.P, La) > Pres ? V.Lent : V.O });
	}
	auto Prive = [&](uint8 Genre, TFunctionRef<void(FMobaPli&)> F) { FMobaPli A; F(A); Out.Add({ (uint32)Genre << 24, MakeShared<TArray<uint8>>(MoveTemp(A.O)) }); };
	if (G->Survie) { Prive(GSol, [&](FMobaPli& A) { G->Survie->PlieSol(A, H); }); }
	Prive(GMoi, [&](FMobaPli& A) { H->PlieMoi(A, 0); }); Prive(GMoiFiche, [&](FMobaPli& A) { H->PlieMoi(A, 1); }); Prive(GMoiStats, [&](FMobaPli& A) { H->PlieMoi(A, 2); });
	if (G->Survie) { Prive(GMoiSurvie, [&](FMobaPli& A) { G->Survie->PlieMoi(A, H); }); }
	if (AMobaArene* Ar = G->Arene()) { Prive(GMonLutteur, [&](FMobaPli& A) { Ar->PlieMoi(A, H); }); Prive(GMonDuel, [&](FMobaPli& A) { Ar->PlieDuel(A, H); }); }
	Prive(GMarche, [&](FMobaPli& A) { H->PliePas(A); });
}

// =====================================================================================
//  Joueur : le miroir
// =====================================================================================
void FMobaReflet::Vide() { Suite.Reset(); Evts.Reset(); Connus.Reset(); Base = 1e18; Montre = Neuve = 0; Gigue = 12; Ecart = 33; RetardMs = 50; bVise = false; Recues = 0; bPremiere = false; FMobaSuivi::Quand = 0; FMobaPrevu::Vide(); }
AMobaUnit* FMobaReflet::Unite(uint32 N) const { const FConnu* C = Connus.Find(((uint32)GFiche << 24) | N); return C ? Cast<AMobaUnit>(C->Qui.Get()) : nullptr; }

void FMobaReflet::Recoit(const TSharedPtr<FMobaImage>& I)
{
	if (!I.IsValid()) { return; } ++Recues;
	if (Base > 1e17) { T32 = I->T; T64 = I->T; } else if ((int32)(I->T - T32) > 0) { T64 += I->T - T32; T32 = I->T; }
	const double T = EnMs(I->T), D = FApp::GetCurrentTime() * 1000 - T; const float Ec = Neuve > 0 ? (float)FMath::Clamp(T - Neuve, 0.0, 300.0) : 33.f; Neuve = FMath::Max(Neuve, T);
	if (D < Base || Base > 1e17) { Base = D; } else { Base += (D - Base) * 0.00012 * Ec; }
	const float Oubli = FMath::Pow(0.6f, Ec / 1000); Gigue = FMath::Max(Gigue * Oubli, (float)FMath::Min(260.0, D - Base)); Ecart = FMath::Max(Ecart * Oubli, Ec);
	for (int32 i = I->E.Num() - 1; i >= 0 && (I->E[i].Id >> 24) == GMarche; --i) { if (I->E[i].O.IsValid()) { FMobaPli A(*I->E[i].O); FMobaPasDit Di; Di.Plie(A); if (A.Bon()) { Di.T = T; FMobaPrevu::Recoit(Di); } } }      // la marche de son champion se lit tout de suite, sans attendre son heure
	for (const FMobaEvt& E : I->Evt) { Evts.Add(E); }
	int32 k = Suite.Num(); while (k > 0 && (int32)(Suite[k - 1]->T - I->T) > 0) { --k; } Suite.Insert(I, k); if (k == 0) { bVise = false; } while (Suite.Num() > 90) { Suite.RemoveAt(0); }
}

void FMobaReflet::Tick(AMobaGameMode* G, float Dt)
{
	if (!G || Base > 1e17) { return; }
	const float Voulu = FMath::Clamp(Ecart + Gigue * 1.2f + 1.5f, 15.f, 240.f); RetardMs = FMath::FInterpTo(RetardMs, Voulu, Dt, Voulu > RetardMs ? 4.f : 0.5f);
	const double Q = FApp::GetCurrentTime() * 1000 - Base - RetardMs; Montre = FMath::Abs(Q - Montre) > 1500 ? Q : FMath::Max(Montre, Q); FMobaSuivi::Quand = Montre;
	int32 n = 0; while (n < Suite.Num() && EnMs(Suite[n]->T) <= Montre) { ++n; }
	if (n) { const TSharedPtr<FMobaImage> I = Suite[n - 1]; Suite.RemoveAt(0, n); Applique(G, *I); bVise = false; bPremiere = true; }
	if (!bVise && Suite.Num() && bPremiere) { Vise(*Suite[0]); bVise = true; }
	if (Evts.Num()) { TArray<FMobaEvt> L; for (int32 i = 0; i < Evts.Num(); ) { if (EnMs(Evts[i].T) <= Montre) { L.Add(Evts[i]); Evts.RemoveAt(i); } else { ++i; } } for (const FMobaEvt& E : L) { if (E.O.IsValid() && Montre - EnMs(E.T) < 1500) { FMobaPli A(*E.O); FMobaCapte::Joue(G, A); } } }
}

void FMobaReflet::Vise(const FMobaImage& I)
{
	for (const FMobaEntite& E : I.E)
	{
		const uint8 Ge = E.Id >> 24; if ((Ge != GVif && Ge != GProjectile && Ge != GZone) || !E.O.IsValid()) { continue; }
		FMobaSuivi* S = nullptr;
		if (Ge == GVif) { if (AMobaUnit* U = Unite(E.Id & Num24)) { S = &U->Suivi; } }
		else if (FConnu* C = Connus.Find(E.Id)) { if (AMobaProjectile* P = Cast<AMobaProjectile>(C->Qui.Get())) { S = &P->Suivi; } else if (AMobaZone* Z = Cast<AMobaZone>(C->Qui.Get())) { S = &Z->Suivi; } }
		if (!S || !S->bLa) { continue; } FMobaPli A(*E.O); FVector P; float Y = 0; MobaMiroir::Pose(A, P, Y); if (A.Bon()) { S->Vise(P, Y, EnMs(I.T)); }
	}
}

void FMobaReflet::Applique(AMobaGameMode* G, const FMobaImage& I)
{
	++Tour; const double Now = FPlatformTime::Seconds();
	for (const FMobaEntite& E : I.E)
	{
		if (!E.O.IsValid()) { continue; } FConnu& C = Connus.FindOrAdd(E.Id); const bool bMeme = !C.bAbsent && !C.bEncore && C.O.IsValid() && (C.O == E.O || *C.O == *E.O);
		C.Tour = Tour; C.bAbsent = C.bEncore = false; Lis(G, E.Id, C, E, EnMs(I.T), bMeme); if (FConnu* D = Connus.Find(E.Id)) { D->O = E.O; }
	}
	for (auto It = Connus.CreateIterator(); It; ++It)
	{
		FConnu& C = It->Value; if (C.Tour == Tour) { continue; } const uint8 Ge = It->Key >> 24; AActor* Q = C.Qui.Get();
		if (Ge == GVif) { if (AMobaUnit* U = Unite(It->Key & Num24)) { U->Suivi.bLa = false; U->bConnu = false; if (!U->bDead) { U->SetVisibleForPlayer(false); } } It.RemoveCurrent(); }
		else if (Ge == GFiche)
		{
			AMobaUnit* U = Cast<AMobaUnit>(Q); if (!U || U->IsHero() || U->IsStructure()) { continue; }
			if (!C.bAbsent) { C.bAbsent = true; C.Perdu = Now; } const bool bFini = U->bDead || U->Team == EMobaTeam::Blue || Now - C.Perdu > 20; if (bFini) { U->Destroy(); It.RemoveCurrent(); } else { U->SetVisibleForPlayer(false); }
		}
		else if (Ge == GProjectile || Ge == GAire || Ge == GZone) { if (Q) { Q->Destroy(); } It.RemoveCurrent(); }
	}
}

void FMobaReflet::Lis(AMobaGameMode* G, uint32 Id, FConnu& C, const FMobaEntite& E, double T, bool bMeme)
{
	const uint8 Ge = Id >> 24; const uint32 N = Id & Num24; UWorld* W = G->GetWorld(); FMobaPli A(*E.O);
	switch (Ge)
	{
	case GHeure: { float H = 0; A.R(H); if (A.Bon()) { G->MatchTime = H; } return; }
	case GJeu: if (!bMeme) { G->PlieJeu(A); } return;
	case GAutel: if (!bMeme && G->Altars.IsValidIndex(N)) { G->Altars[N]->Plie(A); } return;
	case GRelique: if (!bMeme && G->Relics.IsValidIndex(N)) { G->Relics[N]->Plie(A); } return;
	case GPoint: if (!bMeme && G->Points.IsValidIndex(N)) { G->Points[N]->Plie(A); } return;
	case GCampJ: if (!bMeme && G->Camps.IsValidIndex(N)) { G->Camps[N]->Plie(A); } return;
	case GSurvie: if (!bMeme && G->Survie) { G->Survie->PlieToile(A); } return;
	case GLieux: if (!bMeme && G->Survie) { G->Survie->PlieLieux(A); } return;
	case GCoffres: if (!bMeme && G->Survie) { G->Survie->PlieCoffres(A); } return;
	case GCombattant: if (!bMeme && G->Survie) { G->Survie->PlieCombattant(A, Moba::Place(N)); } return;
	case GSol: if (!bMeme && G->Survie) { G->Survie->PlieSol(A, G->PlayerHero); } return;
	case GMoiSurvie: if (!bMeme && G->Survie) { G->Survie->PlieMoi(A, G->PlayerHero); } return;
	case GNuee: if (!bMeme && G->Nuee()) { G->Nuee()->PlieEtat(A); } return;
	case GJoueurN: if (!bMeme && G->Nuee()) { G->Nuee()->PlieJoueur(A, Moba::Place(N)); } return;
	case GButin: if (!bMeme && G->Nuee()) { G->Nuee()->PlieButin(A, N); } return;
	case GTirs: if (!bMeme && G->Nuee() && N < AMobaNuee::NbTirs) { G->Nuee()->PlieTirs(A, N); } return;
	case GFoule: if (!bMeme && G->Nuee() && N < AMobaNuee::NbBlocs) { G->Nuee()->PlieFoule(A, N); } return;
	case GLice: if (!bMeme && G->Arene()) { G->Arene()->PlieEtat(A); } return;
	case GDuos: if (!bMeme && G->Arene()) { G->Arene()->PlieDuos(A); } return;
	case GLutteur: if (!bMeme && G->Arene()) { G->Arene()->PlieLutteur(A, Moba::Place(N)); } return;
	case GMonLutteur: if (!bMeme && G->Arene()) { G->Arene()->PlieMoi(A, G->PlayerHero); } return;
	case GMonDuel: if (!bMeme && G->Arene()) { G->Arene()->PlieDuel(A, G->PlayerHero); } return;
	case GAmis:
		if (!bMeme && G->Terres) { int32 Nb = 0; A.Nb(Nb); for (int32 i = 0; i < Nb && A.Bon(); ++i) { uint8 I = 0; int32 X = 0, Y = 0; float V = 0; A.V(I); A.Nb(X); A.Nb(Y); A.Q8(V, 1); const int32 P = Moba::Place(I); AMobaHero* H = A.Bon() && P > 0 && G->Heroes.IsValidIndex(P) ? G->Heroes[P].Get() : nullptr; if (H && !H->bAbsent && !H->Suivi.bLa) { H->SetActorLocation(FVector(X * 100.0, Y * 100.0, 100)); if (!H->bDead) { H->HP = FMath::Max(1.f, V * H->Stats.HP); } } } } return;
	case GMoi: case GMoiFiche: case GMoiStats: if (!bMeme && G->PlayerHero) { G->PlayerHero->PlieMoi(A, Ge - GMoi); } return;
	case GFiche:
	{
		AMobaUnit* U = Cast<AMobaUnit>(C.Qui.Get()); if (bMeme && U) { return; }
		uint8 K = 0, Ty = 0, Ma = 255, Pl = 0; int32 La = 0; EMobaTeam Te = EMobaTeam::Neutral; A.V(K); MobaMiroir::Camp(A, Te); A.V(Ty); A.V(Ma); A.V(Pl); A.Nb(La); if (!A.Bon() || K > (uint8)EMobaKind::Ward) { return; }
		if (G->Terres && (EMobaKind)K == EMobaKind::Hero)      // monde partage : on arrive, on s'en va, on change de champion
		{
			const int32 P = Moba::Place(Pl); AMobaHero* X = G->Heroes.IsValidIndex(P) ? G->Heroes[P].Get() : nullptr; if (!X || !Moba::Heroes().IsValidIndex(La)) { return; } if (Ma == 1) { if (P != 0) { X->Absente(); } return; }
			if (X->HeroIdx != La || X->bAbsent)
			{
				if (!G->CorpsPret(La)) { C.bEncore = true; return; } FMuet Mu; const FString Nom = X->Personne; X = G->Change(P, La); if (!X) { return; } U = nullptr; if (!Nom.IsEmpty()) { X->Personne = Nom; } if (P > 0) { X->SetVisibleForPlayer(false); }
				if (P == 0) { for (auto& Y : Connus) { if ((Y.Key >> 24) >= GMoi) { Y.Value.O.Reset(); } } }      // le sien arrive entier : tout se relit
			}
		}
		if (!U)
		{
			FMuet Mu; const EMobaKind Kd = (EMobaKind)K; const int32 Mai = Moba::Place(Ma); AMobaHero* M = Ma < 255 && G->Heroes.IsValidIndex(Mai) ? G->Heroes[Mai].Get() : nullptr; const FVector Loin(0, 0, 3000);
			if (Kd == EMobaKind::Hero) { const int32 P = Moba::Place(Pl); U = G->Heroes.IsValidIndex(P) ? G->Heroes[P].Get() : nullptr; }
			else if (Kd == EMobaKind::Minion) { if (Ty > (uint8)EMobaMinionType::Belier) { return; } AMobaMinion* X = W->SpawnActor<AMobaMinion>(Loin, FRotator::ZeroRotator); if (X) { X->Setup((EMobaMinionType)Ty, Te, La, 1, 0); if (Pl) { X->Promeut(); } U = X; } }
			else if (Kd == EMobaKind::Monster) { if (G->Terres && Ty >= AMobaSauvage::Type0 && Ty < 100) { const int32 Ge2 = Ty - AMobaSauvage::Type0; if (!AMobaSauvage::Existe(Ge2)) { return; } if (AMobaSauvage* X = W->SpawnActor<AMobaSauvage>(Loin, FRotator::ZeroRotator)) { X->Nait(Ge2, FVector::ZeroVector, FMath::Clamp(La, 1, 99), Pl != 0); G->Terres->Sauvages.Add(X); U = X; } } else { if (Ty > (uint8)EMobaMonsterType::Belier && !MobaMods::Monstre(Ty)) { return; } AMobaMonster* X = W->SpawnActor<AMobaMonster>(Loin, FRotator::ZeroRotator); if (X) { X->Setup((EMobaMonsterType)Ty, nullptr, FVector::ZeroVector, 1, Pl != 0); U = X; } } }
			else if (Kd == EMobaKind::Pet) { if (M && (Ty <= (uint8)EPet::Liane || MobaMods::Monstre(Ty))) { U = AMobaPet::Invoque(M, (EPet)Ty, M->GetActorLocation(), -1, Pl); } }
			else if (Kd == EMobaKind::Ward) { if (M && Ty < 3) { U = AMobaBalise::Plante(M, Ty, M->GetActorLocation()); } }
			else { static TWeakObjectPtr<AMobaGameMode> Ou; static TArray<TWeakObjectPtr<AMobaStructure>> L; if (Ou.Get() != G) { Ou = G; L.Reset(); for (AMobaStructure* S : Batis(G)) { L.Add(S); } } U = L.IsValidIndex(Pl) ? L[Pl].Get() : nullptr; }
			if (!U) { return; } U->NumR = N; U->bConnu = false; U->Suivi.bLa = false; if (!U->IsStructure()) { U->SetVisibleForPlayer(U->IsHero() && U->Team == EMobaTeam::Blue && (!G->Terres || U == G->PlayerHero)); } C.Qui = U;
		}
		if (AMobaMinion* X = Cast<AMobaMinion>(U)) { if (Pl && !X->bPromu) { FMuet Mu; X->Promeut(); } }
		U->PlieFiche(A); return;
	}
	case GVif:
	{
		AMobaUnit* U = Unite(N); if (!U) { return; } FVector P; float Y = 0; MobaMiroir::Pose(A, P, Y); if (!A.Bon()) { return; } const bool bVu = !U->Suivi.bLa; U->Suivi.Pose(P, Y, T); if (bVu) { U->SetActorLocationAndRotation(P, FRotator(0, Y, 0)); }
		if (!bMeme || bVu) { U->PlieVif(A); } if ((!G->Terres && !G->Epreuve) || U->Team == EMobaTeam::Blue) { U->SetVisibleForPlayer(true); } return;
	}
	case GProjectile: case GAire: case GZone:
	{
		FVector P; float Y = 0; MobaMiroir::Pose(A, P, Y); if (!A.Bon()) { return; } AActor* X = C.Qui.Get(); const bool bNeuf = !X; if (!X && Ge == GAire && C.O.IsValid()) { return; }      // deja tombee ici
		if (!X) { if (Ge == GProjectile) { X = W->SpawnActor<AMobaProjectile>(P, FRotator(0, Y, 0)); } else if (Ge == GAire) { X = W->SpawnActor<AMobaArea>(P, FRotator::ZeroRotator); } else { AMobaZone* Z = W->SpawnActor<AMobaZone>(P, FRotator(0, Y, 0)); if (Z) { G->Zones.Add(Z); } X = Z; } if (!X) { return; } C.Qui = X; }
		if (AMobaProjectile* Pr = Cast<AMobaProjectile>(X)) { Pr->Suivi.Pose(P, Y, T); if (!bMeme || bNeuf) { Pr->Plie(A); } }
		else if (AMobaZone* Z = Cast<AMobaZone>(X)) { Z->Suivi.Pose(P, Y, T); if (!bMeme || bNeuf) { Z->Plie(A); } }
		else if (AMobaArea* Ai = Cast<AMobaArea>(X)) { if (bNeuf) { Ai->Plie(A); } }
		return;
	}
	default: return;
	}
}
