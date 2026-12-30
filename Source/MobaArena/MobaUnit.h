#pragma once
#include "CoreMinimal.h"
#include "AIController.h"
#include "GameFramework/Character.h"
#include "MobaData.h"
#include "MobaMiroir.h"
#include "MobaUnit.generated.h"

class AMobaGameMode;
class UStaticMeshComponent;
class UMaterialInstanceDynamic;

UCLASS()
class MOBAARENA_API AMobaAIController : public AAIController
{
	GENERATED_BODY()
public:
	AMobaAIController();
};

enum class EMobaOrder : uint8 { Idle, Move, AttackMove, Attack };

/** Base commune a tout ce qui a des points de vie : champions, sbires, monstres, tours, nexus. */
UCLASS(Abstract)
class MOBAARENA_API AMobaUnit : public ACharacter
{
	GENERATED_BODY()
public:
	AMobaUnit(const FObjectInitializer& O = FObjectInitializer::Get());
	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;
	virtual void Tick(float Dt) override;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Moba") EMobaTeam Team = EMobaTeam::Neutral;
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Moba") EMobaKind Kind = EMobaKind::Minion;
	UPROPERTY(VisibleAnywhere, Category = "Moba") TObjectPtr<UStaticMeshComponent> Model;

	// --- Etat ---
	FMobaStats Stats;
	float HP = 1, Mana = 0;
	/** Les boucliers s'additionnent ; certains n'arretent que la magie. Shield : leur somme. */
	struct FBouclier { float V = 0, T = 0; bool bMagie = false; };
	TArray<FBouclier> Boucliers; float Shield = 0;
	int32 Level = 1;
	bool bDead = false;
	bool bInvulnerable = false;      // structures protegees par la tour precedente
	bool bVisibleToEnemy = true;
	int32 BrushId = -1;
	float DeathTime = 0;
	float LastCombatTime = -100, LastHeroHitTime = -100;
	float RevealT = 0;

