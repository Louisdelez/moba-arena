#include "MobaUnit.h"
#include "MobaTerres.h"
#include "MobaEpreuve.h"
#include "MobaCartes.h"
#include "MobaBeteAnim.h"
#include "MobaHeroAnim.h"
#include "MobaArena.h"
#include "MobaReglages.h"
#include "MobaFx.h"
#include "MobaMonde.h"
#include "MobaParticules.h"
#include "MobaGameMode.h"
#include "MobaHero.h"
#include "MobaMarche.h"
#include "Animation/AnimInstance.h"
#include "Animation/AnimSequence.h"
#include "Components/CapsuleComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Navigation/PathFollowingComponent.h"

AMobaAIController::AMobaAIController()
{
	bWantsPlayerState = false; PrimaryActorTick.bCanEverTick = false;      // le pilote n'a rien a faire a chaque image ; le suivi du chemin est appele par la marche, juste avant le pas
	if (UPathFollowingComponent* P = GetPathFollowingComponent()) { P->PrimaryComponentTick.bCanEverTick = false; }
	bSetControlRotationFromPawnOrientation = false;
}

AMobaUnit::AMobaUnit(const FObjectInitializer& O) : Super(O)
{
	PrimaryActorTick.bCanEverTick = true;
	AIControllerClass = AMobaAIController::StaticClass();
	AutoPossessAI = EAutoPossessAI::PlacedInWorldOrSpawned;
	SpawnCollisionHandlingMethod = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;

	GetCapsuleComponent()->InitCapsuleSize(38.f, 90.f);
	GetCapsuleComponent()->SetCollisionResponseToChannel(ECC_Pawn, ECR_Ignore);
	GetCapsuleComponent()->SetCollisionResponseToChannel(ECC_Camera, ECR_Ignore);
	GetCapsuleComponent()->SetCanEverAffectNavigation(false);
	GetCapsuleComponent()->SetGenerateOverlapEvents(false); GetCapsuleComponent()->SetShouldUpdatePhysicsVolume(false);      // personne n'ecoute les chevauchements : les chercher a chaque pas ne sert a rien

	Model = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Model"));
	Model->SetupAttachment(GetCapsuleComponent());
	Model->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Model->SetCanEverAffectNavigation(false);
	Model->SetRelativeLocation(FVector(0, 0, -90));

	GetMesh()->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	GetMesh()->SetCanEverAffectNavigation(false);

	bUseControllerRotationYaw = false;
	UCharacterMovementComponent* M = GetCharacterMovement();
	M->bOrientRotationToMovement = true;
	M->RotationRate = FRotator(0, 900, 0);
	M->MaxAcceleration = 9000;
	M->BrakingDecelerationWalking = 9000;
	M->GroundFriction = 12;
	M->bCanWalkOffLedges = true;
	M->SetWalkableFloorAngle(40.f);
	M->GetNavMovementProperties()->bUseAccelerationForPaths = true;
	M->bAlwaysCheckFloor = false; M->bEnablePhysicsInteraction = false;      // le sol ne bouge pas : une unite a l'arret ne le sonde plus a chaque image, et rien ne se pousse
}

AMobaGameMode* AMobaUnit::GM() const { return AMobaGameMode::Get(this); }

void AMobaUnit::BeginPlay()
{
	Super::BeginPlay();
	if (AMobaGameMode* G = GM()) { G->RegisterUnit(this); }
	// Pochoir lu par M_Calme : 1 garde toute sa couleur, 2 la moitie (pierre des batiments), le reste du decor est attenue.
	TInlineComponentArray<UPrimitiveComponent*> Parts(this);
	for (UPrimitiveComponent* P : Parts) { if (USkinnedMeshComponent* K = Cast<USkinnedMeshComponent>(P)) { Moba::Marque(K); } else { P->SetRenderCustomDepth(true); } }
	Contour(0);
	if (!IsHero() && Kind != EMobaKind::Pet) { GetMesh()->SetComponentTickEnabled(false); GetMesh()->DetachFromComponent(FDetachmentTransformRules::KeepRelativeTransform); }      // le corps d'une creature est dans Corps : celui-ci reste vide
	if ((Moba::Miroir() || Moba::Monde()) && !IsStructure()) { GetCharacterMovement()->SetComponentTickEnabled(false); GetCapsuleComponent()->SetCollisionEnabled(ECollisionEnabled::NoCollision); }      // un pantin : le serveur dit ou il est
}

void AMobaUnit::Contour(int32 V)
{
	TInlineComponentArray<UPrimitiveComponent*> Parts(this);
	for (UPrimitiveComponent* P : Parts) { if (P->IsA<USkinnedMeshComponent>()) { P->SetRenderCustomDepth(V != 0); } P->SetCustomDepthStencilValue(V ? V : (IsStructure() && P == Model ? 2 : 1)); }
}

void AMobaUnit::EndPlay(const EEndPlayReason::Type Reason)
{
	if (AMobaGameMode* G = GM()) { G->UnregisterUnit(this); }
	Super::EndPlay(Reason);
}

void AMobaUnit::ApplyModel(const FString& MeshName, float Scale)
{
	Model->EmptyOverrideMaterials(); // sinon un batiment qui change de type garde la matiere du precedent
	FString Court; USkeletalMesh* SK = UMobaBeteAnim::Corps(MeshName, Court); bCorps = SK != nullptr;
	if (SK)
	{
		if (!Corps)
		{
			Corps = NewObject<USkeletalMeshComponent>(this, TEXT("Corps")); Corps->SetupAttachment(Model); Corps->SetCollisionEnabled(ECollisionEnabled::NoCollision); Corps->SetCanEverAffectNavigation(false);
			Moba::Marque(Corps); Corps->bReceivesDecals = Model->bReceivesDecals; Corps->SetBoundsScale(1.6f); Corps->VisibilityBasedAnimTickOption = EVisibilityBasedAnimTickOption::OnlyTickPoseWhenRendered;
			Corps->SetSkeletalMeshAsset(SK); Corps->SetAnimInstanceClass(UMobaBeteAnim::StaticClass()); Corps->RegisterComponent();
		}
		else { Corps->SetSkeletalMeshAsset(SK); }
		Model->SetStaticMesh(nullptr); if (UMobaBeteAnim* B = Bete()) { B->Prepare(Court); }
	}
	else if (UStaticMesh* SM = Moba::Mesh(MeshName)) { Model->SetStaticMesh(SM); }
	Model->SetRelativeScale3D(FVector(Scale));
	Model->SetRelativeLocation(FVector(0, 0, -GetCapsuleComponent()->GetUnscaledCapsuleHalfHeight()));
	ModelMats.Reset();
	UMeshComponent* Vu = bCorps ? static_cast<UMeshComponent*>(Corps) : Model;
	for (int32 i = 0; i < Vu->GetNumMaterials(); ++i)
	{
		if (UMaterialInstanceDynamic* D = Vu->CreateDynamicMaterialInstance(i))
		{
			D->SetVectorParameterValue(TEXT("TeamColor"), Moba::TeamColor(Team));
			ModelMats.Add(D);
		}
	}
}

