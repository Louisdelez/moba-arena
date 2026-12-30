#include "MobaPlayerController.h"
#include "MobaEpreuve.h"
#include "MobaTerres.h"
#include "MobaTerresBetes.h"
#include "MobaSurvie.h"
#include "Camera/PlayerCameraManager.h"
#include "MobaArena.h"
#include "MobaCartes.h"
#include "MobaFx.h"
#include "MobaParticules.h"
#include "MobaGameMode.h"
#include "MobaHUD.h"
#include "MobaHero.h"
#include "MobaNuee.h"
#include "MobaMonde.h"
#include "MobaReglages.h"
#include "MobaRunes.h"
#include "MobaSon.h"
#include "MobaVision.h"
#include "MobaWorld.h"
#include "Camera/CameraComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "HAL/PlatformApplicationMisc.h"
#include "InputCoreTypes.h"
#include "Kismet/GameplayStatics.h"
#include "Materials/MaterialInstanceDynamic.h"

// ---------------------------------------------------------------- Camera
AMobaCameraPawn::AMobaCameraPawn()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.bTickEvenWhenPaused = true;
	RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
	Camera = CreateDefaultSubobject<UCameraComponent>(TEXT("Camera"));
	Camera->SetupAttachment(RootComponent);
	Camera->FieldOfView = 45;
	Camera->bUsePawnControlRotation = false;
}
void AMobaCameraPawn::SetView(float Pitch, float Distance, float Height, bool bInstant)
{
	WantPitch = Pitch; WantDist = Distance; WantHeight = Height;
	if (bInstant) { CurPitch = Pitch; CurDist = Distance; CurHeight = Height; }
}
void AMobaCameraPawn::Tick(float Dt)
{
	Super::Tick(Dt);
	CurPitch = FMath::FInterpTo(CurPitch, WantPitch, Dt, 5); CurDist = FMath::FInterpTo(CurDist, WantDist, Dt, 7); CurHeight = FMath::FInterpTo(CurHeight, WantHeight, Dt, 5);
	const FRotator R(CurPitch, -90, 0); // le haut de l'ecran correspond a -Y : la carte se lit comme la mini-carte
	FVector L = -R.Vector() * CurDist + FVector(0, 0, CurHeight);
	if (Shake > 0) { L += FVector(FMath::FRandRange(-1.f, 1.f), FMath::FRandRange(-1.f, 1.f), FMath::FRandRange(-1.f, 1.f)) * Shake * 14; Shake = FMath::Max(0.f, Shake - Dt * 3.5f); }
	SetActorRotation(FRotator::ZeroRotator);
	Camera->SetRelativeLocationAndRotation(L, R);
}
/** Vue de haut, rien n'est jamais pres de la camera : le plan proche recule, et la carte d'ombre ne couvre que ce qu'on voit. La moitie du travail en moins, pour des ombres aussi fines. */
void AMobaCameraPawn::CalcCamera(float Dt, FMinimalViewInfo& V)
{
	Super::CalcCamera(Dt, V);
	const bool bHaut = CurPitch < -45 && CurDist > 1200; if (bHaut) { V.PerspectiveNearClipPlane = CurDist * 0.28f; } MobaOpt::Cadre(bHaut ? CurDist : 0);
}

// ---------------------------------------------------------------- Indicateurs
AMobaIndicator::AMobaIndicator()
{
	RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
	auto Make = [this](const TCHAR* N)
	{
		UStaticMeshComponent* M = CreateDefaultSubobject<UStaticMeshComponent>(N);
		M->SetupAttachment(RootComponent); M->SetCollisionEnabled(ECollisionEnabled::NoCollision); M->SetCastShadow(false); M->SetCanEverAffectNavigation(false); M->SetVisibility(false);
		return M;
	};
	Range = Make(TEXT("Range")); Area = Make(TEXT("Area")); Line = Make(TEXT("Line"));
}
void AMobaIndicator::BeginPlay()
{
	Super::BeginPlay();
	UStaticMesh* P = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Plane.Plane"));
	UStaticMeshComponent* All[3] = { Range, Area, Line };
	for (int32 i = 0; i < 3; ++i)
	{
		All[i]->SetStaticMesh(P);
		UMaterialInstanceDynamic* D = nullptr;
		if (UMaterialInterface* M = Moba::Material(i == 2 ? TEXT("M_FxLine") : TEXT("M_FxRing"))) { D = UMaterialInstanceDynamic::Create(M, this); All[i]->SetMaterial(0, D); }
		Mats.Add(D);
	}
	if (Mats[0]) { Mats[0]->SetVectorParameterValue(TEXT("Color"), FLinearColor(0.30f, 0.62f, 0.85f)); Mats[0]->SetScalarParameterValue(TEXT("Fill"), 0.008f); Mats[0]->SetScalarParameterValue(TEXT("Opacity"), 0.42f); }
	if (Mats[1]) { Mats[1]->SetScalarParameterValue(TEXT("Fill"), 0.03f); Mats[1]->SetScalarParameterValue(TEXT("Opacity"), 0.50f); } if (Mats[2]) { Mats[2]->SetScalarParameterValue(TEXT("Opacity"), 0.55f); }
}
void AMobaIndicator::Hide() { Range->SetVisibility(false); Area->SetVisibility(false); Line->SetVisibility(false); }
void AMobaIndicator::ShowRange(const FVector& At, float R) { Range->SetVisibility(true); Range->SetWorldLocation(FVector(At.X, At.Y, 6 + AMobaFx::FloorZ(this, At))); Range->SetWorldScale3D(FVector(R * 0.02f, R * 0.02f, 1)); }
void AMobaIndicator::ShowArea(const FVector& At, float R, const FLinearColor& C) { Area->SetVisibility(true); Area->SetWorldLocation(FVector(At.X, At.Y, 7 + AMobaFx::FloorZ(this, At))); Area->SetWorldScale3D(FVector(R * 0.02f, R * 0.02f, 1)); if (Mats[1]) { Mats[1]->SetVectorParameterValue(TEXT("Color"), C); } }
void AMobaIndicator::ShowLine(const FVector& From, const FVector& Dir, float Len, float Width, const FLinearColor& C)
{
	Line->SetVisibility(true);
	const FVector Mid = From + Dir * Len * 0.5f;
	Line->SetWorldLocationAndRotation(FVector(Mid.X, Mid.Y, 7 + AMobaFx::FloorZ(this, From)), FRotator(0, Dir.Rotation().Yaw, 0));
	Line->SetWorldScale3D(FVector(Len / 100, Width * 2 / 100, 1));
	if (Mats[2]) { Mats[2]->SetVectorParameterValue(TEXT("Color"), C); Mats[2]->SetScalarParameterValue(TEXT("Len"), Len); Mats[2]->SetScalarParameterValue(TEXT("Demi"), Width); }
}
// ---------------------------------------------------------------- Controleur
AMobaPlayerController::AMobaPlayerController()
{
	bShowMouseCursor = true;
	DefaultMouseCursor = EMouseCursor::Default;
	bShouldPerformFullTickWhenPaused = true;
	PrimaryActorTick.bTickEvenWhenPaused = true;
}

