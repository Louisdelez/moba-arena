#include "MobaEnLigne.h"
#include "MobaLangue.h"
#include "MobaArena.h"
#include "MobaCadence.h"
#include "MobaCartes.h"
#include "MobaArene.h"
#include "MobaMonde.h"
#include "MobaNuee.h"
#include "MobaTerres.h"
#include "MobaClient.h"
#include "MobaGameMode.h"
#include "MobaHero.h"
#include "MobaHUD.h"
#include "MobaSurvie.h"
#include "Dom/JsonObject.h"
#include "Engine/Engine.h"
#include "Engine/GameInstance.h"
#include "Engine/World.h"
#include "HAL/Event.h"
#include "HAL/FileManager.h"
#include "HAL/IConsoleManager.h"
#include "HAL/PlatformMisc.h"
#include "Interfaces/IPv4/IPv4Address.h"
#include "IPAddress.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/CommandLine.h"
#include "Misc/ConfigCacheIni.h"
#include "Misc/CoreDelegates.h"
#include "Misc/FileHelper.h"
#include "Misc/Guid.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "Misc/ScopeExit.h"
#include "Misc/SecureHash.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "SocketSubsystem.h"

/** Un mod part par morceaux de cette taille, quatre a l'avance. */
static constexpr int32 TailleMorceau = 48 * 1024;

namespace
{
	const TCHAR* SectL = TEXT("/Script/MobaArena.EnLigne");
	const FMobaCarte& LaCarte(int32 C) { return Moba::Cartes()[FMath::Clamp(C, 0, Moba::Cartes().Num() - 1)]; }
	/** Ce que quelqu'un ecrit : sur une ligne, sans caracteres caches. */
	FString Propre(const FString& T, int32 Max) { FString S; for (TCHAR C : T) { if (C >= 32 && C != 127 && !(C >= 0x200B && C <= 0x200F) && !(C >= 0x202A && C <= 0x202E)) { S.AppendChar(C); } } S.TrimStartAndEndInline(); return S.Left(Max); }
	void PliePage(FMobaPli& A, FMobaPage& P) { FString S = P.Ecrit(); A.Txt(S, 160); if (A.bLit) { FMobaPage N; if (A.Bon() && N.Lit(S)) { P = N; } } }
	void PlieSorts(FMobaPli& A, int32 (&S)[2]) { const int32 N = Moba::Invocateurs().Num(); for (int32& X : S) { A.Nb(X); if (A.bLit) { X = FMath::Clamp(X, 0, N - 1); } } if (A.bLit && S[0] == S[1]) { S[1] = (S[0] + 1) % N; } }
	int32 Heros(int32 H) { return Moba::Heroes().IsValidIndex(H) ? H : -1; }
	// Qui je suis ne quitte jamais cette machine. Chaque serveur recoit une cle faite pour lui seul, une fois ; ensuite, seulement la preuve
	// qu'on l'a encore. Un serveur ne peut donc pas se faire passer ailleurs pour ceux qui viennent chez lui.
	FSHAHash Hache(const void* K, int32 N, const void* D, int32 Nd) { FSHAHash H; FSHA1::HMACBuffer(K, N, D, Nd, H.Hash); return H; }
	FSHAHash ClePour(uint64 Moi, uint64 Srv, int32 Tour) { const uint64 D[2] = { Srv, (uint64)Tour }; return Hache(&Moi, 8, D, 16); }
	uint64 Premiers(const FSHAHash& H) { uint64 X = 0; FMemory::Memcpy(&X, H.Hash, 8); return X ? X : 1; }
	uint64 IdDe(const FSHAHash& K) { return Premiers(Hache(K.Hash, 20, "moba", 4)); }
	/** Ce que le serveur repond a qui presente une preuve qu'il ne connait pas : le jeu se presente alors comme un nouveau venu. */
	const TCHAR* const Inconnu = TEXT("inconnu"); constexpr int32 KTours = 4;
	uint64 GIdentite = 1; FEvent* GFinServeur = nullptr;
	template<class T> int32 Longueur(FMobaPli& A, TArray<T>& L, int32 Max) { int32 N = FMath::Min(L.Num(), Max); A.Nb(N); N = A.Bon() ? FMath::Clamp(N, 0, Max) : 0; if (A.bLit) { L.SetNum(N); } return N; }
}

// =====================================================================================
//  Ce qui voyage
// =====================================================================================
void FMobaSalon::FSiege::Plie(FMobaPli& A)
{
	A.Nb(Num); A.Txt(Nom, 24); A.Nb(Icone); A.Nb(Hero); A.Nb(Chroma); PlieSorts(A, Sorts); A.Nb(Charge); A.Nb(Ping); A.B(bVerrou); A.B(bHote); A.B(bLa);
	if (A.bLit) { Hero = Heros(Hero); Icone = FMath::Clamp(Icone, 0, FMobaProfil::NbIcones - 1); Chroma = FMath::Clamp(Chroma, 0, 6); }
}
void FMobaSalon::Plie(FMobaPli& A)
{
	A.Txt(Nom, 40); A.Nb(Carte); A.Nb(Taille); A.Nb(Difficulte); A.V(Etape); A.B(bHasard); A.B(bAuto); A.B(bPrivee); A.R(Reste); A.Nb(MaPlace); A.Nb(MonNum); A.Nb(Relances); A.Nb(Terre);
	if (A.bLit) { Carte = FMath::Clamp(Carte, 0, Moba::Cartes().Num() - 1); Taille = FMath::Clamp(Taille, 1, 5); Difficulte = FMath::Clamp(Difficulte, 0, 2); Terre = FMath::Clamp(Terre, -1, 3); if (Etape > EMobaEtape::Bilan) { Etape = EMobaEtape::Salon; } }
	int32 N = Longueur(A, S, 50); for (int32 i = 0; i < N; ++i) { bool bQui = S[i].Num >= 0 || S[i].Hero >= 0; A.B(bQui); if (bQui) { S[i].Plie(A); } else if (A.bLit) { S[i] = FSiege(); } }
	N = Longueur(A, Debout, 60); for (int32 i = 0; i < N; ++i) { Debout[i].Plie(A); } N = Longueur(A, Banc, 40); for (int32 i = 0; i < N; ++i) { A.Nb(Banc[i]); if (A.bLit) { Banc[i] = FMath::Max(0, Heros(Banc[i])); } }
	if (A.bLit && !S.IsValidIndex(MaPlace)) { MaPlace = -1; }
}
int32 FMobaSalon::Places() const { const FMobaCarte& C = LaCarte(Carte); return C.Regle == EMobaRegle::Nuee ? FMath::Clamp(Taille, 1, 4) : C.Total > 0 ? C.Total : Taille * 2; }
int32 FMobaSalon::Camp(int32 K) const { const FMobaCarte& C = LaCarte(Carte); return C.Regle == EMobaRegle::Terres || C.Regle == EMobaRegle::Nuee ? 0 : C.Regle == EMobaRegle::Arene ? K / 2 : C.Total > 0 ? K : (K < Taille ? 0 : 1); }
void FMobaDepart::Plie(FMobaPli& A)
{
	A.Nb(Carte); A.Nb(Taille); A.Nb(Difficulte); A.Nb(MaPlace); if (A.bLit) { Carte = FMath::Clamp(Carte, 0, Moba::Cartes().Num() - 1); Taille = FMath::Clamp(Taille, 1, 5); Difficulte = FMath::Clamp(Difficulte, 0, 2); }
	const int32 N = Longueur(A, P, 50);
	for (int32 i = 0; i < N; ++i) { FQui& Q = P[i]; A.Nb(Q.Hero); A.Nb(Q.Poste); A.Nb(Q.Num); A.Nb(Q.Chroma); PlieSorts(A, Q.Sorts); A.Txt(Q.Nom, 24); PliePage(A, Q.Page); if (A.bLit) { Q.Hero = FMath::Max(0, Heros(Q.Hero)); Q.Poste = FMath::Clamp(Q.Poste, 0, 4); Q.Chroma = FMath::Clamp(Q.Chroma, 0, 6); } }
	if (LaCarte(Carte).Regle == EMobaRegle::Nuee) { A.Nb(Terre); if (A.bLit) { Terre = FMath::Clamp(Terre, 0, 3); } for (FQui& Q : P) { for (uint8& X : Q.Atelier) { A.V(X); } } }
	if (LaCarte(Carte).Regle == EMobaRegle::Terres) { A.V(Graine); A.Txt(Monde, 40); A.B(bGarde); A.B(bIci); int32 X = FMath::RoundToInt32(Ici.X), Y = FMath::RoundToInt32(Ici.Y); A.V(X); A.V(Y); A.V(Moi); if (A.bLit) { Ici = FVector(X, Y, 0); } }
}

// =====================================================================================
//  Commun
// =====================================================================================
UMobaEnLigne* UMobaEnLigne::Get(const UObject* Ctx)
{
	const UWorld* W = Ctx ? Ctx->GetWorld() : nullptr; UGameInstance* I = W ? W->GetGameInstance() : nullptr; return I ? I->GetSubsystem<UMobaEnLigne>() : nullptr;
}
void UMobaEnLigne::Initialize(FSubsystemCollectionBase& C)
{
	Super::Initialize(C); const UWorld* W = GetGameInstance()->GetWorld(); if (!W || !W->IsGameWorld()) { return; }
	bPret = true; Zero = FPlatformTime::Seconds(); Avant = FWorldDelegates::OnWorldTickStart.AddUObject(this, &UMobaEnLigne::Ouverture); if (FParse::Param(FCommandLine::Get(), TEXT("MobaServeur"))) { OuvreServeur(); } else { OuvreJoueur(); }
}
void UMobaEnLigne::Deinitialize()
{
	FWorldDelegates::OnWorldTickStart.Remove(Avant); FMobaCadence::Ferme();
	const bool bDoux = Enfant.IsValid() && Prise.IsValid() && Prise->Etat == 2; if (bDoux) { Arrete(); }
	if (Prise.IsValid()) { Prise->Ferme(Moba::Serveur() ? TEXT("Le serveur s’est arrêté") : TEXT("")); Prise.Reset(); }
	if (Enfant.IsValid()) { if (!bDoux) { FPlatformProcess::TerminateProc(Enfant, true); } FPlatformProcess::CloseProc(Enfant); }      // prevenu, il dit au revoir a tous, sauve son monde s'il en a un, puis s'arrete seul
	for (FMourant& X : Mourants) { FPlatformProcess::CloseProc(X.H); } Mourants.Reset(); for (FPorteur& X : Porteurs) { FPlatformProcess::CloseProc(X.H); } Porteurs.Reset(); FermeCentral(); if (GFinServeur) { GFinServeur->Trigger(); }
	FMobaCapte::Part = nullptr; FMobaCapte::Dit = nullptr; FMobaOrdre::Envoie = nullptr; Super::Deinitialize();
}
void UMobaEnLigne::Ouverture(UWorld* W, ELevelTick Genre, float Dt)
{
	if (!bPret || !W || W != GetGameInstance()->GetWorld()) { return; }
	if (Moba::Serveur()) { if (Prise.IsValid()) { Prise->Passe(FPlatformTime::Seconds(), false); } return; }
	AMobaGameMode* G = AMobaGameMode::Get(GetGameInstance()); TickJoueur(G, FMath::Min(0.25f, (float)FApp::GetDeltaTime())); EssaiPart(G);
}
void UMobaEnLigne::Tick(float Dt)
{
	if (Moba::Serveur()) { TickServeur(AMobaGameMode::Get(GetGameInstance()), FMath::Min(0.25f, (float)FApp::GetDeltaTime())); } else if (Prise.IsValid()) { Prise->Pousse(); }
}
uint32 UMobaEnLigne::Heure() const { return (uint32)(uint64)(FMath::Max(0.0, FApp::GetCurrentTime() - Zero) * 1000 * FMobaLien::Tics); }
void UMobaEnLigne::Ouvre(int32 Carte) { Moba::OuvreCarte(GetGameInstance(), Carte); }
void UMobaEnLigne::Niveau(AMobaGameMode* G)
{
	const bool bServeur = Moba::Serveur(); if (bServeur ? Salon.Etape != EMobaEtape::Chargement : !bPartie) { return; }
	if (bServeur && Moba::CarteIci() != Salon.Carte) { bOuvreMonde = true; return; }
	const int32 N = Dep.P.Num(); if (N != Moba::Carte().Champions()) { UE_LOG(LogMoba, Error, TEXT("EN LIGNE : %d champions pour %d places"), N, Moba::Carte().Champions()); return; }
	G->Roster.SetNum(N); G->Postes.SetNum(N); G->Tenus.Init(-1, N); G->Gens.SetNum(N); G->Difficulte = Dep.Difficulte;
	for (int32 k = 0; k < N; ++k)
	{
		const FMobaDepart::FQui& Q = Dep.P[k]; const int32 i = Moba::Place(k); if (!G->Roster.IsValidIndex(i)) { continue; }
		G->Roster[i] = Q.Hero; G->Postes[i] = (EMobaRole)Q.Poste; G->Sorts[i][0] = Q.Sorts[0]; G->Sorts[i][1] = Q.Sorts[1]; G->Tenus[i] = Q.Num; G->Gens[i].Nom = Q.Nom; G->Gens[i].Chroma = Q.Chroma; G->Gens[i].Page = Q.Page; FMemory::Memcpy(G->Gens[i].Atelier, Q.Atelier, sizeof(Q.Atelier));
	}
	G->bGo = bServeur ? false : bGoRecu; G->PendingHero = G->Roster[0]; G->LoadT = 0; G->WarmFrames = G->Prets = 0; G->ChargeEquipes(); Reflet.Vide(); Regie.Vide(); bJeuDit = bChargeDite = false; ChargeT = 0;
	UE_LOG(LogMoba, Display, TEXT("EN LIGNE : %s ouvre %s, place %d"), bServeur ? TEXT("le serveur") : TEXT("le joueur"), Moba::Carte().Niveau, Dep.MaPlace);
}

