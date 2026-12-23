#include "MobaCompagnons.h"
#include "MobaMods.h"
#include "MobaBeteAnim.h"
#include "MobaArena.h"
#include "MobaFx.h"
#include "MobaGameMode.h"
#include "MobaHero.h"
#include "MobaParticules.h"
#include "Animation/AnimInstance.h"
#include "Components/CapsuleComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Animation/AnimInstance.h"
#include "Animation/AnimSequence.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Materials/MaterialInstanceDynamic.h"

// =====================================================================================
//  Zones, pieges et murs
// =====================================================================================
AMobaZone::AMobaZone()
{
	PrimaryActorTick.bCanEverTick = true;
	RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Racine"));
	auto Fait = [this](const TCHAR* N) { UStaticMeshComponent* M = CreateDefaultSubobject<UStaticMeshComponent>(N); M->SetupAttachment(RootComponent); M->SetCollisionEnabled(ECollisionEnabled::NoCollision); M->SetCanEverAffectNavigation(false); M->bRenderCustomDepth = true; M->CustomDepthStencilValue = 1; return M; };
	Modele = Fait(TEXT("Modele")); Trait = Fait(TEXT("Trait")); Trait->SetCastShadow(false); Trait->bReceivesDecals = false;
}

AMobaZone* AMobaZone::Pose(AMobaUnit* Src, const FVector& At, float R, float Duree, const FLinearColor& C, const TCHAR* Mod, float Echelle, float Lacet)
{
	UWorld* W = Src ? Src->GetWorld() : nullptr; if (!W) { return nullptr; }
	AMobaZone* Z = W->SpawnActor<AMobaZone>(FVector(At.X, At.Y, Moba::FloorZ(Src, At)), FRotator(0, Lacet, 0)); if (!Z) { return nullptr; }
	Z->Source = Src; Z->Team = Src->Team; Z->Rayon = R; Z->Reste = Duree; Z->Couleur = C; Z->Style = Src->StyleTir();
	Z->Monte(Mod, Echelle);
	if (AMobaGameMode* G = AMobaGameMode::Get(Z)) { G->Zones.Add(Z); }
	return Z;
}

