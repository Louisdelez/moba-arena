#pragma once
#include "CoreMinimal.h"
#include "Components/PrimitiveComponent.h"
#include "GameFramework/Actor.h"
#include "MobaBati.generated.h"
class AMobaHero;
class UBodySetup;
class UMaterialInterface;
class UPointLightComponent;
class UStaticMeshComponent;

/** Ce que le jeu sait d'un batiment ou l'on entre, lu dans Content/Moba/Donnees/batis.txt (repere du batiment : facade vers +X, plancher a 0). */
struct FMobaPlanBati
{
	/** Un mur, un meuble, un escalier : centre, demi-tailles, angle, hauteur. */
	struct FBloc { FVector2D P = FVector2D::ZeroVector, E = FVector2D::ZeroVector; float A = 0, H = 0; bool bMur = false; };
	/** Hauteur ou les murs sont coupes, bas du toit, haut du toit ; demi-tailles de l'emprise. */
	float Coupe = 92, Murs = 500, Haut = 900; FVector2D Demi = FVector2D::ZeroVector;
	TArray<FBloc> Blocs; TArray<FVector2D> Contour, Portes, Caisses; TArray<FBox2D> Pieces;
	bool Dedans(const FVector2D& P) const;
	static const FMobaPlanBati* De(const FString& Nom);
};
/** Essais (MobaBatiEssai.cpp). */
void MobaVisiteBatis(class AMobaGameMode* G);

/** Tous les murs et les gros meubles d'un batiment, en un seul corps : ils arretent les champions et percent la carte des chemins, sans jamais compter comme un sol. */
UCLASS()
class MOBAARENA_API UMobaMurs : public UPrimitiveComponent
{
	GENERATED_BODY()
public:
	UMobaMurs();
	virtual void OnRegister() override;
	virtual UBodySetup* GetBodySetup() override { return Corps; }
	virtual FBoxSphereBounds CalcBounds(const FTransform& T) const override;
	virtual bool DoCustomNavigableGeometryExport(FNavigableGeometryExport& G) const override { return false; }
	virtual void GetNavigationData(FNavigationRelevantData& Data) const override;
	virtual bool IsNavigationRelevant() const override { return CanEverAffectNavigation(); }
private:
	UPROPERTY(Transient) TObjectPtr<UBodySetup> Corps;
	const FMobaPlanBati* Plan = nullptr;
};

/**
 * Batiment ou l'on entre. Trois modeles : le bas des murs, toujours la ; le haut (etages et toit) ; le dedans du rez-de-chaussee.
 * Le haut s'efface d'un bloc, juste avant qu'un champion que le joueur voit passe dessous ou derriere, ou des que le joueur voit le dedans par une porte ; on voit alors le dedans, murs coupes a mi-hauteur.
 * Les regles viennent des autres jeux vus de dessus : voir docs/ATELIER.md.
 */
UCLASS()
class MOBAARENA_API AMobaBati : public AActor
{
	GENERATED_BODY()
public:
	AMobaBati();
	virtual void BeginPlay() override;
	virtual void Tick(float Dt) override;
	/** Nom du plan dans batis.txt. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Moba") FString Nom;
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Moba") TObjectPtr<UStaticMeshComponent> Bas;
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Moba") TObjectPtr<UStaticMeshComponent> Haut;
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Moba") TObjectPtr<UStaticMeshComponent> Dedans;
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Moba") TObjectPtr<UMobaMurs> Murs;
	bool Contient(const FVector& P, float Marge = 0) const;
	/** Vrai si le haut du batiment, ferme, passe entre l'oeil et ce point. */
	bool Cache(const FVector& P, const FVector& Oeil) const;
	/** Vrai si un mur de batiment se dresse entre ces deux points (les meubles ne comptent pas). */
	static bool Mur(const UWorld* W, const FVector& A, const FVector& B);
	/** 0 : ferme ; 1 : ouvert. */
	float Ouvert = 0;
private:
	/** Le joueur, pres d'une porte, voit-il le dedans ? */
	bool Entrevoit(const FVector& P) const;
	void Montre(float O);
	const FMobaPlanBati* Plan = nullptr; FVector2D Debord = FVector2D::ZeroVector; /** avancee des toits, des balcons et des auvents */
	float Reste = 0, Prep = 0; bool bCoupe = false;
	UPROPERTY(Transient) TObjectPtr<UMaterialInterface> Entier;
	UPROPERTY(Transient) TObjectPtr<UMaterialInterface> Tranche;
	UPROPERTY(Transient) TArray<TObjectPtr<UPointLightComponent>> Lampes;
};