UMobaBeteAnim* AMobaUnit::Bete() const { return bCorps && Corps ? Cast<UMobaBeteAnim>(Corps->GetAnimInstance()) : nullptr; }

bool AMobaUnit::HorsDuel(const AMobaUnit* A) const
{
	if (!A || A == this || (DuelT <= 0 && A->DuelT <= 0)) { return false; } const AMobaHero* Qui = AMobaGameMode::Auteur(const_cast<AMobaUnit*>(A)); const AMobaUnit* B = Qui ? static_cast<const AMobaUnit*>(Qui) : A;
	return B->Team != Team && ((DuelT > 0 && Duel.IsValid() && Duel.Get() != B) || (B->DuelT > 0 && B->Duel.IsValid() && B->Duel.Get() != this));
}

bool AMobaUnit::CanBeTargetedBy(const AMobaUnit* By) const
{
	if (bDead || !By || By == this || bInvulnerable || StaseT > 0 || IntouchT > 0 || Vol > 0 || HorsDuel(By)) { return false; }
	if (By->Team != Team && By->Team != EMobaTeam::Neutral) { const AMobaGameMode* G = GM(); if (G && G->Survie) { if (!G->VoitRoyale(By, this)) { return false; } } else if (G && G->Epreuve) { if (!G->Epreuve->Voit(By, this)) { return false; } } else if (!bVisibleToEnemy) { return false; }
		else if (Team == EMobaTeam::Neutral && G && !G->Terres && By->IsHero() && static_cast<const AMobaHero*>(By)->bPlayer && (Moba::Serveur() ? !(VuPar & (1 << (int32)By->Team)) : !Montre())) { return false; } }      // le champion d'un joueur ne s'en prend pas de lui-meme a un monstre cache dans l'ombre
	if (By->Team == EMobaTeam::Neutral && IsStealthed()) { return false; }
	return true;
}

float AMobaUnit::EdgeDist(const AMobaUnit* O) const
{
	return O ? FVector::Dist2D(GetActorLocation(), O->GetActorLocation()) - UnitRadius - O->UnitRadius : 1e9f;
}

float AMobaUnit::FeetZ() const { return GetActorLocation().Z - GetCapsuleComponent()->GetScaledCapsuleHalfHeight(); }

float AMobaUnit::MoveSpeed() const
{
	if (VitR > 0 && Moba::Miroir()) { return VitR; }
	if (bMonte) { return 545 * (SlowT > 0 ? 1.f - SlowPct * 0.7f : 1.f); }
	const AMobaGameMode* G = IsHero() ? AMobaGameMode::Get(this) : nullptr;
	float P = 1.f + Stats.MSPct + BonusMS() + (BuffMST > 0 ? BuffMS : 0.f) + (G && G->AltarsOf(Team) > 0 ? 0.10f : 0.f), Plat = 0; // autels : +10 %
	if (!IsHero()) { for (const FBienfait& B : Bienfaits) { P += B.S.MSPct; Plat += B.S.MS; } }
	float S = (Stats.MS + Plat) * P * (IsHero() ? Moba::Carte().KVitesse : 1.f);
	if (SlowT > 0) { S *= 1.f - SlowPct * (1 - FMath::Clamp(Stats.ResRal, 0.f, 0.9f)); }
	// Au-dela de 415, chaque point compte moins ; sous 220, un ralentissement mord moins.
	if (S > 490) { S = 475 + (S - 490) * 0.5f; } else if (S > 415) { S = 415 + (S - 415) * 0.8f; } else if (S < 220) { S = 110 + S * 0.5f; }
	return FMath::Clamp(S, 60.f, 750.f);
}

float AMobaUnit::AttackSpeed() const
{
	if (CadR > 0 && Moba::Miroir()) { return CadR; }
	float P = 1.f + BonusAS() + (BuffAST > 0 ? BuffAS : 0.f);
	if (!IsHero()) { for (const FBienfait& B : Bienfaits) { P += B.S.AS; } }
	return FMath::Clamp(Stats.AS * P, 0.2f, 3.0f);
}

namespace { uint64 CleMarque(const AMobaUnit* S, int32 Code) { return ((uint64)(S ? S->GetUniqueID() : 0) << 16) | (uint64)Code; } }
float AMobaUnit::Marque(const AMobaUnit* Src, int32 Code) const { const FMarque* M = Marques.Find(CleMarque(Src, Code)); return M && M->Fin > GetWorld()->GetTimeSeconds() ? M->N : 0; }
float AMobaUnit::Marquer(const AMobaUnit* Src, int32 Code, float Duree, float N, float Max)
{
	const double Now = GetWorld()->GetTimeSeconds(); FMarque& M = Marques.FindOrAdd(CleMarque(Src, Code)); if (M.Fin <= Now) { M.N = 0; }
	M.N = FMath::Min(Max, M.N + N); M.Fin = Now + Duree; return M.N;
}
void AMobaUnit::Demarquer(const AMobaUnit* Src, int32 Code) { Marques.Remove(CleMarque(Src, Code)); }

void AMobaUnit::Donne(int32 Id, const FMobaStats& S, float Duree) { if (bDead) { return; } Retire(Id); Bienfaits.Add({ Id, S, Duree }); }
void AMobaUnit::Retire(int32 Id) { Bienfaits.RemoveAll([Id](const FBienfait& B) { return B.Id == Id; }); }

void AMobaUnit::Purifie(bool bTout)
{
	StunT = RootT = SlowT = FaibleT = SoinT = 0;
	for (int32 i = 0; i < ECC::Nb; ++i) { if (i != ECC::Air && (bTout || i != ECC::Supprime)) { CCt[i] = 0; } }
}
void AMobaUnit::Ralentit(float Pct, float Duree)
{
	if (InarretT > 0 || IsStructure() || Duree <= 0) { return; } if (SlowT <= 0) { Lents.Reset(); }
	const double Now = GetWorld()->GetTimeSeconds(), Fin = Now + Duree; for (const FLent& L : Lents) { if (L.Pct >= Pct && L.Fin >= Fin) { return; } }
	Lents.RemoveAll([=](const FLent& L) { return L.Fin <= Now || (L.Pct <= Pct && L.Fin <= Fin); }); FLent L; L.Pct = Pct; L.Fin = Fin; Lents.Add(L); SuiteLent();
}
void AMobaUnit::SuiteLent()
{
	const double Now = GetWorld()->GetTimeSeconds(); SlowT = SlowPct = 0;
	for (int32 i = Lents.Num() - 1; i >= 0; --i) { const FLent L = Lents[i]; if (L.Fin <= Now) { Lents.RemoveAt(i); } else if (SlowT <= 0 || L.Pct > SlowPct) { SlowPct = L.Pct; SlowT = (float)(L.Fin - Now); } }
}
void AMobaUnit::Projette(const FVector& Dest, float Vitesse)
{
	if (IsStructure() || InarretT > 0 || StaseT > 0 || Kind == EMobaKind::Ward) { return; }
	FVector P; if (Moba::ProjectToNav(this, Dest, P, 300)) { Interrompu(); DashTo(P, Vitesse, nullptr); }
}

