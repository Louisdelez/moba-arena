#pragma once
#include "CoreMinimal.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "MobaMarche.generated.h"

/** Le sol de la carte, releve une fois pour toutes a mesure qu'on y marche : tous les 50 cm, la hauteur ou se pose un corps, et la place libre autour de chaque case. */
class FMobaSol
{
public:
	static FMobaSol& Ici() { static FMobaSol S; return S; }
	/** Hauteur du sol sous P, pour un corps de ce rayon qui s'apprete a avancer de Pas. Faux si le sol fait une marche, ou si un mur est a portee : c'est alors au moteur de juger. */
	bool Lit(const UPrimitiveComponent* Corps, const FVector& P, float Pieds, float Rayon, float Pas, float& Z, FVector* Pente = nullptr);
	int32 NbLisses = 0, NbCases = 0;
	/** Pas legers, pas confies au moteur, unites au repos ; et pourquoi une case est refusee : pas de sol, pente, marche, mur. */
	int64 Fait[3] = {}; int32 Refus[4] = {}; FString Bilan() const;
	/** Un mur vient d'apparaitre ou de tomber : le sol autour sera releve a nouveau. */
	void Oublie(const FVector& P, float Rayon);
	/** Epreuve de verite (moba.Marche 2) : le moteur refait chaque pas leger. Pas refaits, murs traverses, somme et maximum des ecarts de hauteur, pas a plus de 4 cm. */
	int64 Vrais = 0, Murs = 0, Loin = 0; double Ecart = 0; float Pire = 0;
private:
	static constexpr float Cote = 50.f, Vide = -1e9f, Inconnu = 1e9f;
	struct FBloc { float Z[32 * 32]; uint8 Etat[32 * 32] = {}; FBloc() { for (float& V : Z) { V = Inconnu; } } };      // Etat : 0 jamais vue, 1 au moteur, sinon la place libre (voir Places)
	TWeakObjectPtr<const UWorld> Monde; TArray<TUniquePtr<FBloc>> Blocs; double X0 = 0, Y0 = 0; int32 Nx = 0, Ny = 0;
	FBloc* Bloc(int32 x, int32 y);
	float Sonde(const UPrimitiveComponent* Corps, double X, double Y, float Pieds) const;
	float Sommet(const UPrimitiveComponent* Corps, int32 x, int32 y, float Pieds);
	uint8 Juge(const UPrimitiveComponent* Corps, int32 x, int32 y, float Pieds);
};
/** La marche de tout ce qui bouge. Sur un sol lisse et degage, l'unite glisse sans interroger la physique : meme vitesse, meme acceleration, meme demi-tour, dix fois moins de calcul. Ailleurs (murs, marches, chute), le moteur fait comme toujours. */
UCLASS()
class UMobaMarche : public UCharacterMovementComponent
{
	GENERATED_BODY()
public:
	UMobaMarche();
	/** L'unite decide, puis elle marche, dans la meme image : un ordre se voit tout de suite, au lieu d'attendre deux ou trois images. */
	virtual void RegisterComponentTickFunctions(bool bRegister) override;
	virtual void TickComponent(float Dt, ELevelTick Type, FActorComponentTickFunction* F) override;
	/** Les gestes se jouent sur place : seuls les ordres deplacent une unite. Les coups des mannequins portent un deplacement du corps ; la marche legere ne le lit pas, il s'accumulait,
	    et le premier pas confie au moteur (pres d'un mur) le depensait d'un coup : jusqu'a 40 m en une image. */
	virtual void TickCharacterPose(float Dt) override;
	/** Vrai si l'unite peut se decaler d'un pas sans tester les murs. */
	bool Degage(float Pas) const;
private:
	void Chemin(float Dt);
	bool Leger(float Dt);
	void Verifie(const FVector& De);
};