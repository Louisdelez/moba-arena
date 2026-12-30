// Un serveur de partie relie au service central : il se presente, recoit qui vient jouer, et dit comment la partie s'est finie.
// Trois facons d'y etre : une partie trouvee par la recherche (File), un serveur dans la liste (Liste), ou rien.
#include "MobaEnLigne.h"
#include "MobaArena.h"
#include "MobaArene.h"
#include "MobaCartes.h"
#include "MobaClient.h"
#include "MobaGameMode.h"
#include "MobaHero.h"
#include "MobaLangue.h"
#include "MobaNuee.h"
#include "MobaSurvie.h"
#include "MobaTerres.h"
#include "Engine/Engine.h"
#include "HAL/PlatformMisc.h"
#include "HAL/PlatformProcess.h"
#include "Misc/CommandLine.h"
#include "Misc/Paths.h"
#include "Misc/ScopeExit.h"
#include "Misc/SecureHash.h"

namespace
{
	void Journal(const FString& T) { UE_LOG(LogMoba, Display, TEXT("%s"), *MobaLangue::Tr(T)); }
	FString NomDe(int32 i) { const TArray<FMobaCarte>& L = Moba::Cartes(); if (!L.IsValidIndex(i)) { return FString(); } const FMobaCarte& C = L[i]; if (C.Cle && !C.bMod) { return C.Regle == EMobaRegle::Arene ? TEXT("Lice") : TEXT("Nuee"); } return C.bMod ? FString(C.Nom) : FString(C.Niveau); }
	/** La meme personne garde le meme numero chez tous les serveurs : son monde la reconnait d'une fois sur l'autre. */
	uint64 IdDuCompte(int64 Compte) { FSHAHash H; FSHA1::HMACBuffer("moba.compte", 11, &Compte, 8, H.Hash); uint64 X = 0; FMemory::Memcpy(&X, H.Hash, 8); return X ? X : 1; }
	FString Ligne(const FString& Cle) { FString V = FPlatformMisc::GetEnvironmentVariable(*Cle); if (!V.IsEmpty()) { FPlatformMisc::SetEnvironmentVar(*Cle, TEXT("")); } return V; }
	FString Entre(const FString& S) { return S.Replace(TEXT("\""), TEXT("'")).Replace(TEXT("\\"), TEXT("/")); }
}

/** Le nom d'une carte pour le service : celui de son niveau, ou de son mode quand plusieurs partagent le meme niveau. */
FString UMobaEnLigne::NomCarte(int32 i) { return NomDe(i); }

// ================================================================= Serveur : se relier
/** Avant d'ouvrir le port : ce que ce serveur sera pour le service. */
void UMobaEnLigne::PrepareCentral()
{
	JetonC = Ligne(TEXT("MOBA_JETON")); CompteHote = FCString::Atoi64(*Ligne(TEXT("MOBA_COMPTE"))); FString A; if (FParse::Value(FCommandLine::Get(), TEXT("MobaCentral="), A)) { AdresseC = A; } while (AdresseC.EndsWith(TEXT("/"))) { AdresseC.LeftChopInline(1); }
	if (AdresseC.IsEmpty()) { return; } if (FParse::Param(FCommandLine::Get(), TEXT("MobaDeFile"))) { Au = EAu::File; bFile = true; } else { Au = EAu::Liste; }
}
void UMobaEnLigne::OuvreCentral()
{
	if (Au == EAu::Rien) { return; } FilC = MakeShared<FMobaFil>();
	FilC->Branche = [this]()
	{
		FMobaEnvoi E(!JetonS.IsEmpty() ? TEXT("reprend") : JetonC.IsEmpty() ? TEXT("annonce") : TEXT("ouvre"));
		if (!JetonS.IsEmpty()) { E.S(TEXT("jeton"), JetonS); }
		else
		{
			FString Ms; for (const FMobaMod& M : MobaMods::EnService()) { Ms += (Ms.IsEmpty() ? TEXT("") : TEXT(", ")) + M.Nom; } TArray<FString> Ca; if (Tournee.Num()) { for (int32 i : Tournee) { Ca.AddUnique(NomCarte(i)); } } else { Ca.Add(NomCarte(Salon.Carte)); }
			E.S(TEXT("nom"), NomServeur).S(TEXT("carte"), NomCarte(Salon.Carte)).Ls(TEXT("cartes"), Ca).N(TEXT("places"), Salon.Places()).N(TEXT("joueurs"), Assis()).S(TEXT("version"), FString::FromInt(FMobaPrise::Version)).S(TEXT("mods"), Ms).B(TEXT("privee"), bPrivee).B(TEXT("auto"), bAutoC);
			if (JetonC.IsEmpty()) { E.S(TEXT("code"), CleC); } else { E.S(TEXT("jeton"), JetonC); }
		}
		E.N(TEXT("n"), 1); FilC->Dit(E);
	};
	FilC->Coupe = [this]() { bAdmis = false; }; FilC->Recu = [this](const FMobaJ& M) { MessageCentral(M); }; FilC->Ouvre(AdresseC + TEXT("/serveur")); Journal(FString::Printf(TEXT("SERVEUR : je me relie au service %s"), *AdresseC));
}
void UMobaEnLigne::FermeCentral() { if (FilC.IsValid()) { FilC->Dit(FMobaEnvoi(TEXT("ferme"))); FilC->Ferme(); FilC.Reset(); } }

