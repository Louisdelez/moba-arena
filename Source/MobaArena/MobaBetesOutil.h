#pragma once
#include "CoreMinimal.h"
#include "Kismet/BlueprintFunctionLibrary.h"
#include "MobaBetesOutil.generated.h"

class UMaterialInterface;

/** Atelier : transforme un fichier .rig (Art/squelette.py) en squelette, modele et mouvements. Sans effet dans un jeu livre. */
UCLASS()
class MOBAARENA_API UMobaBetesOutil : public UBlueprintFunctionLibrary
{
	GENERATED_BODY()
public:
	/** Renvoie les chemins crees, ou une seule ligne commencant par ECHEC. */
	UFUNCTION(BlueprintCallable, Category = "Moba") static TArray<FString> Importe(const FString& Fichier, const FString& Dossier, const FString& Nom, const TArray<UMaterialInterface*>& Matieres);
	/** Noms des images peintes du fichier : le corps, puis la seconde matiere s'il y en a une. */
	UFUNCTION(BlueprintCallable, Category = "Moba") static TArray<FString> Images(const FString& Fichier);
};
