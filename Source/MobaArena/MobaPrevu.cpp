#include "MobaPrevu.h"
#include "MobaArena.h"
#include "MobaGameMode.h"
#include "MobaHero.h"
#include "MobaMiroir.h"
#include "MobaMonde.h"
#include "Components/CapsuleComponent.h"
#include "Engine/World.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "HAL/IConsoleManager.h"

namespace { TAutoConsoleVariable<int32> CVarPrevu(TEXT("moba.Prevu"), 1, TEXT("En ligne : 0 le champion attend la reponse du serveur, 1 il obeit tout de suite, 2 en plus chaque ecart de plus de 4 cm s'ecrit dans le journal (essais)")); }

FMobaPasDit FMobaPrevu::Dit; int32 FMobaPrevu::Dits = 0; float FMobaPrevu::Avance = 0; int32 FMobaPrevu::Mesures = 0, FMobaPrevu::Recales = 0; double FMobaPrevu::Somme = 0; float FMobaPrevu::Pire = 0;
void FMobaPrevu::Vide() { Dit = FMobaPasDit(); Dits = 0; Avance = 0; FMobaOrdre::No = 0; }

void FMobaPasDit::Plie(FMobaPli& A)
{
	A.V(N); A.V(Age); int32 X = FMath::RoundToInt32(P.X * 16), Y = FMath::RoundToInt32(P.Y * 16); float Z = P.Z; A.V(X); A.V(Y); A.Q16(Z, 0.5f); uint16 C = (uint16)(FMath::RoundToInt(FRotator::ClampAxis(Cap) * 65536.f / 360.f) & 0xFFFF); A.V(C);
	A.Q16(Vit, 0.05f); A.Q16(Bloque, 0.002f); A.Q16(Recharge, 0.001f); A.Q16(Elan, 0.0005f); A.V(Etat); A.V(Ordre); int32 Ox = FMath::RoundToInt32(Ou.X * 4), Oy = FMath::RoundToInt32(Ou.Y * 4); A.V(Ox); A.V(Oy); A.Var(Cible); A.Q16(Po, 0.1f);
	if (A.bLit) { P = FVector(X / 16.0, Y / 16.0, Z); Cap = C * 360.f / 65536.f; Ou = FVector(Ox * 0.25, Oy * 0.25, Z); }
}

void FMobaPrevu::Note(uint16 N, double Age, const FVector2D& P)
{
	if (!Suite.Num()) { Suite.SetNum(Nb); } if (Num) { const FTrace& D = Suite[(Fin + Nb - 1) % Nb]; if (D.N == N && Age - D.Age < 0.0035 && Age >= D.Age) { return; } }      // au-dela de 280 images par seconde, une sur deux suffit
	Suite[Fin] = { N, Age, Horloge, P }; Fin = (Fin + 1) % Nb; Num = FMath::Min(Num + 1, Nb);
}
bool FMobaPrevu::Cherche(uint16 N, double Age, FVector2D& P, double& H) const
{
	const FTrace* Apres = nullptr;
	for (int32 i = 1; i <= Num; ++i)
	{
		const FTrace& D = Suite[(Fin + Nb - i) % Nb]; if (D.N != N) { if (Apres) { return false; } continue; }
		if (D.Age > Age) { Apres = &D; continue; }
		if (!Apres) { if (i == 1 || Age - D.Age > 0.02) { return false; } P = D.P; H = D.H; return true; }      // l'ordre suivant est deja parti d'ici : a un rien pres, c'est la meme place
		const double K = Apres->Age > D.Age ? (Age - D.Age) / (Apres->Age - D.Age) : 0; P = FMath::Lerp(D.P, Apres->P, K); H = FMath::Lerp(D.H, Apres->H, K); return true;
	}
	return false;
}

/** Chez le serveur. */
void AMobaHero::PliePas(FMobaPli& A)
{
	FMobaPasDit D; const AMobaGameMode* G = GM(); D.N = OrdreN; D.Age = (uint32)(uint64)(OrdreAge * 4000); D.P = GetActorLocation(); D.Cap = GetActorRotation().Yaw; D.Vit = MoveSpeed();
	D.Bloque = FMath::Max3(FMath::Max3(StunT, RootT, StaseT), FMath::Max3(CCt[ECC::Air], CCt[ECC::Endormi], CCt[ECC::Supprime]), PendingSlot >= 0 ? CastLockT : 0.f); D.Recharge = AttackCD; D.Elan = WindupT;
	D.Etat = G && G->IsPlaying() && !bDead && !bAbsent && !bDashing && Vol == 0 && !Force() ? 1 : 0; D.Ordre = (uint8)Order; D.Ou = OrderLoc;
	const AMobaUnit* T = Order == EMobaOrder::Attack ? OrderTarget.Get() : EngagedTarget.Get(); if (T) { D.Cible = T->NumR; D.Po = Portee(T); } D.Plie(A);
}

