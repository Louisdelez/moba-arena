#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "MobaParticules.generated.h"

class UInstancedStaticMeshComponent;
class AMobaHero;

/** Les seize images de la planche T_Particules. */
namespace Img { enum Type : int32 { Lueur, Etoile, Fumee, Flamme, Eclat, Rune, Feuille, Entaille, Onde, Fissure, Poussiere, Eclair, Spirale, Trait, Plume, Cercle }; }
/** Face : tournee vers la camera. File : allongee dans le sens du vol. Sol : a plat. Dresse : verticale, posee sur son pied. */
namespace Pose { enum Type : int32 { Face, File, Sol, Dresse }; }

/** Un grain. La carte graphique calcule tout son vol : il ne coute rien une fois jete. */
struct FMobaGrain
{
	FVector P = FVector::ZeroVector, V = FVector::ZeroVector;
	float Vie = 0.5f, Grav = 0, Frein = 0;
	float T0 = 20, T1 = 0;                      // demi-taille au debut et a la fin
	FLinearColor C = FLinearColor::White;
	int32 Image = 0, Pose = 0;
	float Add = 1;                              // 1 : lumiere, 0 : matiere opaque
	float Etire = 1, Rot = 0, Tour = 0;         // Rot et Tour en radians
	float Opac = 1, Remous = 0;
	float JeuXY = 0, JeuZ = 0;                  // boucles : dispersion a chaque nouveau tour
	float Retard = 0;
};

/** Toutes les particules du jeu : un lot vif (combats) et un lot fixe qui boucle tout seul (ambiance). */
UCLASS()
class AMobaParticules : public AActor
{
	GENERATED_BODY()
public:
	AMobaParticules();
	virtual void BeginPlay() override;
	virtual void Tick(float Dt) override;
	/** Nul quand rien n'est affiche (parties simulees). */
	static AMobaParticules* Get(const UObject* Ctx);
	void Jette(const FMobaGrain& G);
	/** Tant qu'il existe, tout ce qui est jete est un sort : trait mince, couleur sans blanc, halo reduit. Les attaques de base, deja eteintes, n'en ont pas besoin. */
	struct FDoux { AMobaParticules* M; explicit FDoux(AMobaParticules* InM) : M(InM) { ++M->Doux; } ~FDoux() { --M->Doux; } FDoux(const FDoux&) = delete; };
	/** Elan ajoute a tout ce qui est jete : l'aura suit le champion qui court. */
	FVector Porte = FVector::ZeroVector;
	/** Eteint les boucles d'un batiment detruit, ou les rallume. */
	void Allume(const AActor* Foyer, bool bAllume);

private:
	static constexpr int32 NF = 24, MaxVif = 4096;
	void Ecrit(const FMobaGrain& G, TArray<float>& Out, bool bBoucle) const;
	void Ambiance();
	void Vacille(float Dt);
	void Vitrine(float Dt);
	void Boucle(const FMobaGrain& G, const AActor* Foyer = nullptr);

	UPROPERTY() TObjectPtr<UInstancedStaticMeshComponent> Vif;
	UPROPERTY() TObjectPtr<UInstancedStaticMeshComponent> Fixe;
	TArray<float> Tampon, Boucles;
	TMap<TWeakObjectPtr<const AActor>, TArray<int32>> Foyers;
	int32 Tete = 0, Doux = 0;
	/** Faux : ce grain-la est de trop. */
	static bool Adoucit(FMobaGrain& G);
	UPROPERTY() TArray<TObjectPtr<class UPointLightComponent>> Feux;   // lampes des braseros, qui vacillent
	TArray<float> Force;
	float VacilleT = 0, VitrineT = 0;
	bool bPret = false;
};

/** Recettes d'effets. Style : 0 neutre, puis un par champion (1 Kaldor, 2 Sylve, 3 Ignara, 4 Gorn, 5 Vesper, 6 Elwen...), 40 sbire mage, 41 boulet de canon, 42 tour, 43 marteau du super-sbire. */
namespace MobaFlux
{
	void Depart(const UObject* Ctx, int32 Style, const FVector& P, const FVector& Dir, const FLinearColor& C);
	void Sillage(const UObject* Ctx, int32 Style, const FVector& P, const FVector& Dir, const FLinearColor& C, float Taille);
	void Impact(const UObject* Ctx, int32 Style, const FVector& P, const FVector& Dir, const FLinearColor& C, float Taille);
	void Onde(const UObject* Ctx, int32 Style, const FVector& P, float R, const FLinearColor& C, bool bFort = false);
	void Elan(const UObject* Ctx, int32 Style, const FVector& P, const FVector& Dir, const FLinearColor& C);
	void Prepare(const UObject* Ctx, int32 Style, const FVector& P, float R, const FLinearColor& C, float T);
	void Colonne(const UObject* Ctx, const FVector& P, float R, float H, const FLinearColor& C, float Vie);
	void Coup(const UObject* Ctx, const FVector& P, const FVector& Dir, const FLinearColor& C, float Taille);
	/** Coup d'un sbire : entaille courte et etincelles de fer. */
	void Entaille(const UObject* Ctx, const FVector& P, const FVector& Dir, const FLinearColor& C, float Taille);
	/** Attaques de base des sbires et des champions : petites et mates, pour ne jamais passer pour un sort. */
	void TirDepart(const UObject* Ctx, int32 Style, const FVector& P, const FVector& Dir, const FLinearColor& C);
	void TirVol(const UObject* Ctx, int32 Style, const FVector& P, const FVector& Dir, const FLinearColor& C);
	void TirChoc(const UObject* Ctx, int32 Style, const FVector& P, const FVector& Dir, const FLinearColor& C);
	void Frappe(const UObject* Ctx, const FVector& P, const FVector& Dir, const FLinearColor& C, float Taille);
	/** Poussiere d'un pas lourd ou d'une roue. */
	void Pas(const UObject* Ctx, const FVector& Pieds, float Taille);
	void Foudre(const UObject* Ctx, const FVector& A, const FVector& B, const FLinearColor& C);
	void Mort(const UObject* Ctx, const FVector& Pieds, const FLinearColor& C, float R, bool bChampion);
	/** Marque au sol d'un clic : quatre eclats qui convergent. */
	void Clic(const UObject* Ctx, const FVector& P, const FLinearColor& C, float R);
	/** Dernier coup : quelques paillettes d'or, vues du seul joueur qui a frappe. */
	void Or(const UObject* Ctx, const FVector& P);
	/** Autel : eveille, en train d'etre pris, tenu par une equipe ; appele douze fois par seconde. */
	void Autel(const UObject* Ctx, const FVector& P, const FLinearColor& C, bool bEveille, bool bTenu, float Prise, const FLinearColor& CPrise);
	void Ruine(const UObject* Ctx, const FVector& Pieds, const FLinearColor& C, float R);
	/** Bouclier, vitesse, etourdissement, racines, potion... autour d'un champion ; appele dix fois par seconde. */
	void Aura(const AMobaHero* H);
}