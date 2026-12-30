#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "MobaData.h"
#include "MobaSurvie.generated.h"

class AMobaGameMode;
class AMobaHero;
class AMobaMonster;
class AMobaUnit;
struct FMobaPli;
class UInstancedStaticMeshComponent;
class USkeletalMeshComponent;
class UStaticMeshComponent;

/** Ce qui se trouve dans les coffres. Les quatre premiers portent le numero de leur sort, les quatre suivants sont l'equipement. */
namespace ETrouv { enum Type : int32 { SortA, SortZ, SortE, SortR, Arme, Armure, Bottes, Talisman, Potion, Elixir, Or }; }
/** Rar : 0 commun, 1 rare, 2 epique, 3 legendaire. N : nombre de pieces d'or ou de potions. */
struct FMobaButin { int32 Type = ETrouv::Or, Rar = 0, N = 1; };

/**
 * Battle royale : cinquante champions, chacun pour soi, sur l'Ile Recousue.
 * Arrivee en vol, coffres, marchands, montures, toile qui se referme, une seule vie, et la conduite des quarante-neuf autres.
 * Les chiffres viennent de Art/ETUDE_BATTLE_ROYALE.md, les lieux de Content/Moba/Donnees/ile.txt.
 */
UCLASS()
class MOBAARENA_API AMobaSurvie : public AActor
{
	GENERATED_BODY()
public:
	AMobaSurvie();
	static AMobaSurvie* Ouvre(AMobaGameMode* G);
	/** Tous les champions sont la : chacun prend place a bord. */
	void Depart();
	/** Appele par le mode de jeu a chaque image. */
	void Avance(float Dt);

	struct FRegion { FString Cle, Nom; FVector P = FVector::ZeroVector; float R = 0; FLinearColor C = FLinearColor::White; TArray<int32> Liens; };
	/** Sorte : 0 ordinaire, 1 riche, 2 tombe du ciel. */
	struct FCoffre { FVector P = FVector::ZeroVector; int32 Sorte = 0, Region = -1, Inst = -1; float Cap = 0, PourT = 0; bool bLa = false, bDedans = false; int32 Pour = -1; };
	struct FSol { FMobaButin B; FVector P = FVector::ZeroVector; float T = 0; };
	struct FLieu { FVector P = FVector::ZeroVector; int32 Region = -1; float CD = 0; };
	struct FColis { FVector P = FVector::ZeroVector; float T = 30; int32 Coffre = -1; };
	struct FCroix { FVector P = FVector::ZeroVector; float T = 0; };
	struct FPorteur { FVector A = FVector::ZeroVector, B = FVector::ZeroVector; float Duree = 40; TObjectPtr<USkeletalMeshComponent> Corps; };
	struct FCombattant
	{
		TWeakObjectPtr<AMobaHero> H;
		/** Qualite de chaque sort et de chaque piece d'equipement ; -1 : pas encore trouve. */
		int32 Q[4] = { -1, -1, -1, 0 }, Eq[4] = { -1, -1, -1, -1 };
		/** Vie que le repos peut rendre ; au-dela, il faut une potion ou une source. */
		float Plafond = 0;
		int32 Ouvre = -1; float OuvreT = 0;
		int32 Porteur = 0; FVector Siege = FVector::ZeroVector, Vers = FVector::ZeroVector, Vit = FVector::ZeroVector, De = FVector::ZeroVector; bool bVers = false; float ChuteT = 0;
		bool bFini = false; float RetourT = 0; FVector Tombe = FVector::ZeroVector;
		int32 Place = 0; float Degats = 0; int32 Coffres = 0; double TouchePar = -100; int32 VersEtal = -1;
		// Ordinateur. Humeur : 0 fouilleur, 1 chasseur, 2 prudent, 3 opportuniste, 4 embusque. Force : 0 a 2.
		int32 Humeur = 0, Force = 1, But = 0, ButI = -1; FVector ButP = FVector::ZeroVector; float ButT = 0, SautT = 0, VuT = 0, FixeT = 0, DetourT = 0, FuiteT = 0; int32 Fixe = 0;
		FVector FixeP = FVector::ZeroVector, Detour = FVector::ZeroVector; TWeakObjectPtr<AMobaHero> Vu; double Pense = 0; float Ecoule = 0.2f;
	};
	struct FAvis { FMobaButin B; FString T; float Age = 0; };