/** Meme ordre des deux cotes : si le serveur a change d'avis (cible perdue, chemin vers un coffre, ordre refuse), on le suit. */
void AMobaHero::Accorde(const FMobaPasDit& D)
{
	const double Loin = FVector::Dist2D(GetActorLocation(), D.Ou), Autre = FVector::Dist2D(OrderLoc, D.Ou);
	auto Qui = [&]() { return GM()->ParNum(D.Cible); };
	switch ((EMobaOrder)D.Ordre)
	{
	case EMobaOrder::Idle: if (Order != EMobaOrder::Idle) { Order = EMobaOrder::Idle; OrderTarget = nullptr; EngagedTarget = nullptr; HaltMove(); } break;
	case EMobaOrder::Move: if (Loin > 60 && (Order != EMobaOrder::Move || Autre > 30)) { if (Order != EMobaOrder::Move) { LastMoveDest = FVector(1e9f); } Order = EMobaOrder::Move; OrderLoc = D.Ou; OrderTarget = nullptr; EngagedTarget = nullptr; } break;
	case EMobaOrder::AttackMove:
		if (Loin > 80 && (Order != EMobaOrder::AttackMove || Autre > 30)) { Order = EMobaOrder::AttackMove; OrderLoc = D.Ou; OrderTarget = nullptr; LastMoveDest = FVector(1e9f); }
		if (D.Cible && (!EngagedTarget.IsValid() || EngagedTarget->NumR != D.Cible)) { if (AMobaUnit* U = Qui()) { EngagedTarget = U; } } break;
	case EMobaOrder::Attack: if (D.Cible && (Order != EMobaOrder::Attack || !OrderTarget.IsValid() || OrderTarget->NumR != D.Cible)) { if (AMobaUnit* U = Qui()) { Order = EMobaOrder::Attack; OrderTarget = U; EngagedTarget = U; } } break;
	default: break;
	}
}

/** Le sort est parti ; en attendant la reponse, le champion s'arrete et se tourne comme il le fera chez le serveur. */
void AMobaHero::Annonce(int32 S, const FVector& Where, AMobaUnit* Vise)
{
	if (!Prevu.IsValid() || !Prevu->bActif || PhaseT[S] > 0) { return; } const FMobaAbility& X = Sort(S);
	if (X.Type == EMobaCast::Ally && !Vise) { Vise = CibleSort(S, Where, nullptr); if (!Vise) { Vise = this; } }
	if ((X.Type == EMobaCast::Unit || X.Type == EMobaCast::Ally) && Vise && Vise != this && EdgeDist(Vise) > X.Range) { Order = EMobaOrder::Move; OrderLoc = Vise->Ground(); OrderTarget = nullptr; EngagedTarget = nullptr; AnnuleElan(); LastMoveDest = FVector(1e9f); return; }
	AnnuleElan(); if (X.Type != EMobaCast::Buff && X.Type != EMobaCast::Heal) { FaceTo(Vise ? Vise->GetActorLocation() : Where, 0); }
	if (X.Type == EMobaCast::Buff || X.Type == EMobaCast::Dash || X.Type == EMobaCast::Blink || X.bBascule) { return; }
	HaltMove(); Prevu->LanceH = Prevu->Horloge; Prevu->FinLance = Prevu->Horloge + (X.Canal > 0 ? X.Canal : 0.2f) + 0.012f;
}

