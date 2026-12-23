#pragma once
#include "CoreMinimal.h"
#include "MobaData.h"

class AMobaGameMode;
class AMobaHero;
class AMobaUnit;
class UTexture2D;
class FJsonObject;
struct FMobaCarte;

/** Un mod : un dossier de fichiers .json et d'images, jamais de programme. */
struct FMobaMod
{
	FString Id;                      // nom du dossier
	FString Dossier;
	FString Nom, Auteur, Version, Texte;
	/** Empreinte de tout ce qu'il contient : deux joueurs qui ont la meme ont exactement le meme mod. */
	FString Marque; int64 Taille = 0;
	/** Ce qui cloche, dit en clair a qui l'ecrit. */
	TArray<FString> Soucis;
	int32 Nb[6] = {};                // champions, objets, runes, monstres, cartes, modes
	bool bRecu = false;              // envoye par un serveur
};

/** Une creature de mod : un corps du jeu ou un modele .obj, ses chiffres et ses regles. */
struct FMobaMonstreMod
{
	FString Id, Nom, Modele; FMobaStats Base, ParNiveau;
	float Echelle = 1, Rayon = 60, Tete = 160, Petit = 0.4f; int32 Or = 40, XP = 100; bool bGrand = false, bCouleur = false; FLinearColor Couleur = FLinearColor::White;
	EMobaBuff Embleme = EMobaBuff::None;
	TArray<FMobaRegleMod> Regles;
};

/** Un camp pose par un mod. */
struct FMobaCampMod { FString Carte, Monstre; FVector2D Ou = FVector2D::ZeroVector; float Angle = 0, Premier = 60, Retour = 90; int32 Petits = 0; };

/** Le plan d'une carte de mod ; MobaModsCarte.cpp la construit a l'ouverture du niveau. */
struct FMobaPlanMod
{
	struct FPiece { FString Quoi; FVector2D Ou = FVector2D::ZeroVector; float Angle = 0, Echelle = 1, Haut = 0; int32 Camp = 2, Voie = 0, Rang = 0; };
	FString Dossier, Plan, Hauteurs, Sol, Theme;
	float Cote = 9000, HautMax = 250; FLinearColor Soleil = FLinearColor(1, 0.90f, 0.75f), Brume = FLinearColor(0.10f, 0.13f, 0.20f); float Lumiere = 1;
	TArray<FPiece> Pieces; TArray<TArray<FVector2D>> Voies; TArray<FMobaCampMod> Camps;
	/** Rempli a la construction : 1 la ou la vue s'arrete, cases de 50 cm. */
	TArray<uint8> Murs; int32 MW = 0, MH = 0;
};

namespace MobaMods
{
	constexpr int32 Monstre0 = 100, MaxHeros = 64, MaxObjets = 100, MaxVoies = 5, MaxMonstres = 64, MaxCartes = 24;

	/** Dossier ou chacun pose ses mods. */
	FString Dossier();
	/** Les mods de ce dossier ; bRelis relit le disque. */
	const TArray<FMobaMod>& Trouves(bool bRelis = false);
	bool Actif(const FString& Id);
	void Active(const FString& Id, bool bOui);
	/** Les mods choisis par le joueur (ou par la ligne de commande), dans leur ordre. */
	TArray<FMobaMod> Choix();
	/** Les mods de ce dossier qui portent ces noms ; liste vide et bTous : tous. */
	TArray<FMobaMod> Nommes(const TArray<FString>& Ids, bool bTous = false);
	/** Vrai si ces mods sont deja exactement ceux en service. */
	bool Pareil(const TArray<FMobaMod>& L);
	/** Remet les tables d'origine, puis ajoute les mods choisis. */
	void Locaux();
	/** Remet les tables d'origine, puis ajoute ces mods, dans cet ordre. */
	void Recompose(const TArray<FMobaMod>& L);
	/** Mods en service, et numero qui change a chaque recomposition. */
	const TArray<FMobaMod>& EnService();
	int32 Tour();
	/** Nombre de champions et d'objets du jeu lui-meme. */
	int32 Heros0();
	int32 Objets0();
	int32 Cartes0();

	const TArray<FMobaMonstreMod>& Monstres();
	const TArray<FMobaCampMod>& Camps();
	const FMobaMonstreMod* Monstre(int32 Type);
	int32 TypeMonstre(const FString& Nom);
	/** Monstre de mod qui prend la place d'un monstre du jeu ; -1 : aucun. */
	int32 Remplace(int32 Type);

	/** Image ou modele venus d'un mod ; nul sinon. */
	UTexture2D* Image(const FString& Nom);
	UStaticMesh* Modele(const FString& Nom);
	UTexture2D* Charge(const FString& Fichier, int32 Max, FString& Pourquoi);
	/** Mini-carte dessinee d'apres un plan, et lecture d'un modele (MobaModsCarte.cpp). */
	UTexture2D* Mini(const FMobaPlanMod& P);
	UStaticMesh* LitObj(const FString& Fichier, FString& Pourquoi);
	/** Une phrase gardee pour toute la duree du jeu. */
	const TCHAR* Garde(const FString& S);

	/** Un mod en un seul bloc, pour l'envoyer a un joueur ; et l'inverse, avec mefiance. */
	bool Emballe(const FString& Dossier, TArray<uint8>& Out);
	bool Deballe(const TArray<uint8>& O, const FString& Marque, FString& Pourquoi);
	/** Mod deja sur ce disque avec cette empreinte. */
	bool Cherche(const FString& Marque, FMobaMod& Out);

	/** Execute une liste d'actions. Rang : celui du sort, ou le niveau. */
	void Fais(AMobaUnit* Moi, const TArray<FMobaAction>& L, AMobaUnit* Cible, const FVector& Point, int32 Rang, int32 Sort = -1, int32 Prof = 0);
	/** Regles qui s'appliquent a ce champion : les siennes, ses objets, ses runes, le mode de jeu. */
	void Reunit(AMobaHero* H, TArray<const FMobaRegleMod*>& Out);

	/** Construit la carte de mod avant que la partie ne la decouvre. */
	void Batit(AMobaGameMode* G);
	/** Camps ajoutes par des mods sur une carte du jeu. */
	void PoseCamps(AMobaGameMode* G);
}
