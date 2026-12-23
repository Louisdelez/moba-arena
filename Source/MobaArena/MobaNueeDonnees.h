#pragma once
#include "CoreMinimal.h"

/** Comment une arme de la Nuee frappe. Meme ordre que dans MobaMods::LitNuee. */
enum class EGesteArme : uint8 { Tir, Orbite, Foudre, Trace, Retour, Zone, Suiveurs, Onde, Traverse, Bombe, Tourelle, Arc, Aspire, Aura, Rayon, Ronde, Eventail };
/** Ce qu'un passif, un pacte ou un rang d'atelier change. */
namespace EBon { enum Type : int32 { Armes, Degats, Hate, Zone, Duree, Nombre, Critique, Vitesse, Pv, Regen, Armure, Aimant, Savoir, PvPart, Foule, Or, Soins, Vampire, Vies, Relances, Places, Nb }; }

/** Une arme et ses cinq niveaux, ou son evolution (cinq fois la meme valeur). */
struct FMobaArmeN
{
	FString Cle, Nom, Texte; EGesteArme Geste = EGesteArme::Tir; int32 Evo = -1, Passif = -1, De = -1; bool bClasse = false;
	float Degats[5] = {}, Recharge[5] = { 1, 1, 1, 1, 1 }, Nombre[5] = { 1, 1, 1, 1, 1 }, Rayon[5] = {}, Orbite[5] = {}, Duree[5] = {};
	float Vitesse = 1200, Portee = 900, Pousse = 0, Ralentit = 0, Angle = 0, Cadence = 0.4f, Vie = 0, Etourdit = 0; int32 Chaine = 0; bool bPerce = false, bEclate = false, bRond = false, bEquipe = false;
};
struct FMobaBonusN { FString Cle, Nom, Texte; float V[EBon::Nb] = {}; int32 Rangs = 5, Prix = 100; };
struct FMobaTerreN { FString Cle, Nom, Texte, Machine, Boss; TArray<FString> Betes, Elites; };
/** Toute la Nuee : Content/Moba/Donnees/nuee.json, ecrit par Scripts/epreuves.py. */
struct FMobaNueeD
{
	/** Les six dernieres armes sont celles des classes, dans l'ordre de EMobaRole : combattant, tireur, mage, assassin, tank, soutien. */
	TArray<FMobaArmeN> Armes, Evolutions; TArray<FMobaBonusN> Passifs, Pactes, Atelier, Faveurs; TArray<FMobaTerreN> Terres;
	int32 ArmeDe(const FString& Classe) const { return Armes.IndexOfByPredicate([&](const FMobaArmeN& A) { return A.Cle == Classe; }); }
};
namespace Moba { const FMobaNueeD& Nuee(); }
namespace MobaMods { void LitNuee(FMobaNueeD& O); }