void UMobaEnLigne::MessageCentral(const FMobaJ& M)
{
	const FString T = MobaJ::T(M, TEXT("t")); AMobaGameMode* G = AMobaGameMode::Get(GetGameInstance());
	if (T == TEXT("r"))
	{
		const FString Non = MobaJ::T(M, TEXT("non")); if (Non.IsEmpty()) { return; } Journal(FString::Printf(TEXT("SERVEUR : le service refuse : %s"), *Non));
		if (Au == EAu::File) { bPerduC = true; } else if (!JetonS.IsEmpty() && JetonC.IsEmpty()) { JetonS.Reset(); } else { bPerduC = !JetonC.IsEmpty(); } return;      // une cle refusee : on reessaiera, elle peut etre ajoutee entre-temps
	}
	if (T == TEXT("admis"))
	{
		bAdmis = true; JetonS = MobaJ::T(M, TEXT("jeton")); PresenceT = 0; EtatDit.Reset(); if (Prise.IsValid()) { Prise->Relaie(UMobaCentral::OuRelais(M, AdresseC), MobaJ::Octets(MobaJ::T(M, TEXT("salle")))); }
		// Le fil a pu couper au mauvais moment : on redit ou l'on en est, le service ignore ce qu'il sait deja
		if (bFile && bPretDit) { FilC->Dit(FMobaEnvoi(TEXT("pret"))); if (Salon.Etape >= EMobaEtape::Partie) { DitPresence(); FilC->Dit(FMobaEnvoi(TEXT("debut"))); } if (FinJ.IsValid()) { FilC->Dit(*FinJ); bFinPartie = true; } }
		Journal(Au == EAu::File ? TEXT("SERVEUR : relié au service, j’attends la partie") : TEXT("SERVEUR : relié au service, ce serveur est dans la liste")); return;
	}
	if (T == TEXT("reserve")) { bFile = true; bPretDit = false; PartieC = MobaJ::E(M, TEXT("partie")); Vide(TEXT("Ce serveur est réservé pour une partie")); return; }
	if (T == TEXT("partie")) { if (Salon.Etape == EMobaEtape::Salon) { bFile = true; PartieC = MobaJ::E(M, TEXT("partie")); if (!ComposePartie(M)) { FilC->Dit(FMobaEnvoi(TEXT("echec"))); Journal(TEXT("SERVEUR : cette partie ne correspond pas à la carte")); LibereC(); } } return; }
	if (T == TEXT("attend"))
	{
		FAttendu A; A.Compte = MobaJ::E(M, TEXT("compte")); A.Pseudo = MobaJ::T(M, TEXT("pseudo")).Left(18); A.Icone = MobaJ::I(M, TEXT("icone")); A.Siege = MobaJ::I(M, TEXT("siege"), -1); A.bAuto = MobaJ::B(M, TEXT("auto")); A.Groupe = MobaJ::E(M, TEXT("groupe")); const uint32 Ca = (uint32)MobaJ::E(M, TEXT("canal")); if (!Ca || A.Compte <= 0) { return; }
		for (auto It = Attendus.CreateIterator(); It; ++It) { if (It.Value().Compte == A.Compte) { It.RemoveCurrent(); } } Attendus.Add(Ca, A); return;
	}
	if (T == TEXT("annule")) { if (bFile && (Au == EAu::File || !G || G->Phase != EMobaPhase::Ended)) { Journal(TEXT("SERVEUR : la partie est annulée")); LibereC(); } return; }
}

