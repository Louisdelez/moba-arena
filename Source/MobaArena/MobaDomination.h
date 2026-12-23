#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "MobaData.h"
#include "MobaDomination.generated.h"

class AMobaUnit;
struct FMobaPli;
class AMobaHero;
class UStaticMeshComponent;
class UPointLightComponent;
class UMaterialInstanceDynamic;

/** Tour de conquete du Cratere : un champion reste au pied sans etre blesse pour la prendre. Tenue, elle foudroie les adversaires et envoie des sbires vers ses voisines. */
UCLASS()
class MOBAARENA_API AMobaPoint : public AActor
{
	GENERATED_BODY()
public:
	AMobaPoint();
	virtual void OnConstruction(const FTransform& T) override;
	virtual void BeginPlay() override;
	virtual void Tick(float Dt) override;
	/** Rang sur l'anneau, dans le sens des aiguilles d'une montre. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Moba") int32 Rang = 0;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Moba") FString Nom = TEXT("la Forge");
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Moba") EMobaTeam Depart = EMobaTeam::Neutral;
	EMobaTeam Camp = EMobaTeam::Neutral, Preneur = EMobaTeam::Neutral;
	/** Prise en cours, de 0 a 1 : il faut d'abord neutraliser, puis prendre. */
	float Avance = 0;
	void Plie(FMobaPli& A);
	bool bDispute = false;
	static constexpr float Rayon = 420.f;
	static constexpr float Portee = 700.f;
	static constexpr float Duree = 7.f;
	bool Contient(const FVector& P) const { return FVector::Dist2D(P, GetActorLocation()) < Rayon; }
private:
	void Peint(const FLinearColor& C);
	float TirT = 0, Chaleur = 0, FluxT = 0, Tourne = 0;
	TWeakObjectPtr<AMobaUnit> Cible;
	UPROPERTY() TObjectPtr<UStaticMeshComponent> Mesh;
	UPROPERTY() TObjectPtr<UStaticMeshComponent> Runes;
	UPROPERTY() TObjectPtr<UPointLightComponent> Glow;
	UPROPERTY() TArray<TObjectPtr<UMaterialInstanceDynamic>> Mats;
	UPROPERTY() TArray<TObjectPtr<UMaterialInstanceDynamic>> RunesMats;
	FLinearColor Montre = FLinearColor::Black;
};

/** Dalle de vitesse. */
UCLASS()
class MOBAARENA_API AMobaVitesse : public AActor
{
	GENERATED_BODY()
public:
	AMobaVitesse();
	virtual void BeginPlay() override;
	virtual void Tick(float Dt) override;
private:
	UPROPERTY() TObjectPtr<UStaticMeshComponent> Mesh;
	UPROPERTY() TObjectPtr<UPointLightComponent> Glow;
};
