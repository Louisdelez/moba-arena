// Le compte, vu du jeu : un fil vers le service, et tout ce qu'il raconte.
#include "MobaCentral.h"
#include "MobaArena.h"
#include "MobaCartes.h"
#include "MobaClient.h"
#include "MobaData.h"
#include "MobaEnLigne.h"
#include "MobaEpicube.h"
#include "MobaGameMode.h"
#include "MobaLangue.h"
#include "MobaMods.h"
#include "MobaReseau.h"
#include "MobaRunes.h"
#include "Engine/GameInstance.h"
#include "Engine/World.h"
#include "HAL/PlatformMisc.h"
#include "HAL/PlatformProcess.h"
#include "IWebSocket.h"
#include "Misc/CommandLine.h"
#include "Misc/ConfigCacheIni.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "Serialization/JsonWriter.h"
#include "WebSocketsModule.h"

namespace
{
	const TCHAR* SectC = TEXT("MobaArena.Compte");
	const TCHAR* Muet = TEXT("Le service ne répond pas");
	TWeakObjectPtr<UMobaCentral> LeMien;
	double Maintenant() { return FPlatformTime::Seconds(); }
}

// ================================================================= Lecture et ecriture
namespace MobaJ
{
	int64 E(const FMobaJ& O, const TCHAR* K, int64 Sinon) { double V = 0; return O.IsValid() && O->TryGetNumberField(FStringView(K), V) && FMath::Abs(V) < 9e15 ? (int64)V : Sinon; }
	int32 I(const FMobaJ& O, const TCHAR* K, int32 Sinon) { return (int32)FMath::Clamp<int64>(E(O, K, Sinon), MIN_int32, MAX_int32); }
	float R(const FMobaJ& O, const TCHAR* K, float Sinon) { double V = 0; return O.IsValid() && O->TryGetNumberField(FStringView(K), V) ? (float)V : Sinon; }
	FString T(const FMobaJ& O, const TCHAR* K) { FString V; if (O.IsValid()) { O->TryGetStringField(FStringView(K), V); } return V; }
	bool B(const FMobaJ& O, const TCHAR* K) { bool V = false; return O.IsValid() && O->TryGetBoolField(FStringView(K), V) && V; }
	FMobaJ O(const FMobaJ& P, const TCHAR* K) { const TSharedPtr<FJsonObject>* V = nullptr; return P.IsValid() && P->TryGetObjectField(FStringView(K), V) && V ? *V : FMobaJ(); }
	static const TArray<TSharedPtr<FJsonValue>>& Tab(const FMobaJ& P, const TCHAR* K) { static const TArray<TSharedPtr<FJsonValue>> Rien; const TArray<TSharedPtr<FJsonValue>>* V = nullptr; return P.IsValid() && P->TryGetArrayField(FStringView(K), V) && V ? *V : Rien; }
	TArray<FMobaJ> Os(const FMobaJ& P, const TCHAR* K) { TArray<FMobaJ> L; for (const TSharedPtr<FJsonValue>& V : Tab(P, K)) { const TSharedPtr<FJsonObject>* X = nullptr; if (V.IsValid() && V->TryGetObject(X) && X) { L.Add(*X); } } return L; }
	static TArray<int32> Nombres(const TArray<TSharedPtr<FJsonValue>>& T) { TArray<int32> L; for (const TSharedPtr<FJsonValue>& V : T) { double X = 0; if (V.IsValid() && V->TryGetNumber(X)) { L.Add((int32)FMath::Clamp(X, -2e9, 2e9)); } } return L; }
	TArray<int32> Is(const FMobaJ& P, const TCHAR* K) { return Nombres(Tab(P, K)); }
	TArray<TArray<int32>> Iss(const FMobaJ& P, const TCHAR* K) { TArray<TArray<int32>> L; for (const TSharedPtr<FJsonValue>& V : Tab(P, K)) { const TArray<TSharedPtr<FJsonValue>>* X = nullptr; if (V.IsValid() && V->TryGetArray(X) && X) { L.Add(Nombres(*X)); } } return L; }
	TArray<FString> Ts(const FMobaJ& P, const TCHAR* K) { TArray<FString> L; for (const TSharedPtr<FJsonValue>& V : Tab(P, K)) { FString X; if (V.IsValid() && V->TryGetString(X)) { L.Add(X); } } return L; }
	FMobaJ Lit(const FString& S) { FMobaJ J; const TSharedRef<TJsonReader<>> R = TJsonReaderFactory<>::Create(S); return FJsonSerializer::Deserialize(R, J) ? J : FMobaJ(); }
	FString Ecrit(const FMobaJ& P) { FString S; if (P.IsValid()) { const TSharedRef<TJsonWriter<TCHAR, TCondensedJsonPrintPolicy<TCHAR>>> W = TJsonWriterFactory<TCHAR, TCondensedJsonPrintPolicy<TCHAR>>::Create(&S); FJsonSerializer::Serialize(P.ToSharedRef(), W); } return S; }
	TArray<uint8> Octets(const FString& S) { TArray<uint8> O; if (S.Len() != 32) { return O; } for (TCHAR C : S) { if (!FChar::IsHexDigit(C)) { return O; } } O.SetNumZeroed(16); HexToBytes(S, O.GetData()); return O; }
}
FMobaEnvoi::FMobaEnvoi(const TCHAR* Quoi) : J(MakeShared<FJsonObject>()) { S(TEXT("t"), Quoi); }
FMobaEnvoi& FMobaEnvoi::N(const TCHAR* K, double V) { J->SetField(FStringView(K), MakeShared<FJsonValueNumber>(V)); return *this; }
FMobaEnvoi& FMobaEnvoi::S(const TCHAR* K, const FString& V) { J->SetField(FStringView(K), MakeShared<FJsonValueString>(V)); return *this; }
FMobaEnvoi& FMobaEnvoi::B(const TCHAR* K, bool V) { J->SetField(FStringView(K), MakeShared<FJsonValueBoolean>(V)); return *this; }
FMobaEnvoi& FMobaEnvoi::L(const TCHAR* K, const TArray<int64>& V) { TArray<TSharedPtr<FJsonValue>> A; for (int64 X : V) { A.Add(MakeShared<FJsonValueNumber>((double)X)); } J->SetField(FStringView(K), MakeShared<FJsonValueArray>(A)); return *this; }
FMobaEnvoi& FMobaEnvoi::Ls(const TCHAR* K, const TArray<FString>& V) { TArray<TSharedPtr<FJsonValue>> A; for (const FString& X : V) { A.Add(MakeShared<FJsonValueString>(X)); } J->SetField(FStringView(K), MakeShared<FJsonValueArray>(A)); return *this; }
FMobaEnvoi& FMobaEnvoi::O(const TCHAR* K, const FMobaJ& V) { J->SetField(FStringView(K), MakeShared<FJsonValueObject>(V)); return *this; }
FMobaEnvoi& FMobaEnvoi::Os(const TCHAR* K, const TArray<FMobaJ>& V) { TArray<TSharedPtr<FJsonValue>> A; for (const FMobaJ& X : V) { A.Add(MakeShared<FJsonValueObject>(X)); } J->SetField(FStringView(K), MakeShared<FJsonValueArray>(A)); return *this; }

// ================================================================= Le fil
FMobaFil::~FMobaFil() { Ferme(); }
void FMobaFil::Lache()
{
	// Les annonces en retard de l'ancien fil tombent dans une boite que plus personne n'ouvre
	Boite = nullptr; if (W.IsValid()) { const TSharedPtr<IWebSocket> V = W; W = nullptr; V->OnConnected().Clear(); V->OnConnectionError().Clear(); V->OnClosed().Clear(); V->OnMessage().Clear(); V->Close(); }
}
void FMobaFil::Ouvre(const FString& Url) { Vers = Url; bVeut = true; Retente = 0; Echecs = 0; }
void FMobaFil::Ferme() { bVeut = bOuvert = false; Lache(); }
void FMobaFil::Tente(double Now)
{
	Lache(); Debut = Now; Boite = MakeShared<FBoite>(); W = FWebSocketsModule::Get().CreateWebSocket(Vers, FString()); if (!W.IsValid()) { Boite->bNon = true; return; } const TWeakPtr<FBoite> F = Boite;
	W->OnConnected().AddLambda([F]() { if (const TSharedPtr<FBoite> P = F.Pin()) { P->bOui = true; } });
	W->OnConnectionError().AddLambda([F](const FString&) { if (const TSharedPtr<FBoite> P = F.Pin()) { P->bNon = true; } });
	W->OnClosed().AddLambda([F](int32, const FString&, bool) { if (const TSharedPtr<FBoite> P = F.Pin()) { P->bNon = true; } });
	W->OnMessage().AddLambda([F](const FString& M) { if (const TSharedPtr<FBoite> P = F.Pin()) { P->M.Add(M); } });
	W->Connect();
}
void FMobaFil::Passe(double Now)
{
	if (!bVeut) { return; } if (!W.IsValid()) { if (Now >= Retente) { Tente(Now); } return; }
	const TSharedPtr<FBoite> P = Boite; if (!P.IsValid()) { return; }
	if (P->bOui && !bOuvert) { bOuvert = true; Echecs = 0; if (Branche) { Branche(); } }
	const TArray<FString> L = MoveTemp(P->M); P->M.Reset(); for (const FString& M : L) { const FMobaJ J = MobaJ::Lit(M); if (J.IsValid() && Recu) { Recu(J); } if (Boite != P) { return; } }
	if (P->bNon || (!bOuvert && Now - Debut > 12))
	{
		const bool bEtait = bOuvert; bOuvert = false; Lache(); ++Echecs; Retente = Now + FMath::Min(15.0, 0.6 * FMath::Pow(1.7, FMath::Min(Echecs, 8))) * FMath::FRandRange(0.8f, 1.2f); if (bEtait && Coupe) { Coupe(); }
	}
}
void FMobaFil::Dit(const FMobaEnvoi& E) { if (bOuvert && W.IsValid()) { W->Send(MobaJ::Ecrit(E.J)); } }