void AMobaPlayerController::BeginPlay()
{
	Super::BeginPlay();
	MobaOpt::Relit(); MobaOpt::AppliqueTout(this);
	FInputModeGameAndUI Mode;
	Mode.SetLockMouseToViewportBehavior(EMouseLockMode::LockInFullscreen);
	Mode.SetHideCursorDuringCapture(false);
	SetInputMode(Mode);
	Indicator = GetWorld()->SpawnActor<AMobaIndicator>();
	if (AMobaCameraPawn* C = Cast<AMobaCameraPawn>(GetPawn()))
	{
		if (AMobaGameMode* G = AMobaGameMode::Get(this)) { C->SetActorLocation(G->SelectCamera); }
	}
}

void AMobaPlayerController::OnMatchStarted(AMobaHero* H)
{
	Hero = H; bCamLocked = MobaOpt::Num(EOpt::CamDefaut) == 1;
	if (AMobaCameraPawn* C = Cast<AMobaCameraPawn>(GetPawn())) { C->SetView(-56, 2500, 0, false); }
	CenterOnHero();
}
void AMobaPlayerController::BasculeCam()
{
	bCamLocked = !bCamLocked;
	if (Moba::Essai()) { UE_LOG(LogMoba, Display, TEXT("CAMERA verrou %d"), (int32)bCamLocked); }
	Say(bCamLocked ? TEXT("Caméra verrouillée") : TEXT("Caméra libre"));
}
void AMobaPlayerController::CenterOnHero() { if (Hero) { LookAt(Hero->GetActorLocation()); } }
void AMobaPlayerController::LookAt(const FVector& P)
{
	if (!GetPawn()) { return; }
	// Grand saut (reapparition, mini-carte) : sans cette annonce, le moteur garde une image ou deux ce qu'il croyait cache, et le sol manque.
	if (PlayerCameraManager && FVector::Dist2D(GetPawn()->GetActorLocation(), P) > 900) { PlayerCameraManager->SetGameCameraCutThisFrame(); }
	GetPawn()->SetActorLocation(FVector(P.X, P.Y, ViewFloor(P)));
}
// La camera monte et descend avec le terrain, sans tomber dans le vide.
float AMobaPlayerController::ViewFloor(const FVector& P) const { if (FMobaMonde* M = Moba::Monde()) { return FMath::Max(-60.f, M->Sol(P)); } return FMath::Clamp(Moba::FloorZ(this, P), -120.f, 360.f); }
void AMobaPlayerController::AddShake(const FVector& At, float Strength)
{
	AMobaCameraPawn* C = Cast<AMobaCameraPawn>(GetPawn());
	if (C && MobaOpt::Oui(EOpt::Secousse) && FVector::Dist2D(C->GetActorLocation(), At) < 1500) { C->Shake = FMath::Max(C->Shake, Strength); }
}

void AMobaPlayerController::SetGamePaused(bool b)
{
	bMenu = b;
	if (const AMobaGameMode* G = AMobaGameMode::Get(this); !G || !G->bEnLigne) { UGameplayStatics::SetGamePaused(this, b); }      // une partie partagee ne s'arrete pas
}

bool AMobaPlayerController::CursorGround(FVector& Out) const
{
	FVector O, D;
	if (!DeprojectMousePositionToWorld(O, D) || D.Z > -0.01f) { return false; }
	if (FMobaMonde* M = Moba::Monde()) { return M->Rayon(O, D, Out); }
	FHitResult Hit;
	if (GetWorld()->LineTraceSingleByObjectType(Hit, O, O + D * 9000, FCollisionObjectQueryParams(ECC_WorldStatic))) { Out = Hit.ImpactPoint; }
	else { Out = O + D * (-O.Z / D.Z); }
	return true;
}

/** Lisere autour de l'unite designee, comme sur LoL : pas de cercle au sol. */
void AMobaPlayerController::Survole(AMobaUnit* U, AMobaUnit* Vise)
{
	Hovered = U; AMobaUnit* C = U && !(Vise && U->Team == Hero->Team) ? U : Vise; if (C == Hero) { C = nullptr; }      // un allie sous la souris ne cache pas la cible
	if (Cerne.Get() == C) { return; }
	if (Cerne.IsValid()) { Cerne->Contour(0); }
	Cerne = C; if (C) { C->Contour(C->Team == EMobaTeam::Blue ? 4 : 3); }
	if (AMobaGameMode* G = AMobaGameMode::Get(this)) { if (G->Vision) { G->Vision->Survol(C != nullptr); } }
}

/** Mode attaque, un clic par terre : qui serait frappe. Le lisere le montre avant le clic. */
AMobaUnit* AMobaPlayerController::CibleAttaque(const FVector& P) const
{
	AMobaUnit* U = MobaOpt::Oui(EOpt::AttaqueCurseur) ? PresDuCurseur(P, 250) : nullptr;
	return U ? U : AMobaGameMode::Get(this)->NearestEnemy(Hero, FMath::Max(Hero->Stats.Range + 150.f, 500.f));
}

/** L'epee dit ce qu'un clic droit ferait : elle dore quand la prochaine attaque tue le sbire, elle s'eteint sur un batiment protege. */
EMouseCursor::Type AMobaPlayerController::Curseur(bool bAgir) const
{
	if (Aiming >= 0 && Aiming != 5) { return EMouseCursor::Crosshairs; }
	const AMobaUnit* U = Hovered.IsValid() && Hovered->Team != EMobaTeam::Blue && !Hovered->bDead ? Hovered.Get() : Aiming == 5 ? Cerne.Get() : nullptr;
	if (U && U->Kind == EMobaKind::Minion && MobaOpt::Oui(EOpt::DernierCoup) && Hero->Acheverait(U)) { return EMouseCursor::GrabHandClosed; }
	if (U && U->bInvulnerable) { return EMouseCursor::SlashedCircle; }
	if (Aiming == 5) { return EMouseCursor::GrabHand; }
	return U ? EMouseCursor::Hand : bAgir ? EMouseCursor::CardinalCross : EMouseCursor::Default;
}