	float StunT = 0, RootT = 0, SlowPct = 0, SlowT = 0;
	/** Ralentissements en cours. SlowPct et SlowT : le plus fort et ce qu'il lui reste ; a sa fin, le suivant prend le relais. */
	struct FLent { float Pct = 0; double Fin = 0; };
	TArray<FLent> Lents; void SuiteLent();
	/** Autres controles (voir ECC), et celui qui charme, effraie ou provoque. */
	float CCt[ECC::Nb] = {}; TWeakObjectPtr<AMobaUnit> CCDe; float AirTotal = 0;
	float StaseT = 0, IntouchT = 0;        // hors d'atteinte : fige, ou seulement impossible a viser
	float InarretT = 0;                    // insensible aux controles
	float CamoT = 0;                       // camouflage : visible de tout pres seulement
	float VuT = 0;                         // revele par une balise ou un sort
	float NoirH = 0;                       // bataille royale : plonge dans le noir, il ne voit plus que de tout pres
	/** Duel : personne d'autre que l'adversaire ne peut viser ni blesser. */
	float DuelT = 0; TWeakObjectPtr<AMobaUnit> Duel; bool HorsDuel(const AMobaUnit* Autre) const;
	bool bFantome = false;                 // traverse les unites
	/** Armure et resistance magique retirees pour un temps. */
	float BriseArm = 0, BriseArmT = 0, BriseRM = 0, BriseRMT = 0;
	/** Compteurs poses par un champion ou un objet sur cette unite. */
	struct FMarque { float N = 0; double Fin = 0; };
	TMap<uint64, FMarque> Marques;
	float Marque(const AMobaUnit* Src, int32 Code) const;
	/** Ajoute N (sans depasser Max) et relance la duree ; renvoie le total. */
	float Marquer(const AMobaUnit* Src, int32 Code, float Duree, float N = 1, float Max = 1e9f);
	void Demarquer(const AMobaUnit* Src, int32 Code);
	/** Bonus de statistiques passagers ; le meme numero remplace le precedent. */
	struct FBienfait { int32 Id = 0; FMobaStats S; float T = 0; };
	TArray<FBienfait> Bienfaits;
	virtual void Donne(int32 Id, const FMobaStats& S, float Duree);
	void Retire(int32 Id);
	bool AEffet(int32 Id) const { return Bienfaits.ContainsByPredicate([Id](const FBienfait& B) { return B.Id == Id; }); }
	/** Battle royale. Vol : 1 a bord, 2 en chute, 3 bond d'un tremplin. */
	int32 Vol = 0; bool bMonte = false;
	/** Vrai si l'unite ne peut ni bouger ni agir de son plein gre. */
	bool Fige() const { return Vol > 0 || StunT > 0 || CCt[ECC::Air] > 0 || CCt[ECC::Endormi] > 0 || CCt[ECC::Supprime] > 0 || StaseT > 0; }
	bool Force() const { return CCt[ECC::Charme] > 0 || CCt[ECC::Peur] > 0 || CCt[ECC::Provoque] > 0; }
	bool Entrave() const { return Fige() || Force() || RootT > 0; }
	bool Silencieux() const { return CCt[ECC::Silence] > 0; }
	/** Efface les controles, sauf projections et cloue-sur-place si demande. */
	void Purifie(bool bTout);
	void Ralentit(float Pct, float Duree);
	void Projette(const FVector& Dest, float Vitesse);
	float BuffMS = 0, BuffMST = 0, BuffAS = 0, BuffAST = 0, StealthT = 0;
	float FaibleT = 0, Faible = 0;   // degats infliges reduits
	float SoinT = 0;                 // soins recus reduits
	float DelivreT = 0;              // controles raccourcis
	struct FFeu { TWeakObjectPtr<AMobaUnit> Src; float DPS = 0, T = 0; bool bVrai = false; int32 Id = 0; bool bMagie = true; };
	TArray<FFeu> Feux; float FeuT = 0;
	void Brule(AMobaUnit* Src, float Total, float Duree, bool bVrai);
	/** Brulure qui se relance au lieu de s'ajouter : une seule par numero et par source. */
	void BruleId(AMobaUnit* Src, int32 Id, float Total, float Duree, bool bVrai, bool bMagie = true);
	float ProtegeT = 0;              // rien ne blesse
	/** Regles de mods en service sur cette unite. */
	FMobaRegleur Mods;
	/** Bonus de vitesse passager : le plus fort l'emporte. */
	void Accelere(float Pct, float Duree);
	/** Bonus de cadence passager : meme regle. */
	void Cadence(float Pct, float Duree);
	EMobaBuff Crest = EMobaBuff::None; float CrestT = 0;
	bool bBossBuff = false; float BossBuffT = 0;

	// --- Ordres ---
	void OrderMove(const FVector& Loc);
	/** Vers : cible choisie d'avance, sinon la plus proche. */
	void OrderAttackMove(const FVector& Loc, AMobaUnit* Vers = nullptr);
	void OrderAttack(AMobaUnit* Target);
	void OrderStop();
	EMobaOrder Order = EMobaOrder::Idle;
	FVector OrderLoc = FVector::ZeroVector;
	TWeakObjectPtr<AMobaUnit> OrderTarget;
	TWeakObjectPtr<AMobaUnit> EngagedTarget;

	// --- Requetes ---
	FString DisplayName;
	float Radius() const { return UnitRadius; }
	bool IsStructure() const { return Kind == EMobaKind::Turret || Kind == EMobaKind::Inhibitor || Kind == EMobaKind::Nexus; }
	bool IsHero() const { return Kind == EMobaKind::Hero; }
	bool IsHostileTo(const AMobaUnit* O) const { return O && O->Team != Team; }
	bool CanBeTargetedBy(const AMobaUnit* By) const;
	bool CanAct() const { return !bDead && !Fige() && !Force() && !bDashing; }
	bool PeutFrapper() const { return !bDead && !Fige() && !bDashing && CCt[ECC::Desarme] <= 0 && CCt[ECC::Charme] <= 0 && CCt[ECC::Peur] <= 0; }
	bool CanMove() const { return CanAct() && RootT <= 0; }
	float EdgeDist(const AMobaUnit* O) const;
	float MoveSpeed() const;
	float AttackSpeed() const;
	bool IsStealthed() const { return StealthT > 0 || CamoT > 0; }
	/** Degats restants apres l'armure ou la resistance magique, penetration comprise. */
	float Passe(const AMobaUnit* Src, bool bMagie) const;
	bool EnDash() const { return bDashing; }
	bool IsMovingNow() const { return GetVelocity().SizeSquared2D() > 100.f; }
	float FeetZ() const;
	/** Derniere position sure, pour ramener une unite sortie de la carte. */
	FVector LastGood = FVector::ZeroVector;
	float NavCheckT = 0.f, PerduT = 0.f;
	/** Posee expres hors du sol praticable (en vol, accrochee a quelqu'un) : le filet de securite n'y touche pas. */
	virtual bool SansFilet() const { return false; }
	bool bHasGood = false;
	FVector Ground() const { return FVector(GetActorLocation().X, GetActorLocation().Y, FeetZ()); }
	virtual float HeadHeight() const { return 200.f; }
	virtual FVector MuzzleLocation() const;
	/** Recette d'effets de ses tirs (voir MobaParticules.h). */
	virtual int32 StyleTir() const { return 0; }
	virtual int32 GoldValue() const { return 0; }
	virtual int32 XPValue() const { return 0; }
	/** Bete qui ne fait de mal a personne : rien ne l'attaque de soi-meme. */
	virtual bool Paisible() const { return false; }

