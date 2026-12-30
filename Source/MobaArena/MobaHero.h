#pragma once
#include "CoreMinimal.h"
#include "MobaRunes.h"
#include "MobaUnit.h"
#include "MobaHero.generated.h"

enum class EMobaRole : uint8 { Top, Bottom, Jungle, Milieu, Soutien };
class AMobaPet;
class AMobaZone;
class AMobaBalise;
enum class EPet : uint8;
struct FMobaAbility;

UCLASS()
class MOBAARENA_API AMobaHero : public AMobaUnit
{
	GENERATED_BODY()
public:
	AMobaHero(const FObjectInitializer& O = FObjectInitializer::Get());
	virtual void Tick(float Dt) override;
	virtual float HeadHeight() const override { return Forme && HeroIdx == 13 ? 170.f : (Forme && HeroIdx == 69 ? 250.f : 215.f * Scale) + (bMonte ? 78.f : 0.f); /* 78 : AMobaSurvie::HautSelle */ }
	virtual void Die(AMobaUnit* Killer) override;
	virtual float TakeHit(AMobaUnit* Source, const FMobaHit& Hit) override;
	virtual int32 GoldValue() const override;
	virtual int32 XPValue() const override { return 90 + Level * 45; }
	virtual int32 StyleTir() const override { return Style(); }
	/** Famille d'effets : celle du champion, ou de celui dont un champion de mod prend le corps. */
	int32 Style() const { return Def().Corps(HeroIdx) + 1; }
	virtual void Donne(int32 Id, const FMobaStats& S, float Duree) override { Super::Donne(Id, S, Duree); bStats = true; }

	/** A appeler juste apres le spawn. bInDisplay : figurant de l'ecran de selection. */
	void Setup(int32 InHeroIdx, EMobaTeam InTeam, const FVector& InHome, bool bInDisplay = false);
	const FMobaHeroDef& Def() const { return Moba::Heroes()[HeroIdx]; }
	/** Sort d'une case, dans la forme du moment. */
	const FMobaAbility& Sort(int32 S) const { if (S == 3 && Vole >= 0 && PhaseT[3] > 0) { return Moba::Heroes()[Vole].Abilities[3]; } const TArray<FMobaAbility>& L = Def().Abilities; return L[Forme && S < 3 && L.Num() > 4 + S ? 4 + S : S]; }
	int32 ImageSort(int32 S) const { return Forme && S < 3 ? 4 + S : S; }

	// --- Progression ---
	int32 HeroIdx = 0;
	float XP = 0;
	int32 SkillPoints = 1;
	int32 Rank[4] = { 0, 0, 0, 0 };
	float Cooldown[4] = { 0, 0, 0, 0 };
	float Gold = 500;
	int32 Kills = 0, Deaths = 0, Assists = 0, CS = 0, Streak = 0;
	/** Depuis le debut de la partie : or recu, degats aux champions, vie rendue. */
	float OrGagne = 500, DegatsFaits = 0, SoinsFaits = 0;
	float RespawnT = 0;
	float RecallT = 0;
	FVector Home;
	bool bPlayer = false, bBot = true, bDisplay = false;
	/** Monde partage : personne ne tient cette place, le champion n'est pas la. */
	bool bAbsent = false; void Absente();
	/** Cercle fin sous le champion, tant que le joueur recentre la vue. */
	bool bCercle = false;
	/** Apres « s'arreter », pas de riposte jusqu'au prochain ordre. */
	bool bAuRepos = false;
	/** En ligne : reglages et nom de la personne qui tient ce champion. */
	bool bRiposte = true; FString Personne;
	virtual void PlieFiche(FMobaPli& A) override; void PlieMoi(FMobaPli& A, int32 Quoi); void PliePas(FMobaPli& A);
	/** Dernier ordre recu (chez le joueur, donne), et temps joue depuis. Chez le joueur, Prevu fait obeir son champion sans attendre la reponse (voir MobaPrevu.h). */
	uint16 OrdreN = 0; double OrdreAge = 0; TSharedPtr<struct FMobaPrevu> Prevu; virtual void TickPantin(float Dt) override; void Sauts(const TCHAR* Quoi, float Dt);
	virtual void JoueGeste() override; virtual void TombeMiroir() override; virtual void ReleveMiroir() override;
	EMobaRole BotRole = EMobaRole::Top;
	/** Domination : tour visee par le bot, et tours prises. */
	TWeakObjectPtr<class AMobaPoint> ButPoint; float ButT = 0, RepliT = 0; int32 NbPrises = 0;
	/** Heure du dernier coup recu. */
	float CoupRecu() const { return DernierRecu; }
	bool BotConquete(AMobaHero* Foe, float FoeD, float HPf);
	float LastKillTime = -100; int32 MultiKill = 0;
	TMap<TWeakObjectPtr<AMobaHero>, float> RecentAttackers;

