#pragma once
#include "CoreMinimal.h"
#include "MobaEpreuve.h"
#include "MobaEpreuvesDonnees.h"
#include "MobaArene.generated.h"

/** Moments d'une manche. */
enum class ELice : uint8 { Marche, Entree, Combat };
/** Ce qu'une personne peut demander. */
namespace EVeut { enum Type : int32 { Choix, Relance, Forge, Relique, Pret }; }

/**
 * La Lice des Huit Fils : huit duos, un fil de cent points chacun. Entre deux combats, le marche : or, broderies, forge, reliques.
 * Puis chaque duo en affronte un autre dans l'une des huit arenes ; la toile se referme, et le perdant use son fil.
 */
UCLASS()
class AMobaArene : public AMobaEpreuve
{
	GENERATED_BODY()
public:
	static constexpr int32 NbDuos = 8;
	/** Des cartes a choisir. Sorte : 0 broderie, 1 relique, 2 forge, 3 decret. */
	struct FOffre { uint8 Sorte = 0, Palier = 0; int16 C[3] = { -1, -1, -1 }; uint8 P[3] = { 0, 0, 0 }; };
	/** Tout ce que valent les broderies d'un combattant, additionne une fois. */
	struct FSomme { float Fleurs = 1, Invo = 1, Garde = 0, Degats = 0, Loin = 0, TropPlein = 0, Partage = 0, Releve = 1, Acheve = 0, DonsOr = 0, Ralentis = 0, PvActuels = 0, Ensemble = 0, Traque = 0, Passeur = 0, Souffle = 0, Secours = 0, Taille = 1; bool bLames = false, bBond = false, bVoile = false; };
	struct FLutteur
	{
		TWeakObjectPtr<AMobaHero> H; int32 Duo = 0; TArray<int16> Brod; TArray<float> Cumul; TArray<FOffre> File; int32 Relances = 0; FMobaStats Forge; int32 NForge = 0, Defaites = 0, Vote = -1; bool bPret = false; FSomme Q;
		// Pendant un combat
		bool bReleve = false, bVoile = false, bPasse = false, bSouffle = false; float FeuT = 0, ReleveT = 0, RetourT = 0, SecoursT = 0, LamesT = 0, PasseT = 0, CardonT = 0, FoudreT = 0; int32 EclairR = -10;
		// Ce qu'il a fait
		float Donne = 0, Recu = 0, Soins = 0, DonneR = 0;
		// L'ordinateur
		int32 Force = 1; float Humeur = 0, OffreT = 0, AchatT = 0, BaladeT = 0, FuiteT = 0, VuT = 0, FixeT = 0, DetourT = 0; int32 Fixe = 0; double Pense = 0; float Ecoule = 0.2f; FVector FixeP = FVector::ZeroVector, Detour = FVector::ZeroVector; TWeakObjectPtr<AMobaHero> Vu;
	};
	struct FDuo { int32 Repos = 0, Vie = 100, Place = 0, Victoires = 0, Suite = 0; int32 Der = 0; float DerT = 0; TArray<int8> Contre; int32 Zone = -1, Duel = -1; };
	struct FPlante { FVector P = FVector::ZeroVector; float T = 0; bool bOuverte = false; float Vu = 0; };
	/** Pilier d'Ocre : 0 debout, 1 il penche, 2 couche. */
	struct FPilier { FVector P = FVector::ZeroVector; uint8 Etat = 0; float T = 0, Cap = 0; };
	struct FDuel
	{
		int32 A = 0, B = 0, Zone = 1; bool bFini = false, bRentre = false; int32 Gagne = -1; float FinT = 0, T = 0, PilierT = 8, LaveT = 6, LaveM = 0; uint8 LaveE = 0; int32 LaveN = 0; FVector2D C0 = FVector2D::ZeroVector; float R0 = 2100, R = 2100;
		TArray<FPlante> Fleurs, Cardons; TArray<FPilier> Piliers;
	};
	TArray<FLutteur> Tous; TArray<FDuo> Duos; TArray<FDuel> Duels;
	int32 Manche = 0; ELice Moment = ELice::Marche; float Reste = 0, Dure = 1; int32 Decret = -1, Votes[3] = { -1, -1, -1 }; bool bVote = false, bFinie = false; int32 MaPlace = 0;