/** Ceux que ce serveur voit en ce moment. */
void UMobaEnLigne::DitPresence()
{
	TArray<int64> L; for (const TSharedPtr<FGens>& P : Gens) { if (P->L && P->bMods && P->Compte) { L.Add(P->Compte); } } PresenceT = FPlatformTime::Seconds(); PresentsDits = L; if (FilC.IsValid()) { FilC->Dit(FMobaEnvoi(TEXT("presence")).L(TEXT("comptes"), L)); }
}
void UMobaEnLigne::TickCentral(double Now)
{
	const TSharedPtr<FMobaFil> Tenu = FilC; if (!Tenu.IsValid()) { return; } Tenu->Passe(Now); if (FilC != Tenu) { return; }      // un message peut fermer le fil pendant qu'il parle (partie annulee)
	if (FilC->Relie()) { FilPerdu = 0; } else if (FilPerdu <= 0) { FilPerdu = Now; }
	if (bPerduC) { bPerduC = false; if (Au == EAu::File) { LibereC(); } else { FermeCentral(); Au = EAu::Rien; } return; }
	if (Au == EAu::File && FilPerdu > 0 && Now - FilPerdu > 120 && (Salon.Etape < EMobaEtape::Partie || !Assis())) { Journal(TEXT("SERVEUR : le service ne répond plus")); LibereC(); return; }
	if (!bAdmis) { return; } if (FinJ.IsValid() && !bFinPartie) { FilC->Dit(*FinJ); bFinPartie = true; }
	if (Now - PresenceT > 5) { DitPresence(); } else { int32 n = 0; bool bPareil = true; for (const TSharedPtr<FGens>& P : Gens) { if (P->L && P->bMods && P->Compte) { ++n; bPareil &= PresentsDits.Contains(P->Compte); } } if (!bPareil || n != PresentsDits.Num()) { DitPresence(); } }
	if (Au == EAu::Liste && Now - EtatT > 1)
	{
		EtatT = Now; static const TCHAR* E[5] = { TEXT("salon"), TEXT("choix"), TEXT("chargement"), TEXT("partie"), TEXT("bilan") }; FMobaEnvoi X(TEXT("etat")); X.S(TEXT("nom"), NomServeur).S(TEXT("carte"), NomCarte(Salon.Carte)).N(TEXT("joueurs"), Assis()).N(TEXT("places"), Salon.Places()).S(TEXT("etat"), E[FMath::Clamp((int32)Salon.Etape, 0, 4)]);
		const FString S = MobaJ::Ecrit(X.J); if (S != EtatDit) { EtatDit = S; FilC->Dit(X); }
	}
}
/** Tout le monde sort. */
void UMobaEnLigne::Vide(const FString& Pourquoi)
{
	const TArray<TSharedPtr<FGens>> L = Gens; if (Prise.IsValid()) { for (const TSharedPtr<FGens>& P : L) { if (P->L) { Prise->Chasse(*P->L, Pourquoi); } } Prise->Pousse(); } Gens.Reset(); bSale = true;
}
/** La partie du service est finie, ou n'aura pas lieu : un serveur ouvert pour elle s'arrete, un serveur public reprend sa tournee. */
void UMobaEnLigne::LibereC()
{
	Attendus.Reset(); bPretDit = bFinPartie = false; FinJ.Reset(); PartieC = 0;
	if (Au == EAu::File) { Journal(TEXT("SERVEUR : la partie est rendue, je m’arrête")); FermeCentral(); if (Prise.IsValid()) { Prise->Ferme(TEXT("La partie est terminée")); Prise.Reset(); } FPlatformMisc::RequestExit(false); return; }
	bFile = false; Vide(TEXT("La partie est terminée")); const bool bRouvre = Salon.Etape != EMobaEtape::Salon; if (Tournee.IsValidIndex(TourneeI)) { ReglePartie(Tournee[TourneeI], 5, Salon.Difficulte, true); } VideT = 0; Change(EMobaEtape::Salon, 0); if (GEngine) { GEngine->SetMaxFPS(30); } if (bRouvre) { Ouvre(Salon.Carte); }
}