	static float XPForLevel(int32 L) { return 180.f + 95.f * (L - 1); }
	void GainXP(float Amount);
	/** Sur : l'unite tuee, au-dessus de laquelle l'or s'affiche ; sinon au-dessus du champion. */
	void GainGold(float Amount, bool bShow = false, AMobaUnit* Sur = nullptr);
	/** Vie qu'enleverait la prochaine attaque de base, sans rien declencher. */
	float CoupPrevu(const AMobaUnit* T) const;
	bool Acheverait(const AMobaUnit* T) const { return T && !T->bDead && CoupPrevu(T) >= T->HP + T->Shield; }
	bool CanRankUp(int32 Slot) const;
	bool RankUp(int32 Slot);
	/** Statistiques nues du niveau, bonus, et total dans Stats. */
	FMobaStats Nu, Bonus;
	void RecomputeStats();
	bool InFountain() const; /** La boutique lui est ouverte ici. */ bool AuComptoir() const;

	// --- Objets portes (MobaObjets.cpp) ---
	TArray<int32> Items;
	/** Par numero d'objet : recharge de l'actif et nombre (pile, gorgees, balises en reserve). */
	struct FEtat { float CD = 0; int32 N = 0; };
	TMap<int32, FEtat> Etat;
	/** Case a part : balises gratuites. */
	int32 Balise = 47, BaliseN = 1; float BaliseCD = 0;
	float LentilleT = 0;
	float PotionT = 0, PotionPV = 0, PotionMana = 0; int32 PotionId = 0;
	const float* Ef(EEff E) const { return EffP[(int32)E]; }
	float EffCD[(int32)EEff::Nb] = {}, EffN[(int32)EEff::Nb] = {}, EffT[(int32)EEff::Nb] = {};
	/** Case 0 a 5, ou 6 pour la balise. */
	int32 ObjetEn(int32 Slot) const { return Slot == 6 ? Balise : (Items.IsValidIndex(Slot) ? Items[Slot] : -1); }
	int32 NombreEn(int32 Slot) const;
	/** Recharge restante, et sa duree entiere. */
	float RechargeObjet(int32 Slot, float* Totale = nullptr) const;
	bool PeutObjet(int32 Slot, FString* Why = nullptr) const;
	bool UtiliseObjet(int32 Slot, const FVector& Where, AMobaUnit* Vise, FString* Why = nullptr);
	/** Case d'un objet qui a cet effet et qui est pret, ou -1. */
	int32 CaseEffet(EEff E) const;
	/** Boit la premiere potion disponible. */
	bool BoitPotion();
	bool Recoit(int32 Objet);
	int32 Potions() const;
	float JungleN = 0;                    // monstres chasses avec le compagnon
	int32 QueteN() const { return (int32)EffN[(int32)EEff::Quete]; }

