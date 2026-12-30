#pragma once
#include "CoreMinimal.h"
#include "Engine/StreamableManager.h"
#include "Subsystems/GameInstanceSubsystem.h"
#include "Tickable.h"
#include "MobaSon.generated.h"

class AMobaGameMode;
class AMobaHero;
class AMobaUnit;
class UAudioComponent;
class USubmixEffectDynamicsProcessorPreset;
class USoundAttenuation;
class USoundBase;

/**
 * Tout ce qui s'entend. Le jeu demande un son general (S_Cast, S_Impact...) ; ici il devient celui de qui le fait : la matiere du champion, son arme,
 * le cri de la bete. Le nom precis part tel quel chez les joueurs, et chacun choisit chez lui la variante, la langue et le volume.
 * Noms : C9_2 sort 2 du champion 9 ; L_ I_ B_ T_ elan, touche, eclat et trait d'une matiere ; F_ arme ; K_ creature ; J_ partie ; U_ interface ;
 * Te_ Il_ Li_ Nu_ modes ; A_ ambiance (jamais jouee) ; M_ musique ; V9_mort voix du champion 9 ; N_ annonceur. Liste : Scripts/sons_liste.py, plan : docs/SONS.md.
 */
namespace MobaSon
{
	/** Donne son vrai nom au son demande, d'apres qui le fait (bAuteur). Faux : il n'y a rien a entendre. */
	bool Precise(const UObject* Ctx, FString& Nom, float& Volume, bool bAuteur = true);
	/** Nom du bruit propre d'un sort. A demander avant de le lancer : un vol d'ultime ou un changement de forme change le sort de la touche. */
	FString NomSort(const AMobaHero* H, int32 S);
	/** Le bruit propre d'un sort, et le cri de l'ultime. */
	void Sort(AMobaHero* H, int32 S, const FString& Nom);
	/** Une creature : a frappe, c crie, m meurt. */
	void Bete(const AMobaUnit* U, TCHAR Quoi, float Volume);
	/** Une phrase dite la ou est le champion : tout le monde autour l'entend. */
	void Cri(const AMobaHero* H, const TCHAR* Moment, float Volume);
	/** Jusqu'ou il s'entend, au-dela du bord de l'ecran. */
	float Portee(const FString& Nom);
	/** Place dans la liste des sons : c'est ce qui voyage en ligne. 0xFFFF : inconnu, on envoie le nom. */
	uint16 Numero(const FString& Nom); FString ParNumero(uint16 N);
	/** Seulement chez la personne qui joue ici : rien ne voyage. */
	void Ici(const UObject* Ctx, const TCHAR* Nom, const FVector& P, float Volume);
	/** Reglage de volume de sa famille. */
	float Volume(const FString& Nom);

	/** Pour la personne qui joue ici seulement. */
	void Parle(const UObject* Ctx, int32 Hero, const TCHAR* Moment, float Dans = 0);
	void Dit(const UObject* Ctx, const TCHAR* Cle, float Dans = 0);
	void Ordre(const AMobaHero* H, bool bAttaque);
	/** Une phrase s'affiche en grand : la voix de l'annonceur et le bruit qui vont avec. */
	void Annonce(AMobaGameMode* G, const FString& Texte, bool bSon);
}

/** Tant que part un sort, les bruits generaux de son champion se taisent : on n'entend que le sien. */
struct FMobaSonSort
{
	static const AMobaHero* Qui; const AMobaHero* Avant;
	explicit FMobaSonSort(const AMobaHero* H) : Avant(Qui) { Qui = H; }
	~FMobaSonSort() { Qui = Avant; }
};

/** Une musique en cours. */
USTRUCT()
struct FMobaPiste
{
	GENERATED_BODY()
	UPROPERTY() TObjectPtr<UAudioComponent> C;
	FName Nom; float V = 0, But = 0, Fondu = 2.5f, Duree = 0; double Depart = 0;
};

