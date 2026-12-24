#pragma once
#include "CoreMinimal.h"
#include "MobaCreatures.h"
#include "MobaTerresBetes.generated.h"

class AMobaTerres;

/** Tout ce qui vit dans les Terres Decousues. Les cinq premiers sont ceux de GTerreBetes, dans l'ordre ; a partir de 30, les boss. */
namespace ESauv { enum Type : int32 { Lainier, Cornebrousse, Caquet, Fouisson, Levraut, Decousu = 10, Flecheur, Tisserelle, Suintant, Nocturin, Taupard, Loup, Louvard, Rapace, Vasard, Roncier, Gardeau, Golem, Colosse = 30, Filandiere, Silure, Vouivre, Ravaudeur, Nb }; }

UCLASS()
class MOBAARENA_API AMobaSauvage : public AMobaMonster
{
	GENERATED_BODY()
public:
	static constexpr int32 Type0 = 40;
	int32 Genre = 0, BeteId = 0, Lieu = -1; bool bAmie = false, bRaid = false, bFend = true, bBebe = false;
	virtual bool Paisible() const override { return Genre < 10; } bool EstBoss() const { return Genre >= 30; }
	/** Modele, nom et chiffres d'un genre, a un niveau. */
	void Nait(int32 InGenre, const FVector& P, int32 Niveau, bool bChef, float Taille = 1);
	static const TCHAR* NomDe(int32 Genre); static bool Existe(int32 Genre);
	void Calme(); void Grandit(float Age);
	TWeakObjectPtr<AMobaUnit> Suivi2; float SuitT = 0; float NePartT = 0;
	/** Boss : ce que ses adversaires reunis ont ajoute a sa vie. */
	float Renfort = 1;

	virtual int32 GoldValue() const override; virtual int32 XPValue() const override;
	virtual float TakeHit(AMobaUnit* Source, const FMobaHit& Hit) override;
	virtual void Die(AMobaUnit* Killer) override;
	virtual void PlieFiche(FMobaPli& A) override;
protected:
	virtual void TickOrders(float Dt) override;
	virtual void OnAttackLaunched(AMobaUnit* Target) override;
	virtual int32 CoupSuivant() const override;
	virtual bool bUsesProjectile() const override; virtual FName ProjectileMesh() const override; virtual float ProjectileSpeed() const override { return Genre == ESauv::Silure ? 1100.f : 1350.f; } virtual float ArcTir() const override { return Genre == ESauv::Flecheur ? 0.10f : 0.f; }
	virtual int32 StyleTir() const override { return 240; } virtual float TailleTir() const override { return EstBoss() ? 1.1f : 0.5f; }
	virtual FLinearColor ProjectileColor() const override;
private:
	AMobaTerres* Te() const;
	void Promene(float Dt); bool Pouvoir(AMobaUnit* T, float Dt); bool Force2(const FVector& But, float Dt);
	/** Zone annoncee au sol, puis degats a tous ceux qui y sont encore. */
	void Zone(const FVector& P, float R, float Delai, float Degats, float Slow, const FLinearColor& C);
	float SensT = 0, BarreT = 0, CasseT = 0, CheminT = 0, PouvT = 4, Pouv2T = 9, BrulT = 0, PerduT = 0, MS0 = 300, HP0 = 100, AD0 = 10; int32 Tour = 0; bool bMi = false;
};