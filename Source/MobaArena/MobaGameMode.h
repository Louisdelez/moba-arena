#pragma once
#include "CoreMinimal.h"
#include "GameFramework/GameModeBase.h"
#include "MobaRunes.h"
#include "MobaUnit.h"
#include "MobaGameMode.generated.h"

/** Capitales accentuees comprises : ToUpper laisse les e accent aigu en minuscule. */
inline FString Maj(FString S) { S.ToUpperInline(); for (TCHAR& C : S.GetCharArray()) { if (C >= 0xE0 && C <= 0xFE && C != 0xF7) { C -= 0x20; } } return S; }

class AMobaHero;
class AMobaMonster;
enum class EMobaRole : uint8;
class AMobaLane;
class AMobaBrush;
class AMobaFountain;
class AMobaCamp;
class AMobaAltar;
class AMobaShop;
class AMobaRelic;
class AMobaPoint;
class UMobaVision;
class AMobaZone;
class AMobaTerres;
class AMobaSurvie;
class AMobaEpreuve;
class AMobaArene;
class AMobaNuee;

enum class EMobaPhase : uint8 { Select, Playing, Ended };

struct FMobaFloatText { FVector Loc; FString Text; FLinearColor Color; float Age = 0, Size = 1; float DriftX = 0, Vie = 0.95f; };
struct FMobaFeed { FString Text; FLinearColor Color; float Age = 0; };
struct FMobaKillLine { FString Killer, Victim; FLinearColor KC, VC; float Age = 0; };

UCLASS()
class MOBAARENA_API AMobaGameMode : public AGameModeBase
{
	GENERATED_BODY()
public:
	/** Champion retenu : l'ecran de chargement est affiche, la partie part des que tout est pret. */
	int32 PendingHero = -1;
	bool Loading() const { return Phase == EMobaPhase::Select && PendingHero >= 0; }
	/** Le joueur et ses allies, puis les adversaires ; et le poste de chacun. */
	TArray<int32> Roster; TArray<EMobaRole> Postes;
	/** Qui tient chaque place : -1 l'ordinateur, sinon le rang d'une personne (0 : celle qui joue ici). */
	TArray<int32> Tenus; EMobaTeam CampDe(int32 Place) const;
	/** Fait venir jusqu'a N champions de plus pendant le chargement ; vrai quand tous sont la. */
	bool Peuple(int32 N); int32 Prets = 0;
	/** Sorts d'invocateur des six champions. */
	int32 Sorts[50][2] = {};
	/** Battle royale : coffres, toile, marchands, montures et conduite des adversaires. Nul sur les autres cartes. */
	UPROPERTY() TObjectPtr<AMobaSurvie> Survie;
	/** Mode survie : le monde, ses habitants et ses betes. Nul sur les autres cartes. */
	UPROPERTY() TObjectPtr<AMobaTerres> Terres;
	friend class AMobaTerres; friend class AMobaEpreuve; friend class AMobaArene; friend class AMobaNuee;
	/** La Lice ou la Nuee. Nul sur les autres cartes. */
	UPROPERTY() TObjectPtr<AMobaEpreuve> Epreuve; AMobaArene* Arene() const; AMobaNuee* Nuee() const; /** Niveau a afficher : celui du champion, ou de son equipe dans la Nuee. */ int32 NiveauDe(const AMobaHero* H) const;
	/** Un combattant en voit-il un autre ? */
	bool VoitRoyale(const AMobaUnit* Qui, const AMobaUnit* Cible) const;
	friend class AMobaSurvie;
	friend class UMobaEnLigne;

