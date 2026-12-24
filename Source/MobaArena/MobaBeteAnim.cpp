#include "MobaBeteAnim.h"
#include "MobaArena.h"
#include "Animation/AnimSequence.h"
#include "Animation/AnimationPoseData.h"
#include "Animation/AnimNodeBase.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/World.h"
#include "GameFramework/Actor.h"
#include "Misc/PackageName.h"

namespace
{
	struct FPas { const TCHAR* Nom; float Marche, Course; };
	const FPas GPas[] = {
#include "MobaBetes.inl"
	};
	const TCHAR* const GNoms[] = { TEXT("Repos"), TEXT("Marche"), TEXT("Course"), TEXT("Attaque"), TEXT("Attaque2"), TEXT("Bond"), TEXT("Appel"), TEXT("Mort"), TEXT("Mort2"), TEXT("Vol"), TEXT("Attaque3") };
	constexpr float GContact = 0.40f;
	const FPas* Trouve(const FString& Court) { for (const FPas& P : GPas) { if (Court == P.Nom) { return &P; } } return nullptr; }
}

// ============================================================ Calcul de la pose
void FMobaBeteProxy::PreUpdate(UAnimInstance* I, float Dt)
{
	FAnimInstanceProxy::PreUpdate(I, Dt);
	const UMobaBeteAnim* B = CastChecked<UMobaBeteAnim>(I);
	auto Lit = [B](EGeste G, float T, float P) { FCouche C; C.S = B->A(G) ? B->Clips[(int32)G].Get() : nullptr; C.T = T; C.Poids = P; return C; };
	Repos = Lit(EGeste::Repos, B->TRepos, 1); Marche = Lit(EGeste::Marche, B->Phase * B->Duree(EGeste::Marche), 1); Course = Lit(EGeste::Course, B->Phase * B->Duree(EGeste::Course), 1);
	Elan = B->Elan; Galop = B->Galop; OsVise = B->OsVise; Vise = B->Vise; OsTord = B->OsTord; Tord = B->Tord.Quaternion(); Roue = B->Roue; OsRoues.Reset(); OsRoues.Append(B->OsRoues);
	Gestes.Reset(); const double Now = B->GetWorld() ? B->GetWorld()->GetTimeSeconds() : 0;
	for (const UMobaBeteAnim::FJoue* J : { &B->Ancien, &B->Actuel })
	{
		if (J->G == EGeste::Nb) { continue; }
		const float U = Now - J->Debut, P = B->PoidsDe(*J, U);
		if (P > 0.001f) { Gestes.Add(Lit(J->G, B->TempsDe(*J, U), P)); }
	}
}

bool FMobaBeteProxy::Evaluate(FPoseContext& Sortie)
{
	Sortie.ResetToRefPose();
	bool bVide = true;
	auto Pose = [&Sortie, &bVide](const FCouche& C, float Poids)
	{
		if (!C.S || Poids <= 0.001f) { return; }
		const FAnimExtractContext Lecture((double)FMath::Clamp(C.T, 0.f, C.S->GetPlayLength()), false);
		if (bVide || Poids >= 0.999f) { FAnimationPoseData D(Sortie); C.S->GetAnimationPose(D, Lecture); bVide = false; return; }
		FPoseContext Autre(Sortie); FAnimationPoseData D(Autre); C.S->GetAnimationPose(D, Lecture);
		for (const FCompactPoseBoneIndex B : Sortie.Pose.ForEachBoneIndex()) { Sortie.Pose[B].BlendWith(Autre.Pose[B], Poids); }
	};
	// Marche et course partagent la meme phase : le passage de l'une a l'autre garde le rythme des pattes.
	Pose(Repos, 1);
	if (Elan > 0.001f)
	{
		const float C = Course.S ? Galop : 0, M = Marche.S ? 1 - C : 0;
		if (M > 0.001f && C > 0.001f) { Pose(Marche, Elan * M / FMath::Max(0.001f, 1 - Elan * C)); Pose(Course, Elan * C); }
		else { Pose(C > M ? Course : Marche, Elan); }
	}
	for (const FCouche& G : Gestes) { Pose(G, G.Poids); }
	auto Ajoute = [&Sortie](FName Os, const FQuat& Q)
	{
		const FBoneContainer& BC = Sortie.Pose.GetBoneContainer(); const int32 I = BC.GetPoseBoneIndexForBoneName(Os);
		if (I != INDEX_NONE) { const FCompactPoseBoneIndex K = BC.MakeCompactPoseIndex(FMeshPoseBoneIndex(I)); if (K.IsValid()) { FTransform& T = Sortie.Pose[K]; T.SetRotation(Q * T.GetRotation()); } }
	};
	if (!OsVise.IsNone() && FMath::Abs(Vise) > 0.1f) { Ajoute(OsVise, FQuat(FVector::UpVector, FMath::DegreesToRadians(Vise))); }
	if (!OsTord.IsNone() && !Tord.IsIdentity(1e-3f)) { Ajoute(OsTord, Tord); }
	for (const FName& R : OsRoues) { Ajoute(R, FQuat(FVector::RightVector, Roue)); }
	Sortie.Pose.NormalizeRotations();
	return true;
}

