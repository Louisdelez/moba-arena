#pragma once
#include "CoreMinimal.h"

/** Donnees du mode survie. Tout est ecrit par Scripts/terres.py dans MobaTerresTable.inl : les chiffres se changent la-bas. */
struct FMobaTerreObjet
{
	const TCHAR* Cle; const TCHAR* Nom;
	/** 0 matiere, 1 outil, 2 arme, 3 tete, 4 corps, 5 bottes, 6 talisman, 7 nourriture, 8 potion, 9 graine, 10 a poser, 11 special. */
	int32 Fam; int32 Pile; const TCHAR* Texte;
	/** 1 hache, 2 pioche, 3 houe, 4 ciseaux, 5 seau, 6 canne ; palier de 0 a 5. */
	int32 Outil, Palier; float V, Force, VA, PV, Armure, RM, MS, Faim, Soin; int32 Pose;
};
struct FMobaTerrePose
{
	int32 Objet, Tx, Ty; float PV;
	/** 0 bloque, 1 on marche dessus, 2 porte. */
	int32 Passe; bool bVue; const TCHAR* Modele; int32 Genre, Poste; float Lum; int32 Cases; float Deg, Portee;
};
struct FMobaTerreLot { int32 O, N; };
struct FMobaTerreRecette { int32 Objet, N, Poste; TArray<FMobaTerreLot> De; float T; TArray<int32> Fils; };
struct FMobaTerreButin { int32 O, Min, Max; float P; };
struct FMobaTerreGisement { const TCHAR* Cle; const TCHAR* Nom; int32 Outil, Palier; float PV; TArray<FMobaTerreButin> Butin; int32 XP; float Repousse; bool bBloque; };
struct FMobaTerreCulture { const TCHAR* Cle; int32 Graine; const TCHAR* Modele; float Etat; TArray<FMobaTerreButin> Butin; };
struct FMobaTerreBete { const TCHAR* Cle; const TCHAR* Nom; const TCHAR* Modele; float PV; int32 Mange; TArray<FMobaTerreButin> Butin; float Vitesse, Haut; };

#include "MobaTerresTable.inl"

/** Une case de sac ou de coffre. */
struct FMobaPile { int16 O = -1; int16 N = 0; bool Vide() const { return O < 0 || N <= 0; } };