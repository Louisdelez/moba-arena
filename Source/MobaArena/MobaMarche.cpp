#include "MobaMarche.h"
#include "MobaArena.h"
#include "MobaCartes.h"
#include "MobaUnit.h"
#include "Components/CapsuleComponent.h"
#include "Engine/World.h"
#include "GameFramework/Character.h"
#include "HAL/IConsoleManager.h"
#include "Navigation/PathFollowingComponent.h"
#include "ProfilingDebugging/CsvProfiler.h"

namespace { TAutoConsoleVariable<int32> CVarMarche(TEXT("moba.Marche"), 1, TEXT("0 marche du moteur, 1 marche legere sur sol lisse, 2 legere et refaite par le moteur, qui compte les ecarts (essais)")); }

/** Demi-largeurs essayees autour du centre d'une case, de la plus grande a la plus petite. */
static constexpr float Places[] = { 0, 0, 58, 66, 78, 100, 165 };

FMobaSol::FBloc* FMobaSol::Bloc(int32 x, int32 y)
{
	x >>= 5; y >>= 5; if (x < 0 || y < 0 || x >= Nx || y >= Ny) { return nullptr; } TUniquePtr<FBloc>& B = Blocs[y * Nx + x]; if (!B) { B = MakeUnique<FBloc>(); } return B.Get();
}
/** Hauteur ou se pose une boule de la largeur d'un corps ; contre un mur, ou elle ne tient pas, un simple trait. */
float FMobaSol::Sonde(const UPrimitiveComponent* Corps, double X, double Y, float Pieds) const
{
	constexpr float R = 30; const UWorld* W = Corps->GetWorld(); const FCollisionQueryParams Q(SCENE_QUERY_STAT(MobaSol), false, Corps->GetOwner()); const FCollisionResponseParams Rep(Corps->GetCollisionResponseToChannels()); const ECollisionChannel Canal = Corps->GetCollisionObjectType(); FHitResult H;
	if (W->SweepSingleByChannel(H, FVector(X, Y, Pieds + 60 + R), FVector(X, Y, Pieds - 90 + R), FQuat::Identity, Canal, FCollisionShape::MakeSphere(R), Q, Rep) && !H.bStartPenetrating) { return H.Location.Z - R; }
	return W->LineTraceSingleByChannel(H, FVector(X, Y, Pieds + 60), FVector(X, Y, Pieds - 90), Canal, Q, Rep) && !H.bStartPenetrating ? H.ImpactPoint.Z : Vide;
}
float FMobaSol::Sommet(const UPrimitiveComponent* Corps, int32 x, int32 y, float Pieds)
{
	FBloc* B = Bloc(x, y); if (!B) { return Vide; } float& Z = B->Z[(y & 31) * 32 + (x & 31)]; if (Z == Inconnu) { Z = Sonde(Corps, X0 + x * Cote, Y0 + y * Cote, Pieds); } return Z;
}
uint8 FMobaSol::Juge(const UPrimitiveComponent* Corps, int32 x, int32 y, float Pieds)
{
	++NbCases; const float A = Sommet(Corps, x, y, Pieds), B = Sommet(Corps, x + 1, y, Pieds), C = Sommet(Corps, x, y + 1, Pieds), D = Sommet(Corps, x + 1, y + 1, Pieds), Bas = FMath::Min(FMath::Min(A, B), FMath::Min(C, D)), Haut = FMath::Max(FMath::Max(A, B), FMath::Max(C, D));
	if (Bas <= Vide || FMath::Abs(Bas - Pieds) > 60) { ++Refus[0]; return 1; } if (Haut - Bas > 27) { ++Refus[1]; return 1; }
	const double X = X0 + (x + 0.5) * Cote, Y = Y0 + (y + 0.5) * Cote; const float M = Sonde(Corps, X, Y, Pieds); if (FMath::Abs(M - (A + B + C + D) * 0.25f) > 3.5f) { ++Refus[2]; return 1; }
	// Rien qui depasse du sol, d'aussi loin que possible
	const FCollisionQueryParams Q(SCENE_QUERY_STAT(MobaSol), false, Corps->GetOwner()); const FCollisionResponseParams Rep(Corps->GetCollisionResponseToChannels()); const float Pied = FMath::Max(Haut, M) + 12 + (Haut - Bas) * 0.6f;
	for (uint8 k = UE_ARRAY_COUNT(Places) - 1; k >= 2; --k) { const float L = Places[k], Ht = k == UE_ARRAY_COUNT(Places) - 1 ? 110.f : 80.f; if (!Corps->GetWorld()->OverlapBlockingTestByChannel(FVector(X, Y, Pied + Ht), FQuat::Identity, Corps->GetCollisionObjectType(), FCollisionShape::MakeBox(FVector(L, L, Ht)), Q, Rep)) { ++NbLisses; return k; } }
	++Refus[3]; return 1;
}
void FMobaSol::Oublie(const FVector& P, float Rayon)
{
	if (!Blocs.Num()) { return; } const int32 R = FMath::CeilToInt32((Rayon + 165) / Cote), x = FMath::FloorToInt32((P.X - X0) / Cote), y = FMath::FloorToInt32((P.Y - Y0) / Cote);
	for (int32 j = y - R; j <= y + R; ++j) { for (int32 i = x - R; i <= x + R; ++i) { const int32 Bx = i >> 5, By = j >> 5; if (i < 0 || j < 0 || Bx >= Nx || By >= Ny) { continue; } if (FBloc* B = Blocs[By * Nx + Bx].Get()) { const int32 n = (j & 31) * 32 + (i & 31); B->Etat[n] = 0; B->Z[n] = Inconnu; } } }
}
FString FMobaSol::Bilan() const { return FString::Printf(TEXT("SOL : %d cases, %d lisses (sans sol %d, pente %d, marche %d, mur %d) ; pas legers %lld, au moteur %lld, au repos %lld ; verifies %lld, murs traverses %lld, ecart de hauteur moyen %.2f, pire %.1f, a plus de 4 cm %lld"), NbCases, NbLisses, Refus[0], Refus[1], Refus[2], Refus[3], Fait[0], Fait[1], Fait[2], Vrais, Murs, Vrais ? Ecart / Vrais : 0., Pire, Loin); }
bool FMobaSol::Lit(const UPrimitiveComponent* Corps, const FVector& P, float Pieds, float Rayon, float Pas, float& Z, FVector* Pente)
{
	const UWorld* W = Corps ? Corps->GetWorld() : nullptr; if (!W) { return false; }
	if (Monde.Get() != W)
	{
		NbCases = NbLisses = 0; FMemory::Memzero(Fait); FMemory::Memzero(Refus);
		Monde = W; Blocs.Reset(); const FMobaCarte& C = Moba::Carte(); constexpr double B = Cote * 32; X0 = C.Min.X - B; Y0 = C.Min.Y - B; Nx = FMath::Clamp(FMath::CeilToInt32((C.Max.X - X0) / B) + 1, 1, 400); Ny = FMath::Clamp(FMath::CeilToInt32((C.Max.Y - Y0) / B) + 1, 1, 400); Blocs.SetNum(Nx * Ny);
	}
	const double a = (P.X - X0) / Cote, b = (P.Y - Y0) / Cote; if (a < 0 || b < 0) { return false; } const int32 x = (int32)a, y = (int32)b; FBloc* B = Bloc(x, y); if (!B) { return false; }
	uint8& E = B->Etat[(y & 31) * 32 + (x & 31)]; if (!E) { E = Juge(Corps, x, y, Pieds); } if (E < 2 || Cote / 2 + Rayon + Pas + 1 > Places[E]) { return false; }
	const float Z0 = Sommet(Corps, x, y, Pieds), Z1 = Sommet(Corps, x + 1, y, Pieds), Z2 = Sommet(Corps, x, y + 1, Pieds), Z3 = Sommet(Corps, x + 1, y + 1, Pieds), u = float(a - x), v = float(b - y), Hx = FMath::Lerp(Z0, Z1, u), Hy = FMath::Lerp(Z2, Z3, u);
	Z = FMath::Lerp(Hx, Hy, v); if (FMath::Abs(Z - Pieds) > 16.f) { return false; }      // en l'air, ou a un autre etage
	if (Pente) { *Pente = FVector(-FMath::Lerp(Z1 - Z0, Z3 - Z2, v) / Cote, -(Hy - Hx) / Cote, 1); }
	return true;
}
namespace { constexpr float Jeu = 2.15f; /** entre les pieds et le sol, comme le moteur */ }
bool UMobaMarche::Degage(float Pas) const
{
	const UCapsuleComponent* K = CharacterOwner ? CharacterOwner->GetCapsuleComponent() : nullptr; float Z = 0; if (!K || !CVarMarche.GetValueOnGameThread()) { return false; }
	const FVector P = K->GetComponentLocation(); return FMobaSol::Ici().Lit(K, P, P.Z - K->GetScaledCapsuleHalfHeight() - Jeu, K->GetScaledCapsuleRadius(), Pas, Z);
}
/** Le moteur refait le pas : y avait-il un mur, et a quelle hauteur aurait-il pose le corps ? */
void UMobaMarche::Verifie(const FVector& De)
{
	FMobaSol& S = FMobaSol::Ici(); ++S.Vrais; const UCapsuleComponent* K = CharacterOwner->GetCapsuleComponent(); const FVector A = UpdatedComponent->GetComponentLocation(); FHitResult H; FCollisionQueryParams Q(SCENE_QUERY_STAT(MobaSol), false, CharacterOwner); FCollisionResponseParams Rep; InitCollisionParams(Q, Rep);
	if (GetWorld()->SweepSingleByChannel(H, De, A, FQuat::Identity, K->GetCollisionObjectType(), K->GetCollisionShape(-1.f), Q, Rep) && H.ImpactNormal.Z < GetWalkableFloorZ()) { if (++S.Murs <= 12) { UE_LOG(LogMoba, Display, TEXT("SOL : mur %s en %s, normale %s"), H.GetActor() ? *H.GetActor()->GetName() : TEXT("?"), *A.ToCompactString(), *H.ImpactNormal.ToCompactString()); } }
	FFindFloorResult Fl; FindFloor(A, Fl, false); const float E = Fl.bBlockingHit ? FMath::Abs(Fl.GetDistanceToFloor() - 2.15f) : 99.f; S.Ecart += E; S.Pire = FMath::Max(S.Pire, E); if (E > 4) { if (++S.Loin <= 12) { UE_LOG(LogMoba, Display, TEXT("SOL : %s a %.1f du sol en %s"), *CharacterOwner->GetName(), Fl.GetDistanceToFloor(), *A.ToCompactString()); } }
}
UMobaMarche::UMobaMarche() { bTickBeforeOwner = false; }
void UMobaMarche::RegisterComponentTickFunctions(bool bRegister)
{
	Super::RegisterComponentTickFunctions(bRegister);
	if (AActor* O = GetOwner(); O && bRegister && PrimaryComponentTick.bCanEverTick && O->CanEverTick()) { PrimaryComponentTick.AddPrerequisite(O, O->PrimaryActorTick); }
}
/** Le suivi du chemin, juste avant le pas (son horloge a lui est arretee). */
void UMobaMarche::Chemin(float Dt)
{
	const AMobaAIController* A = CharacterOwner ? Cast<AMobaAIController>(CharacterOwner->GetController()) : nullptr; UPathFollowingComponent* P = A ? A->GetPathFollowingComponent() : nullptr;
	if (P && P->GetStatus() == EPathFollowingStatus::Moving) { P->TickComponent(Dt, LEVELTICK_All, nullptr); }
}
void UMobaMarche::TickComponent(float Dt, ELevelTick Type, FActorComponentTickFunction* F)
{
	Chemin(Dt); if (Leger(Dt)) { return; } ++FMobaSol::Ici().Fait[1]; Super::TickComponent(Dt, Type, F);
}
void UMobaMarche::TickCharacterPose(float Dt) { Super::TickCharacterPose(Dt); RootMotionParams.Clear(); }
bool UMobaMarche::Leger(float Dt)
{
	if (MovementMode != MOVE_Walking || !CharacterOwner || !UpdatedComponent || Dt < MIN_TICK_TIME || Dt > MaxSimulationTimeStep || bHasRequestedVelocity || !CharacterOwner->GetController() || !PendingLaunchVelocity.IsZero() || !CVarMarche.GetValueOnGameThread()) { return false; }
	CSV_SCOPED_TIMING_STAT_EXCLUSIVE(CharacterMovement);
	const FVector P = UpdatedComponent->GetComponentLocation(); const bool bPousse = P != LastUpdateLocation, bRepos = Velocity.IsZero() && CharacterOwner->GetPendingMovementInputVector().IsZero();
	if (bRepos && !bPousse) { ConsumeInputVector(); Acceleration = FVector::ZeroVector; ++FMobaSol::Ici().Fait[2]; return true; }      // a l'arret, rien ne change
	const float Pas = FMath::Max(MaxWalkSpeed, (float)Velocity.Size2D()) * Dt; const UCapsuleComponent* K = CharacterOwner->GetCapsuleComponent(); const float Demi = K->GetScaledCapsuleHalfHeight(), Rayon = K->GetScaledCapsuleRadius(); float Z = 0; FVector Pente; FMobaSol& Sol = FMobaSol::Ici();
	if (!Sol.Lit(K, P, P.Z - Demi - Jeu, Rayon, Pas, Z, &Pente)) { return false; }
	Acceleration = ScaleInputAcceleration(ConstrainInputAcceleration(ConsumeInputVector())); AnalogInputModifier = ComputeAnalogInputModifier(); Acceleration.Z = 0; Velocity.Z = 0;
	CalcVelocity(Dt, GroundFriction, false, GetMaxBrakingDeceleration()); const FVector D(Velocity.X * Dt, Velocity.Y * Dt, 0);
	FVector Q(P.X + D.X, P.Y + D.Y, 0); if (float Zq = 0; Sol.Lit(K, Q, Z, Rayon, 0, Zq)) { Z = Zq; } else { Z -= Pente.X * D.X + Pente.Y * D.Y; } Q.Z = Z + Demi + Jeu;
	FRotator R = UpdatedComponent->GetComponentRotation(); if (bOrientRotationToMovement && Acceleration.SizeSquared() > UE_KINDA_SMALL_NUMBER) { R = FRotator(0, FMath::FixedTurn(R.Yaw, Acceleration.Rotation().Yaw, RotationRate.Yaw * Dt), 0); }
	UpdatedComponent->MoveComponent(Q - P, R.Quaternion(), false, nullptr, MOVECOMP_SkipPhysicsMove, ETeleportType::None);      // aucun rayon ne vise les corps : inutile d'en prevenir la physique
	Pente.Normalize(); CurrentFloor.FloorDist = Jeu; CurrentFloor.HitResult.Normal = CurrentFloor.HitResult.ImpactNormal = Pente; bForceNextFloorCheck = true; bJustTeleported = false;
	LastUpdateLocation = UpdatedComponent->GetComponentLocation(); LastUpdateRotation = UpdatedComponent->GetComponentQuat(); LastUpdateVelocity = Velocity; UpdateComponentVelocity(); ++FMobaSol::Ici().Fait[0]; if (CVarMarche.GetValueOnGameThread() == 2) { Verifie(P); } return true;
}