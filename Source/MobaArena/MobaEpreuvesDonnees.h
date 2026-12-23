#pragma once
#include "CoreMinimal.h"
#include "MobaData.h"

/** A qui va bien une broderie ou un don de la forge. */
enum class EPour : uint8 { Tous, Physique, Magie, Melee, Distance, Defense, Soutien };

/** Une broderie : ce qu'on coud a son champion entre deux combats. Palier : 0 lin, 1 soie, 2 or, 3 relique. */
struct FMobaBroderie
{
	FString Cle, Nom, Texte; uint8 Palier = 0; EPour Pour = EPour::Tous; FMobaStats S, Niveau; TArray<FMobaRegleMod> Regles; TArray<FMobaAction> Debut;
	float Or = 0, Force = 0, Fleurs = 0, Invocateurs = 0, Secours = 0, Taille = 1, PvPart = 0, PvActuels = 0, Garde = 0, Degats = 0, Loin = 0, TropPlein = 0, Partage = 0, Releve = 0, Acheve = 0, DonsOr = 0, Ralentis = 0, Souffle = 0, Ensemble = 0, Traque = 0, Passeur = 0, StatsPart = 0;
	int32 Relances = 0; TArray<int32> Tirage; bool bLames = false, bBond = false, bVoile = false;
	/** Ce qui grandit : 0 a chaque champion abattu, 1 a chaque manche perdue, 2 a chaque manche ; -1 rien. */
	int32 Cumul = -1, CumulMax = 0; FMobaStats CumulS; float CumulForce = 0; bool bAvant = false;
};
struct FMobaDonForge
{
	FString Cle, Nom, Stat; float V[3] = {}; EPour Pour = EPour::Tous;
	void Donne(FMobaStats& S, int32 Palier) const; FString Phrase(int32 Palier) const;
};
struct FMobaDecret { FString Cle, Nom, Texte; float Feu = 1, Or = 0, Taille = 1, PvPart = 0, Hate = 0; int32 Fleurs = 1; bool bDons = false, bNuit = false, bLien = false, bFoudre = false; };
struct FMobaDon { float Or = 0; int32 Broderie = 0, Relique = 0, Forge = 0, Relances = 0; };
/** Toute la Lice : Content/Moba/Donnees/lice.json, ecrit par Scripts/epreuves.py. */
struct FMobaLice
{
	TArray<int32> Degats, Niveaux; TArray<FMobaDon> Dons; float PrixForge = 750, PrixRelique = 4000, Marche = 45, Entree = 4, Feu = 28; int32 Relances = 3;
	TArray<FMobaBroderie> Brod; TArray<FMobaDonForge> Forge; TArray<FMobaDecret> Decrets; TArray<FString> TerrainCle, Terrain;
	static const TCHAR* NomPalier(int32 P) { static const TCHAR* N[4] = { TEXT("Broderie de lin"), TEXT("Broderie de soie"), TEXT("Broderie d’or"), TEXT("Relique") }; return N[FMath::Clamp(P, 0, 3)]; }
	static FLinearColor Teinte(int32 P) { static const FLinearColor C[4] = { FLinearColor(0.55f, 0.60f, 0.66f), FLinearColor(0.93f, 0.62f, 0.20f), FLinearColor(0.72f, 0.42f, 1.f), FLinearColor(0.95f, 0.93f, 0.86f) }; return C[FMath::Clamp(P, 0, 3)]; }
};
namespace Moba { const FMobaLice& Lice(); }
namespace MobaMods { void LitLice(FMobaLice& O); }