float AMobaUnit::Passe(const AMobaUnit* Src, bool bMagie) const
{
	float R = bMagie ? Stats.MR : Stats.Armor; const float B = bMagie ? (BriseRMT > 0 ? BriseRM : 0) : (BriseArmT > 0 ? BriseArm : 0);
	if (!IsHero()) { for (const FBienfait& F : Bienfaits) { R += bMagie ? F.S.MR : F.S.Armor; } }
	if (R > 0)
	{
		R *= 1 - B;
		if (Src) { R *= 1 - (bMagie ? Src->Stats.PenMagPct : Src->Stats.PenArm); R = FMath::Max(0.f, R - (bMagie ? Src->Stats.PenMag : Src->Stats.Letalite)); }
	}
	return R >= 0 ? 100.f / (100.f + R) : 2.f - 100.f / (100.f - R);
}

FVector AMobaUnit::MuzzleLocation() const { return GetActorLocation() + GetActorForwardVector() * UnitRadius + FVector(0, 0, 25); }

void AMobaUnit::OrderMove(const FVector& Loc)
{
	if (bDead) { return; }
	if (Moba::Miroir() && GM() && GM()->PlayerHero == this) { FMobaOrdre::Part(EOrdre::Va, 0, &Loc, nullptr, ElanSurs() ? 1 : 0); }      // en ligne, l'ordre part, et son champion le suit deja
	LacheElan(); if (bDead) { return; }      // bouger annule l'attaque en preparation
	Order = EMobaOrder::Move; OrderLoc = Loc; OrderTarget = nullptr; EngagedTarget = nullptr;
	LastMoveDest = FVector(1e9f);
}
void AMobaUnit::OrderAttackMove(const FVector& Loc, AMobaUnit* Vers)
{
	if (bDead) { return; }
	if (Moba::Miroir() && GM() && GM()->PlayerHero == this) { FMobaOrdre::Part(EOrdre::AttaqueVers, 0, &Loc, Vers); }
	Order = EMobaOrder::AttackMove; OrderLoc = Loc; OrderTarget = nullptr; if (Vers) { EngagedTarget = Vers; }
	LastMoveDest = FVector(1e9f);
}
void AMobaUnit::OrderAttack(AMobaUnit* T)
{
	if (bDead || !T || !IsHostileTo(T)) { return; }
	if (Moba::Miroir() && GM() && GM()->PlayerHero == this) { FMobaOrdre::Part(EOrdre::Attaque, 0, nullptr, T); }
	if (Order == EMobaOrder::Attack && OrderTarget == T) { return; }
	Order = EMobaOrder::Attack; OrderTarget = T;
	if (WindupTarget != T) { AnnuleElan(); }
}
void AMobaUnit::OrderStop()
{
	if (Moba::Miroir() && GM() && GM()->PlayerHero == this) { FMobaOrdre::Part(EOrdre::Stop, 0, nullptr, nullptr, ElanSurs() ? 1 : 0); }
	LacheElan(); Order = EMobaOrder::Idle; OrderTarget = nullptr; EngagedTarget = nullptr; HaltMove();
}
void AMobaUnit::LacheElan()
{
	const float Sur = bElanDit ? 0.12f : ElanSur; bElanDit = false; if (WindupT <= 0 || !IsHero()) { AnnuleElan(); return; }
	static const bool bMesure = FParse::Param(FCommandLine::Get(), TEXT("MobaCoups")); if (bMesure) { UE_LOG(LogMoba, Display, TEXT("ELAN %d reste %.3f"), static_cast<AMobaHero*>(this)->HeroIdx, WindupT); }
	if (WindupT <= Sur)
	{
		if (Moba::Miroir()) { WindupT = 0; return; }      // le serveur donne le coup, la recharge court deja
		if (AMobaUnit* T = WindupTarget.Get(); T && PeutFrapper() && T->CanBeTargetedBy(this)) { FireAttack(); return; }
	}
	AnnuleElan();
	if (UAnimInstance* AI = GetMesh() ? GetMesh()->GetAnimInstance() : nullptr) { AI->StopSlotAnimation(0.12f, UMobaHeroAnim::Emplacement(AI)); }      // le geste s'arrete avec l'attaque : on voit qu'elle n'est pas partie
}

void AMobaUnit::RequestMove(const FVector& Dest, float Accept)
{
	if (FMobaMonde* M = Moba::Monde())
	{
		if (IsStructure()) { return; } const float T = GetWorld()->GetTimeSeconds(); const bool bVa = Route.Num() > 0; const float Ecart = FVector::Dist2D(Dest, LastMoveDest);
		if (Ecart < 40.f && (bVa || T - LastMoveReq < 0.4f)) { return; } if (bVa && ((Ecart < 400.f && T - LastMoveReq < 0.15f) || T < RouteAttend)) { return; }
		if (Ecart > 400) { RouteReste = 1e18; } LastMoveDest = Dest; LastMoveReq = T; RouteI = 0; Route.Reset(); bRouteCourte = false; const bool bAmi = Team != EMobaTeam::Neutral; const FVector2D A(GetActorLocation()); FVector P = Dest; M->Proche(Dest, 500, bAmi, P); const FVector2D B(P);
		if (FVector2D::DistSquared(A, B) < 6000.0 * 6000.0 && M->Libre(A, B, FMath::Min(UnitRadius, 60.f) * 0.7f, bAmi)) { Route.Add(B); RouteReste = 1e18; return; }
		if (!M->Chemin(A, B, UnitRadius, bAmi, Route)) { const double R = Route.Num() ? FVector2D::Distance(Route.Last(), B) : 1e18; bRouteCourte = R < RouteReste - 200; RouteReste = R; RouteAttend = T + 0.9f; } else { RouteReste = 1e18; }
		return;
	}
	AAIController* AI = Cast<AAIController>(GetController());
	if (!AI || IsStructure()) { return; }
	const float Now = GetWorld()->GetTimeSeconds();
	const bool bMoving = AI->GetMoveStatus() == EPathFollowingStatus::Moving;
	const float Drift = FVector::Dist2D(Dest, LastMoveDest);
	if (Drift < 40.f && (bMoving || Now - LastMoveReq < 0.4f)) { return; }
	if (bMoving && Drift < 400.f && Now - LastMoveReq < 0.15f) { return; }
	LastMoveDest = Dest; LastMoveReq = Now;
	FVector P = Dest;
	Moba::ProjectToNav(this, Dest, P, 500.f);
	AI->MoveToLocation(P, Accept, false, true, true, false, nullptr, true);
}

