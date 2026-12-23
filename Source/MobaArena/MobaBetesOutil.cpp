#include "MobaBetesOutil.h"
#include "MobaArena.h"
#include "Misc/FileHelper.h"
#if WITH_EDITOR
#include "Animation/AnimData/IAnimationDataController.h"
#include "Animation/AnimSequence.h"
#include "Animation/Skeleton.h"
#include "AssetRegistry/AssetRegistryModule.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/SkinnedAssetCommon.h"
#include "MeshDescription.h"
#include "ReferenceSkeleton.h"
#include "SkeletalMeshAttributes.h"
#include "StaticToSkeletalMeshConverter.h"
#include "UObject/Package.h"
#endif

namespace
{
	struct FLit
	{
		TArray<uint8> D; int64 I = 0; bool bOk = true;
		const uint8* Prend(int64 N) { if (I + N > D.Num()) { bOk = false; return nullptr; } const uint8* P = D.GetData() + I; I += N; return P; }
		template<class T> T Un() { T V{}; if (const uint8* P = Prend(sizeof(T))) { FMemory::Memcpy(&V, P, sizeof(T)); } return V; }
		template<class T> TArray<T> Des(int64 N) { TArray<T> V; if (const uint8* P = Prend(N * sizeof(T))) { V.SetNumUninitialized(N); FMemory::Memcpy(V.GetData(), P, N * sizeof(T)); } return V; }
		FString Mot() { const uint32 N = Un<uint32>(); const uint8* P = N < 256 ? Prend(N) : nullptr; if (!P) { bOk = false; return FString(); } const FUTF8ToTCHAR C((const ANSICHAR*)P, N); return FString(C.Length(), C.Get()); }
	};
}

TArray<FString> UMobaBetesOutil::Images(const FString& Fichier)
{
	TArray<FString> R; FLit L; if (!FFileHelper::LoadFileToArray(L.D, *Fichier)) { return R; }
	L.Des<uint32>(4); R.Add(L.Mot()); const FString B = L.Mot(); if (!B.IsEmpty()) { R.Add(B); } return R;
}