// =====================================================================================
//  Serveur
// =====================================================================================
void UMobaEnLigne::LitConfig(const FString& Fichier)
{
	FString T; if (!FFileHelper::LoadFileToString(T, *Fichier)) { return; } TSharedPtr<FJsonObject> J; const TSharedRef<TJsonReader<>> R = TJsonReaderFactory<>::Create(T);
	if (!FJsonSerializer::Deserialize(R, J) || !J.IsValid()) { UE_LOG(LogMoba, Error, TEXT("%s"), *MobaLangue::Tr(FString::Printf(TEXT("SERVEUR : %s est illisible (%s)"), *Fichier, *R->GetErrorMessage()))); return; }
	auto Num = [&J](const TCHAR* K, int32 V) { double D = V; J->TryGetNumberField(K, D); return (int32)D; }; auto DeNom = [](const FString& S) { return Moba::CarteDeNom(S); };
	J->TryGetStringField(TEXT("nom"), NomServeur); { FString Mo; if (J->TryGetStringField(TEXT("mot_de_passe"), Mo) && !Mo.IsEmpty()) { UE_LOG(LogMoba, Warning, TEXT("%s"), *MobaLangue::Tr(TEXT("SERVEUR : « mot_de_passe » ne sert plus, ce serveur est ouvert à tout le monde"))); } } PortServeur = Num(TEXT("port"), PortServeur); Salon.Difficulte = FMath::Clamp(Num(TEXT("difficulte"), 1), 0, 2);
	const TArray<TSharedPtr<FJsonValue>>* L = nullptr; if (J->TryGetArrayField(TEXT("cartes"), L)) { for (const TSharedPtr<FJsonValue>& V : *L) { const int32 i = DeNom(V->AsString()); if (i >= 0) { Tournee.Add(i); } else { UE_LOG(LogMoba, Warning, TEXT("%s"), *MobaLangue::Tr(FString::Printf(TEXT("SERVEUR : carte inconnue « %s »"), *V->AsString()))); } } }
	if (Tournee.Num()) { Salon.Carte = Tournee[0]; } Salon.Taille = Num(TEXT("par_equipe"), 0); if (Salon.Taille <= 0) { Salon.Taille = LaCarte(Salon.Carte).Equipe; } FString D; if (J->TryGetStringField(TEXT("depart"), D)) { bDepartAuto = D.Equals(TEXT("auto"), ESearchCase::IgnoreCase); }
	Minimum = FMath::Clamp(Num(TEXT("minimum"), Minimum), 1, 50); AttenteAuto = FMath::Clamp(Num(TEXT("attente"), AttenteAuto), 5, 600);
	J->TryGetStringField(TEXT("central"), AdresseC); J->TryGetStringField(TEXT("cle_central"), CleC); J->TryGetBoolField(TEXT("parties_auto"), bAutoC);
	FMobaChoixMonde& M = Moba::GChoixMonde; J->TryGetStringField(TEXT("monde"), M.Nom); FString Gr; if (J->TryGetStringField(TEXT("graine"), Gr) && !Gr.TrimStartAndEnd().IsEmpty()) { M.Graine = Moba::GraineDe(Gr); } Places = Num(TEXT("places"), Places); Salon.Terre = FMath::Clamp(Num(TEXT("terre"), 0) - 1, -1, 3); J->TryGetBoolField(TEXT("garder_inventaire"), M.bGarde); J->TryGetBoolField(TEXT("foyers_proteges"), M.bProtege);
}
/** Les mods d'abord : ils peuvent apporter la carte que la configuration demande. */
void UMobaEnLigne::ModsServeur(const FString& Fichier)
{
	FString T; if (FParse::Value(FCommandLine::Get(), TEXT("MobaMods="), T)) { MobaMods::Locaux(); }
	else
	{
		TArray<FString> Ids; bool bTous = true; TSharedPtr<FJsonObject> J; const TArray<TSharedPtr<FJsonValue>>* Js = nullptr; if (FFileHelper::LoadFileToString(T, *Fichier) && FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(T), J) && J.IsValid() && J->TryGetArrayField(TEXT("mods"), Js)) { bTous = false; for (const TSharedPtr<FJsonValue>& V : *Js) { Ids.Add(V->AsString()); } }
		MobaMods::Recompose(MobaMods::Nommes(Ids, bTous));
	}
	Blocs.Reset(); for (const FMobaMod& M : MobaMods::EnService()) { MobaMods::Emballe(M.Dossier, Blocs.AddDefaulted_GetRef()); }
}
void UMobaEnLigne::DitMods(FGens& P)
{
	FMobaPli A; ERetour K = ERetour::Mods; int32 N = MobaMods::EnService().Num(); A.V(K); A.Nb(N); for (int32 i = 0; i < N; ++i) { const FMobaMod& M = MobaMods::EnService()[i]; FString X = M.Id, Y = M.Nom, Z = M.Marque; uint32 T = Blocs[i].Num(); A.Txt(X, 80); A.Txt(Y, 60); A.Txt(Z, 40); A.V(T); } if (P.L) { P.L->Dis(A.O); }
}
/** Quelqu'un qui vivait ici sous son ancien nom chiffre retrouve son sac et ses terres. */
void UMobaEnLigne::Herite(FGens& P, AMobaTerres* T) { if (P.Ancien && T && !T->ParId(P.Id) && T->ParId(P.Ancien)) { T->Rebaptise(P.Ancien, P.Id); T->Sauve(); UE_LOG(LogMoba, Display, TEXT("%s"), *MobaLangue::Tr(FString::Printf(TEXT("SERVEUR : %s retrouve ses affaires"), *P.Nom))); } if (T) { P.Ancien = 0; } }
/** Une personne a tout ce qu'il faut pour jouer ici : elle prend place. */
void UMobaEnLigne::Entre(FGens& P)
{
	P.bMods = true; bSale = true; P.Depuis = FPlatformTime::Seconds(); bHoteVenu |= IdHote && P.Id == IdHote; if ((Salon.Etape == EMobaEtape::Salon || bTerres()) && P.Siege < 0) { P.Siege = Libre(Pres(P)); }
	if (!bTerres() && Salon.Etape == EMobaEtape::Choix && P.Siege < 0 && Salon.Reste > 20) { P.Siege = Libre(Pres(P)); if (P.Siege >= 0 && Salon.bHasard) { P.Hero = Pioche(P); } }      // il a encore le temps de choisir
	if (bTerres()) { const AMobaGameMode* G = AMobaGameMode::Get(GetGameInstance()); if (G && G->Terres) { Herite(P, G->Terres); } const FMobaHabitant* B = G && G->Terres ? G->Terres->ParId(P.Id) : nullptr; if (B) { P.Hero = Heros(B->Hero); } Systeme(FString::Printf(TEXT("%s arrive"), *P.Nom)); return; }
	P.bVenu = true; if (P.bRemplace) { P.bRemplace = false; Systeme(FString::Printf(TEXT("%s remplace l’ordinateur : %s"), *P.Nom, *Moba::Heroes()[FMath::Max(0, P.Hero)].Name)); } else if (P.bRetour || !bFile) { Systeme(P.bRetour ? FString::Printf(TEXT("%s est de retour"), *P.Nom) : FString::Printf(TEXT("%s arrive"), *P.Nom)); }
	if ((Salon.Etape == EMobaEtape::Chargement || Salon.Etape == EMobaEtape::Partie) && Dep.P.IsValidIndex(P.Siege)) { DitDepart(P); }
}
void UMobaEnLigne::OuvreServeur()
{
	Moba::GServeur = true; Moba::RegleNuee(4); { FString Fc; if (!FParse::Value(FCommandLine::Get(), TEXT("MobaConfig="), Fc)) { Fc = FPaths::ProjectDir() / TEXT("serveur.json"); } ModsServeur(Fc); } NomServeur = MobaLangue::Tr(TEXT("Partie de la Trame")); Salon.Carte = Moba::Cartes().IndexOfByPredicate([this](const FMobaCarte& C) { return GetGameInstance()->GetWorld()->GetMapName().EndsWith(C.Niveau); }); if (Salon.Carte < 0) { Salon.Carte = 0; } Salon.Taille = LaCarte(Salon.Carte).Equipe;
	const TCHAR* Cmd = FCommandLine::Get(); FString F; if (!FParse::Value(Cmd, TEXT("MobaConfig="), F)) { F = FPaths::ProjectDir() / TEXT("serveur.json"); } LitConfig(F);
	FParse::Value(Cmd, TEXT("MobaPort="), PortServeur); FParse::Value(Cmd, TEXT("MobaNom="), NomServeur); bPrivee = FParse::Param(Cmd, TEXT("MobaPrivee")); FString Id; if (FParse::Value(Cmd, TEXT("MobaHote="), Id)) { IdHote = FCString::Strtoui64(*Id, nullptr, 16); } FParse::Value(Cmd, TEXT("MobaParent="), Parent); if (Parent > 0) { Id = FPlatformMisc::GetEnvironmentVariable(TEXT("MOBA_HOTE")); if (!Id.IsEmpty()) { IdHote = FCString::Strtoui64(*Id, nullptr, 16); } } FParse::Value(Cmd, TEXT("MobaLanceA="), LanceA); FParse::Value(Cmd, TEXT("MobaAttente="), AttenteAuto);
	int32 C = Salon.Carte; if (FParse::Value(Cmd, TEXT("MobaCarte="), C)) { Salon.Carte = FMath::Clamp(C, 0, Moba::Cartes().Num() - 1); Salon.Taille = LaCarte(Salon.Carte).Equipe; Tournee.Reset(); } FParse::Value(Cmd, TEXT("MobaTaille="), Salon.Taille); FParse::Value(Cmd, TEXT("MobaDiff="), Salon.Difficulte); FParse::Value(Cmd, TEXT("MobaTerre="), Salon.Terre); if (LaCarte(Salon.Carte).Regle == EMobaRegle::Nuee) { Salon.Taille = FMath::Clamp(Salon.Taille, 1, 4); Moba::RegleNuee(Salon.Taille); }
	// Un monde ouvert ne se partage pas avec une tournee de cartes
	if (bTerres()) { Tournee.Reset(); } else if (Tournee.RemoveAll([](int32 X) { return LaCarte(X).Regle == EMobaRegle::Terres; })) { UE_LOG(LogMoba, Warning, TEXT("%s"), *MobaLangue::Tr(TEXT("SERVEUR : le mode survie se joue seul, mettez-le en premier dans « cartes »"))); }
	if (bTerres())
	{
		FMobaChoixMonde& M = Moba::GChoixMonde; FParse::Value(Cmd, TEXT("MobaPlaces="), Places); Places = FMath::Clamp(Places, 1, 50); FParse::Value(Cmd, TEXT("MobaMonde="), M.Nom); M.Nom.TrimStartAndEndInline(); FString Gr; if (FParse::Value(Cmd, TEXT("MobaGraine="), Gr)) { M.Graine = Moba::GraineDe(Gr); } if (M.Nom.IsEmpty()) { M.Nom = TEXT("monde"); } if (!M.Graine) { M.Graine = Moba::GraineDe(FString()); }
		M.bGarde |= FParse::Param(Cmd, TEXT("MobaGarde")); M.bProtege |= FParse::Param(Cmd, TEXT("MobaProtege")); M.Difficulte = FMath::Clamp(Salon.Difficulte, 0, 2); Moba::RegleMonde(Places);
	}
	NomServeur = Propre(NomServeur, 40); Salon.Nom = NomServeur; Salon.bPrivee = bPrivee; Salon.bAuto = bDepartAuto; ReglePartie(Salon.Carte, Salon.Taille, Salon.Difficulte, LaCarte(Salon.Carte).Regle == EMobaRegle::Melee && Salon.Taille > 1); if (bTerres()) { ComposeMonde(); }
	PrepareCentral(); LitComptes(); Prise = MakeShared<FMobaPrise>(); Prise->Patience = 45; Prise->Identite = GIdentite;
	// Fermer la fenetre du serveur : Windows previent depuis un autre fil et tue le jeu au retour. On le retient le temps de sauver le monde.
	if (!GFinServeur) { GFinServeur = FPlatformProcess::GetSynchEventFromPool(true); FCoreDelegates::GetApplicationWillTerminateDelegate().AddLambda([]() { if (!IsInGameThread()) { GFinServeur->Wait(4600); } }); }
	Prise->Accueille = [this](FMobaLien& L, FMobaPli& A) { return Accueille(L, A); }; Prise->Message = [this](FMobaLien& L, FMobaPli& A) { MessageServeur(L, A); }; Prise->Parti = [this](FMobaLien& L, const FString& P) { Parti(L, P); };
	Prise->Affiche = [this](FMobaAffiche& A) { A.Nom = NomServeur; A.Carte = (uint8)Salon.Carte; A.Joueurs = (uint8)FMath::Min(255, Gens.Num()); A.Places = (uint8)Salon.Places(); A.Phase = (uint8)Salon.Etape; A.Mods.Reset(); for (const FMobaMod& M : MobaMods::EnService()) { A.Mods += (A.Mods.IsEmpty() ? TEXT("") : TEXT(", ")) + M.Nom; } A.Mods.LeftInline(110); };
	bool bPort = Prise->Ouvre(PortServeur); for (const double T0 = FPlatformTime::Seconds(); !bPort && Parent > 0 && FPlatformTime::Seconds() - T0 < 8; ) { FPlatformProcess::Sleep(0.2f); bPort = Prise->Ouvre(PortServeur); }      // la partie d'avant finit de se fermer
	if (!bPort) { UE_LOG(LogMoba, Error, TEXT("%s"), *MobaLangue::Tr(FString::Printf(TEXT("SERVEUR : le port %d est deja pris"), PortServeur))); FPlatformMisc::RequestExit(false); return; }
	FMobaCapte::Part = [this](const TSharedPtr<TArray<uint8>>& O, const FVector* Lieu, const AMobaUnit* U, EMobaTeam Seul)
	{
		AMobaGameMode* G = AMobaGameMode::Get(GetGameInstance()); if (!G) { return; } const uint32 T = Heure();
		for (const TSharedPtr<FGens>& P : Gens)
		{
			if (!P->L || !P->bEnJeu || !G->Heroes.IsValidIndex(P->Siege)) { continue; } const AMobaHero* H = G->Heroes[P->Siege]; if (!H || (FMobaPour::Qui && FMobaPour::Qui != H) || (Seul != EMobaTeam::Neutral && Seul != H->Team)) { continue; }
			if (U ? !FMobaRegie::Voit(G, H, U) : (Lieu && !FMobaRegie::VoitLieu(G, H, *Lieu))) { continue; } P->L->Evenement(T, O);
		}
	};
	FMobaCapte::Dit = [this](AMobaHero* H, const TArray<uint8>& M)
	{
		const AMobaGameMode* G = AMobaGameMode::Get(GetGameInstance()); FMobaPli A; ERetour K = ERetour::Dit; A.V(K); A.O.Append(M); if ((bFile || bManche) && H && M.Num() && (EDit)M[0] == EDit::Fini) { FMobaPli F(M); uint8 X = 0; int32 Pl = 0; F.V(X); F.Nb(Pl); SortC(AMobaGameMode::Get(GetGameInstance()), H, Pl); } for (const TSharedPtr<FGens>& P : Gens) { if (P->bEnJeu && G && G->Heroes.IsValidIndex(P->Siege) && (!H || G->Heroes[P->Siege] == H)) { Envoie(*P, A); } }
	};
	if (GEngine) { GEngine->SetMaxFPS(bTerres() ? 60 : 30); } FMobaCadence::Ouvre(); OuvreCentral();
	UE_LOG(LogMoba, Display, TEXT("%s"), *MobaLangue::Tr(FString::Printf(TEXT("SERVEUR ouvert : « %s », port %d, carte %s, %d places%s"), *NomServeur, PortServeur, LaCarte(Salon.Carte).Niveau, Salon.Places(), bPrivee ? TEXT(", privée") : TEXT(""))));
}
UMobaEnLigne::FGens* UMobaEnLigne::De(const FMobaLien& L) { for (const TSharedPtr<FGens>& P : Gens) { if (P->L == &L) { return P.Get(); } } return nullptr; }
UMobaEnLigne::FGens* UMobaEnLigne::DuSiege(int32 K) { for (const TSharedPtr<FGens>& P : Gens) { if (K >= 0 && P->Siege == K) { return P.Get(); } } return nullptr; }
bool UMobaEnLigne::EstHote(const FGens& P) const
{
	if (IdHote) { return P.Id == IdHote; } if (bDepartAuto || bFile) { return false; } for (const TSharedPtr<FGens>& Q : Gens) { if (Q->L) { return Q.Get() == &P; } } return false;
}
int32 UMobaEnLigne::Libre(int32 Prefere) const
{
	const int32 N = Salon.Places(); TArray<bool> O; O.Init(false, N); int32 Nb[2] = { 0, 0 }; const bool bDeux = LaCarte(Salon.Carte).Total == 0; for (const TSharedPtr<FGens>& P : Gens) { if (O.IsValidIndex(P->Siege)) { O[P->Siege] = true; if (bDeux) { ++Nb[Salon.Camp(P->Siege)]; } } }
	if (O.IsValidIndex(Prefere) && !O[Prefere]) { return Prefere; } const int32 Camp = Nb[1] < Nb[0] ? 1 : 0; for (int32 Tour = 0; Tour < 2; ++Tour) { for (int32 k = 0; k < N; ++k) { if (!O[k] && (Tour || !bDeux || Salon.Camp(k) == Camp)) { return k; } } } return -1;
}
/** La place libre la plus proche de ceux avec qui il est venu : le meme camp. */
int32 UMobaEnLigne::Pres(const FGens& P) const
{
	if (P.Groupe) { for (const TSharedPtr<FGens>& Q : Gens) { if (Q.Get() == &P || Q->Groupe != P.Groupe || Q->Siege < 0) { continue; } for (int32 k = 0; k < Salon.Places(); ++k) { if (Salon.Allies(k, Q->Siege) && !Gens.ContainsByPredicate([k](const TSharedPtr<FGens>& X) { return X->Siege == k; })) { return k; } } } } return -1;
}
/** La recherche a amene quelqu'un ici. */
bool UMobaEnLigne::Venus() const { return Gens.ContainsByPredicate([](const TSharedPtr<FGens>& P) { return P->L && P->bMods && P->bAuto && P->Siege >= 0; }); }
int32 UMobaEnLigne::Assis() const { int32 N = 0; for (const TSharedPtr<FGens>& P : Gens) { N += P->L && P->bMods && P->Siege >= 0; } return N; }
void UMobaEnLigne::Envoie(FGens& P, FMobaPli& A) { if (P.L && P.bMods) { P.L->Dis(A.O); } }
void UMobaEnLigne::ATous(FMobaPli& A) { for (const TSharedPtr<FGens>& P : Gens) { Envoie(*P, A); } }
void UMobaEnLigne::Systeme(const FString& T) { FMobaPli A; ERetour K = ERetour::Dire; FString Q, S = T; bool bE = false, bS = true; A.V(K); A.Txt(Q, 24); A.Txt(S, 160); A.B(bE); A.B(bS); ATous(A); UE_LOG(LogMoba, Display, TEXT("%s"), *MobaLangue::Tr(FString::Printf(TEXT("SERVEUR : %s"), *T))); }