void AMobaUnit::HaltMove()
{
	LastMoveDest = FVector(1e9f); if (Moba::Monde()) { Route.Reset(); RouteI = 0; bRouteCourte = false; return; }
	if (AAIController* AI = Cast<AAIController>(GetController()))
	{
		if (AI->GetMoveStatus() != EPathFollowingStatus::Idle) { AI->StopMovement(); }
	}
}

void AMobaUnit::Chemine(float Dt)
{
	FMobaMonde* M = Moba::Monde(); if (!M || IsStructure()) { return; } const float Demi = GetCapsuleComponent()->GetScaledCapsuleHalfHeight() + 2; const bool bAmi = Team != EMobaTeam::Neutral; FVector L = GetActorLocation(), V = FVector::ZeroVector; const FIntPoint T0 = FMobaMonde::Case(L);
	if (Route.Num() && RootT <= 0 && !Fige() && Dt > 0)
	{
		const uint8 F0 = M->Flags(T0); const FVector2D De(L); FVector2D P = De; double Reste = MoveSpeed() * (F0 & EBloc::Plancher ? 1.12f : (F0 & EBloc::Eau ? 0.7f : 1.f)) * Dt;
		while (RouteI < Route.Num() && Reste > 0) { const FVector2D D = Route[RouteI] - P; const double K = D.Size(); if (K <= Reste) { P = Route[RouteI]; Reste -= K; ++RouteI; } else { P += D / K * Reste; Reste = 0; } }
		const FIntPoint T1 = FMobaMonde::Case(FVector(P, 0));
		if (T1 != T0 && !M->Passe(T1, bAmi) && M->Passe(T0, bAmi)) { Route.Reset(); RouteI = 0; LastMoveDest = FVector(1e9f); RouteAttend = 0; }      // un mur vient d'etre pose la
		else
		{
			V = FVector((P - De) / Dt, 0); L.X = P.X; L.Y = P.Y; FaceTo(L + V, Dt, 13.f);
			if (RouteI >= Route.Num()) { Route.Reset(); RouteI = 0; if (bRouteCourte) { bRouteCourte = false; RouteAttend = 0; LastMoveDest = FVector(1e9f); } }      // chemin trop long pour etre vu d'un coup : la suite
		}
	}
	const float Z = M->Sol(L) + Demi; L.Z = FMath::Abs(L.Z - Z) > 160 ? Z : FMath::FInterpTo(L.Z, Z, Dt, 16.f); SetActorLocation(L); MobaMiroir::Avance(GetCharacterMovement(), V);
}

void AMobaUnit::FaceTo(const FVector& Loc, float Dt, float Speed)
{
	const FVector D = (Loc - GetActorLocation()).GetSafeNormal2D();
	if (D.IsNearlyZero()) { return; }
	const FRotator Want(0, D.Rotation().Yaw, 0);
	SetActorRotation(Dt <= 0 ? Want : FMath::RInterpTo(GetActorRotation(), Want, Dt, Speed));
}

