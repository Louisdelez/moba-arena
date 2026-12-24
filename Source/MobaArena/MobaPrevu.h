#pragma once
#include "CoreMinimal.h"
#include "MobaReseau.h"

/** Ou en est la marche d'un champion chez le serveur. Part a chaque image, pour son seul joueur. */
struct FMobaPasDit
{
	/** Dernier ordre execute, et temps joue depuis, en quarts de milliseconde. */
	uint16 N = 0; uint32 Age = 0;
	FVector P = FVector::ZeroVector, Ou = FVector::ZeroVector; float Cap = 0, Vit = 0;
	/** Secondes avant de pouvoir remarcher, avant l'attaque suivante, avant que le coup parte. */
	float Bloque = 0, Recharge = 0, Elan = 0;
	/** Portee de son coup sur cette cible (certains pouvoirs l'allongent, et ne se savent que la-bas). */
	float Po = 0;
	/** Etat : 1 il obeit a ses ordres ; sinon (elan, vol, charme, mort) c'est le serveur qui le mene. */
	uint8 Etat = 0, Ordre = 0; uint32 Cible = 0;
	/** Chez le joueur : heure de l'image qui le portait, en millisecondes du serveur. */
	double T = 0;
	void Plie(FMobaPli& A);
};

/**
 * En ligne, son propre champion obeit tout de suite, sans attendre la reponse du serveur : il refait ici exactement la meme marche que la-bas.
 * Le serveur garde le dernier mot. A chaque image recue, on compare ou il etait « tant de temps apres tel ordre » avec ce qu'on avait montre au meme instant :
 * l'ecart, le plus souvent nul, se rattrape en douceur. Quand autre chose que ses ordres le deplace, on suit le serveur, comme pour les autres unites.
 */
struct FMobaPrevu
{
	static constexpr int32 Nb = 512;
	/** Chemin montre ces deux dernieres secondes, sans les rattrapages : ordre, temps depuis, heure d'ici. */
	struct FTrace { uint16 N = 0; double Age = 0, H = 0; FVector2D P = FVector2D::ZeroVector; };
	TArray<FTrace> Suite; int32 Fin = 0, Num = 0;
	void Note(uint16 N, double Age, const FVector2D& P);
	/** Ou etait-il Age secondes apres l'ordre N, et quand ? Faux si on ne le sait pas. */
	bool Cherche(uint16 N, double Age, FVector2D& P, double& H) const;

	bool bActif = false; double Horloge = 0; int32 Vus = 0; uint16 NoVu = 0;
	/** Rattrapages deja faits, et ce qui reste a faire ; hors prevision, decalage qui s'efface. */
	FVector2D Corrige = FVector2D::ZeroVector, Reste = FVector2D::ZeroVector, Decale = FVector2D::ZeroVector;
	/** Heures d'ici : fin de l'immobilite dite par le serveur, debut et fin du geste d'un sort, dernier coup arme ici. */
	double FinBloque = 0, LanceH = -1, FinLance = 0, CoupH = -1; bool bMeme = false;
	/** Une nouvelle qui tombe au milieu du pas de cette image : on la compare a l'image suivante, une fois ce pas fait. */
	FMobaPasDit Attente; bool bAttend = false;
	/** Le serveur s'en prend a quelque chose qu'on ne voit pas d'ici : on le suit. */
	bool bSuivre = false;

	/** Derniere nouvelle recue, et combien il y en a eu. */
	static FMobaPasDit Dit; static int32 Dits;
	/** Avance de son champion sur le reste de l'image, en secondes : le ping, plus le retard avec lequel on montre les autres. */
	static float Avance;
	static void Recoit(const FMobaPasDit& D) { Dit = D; ++Dits; }
	static void Vide();
	/** Mesures : nouvelles comparees, somme et maximum des ecarts, remises en place d'un coup. */
	static int32 Mesures, Recales; static double Somme; static float Pire;
};