	// --- Boutique ---
	/** Prix restant une fois comptes les composants deja portes ; Prises : leurs cases. */
	float Prix(int32 ItemIdx, TArray<int32>* Prises = nullptr) const;
	/** Pourquoi cet achat est impossible ; vide s'il est possible. bIci faux : sans tenir compte de l'endroit. Plein : vrai si seule la place manque. */
	FString Refus(int32 ItemIdx, bool bIci = true, bool* Plein = nullptr) const;
	/** Objet deja porte qui interdit celui-ci (bottes, doublon, groupe) ; Prises : cases que l'achat consomme. */
	FString Conflit(int32 ItemIdx, const TArray<int32>& Prises) const;
	/** L'objet lui-meme s'il est abordable, sinon son composant manquant le plus cher possible ; -1 : rien. */
	int32 Piece(int32 ItemIdx) const;
	bool Buy(int32 ItemIdx);
	bool Sell(int32 Slot);
	float Revente(int32 Slot) const;
	/** Annule le dernier achat ou la derniere vente tant que le champion n'a pas quitte la fontaine. */
	bool UndoBuy();
	bool CanUndoBuy() const { return Achats.Num() > 0 && (InFountain() || bDead); }
	struct FAchat { TArray<int32> Items; TMap<int32, FEtat> Etat; int32 Balise = 47; float Rendu = 0; };
	TArray<FAchat> Achats;

	// --- Runes et sorts d'invocateur (MobaRunes.cpp) ---
	FMobaPage Page; int32 Invo[2] = { 0, 1 }, InvoBase[2] = { 0, 1 }; float InvoCD[2] = { 15, 15 }, InvoGarde[2] = { 0, 0 };
	void Equipe(const FMobaPage& P, int32 I0, int32 I1);
	bool A(int32 Voie, int32 K) const { return Runes[Moba::Ix(Voie, K)]; }
	bool CanInvo(int32 Slot, FString* Why = nullptr) const;
	bool CastInvo(int32 Slot, const FVector& Where, AMobaUnit* Vise, FString* Why = nullptr);
	/** Grimoire ouvert : change un sort pour un seul usage. */
	bool EchangeInvo(int32 Slot, int32 Id, FString* Why = nullptr);
	bool Brume(int32 Slot) const;
	int32 DegatsFoudre() const;
	/** Case d'un sort d'invocateur pret, ou -1. */
	int32 SlotInvo(int32 Id) const;
	float DelaiInvo(int32 Slot) const;
	float PassageT = 0; TWeakObjectPtr<AMobaUnit> PassageVers;
	int32 Foudres = 1; float FoudreT = 90, NeigeT = 0, CeleriteT = 0, BrumeT = 0; TWeakObjectPtr<AMobaUnit> NeigeCible;
	float DureeRappel() const { return Ef(EEff::Marcheur) ? 6.f : 8.f; }
	void Elimination(AMobaHero* Victime, bool bTue);
	void Acheve(AMobaUnit* Victime);
	/** Soin rendu peu a peu (potions du mode survie). */
	void SoinLent(float Total, float Duree) { SoinLV = Total / FMath::Max(0.1f, Duree); SoinLT = Duree; } float SoinLV = 0, SoinLT = 0;
	void MortProche(AMobaUnit* Victime);
	float FacteurSoin(const AMobaUnit* Cible) const;
	bool Magique() const;
	float RN[Moba::NbRunes] = {}, RCd[Moba::NbRunes] = {};       // compteurs et recharges des runes
	int32 Chroma = 0; void TeinteChroma();
	/** Degats d'un effet, sans en declencher d'autres. */
	void FrappePlus(AMobaUnit* T, float D, bool bMagie, bool bVrai = false);
	/** Soigne ou protege un allie, avec tous les effets qui en dependent. */
	void Soigne(AMobaUnit* T, float PV);
	void Protege(AMobaUnit* T, float PV, float Duree, bool bMagie = false);