	// --- En ligne ---
	/** Partie partagee : le depart se fait quand tout le monde est pret. */
	bool bEnLigne = false, bGo = false, bPret = false; uint32 DernierNum = 0;
	/** Corps d'un champion qui arrive en cours de partie : demande au premier appel, vrai quand il est la. */
	bool CorpsPret(int32 Hero); TMap<int32, TSharedPtr<struct FStreamableHandle>> CorpsEnPlus;
	/** Une place : la personne (nom vide : l'ordinateur), sa tenue et sa page de runes. */
	struct FPlace { FString Nom; int32 Chroma = 0; FMobaPage Page; uint8 Atelier[20] = {}; }; TArray<FPlace> Gens;
	void PlieJeu(FMobaPli& A); void VisionMiroir(); bool RegardVoit(EMobaTeam T, const FVector& P) const;
	/** Pour la personne qui joue ici, ou chez le serveur pour chacune, avec le camp qui est le sien. */
	void PourChacun(TFunctionRef<void(AMobaHero* Moi, EMobaTeam Nous)> F);
	void Ligne(const FMobaKillLine& L); FVector FinEn = FVector::ZeroVector;
	/** 0 debutant, 1 intermediaire, 2 expert : niveau des adversaires. */
	int32 Difficulte = 1;
	void ComposeTeams(int32 Idx, const TArray<int32>& Allies = TArray<int32>());
	/** Aptitude d'un champion a un poste, de 0 a 3. */
	static int32 Convient(int32 Hero, int32 Poste);
	/** Domination : points restants des deux Nexus, et tours tenues. */
	float Score[2] = { 500, 500 }; int32 Meneur = -1;
	UPROPERTY() TArray<TObjectPtr<AMobaPoint>> Points;
	int32 PointsDe(EMobaTeam T) const;
	void PerdScore(EMobaTeam T, float N);
	/** Vouivres abattues par equipe : 0 braise, 1 onde, 2 roche, 3 vent. */
	TArray<int32> Vouivres[2]; int32 Element = -1;
	/** Vasards abattus : chacun renforce les coups de l'equipe contre les batiments. */
	int32 Vasards[2] = { 0, 0 };
	/** La salle est plongee dans le noir : cette equipe ne voit plus que tout pres. */
	float NoirT[2] = { 0, 0 }; float VisionT = 0; double PhysiqueA = 0, LesteA = 0;
	void ReveilleBelier(EMobaTeam T, const FVector& Ici);
	int32 NbVouivres(EMobaTeam T, int32 E) const { int32 N = 0; if ((int32)T < 2) { for (int32 X : Vouivres[(int32)T]) { N += X == E; } } return N; }
	bool Ame(EMobaTeam T) const { return (int32)T < 2 && Vouivres[(int32)T].Num() >= 4; }
	float LoadProgress() const;
	bool bHoldLoad = false; // tests : reste sur l'ecran de chargement
	AMobaGameMode();
	static AMobaGameMode* Get(const UObject* Ctx);
	virtual void BeginPlay() override;
	virtual void Tick(float Dt) override;

	EMobaPhase Phase = EMobaPhase::Select;
	bool IsPlaying() const { return Phase == EMobaPhase::Playing; }
	float MatchTime = 0;
	EMobaTeam Winner = EMobaTeam::Neutral;
	int32 TeamKills[2] = { 0, 0 };
	int32 TeamTowers[2] = { 0, 0 };
	int32 WaveNum = 0;
	/** Premiere vague a 0:30, puis toutes les 30 s ; 25 s des 14:00 et 20 s des 30:00. */
	float NextWave = 30.f;
	float DelaiVague() const;
	/** Modes de mods : victoire aux eliminations ou au temps. */
	void VictoireMod();
	/** Renforts des sbires : un palier toutes les 90 secondes. */
	int32 PalierSbires() const { return FMath::FloorToInt(MatchTime / 90.f); }
	/** Poussee des sbires d'une equipe qui domine (niveaux et tours) : degats en plus et degats retires, entre sbires. */
	float PousseeDegats[2] = { 0, 0 }, PousseeGarde[2] = { 0, 0 };
	/** Temps restant pendant lequel les bots d'une equipe vont affronter l'araignee. */
	float BossCallT[2] = { 0, 0 };
	float BossThinkT = 5.f;
	FString AutoUI; int32 AutoUIIdx = -1; float EndT = 0, SinceStart = 0;
	class AMobaMonster* LivingBoss() const;
	void UpdateBossCall(float Dt);

	void StartMatch(int32 PlayerHeroIdx);
	/** Relance la carte ; bPick : directement au choix du champion. */
	void Restart(bool bPick);
	void FocusPlayerCamera();
	void ShakeCamera(const FVector& At, float Strength);

	// --- Registre ---
	UPROPERTY() TArray<TObjectPtr<AMobaUnit>> Units;
	UPROPERTY() TArray<TObjectPtr<AMobaHero>> Heroes;
	UPROPERTY() TObjectPtr<AMobaHero> PlayerHero;
	UPROPERTY() TArray<TObjectPtr<AMobaLane>> Lanes;
	UPROPERTY() TArray<TObjectPtr<AMobaBrush>> Brushes;
	UPROPERTY() TArray<TObjectPtr<AMobaCamp>> Camps;
	UPROPERTY() TArray<TObjectPtr<AMobaAltar>> Altars;
	UPROPERTY() TArray<TObjectPtr<AMobaShop>> Shops;
	UPROPERTY() TObjectPtr<AMobaRelic> Relic;
	UPROPERTY() TArray<TObjectPtr<AMobaRelic>> Relics;
	/** Ligne de vue des deux camps, et ombre sur ce que l'equipe du joueur ne voit pas. */
	UPROPERTY() TObjectPtr<UMobaVision> Vision;
	/** Nombre d'autels tenus par une equipe (0 a 2). */
	int32 AltarsOf(EMobaTeam T) const;
	void RegisterUnit(AMobaUnit* U);
	void UnregisterUnit(AMobaUnit* U);