// ================================================================= Serveur : la partie
/** Le service donne qui joue, ou, et avec quoi ; il ne reste qu'a ouvrir la carte. */
bool UMobaEnLigne::ComposePartie(const FMobaJ& M)
{
	const int32 Ca = Moba::CarteDeNom(MobaJ::T(M, TEXT("carte"))); const TArray<FMobaJ> L = MobaJ::Os(M, TEXT("sieges")); if (Ca < 0 || !L.Num()) { return false; } Vide(TEXT("Ce serveur est réservé pour une partie"));
	const EMobaRegle Regle = Moba::Cartes()[Ca].Regle; ReglePartie(Ca, Regle == EMobaRegle::Nuee ? L.Num() : MobaJ::I(M, TEXT("equipe"), 5), 1, false); Salon.bHasard = false; const int32 N = Salon.Places(), Nh = MobaMods::Heros0(); if (L.Num() != N) { return false; } const FMobaCarte& C = Moba::Cartes()[Salon.Carte];
	Dep = FMobaDepart(); Dep.Carte = Salon.Carte; Dep.Taille = Salon.Taille; Dep.Difficulte = Salon.Difficulte; Dep.P.SetNum(N); if (Regle == EMobaRegle::Nuee) { Moba::RegleNuee(N); Dep.Terre = FMath::RandRange(0, 3); AMobaNuee::TerreChoisie = Dep.Terre; }
	TArray<int32> Reste; for (int32 h = 0; h < Nh; ++h) { Reste.Add(h); } for (int32 i = Reste.Num() - 1; i > 0; --i) { Reste.Swap(i, FMath::RandRange(0, i)); } for (const FMobaJ& X : L) { Reste.RemoveSingle(MobaJ::I(X, TEXT("hero"), -1)); } TSet<int32> Vus;
	for (const FMobaJ& X : L)
	{
		const int32 S = MobaJ::I(X, TEXT("siege"), -1); if (!Dep.P.IsValidIndex(S) || Vus.Contains(S)) { return false; } Vus.Add(S); FMobaDepart::FQui& Q = Dep.P[S];
		Q.Poste = MobaJ::I(X, TEXT("poste"), -1); if (Q.Poste < 0 || Q.Poste > 4) { const int32 r = S % FMath::Max(1, Salon.Taille); Q.Poste = C.Total == 0 && C.Postes.IsValidIndex(r) ? C.Postes[r] : 3; }
		Q.Hero = MobaJ::I(X, TEXT("hero"), -1); if (Q.Hero < 0 || Q.Hero >= Nh) { Q.Hero = Reste.Num() ? Reste.Pop() : FMath::RandHelper(Nh); } Q.Chroma = FMath::Clamp(MobaJ::I(X, TEXT("chroma")), 0, 6);
		const TArray<int32> So = MobaJ::Is(X, TEXT("sorts")); const int32 Ns = Moba::Invocateurs().Num(); if (So.Num() == 2 && So[0] != So[1] && So[0] >= 0 && So[0] < Ns && So[1] >= 0 && So[1] < Ns) { Q.Sorts[0] = So[0]; Q.Sorts[1] = So[1]; } else { MobaPages::SortsConseil(Q.Hero, Q.Poste == 2 && Regle == EMobaRegle::Classique, Q.Sorts); }
		FString Pg, At; const FString Tout = MobaJ::T(X, TEXT("page")); FMobaPage Lue; if (Tout.Split(TEXT("|"), &Pg, &At, ESearchCase::CaseSensitive, ESearchDir::FromEnd) && Lue.Lit(Pg)) { Q.Page = Lue; TArray<FString> V; At.ParseIntoArray(V, TEXT(",")); for (int32 k = 0; k < 20 && k < V.Num(); ++k) { Q.Atelier[k] = (uint8)FMath::Clamp(FCString::Atoi(*V[k]), 0, 20); } } else { Q.Page = MobaPages::Conseil(Q.Hero); }
		const int64 Compte = MobaJ::E(X, TEXT("compte")); if (!Compte) { continue; }
		const TSharedPtr<FGens> P = MakeShared<FGens>(); P->Num = ProchainNum++; P->Compte = Compte; P->Id = IdDuCompte(Compte); P->Nom = MobaJ::T(X, TEXT("pseudo")).Left(18); P->Icone = FMath::Clamp(MobaJ::I(X, TEXT("icone")), 0, FMobaProfil::NbIcones - 1); P->Siege = S; P->Poste = Q.Poste; P->Hero = Q.Hero; P->Chroma = Q.Chroma; P->Sorts[0] = Q.Sorts[0]; P->Sorts[1] = Q.Sorts[1]; P->Page = Q.Page; FMemory::Memcpy(P->Atelier, Q.Atelier, sizeof(Q.Atelier)); P->bVerrou = true; Gens.Add(P); Q.Num = P->Num; Q.Nom = P->Nom;
	}
	bFinDite = bPretDit = bFinPartie = false; FinJ.Reset(); VideT = 0; Change(EMobaEtape::Chargement, 240); if (GEngine) { GEngine->SetMaxFPS(60); } Journal(FString::Printf(TEXT("SERVEUR : partie du service, %d personnes sur %d places"), Gens.Num(), N)); Ouvre(Salon.Carte); return true;
}
/** Quelqu'un arrive par le relais : le service a dit qui c'est. Rend un refus, ou rien. */
FString UMobaEnLigne::AccueilleC(const FAttendu& A, TSharedPtr<FGens>& P, uint64& Id)
{
	Id = IdHote && CompteHote && A.Compte == CompteHote ? IdHote : IdDuCompte(A.Compte); for (const TSharedPtr<FGens>& Q : Gens) { if (Q->Id == Id) { P = Q; } } if (P.IsValid() || !bFile) { return FString(); }
	// Une place que tenait l'ordinateur
	if (!Dep.P.IsValidIndex(A.Siege) || DuSiege(A.Siege) || (Salon.Etape != EMobaEtape::Partie && Salon.Etape != EMobaEtape::Chargement)) { return TEXT("Cette place est prise"); }
	P = MakeShared<FGens>(); P->Num = ProchainNum++; P->Id = Id; P->Compte = A.Compte; P->Siege = A.Siege; P->Hero = Dep.P[A.Siege].Hero; P->bVerrou = P->bOrdi = true; P->bRemplace = true; Gens.Add(P); Dep.P[A.Siege].Num = P->Num; Dep.P[A.Siege].Nom = A.Pseudo; return FString();
}

