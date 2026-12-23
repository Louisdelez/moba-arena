#include "MobaTerres.h"
#include "MobaArena.h"
#include "MobaGameMode.h"
#include "MobaHero.h"
#include "MobaMiroir.h"
#include "HAL/FileManager.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Dom/JsonObject.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"

/**
 * Un monde sauve tient en deux fichiers : monde.bin (la graine et tout ce qui a change) et un fichier par habitant.
 * L'ecriture passe par un fichier provisoire : une coupure de courant laisse toujours l'ancien entier.
 */
namespace
{
	constexpr uint32 KSceau = 0x4D544552; constexpr uint16 KVersion = 1;
	void PlieObjet(FMobaPli& A, FMobaPile& P)
	{
		// La cle, pas le numero : un monde survit a l'ajout d'objets
		FString Cle = P.Vide() ? FString() : FString(GTerreObjets[P.O].Cle); int32 N = P.N; A.Txt(Cle, 40); if (Cle.IsEmpty()) { if (A.bLit) { P = FMobaPile(); } return; } A.Nb(N); if (!A.bLit) { return; }
		static const TMap<FString, int32> Par = []() { TMap<FString, int32> R; for (int32 i = 0; i < ETerre::NbObjets; ++i) { R.Add(GTerreObjets[i].Cle, i); } return R; }(); const int32* O = Par.Find(Cle); if (O && N > 0) { P.O = (int16)*O; P.N = (int16)FMath::Min(N, 999); } else { P = FMobaPile(); }
	}
	void PliePiles(FMobaPli& A, TArray<FMobaPile>& L) { int32 N = L.Num(); A.Nb(N); if (N < 0 || N > 4096) { A.bErr = true; return; } if (A.bLit) { L.SetNum(N); } for (FMobaPile& P : L) { PlieObjet(A, P); if (A.bErr) { return; } } }
	void PlieCase(FMobaPli& A, FIntPoint& T) { A.Nb(T.X); A.Nb(T.Y); }
	void PlieLoin(FMobaPli& A, FVector& P) { A.V(P.X); A.V(P.Y); A.V(P.Z); }
	bool Ecrit(const FString& F, const TArray<uint8>& O) { const FString T = F + TEXT(".neuf"); if (!FFileHelper::SaveArrayToFile(O, *T)) { return false; } return IFileManager::Get().Move(*F, *T, true, true); }
}

FString AMobaTerres::Dossier() const { return FPaths::ProjectSavedDir() / TEXT("Mondes") / FPaths::MakeValidFileName(NomMonde, TEXT('_')); }

void AMobaTerres::PliePiece(FMobaPli& A, FMobaPiece& P)
{
	FString Cle = GTerreObjets[P.Def().Objet].Cle; A.Txt(Cle, 40); if (A.bLit) { int32 G = -1; for (int32 i = 0; i < (int32)UE_ARRAY_COUNT(GTerrePoses); ++i) { if (Cle == GTerreObjets[GTerrePoses[i].Objet].Cle) { G = i; break; } } P.Genre = (uint8)FMath::Max(0, G); if (G < 0) { P.Id = -1; } }
	A.Nb(P.Id); A.V(P.Cap); PlieCase(A, P.T); A.R(P.PV); A.B(P.bOuvert); A.V(P.Qui); A.Txt(P.Texte, 60); PliePiles(A, P.Cases); int32 N = P.File.Num(); A.Nb(N); if (N < 0 || N > 64) { A.bErr = true; return; } if (A.bLit) { P.File.SetNum(N); } for (FMobaPiece::FOuvrage& O : P.File) { A.V(O.Recette); A.V(O.N); A.R(O.Reste); if (A.bLit) { O.Recette = (int16)FMath::Clamp<int32>(O.Recette, 0, UE_ARRAY_COUNT(GTerreRecettes) - 1); } }
}