// ================================================================= Ce que racontent les messages
const TCHAR* FMobaRang::NomPalier(int32 P) { static const TCHAR* N[10] = { TEXT("Fer"), TEXT("Bronze"), TEXT("Argent"), TEXT("Or"), TEXT("Platine"), TEXT("Émeraude"), TEXT("Diamant"), TEXT("Maître"), TEXT("Grand Maître"), TEXT("Challenger") }; return P < 0 ? TEXT("Non classé") : N[FMath::Min(P, 9)]; }
FString FMobaRang::Nom() const { static const TCHAR* D[5] = { TEXT(""), TEXT(" I"), TEXT(" II"), TEXT(" III"), TEXT(" IV") }; return Palier < 0 || Palier > 6 ? FString(NomPalier(Palier)) : MobaLangue::Tr(NomPalier(Palier)) + D[FMath::Clamp(Division, 0, 4)]; }
FLinearColor FMobaRang::Teinte(int32 P) { static const uint32 C[10] = { 0x8A817C, 0xB9744A, 0xAFBECB, 0xE8B850, 0x55C2B8, 0x3FC274, 0x79A8F5, 0xBE78EC, 0xEE5A4E, 0xF6DE95 }; const uint32 V = P < 0 ? 0x8B98A5 : C[FMath::Min(P, 9)]; return FLinearColor(FColor((V >> 16) & 255, (V >> 8) & 255, V & 255)); }
void FMobaRang::Lit(const FMobaJ& J) { Palier = MobaJ::I(J, TEXT("palier"), -1); Division = MobaJ::I(J, TEXT("division"), 4); LP = MobaJ::I(J, TEXT("lp")); Placements = MobaJ::I(J, TEXT("placements")); Victoires = MobaJ::I(J, TEXT("victoires")); Defaites = MobaJ::I(J, TEXT("defaites")); }
void FMobaMaitrise::Lit(const FMobaJ& J) { Hero = MobaJ::I(J, TEXT("hero")); Points = MobaJ::E(J, TEXT("points")); Niveau = MobaJ::I(J, TEXT("niveau"), 1); Marques = MobaJ::I(J, TEXT("marques")); De = MobaJ::E(J, TEXT("de")); Vers = MobaJ::E(J, TEXT("vers"), 1); MarquesVers = MobaJ::I(J, TEXT("marques_vers")); Meilleure = MobaJ::T(J, TEXT("meilleure")); Jouees = MobaJ::I(J, TEXT("jouees")); Gagnees = MobaJ::I(J, TEXT("gagnees")); }
void FMobaPersonne::Lit(const FMobaJ& J) { Id = MobaJ::E(J, TEXT("id")); Pseudo = MobaJ::T(J, TEXT("pseudo")); Icone = FMath::Clamp(MobaJ::I(J, TEXT("icone")), 0, FMobaProfil::NbIcones - 1); Niveau = MobaJ::I(J, TEXT("niveau"), 1); }
void FMobaAmi::Lit(const FMobaJ& J) { FMobaPersonne::Lit(J); Statut = MobaJ::T(J, TEXT("statut")); Dossier = MobaJ::T(J, TEXT("dossier")); Note = MobaJ::T(J, TEXT("note")); Etat = MobaJ::T(J, TEXT("etat")); File = MobaJ::T(J, TEXT("file")); R.Lit(J); Depuis = MobaJ::E(J, TEXT("depuis")); Vu = MobaJ::E(J, TEXT("vu")); Groupe = MobaJ::E(J, TEXT("groupe")); Serveur = MobaJ::E(J, TEXT("serveur")); Membres = MobaJ::I(J, TEXT("membres")); }
void FMobaMot::Lit(const FMobaJ& J) { Id = MobaJ::E(J, TEXT("id")); De = MobaJ::E(J, TEXT("de")); Vers = MobaJ::E(J, TEXT("vers")); Quand = MobaJ::E(J, TEXT("quand")); Qui = MobaJ::T(J, TEXT("pseudo")); Texte = MobaJ::T(J, TEXT("texte")); }
int32 FMobaFile::IdxCarte() const { return FMath::Max(0, Moba::CarteDeNom(Carte)); }
const TCHAR* FMobaFile::NomGenre() const { return Genre == TEXT("rapide") ? (Id == TEXT("pont_duel") ? TEXT("Duel") : TEXT("Partie rapide")) : Genre == TEXT("draft") ? TEXT("Draft") : Genre == TEXT("classee") ? TEXT("Classée") : Genre == TEXT("hasard") ? TEXT("Tirés au sort") : TEXT("Monde ouvert"); }
void FMobaPartieVue::Lit(const FMobaJ& J)
{
	Partie = MobaJ::E(J, TEXT("partie")); Fin = MobaJ::E(J, TEXT("fin")); File = MobaJ::T(J, TEXT("file")); Note = MobaJ::T(J, TEXT("note")); Duree = MobaJ::I(J, TEXT("duree")); Hero = FMath::Clamp(MobaJ::I(J, TEXT("hero")), 0, FMobaProfil::NbHeros - 1); K = MobaJ::I(J, TEXT("k")); D = MobaJ::I(J, TEXT("d")); A = MobaJ::I(J, TEXT("a")); CS = MobaJ::I(J, TEXT("cs")); Or = MobaJ::I(J, TEXT("or")); Niveau = MobaJ::I(J, TEXT("niveau")); Place = MobaJ::I(J, TEXT("place")); LP = MobaJ::I(J, TEXT("lp")); bGagne = MobaJ::B(J, TEXT("gagne")); bAbandon = MobaJ::B(J, TEXT("abandon"));
	Objets = MobaJ::Is(J, TEXT("objets")); Objets.RemoveAll([](int32 X) { return X < 0 || X >= MobaMods::Objets0(); });
}
void FMobaBilan::Lit(const FMobaJ& J)
{
	Partie = MobaJ::E(J, TEXT("partie")); File = MobaJ::T(J, TEXT("file")); Carte = MobaJ::T(J, TEXT("carte")); Note = MobaJ::T(J, TEXT("note")); bGagne = MobaJ::B(J, TEXT("gagne")); bAbandon = MobaJ::B(J, TEXT("abandon")); bSolo = MobaJ::B(J, TEXT("solo")); Duree = MobaJ::I(J, TEXT("duree")); XP = MobaJ::I(J, TEXT("xp")); Essence = MobaJ::I(J, TEXT("essence")); Niveaux = MobaJ::I(J, TEXT("niveaux")); Maitrise = MobaJ::I(J, TEXT("maitrise")); MaitriseNiveaux = MobaJ::I(J, TEXT("maitrise_niveaux")); Votes = MobaJ::I(J, TEXT("votes")); LP = MobaJ::I(J, TEXT("lp"));
	if (const FMobaJ C = MobaJ::O(J, TEXT("champion"))) { Champion.Lit(C); } const FMobaJ A1 = MobaJ::O(J, TEXT("avant")), A2 = MobaJ::O(J, TEXT("apres")); bClassee = A1.IsValid() && A2.IsValid(); if (bClassee) { Avant.Lit(A1); Apres.Lit(A2); } if (const FMobaJ S = MobaJ::O(J, TEXT("sanction"))) { Minutes = MobaJ::I(S, TEXT("minutes")); Parties = MobaJ::I(S, TEXT("parties")); Secondes = MobaJ::I(S, TEXT("secondes")); }
	for (const FMobaJ& X : MobaJ::Os(J, TEXT("avec"))) { FAvec V; V.Lit(X); V.Equipe = MobaJ::I(X, TEXT("equipe")); V.Hero = MobaJ::I(X, TEXT("hero"), -1); V.Groupe = MobaJ::E(X, TEXT("groupe")); Avec.Add(V); }
}
void FMobaSelection::Lit(const FMobaJ& J)
{
	const int32 Nh = Moba::Heroes().Num(); auto H = [Nh](const FMobaJ& X, const TCHAR* K) { const int32 V = MobaJ::I(X, K, -1); return V >= 0 && V < Nh ? V : -1; }; auto Hs = [Nh](TArray<int32> L) { L.RemoveAll([Nh](int32 V) { return V < -1 || V >= Nh; }); return L; };
	Partie = MobaJ::E(J, TEXT("partie")); File = MobaJ::T(J, TEXT("file")); Carte = MobaJ::T(J, TEXT("carte")); Genre = MobaJ::T(J, TEXT("genre")); Phase = MobaJ::T(J, TEXT("phase")); Fin = Maintenant() + MobaJ::I(J, TEXT("reste")) / 1000.0; Duree = FMath::Max(1.f, MobaJ::I(J, TEXT("duree")) / 1000.f); Moi = MobaJ::I(J, TEXT("moi")); TourI = MobaJ::I(J, TEXT("tour_i")); Places = MobaJ::I(J, TEXT("places")); Personnes = MobaJ::I(J, TEXT("personnes")); Tour = MobaJ::Is(J, TEXT("tour")); Pris = Hs(MobaJ::Is(J, TEXT("pris"))); Banc = Hs(MobaJ::Is(J, TEXT("banc")));
	const TArray<TArray<int32>> Bs = MobaJ::Iss(J, TEXT("bans")); for (int32 e = 0; e < 2; ++e) { Bans[e] = Bs.IsValidIndex(e) ? Hs(Bs[e]) : TArray<int32>(); } Echanges.Reset(); for (const TArray<int32>& X : MobaJ::Iss(J, TEXT("echanges"))) { if (X.Num() == 2) { Echanges.Add(FIntPoint(X[0], X[1])); } } Tours.Reset(); for (const FMobaJ& X : MobaJ::Os(J, TEXT("tours"))) { Tours.Add(FIntPoint(MobaJ::I(X, TEXT("Equipe")), MobaJ::I(X, TEXT("Nombre")))); }
	S.Reset();
	for (const FMobaJ& X : MobaJ::Os(J, TEXT("sieges")))
	{
		FSiege Q; Q.Num = MobaJ::I(X, TEXT("siege")); Q.Equipe = MobaJ::I(X, TEXT("equipe")); Q.Poste = FMath::Clamp(MobaJ::I(X, TEXT("poste"), -1), -1, 4); Q.Hero = H(X, TEXT("hero")); Q.Vise = H(X, TEXT("vise")); Q.Ban = H(X, TEXT("ban")); Q.Chroma = FMath::Clamp(MobaJ::I(X, TEXT("chroma")), 0, 6); Q.Icone = FMath::Clamp(MobaJ::I(X, TEXT("icone")), 0, FMobaProfil::NbIcones - 1); Q.Relances = MobaJ::I(X, TEXT("relances")); Q.Pseudo = MobaJ::T(X, TEXT("pseudo")); Q.bOrdi = MobaJ::B(X, TEXT("ordi")); Q.bVerrou = MobaJ::B(X, TEXT("verrou")); Q.bBanOk = MobaJ::B(X, TEXT("ban_ok")); Q.bAbsent = MobaJ::B(X, TEXT("absent"));
		const TArray<int32> So = MobaJ::Is(X, TEXT("sorts")); for (int32 i = 0; i < 2 && i < So.Num(); ++i) { Q.Sorts[i] = FMath::Clamp(So[i], 0, Moba::Invocateurs().Num() - 1); } S.Add(Q);
	}
}
void FMobaVa::Lit(const FMobaJ& J, const FString& Relais_) { Serveur = MobaJ::E(J, TEXT("serveur")); Partie = MobaJ::E(J, TEXT("partie")); Nom = MobaJ::T(J, TEXT("nom")); Carte = MobaJ::T(J, TEXT("carte")); File = MobaJ::T(J, TEXT("file")); Siege = MobaJ::I(J, TEXT("siege"), -1); Jeton = MobaJ::Octets(MobaJ::T(J, TEXT("jeton"))); Manche = MobaJ::E(J, TEXT("manche")); Relais = Relais_; }

