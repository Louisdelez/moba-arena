#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "MobaData.h"
#include "MobaMiroir.h"
#include "MobaMonde.h"
#include "MobaUnit.h"
#include "MobaEpreuve.generated.h"

class AMobaGameMode;
class AMobaHero;
class AMobaPaysage;
class UStaticMeshComponent;

/** Ce que les deux epreuves (la Lice et la Nuee) ont en commun : un monde place a la main, son paysage, la vue et les deplacements. */
UCLASS(Abstract)
class AMobaEpreuve : public AActor
{
	GENERATED_BODY()
public:
	AMobaEpreuve();
	static AMobaEpreuve* Ouvre(AMobaGameMode* G);
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;
	TUniquePtr<FMobaMonde> M; UPROPERTY() TObjectPtr<AMobaPaysage> Paysage;
	AMobaGameMode* Jeu() const;
	const FMobaGraine::FZone& Zone(int32 i) const { return M->G->Zones[FMath::Clamp(i, 0, M->G->Zones.Num() - 1)]; }

	// --- Entrer ---
	virtual uint8 Genre() const { return 1; }
	virtual void Prepare() {}
	virtual FVector Naissance() const { return Sol(Zone(0).C + FVector2D(0, 200)); }
	virtual FVector Arrivee(int32 Place) { return Naissance(); }
	virtual EMobaTeam CampDe(int32 Place) const { return EMobaTeam::Blue; }
	FVector Regarde0() { return Arrivee(0); }
	virtual void Approche(float Dt); virtual bool Pret() const; virtual float Part() const;
	virtual void Depart() {}
	virtual void Avance(float Dt) {}
	virtual void AvanceMiroir(float Dt) {}
	/** Modeles du decor place, a charger avec le reste. */
	virtual void Besoins(TArray<FString>& L) const;

	// --- Regles ---
	virtual void Mort(AMobaUnit* V, AMobaHero* Par) {}
	virtual void Blesse(AMobaUnit* V, AMobaUnit* S, float Total, const FMobaHit& Hit) {}
	virtual void Stats(const AMobaHero* H, FMobaStats& B) const {}
	/** Ce qui multiplie un coup, avant l'armure. */
	virtual float Mesure(AMobaUnit* V, AMobaUnit* S, const FMobaHit& Hit) { return 1; }
	/** Un soin vient d'etre rendu ; Trop : ce qui depassait. */
	virtual void Soigne(AMobaUnit* U, float Rendu, float Trop) {}
	/** Ce qui multiplie les soins d'un champion. */
	virtual float KSoin(const AMobaUnit* U) const { return 1; }
	virtual bool Comptoir(const AMobaHero* H) const { return false; }
	virtual float KInvo(const AMobaHero* H) const { return 1; }
	/** La fuite d'invocateur devient un bond ; faux : elle reste ce qu'elle est. */
	virtual bool Bondit(AMobaHero* H, const FVector& Vers) { return false; }
	/** Un voile arrete-t-il ce sort ? */
	virtual bool Pare(AMobaHero* H) { return false; }
	/** Derniere chance avant de tomber. */
	virtual bool Sauve(AMobaHero* H) { return false; }
	virtual void Regles(const AMobaHero* H, TArray<const FMobaRegleMod*>& Out) const {}
	virtual void Pense(AMobaHero* H) {}
	virtual bool Voit(const AMobaUnit* Qui, const AMobaUnit* Cible) const;
	/** Un ordre venu de l'ecran. */
	virtual void Fait(AMobaHero* H, int32 Quoi, int32 A) {}
	void Demande(int32 Quoi, int32 A = 0);
	virtual void Remplit(int32 (&Sorts)[2]) const;
	/** Tests : la partie se finit maintenant, gagnee ou perdue. */
	virtual void Acheve(bool bGagne) {}

	// --- Montrer ---
	virtual void Vision(); /** Pas de brouillard : tout se voit. */ virtual bool Clair() const { return false; }
	virtual float Regard(const AMobaUnit* U) const { return 1400; }
	virtual int32 ZoneVue() const { return 0; }
	virtual void Image(float Dt);
	virtual void Montre(float Dt) {}
	/** Tient la camera dans ce qui existe. */
	virtual void CadreVue(FVector& L) const;
	/** Cercle hors duquel la toile mord ; faux : aucun. */
	virtual bool Cercle(FVector2D& C, float& R) const { return false; }

	FVector Sol(const FVector2D& P) const { return FVector(P.X, P.Y, M->Sol(P.X, P.Y)); }
	FVector Pres(const FVector2D& P, float R = 1500) const { FVector Q(P, 0); M->Proche(Q, R, true, Q); return Q; }
	/** Conduit un champion ailleurs, sans qu'il marche. */
	void Mene(AMobaHero* H, const FVector& P, bool bEffet, bool bVue = true);
	/** Tout ce qui restait du combat s'efface : etats, recharges, compagnons, zones. */
	void Neuf(AMobaHero* H, bool bRecharges = true);
	/** Releve un champion la ou il est tombe. */
	void Ranime(AMobaHero* H, float Part, float Intouche);
	/** Taille du corps, en part de la sienne. */
	static void Gabarit(AMobaHero* H, float K);

protected:
	/** Un modele pose par le jeu, garde d'une image a l'autre. Rend nul si le modele n'existe pas. */
	UStaticMeshComponent* Chose(TArray<TObjectPtr<UStaticMeshComponent>>& L, int32 i, const TCHAR* Modele, const FVector& P, const FRotator& R, float K = 1);
	static void Cache(TArray<TObjectPtr<UStaticMeshComponent>>& L, int32 Des = 0);
};