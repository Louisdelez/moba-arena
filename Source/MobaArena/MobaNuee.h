#pragma once
#include "CoreMinimal.h"
#include "MobaBeteAnim.h"
#include "MobaCreatures.h"
#include "MobaEpreuve.h"
#include "MobaHero.h"
#include "MobaNueeDonnees.h"
#include "MobaNuee.generated.h"

class UInstancedStaticMeshComponent;
class USkeletalMeshComponent;
class AMobaNuee;

/** Un monstre de la foule. Il ne pense pas seul : la Nuee les mene tous ensemble, et ils partagent les mouvements de quelques meneurs. */
UCLASS()
class AMobaBete : public AMobaCreature
{
	GENERATED_BODY()
public:
	AMobaBete();
	virtual void BeginPlay() override;
	/** Place dans la foule ; sorte de monstre ; 0 foule, 1 elite, 2 meneur, 3 celui de la fin. */
	int32 Rang = 0, Sorte = -1; uint8 Grade = 0; bool bLa = false;
	float Tete = 170, Coup = 0, Force = 10, Vit = 230, PenseT = 0, Chute = 0, TexteT = 0, TexteS = 0, SautT = 0, FeuNueeT = 0, Tangue = 0; FVector2D Vers = FVector2D::ZeroVector, Elan = FVector2D::ZeroVector; bool bDroit = true, bPris = false, bEcran = false; int8 Cible = -1;
	/** Derniere morsure de chaque meule ou flaque, par joueur. */
	float Mord[4] = {}, Flaque[4] = {}; FVector2D CibleR = FVector2D::ZeroVector; float FlashV = 0, LacetR = 0; uint8 Bouge = 0, NbCoups = 0, NbGestes = 0, GesteQ = 0;
	virtual float HeadHeight() const override { return Tete; }
	virtual void Die(AMobaUnit* Killer) override;
	virtual void TombeMiroir() override;
	/** Prend un corps et des chiffres. */
	void Nait(int32 InSorte, uint8 InGrade, const FVector& Ici, AMobaNuee* N);
	void Range();
protected:
	friend class AMobaNuee;
};

/** Quadrille ou l'on cherche qui est pres de quoi. */
namespace EQuad { constexpr float Case = 150, Cote = 21600; constexpr int32 N = 144; }
namespace EVeutN { enum Type : int32 { Choix, Relance, Refus }; }

/**
 * La Nuee : une poignee de champions contre une foule qui grossit pendant quinze minutes, puis contre ce qui la mene.
 * Les armes frappent seules ; les perles des morts font monter de niveau, et chaque niveau offre trois cartes.
 */
UCLASS()
class AMobaNuee : public AMobaEpreuve
{
	GENERATED_BODY()
public:
	static constexpr int32 MaxFoule = 280, MaxArmes = 5, MaxPassifs = 6, Duree = 900, NbCases = 256;
	/** Une carte proposee. Sorte : 0 arme, 1 passif, 2 evolution, 3 pacte, 4 or, 5 soin. */
	struct FCarteN { uint8 Sorte = 4; int16 I = 0; uint8 Niv = 1; };
	struct FArme { int16 I = 0; uint8 Niv = 1; bool bEvo = false; float CD = 0.4f, A = 0, Donne = 0; /** Degats en centaines, tels que les autres les apprennent. */ int32 Dit = 0; };
	struct FPassif { int16 I = 0; uint8 Niv = 1; };
	struct FJoueur
	{
		TWeakObjectPtr<AMobaHero> H; TArray<FArme> Armes; TArray<FPassif> Passifs; TArray<int16> Pactes; uint8 Atelier[20] = {}; float V[EBon::Nb] = {};
		TArray<FCarteN> Offre; bool bPacte = false; int32 AChoisir = 0, Relances = 0, Vies = 0, PactesDus = 0; float Faveur[4] = {};
		float ATerre = 0, ReleveT = 0, RetourT = 0, ContactT = 0, PasT = 0; int32 Chutes = 0, Tues = 0; float Donne = 0, Or = 0; FVector2D Avant = FVector2D::ZeroVector;
		/** Ce qu'un coffre vient de donner, montre un instant. */
		TArray<FCarteN> Butin; float ButinT = 0;
		// L'ordinateur
		float ChoixT = 0, SortT = 0, Humeur = 0; double Pense = 0; FVector2D But = FVector2D::ZeroVector;
	};
	TArray<FJoueur> Tous; int32 Terre = 0; float Temps = 0; int32 Niveau = 1, Tues = 0; float XP = 0, Besoin = 5; bool bPause = false, bFinie = false, bGagne = false; float PauseT = 0;

