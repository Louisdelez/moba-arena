#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "GenericPlatform/GenericPlatformFile.h"
#include "MobaData.h"
#include "MobaMonde.h"
#include "MobaTerres.generated.h"

class AMobaGameMode;
class AMobaHero;
class AMobaPaysage;
class AMobaSauvage;
class AMobaUnit;
struct FMobaPli;
struct FMobaEssaiTerres;
struct FMobaTerreSuivi;

/** Le monde que l'on va ouvrir : choisi au menu, ou par le serveur. Sans nom : rien n'est sauve. */
struct FMobaChoixMonde
{
	FString Nom; int64 Graine = 0; int32 Difficulte = 1; bool bGarde = false, bJcJ = false;
	/** En ligne : places, foyers interdits aux autres, et l'endroit ou l'on arrive. */
	int32 Places = 10; bool bProtege = false, bIci = false; FVector Ici = FVector::ZeroVector;
};
/** Ce que la liste des mondes en montre. */
struct FMobaFicheMonde { FString Nom, Chemin; int64 Graine = 0; int32 Jour = 1, Vaincus = 0, Habitants = 0, Difficulte = 1; bool bGarde = false; FDateTime Quand; };
namespace Moba { extern FMobaChoixMonde GChoixMonde; TArray<FMobaFicheMonde> Mondes(); bool EffaceMonde(const FString& Chemin); int64 GraineDe(const FString& Texte);
	/** Un nom qui fait un dossier ; le dossier d'un monde ; et pourquoi le dernier monde demande ne s'est pas ouvert. */
	FString NomDeMonde(const FString& Texte); FString DossierMonde(const FString& Nom); int32 LitEntier(const FString& F, TArray<uint8>& O); bool EcritEntier(const FString& F, const TArray<uint8>& O); extern FString GSouciMonde;
}

/** Ce qu'une personne demande au monde. Hors ligne c'est fait tout de suite, en ligne le serveur decide. */
namespace EFait { enum Type : uint8 { Rien, Vise, Deplace, Transfere, Fabrique, Pose, Demonte, Utilise, Jette, Range, Ferme, Voyage, Champion, Appelle, Achete, Vend, Annule, Rentre, Selle, Nomme, Nb }; }
/** Ce que la souris designe dans le decor. */
namespace EVise { enum Type : uint8 { Rien, Noeud, Roche, Piece, Lieu, Sac, Culture, Bete }; }
struct FMobaVisee { uint8 Sorte = 0; FIntPoint T = FIntPoint(0, 0); int32 Id = 0; FVector P = FVector::ZeroVector; FString Nom, Aide; };

/** Une personne qui vit dans ce monde, presente ou non. */
struct FMobaHabitant
{
	/** Places du sac (les six premieres sont la barre), de l'equipement, et de ce qui est ouvert. */
	static constexpr int32 NbSac = 42, NbBarre = 6, Eq0 = 50, Coffre0 = 100, CoteVu = 256;
	uint64 Id = 0; FString Nom; int32 Hero = -1, Chroma = 0; /** Champion demande a l'autel, dont le corps se charge encore. */ int32 VeutHero = -1;
	/** Arme, tete, corps, bottes, talisman. */
	FMobaPile Sac[NbSac], Port[5];
	float Faim = 100, PV = -1, Mana = -1, XP = 0, Or = 0; int32 Niveau = 1, Points = 1, Rang[4] = { 0, 0, 0, 0 };
	/** Objets de la boutique, par leur nom. */
	TArray<FString> Objets;
	FVector P = FVector::ZeroVector; bool bP = false; int32 Lit = 0; FVector LitP = FVector::ZeroVector;
	/** Dernier repas et potions en cours. */
	int32 Repas = -1; float RepasT = 0, NuitT = 0, ForceT = 0, GardeT = 0, VentT = 0;
	/** Carte : une case de seize metres par bit. */
	TArray<uint8> Vu; int32 Morts = 0, Tues = 0, Boss = 0, Poses = 0; double Temps = 0;
	bool AVu(int32 X, int32 Y) const { return X >= 0 && Y >= 0 && X < CoteVu && Y < CoteVu && Vu.Num() && (Vu[(Y * CoteVu + X) >> 3] >> (X & 7) & 1); }

