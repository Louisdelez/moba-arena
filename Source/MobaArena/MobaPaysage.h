#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "MobaMonde.h"
#include "MobaPaysage.generated.h"

class UDirectionalLightComponent;
class UMaterialInstanceDynamic;
class UPointLightComponent;
class UProceduralMeshComponent;
class USkyLightComponent;
class UExponentialHeightFogComponent;
class UTexture2D;

/** Une lumiere que le monde demande : torche, foyer, cristal, lanterne. Les plus proches de la vue sont allumees. */
struct FMobaLueur { FVector P = FVector::ZeroVector; float R = 800, Force = 1; FLinearColor C = FLinearColor(1, 0.55f, 0.22f); bool bFlamme = true; };

/**
 * Ce que l'on voit du monde du mode survie : vingt-cinq dalles autour de la camera, fabriquees hors du fil du jeu,
 * un seul sol peint qui se repete tous les 256 metres, et chaque modele en un seul lot d'exemplaires.
 */
UCLASS()
class AMobaPaysage : public AActor
{
	GENERATED_BODY()
public:
	AMobaPaysage();
	void Prepare(FMobaMonde* M);
	void Suit(const FVector& Centre, float Dt);
	/** Epreuves : le monde tient dans 64 dalles, toutes gardees une fois faites ; part deja prete. */
	bool bTout = false; float Part() const { return FMath::Min(1.f, Vues.Num() / 64.f); }
	/** Tout ce qui entoure la vue est dessine. */
	bool Pret() const { return bPret; }
	/** Jour : 0 minuit, 0,5 midi. Grotte : la vue est sous terre. */
	void Ciel(float Jour, bool bGrotte, float Dt);
	/** Part de nuit, de 0 a 1 ; sous terre toujours 1. */
	float Nuit = 0;
	/** Lumieres qui bougent, redites a chaque image : lanternes, projectiles. */
	TArray<FMobaLueur> Mobiles;
	TArray<FMobaLueur> Autour(const FVector& P, float R) const;
	/** Ce qui se dressait sur cette case bascule, loin de celui qui l'a coupe. */
	void Tombe(const FIntPoint& T, const FVector& De);
	/** Touffes autour de la vue : numero de transparence et part ouverte. */
	struct FTouffe { int32 Id = -1, No = 0; float Ouvert = 0; }; TArray<FTouffe> Touffes;
	/** Modele et taille d'un gisement ; une taille negative est une echelle. */
	static FString Modele(const FMobaNoeud& N, uint8 Bio, bool bCueilli, float& Large);
	static TArray<FString> Besoins();

private:
	struct FPoses { int32 Lot = -1; TArray<FPrimitiveInstanceId> Ids; };
	struct FVue { FIntPoint C = FIntPoint(0, 0); TObjectPtr<UProceduralMeshComponent> Sol; TArray<FPoses> Decor, Objets; TArray<FMobaLueur> Lueurs; bool bSol = false; };
	struct FTravail { FMobaDalle D; TUniquePtr<FMobaTroncon> T; FThreadSafeBool bFini; int32 Tour = 0; };
	void Lance(const FIntPoint& C); void Recoit(FTravail& T); void Objets(FVue& V); void Enleve(TArray<FPoses>& L); void Oublie(FVue& V);
	int32 Lot(const FString& Nom, const FString& Matiere, bool bOmbre, uint8 Pochoir); void Met(TArray<FPoses>& L, int32 Lot, const TArray<FTransform>& T);
	void Lumieres();
	FMobaMonde* M = nullptr; TMap<FIntPoint, FVue> Vues; TMap<FIntPoint, TSharedPtr<FTravail, ESPMode::ThreadSafe>> Travaux; bool bPret = false; int32 Tours = 0; TMap<FString, int32> LotDe; float LumT = 0;
	UPROPERTY() TArray<TObjectPtr<UInstancedStaticMeshComponent>> Lots;
	UPROPERTY() TArray<TObjectPtr<UProceduralMeshComponent>> Reserve;
	UPROPERTY() TArray<TObjectPtr<UTexture2D>> Images;
	UPROPERTY() TObjectPtr<UMaterialInstanceDynamic> Mat;
	UPROPERTY() TArray<TObjectPtr<UPointLightComponent>> Lampes;
	UPROPERTY() TObjectPtr<AActor> Vide;
	UPROPERTY() TObjectPtr<UDirectionalLightComponent> Soleil;
	UPROPERTY() TObjectPtr<USkyLightComponent> Voute;
	UPROPERTY() TObjectPtr<UExponentialHeightFogComponent> Brume;
	float Lune0 = 3, Voute0 = 2.7f; FVector Vu = FVector::ZeroVector; bool bSousTerre = false; float CielT = 0;
	struct FFeuPose { FVector P; int32 Flux = -1; };
	struct FChute { FTransform De; FVector Axe; float T = 0; bool bArbre = true; }; TArray<FChute> Chutes; UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Troncs; void Bascule(float Dt);
};