/** Aller vers sa cible et s'arreter a portee, comme Engage, sans donner le coup : il vient du serveur. La cible se montre en retard, on vise donc la ou elle est a l'heure de son champion. */
void AMobaHero::Approche(AMobaUnit* T, float Dt)
{
	FVector La = T->GetActorLocation(); if (T->Suivi.bLa && !T->IsStructure()) { La += FVector(T->Suivi.V.X, T->Suivi.V.Y, 0).GetClampedToMaxSize(900) * FMobaPrevu::Avance; }
	const FMobaPasDit& Di = FMobaPrevu::Dit; const float Po = Prevu->bMeme && Di.Cible == T->NumR && Di.Po > 0 ? Di.Po : Portee(T); const double D = FVector::Dist2D(GetActorLocation(), La) - UnitRadius - T->Radius();
	if (D <= Po + (IsMovingNow() ? 0 : 8))
	{
		HaltMove(); FaceTo(La, Dt, 14.f); if (AttackCD <= 0 && PeutFrapper()) { const float Pe = 1.f / AttackSpeed(); AttackCD += Pe; WindupT = FMath::Min(0.32f, Pe * 0.3f); WindupTarget = T; Prevu->CoupH = Prevu->Horloge; } return;
	}
	const FVector Dir = (GetActorLocation() - La).GetSafeNormal2D().RotateAngleAxis(T->IsStructure() ? AnglePlace() * 0.5f : AnglePlace(), FVector::UpVector); La.Z = T->FeetZ(); RequestMove(La + Dir * (T->Radius() + UnitRadius + FMath::Max(8.f, Po * 0.85f - 5.f)), 10);
}
void AMobaHero::Obeit(float Dt)
{
	if (WindupT > 0) { AMobaUnit* T = WindupTarget.Get(); if (!T || T->bDead) { AnnuleElan(); } else { FaceTo(T->GetActorLocation(), Dt, 18.f); WindupT = FMath::Max(0.f, WindupT - Dt); return; } }
	switch (Order)
	{
	case EMobaOrder::Move: if (FVector::Dist2D(GetActorLocation(), OrderLoc) < 40) { Order = EMobaOrder::Idle; HaltMove(); } else { RequestMove(OrderLoc, 15); } break;
	case EMobaOrder::AttackMove:
	{
		AMobaUnit* T = EngagedTarget.Get(); if (!T || !T->CanBeTargetedBy(this) || EdgeDist(T) > Stats.Range + 350) { T = GM()->NearestEnemy(this, FMath::Max(Stats.Range + 150.f, 500.f)); EngagedTarget = T; }
		if (T) { Approche(T, Dt); } else if (FVector::Dist2D(GetActorLocation(), OrderLoc) < 60) { Order = EMobaOrder::Idle; HaltMove(); } else { RequestMove(OrderLoc, 20); } break;
	}
	case EMobaOrder::Attack: if (AMobaUnit* T = OrderTarget.Get(); T && !T->bDead && T->CanBeTargetedBy(this)) { EngagedTarget = T; Approche(T, Dt); } break;      // cible perdue de vue : le serveur dira ou aller
	default: if (Prevu->bMeme && Prevu->Horloge > Prevu->FinLance && !IsMovingNow()) { const float Y = FMobaPrevu::Dit.Cap; if (FMath::Abs(FRotator::NormalizeAxis(Y - GetActorRotation().Yaw)) > 0.6f) { SetActorRotation(FMath::RInterpTo(GetActorRotation(), FRotator(0, Y, 0), Dt, 14.f)); } } break;
	}
}