	// --- Sorts ---
	bool CanCast(int32 Slot, FString* Why = nullptr) const;
	bool CastSpell(int32 Slot, const FVector& Where, AMobaUnit* Vise = nullptr, FString* Why = nullptr);
	void StartRecall();
	void CancelRecall() { RecallT = 0; }
	float AbilityCD(int32 Slot) const;
	float AbilityDamage(int32 Slot) const;
	float HateUltime() const;
	/** Deuxieme temps d'un sort (relance) : quel temps, et combien de secondes il reste. */
	int32 Phase[4] = { 0, 0, 0, 0 }; float PhaseT[4] = { 0, 0, 0, 0 };
	/** Sorts gardes en reserve. */
	int32 Reserve[4] = { 0, 0, 0, 0 }; float ReserveT[4] = { 0, 0, 0, 0 };
	bool Allume[4] = { false, false, false, false };
	/** 0 : elfe ou humain, 1 : l'autre peau (Ysra). */
	int32 Forme = 0; void ChangeForme(int32 F);
	/** Point vise par la souris du joueur ; pour l'ordinateur, sa cible. */
	FVector Curseur = FVector::ZeroVector;
	/** En ligne, chez le serveur : le point de la carte que regarde sa camera. */
	FVector Regarde = FVector::ZeroVector;
	/** Champion dont Ombeline porte le sort ultime ; -1 : le sien. */
	int32 Vole = -1;
	/** Tant que RenaitT court, tomber fait renaitre avec RenaitPV. Sous PlancherPV, plus rien ne blesse tant que PlancherT court. TraverseT : passe a travers les unites. */
	float RenaitT = 0, RenaitPV = 0, PlancherT = 0, PlancherPV = 0, TraverseT = 0;
	/** Compteurs et durees de la capacite passive et des sorts du champion. */
	float PN[8] = {}, PT[8] = {}; float HautVu = 0; TWeakObjectPtr<AMobaUnit> PU[4]; FVector Lieux[2] = {}; TWeakObjectPtr<AMobaZone> PZ[2];
	/** Sort tenu : bouger ou agir l'interrompt. */
	float CanalT = 0;
	/** Nombre a montrer a cote du portrait ; -1 : rien. */
	int32 CompteurPassif() const;
	TArray<TWeakObjectPtr<AMobaPet>> Compagnons; TArray<TWeakObjectPtr<AMobaZone>> Posees; TArray<TWeakObjectPtr<AMobaBalise>> Balises;
	AMobaPet* Premier(EPet T) const; int32 Combien(EPet T) const;
	/** Un passage ouvert par un allie (lanterne de Brannoc) : cliquer dessus. */
	bool PrendLanterne(const FVector& Where);

	void Respawn();
	virtual float Portee(const AMobaUnit* T) const override;
	void DemandeStats() { bStats = true; }
	float EstompeT = 0;                   // invisible aux yeux de tous le temps d'un sort

protected:
	virtual void Durees(TArray<float*, TInlineAllocator<32>>& L) override;
	virtual void TickOrders(float Dt) override;
	virtual void OnAttackLaunched(AMobaUnit* Target) override;
	virtual float BonusMS() const override;
	virtual float BonusAS() const override;
	virtual float Facteur(const AMobaUnit* T, const FMobaHit& H) const override;
	virtual float Reduit(float Dmg, const AMobaUnit* Source, const FMobaHit& H) override;
	virtual void ApresCoup(AMobaUnit* T, float Total, const FMobaHit& H) override;
	virtual void ApresRecu(AMobaUnit* Source, float Total, const FMobaHit& H) override;
	virtual float AttackDamageVs(const AMobaUnit* Target) const override;
	virtual void PrepareCoup(AMobaUnit* T, FMobaHit& H) override;
	virtual bool Pare(AMobaUnit* Source, const FMobaHit& H) override;
	virtual bool Sauve(AMobaUnit* Killer) override;
	virtual void Interrompu() override;
	virtual void SortPorte(AMobaUnit* T, int32 S) override;
	virtual void BienfaitsChanges() override { bStats = true; }
	virtual bool bUsesProjectile() const override;
	virtual FName ProjectileMesh() const override;
	virtual FLinearColor ProjectileColor() const override { return Def().Accent; }
	virtual float ProjectileSpeed() const override { return 1900.f; }

private:
	void AttachGear(); void Recharges(float Dt);
	void Execute(int32 Slot, const FVector& Where, AMobaUnit* Vise);
	/** Execute le sort, puis ce qu'il declenche (objets, capacite passive, mods), sauf s'il a ete rembourse. */
	void LanceSort(int32 Slot, const FVector& Where, AMobaUnit* Vise); bool bRendu = false; float Paye = 0;
	/** Odile, Corvan et Sabran : leur capacite passive renforce ou raccourcit le sort en cours, elle passe donc avant lui. */
	bool PassifAvant() const { return HeroIdx == 6 || HeroIdx == 15 || HeroIdx == 67; }
	/** Sorts hors du commun (MobaSorts.cpp) ; vrai : le sort est entierement traite. */
	bool SortSpecial(int32 Slot, const FVector& Where, AMobaUnit* Vise, FMobaHit& H, const FMobaAbility& Ab);
	/** Relance d'un sort dont le deuxieme temps est ouvert. */
	bool Relance(int32 Slot, const FVector& Where, AMobaUnit* Vise);
	AMobaUnit* CibleSort(int32 Slot, const FVector& Where, AMobaUnit* Vise) const;
	void Ouvre(int32 Slot, int32 P, float T) { Phase[Slot] = P; PhaseT[Slot] = T; }
	void BotThink();
	void BotShop();
	/** Prochain achat possible du plan, ou -1 ; Vend : case a vendre d'abord pour faire la place, ou -1. */
	int32 AchatBot(int32& Vend) const;
	bool PlanFini() const;
	void BotInvo(AMobaHero* Foe, float FoeD);
	void BotObjets(AMobaHero* Foe, float FoeD);
	bool BotFight(AMobaHero* Foe);
	bool BotSpecial(int32 Slot, AMobaHero* Foe, float D, bool& bFait);
	FVector BotLanePoint(bool& bOutSafe) const;

