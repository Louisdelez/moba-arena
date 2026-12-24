#pragma once
#include "CoreMinimal.h"
#include "MobaData.h"
#include "MobaReseau.h"

class AActor;
class AMobaGameMode;
class AMobaHero;
class AMobaUnit;
class UCharacterMovementComponent;

/**
 * Partie en ligne. Le serveur joue toute la partie, sans image ; chaque joueur en recoit le miroir :
 * les memes champions, sbires et sorts, poses comme des pantins la ou le serveur dit qu'ils sont.
 * Chez un joueur son camp est toujours le bleu : tout ce qui parle d'equipe est retourne a la lecture.
 */
namespace Moba
{
	extern bool GServeur, GMiroir;
	/** Camp, chez le serveur, de la personne qui joue ici. Bleu hors ligne. */
	extern EMobaTeam GCampMoi;
	/** Place chez le serveur -> place ici : la personne qui joue, ses allies, puis les adversaires. */
	extern TArray<int32> GVers;
	inline bool Serveur() { return GServeur; }
	inline bool Miroir() { return GMiroir; }
	/** Battle royale : la personne echange sa place avec la premiere, dont l'equipe est la troisieme. */
	inline EMobaTeam Camp(EMobaTeam T) { if (T == GCampMoi) { return EMobaTeam::Blue; } return T == EMobaTeam::Blue || ((int32)GCampMoi > 3 && (int32)T == 3) ? GCampMoi : T; }
	/** Le joueur est du cote rouge de la carte. */
	inline bool Envers() { return GMiroir && GCampMoi == EMobaTeam::Red; }
	inline int32 Place(int32 K) { return GVers.IsValidIndex(K) ? GVers[K] : K; }
}

/** Tant qu'il existe, aucun effet ni son ne part. */
struct FMuet { static int32 N; FMuet() { ++N; } ~FMuet() { --N; } };
/** L'inverse : ce qui se passe ici s'entend et se voit, meme au milieu d'un silence. */
struct FMobaParle { int32 Av; FMobaParle() : Av(FMuet::N) { FMuet::N = 0; } ~FMobaParle() { FMuet::N = Av; } };
/** Tant qu'il existe, textes, sons et mouvements de camera ne vont qu'a la personne qui tient ce champion. */
struct FMobaPour { static AMobaHero* Qui; AMobaHero* Avant; explicit FMobaPour(AMobaHero* H) : Avant(Qui) { Qui = H; } ~FMobaPour() { Qui = Avant; } };

enum class EEvt : uint8 { Depart, Sillage, Impact, Onde, Prepare, Colonne, Coup, Entaille, TirDepart, TirChoc, Frappe, Pas, Foudre, Mort, Ruine, Cercle, Son, Son2D, Texte, Secousse, Regard, Recentre, Nb };

/** Effets, sons et textes : le serveur les attrape a la source et les envoie a ceux qui les voient. */
struct FMobaCapte
{
	/** Vrai : l'appelant s'arrete la (tout est muet, ou l'effet est parti chez les joueurs). */
	static bool Prend(EEvt K, int32 Style, const FVector& P, const FVector& Q, const FLinearColor& C, float T1 = 0, float T2 = 0, float T3 = 0, bool bF = false);
	static bool Son(const FString& Nom, const FVector* P, float Volume, float Hauteur);
	static void Texte(const AMobaUnit* U, const FString& T, const FLinearColor& C, float Taille);
	static void Regard(EMobaTeam Team, const FVector& P, float R, float Duree, bool bRevele);
	static void Secousse(const FVector& P, float Force);
	static void Recentre();
	/** Chez le joueur : joue un effet recu. */
	static void Joue(AMobaGameMode* G, FMobaPli& A);
	/** Lieu nul : pour tout le monde. Seulement : ce camp-la ; neutre : ceux qui voient l'endroit. */
	static TFunction<void(const TSharedPtr<TArray<uint8>>&, const FVector* Lieu, const AMobaUnit* U, EMobaTeam Seulement)> Part;
	/** Message sur a une personne, ou a toutes (nul). */
	static TFunction<void(AMobaHero*, const TArray<uint8>&)> Dit;
	/** Dernier reglage de texte flottant consulte : il part avec le texte, et c'est le joueur qui choisit de le montrer. */
	static uint8 Reglage;
};

/** Messages surs du serveur pendant la partie : ce qui s'ecrit a l'ecran. */
enum class EDit : uint8 { Annonce, Ligne, Avis, Refus, Fini, Terre };
struct FMobaDit
{
	static void Annonce(const FString& T, const FLinearColor& C, bool bSon);
	static void Ligne(const FString& K, const FString& V, const FLinearColor& KC, const FLinearColor& VC);
	/** Royale : cette personne ne reviendra plus. */
	static void Fini(AMobaHero* H, int32 Place);
	static void Refus(AMobaHero* H, const FString& T);
	static void Envoie(AMobaHero* H, FMobaPli& A);
	/** Chez le joueur. */
	static void Entend(AMobaGameMode* G, FMobaPli& A);
};

