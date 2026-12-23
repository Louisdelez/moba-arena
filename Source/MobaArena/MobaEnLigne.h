#pragma once
#include "CoreMinimal.h"
#include "HAL/PlatformProcess.h"
#include "Subsystems/GameInstanceSubsystem.h"
#include "Tickable.h"
#include "MobaMiroir.h"
#include "MobaMods.h"
#include "MobaReseau.h"
#include "MobaRunes.h"
#include "MobaEnLigne.generated.h"

class AMobaGameMode;
class AMobaHero;

/** Etapes d'une partie partagee, les memes chez tout le monde. */
enum class EMobaEtape : uint8 { Salon, Choix, Chargement, Partie, Bilan };

/** Le salon tel que chacun le voit. En phase de choix, ce que prend l'autre equipe n'est pas envoye. */
struct FMobaSalon
{
	struct FSiege
	{
		int32 Num = -1; FString Nom; int32 Icone = 0, Hero = -1, Chroma = 0, Sorts[2] = { 0, 1 }, Charge = 0, Ping = 0; bool bVerrou = false, bHote = false, bLa = true;
		void Plie(FMobaPli& A);
	};
	FString Nom; int32 Carte = 0, Taille = 3, Difficulte = 1; EMobaEtape Etape = EMobaEtape::Salon; bool bHasard = false, bAuto = false; float Reste = 0;
	/** Une entree par place ; celles que personne ne tient reviennent a l'ordinateur. */
	TArray<FSiege> S;
	/** Ceux qui attendent la prochaine partie. */
	TArray<FSiege> Debout;
	int32 MaPlace = -1, MonNum = -1, Relances = 0; TArray<int32> Banc;
	void Plie(FMobaPli& A);
	int32 Places() const;
	/** Camp d'une place : 0 bleu, 1 rouge ; battle royale : chacun le sien. */
	int32 Camp(int32 K) const;
	bool Allies(int32 A, int32 B) const { return A == B || (A >= 0 && B >= 0 && Camp(A) == Camp(B)); }
};

/** Tout ce qu'il faut pour lancer la meme partie partout. */
struct FMobaDepart
{
	struct FQui { int32 Hero = 0, Poste = 0, Num = -1, Chroma = 0, Sorts[2] = { 0, 1 }; FString Nom; FMobaPage Page; };
	int32 Carte = 0, Taille = 3, Difficulte = 1, MaPlace = 0; TArray<FQui> P;
	/** Mode survie : le monde ou l'on entre, et l'endroit ou l'on s'etait arrete. */
	int64 Graine = 0; FString Monde; bool bGarde = false, bIci = false; FVector Ici = FVector::ZeroVector;
	void Plie(FMobaPli& A);
};

struct FMobaPhrase { FString Qui, Texte; bool bEquipe = false, bSysteme = false; float Age = 0; };

/** Qui l'on est, d'une partie a l'autre et d'un serveur a l'autre. */
namespace Moba { uint64 MonIdentite(); }

/**
 * Jeu en ligne. Un seul chemin : quelqu'un qui heberge lance un serveur sans image a cote de son jeu, et le rejoint comme les autres.
 * Cote serveur : salon, choix, chargement, partie, bilan, puis de nouveau le salon. Cote joueur : la meme suite, vue par une seule personne.
 */
UCLASS()
class MOBAARENA_API UMobaEnLigne : public UGameInstanceSubsystem, public FTickableGameObject
{
	GENERATED_BODY()
public:
	static UMobaEnLigne* Get(const UObject* Ctx);
	virtual void Initialize(FSubsystemCollectionBase& C) override;
	virtual void Deinitialize() override;
	virtual void Tick(float Dt) override;
	virtual TStatId GetStatId() const override { RETURN_QUICK_DECLARE_CYCLE_STAT(UMobaEnLigne, STATGROUP_Tickables); }
	virtual bool IsTickable() const override { return !IsTemplate() && bPret; }
	virtual bool IsTickableWhenPaused() const override { return true; }
	/** Le niveau vient de s'ouvrir : la partie recoit ses equipes. */
	void Niveau(AMobaGameMode* G);