	// Capacites passives (MobaSorts.cpp)
	float PassifMS() const; float PassifAS() const; void PassifStats(FMobaStats& S) const;
	float PassifFacteur(const AMobaUnit* T, const FMobaHit& H) const; float PassifReduit(float Dmg, const AMobaUnit* Src, const FMobaHit& H);
	void PassifPrepare(AMobaUnit* T, FMobaHit& H); void PassifCoup(AMobaUnit* T, float Total, const FMobaHit& H); void PassifRecu(AMobaUnit* Src, float Total, const FMobaHit& H);
	void PassifAttaque(AMobaUnit* T); void PassifSort(int32 S); void PassifElimination(AMobaHero* V, bool bTue); void PassifAcheve(AMobaUnit* V); void PassifMortProche(AMobaUnit* V);
	void TickPassif(float Dt); void PassifMort(); void PassifFin(FMobaStats& S) const; void BotVoie(AMobaUnit* Any);
	// Outils des sorts hors du commun
	class AMobaProjectile* Trait(const FVector& De, const FVector& Dir, const FMobaHit& H, const FMobaAbility& Ab, FName Mod = NAME_None);
	class AMobaProjectile* Fleche(const FVector& De, AMobaUnit* T, const FMobaHit& H, float Vitesse, FName Mod = NAME_None, float Taille = 1.2f);
	TArray<AMobaUnit*> Bande(const FVector& De, const FVector& Dir, float Long, float Demi) const;
	TArray<AMobaUnit*> Eventail(const FVector& Dir, float Long, float Angle) const;
	AMobaUnit* Proche(const FVector& P, float R, bool bHeros, const TArray<AMobaUnit*>* Sauf = nullptr) const;
	void Rebond(AMobaUnit* De, const FMobaHit& H, int32 N, float Portee, FName Mod, TSharedPtr<TSet<uint32>> Vus);
	void Fonce(const FVector& Where, float Dist, float Vitesse, const FMobaAbility& Ab, TFunction<void(AMobaHero*)> Fin);
	void PlusTard(float T, TFunction<void(AMobaHero*)> Fn);
	void Rembourse(int32 S, const TCHAR* Pourquoi);
	void Enleve(int32 Code); int32 Compte(int32 Code) const;
	AMobaZone* Etoile(const FVector& P, float Duree, float Delai); void Maree(AMobaUnit* T); void Saigne(AMobaUnit* T); void Tombe(const FVector& P); void Dague(const FVector& P, float Delai); void Peste(AMobaUnit* T);
	AMobaPet* Faucon(); void VerdictNord(AMobaUnit* T, const FMobaHit& H, const FMobaAbility& Ab); void Lucioles(const FVector& P, const FMobaHit& H, const FMobaAbility& Ab, int32 N, float R);

