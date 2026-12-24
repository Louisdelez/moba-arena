#pragma once
#include "CoreMinimal.h"
#include "Animation/AnimInstance.h"
#include "Animation/AnimInstanceProxy.h"
#include "MobaHeroAnim.generated.h"

/** Pose du graphe (attente, marche, course, pieds au sol), puis le geste par-dessus : le torse frappe, les jambes courent. */
USTRUCT()
struct FMobaHeroProxy : public FAnimInstanceProxy
{
	GENERATED_BODY()
	FMobaHeroProxy() {}
	FMobaHeroProxy(UAnimInstance* I) : FAnimInstanceProxy(I) {}
	virtual void PreUpdate(UAnimInstance* I, float Dt) override;
	virtual bool Evaluate(FPoseContext& Sortie) override;
private:
	float Elan = 0;
};

/** Parent de ABP_Unarmed (rattache par Scripts/heros_anim.py). */
UCLASS()
class MOBAARENA_API UMobaHeroAnim : public UAnimInstance
{
	GENERATED_BODY()
public:
	/** Emplacement des gestes de combat ; ceux de DefaultSlot prennent toujours le corps entier. */
	static const FName Haut;
	static FName Emplacement(const UAnimInstance* I);
protected:
	virtual void NativeUpdateAnimation(float Dt) override;
	virtual FAnimInstanceProxy* CreateAnimInstanceProxy() override { return new FMobaHeroProxy(this); }
	virtual void DestroyAnimInstanceProxy(FAnimInstanceProxy* P) override { delete P; }
private:
	friend struct FMobaHeroProxy;
	float Elan = 0;
};