void AMobaPlayerController::PlayerTick(float Dt)
{
	Super::PlayerTick(Dt);
	AMobaGameMode* G = AMobaGameMode::Get(this);
	AMobaHUD* Hud = Cast<AMobaHUD>(GetHUD());
	if (!G || !Hud) { return; }
	MessageT -= Dt;
	if (IsPaused()) { G->HandleAutomation(Dt); }
	KeyT -= Dt; if (KeyT <= 0) { KeyT = 1; MobaOpt::Relit(); }
	// A deux ecrans, la souris ne quitte pas le jeu pendant la partie. Aux menus, en pause ou devant une autre fenetre, elle est libre.
	const bool bTient = G->Phase == EMobaPhase::Playing && !bMenu && MobaOpt::Num(EOpt::Fenetre) != 2 && !Moba::Essai() && !Moba::Serveur() && FPlatformApplicationMisc::IsThisApplicationForeground();
	if (bTient != bSourisTenue) { bSourisTenue = bTient; FInputModeGameAndUI Mode; Mode.SetLockMouseToViewportBehavior(bTient ? EMouseLockMode::LockAlways : EMouseLockMode::LockInFullscreen); Mode.SetHideCursorDuringCapture(false); SetInputMode(Mode); }
	if (AMobaCameraPawn* Cam = Cast<AMobaCameraPawn>(GetPawn()))
	{
		// Reglages de l'image : au milieu (50), l'image du jeu telle qu'elle a ete faite
		auto Ecart = [](EOpt O) { return (MobaOpt::Val(O) - 50) / 50; }; FPostProcessSettings& I = Cam->Camera->PostProcessSettings; const float Co = Ecart(EOpt::Couleurs), Ga = Ecart(EOpt::Gamma), Lu = Ecart(EOpt::Lumiere), Ct = Ecart(EOpt::Contraste);
		I.bOverride_ColorSaturation = Co != 0; I.ColorSaturation = FVector4(1, 1, 1, 1) * (1.07f * (1 + 0.6f * Co)); I.ColorSaturation.W = 1; I.bOverride_ColorGamma = Ga != 0; I.ColorGamma = FVector4(1, 1, 1, 1) * (1 + 0.35f * Ga); I.ColorGamma.W = 1;
		// Cache dans un buisson : l'ecran s'assombrit un peu, surtout sur les bords
		OmbreBuisson = FMath::FInterpTo(OmbreBuisson, Hero && !Hero->bDead && (Hero->BrushId >= 0 || G->NoirT[0] > 0 || Hero->NoirH > 0) && G->Phase == EMobaPhase::Playing ? (G->NoirT[0] > 0 || Hero->NoirH > 0 ? 1.9f : 1.f) : 0.f, Dt, 7.f); if (OmbreBuisson < 0.004f) { OmbreBuisson = 0; }
		I.bOverride_VignetteIntensity = OmbreBuisson > 0; I.VignetteIntensity = 0.32f + 0.38f * OmbreBuisson;
		I.bOverride_AutoExposureBias = Lu != 0 || OmbreBuisson > 0; I.AutoExposureBias = 0.9f + 0.9f * Lu - 0.42f * OmbreBuisson; I.bOverride_ColorContrast = Ct != 0; I.ColorContrast = FVector4(1, 1, 1, 1) * (1.05f * (1 + 0.25f * Ct)); I.ColorContrast.W = 1;
	}

	float MX = 0, MY = 0; GetMousePosition(MX, MY);
	const FVector2D Mouse(MX, MY);

	// --- Saisie d'une touche (reglages) ou d'un texte (recherche, nom de page) ---
	if (Hud->Saisie() == 1)
	{
		TArray<FKey> Toutes; EKeys::GetAllKeys(Toutes);
		for (const FKey& K : Toutes)
		{
			if (K == EKeys::AnyKey || K.IsAxis1D() || K.IsTouch() || K.IsGamepadKey() || !WasInputKeyJustPressed(K)) { continue; }
			if (K.IsModifierKey() && !MobaOpt::Clavier()) { continue; }
			Hud->SaisieTouche(K, K.IsModifierKey() ? 0 : MobaOpt::Mods(this)); break;
		}
		return;
	}
	const bool bEcrit = Hud->Saisie() == 2;
	if (bEcrit)
	{
		TArray<FKey> Toutes; EKeys::GetAllKeys(Toutes);
		for (const FKey& K : Toutes) { if (K != EKeys::AnyKey && !K.IsMouseButton() && !K.IsAxis1D() && !K.IsGamepadKey() && WasInputKeyJustPressed(K)) { Hud->SaisieLettre(K); } }
	}
	bool bMolette = false;
	if (WasInputKeyJustPressed(EKeys::MouseScrollUp)) { bMolette = Hud->Molette(-1); } if (WasInputKeyJustPressed(EKeys::MouseScrollDown)) { bMolette = Hud->Molette(1); }

	if (!bEcrit && G->Phase == EMobaPhase::Playing && !bMenu && G->bEnLigne && WasInputKeyJustPressed(EKeys::Enter)) { Hud->OuvreChat(); return; }
	if (!bEcrit && MobaOpt::Appuie(this, ETouche::Menu, false))
	{
		if (Hud->Back()) {}
		else if (G->Terres && (G->Terres->PoseSlot >= 0 || G->Terres->bDemonte)) { G->Terres->PoseSlot = -1; G->Terres->bDemonte = false; }
		else if (Aiming >= 0) { Aiming = Tenu = -1; }
		else if (bShopOpen) { bShopOpen = false; }
		else if (G->Phase == EMobaPhase::Playing) { SetGamePaused(!bMenu); }
	}
	if (G->Phase == EMobaPhase::Ended && !bEcrit && WasInputKeyJustPressed(EKeys::Enter)) { Hud->Confirm(); }
	if (G->Phase == EMobaPhase::Select)
	{
		if (!bEcrit && WasInputKeyJustPressed(EKeys::Enter)) { Hud->Confirm(); }
		if (!bEcrit && WasInputKeyJustPressed(EKeys::Left)) { Hud->Step(-1); }
		if (!bEcrit && WasInputKeyJustPressed(EKeys::Right)) { Hud->Step(1); }
		UpdateMenuCamera(Dt);
	}

	if (G->Phase != EMobaPhase::Playing || bMenu)
	{
		if (WasInputKeyJustPressed(EKeys::LeftMouseButton)) { Hud->HandleClick(Mouse, false); }
		else if (WasInputKeyJustPressed(EKeys::RightMouseButton)) { Hud->HandleClick(Mouse, true); }
		Indicator->Hide(); Survole(nullptr); CurrentMouseCursor = EMouseCursor::Default;
		return;
	}
	if (!Hero) { return; } if (Suit != Hero) { Suit = Hero; Hero->AddTickPrerequisiteActor(this); }      // le clic d'abord, le champion ensuite : il part dans la meme image

	FVector Ground = Hero->GetActorLocation();
	const bool bGround = CursorGround(Ground); if (bGround) { Hero->Curseur = Ground; }
	if (Moba::Miroir())          // le serveur a besoin de savoir ou pointe la souris, et de deux ou trois reglages
	{
		static double Tc = 0; static FVector Pc = FVector::ZeroVector; static int32 Re = -1; static TWeakObjectPtr<AMobaHero> De; const double Tn = FPlatformTime::Seconds();
		static FVector Oc = FVector::ZeroVector; const FVector Oeil = GetPawn() ? GetPawn()->GetActorLocation() : Hero->GetActorLocation(); const double Saut = FVector::DistSquared2D(Oeil, Oc);      // le serveur soigne ce que l'on regarde
		if ((bGround && Tn - Tc > 0.1 && (FVector::DistSquared2D(Ground, Pc) > 1600 || Saut > 200.0 * 200.0)) || Saut > 1200.0 * 1200.0) { Tc = Tn; Oc = Oeil; if (bGround) { Pc = Ground; } FMobaOrdre::Part(EOrdre::Curseur, FMath::RoundToInt32(Oeil.X / 10), &Pc, nullptr, FMath::RoundToInt32(Oeil.Y / 10)); }
		const int32 Rn = MobaOpt::Oui(EOpt::AttaqueAuto) ? 1 : 0; if (Rn != Re || De.Get() != Hero) { Re = Rn; De = Hero; FMobaOrdre::Part(EOrdre::Reglages, Rn); }
	}
 const bool bOverUI = Hud->IsOverUI(Mouse), bClav = MobaOpt::Clavier();

	if (!bEcrit)
	{
		if (!MobaOpt::Oui(EOpt::CibleBascule)) { bChampions = MobaOpt::Tenue(this, ETouche::ChampionsSeuls); }
		else if (MobaOpt::Appuie(this, ETouche::ChampionsSeuls)) { bChampions = !bChampions; Say(bChampions ? TEXT("Champions seulement") : TEXT("Toutes les cibles")); }
	}
	FVector O, D; AMobaUnit* Sous = nullptr;
	if (!bOverUI && DeprojectMousePositionToWorld(O, D)) { Sous = G->UnitUnderCursor(O, D, true, bChampions); }
	if (Sous == Hero && G->Terres) { Sous = nullptr; }
	if (Moba::Essai())      // essai : la souris reste sur le sbire, la tour ou l'allie le plus proche
	{
		static FString Po; static const bool bPo = FParse::Value(FCommandLine::Get(), TEXT("MobaPointe="), Po);
		if (bPo) { Sous = nullptr; double BD = 1e12; for (AMobaUnit* U : G->Units) { if (!IsValid(U) || U->bDead || U->IsHidden() || (Po == TEXT("sbire") ? U->Kind != EMobaKind::Minion || U->Team == Hero->Team : Po == TEXT("tour") ? !U->IsStructure() || U->Team == Hero->Team : Po == TEXT("protege") ? !U->bInvulnerable || U->Team == Hero->Team : Po == TEXT("allie") ? U == Hero || U->Team != Hero->Team : true)) { continue; } const double Du = FVector::DistSquared2D(U->GetActorLocation(), Hero->GetActorLocation()); if (Du < BD) { BD = Du; Sous = U; } } }
	}
	static float Lache = 0; static const bool bLache = FParse::Value(FCommandLine::Get(), TEXT("MobaLache="), Lache); if (bLache && Hero->Arme() && Hero->ResteElan() <= Lache) { UE_LOG(LogMoba, Display, TEXT("LACHE a %.3f"), Hero->ResteElan()); Hero->OrderMove(Hero->Ground() + Hero->GetActorForwardVector() * -60); }      // essai : un pas en arriere quand il reste ce temps d'elan
	Survole(Sous, Aiming == 5 && bGround && !bOverUI && !Hero->bDead ? CibleAttaque(Ground) : nullptr);
	if (G->Terres) { FMobaVisee V; if (!bOverUI && !Sous && Aiming < 0 && DeprojectMousePositionToWorld(O, D)) { V = G->Terres->Vise(O, D); } G->Terres->Survolee = V; }
	const AMobaShop* Shop = nullptr;
	const bool bRay = !bOverUI && Aiming < 0 && !Hovered.IsValid() && DeprojectMousePositionToWorld(O, D);
	for (AMobaShop* Sh : G->Shops) { if (Sh) { Sh->bHover = bRay && Sh->Team == Hero->Team && Sh->UnderCursor(O, D); if (Sh->bHover) { Shop = Sh; } } }
	const EMouseCursor::Type Cu = Curseur(Shop || (G->Terres && (G->Terres->Survolee.Sorte || G->Terres->bDemonte)));
	if (Moba::Essai() && Cu != CurrentMouseCursor) { static const TCHAR* Nom[] = { TEXT("fleche"), TEXT("epee"), TEXT("mode"), TEXT("or"), TEXT("grise"), TEXT("agir"), TEXT("mire") }; const int32 k = Cu == EMouseCursor::Hand ? 1 : Cu == EMouseCursor::GrabHand ? 2 : Cu == EMouseCursor::GrabHandClosed ? 3 : Cu == EMouseCursor::SlashedCircle ? 4 : Cu == EMouseCursor::CardinalCross ? 5 : Cu == EMouseCursor::Crosshairs ? 6 : 0; const AMobaUnit* U = Cerne.Get(); UE_LOG(LogMoba, Display, TEXT("CURSEUR %s sur %s, pv %.0f, coup %.0f"), Nom[k], U ? *U->DisplayName : TEXT("-"), U ? U->HP : 0.f, U ? Hero->CoupPrevu(U) : 0.f); }
	CurrentMouseCursor = Cu;

	// --- Interface ---
	bScoreboard = bForceScore || (!bEcrit && MobaOpt::Tenue(this, ETouche::Scores)); bStats = bForceStats || (!bEcrit && MobaOpt::Tenue(this, ETouche::Stats));
	if (!bEcrit && MobaOpt::Appuie(this, ETouche::Boutique)) { if (!G->Nuee() && (!G->Survie || bShopOpen || G->Survie->EtalPres(Hero) >= 0)) { bShopOpen = !bShopOpen; } }
	if (!IsInputKeyDown(EKeys::LeftMouseButton)) { if (bMapDrag) { bMapDrag = false; if (bCamLocked && MobaOpt::Num(EOpt::CamMode) != 2) { CenterOnHero(); } } }
	else if (bMapDrag && !WasInputKeyJustPressed(EKeys::LeftMouseButton)) { Hud->GlisseCarte(Mouse); }
	if (!bEcrit && MobaOpt::Appuie(this, ETouche::Verrou)) { BasculeCam(); }

	// --- Souris ---
	bool bPrisG = false, bPrisD = false;
	if (WasInputKeyJustPressed(EKeys::LeftMouseButton))
	{
		bPrisG = true;
		if (Hud->HandleClick(Mouse, false)) {}
		else if (G->Terres && (G->Terres->PoseSlot >= 0 || G->Terres->bDemonte)) { PoseEn = FIntPoint(INT32_MAX, 0); PoseTerres(Ground, bGround, bOverUI); }
		else if (Shop) { bShopOpen = true; Moba::Sound2D(this, TEXT("U_boutique"), 0.5f); }
		else if (Aiming >= 0) { if (Tenu < 0 && bGround) { Confirme(Ground); } }
		else if (bClav) { bPrisG = false; }
		else if (MobaOpt::Oui(EOpt::GaucheAttaque) && bGround) { AttaqueVers(Ground); }
		else { Selected = Hovered.Get() != Hero ? Hovered.Get() : nullptr; if (Selected.IsValid()) { UE_LOG(LogMoba, Display, TEXT("CIBLE %s"), *Selected->DisplayName); } }
	}
	else if (G->Terres && IsInputKeyDown(EKeys::LeftMouseButton) && !bOverUI && G->Terres->PoseSlot >= 0) { PoseTerres(Ground, bGround, bOverUI); }      // bouton tenu : les murs se suivent
	if (G->Terres) { G->Terres->MontrePose(Ground, bGround && !bOverUI); }
	if (WasInputKeyJustPressed(EKeys::RightMouseButton))
	{
		HoldT = 0;
		if (Hud->HandleClick(Mouse, true)) { bPrisD = true; }
		else if (G->Terres && (G->Terres->PoseSlot >= 0 || G->Terres->bDemonte)) { G->Terres->PoseSlot = -1; G->Terres->bDemonte = false; bPrisD = true; HoldT = -1e9f; }
		else if (Aiming >= 0) { Aiming = Tenu = -1; bPrisD = true; HoldT = -1e9f; }
		else if (bClav) {}
		else if (Shop) { bShopOpen = true; Moba::Sound2D(this, TEXT("U_boutique"), 0.5f); if (!Hero->bDead && !Hero->InFountain()) { Hero->CancelRecall(); Hero->OrderMove(Hero->Home); } }
		else if (bGround && MobaOpt::Appuie(this, ETouche::AttaqueClic)) { AttaqueVers(Ground); HoldT = -1e9f; }
		else if (bGround) { bShopOpen = false; RightClick(Ground, true); }
	}
	else if (!bClav && IsInputKeyDown(EKeys::RightMouseButton) && bGround && !bOverUI)
	{
		HoldT += Dt;
		if (HoldT > 0.25f && !bShopOpen) { HoldT = 0.12f; RightClick(Ground, false); }
	}

	// --- Clavier ---
	if (!bEcrit)
	{
		static const ETouche Sorts[13] = { ETouche::SortQ, ETouche::SortW, ETouche::SortE, ETouche::SortR, ETouche::InvoD, ETouche::InvoF, ETouche::Objet, ETouche::Objet2, ETouche::Objet3, ETouche::Objet4, ETouche::Objet5, ETouche::Objet6, ETouche::Balise }, Niveaux[4] = { ETouche::NiveauQ, ETouche::NiveauW, ETouche::NiveauE, ETouche::NiveauR };
		static const EOpt Vites[13] = { EOpt::RapideQ, EOpt::RapideW, EOpt::RapideE, EOpt::RapideR, EOpt::RapideD, EOpt::RapideF, EOpt::RapideO1, EOpt::RapideO2, EOpt::RapideO3, EOpt::RapideO4, EOpt::RapideO5, EOpt::RapideO6, EOpt::RapideO7 };
		const uint8 M = MobaOpt::Mods(this);
		for (int32 i = 0; i < 13; ++i)
		{
			if (i < 4 && MobaOpt::Appuie(this, Niveaux[i])) { if (Hero->RankUp(i)) { Moba::Sound2D(this, TEXT("U_rang"), 0.35f); } continue; }
			const FMobaCombo& C = MobaOpt::Combo(Sorts[i]);
			if (!C.Key.IsValid() || !WasInputKeyJustPressed(C.Key) || (M & C.Mods) != C.Mods || (C.Key == EKeys::LeftMouseButton && bPrisG) || (C.Key == EKeys::RightMouseButton && bPrisD)) { continue; }
			uint8 Plus = M & ~C.Mods; if (C.Key == EKeys::LeftShift || C.Key == EKeys::RightShift) { Plus &= ~4; } if (C.Key == EKeys::LeftAlt || C.Key == EKeys::RightAlt) { Plus &= ~2; }
			if (Plus & 1) { continue; } if (G->Terres && i >= 6) { if (i < 12) { BarreTerres(i - 6); } else { Demonte(); } continue; }
			// Maj : lancement rapide pour cette fois ; Alt : sur soi
			const bool bRapide = MobaOpt::Oui(Vites[i]) || bClav; TenuKey = C.Key;
			PressSlot(i < 4 ? i : (i < 6 ? 6 + i : 14 + i), Ground, bRapide || (Plus & 4), bRapide && !(Plus & 4) && MobaOpt::Oui(EOpt::AvecIndicateur), (Plus & 2) != 0);
		}
		if (Tenu >= 0 && !IsInputKeyDown(TenuKey)) { const int32 S = Tenu; Aiming = Tenu = -1; Fire(S, Ground); }
		if (MobaOpt::Appuie(this, ETouche::AttaqueMouv)) { if (Aiming == 5) { Aiming = -1; } else { Aiming = 5; Tenu = -1; } }
		if (MobaOpt::Appuie(this, ETouche::AttaqueClic) && MobaOpt::Combo(ETouche::AttaqueClic).Key != EKeys::RightMouseButton && bGround) { AttaqueVers(Ground); }
		if (MobaOpt::Appuie(this, ETouche::Stop)) { Aiming = Tenu = ApprocheS = -1; Hero->CancelRecall(); Hero->OrderStop(); Hero->bAuRepos = true; FMobaOrdre::Part(EOrdre::Stop, 1); }
		{ const bool bTe = MobaOpt::Tenue(this, ETouche::Tenir); if (bTe != Hero->bTenu) { Hero->bTenu = bTe; FMobaOrdre::Part(EOrdre::Tenir, bTe); } }
		if (MobaOpt::Appuie(this, ETouche::Rappel)) { Hero->StartRecall(); }
		if (bClav) { Clavier(Ground, bPrisG, Dt); }
	}
	// Sort vise trop loin : lance des que la portee est atteinte, abandonne au premier autre ordre
	if (ApprocheS >= 0)
	{
		if (Hero->bDead || Hero->Order != EMobaOrder::Move) { ApprocheS = -1; }
		else if (FVector::Dist2D(Hero->GetActorLocation(), ApprocheP) <= Hero->Sort(ApprocheS).Range) { const int32 S = ApprocheS; ApprocheS = -1; Hero->OrderStop(); Hero->CastSpell(S, ApprocheP); }
	}

	if (Hero->bDead) { Aiming = Tenu = -1; }
	UpdateIndicators(Ground);
	if (bMolette) { /* la molette a fait defiler une liste */ }
	else if (G->Terres && G->Terres->PoseSlot >= 0) { int32& Ca = G->Terres->PoseCap; if (WasInputKeyJustPressed(EKeys::MouseScrollUp)) { Ca = (Ca + 1) & 3; } if (WasInputKeyJustPressed(EKeys::MouseScrollDown)) { Ca = (Ca + 3) & 3; } }
	else if (MobaOpt::Oui(EOpt::CamMolette) && !bOverUI)
	{
		if (AMobaCameraPawn* C = Cast<AMobaCameraPawn>(GetPawn()))
		{
			if (WasInputKeyJustPressed(EKeys::MouseScrollUp)) { C->WantDist = FMath::Clamp(C->WantDist - 140, 1500.f, 3100.f); }
			if (WasInputKeyJustPressed(EKeys::MouseScrollDown)) { C->WantDist = FMath::Clamp(C->WantDist + 140, 1500.f, 3100.f); }
		}
	}
	UpdateCamera(Dt, bEcrit);
}