/** Ce qu'a fait un champion, pour le service. */
FMobaEnvoi UMobaEnLigne::FicheDe(const AMobaGameMode* G, int32 K, int32 Place)
{
	FMobaEnvoi E(TEXT("")); E.J = MakeShared<FJsonObject>(); const AMobaHero* H = G && G->Heroes.IsValidIndex(K) ? G->Heroes[K] : nullptr; if (!H) { return E; }
	if (Place < 0) { Place = 0; if (G->Survie) { if (const AMobaSurvie::FCombattant* C = G->Survie->Trouve(H)) { Place = C->Place; } } else if (const AMobaArene* A = G->Arene()) { Place = A->Duos.IsValidIndex(K / 2) ? A->Duos[K / 2].Place : 0; } }
	TArray<int64> O; for (int32 I : H->Items) { if (I >= 0) { O.Add(I); } }
	E.B(TEXT("gagne"), G->Survie || G->Arene() ? Place == 1 : G->Phase == EMobaPhase::Ended && G->Winner == H->Team).N(TEXT("k"), H->Kills).N(TEXT("d"), H->Deaths).N(TEXT("a"), H->Assists).N(TEXT("cs"), H->CS).N(TEXT("or"), FMath::RoundToInt(H->OrGagne)).N(TEXT("degats"), FMath::RoundToInt(H->DegatsFaits)).N(TEXT("soins"), FMath::RoundToInt(H->SoinsFaits)).N(TEXT("niveau"), H->Level).N(TEXT("place"), Place).L(TEXT("objets"), O);
	return E;
}
/** Battle royale, arene : cette personne a fini avant les autres. */
void UMobaEnLigne::SortC(AMobaGameMode* G, AMobaHero* H, int32 Place)
{
	const int32 K = G ? G->Heroes.IndexOfByKey(H) : INDEX_NONE; const FGens* P = DuSiege(K); if (!P || !P->Compte || !FilC.IsValid() || (!G->Survie && !G->Arene())) { return; } FilC->Dit(FMobaEnvoi(TEXT("sortie")).Os(TEXT("resultats"), { FicheDe(G, K, Place).N(TEXT("compte"), (double)P->Compte).J }));
}
/** Une partie commence ici, ouverte a tous : le service sait qui la joue. Elle compte pour les comptes, et l'on y revient si l'on en sort. */
void UMobaEnLigne::DitManche()
{
	if (Au != EAu::Liste || bFile || bPrivee || bTerres() || !FilC.IsValid() || MobaMods::EnService().Num()) { return; } if (!bManche) { FinJ.Reset(); bFinPartie = false; } bManche = true; TArray<FMobaJ> L; DitPresence();
	for (int32 i = 0; i < Dep.P.Num(); ++i) { const FGens* P = DuSiege(i); FMobaEnvoi E(TEXT("")); E.J = MakeShared<FJsonObject>(); E.N(TEXT("siege"), i).N(TEXT("poste"), Dep.P[i].Poste).N(TEXT("hero"), Dep.P[i].Hero).N(TEXT("compte"), P && P->L ? (double)P->Compte : 0.0); L.Add(E.J); }
	FilC->Dit(FMobaEnvoi(TEXT("manche")).S(TEXT("carte"), NomCarte(Salon.Carte)).Os(TEXT("sieges"), L));
}
void UMobaEnLigne::FinC(AMobaGameMode* G)
{
	TArray<FMobaJ> R; for (const TSharedPtr<FGens>& P : Gens) { if (P->Compte && P->Siege >= 0) { R.Add(FicheDe(G, P->Siege).N(TEXT("compte"), (double)P->Compte).J); } }
	DitPresence(); FinJ = MakeShared<FMobaEnvoi>(FMobaEnvoi(TEXT("fin")).N(TEXT("vainqueur"), G->Winner == EMobaTeam::Blue ? 0 : 1).Os(TEXT("resultats"), R)); FinT = FPlatformTime::Seconds(); bFinPartie = bAdmis; if (bAdmis) { FilC->Dit(*FinJ); } Journal(FString::Printf(TEXT("SERVEUR : la partie est finie, %d résultats rendus au service"), R.Num()));
}