void AMobaUnit::Tick(float Dt)
{
	Super::Tick(Dt);

	auto Dec = [Dt](float& V) { V = FMath::Max(0.f, V - Dt); };
	if (FlashT > 0 || AttackAnimT > 0)
	{
		FlashT = FMath::Max(0.f, FlashT - Dt * 5.f);
		for (UMaterialInstanceDynamic* D : ModelMats) { if (D) { D->SetScalarParameterValue(TEXT("Flash"), Corps ? FlashT * 0.4f : FlashT); } }      // un corps entier qui blanchit se voit trop
	}
	if (Moba::Miroir()) { TickPantin(Dt); return; }
	if (bDead) { return; }

	AttackCD = AttackCD > 0 ? AttackCD - Dt : 0.f;      // le retard d'une image est rendu a l'attaque suivante
	Dec(StunT); Dec(RootT); if (SlowT > 0) { Dec(SlowT); if (SlowT <= 0) { SuiteLent(); } } Dec(BuffMST); Dec(BuffAST); Dec(StealthT); Dec(RevealT);
	Dec(FaibleT); Dec(SoinT); Dec(DelivreT);
	if (Feux.Num() && (FeuT -= Dt) <= 0)
	{
		FeuT = 0.5f; TArray<FFeu> L = Feux; for (FFeu& F : Feux) { F.T -= 0.5f; } Feux.RemoveAll([](const FFeu& F) { return F.T <= 0.01f; });
		for (const FFeu& F : L) { FMobaHit H; H.Damage = F.DPS * FMath::Min(0.5f, F.T); H.bMagic = F.bMagie; H.bTrue = F.bVrai; H.bAbility = H.bRune = true; TakeHit(F.Src.Get(), H); if (bDead) { return; } }
	}
	Dec(CrestT); if (CrestT <= 0) { Crest = EMobaBuff::None; }
	Dec(BossBuffT); if (BossBuffT <= 0) { bBossBuff = false; }
	Dec(ProtegeT); Dec(StaseT); Dec(IntouchT); Dec(InarretT); Dec(CamoT); Dec(VuT); Dec(BriseArmT); Dec(BriseRMT); Dec(DuelT);
	for (float& T : CCt) { Dec(T); }
	Haut = CCt[ECC::Air] > 0 && AirTotal > 0 ? FMath::Sin(PI * FMath::Clamp(1 - CCt[ECC::Air] / AirTotal, 0.f, 1.f)) * FMath::Clamp(AirTotal * 150.f, 60.f, 230.f) : 0.f;
	if (Boucliers.Num()) { Shield = 0; for (FBouclier& B : Boucliers) { B.T -= Dt; } Boucliers.RemoveAll([](const FBouclier& B) { return B.T <= 0 || B.V <= 0; }); for (const FBouclier& B : Boucliers) { Shield += B.V; } } else { Shield = 0; }
	if (Bienfaits.Num()) { const int32 N = Bienfaits.Num(); for (FBienfait& B : Bienfaits) { B.T -= Dt; } Bienfaits.RemoveAll([](const FBienfait& B) { return B.T <= 0; }); if (N != Bienfaits.Num()) { BienfaitsChanges(); } }

	if (Mods.L.Num()) { Mods.Avance(this, Dt); if (bDead) { return; } }
	HP = FMath::Min(Stats.HP, HP + Stats.HPRegen * Dt);
	Mana = FMath::Min(Stats.Mana, Mana + Stats.ManaRegen * Dt);
	GetCharacterMovement()->MaxWalkSpeed = MoveSpeed();
	if (Vol > 0) { return; }

	if (bDashing)
	{
		const FVector Cur = GetActorLocation();
		const FVector To = FVector(DashDest.X - Cur.X, DashDest.Y - Cur.Y, 0);
		const float Step = DashSpeed * Dt;
		if (To.Size() <= Step + 1.f)
		{
			FVector S; SetActorLocation(FVector(DashDest.X, DashDest.Y, (Moba::SolMarche(this, FVector(DashDest.X, DashDest.Y, FeetZ()), S) ? S.Z : Moba::FloorZ(this, DashDest)) + GetCapsuleComponent()->GetScaledCapsuleHalfHeight() + 4));
			bDashing = false;
			GetCharacterMovement()->SetMovementMode(MOVE_Walking);
			LastMoveDest = FVector(1e9f);
			if (DashEnd) { TFunction<void()> F = MoveTemp(DashEnd); DashEnd = nullptr; F(); }
		}
		else
		{
			FVector Next = Cur + To.GetSafeNormal() * Step;
			FVector S; Next.Z = FMath::FInterpTo(Next.Z, (Moba::SolMarche(this, FVector(Next.X, Next.Y, FeetZ()), S) ? S.Z : Moba::FloorZ(this, Next)) + GetCapsuleComponent()->GetScaledCapsuleHalfHeight() + 4, Dt, 14.f);
			SetActorLocation(Next);
		}
		return;
	}

	const AMobaGameMode* G = GM();
	if (G && G->IsPlaying()) { TickOrders(Dt); }
	else { HaltMove(); }
	if (!IsStructure()) { Separate(Dt); }
	if (FMobaMonde* M = Moba::Monde())
	{
		Chemine(Dt); NavCheckT -= Dt; if (IsStructure() || NavCheckT > 0) { return; } NavCheckT = 0.25f; const bool bAmi = Team != EMobaTeam::Neutral; FVector Q;
		if (!M->Passe(FMobaMonde::Case(GetActorLocation()), bAmi) && M->Proche(GetActorLocation(), 1500, bAmi, Q)) { SetActorLocation(Q + FVector(0, 0, GetCapsuleComponent()->GetScaledCapsuleHalfHeight() + 2)); Route.Reset(); LastMoveDest = FVector(1e9f); } return;
	}

	// Filet de securite : jamais dans le vide ni perche sur un ilot.
	NavCheckT -= Dt;
	if (!IsStructure() && NavCheckT <= 0 && !SansFilet())
	{
		NavCheckT = 0.12f;
		FVector P;
		static const bool bSauts = FParse::Param(FCommandLine::Get(), TEXT("MobaSauts")); const FVector DeOu = GetActorLocation();
		if (Moba::NavNear(this, Ground(), P))
		{
			// A plus de 50 cm du bord, la recherche de chemin echoue : on ramene l'unite en douceur.
			const FVector D(P.X - GetActorLocation().X, P.Y - GetActorLocation().Y, 0);
			if (D.Size() > 22.f) { AddActorWorldOffset(D.GetClampedToMaxSize(22.f)); }
			else { LastGood = GetActorLocation(); bHasGood = true; }
			PerduT = 0;
		}
		else
		{
			// Perche sur un decor : on le repose juste dessous. Sinon la ou il etait bien, si c'est tout pres (une mort, un rappel ou un saut ont pu l'emmener loin depuis), ou au sol le plus proche.
			// Le sol praticable se refait par morceaux (debut de partie, tour qui tombe) : un trou d'un instant n'est pas une chute, on attend un peu avant d'emmener l'unite.
			PerduT += 0.12f; const bool bTombe = GetCharacterMovement()->IsFalling();
			if (Moba::SolMarche(this, Ground(), P, 90)) { SetActorLocation(P + FVector(0, 0, GetCapsuleComponent()->GetScaledCapsuleHalfHeight() + 4)); LastMoveDest = FVector(1e9f); }
			else if (PerduT > 0.3f && bHasGood && FVector::Dist2D(LastGood, GetActorLocation()) < 500) { SetActorLocation(LastGood + FVector(0, 0, 6)); LastMoveDest = FVector(1e9f); }
			else if (PerduT > (bTombe ? 0.5f : 3.f) && Moba::ProjectToNav(this, GetActorLocation(), P, 2500)) { SetActorLocation(P + FVector(0, 0, 100)); LastMoveDest = FVector(1e9f); }
			if (bSauts && !GetActorLocation().Equals(DeOu, 1)) { UE_LOG(LogMoba, Display, TEXT("SAUT filet : %s de %.0f %.0f %.0f (sol %.0f) a %.0f %.0f %.0f, soit %.0f cm"), *DisplayName, DeOu.X, DeOu.Y, DeOu.Z, Moba::FloorZ(this, DeOu), GetActorLocation().X, GetActorLocation().Y, GetActorLocation().Z, FVector::Dist2D(DeOu, GetActorLocation())); }
		}
	}
}

void AMobaUnit::Separate(float Dt)
{
	const AMobaGameMode* G = GM();
	if (!G || IsMovingNow() || bDashing || bFantome || Kind == EMobaKind::Ward) { SerreT = 0; return; } if ((SerreT -= Dt) > 0) { return; }
	FVector Push = FVector::ZeroVector;
	for (const TObjectPtr<AMobaUnit>& O : G->Units)
	{
		if (!O || O == this || O->bDead || O->IsStructure() || O->Kind == EMobaKind::Ward || O->bFantome) { continue; }
		const FVector D = GetActorLocation() - O->GetActorLocation();
		const float Min = (UnitRadius + O->UnitRadius) * 0.85f;
		const float L = D.Size2D();
		if (L < Min)
		{
			const FVector Dir = L > 1.f ? FVector(D.X / L, D.Y / L, 0) : FVector(FMath::FRandRange(-1.f, 1.f), FMath::FRandRange(-1.f, 1.f), 0);
			Push += Dir * (Min - L);
		}
	}
	if (Push.IsNearlyZero()) { SerreT = FMath::FRandRange(0.07f, 0.12f); } else { const FVector Pas = Push.GetClampedToMaxSize(160.f) * Dt * 3.f; if (FMobaMonde* M = Moba::Monde()) { if (M->Passe(FMobaMonde::Case(GetActorLocation() + Pas.GetSafeNormal2D() * 25), Team != EMobaTeam::Neutral)) { AddActorWorldOffset(Pas); } } else { const UMobaMarche* Ma = Cast<UMobaMarche>(GetCharacterMovement()); AddActorWorldOffset(Pas, !Ma || !Ma->Degage(Pas.Size2D())); } }
}