	/** Ce qui traine au sol. */
	enum ERam : uint8 { Perle1, Perle2, Perle3, Piece, Soin, Aimant, Mine, Fureur, Vent, Pierre, Appel, Coffre, Bobine, NbRam };
	struct FRamasse { FVector2D P = FVector2D::ZeroVector; uint8 Sorte = 0; int8 Vers = -1; float V = 1, T = 0, Vi = 0; int32 Id = 0; };
	TArray<FRamasse> Sol_; int32 ProchainRam = 1;
	/** Un tir en vol. Genre : 0 droit, 1 cherche sa proie, 2 va et revient, 3 fond sur les blesses. */
	struct FTrait { FVector2D P, V; float R = 40, Deg = 10, Vie = 1, Cap = 0, T = 0, Eclate = 0, Vol = 0; uint8 Genre = 0, Mod = 0; int16 Perce = 1; int8 Qui = 0, Arme = 0; bool bRetour = false; int32 Proie = -1; TArray<int16, TInlineAllocator<12>> Touches; };
	TArray<FTrait> Traits, Neufs;      // Neufs : nes pendant que les autres volent
	/** Une chose qui dure au sol. Genre : 0 braises, 1 ronces, 2 encre, 3 automate, 4 rayon. */
	struct FNappe { FVector2D P; float R = 100, Deg = 10, T = 0, Dure = 1, Tic = 0, Cadence = 0.5f, A = 0, Ral = 0, Vie = 0, Portee = 800, Eclate = 0; uint8 Genre = 0; int8 Qui = 0, Arme = 0; };
	TArray<FNappe> Nappes;
	/** Un coup qui tombera dans un instant. bNous : il blesse les champions. Style : 0 onde, 1 pot, 2 comete, 3 foudre, 4 obus. */
	struct FChute { FVector2D P, De; float T = 0, T0 = 1, R = 100, Deg = 10, Pousse = 0, Etourdit = 0; int8 Qui = 0, Arme = 0; bool bNous = false, bSuit = false; uint8 Style = 0; FLinearColor C = FLinearColor::White; int32 Id = 0; float Quand = 0; };
	TArray<FChute> Chutes;
	struct FBalle { FVector2D P, V; float R = 26, Deg = 20, Vie = 5; uint8 Mod = 0; int32 Id = 0; FVector2D De = FVector2D::ZeroVector; float Ne = 0; };
	TArray<FBalle> Balles;
	struct FMachine { FVector2D P; float CD = 20, Charge = 0, Actif = 0, A = 0, TicT = 0; }; TArray<FMachine> Machines;
	/** Un defi. Genre : 0 tenir un cercle, 1 abattre une proie, 2 ramasser des bobines ; -1 aucun. */
	struct FDefi { int8 Genre = -1; FVector2D P = FVector2D::ZeroVector; float T = 0, Fait = 0, But = 1; int32 Proie = -1; } Defi;
	struct FCaisse { FVector2D P; float Vu = 0; int32 Id = 0; }; TArray<FCaisse> Caisses;

	UPROPERTY() TArray<TObjectPtr<AMobaBete>> Foule;
	int32 EnVie = 0; int32 Boss = -1; float BossT = 0;

	virtual uint8 Genre() const override { return (uint8)(10 + Terre); }
	virtual void Prepare() override;
	virtual FVector Naissance() const override { return Sol(Zone(0).C); }
	virtual FVector Arrivee(int32 Place) override;
	virtual EMobaTeam CampDe(int32 Place) const override { return EMobaTeam::Blue; }
	virtual void Approche(float Dt) override; virtual bool Pret() const override; virtual float Part() const override;
	virtual void Besoins(TArray<FString>& L) const override;
	virtual void Depart() override;
	virtual void Avance(float Dt) override;
	virtual void AvanceMiroir(float Dt) override;
	virtual void Mort(AMobaUnit* V, AMobaHero* Par) override;
	virtual void Blesse(AMobaUnit* V, AMobaUnit* S, float Total, const FMobaHit& Hit) override;
	virtual void Stats(const AMobaHero* H, FMobaStats& B) const override;
	virtual float Mesure(AMobaUnit* V, AMobaUnit* S, const FMobaHit& Hit) override;
	virtual void Remplit(int32 (&Sorts)[2]) const override;
	virtual float KSoin(const AMobaUnit* U) const override { const FJoueur* J = Trouve(Cast<AMobaHero>(U)); return J ? FMath::Max(0.f, 1 + J->V[EBon::Soins]) : 1; }
	virtual void Pense(AMobaHero* H) override;
	virtual bool Voit(const AMobaUnit* Qui, const AMobaUnit* Cible) const override { return !Cible->IsStealthed() || Cible->RevealT > 0 || Cible->Team == Qui->Team; }
	virtual void Fait(AMobaHero* H, int32 Quoi, int32 A) override;
	virtual void Acheve(bool bG) override;
	virtual bool Clair() const override { return true; }
	virtual float Regard(const AMobaUnit* U) const override { return 2600; }
	virtual void Montre(float Dt) override;
	virtual void Vision() override;

