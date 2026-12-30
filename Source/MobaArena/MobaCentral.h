#pragma once
#include "CoreMinimal.h"
#include "Dom/JsonObject.h"
#include "Subsystems/GameInstanceSubsystem.h"
#include "Tickable.h"
#include "MobaCentral.generated.h"

class IWebSocket;
using FMobaJ = TSharedPtr<FJsonObject>;

/** Lecture indulgente d'un message du service : ce qui manque vaut zero, ou rien. */
namespace MobaJ
{
	int64 E(const FMobaJ& O, const TCHAR* K, int64 Sinon = 0);
	int32 I(const FMobaJ& O, const TCHAR* K, int32 Sinon = 0);
	float R(const FMobaJ& O, const TCHAR* K, float Sinon = 0);
	FString T(const FMobaJ& O, const TCHAR* K);
	bool B(const FMobaJ& O, const TCHAR* K);
	FMobaJ O(const FMobaJ& O, const TCHAR* K);
	TArray<FMobaJ> Os(const FMobaJ& O, const TCHAR* K);
	TArray<int32> Is(const FMobaJ& O, const TCHAR* K);
	TArray<TArray<int32>> Iss(const FMobaJ& O, const TCHAR* K);
	TArray<FString> Ts(const FMobaJ& O, const TCHAR* K);
	FMobaJ Lit(const FString& S);
	FString Ecrit(const FMobaJ& O);
	/** Seize octets ecrits en trente-deux signes. */
	TArray<uint8> Octets(const FString& S);
}
/** Un message en preparation : FMobaEnvoi(TEXT("dit")).N(TEXT("id"), 3).S(TEXT("texte"), T). */
struct FMobaEnvoi
{
	FMobaJ J;
	explicit FMobaEnvoi(const TCHAR* Quoi);
	FMobaEnvoi& N(const TCHAR* K, double V); FMobaEnvoi& S(const TCHAR* K, const FString& V); FMobaEnvoi& B(const TCHAR* K, bool V); FMobaEnvoi& L(const TCHAR* K, const TArray<int64>& V); FMobaEnvoi& Ls(const TCHAR* K, const TArray<FString>& V); FMobaEnvoi& O(const TCHAR* K, const FMobaJ& V); FMobaEnvoi& Os(const TCHAR* K, const TArray<FMobaJ>& V);
};

/** Le fil qui relie ce jeu au service : il se retend tout seul quand le reseau coupe. */
class FMobaFil
{
public:
	~FMobaFil();
	void Ouvre(const FString& Url); void Ferme();
	/** Livre ce qui est arrive ; a appeler a chaque image. */
	void Passe(double Now);
	bool Relie() const { return bOuvert; }
	void Dit(const FMobaEnvoi& E);
	TFunction<void()> Branche, Coupe; TFunction<void(const FMobaJ&)> Recu;
	/** Essais manques de suite. */
	int32 Echecs = 0;

private:
	void Tente(double Now); void Lache();
	struct FBoite { TArray<FString> M; bool bOui = false, bNon = false; };
	TSharedPtr<IWebSocket> W; TSharedPtr<FBoite> Boite; FString Vers; double Retente = 0, Debut = 0; bool bVeut = false, bOuvert = false;
};