// ================================================================= Naissance
UMobaCentral* UMobaCentral::Get(const UObject* Ctx) { const UWorld* W = Ctx ? Ctx->GetWorld() : nullptr; UGameInstance* I = W ? W->GetGameInstance() : nullptr; return I ? I->GetSubsystem<UMobaCentral>() : nullptr; }
UMobaCentral* UMobaCentral::Moi() { UMobaCentral* C = LeMien.Get(); return C && C->bActif ? C : nullptr; }
FString UMobaCentral::Adresse()
{
	static FString A; if (!A.IsEmpty()) { return A; } FString V;
	if (!FParse::Value(FCommandLine::Get(), TEXT("MobaCentral="), V))
	{
		for (const FString& D : { FPaths::LaunchDir(), FPaths::ProjectDir(), FPaths::ProjectDir() / TEXT("..") }) { if (FFileHelper::LoadFileToString(V, *(D / TEXT("service.txt")))) { TArray<FString> L; V.ParseIntoArrayLines(L); V.Reset(); for (const FString& X : L) { const FString Y = X.TrimStartAndEnd(); if (!Y.IsEmpty() && !Y.StartsWith(TEXT("#"))) { V = Y; break; } } if (!V.IsEmpty()) { break; } } }
		if (V.IsEmpty()) { GConfig->GetString(TEXT("MobaArena.Service"), TEXT("Adresse"), V, GGameIni); }
	}
	V = V.TrimStartAndEnd().TrimQuotes(); if (V.IsEmpty()) { V = TEXT("ws://127.0.0.1:7790"); } if (!V.Contains(TEXT("://"))) { V = (Hote(TEXT("ws://") + V).StartsWith(TEXT("127.")) ? TEXT("ws://") : TEXT("wss://")) + V; } while (V.EndsWith(TEXT("/"))) { V.LeftChopInline(1); } A = V; return A;
}
FString UMobaCentral::Hote(const FString& Url) { FString H = Url, G, D; if (H.Split(TEXT("://"), &G, &D)) { H = D; } if (H.Split(TEXT("/"), &G, &D)) { H = G; } if (H.Split(TEXT(":"), &G, &D)) { H = G; } return H; }
FString UMobaCentral::OuRelais(const FMobaJ& M, const FString& Url) { FString H = MobaJ::T(M, TEXT("adresse_relais")); if (H.IsEmpty()) { H = Hote(Url.IsEmpty() ? Adresse() : Url); } if (H == TEXT("localhost")) { H = TEXT("127.0.0.1"); } return FString::Printf(TEXT("%s:%d"), *H, MobaJ::I(M, TEXT("relais"), 7790)); }

void UMobaCentral::Initialize(FSubsystemCollectionBase& C)
{
	Super::Initialize(C); const FString L = FCommandLine::Get(); if (Moba::Serveur() || L.Contains(TEXT("-MobaServeur")) || IsRunningCommandlet() || (Moba::Essai() && !L.Contains(TEXT("MobaCompte=")))) { return; }
	bActif = true; LeMien = this; const FString Ou = Adresse(), H = Hote(Ou); bLocal = H == TEXT("localhost") || H.StartsWith(TEXT("127."));
	if (!Moba::Essai()) { GConfig->GetString(SectC, TEXT("Jeton"), Jeton, GGameUserSettingsIni); GConfig->GetString(SectC, TEXT("Identifiant"), Dernier, GGameUserSettingsIni); GConfig->GetBool(SectC, TEXT("Heberge"), bHeberge, GGameUserSettingsIni); } bEpicube = !bLocal; bHub = MobaEpicube::Pret(); if (bHub && bEpicube) { Jeton.Reset(); }      // Epicube Hub dit qui joue : pas la session d'une autre fois
	Fil.Branche = [this]() { if (!Jeton.IsEmpty() && !bAilleurs) { if (Etat != EMobaCompte::Dedans) { Etat = EMobaCompte::Attente; } Ouvre(FMobaEnvoi(TEXT("reprend")).S(TEXT("jeton"), Jeton)); } else if (Etat != EMobaCompte::Dedans) { Etat = EMobaCompte::Porte; } };
	Fil.Coupe = [this]() { bSalue = false; Defi.Reset(); for (const TPair<int64, FDemande>& D : TMap<int64, FDemande>(MoveTemp(EnRoute))) { if (D.Value.S) { D.Value.S(nullptr, Muet); } } EnRoute.Reset(); if (Etat != EMobaCompte::Dedans) { Etat = EMobaCompte::Hors; } };
	Fil.Recu = [this](const FMobaJ& M) { Message(M); };
	// Un mot de passe ne voyage en clair que sur cette machine ou chez soi
	const bool bChezSoi = bLocal || H.StartsWith(TEXT("192.168.")) || H.StartsWith(TEXT("10.")); if (Ou.StartsWith(TEXT("ws://")) && !bChezSoi) { Souci = TEXT("L’adresse du service n’est pas protégée : elle doit commencer par wss://"); bActif = true; return; }
	Fil.Ouvre(Ou + TEXT("/jeu"));
}
void UMobaCentral::Deinitialize() { if (PrefsT > 0) { EcritPrefs(); } if (PartieIci && Bilan.Partie != PartieIci && EnLien()) { Fil.Dit(FMobaEnvoi(TEXT("quitte_partie")).N(TEXT("partie"), (double)PartieIci)); } Fil.Ferme(); if (LeMien.Get() == this) { LeMien = nullptr; } bActif = false; Super::Deinitialize(); }

/** Le service de cette machine : lance sans fenetre s'il ne repond pas ; il s'arrete seul quand plus personne ne s'en sert. */
void UMobaCentral::LanceLocal()
{
	bLance = true; if (!bLocal || !Adresse().EndsWith(TEXT(":7790")) || FParse::Param(FCommandLine::Get(), TEXT("MobaSansService"))) { return; }
	for (const FString& D : { FPaths::ProjectDir() / TEXT("Central"), FPaths::LaunchDir() / TEXT("Central"), FPaths::ProjectDir() / TEXT("../Central"), FPaths::ProjectDir() / TEXT("../../Central") })
	{
		const FString E = FPaths::ConvertRelativePathToFull(D / TEXT("central.exe")); if (!FPaths::FileExists(E)) { continue; }
		FProcHandle P = FPlatformProcess::CreateProc(*E, TEXT("local -seul"), true, true, true, nullptr, 0, *FPaths::GetPath(E), nullptr); UE_LOG(LogMoba, Display, TEXT("COMPTE service local lance : %s"), P.IsValid() ? TEXT("oui") : TEXT("non")); FPlatformProcess::CloseProc(P); return;
	}
}