TArray<FString> UMobaBetesOutil::Importe(const FString& Fichier, const FString& Dossier, const FString& Nom, const TArray<UMaterialInterface*>& Matieres)
{
	TArray<FString> R;
#if WITH_EDITOR
	auto Rate = [&R](const TCHAR* Q) { R.Reset(); R.Add(FString::Printf(TEXT("ECHEC %s"), Q)); return R; };
	FLit L; if (!FFileHelper::LoadFileToArray(L.D, *Fichier)) { return Rate(TEXT("lecture")); }
	const uint32 NV = L.Un<uint32>(), NT = L.Un<uint32>(), NO = L.Un<uint32>(), NC = L.Un<uint32>(); L.Mot(); L.Mot();
	const TArray<FVector3f> P = L.Des<FVector3f>(NV), N = L.Des<FVector3f>(NV); const TArray<FVector2f> UV = L.Des<FVector2f>(NV); const TArray<FVector4f> C = L.Des<FVector4f>(NV); const TArray<FIntVector> T = L.Des<FIntVector>(NT); const TArray<int32> Mat = L.Des<int32>(NT);
	TArray<FName> ONom; TArray<int32> OPere; TArray<FVector3f> OPos;
	for (uint32 i = 0; i < NO; ++i) { ONom.Add(FName(*L.Mot())); OPere.Add(L.Un<int32>()); OPos.Add(L.Un<FVector3f>()); }
	const TArray<int32> WI = L.Des<int32>((int64)NV * 4); const TArray<float> WP = L.Des<float>((int64)NV * 4);
	if (!L.bOk || NO == 0 || NV == 0) { return Rate(TEXT("fichier incomplet")); }

	auto Paquet = [&Dossier](const FString& Q) { UPackage* K = CreatePackage(*(Dossier / Q)); K->FullyLoad(); return K; };
	const EObjectFlags F = RF_Public | RF_Standalone;
	// Squelette de repos : des positions seulement, aucun os tourne
	const FString NSq = TEXT("SQ_") + Nom, NSk = TEXT("SK_") + Nom;
	USkeleton* Sq = NewObject<USkeleton>(Paquet(NSq), FName(*NSq), F);
	FReferenceSkeleton Ref; { FReferenceSkeletonModifier M(Ref, nullptr); for (uint32 i = 0; i < NO; ++i) { M.Add(FMeshBoneInfo(ONom[i], ONom[i].ToString(), OPere[i]), FTransform(FVector(OPos[i] - (OPere[i] >= 0 ? OPos[OPere[i]] : FVector3f::ZeroVector)))); } }

	FMeshDescription MD; FSkeletalMeshAttributes A(MD); A.Register();
	MD.ReserveNewVertices(NV); MD.ReserveNewVertexInstances(NV); MD.ReserveNewTriangles(NT);
	auto VP = A.GetVertexPositions(); auto INo = A.GetVertexInstanceNormals(); auto IU = A.GetVertexInstanceUVs(); auto IC = A.GetVertexInstanceColors(); auto GN = A.GetPolygonGroupMaterialSlotNames(); FSkinWeightsVertexAttributesRef Poids = A.GetVertexSkinWeights();
	TArray<FSkeletalMaterial> Mats; TArray<FPolygonGroupID> Groupes;
	for (int32 i = 0; i < FMath::Max(1, Matieres.Num()); ++i) { const FName S(*FString::Printf(TEXT("Corps%d"), i)); Mats.Add(FSkeletalMaterial(Matieres.IsValidIndex(i) ? Matieres[i] : nullptr, S, S)); const FPolygonGroupID G = MD.CreatePolygonGroup(); GN[G] = S; Groupes.Add(G); }
	for (uint32 i = 0; i < NV; ++i)
	{
		const FVertexID V = MD.CreateVertex(); VP[V] = P[i]; const FVertexInstanceID I = MD.CreateVertexInstance(V); INo[I] = N[i]; IU.Set(I, 0, UV[i]); IC[I] = C[i];
		TArray<UE::AnimationCore::FBoneWeight> W; for (int32 k = 0; k < 4; ++k) { if (WP[i * 4 + k] > 0.001f) { W.Add(UE::AnimationCore::FBoneWeight((FBoneIndexType)WI[i * 4 + k], WP[i * 4 + k])); } }
		Poids.Set(V, UE::AnimationCore::FBoneWeights::Create(W));
	}
	for (uint32 i = 0; i < NT; ++i)
	{
		const FIntVector& Q = T[i]; if (Q.X == Q.Y || Q.Y == Q.Z || Q.X == Q.Z) { continue; }
		MD.CreateTriangle(Groupes[FMath::Clamp(Mat[i], 0, Groupes.Num() - 1)], { FVertexInstanceID(Q.X), FVertexInstanceID(Q.Y), FVertexInstanceID(Q.Z) });
	}
	USkeletalMesh* Sk = NewObject<USkeletalMesh>(Paquet(NSk), FName(*NSk), F); const FMeshDescription* Source = &MD;
	FStaticToSkeletalMeshConverter::FInitializationParams Par; Par.Materials = Mats; Par.bRecomputeNormals = false; Par.bRecomputeTangents = true;
	if (!FStaticToSkeletalMeshConverter::InitializeSkeletalMeshFromMeshDescriptions(Sk, MakeArrayView(&Source, 1), Ref, Par)) { return Rate(TEXT("modele")); }
	Sk->SetSkeleton(Sq); Sq->MergeAllBonesToBoneTree(Sk); Sq->SetPreviewMesh(Sk);
	FAssetRegistryModule::AssetCreated(Sq); FAssetRegistryModule::AssetCreated(Sk); R.Add(Dossier / NSq); R.Add(Dossier / NSk);

	for (uint32 c = 0; c < NC; ++c)
	{
		const FString NomClip = L.Mot(); const uint32 NK = L.Un<uint32>(); L.Un<uint32>(); const float Ips = L.Un<float>(); L.Un<float>();
		const TArray<FVector4f> Q = L.Des<FVector4f>((int64)NK * NO); const TArray<FVector3f> D = L.Des<FVector3f>((int64)NK * NO); if (!L.bOk || NK < 2) { return Rate(*(TEXT("mouvement ") + NomClip)); }
		const FString NAn = FString::Printf(TEXT("AN_%s_%s"), *Nom, *NomClip); UAnimSequence* S = NewObject<UAnimSequence>(Paquet(NAn), FName(*NAn), F); S->SetSkeleton(Sq); S->SetPreviewMesh(Sk);
		IAnimationDataController& K = S->GetController(); K.OpenBracket(FText::FromString(TEXT("Mouvement")), false); K.InitializeModel(); K.SetFrameRate(FFrameRate(FMath::RoundToInt(Ips), 1), false); K.SetNumberOfFrames(FFrameNumber((int32)NK - 1), false);
		for (uint32 o = 0; o < NO; ++o)
		{
			TArray<FVector3f> KP, KE; TArray<FQuat4f> KR; KP.Reserve(NK); KR.Reserve(NK); KE.Init(FVector3f::OneVector, NK);
			for (uint32 k = 0; k < NK; ++k) { const FVector4f& X = Q[k * NO + o]; FQuat4f Y(X.X, X.Y, X.Z, X.W); Y.Normalize(); if (k > 0) { Y.EnforceShortestArcWith(KR.Last()); } KR.Add(Y); KP.Add(D[k * NO + o]); }
			K.AddBoneCurve(ONom[o], false); if (!K.SetBoneTrackKeys(ONom[o], KP, KR, KE, false)) { UE_LOG(LogMoba, Warning, TEXT("%s : piste %s refusee"), *NAn, *ONom[o].ToString()); }
		}
		K.NotifyPopulated(); K.CloseBracket(false); FAssetRegistryModule::AssetCreated(S); R.Add(Dossier / NAn);
	}
#endif
	return R;
}
