#include "MobaHeroAnim.h"
#include "Animation/AnimNodeBase.h"
#include "Animation/AnimationPoseData.h"
#include "GameFramework/Pawn.h"

const FName UMobaHeroAnim::Haut(TEXT("Haut"));

FName UMobaHeroAnim::Emplacement(const UAnimInstance* I) { return I && I->IsA<UMobaHeroAnim>() ? Haut : FName(TEXT("DefaultSlot")); }

void UMobaHeroAnim::NativeUpdateAnimation(float Dt)
{
	Super::NativeUpdateAnimation(Dt);
	const AActor* Q = GetOwningActor(); const float V = Q ? (float)Q->GetVelocity().Size2D() : 0.f;
	Elan = FMath::FInterpTo(Elan, FMath::SmoothStep(20.f, 130.f, V), Dt, 14.f);
}

void FMobaHeroProxy::PreUpdate(UAnimInstance* I, float Dt)
{
	FAnimInstanceProxy::PreUpdate(I, Dt);
	Elan = CastChecked<UMobaHeroAnim>(I)->Elan;
}

bool FMobaHeroProxy::Evaluate(FPoseContext& Sortie)
{
	EvaluateAnimationNode(Sortie);
	float Poids = 0, Source = 1, Total = 0; GetSlotWeight(UMobaHeroAnim::Haut, Poids, Source, Total); if (Poids <= 0.001f) { return true; }

	FPoseContext Geste(Sortie); Geste.ResetToRefPose();
	{ const FAnimationPoseData S(Sortie); FAnimationPoseData D(Geste); SlotEvaluatePose(UMobaHeroAnim::Haut, S, Source, D, Poids, Total); }

	// A l'arret, le geste prend tout le corps. En course, bassin et jambes gardent la foulee, le torse garde l'orientation du geste.
	static const FName Racines[] = { TEXT("spine_01") }; const FBoneContainer& BC = Sortie.Pose.GetBoneContainer(); const int32 N = Sortie.Pose.GetNumBones();
	const int32 Mi = BC.GetPoseBoneIndexForBoneName(Racines[0]); const FCompactPoseBoneIndex Dos = Mi != INDEX_NONE ? BC.MakeCompactPoseIndex(FMeshPoseBoneIndex(Mi)) : FCompactPoseBoneIndex(INDEX_NONE);
	if (Dos.GetInt() == INDEX_NONE) { Sortie.Pose = Geste.Pose; return true; }
	TArray<bool, TInlineAllocator<160>> EnHaut; EnHaut.Init(false, N);
	for (const FCompactPoseBoneIndex B : Sortie.Pose.ForEachBoneIndex()) { const FCompactPoseBoneIndex P = BC.GetParentBoneIndex(B); EnHaut[B.GetInt()] = B == Dos || (P.GetInt() != INDEX_NONE && EnHaut[P.GetInt()]); }
	auto Monde = [&BC](const FCompactPose& X, FCompactPoseBoneIndex B) { FQuat Q = FQuat::Identity; for (; B.GetInt() != INDEX_NONE; B = BC.GetParentBoneIndex(B)) { Q = X[B].GetRotation() * Q; } return Q; };
	const FQuat Voulu = Monde(Geste.Pose, Dos);
	for (const FCompactPoseBoneIndex B : Sortie.Pose.ForEachBoneIndex())
	{
		if (EnHaut[B.GetInt()]) { Sortie.Pose[B] = Geste.Pose[B]; }
		else { FTransform T = Geste.Pose[B]; T.BlendWith(Sortie.Pose[B], Elan); Sortie.Pose[B] = T; }
	}
	const FCompactPoseBoneIndex Bassin = BC.GetParentBoneIndex(Dos); FQuat R = Monde(Sortie.Pose, Bassin).Inverse() * Voulu; R.Normalize(); Sortie.Pose[Dos].SetRotation(R);
	Sortie.Curve = Geste.Curve;
	return true;
}