void UMobaCentral::Tick(float Dt)
{
	const double Now = Maintenant(); Fil.Passe(Now); if (Fil.Echecs >= 1 && !bLance && !Fil.Relie()) { LanceLocal(); }
	TArray<int64> Tard; for (const TPair<int64, FDemande>& D : EnRoute) { if (Now - D.Value.T > 20) { Tard.Add(D.Key); } } for (int64 N : Tard) { Repond(N, nullptr, Muet); }
	Avis.RemoveAll([Now](const FAvis& A) { return Now - A.Quand > 9; }); Invitations.RemoveAll([Now](const FMobaInvitation& A) { return Now > A.Fin; });
	if (PrefsT > 0 && EnLien() && (PrefsT -= Dt) <= 0) { EcritPrefs(); }
	// Une partie contre l'ordinateur laissee en route : le service n'attend plus sa fin
	if (bSolo && Now - SoloT > 3) { SoloT = Now; const AMobaGameMode* G = AMobaGameMode::Get(GetGameInstance()); if (G && G->Phase == EMobaPhase::Select && !G->Loading()) { SoloFin(FMobaEnvoi(TEXT("solo_fin")).B(TEXT("oui"), false)); } }
	else if (!bSolo && Now - SoloT > 3)      // une partie commencee avant que le service ne reponde compte a partir de maintenant
	{
		SoloT = Now; const AMobaGameMode* G = AMobaGameMode::Get(GetGameInstance()); const UMobaEnLigne* L = UMobaEnLigne::Get(this); if (G && G->Phase == EMobaPhase::Select && !G->Loading()) { bSoloDit = false; } else if (G && !bSoloDit && EnLien() && G->Phase == EMobaPhase::Playing && !(L && L->EnLigne())) { SoloDebut(UMobaEnLigne::NomCarte(Moba::CarteIci())); }
	}
	if (RetourT > 0 && Now > RetourT && EnLien()) { RetourT = 0; if (EnCours.Partie) { Revient(); } }
	if (Moba::Essai()) { Essai(Dt); }
}

// ================================================================= Demandes
void UMobaCentral::Ouvre(const FMobaEnvoi& E, const TCHAR* SiMail) { FMobaEnvoi M = E; M.S(TEXT("version"), FString::FromInt(FMobaPrise::Version)); Info.Reset(); Dit(M, [this, SiMail](const FMobaJ& R, const FString& Non) {
	if (!Non.IsEmpty()) { if (Non == Muet) { return; } const bool bEtait = Etat == EMobaCompte::Dedans; if (bEtait) { Vide(); } const bool bVieux = !Jeton.IsEmpty(); Etat = Fil.Relie() ? EMobaCompte::Porte : EMobaCompte::Hors; Jeton.Reset(); if (bEpicube && bVieux && bHub && Fil.Relie()) { EntreEpicube(); return; } Souci = Non; const bool bGardee = bHub; bHub = false; if (!Moba::Essai() && !bGardee) { GConfig->RemoveKey(SectC, TEXT("Jeton"), GGameUserSettingsIni); GConfig->Flush(false, GGameUserSettingsIni); } return; }
	Souci.Reset(); if (MobaJ::B(R, TEXT("attend"))) { Etat = Fil.Relie() ? EMobaCompte::Porte : EMobaCompte::Hors; Info = SiMail; return; } Jeton = MobaJ::T(R, TEXT("jeton")); const FString S = MobaJ::T(R, TEXT("secours")); if (!S.IsEmpty()) { CodeSecours = S; }
	if (!Moba::Essai() && !bHub) { if (bGarde) { GConfig->SetString(SectC, TEXT("Jeton"), *Jeton, GGameUserSettingsIni); } else { GConfig->RemoveKey(SectC, TEXT("Jeton"), GGameUserSettingsIni); } GConfig->SetString(SectC, TEXT("Identifiant"), *Dernier, GGameUserSettingsIni); GConfig->Flush(false, GGameUserSettingsIni); } }); }
void UMobaCentral::Dit(FMobaEnvoi E, FSuite Suite)
{
	if (!Fil.Relie()) { if (Suite) { Suite(nullptr, Muet); } else { Avise(Muet, 4); } return; }
	const int64 N = Prochain++; E.N(TEXT("n"), (double)N); FDemande& D = EnRoute.Add(N); D.S = MoveTemp(Suite); D.T = Maintenant(); Fil.Dit(E);
}
void UMobaCentral::Repond(int64 N, const FMobaJ& M, const FString& Non) { FDemande D; if (!EnRoute.RemoveAndCopyValue(N, D)) { return; } if (D.S) { D.S(M, Non); } else if (!Non.IsEmpty()) { Avise(Non, 4); } }
void UMobaCentral::Avise(const FString& T, int32 Genre, int64 Qui) { if (T.IsEmpty()) { return; } Avis.RemoveAll([&](const FAvis& A) { return A.T == T || (Qui && A.Qui == Qui && A.Genre == Genre); }); FAvis A; A.T = T; A.Quand = Maintenant(); A.Genre = Genre; A.Qui = Qui; Avis.Add(A); while (Avis.Num() > 4) { Avis.RemoveAt(0); } ++Nouvelle; if (Genre == 1 || Genre == 2) { Moba::Sound2D(this, Genre == 1 ? TEXT("U_ami") : TEXT("U_message"), 0.45f); } }

void UMobaCentral::EntreEpicube() { if (!bHub || Defi.IsEmpty()) { return; } bAilleurs = false; Etat = EMobaCompte::Attente; Souci.Reset(); Ouvre(FMobaEnvoi(TEXT("epicube")).S(TEXT("jeton"), MobaEpicube::Jeton()).S(TEXT("preuve"), MobaEpicube::Preuve(Hote(Adresse()), Defi))); }
void UMobaCentral::Inscrit(const FString& Ident, const FString& Ps, const FString& Mdp) { Dernier = Ident.TrimStartAndEnd().ToLower(); bAilleurs = bHub = false; Etat = EMobaCompte::Attente; Souci.Reset(); Ouvre(FMobaEnvoi(TEXT("inscrit")).S(TEXT("identifiant"), Dernier).S(TEXT("pseudo"), Ps.TrimStartAndEnd()).S(TEXT("mdp"), Mdp), TEXT("Ouvrez l’e-mail reçu pour confirmer votre adresse, puis connectez-vous")); }
void UMobaCentral::Connecte(const FString& Ident, const FString& Mdp) { Dernier = Ident.TrimStartAndEnd().ToLower(); bAilleurs = bHub = false; Etat = EMobaCompte::Attente; Souci.Reset(); Ouvre(FMobaEnvoi(TEXT("connecte")).S(TEXT("identifiant"), Dernier).S(TEXT("mdp"), Mdp)); }
void UMobaCentral::Secours(const FString& Ident, const FString& Code, const FString& Neuf) { Dernier = Ident.TrimStartAndEnd().ToLower(); bAilleurs = bHub = false; Etat = EMobaCompte::Attente; Souci.Reset(); Ouvre(FMobaEnvoi(TEXT("secours")).S(TEXT("identifiant"), Dernier).S(TEXT("code"), Code).S(TEXT("neuf"), Neuf), TEXT("Un e-mail vient de partir : son lien permet de choisir un nouveau mot de passe")); }
void UMobaCentral::Deconnecte()
{
	if (PrefsT > 0) { EcritPrefs(); } Fil.Dit(FMobaEnvoi(TEXT("deconnecte"))); Jeton.Reset(); bHub = false; if (!Moba::Essai()) { GConfig->RemoveKey(SectC, TEXT("Jeton"), GGameUserSettingsIni); GConfig->Flush(false, GGameUserSettingsIni); }
	Vide(); Souci.Reset(); Etat = Fil.Relie() ? EMobaCompte::Porte : EMobaCompte::Hors; if (UMobaEnLigne* L = UMobaEnLigne::Get(this); L && L->EnLigne()) { L->Quitte(); }
}
void UMobaCentral::Vide()
{
	Id = 0; Pseudo.Reset(); Statut.Reset(); Amis.Reset(); Demandes.Reset(); Envoyees.Reset(); Bloques.Reset(); Dossiers.Reset(); Fils.Reset(); FilsLus.Reset(); NonLus.Reset(); Maitrises.Reset(); Groupe = {}; GroupeDit.Reset(); ChoixDit.Reset(); Invitations.Reset(); Appeles.Reset(); Cherche = {}; Appel = {}; Choix = {}; EnCours = {}; Bilan = {}; bChargement = bSolo = bVersGroupe = false; PartieIci = Manche = 0; Histo.Reset(); bHisto = bHistoFin = false; Tableau.Reset(); TableauQui = -1; Serveurs.Reset(); Vue = {}; PrefsT = 0; PrefsDites.Reset(); BloqueFin = 0; ++Nouvelle;
}

