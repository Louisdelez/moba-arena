#pragma once
#include "CoreMinimal.h"
#include "MobaUnit.h"
#include "MobaCreatures.generated.h"

class AMobaCamp;
enum class EGeste : uint8;

/** Creatures : leur squelette est anime par UMobaBeteAnim ; celles qui n'en ont pas bougent en code (sautillement, coup vers l'avant). */
UCLASS(Abstract)
class MOBAARENA_API AMobaCreature : public AMobaUnit
{
	GENERATED_BODY()
public:
	AMobaCreature(const FObjectInitializer& O = FObjectInitializer::Get());
	/** Chute jouee a la mort. */
	virtual EGeste GesteMort() const;
	virtual void TombeMiroir() override;
	virtual void Tick(float Dt) override;
	virtual void Die(AMobaUnit* Killer) override;
protected:
	virtual void Animate(float Dt);
	float BobT = 0, BobAmp = 9.f, BobSpeed = 11.f, BaseScale = 1.f, HoverZ = 0, WalkK = 0;
};

UCLASS()
class MOBAARENA_API AMobaMinion : public AMobaCreature
{
	GENERATED_BODY()
public:
	AMobaMinion();
	/** Rang : place dans la vague, pour marcher en formation. */
	void Setup(EMobaMinionType InType, EMobaTeam InTeam, int32 InLane, int32 WaveNum, int32 Rang = 0);
	virtual float HeadHeight() const override { return Type == EMobaMinionType::Belier ? 340.f : Type == EMobaMinionType::Super ? 210.f : (Type == EMobaMinionType::Siege ? 170.f : 130.f); }
	virtual int32 GoldValue() const override;
	virtual int32 XPValue() const override;
	EMobaMinionType Type = EMobaMinionType::Melee;
	bool bPromu = false; void Promeut();
	/** Domination : descend sa voie a rebours. */
	bool bInverse = false;
	int32 Lane = 0;
	/** Belier des ecluses : rejoint sa voie au point le plus proche au lieu de repartir de la base. */
	void RejointVoie();
	/** Appel a l'aide. Priorites : 1 champion qui frappe un champion allie, 2 sbire qui le frappe, 3 sbire qui frappe un sbire allie, 4 tour qui tire sur un sbire allie, 5 sbire le plus proche, 6 champion le plus proche. */
	void Appel(AMobaUnit* Aggressor, int32 Priorite);
	virtual FVector MuzzleLocation() const override;
	virtual int32 CoupSuivant() const override;
	virtual EGeste GesteMort() const override;
	virtual int32 StyleTir() const override { return Type == EMobaMinionType::Siege ? 241 : 240; }
	virtual void Die(AMobaUnit* Killer) override;
protected:
	virtual void Animate(float Dt) override;
	virtual void TickOrders(float Dt) override;
	virtual float AttackDamageVs(const AMobaUnit* T) const override;
	virtual float Facteur(const AMobaUnit* T, const FMobaHit& H) const override;
	virtual float Reduit(float Dmg, const AMobaUnit* Source, const FMobaHit& H) override;
	virtual void OnAttackLaunched(AMobaUnit* Target) override;
	virtual bool bUsesProjectile() const override { return Type == EMobaMinionType::Caster || Type == EMobaMinionType::Siege; }
	virtual float ProjectileSpeed() const override { return Type == EMobaMinionType::Siege ? 1200.f : 700.f; }
	virtual float ArcTir() const override { return Type == EMobaMinionType::Siege ? 0.16f : 0.f; }
	virtual float TailleTir() const override { return Type == EMobaMinionType::Siege ? 0.95f : 0.55f; }
	virtual float AnglePlace() const override { return ((Rang * 2) % 5 - 2) * 27.f; }
private:
	void Os(FName Nom, const FVector& V);
	int32 Waypoint = -1, Rang = 0, Prio = 9, Coups = 0;
	float ThinkT = 0, AppelT = 0, ElanT = 0, Elan = 0, Route = 0, FumeeT = 0, Chute = 1, PasT = 0;
	FVector Avant = FVector::ZeroVector;
};