	TArray<FRegion> Regions; TArray<FCoffre> Coffres; TArray<FLieu> Etals, Fontaines, Tremplins; TArray<FSol> AuSol; TArray<FColis> Colis; TArray<FCroix> Croix, Repousses; TArray<FPorteur> Porteurs; TArray<FCombattant> Tous;
	/** Dernieres trouvailles du joueur, affichees un instant. */
	TArray<FAvis> Avis;
	int32 Vivants = 50;

	// --- La toile ---
	/** Cercle du moment, cercle suivant, numero de la fermeture (0 a 6). */
	FVector2D C0 = FVector2D::ZeroVector, C1 = FVector2D::ZeroVector; float R0 = 34000, R1 = 18000; int32 Etape = 0;
	bool bFerme = false; float ToileT = 180;       // temps avant la fermeture, ou avant sa fin
	bool Dehors(const FVector& P, float Marge = 0) const { return FVector2D::Distance(FVector2D(P), C0) > R0 - Marge; }
	bool HorsSuivant(const FVector& P, float Marge = 0) const { return FVector2D::Distance(FVector2D(P), C1) > R1 - Marge; }
	float Morsure() const;

	// --- Un combattant ---
	FCombattant* Trouve(const AMobaHero* H); const FCombattant* Trouve(const AMobaHero* H) const;
	/** 1 a 20 : ce qu'il a trouve. */
	int32 Puissance(const AMobaHero* H) const;
	int32 Prix(const FMobaButin& B) const;
	FString Nom(const AMobaHero* H, const FMobaButin& B) const;
	FString Effet(const AMobaHero* H, const FMobaButin& B) const;
	FString Image(const AMobaHero* H, const FMobaButin& B) const;
	/** Objet majeur dont une piece legendaire emprunte l'effet ; -1 : aucun. */
	int32 ObjetLegende(const AMobaHero* H, int32 Case) const;
	bool Utile(const AMobaHero* H, const FMobaButin& B) const;
	void Stats(const AMobaHero* H, FMobaStats& S) const;
	/** Le joueur retient son premier sort. */
	void Choisi(AMobaHero* H, int32 S);
	static FLinearColor Couleur(int32 Rar);
	static const TCHAR* Qualite(int32 Rar);

	/** Place de l'assise sur la monture, par rapport au sol. */
	static constexpr float HautSelle = 78;
	static constexpr float AvantSelle = 0;

	// --- Marchands ---
	static constexpr int32 NbOffres = 10;
	int32 EtalPres(const AMobaHero* H, float R = 420) const;
	/** Offre d'un marchand pour ce champion ; vrai si elle peut etre achetee. */
	bool Offre(const AMobaHero* H, int32 i, FMobaButin& B, int32& Cout, FString& Refus) const;
	bool Achete(AMobaHero* H, int32 i);

	// --- Evenements ---
	void Mort(AMobaUnit* V, AMobaHero* KH);
	void Blesse(AMobaUnit* V, AMobaUnit* Src, float Total);
	/** Clic droit du joueur ; vrai si le mode s'en est occupe. */
	bool Clic(AMobaHero* H, const FVector& P, bool bPremier);
	void Saute(AMobaHero* H); /** Essais : pose la ce champion, meme s'il etait encore dans le ciel. */ void Depose(AMobaHero* H, const FVector& P);
	void EnSelle(AMobaHero* H); void Descend(AMobaHero* H, bool bChoc);
	static void Selle(AMobaHero* H, bool bMonte, TMap<TObjectPtr<AMobaHero>, TObjectPtr<class USkeletalMeshComponent>>& Montures, class UAnimSequence* Assis);
	/** Une reflexion d'un champion de l'ordinateur. */
	void Pense(AMobaHero* H);
	float Lenteur(const AMobaHero* H) const;
	/** Tests : la partie continue apres la mort du joueur. */
	bool bJusquAuBout = false;
	/** Tests : -MobaMort=N, le joueur tombe apres N secondes. */
	float MeurtA = 0;
	float Ardeur = 1;