/** Ce serveur a un nom chiffre, et connait ceux qui y sont venus. Un monde emporte les siens avec lui. */
void UMobaEnLigne::LitComptes()
{
	Comptes.Reset(); SouciComptes.Reset(); FichierComptes = bTerres() ? Moba::DossierMonde(Moba::GChoixMonde.Nom) / TEXT("comptes.txt") : FPaths::ProjectSavedDir() / TEXT("serveur_comptes.txt"); GIdentite = 0;
	for (const FString& F : { FichierComptes, FichierComptes + TEXT(".avant") })
	{
		TArray<uint8> O; const int32 E = Moba::LitEntier(F, O); if (E == 1) { continue; }
		// Tenue par un autre programme : en refaire une neuve rendrait tout le monde inconnu. On attend qu'elle se lise
		if (E == 2) { SouciComptes = TEXT("Le serveur ne peut pas encore lire la liste de ses joueurs : réessayez dans un instant"); UE_LOG(LogMoba, Error, TEXT("%s"), *MobaLangue::Tr(FString::Printf(TEXT("SERVEUR : %s est tenu par un autre programme"), *F))); return; }
		FString T; FFileHelper::BufferToString(T, O.GetData(), O.Num()); TArray<FString> L; T.ParseIntoArrayLines(L); GIdentite = L.Num() ? FCString::Strtoui64(*L[0], nullptr, 16) : 0;
		if (!GIdentite) { UE_LOG(LogMoba, Error, TEXT("%s"), *MobaLangue::Tr(FString::Printf(TEXT("SERVEUR : %s est abime, mis de cote"), *F))); IFileManager::Get().Move(*(FPaths::GetPath(F) / TEXT("comptes_illisible_") + FDateTime::Now().ToString(TEXT("%Y%m%d_%H%M%S")) + TEXT(".txt")), *F, true, true); continue; }
		for (int32 i = 1; i < L.Num(); ++i) { FString X, Y; if (L[i].Split(TEXT(" "), &X, &Y) && (Y = Y.TrimStartAndEnd()).Len() == 40) { FSHAHash K; K.FromString(Y); if (IdDe(K) == FCString::Strtoui64(*X, nullptr, 16)) { Comptes.Add(IdDe(K), K); } } } break;
	}
	if (!GIdentite) { const FGuid G = FGuid::NewGuid(); GIdentite = (((uint64)G.A << 32) | G.B) ^ (((uint64)G.C << 32) | G.D); GIdentite = GIdentite ? GIdentite : 1; EcritComptes(); }
}
void UMobaEnLigne::EcritComptes()
{
	if (!bTerres() && Moba::Essai()) { return; } FString T = FString::Printf(TEXT("%016llx\n"), GIdentite); for (const auto& X : Comptes) { T += FString::Printf(TEXT("%016llx %s\n"), X.Key, *X.Value.ToString()); }
	IFileManager& I = IFileManager::Get(); if (I.FileExists(*FichierComptes)) { I.Copy(*(FichierComptes + TEXT(".avant")), *FichierComptes); } const FTCHARToUTF8 U(*T); TArray<uint8> O; O.Append((const uint8*)U.Get(), U.Length()); if (!Moba::EcritEntier(FichierComptes, O)) { UE_LOG(LogMoba, Error, TEXT("%s"), *MobaLangue::Tr(FString::Printf(TEXT("SERVEUR : %s ne s'ecrit pas"), *FichierComptes))); }
}
FString UMobaEnLigne::Accueille(FMobaLien& L, FMobaPli& A)
{
	if (!SouciComptes.IsEmpty()) { return SouciComptes; } const uint32 Canal = L.Canal(); const FAttendu* Att = Canal ? Attendus.Find(Canal) : nullptr; if (Canal && !Att) { return FMobaPrise::Patiente; } if (!Canal && bFile) { return TEXT("Ce serveur tient une partie réservée à ses joueurs"); }
	uint64 Id = 0, Ancien = 0; FString Nom; int32 Icone = 0, Poste = 1, Heros_ = 0; bool bH = false, bNeuf = false; FSHAHash K; A.B(bH);
	if (bH) { FSHAHash Pr; A.Brut(Pr.Hash, 20); if (IdHote && Pr == Hache(&IdHote, 8, L.Temoin.Hash, 20)) { Id = IdHote; } }
	else
	{
		int32 N = 0; A.Nb(N); if (N < 0 || N > KTours) { return TEXT("Demande illisible"); } for (int32 i = 0; i < N; ++i) { uint64 X = 0; FSHAHash Pr; A.V(X); A.Brut(Pr.Hash, 20); const FSHAHash* Q = Comptes.Find(X); if (!Id && Q && Pr == Hache(Q->Hash, 20, L.Temoin.Hash, 20)) { Id = X; } }
		A.B(bNeuf); if (bNeuf) { A.Brut(K.Hash, 20); A.V(Ancien); } bNeuf = bNeuf && !Id; if (bNeuf) { Id = IdDe(K); }
	}
	A.Txt(Nom, 24); A.Nb(Icone); A.Nb(Poste); A.Nb(Heros_); if (!A.Bon()) { return TEXT("Demande illisible"); } TSharedPtr<FGens> P; if (Att) { bNeuf = false; Ancien = 0; Nom = Att->Pseudo; Icone = Att->Icone; const FString Non = AccueilleC(*Att, P, Id); if (!Non.IsEmpty()) { return Non; } } if (!Id) { return bH ? TEXT("Demande illisible") : Inconnu; }
	if (bPrivee && !Canal && !(IdHote && Id == IdHote)) { return TEXT("Cette partie est privée : seuls les amis de la personne qui l’a ouverte peuvent entrer"); }      // par son adresse, on ne sait pas qui arrive
	if (Bannis.Contains(Id)) { return TEXT("L’hôte vous a retiré de la partie"); } if (bTerres() && !Moba::GSouciMonde.IsEmpty()) { return Moba::GSouciMonde; }
	if (Heros_ != MobaMods::Heros0()) { return TEXT("Ce serveur n’a pas la même version du jeu"); }
	for (const TSharedPtr<FGens>& Q : Gens) { if (Q->Id == Id) { P = Q; } } const bool bRetour = P.IsValid() && (!bFile || P->bVenu);
	if (bTerres() && P.IsValid())      // la meme personne revient avant qu'on ait vu qu'elle etait partie
	{
		if (P->bEnJeu && P->Siege >= 0) { if (AMobaGameMode* G = AMobaGameMode::Get(GetGameInstance()); G && G->Terres) { G->Terres->Part(P->Siege); } } if (Dep.P.IsValidIndex(P->Siege)) { Dep.P[P->Siege] = FMobaDepart::FQui(); } P->bTenue = P->bLogis = P->bVeut = P->bVerrou = false; P->Hero = -1;
	}
	if (!P.IsValid()) { if (bTerres() && Gens.Num() >= Places) { return TEXT("Ce monde est plein"); } if (Gens.Num() >= Salon.Places() + 10) { return TEXT("Ce serveur est plein"); } P = MakeShared<FGens>(); P->Num = ProchainNum++; P->Id = Id; Gens.Add(P); }
	if (bNeuf && !Comptes.Contains(Id) && Comptes.Num() < 20000) { Comptes.Add(Id, K); EcritComptes(); } if (Ancien && Ancien != IdHote) { P->Ancien = Ancien; }
	FMobaLien* Vieux = P->L; P->L = &L; L.Joueur = P->Num; if (Vieux && Vieux != &L) { Prise->Chasse(*Vieux, TEXT("Votre place est reprise depuis un autre jeu")); }
	Nom = Propre(Nom, 18); if (Nom.IsEmpty()) { Nom = TEXT("Joueur"); } FString N = Nom; for (int32 i = 2; Gens.ContainsByPredicate([&](const TSharedPtr<FGens>& Q) { return Q != P && Q->Nom == N; }); ++i) { N = FString::Printf(TEXT("%s %d"), *Nom, i); } P->Nom = N;
	P->bAuto = Att && Att->bAuto; P->Groupe = Att ? Att->Groupe : 0; P->Compte = Att ? Att->Compte : IdHote && Id == IdHote ? CompteHote : 0; P->Icone = FMath::Clamp(Icone, 0, FMobaProfil::NbIcones - 1); P->Poste = FMath::Clamp(Poste, 0, 4); P->bCharge = P->bEnJeu = false; P->Charge = P->NomsDits = 0; bSale = true;
	if (P->Ancien && bTerres()) { if (const AMobaGameMode* G = AMobaGameMode::Get(GetGameInstance()); G && G->Terres) { Herite(*P, G->Terres); } } P->bRetour = bRetour; P->bMods = false; P->Donne = 0; DitMods(*P); return FString();      // la suite quand ses mods sont en place : Entre
}
void UMobaEnLigne::Parti(FMobaLien& L, const FString& Pourquoi)
{
	FGens* P = De(L); if (!P) { return; } const FString Nom = P->Nom; const int32 K = P->Siege; P->L = nullptr; const bool bJouait = P->bEnJeu; P->bEnJeu = P->bCharge = false; bSale = true; if (!P->bMods && K < 0) { Gens.RemoveAll([P](const TSharedPtr<FGens>& Q) { return Q.Get() == P; }); return; }
	if (bTerres())
	{
		AMobaGameMode* G = AMobaGameMode::Get(GetGameInstance()); if (G && G->Terres && bJouait) { G->Terres->Part(K); } if (G && G->Tenus.IsValidIndex(K)) { G->Tenus[K] = -1; } if (Dep.P.IsValidIndex(K)) { Dep.P[K] = FMobaDepart::FQui(); }
		Gens.RemoveAll([P](const TSharedPtr<FGens>& Q) { return Q.Get() == P; }); Systeme(FString::Printf(TEXT("%s s’en va"), *Nom)); UE_LOG(LogMoba, Display, TEXT("%s"), *MobaLangue::Tr(FString::Printf(TEXT("SERVEUR : depart (%s), %d personnes"), *Pourquoi, Gens.Num()))); return;
	}
	if (Salon.Etape == EMobaEtape::Partie && K >= 0) { Tient(AMobaGameMode::Get(GetGameInstance()), K, false); Systeme(bJouait ? FString::Printf(TEXT("%s a quitté la partie : l’ordinateur prend sa place"), *Nom) : FString::Printf(TEXT("%s est parti pendant le chargement"), *Nom)); return; }
	if (Salon.Etape != EMobaEtape::Chargement || K < 0) { Gens.RemoveAll([P](const TSharedPtr<FGens>& Q) { return Q.Get() == P; }); } Systeme(FString::Printf(TEXT("%s s’en va"), *Nom)); UE_LOG(LogMoba, Display, TEXT("%s"), *MobaLangue::Tr(FString::Printf(TEXT("SERVEUR : depart (%s)"), *Pourquoi)));
}
/** Une personne prend un champion a l'ordinateur, ou le lui rend. */
void UMobaEnLigne::Tient(AMobaGameMode* G, int32 K, bool bPersonne)
{
	if (!G || !G->Heroes.IsValidIndex(K) || !G->Heroes[K]) { return; } AMobaHero* H = G->Heroes[K]; const FGens* P = DuSiege(K); H->bPlayer = bPersonne; H->bBot = !bPersonne; if (G->Tenus.IsValidIndex(K)) { G->Tenus[K] = bPersonne && P ? P->Num : -1; } if (bPersonne && P) { H->Personne = P->Nom; } if (!H->bDead && H->Vol == 0) { H->OrderStop(); }
}
bool UMobaEnLigne::Pris(int32 Hero, const FGens& P) const { if (bTerres()) { return false; } for (const TSharedPtr<FGens>& Q : Gens) { if (Q.Get() != &P && Q->bVerrou && Q->Hero == Hero && (LaCarte(Salon.Carte).Total > 0 || Salon.Allies(Q->Siege, P.Siege))) { return true; } } return false; }
int32 UMobaEnLigne::Pioche(const FGens& P) const
{
	TArray<int32> L; const int32 Ca = FMath::Min(1, Salon.Camp(FMath::Max(0, P.Siege))); for (int32 h = 0; h < Moba::Heroes().Num(); ++h) { if (!Bancs[Ca].Contains(h) && !Gens.ContainsByPredicate([h](const TSharedPtr<FGens>& Q) { return Q->Hero == h; })) { L.Add(h); } } return L.Num() ? L[FMath::RandRange(0, L.Num() - 1)] : 0;
}
void UMobaEnLigne::ReglePartie(int32 Carte, int32 Taille, int32 Diff, bool bHasard)
{
	const FMobaCarte& C = LaCarte(Carte); Salon.Carte = Moba::Cartes().IndexOfByPredicate([&C](const FMobaCarte& X) { return &X == &C; }); Moba::RegleTaille(Salon.Carte, C.Regle == EMobaRegle::Melee && !C.bMod ? Taille : 0); Salon.Taille = C.Regle == EMobaRegle::Nuee ? FMath::Clamp(Taille, 1, 4) : C.Total > 0 ? 1 : C.Equipe; if (C.Regle == EMobaRegle::Nuee) { Moba::RegleNuee(Salon.Taille); } Salon.Difficulte = FMath::Clamp(Diff, 0, 2); Salon.bHasard = C.bHasard || (bHasard && C.Regle == EMobaRegle::Melee);
	for (const TSharedPtr<FGens>& P : Gens) { if (P->Siege >= Salon.Places()) { P->Siege = -1; } } for (const TSharedPtr<FGens>& P : Gens) { if (P->Siege < 0 && P->bMods) { P->Siege = Libre(); } } bSale = true;
}
void UMobaEnLigne::Change(EMobaEtape E, float Reste) { if (E != EMobaEtape::Partie && E != EMobaEtape::Bilan) { bManche = false; } Salon.Etape = E; Salon.Reste = Reste; bSale = true; SalonT = 0; UE_LOG(LogMoba, Display, TEXT("%s"), *MobaLangue::Tr(FString::Printf(TEXT("SERVEUR : etape %d, %d personnes"), (int32)E, Gens.Num()))); }
void UMobaEnLigne::Choisir()
{
	Bancs[0].Reset(); Bancs[1].Reset(); for (const TSharedPtr<FGens>& P : Gens) { if (P->Siege < 0 && P->bMods) { P->Siege = Libre(); } P->Hero = -1; P->bVerrou = false; P->Relances = 2; P->bCharge = P->bEnJeu = P->bOrdi = false; P->Charge = 0; }
	if (Salon.bHasard) { for (const TSharedPtr<FGens>& P : Gens) { if (P->Siege >= 0) { P->Hero = Pioche(*P); } } } Change(EMobaEtape::Choix, Salon.bHasard ? 45 : 60);
}
/** Les personnes gardent ce qu'elles ont choisi ; l'ordinateur complete avec des champions qui vont aux postes restants. */
void UMobaEnLigne::Compose()
{
	const FMobaCarte& C = LaCarte(Salon.Carte); const int32 N = Salon.Places(), E = C.Total > 0 ? N : Salon.Taille; Dep = FMobaDepart(); Dep.Carte = Salon.Carte; Dep.Taille = Salon.Taille; Dep.Difficulte = Salon.Difficulte; Dep.P.SetNum(N); if (C.Regle == EMobaRegle::Nuee) { Moba::RegleNuee(N); Dep.Terre = Salon.Terre < 0 ? FMath::RandRange(0, 3) : Salon.Terre; AMobaNuee::TerreChoisie = Dep.Terre; }
	TArray<int32> Reste; for (int32 h = 0; h < Moba::Heroes().Num(); ++h) { Reste.Add(h); } for (int32 i = Reste.Num() - 1; i > 0; --i) { Reste.Swap(i, FMath::RandRange(0, i)); }
	for (const TSharedPtr<FGens>& P : Gens) { if (P->Siege < 0) { continue; } if (P->Hero < 0 || (!P->bVerrou && Pris(P->Hero, *P))) { P->Hero = Pioche(*P); } P->bVerrou = true; Reste.RemoveSingle(P->Hero); }
	for (int32 De0 = 0; De0 < N; De0 += E)
	{
		TArray<int32> Postes; if (C.Total > 0) { Postes.Init(3, E); } else { Postes = C.Postes; Postes.SetNum(E); } TArray<int32> Mis; Mis.Init(-1, E);
		for (int32 i = 0; i < E; ++i) { const FGens* P = DuSiege(De0 + i); if (P && Postes.Contains(P->Poste)) { Mis[i] = P->Poste; Postes.RemoveSingle(P->Poste); } } for (int32 i = 0; i < E; ++i) { if (Mis[i] < 0 && DuSiege(De0 + i)) { Mis[i] = Postes[0]; Postes.RemoveAt(0); } } for (int32& X : Mis) { if (X < 0) { X = Postes[0]; Postes.RemoveAt(0); } }
		for (int32 i = 0; i < E; ++i)
		{
			FMobaDepart::FQui& Q = Dep.P[De0 + i]; Q.Poste = Mis[i];
			if (const FGens* P = DuSiege(De0 + i)) { Q.Hero = P->Hero; Q.Num = P->Num; Q.Nom = P->Nom; Q.Chroma = P->Chroma; Q.Sorts[0] = P->Sorts[0]; Q.Sorts[1] = P->Sorts[1]; Q.Page = P->Page; FMemory::Memcpy(Q.Atelier, P->Atelier, sizeof(Q.Atelier)); continue; }
			int32 H = -1; if (C.Regle == EMobaRegle::Classique) { for (int32 m = 3; m > 0 && H < 0; --m) { for (int32 h : Reste) { if (AMobaGameMode::Convient(h, Q.Poste) >= m) { H = h; break; } } } } if (H < 0) { H = Reste.Num() ? Reste[0] : FMath::RandRange(0, Moba::Heroes().Num() - 1); } Reste.RemoveSingle(H);
			Q.Hero = H; Q.Page = MobaPages::Conseil(H); MobaPages::SortsConseil(H, Q.Poste == 2 && C.Regle == EMobaRegle::Classique, Q.Sorts);
		}
	}
	FString Eq; if (FParse::Value(FCommandLine::Get(), TEXT("MobaEquipe="), Eq, false)) { TArray<FString> L; Eq.ParseIntoArray(L, TEXT("+")); for (int32 i = 0; i < FMath::Min(N, L.Num()); ++i) { FMobaDepart::FQui& Q = Dep.P[i]; Q.Hero = FMath::Max(0, Heros(FCString::Atoi(*L[i]))); if (Q.Num < 0) { Q.Page = MobaPages::Conseil(Q.Hero); } } }
	bFinDite = false; Change(EMobaEtape::Chargement, 90); for (const TSharedPtr<FGens>& P : Gens) { if (P->L && P->Siege >= 0) { DitDepart(*P); } } if (GEngine) { GEngine->SetMaxFPS(60); } Ouvre(Salon.Carte);
}
// ------------------------------------------------------------------ Monde partage
bool UMobaEnLigne::bTerres() const { return LaCarte(Salon.Carte).Regle == EMobaRegle::Terres; }
/** Le monde tourne deja : qui arrive choisit son champion, puis entre. */
EMobaEtape UMobaEnLigne::EtapeDe(const FGens& P) const { return bTerres() && Salon.Etape == EMobaEtape::Partie && !P.bLogis ? EMobaEtape::Choix : Salon.Etape; }
void UMobaEnLigne::ComposeMonde()
{
	Dep = FMobaDepart(); Dep.Carte = Salon.Carte; Dep.Taille = 1; Dep.Difficulte = Salon.Difficulte; Dep.P.SetNum(Salon.Places()); Change(EMobaEtape::Chargement, 0);
}
void UMobaEnLigne::TickMonde(AMobaGameMode* G)
{
	AMobaTerres* T = G->Terres; if (!T) { return; } if (!Moba::GSouciMonde.IsEmpty()) { const FString Non = Moba::GSouciMonde; while (Gens.Num()) { const TSharedPtr<FGens> P = Gens[0]; if (P->L) { Prise->Chasse(*P->L, Non); } Gens.Remove(P); } return; } const double Now = FPlatformTime::Seconds(); int32 La = 0;
	for (const TSharedPtr<FGens>& P : Gens)
	{
		if (!P->L || !P->bMods) { continue; } ++La; if (P->Siege < 0) { P->Siege = Libre(); } if (!Dep.P.IsValidIndex(P->Siege) || !G->Heroes.IsValidIndex(P->Siege)) { continue; } const int32 K = P->Siege; FMobaDepart::FQui& Q = Dep.P[K];
		if (!P->bLogis)
		{
			// Deja venu : on reprend son champion ; sinon il faut en verrouiller un
			Herite(*P, T); const FMobaHabitant* B = T->ParId(P->Id); const bool bConnu = B && Heros(B->Hero) >= 0; if (bConnu ? !P->bTenue && Now - P->Depuis < 4 : !P->bVerrou || P->Hero < 0) { continue; }
			if (bConnu) { P->Hero = B->Hero; } P->bLogis = true; P->bVeut = false; Q.Hero = P->Hero; Q.Poste = P->Poste; Q.Num = P->Num; Q.Nom = P->Nom; Q.Chroma = P->Chroma; Q.Sorts[0] = P->Sorts[0]; Q.Sorts[1] = P->Sorts[1]; Q.Page = P->Page; Dep.Graine = T->M->G->Graine; Dep.Monde = T->NomMonde; Dep.bGarde = T->bGarde; Dep.Difficulte = T->Difficulte; Dep.bIci = true; Dep.Ici = B && B->bP ? B->P : T->Naissance(); bSale = true; DitDepart(*P); continue;
		}
		if (P->bVeut && !P->bEnJeu && G->IsPlaying() && G->CorpsPret(Q.Hero))      // son corps se lit a cote : personne ne s'arrete
		{
			P->bVeut = false; G->Gens[K].Nom = P->Nom; G->Gens[K].Chroma = Q.Chroma; G->Gens[K].Page = Q.Page; G->Sorts[K][0] = Q.Sorts[0]; G->Sorts[K][1] = Q.Sorts[1]; G->Postes[K] = (EMobaRole)Q.Poste; if (!T->Arrive(K, P->Id, P->Nom, Q.Hero)) { continue; } P->bEnJeu = true; P->NomsDits = 0; Tient(G, K, true); bSale = true; UE_LOG(LogMoba, Display, TEXT("%s"), *MobaLangue::Tr(FString::Printf(TEXT("SERVEUR : %s joue, place %d"), *P->Nom, K)));
		}
		if (P->bEnJeu && G->Heroes[K] && G->Heroes[K]->HeroIdx != P->Hero) { P->Hero = Q.Hero = G->Heroes[K]->HeroIdx; bSale = true; }
	}
	const int32 Im = La ? 60 : 15; if (Im != ImagesS && GEngine) { ImagesS = Im; GEngine->SetMaxFPS(Im); }
}
void UMobaEnLigne::DitDepart(FGens& P)
{
	P.bCharge = P.bEnJeu = false; P.Charge = P.NomsDits = 0; FMobaDepart D = Dep; D.MaPlace = P.Siege; D.Moi = Moba::Alias(P.Id); if (bTerres()) { for (FMobaDepart::FQui& Q : D.P) { if (Q.Num < 0) { Q.Hero = P.Hero; } } }      // une place vide n'apporte pas un autre corps a charger
	 FMobaPli A; ERetour K = ERetour::Depart; A.V(K); D.Plie(A); Envoie(P, A); if (Salon.Etape == EMobaEtape::Partie) { FMobaPli B; ERetour Kb = ERetour::Go; B.V(Kb); Envoie(P, B); }
}
void UMobaEnLigne::DitSalon()
{
	auto Fiche = [this](const FGens& P) { FMobaSalon::FSiege X; X.Num = P.Num; X.Nom = P.Nom; X.Icone = P.Icone; X.Hero = P.Hero; X.Chroma = P.Chroma; X.Sorts[0] = P.Sorts[0]; X.Sorts[1] = P.Sorts[1]; X.Charge = P.Charge; X.Ping = P.L ? FMath::RoundToInt(P.L->Ping) : 0; X.bVerrou = P.bVerrou; X.bHote = EstHote(P); X.bLa = P.L != nullptr && (!bTerres() || P.bEnJeu || EtapeDe(P) == EMobaEtape::Choix); return X; };
	for (const TSharedPtr<FGens>& Q : Gens)
	{
		if (!Q->L || !Q->bMods) { continue; } FMobaSalon E = Salon; E.Etape = EtapeDe(*Q); if (bTerres()) { E.Reste = 0; } E.S.Reset(); E.S.SetNum(Salon.Places()); E.Debout.Reset(); E.MaPlace = Q->Siege; E.MonNum = Q->Num; E.Relances = Q->Relances; E.Banc.Reset(); if (Salon.bHasard && Q->Siege >= 0) { E.Banc = Bancs[FMath::Min(1, Salon.Camp(Q->Siege))]; }
		for (const TSharedPtr<FGens>& P : Gens)
		{
			if (P->L && !P->bMods && P->Siege < 0) { continue; } FMobaSalon::FSiege X = Fiche(*P); if (Salon.Etape == EMobaEtape::Choix && P != Q && !Salon.Allies(P->Siege, Q->Siege)) { X.Hero = -1; X.Chroma = 0; }       // ce que prend l'adversaire ne se voit qu'au chargement
			if (E.S.IsValidIndex(P->Siege)) { E.S[P->Siege] = X; } else { E.Debout.Add(X); }
		}
		if (Salon.Etape >= EMobaEtape::Chargement && !bTerres()) { for (int32 i = 0; i < E.S.Num() && i < Dep.P.Num(); ++i) { E.S[i].Hero = Dep.P[i].Hero; } }
		FMobaPli A; ERetour K = ERetour::Salon; A.V(K); E.Plie(A); Envoie(*Q, A);
	}
}
void UMobaEnLigne::MessageServeur(FMobaLien& L, FMobaPli& A)
{
	FGens* P = De(L); if (!P) { return; } AMobaGameMode* G = AMobaGameMode::Get(GetGameInstance()); EAller K = (EAller)0; A.V(K); const EMobaEtape E = EtapeDe(*P); const bool bHote = EstHote(*P);
	if (!P->bMods)      // tant que ses mods arrivent, rien d'autre n'est ecoute
	{
		if (K == EAller::VeutMod)
		{
			int32 I = -1; uint32 De0 = 0; A.Nb(I); A.V(De0); int64 Tot = 1 << 20; for (const TArray<uint8>& X : Blocs) { Tot += 2 * (int64)X.Num(); } if (!A.Bon() || !Blocs.IsValidIndex(I) || De0 >= (uint32)Blocs[I].Num() || P->Donne > Tot) { return; }
			FMobaPli B; ERetour R = ERetour::Morceau; int32 N = FMath::Min(TailleMorceau, Blocs[I].Num() - (int32)De0); B.V(R); B.Nb(I); B.V(De0); B.Brut(Blocs[I].GetData() + De0, N); P->Donne += N; L.Dis(B.O); return;
		}
		if (K == EAller::ModsOk) { int32 H = 0, I = 0, C = 0; A.Nb(H); A.Nb(I); A.Nb(C); if (!A.Bon() || H != Moba::Heroes().Num() || I != Moba::Items().Num() || C != Moba::Cartes().Num()) { Prise->Chasse(L, TEXT("Les mods de ce serveur n’ont pas pu être mis en place chez vous")); return; } Entre(*P); } return;
	}
	switch (K)
	{
	case EAller::Place: { int32 S = -1; A.Nb(S); if (A.Bon() && E == EMobaEtape::Salon && S >= 0 && S < Salon.Places() && !DuSiege(S)) { P->Siege = S; bSale = true; } return; }
	case EAller::Regle: { int32 C = 0, T = 0, D = 0; bool bH = false; A.Nb(C); A.Nb(T); A.Nb(D); A.B(bH); int32 Te = -1; A.Nb(Te); if (A.Bon() && bHote && E == EMobaEtape::Salon && LaCarte(C).Regle != EMobaRegle::Terres && !(Venus() && (C != Salon.Carte || T != Salon.Taille))) { Salon.Terre = FMath::Clamp(Te, -1, 3); ReglePartie(C, T, D, bH); } return; }
	case EAller::Lance: if (bHote && E == EMobaEtape::Salon && Assis() > 0) { Choisir(); } return;
	case EAller::Dire:
	{
		FString T; bool bEq = false; A.Txt(T, 160); A.B(bEq); T = Propre(T, 140); const double Now = FPlatformTime::Seconds(); P->Paroles.RemoveAll([Now](double X) { return Now - X > 6; }); if (!A.Bon() || T.IsEmpty() || P->Paroles.Num() >= 5) { return; } P->Paroles.Add(Now);
		FMobaPli B; ERetour R = ERetour::Dire; bool bS = false; B.V(R); B.Txt(P->Nom, 24); B.Txt(T, 160); B.B(bEq); B.B(bS); for (const TSharedPtr<FGens>& Q : Gens) { if (!bEq || Salon.Allies(Q->Siege, P->Siege)) { Envoie(*Q, B); } } return;
	}
	case EAller::Vise: { int32 H = -1; A.Nb(H); H = Heros(H); if (A.Bon() && E == EMobaEtape::Choix && !P->bVerrou && !Salon.bHasard && P->Siege >= 0 && !Pris(H, *P)) { P->Hero = H; bSale = true; } return; }
	case EAller::Verrou: if (E == EMobaEtape::Choix && P->Hero >= 0 && P->Siege >= 0 && !Pris(P->Hero, *P)) { P->bVerrou = true; bSale = true; } return;
	case EAller::Tenue: { int32 C = 0, S[2] = { 0, 1 }, Po = 1; FMobaPage Pg = P->Page; A.Nb(C); PlieSorts(A, S); A.Nb(Po); PliePage(A, Pg); uint8 At[20] = {}; for (uint8& X : At) { A.V(X); } if (A.Bon() && E <= EMobaEtape::Choix) { FMemory::Memcpy(P->Atelier, At, sizeof(At)); P->Chroma = FMath::Clamp(C, 0, 6); P->Sorts[0] = S[0]; P->Sorts[1] = S[1]; P->Poste = FMath::Clamp(Po, 0, 4); P->Page = Pg; P->bTenue = true; bSale = true; } return; }
	case EAller::Relance: if (E == EMobaEtape::Choix && Salon.bHasard && P->Relances > 0 && !P->bVerrou && P->Siege >= 0) { --P->Relances; const int32 H = Pioche(*P); Bancs[FMath::Min(1, Salon.Camp(P->Siege))].AddUnique(P->Hero); P->Hero = H; bSale = true; } return;
	case EAller::Banc: { int32 i = -1; A.Nb(i); if (E == EMobaEtape::Choix && Salon.bHasard && P->Siege >= 0 && !P->bVerrou) { TArray<int32>& B = Bancs[FMath::Min(1, Salon.Camp(P->Siege))]; if (B.IsValidIndex(i)) { Swap(B[i], P->Hero); bSale = true; } } return; }
	case EAller::Charge: { int32 C = 0; bool b = false; A.Nb(C); A.B(b); if (E == EMobaEtape::Chargement || E == EMobaEtape::Partie) { P->Charge = FMath::Clamp(C, 0, 100); P->bCharge = b; bSale |= E == EMobaEtape::Chargement; } return; }
	case EAller::EnJeu: if (bTerres()) { P->bVeut = P->bLogis; return; } if (E == EMobaEtape::Partie && P->Siege >= 0 && !P->bEnJeu) { P->bEnJeu = true; P->bOrdi = false; Tient(G, P->Siege, true); UE_LOG(LogMoba, Display, TEXT("%s"), *MobaLangue::Tr(FString::Printf(TEXT("SERVEUR : %s joue, place %d"), *P->Nom, P->Siege))); } return;
	case EAller::Ordre: if (E == EMobaEtape::Partie && P->bEnJeu && G && G->Heroes.IsValidIndex(P->Siege)) { AMobaHero* H = G->Heroes[P->Siege]; if (H && !H->bBot) { FMobaPour Pr(H); FMobaOrdre::Joue(G, H, A); } } return;
	case EAller::Chasse: { int32 N = 0; A.Nb(N); if (bHote) { for (const TSharedPtr<FGens>& Q : Gens) { if (Q->Num == N && Q.Get() != P && Q->L) { Bannis.Add(Q->Id); Prise->Chasse(*Q->L, TEXT("L’hôte vous a retiré de la partie")); return; } } } return; }
	case EAller::Remplace: if (G) { PrendOrdi(G, *P); } return;
	case EAller::Arrete: if (bHote && Parent > 0) { if (bManche && E == EMobaEtape::Partie && Gens.ContainsByPredicate([P](const TSharedPtr<FGens>& Q) { return Q->L != nullptr && Q.Get() != P; })) { UE_LOG(LogMoba, Display, TEXT("%s"), *MobaLangue::Tr(TEXT("SERVEUR : l’hote s’en va, les autres finissent la partie"))); return; } UE_LOG(LogMoba, Display, TEXT("%s"), *MobaLangue::Tr(TEXT("SERVEUR : l’hote ferme la partie"))); FPlatformMisc::RequestExit(false); } return;
	default: return;
	}
}
/** Quelqu'un arrive en cours de partie : il prend la place d'un ordinateur. */
void UMobaEnLigne::PrendOrdi(AMobaGameMode* G, FGens& P_)
{
	{
		FGens* P = &P_; if (bTerres() || Salon.Etape != EMobaEtape::Partie || P->Siege >= 0 || !G->IsPlaying()) { return; } int32 S = Libre(Pres(*P)); if (const AMobaArene* Ar = G->Arene()) { S = -1; for (int32 k = 0; k < G->Heroes.Num(); ++k) { if (!DuSiege(k) && Ar->Duos.IsValidIndex(k / 2) && !Ar->Duos[k / 2].Place) { S = k; break; } } } if (!Dep.P.IsValidIndex(S) || !G->Heroes.IsValidIndex(S) || (G->Survie && G->Heroes[S]->bDead)) { return; }
		P->Siege = S; P->bOrdi = true; P->Hero = Dep.P[S].Hero; Dep.P[S].Num = P->Num; Dep.P[S].Nom = P->Nom; bSale = true; DitDepart(*P); Systeme(FString::Printf(TEXT("%s remplace l’ordinateur : %s"), *P->Nom, *Moba::Heroes()[P->Hero].Name)); if (bManche) { DitManche(); }
	}
}
void UMobaEnLigne::TickServeur(AMobaGameMode* G, float Dt)
{
	if (Prise.IsValid() && !SouciComptes.IsEmpty() && FPlatformTime::Seconds() - ComptesT > 5) { LitComptes(); ComptesT = FPlatformTime::Seconds(); if (SouciComptes.IsEmpty()) { Prise->Identite = GIdentite; UE_LOG(LogMoba, Display, TEXT("%s"), *MobaLangue::Tr(TEXT("SERVEUR : la liste des joueurs se lit de nouveau"))); } }      // personne n'est entre : attendre ne gene personne
	TickCentral(FPlatformTime::Seconds()); if (!Prise.IsValid()) { return; } if (bOuvreMonde) { bOuvreMonde = false; Ouvre(Salon.Carte); return; } const double Now = FPlatformTime::Seconds(); Salon.Reste = FMath::Max(0.f, Salon.Reste - Dt); SalonT -= Dt; const int32 Nb = Assis();
	switch (Salon.Etape)
	{
	case EMobaEtape::Salon:
		if (bFile) { break; } if (LanceA > 0 && Nb >= LanceA) { Choisir(); break; }
		// L'hote est parti : le salon ferme avec lui
		if (Parent > 0 && IdHote && bHoteVenu && !bTerres()) { HoteT = Gens.ContainsByPredicate([this](const TSharedPtr<FGens>& P) { return P->Id == IdHote && P->L; }) ? 0 : HoteT + Dt; if (HoteT > 10) { UE_LOG(LogMoba, Display, TEXT("%s"), *MobaLangue::Tr(TEXT("SERVEUR : l’hote ferme la partie"))); Prise->Ferme(TEXT("L’hôte a fermé la partie")); Prise.Reset(); FPlatformMisc::RequestExit(false); return; } }
		// Des gens de la recherche attendent : la partie part toute seule, meme si l'hote ne la lance pas
		if (const bool bSeule = bDepartAuto || Venus(); bSeule != Salon.bAuto) { Salon.bAuto = bSeule; Salon.Reste = 0; VideT = 0; bSale = true; }
		if (Salon.bAuto && VideT > 0 && Nb >= Salon.Places() && Salon.Reste > 5) { Salon.Reste = 5; bSale = true; }
		if (Salon.bAuto) { if (Nb < Minimum) { if (Salon.Reste > 0) { Salon.Reste = 0; bSale = true; } VideT = 0; } else if (VideT <= 0) { VideT = 1; Salon.Reste = AttenteAuto; bSale = true; } else if (Salon.Reste <= 0) { VideT = 0; Choisir(); } }
		break;
	case EMobaEtape::Choix:
	{
		if (!Nb) { Change(EMobaEtape::Salon, 0); VideT = 0; break; } bool bTous = true; for (const TSharedPtr<FGens>& P : Gens) { bTous &= P->bVerrou || P->Siege < 0; } if (bTous && Salon.Reste > (LanceA ? 1.f : 12.f)) { Salon.Reste = LanceA ? 1 : 12; bSale = true; } if (Salon.Reste <= 0) { Compose(); } break;
	}
	case EMobaEtape::Chargement:
	{
		if (!G || !G->Loading()) { break; } if (bTerres()) { if (G->bPret) { G->bGo = true; Change(EMobaEtape::Partie, 0); ImageT = 0; } break; } if (bFile && G->bPret && !bPretDit) { bPretDit = true; Salon.Reste = 100; FParse::Value(FCommandLine::Get(), TEXT("MobaChargeMax="), Salon.Reste); bSale = true; if (FilC.IsValid()) { FilC->Dit(FMobaEnvoi(TEXT("pret"))); } } bool bTous = true; for (const TSharedPtr<FGens>& P : Gens) { bTous &= P->Siege < 0 || (!P->L && !bFile) || P->bCharge; }
		if (G->bPret && (bTous || Salon.Reste <= 0)) { G->bGo = true; Change(EMobaEtape::Partie, 0); for (const TSharedPtr<FGens>& P : Gens) { P->bOrdi = P->Siege >= 0 && (!P->L || !P->bCharge); if (P->bOrdi) { Tient(G, P->Siege, false); } } FMobaPli A; ERetour K = ERetour::Go; A.V(K); for (const TSharedPtr<FGens>& P : Gens) { if (P->Siege >= 0) { Envoie(*P, A); } } VideT = ImageT = 0; if (bFile && FilC.IsValid()) { DitPresence(); FilC->Dit(FMobaEnvoi(TEXT("debut"))); } if (!bFile) { DitManche(); } }
		break;
	}
	case EMobaEtape::Partie:
	{
		if (!G || G->Phase == EMobaPhase::Select) { break; } if (bTerres()) { TickMonde(G); } else { for (int32 i = 0; i < Gens.Num(); ++i) { if (Gens[i]->bAuto && Gens[i]->L && Gens[i]->bMods && Gens[i]->Siege < 0) { PrendOrdi(G, *Gens[i]); } } if (G->MatchTime > 20) { for (const TSharedPtr<FGens>& P : Gens) { if (P->Siege >= 0 && !P->bEnJeu && !P->bOrdi) { P->bOrdi = true; Tient(G, P->Siege, false); } } } VideT = Nb || bFile ? 0 : VideT + Dt; if (VideT > 90) { UE_LOG(LogMoba, Display, TEXT("%s"), *MobaLangue::Tr(TEXT("SERVEUR : plus personne, la partie s’arrete"))); Change(EMobaEtape::Salon, 0); Gens.RemoveAll([](const TSharedPtr<FGens>& P) { return !P->L; }); VideT = 0; Ouvre(Salon.Carte); break; } }
		for (const TSharedPtr<FGens>& P : Gens) { const int32 N = MobaMiroir::Noms.Num(); if (P->L && P->Siege >= 0 && P->NomsDits < N) { FMobaPli A; ERetour K = ERetour::Noms; int32 De0 = P->NomsDits; A.V(K); A.Nb(De0); int32 C = N - De0; A.Nb(C); for (int32 i = De0; i < N; ++i) { FString S = MobaMiroir::Noms[i].ToString(); A.Txt(S, 80); } Envoie(*P, A); P->NomsDits = N; } }
		// Jusqu'a douze personnes, chacun recoit tous les pas du serveur, soixante par seconde ; au-dela, un sur deux
		ImageT -= Dt; const float Pas = Nb > 12 ? 1.f / 30 : 0.f; if (ImageT <= 0.004f) { ImageT = FMath::Max(ImageT + Pas, 0.f); bool bPhoto = false; const uint32 T = Heure(); for (const TSharedPtr<FGens>& P : Gens) { if (!P->L || !P->bEnJeu || !G->Heroes.IsValidIndex(P->Siege) || !G->Heroes[P->Siege]) { continue; } if (!bPhoto) { bPhoto = true; Regie.Photo(G, Pas > 0 ? 1 : 2); } TArray<FMobaEntite> E; Regie.Pour(G, G->Heroes[P->Siege], E); P->L->Montre(T, MoveTemp(E)); } }
		if (G->Phase == EMobaPhase::Ended && !bFinDite) { bFinDite = true; if (bFile || bManche) { FinC(G); } FMobaPli A; ERetour K = ERetour::Fin; EMobaTeam W = G->Winner; FVector P = G->FinEn; A.V(K); A.V(W); MobaMiroir::Lieu(A, P); A.R(G->MatchTime); ATous(A); Change(EMobaEtape::Bilan, bFile ? 20 : LanceA ? 6 : 25); }
		break;
	}
	case EMobaEtape::Bilan:
		if (bFile) { if (Salon.Reste <= 0 && (bFinPartie || Now - FinT > 90)) { LibereC(); } break; }
		if (Salon.Reste <= 0) { if (Tournee.Num() > 1) { TourneeI = (TourneeI + 1) % Tournee.Num(); ReglePartie(Tournee[TourneeI], 5, Salon.Difficulte, true); } Gens.RemoveAll([](const TSharedPtr<FGens>& P) { return !P->L; }); for (const TSharedPtr<FGens>& P : Gens) { P->bEnJeu = P->bCharge = P->bVerrou = false; P->Hero = -1; P->Charge = 0; if (P->Siege < 0 && P->bMods) { P->Siege = Libre(); } } LanceA = 0; VideT = 0; Change(EMobaEtape::Salon, 0); if (GEngine) { GEngine->SetMaxFPS(30); } Ouvre(Salon.Carte); }
		break;
	}
	if (!Prise.IsValid()) { return; } if (SalonT <= 0 && (bSale || (Salon.Etape == EMobaEtape::Partie && SalonT < -4))) { bSale = false; SalonT = Salon.Etape == EMobaEtape::Chargement ? 0.35f : 0.12f; DitSalon(); }
	JournalT -= Dt; if (JournalT <= 0 && Salon.Etape == EMobaEtape::Partie && G && (Nb || !bTerres()))
	{
		JournalT = 15; int64 O = 0; float Pi = 0; int32 n = 0; for (const TSharedPtr<FGens>& P : Gens) { if (P->L) { O += P->L->Envoyes; Pi = FMath::Max(Pi, P->L->Ping); ++n; } } UE_LOG(LogMoba, Display, TEXT("%s"), *MobaLangue::Tr(FString::Printf(TEXT("SERVEUR t=%.0f : %d joueurs, %.1f Ko/s par joueur, ping %.0f ms, %.0f images/s, %d noms"), G->MatchTime, n, FMath::Max<int64>(0, O - OctetsAv) / 15.0 / 1024 / FMath::Max(1, n), Pi, 1 / FMath::Max(0.001, FApp::GetDeltaTime()), MobaMiroir::Noms.Num()))); OctetsAv = O;
	}
	Prise->Pousse();
	if (Parent > 0) { static double Vu = 0; if (Now - Vu > 3) { Vu = Now; const bool bSuite = bManche && Salon.Etape >= EMobaEtape::Partie && Gens.ContainsByPredicate([](const TSharedPtr<FGens>& P) { return P->L != nullptr; });      // une partie publique va jusqu'au bout pour les autres
			if (!bSuite && !FPlatformProcess::IsApplicationRunning(Parent)) { UE_LOG(LogMoba, Display, TEXT("%s"), *MobaLangue::Tr(TEXT("SERVEUR : l’hote a ferme son jeu"))); Prise->Ferme(TEXT("L’hôte a fermé la partie")); Prise.Reset(); FPlatformMisc::RequestExit(false); } } }
}