void AMobaUnit::TickOrders(float Dt)
{
	// Charme, effraye ou provoque : l'unite n'obeit plus.
	if (!Fige() && !bDashing && Force())
	{
		AMobaUnit* De = CCDe.Get();
		if (!De || De->bDead) { CCt[ECC::Charme] = CCt[ECC::Peur] = CCt[ECC::Provoque] = 0; }
		else if (CCt[ECC::Charme] > 0) { AnnuleElan(); if (RootT <= 0) { RequestMove(De->Ground(), 40); } return; }
		else if (CCt[ECC::Peur] > 0) { AnnuleElan(); if (RootT <= 0) { RequestMove(Ground() + (GetActorLocation() - De->GetActorLocation()).GetSafeNormal2D() * 350, 20); } return; }
		else if (WindupT <= 0) { if (De->CanBeTargetedBy(this)) { Engage(De, Dt); } return; }
	}
	if (WindupT > 0)
	{
		AMobaUnit* T = WindupTarget.Get();
		if (!PeutFrapper() || !T || !T->CanBeTargetedBy(this)) { AnnuleElan(); }
		else
		{
			FaceTo(T->GetActorLocation(), Dt, 18.f);
			WindupT -= Dt;
			if (WindupT <= 0) { FireAttack(); }
			return;
		}
	}
	if (!CanAct() || bTenu) { HaltMove(); return; }

	switch (Order)
	{
	case EMobaOrder::Idle:
		EngagedTarget = nullptr;
		break;
	case EMobaOrder::Move:
		if (RootT > 0) { HaltMove(); break; }
		if (FVector::Dist2D(GetActorLocation(), OrderLoc) < 40) { Order = EMobaOrder::Idle; HaltMove(); }
		else
		{
			RequestMove(OrderLoc, 15);
			const AAIController* AI = Cast<AAIController>(GetController());
			if (Moba::Monde() ? !Route.Num() && !bRouteCourte && GetWorld()->GetTimeSeconds() - LastMoveReq > 0.3f : AI && AI->GetMoveStatus() == EPathFollowingStatus::Idle && GetWorld()->GetTimeSeconds() - LastMoveReq > 0.3f) { Order = EMobaOrder::Idle; }
		}
		break;
	case EMobaOrder::AttackMove:
	{
		AMobaUnit* T = EngagedTarget.Get();
		if (!T || !T->CanBeTargetedBy(this) || EdgeDist(T) > Stats.Range + 350)
		{
			T = GM() ? GM()->NearestEnemy(this, FMath::Max(Stats.Range + 150.f, 500.f)) : nullptr;
			EngagedTarget = T;
		}
		if (T) { Engage(T, Dt); }
		else if (FVector::Dist2D(GetActorLocation(), OrderLoc) < 60) { Order = EMobaOrder::Idle; HaltMove(); }
		else if (RootT <= 0) { RequestMove(OrderLoc, 20); }
		break;
	}
	case EMobaOrder::Attack:
	{
		AMobaUnit* T = OrderTarget.Get();
		if (T && !T->bDead && !T->bInvulnerable && IsHero() && !T->CanBeTargetedBy(this)) { OrderMove(T->GetActorLocation()); }      // cible perdue de vue : on va la ou elle a disparu
		else if (!T || !T->CanBeTargetedBy(this)) { Order = EMobaOrder::Idle; OrderTarget = nullptr; EngagedTarget = nullptr; HaltMove(); }
		else { EngagedTarget = T; Engage(T, Dt); }
		break;
	}
	}
}

void AMobaUnit::Engage(AMobaUnit* T, float Dt)
{
	const float D = EdgeDist(T);
	if (D <= Portee(T))
	{
		HaltMove();
		FaceTo(T->GetActorLocation(), Dt, 14.f);
		if (AttackCD <= 0 && PeutFrapper())
		{
			const float Period = 1.f / AttackSpeed();
			AttackCD += Period;
			WindupTotal = WindupT = FMath::Min(0.32f, Period * 0.3f);
			WindupTarget = T;
			PlayAttackAnim(FMath::Min(Period * 0.95f, 0.9f));
			StealthT = CamoT = 0;
		}
	}
	else if (RootT > 0) { HaltMove(); }
	else
	{
		const FVector Dir = (GetActorLocation() - T->GetActorLocation()).GetSafeNormal2D().RotateAngleAxis(T->IsStructure() ? AnglePlace() * 0.5f : AnglePlace(), FVector::UpVector);
		const float Stand = T->UnitRadius + UnitRadius + FMath::Max(8.f, Portee(T) * 0.85f - 5.f);
		RequestMove(T->Ground() + Dir * Stand, 10);
	}
}

void AMobaUnit::PlayAttackAnim(float Duration)
{
	++NbCoups; DurCoup = Duration; ArmeCoup = WindupT > 0 ? WindupTotal : Duration * 0.36f; QuelCoup = (int8)CoupSuivant(); JoueCoup();
}

void AMobaUnit::FireAttack()
{
	WindupT = 0;
	AMobaUnit* T = WindupTarget.Get();
	if (!T || !T->CanBeTargetedBy(this)) { return; }
	FMobaHit H; H.Damage = AttackDamageVs(T); H.bAttaque = true;
	if (CCt[ECC::Aveugle] > 0) { H.Damage = 0; H.bAttaque = false; if (AMobaGameMode* G = GM()) { G->AddFloatingText(T, TEXT("Raté"), FLinearColor(0.75f, 0.75f, 0.75f), 0.9f); } }
	else { PrepareCoup(T, H); }
	LastCombatTime = GetWorld()->GetTimeSeconds();
	RevealT = 2.f;                       // attaquer depuis un buisson montre l'attaquant deux secondes
	OnAttackLaunched(T); Mods.Joue(this, EQuand::Attaque, T); if (bDead || !IsValid(T) || T->bDead) { return; }
	if (bUsesProjectile())
	{
		if (AMobaProjectile* P = GetWorld()->SpawnActor<AMobaProjectile>(MuzzleLocation(), GetActorRotation()))
		{
			P->bAuto = Kind != EMobaKind::Turret;
			P->InitHoming(this, T, H, ProjectileSpeed(), ProjectileMesh(), ProjectileColor(), TailleTir(), ArcTir());
		}
		Moba::Sound(this, Kind == EMobaKind::Turret ? TEXT("S_Turret") : TEXT("S_Shoot"), GetActorLocation(), Kind == EMobaKind::Minion ? 0.12f : (Kind == EMobaKind::Monster ? 0.18f : 0.4f));
	}
	else
	{
		if (H.bAttaque) { T->TakeHit(this, H); }
		const FVector Vers = (T->GetActorLocation() - GetActorLocation()).GetSafeNormal2D(), Choc = T->GetActorLocation() - Vers * T->Radius() * 0.5f + FVector(0, 0, 20);
		if (const AMobaHero* Hs = Cast<AMobaHero>(this)) { MobaFlux::Frappe(this, Choc, Vers, Hs->Def().Accent, 1.15f); }
		else if (Kind == EMobaKind::Monster) { MobaFlux::Frappe(this, Choc, Vers, FLinearColor(0.62f, 0.50f, 0.42f), UnitRadius > 100 ? 1.f : (UnitRadius > 50 ? 0.65f : 0.45f)); }      // simple attaque : aussi discrete que celle des sbires
		else { MobaFlux::Frappe(this, Choc, Vers, Moba::TeamColor(Team), UnitRadius > 50 ? 1.15f : 0.55f); }
		Moba::Sound(this, TEXT("S_Hit"), GetActorLocation(), Kind == EMobaKind::Minion ? 0.13f : (Kind == EMobaKind::Monster ? 0.22f : 0.45f));
	}
}