/** Une nouvelle du serveur face a ce qu'on a montre au meme moment du meme ordre. */
void AMobaHero::Compare(const FMobaPasDit& D)
{
	FMobaPrevu& V = *Prevu; const double Age = D.Age / 4000.0; FVector2D P0; double H0 = 0; V.bMeme = D.N == OrdreN; if (!V.Cherche(D.N, Age, P0, H0)) { return; }
	V.Reste = FVector2D(D.P) - P0 - V.Corrige; const double E = V.Reste.Size(); if (E <= 260) { ++FMobaPrevu::Mesures; FMobaPrevu::Somme += E; FMobaPrevu::Pire = FMath::Max(FMobaPrevu::Pire, (float)E); } const float De = (float)(V.Horloge - H0);
	if (CVarPrevu.GetValueOnGameThread() == 2 && E > 4) { UE_LOG(LogMoba, Display, TEXT("PREVU ecart %.1f : ordre %d du serveur (%d) a %.1f ms, ici %d (%d) a %.1f ms ; serveur %.1f %.1f, ici %.1f %.1f, corrige %.1f %.1f, but %.0f %.0f et %.0f %.0f"), E, D.N, D.Ordre, Age * 1000, OrdreN, (int32)Order, OrdreAge * 1000, D.P.X, D.P.Y, P0.X, P0.Y, V.Corrige.X, V.Corrige.Y, D.Ou.X, D.Ou.Y, OrderLoc.X, OrderLoc.Y); const AMobaUnit* Ci = EngagedTarget.Get(); UE_LOG(LogMoba, Display, TEXT("PREVU cible : serveur %u, ici %u %s, a %.0f, portee %.0f, elan %.2f, recharge %.2f, bloque %.2f"), D.Cible, Ci ? Ci->NumR : 0, Ci ? *Ci->DisplayName : TEXT("-"), Ci ? EdgeDist(Ci) : 0.f, Ci ? Portee(Ci) : 0.f, D.Elan, D.Recharge, D.Bloque); }
	const float Av = (float)FMath::Clamp((D.T - FMobaSuivi::Quand) / 1000 + De, 0.0, 1.0); FMobaPrevu::Avance = FMobaPrevu::Avance <= 0 ? Av : FMath::Lerp(FMobaPrevu::Avance, Av, 0.1f);
	if (E > 260 || FMath::Abs(D.P.Z - GetActorLocation().Z) > 220) { ++FMobaPrevu::Recales; if (CVarPrevu.GetValueOnGameThread() == 2 || Moba::Essai()) { UE_LOG(LogMoba, Display, TEXT("PREVU remis en place : %.0f cm, hauteur %.0f contre %.0f, ordre %d a %.0f ms (ici %d a %.0f), serveur ordre %d en %.0f %.0f, ici ordre %d en %.0f %.0f, corrige %.0f, trace %.0f %.0f il y a %.0f ms"), E, D.P.Z, GetActorLocation().Z, D.N, Age * 1000, OrdreN, OrdreAge * 1000, D.Ordre, D.P.X, D.P.Y, (int32)Order, GetActorLocation().X, GetActorLocation().Y, V.Corrige.Size(), P0.X, P0.Y, De * 1000); } V.Num = 0; V.Corrige = V.Reste = FVector2D::ZeroVector; HaltMove(); SetActorLocation(D.P + FVector(0, 0, 2)); }      // transporte ailleurs
	V.FinBloque = D.Bloque > 0 ? H0 + D.Bloque : 0; if (H0 > V.LanceH) { V.FinLance = 0; } if (!V.bMeme) { return; }
	if (H0 > V.CoupH) { AttackCD = FMath::Max(0.f, D.Recharge - De); WindupT = FMath::Max(0.f, D.Elan - De); if (WindupT > 0) { WindupTarget = Order == EMobaOrder::Attack ? OrderTarget : EngagedTarget; } }
	Accorde(D);
}

