#pragma once
#include "CoreMinimal.h"
#include "Animation/AnimInstance.h"
#include "Animation/AnimInstanceProxy.h"
#include "MobaBeteAnim.generated.h"

class UAnimSequence;
class USkeletalMesh;

/** Mouvements d'une creature a squelette (fabriques par Art/betes.py). */
enum class EGeste : uint8 { Repos, Marche, Course, Attaque, Attaque2, Bond, Appel, Mort, Mort2, Vol, Attaque3, Nb };

/** Melange des poses, calcule hors du fil principal. */
USTRUCT()
struct FMobaBeteProxy : public FAnimInstanceProxy
{
	GENERATED_BODY()
	FMobaBeteProxy() {}
	FMobaBeteProxy(UAnimInstance* I) : FAnimInstanceProxy(I) {}
	virtual void PreUpdate(UAnimInstance* I, float Dt) override;
	virtual bool Evaluate(FPoseContext& Sortie) override;
private:
	/** Une couche se pose sur les precedentes avec son poids. */
	struct FCouche { const UAnimSequence* S = nullptr; float T = 0, Poids = 0; };
	FCouche Marche, Course, Repos; float Elan = 0, Galop = 0;
	TArray<FCouche, TInlineAllocator<2>> Gestes;
	FName OsVise, OsTord; float Vise = 0, Roue = 0; FQuat Tord = FQuat::Identity; TArray<FName, TInlineAllocator<4>> OsRoues;
};

/**
 * Anime les betes, invocations et monstres : repos, marche et course melanges selon la vitesse reelle
 * (les pattes suivent le sol), coups et bonds poses par-dessus, mort tenue jusqu'a la disparition.
 */
UCLASS(Transient, NotBlueprintable)
class MOBAARENA_API UMobaBeteAnim : public UAnimInstance
{
	GENERATED_BODY()
public:
	void Prepare(const FString& Nom);
	/** Joue un geste en Duree secondes ; Contact : instant ou le coup porte (celui des images est a 40 %). */
	void Geste(EGeste G, float Duree = 0, float Contact = 0, float Entree = 0.07f);
	/** Coup normal : alterne les deux attaques, ou force la premiere / la seconde. */
	void Coup(float Duree, float Contact, int32 Laquelle = -1);
	bool A(EGeste G) const { return Clips.IsValidIndex((int32)G) && Clips[(int32)G]; }
	float Duree(EGeste G) const;
	bool EnGeste(EGeste G) const;
	/** Os qui tourne pour viser (degres), sans que le socle bouge. */
	FName OsVise; float Vise = 0;
	/** Os ploye par-dessus le mouvement (etourdissement). */
	FName OsTord; FRotator Tord = FRotator::ZeroRotator;
	/** Roues : elles tournent selon la distance parcourue (radians), sans jamais glisser. */
	TArray<FName> OsRoues; float Roue = 0;
	/** Allure imposee (cm par seconde) a un corps qui sert de modele aux autres sans bouger ; negative : aucune. */
	float Force = -1;
	/** Decale la foulee (0 a 1) : des voisins ne marchent pas au pas. */
	void Decale(float P) { Phase = FMath::Frac(P); TRepos = P * 2; }

	/** Modele a squelette d'un nom "SM_..." ; nul si la creature n'en a pas. */
	static UAnimSequence* Cavalier();
	static USkeletalMesh* Corps(const FString& NomModele, FString& Court);

protected:
	virtual void NativeUpdateAnimation(float Dt) override;
	virtual FAnimInstanceProxy* CreateAnimInstanceProxy() override { return new FMobaBeteProxy(this); }
	virtual void DestroyAnimInstanceProxy(FAnimInstanceProxy* P) override { delete P; }

private:
	friend struct FMobaBeteProxy;
	struct FJoue { EGeste G = EGeste::Nb; double Debut = 0; float Duree = 1, Contact = 0, Entree = 0.07f; };
	float TempsDe(const FJoue& J, float U) const;
	float PoidsDe(const FJoue& J, float U) const;

	UPROPERTY() TArray<TObjectPtr<UAnimSequence>> Clips;
	FJoue Actuel, Ancien;
	float VMarche = 0, VCourse = 0;       // cm par seconde a vitesse normale
	float Phase = 0, TRepos = 0, Elan = 0, Galop = 0, Allure = 0; int32 Tour = 0; FVector Avant = FVector::ZeroVector; bool bVu = false;
};