	// --- Le temps d'une partie ---
	TWeakObjectPtr<AMobaHero> H; bool bLa = false;
	struct FTache { uint8 Sorte = 0; FIntPoint T = FIntPoint(0, 0); int32 Id = 0; float CoupT = 0; FVector Loc = FVector::ZeroVector; bool bVa = false; } Tache;
	int32 Ouvert = 0; bool bDort = false; float PecheT = 0, FaimT = 0;
	/** Trajet qui se prepare : 1 vers une balise, 2 vers le lit. */
	int32 Canal = 0; float CanalT = 0; FVector CanalP = FVector::ZeroVector;
	uint32 Version = 1; double Vus = 0;
};

/** Un sac pose au sol : butin tombe, ou tout ce que portait quelqu'un en mourant. */
struct FMobaSac { int32 Id = 0; FVector P = FVector::ZeroVector; TArray<FMobaPile> C; double Fin = 0; uint64 Qui = 0; FString Nom; bool bTombe = false; };
/** Une bete apprivoisee, ou de passage : ce qui en reste quand personne n'est la pour la voir. */
struct FMobaBete { int32 Id = 0; uint8 Genre = 0; FVector P = FVector::ZeroVector; bool bAmie = false; float PV = 1, Age = 1, Produit = 0, Amour = 0, Repos = 0; FString Nom; TWeakObjectPtr<AMobaSauvage> U; };

/**
 * Mode survie, « Les Terres Decousues » : un monde ne d'une graine, ses habitants, ses betes et ses nuits.
 * Le serveur (ou la partie solo) decide de tout ; chez un joueur en ligne, cette classe ne fait que montrer.
 */
UCLASS()
class MOBAARENA_API AMobaTerres : public AActor
{
	GENERATED_BODY()
public:
	AMobaTerres();
	static AMobaTerres* Ouvre(AMobaGameMode* G);
	virtual void EndPlay(const EEndPlayReason::Type R) override;

	TUniquePtr<FMobaMonde> M;
	UPROPERTY() TObjectPtr<AMobaPaysage> Paysage;

	// --- Reglages du monde ---
	FString NomMonde; bool bGarde = false, bJcJ = false, bParti = false, bProtege = false; int32 Difficulte = 1;

	// --- Le jour et la nuit : dix minutes de jour, une de crepuscule, quatre de nuit, une d'aube ---
	static constexpr float DureeJour = 960;
	/** 0 minuit, 0,5 midi. */
	float Jour() const { return FMath::Frac(M->Heure / DureeJour + 0.27); }
	int32 NumJour() const { return 1 + FMath::FloorToInt(M->Heure / DureeJour + 0.27); }
	bool FaitNuit() const { const float J = Jour(); return J < 0.215f || J > 0.785f; }
	/** Une nuit sur cinq, les monstres marchent sur les foyers. */
	bool NuitDecousue() const { const float J = Jour(); return ((J > 0.5f ? NumJour() : NumJour() - 1) % 5) == 0 && NumJour() > 1; }

	// --- Appele par le mode de jeu ---
	/** Ou la vue se pose avant le depart ; lieu de naissance ; place d'un champion qui arrive. */
	FVector Regarde0(); FVector Naissance() const; FVector Arrivee(int32 K);
	void Approche(float Dt, bool bAutreCiel); bool Pret() const;
	void Depart(); void Avance(float Dt); void Vision(); void AvanceMiroir(float Dt);
	void Stats(const AMobaHero* H, FMobaStats& S) const; float Regain(const AMobaHero* H) const; void Revient(AMobaHero* H);
	/** Part des degats recus et infliges qui reste, potions et repas compris. */
	float Garde(const AMobaHero* H) const; float Colere(const AMobaHero* H) const;
	void Mort(AMobaUnit* V, AMobaHero* KH); void Touche(AMobaHero* H, AMobaUnit* V); void Blesse(AMobaUnit* V, AMobaUnit* S, bool bAttaque);
	// --- Monde partage (MobaTerresReseau.cpp) ---
	/** Serveur : quelqu'un arrive a une place, ou s'en va. Le monde s'arrete quand il n'y a personne. */
	AMobaHero* Arrive(int32 K, uint64 Id, const FString& Nom, int32 Hero); void Part(int32 K); bool Quelquun() const;
	/** Joueur : ce que le serveur dit de la terre. */
	void Entend(FMobaPli& A); void EssaiMiroir(float Dt);
	void EnSelle(AMobaHero* H); void Descend(AMobaHero* H, bool bChoc); void Harnache(AMobaHero* H, bool bMonte);