// ================================================================= Nouvelles du service
void UMobaCentral::Message(const FMobaJ& M)
{
	const FString T = MobaJ::T(M, TEXT("t")); const double Now = Maintenant(); ++Nouvelle; UMobaEnLigne* L = UMobaEnLigne::Get(this);
	if (T == TEXT("r")) { Repond(MobaJ::E(M, TEXT("n")), M, MobaJ::T(M, TEXT("non"))); return; }
	if (T == TEXT("salut")) { Files.Reset(); for (const FMobaJ& X : MobaJ::Os(M, TEXT("files"))) { FMobaFile F; F.Id = MobaJ::T(X, TEXT("id")); F.Carte = MobaJ::T(X, TEXT("carte")); F.Genre = MobaJ::T(X, TEXT("genre")); F.Equipe = MobaJ::I(X, TEXT("equipe")); F.Equipes = MobaJ::I(X, TEXT("equipes")); F.GroupeMax = MobaJ::I(X, TEXT("groupe_max"), 1); F.bPostes = MobaJ::B(X, TEXT("postes")); F.Niveau = MobaJ::I(X, TEXT("niveau"), 1); if (Moba::CarteDeNom(F.Carte) >= 0) { Files.Add(F); } } bSalue = true; bEpicube = MobaJ::B(M, TEXT("epicube")); Defi = MobaJ::T(M, TEXT("defi")); if (bEpicube && bHub && Jeton.IsEmpty() && !bAilleurs && Etat != EMobaCompte::Dedans) { EntreEpicube(); } return; }
	if (T == TEXT("bienvenue")) { Bienvenue(M); return; }
	if (T == TEXT("ailleurs")) { bAilleurs = true; bHub = false; Jeton.Reset(); Vide(); Etat = EMobaCompte::Hors; Souci = TEXT("Votre compte vient d’être ouvert sur une autre machine"); if (L && L->EnLigne()) { L->Quitte(); } return; }
	if (Etat != EMobaCompte::Dedans) { return; }
	if (T == TEXT("profil")) { Profil(MobaJ::O(M, TEXT("profil"))); return; }

	// Amis
	if (T == TEXT("ami")) { FMobaAmi A; A.Lit(MobaJ::O(M, TEXT("ami"))); Demandes.RemoveAll([&](const FMobaPersonne& X) { return X.Id == A.Id; }); Envoyees.RemoveAll([&](const FMobaPersonne& X) { return X.Id == A.Id; }); if (FMobaAmi* V = Amis.FindByPredicate([&](const FMobaAmi& X) { return X.Id == A.Id; })) { *V = A; } else { Amis.Add(A); if (MobaJ::B(M, TEXT("neuf"))) { Avise(FString::Printf(TEXT("%s fait maintenant partie de vos amis"), *MobaLangue::Nom(A.Pseudo)), 1, A.Id); } } return; }
	if (T == TEXT("ami_parti")) { const int64 A = MobaJ::E(M, TEXT("id")); Amis.RemoveAll([A](const FMobaAmi& X) { return X.Id == A; }); return; }
	if (T == TEXT("demande")) { FMobaPersonne P; P.Lit(MobaJ::O(M, TEXT("de"))); if (!Demandes.ContainsByPredicate([&](const FMobaPersonne& X) { return X.Id == P.Id; })) { Demandes.Add(P); } Avise(FString::Printf(TEXT("%s vous demande en ami"), *MobaLangue::Nom(P.Pseudo)), 1, P.Id); return; }
	if (T == TEXT("dossiers")) { Dossiers = MobaJ::Ts(M, TEXT("dossiers")); return; }
	if (T == TEXT("bloques")) { Bloques.Reset(); for (const FMobaJ& X : MobaJ::Os(M, TEXT("bloques"))) { FMobaPersonne P; P.Lit(X); Bloques.Add(P); } return; }
	if (T == TEXT("message"))
	{
		FMobaMot X; X.Lit(M); const int64 A = X.De == Id ? X.Vers : X.De; TArray<FMobaMot>& F = Fils.FindOrAdd(A); if (!F.ContainsByPredicate([&](const FMobaMot& Y) { return Y.Id == X.Id; })) { F.Add(X); } while (F.Num() > 400) { F.RemoveAt(0); }
		if (X.De != Id) { MotDe = A; ++NonLus.FindOrAdd(A); const FMobaAmi* P = Ami(A); Avise(FString::Printf(TEXT("%s : %s"), *MobaLangue::Nom(P ? P->Pseudo : FString(TEXT("Message"))), *MobaLangue::Nom(X.Texte.Left(80))), 2, A); } return;
	}
	if (T == TEXT("honore")) { Avise(FString::Printf(TEXT("%s vous a rendu honneur"), *MobaLangue::Nom(MobaJ::T(M, TEXT("de")))), 1); return; }

	// Groupe et recherche
	if (T == TEXT("groupe"))
	{
		const int64 Av = Groupe.Id; Groupe = {}; Groupe.Id = MobaJ::E(M, TEXT("id")); Groupe.Chef = MobaJ::E(M, TEXT("chef")); Groupe.File = MobaJ::T(M, TEXT("file")); Groupe.Souci = MobaJ::T(M, TEXT("souci")); Groupe.bCherche = MobaJ::B(M, TEXT("cherche"));
		for (const FMobaJ& X : MobaJ::Os(M, TEXT("membres"))) { FMobaMembre P; P.Lit(X); const TArray<int32> Po = MobaJ::Is(X, TEXT("postes")); for (int32 i = 0; i < 2; ++i) { P.Postes[i] = Po.IsValidIndex(i) ? FMath::Clamp(Po[i], -1, 5) : -1; } P.bHeberge = MobaJ::B(X, TEXT("heberge")); P.Honneur = MobaJ::I(X, TEXT("honneur"), 3); P.bLa = MobaJ::B(X, TEXT("la")); if (const FMobaJ R = MobaJ::O(X, TEXT("rang"))) { P.bRang = true; P.R.Lit(R); } Groupe.M.Add(P); }
		for (const FMobaJ& X : MobaJ::Os(M, TEXT("invites"))) { FMobaPersonne P; P.Lit(X); Groupe.Invites.Add(P); } if (Groupe.Id != Av) { GroupeDit.Reset(); if (Groupe.Id) { ReglagesGroupe(); } } if (!Groupe.Id) { Cherche = {}; } return;
	}
	if (T == TEXT("invitation")) { FMobaInvitation V; V.Groupe = MobaJ::E(M, TEXT("groupe")); V.Serveur = MobaJ::E(M, TEXT("serveur")); V.Nom = MobaJ::T(M, TEXT("nom")); V.Carte = MobaJ::T(M, TEXT("carte")); V.File = MobaJ::T(M, TEXT("file")); V.De.Lit(MobaJ::O(M, TEXT("de"))); V.Duree = FMath::Max(1, MobaJ::I(M, TEXT("duree"), 60)); V.Fin = Now + V.Duree; Invitations.RemoveAll([&](const FMobaInvitation& X) { return X.Cle() == V.Cle(); }); Invitations.Add(V); Avise(FString::Printf(TEXT("%s vous invite à jouer"), *MobaLangue::Nom(V.De.Pseudo)), 3, V.De.Id); return; }
	if (T == TEXT("groupe_message")) { FMobaMot X; X.Lit(M); X.Quand = FDateTime::UtcNow().ToUnixTimestamp(); GroupeDit.Add(X); while (GroupeDit.Num() > 100) { GroupeDit.RemoveAt(0); } return; }
	if (T == TEXT("recherche")) { Cherche.bEn = true; Cherche.File = MobaJ::T(M, TEXT("file")); Cherche.Depuis = Now - MobaJ::E(M, TEXT("depuis")) / 1000.0; Cherche.Estime = MobaJ::I(M, TEXT("estime")); Cherche.Lente = Now + MobaJ::I(M, TEXT("lente")); Cherche.Manque = MobaJ::T(M, TEXT("manque")); Appel = {}; Avise(MobaJ::T(M, TEXT("avis"))); return; }
	if (T == TEXT("arret")) { Cherche = {}; Appel = {}; Avise(MobaJ::T(M, TEXT("motif")), 4); return; }
	if (T == TEXT("trouvee")) { Appel.Id = MobaJ::E(M, TEXT("appel")); Appel.File = MobaJ::T(M, TEXT("file")); Appel.Fin = Now + MobaJ::I(M, TEXT("reste")) / 1000.0; Appel.Duree = FMath::Max(1, MobaJ::I(M, TEXT("duree"), 12)); Appel.Oui = MobaJ::I(M, TEXT("oui")); Appel.Total = MobaJ::I(M, TEXT("total")); Appel.bMoi = MobaJ::B(M, TEXT("moi")); Bilan = {}; return; }
	if (T == TEXT("avis")) { Avise(MobaJ::T(M, TEXT("texte"))); return; }
	if (T == TEXT("sanction")) { const int32 S = MobaJ::I(M, TEXT("secondes")); BloqueFin = Now + S; const int32 P = MobaJ::I(M, TEXT("lp")); Avise(P ? FString::Printf(TEXT("Vous avez quitté la sélection : %d LP, et %d min avant de rejouer"), -FMath::Abs(P), FMath::DivideAndRoundUp(S, 60)) : FString::Printf(TEXT("Vous avez quitté la sélection : %d min avant de rejouer"), FMath::DivideAndRoundUp(S, 60)), 4); return; }

	// Selection, puis partie
	if (T == TEXT("choix")) { const int64 Av = Choix.Partie; Choix.Lit(M); if (Choix.Partie != Av) { ChoixDit.Reset(); } Appel = {}; Cherche = {}; EnCours = {}; bChargement = false; return; }
	if (T == TEXT("choix_message")) { FMobaMot X; X.De = MobaJ::I(M, TEXT("siege"), -1); X.Qui = MobaJ::T(M, TEXT("pseudo")); X.Texte = MobaJ::T(M, TEXT("texte")); ChoixDit.Add(X); while (ChoixDit.Num() > 60) { ChoixDit.RemoveAt(0); } return; }
	if (T == TEXT("chargement")) { bChargement = true; EnCours = {}; if (Choix.Vive()) { PartieIci = Choix.Partie; } return; }
	if (T == TEXT("annulee")) { Choix = {}; bChargement = false; Avise(MobaJ::T(M, TEXT("motif")), 4); return; }
	if (T == TEXT("manche")) { if (L && L->EnLigne()) { Manche = PartieIci = MobaJ::E(M, TEXT("partie")); MancheFile = MobaJ::T(M, TEXT("file")); MancheCarte = MobaJ::T(M, TEXT("carte")); Bilan = {}; EnCours = {}; UE_LOG(LogMoba, Display, TEXT("COMPTE cette partie compte : %lld"), Manche); } return; }
	if (T == TEXT("interrompue")) { Choix = {}; EnCours = {}; bChargement = false; PartieIci = Manche = 0; const FString Mo = MobaJ::T(M, TEXT("motif")); if (L && L->PartieDuCentral()) { L->Quitte(Mo); } else { Avise(Mo, 4); } return; }
	if (T == TEXT("en_cours"))
	{
		FMobaEnCours E; E.Partie = MobaJ::E(M, TEXT("partie")); E.Etat = MobaJ::T(M, TEXT("etat")); E.File = MobaJ::T(M, TEXT("file")); E.Carte = MobaJ::T(M, TEXT("carte")); E.Hero = MobaJ::I(M, TEXT("hero"), -1); E.Debut = Now - MobaJ::I(M, TEXT("depuis"));
		if (E.Etat == TEXT("choix")) { Revient(); return; } if (L && (L->PartieDuCentral() == E.Partie || (Manche == E.Partie && L->EnLigne()))) { return; } const bool bDeja = EnCours.Partie == E.Partie; const int32 He = EnCours.Hero; if (bDeja && E.Hero < 0) { E.Hero = He; }       // on y est deja : le fil avait seulement coupe
		// Que l'ordinateur : le reseau a coupe, on y rentre tout seul ; le jeu a ete ferme, elle s'arrete
		if (MobaJ::B(M, TEXT("seule"))) { if (PartieIci == E.Partie) { Revient(); } else { Part(E); } return; }
		if (E.Etat != TEXT("verification")) { EnCours = E; } return;
	}
	if (T == TEXT("va")) { Va(M); return; }
	if (T == TEXT("heberge")) { if (L) { L->HebergePartie(MobaJ::E(M, TEXT("partie")), MobaJ::T(M, TEXT("jeton")), MobaJ::T(M, TEXT("carte"))); } return; }
	if (T == TEXT("heberge_plus")) { if (L) { L->FinHeberge(MobaJ::E(M, TEXT("partie"))); } return; }
	if (T == TEXT("heberge_monde")) { Cherche = {}; if (L) { L->HebergeMonde(); } return; }
	if (T == TEXT("bilan")) { Bilan = {}; Bilan.Lit(M); BilanDepuis = Now; UE_LOG(LogMoba, Display, TEXT("COMPTE bilan de la partie %lld : %s, +%d XP, +%d essence, note %s, %d points de maitrise, %d LP%s"), Bilan.Partie, Bilan.bGagne ? TEXT("gagnee") : TEXT("perdue"), Bilan.XP, Bilan.Essence, *Bilan.Note, Bilan.Maitrise, Bilan.LP, Bilan.bAbandon ? TEXT(", ABANDON") : TEXT("")); if (EnCours.Partie == Bilan.Partie) { EnCours = {}; } Retours = 0; bHisto = false; if (!L || (L->PartieDuCentral() != Bilan.Partie && Manche != Bilan.Partie)) { PartieIci = 0; if (Bilan.bAbandon) { Avise(FString::Printf(TEXT("Vous avez abandonné une partie : %d min avant de rejouer"), FMath::DivideAndRoundUp(Bilan.Secondes, 60)), 4); } } return; }
}
void UMobaCentral::Bienvenue(const FMobaJ& M)
{
	const int64 Av = Id; const bool bMeme = Av == MobaJ::E(M, TEXT("id")) && Av != 0; if (!bMeme) { Vide(); } Etat = EMobaCompte::Dedans; Id = MobaJ::E(M, TEXT("id")); Pseudo = MobaJ::T(M, TEXT("pseudo")); FMobaProfil& P = FMobaProfil::Moi(); if (!bMeme) { P = FMobaProfil(); } P.Nom = Pseudo;
	for (uint32& V : P.Tenues) { V = 1; } for (bool& V : P.Icones) { V = false; } for (const TArray<int32>& X : MobaJ::Iss(M, TEXT("tenues"))) { if (X.Num() == 2 && X[0] >= 0 && X[0] < FMobaProfil::NbHeros && X[1] > 0 && X[1] < 7) { P.Tenues[X[0]] |= 1u << X[1]; } } for (int32 I : MobaJ::Is(M, TEXT("icones"))) { if (I >= 0 && I < FMobaProfil::NbIcones) { P.Icones[I] = true; } }
	Maitrises.Reset(); for (const FMobaJ& X : MobaJ::Os(M, TEXT("maitrises"))) { FMobaMaitrise V; V.Lit(X); Maitrises.Add(V.Hero, V); }
	auto Gens = [&](const TCHAR* K, TArray<FMobaPersonne>& L) { L.Reset(); for (const FMobaJ& X : MobaJ::Os(M, K)) { FMobaPersonne V; V.Lit(X); L.Add(V); } }; Gens(TEXT("demandes"), Demandes); Gens(TEXT("envoyees"), Envoyees); Gens(TEXT("bloques"), Bloques);
	Amis.Reset(); for (const FMobaJ& X : MobaJ::Os(M, TEXT("amis"))) { FMobaAmi V; V.Lit(X); Amis.Add(V); } Dossiers = MobaJ::Ts(M, TEXT("dossiers")); NonLus.Reset(); for (const FMobaJ& X : MobaJ::Os(M, TEXT("non_lus"))) { NonLus.Add(MobaJ::E(X, TEXT("id")), MobaJ::I(X, TEXT("nb"))); } FilsLus.Reset();
	// La suite dira s'il y a un groupe, une recherche ou une partie ; sans suite, il n'y en a plus
	Groupe = {}; Cherche = {}; Appel = {}; EnCours = {}; if (!UMobaEnLigne::Get(this) || !UMobaEnLigne::Get(this)->PartieDuCentral()) { Choix = {}; bChargement = false; }
	const FMobaJ Pr = MobaJ::O(M, TEXT("profil")); if (!bMeme) { LitPrefs(MobaJ::O(Pr, TEXT("prefs"))); } Profil(Pr); for (int32 i = 0; i < FMobaProfil::NbHeros; ++i) { if (!P.ATenue(i, P.Chroma[i])) { P.Chroma[i] = 0; } }
	UE_LOG(LogMoba, Display, TEXT("COMPTE ouvert : %s, niveau %d, %d amis"), *Pseudo, P.Niveau, Amis.Num());
}
void UMobaCentral::Profil(const FMobaJ& J)
{
	if (!J.IsValid()) { return; } FMobaProfil& P = FMobaProfil::Moi(); P.Niveau = MobaJ::I(J, TEXT("niveau"), 1); P.XP = MobaJ::I(J, TEXT("xp")); P.XPMax = FMath::Max(1, MobaJ::I(J, TEXT("xp_max"), 300)); P.Essence = MobaJ::I(J, TEXT("essence")); P.Icone = FMath::Clamp(MobaJ::I(J, TEXT("icone")), 0, FMobaProfil::NbIcones - 1); P.Victoires = MobaJ::I(J, TEXT("victoires")); P.Defaites = MobaJ::I(J, TEXT("defaites"));
	Statut = MobaJ::T(J, TEXT("statut")); Honneur = MobaJ::I(J, TEXT("honneur"), 3); HonneurPart = MobaJ::R(J, TEXT("honneur_part")); HonneurDettes = MobaJ::I(J, TEXT("honneur_dettes")); Votes = MobaJ::I(J, TEXT("votes")); LenteMinutes = MobaJ::I(J, TEXT("lente_minutes")); LenteParties = MobaJ::I(J, TEXT("lente_parties")); BloqueFin = Maintenant() + MobaJ::I(J, TEXT("bloque")); const FMobaJ R = MobaJ::O(J, TEXT("rangs")); Rangs[0].Lit(MobaJ::O(R, TEXT("3v3"))); Rangs[1].Lit(MobaJ::O(R, TEXT("5v5")));
	if (Bilan.Champion.Points > 0) { Maitrises.Add(Bilan.Champion.Hero, Bilan.Champion); }
	for (int32 i = 0; i < FMobaProfil::NbHeros; ++i) { const FMobaMaitrise* X = Maitrise(i); P.Maitrise[i] = X ? (int32)FMath::Min<int64>(X->Points, MAX_int32) : 0; }
}
void UMobaCentral::Va(const FMobaJ& M)
{
	FMobaVa V; V.Lit(M, OuRelais(M)); UMobaEnLigne* L = UMobaEnLigne::Get(this); if (!L || V.Jeton.Num() != 16) { return; } L->RejointCentral(V); Appel = {}; Cherche = {}; Choix = {}; EnCours = {}; Bilan = {}; bChargement = bSolo = bVersGroupe = false; Manche = V.Manche; MancheFile = V.File; MancheCarte = V.Carte; PartieIci = V.Partie ? V.Partie : V.Manche;
}

