#pragma once
#include "CoreMinimal.h"
#define OBJETS_EFFETS
#include "MobaObjetsTable.inl"
#undef OBJETS_EFFETS
#include "MobaData.generated.h"

class UStaticMesh;
class UMaterialInterface;
class UTexture2D;
class USoundBase;
class UAnimSequence;
class AMobaUnit;

UENUM(BlueprintType)
enum class EMobaTeam : uint8 { Blue, Red, Neutral };

UENUM(BlueprintType)
enum class EMobaKind : uint8 { Hero, Minion, Monster, Turret, Inhibitor, Nexus, Pet, Ward };

UENUM(BlueprintType)
enum class EMobaMinionType : uint8 { Melee, Caster, Siege, Super, Belier };

UENUM(BlueprintType)
enum class EMobaMonsterType : uint8 { Wolf, Golem, Wisp, Boss, Gardeau, Roncier, Crapaud, Rapace, Crabe, Vouivre, Silure, Brumeloup, Meulier, Vasard, Belier };

UENUM(BlueprintType)
enum class EMobaBuff : uint8 { None, Ember, Tide };

/** Statistiques d'une unite (de base, bonus d'objets, ou total). Les parts sont en fraction : 0,25 pour 25 %. */
struct FMobaStats
{
	float HP = 0, HPRegen = 0, Mana = 0, ManaRegen = 0;
	float AD = 0, AP = 0, Armor = 0, MR = 0;
	float AS = 0;          // attaques par seconde (base) ou bonus en fraction (objets)
	float MS = 0, MSPct = 0, Range = 0;
	float LifeSteal = 0, Omni = 0;                       // soin sur les attaques ; soin sur tous les degats
	float Hate = 0;                                      // 100 de hate : deux fois plus de sorts
	float Crit = 0, DegCrit = 0;                         // chance ; degats en plus de la base de 75 %
	float Letalite = 0, PenArm = 0, PenMag = 0, PenMagPct = 0;
	float SoinP = 0;                                     // force des soins et boucliers donnes
	float Tenacity = 0, ResRal = 0;                      // controles et ralentissements raccourcis
	void Plus(const FMobaStats& B, float K = 1);
	/** Part de recharge restante : 100 / (100 + hate). */
	float Recharge() const { return 100.f / (100.f + FMath::Max(0.f, Hate)); }
	/** Meme regle que la hate, pour l'affichage en pourcentage. */
	static float Part(float H) { return H / (100.f + H); }
};

/** Controles autres que l'etourdissement, l'enracinement et le ralentissement. */
namespace ECC { enum Type : int32 { Air, Silence, Aveugle, Desarme, Charme, Peur, Provoque, Endormi, Supprime, Cloue, Nb }; }

/** Ce qu'un mod peut faire faire. Le meme ordre que les mots de MobaMods.cpp. */
enum class EFaire : uint8 { Degats, Brulure, Etat, Soin, Bouclier, Mana, Or, XP, Vitesse, Cadence, Stats, Invisible, Intouchable, Purifie, Zone, Projectile, Creature, Ruee, Saut, Recharge, Revele, Annonce, Son, Effet, Marque, Si, Attends, Hasard, Nb };
enum class EQuand : uint8 { Attaque, Touche, Sort, SortTouche, Elimination, Acheve, Mort, Recu, Chaque, Apparait, Actif };
enum class EVers : uint8 { Soi, Cible, Allies, Ennemis, ChampionsEnnemis, Equipe, Point };

/** Une action de mod : quoi, vers qui, combien. */
struct FMobaAction
{
	EFaire Quoi = EFaire::Degats; EVers Vers = EVers::Cible; int32 Id = 0;
	/** Combien : une base, un pas par rang (ou par niveau), et des parts de statistiques. */
	float V = 0, VNiv = 0, AP = 0, AD = 0, PV = 0, PVCible = 0, Manque = 0;
	float Duree = 3, Rayon = 300, Portee = 800, Vitesse = 1500, Periode = 0.5f, Angle = 0, Chance = 1, Echelle = 1;
	int32 Nombre = 1, Max = 3, Slot = -1, Test = 0;
	float Stun = 0, Root = 0, SlowPct = 0, SlowDur = 0, CC[ECC::Nb] = {}, Pousse = 0; bool bPull = false;
	bool bMagie = true, bVrai = false, bPerce = false, bSuit = false, bCouleur = false, bMoi = false; FLinearColor C = FLinearColor::White;
	FString Texte, Nom; FMobaStats S;
	TArray<FMobaAction> Puis, Allies, Sinon;
};
/** « Quand ceci arrive, fais cela. » */
struct FMobaRegleMod { EQuand Quand = EQuand::Touche; int32 Id = 0, Chaque = 1, Sort = -1; float Recharge = 0, Chance = 1, Periode = 1; bool bChampions = false; TArray<FMobaAction> Faire; };