	// --- Habitants ---
	TArray<TUniquePtr<FMobaHabitant>> Habitants; /** Qui tient chaque place de champion. */ TArray<uint64> Sieges; FMobaHabitant* AuSiege(int32 K) const { return Sieges.IsValidIndex(K) && Sieges[K] ? ParId(Sieges[K]) : nullptr; }
	FMobaHabitant* De(const AMobaHero* H) const; FMobaHabitant* Moi() const; FMobaHabitant* ParId(uint64 Id) const;
	static FMobaPile* Case(FMobaHabitant& B, int32 i, FMobaPiece* P = nullptr);
	static int32 Compte(const FMobaHabitant& B, int32 O);
	/** Rend ce qui n'a pas tenu dans le sac. */
	int32 Donne(FMobaHabitant& B, int32 O, int32 N, bool bAvis = true); bool Retire(FMobaHabitant& B, int32 O, int32 N);
	/** Meilleur outil d'une sorte : sa force par coup, et son palier. */
	static float Outil(const FMobaHabitant& B, int32 Sorte, int32& Palier);

	// --- Actions ---
	/** Vrai si la demande est acceptee (ou partie chez le serveur). */
	bool Fait(AMobaHero* H, uint8 Quoi, int32 A = 0, int32 B = 0, const FVector* P = nullptr);
	/** Clic droit sur le decor : ce que designe le rayon de la souris. */
	FMobaVisee Vise(const FVector& O, const FVector& D) const;
	bool Clic(AMobaHero* H, const FMobaVisee& V, bool bPremier);
	/** Une recette est-elle possible ? Combien, et sinon pourquoi. */
	int32 Possible(const FMobaHabitant& B, int32 Recette, FString* Pourquoi = nullptr) const;
	/** Poste d'artisanat a portee ; 0 : aucun. */
	int32 PostePres(const AMobaHero* H, int32 Poste) const; bool Connue(const FMobaHabitant& B, int32 Recette) const;
	/** Fils rendus a l'atre : un bit par boss. */
	int32 Fils = 0;
	/** Quelqu'un d'autre a-t-il fait de cet endroit son foyer ? */
	bool Protege(const FIntPoint& T, uint64 Qui) const;
	const FMobaPiece* FoyerDe(uint64 Qui) const; bool PresFoyer(const AMobaHero* H) const;
	/** Travail en cours, de 0 a 1. */
	float Avancement(const FMobaHabitant& B) const;
	/** Ce que coute le rappel d'un boss a l'autel. */ enum : int32 { PrixEssence = 10, PrixGemme = 3 };
	/** Lumiere d'une piece ou d'un lieu : les monstres n'y naissent pas. */
	bool Eclairee(const FVector& P) const;

	// --- Sacs, coffres du monde, marchand ---
	TArray<FMobaSac> Sacs; int32 ProchainSac = 1; TMap<int32, double> Vides;
	void Jette(const FVector& P, const TArray<FMobaPile>& C, uint64 Qui = 0, const FString& Nom = FString(), bool bTombe = false);
	struct FOffre { int32 O = 0, N = 1, Prix = 0; bool bVend = true; }; TArray<FOffre> Offres() const; FVector Marchand() const; bool PresMarchand(const AMobaHero* H) const;

	// --- Betes, monstres et boss (MobaTerresBetes.cpp) ---
	TArray<FMobaBete> Betes; int32 ProchaineBete = 1; UPROPERTY() TArray<TObjectPtr<AMobaSauvage>> Sauvages;
	/** Boss abattus : lieu, heure du retour. */
	TMap<int32, double> Abattus; int32 Vaincus = 0;
	AMobaSauvage* Lache(int32 Genre, const FVector& P, int32 Niveau, int32 Lieu = -1, FMobaBete* B = nullptr);
	bool Nourrit(FMobaHabitant& B, AMobaSauvage* U, int32 Slot); void Soigne(FMobaHabitant& B, AMobaSauvage* U); void BeteMorte(AMobaSauvage* U, AMobaHero* KH);

	// --- Ecran (MobaHUDTerres.cpp) ---
	struct FAvis { int32 O = 0, N = 0; float Age = 0; }; TArray<FAvis> Avis;
	/** Ce qu'on s'apprete a poser : place dans le sac, sens ; -1 : rien. */
	int32 PoseSlot = -1, PoseCap = 1; bool bDemonte = false; FMobaVisee Survolee;
	void Gagne(FMobaHabitant& B, int32 O, int32 N); void Dit(AMobaHero* H, const FString& T);
	/** Fantome de la piece a poser, sous la souris. */
	void MontrePose(const FVector& Sol, bool bMontre); FIntPoint CasePose(const FVector& Sol, int32 Genre, int32 Cap) const;