	// Champions 30 a 89 (MobaSorts60.cpp : outils et capacites passives ; MobaSorts60b.cpp : sorts et ordinateur)
	FVector Curs() const; bool Devant(const AMobaUnit* Src) const; AMobaPet* Pantin(); AMobaUnit* Hote83();
	void Eclate(const FVector& P, float R, const FMobaHit& H, const FLinearColor& C, bool bFort);
	void Bondit(AMobaUnit* U, const FMobaHit& H, const FMobaAbility& Ab, float Rayon = 0, TFunction<void(AMobaHero*, AMobaUnit*)> Fin = nullptr);
	void Lance(const FVector& De, const FVector& Vers, float Duree, float Sommet, const TCHAR* Mod, float Echelle, TFunction<void(AMobaHero*, const FVector&)> Fin);
	void Lien(AMobaUnit* U, float Duree, float Max, TFunction<void(AMobaHero*, AMobaUnit*)> Fin);
	void Chaine(AMobaUnit* T, const FMobaHit& H, int32 Nb, float Porte);
	AMobaZone* Champ(const FVector& P, float R, float Duree, float Periode, TFunction<void(AMobaHero*, AMobaUnit*)> E, const TCHAR* Mod = nullptr, int32 Code = 0, bool bTrait = false);
	AMobaZone* Rempart(const FVector& P, const FVector& Axe, float Demi, float Duree, const TCHAR* Mod, bool bTirs);
	void Percute(const FVector& Where, const FMobaAbility& Ab, float R, bool bHeros, TFunction<void(AMobaHero*, AMobaUnit*)> Fin);
	void Lame45(const FVector& P); void Venin57(AMobaUnit* T, float Nb); void Point64(AMobaUnit* U, int32 Cotes, float Duree); void Faena64(const FVector& P); void Arme66(); void Coupe68(int32 K, const FVector& Dir); void Lourd76(AMobaUnit* T); void Graine86(const FVector& P); void Eclot86(const FVector& P, float R, EPet Sorte);
	void Petard37(const FVector& De, const FVector& Dir, float L, int32 Reste, const FMobaHit& H); void Ressac88(const FVector& De, bool bAllie, int32 Reste, TSharedPtr<TSet<uint32>> Vus); void Releve(float PV);
	float MS60() const; float AS60() const; void Stats60(FMobaStats& S) const; void Fin60(FMobaStats& S) const; float Facteur60(const AMobaUnit* T, const FMobaHit& H) const; float Portee60(float R, const AMobaUnit* T) const; FName Tir60() const; int32 Compteur60() const;
	float Garde60(float Dmg, AMobaUnit* Src, const FMobaHit& H); float Reduit60(float Dmg, AMobaUnit* Src, const FMobaHit& H); bool Pare60(const FMobaHit& H);
	void Prepare60(AMobaUnit* T, FMobaHit& H); void Allies60(AMobaUnit* T, const FMobaHit& H); void Coup60(AMobaUnit* T, float Total, const FMobaHit& H); void Recu60(AMobaUnit* Src, float Total, const FMobaHit& H); void Attaque60(AMobaUnit* T); void Apres60(int32 S);
	void Elimination60(AMobaHero* V, bool bTue); void Acheve60(AMobaUnit* V); void MortProche60(AMobaUnit* V); void Mort60(); void Tick60(float Dt, const bool* Echu, bool bPas);
	bool Sort60(int32 Slot, const FVector& Where, AMobaUnit* Vise, FMobaHit& H, const FMobaAbility& Ab); bool Relance60(int32 Slot, const FVector& Where, AMobaUnit* Vise); bool Bot60(int32 S, AMobaHero* Foe, float D, bool& bFait); void Voie60(AMobaUnit* Any);