/** Deplacement au clavier : on marche tant que la touche est tenue, et l'attaque part entre deux pas. */
void AMobaPlayerController::Clavier(const FVector& P, bool bPris, float Dt)
{
	auto T = [this](ETouche K) { return MobaOpt::Tenue(this, K) ? 1.f : 0.f; };
	const FVector2D D(T(ETouche::Droite) - T(ETouche::Gauche), T(ETouche::Bas) - T(ETouche::Haut));
	if (Hero->bDead) { bMarche = false; return; }
	const bool bFrappe = !bPris && Aiming < 0 && MobaOpt::Tenue(this, ETouche::AttaqueCurs);
	if (bFrappe && Hero->PretAFrapper() && !Hero->Arme())
	{
		if (AMobaUnit* U = PresDuCurseur(P, 10)) { Hero->CancelRecall(); Hero->OrderAttack(U); return; }
		if (D.IsNearlyZero() && MobaOpt::Appuie(this, ETouche::AttaqueCurs)) { AttaqueVers(P); return; }
	}
	if (!D.IsNearlyZero())
	{
		MarcheT -= Dt; if (Hero->Arme() || MarcheT > 0) { return; }
		MarcheT = 0.07f; bMarche = true; FVector N; const FVector2D V = D.GetSafeNormal() * 280;
		if (Moba::ProjectToNav(this, Hero->Ground() + FVector(V.X, V.Y, 0), N, 260)) { Hero->CancelRecall(); Hero->OrderMove(N); }
	}
	else if (bMarche) { bMarche = false; MarcheT = 0; if (Hero->Order == EMobaOrder::Move) { Hero->OrderStop(); } }
}

