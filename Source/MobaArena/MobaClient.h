#pragma once
#include "CoreMinimal.h"

class AMobaGameMode;

/** Une partie jouee, pour l'historique du profil. */
struct FMobaPartie
{
	int32 Hero = 0, K = 0, D = 0, A = 0, CS = 0, Duree = 0, Diff = 1; bool bGagne = false; int64 Jour = 0; TArray<int32> Items;
	FString Ecrit() const; bool Lit(const FString& S);
};

/** Ce que le joueur garde d'une partie a l'autre : niveau, essence gagnee en jouant, tenues, icones, choix. */
struct FMobaProfil
{
	/** NbHeros : ceux du jeu, dont les tenues et les icones s'achetent ; NbPlaces : avec les champions de mods. */
	static constexpr int32 NbHeros = 90, NbPlaces = NbHeros + 70, PrixChroma = 290, PrixIcone = 120, NbIcones = 2 * NbHeros + 5;
	/** La Nuee : or garde d'une partie a l'autre, rangs achetes a l'atelier, terre choisie, et pour chacune le plus long temps tenu et la difficulte vaincue (0 : aucune). */
	int32 OrNuee = 0, Atelier[20] = {}, TerreN = 0, NueeT[4] = {}, NueeG[4] = {}, GainNuee = 0, NueeN = 1;
	/** Chaque rang de l'atelier coute un peu plus que le precedent. */
	static int32 PrixRang(int32 Prix, int32 Rang) { return FMath::RoundToInt(Prix * (1 + 0.6f * Rang) / 10) * 10; }
	static FMobaProfil& Moi();

	FString Nom; int32 Niveau = 1, XP = 0, Essence = 500000, Icone = 0;
	int32 Chroma[NbPlaces] = {}; uint32 Tenues[NbHeros] = {}; bool Icones[NbIcones] = {};       // icones : portraits, voies de runes, sorts ultimes
	int32 Sorts[2] = { 0, 1 }, Poste = 1, Difficulte = 1, Hero = 0, Carte = 0, CarteSolo = -1, Taille = 5;      // CarteSolo : la carte choisie hors ligne, pendant qu'un salon impose la sienne
	int32 Maitrise[NbPlaces] = {}, Victoires = 0, Defaites = 0;
	TArray<FMobaPartie> Histo;

	// Bilan de la derniere partie, pour l'ecran de fin
	int32 GainXP = 0, GainEssence = 0, GainMaitrise = 0, XPAvant = 0, NiveauAvant = 1;

	static int32 XPNiveau(int32 N) { return 300 + 40 * FMath::Min(N, 20); }
	/** Ce que demande le niveau en cours : le compte le dit ; sans compte (essais), la regle d'ici. */
	int32 XPMax = 0; int32 XPTotal() const { return XPMax > 0 ? XPMax : XPNiveau(Niveau); }
	/** Niveau de maitrise de ce champion : sans fin avec un compte. */
	int32 RangDe(int32 H, float* Part = nullptr) const;
	/** Rang de maitrise d'un champion (0 a 7) et part du rang en cours. */
	static int32 Rang(int32 Points, float* Part = nullptr);
	static FString ImageIcone(int32 I);
	static FString NomIcone(int32 I);
	bool ATenue(int32 H, int32 C) const { return C == 0 || H >= NbHeros || ((Tenues[H] >> C) & 1); }
	bool AIcone(int32 I) const { return I < NbHeros || Icones[I]; }
	bool AcheteTenue(int32 H, int32 C);
	bool AcheteIcone(int32 I);
	void FinDePartie(AMobaGameMode* G);
	void Charge();
	void Sauve() const;
};