/** Ou en est quelqu'un au classement. Paliers : 0 fer ... 6 diamant, 7 maitre, 8 grand maitre, 9 challenger ; -1, pas encore classe. */
struct FMobaRang { int32 Palier = -1, Division = 4, LP = 0, Placements = 0, Victoires = 0, Defaites = 0; void Lit(const FMobaJ& J); FString Nom() const; static const TCHAR* NomPalier(int32 P); static FLinearColor Teinte(int32 P); };
struct FMobaMaitrise { int32 Hero = 0, Niveau = 0, Marques = 0, MarquesVers = 0, Jouees = 0, Gagnees = 0; int64 Points = 0, De = 0, Vers = 1; FString Meilleure; void Lit(const FMobaJ& J); float Part() const { return FMath::Clamp((float)(Points - De) / FMath::Max<int64>(1, Vers - De), 0.f, 1.f); } };
struct FMobaPersonne { int64 Id = 0; FString Pseudo; int32 Icone = 0, Niveau = 1; void Lit(const FMobaJ& J); };
struct FMobaAmi : FMobaPersonne { FString Statut, Dossier, Note, Etat, File; FMobaRang R; int64 Depuis = 0, Vu = 0, Groupe = 0, Serveur = 0; int32 Membres = 0; bool Hors() const { return Etat == TEXT("hors"); } void Lit(const FMobaJ& J); };
struct FMobaMot { int64 Id = 0, De = 0, Vers = 0, Quand = 0; FString Qui, Texte; void Lit(const FMobaJ& J); };
/** Une file : une carte, et une facon d'y jouer (rapide, draft, classee, hasard, libre). */
struct FMobaFile { FString Id, Carte, Genre; int32 Equipe = 0, Equipes = 0, GroupeMax = 1, Niveau = 1; bool bPostes = false; int32 Places() const { return Equipe * Equipes; } int32 IdxCarte() const; bool Choisit() const { return Genre == TEXT("draft") || Genre == TEXT("classee"); } const TCHAR* NomGenre() const; };
struct FMobaMembre : FMobaPersonne { int32 Postes[2] = { -1, -1 }, Honneur = 3; bool bHeberge = false, bLa = true, bRang = false; FMobaRang R; };
struct FMobaGroupe { int64 Id = 0, Chef = 0; FString File, Souci; TArray<FMobaMembre> M; TArray<FMobaPersonne> Invites; bool bCherche = false; };
/** Dans un groupe (Groupe), ou dans la partie ouverte de quelqu'un (Serveur). */
struct FMobaInvitation { int64 Groupe = 0, Serveur = 0; FString File, Nom, Carte; FMobaPersonne De; double Fin = 0; float Duree = 60; int64 Cle() const { return Serveur ? -Serveur : Groupe; } };
struct FMobaAppel { int64 Id = 0; FString File; double Fin = 0; float Duree = 12; int32 Oui = 0, Total = 0; bool bMoi = false; };
struct FMobaRecherche { bool bEn = false; FString File, Manque; double Depuis = 0, Lente = 0; int32 Estime = 0; };
/** La selection des champions, telle que cette personne a le droit de la voir. */
struct FMobaSelection
{
	struct FSiege { int32 Num = 0, Equipe = 0, Poste = -1, Hero = -1, Vise = -1, Ban = -1, Chroma = 0, Icone = 0, Relances = 0, Sorts[2] = { 0, 1 }; FString Pseudo; bool bOrdi = false, bVerrou = false, bBanOk = false, bAbsent = false; };
	int64 Partie = 0; FString File, Carte, Genre, Phase; double Fin = 0; float Duree = 1; int32 Moi = 0, TourI = 0, Places = 0, Personnes = 0; TArray<FSiege> S; TArray<int32> Bans[2], Tour, Pris, Banc; TArray<FIntPoint> Tours, Echanges;
	bool Vive() const { return Partie != 0; } const FSiege* Mien() const { return S.FindByPredicate([this](const FSiege& X) { return X.Num == Moi; }); } const FSiege* Siege(int32 N) const { return S.FindByPredicate([N](const FSiege& X) { return X.Num == N; }); }
	bool MonTour() const { return Tour.Contains(Moi); } void Lit(const FMobaJ& J);
};
/** Ce que rapporte une partie. */
struct FMobaBilan
{
	struct FAvec : FMobaPersonne { int32 Equipe = 0, Hero = -1; int64 Groupe = 0; };
	int64 Partie = 0; FString File, Carte, Note; bool bGagne = false, bAbandon = false, bSolo = false, bClassee = false; int32 Duree = 0, XP = 0, Essence = 0, Niveaux = 0, Maitrise = 0, MaitriseNiveaux = 0, Votes = 0, LP = 0, Minutes = 0, Parties = 0, Secondes = 0; FMobaRang Avant, Apres; FMobaMaitrise Champion; TArray<FAvec> Avec; TSet<int64> Honores;
	void Lit(const FMobaJ& J);
};
struct FMobaEnCours { int64 Partie = 0; FString Etat, File, Carte; int32 Hero = -1; double Debut = 0; };
/** Une ligne de la liste : une partie personnalisee, un serveur public, ou une partie de la recherche (File), en cours ou qui se remplit. */
struct FMobaServeurD { int64 Id = 0; FString Nom, Carte, File, Etape, Version, Mods, Hote; int32 Joueurs = 0, Places = 0, Libres = 0, Amis = 0; bool bPrivee = false, bOfficiel = false; };
struct FMobaPartieVue { int64 Partie = 0, Fin = 0; FString File, Note; int32 Duree = 0, Hero = 0, K = 0, D = 0, A = 0, CS = 0, Or = 0, Niveau = 0, Place = 0, LP = 0; TArray<int32> Objets; bool bGagne = false, bAbandon = false; void Lit(const FMobaJ& J); };
struct FMobaFicheVue : FMobaPersonne { FString Statut; int32 Honneur = 3, Victoires = 0, Defaites = 0; int64 Depuis = 0; FMobaRang R[2]; TArray<FMobaMaitrise> M; TArray<FMobaPartieVue> P; bool bVue = false; };
struct FMobaLigneClassement : FMobaPersonne { FMobaRang R; };
/** Ou aller jouer : ce que le service donne pour passer par le relais. */
struct FMobaVa { int64 Serveur = 0, Partie = 0, Manche = 0; FString Nom, Carte, File, Relais; int32 Siege = -1; TArray<uint8> Jeton; void Lit(const FMobaJ& J, const FString& Relais_); };