/** Ennemi a portee le plus proche du curseur. */
AMobaUnit* AMobaPlayerController::PresDuCurseur(const FVector& P, float Marge) const
{
	const AMobaGameMode* G = AMobaGameMode::Get(this); AMobaUnit* Best = nullptr; float BD = 1e9f;
	for (AMobaUnit* U : G->Units)
	{
		if (!IsValid(U) || U->Paisible() || U->Team == Hero->Team || !U->CanBeTargetedBy(Hero) || (bChampions && !U->IsHero()) || Hero->EdgeDist(U) > Hero->Portee(U) + Marge) { continue; }
		const float D = FVector::Dist2D(U->GetActorLocation(), P) - U->Radius(); if (D < BD) { BD = D; Best = U; }
	}
	return Best;
}

void AMobaPlayerController::RightClick(const FVector& P, bool bFirst)
{
	if (Hero->bDead) { return; }
	if (AMobaGameMode* G = AMobaGameMode::Get(this); G && G->Survie && (!Hovered.IsValid() || Hovered->Team == Hero->Team || Hero->Vol > 0)) { if (Hero->Vol == 0) { Hero->CancelRecall(); } if (G->Survie->Clic(Hero, P, bFirst)) { ApprocheS = -1; return; } }
	ApprocheS = -1; Hero->CancelRecall();
	AMobaUnit* U = Hovered.Get();
	if (AMobaGameMode* G = AMobaGameMode::Get(this); G && G->Terres)
	{
		// Une bete : la soigner si l'on a de quoi, sinon la chasser. Le reste du decor se travaille.
		if (const AMobaSauvage* X = Cast<AMobaSauvage>(U); X && X->Paisible()) { const FMobaHabitant* B = G->Terres->Moi(); const int32 Ma = GTerreBetes[X->Genre].Mange; if (X->bAmie || (B && Ma >= 0 && AMobaTerres::Compte(*B, Ma) > 0)) { if (bFirst) { FMobaVisee V; V.Sorte = EVise::Bete; V.Id = X->BeteId; V.T = FMobaMonde::Case(X->GetActorLocation()); G->Terres->Clic(Hero, V, true); } return; } }
		else if (!U || U->Team == Hero->Team) { if (G->Terres->Clic(Hero, G->Terres->Survolee, bFirst)) { return; } }
	}
	if (bFirst && Hero->PrendLanterne(P)) { return; }
	if (AMobaGameMode* G = AMobaGameMode::Get(this); G && G->Nuee()) { U = nullptr; }      // la foule est partout : un clic droit fait toujours marcher
	if (U && U->Team != Hero->Team)
	{
		if (U->bInvulnerable) { if (bFirst) { Say(TEXT("Ce bâtiment est protégé : détruisez d'abord la tour précédente")); } return; }
		if (bFirst) { if (MobaOpt::Oui(EOpt::CadreCible)) { Selected = U; } Hero->OrderAttack(U); MobaSon::Ordre(Hero, U->IsHero()); MobaFlux::Clic(this, U->GetActorLocation(), FLinearColor(1, 0.13f, 0.07f), U->Radius() * 1.25f + 12); }
		return;
	}
	if (!bFirst && Hero->Order == EMobaOrder::Attack && Hero->OrderTarget.IsValid() && !Hero->OrderTarget->bDead) { return; }      // bouton tenu : la cible tombee, on reprend la marche
	FVector N; if (!Moba::ProjectToNav(this, P, N, 1500)) { return; }
	Hero->OrderMove(N);
	if (bFirst) { MobaSon::Ordre(Hero, false); MobaFlux::Clic(this, N, FLinearColor(0.35f, 1.0f, 0.55f), 46); }
}