// ================================================================= Ce que le compte garde
void UMobaCentral::LitPrefs(const FMobaJ& J)
{
	FMobaProfil& P = FMobaProfil::Moi(); const int32 NS = Moba::Invocateurs().Num(); if (!J.IsValid()) { MobaPages::Pose(TArray<FString>(), 0); return; }
	P.Poste = FMath::Clamp(MobaJ::I(J, TEXT("poste"), 1), 0, 4); P.Carte = FMath::Clamp(MobaJ::I(J, TEXT("carte")), 0, MobaMods::Cartes0() - 1); P.Difficulte = FMath::Clamp(MobaJ::I(J, TEXT("difficulte"), 1), 0, 2); P.Taille = FMath::Clamp(MobaJ::I(J, TEXT("taille"), 5), 1, 5); P.Hero = FMath::Clamp(MobaJ::I(J, TEXT("hero")), 0, MobaMods::Heros0() - 1);
	const TArray<int32> So = MobaJ::Is(J, TEXT("sorts")); if (So.Num() == 2 && So[0] != So[1]) { for (int32 i = 0; i < 2; ++i) { P.Sorts[i] = FMath::Clamp(So[i], 0, NS - 1); } } const TArray<int32> Ch = MobaJ::Is(J, TEXT("tenues")); for (int32 i = 0; i < Ch.Num() && i < FMobaProfil::NbHeros; ++i) { P.Chroma[i] = FMath::Clamp(Ch[i], 0, 6); }
	const TArray<int32> Po = MobaJ::Is(J, TEXT("postes")); if (Po.Num() == 2) { for (int32 i = 0; i < 2; ++i) { MesPostes[i] = FMath::Clamp(Po[i], 0, 5); } }
	P.OrNuee = FMath::Clamp(MobaJ::I(J, TEXT("nuee_or")), 0, 9999999); P.TerreN = FMath::Clamp(MobaJ::I(J, TEXT("nuee_terre")), 0, 3); P.NueeN = FMath::Clamp(MobaJ::I(J, TEXT("nuee_nombre"), 1), 1, 4); auto Liste = [&](const TCHAR* K, int32* V, int32 N, int32 Max) { const TArray<int32> X = MobaJ::Is(J, K); for (int32 i = 0; i < N && i < X.Num(); ++i) { V[i] = FMath::Clamp(X[i], 0, Max); } }; Liste(TEXT("nuee_atelier"), P.Atelier, 20, 20); Liste(TEXT("nuee_temps"), P.NueeT, 4, 99999); Liste(TEXT("nuee_gagnees"), P.NueeG, 4, 3);
	MobaPages::Pose(MobaJ::Ts(J, TEXT("pages")), MobaJ::I(J, TEXT("page")));
}
void UMobaCentral::EcritPrefs()
{
	PrefsT = 0; if (!EnLien()) { PrefsT = Dedans() ? 5.f : 0.f; return; } const FMobaProfil& P = FMobaProfil::Moi(); FMobaEnvoi E(TEXT("prefs")); auto Liste = [](const int32* V, int32 N) { TArray<int64> L; for (int32 i = 0; i < N; ++i) { L.Add(V[i]); } return L; }; const int32 Ca = P.CarteSolo >= 0 ? P.CarteSolo : P.Carte;
	E.J = MakeShared<FJsonObject>(); E.N(TEXT("poste"), P.Poste).N(TEXT("carte"), Ca < MobaMods::Cartes0() ? Ca : 0).N(TEXT("difficulte"), P.Difficulte).N(TEXT("taille"), P.Taille).N(TEXT("hero"), Moba::Heroes()[P.Hero].Corps(P.Hero)).L(TEXT("sorts"), Liste(P.Sorts, 2)).L(TEXT("tenues"), Liste(P.Chroma, FMobaProfil::NbHeros)).L(TEXT("postes"), Liste(MesPostes, 2)).N(TEXT("nuee_or"), P.OrNuee).N(TEXT("nuee_terre"), P.TerreN).N(TEXT("nuee_nombre"), P.NueeN).L(TEXT("nuee_atelier"), Liste(P.Atelier, 20)).L(TEXT("nuee_temps"), Liste(P.NueeT, 4)).L(TEXT("nuee_gagnees"), Liste(P.NueeG, 4));
	TArray<FString> Pa; const TArray<FMobaPage>& L = MobaPages::Toutes(); for (int32 i = 1; i < L.Num(); ++i) { Pa.Add(L[i].Ecrit()); } E.Ls(TEXT("pages"), Pa).N(TEXT("page"), MobaPages::Active()); const FString S = MobaJ::Ecrit(E.J); if (S == PrefsDites) { return; } PrefsDites = S; Dit(FMobaEnvoi(TEXT("prefs")).O(TEXT("prefs"), E.J));
}