float AMobaUnit::TakeHit(AMobaUnit* Source, const FMobaHit& Hit)
{
	static const bool bMesure = FParse::Param(FCommandLine::Get(), TEXT("MobaCoups"));      // essai : le coup prevu face au coup donne
	if (bMesure && Kind == EMobaKind::Minion && !bDead && Hit.bAttaque && Source && Source->IsHero())
	{
		static bool bDedans = false;
		if (!bDedans)
		{
			TGuardValue<bool> Garde(bDedans, true); const AMobaHero* H = static_cast<const AMobaHero*>(Source); const float P = H->CoupPrevu(this), Av = HP + Shield; const float X = TakeHit(Source, Hit);
			UE_LOG(LogMoba, Display, TEXT("COUP %d %s prevu %.1f reel %.1f pv %.1f%s%s"), H->HeroIdx, *H->DisplayName, P, bDead ? Av : Av - HP - Shield, Av, Hit.bCrit ? TEXT(" crit") : TEXT(""), bDead ? TEXT(" mort") : TEXT("")); return X;
		}
	}
	if (Moba::Miroir() || bDead || bInvulnerable || ProtegeT > 0 || StaseT > 0 || IntouchT > 0 || Vol > 0 || HorsDuel(Source)) { return 0; }
	AMobaGameMode* G = GM();
	if (!G || !G->IsPlaying()) { return 0; }
	const float Epr = G->Epreuve ? G->Epreuve->Mesure(this, Source, Hit) : 1.f; if (Epr < 0) { return 0; }      // ces deux-la ne se battent pas ensemble
	const bool bEnnemi = Source && Source->Team != Team;
	if (Hit.bAbility && !Hit.bRune && bEnnemi && Pare(Source, Hit)) { MobaFlux::Onde(this, 0, GetActorLocation(), 90, FLinearColor(0.5f, 0.9f, 0.8f)); G->AddFloatingText(this, TEXT("Bloqué"), FLinearColor(0.6f, 1, 0.9f), 1.f); return 0; }

	float Dmg = Hit.Damage + Hit.Execute * (Stats.HP - HP) * (IsHero() ? 1.f : 0.5f);
	if (Hit.PVCible > 0) { const float P = Hit.PVCible * Stats.HP; Dmg += Kind == EMobaKind::Monster ? FMath::Min(P, 300.f) : P; } Dmg *= Epr;
	if (Hit.bAbility && IsStructure() && !Hit.bTour) { Dmg = 0; } // les sorts n'abiment pas les batiments
	if (Source && Source->bBossBuff) { Dmg *= 1.15f; }
	if (Source && Source->Crest == EMobaBuff::Ember) { Dmg *= 1.08f; }
	if (Source && (Source->IsHero() || Source->Kind == EMobaKind::Pet)) { Dmg *= Moba::Carte().KDegats; }
	if (Source) { Dmg *= Source->Facteur(this, Hit); if (Source->FaibleT > 0 && !Hit.bTrue) { Dmg *= 1 - Source->Faible; } }
	if (G->Terres) { if (IsHero()) { Dmg *= G->Terres->Garde(static_cast<AMobaHero*>(this)); } if (const AMobaHero* Au = Source ? AMobaGameMode::Auteur(Source) : nullptr) { Dmg *= G->Terres->Colere(Au); } }
	if (!Hit.bTrue) { Dmg = Reduit(Dmg * Passe(Source, Hit.bMagic), Source, Hit); }
	const float Total = Dmg;
	for (FBouclier& B : Boucliers) { if (Dmg <= 0) { break; } if (B.bMagie && (!Hit.bMagic || Hit.bTrue)) { continue; } const float A = FMath::Min(B.V, Dmg); B.V -= A; Dmg -= A; Shield = FMath::Max(0.f, Shield - A); }
	HP -= Dmg;

	const float Now = GetWorld()->GetTimeSeconds();
	LastCombatTime = Now;
	if (Source)
	{
		Source->LastCombatTime = Now;
		if (Source->IsHero()) { LastHeroHitTime = Now; }
	}
	if (!IsStructure() && Kind != EMobaKind::Ward && InarretT <= 0)
	{
		const float Te = 1 - FMath::Clamp(Stats.Tenacity + (DelivreT > 0 ? 0.65f : 0.f), 0.f, 0.8f);
		if (Hit.Stun > 0) { StunT = FMath::Max(StunT, Hit.Stun * Te); AnnuleElan(); }
		if (Hit.Root > 0) { RootT = FMath::Max(RootT, Hit.Root * Te); }
		if (Hit.SlowDur > 0) { Ralentit(Hit.SlowPct, Hit.SlowDur * Te); }
		for (int32 i = 0; i < ECC::Nb; ++i)
		{
			if (Hit.CC[i] <= 0) { continue; }
			const float V = Hit.CC[i] * (i == ECC::Air || i == ECC::Supprime ? 1.f : Te); if (i == ECC::Air && V > CCt[i]) { AirTotal = V; }
			CCt[i] = FMath::Max(CCt[i], V); if (i == ECC::Charme || i == ECC::Peur || i == ECC::Provoque) { CCDe = Source; } if (i != ECC::Silence && i != ECC::Aveugle && i != ECC::Provoque && i != ECC::Cloue) { AnnuleElan(); }
		}
		if (Hit.Fige() || Hit.CC[ECC::Silence] > 0) { Interrompu(); }
		if (Source && Source->Crest == EMobaBuff::Ember && IsHero()) { Ralentit(0.12f, 1.f); }
		if (Hit.bPull && Source)
		{
			const FVector Dir = (GetActorLocation() - Source->GetActorLocation()).GetSafeNormal2D();
			FVector P; if (Moba::ProjectToNav(this, Source->Ground() + Dir * (UnitRadius + Source->UnitRadius + 40), P)) { DashTo(P, 2200, nullptr); }
		}
		else if (Hit.Pousse != 0)
		{
			const FVector De = Hit.PousseDe.IsNearlyZero() ? (Source ? Source->GetActorLocation() : GetActorLocation()) : Hit.PousseDe; FVector Dir = (GetActorLocation() - De).GetSafeNormal2D();
			const float D = Hit.Pousse > 0 ? Hit.Pousse : -FMath::Min(-Hit.Pousse, FMath::Max(0.f, (float)FVector::Dist2D(De, GetActorLocation()) - 30)); if (Dir.IsNearlyZero()) { Dir = -GetActorForwardVector(); }
			Projette(Ground() + Dir * D, FMath::Clamp(FMath::Abs(D) * 4.f, 700.f, 1800.f));
		}
	}
	// Participe a l'elimination qui a blesse ou gene, pas qui a frappe dans le vide.
	if (IsHero() && bEnnemi && (Total > 0.5f || (InarretT <= 0 && (Hit.Fige() || Hit.SlowDur > 0 || Hit.CC[ECC::Silence] > 0 || Hit.CC[ECC::Aveugle] > 0 || Hit.CC[ECC::Desarme] > 0 || Hit.CC[ECC::Cloue] > 0))))
	{
		if (AMobaHero* Au = AMobaGameMode::Auteur(Source)) { static_cast<AMobaHero*>(this)->RecentAttackers.Add(Au, Now); }
	}
	if (Total > 0.5f)
	{
		if (CCt[ECC::Endormi] > 0 && !Hit.bRune && Hit.CC[ECC::Endormi] <= 0) { CCt[ECC::Endormi] = 0; }      // un coup reveille
		FlashT = 0.2f;
		G->NotifyDamage(this, Source, Total, Hit);
		if (Source && Source != this) { ApresRecu(Source, Total, Hit); Source->ApresCoup(this, Total, Hit); if (bDead) { return Total; } }
		if (Source && Source != this && !Hit.bRune)
		{
			Mods.Joue(this, EQuand::Recu, Source); if (bDead) { return Total; }
			if (Hit.bAttaque) { Source->Mods.Joue(Source, EQuand::Touche, this); } else if (Hit.bAbility) { Source->Mods.Joue(Source, EQuand::SortTouche, this, Hit.Sort); } if (bDead) { return Total; }
		}
	}
	if (Hit.Sort >= 0 && !Hit.bRune && bEnnemi) { Source->SortPorte(this, Hit.Sort); if (bDead) { return Total; } }
	if (Hit.Suite) { Hit.Suite(this); if (bDead) { return Total; } }
	if (G->Epreuve && Total > 0.5f) { G->Epreuve->Blesse(this, Source, Total, Hit); if (bDead) { return Total; } }
	if (HP <= 0) { HP = 0; if (!Sauve(Source)) { Die(Source); } }
	return Total;
}