	// --- Joueur ---
	bool EnLigne() const { return Prise.IsValid() && !Moba::Serveur(); }
	bool Relie() const { return EnLigne() && Prise->Etat == 2 && bSalon; }
	bool EnPartie() const { return bPartie; }
	bool Heberge() const { return Enfant.IsValid(); }
	void Rejoint(const FString& Ou, const FString& MotDePasse);
	void Heberge(const FString& Nom, int32 Carte, const FString& MotDePasse, int32 Port);
	/** Ferme la liaison (et le serveur, pour qui heberge) et revient aux menus. */
	void Quitte(const FString& Pourquoi = FString());
	/** Fin de partie : retour au salon, avec les memes personnes. */
	void AuSalon();
	void Place(int32 K); void Regle(int32 Carte, int32 Taille, int32 Difficulte, bool bHasard); void Lance(); void Chasse(int32 Num);
	void Dire(const FString& T, bool bEquipe); void Vise(int32 Hero); void Verrouille(); void EnvoieTenue(); void Relance(); void PrendBanc(int32 i); void Remplace();
	bool Hote() const { return Salon.MaPlace >= 0 ? Salon.S.IsValidIndex(Salon.MaPlace) && Salon.S[Salon.MaPlace].bHote : bHoteDebout; }
	/** Serveurs du reseau local et adresses gardees. */
	void Cherche(); TMap<FString, FMobaAffiche>* Trouves() { return Quete.IsValid() ? &Quete->Trouves : nullptr; } void FinCherche() { Quete.Reset(); }
	TArray<FString> Adresses; void GardeAdresses();
	static TArray<FString> MesAdresses();
	int32 Recu = 0; FMobaSalon Salon; TArray<FMobaPhrase> Phrases; FString Souci; FString Ou; float Ping() const; FMobaReflet Reflet; int32 PortHote = FMobaPrise::PortDefaut;
	/** 0 rien, 1 ouverture du serveur, 2 liaison en cours, 3 mods du serveur en chemin. */
	int32 Attente() const { return !EnLigne() || Relie() ? 0 : (ModsEtape > 0 ? 3 : (Enfant.IsValid() && Prise->Etat != 1 ? 1 : 2)); }
	/** Part deja recue des mods du serveur, de 0 a 1 ; et celui qui arrive. */
	float ModsPart() const; FString ModsNom() const { return Voulus.IsValidIndex(ModI) ? Voulus[ModI].Nom : FString(); }

private:
	enum class EAller : uint8 { Place = 1, Regle, Lance, Dire, Vise, Verrou, Tenue, Relance, Banc, Charge, EnJeu, Ordre, Chasse, Remplace, VeutMod, ModsOk, Arrete };
	enum class ERetour : uint8 { Salon = 1, Dire, Depart, Go, Dit, Fin, Noms, Mods, Morceau };
	bool bPret = false;
	TSharedPtr<FMobaPrise> Prise;