/** Ordres de la personne qui joue : hors ligne ils s'executent ici, en ligne ils partent chez le serveur. */
enum class EOrdre : uint8 { Va, AttaqueVers, Attaque, Stop, Tenir, Rappel, Sort, Invo, Objet, Rang, Achat, Vente, Annule, Echange, Clic, Lanterne, Etal, Choix, Curseur, Reglages, Terres, Epreuve, Nb };
struct FMobaOrdre
{
	static TFunction<void(EOrdre, const TArray<uint8>&)> Envoie;
	/** Chez le joueur : numero du dernier ordre donne. Le serveur le repete avec chaque image, et chacun sait ou en est l'autre. */
	static uint16 No;
	/** Vrai : l'ordre est parti, l'appelant s'arrete la. Faux hors ligne. */
	static bool Part(EOrdre K, int32 A = 0, const FVector* P = nullptr, const AMobaUnit* U = nullptr, int32 B = 0);
	/** Chez le serveur : execute l'ordre d'une personne. */
	static void Joue(AMobaGameMode* G, AMobaHero* H, FMobaPli& A);
};

/** Deplacement d'un pantin entre deux images du serveur. */
struct FMobaSuivi
{
	FVector P0 = FVector::ZeroVector, P1 = FVector::ZeroVector, V = FVector::ZeroVector; float Y0 = 0, Y1 = 0; double T0 = 0, T1 = 0; bool bLa = false;
	void Pose(const FVector& P, float Y, double T) { P0 = P1 = P; Y0 = Y1 = Y; T0 = T1 = T; if (!bLa) { V = FVector::ZeroVector; } bLa = true; }
	void Vise(const FVector& P, float Y, double T);
	FVector Ici(float& Y) const;
	/** Heure de la partie montree en ce moment, en millisecondes du serveur. */
	static double Quand;
};

namespace MobaMiroir
{
	/** Au centimetre ; un peu moins fin sur la grande ile, qui depasse la portee de seize bits. */
	float Pas();
	void Pose(FMobaPli& A, FVector& P, float& Yaw);
	void Lieu(FMobaPli& A, FVector& P);
	/** Couleur d'equipe envoyee comme telle, pour que chacun voie son camp en bleu. */
	void Couleur(FMobaPli& A, FLinearColor& C);
	void Camp(FMobaPli& A, EMobaTeam& T);
	/** Duree qui se vide : fine quand elle est courte. */
	void Temps(FMobaPli& A, float& T);
	void Stats(FMobaPli& A, FMobaStats& S);
	/** Noms de modeles : un numero suffit une fois la liste connue. */
	uint16 Numero(FName N); FName Nom(uint16 N);
	extern TArray<FName> Noms;
	/** Acceleration du mouvement : l'animation de marche la regarde. */
	void Avance(UCharacterMovementComponent* M, const FVector& Vitesse);
}

/** Cote serveur : photographie la partie, et choisit pour chacun ce qu'il a le droit de voir. */
class FMobaRegie
{
public:
	/** Cadence : 1 pour trente photos par seconde, 2 pour soixante ; ce qui n'a pas besoin d'aller si vite garde son rythme. */
	void Photo(AMobaGameMode* G, int32 Cadence = 1);
	void Pour(AMobaGameMode* G, AMobaHero* H, TArray<FMobaEntite>& Out);
	static bool Voit(const AMobaGameMode* G, const AMobaHero* H, const AMobaUnit* U);
	static bool VoitLieu(const AMobaGameMode* G, const AMobaHero* H, const FVector& P);
	void Vide() { Vues.Reset(); Avant.Reset(); }
private:
	struct FVue { uint32 Id = 0; TSharedPtr<TArray<uint8>> O, Lent; const AMobaUnit* U = nullptr; FVector P = FVector::ZeroVector; EMobaTeam Team = EMobaTeam::Neutral; uint8 Genre = 0; bool bTous = false, bCache = false; };
	/** Lent : la meme chose, rafraichie cinq fois par seconde seulement, pour qui regarde ailleurs. */
	struct FAvant { TSharedPtr<TArray<uint8>> O, Lent; uint32 Tour = 0; };
	TArray<FVue> Vues; TMap<uint32, FAvant> Avant; uint32 Tour = 0; TArray<uint8> Amis;
	TSharedPtr<TArray<uint8>> Range(uint32 Id, FMobaPli& A);
};

/** Cote joueur : recoit les images du serveur, les joue a leur heure et anime les pantins. */
class FMobaReflet
{
public:
	void Recoit(const TSharedPtr<FMobaImage>& I);
	void Tick(AMobaGameMode* G, float Dt);
	void Vide();
	float Retard() const { return RetardMs; }
	int32 Recues = 0;
	bool bPremiere = false;
private:
	struct FConnu { TSharedPtr<TArray<uint8>> O; TWeakObjectPtr<AActor> Qui; uint32 Tour = 0; double Perdu = 0; bool bAbsent = false, bEncore = false; };
	void Applique(AMobaGameMode* G, const FMobaImage& I);
	void Vise(const FMobaImage& I);
	void Lis(AMobaGameMode* G, uint32 Id, FConnu& C, const FMobaEntite& E, double T, bool bMeme);
	AMobaUnit* Unite(uint32 N) const;
	TArray<TSharedPtr<FMobaImage>> Suite; TArray<FMobaEvt> Evts; TMap<uint32, FConnu> Connus; uint32 Tour = 0;
	/** Gigue : retard des images les plus lentes sur la plus rapide ; Ecart : le plus long temps entre deux images recues. Tous deux s'oublient peu a peu. */
	double Base = 1e18, Montre = 0, Neuve = 0; float Gigue = 12, Ecart = 33, RetardMs = 50; bool bVise = false;
	/** L'heure du serveur tient sur 32 bits et refait un tour tous les douze jours : on la deplie a partir de la derniere connue. */
	uint32 T32 = 0; int64 T64 = 0; double EnMs(uint32 T) const { return (T64 + (int32)(T - T32)) / FMobaLien::Tics; }
};
