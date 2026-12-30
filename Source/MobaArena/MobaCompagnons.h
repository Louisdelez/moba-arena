#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "MobaCreatures.h"
#include "MobaCompagnons.generated.h"

class AMobaHero;
class UStaticMeshComponent;
class UMaterialInstanceDynamic;

/** Zone, piege ou mur pose sur la carte. Son comportement tient dans quelques fonctions donnees a la pose. */
UCLASS()
class MOBAARENA_API AMobaZone : public AActor
{
	GENERATED_BODY()
public:
	AMobaZone();
	virtual void Tick(float Dt) override;
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;
	/** Modele vide : seulement un trait au sol. */
	static AMobaZone* Pose(AMobaUnit* Src, const FVector& At, float R, float Duree, const FLinearColor& C, const TCHAR* Modele = nullptr, float Echelle = 1.f, float Lacet = 0.f);

	TWeakObjectPtr<AMobaUnit> Source, Suit;       // Suit : unite que la zone accompagne
	EMobaTeam Team = EMobaTeam::Neutral;
	float Rayon = 200, Reste = 1, Age = 0, Periode = 0.5f, Arme = 0, VuT = 0, Hauteur = 0, Tourne = 0;
	int32 Style = 0, Code = 0;
	bool bCache = false;                          // invisible pour l'autre camp
	uint32 NumR = 0; FMobaSuivi Suivi; FName NomModele; void Plie(FMobaPli& A); void Monte(const TCHAR* Mod, float Echelle);
	bool bEffets = true;                          // particules au sol
	TFunction<void(AMobaZone*, AMobaUnit*)> Ennemi, Allie;   // a chaque periode, pour chaque unite dedans
	TFunction<bool(AMobaZone*, AMobaUnit*)> Piege;           // ennemi qui entre ; vrai : le piege a servi
	TFunction<void(AMobaZone*, float)> Avance;               // a chaque image
	TFunction<void(AMobaZone*)> Fin;
	void Finit() { Reste = 0; }

	/** Mur qui arrete les projectiles adverses. */
	bool bArrete = false; FVector Axe = FVector::RightVector; float DemiLong = 150;
	bool Coupe(const FVector& A, const FVector& B) const;

	UPROPERTY() TObjectPtr<UStaticMeshComponent> Modele;
	UPROPERTY() TObjectPtr<UStaticMeshComponent> Trait;
	UPROPERTY() TObjectPtr<UMaterialInstanceDynamic> TraitMat;
	FLinearColor Couleur = FLinearColor::White;
private:
	float PeriodeT = 0, FluxT = 0;
};

/** Balise de vision. Type : 0 invisible, 1 de controle, 2 lointaine. */
UCLASS()
class MOBAARENA_API AMobaBalise : public AMobaUnit
{
	GENERATED_BODY()
public:
	AMobaBalise();
	static AMobaBalise* Plante(AMobaHero* Qui, int32 Type, const FVector& At);
	virtual void Tick(float Dt) override;
	virtual float TakeHit(AMobaUnit* Source, const FMobaHit& Hit) override;
	virtual void TombeMiroir() override;
	virtual void Die(AMobaUnit* Killer) override;
	virtual float HeadHeight() const override { return 90.f; }
	virtual int32 GoldValue() const override { return Type == 2 ? 15 : 30; }
	TWeakObjectPtr<AMobaHero> Maitre;
	int32 Type = 0; float EteintT = 0, Duree = 90, NaitT = 1.f;
protected:
	virtual void TickOrders(float Dt) override {}
};

enum class EPet : uint8 { Ours, Tourelle, Rampant, Pion, Revenant, Dame, Gland, Clone, Faucon, Tour, Figurant, Pantin, Plante, Liane };

/** Creature aux ordres d'un champion : elle suit, attaque, monte la garde ou explose selon son espece. */
UCLASS()
class MOBAARENA_API AMobaPet : public AMobaCreature
{
	GENERATED_BODY()
public:
	virtual bool SansFilet() const override { return bVole || Porteur.IsValid() || Type == EPet::Faucon || Type == EPet::Clone || Type == EPet::Pion || Type == EPet::Pantin; }
	AMobaPet();
	static AMobaPet* Invoque(AMobaHero* M, EPet T, const FVector& At, float Duree, int32 Rang = 1);
	virtual void Tick(float Dt) override;
	virtual void Die(AMobaUnit* Killer) override;
	virtual float HeadHeight() const override { return Type == EPet::Ours || Type == EPet::Dame ? 250.f : (Type == EPet::Clone || Type == EPet::Figurant ? 210.f : (Type == EPet::Pantin ? 180.f : 130.f)); }
	virtual int32 GoldValue() const override { return Type == EPet::Ours ? 50 : (Type == EPet::Dame ? 40 : (Type == EPet::Tourelle ? 15 : 5)); }
	virtual int32 StyleTir() const override;
	TWeakObjectPtr<AMobaHero> Maitre; TWeakObjectPtr<AMobaUnit> Proie, Porteur;
	EPet Type = EPet::Ours;
	float Duree = -1, ForceT = 0; int32 Rang = 1;
	/** Faucon et doubles : endroit ou aller, et ce qui arrive en route. */
	/** Course jouee par le double de Ravane. */
	UPROPERTY() TObjectPtr<class UAnimSequence> CourseSeq; bool bCourt = false;
	FVector But = FVector::ZeroVector; bool bVole = false; float Vol = 1200; TFunction<void(AMobaPet*)> Arrive; TFunction<void(AMobaPet*, AMobaUnit*)> Croise; TArray<TWeakObjectPtr<AMobaUnit>> Deja;
	void VaA(const FVector& P, float Vitesse) { But = P; bVole = true; Vol = Vitesse; Deja.Reset(); Porteur = nullptr; }
	/** Pion : frappe parce que son maitre l'ordonne. */
	void Frappe(AMobaUnit* T);
	/** Gland : degats de l'eclat. */
	FMobaHit Charge;
	bool Combat() const { return Type != EPet::Clone && Type != EPet::Faucon && Type != EPet::Pantin; }
protected:
	virtual void TickOrders(float Dt) override;
	virtual void Animate(float Dt) override;
	virtual float AttackDamageVs(const AMobaUnit* T) const override;
	virtual void PrepareCoup(AMobaUnit* T, FMobaHit& H) override;
	virtual bool bUsesProjectile() const override { return Type == EPet::Tourelle || Type == EPet::Tour || Type == EPet::Plante; }
	virtual FLinearColor ProjectileColor() const override;
	virtual float AnglePlace() const override { return ((int32)(GetUniqueID() % 5) - 2) * 25.f; }
private:
	void Os(FName Nom, const FVector& V);
	float ThinkT = 0, Route = 0, FluxT = 0; FVector Avant = FVector::ZeroVector; bool bOs = false; float Socle = 0;
};