	// --- Serveur ---
	struct FGens
	{
		int32 Num = 0; uint64 Id = 0; FString Nom; int32 Icone = 0, Siege = -1, Poste = 1, Hero = -1, Relances = 2, Chroma = 0, Sorts[2] = { 0, 1 }; FMobaPage Page; bool bVerrou = false;
		int32 Charge = 0; bool bCharge = false, bEnJeu = false, bMods = false, bRetour = false;
		/** Monde partage : sa tenue est connue, il a recu le depart, son jeu est pret. */
		bool bTenue = false, bLogis = false, bVeut = false; double Depuis = 0; int64 Donne = 0; int32 NomsDits = 0; FMobaLien* L = nullptr; TArray<double> Paroles;
	};
	TArray<TSharedPtr<FGens>> Gens; int32 ProchainNum = 1; FMobaDepart Dep; TArray<int32> Bancs[2]; FMobaRegie Regie; double Zero = 0;
	FString NomServeur, MotDePasse; uint64 IdHote = 0; bool bDepartAuto = false, bFinDite = false, bSale = true; int32 Minimum = 1, AttenteAuto = 45, Parent = 0; TArray<int32> Tournee; int32 TourneeI = 0;
	float SalonT = 0, ImageT = 0, VideT = 0, JournalT = 0; int32 PortServeur = FMobaPrise::PortDefaut, LanceA = 0; int64 OctetsAv = 0;
	/** Les mods du serveur, prets a partir ; geles a l'ouverture. */
	TArray<TArray<uint8>> Blocs; void ModsServeur(const FString& Fichier); void DitMods(FGens& P); void Entre(FGens& P);
	void OuvreServeur(); void LitConfig(const FString& Fichier); void TickServeur(AMobaGameMode* G, float Dt); void MessageServeur(FMobaLien& L, FMobaPli& A);
	FString Accueille(FMobaLien& L, FMobaPli& A); void Parti(FMobaLien& L, const FString& Pourquoi);
	FGens* De(const FMobaLien& L); FGens* DuSiege(int32 K); FGens* DuHeros(const AMobaGameMode* G, const AMobaHero* H); bool EstHote(const FGens& P) const; int32 Libre(int32 Prefere = -1) const; int32 Assis() const;
	void Change(EMobaEtape E, float Reste); void DitSalon(); void Choisir(); void Compose(); void DitDepart(FGens& P); void Tient(AMobaGameMode* G, int32 K, bool bPersonne); void Envoie(FGens& P, FMobaPli& A); void ATous(FMobaPli& A); void Systeme(const FString& T); bool Pris(int32 Hero, const FGens& P) const; int32 Pioche(const FGens& P) const; void ReglePartie(int32 Carte, int32 Taille, int32 Diff, bool bHasard);
	void Ouvre(int32 Carte);
	// Monde partage : ouvert en permanence, chacun y entre et en sort
	bool bTerres() const; EMobaEtape EtapeDe(const FGens& P) const; void ComposeMonde(); void TickMonde(AMobaGameMode* G); int32 Places = 10, ImagesS = 0; bool bOuvreMonde = false;

	// --- Joueur ---
	/** Serveurs heberges qui finissent de sauver leur monde. */
	TArray<TPair<FProcHandle, double>> Mourants; bool bHoteMonde = false; void Arrete();
	bool bSalon = false, bPartie = false, bGoRecu = false, bJeuDit = false, bHoteDebout = false, bChargeDite = false; uint64 MonId = 0; FString Mdp; float ChargeT = 0, OuvertureT = 0; FProcHandle Enfant; TSharedPtr<FMobaPrise> Quete; double QueteT = 0;
	TArray<uint8> VaEnAttente; double VaT = 0;
	// Mods du serveur : 1 en chemin, 2 a mettre en place
	struct FVoulu { FString Id, Nom, Marque; uint32 Taille = 0; };
	TArray<FVoulu> Voulus; TArray<FMobaMod> Prets; TArray<uint8> ModRecu; uint32 ModDemande = 0; int32 ModI = 0, ModsEtape = 0; bool bModsLocaux = false;
	void AvanceMods(); void DemandeMorceaux(); bool PeutChanger(AMobaGameMode* G, const TArray<FMobaMod>& Ms); void TickMods(AMobaGameMode* G);
	void OuvreJoueur(); void TickJoueur(AMobaGameMode* G, float Dt); void MessageJoueur(FMobaPli& A); void Demande(EAller K, TFunctionRef<void(FMobaPli&)> F); void Raccorde(const FString& Vers); void Essai(AMobaGameMode* G, float Dt); float EssaiT = 0, EssaiLog = 0; int32 EssaiN = 0; void Hors();
};