	const FMobaTerreN& LaTerre() const { const FMobaNueeD& T = Moba::Nuee(); return T.Terres[FMath::Clamp(Terre, 0, FMath::Max(0, T.Terres.Num() - 1))]; }
	FJoueur* Trouve(const AMobaHero* H) { return Tous.FindByPredicate([H](const FJoueur& J) { return J.H.Get() == H; }); } const FJoueur* Trouve(const AMobaHero* H) const { return const_cast<AMobaNuee*>(this)->Trouve(H); }
	/** Nom, texte et image d'une carte. */
	void Carte(const FJoueur& J, const FCarteN& C, FString& Nom, FString& Sous, FString& Texte, FString& Image, FLinearColor& Cl) const;
	AMobaBete* LeBoss() const { return Foule.IsValidIndex(Boss) && Foule[Boss] && Foule[Boss]->bLa && !Foule[Boss]->bDead ? Foule[Boss].Get() : nullptr; }
	static const TCHAR* NomBete(int32 Sorte); static int32 SorteDe(const FString& Cle);
	/** Difficulte 0 a 2 : vie, coups et or. */
	float KPV() const, KAD() const, KOr() const; int32 Vivants() const { int32 N = 0; for (const FJoueur& J : Tous) { N += J.H.IsValid() && !J.H->bDead; } return N; }
	/** Une bete vient de prendre un corps : ses mouvements suivent un meneur. */
	void Habille(AMobaBete* B);
	void Tombe(AMobaBete* B, int32 Qui);
	/** Choisie avant la partie, sur la page des modes. */
	static int32 TerreChoisie;