/** Mode survie : la case choisie sert tout de suite, ou se pose au prochain clic. */
void AMobaPlayerController::BarreTerres(int32 i)
{
	AMobaGameMode* G = AMobaGameMode::Get(this); if (!G || !G->Terres || !Hero || Hero->bDead) { return; } AMobaTerres* T = G->Terres; const FMobaHabitant* B = T->Moi(); if (!B || i < 0 || i >= FMobaHabitant::NbSac) { return; } if (i < 6) { BarreSel = i; } T->bDemonte = false; Aiming = Tenu = -1;
	if (B->Sac[i].Vide()) { T->PoseSlot = -1; return; } const FMobaTerreObjet& O = GTerreObjets[B->Sac[i].O]; if (O.Pose >= 0) { T->PoseSlot = T->PoseSlot == i ? -1 : i; return; } T->PoseSlot = -1; FVector P = Hero->GetActorLocation(); CursorGround(P); T->Fait(Hero, EFait::Utilise, i, 0, &P);
}
void AMobaPlayerController::Demonte() { AMobaGameMode* G = AMobaGameMode::Get(this); if (G && G->Terres) { G->Terres->PoseSlot = -1; G->Terres->bDemonte = !G->Terres->bDemonte; } }
bool AMobaPlayerController::PoseTerres(const FVector& P, bool bGround, bool bOverUI)
{
	AMobaGameMode* G = AMobaGameMode::Get(this); AMobaTerres* T = G ? G->Terres.Get() : nullptr; if (!T || !bGround || bOverUI) { return false; }
	if (T->bDemonte) { if (T->Survolee.Sorte == EVise::Piece) { T->Fait(Hero, EFait::Demonte, 0, T->Survolee.Id); } return true; }
	const FMobaHabitant* B = T->Moi(); if (!B || T->PoseSlot < 0 || B->Sac[T->PoseSlot].Vide()) { T->PoseSlot = -1; return false; } const int32 Ge = GTerreObjets[B->Sac[T->PoseSlot].O].Pose; if (Ge < 0) { return false; } const FIntPoint C = T->CasePose(P, Ge, T->PoseCap); if (C == PoseEn) { return true; } const bool bPremier = PoseEn.X == INT32_MAX; PoseEn = C; const FVector Q = FMobaMonde::Milieu(C); if (!bPremier && !T->M->PeutPoser(Ge, C, T->PoseCap)) { return true; } T->Fait(Hero, EFait::Pose, T->PoseSlot, T->PoseCap, &Q); if (B->Sac[T->PoseSlot].Vide()) { T->PoseSlot = -1; } return true;
}

/** Clic sur la barre : la visee attend un second clic sur le terrain. */
void AMobaPlayerController::ClicSort(int32 S) { if (Hero && !Hero->bDead) { PressSlot(S, Hero->GetActorLocation() + Hero->GetActorForwardVector() * 300, false, false, false); } }

void AMobaPlayerController::OrdreCarte(const FVector& P)
{
	FVector N; if (Hero->bDead || !Moba::ProjectToNav(this, P, N, 1500)) { return; }
	if (AMobaGameMode* G = AMobaGameMode::Get(this); G && G->Survie && Hero->Vol > 0) { G->Survie->Clic(Hero, N, true); return; }
	ApprocheS = -1; Hero->CancelRecall(); Hero->OrderMove(N);
}

/** Avancer en attaquant : la cible est celle du curseur, ou la plus proche de lui (reglage), sinon la plus proche du champion. */
void AMobaPlayerController::AttaqueVers(const FVector& P)
{
	if (Hero->bDead) { return; }
	ApprocheS = -1; Hero->CancelRecall();
	AMobaUnit* U = Hovered.Get();
	if (U && U->Team != Hero->Team && U->CanBeTargetedBy(Hero)) { Hero->OrderAttack(U); MobaSon::Ordre(Hero, U->IsHero()); MobaFlux::Clic(this, U->GetActorLocation(), FLinearColor(1, 0.13f, 0.07f), U->Radius() * 1.25f + 12); return; }
	FVector N; if (!Moba::ProjectToNav(this, P, N, 1500)) { return; }
	AMobaUnit* Pres = MobaOpt::Oui(EOpt::AttaqueCurseur) ? PresDuCurseur(P, 250) : nullptr; Hero->OrderAttackMove(N, Pres);
	MobaFlux::Clic(this, N, FLinearColor(1, 0.45f, 0.10f), 50);
}