void AMobaZone::Monte(const TCHAR* Mod, float Echelle)
{
	if (Mod)
	{
		UStaticMesh* M = Moba::Mesh(Mod); Modele->SetStaticMesh(M); Modele->SetRelativeScale3D(FVector(Echelle));
		for (int32 i = 0; i < Modele->GetNumMaterials(); ++i) { if (UMaterialInstanceDynamic* D = Modele->CreateDynamicMaterialInstance(i)) { D->SetVectorParameterValue(TEXT("TeamColor"), Moba::TeamColor(Team)); D->SetVectorParameterValue(TEXT("Accent"), Couleur); } }
	}
	if (Rayon > 60)
	{
		Trait->SetStaticMesh(LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Plane.Plane"))); Trait->SetRelativeLocation(FVector(0, 0, 8)); Trait->SetRelativeScale3D(FVector(Rayon * 2 / 100, Rayon * 2 / 100, 1));
		if (UMaterialInterface* M = Moba::Material(TEXT("M_FxRing"))) { TraitMat = UMaterialInstanceDynamic::Create(M, this); TraitMat->SetVectorParameterValue(TEXT("Color"), Couleur); TraitMat->SetScalarParameterValue(TEXT("Fill"), 0.030f * FMath::Clamp(450.f / Rayon, 0.35f, 1.f)); TraitMat->SetScalarParameterValue(TEXT("Thin"), (0.075f - FMath::Clamp(4.5f / Rayon, 0.004f, 0.07f)) / 0.059f);      // trait fin, quelle que soit la taille
		 TraitMat->SetScalarParameterValue(TEXT("Opacity"), 0.42f); Trait->SetMaterial(0, TraitMat); }
	}
}

void AMobaZone::EndPlay(const EEndPlayReason::Type Reason) { if (AMobaGameMode* G = AMobaGameMode::Get(this)) { G->Zones.Remove(this); } Super::EndPlay(Reason); }

/** Le segment A-B croise-t-il le mur ? */
bool AMobaZone::Coupe(const FVector& A, const FVector& B) const
{
	const FVector2D C(GetActorLocation()), P(A), Q(B), U(Axe.X, Axe.Y), N(-Axe.Y, Axe.X); const double Da = FVector2D::DotProduct(P - C, N), Db = FVector2D::DotProduct(Q - C, N);
	if ((Da > 0) == (Db > 0) && FMath::Min(FMath::Abs(Da), FMath::Abs(Db)) > 25) { return false; }
	const double K = FMath::Abs(Da - Db) > 1e-3 ? FMath::Clamp(Da / (Da - Db), 0.0, 1.0) : 0.5; return FMath::Abs(FVector2D::DotProduct(P + (Q - P) * K - C, U)) < DemiLong;
}

void AMobaZone::Tick(float Dt)
{
	Super::Tick(Dt);
	AMobaGameMode* G = AMobaGameMode::Get(this); if (!G || !G->IsPlaying()) { return; }
	Age += Dt; Reste -= Dt; VuT = FMath::Max(0.f, VuT - Dt);
	if (Moba::Miroir())                                          // posee et retiree par le serveur : ici on ne fait que la montrer
	{
		if (Suivi.bLa) { float Y = 0; const FVector P = Suivi.Ici(Y); SetActorLocationAndRotation(P, FRotator(0, Y, 0)); }
		if (Tourne != 0) { Modele->AddLocalRotation(FRotator(0, Tourne * Dt, 0)); } if (Hauteur != 0) { Modele->SetRelativeLocation(FVector(0, 0, Hauteur + 6 * FMath::Sin(Age * 2.4f))); }
		if (bEffets && !IsHidden() && Rayon > 90 && (FluxT -= Dt) <= 0) { FluxT = 0.12f; MobaFlux::Prepare(this, Style, GetActorLocation(), Rayon * 0.9f, Couleur, 0.35f); }
		if (Reste < 0.4f && TraitMat) { TraitMat->SetScalarParameterValue(TEXT("Opacity"), FMath::Max(0.f, Reste) * 1.05f); } return;
	}
	if (AMobaUnit* U = Suit.Get()) { SetActorLocation(U->Ground()); if (U->bDead) { Reste = 0; } }
	if (Avance) { Avance(this, Dt); }
	const bool bVu = Moba::Serveur() || Team == EMobaTeam::Blue || (!bCache ? true : VuT > 0); if (IsHidden() == bVu) { SetActorHiddenInGame(!bVu); }
	if (Tourne != 0) { Modele->AddLocalRotation(FRotator(0, Tourne * Dt, 0)); } if (Hauteur != 0) { Modele->SetRelativeLocation(FVector(0, 0, Hauteur + 6 * FMath::Sin(Age * 2.4f))); }
	if (Age >= Arme && (Piege || Ennemi || Allie))
	{
		const FVector P = GetActorLocation();
		if (Piege) { for (AMobaUnit* U : G->EnemiesInRadius(Team, P, Rayon)) { if (!U->IsStructure() && !U->EnDash() && Piege(this, U)) { Reste = 0; break; } } }
		if ((PeriodeT -= Dt) <= 0)
		{
			PeriodeT = Periode;
			if (Ennemi) { for (AMobaUnit* U : G->EnemiesInRadius(Team, P, Rayon)) { if (!U->IsStructure()) { Ennemi(this, U); } } }
			if (Allie) { for (AMobaUnit* U : TArray<AMobaUnit*>(ObjectPtrDecay(G->Units))) { if (IsValid(U) && !U->bDead && U->Team == Team && !U->IsStructure() && U->Kind != EMobaKind::Ward && FVector::Dist2D(U->GetActorLocation(), P) < Rayon + U->Radius()) { Allie(this, U); } } }
		}
	}
	if (bEffets && bVu && !Moba::Serveur() && Rayon > 90 && (FluxT -= Dt) <= 0) { FluxT = 0.12f; MobaFlux::Prepare(this, Style, GetActorLocation(), Rayon * 0.9f, Couleur, 0.35f); }
	if (Reste <= 0) { TFunction<void(AMobaZone*)> F = MoveTemp(Fin); Fin = nullptr; if (F) { F(this); } Destroy(); }
	else if (Reste < 0.4f && TraitMat) { TraitMat->SetScalarParameterValue(TEXT("Opacity"), Reste * 1.05f); }
}

// =====================================================================================
//  Balises
// =====================================================================================
AMobaBalise::AMobaBalise()
{
	Kind = EMobaKind::Ward; GetCapsuleComponent()->InitCapsuleSize(20.f, 40.f); UnitRadius = 28; AutoPossessAI = EAutoPossessAI::Disabled; GetCharacterMovement()->GravityScale = 0; GetCharacterMovement()->SetComponentTickEnabled(false);
}
AMobaBalise* AMobaBalise::Plante(AMobaHero* Qui, int32 T, const FVector& At)
{
	AMobaBalise* B = Qui->GetWorld()->SpawnActor<AMobaBalise>(FVector(At.X, At.Y, Moba::FloorZ(Qui, At) + 42), FRotator(0, FMath::FRandRange(-180.f, 180.f), 0)); if (!B) { return nullptr; }
	B->Maitre = Qui; B->Team = Qui->Team; B->Type = T; B->Stats.HP = T == 1 ? 4 : (T == 2 ? 1 : 3); B->Stats.Armor = 0;
	const bool bLoin = Qui->A(1, 8) && FVector::Dist2D(At, Qui->Home) > 6000; if (bLoin) { B->Stats.HP += 1; }
	B->HP = B->Stats.HP; B->Duree = T == 0 ? 90 + 30 * (Qui->Level - 1) / 17.f + (bLoin ? 45 : 0) : 1e9f; B->DisplayName = T == 1 ? TEXT("Balise de contrôle") : (T == 2 ? TEXT("Balise lointaine") : TEXT("Balise de guet"));
	B->ApplyModel(T == 1 ? TEXT("SM_P_BaliseC") : (T == 2 ? TEXT("SM_P_BaliseB") : TEXT("SM_P_BaliseV")), 1.f);
	// Trois balises invisibles et une balise de controle au plus : la plus ancienne cede sa place.
	Qui->Balises.RemoveAll([](const TWeakObjectPtr<AMobaBalise>& X) { return !X.IsValid() || X->bDead; }); Qui->Balises.Add(B); const int32 Max = T == 1 ? (Qui->Ef(EEff::Veille) ? 2 : 1) : (T == 0 ? 3 : 99); int32 N = 0;
	if (!Moba::Miroir()) for (int32 i = Qui->Balises.Num() - 1; i >= 0; --i) { AMobaBalise* X = Qui->Balises[i].Get(); if (X && X->Type == T && ++N > Max) { Qui->Balises.RemoveAt(i); X->Destroy(); } }
	MobaFlux::Pas(Qui, At, 1.f); Moba::Sound(Qui, TEXT("S_Impact"), At, 0.3f); return B;
}
void AMobaBalise::Tick(float Dt)
{
	Super::Tick(Dt); if (bDead || !GM() || !GM()->IsPlaying()) { return; }
	if (!Moba::Miroir()) { EteintT = FMath::Max(0.f, EteintT - Dt); } NaitT = FMath::Max(0.f, NaitT - Dt); if (Type == 0) { StealthT = NaitT > 0 ? 0 : 1.f; }
	for (UMaterialInstanceDynamic* D : ModelMats) { if (D) { D->SetScalarParameterValue(TEXT("Ghost"), EteintT > 0 ? 1.f : 0.f); } }
	Model->SetRelativeLocation(FVector(0, 0, -40 - 60 * NaitT * NaitT)); if (!Moba::Miroir() && (Duree -= Dt) <= 0) { bDead = true; SetLifeSpan(0.1f); }
}
/** Une balise ne perd qu'un point par attaque ; les sorts passent a travers. */
float AMobaBalise::TakeHit(AMobaUnit* Src, const FMobaHit& H)
{
	if (bDead || !H.bAttaque || !Src) { return 0; } FlashT = 1; const AMobaHero* Q = Cast<AMobaHero>(Src); HP -= Q && Q->Ef(EEff::Ombre) ? 2 : 1; if (HP <= 0) { HP = 0; Die(Src); } return 1;
}
void AMobaBalise::Die(AMobaUnit* K) { if (bDead) { return; } Super::Die(K); SetActorEnableCollision(false); Model->SetVisibility(false); SetLifeSpan(0.3f); }

// =====================================================================================
//  Compagnons
// =====================================================================================
AMobaPet::AMobaPet() { Kind = EMobaKind::Pet; GetCapsuleComponent()->InitCapsuleSize(32.f, 55.f); UnitRadius = 34; }
int32 AMobaPet::StyleTir() const { return Maitre.IsValid() ? Maitre->Style() : 0; }
FLinearColor AMobaPet::ProjectileColor() const { return Maitre.IsValid() ? Maitre->Def().Accent : Super::ProjectileColor(); }
void AMobaPet::Os(FName N, const FVector& V) { for (UMaterialInstanceDynamic* D : ModelMats) { if (D) { D->SetVectorParameterValue(N, FLinearColor(V.X, V.Y, V.Z, 0)); } } }

AMobaPet* AMobaPet::Invoque(AMobaHero* M, EPet T, const FVector& At, float Duree, int32 Rang)
{
	FVector P; if (!Moba::ProjectToNav(M, At, P, 400)) { P = At; }
	AMobaPet* E = M->GetWorld()->SpawnActor<AMobaPet>(P + FVector(0, 0, 60), FRotator(0, M->GetActorRotation().Yaw, 0)); if (!E) { return nullptr; }
	E->Maitre = M; E->Team = M->Team; E->Type = T; E->Duree = Duree; E->Rang = Rang; E->Level = M->Level; FMobaStats& S = E->Stats; S = FMobaStats(); const float L = M->Level - 1, AP = M->Stats.AP, AD = M->Stats.AD; const TCHAR* Mod = nullptr; float Ech = 1;
	switch (T)
	{
	case EPet::Ours: S.HP = 1200 + 550 * (Rang - 1) + 0.75f * AP; S.AD = 50 + 30 * (Rang - 1) + 0.15f * AP; S.Armor = S.MR = 30 + 20 * Rang; S.AS = 0.8f; S.Range = 95; S.MS = 380; E->UnitRadius = 62; Mod = TEXT("SM_C_Ours"); E->DisplayName = TEXT("Bastien"); E->BobSpeed = 8; break;
	case EPet::Tourelle: S.HP = 220 + 30 * L + 0.5f * AP; S.AD = 11 + 6 * Rang + 0.32f * AP; S.Armor = 10 + 3 * L; S.MR = 15 + 2 * L; S.AS = 1.0f; S.Range = 520; S.MS = 0; Mod = TEXT("SM_C_Tourelle"); E->DisplayName = TEXT("Tourelle de fortune"); break;
	case EPet::Rampant: S.HP = 100 + 12 * L; S.AD = 10 + 3.2f * Rang + 0.8f * L + 0.12f * AP + 0.2f * M->Bonus.AD; S.AS = 1.1f; S.Range = 60; S.MS = 430; E->UnitRadius = 24; Mod = TEXT("SM_C_Rampant"); E->DisplayName = TEXT("Rampant"); break;
	case EPet::Pion: S.HP = 100; S.AS = 1; S.Range = 330; Mod = TEXT("SM_C_Pion"); E->bInvulnerable = true; E->DisplayName = TEXT("Pion"); break;
	case EPet::Revenant: S.HP = 110 + 16 * L + 0.2f * M->Stats.HP; S.AD = 6 + 3.4f * L + 0.22f * AD; S.AS = 0.9f; S.Range = 70; S.MS = 400; E->UnitRadius = 28; Mod = TEXT("SM_C_Revenant"); E->DisplayName = TEXT("Revenant"); break;
	case EPet::Dame: S.HP = 350 + 45 * L + 0.6f * M->Stats.HP; S.AD = 10 * Rang + 0.45f * AD; S.Armor = S.MR = 30; S.AS = 0.7f; S.Range = 380; S.MS = 340; E->UnitRadius = 46; Mod = TEXT("SM_C_Dame"); E->DisplayName = TEXT("La Dame du glas"); E->HoverZ = 25; break;
	case EPet::Gland: S.HP = 60; S.AS = 1; S.Range = 20; S.MS = 470; Mod = TEXT("SM_C_Gland"); E->bInvulnerable = true; E->DisplayName = TEXT("Gland éveillé"); break;
	case EPet::Tour: S.HP = 900 + 90 * L + 2 * AP; S.AD = 90 + 7 * L + 0.4f * AP; S.Armor = S.MR = 40; S.AS = 0.85f; S.Range = 720; S.MS = 0; E->UnitRadius = 70; Mod = TEXT("SM_P_TourRoque"); Ech = 1.7f; E->DisplayName = TEXT("Tour relevée"); break;
	case EPet::Clone: S.HP = 1; S.Range = 0; S.MS = 0; E->bInvulnerable = true; E->DisplayName = M->DisplayName; break;
	case EPet::Faucon: S.HP = 1; S.Range = 0; S.MS = 0; Mod = TEXT("SM_C_Faucon"); E->bInvulnerable = true; E->bFantome = true; E->HoverZ = 120; E->DisplayName = TEXT("Faucon"); break;
	case EPet::Figurant: S.HP = 150 + 24 * L + 0.35f * AP; S.AD = 12 + 5.f * Rang + 1.2f * L + 0.16f * AP; S.Armor = S.MR = 15 + L; S.AS = 0.85f; S.Range = 75; S.MS = 400; E->UnitRadius = 30; Mod = Moba::Mesh(TEXT("SM_C_Figurant")) ? TEXT("SM_C_Figurant") : TEXT("SM_C_Revenant"); E->DisplayName = TEXT("Figurant"); break;
	case EPet::Pantin: S.HP = 1; S.AS = 1; S.Range = 330; S.MS = 0; Mod = Moba::Mesh(TEXT("SM_C_Pantin")) ? TEXT("SM_C_Pantin") : TEXT("SM_C_Pion"); E->bInvulnerable = true; E->bFantome = true; E->DisplayName = TEXT("Pantin"); break;
	case EPet::Plante: S.HP = 60 + 9 * L; S.AD = 10 + 4 * Rang + 0.8f * L + 0.15f * AP; S.AS = 0.85f; S.Range = 560; S.MS = 0; E->UnitRadius = 28; Mod = Moba::Mesh(TEXT("SM_C_PlanteTir")) ? TEXT("SM_C_PlanteTir") : TEXT("SM_C_Tourelle"); E->DisplayName = TEXT("Fleur cracheuse"); break;
	case EPet::Liane: S.HP = 60 + 9 * L; S.AD = 10 + 4 * Rang + 0.8f * L + 0.15f * AP; S.AS = 0.9f; S.Range = 190; S.MS = 0; E->UnitRadius = 28; Mod = Moba::Mesh(TEXT("SM_C_PlanteLiane")) ? TEXT("SM_C_PlanteLiane") : TEXT("SM_C_Rampant"); E->DisplayName = TEXT("Liane fouet"); break;
	}
	const FMobaMonstreMod* Mo = MobaMods::Monstre((int32)T);
	if (Mo)      // creature de mod, au service d'un champion
	{
		S = Mo->Base; S.Plus(Mo->ParNiveau, L); const float K = 1 + 0.2f * (FMath::Max(1, Rang) - 1); S.HP = FMath::Max(20.f, S.HP * K); S.AD *= K; S.AS = FMath::Clamp(S.AS, 0.1f, 4.f); S.Range = FMath::Max(50.f, S.Range); E->UnitRadius = Mo->Rayon; Mod = *Mo->Modele; Ech = Mo->Echelle; E->DisplayName = Mo->Nom;
		for (const FMobaRegleMod& X : Mo->Regles) { if (X.Quand != EQuand::Actif) { E->Mods.L.Add(&X); } } E->Mods.Tour = MobaMods::Tour(); if (!Moba::Mesh(Mod)) { Mod = TEXT("SM_C_Rampant"); }
	}
	E->HP = S.HP; E->BaseScale = Ech; E->bFantome |= T == EPet::Clone || T == EPet::Rampant;
	if (Mod)
	{
		E->ApplyModel(Mod, Ech); E->bOs = !E->bCorps && FString(Mod).StartsWith(TEXT("SM_C_"));
		if (UMobaBeteAnim* B = E->Bete())
		{
			if (T == EPet::Tourelle) { B->OsVise = TEXT("Tete"); E->Socle = E->GetActorRotation().Yaw; }
			const float Ne = FMath::Min(0.9f, B->Duree(EGeste::Appel)); if (Ne > 0) { B->Geste(EGeste::Appel, Ne, 0, 0); if (T != EPet::Pion && T != EPet::Gland && T != EPet::Pantin) { E->AttackCD = Ne * 0.8f; E->RootT = Ne * 0.7f; } }      // elle sort de terre ou tombe du ciel avant de se battre
		}
		// Epaules mesurees par Art/compagnons.py (Art/pivots_compagnons.md) ; les tours n'ont pas d'articulation.
		FVector Ep(0, 0, 0); switch (T) { case EPet::Ours: Ep = FVector(-4, 48, 191); break; case EPet::Revenant: Ep = FVector(0, 18, 123); break; case EPet::Dame: Ep = FVector(-1, 21, 219); break; case EPet::Pion: Ep = FVector(1, 22, 109); break; case EPet::Faucon: Ep = FVector(9, 8, 4); break; case EPet::Gland: Ep = FVector(1, 16, 35); break; default: break; }
		E->Os(TEXT("EpD"), Ep); E->Os(TEXT("EpG"), Ep * FVector(1, -1, 1));
		for (UMaterialInstanceDynamic* D : E->ModelMats) { if (D) { D->SetVectorParameterValue(TEXT("Accent"), M->Def().Accent); if (E->bOs) { D->SetScalarParameterValue(TEXT("Os"), 1); } if (T == EPet::Faucon) { D->SetScalarParameterValue(TEXT("Gain"), 0.55f); D->SetScalarParameterValue(TEXT("Glow"), 0.8f); } } }
	}
	else   // double : le corps du champion, en encre translucide
	{
		E->Model->SetVisibility(false); USkeletalMeshComponent* K = E->GetMesh(); K->SetSkeletalMeshAsset(M->GetMesh()->GetSkeletalMeshAsset()); K->SetAnimInstanceClass(M->GetMesh()->GetAnimClass()); K->SetRelativeLocationAndRotation(FVector(0, 0, -55), FRotator(0, -90, 0)); K->SetRelativeScale3D(M->GetMesh()->GetRelativeScale3D());
		for (int32 i = 0; i < K->GetNumMaterials(); ++i) { if (UMaterialInstanceDynamic* D = K->CreateDynamicMaterialInstance(i)) { D->SetVectorParameterValue(TEXT("Accent"), M->Def().Accent); D->SetVectorParameterValue(TEXT("TeamColor"), Moba::TeamColor(M->Team)); D->SetScalarParameterValue(TEXT("Ghost"), 1); D->SetScalarParameterValue(TEXT("Opaque"), 0.55f); } }
		E->AttackAnimSeq = M->AttackAnimSeq; E->CourseSeq = LoadObject<UAnimSequence>(nullptr, TEXT("/Game/Characters/Mannequins/Anims/Unarmed/Jog/MF_Unarmed_Jog_Fwd.MF_Unarmed_Jog_Fwd"), nullptr, LOAD_NoWarn | LOAD_Quiet);
	}
	if (T == EPet::Tourelle || T == EPet::Tour || T == EPet::Pion || T == EPet::Clone || T == EPet::Faucon || T == EPet::Pantin || T == EPet::Plante || T == EPet::Liane) { E->GetCharacterMovement()->GravityScale = 0; }
	E->But = E->GetActorLocation(); E->Avant = E->GetActorLocation(); M->Compagnons.RemoveAll([](const TWeakObjectPtr<AMobaPet>& X) { return !X.IsValid() || X->bDead; }); M->Compagnons.Add(E);
	if (T != EPet::Faucon && T != EPet::Clone) { MobaFlux::Onde(M, M->Style(), P, 90 + E->UnitRadius, M->Def().Accent); }
	if (Mo) { E->Mods.Joue(E, EQuand::Apparait, nullptr); } return E;
}

float AMobaPet::AttackDamageVs(const AMobaUnit* T) const { return Stats.AD * (T->IsStructure() ? 0.6f : (Type == EPet::Rampant && T->Kind == EMobaKind::Minion ? 1.3f : 1.f)); }
void AMobaPet::PrepareCoup(AMobaUnit* T, FMobaHit& H) { H.bFamilier = true; H.bAttaque = true; H.bMagic = Type == EPet::Ours || Type == EPet::Tourelle || Type == EPet::Rampant || Type == EPet::Dame || Type == EPet::Figurant || Type == EPet::Plante || Type == EPet::Liane; if (Type == EPet::Liane && !T->IsStructure()) { H.SlowPct = 0.3f; H.SlowDur = 1.2f; } }

void AMobaPet::Frappe(AMobaUnit* T)
{
	AMobaHero* M = Maitre.Get(); if (!M || !T) { return; } FaceTo(T->GetActorLocation(), 0); PlayAttackAnim(0.45f); const FVector D = (T->GetActorLocation() - GetActorLocation()).GetSafeNormal2D(); MobaFlux::Entaille(this, GetActorLocation() + D * 120 + FVector(0, 0, 40), D, M->Def().Accent, 1.2f);
}

void AMobaPet::Tick(float Dt)
{
	Super::Tick(Dt); AMobaGameMode* G = GM(); if (bDead || !G || !G->IsPlaying()) { return; }
	if (Moba::Miroir())
	{
		if (Type == EPet::Clone && CourseSeq)
		{
			const float Va = Suivi.V.Size2D(); UAnimInstance* A = GetMesh()->GetAnimInstance();
			if (A && Va > 50 && !bCourt) { bCourt = true; A->PlaySlotAnimationAsDynamicMontage(CourseSeq, TEXT("DefaultSlot"), 0.05f, 0.12f, FMath::Clamp(Va / 520.f, 1.f, 2.2f), 99); }
			else if (A && Va <= 50 && bCourt) { bCourt = false; A->StopSlotAnimation(0.12f, TEXT("DefaultSlot")); }
		}
		return;
	}
	AMobaHero* M = Maitre.Get(); if (!M) { Destroy(); return; }
	if (Duree > 0 && (Duree -= Dt) <= 0) { if (Type == EPet::Gland) { HP = 0; } bInvulnerable = false; Super::Die(nullptr); if (Type == EPet::Clone) { GetMesh()->SetVisibility(false); MobaFlux::Impact(this, StyleTir(), GetActorLocation(), FVector(0, 0, 1), M->Def().Accent, 1.4f); } return; }
	if (Type == EPet::Clone)                       // le double court vraiment vers son but, puis se dissout
	{
		if (UAnimInstance* A = GetMesh()->GetAnimInstance()) { if (bVole && !bCourt && CourseSeq) { bCourt = true; A->PlaySlotAnimationAsDynamicMontage(CourseSeq, TEXT("DefaultSlot"), 0.05f, 0.12f, FMath::Clamp(Vol / 520.f, 1.f, 2.2f), 99); } else if (!bVole && bCourt) { bCourt = false; A->StopSlotAnimation(0.12f, TEXT("DefaultSlot")); } }
		if (Duree > 0 && Duree < 0.4f) { for (int32 i = 0; i < GetMesh()->GetNumMaterials(); ++i) { if (UMaterialInstanceDynamic* D = Cast<UMaterialInstanceDynamic>(GetMesh()->GetMaterial(i))) { D->SetScalarParameterValue(TEXT("Opaque"), 0.55f * Duree / 0.4f); } } }
	}
	if (Type == EPet::Faucon || Type == EPet::Clone || Type == EPet::Pion || Type == EPet::Pantin || bVole)      // vole tout droit, au-dessus des murs
	{
		if (AMobaUnit* P = Porteur.Get()) { if (P->bDead) { Porteur = nullptr; } else { But = P->GetActorLocation(); SetActorLocation(FMath::VInterpTo(GetActorLocation(), But, Dt, 12.f)); SetActorRotation(P->GetActorRotation()); return; } }
		if (bVole)
		{
			const FVector A = GetActorLocation(), V(But.X - A.X, But.Y - A.Y, 0); const float Pas = Vol * Dt;
			if (Croise) { for (AMobaUnit* U : G->EnemiesInRadius(Team, A, 95)) { if (!U->IsStructure() && !Deja.Contains(U)) { Deja.Add(U); Croise(this, U); } } }
			if (V.Size() <= Pas + 2) { bVole = false; SetActorLocation(FVector(But.X, But.Y, Moba::FloorZ(this, But) + 58)); if (Arrive) { TFunction<void(AMobaPet*)> F = MoveTemp(Arrive); Arrive = nullptr; F(this); } }
			else { FVector N = A + V.GetSafeNormal() * Pas; N.Z = Moba::FloorZ(this, N) + 58; SetActorLocation(N); SetActorRotation(FRotator(0, V.Rotation().Yaw, 0)); if ((FluxT -= Dt) <= 0) { FluxT = 0.03f; MobaFlux::Sillage(this, StyleTir(), A + FVector(0, 0, HoverZ), V.GetSafeNormal(), M->Def().Accent, 1.2f); } }
		}
	}
}

void AMobaPet::TickOrders(float Dt)
{
	AMobaHero* M = Maitre.Get(); AMobaGameMode* G = GM(); if (!M || Type == EPet::Clone || Type == EPet::Faucon || Type == EPet::Pion || Type == EPet::Pantin || bVole) { return; }
	if (WindupT > 0 || !CanAct()) { Super::TickOrders(Dt); return; }
	if (Type == EPet::Gland)
	{
		AMobaUnit* T = Proie.Get(); if ((ThinkT -= Dt) <= 0 && (!T || !T->CanBeTargetedBy(this))) { ThinkT = 0.2f; T = nullptr; float BD = 650; for (AMobaUnit* U : G->EnemiesInRadius(Team, GetActorLocation(), 650)) { if (U->IsStructure() || !U->CanBeTargetedBy(this)) { continue; } const float D = EdgeDist(U) + (U->IsHero() ? 0 : 200); if (D < BD) { BD = D; T = U; } } Proie = T; if (T) { Duree = FMath::Min(Duree, 4.f); } }
		if (T) { RequestMove(T->Ground(), 10); if (EdgeDist(T) < 45) { MobaFlux::Onde(this, StyleTir(), GetActorLocation(), 230, M->Def().Accent, true); for (AMobaUnit* U : G->EnemiesInRadius(Team, GetActorLocation(), 230)) { U->TakeHit(M, Charge); } Moba::Sound(this, TEXT("S_Boom"), GetActorLocation(), 0.5f); bInvulnerable = false; Super::Die(nullptr); } }
		return;
	}
	const bool bFixe = Type == EPet::Tourelle || Type == EPet::Tour || Type == EPet::Plante || Type == EPet::Liane; if (Type == EPet::Tourelle && FVector::Dist2D(GetActorLocation(), M->GetActorLocation()) > 1900) { EngagedTarget = nullptr; return; } const float Laisse = Type == EPet::Dame ? 1e9f : 1300.f, Vue = bFixe ? Stats.Range : 620.f;
	AMobaUnit* T = EngagedTarget.Get(); if (T && (!T->CanBeTargetedBy(this) || EdgeDist(T) > Vue + 350 || (bFixe && EdgeDist(T) > Stats.Range))) { T = nullptr; EngagedTarget = nullptr; }
	if ((ThinkT -= Dt) <= 0)
	{
		ThinkT = 0.25f; AMobaUnit* Ordre = Proie.Get(); if (Ordre && !Ordre->CanBeTargetedBy(this)) { Proie = nullptr; Ordre = nullptr; }
		if (!Ordre && !bFixe && M->EngagedTarget.IsValid() && M->Order == EMobaOrder::Attack) { Ordre = M->EngagedTarget.Get(); }       // ce que le maitre attaque
		if (Ordre && Ordre->CanBeTargetedBy(this) && EdgeDist(Ordre) < (bFixe ? Stats.Range : 1100.f)) { T = Ordre; }
		else if (!T || !T->IsHero()) { float BS = 1e9f; AMobaUnit* B = nullptr; for (AMobaUnit* U : G->EnemiesInRadius(Team, GetActorLocation(), Vue + 60)) { if (!U->CanBeTargetedBy(this) || (U->Kind == EMobaKind::Monster && !U->EngagedTarget.IsValid()) || EdgeDist(U) > Vue) { continue; } const float S = EdgeDist(U) - (U->IsHero() ? 350 : 0) + (U->IsStructure() ? 500 : 0); if (S < BS) { BS = S; B = U; } } if (B) { T = B; } }
		EngagedTarget = T;
	}
	const float Loin = FVector::Dist2D(GetActorLocation(), M->GetActorLocation());
	if (!bFixe && Loin > Laisse && Type != EPet::Dame) { FVector P; if (Moba::ProjectToNav(this, M->Ground() - M->GetActorForwardVector() * 120, P, 300)) { SetActorLocation(P + FVector(0, 0, 60)); } EngagedTarget = nullptr; return; }
	if (T) { Engage(T, Dt); }
	else if (!bFixe)
	{
		// La Dame descend la voie la plus proche ; les autres marchent autour de leur maitre.
		if (Type == EPet::Dame && Duree < 0 && !M->bDead && Loin < 900 ? false : Type == EPet::Dame) { const FVector F = G->LaneFrontline(GetActorLocation().Y < 0 ? 0 : 1, Team, nullptr); RequestMove(F, 60); return; }
		const float A = (GetUniqueID() % 7) * 51.f + 130.f; const FVector P = M->Ground() + M->GetActorForwardVector().RotateAngleAxis(A, FVector::UpVector) * (110.f + UnitRadius); if (Loin > 230) { RequestMove(P, 40); } else if (!M->IsMovingNow()) { HaltMove(); }
	}
}

void AMobaPet::Die(AMobaUnit* K)
{
	if (bDead) { return; } if (AMobaHero* M = Maitre.Get()) { MobaFlux::Impact(this, M->Style(), GetActorLocation(), FVector(0, 0, 1), M->Def().Accent, 1.2f); } Super::Die(K); if (!Bete()) { SetLifeSpan(0.7f); }
}

/** Marche, coup et mort : la matiere fait tourner pattes, bras et buste, comme pour les sbires. */
void AMobaPet::Animate(float Dt)
{
	if (Type == EPet::Clone) { if (AttackAnimT > 0) { AttackAnimT -= Dt; } return; }
	Super::Animate(Dt);
	if (UMobaBeteAnim* B = Bete(); B && Type == EPet::Tourelle)      // le trepied reste plante, la tete suit la cible
	{
		const float Y = GetActorRotation().Yaw; Model->SetRelativeRotation(FRotator(0, Socle - Y, 0)); B->Vise = FMath::FInterpTo(B->Vise, B->Vise + FRotator::NormalizeAxis(Y - Socle - B->Vise), Dt, 14.f);
	}
	if (!bOs || bDead) { return; }
	const float S = FMath::Sin(BobT), T = AttackAnimT > 0 ? 1.f - AttackAnimT / FMath::Max(0.05f, AttackAnimDur) : 1.f, Leve = FMath::SmoothStep(0.f, 0.25f, T) * (1 - FMath::SmoothStep(0.28f, 0.4f, T)), Frappe = FMath::SmoothStep(0.28f, 0.42f, T) * (1 - FMath::SmoothStep(0.55f, 0.95f, T)), Tm = GetWorld()->GetTimeSeconds();
	FVector D(0, 0, 0), Ga(0, 0, 0), B(0, 0, 60);
	switch (Type)
	{
	case EPet::Ours: D = FVector(0.3f * WalkK * S - 2.0f * Leve + 0.5f * Frappe, 0, 0); Ga = FVector(-0.3f * WalkK * S - 1.4f * Leve + 0.4f * Frappe, 0, 0); B = FVector(0.12f * WalkK - 0.18f * Leve + 0.35f * Frappe, 0.12f * S * WalkK, 96); break;
	case EPet::Revenant: case EPet::Dame: D = FVector(0.12f * S - 0.9f * Leve + 0.45f * Frappe, 0, 0); Ga = FVector(-0.12f * S - 0.6f * Leve + 0.2f * Frappe, 0, 0); B = FVector(0.04f - 0.15f * Leve + 0.32f * Frappe, 0.08f * S, Type == EPet::Dame ? 110 : 69); break;
	case EPet::Pion: D = FVector(0.55f * Leve - 0.45f * Frappe, 0, 0); Ga = FVector(0.05f * S, 0, 0); B = FVector(0.28f * Frappe - 0.12f * Leve, -0.45f * Frappe, 62); break;
	case EPet::Gland: D = FVector(0.7f * S * WalkK, 0, 0); Ga = FVector(-0.7f * S * WalkK, 0, 0); B = FVector(0.12f * WalkK, 0.1f * S * WalkK, 22); break;
	case EPet::Tourelle: Os(TEXT("Roue"), FVector(0, 14 * Leve, 0)); break;      // recul du canon
	case EPet::Faucon: { const float Bat = FMath::Sin(Tm * (bVole ? 19.f : 6.5f)); D = FVector(0, 0, 0.65f * Bat); Ga = FVector(0, 0, -0.65f * Bat); B = FVector(0, 0, 30); break; }
	default: break;
	}
	Os(TEXT("BrasD"), D); Os(TEXT("BrasG"), Ga); Os(TEXT("Buste"), B);
}