enum class EMobaCompte : uint8 { Hors, Porte, Attente, Dedans };

/** Le compte, vu du jeu : qui l'on est, ses amis, son groupe, la recherche, la selection, et ce que rapporte une partie. Tout vient du service ; le jeu ne decide de rien. */
UCLASS()
class MOBAARENA_API UMobaCentral : public UGameInstanceSubsystem, public FTickableGameObject
{
	GENERATED_BODY()
public:
	static UMobaCentral* Get(const UObject* Ctx);
	/** Le compte de ce jeu ; nul sur un serveur, et dans les essais qui s'en passent. */
	static UMobaCentral* Moi();
	virtual void Initialize(FSubsystemCollectionBase& C) override;
	virtual void Deinitialize() override;
	virtual void Tick(float Dt) override;
	virtual TStatId GetStatId() const override { RETURN_QUICK_DECLARE_CYCLE_STAT(UMobaCentral, STATGROUP_Tickables); }
	virtual bool IsTickable() const override { return !IsTemplate() && bActif; }
	virtual bool IsTickableWhenPaused() const override { return true; }

	/** Il faut un compte pour jouer : faux seulement sur un serveur, ou dans un essai automatique. */
	bool Exige() const { return bActif; }
	bool Dedans() const { return bActif && Etat == EMobaCompte::Dedans; }
	/** Connecte, et le fil tient. */
	bool EnLien() const { return Dedans() && Fil.Relie(); }
	EMobaCompte Etat = EMobaCompte::Hors;
	/** Porte d'entree : ce qui n'a pas marche, et le code de secours a noter (montre une seule fois). */
	FString Souci, CodeSecours; bool bGarde = true, bLocal = false; int32 Manques() const { return Fil.Echecs; } bool AUnJeton() const { return !Jeton.IsEmpty(); }
	/** Les comptes sont ceux d'Epicube ; et le service a deja dit bonjour. */
	bool bEpicube = false, bSalue = false;
	/** Une bonne nouvelle pour la porte : un e-mail est parti. */
	FString Info;
	/** Lance par Epicube Hub avec un compte : on entre sans rien taper. */
	bool ParHub() const { return bHub && !bAilleurs && (bEpicube || !bSalue); }
	/** Entre avec le compte confie par Epicube Hub. */
	void EntreEpicube();
	void Inscrit(const FString& Ident, const FString& Pseudo, const FString& Mdp); void Connecte(const FString& Ident, const FString& Mdp); void Secours(const FString& Ident, const FString& Code, const FString& Neuf); void Deconnecte();

	/** Une demande au service. Sans suite donnee, un refus s'affiche tel quel. */
	using FSuite = TFunction<void(const FMobaJ&, const FString&)>;
	void Dit(FMobaEnvoi E, FSuite Suite = FSuite());

	// --- Qui je suis ---
	int64 Id = 0; FString Pseudo, Statut, Dernier; bool bAbsent = false; int32 Honneur = 3, HonneurDettes = 0, Votes = 0, LenteMinutes = 0, LenteParties = 0; float HonneurPart = 0; double BloqueFin = 0; FMobaRang Rangs[2]; TMap<int32, FMobaMaitrise> Maitrises;
	const FMobaMaitrise* Maitrise(int32 H) const { return Maitrises.Find(H); }
	/** Ce que le joueur a choisi (page, sorts, tenues) a change : le compte le gardera. */
	void GardePrefs() { PrefsT = 2.5f; }
	/** 3v3 ou 5v5, d'apres la file. */
	static int32 Echelle(const FString& File) { return File.StartsWith(TEXT("val")) ? 1 : 0; }

	// --- Amis ---
	TArray<FMobaAmi> Amis; TArray<FMobaPersonne> Demandes, Envoyees, Bloques; TArray<FString> Dossiers; TMap<int64, TArray<FMobaMot>> Fils; TMap<int64, int32> NonLus; TSet<int64> FilsLus; /** La derniere personne qui a ecrit : /r lui repond, en partie. */ int64 MotDe = 0;
	const FMobaAmi* Ami(int64 A) const { return Amis.FindByPredicate([A](const FMobaAmi& X) { return X.Id == A; }); }
	void OuvreFil(int64 A); void Ecrit(int64 A, const FString& T);