// =====================================================================================
//  Joueur
// =====================================================================================
uint64 Moba::MonIdentite()
{
	static uint64 MonId = 0; if (MonId) { return MonId; } FString S; const TCHAR* Cmd = FCommandLine::Get();
	if (FParse::Value(Cmd, TEXT("MobaId="), S) || (!Moba::Essai() && GConfig->GetString(SectL, TEXT("Moi"), S, GGameUserSettingsIni))) { MonId = FCString::Strtoui64(*S, nullptr, 16); }
	if (!MonId) { const FGuid Gu = FGuid::NewGuid(); MonId = ((uint64)Gu.A << 32) ^ ((uint64)Gu.B << 16) ^ Gu.C ^ ((uint64)Gu.D << 20); if (!Moba::Essai()) { GConfig->SetString(SectL, TEXT("Moi"), *FString::Printf(TEXT("%016llx"), MonId), GGameUserSettingsIni); GConfig->Flush(false, GGameUserSettingsIni); } }
	return MonId;
}
uint64 Moba::GMoiIci = 1;
/** Ce que les autres voient d'une identite : assez pour dire « c'est le meme », rien pour la prendre. */
uint64 Moba::Alias(uint64 Id) { if (!Id) { return 0; } static TMap<uint64, uint64> Vus; static uint64 De = 0; if (De != GIdentite || Vus.Num() > 4000) { De = GIdentite; Vus.Reset(); } if (const uint64* X = Vus.Find(Id)) { return *X; } return Vus.Add(Id, Premiers(Hache(&GIdentite, 8, &Id, 8))); }
void UMobaEnLigne::OuvreJoueur()
{
	Moba::GServeur = false; MobaMods::Locaux(); FString S; const TCHAR* Cmd = FCommandLine::Get();
	MonId = Moba::MonIdentite();
	if (GConfig->GetString(SectL, TEXT("Adresses"), S, GGameUserSettingsIni)) { S.ParseIntoArray(Adresses, TEXT(";")); }
	// Les serveurs frequentes avant les cles par serveur connaissent encore l'ancienne identite : eux seuls, une fois par monde (la meme adresse peut en tenir plusieurs)
	if (GConfig->GetString(SectL, TEXT("Anciens"), S, GGameUserSettingsIni)) { S.ParseIntoArray(Anciens, TEXT(";")); } else if (!Moba::Essai()) { Anciens = Adresses; GConfig->SetString(SectL, TEXT("Anciens"), *FString::Join(Anciens, TEXT(";")), GGameUserSettingsIni); }
	if (!Moba::Essai() && GConfig->GetString(SectL, TEXT("Serveurs"), S, GGameUserSettingsIni)) { TArray<FString> L; S.ParseIntoArray(L, TEXT(";")); for (const FString& X : L) { FString Q, N; if (X.Split(TEXT(":"), &Q, &N)) { Connus.Add(FCString::Strtoui64(*Q, nullptr, 16), FMath::Clamp(FCString::Atoi(*N), 1, KTours)); } } }
	GConfig->GetInt(SectL, TEXT("Port"), PortHote, GGameUserSettingsIni); PortHote = FMath::Clamp(PortHote, 1024, 65535);
	FMobaOrdre::Envoie = [this](EOrdre K, const TArray<uint8>& O)
	{
		// Un ordre part tout de suite, sans attendre la fin de l'image. Des destinations qui se suivent de trop pres : la derniere compte.
		const double Now = FPlatformTime::Seconds(); auto Part = [this](const TArray<uint8>& X) { Demande(EAller::Ordre, [&X](FMobaPli& A) { A.O.Append(X); }); if (Prise.IsValid()) { Prise->Pousse(); } };
		if (K == EOrdre::Va) { if (Now - VaT < 0.03) { VaEnAttente = O; } else { VaT = Now; VaEnAttente.Reset(); Part(O); } return; }
		if (K != EOrdre::Curseur && K != EOrdre::Reglages && VaEnAttente.Num()) { const TArray<uint8> X = MoveTemp(VaEnAttente); VaEnAttente.Reset(); Part(X); } Part(O);
	};
	if (FParse::Value(Cmd, TEXT("MobaRejoint="), S)) { Rejoint(S); }
	else if (FParse::Param(Cmd, TEXT("MobaHeberge"))) { int32 C = 0; int32 Pt = PortHote; FParse::Value(Cmd, TEXT("MobaCarte="), C); FParse::Value(Cmd, TEXT("MobaPort="), Pt); Heberge(TEXT("Essai"), C, FParse::Param(Cmd, TEXT("MobaPrivee")), Pt); }
}
void UMobaEnLigne::Demande(EAller K, TFunctionRef<void(FMobaPli&)> F) { FMobaLien* L = Prise.IsValid() ? Prise->Serveur() : nullptr; if (!L) { return; } FMobaPli A; A.V(K); F(A); L->Dis(A.O); }
void UMobaEnLigne::Raccorde(const FString& Vers)
{
	const bool bRelais = VaC.Jeton.Num() == 16; auto Entree = [this, bRelais, bHote = Enfant.IsValid() && !bRelais, bSuite = bInscrire](uint64 Srv, const FSHAHash& Temoin)
	{
		FMobaPli E; bool bH = bHote; ServeurVu = Srv; TourVu = 0; E.B(bH); if (bRelais) { int32 N = 0; bool bNeuf = false; E.Nb(N); E.B(bNeuf); } else if (bH) { FSHAHash Pr = Hache(&MonId, 8, Temoin.Hash, 20); E.Brut(Pr.Hash, 20); }
		else
		{
			int32 N = FMath::Clamp(Connus.FindRef(Srv), 0, KTours); E.Nb(N); for (int32 i = 0; i < N; ++i) { const FSHAHash K = ClePour(MonId, Srv, i); uint64 X = IdDe(K); FSHAHash Pr = Hache(K.Hash, 20, Temoin.Hash, 20); E.V(X); E.Brut(Pr.Hash, 20); }
			bool bNeuf = (!N || bSuite) && N < KTours; E.B(bNeuf); if (bNeuf) { FSHAHash K = ClePour(MonId, Srv, N); uint64 An = Anciens.Contains(Ou) ? MonId : 0; E.Brut(K.Hash, 20); E.V(An); TourVu = N + 1; }
		}
		const FMobaProfil& P = FMobaProfil::Moi(); FString Nom = Propre(P.Nom, 18); FParse::Value(FCommandLine::Get(), TEXT("MobaMonNom="), Nom); int32 Ic = P.Icone, Po = P.Poste, Nh = MobaMods::Heros0(); E.Txt(Nom, 24); E.Nb(Ic); E.Nb(Po); E.Nb(Nh); return E.O;
	};
	Prise = MakeShared<FMobaPrise>(); Prise->Patience = 45; Prise->Message = [this](FMobaLien&, FMobaPli& A) { MessageJoueur(A); }; Prise->Image = [this](TSharedPtr<FMobaImage> I) { if (bPartie && bJeuDit) { Reflet.Recoit(I); } }; Prise->Rejoint(Vers, Entree, VaC.Jeton); bSalon = false; ModsEtape = ModI = 0; Voulus.Reset(); Prets.Reset(); ModRecu.Empty();
}
void UMobaEnLigne::Rejoint(const FString& Vers) { VaC = FMobaVa(); Quete.Reset(); Souci.Reset(); Phrases.Reset(); Ou = Vers.TrimStartAndEnd(); bInscrire = false; Raccorde(Ou); }
/** Le serveur heberge dit au revoir a tous, sauve son monde s'il en a un, et s'arrete de lui-meme. */
void UMobaEnLigne::Arrete() { if (Prise.IsValid()) { Demande(EAller::Arrete, [](FMobaPli&) {}); Prise->Pousse(); } }
void UMobaEnLigne::HebergeIci(const FString& Nom, int32 Carte, bool bPrivee_, int32 Port, const FString& JetonDuService)
{
	const FMobaChoixMonde Mo = Moba::GChoixMonde; Quitte();
	// L'ancien serveur tient encore le port : on l'attend s'il ecrit un monde, sinon il a deja dit au revoir
	for (FMourant& X : Mourants) { if (!X.bMonde) { FPlatformProcess::TerminateProc(X.H, true); } const double T0 = FPlatformTime::Seconds(); while (FPlatformProcess::IsProcRunning(X.H) && FPlatformTime::Seconds() - T0 < 6) { FPlatformProcess::Sleep(0.05f); } }
	if (AMobaGameMode* G = AMobaGameMode::Get(GetGameInstance()); G && G->Terres && !G->Terres->bParti) { G->Terres->Libere(); }      // un monde regarde aux menus se rend a qui va le tenir
	bHoteMonde = LaCarte(Carte).Regle == EMobaRegle::Terres; Souci.Reset(); Phrases.Reset(); PortHote = FMath::Clamp(Port, 1024, 65535); if (!Moba::Essai()) { GConfig->SetInt(SectL, TEXT("Port"), PortHote, GGameUserSettingsIni); }
	FString Ms; for (const FMobaMod& M : MobaMods::Choix()) { Ms += (Ms.IsEmpty() ? TEXT("") : TEXT("+")) + M.Id; } if (Ms.IsEmpty()) { Ms = TEXT("aucun"); }
	FString Args; if (!FPlatformProperties::RequiresCookedData()) { Args = FString::Printf(TEXT("\"%s\" "), *FPaths::ConvertRelativePathToFull(FPaths::GetProjectFilePath())); }
	auto Sur = [](const FString& S) { return S.Replace(TEXT("\""), TEXT("'")).Replace(TEXT("\\"), TEXT("/")); }; bInscrire = false; if (UMobaCentral* Ce = UMobaCentral::Moi()) { Ce->Manche = 0; }
	Args += FString::Printf(TEXT("/Game/Moba/Maps/%s -game -MobaServeur -nullrhi -nosound -unattended -nosplash -nopause -NoSound -RenderOffScreen -MobaPort=%d -MobaCarte=%d -MobaParent=%u -MobaNom=\"%s\" -MobaMods=\"%s\" -abslog=\"%s\""), LaCarte(Carte).Niveau, PortHote, Carte, FPlatformProcess::GetCurrentProcessId(), *Sur(Propre(Nom, 40)), *Sur(Ms), *FPaths::ConvertRelativePathToFull(FPaths::ProjectLogDir() / TEXT("serveur_heberge.log")));
	if (bPrivee_) { Args += TEXT(" -MobaPrivee"); } if (Moba::Essai()) { Args += TEXT(" ") + FPlatformMisc::GetEnvironmentVariable(TEXT("MOBA_ESSAI_SERVEUR")); }
	if (bHoteMonde) { FString N = Mo.Nom; FParse::Value(FCommandLine::Get(), TEXT("MobaMonde="), N); if (N.IsEmpty()) { N = TEXT("monde"); } int64 Gr = Mo.Graine; FString Gs; if (FParse::Value(FCommandLine::Get(), TEXT("MobaGraine="), Gs)) { Gr = Moba::GraineDe(Gs); } if (!Gr) { Gr = Moba::GraineDe(FString()); } Args += FString::Printf(TEXT(" -MobaMonde=\"%s\" -MobaGraine=%lld -MobaDiff=%d -MobaPlaces=%d%s"), *Sur(N), Gr, Mo.Difficulte, Mo.Places, Mo.bGarde ? TEXT(" -MobaGarde") : TEXT("")); }
	const UMobaCentral* Compte_ = UMobaCentral::Moi(); if (!JetonDuService.IsEmpty() && Compte_) { Args += FString::Printf(TEXT(" -MobaCentral=\"%s\""), *Sur(UMobaCentral::Adresse())); FPlatformMisc::SetEnvironmentVar(TEXT("MOBA_JETON"), *JetonDuService); FPlatformMisc::SetEnvironmentVar(TEXT("MOBA_COMPTE"), *FString::Printf(TEXT("%lld"), Compte_->Id)); }
	// L'identite passe a cote de la ligne de commande : aucune trace dans le journal
	FPlatformMisc::SetEnvironmentVar(TEXT("MOBA_HOTE"), *FString::Printf(TEXT("%016llx"), MonId)); ON_SCOPE_EXIT { for (const TCHAR* V : { TEXT("MOBA_HOTE"), TEXT("MOBA_JETON"), TEXT("MOBA_COMPTE") }) { FPlatformMisc::SetEnvironmentVar(V, TEXT("")); } };
	Enfant = FPlatformProcess::CreateProc(FPlatformProcess::ExecutablePath(), *Args, true, true, true, nullptr, -1, nullptr, nullptr); if (!Enfant.IsValid()) { Souci = TEXT("Le serveur n’a pas pu démarrer"); return; }
	OuvertureT = 0; Ou = FString::Printf(TEXT("127.0.0.1:%d"), PortHote); Raccorde(Ou);
}
void UMobaEnLigne::Hors() { Moba::GMiroir = false; Moba::GCampMoi = EMobaTeam::Blue; Moba::GVers.Reset(); Reflet.Vide(); bPartie = bGoRecu = bJeuDit = false; VaEnAttente.Reset(); }
void UMobaEnLigne::Quitte(const FString& Pourquoi)
{
	// Le service sait que l'on part : d'une partie trouvee, on ne sort pas pour de bon avant la fin
	const AMobaGameMode* G0 = AMobaGameMode::Get(GetGameInstance()); const bool bFinie = bPartie && G0 && G0->Phase == EMobaPhase::Ended; UMobaCentral* Ce = UMobaCentral::Moi(); int64 Suite = 0;
	// Chez soi, d'autres jouent encore une partie publique : elle continue sans nous jusqu'au bout
	if (Enfant.IsValid() && bPartie && !bFinie && Ce && Ce->Manche) { for (int32 i = 0; i < Salon.S.Num(); ++i) { if (i != Salon.MaPlace && Salon.S[i].Num >= 0 && Salon.S[i].bLa) { Suite = Ce->Manche; } } }
	if (VaC.Serveur || Enfant.IsValid()) { const FMobaVa Av = VaC; const bool bCoupe = bCoupure; VaC = FMobaVa(); if (Ce) { Ce->Quittee(Av, bFinie, bCoupe); } } bCoupure = false;
	const bool bRevient = bPartie; const bool bDoux = Enfant.IsValid() && Prise.IsValid() && Prise->Etat == 2; if (bDoux) { Arrete(); } if (Prise.IsValid()) { Prise->Ferme(); Prise.Reset(); }
	if (Enfant.IsValid()) { if (bDoux && Suite) { FPorteur Po; Po.Partie = Suite; Po.H = Enfant; Porteurs.Add(Po); } else if (bDoux) { Mourants.Add({ Enfant, FPlatformTime::Seconds(), bHoteMonde }); } else { FPlatformProcess::TerminateProc(Enfant, true); FPlatformProcess::CloseProc(Enfant); } Enfant.Reset(); } bHoteMonde = false;
	bSalon = false; Salon = FMobaSalon(); Souci = Pourquoi; Moba::RegleTaille(-1, 0); const bool bT = Moba::Carte().Regle == EMobaRegle::Terres; if (bRevient && bT) { Moba::GChoixMonde = FMobaChoixMonde(); } Moba::RegleMonde(1); Hors(); bModsLocaux = true; ModsEtape = ModI = 0; Voulus.Reset(); Prets.Reset(); ModRecu.Empty(); if (bRevient) { Ouvre(Moba::Carte().bMod || bT ? 0 : Moba::CarteIci()); }
}
void UMobaEnLigne::AuSalon() { if (!bPartie) { return; } if (UMobaCentral* Ce = UMobaCentral::Moi()) { Ce->Manche = 0; } Hors(); Ouvre(Moba::CarteIci()); }
void UMobaEnLigne::Place(int32 K) { Demande(EAller::Place, [K](FMobaPli& A) { int32 X = K; A.Nb(X); }); }
void UMobaEnLigne::Regle(int32 C, int32 T, int32 D, bool bH, int32 Te) { Demande(EAller::Regle, [=](FMobaPli& A) { int32 X = C, Y = T, Z = D, W = Te; bool b = bH; A.Nb(X); A.Nb(Y); A.Nb(Z); A.B(b); A.Nb(W); }); }
void UMobaEnLigne::Lance() { Demande(EAller::Lance, [](FMobaPli&) {}); }
void UMobaEnLigne::Chasse(int32 N) { Demande(EAller::Chasse, [N](FMobaPli& A) { int32 X = N; A.Nb(X); }); }
void UMobaEnLigne::Dire(const FString& T, bool bE) { const FString S = Propre(T, 140); if (!S.IsEmpty()) { Demande(EAller::Dire, [&](FMobaPli& A) { FString X = S; bool b = bE; A.Txt(X, 160); A.B(b); }); } }
void UMobaEnLigne::Vise(int32 H) { Demande(EAller::Vise, [H](FMobaPli& A) { int32 X = H; A.Nb(X); }); }
void UMobaEnLigne::Verrouille() { EnvoieTenue(); Demande(EAller::Verrou, [](FMobaPli&) {}); }
void UMobaEnLigne::Relance() { Demande(EAller::Relance, [](FMobaPli&) {}); }
void UMobaEnLigne::PrendBanc(int32 i) { Demande(EAller::Banc, [i](FMobaPli& A) { int32 X = i; A.Nb(X); }); }
void UMobaEnLigne::Remplace() { Demande(EAller::Remplace, [](FMobaPli&) {}); }
void UMobaEnLigne::EnvoieTenue()
{
	const FMobaProfil& P = FMobaProfil::Moi(); const int32 H = Salon.S.IsValidIndex(Salon.MaPlace) ? Salon.S[Salon.MaPlace].Hero : -1;
	Demande(EAller::Tenue, [&](FMobaPli& A) { int32 C = H >= 0 && H < FMobaProfil::NbPlaces ? P.Chroma[H] : 0, S[2] = { P.Sorts[0], P.Sorts[1] }, Po = P.Poste; FMobaPage Pg = MobaPages::Pour(FMath::Max(0, H)); A.Nb(C); PlieSorts(A, S); A.Nb(Po); PliePage(A, Pg); for (int32 k = 0; k < 20; ++k) { uint8 X = (uint8)FMath::Clamp<int32>(P.Atelier[k], 0, 255); A.V(X); } });
}
/** Ce serveur a garde notre cle : la prochaine fois, une preuve suffit. */
void UMobaEnLigne::Reconnu()
{
	bInscrire = false; if (!TourVu) { return; } Connus.Add(ServeurVu, TourVu); TourVu = 0; if (Moba::Essai()) { return; } FString S; for (const auto& X : Connus) { S += FString::Printf(TEXT("%s%016llx:%d"), S.IsEmpty() ? TEXT("") : TEXT(";"), X.Key, X.Value); }
	GConfig->SetString(SectL, TEXT("Serveurs"), *S, GGameUserSettingsIni); GConfig->Flush(false, GGameUserSettingsIni);
}
float UMobaEnLigne::Silence() const { return Prise.IsValid() && !Moba::Serveur() ? (float)Prise->Silence(FPlatformTime::Seconds()) : 0; }
float UMobaEnLigne::Ping() const { const FMobaLien* L = Prise.IsValid() ? Prise->Serveur() : nullptr; return L ? L->Ping : 0; }
void UMobaEnLigne::Cherche() { const double Now = FPlatformTime::Seconds(); if (!Quete.IsValid()) { Quete = MakeShared<FMobaPrise>(); QueteT = 0; } if (Now - QueteT > 2.5) { QueteT = Now; Quete->Cherche(Adresses); } }
void UMobaEnLigne::GardeAdresses() { if (Adresses.Num() > 12) { Adresses.SetNum(12); } if (!Moba::Essai()) { GConfig->SetString(SectL, TEXT("Adresses"), *FString::Join(Adresses, TEXT(";")), GGameUserSettingsIni); GConfig->Flush(false, GGameUserSettingsIni); } }