/** Les regles de mod qui s'appliquent a une unite, avec leurs recharges et leurs compteurs. */
struct FMobaRegleur
{
	TArray<const FMobaRegleMod*> L; int32 Tour = 0;
	struct FEtat { double Pret = 0; int32 N = 0; float T = 0; }; TMap<int32, FEtat> E;
	void Joue(AMobaUnit* Moi, EQuand Q, AMobaUnit* Cible, int32 Sort = -1);
	void Avance(AMobaUnit* Moi, float Dt);
};

/** Comment un sort se vise. */
enum class EMobaCast : uint8 { Line, Ground, Nova, Dash, Buff, Heal, Cone, Unit, Ally, Blink };

/** Description complete d'un sort. MobaSorts.cpp ajoute ce qui sort de l'ordinaire. */
struct FMobaAbility
{
	FString Name, Desc, Icon;
	EMobaCast Type = EMobaCast::Line;
	FLinearColor Color = FLinearColor::White;
	int32 Style = 0;         // famille d'effets : 1 + numero du champion
	float CD = 8, CDPerLevel = 0, Mana = 50;
	float Range = 900, Radius = 80, Speed = 1400, Delay = 0.f;
	float Damage = 0, DamagePerLevel = 0, ADRatio = 0, APRatio = 0;
	float BADRatio = 0;      // part de l'attaque bonus seulement
	float PVMoi = 0, PVCible = 0;                        // part de mes PV, des PV de la cible
	bool bMagic = true;
	bool bPierce = false;
	int32 Perce = 0;         // nombre de cibles d'un trait ; 0 : une, ou toutes si bPierce
	int32 Count = 1;         // nombre de projectiles en eventail
	float Angle = 0;         // ouverture d'un cone
	float Splash = 0;        // rayon d'explosion a l'impact d'une ligne
	float Stun = 0, Root = 0, SlowPct = 0, SlowDur = 0;
	float CC[ECC::Nb] = {};
	float Pousse = 0;        // recul inflige ; negatif : attire
	bool bPull = false;
	float Execute = 0;       // fraction des PV manquants ajoutee aux degats
	float Heal = 0, HealPerLevel = 0;
	float Shield = 0, ShieldPerLevel = 0;
	float BuffMS = 0, BuffAS = 0, BuffDur = 0;
	bool bStealth = false;
	int32 Charges = 0;       // sorts gardes en reserve
	float Canal = 0;         // duree d'une incantation tenue
	bool bSurCoup = false;   // declenche les effets d'attaque
	bool bBascule = false;   // s'allume et s'eteint
	bool bPassif = false;    // ne se lance pas : agit tout seul
	/** Mods : ce que le sort fait en plus, une fois lance, puis sur chaque ennemi touche. */
	TArray<FMobaAction> Faire, SurTouche;
	float Croit(int32 Rang, float B, float P) const { return B + P * FMath::Max(0, Rang - 1); }
};

struct FMobaHeroDef
{
	FString Name, Title, Role, Lore;  // Lore : le conseil de jeu
	FString Origin, Story;            // d'ou vient le champion, et son histoire en deux phrases
	bool bFemale = false;
	bool bRanged = false;
	FLinearColor ColorA, ColorB;     // couleurs du corps
	FLinearColor Accent;
	float Scale = 1.1f;
	FString AttackAnim;
	FMobaStats Base, PerLevel;
	TArray<FMobaAbility> Abilities;  // 4 sorts ; un changeforme en a 7 (les trois derniers dans son autre forme)
	FString PassifNom, Passif;       // capacite passive
	FString Recit;                   // la longue histoire, paragraphes separes par |
	TArray<FString> Liens;           // champions lies, et pourquoi
	TArray<int32> Build;             // objets majeurs conseilles, dans l'ordre (les bots les suivent)
	int32 Debut = 15;                // objet de depart
	/** Champion de mod : ses regles, et le champion du jeu dont il prend le corps. */
	TArray<FMobaRegleMod> Regles; int32 Modele = -1; bool bMod = false;
	int32 Corps(int32 Idx) const { return Modele >= 0 ? Modele : Idx; }
};

struct FMobaEffet { EEff E = EEff::Rien; float P[4] = {}; };

