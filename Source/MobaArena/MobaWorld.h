#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "MobaData.h"
#include "MobaWorld.generated.h"

class AMobaMonster;
struct FMobaPli;
class AMobaUnit;
class UStaticMeshComponent;
class UHierarchicalInstancedStaticMeshComponent;
class UPointLightComponent;
class UMaterialInstanceDynamic;

/** Chemin des sbires, du cote bleu vers le cote rouge. Points deplacables dans l'editeur. */
UCLASS()
class MOBAARENA_API AMobaLane : public AActor
{
	GENERATED_BODY()
public:
	AMobaLane();
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Moba") int32 LaneId = 0;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Moba", meta = (MakeEditWidget = true)) TArray<FVector> Points;
	FVector WorldPoint(int32 i) const { return GetActorTransform().TransformPosition(Points[FMath::Clamp(i, 0, Points.Num() - 1)]); }
	float Length() const;
	/** Projette un point sur la voie : renvoie la distance parcourue depuis la base bleue. */
	float Project(const FVector& P, float* OutDist = nullptr) const;
	FVector PointAt(float Dist) const;
};

/** Fontaine : apparition, soin, et tourelle imprenable qui foudroie les intrus. */
UCLASS()
class MOBAARENA_API AMobaFountain : public AActor
{
	GENERATED_BODY()
public:
	AMobaFountain();
	virtual void Tick(float Dt) override;
	virtual void OnConstruction(const FTransform& T) override;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Moba") EMobaTeam Team = EMobaTeam::Blue;
	UPROPERTY(VisibleAnywhere, Category = "Moba") TObjectPtr<UStaticMeshComponent> Mesh;
	static constexpr float Range = 820.f;
private:
	float ZapT = 0, Spin = 0, Fury = 0;
	UPROPERTY() TObjectPtr<UStaticMeshComponent> Tower;
	UPROPERTY() TObjectPtr<UStaticMeshComponent> Crystal;
	UPROPERTY() TObjectPtr<UStaticMeshComponent> Halo;
	UPROPERTY() TObjectPtr<UPointLightComponent> Glow;
};

/** Autel de la jungle : un camp seul dessus le capture. Un autel : +8 % de vitesse ; les deux : 2 % des PV rendus a chaque victime. */
UCLASS()
class MOBAARENA_API AMobaAltar : public AActor
{
	GENERATED_BODY()
public:
	AMobaAltar();
	virtual void OnConstruction(const FTransform& T) override;
	virtual void BeginPlay() override;
	virtual void Tick(float Dt) override;
	/** Nom affiche : autel de l'ouest, autel de l'est. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Moba") FString Side = TEXT("de l'ouest");
	EMobaTeam Holder = EMobaTeam::Neutral, Taker = EMobaTeam::Neutral;
	void Plie(FMobaPli& A);
	/** 0 a 1 : avancee de la capture en cours. */
	float Progress = 0;
	/** Secondes avant de pouvoir (re)prendre l'autel. */
	float LockT = OpenAt;
	bool bContested = false;
	bool IsOpen() const { return LockT <= 0; }
	bool Contains(const FVector& P) const { return FVector::Dist2D(P, GetActorLocation()) < Radius; }
	static constexpr float Radius = 250.f;
	static constexpr float CaptureTime = 6.f;
	static constexpr float OpenAt = 60.f;
	float Retrait = 0;
	static constexpr float LockTime = 90.f;
private:
	void Paint();
	UPROPERTY() TObjectPtr<UStaticMeshComponent> Mesh;
	UPROPERTY() TObjectPtr<UStaticMeshComponent> Crystal;
	/** Cercle de runes autour du socle : elles s'allument une a une pendant la prise. */
	UPROPERTY() TObjectPtr<UStaticMeshComponent> Runes;
	UPROPERTY() TObjectPtr<UPointLightComponent> Glow;
	UPROPERTY() TArray<TObjectPtr<class UCapsuleComponent>> Pillars;
	UPROPERTY() TArray<TObjectPtr<UMaterialInstanceDynamic>> Mats;
	UPROPERTY() TArray<TObjectPtr<UMaterialInstanceDynamic>> RunesMats;
	void Cercle(const FLinearColor& C, float Avance, float Vif, float Eclat);
	FLinearColor Shown = FLinearColor::Black;
	float FluxT = 0, Spin = 0, VifMontre = 0, EclatMontre = 0;
};

