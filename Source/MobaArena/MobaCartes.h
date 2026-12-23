#pragma once
#include "CoreMinimal.h"

struct FMobaRegleMod;
struct FMobaPlanMod;

/** Regle d'une carte : detruire le Nexus, la meme chose sur une seule voie avec des champions tires au sort, tenir cinq points, rester le dernier debout, survivre dans un monde sans fin, huit duos en manches, ou une horde a tenir quinze minutes. */
enum class EMobaRegle : uint8 { Classique, Melee, Domination, Royale, Terres, Arene, Nuee };

/** Une carte et son mode de jeu. Le niveau, la mini-carte et la grille des murs portent le meme suffixe. */
struct FMobaCarte
{
	const TCHAR* Niveau = nullptr; const TCHAR* Suffixe = nullptr; const TCHAR* Nom = nullptr; const TCHAR* Accueil = nullptr; const TCHAR* Format = nullptr; const TCHAR* Texte = nullptr;
	EMobaRegle Regle = EMobaRegle::Classique;
	int32 Equipe = 3;
	/** Chacun pour soi : nombre de combattants ; 0 : deux equipes. */
	int32 Total = 0;
	/** Ce que couvrent la mini-carte et la grille de vue. */
	FVector2D Min, Max;
	/** Partie montree sur la mini-carte, et bande qu'elle y occupe (0 a 1 du haut vers le bas). */
	FVector2D VueMin, VueMax; float BandeY = 0, BandeH = 1;
	/** Limites de la camera. */
	FVector2D CamMin, CamMax;
	/** Du camp bleu vers le camp rouge. */
	FVector2D Axe = FVector2D(1, 0);
	/** Postes d'une equipe, dans l'ordre de l'ecran de selection (0 haut, 1 bas, 2 jungle, 3 milieu, 4 soutien). */
	TArray<int32> Postes;
	int32 NiveauDepart = 1; float OrDepart = 0, OrPlus = 0, XPPlus = 0;
	float PremiereVague = 30;
	/** Modes de jeu : secondes entre deux vagues (0 : le rythme d'origine), et ce qui multiplie l'attente apres la mort, les recharges, les degats, la vitesse et les soins. */
	float Vague = 0, KRetour = 1, KRecharge = 1, KDegats = 1, KVitesse = 1, KSoins = 1;
	bool bSansSbires = false, bHasard = false;
	/** Victoire au nombre d'eliminations, ou en tete quand le temps est ecoule ; 0 : non. */
	int32 ButElim = 0; float Temps = 0;
	/** Carte ou mode venu d'un mod : son nom chez les autres (mod/id), ses regles, son plan. */
	const TCHAR* Cle = nullptr; bool bMod = false; TSharedPtr<TArray<FMobaRegleMod>> Regles; TSharedPtr<FMobaPlanMod> Plan;
	FString Mini() const { return bEpreuve() ? FString(TEXT("T_UI_Carte")) + Suffixe : FString(TEXT("T_Minimap")) + Suffixe; }
	/** Les deux modes a part : leur monde est fabrique au lancement, dans le niveau du mode survie. */
	bool bEpreuve() const { return Regle == EMobaRegle::Arene || Regle == EMobaRegle::Nuee; }
	/** Combattants de l'equipe d'une personne, elle comprise. */
	int32 Escouade() const { return Total > 0 && !bEpreuve() ? 1 : Equipe; }
	int32 Champions() const { return Total > 0 ? Total : Equipe * 2; }
	/** Negatif du cote bleu, positif du cote rouge. */
	float Cote(const FVector& P) const { return P.X * Axe.X + P.Y * Axe.Y; }
};

namespace Moba
{
	const TArray<FMobaCarte>& Cartes();
	TArray<FMobaCarte>& CartesM();
	/** Les tables viennent de changer : retient la taille d'origine de chacune. */
	void RetientTailles();
	/** Ouvre le niveau de cette carte ; plusieurs modes peuvent partager le meme. */
	void OuvreCarte(const UObject* Ctx, int32 i);
	/** Numero d'une carte d'apres son niveau, son nom ou sa cle ; -1 : inconnue. */
	int32 CarteDeNom(const FString& N);
	/** Carte ouverte en ce moment. */
	int32 CarteIci();
	const FMobaCarte& Carte();
	/** A l'ouverture d'un niveau : retient la carte d'apres son nom. */
	void FixeCarte(const UWorld* W);
	/** Duel, deux contre deux... : nombre de joueurs par equipe d'une carte ; 0 rend la taille d'origine ; carte -1 : toutes. */
	void RegleTaille(int32 Carte, int32 N);
	/** Mode survie : places du monde ouvert (une seule hors ligne). */
	void RegleMonde(int32 N);
	/** La Nuee : de une a quatre places. */
	void RegleNuee(int32 N);
	const TCHAR* NomPoste(int32 Poste);
}