void UMobaEnLigne::MessageJoueur(FMobaPli& A)
{
	AMobaGameMode* G = AMobaGameMode::Get(GetGameInstance()); ERetour K = (ERetour)0; A.V(K);
	switch (K)
	{
	case ERetour::Salon:
	{
		FMobaSalon S; S.Plie(A); if (!A.Bon()) { UE_LOG(LogMoba, Warning, TEXT("EN LIGNE : salon illisible")); return; } const bool bNeuf = !bSalon; const EMobaEtape Av = Salon.Etape; Salon = MoveTemp(S); ++Recu; bSalon = true; bHoteDebout = false; for (const FMobaSalon::FSiege& X : Salon.Debout) { bHoteDebout |= X.Num == Salon.MonNum && X.bHote; }
		if (bNeuf) { Reconnu(); EnvoieTenue(); UE_LOG(LogMoba, Display, TEXT("EN LIGNE : au salon « %s », place %d"), *Salon.Nom, Salon.MaPlace); if (!Heberge() && !Ou.IsEmpty() && !VaC.Serveur) { Adresses.Remove(Ou); Adresses.Insert(Ou, 0); GardeAdresses(); } }
		if (Salon.Etape != Av || bNeuf) { Moba::RegleTaille(-1, 0); } if (LaCarte(Salon.Carte).Regle == EMobaRegle::Melee) { Moba::RegleTaille(Salon.Carte, Salon.Taille); } if (bTerres()) { Moba::RegleMonde(Salon.S.Num()); } if (!bPartie && LaCarte(Salon.Carte).Regle == EMobaRegle::Nuee) { Moba::RegleNuee(Salon.Taille); }
		if (bPartie && G) { for (int32 i = 0; i < Salon.S.Num(); ++i) { const int32 k = Moba::Place(i); if (G->Heroes.IsValidIndex(k) && G->Heroes[k]) { G->Heroes[k]->Personne = Salon.S[i].Num >= 0 && Salon.S[i].bLa ? Salon.S[i].Nom : FString(); if (bTerres() && G->Gens.IsValidIndex(k) && k > 0) { G->Gens[k].Nom = G->Heroes[k]->Personne; G->Gens[k].Chroma = Salon.S[i].Chroma; } } } }
		if (bPartie && Salon.MaPlace >= 0 && (Salon.Etape == EMobaEtape::Choix || (Salon.Etape == EMobaEtape::Salon && G && G->Phase != EMobaPhase::Ended))) { AuSalon(); } return;
	}
	case ERetour::Dire: { FMobaPhrase P; A.Txt(P.Qui, 24); A.Txt(P.Texte, 160); A.B(P.bEquipe); A.B(P.bSysteme); if (A.Bon()) { Phrases.Add(P); if (Phrases.Num() > 60) { Phrases.RemoveAt(0); } } return; }
	case ERetour::Depart:
	{
		FMobaDepart D; D.Plie(A); if (!A.Bon() || !D.P.IsValidIndex(D.MaPlace)) { return; } Dep = MoveTemp(D); const FMobaCarte& C = LaCarte(Dep.Carte); Hors(); if (C.Regle == EMobaRegle::Melee) { Moba::RegleTaille(Dep.Carte, Dep.Taille); }
		if (C.Regle == EMobaRegle::Terres) { Moba::RegleMonde(Dep.P.Num()); FMobaChoixMonde& W = Moba::GChoixMonde; W = FMobaChoixMonde(); W.Nom = Dep.Monde; W.Graine = Dep.Graine; W.Difficulte = Dep.Difficulte; W.bGarde = Dep.bGarde; W.bIci = Dep.bIci; W.Ici = Dep.Ici; Moba::GMoiIci = Dep.Moi ? Dep.Moi : 1; }
		const int32 N = Dep.P.Num(), M = Dep.MaPlace; TArray<int32> V; V.SetNum(N); if (C.Regle == EMobaRegle::Nuee) { Moba::RegleNuee(N); AMobaNuee::TerreChoisie = Dep.Terre; }
		if (C.Regle == EMobaRegle::Arene) { const int32 Du = M / 2; for (int32 i = 0; i < N; ++i) { V[i] = i; } V[0] = Du * 2; V[1] = Du * 2 + 1; V[M] = 0; V[M ^ 1] = 1; Moba::GCampMoi = (EMobaTeam)(3 + Du); }      // les duos s'echangent, pas les personnes
		else if (C.Total > 0) { for (int32 i = 0; i < N; ++i) { V[i] = i; } V[M] = 0; V[0] = M; Moba::GCampMoi = C.Regle == EMobaRegle::Terres || C.Regle == EMobaRegle::Nuee ? EMobaTeam::Blue : (EMobaTeam)(3 + M); }
		else { const int32 E = N / 2, De0 = M < E ? 0 : E; int32 k = 1; V[M] = 0; for (int32 i = 0; i < E; ++i) { if (De0 + i != M) { V[De0 + i] = k++; } } for (int32 i = 0; i < E; ++i) { V[(De0 ? 0 : E) + i] = E + i; } Moba::GCampMoi = De0 ? EMobaTeam::Red : EMobaTeam::Blue; }
		Moba::GVers = V; Moba::GMiroir = true; bPartie = true; bGoRecu = bJeuDit = false; Quete.Reset(); Ouvre(Dep.Carte); return;
	}
	case ERetour::Go: bGoRecu = true; if (bPartie && G) { G->bGo = true; } return;
	case ERetour::Dit: { if (!bPartie || !G) { return; } if (A.Reste() > 0 && (EDit)A.L[A.P] == EDit::Fini) { uint8 X = 0; int32 Pl = 0; A.V(X); A.Nb(Pl); if (AMobaNuee* Nu = G->Nuee()) { if (Nu->Tous.Num()) { Nu->Tous[0].Or = (float)Pl; } } else if (AMobaArene* Ar = G->Arene()) { Ar->Sort(Pl); } else if (G->Survie && G->PlayerHero) { if (AMobaSurvie::FCombattant* C = G->Survie->Trouve(G->PlayerHero)) { C->Place = Pl; C->bFini = true; } G->EndMatch(EMobaTeam::Red, G->PlayerHero->GetActorLocation()); } return; } FMobaDit::Entend(G, A); return; }
	case ERetour::Fin: { EMobaTeam W = EMobaTeam::Neutral; FVector P = FVector::ZeroVector; float T = 0; A.V(W); MobaMiroir::Lieu(A, P); A.R(T); if (A.Bon() && bPartie && G && G->Phase == EMobaPhase::Playing) { G->MatchTime = T; if (Moba::Camp(W) == EMobaTeam::Blue && G->Survie) { if (AMobaSurvie::FCombattant* C = G->Survie->Trouve(G->PlayerHero)) { C->Place = 1; } } if (AMobaNuee* Nu = G->Nuee()) { Nu->Clot(Moba::Camp(W) == EMobaTeam::Blue); } if (AMobaArene* Ar = G->Arene()) { Ar->Clot(Moba::Camp(W) == EMobaTeam::Blue); } G->EndMatch(Moba::Camp(W), P); } return; }
	case ERetour::Noms: { int32 De0 = 0, N = 0; A.Nb(De0); A.Nb(N); if (!A.Bon() || De0 < 0 || N < 0 || De0 > MobaMiroir::Noms.Num() || N > 4000 - FMath::Min(4000, De0)) { return; } MobaMiroir::Noms.SetNum(De0); for (int32 i = 0; i < N; ++i) { FString S; A.Txt(S, 80); MobaMiroir::Noms.Add(A.Bon() ? FName(*S) : FName(NAME_None)); } return; }
	case ERetour::Mods:
	{
		int32 N = 0; A.Nb(N); Voulus.Reset(); Prets.Reset(); ModI = 0; if (N < 0 || N > 32) { Quitte(TEXT("Ce serveur demande trop de mods")); return; } for (int32 i = 0; i < N; ++i) { FVoulu V; A.Txt(V.Id, 80); A.Txt(V.Nom, 60); A.Txt(V.Marque, 40); A.V(V.Taille); if (V.Marque.Len() != 40 || V.Taille < 8 || V.Taille > (49u << 20)) { A.bErr = true; } Voulus.Add(V); }
		if (!A.Bon()) { Quitte(TEXT("La liste des mods de ce serveur est illisible")); return; } ModsEtape = 1; if (N) { UE_LOG(LogMoba, Display, TEXT("EN LIGNE : ce serveur a %d mods"), N); } AvanceMods(); return;
	}
	case ERetour::Morceau:
	{
		int32 I = -1; uint32 De0 = 0; A.Nb(I); A.V(De0); const int32 N = A.Reste(); if (!A.Bon() || ModsEtape != 1 || I != ModI || !Voulus.IsValidIndex(ModI) || De0 != (uint32)ModRecu.Num() || N < 1 || ModRecu.Num() + (int64)N > Voulus[ModI].Taille) { return; } const int32 Av = ModRecu.AddUninitialized(N); A.Brut(ModRecu.GetData() + Av, N);
		if ((uint32)ModRecu.Num() < Voulus[ModI].Taille) { DemandeMorceaux(); return; } FString Mal; if (!MobaMods::Deballe(ModRecu, Voulus[ModI].Marque, Mal)) { const FString T = FString::Printf(TEXT("Mod « %s » : %s"), *Voulus[ModI].Nom, *Mal); Quitte(T); return; }
		UE_LOG(LogMoba, Display, TEXT("EN LIGNE : mod « %s » recu, %d octets"), *Voulus[ModI].Nom, ModRecu.Num()); ModRecu.Empty(); FMobaMod M; if (!MobaMods::Cherche(Voulus[ModI].Marque, M)) { Quitte(TEXT("Un mod reçu n’a pas pu être relu")); return; } AvanceMods(); return;
	}
	default: return;
	}
}
/** Passe sur les mods deja la ; demande le premier qui manque. */
void UMobaEnLigne::AvanceMods()
{
	for (; Voulus.IsValidIndex(ModI); ++ModI) { FMobaMod M; if (!MobaMods::Cherche(Voulus[ModI].Marque, M)) { ModRecu.Reset(); ModDemande = 0; DemandeMorceaux(); return; } M.Id = Voulus[ModI].Id; Prets.Add(M); } ModsEtape = 2;
}
void UMobaEnLigne::DemandeMorceaux()
{
	const uint32 T = Voulus[ModI].Taille; while (ModDemande < T && ModDemande < (uint32)ModRecu.Num() + 4 * TailleMorceau) { Demande(EAller::VeutMod, [this](FMobaPli& A) { int32 I = ModI; uint32 De0 = ModDemande; A.Nb(I); A.V(De0); }); ModDemande += TailleMorceau; }
}
float UMobaEnLigne::ModsPart() const { double T = 0, E = 0; for (int32 i = 0; i < Voulus.Num(); ++i) { T += Voulus[i].Taille; E += i < ModI ? Voulus[i].Taille : (i == ModI ? ModRecu.Num() : 0); } return T > 0 ? (float)(E / T) : 1; }
/** Les tables ne changent qu'aux menus, sur une carte du jeu : jamais sous les pieds d'une partie. */
bool UMobaEnLigne::PeutChanger(AMobaGameMode* G, const TArray<FMobaMod>& Ms)
{
	if (MobaMods::Pareil(Ms)) { return true; } if (!G || bPartie || G->Phase != EMobaPhase::Select || G->Loading()) { return false; } if (Moba::Carte().bMod) { Ouvre(0); return false; } return true;
}
void UMobaEnLigne::TickMods(AMobaGameMode* G)
{
	if (bModsLocaux && !EnLigne()) { const TArray<FMobaMod> Ms = MobaMods::Choix(); if (PeutChanger(G, Ms)) { bModsLocaux = false; MobaMods::Recompose(Ms); } }
	if (ModsEtape != 2 || !EnLigne() || !PeutChanger(G, Prets)) { return; } MobaMods::Recompose(Prets); ModsEtape = 0; Demande(EAller::ModsOk, [](FMobaPli& A) { int32 H = Moba::Heroes().Num(), I = Moba::Items().Num(), C = Moba::Cartes().Num(); A.Nb(H); A.Nb(I); A.Nb(C); });
}
void UMobaEnLigne::TickJoueur(AMobaGameMode* G, float Dt)
{
	TickMods(G); const double Now = FPlatformTime::Seconds(); for (int32 i = Mourants.Num() - 1; i >= 0; --i) { const bool bFin = !FPlatformProcess::IsProcRunning(Mourants[i].H), bTard = Now - Mourants[i].T > (Mourants[i].bMonde ? 60 : 12); if (!bFin && !bTard) { continue; } if (!bFin) { UE_LOG(LogMoba, Warning, TEXT("EN LIGNE : le serveur heberge ne s'est pas arrete, on le ferme")); FPlatformProcess::TerminateProc(Mourants[i].H, true); } FPlatformProcess::CloseProc(Mourants[i].H); Mourants.RemoveAt(i); }
	 if (Quete.IsValid()) { Quete->Passe(Now); } for (FMobaPhrase& P : Phrases) { P.Age += Dt; } if (!Prise.IsValid()) { return; }
	const TSharedPtr<FMobaPrise> Tenue = Prise; Tenue->Passe(Now, false); if (Prise != Tenue) { return; } Salon.Reste = FMath::Max(0.f, Salon.Reste - Dt);      // un message peut fermer la liaison pendant qu'elle parle
	if (Prise->Etat == 3)
	{
		// Un serveur qu'on vient de lancer met quelques secondes a ouvrir son port
		if (Prise->bRefus && Prise->Motif == Inconnu) { if (!bInscrire) { bInscrire = true; Raccorde(Ou); return; } Prise->Motif = TEXT("Ce serveur ne vous reconnaît pas"); }
		OuvertureT += Dt; if (Enfant.IsValid() && !bSalon && !Prise->bRefus && OuvertureT < 180 && FPlatformProcess::IsProcRunning(Enfant)) { static double Re = 0; if (Now - Re > 1) { Re = Now; Raccorde(Ou); } return; }
		const FString M = Prise->Motif.IsEmpty() ? FString(TEXT("La liaison avec le serveur est perdue")) : Prise->Motif; UE_LOG(LogMoba, Display, TEXT("EN LIGNE : fin de liaison (%s)"), *M);
		if (VaC.Partie && bPartie && G && G->Phase == EMobaPhase::Ended) { Prise->Ferme(); Prise.Reset(); return; }      // la partie est finie et le serveur s'en va : l'ecran de fin reste
		bCoupure = !Prise->bRefus; Quitte(M); return;
	}
	if (Enfant.IsValid() && !bSalon) { OuvertureT += Dt; }
	if (VaEnAttente.Num() && Now - VaT >= 0.03) { VaT = Now; const TArray<uint8> X = MoveTemp(VaEnAttente); VaEnAttente.Reset(); Demande(EAller::Ordre, [&X](FMobaPli& A) { A.O.Append(X); }); }
	if (bPartie && G)
	{
		if (G->Loading()) { ChargeT -= Dt; if (ChargeT <= 0 || (G->bPret && !bChargeDite)) { ChargeT = 0.5f; bChargeDite = G->bPret; Demande(EAller::Charge, [G](FMobaPli& A) { int32 C = G->bPret ? 100 : FMath::Clamp(FMath::RoundToInt(G->LoadProgress() * 100), 0, 99); bool b = G->bPret; A.Nb(C); A.B(b); }); } }
		else if (G->Phase != EMobaPhase::Select) { if (!bJeuDit) { bJeuDit = true; Reflet.Vide(); Demande(EAller::EnJeu, [](FMobaPli&) {}); } Reflet.Tick(G, Dt); }
	}
	static const bool bEssai = FParse::Param(FCommandLine::Get(), TEXT("MobaAuto")); if (bEssai) { Essai(G, Dt); }
}