// ================================================================= Gestes
void UMobaCentral::OuvreFil(int64 A)
{
	if (NonLus.FindRef(A) > 0) { NonLus.Remove(A); Dit(FMobaEnvoi(TEXT("lu")).N(TEXT("id"), (double)A)); } Avis.RemoveAll([A](const FAvis& X) { return X.Genre == 2 && X.Qui == A; }); if (FilsLus.Contains(A)) { return; } FilsLus.Add(A);
	Dit(FMobaEnvoi(TEXT("messages")).N(TEXT("id"), (double)A), [this, A](const FMobaJ& R, const FString& Non) { if (!Non.IsEmpty()) { FilsLus.Remove(A); return; } TArray<FMobaMot>& F = Fils.FindOrAdd(A); for (const FMobaJ& X : MobaJ::Os(R, TEXT("messages"))) { FMobaMot V; V.Lit(X); if (!F.ContainsByPredicate([&](const FMobaMot& Y) { return Y.Id == V.Id; })) { F.Add(V); } } F.Sort([](const FMobaMot& X, const FMobaMot& Y) { return X.Id < Y.Id; }); ++Nouvelle; });
}
void UMobaCentral::Ecrit(int64 A, const FString& T) { const FString X = T.TrimStartAndEnd(); if (!X.IsEmpty()) { Dit(FMobaEnvoi(TEXT("dit")).N(TEXT("id"), (double)A).S(TEXT("texte"), X)); } }
void UMobaCentral::OuvreGroupe(const FString& NomFile)
{
	if (Groupe.Id && ChefIci()) { if (Groupe.File != NomFile) { Dit(FMobaEnvoi(TEXT("groupe_file")).S(TEXT("file"), NomFile)); } return; }
	Dit(FMobaEnvoi(TEXT("groupe_ouvre")).S(TEXT("file"), NomFile).L(TEXT("postes"), { MesPostes[0], MesPostes[1] }).B(TEXT("hote"), bHeberge));
}
void UMobaCentral::ReglagesGroupe() { if (!Moba::Essai()) { GConfig->SetBool(SectC, TEXT("Heberge"), bHeberge, GGameUserSettingsIni); } if (Groupe.Id) { Dit(FMobaEnvoi(TEXT("groupe_reglages")).L(TEXT("postes"), { MesPostes[0], MesPostes[1] }).B(TEXT("hote"), bHeberge)); } }
void UMobaCentral::Revient() { Dit(FMobaEnvoi(TEXT("revient")), [this](const FMobaJ& R, const FString& Non) { if (!Non.IsEmpty()) { Avise(Non, 4); return; } if (!MobaJ::T(R, TEXT("jeton")).IsEmpty()) { Va(R); } }); }
void UMobaCentral::Quittee(const FMobaVa& V, bool bFinie, bool bCoupee)
{
	++Nouvelle; const int64 Pa = V.Partie ? V.Partie : Manche; Manche = 0; if (!V.Partie && EnLien()) { Dit(FMobaEnvoi(TEXT("quitte_serveur")), [](const FMobaJ&, const FString&) {}); } if (!Pa || bFinie || Bilan.Partie == Pa || PartieIci != Pa) { return; }      // le service l'a deja arretee : rien ne nous attend
	EnCours = {}; FMobaEnCours E; E.Partie = Pa; E.Etat = TEXT("jeu"); E.File = V.Partie ? V.File : MancheFile; E.Carte = V.Partie ? V.Carte : MancheCarte; const FMobaProfil& P = FMobaProfil::Moi(); E.Hero = P.Hero;
	// Une coupure n'est pas un depart : on essaie de rentrer tout seul, deux fois
	if (bCoupee && Retours < 2) { ++Retours; RetourT = Maintenant() + 1.5 * Retours; EnCours = E; return; } Retours = 0; if (!bCoupee) { PartieIci = 0; } Part(E);
}
void UMobaCentral::Part(const FMobaEnCours& E)
{
	const int64 Moi = Id; Dit(FMobaEnvoi(TEXT("quitte_partie")).N(TEXT("partie"), (double)E.Partie), [this, E, Moi](const FMobaJ& R, const FString& Non)
	{
		if (Id != Moi || Etat != EMobaCompte::Dedans) { return; } const bool bFinie = Non.IsEmpty() && MobaJ::B(R, TEXT("finie")); UE_LOG(LogMoba, Display, TEXT("COMPTE partie %lld quittee : %s"), E.Partie, bFinie ? TEXT("elle s'arrete") : TEXT("elle continue"));
		if (bFinie) { if (PartieIci == E.Partie) { PartieIci = 0; } if (EnCours.Partie == E.Partie) { EnCours = {}; } ++Nouvelle; return; }
		const UMobaEnLigne* L = UMobaEnLigne::Get(this); if (!EnCours.Partie && Bilan.Partie != E.Partie && !Choix.Vive() && !(L && L->EnLigne())) { EnCours = E; ++Nouvelle; }
	});
}
void UMobaCentral::VuFin(bool bGagne) { AttendT = Maintenant(); bSansGain = false; if (PartieIci) { Dit(FMobaEnvoi(TEXT("vu_fin")).N(TEXT("partie"), (double)PartieIci).B(TEXT("gagne"), bGagne), [](const FMobaJ&, const FString&) {}); } }
void UMobaCentral::Honore(int64 A) { if (Bilan.Votes <= 0 || Bilan.Honores.Contains(A)) { return; } Bilan.Honores.Add(A); Dit(FMobaEnvoi(TEXT("honore")).N(TEXT("partie"), (double)Bilan.Partie).N(TEXT("id"), (double)A), [this, A](const FMobaJ& R, const FString& Non) { if (Non.IsEmpty()) { Bilan.Votes = MobaJ::I(R, TEXT("votes")); } else { Bilan.Honores.Remove(A); Avise(Non, 4); } }); }
void UMobaCentral::SoloDebut(const FString& Carte) { bSolo = bSoloDit = true; SoloT = Maintenant(); Bilan = {}; PartieIci = Manche = 0; Dit(FMobaEnvoi(TEXT("solo_debut")).S(TEXT("carte"), Carte), [this](const FMobaJ&, const FString& Non) { if (!Non.IsEmpty()) { bSolo = false; bSoloDit = EnLien(); } }); }
void UMobaCentral::SoloFin(const FMobaEnvoi& F) { AttendT = Maintenant(); bSansGain = !bSolo; if (!bSolo) { return; } bSolo = false; Dit(F, [this](const FMobaJ& R, const FString& Non) { if (Non.IsEmpty() && R.IsValid() && R->HasField(FStringView(TEXT("xp")))) { Bilan = {}; Bilan.Lit(R); BilanDepuis = Maintenant(); bHisto = false; } else { bSansGain = true; } }); }
void UMobaCentral::DemandeServeurs(const FString& Carte)
{
	const double Now = Maintenant(); if (Now - ServeursT < 3 || !Fil.Relie()) { return; } ServeursT = Now;
	Dit(FMobaEnvoi(TEXT("serveurs")).S(TEXT("carte"), Carte), [this](const FMobaJ& R, const FString& Non) { if (!Non.IsEmpty()) { return; } bServeurs = true; Serveurs.Reset(); for (const FMobaJ& X : MobaJ::Os(R, TEXT("serveurs"))) { FMobaServeurD S; S.Id = MobaJ::E(X, TEXT("id")); S.Nom = MobaJ::T(X, TEXT("nom")); S.Carte = MobaJ::T(X, TEXT("carte")); S.Etape = MobaJ::T(X, TEXT("etape")); S.Version = MobaJ::T(X, TEXT("version")); S.Mods = MobaJ::T(X, TEXT("mods")); S.Hote = MobaJ::T(X, TEXT("hote")); S.Joueurs = MobaJ::I(X, TEXT("joueurs")); S.Places = MobaJ::I(X, TEXT("places")); S.Libres = MobaJ::I(X, TEXT("libres"), S.Places - S.Joueurs); S.File = MobaJ::T(X, TEXT("file")); S.Amis = MobaJ::I(X, TEXT("amis")); S.bPrivee = MobaJ::B(X, TEXT("privee")); S.bOfficiel = MobaJ::B(X, TEXT("officiel")); Serveurs.Add(S); } });
}
void UMobaCentral::RejointServeur(int64 S) { Dit(FMobaEnvoi(TEXT("rejoint")).N(TEXT("id"), (double)S), [this](const FMobaJ& R, const FString& Non) { if (!Non.IsEmpty()) { Avise(Non, 4); ServeursT = 0; return; } if (!MobaJ::T(R, TEXT("jeton")).IsEmpty()) { Va(R); } else if (MobaJ::B(R, TEXT("cherche"))) { bVersGroupe = true; } }); }      // une partie en cours : la place arrive par « va »
void UMobaCentral::InviteIci(int64 A) { Dit(FMobaEnvoi(TEXT("serveur_invite")).N(TEXT("id"), (double)A), [this, A](const FMobaJ&, const FString& Non) { if (Non.IsEmpty()) { Appeles.Add(A, Maintenant()); } Avise(Non.IsEmpty() ? FString(TEXT("Invitation envoyée")) : Non, Non.IsEmpty() ? 1 : 4); }); }
void UMobaCentral::Voir(int64 A)
{
	Vue = {}; Vue.Id = A; Dit(FMobaEnvoi(TEXT("voir_profil")).N(TEXT("id"), (double)A), [this, A](const FMobaJ& R, const FString& Non) { if (!Non.IsEmpty()) { Avise(Non, 4); return; } if (Vue.Id != A) { return; } Vue.Lit(R); Vue.bVue = true; Vue.Statut = MobaJ::T(R, TEXT("statut")); Vue.Honneur = MobaJ::I(R, TEXT("honneur"), 3); Vue.Victoires = MobaJ::I(R, TEXT("victoires")); Vue.Defaites = MobaJ::I(R, TEXT("defaites")); Vue.Depuis = MobaJ::E(R, TEXT("depuis")); const FMobaJ Ra = MobaJ::O(R, TEXT("rangs")); Vue.R[0].Lit(MobaJ::O(Ra, TEXT("3v3"))); Vue.R[1].Lit(MobaJ::O(Ra, TEXT("5v5"))); for (const FMobaJ& X : MobaJ::Os(R, TEXT("maitrises"))) { FMobaMaitrise V; V.Lit(X); Vue.M.Add(V); } for (const FMobaJ& X : MobaJ::Os(R, TEXT("parties"))) { FMobaPartieVue V; V.Lit(X); Vue.P.Add(V); } });
}
void UMobaCentral::PlusHisto()
{
	if (bHisto && bHistoFin) { return; } static double Vu = 0; const double Now = Maintenant(); if (Now - Vu < 0.6 || !Fil.Relie()) { return; } Vu = Now; const bool bSuite = bHisto && Histo.Num() > 0;
	Dit(FMobaEnvoi(TEXT("historique")).N(TEXT("id"), (double)Id).N(TEXT("avant"), bSuite ? (double)Histo.Last().Partie : 0), [this, bSuite](const FMobaJ& R, const FString& Non) { if (!Non.IsEmpty()) { return; } if (!bSuite) { Histo.Reset(); } int32 Nb = 0; for (const FMobaJ& X : MobaJ::Os(R, TEXT("parties"))) { FMobaPartieVue V; V.Lit(X); Histo.Add(V); ++Nb; } bHisto = true; bHistoFin = Nb < 20; });
}
void UMobaCentral::DemandeTableau(int32 E, bool bSuite)
{
	static double Vu = 0; const double Now = Maintenant(); if ((bSuite && (bTableauFin || Now - Vu < 0.8)) || !Fil.Relie()) { return; } Vu = Now; if (!bSuite) { Tableau.Reset(); TableauQui = E; bTableauFin = false; }
	Dit(FMobaEnvoi(TEXT("tableau")).S(TEXT("file"), E ? TEXT("5v5") : TEXT("3v3")).N(TEXT("avant"), Tableau.Num()), [this, E](const FMobaJ& R, const FString& Non) { if (!Non.IsEmpty() || TableauQui != E) { return; } const TArray<FMobaJ> L = MobaJ::Os(R, TEXT("lignes")); for (const FMobaJ& X : L) { FMobaLigneClassement V; V.Lit(X); V.R.Lit(X); if (!Tableau.ContainsByPredicate([&](const FMobaLigneClassement& Y) { return Y.Id == V.Id; })) { Tableau.Add(V); } } bTableauFin = !L.Num(); MaPlaceT = MobaJ::I(R, TEXT("place")); TotalT = MobaJ::I(R, TEXT("total")); });
}