UCLASS()
class MOBAARENA_API AMobaMonster : public AMobaCreature
{
	GENERATED_BODY()
public:
	AMobaMonster();
	void Setup(EMobaMonsterType InType, AMobaCamp* InCamp, const FVector& InHome, int32 InLevel, bool bLeader);
	virtual float HeadHeight() const override { return Tete; }
	/** Filandre, la Vouivre et le Silure : ceux que toute l'equipe vient chercher. */
	bool Grand() const;
	/** Nom avec son article, pour les annonces. */
	FString NomPropre() const { return (int32)Type >= 100 ? DisplayName : Type == EMobaMonsterType::Boss ? TEXT("Filandre, l'araignée géante") : (Type == EMobaMonsterType::Silure ? TEXT("le Silure des moulins") : Type == EMobaMonsterType::Belier ? TEXT("le Bélier des écluses") : TEXT("la ") + DisplayName.ToLower()); }
	float Tete = 150;
	virtual int32 GoldValue() const override;
	virtual int32 XPValue() const override;
	virtual float TakeHit(AMobaUnit* Source, const FMobaHit& Hit) override;
	virtual void Die(AMobaUnit* Killer) override;
	bool Occupe() const { return EngagedTarget.IsValid(); }
	EMobaMonsterType Type = EMobaMonsterType::Wolf;
	bool bCampLeader = false;
	FVector Home;
	TWeakObjectPtr<AMobaCamp> Camp;
	void Aggro(AMobaUnit* On);
protected:
	virtual void TickOrders(float Dt) override;
	virtual void OnAttackLaunched(AMobaUnit* Target) override;
	virtual int32 CoupSuivant() const override;
	virtual int32 StyleTir() const override { return 240; }                      // tir de base, comme celui des sbires
	virtual float TailleTir() const override { return bCampLeader ? 0.6f : 0.45f; }
	virtual FLinearColor ProjectileColor() const override { return FLinearColor(0.16f, 0.42f, 0.50f); }
	bool bResetting = false;
	int32 AttackCount = 0;
	float FuiteT = 0, RetourT = 0;
};

UCLASS()
class MOBAARENA_API AMobaStructure : public AMobaUnit
{
	GENERATED_BODY()
public:
	AMobaStructure();
	virtual void OnConstruction(const FTransform& T) override;
	virtual void BeginPlay() override;
	virtual void Tick(float Dt) override;
	virtual void TombeMiroir() override; virtual void ReleveMiroir() override;
	virtual void Die(AMobaUnit* Killer) override;
	virtual float TakeHit(AMobaUnit* Source, const FMobaHit& Hit) override;
	virtual float HeadHeight() const override { return Kind == EMobaKind::Turret ? 590.f : (Kind == EMobaKind::Nexus ? 520.f : 330.f); }
	virtual FVector MuzzleLocation() const override;
	virtual int32 GoldValue() const override { return Kind == EMobaKind::Turret ? 150 : 50; }
	virtual int32 XPValue() const override { return 100; }

	/** Turret, Inhibitor ou Nexus. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Moba") EMobaKind StructureKind = EMobaKind::Turret;
	/** 0 = voie du haut, 1 = voie du bas, -1 = base. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Moba") int32 Lane = -1;
	/** 1 = tour exterieure, 2 = tour interieure, 3 = tour du Nexus. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Moba") int32 Tier = 1;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Moba") EMobaTeam StructureTeam = EMobaTeam::Blue;

	float RebuildT = 0;
	void SwitchTargetTo(AMobaUnit* Aggressor);
	static constexpr float TurretRange = 760.f;
protected:
	virtual void TickOrders(float Dt) override;
	virtual float AttackDamageVs(const AMobaUnit* T) const override;
	virtual bool bUsesProjectile() const override { return true; }
	virtual float ProjectileSpeed() const override { return 1500.f; }
private:
	void ApplyKind();
	void SetRuined(bool bRuined);
	float Heat = 0;
	TWeakObjectPtr<AMobaUnit> LastShot;
	UPROPERTY() TObjectPtr<UStaticMeshComponent> Crystal;
	/** Anneau de runes qui tourne au-dessus des tours. */
	UPROPERTY() TObjectPtr<UStaticMeshComponent> RangeRing;
	UPROPERTY() TObjectPtr<class UPointLightComponent> Glow;
	UPROPERTY() TArray<TObjectPtr<UMaterialInstanceDynamic>> CrystalMats;
	float Spin = 0, FlashVu = 0, ModelScale = 1.f;
	FVector CrystalAt = FVector::ZeroVector;
};