// ============================================================ Creature
/** Posture assise d'un cavalier ; nul tant qu'elle n'est pas dans le jeu. */
UAnimSequence* UMobaBeteAnim::Cavalier()
{
	static const bool bLa = FPackageName::DoesPackageExist(TEXT("/Game/Moba/Betes/AN_Cavalier")); return bLa ? LoadObject<UAnimSequence>(nullptr, TEXT("/Game/Moba/Betes/AN_Cavalier.AN_Cavalier"), nullptr, LOAD_NoWarn | LOAD_Quiet) : nullptr;
}
USkeletalMesh* UMobaBeteAnim::Corps(const FString& NomModele, FString& Court)
{
	Court = NomModele.StartsWith(TEXT("SM_")) ? NomModele.RightChop(3) : NomModele;
	if (!Trouve(Court)) { return nullptr; }
	return LoadObject<USkeletalMesh>(nullptr, *FString::Printf(TEXT("/Game/Moba/Betes/SK_%s.SK_%s"), *Court, *Court), nullptr, LOAD_NoWarn | LOAD_Quiet);
}

void UMobaBeteAnim::Prepare(const FString& Nom)
{
	Clips.SetNum((int32)EGeste::Nb); if (const FPas* P = Trouve(Nom)) { VMarche = P->Marche; VCourse = P->Course; }
	// Une table par espece, mouvements absents compris : une creature qui parait ne cherche plus rien sur le disque
	struct FEspece { TWeakObjectPtr<UAnimSequence> C[(int32)EGeste::Nb]; bool bRien[(int32)EGeste::Nb] = {}; }; static TMap<FString, FEspece> Vues; FEspece& E = Vues.FindOrAdd(Nom);
	for (int32 i = 0; i < (int32)EGeste::Nb; ++i)
	{
		Clips[i] = E.C[i].Get(); if (Clips[i] || E.bRien[i]) { continue; }
		const FString Pq = FString::Printf(TEXT("/Game/Moba/Betes/AN_%s_%s"), *Nom, GNoms[i]); if (FindPackage(nullptr, *Pq) || FPackageName::DoesPackageExist(Pq)) { Clips[i] = LoadObject<UAnimSequence>(nullptr, *FString::Printf(TEXT("%s.AN_%s_%s"), *Pq, *Nom, GNoms[i]), nullptr, LOAD_NoWarn | LOAD_Quiet); }
		E.C[i] = Clips[i]; E.bRien[i] = !Clips[i];
	}
	if (!A(EGeste::Repos)) { UE_LOG(LogMoba, Warning, TEXT("Creature %s : aucun mouvement trouve"), *Nom); }
	TRepos = FMath::FRand() * Duree(EGeste::Repos); Phase = FMath::FRand(); Tour = FMath::Rand() % 2;
}