void AMobaTerres::PlieMonde(FMobaPli& A)
{
	uint32 S = KSceau; uint16 V = KVersion; A.V(S); A.V(V); if (S != KSceau || V != KVersion) { A.bErr = true; return; } int64 Gr = M->G->Graine; A.V(Gr); A.Txt(NomMonde, 60); A.V(M->Heure); A.Nb(Difficulte); A.B(bGarde); A.B(bJcJ); A.Nb(Fils); A.Nb(Vaincus); A.Nb(ProchainSac); A.Nb(ProchaineBete);
	auto Table = [&](TMap<int32, double>& T) { int32 N = T.Num(); A.Nb(N); if (A.bLit) { T.Reset(); for (int32 i = 0; i < N && A.Bon(); ++i) { int32 K = 0; double X = 0; A.Nb(K); A.V(X); T.Add(K, X); } } else { for (auto& X : T) { int32 K = X.Key; A.Nb(K); A.V(X.Value); } } }; Table(Vides); Table(Abattus);
	int32 Np = M->Pieces.Num(); A.Nb(Np); if (A.bLit) { for (int32 i = 0; i < Np && A.Bon(); ++i) { FMobaPiece P; PliePiece(A, P); if (P.Id <= 0 || !A.Bon()) { continue; } if (FMobaPiece* Q = M->Pose(P.Genre, P.T, P.Cap, P.Qui, P.Id)) { const TArray<FMobaPile> C = P.Cases; const int32 Nc = Q->Cases.Num(); *Q = P; Q->Cases.SetNum(FMath::Max(Nc, C.Num())); } } } else { for (auto& X : M->Pieces) { PliePiece(A, X.Value); } }
	int32 Nm = M->Marques.Num(); A.Nb(Nm); auto UneMarque = [&](FIntPoint C, FMobaMarques& Q)
	{
		PlieCase(A, C); int32 N = Q.Tuiles.Num(); A.Nb(N); if (A.bLit) { for (int32 i = 0; i < N && A.Bon(); ++i) { uint16 K = 0; uint8 X = 0; A.V(K); A.V(X); Q.Tuiles.Add(K & 1023, X); } } else { for (auto& X : Q.Tuiles) { uint16 K = X.Key; A.V(K); A.V(X.Value); } }
		N = Q.Cueillis.Num(); A.Nb(N); if (A.bLit) { for (int32 i = 0; i < N && A.Bon(); ++i) { uint16 K = 0; double X = 0; A.V(K); A.V(X); Q.Cueillis.Add(K & 1023, X); } } else { for (auto& X : Q.Cueillis) { uint16 K = X.Key; A.V(K); A.V(X.Value); } }
		N = Q.Plants.Num(); A.Nb(N); if (A.bLit) { for (int32 i = 0; i < N && A.Bon(); ++i) { uint16 K = 0; uint8 X = 0; A.V(K); A.V(X); Q.Plants.Add(K & 1023, (uint8)FMath::Min<int32>(X, EGise::Nb - 1)); } } else { for (auto& X : Q.Plants) { uint16 K = X.Key; A.V(K); A.V(X.Value); } } return C;
	};
	if (A.bLit) { for (int32 i = 0; i < Nm && A.Bon(); ++i) { FMobaMarques Q; const FIntPoint C = UneMarque(FIntPoint(0, 0), Q); FMobaMarques& D = M->Marques.FindOrAdd(C); D.Tuiles = Q.Tuiles; D.Cueillis = Q.Cueillis; D.Plants = Q.Plants; ++D.Version; } } else { for (auto& X : M->Marques) { UneMarque(X.Key, X.Value); } }
	int32 Ns = M->Sillons.Num(); A.Nb(Ns); if (A.bLit) { for (int32 i = 0; i < Ns && A.Bon(); ++i) { FIntPoint T(0, 0); FMobaSillon S2; PlieCase(A, T); A.V(S2.Culture); A.R(S2.Pousse); A.R(S2.Eau); A.B(S2.bEngrais); if (S2.Culture >= (int32)UE_ARRAY_COUNT(GTerreCultures)) { S2.Culture = -1; } M->Sillons.Add(T, S2); } } else { for (auto& X : M->Sillons) { PlieCase(A, X.Key); A.V(X.Value.Culture); A.R(X.Value.Pousse); A.R(X.Value.Eau); A.B(X.Value.bEngrais); } }
	int32 Nb = 0; for (const FMobaBete& B : Betes) { Nb += B.bAmie; } A.Nb(Nb); auto UneBete = [&](FMobaBete& B) { A.Nb(B.Id); A.V(B.Genre); PlieLoin(A, B.P); A.R(B.PV); A.R(B.Age); A.R(B.Produit); A.R(B.Repos); A.Txt(B.Nom, 40); }; if (A.bLit) { for (int32 i = 0; i < Nb && A.Bon(); ++i) { FMobaBete B; B.bAmie = true; UneBete(B); if (B.Genre < 5) { Betes.Add(B); } } } else { for (FMobaBete& B : Betes) { if (B.bAmie) { UneBete(B); } } }
	int32 Nt = Sacs.Num(); A.Nb(Nt); if (A.bLit) { Sacs.SetNum(FMath::Clamp(Nt, 0, 4096)); } for (FMobaSac& X : Sacs) { A.Nb(X.Id); PlieLoin(A, X.P); A.V(X.Fin); A.V(X.Qui); A.Txt(X.Nom, 40); A.B(X.bTombe); PliePiles(A, X.C); if (!A.Bon()) { break; } }
	if (A.bLit) { M->Troncons.Reset(); M->Oublie(0); }
}