	// --- En ligne (MobaNueeReseau.cpp) ---
	void PlieEtat(FMobaPli& A); void PlieJoueur(FMobaPli& A, int32 i); void PlieButin(FMobaPli& A, int32 Bloc); void PlieTirs(FMobaPli& A, int32 Bloc); void PlieFoule(FMobaPli& A, int32 Bloc); static constexpr int32 ParBloc = 28, NbBlocs = (MaxFoule + ParBloc - 1) / ParBloc, NbButins = 8, NbTirs = 5;
	/** Chez le joueur : le serveur a dit que c'est fini. */
	void Clot(bool bG); /** Etat, pour les journaux d'essai. */ FString Resume() const;

private:
	friend class AMobaBete; bool bPauseVue = false; float DitT = 0; int32 DerVue[4] = {}, DerChute = 0; void Affaisse(AMobaBete* B, float Dt); void TombeIci(AMobaBete* B); void Anime1(AMobaBete* B, EGeste Q, float Du); void MontreMachines(float Dt); mutable float Voile_ = 1; /** Les armes des autres s'effacent derriere les miennes. */ void Pour_(int32 q) const { Voile_ = q > 0 ? 0.5f : 1.f; }
	// Foule
	struct FCases { TArray<int32> Tete; int32 Suiv[MaxFoule]; int32 N = 0; } Cases; void Quadrille(); template<class F> void Autour(const FVector2D& P, float R, F&& Fn);
	void MeneFoule(float Dt); void Peuple(float Dt); AMobaBete* Lache(int32 Sorte, uint8 Grade, const FVector2D& P); bool Endroit(FVector2D& P, float Mi, float Ma, float Cap = -1); int32 SorteDuMoment() const; float PvDe(float T) const; void Conduis(AMobaBete* B, float Dt); void Tire(AMobaBete* B, const FVector2D& Vers, float Vit, float Deg, uint8 Mod); void Menace(const FVector2D& P, float R, float Delai, float Deg);
	void Champ(); TBitArray<> Mur; TArray<uint8> Dist[4]; FVector2D ChampO[4]; float ChampT = 0; bool Bouche(const FVector2D& P) const; FVector2D Pente(int32 Qui, const FVector2D& P) const; bool Direct(const FVector2D& A, const FVector2D& B) const;
	// Armes
	struct FPar { const FMobaArmeN* D = nullptr; float Deg = 0, Rech = 1, R = 40, Duree = 1, Orbite = 300; int32 N = 1; }; FPar Vaut(const FJoueur& J, const FArme& A) const;
	void Armes(float Dt); void Declenche(int32 Qui, int32 iA, const FPar& P); void Vole(float Dt); void Nappent(float Dt); void Tombent(float Dt); float Frappe(AMobaBete* B, float Deg, int32 Qui, int32 Arme, const FVector2D& De, float Pousse = 0, float Etourdit = 0); int32 PlusPres(const FVector2D& P, float R, int32 Rang = 0) const; int32 Proie(const FVector2D& P, float R, bool bBlesse) const; FVector2D Dense(const FVector2D& P, float R) const; void Eclat(const FVector2D& P, float R, float Deg, int32 Qui, int32 Arme, float Pousse, float Etourdit); void Rend(int32 Qui, float V, bool bTous);
	// Butin, niveaux, cartes
	void Seme(uint8 Sorte, const FVector2D& P, float V); void Ramasse(float Dt); void Gagne(float V); void Additionne(FJoueur& J); void Propose(FJoueur& J); void TireCartes(FJoueur& J, bool bPacte); void Prend(FJoueur& J, int32 i); void Applique(FJoueur& J, const FCarteN& C); void OuvreCoffre(int32 Qui); void Attente(float Dt); void Grandit();
	// Rendez-vous
	void Rendezvous(float Dt); void LanceDefi(); void AvanceDefi(float Dt); void GagneDefi(bool bOui); void AvanceMachines(float Dt); void AvanceCorps(float Dt); void AvanceBoss(float Dt); void Finit(bool bG);
	float FluxT = 0, EliteT = 100, CaisseT = 12, RueeT = 0, RueeN = 0, LogT = 0, DpsT = 0, DegatsT = 0; FVector2D RueeV = FVector2D::ZeroVector; int32 RueeS = 0; uint32 FaitM = 0; int32 NbDefis = 0, Crees = 0, ProchaineId = 1; float BossA = 4, BossB = 9, BossC = 14; int32 BossTour = 0; float ChargeT = 0; FVector2D ChargeV = FVector2D::ZeroVector; bool bRage = false, bBalaye = false; float ApresT = -1; /** Degats pris : foule, elites, coups au sol, tirs. */ float Recu[4] = {}; double ReelAvant = 0;
	// Voir
	struct FLot { TArray<FTransform> T; int32 Vu = 0; }; TMap<FName, FLot> Lots; UPROPERTY() TMap<FName, TObjectPtr<UInstancedStaticMeshComponent>> LotsC; void Met(const TCHAR* Modele, const FVector& P, const FRotator& R, float K); void Flusse();
	UPROPERTY() TArray<TObjectPtr<USkeletalMeshComponent>> Meneurs; TMap<int32, int32> MeneurDe; float MeneurT = 0; void Anime(float Dt); float VueT = 0, AuraT = 0;
	void Grain(const FVector& P, int32 Image, int32 Pose, const FLinearColor& C, float T0, float T1, float Vie, float Opac, float Add = 1, float Rot = 0, float Tour = 0) const;
};

/** Appelle Fn sur chaque bete vivante qui touche le disque. */
template<class F> void AMobaNuee::Autour(const FVector2D& P, float R, F&& Fn)
{
	const float L = R + (Boss >= 0 ? 235 : 115); const auto I = [](double V) { return FMath::Clamp(FMath::FloorToInt32((V + EQuad::Cote / 2) / EQuad::Case), 0, EQuad::N - 1); }; const int32 Ax = I(P.X - L), Bx = I(P.X + L), Ay = I(P.Y - L), By = I(P.Y + L);
	for (int32 y = Ay; y <= By; ++y) { for (int32 x = Ax; x <= Bx; ++x) { for (int32 i = Cases.Tete[y * EQuad::N + x]; i >= 0; ) { AMobaBete* B = Foule[i]; i = Cases.Suiv[i]; if (B && B->bLa && !B->bDead && FVector2D::DistSquared(P, FVector2D(B->GetActorLocation())) < FMath::Square(R + B->Radius())) { Fn(B); } } } }
}