// ================================================================= Essais
/** Un compte d'essai joue tout seul : -MobaCompte=nom -MobaFile=bois_rapide [-MobaAccepte]. Seulement contre le service de cette machine. */
void UMobaCentral::Essai(float Dt)
{
	if (!bLocal || (EssaiT -= Dt) > 0) { return; } EssaiT = 0.7f; static FString Qui, Quoi, Mdp; if (Qui.IsEmpty()) { FParse::Value(FCommandLine::Get(), TEXT("MobaCompte="), Qui); FParse::Value(FCommandLine::Get(), TEXT("MobaFile="), Quoi); Mdp = FPlatformMisc::GetEnvironmentVariable(TEXT("MOBA_ESSAI_MDP")); bHeberge = FParse::Param(FCommandLine::Get(), TEXT("MobaAccepte")); }
	if (Etat == EMobaCompte::Porte) { if (ParHub() || Mdp.IsEmpty() || EssaiN > 4) { return; } ++EssaiN; if (EssaiN % 2) { Connecte(Qui, Mdp); } else { Inscrit(bEpicube ? Qui + TEXT("@essai.test") : Qui, Qui, Mdp); } return; }
		if (!EnLien()) { return; } UMobaEnLigne* L = UMobaEnLigne::Get(this); if (L && L->EnLigne()) { return; }
	// A la main : ouvre sa partie (-MobaOuvre=nom [-MobaCarte=n]), ou rejoint celle de ce nom dans la liste des serveurs (-MobaListe=nom)
	static FString Ouvre, Liste; static bool bLu = false; if (!bLu) { bLu = true; FParse::Value(FCommandLine::Get(), TEXT("MobaOuvre="), Ouvre); FParse::Value(FCommandLine::Get(), TEXT("MobaListe="), Liste); }
	if (L && !Ouvre.IsEmpty()) { int32 C = 0; FParse::Value(FCommandLine::Get(), TEXT("MobaCarte="), C); L->Heberge(Ouvre, C, FParse::Param(FCommandLine::Get(), TEXT("MobaPrivee")), L->PortHote); Ouvre.Reset(); EssaiT = 8; return; }
	if (!Liste.IsEmpty()) { DemandeServeurs(FString()); for (const FMobaServeurD& X : Serveurs) { if (X.Nom == Liste) { UE_LOG(LogMoba, Display, TEXT("ESSAI rejoint %s par la liste : %d sur %d"), *X.Nom, X.Joueurs, X.Places); RejointServeur(X.Id); EssaiT = 8; break; } } return; }
	if (Quoi.IsEmpty()) { return; }
	if (EnCours.Partie) { UE_LOG(LogMoba, Display, TEXT("ESSAI reprend la partie %lld"), EnCours.Partie); Revient(); EssaiT = 3; return; }
	if (Appel.Id) { if (!Appel.bMoi) { Dit(FMobaEnvoi(TEXT("repond_partie")).B(TEXT("oui"), true)); } return; }
	if (Choix.Vive() && !bChargement)
	{
		const FMobaSelection::FSiege* X = Choix.Mien(); if (!X) { return; } const int32 H = (int32)((Id * 7 + Choix.Partie * 13 + FMath::RandHelper(5)) % FMobaProfil::NbHeros);
		if (Choix.Phase == TEXT("ban") && !X->bBanOk) { Dit(FMobaEnvoi(TEXT("choix_ban")).N(TEXT("hero"), (H + 31) % FMobaProfil::NbHeros).B(TEXT("oui"), true)); }
		else if ((Choix.Phase == TEXT("choix") || (Choix.Phase == TEXT("tour") && Choix.MonTour())) && !X->bVerrou && Choix.Genre != TEXT("hasard")) { Dit(FMobaEnvoi(TEXT("choix_verrou")).N(TEXT("hero"), H), [](const FMobaJ&, const FString&) {}); }
		return;
	}
	if (bChargement || EnFile() || Bilan.Partie || BloqueFin > Maintenant()) { return; } if (!Groupe.Id || (ChefIci() && Groupe.File != Quoi)) { OuvreGroupe(Quoi); return; } if (ChefIci()) { Dit(FMobaEnvoi(TEXT("cherche"))); EssaiT = 3; }
}