/** L'oreille de la personne qui joue ici. N'existe pas chez le serveur. */
UCLASS()
class MOBAARENA_API UMobaSon : public UGameInstanceSubsystem, public FTickableGameObject
{
	GENERATED_BODY()
public:
	static UMobaSon* Get(const UObject* Ctx);
	virtual bool ShouldCreateSubsystem(UObject* Outer) const override;
	virtual void Deinitialize() override;
	virtual void Tick(float Dt) override;
	virtual bool IsTickableWhenPaused() const override { return true; }
	virtual ETickableTickType GetTickableTickType() const override { return IsTemplate() ? ETickableTickType::Never : ETickableTickType::Always; }
	virtual TStatId GetStatId() const override { RETURN_QUICK_DECLARE_CYCLE_STAT(UMobaSon, STATGROUP_Tickables); }
	virtual UWorld* GetTickableGameObjectWorld() const override { return GetWorld(); }

	/** Ou : place dans le monde, pour la gauche et la droite ; nul : au milieu. */
	void Joue(const FString& Nom, float Volume, float Hauteur, const FVector* Ou);
	void Parle(int32 Hero, const TCHAR* Moment, float Dans);
	void Dit(const TCHAR* Cle, float Dans);
	void Ordre(const AMobaHero* H, bool bAttaque);

private:
	FName Fichier(const FString& Nom) const;
	USoundBase* Prend(FName Cle);
	void Demande(FName Cle, bool bVite = false);
	float Lance(USoundBase* S, float V, float H, const FVector* Ou);
	void Prepare(const AMobaGameMode* G);
	void Phrases(double T);
	void Fond(AMobaGameMode* G, float Dt, double T);
	void Rappels(AMobaGameMode* G, float Dt);
	void Autour(AMobaGameMode* G, float Dt);
	void Mene(float Dt, double T);
	bool Ouvre(const FString& Nom, float V);
	void Ferme(float Fondu);

	UPROPERTY() TMap<FName, TObjectPtr<USoundBase>> Sons;
	UPROPERTY() TArray<FMobaPiste> Pistes;
	UPROPERTY() TMap<TObjectPtr<AMobaHero>, TObjectPtr<UAudioComponent>> Boucles;
	UPROPERTY() TObjectPtr<USoundAttenuation> Cote;
	/** Sur la sortie : un peu plus fort, et jamais de saturation quand trente sons partent ensemble. */
	UPROPERTY() TObjectPtr<USubmixEffectDynamicsProcessorPreset> Limite; void Borne();
	TSet<FName> EnRoute, Absents; TArray<FName> File; FStreamableManager Flux;

	/** Meme son deux fois de suite, ou trop de fois ensemble : il se tait. */
	struct FPasse { double Avant = -10, Fin[4] = {}; int32 Der = 0; }; TMap<FName, FPasse> Passes;
	/** Demande avant d'etre charge : part s'il arrive a temps. */
	struct FRetard { FName Cle; float V, H; bool bOu; FVector Ou; double Fin; }; TArray<FRetard> Retards;
	/** Phrases qui attendent leur tour ; bAnnonce : l'annonceur, sinon mon champion. */
	struct FPhrase { FName Cle; double Des, Fin; bool bAnnonce; }; TArray<FPhrase> Suite; double AnnonceFin = 0, VoixFin = 0, OrdreT = 0;

	/** -MobaSonEssai=fichier.wav : enregistre tout ce que le jeu joue et note chaque son dans le journal (Scripts/test_game.ps1 -Son). */
	FString Essai; void Enregistre(bool bFin);

	TWeakObjectPtr<UWorld> Monde; FString MuVue; double MuDes = 0, MaitreT = 0, FinT = 0; TMap<FName, float> Reprise;
	bool bPret = false, bDebut = false, bJouait = false, bSacVu = false; int32 OuvertVu = 0; float BrulT = 0, PasT = 0, BeteT = 4; int32 EcranVu = -1; uint8 PhaseVue = 255;
};