	// --- Combat ---
	virtual float TakeHit(AMobaUnit* Source, const FMobaHit& Hit);
	void Heal(float Amount, bool bShow = true);
	void AddShield(float Amount, float Duration, bool bMagie = false);
	virtual void Die(AMobaUnit* Killer);
	void DashTo(const FVector& Dest, float Speed, TFunction<void()> OnEnd);
	void PlayAttackAnim(float Duration);
	void Flash(float Strength = 1.f) { FlashT = Strength; }

	void SetUnitRadius(float R) { UnitRadius = R; }
	void SetVisibleForPlayer(bool bVis);
	/** Lisere autour de l'unite : 0 aucun, 3 ennemi, 4 allie. */
	void Contour(int32 V);
	bool Montre() const { return bShown; }
	bool Arme() const { return WindupT > 0; }
	bool PretAFrapper() const { return AttackCD <= 0; }
	float ResteElan() const { return WindupT; }
	/** En ligne : chez le joueur, l'attaque etait deja partie quand l'ordre a ete donne. Le serveur, un rien en retard, la donne aussi. */
	bool bElanDit = false;
	/** Position tenue tant que la touche est enfoncee : les ordres attendent. */
	bool bTenu = false;

	// --- En ligne ---
	/** Numero chez le serveur, et camps qui la voient (1 bleu, 2 rouge). */
	uint32 NumR = 0; uint8 VuPar = 3; mutable uint32 VuCle = 0; mutable bool bVuCle = false;
	FMobaSuivi Suivi; bool bConnu = false;
	/** Cadence et vitesse calculees par le serveur. */
	float CadR = 0, VitR = 0;
	/** Compteurs : chaque coup et chaque geste partent une fois chez les joueurs. */
	uint8 NbCoups = 0, NbGestes = 0; float DurCoup = 0, ArmeCoup = 0; int8 QuelCoup = -1;
	virtual void PlieFiche(FMobaPli& A); void PlieVif(FMobaPli& A);
	void JoueCoup(); virtual void JoueGeste() {}
	virtual void TombeMiroir(); virtual void ReleveMiroir();
	virtual void TickPantin(float Dt);

protected:
	friend class AMobaHero; friend class AMobaTerres; friend class AMobaEpreuve; friend class AMobaArene; friend class AMobaNuee;
	virtual void Durees(TArray<float*, TInlineAllocator<32>>& L);
	// --- Runes : sans effet hors des champions ---
	/** Vrai si un voile arrete ce sort. */
	virtual bool Pare(AMobaUnit* Source, const FMobaHit& H) { return false; }
	/** Dernier mot avant le depart d'une attaque : critique, attaque renforcee. */
	virtual void PrepareCoup(AMobaUnit* T, FMobaHit& H) {}
	/** Derniere chance avant la mort ; vrai si l'unite survit. */
	virtual bool Sauve(AMobaUnit* Killer) { return false; }
	virtual void Interrompu() {}
	/** Un sort de ce champion vient de toucher T (mods). */
	virtual void SortPorte(AMobaUnit* T, int32 S) {}
	virtual void BienfaitsChanges() {}
	virtual float BonusMS() const { return 0; }
	virtual float BonusAS() const { return 0; }
	virtual float Facteur(const AMobaUnit* T, const FMobaHit& H) const { return 1; }
	virtual float Reduit(float Dmg, const AMobaUnit* Source, const FMobaHit& H) { return Dmg; }
	virtual void ApresCoup(AMobaUnit* T, float Total, const FMobaHit& H) {}
	virtual void ApresRecu(AMobaUnit* Source, float Total, const FMobaHit& H) {}

