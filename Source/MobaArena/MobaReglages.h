#pragma once
#include "CoreMinimal.h"
#include "InputCoreTypes.h"

class APlayerController;

/** Tous les reglages du jeu, dans l'ordre des pages (memes pages que League of Legends). */
enum class EOpt : uint8
{
	// Raccourcis
	Methode, RapideQ, RapideW, RapideE, RapideR, RapideD, RapideF, AvecIndicateur, SortSuivant, GaucheAttaque,
	// Camera
	CamDefaut, CamMode, CamMolette, CamSouris, CamClavier, CamBords, CamRevie, CamDouce, CamGlisse, CamDyn, CamDynVit, CamEclaireur,
	// Son
	VolTout, VolAnnonce, VolEffets, VolInterface, MuetTout, MuetAnnonce, MuetEffets, MuetInterface,
	// Video
	Resolution, Fenetre, Qualite, QPerso, QEffets, QDecor, QOmbres, Ips, Lissage, Synchro, Daltonien, SansAmbiance, Secousse, Couleurs, Gamma, Lumiere, Contraste,
	// Interface
	TailleHud, TailleBoutique, TailleCarte, Barres, BarresAnim, HudAnim, Noms, DernierCoup, FlashDegats, FlashControle, CercleCentre, BullesLongues,
	CadreCible, PorteeAttaque, CoutSorts, LigneTir, SansClicSort, Recharge, CarteCamps, CarteGauche, CarteOrdres, CarteDelais, ScoreMiroir, ScoreNoms, AlliesGauche, FpsPing,
	TxDegats, TxDegatsEnnemis, TxOr, TxNiveau, TxSoin, TxEtat, TxExperience,
	// Jeu
	AttaqueAuto, PorteeTours, BorneSort, AttaqueCurseur, CibleBascule, ApercuSorts, AchatPieces, ApprendSort,
	RapideO1, RapideO2, RapideO3, RapideO4, RapideO5, RapideO6, RapideO7,
	Rendu, Langue, Latence,
	Nb
};

struct FMobaOption
{
	EOpt Id; const TCHAR* Cle; int32 Page; const TCHAR* Groupe; const TCHAR* Nom; const TCHAR* Aide;
	uint8 Type;                    // 0 case a cocher, 1 curseur, 2 liste
	float Def, Min = 0, Max = 1, Pas = 1;
	const TCHAR* Choix = TEXT("");  // separes par |
};

/** Commandes au clavier et a la souris ; toutes se changent dans les reglages. */
enum class ETouche : uint8
{
	SortQ, SortW, SortE, SortR, InvoD, InvoF, NiveauQ, NiveauW, NiveauE, NiveauR, Objet, Rappel,
	AttaqueMouv, AttaqueClic, Stop, Tenir, ChampionsSeuls,
	Haut, Gauche, Bas, Droite, AttaqueCurs,
	Centre, Verrou, Moi, Allie1, Allie2, Allie3, Allie4, CamHaut, CamBas, CamGauche, CamDroite, Glisser,
	Boutique, Scores, Stats, Menu,
	Objet2, Objet3, Objet4, Objet5, Objet6, Balise,
	Nb
};
struct FMobaCombo { FKey Key; uint8 Mods = 0; uint32 Scan = 0; };   // Mods : 1 Ctrl, 2 Alt, 4 Maj ; Scan : place physique, pour tous les claviers
struct FMobaTouche { ETouche Id; const TCHAR* Cle; int32 Groupe; const TCHAR* Nom; const TCHAR* Def; const TCHAR* DefClavier; };

namespace MobaOpt
{
	const TArray<FMobaOption>& Liste();
	const TArray<FMobaTouche>& Touches();
	const TArray<const TCHAR*>& Pages();
	const TArray<const TCHAR*>& GroupesTouches();

	float Val(EOpt O);
	/** Chez le serveur, les textes flottants partent tous : chaque joueur applique son propre reglage. */
	bool Oui(EOpt O);
	inline int32 Num(EOpt O) { return FMath::RoundToInt(Val(O)); }
	void Met(EOpt O, float V);
	/** Valeurs d'usine d'une page (-1 : toutes), touches comprises pour la page des raccourcis. */
	void Usine(int32 Page);
	void Charge();
	void Sauve();
	/** Applique ce qui touche au moteur : son, image, fenetre. */
	void Applique(const UObject* Ctx, EOpt O);
	void AppliqueTout(const UObject* Ctx);
	/** Images par seconde : la limite choisie, et 120 au plus devant les menus, qui ne bougent presque pas. */
	void Rythme(bool bMenu);
	/** Reponse rapide (Reflex) : cette carte graphique sait-elle le faire ? Et le delai mesure, du debut du calcul d'une image a la fin de son dessin, en millisecondes (0 : inconnu). */
	bool Reflexe();
	float Delai();
	/** Jusqu'ou vont les ombres : ce que voit la camera a cette distance du sol (0 : comme regle dans la carte). */
	void Cadre(float Distance);
	/** Volume d'un son selon sa famille. */
	float Volume(const FString& Son);

	bool Clavier();                                       // deplacement au clavier (ZQSD) plutot qu'a la souris
	const FMobaCombo& Combo(ETouche T);
	void Lie(ETouche T, const FKey& K, uint8 Mods);
	void Relit();                                         // la disposition du clavier peut changer en cours de jeu
	FString Nom(ETouche T, bool bCourt = true);
	FString NomTouche(const FMobaCombo& C, bool bCourt);
	uint8 Mods(const APlayerController* PC);
	bool Appuie(const APlayerController* PC, ETouche T, bool bExact = true);
	bool Tenue(const APlayerController* PC, ETouche T, bool bExact = false);
	TArray<FString> Resolutions();
}
