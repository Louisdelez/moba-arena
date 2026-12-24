#pragma once
#include "CoreMinimal.h"
#include "Async/Future.h"
#include "Misc/SecureHash.h"

class FSocket;
class FInternetAddr;

/** Un seul code ecrit et relit les donnees du reseau. Une lecture hors limites met bErr et rend des zeros : rien de ce qui arrive n'est cru sur parole. */
struct FMobaPli
{
	TArray<uint8> O; const uint8* L = nullptr; int32 N = 0, P = 0; bool bLit = false, bErr = false;
	FMobaPli() {}
	FMobaPli(const uint8* D, int32 Nb) : L(D), N(Nb), bLit(true) {}
	explicit FMobaPli(const TArray<uint8>& D) : L(D.GetData()), N(D.Num()), bLit(true) {}
	void Brut(void* D, int32 Nb) { if (!bLit) { O.Append((const uint8*)D, Nb); } else if (Nb < 0 || Nb > N - P) { bErr = true; P = N; FMemory::Memzero(D, FMath::Max(0, Nb)); } else { FMemory::Memcpy(D, L + P, Nb); P += Nb; } }
	template<class T> void V(T& X) { static_assert(TIsArithmetic<T>::Value || TIsEnum<T>::Value, "types simples seulement"); Brut(&X, sizeof(T)); }
	void R(float& X) { V(X); if (bLit && !FMath::IsFinite(X)) { X = 0; bErr = true; } }
	void B(bool& b) { uint8 X = b ? 1 : 0; V(X); if (bLit) { b = X != 0; } }
	/** Entier sans signe : un octet par tranche de sept bits. */
	void Var(uint32& X);
	void Nb(int32& X) { uint32 U = ((uint32)X << 1) ^ (uint32)(X >> 31); Var(U); if (bLit) { X = (int32)(U >> 1) ^ -(int32)(U & 1); } }
	/** Valeur arrondie au pas donne, sur seize bits. */
	void Q16(float& X, float Pas) { int16 I = (int16)FMath::Clamp(FMath::RoundToInt(X / Pas), -32767, 32767); V(I); if (bLit) { X = I * Pas; } }
	/** Duree ou part, de 0 a Max, sur huit bits ; ce qui depasse zero ne tombe jamais a zero. */
	void Q8(float& X, float Max) { uint8 I = X <= 0 ? 0 : (uint8)FMath::Clamp(FMath::RoundToInt(X / Max * 255), 1, 255); V(I); if (bLit) { X = I * Max / 255; } }
	void Txt(FString& S, int32 Max = 160);
	void Tab(TArray<uint8>& T, int32 Max);
	int32 Reste() const { return N - P; }
	bool Bon() const { return !bErr; }
};

/** Une chose de la partie, telle que le client doit la montrer. */
struct FMobaEntite { uint32 Id = 0; TSharedPtr<TArray<uint8>> O; };
/** Un effet, un son, un texte : joue une fois, a l'heure dite. */
struct FMobaEvt { uint32 No = 0, T = 0; TSharedPtr<TArray<uint8>> O; };
/** Etat de la partie a un instant ; les entites sont rangees par numero. T compte en quarts de milliseconde, comme celui des effets. */
struct FMobaImage { uint32 Seq = 0, T = 0, DernierEvt = 0; TArray<FMobaEntite> E; TArray<FMobaEvt> Evt; };

/** Ce qu'un serveur dit de lui a qui le demande. */
struct FMobaAffiche
{
	FString Nom, Adresse; uint8 Carte = 0, Joueurs = 0, Places = 0, Phase = 0; uint16 Version = 0; FString Mods; float Ping = 0; double Vu = 0; uint64 Tour = 0;
	void Plie(FMobaPli& A);
};

/** Une liaison entre un joueur et un serveur. */
class FMobaLien
{
public:
	/** Une milliseconde du serveur, en unites de FMobaImage::T : un temps trop arrondi fait trembler ce qui marche. */
	static constexpr double Tics = 4;
	/** Message qui arrive toujours, et dans l'ordre. */
	void Dis(const TArray<uint8>& M);
	/** Etat de la partie ; seules les differences avec le dernier etat bien recu partent. */
	void Montre(uint32 T, TArray<FMobaEntite>&& E);
	void Evenement(uint32 T, const TSharedPtr<TArray<uint8>>& O);
	float Ping = 0; double Vu = 0; int32 Joueur = -1; uint64 Cle = 0; /** Ce que l'arrivant devait signer. */ FSHAHash Temoin;
	FString Adresse() const;
	/** Arrive par le relais : le numero sous lequel le service l'a annonce ; 0, une liaison directe. */
	uint32 Canal() const;
	int32 EnAttente() const { return Partants.Num(); }
	int64 Envoyes = 0, Recus = 0;

private:
	friend class FMobaPrise;
	struct FPart { uint32 Id = 0; bool bSuite = false; TArray<uint8> O; double T = 0; int32 Fois = 0; };
	struct FFrag { uint32 Seq = 0, Base = 0, T = 0; uint8 I = 0, Nb = 0; bool bComp = false; TArray<uint8> O; };
	TSharedPtr<FInternetAddr> A; uint64 Nonce = 0;
	// Messages surs
	TArray<FPart> Partants; uint32 ProchainId = 1, Attendu = 1; TMap<uint32, FPart> Avance; TArray<uint8> Morceaux; TArray<TArray<uint8>> Arrives;
	// Images, cote serveur
	TArray<TSharedPtr<FMobaImage>> Images; uint32 Seq = 0, Accuse = 0, NoEvt = 0; TArray<FMobaEvt> Evts; TArray<FFrag> Frags;
	// Images, cote client
	uint32 RecSeq = 0, Decode = 0; TArray<FFrag> Rec; TArray<TSharedPtr<FMobaImage>> Neuves; uint32 EvtVu = 0;
	uint32 LuT = 0; double LuQuand = 0, Envoi = 0; bool bAccuser = false;
	FMobaImage* Cherche(uint32 S) const;
	void Recoit(FMobaPli& P, double Now);
	void Assemble();
	bool Lis(const FFrag& F, const TArray<uint8>& Corps);
};