void AMobaPlayerController::Confirme(const FVector& P)
{
	if (Aiming < 0) { return; }
	const int32 S = Aiming; Aiming = Tenu = -1; Fire(S, P);
}

bool AMobaPlayerController::SansVisee(int32 S) const
{
	if (S >= 20) { const int32 I = Hero->ObjetEn(S - 20); return I < 0 || (Moba::Items()[I].ActifCible == 0 && !Moba::Items()[I].Ef(EEff::BaliseC)); }
	if (S >= 10) { return Moba::Invocateurs()[Hero->Invo[S - 10]].Cible == 0; }
	const EMobaCast T = Hero->Sort(S).Type; return T == EMobaCast::Nova || T == EMobaCast::Buff || T == EMobaCast::Heal || Hero->Sort(S).bBascule;
}

void AMobaPlayerController::Fire(int32 S, const FVector& P)
{
	if (S == 5) { AttaqueVers(P); return; }
	if (S >= 20) { FString Why; if (!Hero->UtiliseObjet(S - 20, P, Hovered.Get(), &Why)) { if (!Why.IsEmpty()) { Say(Why); } } else if (Moba::Essai()) { UE_LOG(LogMoba, Display, TEXT("OBJET %d"), S - 20); } return; }
	if (S >= 10)
	{
		FString Why; AMobaUnit* U = Hovered.Get();
		if (!Hero->CastInvo(S - 10, P, U, &Why) && !Why.IsEmpty()) { Say(Why); }
		return;
	}
	if (Moba::Essai()) { UE_LOG(LogMoba, Display, TEXT("SORT %d"), S); }
	const FMobaAbility& A = Hero->Sort(S);
	if (A.Type == EMobaCast::Ground && !MobaOpt::Oui(EOpt::BorneSort) && FVector::Dist2D(P, Hero->GetActorLocation()) > A.Range && Hero->CanCast(S))
	{
		FVector N; if (Moba::ProjectToNav(this, P, N, 1500)) { Hero->CancelRecall(); Hero->OrderMove(N); ApprocheS = S; ApprocheP = P; } return;
	}
	FString Why; if (!Hero->CastSpell(S, P, Hovered.Get(), &Why) && !Why.IsEmpty()) { Say(Why); }
}

void AMobaPlayerController::PressSlot(int32 S, const FVector& P, bool bVite, bool bIndic, bool bSoi)
{
	if (Tenu >= 0 && Tenu != S) { const int32 T = Tenu; Aiming = Tenu = -1; if (MobaOpt::Oui(EOpt::SortSuivant)) { Fire(T, P); } }
	FString Why;
	if (S < 4 && Hero->Rank[S] <= 0 && MobaOpt::Oui(EOpt::ApprendSort) && Hero->CanRankUp(S)) { Hero->RankUp(S); Moba::Sound2D(this, TEXT("U_rang"), 0.35f); return; }
	if (S < 4 ? !Hero->CanCast(S, &Why) : (S < 20 ? !Hero->CanInvo(S - 10, &Why) : !Hero->PeutObjet(S - 20, &Why))) { if (!Why.IsEmpty()) { Say(Why); } return; }
	if (bSoi) { Aiming = Tenu = -1; Fire(S, Hero->GetActorLocation()); }
	else if (SansVisee(S) || (bVite && !bIndic) || Aiming == S) { Aiming = Tenu = -1; Fire(S, P); }
	else { Aiming = S; Tenu = bVite ? S : -1; if (Moba::Essai()) { UE_LOG(LogMoba, Display, TEXT("VISEE %d"), S); } }
}

void AMobaPlayerController::UpdateIndicators(const FVector& Souris)
{
	Indicator->Hide(); if (Hero->bDead) { return; }
	const FVector H = Hero->GetActorLocation(); FVector P = Souris;
	static int32 Vise = -1; static const bool bVise = FParse::Value(FCommandLine::Get(), TEXT("MobaVise="), Vise); if (bVise) { Aiming = Vise; P = H + FVector(430, 90, 0); }      // essai : visee forcee, pour la photographier
	if ((Aiming == 5 || (bStats && Aiming < 0)) && MobaOpt::Oui(EOpt::PorteeAttaque)) { Indicator->ShowRange(H, Hero->Portee(nullptr) + Hero->Radius()); return; }
	int32 S = Aiming; bool bApercu = false;
	if (S < 0) { const AMobaHUD* Hud = Cast<AMobaHUD>(GetHUD()); if (Hud && Hud->SortSurvol >= 0 && MobaOpt::Oui(EOpt::ApercuSorts)) { S = Hud->SortSurvol; bApercu = true; } }
	if (S < 0 || S == 5) { return; }
	if (S >= 20)
	{
		const int32 I = Hero->ObjetEn(S - 20); if (I < 0) { return; } const FMobaItem& O = Moba::Items()[I]; const bool bPose = O.Rang == 6 || O.Ef(EEff::BaliseC) || I == 54 || O.Ef(EEff::QueteFin); const float R = O.ActifPortee > 0 ? O.ActifPortee : (bPose ? 600.f : 0.f); if (R <= 0 || I == 48) { return; }
		Indicator->ShowRange(H, FMath::Min(R, 2500.f)); if (!bApercu && O.ActifCible != 3) { Indicator->ShowArea(H + FVector(P.X - H.X, P.Y - H.Y, 0).GetClampedToMaxSize(R), O.Ef(EEff::Redemption) ? 550.f : 55.f, FLinearColor(1, 0.85f, 0.35f)); } return;
	}
	if (S >= 10)
	{
		const FMobaInvo& I = Moba::Invocateurs()[Hero->Invo[S - 10]]; if (I.Portee <= 0 || I.Portee > 3000) { return; }
		Indicator->ShowRange(H, I.Portee); if (I.Cible == 1 && !bApercu) { Indicator->ShowArea(H + FVector(P.X - H.X, P.Y - H.Y, 0).GetClampedToMaxSize(I.Portee), 55, FLinearColor(1, 0.85f, 0.35f)); } return;
	}
	const FMobaAbility& A = Hero->Sort(S); const float R = FMath::Min(A.Type == EMobaCast::Nova || A.Type == EMobaCast::Heal ? A.Radius : A.Range, 2500.f);
	if (A.Type == EMobaCast::Buff || R <= 0) { return; }
	FVector Dir = (P - H).GetSafeNormal2D(); if (Dir.IsNearlyZero()) { Dir = FVector::ForwardVector; }
	const bool bLigne = A.Type == EMobaCast::Line && MobaOpt::Oui(EOpt::LigneTir);
	if (!bLigne || bApercu) { Indicator->ShowRange(H, R); }
	if (bApercu) { return; }
	if (A.Type == EMobaCast::Line) { if (bLigne) { Indicator->ShowLine(H, Dir, R, A.Count > 1 ? 190.f : A.Radius, A.Color); } }
	else if (A.Type == EMobaCast::Cone) { Indicator->ShowLine(H, Dir, R, 2 * R * FMath::Tan(FMath::DegreesToRadians(FMath::Min(70.f, A.Angle * 0.5f))) * 0.7f, A.Color); }
	else if (A.Type == EMobaCast::Unit || A.Type == EMobaCast::Ally) { Indicator->ShowArea(P, 70, A.Color); }
	else { const FVector Off = FVector(P.X - H.X, P.Y - H.Y, 0).GetClampedToMaxSize(A.Range); Indicator->ShowArea(H + Off, FMath::Max(50.f, A.Radius), A.Color); }
}