/** Essais : quitte au moment demande (-MobaPartEtape= 0 connexion, 1 salon, 2 choix, 3 chargement, 4 partie), puis verifie que le menu est revenu. */
void UMobaEnLigne::EssaiPart(AMobaGameMode* G)
{
	static const int32 Quand = [] { int32 X = -1; FParse::Value(FCommandLine::Get(), TEXT("MobaPartEtape="), X); return X; }(); if (Quand < 0) { return; }
	static double Vu = 0, Parti = 0; static FString Dernier; const double Now = FPlatformTime::Seconds(); if (Souci != Dernier) { Dernier = Souci; UE_LOG(LogMoba, Display, TEXT("EN LIGNE : dit au joueur « %s »"), *Souci); }
	if (Parti > 0)
	{
		if (Now - Parti < 14) { return; } const bool bBon = G && !bPartie && !bSalon && !Moba::GMiroir && !Prise.IsValid() && G->Phase == EMobaPhase::Select && !G->Loading();
		UE_LOG(LogMoba, Display, TEXT("EN LIGNE : depart a l'etape %d %s (partie %d, salon %d, miroir %d, phase %d, carte %s)"), Quand, bBon ? TEXT("REUSSI") : TEXT("RATE"), bPartie, bSalon, Moba::GMiroir, G ? (int32)G->Phase : -1, Moba::Carte().Niveau); Parti = Now + 1e9; FPlatformMisc::RequestExit(false); return;
	}
	const int32 Ici = !bSalon ? 0 : !bPartie ? (Salon.Etape == EMobaEtape::Salon ? 1 : Salon.Etape == EMobaEtape::Choix ? 2 : 3) : G && G->Loading() ? 3 : G && G->IsPlaying() ? 4 : -1;
	if (Ici != Quand || (Quand == 0 && !Prise.IsValid())) { Vu = 0; return; } if (Vu == 0) { Vu = Now; } if (Now - Vu < (Quand == 4 ? 8 : 0.4)) { return; }
	Parti = Now; UE_LOG(LogMoba, Display, TEXT("EN LIGNE : le joueur d'essai quitte a l'etape %d"), Quand); Quitte();
}