	virtual uint8 Genre() const override { return 1; }
	virtual void Prepare() override;
	virtual FVector Arrivee(int32 Place) override;
	virtual EMobaTeam CampDe(int32 Place) const override;
	virtual void Depart() override;
	virtual void Avance(float Dt) override;
	virtual void AvanceMiroir(float Dt) override;
	virtual void Besoins(TArray<FString>& L) const override;
	virtual void Mort(AMobaUnit* V, AMobaHero* Par) override;
	virtual void Blesse(AMobaUnit* V, AMobaUnit* S, float Total, const FMobaHit& Hit) override;
	virtual void Stats(const AMobaHero* H, FMobaStats& B) const override;
	virtual float Mesure(AMobaUnit* V, AMobaUnit* S, const FMobaHit& Hit) override;
	virtual void Soigne(AMobaUnit* U, float Rendu, float Trop) override;
	virtual bool Comptoir(const AMobaHero* H) const override;
	virtual float KInvo(const AMobaHero* H) const override;
	virtual bool Bondit(AMobaHero* H, const FVector& Vers) override;
	virtual bool Pare(AMobaHero* H) override;
	virtual bool Sauve(AMobaHero* H) override;
	virtual void Regles(const AMobaHero* H, TArray<const FMobaRegleMod*>& Out) const override;
	virtual void Pense(AMobaHero* H) override;
	virtual bool Voit(const AMobaUnit* Qui, const AMobaUnit* Cible) const override;
	virtual void Fait(AMobaHero* H, int32 Quoi, int32 A) override;
	virtual void Acheve(bool bGagne) override;
	virtual float Regard(const AMobaUnit* U) const override;
	virtual int32 ZoneVue() const override;
	virtual void Montre(float Dt) override;
	virtual bool Cercle(FVector2D& C, float& R) const override;

	FLutteur* Trouve(const AMobaHero* H); const FLutteur* Trouve(const AMobaHero* H) const { return const_cast<AMobaArene*>(this)->Trouve(H); }
	FLutteur* Equipier(const FLutteur& L); const FLutteur* Equipier(const FLutteur& L) const { return const_cast<AMobaArene*>(this)->Equipier(L); }
	FDuel* DuelDe(const FLutteur& L); const FDuel* DuelDe(const FLutteur& L) const { return const_cast<AMobaArene*>(this)->DuelDe(L); }
	/** Un fil est un duo ; 0 est toujours celui de la personne qui joue ici. */
	FLinearColor CouleurDuo(int32 D) const; static const TCHAR* NomDuo(int32 D); int32 TeinteDe[NbDuos] = { 0, 1, 2, 3, 4, 5, 6, 7 };
	int32 EnVie() const { int32 N = 0; for (const FDuo& D : Duos) { N += D.Place == 0; } return N; }
	int32 Usure() const { const FMobaLice& L = Moba::Lice(); return L.Degats.Num() ? L.Degats[FMath::Clamp(Manche - 1, 0, L.Degats.Num() - 1)] : 20; }
	const FMobaDecret* LeDecret() const { const FMobaLice& L = Moba::Lice(); return L.Decrets.IsValidIndex(Decret) ? &L.Decrets[Decret] : nullptr; }
	float FeuT() const { const FMobaDecret* D = LeDecret(); return Moba::Lice().Feu * (D ? D->Feu : 1.f); }
	bool EnCombat(const FLutteur& L) const { const FDuel* D = DuelDe(L); return D && !D->bRentre && Moment != ELice::Marche; }
	static bool Va(const AMobaHero* H, EPour P);
	/** Nom, texte et image d'une carte proposee. */
	void Carte(const FOffre& O, int32 i, FString& Nom, FString& Texte, FString& Image, FLinearColor& C) const;
	void Coud(FLutteur& L, int32 Broderie);

	// --- En ligne (MobaAreneReseau.cpp) ---
	void PlieEtat(FMobaPli& A); void PlieDuos(FMobaPli& A); void PlieLutteur(FMobaPli& A, int32 i); void PlieMoi(FMobaPli& A, AMobaHero* H); void PlieDuel(FMobaPli& A, AMobaHero* H);
	/** Chez le joueur : son duo est elimine, ou la partie est finie. */
	void Sort(int32 Place); void Clot(bool bG); FString Resume() const;

private:
	void NouvelleManche(); void Ouvre(FLutteur& L, uint8 Sorte, uint8 Palier); void Tire(FLutteur& L, FOffre& O, int32 Seule = -1); void Prend(FLutteur& L, int32 i); void Additionne(FLutteur& L);
	void Apparie(); void Tranche(); uint8 Hasard2() const; void Commence(); void Lutte(FDuel& D, float Dt); void Plantes(FDuel& D, float Dt); void Machines(FDuel& D, float Dt); void Effets(FLutteur& L, FDuel& D, float Dt); void Finit(FDuel& D, int32 Gagne); void Rentre(FDuel& D); void Eteint(FLutteur& L); void Classe(int32 Duo, int32 Place);
	void Grandit(FLutteur& L, int32 Quand); float Paire(const FLutteur& L) const; void Conduite(FLutteur& C, AMobaHero* H); void AuMarche(FLutteur& C, AMobaHero* H); bool Bloque(FLutteur& C, AMobaHero* H); FVector Dans(const FDuel& D, const FVector2D& P) const;
	void Couche(FDuel& D, FPilier& P); void Debout(FPilier& P, bool bOui);
	void Vide(FDuel& D); float SortieT = 0; int32 GensSortis = 0; uint8 PalierR = 0; float VoteT = 0, AttenteT = 0; TArray<int32> Mercerie; bool bPartage = false;
	UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> VFleurs; UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> VCardons; UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> VPiliers; UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> VPasses; UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> VHerses; UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> VLames;
	ELice MomentVu = ELice::Marche; float HerseH = 0, LamesA = 0, LueurT = 0;
};