	// --- Sauvegarde (MobaTerresSauve.cpp) ---
	void Sauve(bool bAttend = false); bool Charge(const FString& Nom, FString* Refus = nullptr); FString Dossier() const; bool SauveRatee();
	/** Rend le monde aux autres jeux de cette machine. */
	void Libere(); /** Ce que l'on dit en entrant : le monde a ete repris d'une copie. */ FString Avertit;
	/** Un habitant change d'identite, avec ce qui est a lui. */
	void Rebaptise(uint64 Avant, uint64 Id); TArray<uint64> Quittes;
	void PlieMonde(FMobaPli& A); void PlieHabitant(FMobaPli& A, FMobaHabitant& B); void PliePiece(FMobaPli& A, FMobaPiece& P);

private:
	TUniquePtr<IFileHandle> Verrou; FString VerrouDe; TMap<uint64, uint32> Sceaux; bool Verrouille(const FString& D); bool Relis(TArray<uint8>& O);
	TArray<TSharedPtr<FMobaTerreSuivi>> Suivis; TArray<uint8> PharesO; int32 PharesN = 0, Recousus = 0, EssaiMN = 0; float RepandT = 0, AvanceR = 0, PorteT = 0, EssaiMT = 0, EssaiMJ = 0; TMap<int32, float> Coups; TSet<FIntPoint> Cousus; TSet<int32> Ouvertes; bool bVideDit = false;
	void Loge(int32 K); void Repand(float Dt); void VisionServeur(); void PlieMien(FMobaPli& A, FMobaHabitant& B); void PlieEtat(FMobaPli& A); void DitTroncon(AMobaHero* H, const FIntPoint& C); void Portes();
	TSharedPtr<FMobaEssaiTerres> Essai; void Essaie(float Dt); void Visite(float Dt);
	friend class AMobaSauvage;
	AMobaGameMode* Jeu() const;
	void Image(float Dt); void Vit(FMobaHabitant& B, float Dt); void Travaille(FMobaHabitant& B, float Dt); void Machines(float Dt); void Cultures(float Dt); void Explore(FMobaHabitant& B); void Nature(float Dt); void Elevage(float Dt); void Repos(float Dt);
	bool Va(FMobaHabitant& B, uint8 Sorte, const FIntPoint& T, int32 Id); bool Abord(const FVector& De, const FIntPoint& A, const FIntPoint& Fin, FVector& Out) const;
	void Butin(FMobaHabitant& B, const TArray<FMobaTerreButin>& L, const FVector& P, float K = 1); void Coup(FMobaHabitant& B, const FVector& P, const FLinearColor& C, const TCHAR* Bruit); void Entre(FMobaHabitant& B, int32 Lieu); void Devient(FMobaHabitant& B, int32 Hero); void Teleporte(FMobaHabitant& B, const FVector& P);
	bool FaitFabrique(FMobaHabitant& B, int32 R, int32 N); bool FaitUtilise(FMobaHabitant& B, int32 Slot, const FVector& P); bool FaitPose(FMobaHabitant& B, int32 Slot, const FIntPoint& T, int32 Cap); bool FaitDeplace(FMobaHabitant& B, int32 A, int32 C, int32 N); bool FaitTransfere(FMobaHabitant& B, int32 A); void Detruit(int32 Id, bool bRend, FMobaHabitant* B); void Frappe(FMobaPiece& P, float Dmg);
	TMap<FIntPoint, TPair<float, double>> Entames; float MachT = 0, CultT = 0, NatT = 0, ElevT = 0, SauveT = 0, ReposT = 0; TArray<int32> Actives; int32 ActivesDe = -1; bool bNuitDite = false;
	UPROPERTY() TArray<TObjectPtr<class UStaticMeshComponent>> Fantomes; UPROPERTY() TArray<TObjectPtr<class UStaticMeshComponent>> CorpsSacs; UPROPERTY() TObjectPtr<class UStaticMeshComponent> Etal; UPROPERTY() TObjectPtr<class UStaticMeshComponent> Vendeur; FString FantomeDe; void MontreSacs();
	UPROPERTY() TMap<TObjectPtr<AMobaHero>, TObjectPtr<class USkeletalMeshComponent>> Montures; UPROPERTY() TObjectPtr<class UAnimSequence> Assis;
};