bool AMobaHero::Prevoit(float Dt)
{
	AMobaGameMode* G = GM(); if (!G || G->PlayerHero != this || bDisplay) { return false; } if (!Prevu.IsValid()) { Prevu = MakeShared<FMobaPrevu>(); }
	FMobaPrevu& V = *Prevu; const FMobaPasDit& D = FMobaPrevu::Dit; UCharacterMovementComponent* M = GetCharacterMovement(); const bool bMonde = Moba::Monde() != nullptr;
	if (V.bActif) { V.Note(OrdreN, OrdreAge, FVector2D(GetActorLocation()) - V.Corrige); }      // fin de l'image precedente
	if (V.NoVu != FMobaOrdre::No) { V.NoVu = OrdreN = FMobaOrdre::No; OrdreAge = 0; }
	const bool bNeuf = V.Vus != FMobaPrevu::Dits; V.Vus = FMobaPrevu::Dits;
	if (bNeuf || D.N != OrdreN) { const AMobaUnit* Ci = D.N == OrdreN && D.Cible && D.Ordre >= (uint8)EMobaOrder::AttackMove ? G->ParNum(D.Cible) : nullptr; V.bSuivre = D.N == OrdreN && D.Cible && D.Ordre >= (uint8)EMobaOrder::AttackMove && (!Ci || !Ci->CanBeTargetedBy(this)); }
	if (!CVarPrevu.GetValueOnGameThread() || !FMobaPrevu::Dits || !(D.Etat & 1) || !Suivi.bLa || !G->IsPlaying() || bDead || bDashing || Vol > 0 || Force() || V.bSuivre || !M || !GetController())
	{
		if (V.bActif) { V.bActif = false; HaltMove(); WindupT = AttackCD = 0; if (!bMonde) { M->SetComponentTickEnabled(false); } float Y = 0; V.Decale = FVector2D(GetActorLocation() - Suivi.Ici(Y)); if (V.Decale.SizeSquared() > 300.0 * 300.0) { V.Decale = FVector2D::ZeroVector; } }
		FMobaPrevu::Avance = 0; V.Horloge += Dt; OrdreAge += Dt; return false;
	}
	if (!V.bActif)
	{
		V.bActif = true; V.bAttend = false; V.Num = 0; V.Corrige = V.Reste = V.Decale = FVector2D::ZeroVector; V.FinBloque = V.FinLance = 0; V.CoupH = V.LanceH = -1; LastMoveDest = FVector(1e9f); Route.Reset(); RouteI = 0;
		if (!bMonde) { GetCapsuleComponent()->SetCollisionEnabled(ECollisionEnabled::QueryOnly); if (M->MovementMode != MOVE_Walking) { M->SetMovementMode(MOVE_Walking); } M->SetComponentTickEnabled(true); }
	}
	if (V.bAttend) { V.bAttend = false; Compare(V.Attente); }
	if (bNeuf)
	{
		const double Age = D.Age / 4000.0; if (D.N != OrdreN && (!FMobaOrdre::No || OrdreAge > 1.5)) { OrdreN = D.N; OrdreAge = Age + FMobaPrevu::Avance; V.Num = 0; }      // on arrive, ou l'ordre s'est perdu en route : on repart de ce que le serveur sait
		if (D.N == OrdreN && Age > OrdreAge) { V.Attente = D; V.bAttend = true; OrdreAge = FMath::Max(OrdreAge, Age - Dt); }      // le serveur en est au milieu du pas qui vient ; s'il est encore plus loin, notre horloge le rejoint
		else { Compare(D); }
	}
	V.Horloge += Dt; OrdreAge += Dt; AttackCD = AttackCD > 0 ? AttackCD - Dt : 0.f; VitR = D.Vit > 0 ? D.Vit : VitR; M->MaxWalkSpeed = MoveSpeed();
	if (const double L = V.Reste.Size(); L > 0.3)      // rattrapage : d'autant plus vif que l'ecart est grand
	{
		const FVector2D Pas = V.Reste * (1 - FMath::Exp(-Dt / (L > 80 ? 0.07f : (L > 15 ? 0.11f : 0.2f)))); V.Reste -= Pas; V.Corrige += Pas; SetActorLocation(GetActorLocation() + FVector(Pas, 0));
	}
	if (bTenu || V.Horloge < FMath::Max(V.FinBloque, V.FinLance)) { HaltMove(); } else { Obeit(Dt); }
	if (bMonde) { Chemine(Dt); }
	return true;
}
void AMobaHero::TickPantin(float Dt)
{
	const bool bIci = Prevoit(Dt);
	if (!bIci)
	{
		Super::TickPantin(Dt);
		if (Prevu.IsValid() && Suivi.bLa && Prevu->Decale.SizeSquared() > 0.25) { Prevu->Decale *= FMath::Exp(-Dt / 0.07f); AddActorWorldOffset(FVector(Prevu->Decale, 0)); }
	}
	Sauts(bIci ? TEXT("prevu") : TEXT("suivi"), Dt);
}
/** Essais (-MobaSauts) : tout bond d'un champion que sa vitesse n'explique pas s'ecrit dans le journal. */
void AMobaHero::Sauts(const TCHAR* Quoi, float Dt)
{
	static const bool bOui = FParse::Param(FCommandLine::Get(), TEXT("MobaSauts")); if (!bOui || Dt <= 0) { return; }
	struct FAv { FVector P = FVector::ZeroVector; float Dt = 0; bool bLibre = false; }; static TMap<TWeakObjectPtr<AMobaHero>, FAv> Av; FAv& X = Av.FindOrAdd(this); const FVector P = GetActorLocation(); const double D = FVector::Dist2D(P, X.P); const bool bLibre = !bDead && !bDashing && Vol == 0;
	if (X.bLibre && bLibre && D > 14 + MoveSpeed() * FMath::Max(Dt, X.Dt) * 1.8f && (!Moba::Miroir() || (GM() && GM()->PlayerHero == this)))
	{
		const FMobaPasDit& Di = FMobaPrevu::Dit; UE_LOG(LogMoba, Display, TEXT("SAUT %s : %s%s de %.0f cm en %.1f ms, de %.0f %.0f %.0f a %.0f %.0f %.0f, ordre %d, elan %.2f, bloque %d%d%d ; nouvelle %d (ici %d) etat %d, serveur en %.0f %.0f %.0f, avance %.0f ms, reste %.0f, corrige %.0f, decale %.0f"), Quoi, bPlayer ? TEXT("* ") : TEXT(""), *DisplayName, D, Dt * 1000, X.P.X, X.P.Y, X.P.Z, P.X, P.Y, P.Z, (int32)Order, WindupT, StunT > 0, RootT > 0, Force(), Di.N, OrdreN, Di.Etat, Di.P.X, Di.P.Y, Di.P.Z, FMobaPrevu::Avance * 1000, Prevu.IsValid() ? Prevu->Reste.Size() : 0., Prevu.IsValid() ? Prevu->Corrige.Size() : 0., Prevu.IsValid() ? Prevu->Decale.Size() : 0.);
	}
	X.P = P; X.Dt = Dt; X.bLibre = bLibre;
}
