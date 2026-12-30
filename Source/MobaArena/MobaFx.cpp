#include "MobaFx.h"
#include "MobaArena.h"
#include "MobaCompagnons.h"
#include "MobaGameMode.h"
#include "MobaHero.h"
#include "MobaParticules.h"
#include "MobaPrevu.h"
#include "MobaUnit.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "Materials/MaterialInstanceDynamic.h"

namespace
{
	UStaticMesh* FxMesh(const FString& Name)
	{
		if (Name == TEXT("Plane")) { return LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Plane.Plane")); }
		if (Name == TEXT("Sphere")) { return LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Sphere.Sphere")); }
		if (Name == TEXT("Cylinder")) { return LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cylinder.Cylinder")); }
		if (UStaticMesh* M = Moba::Mesh(Name)) { return M; }
		return LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Sphere.Sphere"));
	}
	UStaticMeshComponent* MakeMesh(AActor* Owner, FName Name)
	{
		UStaticMeshComponent* M = Owner->CreateDefaultSubobject<UStaticMeshComponent>(Name);
		M->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		M->SetCanEverAffectNavigation(false);
		M->SetCastShadow(false);
		M->bReceivesDecals = false; M->bRenderCustomDepth = true; M->CustomDepthStencilValue = 1;
		return M;
	}
}

// ---------------------------------------------------------------- AMobaFx
AMobaFx::AMobaFx()
{
	PrimaryActorTick.bCanEverTick = true;
	Mesh = MakeMesh(this, TEXT("Mesh"));
	RootComponent = Mesh;
}

AMobaFx* AMobaFx::Spawn(const UObject* Ctx, const FString& MeshName, const FString& MatName, const FVector& Loc, const FRotator& Rot,
	const FVector& From, const FVector& To, const FLinearColor& Color, float InLife, float InOpacity)
{
	UWorld* W = Ctx ? Ctx->GetWorld() : nullptr;
	if (!W) { return nullptr; }
	AMobaFx* F = W->SpawnActor<AMobaFx>(Loc, Rot);
	if (!F) { return nullptr; }
	F->Mesh->SetStaticMesh(FxMesh(MeshName));
	if (UMaterialInterface* M = Moba::Material(MatName))
	{
		F->Mat = UMaterialInstanceDynamic::Create(M, F);
		F->Mat->SetVectorParameterValue(TEXT("Color"), Color);
		F->Mat->SetScalarParameterValue(TEXT("Opacity"), InOpacity);
		F->Mesh->SetMaterial(0, F->Mat);
	}
	F->A = From; F->B = To; F->Life = InLife; F->Opacity = InOpacity;
	F->SetActorScale3D(From);
	return F;
}

void AMobaFx::Tick(float Dt)
{
	Super::Tick(Dt);
	Age += Dt;
	const float T = FMath::Clamp(Age / FMath::Max(0.01f, Life), 0.f, 1.f);
	if (T >= 1.f) { Destroy(); return; }
	const float E = 1.f - FMath::Square(1.f - T);
	SetActorScale3D(FMath::Lerp(A, B, E));
	if (Mat) { Mat->SetScalarParameterValue(TEXT("Opacity"), Opacity * (1.f - T * T)); }
	if (Follow.IsValid()) { SetActorLocation(Follow->GetActorLocation() + FollowOffset); }
	else if (!Velocity.IsZero()) { Velocity.Z -= Gravity * Dt; SetActorLocation(GetActorLocation() + Velocity * Dt); }
	if (Spin != 0) { AddActorWorldRotation(FRotator(0, Spin * Dt, 0)); }
}

float AMobaFx::FloorZ(const UObject* Ctx, const FVector& Loc) { return Moba::FloorZ(Ctx, Loc); }
/** Discret : trait mince, avec cette opacite (0 : cercle d'effet normal). */
void AMobaFx::Ring(const UObject* Ctx, const FVector& Loc, float R, const FLinearColor& Color, float InLife, float Discret)
{
	if (FMobaCapte::Prend(EEvt::Cercle, 0, Loc, FVector::ZeroVector, Color, R, InLife, Discret)) { return; }
	const float S = R * 2.f / 100.f, D = Discret > 0 ? 0.88f : 0.60f;
	AMobaFx* F = Spawn(Ctx, TEXT("Plane"), TEXT("M_FxRing"), FVector(Loc.X, Loc.Y, 9 + FloorZ(Ctx, Loc)), FRotator::ZeroRotator, FVector(S * D, S * D, 1), FVector(S, S, 1), Color, InLife, Discret > 0 ? Discret * 0.8f : 0.45f);
	if (F && F->Mat && Discret > 0) { F->Mat->SetScalarParameterValue(TEXT("Thin"), 1.f); }
}
void AMobaFx::Sphere(const UObject* Ctx, const FVector& Loc, float R, const FLinearColor& Color, float InLife)
{
	MobaFlux::Impact(Ctx, 0, Loc, FVector::ZeroVector, Color, R / 60.f);
}
void AMobaFx::Spark(const UObject* Ctx, const FVector& Loc, const FLinearColor& Color, float Scale) { MobaFlux::Impact(Ctx, 0, Loc, FVector::ZeroVector, Color, Scale * 0.75f); }
void AMobaFx::Burst(const UObject* Ctx, const FVector& Loc, float R, const FLinearColor& Color) { MobaFlux::Onde(Ctx, 0, Loc, R, Color); }
void AMobaFx::Column(const UObject* Ctx, const FVector& Loc, float R, float H, const FLinearColor& Color, float InLife) { MobaFlux::Colonne(Ctx, Loc, R, H, Color, InLife); }

// ---------------------------------------------------------------- AMobaProjectile
AMobaProjectile::AMobaProjectile()
{
	PrimaryActorTick.bCanEverTick = true;
	Mesh = MakeMesh(this, TEXT("Mesh"));
	RootComponent = Mesh;
}

void AMobaProjectile::SetupMesh(FName MeshName, const FLinearColor& InColor, float Scale)
{
	Color = InColor; Size = Scale; NomModele = MeshName;
	Mesh->SetStaticMesh(FxMesh(MeshName.ToString()));
	const bool bObjet = MeshName.ToString().StartsWith(TEXT("SM_P_")); if (bObjet) { Scale = 1; Size = 1; } if (bAuto) { Scale *= bObjet ? 0.85f : 0.68f; }                 // vrai objet : il garde sa matiere peinte
	if (UMaterialInterface* M = bObjet ? nullptr : Moba::Material(TEXT("M_FxSolid")))
	{
		UMaterialInstanceDynamic* D = UMaterialInstanceDynamic::Create(M, this);
		D->SetVectorParameterValue(TEXT("Color"), bAuto ? InColor * 0.55f : InColor);
		Mesh->SetMaterial(0, D);
	}
	const bool bFuseau = !bObjet && !bAuto && MeshName == FName(TEXT("SM_Bolt")); SetActorScale3D(bFuseau ? FVector(Scale * 0.85f, Scale * 0.42f, Scale * 0.42f) : FVector(bObjet || bAuto ? Scale : Scale * 0.8f));      // un trait de lumiere, pas une feuille
}

void AMobaProjectile::InitHoming(AMobaUnit* Src, AMobaUnit* T, const FMobaHit& H, float InSpeed, FName MeshName, const FLinearColor& InColor, float Scale, float Arc)
{
	Cloche = Arc; Origine = GetActorLocation(); Style = Src ? Src->StyleTir() : 240;
	bHoming = true; Source = Src; Target = T; Team = Src ? Src->Team : EMobaTeam::Blue; Hit = H; Speed = InSpeed; Left = 5000;
	LastTargetLoc = T->GetActorLocation();
	Trajet = FMath::Max(80.f, (float)FVector::Dist2D(Origine, LastTargetLoc));
	if (bAuto) { MobaFlux::TirDepart(this, Style, GetActorLocation(), (LastTargetLoc - GetActorLocation()).GetSafeNormal(), InColor); }
	else if (Style >= 240) { MobaFlux::Depart(this, Style, GetActorLocation(), (LastTargetLoc - GetActorLocation()).GetSafeNormal(), InColor); }
	else if (Src && Src->IsHero()) { MobaFlux::Impact(this, Style, GetActorLocation(), (LastTargetLoc - GetActorLocation()).GetSafeNormal(), InColor, 0.5f); }      // eclair au bout de l'arme
	SetupMesh(MeshName, InColor, Scale);
}

void AMobaProjectile::InitLine(AMobaUnit* Src, const FVector& InDir, const FMobaHit& H, const FMobaAbility& Ab, FName Modele)
{
	bHoming = false; Source = Src; Team = Src->Team; Hit = H; Ability = Ab; Dir = InDir.GetSafeNormal2D(); Speed = Ab.Speed; Left = Ab.Range;
	SetupMesh(Modele.IsNone() ? FName(TEXT("SM_Bolt")) : Modele, Ab.Color, FMath::Clamp(Ab.Radius / 45.f, 1.0f, 3.2f)); Perce = Ab.Perce;
	SetActorRotation(Dir.Rotation());
	Style = Ab.Style;
	MobaFlux::Depart(this, Style, GetActorLocation() + FVector(0, 0, 30), Dir, Ab.Color);
}

void AMobaProjectile::Impact(AMobaUnit* U)
{
	AMobaUnit* S = Source.Get();
	if (Ability.Splash > 0)
	{
		if (AMobaGameMode* G = AMobaGameMode::Get(this))
		{
			for (AMobaUnit* V : G->EnemiesInRadius(Team, U->GetActorLocation(), Ability.Splash))
			{
				if (V == U) { continue; }
				FMobaHit Sec = Hit; Sec.Damage *= 0.6f; Sec.Stun *= 0.5f; Sec.bPull = false; Sec.bZone = true;
				V->TakeHit(S, Sec);
			}
		}
		MobaFlux::Onde(this, Style, U->GetActorLocation(), Ability.Splash, Color);
	}
	U->TakeHit(S, Hit);
	MobaFlux::Impact(this, Style, U->GetActorLocation() + FVector(0, 0, 20), Dir, Color, 1.1f);
	if (!bHoming || !bAuto) { Moba::Sound(this, TEXT("S_Impact"), GetActorLocation(), 0.5f); }
}

void AMobaProjectile::Tick(float Dt)
{
	Super::Tick(Dt);
	const float Step = Speed * Dt; if (Tourne != 0) { Mesh->AddLocalRotation(FRotator(0, Tourne * Dt, 0)); }
	if (Moba::Miroir() && Suivi.bLa)
	{
		float Y = 0; FVector P = Suivi.Ici(Y);
		// Mon champion a un peu d'avance sur les autres : le tir ennemi qui s'en approche se montre la ou il est a la meme heure que lui. Ce qui a l'air esquive l'est
		float Va = 0; if (const AMobaGameMode* G = AMobaGameMode::Get(this); FMobaPrevu::Avance > 0 && !bHoming && Team != EMobaTeam::Blue && G && G->PlayerHero) { Va = FMath::Min(FMobaPrevu::Avance, 0.12f) * FMath::Clamp((1100.f - (float)FVector::Dist2D(P, G->PlayerHero->GetActorLocation())) / 500.f, 0.f, 1.f); }
		AvT = FMath::FInterpConstantTo(AvT, Va, Dt, 0.5f); P += FVector(Suivi.V.X, Suivi.V.Y, 0) * AvT; SetActorLocationAndRotation(P, FRotator(Suivi.V.SizeSquared() > 400 ? Suivi.V.Rotation().Pitch : 0, Y, 0));
	}
	if (Style != 242 && !Moba::Miroir()) { if (AMobaGameMode* G = AMobaGameMode::Get(this)) { if (AMobaZone* Mur = G->MurSur(Team, GetActorLocation(), GetActorLocation() + GetActorForwardVector() * (Step + 10))) { MobaFlux::Impact(this, Mur->Style, GetActorLocation(), -GetActorForwardVector(), Mur->Couleur, 0.9f); Destroy(); return; } } }

	TrailT -= Dt;
	if (TrailT <= 0 && !Moba::Serveur())                                             // trainee : legere pour un sbire, propre au champion pour un sort
	{
		TrailT = bAuto ? 0.035f : (Size > 0.6f ? 0.026f : 0.045f);
		if (bAuto) { MobaFlux::TirVol(this, Style, GetActorLocation(), GetActorForwardVector(), Color); }
		else { MobaFlux::Sillage(this, bHoming && Size < 1 && Style < 240 && Style != 3 && Style != 6 ? 0 : Style, GetActorLocation(), GetActorForwardVector(), Color, FMath::Min(Size, 1.9f)); }
	}

	if (Moba::Miroir()) { return; }
	if (bHoming)
	{
		AMobaUnit* T = Target.Get();
		if (T && !T->bDead) { LastTargetLoc = T->GetActorLocation() + FVector(0, 0, T->IsStructure() ? 60 : 10); }
		const FVector To = LastTargetLoc - GetActorLocation();
		if (Cloche > 0)                                          // tir en cloche : la hauteur suit l'avancee au sol
		{
			const FVector Vers(To.X, To.Y, 0); const float Reste = Vers.Size(); Fait += Step; const float K = FMath::Clamp(Fait / (Fait + Reste), 0.f, 1.f);
			if (Reste > Step + (T ? T->Radius() * 0.6f : 20.f))
			{
				FVector P = GetActorLocation() + Vers / Reste * Step; P.Z = FMath::Lerp((float)Origine.Z, (float)LastTargetLoc.Z, K) + Cloche * Trajet * 4 * K * (1 - K);
				SetActorRotation((P - GetActorLocation()).Rotation()); SetActorLocation(P); Left -= Step; if (Left <= 0) { Destroy(); } return;
			}
		}
		if (Cloche > 0 || To.Size() <= Step + (T ? T->Radius() * 0.6f : 20.f))
		{
			if (T && !T->bDead)
			{
				AMobaUnit* S = Source.Get();
				if (Hit.Damage > 0 || Hit.Suite) { T->TakeHit(S, Hit); } if (Touche) { Touche(this, T); }
				if (bAuto) { MobaFlux::TirChoc(this, Style, LastTargetLoc, GetActorForwardVector(), Color); }
				else { MobaFlux::Impact(this, Style, LastTargetLoc, GetActorForwardVector(), Color, Size > 0.6f ? 0.62f * Size : 0.34f); }
			}
			Destroy(); return;
		}
		SetActorRotation(To.Rotation());
		SetActorLocation(GetActorLocation() + To.GetSafeNormal() * Step);
		Left -= Step; if (Left <= 0) { Destroy(); }
		return;
	}

	if (Avance) { Avance(this, Dt); if (IsActorBeingDestroyed()) { return; } }
	if (Attente > 0 && Left <= 0) { Attente -= Dt; if (Attente > 0) { return; } }
	if (bRevient) { AMobaUnit* S = Source.Get(); if (!S || S->bDead) { Destroy(); return; } const FVector V = S->GetActorLocation() - GetActorLocation(); if (V.Size2D() < Step + 50) { if (Fin) { Fin(this); } Destroy(); return; } Dir = V.GetSafeNormal2D(); Left = 9999; }
	FVector Next = GetActorLocation() + Dir * Step; // le tir suit le relief
	Next.Z = FMath::FInterpTo(Next.Z, Moba::FloorZ(this, Next) + 95.f, Dt, 9.f);
	SetActorLocation(Next);
	Left -= Step;
	if (AMobaGameMode* G = AMobaGameMode::Get(this))
	{
		const bool bGlobal = Ability.Range > 5000;
		for (AMobaUnit* U : G->EnemiesInRadius(Team, GetActorLocation(), Ability.Radius))
		{
			if (U->IsStructure() || ((bGlobal || bHerosSeul) && !U->IsHero()) || Already.Contains(U)) { continue; }
			Already.Add(U);
			Impact(U); if (Touche) { Touche(this, U); }
			if (!Ability.bPierce && --Perce <= 0) { if (Fin) { Fin(this); } Destroy(); return; }
		}
		if (Croise) { for (AMobaHero* H : G->Heroes) { if (H && !H->bDead && H->Team == Team && H != Source.Get() && !Already.Contains(H) && FVector::Dist2D(H->GetActorLocation(), GetActorLocation()) < Ability.Radius + H->Radius()) { Already.Add(H); Croise(this, H); } } }
	}
	if (Left <= 0 && Attente <= 0) { if (bRetour && !bRevient) { bRevient = true; Already.Reset(); if (Demi) { Demi(this); } return; } if (Fin) { Fin(this); } Destroy(); }
}

// ---------------------------------------------------------------- AMobaArea
AMobaArea::AMobaArea()
{
	PrimaryActorTick.bCanEverTick = true;
	RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
	Telegraph = MakeMesh(this, TEXT("Telegraph")); Telegraph->SetupAttachment(RootComponent);
	Falling = MakeMesh(this, TEXT("Falling")); Falling->SetupAttachment(RootComponent);
}

void AMobaArea::Init(AMobaUnit* Src, const FMobaAbility& Ab, const FMobaHit& InHit)
{
	Source = Src; Team = Src ? Src->Team : EMobaTeam::Neutral; Ability = Ab; Hit = InHit;
	Telegraph->SetStaticMesh(FxMesh(TEXT("Plane")));
	Telegraph->SetRelativeLocation(FVector(0, 0, 8));
	Telegraph->SetRelativeScale3D(FVector(Ab.Radius * 2 / 100, Ab.Radius * 2 / 100, 1));
	if (UMaterialInterface* M = Moba::Material(TEXT("M_FxRing")))
	{
		Mat = UMaterialInstanceDynamic::Create(M, this);
		Mat->SetVectorParameterValue(TEXT("Color"), Ab.Color);
		Mat->SetScalarParameterValue(TEXT("Fill"), 0.03f); Mat->SetScalarParameterValue(TEXT("Opacity"), 0.58f);
		Telegraph->SetMaterial(0, Mat);
	}
	// Ce qui tombe : l'objet du champion quand il en a un, rien quand le sort sort du sol, sinon un eclat
	const TCHAR* Objet = nullptr; bool bDuSol = false;
	switch (Ab.Style * 10 - 10 + InHit.Sort)
	{
	case 370: case 371: case 373: Objet = TEXT("SM_P_BombeArtif"); break;
	case 443: Objet = TEXT("SM_P_Boulet"); break;
	case 880: Objet = TEXT("SM_P_BulleEau"); break;
	case 733: Objet = TEXT("SM_P_Fut"); break;
	case 401: case 802: case 860: case 863: bDuSol = true; break;
	}
	UStaticMesh* Mo = Objet ? Moba::Mesh(Objet) : nullptr; Falling->SetVisibility(!bDuSol);
	Falling->SetStaticMesh(Mo ? Mo : FxMesh(TEXT("SM_Shard"))); const float Gr = Mo ? FMath::Clamp(Ab.Radius * 0.55f / FMath::Max(10.0, Mo->GetBounds().BoxExtent.GetMax()), 0.6, 3.0) : FMath::Clamp(Ab.Radius / 110.f, 0.6f, 2.3f);
	Falling->SetRelativeScale3D(FVector(Gr));
	if (Mo) { for (int32 i = 0; i < Falling->GetNumMaterials(); ++i) { if (UMaterialInstanceDynamic* D = Falling->CreateDynamicMaterialInstance(i)) { D->SetVectorParameterValue(TEXT("TeamColor"), Moba::TeamColor(Team)); D->SetVectorParameterValue(TEXT("Accent"), Ab.Color); } } }
	else if (UMaterialInterface* M = Moba::Material(TEXT("M_FxSolid")))
	{
		UMaterialInstanceDynamic* D = UMaterialInstanceDynamic::Create(M, this);
		D->SetVectorParameterValue(TEXT("Color"), Ab.Color);
		Falling->SetMaterial(0, D);
	}
	Falling->SetRelativeLocation(FVector(0, 0, 1600));
}

void AMobaArea::Tick(float Dt)
{
	Super::Tick(Dt);
	Age += Dt;
	const float Du = FMath::Max(0.05f, Ability.Delay), T = FMath::Clamp((Age + AvT) / Du, 0.f, 1.f);      // AvT : chez un joueur en ligne, le cercle ennemi se remplit a l'heure de son champion
	if (Mat) { Mat->SetScalarParameterValue(TEXT("Fill"), 0.02f + 0.055f * T); }
	Falling->SetRelativeLocation(FVector((1 - T) * -500, 0, 1600 * (1 - T * T)));
	Falling->AddLocalRotation(FRotator(200 * Dt, 400 * Dt, 0));
	FluxT -= Dt;
	if (FluxT <= 0 && !Moba::Serveur())
	{
		FluxT = 0.03f;
		MobaFlux::Prepare(this, Ability.Style, GetActorLocation(), Ability.Radius, Ability.Color, T);
		MobaFlux::Sillage(this, Ability.Style, Falling->GetComponentLocation(), FVector(0.3f, 0, -0.95f), Ability.Color, FMath::Clamp(Ability.Radius / 130.f, 0.9f, 2.4f));
	}
	if (Age >= Du) { if (!Moba::Miroir()) { Explode(); } Destroy(); }
}

void AMobaArea::Explode()
{
	AMobaGameMode* G = AMobaGameMode::Get(this);
	if (!G) { return; }
	for (AMobaUnit* U : G->EnemiesInRadius(Team, GetActorLocation(), Ability.Radius)) { U->TakeHit(Source.Get(), Hit); }
	MobaFlux::Onde(this, Ability.Style, GetActorLocation(), Ability.Radius, Ability.Color, Ability.Radius > 300);
	Moba::Sound(this, Ability.Radius > 350 ? TEXT("S_Boom") : TEXT("S_Impact"), GetActorLocation(), 0.8f);
	if (Ability.Radius > 350) { G->ShakeCamera(GetActorLocation(), 1.f); }
}