	// --- En ligne ---
	void PlieToile(FMobaPli& A); void PlieLieux(FMobaPli& A); void PlieCoffres(FMobaPli& A); void PlieCombattant(FMobaPli& A, int32 i); void PlieSol(FMobaPli& A, AMobaHero* H); void PlieMoi(FMobaPli& A, AMobaHero* H);
	/** La monture apparait ou s'en va, sans rien changer d'autre. */
	void Harnache(AMobaHero* H, bool bMonte) { Selle(H, bMonte, Montures, Assis); }
	void AvanceMiroir(float Dt);
	/** Une trouvaille s'affiche. */
	void Trouvaille(const FAvis& A);

private:
	AMobaGameMode* Jeu() const;
	void Lit();
	void Peuple();
	void Toile(float Dt);
	void Vole(FCombattant& C, float Dt);
	void Atterrit(FCombattant& C);
	void Bondit(FCombattant& C, const FVector& Vers);
	void Fouille(FCombattant& C, float Dt);
	void Ramasse(float Dt);
	void Prend(FCombattant& C, const FMobaButin& B, bool bAvis = true);
	void Rend(FCombattant& C, float Dt);
	void Jette(const FMobaButin& B, const FVector& P, int32 k);
	void Pose(int32 i, int32 Sorte); void Enleve(int32 i);
	void NouvelleVague(); void Largue();
	int32 Tirage(int32 Sorte) const;
	FMobaButin Tire(const FCombattant& C, int32 Sorte) const;
	FVector Sol(const FVector2D& P, float Ecart = 1500) const;
	FVector Hasard(const FVector2D& C, float R) const;
	int32 RegionDe(const FVector& P) const;
	// Conduite
	void Va(FCombattant& C, AMobaHero* H, const FVector& P, bool bVite);
	FVector Etapes(const FVector& De, const FVector& Vers) const;
	bool Bloque(FCombattant& C, AMobaHero* H);
	void Fuit(FCombattant& C, AMobaHero* H, const FVector& Danger);
	bool Bataille(FCombattant& C, AMobaHero* H, AMobaHero* Foe, float FoeD);

	UPROPERTY() TArray<TObjectPtr<UInstancedStaticMeshComponent>> Caisses;      // une par sorte
	UPROPERTY() TObjectPtr<UInstancedStaticMeshComponent> Sacs;
	UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Decors;
	UPROPERTY() TArray<TObjectPtr<USkeletalMeshComponent>> Betes;
	UPROPERTY() TMap<TObjectPtr<AMobaHero>, TObjectPtr<USkeletalMeshComponent>> Montures;
	UPROPERTY() TObjectPtr<class UAnimSequence> Assis;
	FVector2D Ca = FVector2D::ZeroVector; float Ra = 34000;      // cercle au debut de la fermeture en cours
	float MorsT = 0, SolT = 0, JournalT = 0, SoinT = 0; int32 Vague = 0; bool bAlerte = false, bSang = false, bFinie = false; int32 NbInst = 0;
	struct FSoin { FVector P; float T; }; TArray<FSoin> Soins;
	/** Pour aller d'une region a une autre, la premiere etape. */
	TArray<int32> Prochain; int32 Region1(const FVector& P) const;
	void Bouche(const FVector& P, float Yaw, const FVector& E); void MonteEtal(const FLieu& E); void MontePorteur(FPorteur& P); void BougePorteurs(); void EtalOuvert(FCombattant& C, AMobaHero* H); int32 NbLus = 0;
	void Rangs(FCombattant& C); FMobaStats Bonus(int32 Classe, int32 Piece, int32 Rar) const;
	float Lacet(const FVector& P) const; class UStaticMeshComponent* Decor(const TCHAR* Nom, const FVector& P, float Yaw, float Echelle = 1);
	bool Emplette(FCombattant& C, AMobaHero* H); bool Choisit(FCombattant& C, AMobaHero* H, const FVector& P);
};