	virtual void TickOrders(float Dt);
	virtual void OnAttackLaunched(AMobaUnit* Target) {}
	virtual float AttackDamageVs(const AMobaUnit* Target) const { return Stats.AD; }
	/** Portee d'attaque du moment (attaque renforcee plus longue). */
	virtual float Portee(const AMobaUnit* T) const { return Stats.Range; }
	virtual bool bUsesProjectile() const { return Stats.Range > 250; }
	virtual FName ProjectileMesh() const { return TEXT("SM_Bolt"); }
	virtual FLinearColor ProjectileColor() const { return Moba::TeamColor(Team); }
	/** Hauteur de la cloche, en part de la distance ; taille du projectile. */
	virtual float ArcTir() const { return 0; }
	virtual float TailleTir() const { return Kind == EMobaKind::Turret ? 1.6f : (Kind == EMobaKind::Hero ? 0.8f : 0.55f); }
	/** Decalage autour de la cible, pour que plusieurs attaquants l'entourent. */
	virtual float AnglePlace() const { return 0; }
	virtual float ProjectileSpeed() const { return 1500.f; }

	/** Rapproche de la cible et l'attaque des que possible. */
	void Engage(AMobaUnit* T, float Dt);
	void RequestMove(const FVector& Dest, float Accept);
	void HaltMove();
	/** Mode survie : le monde genere n'a pas de maillage de navigation, l'unite suit un chemin de cases. */
	void Chemine(float Dt);
	TArray<FVector2D> Route; int32 RouteI = 0; bool bRouteCourte = false; float RouteAttend = 0; double RouteReste = 1e18;
	void FaceTo(const FVector& Loc, float Dt, float Speed = 12.f);
	void FireAttack();
	/** Attaque annulee avant le coup : la recharge est rendue. */
	void AnnuleElan() { if (WindupT > 0) { WindupT = 0; AttackCD = 0; } }
	/** Ordre de marcher ou de s'arreter pendant l'elan : comme AnnuleElan, sauf dans les derniers instants, ou le coup part quand meme. */
	void LacheElan(); static constexpr float ElanSur = 0.035f; bool ElanSurs() const { return WindupT > 0 && WindupT <= ElanSur; }
	void Separate(float Dt); float SerreT = 0;
	void ApplyModel(const FString& MeshName, float Scale);

	AMobaGameMode* GM() const;

	float UnitRadius = 40;
	float AttackCD = 0, WindupT = 0, WindupTotal = 0;
	TWeakObjectPtr<AMobaUnit> WindupTarget;
	FVector LastMoveDest = FVector(1e9f);
	float LastMoveReq = -10;
	float FlashT = 0;
	bool bDashing = false;
	float Haut = 0;                        // hauteur d'une projection en l'air
	FVector DashDest; float DashSpeed = 0; TFunction<void()> DashEnd;
	float AttackAnimT = 0, AttackAnimDur = 0.3f;
	bool bShown = true;

	UPROPERTY() TArray<TObjectPtr<UMaterialInstanceDynamic>> ModelMats;
	/** Corps a squelette des creatures ; il suit Model, qui reste alors vide et sert de support. */
	UPROPERTY() TObjectPtr<class USkeletalMeshComponent> Corps;
	/** Vrai quand ce corps est celui qu'on voit (Ysra n'a le sien qu'en forme de lynx). */
	bool bCorps = false;
	class UMobaBeteAnim* Bete() const;
	/** Attaque suivante : -1 en alternance, 0 la premiere, 1 la seconde. */
	virtual int32 CoupSuivant() const { return -1; }
	UPROPERTY() TObjectPtr<UAnimSequence> AttackAnimSeq;
};