void AMobaUnit::Heal(float Amount, bool bShow)
{
	if (Moba::Miroir() || bDead || Amount <= 0) { return; }
	if (SoinT > 0) { Amount *= 0.6f; } if (IsHero()) { Amount *= Moba::Carte().KSoins; if (const AMobaGameMode* Ge = GM(); Ge && Ge->Epreuve) { Amount *= Ge->Epreuve->KSoin(this); } }
	const float Before = HP;
	HP = FMath::Min(Stats.HP, HP + Amount); if (IsHero()) { if (AMobaGameMode* Ge = GM(); Ge && Ge->Epreuve) { Ge->Epreuve->Soigne(this, HP - Before, Before + Amount - HP); } }
	if (bShow && HP - Before > 5 && MobaOpt::Oui(EOpt::TxSoin)) { if (AMobaGameMode* G = GM()) { G->AddFloatingText(this, FString::Printf(TEXT("+%d"), FMath::RoundToInt(HP - Before)), FLinearColor(0.3f, 1, 0.4f), 1.f); } }
}

void AMobaUnit::Accelere(float Pct, float Duree) { if (BuffMST <= 0 || Pct >= BuffMS) { BuffMS = Pct; BuffMST = Duree; } }
void AMobaUnit::Cadence(float Pct, float Duree) { if (BuffAST <= 0 || Pct >= BuffAS) { BuffAS = Pct; BuffAST = Duree; } }
void AMobaUnit::Brule(AMobaUnit* Src, float Total, float Duree, bool bVrai)
{
	if (bDead || IsStructure() || Kind == EMobaKind::Ward) { return; }
	FFeu F; F.Src = Src; F.T = Duree; F.DPS = Total / Duree; F.bVrai = bVrai; Feux.Add(F); FeuT = FMath::Max(FeuT, 0.25f);
}
void AMobaUnit::BruleId(AMobaUnit* Src, int32 Id, float Total, float Duree, bool bVrai, bool bMagie)
{
	if (bDead || IsStructure() || Kind == EMobaKind::Ward) { return; }
	for (FFeu& F : Feux) { if (F.Id == Id && F.Src == Src) { F.DPS = Total / Duree; F.T = Duree; return; } }
	Brule(Src, Total, Duree, bVrai); if (Feux.Num()) { Feux.Last().Id = Id; Feux.Last().bMagie = bMagie; }
}

void AMobaUnit::AddShield(float Amount, float Duration, bool bMagie)
{
	if (Moba::Miroir() || bDead || Amount <= 0) { return; }
	Boucliers.Add({ Amount, Duration, bMagie }); Shield += Amount;
	Boucliers.StableSort([](const FBouclier& A, const FBouclier& B) { return A.bMagie != B.bMagie ? A.bMagie : A.T < B.T; });      // le plus court sert d'abord
}

void AMobaUnit::Die(AMobaUnit* Killer)
{
	if (bDead) { return; }
	bDead = true; HP = 0; WindupT = 0; DeathTime = GetWorld()->GetTimeSeconds();
	bDashing = false; DashEnd = nullptr;
	StunT = RootT = SlowT = BuffMST = BuffAST = StealthT = FaibleT = SoinT = DelivreT = CamoT = StaseT = IntouchT = InarretT = BriseArmT = BriseRMT = DuelT = 0; Feux.Reset();
	for (float& T : CCt) { T = 0; } Boucliers.Reset(); Shield = 0; Bienfaits.Reset(); Haut = 0;
	Order = EMobaOrder::Idle; OrderTarget = nullptr; EngagedTarget = nullptr;
	HaltMove();
	if (!IsStructure() && bShown) { MobaFlux::Mort(this, Ground(), Moba::TeamColor(Team), FMath::Clamp(UnitRadius, 34.f, 130.f), IsHero()); }
	if (AMobaGameMode* G = GM()) { G->NotifyDeath(this, Killer); }
	Mods.Joue(this, EQuand::Mort, Killer); Marques.Reset();
}

void AMobaUnit::DashTo(const FVector& Dest, float Speed, TFunction<void()> OnEnd)
{
	HaltMove();
	AnnuleElan();
	bDashing = true; DashDest = Dest; DashSpeed = Speed; DashEnd = MoveTemp(OnEnd);
	GetCharacterMovement()->StopMovementImmediately();
	GetCharacterMovement()->SetMovementMode(MOVE_None);
}

void AMobaUnit::SetVisibleForPlayer(bool bVis)
{
	if (Moba::Serveur()) { bVis = true; }
	if (bVis == bShown) { return; }
	bShown = bVis;
	SetActorHiddenInGame(!bVis);
}