	// Objets (MobaObjets.cpp)
	const float* EffP[(int32)EEff::Nb] = {};
	void CompteEffets(); void ObjetsStats(FMobaStats& S) const; float ObjetsMS() const; float ObjetsFacteur(const AMobaUnit* T, const FMobaHit& H) const; float ObjetsReduit(float Dmg, const AMobaUnit* Src, const FMobaHit& H);
	void ObjetsCoup(AMobaUnit* T, float Total, const FMobaHit& H); void EffetsAttaque(AMobaUnit* T, float K, const FMobaHit& H); void ObjetsRecu(AMobaUnit* Src, float Total, const FMobaHit& H); void ObjetsSort(int32 S);
	void ObjetsElimination(AMobaHero* V, bool bTue); void ObjetsAcheve(AMobaUnit* V); void TickObjets(float Dt); void ObjetsImmobilise(AMobaUnit* T, bool bFige);
	bool EffetPret(EEff E, float CD) { if (!Ef(E) || EffCD[(int32)E] > 0) { return false; } EffCD[(int32)E] = CD * 100 / (100 + (A(4, 9) ? 10.f : 0.f)); return true; }
	bool Consomme(int32 Slot);
	float SursisReste = 0, ReveT = 0, ReveC = 0, ReveD = 0, EncensD = 0, EncensT = 0, ObjT = 0, RegainT = 0, RegainPS = 0, CombatObjT = 0; int32 Transmis = 0; bool bRond = false;

	bool Runes[Moba::NbRunes] = {}; bool bRunes = false, bStats = false;
	float Par(float A0, float B0) const { return FMath::Lerp(A0, B0, (Level - 1) / 17.f); }
	int32 RunePrete(int32 V, int32 K, float CD);
	void FrappeRune(AMobaUnit* T, float D, bool bVrai = false);
	void StatsRunes(FMobaStats& S) const;
	float RunesFacteur(const AMobaUnit* T, const FMobaHit& H) const; float RunesReduit(float Dmg, const AMobaUnit* Src, const FMobaHit& H);
	void RunesCoup(AMobaUnit* T, float Total, const FMobaHit& H); void RunesRecu(AMobaUnit* Src, float Total, const FMobaHit& H);
	void TickRunes(float Dt);
	bool DansLaJungle() const;
	bool SautEclair(const FVector& Where, float Portee);
	TWeakObjectPtr<AMobaUnit> Serie, Expose; int32 SerieN = 0, Eliminations = 0; float SerieT = -10, ExposeT = 0;
	float Legende = 0, Souffle = 0, BretteurT = 0, FrenesieT = 0, ContreT = 0, LamesT = 0, FrappeT = 0, ElanRuneT = 0, TonicT = 0, RepriseT = 0, Reprise = 0, CombatT0 = 0, DernierRecu = -100, OsT = 0, RuneT = 0, TraceT = 0;
	bool bFantomeInvo = false; TArray<FVector> Trace; FVector BrumeVers = FVector::ZeroVector; TSet<int32> Uniques, Appris;

	float Scale = 1.1f;
	float BotT = 0, BotDur = 0, BotBaliseT = 20;
	bool bRetreating = false;
	float CastLockT = 0;
	bool Prevoit(float Dt); void Obeit(float Dt); void Approche(AMobaUnit* T, float Dt); void Accorde(const struct FMobaPasDit& D); void Compare(const struct FMobaPasDit& D); void Annonce(int32 S, const FVector& Where, AMobaUnit* Vise);
	void Assiette(); void Apparence(float Dt); void CorpsForme(); void MesurePas(); float PasT = 0;
	float AuraT = 0, ElanT = 0; int32 ElanStyle = 0; FLinearColor ElanC = FLinearColor::White;
	int32 PendingSlot = -1; FVector PendingWhere; TWeakObjectPtr<AMobaUnit> PendingVise;
	/** Sort demande de trop loin : le champion s'approche, puis lance. */
	int32 ApprocheS = -1; TWeakObjectPtr<AMobaUnit> ApprocheU; FVector ApprocheLoc = FVector::ZeroVector;
	bool bGhost = false; float Opaque = 1, CercleA = 0;
	UPROPERTY() TObjectPtr<UMaterialInstanceDynamic> CercleMat;
	FVector Wind = FVector::ZeroVector;

	UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Gear;
	UPROPERTY() TArray<TObjectPtr<UMaterialInstanceDynamic>> BodyMats;
	UPROPERTY() TObjectPtr<UAnimSequence> DeathAnim;
	UPROPERTY() TObjectPtr<UAnimSequence> CastAnim;
	UPROPERTY() TObjectPtr<UStaticMeshComponent> TeamRing;
	friend class AMobaPet;
	friend class AMobaSurvie; friend class AMobaEpreuve; friend class AMobaArene; friend class AMobaNuee;
};