/** Essais : un joueur automatique, qui passe par les memes ordres qu'une vraie personne. */
void UMobaEnLigne::Essai(AMobaGameMode* G, float Dt)
{
	if (!bSalon) { return; } EssaiT -= Dt; EssaiLog -= Dt;
	if (Salon.Etape == EMobaEtape::Salon && !bPartie && Hote() && EssaiT <= 0)
	{
		int32 Assis = 0; for (const FMobaSalon::FSiege& X : Salon.S) { Assis += X.Num >= 0; } static const bool bSeul = FParse::Param(FCommandLine::Get(), TEXT("MobaSeul")); static const bool bLaisse = FParse::Param(FCommandLine::Get(), TEXT("MobaSansLance")); if (!bLaisse && (Assis >= 2 || bSeul)) { EssaiT = bSeul ? 2 : 6; if (EssaiN++ == 0) { Dire(TEXT("Bonjour, on commence ?"), false); } else { UE_LOG(LogMoba, Display, TEXT("EN LIGNE : l'hote lance, %d personnes, %d phrases"), Assis, Phrases.Num()); Lance(); } } return;
	}
	if (Salon.Etape == EMobaEtape::Choix && !bPartie && Salon.MaPlace >= 0 && EssaiT <= 0)
	{
		EssaiT = 0.4f; const FMobaSalon::FSiege& Moi = Salon.S[Salon.MaPlace]; if (Moi.bVerrou) { return; } if (Moi.Hero >= 0) { Verrouille(); return; } int32 H = -1; if (!FParse::Value(FCommandLine::Get(), TEXT("MobaVeut="), H)) { H = FMath::RandRange(0, Moba::Heroes().Num() - 1); } Vise(H); return;
	}
	if (!bPartie || !G || !G->IsPlaying() || !G->PlayerHero) { return; } AMobaHero* H = G->PlayerHero;
	if (EssaiLog <= 0)
	{
		EssaiLog = 10; int32 V = 0; for (const AMobaUnit* U : G->Units) { V += IsValid(U) && U->Montre(); } UE_LOG(LogMoba, Display, TEXT("MIROIR t=%.0f : %d images, retard %.0f ms, ping %.0f ms, %d unites dont %d vues, %s niv %d, PV %.0f/%.0f, or %.0f, %d/%d/%d, en %.0f %.0f, %.0f images/s, score %d-%d"),
			G->MatchTime, Reflet.Recues, Reflet.Retard(), Ping(), G->Units.Num(), V, *H->DisplayName, H->Level, H->HP, H->Stats.HP, H->Gold, H->Kills, H->Deaths, H->Assists, H->GetActorLocation().X, H->GetActorLocation().Y, 1 / FMath::Max(0.001, FApp::GetDeltaTime()), G->TeamKills[0], G->TeamKills[1]);
	}
	static const bool bCalme = FParse::Param(FCommandLine::Get(), TEXT("MobaCalme")); if (bCalme) { return; }      // un banc d'essai donne les ordres lui-meme
	if (G->Terres)
	{
		G->Terres->EssaiMiroir(Dt); static const float Part_ = [] { float X = 0; FParse::Value(FCommandLine::Get(), TEXT("MobaPartA="), X); return X; }(); if (Part_ > 0 && G->MatchTime > Part_) { UE_LOG(LogMoba, Display, TEXT("EN LIGNE : le joueur d'essai s'en va")); Quitte(); FPlatformMisc::RequestExit(false); } return;
	}
	if (G->Epreuve)
	{
		static float DitT = 0; DitT -= Dt; if (DitT <= 0) { DitT = 10; UE_LOG(LogMoba, Display, TEXT("MIROIR %s"), *(G->Nuee() ? G->Nuee()->Resume() : G->Arene()->Resume())); } if (EssaiT > 0) { return; } EssaiT = 0.5f;
		if (AMobaNuee* Nu = G->Nuee()) { const AMobaNuee::FJoueur& J = Nu->Tous[0]; if (J.Offre.Num()) { Nu->Demande(EVeutN::Choix, FMath::RandHelper(J.Offre.Num())); return; } if (H->bDead) { return; } const float An = G->MatchTime * 0.35f; FVector2D Ou_ = FVector2D(FMath::Cos(An), FMath::Sin(An)) * 1500; if (Nu->Defi.Genre == 0) { Ou_ = Nu->Defi.P; } H->OrderMove(Nu->Pres(Ou_, 900)); return; }
		AMobaArene* Ar = G->Arene(); const AMobaArene::FLutteur& L = Ar->Tous[0]; if (L.File.Num()) { Ar->Demande(EVeut::Choix, FMath::RandHelper(3)); return; } if (H->bDead) { return; }
		if (!Ar->EnCombat(L)) { if (Ar->Moment == ELice::Marche) { if (H->Gold > 400) { for (int32 e = 0; e < 12; ++e) { if (H->Buy(FMath::RandRange(1, Moba::Items().Num() - 1))) { return; } } } if (!L.bPret && Ar->Dure - Ar->Reste > 6) { Ar->Demande(EVeut::Pret); } } return; }
		bool bVu = false; for (const AMobaHero* X : G->Heroes) { bVu |= X && X->Team != H->Team && !X->bDead && X->Montre(); } if (!bVu) { H->OrderAttackMove(Ar->Pres(Ar->DuelDe(L)->C0, 900)); return; }
	}
	if (EssaiT > 0 && !G->Epreuve) { return; } if (H->bDead) { return; } EssaiT = 0.5f; for (int32 i = 3; i >= 0; --i) { if (H->CanRankUp(i)) { H->RankUp(i); break; } }
	if (G->Survie)
	{
		if (H->Vol == 1) { if (G->MatchTime > 6 && G->Survie->Coffres.Num()) { const int32 i = FMath::RandRange(0, G->Survie->Coffres.Num() - 1); if (FVector::Dist2D(G->Survie->Coffres[i].P, H->GetActorLocation()) < 6000) { G->Survie->Clic(H, G->Survie->Coffres[i].P, true); } } return; } if (H->Vol > 0) { return; }
	}
	else if (H->InFountain() && H->Gold > 350) { for (int32 e = 0; e < 12; ++e) { const int32 i = FMath::RandRange(1, Moba::Items().Num() - 1); if (H->Buy(i)) { break; } } }
	AMobaUnit* But = nullptr; float M = 1100; for (AMobaUnit* U : G->Units) { if (IsValid(U) && !U->bDead && U->Team != H->Team && U->Montre() && U->Vol == 0 && (U->Team != EMobaTeam::Neutral || G->Survie)) { const float D = FVector::Dist2D(U->GetActorLocation(), H->GetActorLocation()) - (U->IsHero() ? 300 : 0); if (D < M) { M = D; But = U; } } }
	if (G->Epreuve && !But) { return; } if (But) { const int32 S = FMath::RandRange(0, 3); if (H->Rank[S] > 0 && H->Cooldown[S] <= 0) { FString W; H->CastSpell(S, But->GetActorLocation(), But, &W); } H->OrderAttack(But); return; }
	if (G->Survie) { float D0 = 1e9f; FVector Ou0 = FVector::ZeroVector; for (const AMobaSurvie::FCoffre& C : G->Survie->Coffres) { const float D = FVector::Dist2D(C.P, H->GetActorLocation()); if (C.bLa && D < D0) { D0 = D; Ou0 = C.P; } } if (D0 > 100) { if (!G->Survie->Clic(H, Ou0, true)) { H->OrderMove(Ou0); } } return; }
	H->OrderAttackMove(G->LaneFrontline(0, EMobaTeam::Blue, H));
}