/** Boutique du camp : on clique dessus (ou P) pour acheter. */
UCLASS()
class MOBAARENA_API AMobaShop : public AActor
{
	GENERATED_BODY()
public:
	AMobaShop();
	virtual void OnConstruction(const FTransform& T) override;
	virtual void Tick(float Dt) override;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Moba") EMobaTeam Team = EMobaTeam::Blue;
	/** Vrai si le rayon de la souris passe sur l'echoppe. */
	bool UnderCursor(const FVector& O, const FVector& D) const;
	bool bHover = false;
private:
	UPROPERTY() TObjectPtr<UStaticMeshComponent> Mesh;
	UPROPERTY() TObjectPtr<UStaticMeshComponent> Keeper;
	UPROPERTY() TObjectPtr<UPointLightComponent> Lamp;
	UPROPERTY() TObjectPtr<class UBoxComponent> Block;
	float T0 = 0;
};

UCLASS()
class MOBAARENA_API AMobaCamp : public AActor
{
	GENERATED_BODY()
public:
	AMobaCamp();
	friend class AMobaGameMode;                      // essais automatiques (MobaCamp=)
	virtual void Tick(float Dt) override;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Moba") EMobaMonsterType Type = EMobaMonsterType::Wolf;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Moba") int32 Helpers = 2;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Moba") float FirstSpawn = 35.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Moba") float RespawnTime = 75.f;
	/** Bonus donne au tueur du chef. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Moba") EMobaBuff Crest = EMobaBuff::None;
	/** Heure a laquelle le camp quitte la carte s'il n'est pas en plein combat ; 0 : jamais. Un retour a 0 : ne revient pas. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Moba") float Fin = 0.f;
	bool IsAlive() const;
	void Plie(FMobaPli& A); bool bVivantR = false;
	void AggroAll(AMobaUnit* On);
	/** Petits qui sortent du chef abattu. */
	void Essaime(const FVector& Ici, int32 N, int32 Niveau, AMobaUnit* Contre);
	float Timer = -1;
	bool bSpawnedOnce = false;
private:
	void SpawnCamp(); void Nait(int32 i); int32 Reste = 0;
	UPROPERTY() TArray<TObjectPtr<AMobaMonster>> Monsters;
};

/** Hautes herbes : on n'y voit rien de l'exterieur. */
UCLASS()
class MOBAARENA_API AMobaBrush : public AActor
{
	GENERATED_BODY()
public:
	AMobaBrush();
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Moba") FVector2D Extent = FVector2D(280, 110);
	/** Rang du buisson dans la matiere M_Buisson, qui le rend transparent. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Moba") int32 Numero = 0;
	int32 Id = 0;
	float Ouvert = 0;
	bool Contains(const FVector& P) const;
};

/** Source de seve au centre de la jungle : le fruit rend vie et mana a qui le cueille. */
UCLASS()
class MOBAARENA_API AMobaRelic : public AActor
{
	GENERATED_BODY()
public:
	AMobaRelic();
	virtual void BeginPlay() override;
	virtual void Tick(float Dt) override;
	/** Part des PV rendus, premiere apparition, retour ; Forme : 0 fruit de la source, 1 coupe de glace, 2 orage de l'etoile (bouclier et force). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Moba") float Soin = 0.25f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Moba") float Premier = 40;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Moba") float Retour = 80;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Moba") int32 Forme = 0;
	bool bReady = false;
	void Plie(FMobaPli& A);
	float Timer = 40;
private:
	UPROPERTY() TObjectPtr<UStaticMeshComponent> Mesh;
	UPROPERTY() TObjectPtr<UPointLightComponent> Glow;
	float Spin = 0, Grow = 0;
};

/** Decor instancie (arbres, rochers, herbes) : tres leger a afficher. */
UCLASS()
class MOBAARENA_API AMobaScenery : public AActor
{
	GENERATED_BODY()
public:
	AMobaScenery();
	UFUNCTION(BlueprintCallable, Category = "Moba")
	void AddBatch(UStaticMesh* InMesh, const TArray<FTransform>& Transforms, bool bCastShadow, float CullDistance);
	/** Les exemplaires en miroir passent dans un lot a part, lui-meme en miroir : sans Nanite, le moteur ne sait retourner les faces que d'un lot entier, et on les verrait par l'interieur. */
	void Separe();
	virtual void BeginPlay() override;
	UPROPERTY(VisibleAnywhere, Category = "Moba") TArray<TObjectPtr<UHierarchicalInstancedStaticMeshComponent>> Batches;
};