/** Les menus sont peints : la camera attend deja au-dessus de la fontaine, la ou la partie commence. */
void AMobaPlayerController::UpdateMenuCamera(float Dt)
{
	AMobaCameraPawn* C = Cast<AMobaCameraPawn>(GetPawn()); const AMobaGameMode* G = AMobaGameMode::Get(this);
	if (C && G && MenuView != 0) { MenuView = 0; C->SetView(-56, G->Survie ? 4600 : 2500, 0, true); LookAt(G->SelectCamera); }
}

/** Camera : verrouillee (centree, decalee vers l'ennemi ou semi-libre) ou libre ; bords de l'ecran, fleches, bouton du milieu. */
void AMobaPlayerController::UpdateCamera(float Dt, bool bEcrit)
{
	AMobaCameraPawn* C = Cast<AMobaCameraPawn>(GetPawn()); const AMobaGameMode* G = AMobaGameMode::Get(this);
	if (!C || !G) { return; }
	auto T = [&](ETouche K) { return !bEcrit && MobaOpt::Tenue(this, K); };
	const int32 Mode = MobaOpt::Num(EOpt::CamMode); static const bool bEspace = FParse::Param(FCommandLine::Get(), TEXT("MobaEspace")); const bool bCentre = bEspace || T(ETouche::Centre) || T(ETouche::Moi);
	if (Moba::Essai()) { static bool bAvant = false; if (bCentre != bAvant) { bAvant = bCentre; UE_LOG(LogMoba, Display, TEXT("CENTRE %d"), (int32)bCentre); } }
	Hero->bCercle = bCentre && !Hero->bDead && MobaOpt::Oui(EOpt::CercleCentre);
	VuT -= Dt; AMobaHero* Suivi = bCentre ? Hero.Get() : (VuT > 0 ? Vu.Get() : nullptr);
	{ int32 N = 0; for (AMobaHero* A : G->Heroes) { if (A && A->Team == Hero->Team && A != Hero) { static const ETouche Al[4] = { ETouche::Allie1, ETouche::Allie2, ETouche::Allie3, ETouche::Allie4 }; if (N < 4 && T(Al[N])) { Suivi = A; } ++N; } } }

	int32 W = 0, H = 0; GetViewportSize(W, H); float X = -1, Y = -1; const bool bIn = GetMousePosition(X, Y) && W > 0;
	const bool bMilieu = T(ETouche::Glisser); bEclaire = bMilieu && bCamLocked && MobaOpt::Oui(EOpt::CamEclaireur);
	FVector L = C->GetActorLocation();
	const bool bSuit = Suivi || (bCamLocked && Mode != 2 && !Hero->bDead && !bEclaire);
	if (bMapDrag) { PanV = FVector2D::ZeroVector; }
	else if (bSuit)
	{
		const AMobaHero* S = Suivi ? Suivi : Hero.Get(); FVector P = S->GetActorLocation(); PanV = FVector2D::ZeroVector;
		if (!Suivi)
		{
			if (Mode == 0) { P.X += 230 * (Hero->Team == EMobaTeam::Blue ? 1 : -1); }
			const FVector2D Vise = MobaOpt::Oui(EOpt::CamDyn) && bIn ? FVector2D((X / W - 0.5f) * 620, (Y / H - 0.5f) * 460) : FVector2D::ZeroVector;
			Dyn = FMath::Vector2DInterpTo(Dyn, Vise, Dt, 1.5f + MobaOpt::Val(EOpt::CamDynVit) * 0.07f); P.X += Dyn.X; P.Y += Dyn.Y;
		}
		const float Z = FMath::FInterpTo(L.Z, S->FeetZ(), Dt, 6);
		if (Suivi && Suivi != Hero && FVector::Dist2D(L, P) > 900) { LookAt(P); L = C->GetActorLocation(); }
		else { L = FMath::VInterpTo(L, FVector(P.X, P.Y, L.Z), Dt, 14); L.Z = Z; }
		// Dans les airs, la vue prend du recul pour choisir ou descendre
		if (G->Survie) { const bool bAir = Hero->Vol == 1 || Hero->Vol == 2; if (bAir) { L.Z = S->FeetZ(); const float Hau = L.Z - Moba::FloorZ(this, L); C->WantDist = FMath::Lerp(2700.f, 6200.f, FMath::Clamp(Hau / 1500, 0.f, 1.f)); bRecul = true; } else if (bRecul) { bRecul = false; C->WantDist = 2700; } }
	}
	else
	{
		FVector2D Pan(0, 0), Cl(0, 0);
		if (bIn && MobaOpt::Oui(EOpt::CamBords)) { if (X <= 6) { Pan.X = -1; } else if (X >= W - 7) { Pan.X = 1; } if (Y <= 6) { Pan.Y = -1; } else if (Y >= H - 7) { Pan.Y = 1; } }
		if (T(ETouche::CamGauche)) { Cl.X = -1; } if (T(ETouche::CamDroite)) { Cl.X = 1; } if (T(ETouche::CamHaut)) { Cl.Y = -1; } if (T(ETouche::CamBas)) { Cl.Y = 1; }
		const FVector2D Vit = Cl.IsNearlyZero() ? Pan * (400 + MobaOpt::Val(EOpt::CamSouris) * 44) : Cl * (400 + MobaOpt::Val(EOpt::CamClavier) * 44);
		PanV = MobaOpt::Oui(EOpt::CamDouce) ? FMath::Vector2DInterpTo(PanV, Vit, Dt, 6.f) : Vit;
		L += FVector(PanV.X, PanV.Y, 0) * Dt;
		// Glisser : le terrain reste sous le curseur
		if (bMilieu && bIn && (MobaOpt::Oui(EOpt::CamGlisse) || bEclaire))
		{
			const float Cm = C->CurDist * 0.8285f / W; if (bGlisse) { L += FVector((Glisse.X - X) * Cm, (Glisse.Y - Y) * Cm * 1.2f, 0); } Glisse = FVector2D(X, Y);
		}
		// Semi-verrouillee : le champion ne sort jamais de l'ecran
		if (bCamLocked && Mode == 2 && !Hero->bDead) { const FVector P = Hero->GetActorLocation(); const float Mx = C->CurDist * 0.33f, My = C->CurDist * 0.20f; L.X = FMath::Clamp(L.X, P.X - Mx, P.X + Mx); L.Y = FMath::Clamp(L.Y, P.Y - My, P.Y + My); }
		L.Z = FMath::FInterpTo(L.Z, ViewFloor(L), Dt, 3);
	}
	bGlisse = bMilieu;
	const FMobaCarte& Ca = Moba::Carte(); L.X = FMath::Clamp(L.X, Ca.CamMin.X, Ca.CamMax.X); L.Y = FMath::Clamp(L.Y, Ca.CamMin.Y, Ca.CamMax.Y);
	static const bool bPhoto = FString(FCommandLine::Get()).Contains(TEXT("MobaFocus=")); if (G->Epreuve && !bPhoto) { G->Epreuve->CadreVue(L); }
	if (G->Terres) { const FVector P = Hero->GetActorLocation(); L.X = FMath::Clamp(L.X, P.X - 2600, P.X + 2600); L.Y = FMath::Clamp(L.Y, P.Y - 2300, P.Y + 2300); }      // le monde n'existe qu'autour des champions
	C->SetActorLocation(L);
}