void AMobaTerres::PlieHabitant(FMobaPli& A, FMobaHabitant& B)
{
	uint32 S = KSceau; uint16 V = KVersion; A.V(S); A.V(V); if (S != KSceau || V != KVersion) { A.bErr = true; return; } A.V(B.Id); A.Txt(B.Nom, 40); A.Nb(B.Hero); A.Nb(B.Chroma); for (FMobaPile& P : B.Sac) { PlieObjet(A, P); } for (FMobaPile& P : B.Port) { PlieObjet(A, P); }
	A.R(B.Faim); A.R(B.PV); A.R(B.Mana); A.R(B.XP); A.R(B.Or); A.Nb(B.Niveau); A.Nb(B.Points); for (int32& R : B.Rang) { A.Nb(R); } PlieLoin(A, B.P); A.B(B.bP); A.Nb(B.Lit); PlieLoin(A, B.LitP); A.Nb(B.Repas); A.R(B.RepasT); A.R(B.NuitT); A.R(B.ForceT); A.R(B.GardeT); A.R(B.VentT); A.Tab(B.Vu, FMobaHabitant::CoteVu * FMobaHabitant::CoteVu / 8); A.Nb(B.Morts); A.Nb(B.Tues); A.Nb(B.Boss); A.Nb(B.Poses); A.V(B.Temps);
	int32 N = B.Objets.Num(); A.Nb(N); if (N < 0 || N > 12) { A.bErr = true; return; } if (A.bLit) { B.Objets.SetNum(N); } for (FString& X : B.Objets) { A.Txt(X, 60); } if (A.bLit && B.Vu.Num() != FMobaHabitant::CoteVu * FMobaHabitant::CoteVu / 8) { B.Vu.SetNumZeroed(FMobaHabitant::CoteVu * FMobaHabitant::CoteVu / 8); }
}