/** La prise : un port UDP, et toutes les liaisons qui y passent. */
class FMobaPrise
{
public:
	static constexpr uint32 Signe = 0x4152424D;     // « MBRA »
	static constexpr uint16 Version = 5;
	static constexpr int32 PortDefaut = 7780;
	/** Ce que le relais met devant ses propres paquets : « MBRR ». */
	static constexpr uint32 SigneRelais = 0x5252424D;
	/** Rendu par Accueille : on ne sait pas encore qui c'est, il redemandera dans un instant. */
	static const TCHAR* Patiente;

	FMobaPrise(); ~FMobaPrise();
	/** Serveur : ouvre le port. */
	bool Ouvre(int32 Port);
	/** Client : part a la rencontre d'un serveur « adresse[:port] ». Entree : qui je suis, pour ce serveur-la et ce temoin-la. */
	void Rejoint(const FString& Ou, TFunction<TArray<uint8>(uint64, const FSHAHash&)> Entree, const TArray<uint8>& JetonRelais = TArray<uint8>());
	/** Serveur, apres Ouvre : se tient aussi derriere le relais, qui nous amene des joueurs sans qu'aucun port soit ouvert chez nous. */
	void Relaie(const FString& Ou, const TArray<uint8>& Jeton);
	/** Le relais nous connait. */
	bool Relaye() const { return bRelais; }
	/** Serveur : le nom chiffre sous lequel ses joueurs le retrouvent. */
	uint64 Identite = 1;
	void Ferme(const FString& Adieu = FString());
	/** Recoit, puis envoie si on le veut ; a appeler a chaque image. */
	void Passe(double Now, bool bEnvoie = true);

	/** Serveur : accepte ou refuse un arrivant ; rend le motif du refus, vide si bienvenue. */
	TFunction<FString(FMobaLien&, FMobaPli&)> Accueille;
	TFunction<void(FMobaLien&, FMobaPli&)> Message;
	TFunction<void(FMobaLien&, const FString&)> Parti;
	TFunction<void(TSharedPtr<FMobaImage>)> Image;
	/** Ce que ce serveur affiche dans les listes. */
	TFunction<void(FMobaAffiche&)> Affiche;

	/** Client : 0 rien, 1 en route, 2 relie, 3 refuse ou perdu (voir Motif). */
	int32 Etat = 0; FString Motif; /** Le serveur a dit non. */ bool bRefus = false;
	/** Client : secondes depuis la derniere nouvelle du serveur. */
	double Silence(double Now) const;
	/** Envoie tout de suite ce qui attend, sans rien lire. */
	void Pousse();
	FMobaLien* Serveur() const { return Etat == 2 && Liens.Num() ? Liens[0].Get() : nullptr; }
	const TArray<TSharedPtr<FMobaLien>>& Tous() const { return Liens; }
	void Chasse(FMobaLien& L, const FString& Pourquoi);
	/** Au bout de ce silence, la liaison est perdue. */
	double Patience = 25;
	int32 Port() const { return MonPort; }

	/** Demande leur affiche aux serveurs du reseau local et aux adresses donnees. */
	void Cherche(const TArray<FString>& Adresses);
	TMap<FString, FMobaAffiche> Trouves;

private:
	enum EGenre : uint8 { Bonjour = 1, Temoin, Entre, Admis, Refus, Donnees, Adieux, QuiVive, Voici };
	bool Prise(int32 Port);
	void Envoie(const TArray<uint8>& O, const FInternetAddr& Vers);
	void DuRelais(const uint8* D, int32 N, double Now); void Annonce(double Now);
	void Lit(double Now); void Livre(const TSharedPtr<FMobaLien>& L);
	void Traite(const uint8* D, int32 N, const TSharedRef<FInternetAddr>& De, double Now);
	void Ecoule(FMobaLien& L, double Now);
	FSHAHash Marque(const FInternetAddr& De, uint64 Nonce, int64 Tranche) const;
	void Repond(EGenre G, uint64 Nonce, const FInternetAddr& Vers, const FString& Texte = FString(), uint64 Cle = 0);

	FSocket* S = nullptr; bool bServeur = false; int32 MonPort = 0;
	TArray<TSharedPtr<FMobaLien>> Liens;
	uint8 Secret[32] = {};
	// Client en route
	TArray<uint8> MonEntree; TFunction<TArray<uint8>(uint64, const FSHAHash&)> Presente; uint64 MonNonce = 0; FSHAHash MonTemoin; bool bTemoin = false; double Depart = 0, Relance = 0;
	TSharedPtr<FInternetAddr> Cible; TFuture<TSharedPtr<FInternetAddr>> Resout;
	// Relais : notre jeton de seize octets, son adresse, et depuis quand on lui parle
	TArray<uint8> JetonR; TSharedPtr<FInternetAddr> Relais; TFuture<TSharedPtr<FInternetAddr>> ResoutR; bool bRelais = false; double RelaisT = 0; int32 Inconnus = 0;
	// Recherche
	TMap<FString, double> Demandes; TArray<TFuture<TSharedPtr<FInternetAddr>>> AChercher; double DemandeT = 0; uint64 DemandeN = 0;
	// Freins contre les envois abusifs
	double SeauT = 0; int32 Seau = 0;
};