struct FMobaItem
{
	FString Name, Desc, Texte, Groupe;   // Desc : les statistiques ; Texte : l'effet ; Groupe : un seul objet du groupe a la fois
	int32 Cost = 0;
	FMobaStats Bonus;
	int32 Rang = 3;                  // 0 consommable, 1 depart, 2 bottes, 3 de base, 4 avance, 5 majeur, 6 balise
	TArray<int32> De;                // composants
	TArray<int32> Vers;              // objets qu'il sert a fabriquer
	TArray<FMobaEffet> Effets;
	TArray<FMobaRegleMod> Regles;    // objet de mod
	FString Actif; float ActifCD = 0, ActifPortee = 0; int32 ActifCible = 0;   // cible : 0 soi, 1 ennemi, 2 sol, 3 allie
	const float* Ef(EEff E) const { for (const FMobaEffet& X : Effets) { if (X.E == E) { return X.P; } } return nullptr; }
	bool Conso() const { return Rang == 0; }
	/** Objet qu'une touche declenche. */
	bool Active() const { return Rang == 0 || !Actif.IsEmpty(); }
	/** Combien tiennent dans une case. */
	int32 Pile() const;
};

struct FMobaHit
{
	float Damage = 0;
	bool bMagic = false;
	bool bTrue = false;
	bool bAbility = false;
	float Stun = 0, Root = 0, SlowPct = 0, SlowDur = 0;
	bool bPull = false;
	float Execute = 0;
	bool bRune = false;              // degats d'une rune, d'un objet ou d'une brulure : n'en declenchent pas d'autres
	float CC[ECC::Nb] = {};
	float Pousse = 0; FVector PousseDe = FVector::ZeroVector;   // recul depuis un point (nul : depuis la source)
	float PVCible = 0;               // part des PV maximum de la cible
	bool bAttaque = false;           // attaque de base
	bool bSurCoup = false;           // sort qui declenche aussi les effets d'attaque
	bool bCrit = false;
	bool bZone = false;              // plusieurs cibles : les soins comptent moins
	bool bFamilier = false;          // porte par une creature
	bool bTour = false;              // sort qui abime les batiments
	int32 Sort = -1;                 // case du sort
	TFunction<void(AMobaUnit*)> Suite;   // une fois le coup porte
	/** Empeche de bouger ou d'agir. */
	bool Fige() const { return Stun > 0 || Root > 0 || bPull || Pousse != 0 || CC[ECC::Air] > 0 || CC[ECC::Charme] > 0 || CC[ECC::Peur] > 0 || CC[ECC::Provoque] > 0 || CC[ECC::Endormi] > 0 || CC[ECC::Supprime] > 0; }
	static FMobaHit De(const FMobaAbility& A, float Degats);
};

namespace Moba
{
	const TArray<FMobaHeroDef>& Heroes();
	const TArray<FMobaItem>& Items();
	/** Les memes tables, que MobaMods.cpp complete. */
	TArray<FMobaHeroDef>& HeroesM();
	TArray<FMobaItem>& ItemsM();
	/** Image d'un sort (0 a 3, puis l'autre forme) ou de la capacite passive (-1). */
	FString IconeSort(int32 Hero, int32 Slot);
	/** Variantes de couleur : decalage de teinte, saturation, clarte, force. La premiere est la tenue d'origine. */
	struct FChroma { const TCHAR* Nom; FLinearColor V; FLinearColor Pastille; };
	const TArray<FChroma>& Chromas();

	/** Partie d'essai lancee par un test : rien n'est lu ni ecrit dans les reglages du joueur. */
	bool Essai();
	FLinearColor TeamColor(EMobaTeam Team);
	inline EMobaTeam Enemy(EMobaTeam T) { return T == EMobaTeam::Blue ? EMobaTeam::Red : EMobaTeam::Blue; }

	UStaticMesh* Mesh(const FString& Name);
	/** Un corps anime garde ses couleurs (M_Calme) grace a une marque que le moteur ecrit avec l'image : il n'est pas dessine une fois de plus. */
	void Marque(class USkinnedMeshComponent* C);
	UMaterialInterface* Material(const FString& Name);
	UTexture2D* Texture(const FString& Name);
	UAnimSequence* Anim(const FString& RelPath);
	void Sound(const UObject* Ctx, const FString& Name, const FVector& At, float Volume = 1.f, float Pitch = 1.f);
	void Sound2D(const UObject* Ctx, const FString& Name, float Volume = 1.f);

	/** Point navigable le plus proche (la carte jouable est a z = 0). */
	/** Hauteur du sol (relief, escaliers) sous un point. */
	float FloorZ(const UObject* Ctx, const FVector& Loc);
	/** Le sol ou l'on marche a la verticale de Loc, meme sous une branche ou une arche (FloorZ, lui, s'arrete au premier obstacle en venant du ciel). Autour : de combien on peut s'ecarter. Faux au-dessus d'un mur ou du vide. */
	bool SolMarche(const UObject* Ctx, const FVector& Loc, FVector& Out, float Autour = 25.f);
	/** Point praticable le plus proche, a moins de 90 cm ; faux si l'unite est vraiment sortie du terrain. */
	bool NavNear(const UObject* Ctx, const FVector& Feet, FVector& Out);
	bool ProjectToNav(const UObject* Ctx, const FVector& In, FVector& Out, float Extent = 600.f);
}