void AMobaTerres::Sauve(bool)
{
	if (NomMonde.IsEmpty() || Moba::Miroir()) { return; } const double T0 = FPlatformTime::Seconds(); const FString D = Dossier(); IFileManager::Get().MakeDirectory(*(D / TEXT("habitants")), true); FMobaPli A; PlieMonde(A); if (!Ecrit(D / TEXT("monde.bin"), A.O)) { UE_LOG(LogMoba, Warning, TEXT("MONDE non sauve : %s"), *D); return; }
	for (const auto& B : Habitants) { if (AMobaHero* H = B->H.Get()) { B->Objets.Reset(); for (int32 I : H->Items) { B->Objets.Add(Moba::Items()[I].Name); } } FMobaPli P; PlieHabitant(P, *B); Ecrit(D / TEXT("habitants") / FString::Printf(TEXT("%016llx.bin"), B->Id), P.O); }
	// Ce que la liste des mondes montre sans ouvrir le reste
	const FString F = FString::Printf(TEXT("{ \"nom\": \"%s\", \"graine\": \"%lld\", \"jour\": %d, \"vaincus\": %d, \"habitants\": %d, \"difficulte\": %d, \"garde\": %d }"), *NomMonde.Replace(TEXT("\\"), TEXT("")).Replace(TEXT("\""), TEXT("'")), M->G->Graine, NumJour(), Vaincus, Habitants.Num(), Difficulte, bGarde ? 1 : 0); FFileHelper::SaveStringToFile(F, *(D / TEXT("fiche.json")), FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
	UE_LOG(LogMoba, Display, TEXT("MONDE sauve « %s » jour %d, %d octets, %d habitants, %.0f ms"), *NomMonde, NumJour(), A.O.Num(), Habitants.Num(), (FPlatformTime::Seconds() - T0) * 1000);
}
bool AMobaTerres::Charge(const FString& Nom)
{
	NomMonde = Nom; const FString D = Dossier(); TArray<uint8> O; if (!FFileHelper::LoadFileToArray(O, *(D / TEXT("monde.bin")), FILEREAD_Silent)) { return false; }
	auto DeCote = [&D]() { IFileManager::Get().Copy(*(D / TEXT("monde_illisible_") + FDateTime::Now().ToString(TEXT("%Y%m%d_%H%M%S")) + TEXT(".bin")), *(D / TEXT("monde.bin"))); };      // mis de cote, jamais ecrase
	{ FMobaPli T(O); uint32 S = 0; uint16 V = 0; int64 Gr = 0; T.V(S); T.V(V); T.V(Gr); if (S != KSceau || V != KVersion || !T.Bon()) { UE_LOG(LogMoba, Error, TEXT("MONDE illisible : %s"), *D); DeCote(); return false; } if (!M.IsValid() || Gr != M->G->Graine) { M = MakeUnique<FMobaMonde>(Gr); Moba::GMonde = M.Get(); } } FMobaPli A(O); PlieMonde(A); NomMonde = Nom; if (!A.Bon()) { UE_LOG(LogMoba, Error, TEXT("MONDE abime : %s"), *D); DeCote(); Betes.Reset(); Sacs.Reset(); Vides.Reset(); Abattus.Reset(); Fils = Vaincus = 0; return false; }
	IFileManager::Get().Copy(*(D / TEXT("monde_avant.bin")), *(D / TEXT("monde.bin")));      // l'etat d'avant cette partie, au cas ou
	TArray<FString> L; IFileManager::Get().FindFiles(L, *(D / TEXT("habitants") / TEXT("*.bin")), true, false); for (const FString& F : L) { TArray<uint8> P; if (!FFileHelper::LoadFileToArray(P, *(D / TEXT("habitants") / F))) { continue; } TUniquePtr<FMobaHabitant> B = MakeUnique<FMobaHabitant>(); FMobaPli X(P); PlieHabitant(X, *B); if (X.Bon()) { Habitants.Add(MoveTemp(B)); } else { UE_LOG(LogMoba, Warning, TEXT("HABITANT illisible : %s"), *F); } }
	UE_LOG(LogMoba, Display, TEXT("MONDE relu « %s » jour %d, %d pieces, %d habitants"), *NomMonde, NumJour(), M->Pieces.Num(), Habitants.Num()); return true;
}

// =====================================================================================
//  La liste des mondes
// =====================================================================================
FMobaChoixMonde Moba::GChoixMonde;
/** Un nombre reste ce nombre ; un mot devient toujours la meme graine ; rien : au hasard. */
int64 Moba::GraineDe(const FString& Texte)
{
	const FString T = Texte.TrimStartAndEnd(); if (T.IsEmpty()) { return (int64)(FPlatformTime::Cycles64() * 2654435761ull % 9000000000ull) + 1; } if (T.IsNumeric() && !T.Contains(TEXT("."))) { const int64 G = FCString::Atoi64(*T); return G ? G : 1; }
	uint64 H = 1469598103934665603ull; for (const TCHAR C : T) { H = (H ^ (uint64)C) * 1099511628211ull; } return (int64)(H % 9000000000ull) + 1;
}
TArray<FMobaFicheMonde> Moba::Mondes()
{
	TArray<FMobaFicheMonde> L; const FString R = FPaths::ProjectSavedDir() / TEXT("Mondes"); TArray<FString> D; IFileManager::Get().FindFiles(D, *(R / TEXT("*")), false, true);
	for (const FString& N : D)
	{
		if (N.StartsWith(TEXT("_"))) { continue; } FString T; if (!FFileHelper::LoadFileToString(T, *(R / N / TEXT("fiche.json")), FFileHelper::EHashOptions::None, FILEREAD_Silent)) { continue; } TSharedPtr<FJsonObject> J; if (!FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(T), J) || !J.IsValid()) { continue; }
		FMobaFicheMonde F; F.Chemin = R / N; double X = 0; FString G; J->TryGetStringField(TEXT("nom"), F.Nom); if (J->TryGetStringField(TEXT("graine"), G)) { F.Graine = FCString::Atoi64(*G); } if (J->TryGetNumberField(TEXT("jour"), X)) { F.Jour = (int32)X; } if (J->TryGetNumberField(TEXT("vaincus"), X)) { F.Vaincus = (int32)X; } if (J->TryGetNumberField(TEXT("habitants"), X)) { F.Habitants = (int32)X; } if (J->TryGetNumberField(TEXT("difficulte"), X)) { F.Difficulte = (int32)X; } if (J->TryGetNumberField(TEXT("garde"), X)) { F.bGarde = X > 0; }
		F.Quand = IFileManager::Get().GetTimeStamp(*(F.Chemin / TEXT("monde.bin"))); if (!F.Nom.IsEmpty()) { L.Add(F); }
	}
	L.Sort([](const FMobaFicheMonde& A, const FMobaFicheMonde& B) { return A.Quand > B.Quand; }); return L;
}
/** Rien n'est vraiment perdu : le dossier part dans « Mondes/_corbeille ». */
bool Moba::EffaceMonde(const FString& Nom)
{
	for (const FMobaFicheMonde& F : Mondes()) { if (F.Nom == Nom) { const FString V = FPaths::ProjectSavedDir() / TEXT("Mondes/_corbeille") / FPaths::GetCleanFilename(F.Chemin) + FDateTime::Now().ToString(TEXT("_%Y%m%d_%H%M%S")); IFileManager::Get().MakeDirectory(*FPaths::GetPath(V), true); return IFileManager::Get().Move(*V, *F.Chemin, true, true); } } return false;
}