	// --- Requetes ---
	TArray<AMobaUnit*> EnemiesInRadius(EMobaTeam Team, const FVector& At, float R) const;
	AMobaUnit* NearestEnemy(const AMobaUnit* For, float EdgeRange) const;
	/** En ligne : l'unite qui porte ce numero chez le serveur. */
	AMobaUnit* ParNum(uint32 N) const;
	AMobaUnit* NearestEnemyStructure(const AMobaUnit* For, float EdgeRange) const;
	AMobaUnit* UnderEnemyTurret(const AMobaUnit* For, const FVector& At) const;
	bool TurretHasMinionTank(const AMobaUnit* Turret) const;
	int32 AlliedMinionsNear(EMobaTeam Team, const FVector& At, float R) const;
	/** Champion a qui revient l'action d'une unite : lui-meme, ou le maitre d'un compagnon. */
	static AMobaHero* Auteur(AMobaUnit* U);
	/** Eclaire un endroit pour une equipe ; bRevele : meme ce qui se cache dans un buisson. */
	void Regarde(EMobaTeam Team, const FVector& At, float R, float Duree, bool bRevele);
	/** Zones, pieges et murs poses. */
	TArray<TWeakObjectPtr<AMobaZone>> Zones;
	/** Mur adverse sur la route d'un projectile. */
	AMobaZone* MurSur(EMobaTeam Team, const FVector& A, const FVector& B) const;
	const AMobaLane* GetLane(int32 Id) const;
	FVector LaneFrontline(int32 Lane, EMobaTeam Team, const AMobaHero* For) const;
	AMobaMonster* BestCampFor(const AMobaHero* H) const;
	FVector FountainOf(EMobaTeam T) const;
	AMobaUnit* UnitUnderCursor(const FVector& RayO, const FVector& RayD, bool bEnemiesFirst, bool bChampions = false) const;

	// --- Evenements ---
	void NotifyDamage(AMobaUnit* Victim, AMobaUnit* Source, float Amount, const FMobaHit& Hit);
	void NotifyDeath(AMobaUnit* Victim, AMobaUnit* Killer);
	void AddFloatingText(AMobaUnit* On, const FString& Text, const FLinearColor& Color, float Size, bool bOr = false);
	void Announce(const FString& Text, const FLinearColor& Color, bool bSound = true);

	TArray<FMobaFloatText> Floating;
	TArray<FMobaFeed> Announcements;
	TArray<FMobaKillLine> KillFeed;
	FVector SelectCamera = FVector::ZeroVector;

	/** Captures et arret automatiques pour les tests. */
	void HandleAutomation(float Dt);

private:
	void SpawnWave();
	/** Les sbires sortent un par un, dans l'ordre de marche. */
	struct FSortie { float T; EMobaMinionType Type; EMobaTeam Team; int32 Lane, Rang; bool bInverse = false; };
	TArray<FSortie> Sorties;
	void Sort(const FSortie& S);
	void UpdatePoussee();
	void UpdateVision();
	struct FRegard { EMobaTeam Team; FVector At; float R, T; bool bRevele; };
	TArray<FRegard> Regards;
	void UpdateHerbe(float Dt);
	float Herbe[10] = {}; TWeakObjectPtr<AMobaHero> HerbeDe[10];
	void VisionRoyale();
	void VagueDomination();
	void TickDomination(float Dt);
	void UpdateProtection();
	void LaunchMatch();
	void EndMatch(EMobaTeam By, const FVector& At);
	void Preload();
	bool Preloaded() const;
	/** Corps et textures des champions tires, et d'eux seuls. */
	void ChargeEquipes();
	TSharedPtr<struct FStreamableHandle> Corps; TArray<int32> CorpsDe;
	TSharedPtr<struct FStreamableHandle> Preloading; // garde tout en memoire tant que la carte est ouverte
	float MenuT = 0, LoadT = 0; int32 WarmFrames = 0; bool bStudio = false;
	AMobaHero* SpawnHero(int32 Place);
public:
	/** Un autre champion prend une place deja tenue (autel des fils). */
	AMobaHero* Change(int32 K, int32 Idx);
	/** Vitesse du temps pendant les essais (-MobaSpeed, et l'ordre vitesse du banc). */
	float AutoSpeed = 1;
private:
	FVector2D ToileC = FVector2D::ZeroVector; float ToileR = 1000; bool bVisionBranchee = false; FVector Sources[2];
	bool bFirstBlood = false;

	// Tests automatiques (ligne de commande)
	bool bAuto = false; int32 AutoHero = 0; bool bAutoPlay = false; float AutoEnd = 0; float AutoLogT = 0;
	TArray<float> AutoShots; float RealT = 0; int32 ShotIdx = 0, PassePhotos = 0; FString AutoFocus;
};