float UMobaBeteAnim::Duree(EGeste G) const { return A(G) ? Clips[(int32)G]->GetPlayLength() : 0.f; }
bool UMobaBeteAnim::EnGeste(EGeste G) const { return Actuel.G == G && GetWorld() && GetWorld()->GetTimeSeconds() - Actuel.Debut < Actuel.Duree; }

void UMobaBeteAnim::Geste(EGeste G, float D, float Contact, float Entree)
{
	if (!A(G) || Actuel.G == EGeste::Mort || Actuel.G == EGeste::Mort2 || !GetWorld()) { return; }
	Ancien = Actuel; Actuel.G = G; Actuel.Debut = GetWorld()->GetTimeSeconds(); Actuel.Duree = D > 0 ? D : Duree(G); Actuel.Contact = Contact; Actuel.Entree = Entree;
}
void UMobaBeteAnim::Coup(float D, float Contact, int32 Laquelle)
{
	const bool b2 = A(EGeste::Attaque2) && (Laquelle < 0 ? (++Tour % 2) == 0 : Laquelle == 1);
	Geste(b2 ? EGeste::Attaque2 : EGeste::Attaque, FMath::Max(D, Contact + 0.22f), Contact);
}

/** Le coup porte a l'instant voulu : l'elan est accelere ou ralenti, puis le retour prend le temps qui reste. */
float UMobaBeteAnim::TempsDe(const FJoue& J, float U) const
{
	const float L = Duree(J.G);
	if (J.Contact > 0.01f) { return U < J.Contact ? U / J.Contact * GContact * L : L * (GContact + (1 - GContact) * FMath::Min(1.f, (U - J.Contact) / FMath::Max(0.05f, J.Duree - J.Contact))); }
	return FMath::Min(1.f, U / FMath::Max(0.05f, J.Duree)) * L;
}
float UMobaBeteAnim::PoidsDe(const FJoue& J, float U) const
{
	const float E = J.Entree <= 0 ? 1.f : FMath::Clamp(U / J.Entree, 0.f, 1.f);
	return J.G == EGeste::Mort || J.G == EGeste::Mort2 ? E : E * FMath::Clamp((J.Duree - U) / 0.14f, 0.f, 1.f);
}

void UMobaBeteAnim::NativeUpdateAnimation(float Dt)
{
	Super::NativeUpdateAnimation(Dt);
	const USkeletalMeshComponent* K = GetSkelMeshComponent(); const AActor* Q = K ? K->GetOwner() : nullptr; if (!Q || Dt <= 0) { return; }
	const FVector P = Q->GetActorLocation(); float V = bVu ? (float)FVector::Dist2D(P, Avant) / Dt : 0.f; Avant = P; bVu = true;
	if (Force >= 0) { V = Force; } if (V > 1500) { V = Allure; }                                      // une teleportation n'est pas une course
	Allure = FMath::FInterpTo(Allure, V, Dt, 16.f);
	const float Ech = FMath::Max(0.1f, (float)K->GetComponentScale().X), S = Allure / Ech;
	TRepos = FMath::Fmod(TRepos + Dt, FMath::Max(0.1f, Duree(EGeste::Repos)));
	const float Seuil = FMath::Max(12.f, VMarche * 0.35f);
	Elan = FMath::FInterpTo(Elan, FMath::SmoothStep(8.f, Seuil + 12.f, S), Dt, 14.f);
	Galop = FMath::FInterpTo(Galop, VCourse > 0 ? FMath::SmoothStep(VMarche * 1.35f, FMath::Max(VMarche * 1.5f, VCourse * 0.72f), S) : 0.f, Dt, 9.f);
	// Longueur d'un cycle au sol : la cadence suit exactement la vitesse, dans la limite de ce qu'un animal peut faire.
	const float Pas = FMath::Lerp(VMarche * Duree(EGeste::Marche), VCourse * Duree(EGeste::Course), Galop), Cycle = FMath::Lerp(Duree(EGeste::Marche), Duree(EGeste::Course), Galop);
	if (Pas > 1 && Cycle > 0.01f) { Phase = FMath::Frac(Phase + FMath::Clamp(S / Pas, 0.45f / Cycle, 2.0f / Cycle) * Dt); }
}
