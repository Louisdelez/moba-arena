#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "MobaData.h"
#include "MobaMiroir.h"
#include "MobaFx.generated.h"

class AMobaUnit;
class AMobaHero;
class UStaticMeshComponent;
class UMaterialInstanceDynamic;

/** Effet visuel court : un maillage lumineux qui grandit et s'efface. */
UCLASS()
class AMobaFx : public AActor
{
	GENERATED_BODY()
public:
	AMobaFx();
	virtual void Tick(float Dt) override;

	static AMobaFx* Spawn(const UObject* Ctx, const FString& Mesh, const FString& Mat, const FVector& Loc, const FRotator& Rot,
		const FVector& From, const FVector& To, const FLinearColor& Color, float Life, float Opacity = 1.f);
	/** Hauteur du sol (marches, autels) sous un point. */
	static float FloorZ(const UObject* Ctx, const FVector& Loc);
	static void Ring(const UObject* Ctx, const FVector& Loc, float Radius, const FLinearColor& Color, float Life = 0.5f, float Discret = 0);
	static void Sphere(const UObject* Ctx, const FVector& Loc, float Radius, const FLinearColor& Color, float Life = 0.4f);
	static void Spark(const UObject* Ctx, const FVector& Loc, const FLinearColor& Color, float Scale = 1.f);
	static void Burst(const UObject* Ctx, const FVector& Loc, float Radius, const FLinearColor& Color);
	static void Column(const UObject* Ctx, const FVector& Loc, float Radius, float Height, const FLinearColor& Color, float Life = 0.7f);

	UPROPERTY() TObjectPtr<UStaticMeshComponent> Mesh;
	UPROPERTY() TObjectPtr<UMaterialInstanceDynamic> Mat;
	TWeakObjectPtr<AActor> Follow;
	FVector FollowOffset = FVector::ZeroVector;
	FVector A = FVector::OneVector, B = FVector::OneVector, Velocity = FVector::ZeroVector;
	float Life = 0.5f, Age = 0, Opacity = 1, Spin = 0, Gravity = 0;
};

/** Projectile : suit une cible (attaque) ou vole en ligne droite (sort). */
UCLASS()
class AMobaProjectile : public AActor
{
	GENERATED_BODY()
public:
	AMobaProjectile();
	virtual void Tick(float Dt) override;

	void InitHoming(AMobaUnit* Src, AMobaUnit* Target, const FMobaHit& Hit, float Speed, FName MeshName, const FLinearColor& Color, float Scale, float Arc = 0);
	void InitLine(AMobaUnit* Src, const FVector& Dir, const FMobaHit& Hit, const FMobaAbility& Ab, FName Modele = NAME_None);
	/** Revient vers son lanceur une fois au bout. */
	bool bRetour = false, bRevient = false; float Attente = 0;
	/** Unites que le trait traverse encore. */
	int32 Perce = 0;
	/** A chaque ennemi touche ; a chaque allie croise ; en fin de course. */
	TFunction<void(AMobaProjectile*, AMobaUnit*)> Touche, Croise; TFunction<void(AMobaProjectile*)> Fin, Demi;   // Demi : au moment de faire demi-tour
	/** A chaque image d'un tir en ligne ; Vers change sa direction. */
	TFunction<void(AMobaProjectile*, float)> Avance; void Vers(const FVector& D) { Dir = D.GetSafeNormal2D(); SetActorRotation(Dir.Rotation()); }
	/** Ignore cette unite (point de depart d'un rebond). */
	void Ignore(AMobaUnit* U) { Already.Add(U); }
	int32 Touches() const { return Already.Num(); }
	FMobaHit Hit; float Speed = 1000, Tourne = 0; bool bHerosSeul = false;
	uint32 NumR = 0; FMobaSuivi Suivi; FName NomModele; EMobaTeam Camp() const { return Team; } void Plie(FMobaPli& A);
	/** Attaque de base : trait plus petit, mat, sans eclair. */
	bool bAuto = false; AMobaUnit* Lanceur() const { return Source.Get(); }

private:
	void SetupMesh(FName MeshName, const FLinearColor& Color, float Scale);
	void Impact(AMobaUnit* U);

	UPROPERTY() TObjectPtr<UStaticMeshComponent> Mesh;
	TWeakObjectPtr<AMobaUnit> Source, Target;
	TArray<TWeakObjectPtr<AMobaUnit>> Already;
	EMobaTeam Team = EMobaTeam::Neutral;
	FMobaAbility Ability;
	FLinearColor Color;
	FVector Dir = FVector::ForwardVector, LastTargetLoc = FVector::ZeroVector;
	float Left = 1000, TrailT = 0, Size = 1;
	int32 Style = 0;
	bool bHoming = false;
	float Cloche = 0, Trajet = 1, Fait = 0, AvT = 0; FVector Origine = FVector::ZeroVector;
};

/** Zone a retardement (pluie, pilier, meteore). */
UCLASS()
class AMobaArea : public AActor
{
	GENERATED_BODY()
public:
	AMobaArea();
	virtual void Tick(float Dt) override;
	void Init(AMobaUnit* Src, const FMobaAbility& Ab, const FMobaHit& Hit);
	uint32 NumR = 0; AMobaUnit* Lanceur() const { return Source.Get(); } EMobaTeam Camp() const { return Team; } void Plie(FMobaPli& A);
private:
	void Explode();
	TWeakObjectPtr<AMobaUnit> Source;
	EMobaTeam Team = EMobaTeam::Neutral;
	FMobaAbility Ability; FMobaHit Hit;
	UPROPERTY() TObjectPtr<UStaticMeshComponent> Telegraph;
	UPROPERTY() TObjectPtr<UStaticMeshComponent> Falling;
	UPROPERTY() TObjectPtr<UMaterialInstanceDynamic> Mat;
	float Age = 0, FluxT = 0, AvT = 0;
};
