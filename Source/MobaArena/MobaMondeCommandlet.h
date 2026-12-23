#pragma once
#include "CoreMinimal.h"
#include "Commandlets/Commandlet.h"
#include "MobaMondeCommandlet.generated.h"
/** Dessine un monde du mode survie vu du ciel et en mesure les regions. -run=MobaMonde -graine=N -vers=dossier */
UCLASS()
class UMobaMondeCommandlet : public UCommandlet { GENERATED_BODY() public: virtual int32 Main(const FString& Params) override; };