// ================================================================= Joueur
void UMobaEnLigne::RejointCentral(const FMobaVa& V)
{
	const FMobaVa Va = V; Quitte(); VaC = Va; Quete.Reset(); Souci.Reset(); Phrases.Reset(); Ou = Va.Relais; bInscrire = false; UE_LOG(LogMoba, Display, TEXT("EN LIGNE : partie %lld par le relais %s, place %d"), Va.Partie, *Ou, Va.Siege); Raccorde(Ou);
}
static FString ArgsServeur(const TCHAR* Niveau, const TCHAR* Journal)
{
	FString A; if (!FPlatformProperties::RequiresCookedData()) { A = FString::Printf(TEXT("\"%s\" "), *FPaths::ConvertRelativePathToFull(FPaths::GetProjectFilePath())); }
	return A + FString::Printf(TEXT("/Game/Moba/Maps/%s -game -MobaServeur -nullrhi -nosound -unattended -nosplash -nopause -NoSound -RenderOffScreen -MobaCentral=\"%s\" -abslog=\"%s\""), Niveau, *Entre(UMobaCentral::Adresse()), *FPaths::ConvertRelativePathToFull(FPaths::ProjectLogDir() / Journal)) + (Moba::Essai() ? TEXT(" ") + FPlatformMisc::GetEnvironmentVariable(TEXT("MOBA_ESSAI_SERVEUR")) : FString());
}
void UMobaEnLigne::HebergePartie(int64 Partie, const FString& J, const FString& Carte)
{
	const int32 i = Moba::CarteDeNom(Carte); if (i < 0 || J.IsEmpty()) { return; } FinHeberge(Partie); const FString Args = ArgsServeur(Moba::Cartes()[i].Niveau, TEXT("serveur_partie.log")) + FString::Printf(TEXT(" -MobaDeFile -MobaPort=0 -MobaCarte=%d -MobaMods=\"aucun\""), i);
	FPlatformMisc::SetEnvironmentVar(TEXT("MOBA_JETON"), *J); ON_SCOPE_EXIT { FPlatformMisc::SetEnvironmentVar(TEXT("MOBA_JETON"), TEXT("")); }; FPorteur P; P.Partie = Partie; P.H = FPlatformProcess::CreateProc(FPlatformProcess::ExecutablePath(), *Args, true, true, true, nullptr, 0, nullptr, nullptr);
	UE_LOG(LogMoba, Display, TEXT("EN LIGNE : j'heberge la partie %lld (%s) : %s"), Partie, *Carte, P.H.IsValid() ? TEXT("serveur lance") : TEXT("echec")); if (P.H.IsValid()) { Porteurs.Add(P); } else { UMobaCentral* C = UMobaCentral::Moi(); if (C) { C->Dit(FMobaEnvoi(TEXT("hote_echoue")).N(TEXT("partie"), (double)Partie)); } }
}
/** Le service a trouve mieux : ce serveur-la ne servira pas. Il le sait deja s'il a pu se relier ; sinon on l'arrete dans un instant. */
void UMobaEnLigne::FinHeberge(int64 Partie) { for (int32 i = Porteurs.Num() - 1; i >= 0; --i) { if (Porteurs[i].Partie == Partie) { Mourants.Add({ Porteurs[i].H, FPlatformTime::Seconds(), false }); Porteurs.RemoveAt(i); } } }
/** Aucun monde n'a de place : on ouvre le sien aux autres. */
void UMobaEnLigne::HebergeMonde()
{
	const UMobaCentral* C = UMobaCentral::Moi(); const int32 i = Moba::CarteDeNom(TEXT("Terres")); if (i < 0 || !C || Heberge()) { return; } FMobaChoixMonde M; M.Nom = TEXT("monde commun"); M.Places = 10; Moba::GChoixMonde = M; Heberge(FString::Printf(TEXT("Monde de %s"), *C->Pseudo), i, false, PortHote);
}
void UMobaEnLigne::Heberge(const FString& Nom, int32 Carte, bool bPrivee_, int32 Port)
{
	UMobaCentral* C = UMobaCentral::Moi(); if (!C || !C->EnLien()) { HebergeIci(Nom, Carte, bPrivee_, Port, FString()); return; } const FMobaChoixMonde Mo = Moba::GChoixMonde;
	C->Dit(FMobaEnvoi(TEXT("heberge")), [this, Nom, Carte, bPrivee_, Port, Mo](const FMobaJ& R, const FString& Non) { if (!Non.IsEmpty()) { Souci = Non; return; } Moba::GChoixMonde = Mo; HebergeIci(Nom, Carte, bPrivee_, Port, MobaJ::T(R, TEXT("jeton"))); });
}