	// --- Jouer ---
	TArray<FMobaFile> Files; const FMobaFile* File(const FString& N) const { return Files.FindByPredicate([&N](const FMobaFile& X) { return X.Id == N; }); }
	FMobaGroupe Groupe; TArray<FMobaMot> GroupeDit, ChoixDit; TArray<FMobaInvitation> Invitations; FMobaRecherche Cherche; FMobaAppel Appel; FMobaSelection Choix; FMobaEnCours EnCours;
	/** La partie trouvee s'ouvre : chargement annonce, le serveur se prepare. */
	bool bChargement = false; bool bHeberge = false; int32 MesPostes[2] = { 1, 0 };
	bool EnFile() const { return Cherche.bEn; } bool AttendReponse() const { return Appel.Id != 0; }
	void OuvreGroupe(const FString& NomFile); void ReglagesGroupe(); void Revient(); bool ChefIci() const { return Groupe.Id && Groupe.Chef == Id; }
	/** La partie en cours, ou celle qui vient de finir : son numero, donne au moment d'y entrer. */
	int64 PartieIci = 0; FMobaBilan Bilan; double BilanDepuis = 0; void VuFin(bool bGagne); void Honore(int64 A);
	/** Dans une partie personnalisee publique : le numero de la partie qui s'y joue, parce qu'elle compte aussi. */
	int64 Manche = 0; FString MancheFile, MancheCarte;
	/** Contre l'ordinateur, sur cette machine. */
	void SoloDebut(const FString& Carte); void SoloFin(const FMobaEnvoi& Fiche); bool bSolo = false, bSoloDit = false, bSansGain = false; double AttendT = 0;

	// --- Listes demandees ---
	TArray<FMobaServeurD> Serveurs; bool bServeurs = false; double ServeursT = 0; void DemandeServeurs(const FString& Carte); void RejointServeur(int64 S); /** On a choisi une partie qui se remplit : la suite se passe dans le groupe. */ bool bVersGroupe = false; /** Appelle un ami dans la partie ouverte ou l'on est ; et ceux que l'on vient d'appeler. */ void InviteIci(int64 A); TMap<int64, double> Appeles;
	FMobaFicheVue Vue; void Voir(int64 A); TArray<FMobaPartieVue> Histo; bool bHisto = false, bHistoFin = false; void PlusHisto(); TArray<FMobaLigneClassement> Tableau; int32 TableauQui = -1, MaPlaceT = 0, TotalT = 0; bool bTableauFin = false; void DemandeTableau(int32 E, bool bSuite = false);

	/** Ce qu'il faut dire en passant : un ami arrive, une demande refusee... */
	struct FAvis { FString T; double Quand = 0; int32 Genre = 0; int64 Qui = 0; };
	TArray<FAvis> Avis; void Avise(const FString& T, int32 Genre = 0, int64 Qui = 0);
	/** Compte les nouvelles : l'ecran sait ainsi quand relire. */
	int32 Nouvelle = 0;

	/** Adresse du service : ligne de commande, puis service.txt a cote du jeu, puis la configuration. */
	static FString Adresse(); static FString Hote(const FString& Url); static FString OuRelais(const FMobaJ& M, const FString& Url = FString());
	/** On vient de sortir d'un serveur donne par le service. bFinie : la partie etait terminee pour nous ; bCoupee : le reseau, pas la personne. */
	void Quittee(const FMobaVa& V, bool bFinie, bool bCoupee);
	/** On part pour de bon. Contre l'ordinateur seul, la partie s'arrete la ; s'il y a quelqu'un d'autre, elle nous attend. */
	void Part(const FMobaEnCours& E);

private:
	void Message(const FMobaJ& M); void Bienvenue(const FMobaJ& M); void Profil(const FMobaJ& P); void Va(const FMobaJ& M); void Ouvre(const FMobaEnvoi& E, const TCHAR* SiMail = TEXT("")); void Vide(); void LitPrefs(const FMobaJ& P); void EcritPrefs(); void LanceLocal(); void Repond(int64 N, const FMobaJ& M, const FString& Non); void Essai(float Dt);
	struct FDemande { FSuite S; double T = 0; }; TMap<int64, FDemande> EnRoute; int64 Prochain = 1; FMobaFil Fil; FString Jeton, Defi; bool bActif = false, bLance = false, bAilleurs = false, bHub = false; float PrefsT = 0; FString PrefsDites; float EssaiT = 0; int32 EssaiN = 0; double RetourT = 0, SoloT = 0; int32 Retours = 0;
};
