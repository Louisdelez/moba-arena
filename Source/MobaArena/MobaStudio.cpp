// Studio photo : fait poser les champions et photographie la carte vue du ciel, pour fabriquer les images de l'interface.
// Lance par -MobaStudio=<fichier de prises de vue>. Ne sert jamais pendant une partie normale.
#include "MobaStudio.h"
#include "MobaArena.h"
#include "MobaHero.h"
#include "MobaCreatures.h"
#include "Animation/AnimSequence.h"
#include "Components/PointLightComponent.h"
#include "Components/SceneCaptureComponent2D.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/PointLight.h"
#include "Engine/SceneCapture2D.h"
#include "Engine/TextureRenderTarget2D.h"
#include "Engine/World.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "HAL/PlatformMisc.h"
#include "ImageUtils.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"

namespace
{
	struct FStudio
	{
		TArray<FString> Lines; int32 Shot = 0, Step = 0; FString Out;
		TWeakObjectPtr<AMobaHero> Hero; TWeakObjectPtr<AMobaMonster> Boss; TWeakObjectPtr<ASceneCapture2D> Cam, Deep; TArray<TWeakObjectPtr<APointLight>> Lights;
		TStrongObjectPtr<UTextureRenderTarget2D> RT, RD;
	};
	FStudio St;
	float Num(const TCHAR* L, const TCHAR* K, float D) { FParse::Value(L, K, D); return D; }
	FLinearColor Col(const TCHAR* L, const TCHAR* K, const FLinearColor& D)
	{
		FString V; if (!FParse::Value(L, K, V)) { return D; }
		TArray<FString> P; V.ParseIntoArray(P, TEXT("/")); return P.Num() < 3 ? D : FLinearColor(FCString::Atof(*P[0]), FCString::Atof(*P[1]), FCString::Atof(*P[2]));
	}
	void Prepare(UWorld* W, const TCHAR* L)
	{
		FString V; const FVector At(0, 0, 9000); const int32 PW = Num(L, TEXT("w="), 1024), PH = Num(L, TEXT("h="), 1536); const float Ortho = Num(L, TEXT("ortho="), 0); const bool bEnv = Num(L, TEXT("env="), 0) > 0, bBoss = Num(L, TEXT("boss="), 0) > 0;
		if (St.Hero.IsValid()) { St.Hero->Destroy(); } if (St.Boss.IsValid()) { St.Boss->Destroy(); }
		FVector Eye, Look = At + FVector(0, 0, Num(L, TEXT("look="), 0)); FRotator Rot;
		if (Ortho > 0) { Eye = FVector(0, 0, 6000); Rot = FRotator(-90, -90, 0); }
		else if (bEnv || bBoss)
		{
			// Decor vu a hauteur d'yeux, ou araignee seule
			if (bBoss)
			{
				FVector P = At; float Yaw = Num(L, TEXT("yaw="), 0);
				if (bEnv) { P = FVector(Num(L, TEXT("bx="), 0), Num(L, TEXT("by="), -3000), 0); P.Z = Moba::FloorZ(W, P) + 100; Yaw = Num(L, TEXT("byaw="), 90); }
				AMobaMonster* M = W->SpawnActor<AMobaMonster>(P, FRotator(0, Yaw, 0)); St.Boss = M; M->Setup(EMobaMonsterType::Boss, nullptr, P, 1, true); M->GetCharacterMovement()->DisableMovement(); M->SetActorLocation(P);
			}
			if (bEnv) { Eye = FVector(Num(L, TEXT("x="), 0), Num(L, TEXT("y="), 0), 0); Eye.Z = Moba::FloorZ(W, Eye) + Num(L, TEXT("z="), 170); Rot = FRotator(Num(L, TEXT("pitch="), 0), Num(L, TEXT("dir="), 0), 0); }
			else { const float Az = FMath::DegreesToRadians(Num(L, TEXT("az="), 0)), El = FMath::DegreesToRadians(Num(L, TEXT("el="), 0)); Eye = Look + FVector(FMath::Cos(Az) * FMath::Cos(El), FMath::Sin(Az) * FMath::Cos(El), FMath::Sin(El)) * Num(L, TEXT("dist="), 900); Rot = (Look - Eye).Rotation(); }
		}
		else
		{
			const int32 Idx = Num(L, TEXT("hero="), 0);
			AMobaHero* H = W->SpawnActor<AMobaHero>(At, FRotator(0, 0, 0)); St.Hero = H;
			H->bBot = false; H->Setup(Idx, EMobaTeam::Blue, At, true); H->GetCharacterMovement()->DisableMovement(); H->GetCharacterMovement()->SetComponentTickEnabled(false); H->SetActorTickEnabled(false);
			H->SetActorLocation(At); if (Num(L, TEXT("forme="), 0) > 0) { H->ChangeForme(1); } H->GetMesh()->PrestreamTextures(900.f, true);      // forme=1 : Magda avec son canon
			TArray<UActorComponent*> Cs; H->GetComponents(Cs); for (UActorComponent* C : Cs) { if (UPrimitiveComponent* P = Cast<UPrimitiveComponent>(C)) { if (P != H->GetMesh() && !P->IsA<UPointLightComponent>()) { P->SetHiddenInGame(true); } } }
			if (FParse::Value(L, TEXT("anim="), V))
			{
				if (UAnimSequence* A = Moba::Anim(V)) { USkeletalMeshComponent* M = H->GetMesh(); M->SetAnimationMode(EAnimationMode::AnimationSingleNode); M->SetAnimation(A); M->SetPosition(Num(L, TEXT("t="), 0.5f) * A->GetPlayLength(), false); M->Stop(); M->VisibilityBasedAnimTickOption = EVisibilityBasedAnimTickOption::AlwaysTickPoseAndRefreshBones; }
				else { UE_LOG(LogMoba, Error, TEXT("STUDIO animation absente %s"), *V); }
			}
			H->SetActorRotation(FRotator(0, Num(L, TEXT("yaw="), 0), 0));
			const float Az = FMath::DegreesToRadians(Num(L, TEXT("az="), 0)), El = FMath::DegreesToRadians(Num(L, TEXT("el="), 0)), Di = Num(L, TEXT("dist="), 420);
			if (FParse::Value(L, TEXT("os="), V))                    // cadre sur un os (la tete), quelle que soit la taille du champion
			{
				USkeletalMeshComponent* M = H->GetMesh(); M->TickAnimation(0, false); M->RefreshBoneTransforms(); M->UpdateComponentToWorld(); Look = M->GetSocketLocation(FName(*V)) + FVector(0, 0, Num(L, TEXT("look="), 0));
			}
			Look += FVector(0, Num(L, TEXT("side="), 0), 0);
			Eye = Look + FVector(FMath::Cos(Az) * FMath::Cos(El), FMath::Sin(Az) * FMath::Cos(El), FMath::Sin(El)) * Di; Rot = (Look - Eye).Rotation(); Rot.Roll = Num(L, TEXT("roll="), 0);
		}
		// Trois lumieres : principale, contre-jour colore, appoint
		struct FL { const TCHAR* I; const TCHAR* C; float DI; FLinearColor DC; FVector P; };
		const FL Ls[] = { { TEXT("key="), TEXT("kc="), 60, FLinearColor(1, 0.86f, 0.70f), FVector(230, -190, 210) }, { TEXT("rim="), TEXT("rc="), 160, FLinearColor(0.45f, 0.68f, 1), FVector(-230, 200, 200) }, { TEXT("fill="), TEXT("fc="), 14, FLinearColor(0.55f, 0.68f, 1), FVector(260, 240, 20) }, { TEXT("rim2="), TEXT("rc2="), 60, FLinearColor(0.45f, 0.68f, 1), FVector(-200, -240, 60) } };
		while (St.Lights.Num() < 4) { APointLight* P = W->SpawnActor<APointLight>(At, FRotator::ZeroRotator); P->SetMobility(EComponentMobility::Movable); P->PointLightComponent->IntensityUnits = ELightUnits::Candelas; P->PointLightComponent->SetAttenuationRadius(1400); P->PointLightComponent->SetSourceRadius(22); St.Lights.Add(P); }
		const FRotator LR(0, Num(L, TEXT("az="), 0), 0);
		for (int32 i = 0; i < 4; ++i) { APointLight* P = St.Lights[i].Get(); FVector LP = Ls[i].P; if (i == 0) { const FLinearColor Q = Col(L, TEXT("kp="), FLinearColor(LP.X, LP.Y, LP.Z)); LP = FVector(Q.R, Q.G, Q.B); } P->SetActorLocation(At + LR.RotateVector(LP)); P->PointLightComponent->SetIntensity(Ortho > 0 || bEnv ? 0 : Num(L, Ls[i].I, Ls[i].DI)); P->PointLightComponent->SetLightColor(Col(L, Ls[i].C, Ls[i].DC)); }

		St.RT.Reset(NewObject<UTextureRenderTarget2D>()); St.RT->RenderTargetFormat = RTF_RGBA8_SRGB; St.RT->ClearColor = FLinearColor::Black; St.RT->InitAutoFormat(PW, PH); St.RT->UpdateResourceImmediate(true);
		St.RD.Reset(NewObject<UTextureRenderTarget2D>()); const bool bZ = Num(L, TEXT("prof="), 0) > 0; St.RD->RenderTargetFormat = Ortho > 0 && !bZ ? RTF_RGBA8_SRGB : RTF_RGBA32f; St.RD->ClearColor = FLinearColor::Black; St.RD->InitAutoFormat(PW, PH); St.RD->UpdateResourceImmediate(true);
		for (int32 i = 0; i < 2; ++i)
		{
			TWeakObjectPtr<ASceneCapture2D>& K = i ? St.Deep : St.Cam; if (K.IsValid()) { K->Destroy(); }
			K = W->SpawnActor<ASceneCapture2D>(Eye, Rot); USceneCaptureComponent2D* C = K->GetCaptureComponent2D(); C->TextureTarget = i ? St.RD.Get() : St.RT.Get();
			C->CaptureSource = i ? (Ortho > 0 && !bZ ? SCS_BaseColor : SCS_SceneDepth) : SCS_FinalColorLDR; C->bCaptureEveryFrame = false; C->bCaptureOnMovement = false; C->bAlwaysPersistRenderingState = true;
			if (Ortho > 0) { C->ProjectionType = ECameraProjectionMode::Orthographic; C->OrthoWidth = Ortho; }
			else { C->FOVAngle = Num(L, TEXT("fov="), 30); if (!bEnv) { C->PrimitiveRenderMode = ESceneCapturePrimitiveRenderMode::PRM_UseShowOnlyList; C->ShowOnlyActors.Add(bBoss ? (AActor*)St.Boss.Get() : (AActor*)St.Hero.Get()); } }
			if (bEnv) { C->ShowFlags.SetMotionBlur(false); C->ShowFlags.SetVignette(false); if (Num(L, TEXT("ev="), -99) > -90) { C->PostProcessSettings.bOverride_AutoExposureBias = true; C->PostProcessSettings.AutoExposureBias = Num(L, TEXT("ev="), 1); } continue; } C->ShowFlags.SetAtmosphere(false); C->ShowFlags.SetMotionBlur(false); C->ShowFlags.SetTemporalAA(false); C->ShowFlags.SetVignette(false);
			C->PostProcessSettings.bOverride_AutoExposureMethod = true; C->PostProcessSettings.AutoExposureMethod = AEM_Manual;
			C->PostProcessSettings.bOverride_AutoExposureBias = true; C->PostProcessSettings.AutoExposureBias = Num(L, TEXT("ev="), 1.0f);
			C->PostProcessSettings.bOverride_AutoExposureApplyPhysicalCameraExposure = true; C->PostProcessSettings.AutoExposureApplyPhysicalCameraExposure = false;
		}
	}
	void Save(const TCHAR* L)
	{
		FString N = TEXT("sans_nom"); FParse::Value(L, TEXT("name="), N); const bool bOrtho = Num(L, TEXT("ortho="), 0) > 0;
		TArray<FColor> C; St.RT->GameThread_GetRenderTargetResource()->ReadPixels(C);
		const int32 W = St.RT->SizeX, H = St.RT->SizeY;
		auto Write = [&](const FString& F) { TArray64<uint8> P; FImageUtils::PNGCompressImageArray(W, H, TArrayView64<const FColor>(C.GetData(), C.Num()), P); FFileHelper::SaveArrayToFile(P, *(St.Out / F + TEXT(".png"))); };
		if (bOrtho && Num(L, TEXT("prof="), 0) > 0)
		{
			TArray<FLinearColor> D; FReadSurfaceDataFlags Fl(RCM_MinMax); St.RD->GameThread_GetRenderTargetResource()->ReadLinearColorPixels(D, Fl); // relief vu du ciel
			for (int32 i = 0; i < C.Num(); ++i) { const uint8 V = D.IsValidIndex(i) ? (uint8)FMath::Clamp((6000.f - D[i].R + 200.f) * 0.255f, 0.f, 255.f) : 0; C[i] = FColor(V, V, V, 255); } Write(N);
		}
		else if (bOrtho) { for (FColor& X : C) { X.A = 255; } Write(N); St.RD->GameThread_GetRenderTargetResource()->ReadPixels(C); for (FColor& X : C) { X.A = 255; } Write(N + TEXT("_base")); }
		else
		{
			TArray<FLinearColor> D; FReadSurfaceDataFlags Fl(RCM_MinMax); St.RD->GameThread_GetRenderTargetResource()->ReadLinearColorPixels(D, Fl);
			for (int32 i = 0; i < C.Num(); ++i) { C[i].A = Num(L, TEXT("env="), 0) > 0 || (D.IsValidIndex(i) && D[i].R > 1 && D[i].R < 6000) ? 255 : 0; } Write(N);
			// Decor : la profondeur part dans une seconde image, pour peindre la brume
			if (Num(L, TEXT("env="), 0) > 0) { for (int32 i = 0; i < C.Num(); ++i) { const uint8 V = D.IsValidIndex(i) ? (uint8)FMath::Clamp(255.f * FMath::Loge(FMath::Max(D[i].R, 50.f) / 50.f) / FMath::Loge(800.f), 0.f, 255.f) : 255; C[i] = FColor(V, V, V, 255); } Write(N + TEXT("_z")); }
		}
		UE_LOG(LogMoba, Display, TEXT("STUDIO %s %dx%d"), *N, W, H);
	}
}

bool Moba::Studio(UWorld* W)
{
	static int32 On = -1;
	if (On < 0)
	{
		FString F; On = FParse::Value(FCommandLine::Get(), TEXT("MobaStudio="), F) ? 1 : 0;
		if (On) { FFileHelper::LoadFileToStringArray(St.Lines, *F); St.Lines.RemoveAll([](const FString& S) { return S.TrimStartAndEnd().IsEmpty() || S.StartsWith(TEXT("#")); }); St.Out = FPaths::ProjectSavedDir() / TEXT("Art/studio"); }
	}
	if (!On) { return false; }
	if (St.Shot >= St.Lines.Num()) { if (St.Step++ == 5) { FPlatformMisc::RequestExit(false); } return true; }
	const TCHAR* L = *St.Lines[St.Shot]; const int32 Wait = Num(L, TEXT("wait="), 24);
	if (St.Step == 0) { Prepare(W, L); }
	else if (St.Step <= Wait) { St.Cam->GetCaptureComponent2D()->CaptureScene(); if (St.Step == Wait) { St.Deep->GetCaptureComponent2D()->CaptureScene(); } }
	else { Save(L); ++St.Shot; St.Step = -1; }
	++St.Step; return true;
}
