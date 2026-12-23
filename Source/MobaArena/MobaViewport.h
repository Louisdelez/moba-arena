#pragma once
#include "CoreMinimal.h"
#include "Engine/GameViewportClient.h"
#include "MobaViewport.generated.h"

/** La fenetre du jeu transmet les vraies lettres du clavier aux champs de texte : accents, points, majuscules. */
UCLASS()
class MOBAARENA_API UMobaViewport : public UGameViewportClient
{
	GENERATED_BODY()
public:
	virtual bool InputChar(FViewport* V, int32 Id, TCHAR C) override;
};
