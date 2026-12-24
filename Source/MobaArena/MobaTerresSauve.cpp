#include "MobaTerres.h"
#include "MobaLangue.h"
#include "MobaArena.h"
#include "MobaGameMode.h"
#include "MobaHero.h"
#include "MobaMiroir.h"
#include "HAL/FileManager.h"
#include "HAL/PlatformFileManager.h"
#include "Misc/Crc.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Dom/JsonObject.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "Tasks/Pipe.h"
#include <atomic>
#if PLATFORM_WINDOWS
#include "Windows/AllowWindowsPlatformTypes.h"
#include "Windows/WindowsHWrapper.h"
#include "Windows/HideWindowsPlatformTypes.h"
#endif

/**
 * Un monde sauve tient en deux fichiers : monde.bin (la graine et tout ce qui a change) et un fichier par habitant.
 * L'ecriture passe par un fichier provisoire, ecrit jusqu'au disque puis mis a la place de l'ancien d'un seul geste : une coupure laisse
 * toujours un fichier entier. Une somme de controle dit s'il l'est ; sinon on reprend une copie, et si aucune n'est bonne le monde ne
 * s'ouvre pas : jamais un monde neuf par-dessus un monde abime.
 */
namespace
{
	constexpr uint32 KSceau = 0x4D544552; constexpr uint16 KVersion = 2, KGenerateur = 1;
	/** Les tables du jeu telles qu'elles etaient a la sauvegarde : un numero relu devient celui d'aujourd'hui, ou -1 si la chose n'existe plus. */
	struct FTables { TArray<int32> Recettes, Cultures, Gisements, Betes; };
	FTables* GTables = nullptr;
	int32 Rend(const TArray<int32>& T, int32 I) { return T.IsValidIndex(I) ? T[I] : -1; }
	void PlieCles(FMobaPli& A, const TArray<FString>& Ici, TArray<int32>& Vers)
	{
		int32 N = Ici.Num(); A.Nb(N); if (N < 0 || N > 4096) { A.bErr = true; return; } if (A.bLit) { Vers.Reset(); } for (int32 i = 0; i < N && A.Bon(); ++i) { FString C = A.bLit ? FString() : Ici[i]; A.Txt(C, 60); if (A.bLit) { Vers.Add(Ici.IndexOfByKey(C)); } }
	}
	template<class T, int32 N> TArray<FString> Cles(const T (&L)[N]) { TArray<FString> R; for (const T& X : L) { R.Add(X.Cle); } return R; }
	/** Une recette n'a pas de nom : c'est « la deuxieme qui donne cet objet ». */
	TArray<FString> ClesRecettes() { TArray<FString> R; TMap<int32, int32> Nb; for (const FMobaTerreRecette& X : GTerreRecettes) { int32& N = Nb.FindOrAdd(X.Objet); R.Add(FString::Printf(TEXT("%s#%d"), GTerreObjets[X.Objet].Cle, N++)); } return R; }

	void Scelle(TArray<uint8>& O) { const uint32 C = FCrc::MemCrc32(O.GetData(), O.Num()); O.Append((const uint8*)&C, 4); }
	/** 0 entier, 1 abime, 2 ecrit par un jeu plus recent. Retire la somme de controle. */
	int32 Verifie(TArray<uint8>& O)
	{
		uint32 S = 0; uint16 V = 0; { FMobaPli T(O); T.V(S); T.V(V); if (!T.Bon()) { return 1; } } if (S != KSceau || !V) { return 1; } if (V > KVersion) { return 2; } if (V == 1) { return 0; }
		if (O.Num() < 10) { return 1; } uint32 C = 0; FMemory::Memcpy(&C, O.GetData() + O.Num() - 4, 4); O.SetNum(O.Num() - 4); return C == FCrc::MemCrc32(O.GetData(), O.Num()) ? 0 : 1;
	}
	/** 0 lu, 1 absent, 2 tenu par un autre programme. */
	int32 LitFichier(const FString& F, TArray<uint8>& O)
	{
		for (int32 k = 0; k < 15; ++k) { if (!IFileManager::Get().FileExists(*F)) { return 1; } if (FFileHelper::LoadFileToArray(O, *F, FILEREAD_Silent)) { return 0; } FPlatformProcess::Sleep(0.1f); } return 2;
	}
	/** Met un fichier a la place d'un autre, sans qu'il y ait un instant sans fichier. */
	bool Remplace(const FString& F, const FString& T)
	{
#if PLATFORM_WINDOWS
		auto Long = [](const FString& X) { FString P = FPaths::ConvertRelativePathToFull(X).Replace(TEXT("/"), TEXT("\\")); return P.Len() > 240 && !P.StartsWith(TEXT("\\\\")) ? TEXT("\\\\?\\") + P : P; };
		return ::MoveFileExW(*Long(T), *Long(F), MOVEFILE_REPLACE_EXISTING | MOVEFILE_WRITE_THROUGH) != 0;
#else
		return IFileManager::Get().Move(*F, *T, true, true);
#endif
	}
	bool EcritSur(const FString& F, const TArray<uint8>& O)
	{
		const FString T = F + TEXT(".neuf"); { TUniquePtr<IFileHandle> H(FPlatformFileManager::Get().GetPlatformFile().OpenWrite(*T)); if (!H.IsValid() || !H->Write(O.GetData(), O.Num()) || !H->Flush(true)) { return false; } }
		for (int32 k = 0; k < 20; ++k) { if (Remplace(F, T)) { return true; } FPlatformProcess::Sleep(0.05f); } return false;      // un antivirus peut tenir le fichier un instant
	}
	/** Tout ce qu'une sauvegarde ecrit, deja mis en octets : l'image n'attend pas le disque. */
	struct FPaquet { FString D, Nom; TArray<TPair<FString, TArray<uint8>>> L; TArray<FString> Ranges; };
	std::atomic<bool> GEchec{ false };
	UE::Tasks::FPipe& Ecrivain() { static UE::Tasks::FPipe P(TEXT("MobaMondes")); return P; }
	void PlieObjet(FMobaPli& A, FMobaPile& P)
	{
		// La cle, pas le numero : un monde survit a l'ajout d'objets
		FString Cle = P.Vide() ? FString() : FString(GTerreObjets[P.O].Cle); int32 N = P.N; A.Txt(Cle, 40); if (Cle.IsEmpty()) { if (A.bLit) { P = FMobaPile(); } return; } A.Nb(N); if (!A.bLit) { return; }
		static const TMap<FString, int32> Par = []() { TMap<FString, int32> R; for (int32 i = 0; i < ETerre::NbObjets; ++i) { R.Add(GTerreObjets[i].Cle, i); } return R; }(); const int32* O = Par.Find(Cle); if (O && N > 0) { P.O = (int16)*O; P.N = (int16)FMath::Min(N, 999); } else { P = FMobaPile(); }
	}
	void PliePiles(FMobaPli& A, TArray<FMobaPile>& L) { int32 N = L.Num(); A.Nb(N); if (N < 0 || N > 4096) { A.bErr = true; return; } if (A.bLit) { L.SetNum(N); } for (FMobaPile& P : L) { PlieObjet(A, P); if (A.bErr) { return; } } }
	void PlieCase(FMobaPli& A, FIntPoint& T) { A.Nb(T.X); A.Nb(T.Y); }
	void PlieLoin(FMobaPli& A, FVector& P) { A.V(P.X); A.V(P.Y); A.V(P.Z); }
}

/** Pour les autres fichiers a ne jamais perdre. 0 lu, 1 absent, 2 tenu par un autre programme. */
int32 Moba::LitEntier(const FString& F, TArray<uint8>& O) { return LitFichier(F, O); }
bool Moba::EcritEntier(const FString& F, const TArray<uint8>& O) { IFileManager::Get().MakeDirectory(*FPaths::GetPath(F), true); return EcritSur(F, O); }
FString Moba::DossierMonde(const FString& Nom) { FString N = FPaths::MakeValidFileName(Nom, TEXT('_')); while (N.EndsWith(TEXT(".")) || N.EndsWith(TEXT(" "))) { N.LeftChopInline(1); } return FPaths::ProjectSavedDir() / TEXT("Mondes") / (N.IsEmpty() ? FString(TEXT("monde")) : N); }
/** Un nom que Windows accepte pour un dossier, et qu'une ligne de commande transporte. */
FString Moba::NomDeMonde(const FString& Texte)
{
	FString S; for (const TCHAR C : Texte) { if (C >= 32 && C != 127 && !FCString::Strchr(TEXT("\\/:*?\"<>|#%&@^"), C)) { S.AppendChar(C); } } S = S.Left(40); while (S.StartsWith(TEXT("_")) || S.StartsWith(TEXT(".")) || S.StartsWith(TEXT(" "))) { S.RightChopInline(1); } while (S.EndsWith(TEXT(".")) || S.EndsWith(TEXT(" "))) { S.LeftChopInline(1); }
	static const TCHAR* const Pris[] = { TEXT("CON"), TEXT("PRN"), TEXT("AUX"), TEXT("NUL") }; for (const TCHAR* P : Pris) { if (S.Equals(P, ESearchCase::IgnoreCase)) { S = TEXT("Monde ") + S; } } if (S.Len() == 4 && FChar::IsDigit(S[3]) && (S.StartsWith(TEXT("COM"), ESearchCase::IgnoreCase) || S.StartsWith(TEXT("LPT"), ESearchCase::IgnoreCase))) { S = TEXT("Monde ") + S; } return S;
}
FString AMobaTerres::Dossier() const { return Moba::DossierMonde(NomMonde); }
/** Un monde ne s'ouvre que dans un seul jeu a la fois. On laisse a celui qui vient de le fermer le temps d'ecrire. */
bool AMobaTerres::Verrouille(const FString& D)
{
	if (Verrou.IsValid() && VerrouDe == D) { return true; } Verrou.Reset(); IFileManager::Get().MakeDirectory(*D, true); const double T0 = FPlatformTime::Seconds();
	for (;;) { Verrou.Reset(FPlatformFileManager::Get().GetPlatformFile().OpenWrite(*(D / TEXT("verrou")))); if (Verrou.IsValid()) { VerrouDe = D; return true; } if (FPlatformTime::Seconds() - T0 > 8) { return false; } FPlatformProcess::Sleep(0.2f); }
}
void AMobaTerres::Libere() { Ecrivain().WaitUntilEmpty(); Verrou.Reset(); VerrouDe.Reset(); }

void AMobaTerres::PliePiece(FMobaPli& A, FMobaPiece& P)
{
	FString Cle = GTerreObjets[P.Def().Objet].Cle; A.Txt(Cle, 40); if (A.bLit) { int32 G = -1; for (int32 i = 0; i < (int32)UE_ARRAY_COUNT(GTerrePoses); ++i) { if (Cle == GTerreObjets[GTerrePoses[i].Objet].Cle) { G = i; break; } } P.Genre = (uint8)FMath::Max(0, G); if (G < 0) { P.Id = -1; } }
	A.Nb(P.Id); A.V(P.Cap); PlieCase(A, P.T); A.R(P.PV); A.B(P.bOuvert); A.V(P.Qui); A.Txt(P.Texte, 60); PliePiles(A, P.Cases); int32 N = P.File.Num(); A.Nb(N); if (N < 0 || N > 64) { A.bErr = true; return; } if (A.bLit) { P.File.SetNum(N); } for (FMobaPiece::FOuvrage& O : P.File) { A.V(O.Recette); A.V(O.N); A.R(O.Reste); if (A.bLit) { O.Recette = (int16)(GTables ? Rend(GTables->Recettes, O.Recette) : FMath::Clamp<int32>(O.Recette, 0, UE_ARRAY_COUNT(GTerreRecettes) - 1)); } } if (A.bLit) { P.File.RemoveAll([](const FMobaPiece::FOuvrage& O) { return O.Recette < 0; }); }
}

void AMobaTerres::PlieMonde(FMobaPli& A)
{
	uint32 S = KSceau; uint16 V = KVersion; A.V(S); A.V(V); if (S != KSceau || V < 1 || V > KVersion) { A.bErr = true; return; } int64 Gr = M->G->Graine; A.V(Gr);
	// Les cles, pas les numeros : un monde survit aux recettes, aux cultures, aux plantes et aux betes qu'on ajoute
	FTables Ta; if (V >= 2) { uint16 Ge = KGenerateur; A.V(Ge); PlieCles(A, ClesRecettes(), Ta.Recettes); PlieCles(A, Cles(GTerreCultures), Ta.Cultures); PlieCles(A, Cles(GTerreGisements), Ta.Gisements); PlieCles(A, Cles(GTerreBetes), Ta.Betes); if (!A.Bon()) { return; } } const bool bCles = A.bLit && V >= 2; TGuardValue<FTables*> Gt(GTables, bCles ? &Ta : nullptr);
	A.Txt(NomMonde, 60); A.V(M->Heure); A.Nb(Difficulte); A.B(bGarde); A.B(bJcJ); A.Nb(Fils); A.Nb(Vaincus); A.Nb(ProchainSac); A.Nb(ProchaineBete);
	auto Table = [&](TMap<int32, double>& T) { int32 N = T.Num(); A.Nb(N); if (A.bLit) { T.Reset(); for (int32 i = 0; i < N && A.Bon(); ++i) { int32 K = 0; double X = 0; A.Nb(K); A.V(X); T.Add(K, X); } } else { for (auto& X : T) { int32 K = X.Key; A.Nb(K); A.V(X.Value); } } }; Table(Vides); Table(Abattus);
	int32 Np = M->Pieces.Num(); A.Nb(Np); if (A.bLit) { for (int32 i = 0; i < Np && A.Bon(); ++i) { FMobaPiece P; PliePiece(A, P); if (P.Id <= 0 || !A.Bon()) { continue; } if (FMobaPiece* Q = M->Pose(P.Genre, P.T, P.Cap, P.Qui, P.Id)) { const TArray<FMobaPile> C = P.Cases; const int32 Nc = Q->Cases.Num(); *Q = P; Q->Cases.SetNum(FMath::Max(Nc, C.Num())); } } } else { for (auto& X : M->Pieces) { PliePiece(A, X.Value); } }
	int32 Nm = M->Marques.Num(); A.Nb(Nm); auto UneMarque = [&](FIntPoint C, FMobaMarques& Q)
	{
		PlieCase(A, C); int32 N = Q.Tuiles.Num(); A.Nb(N); if (A.bLit) { for (int32 i = 0; i < N && A.Bon(); ++i) { uint16 K = 0; uint8 X = 0; A.V(K); A.V(X); Q.Tuiles.Add(K & 1023, X); } } else { for (auto& X : Q.Tuiles) { uint16 K = X.Key; A.V(K); A.V(X.Value); } }
		N = Q.Cueillis.Num(); A.Nb(N); if (A.bLit) { for (int32 i = 0; i < N && A.Bon(); ++i) { uint16 K = 0; double X = 0; A.V(K); A.V(X); Q.Cueillis.Add(K & 1023, X); } } else { for (auto& X : Q.Cueillis) { uint16 K = X.Key; A.V(K); A.V(X.Value); } }
		N = Q.Plants.Num(); A.Nb(N); if (A.bLit) { for (int32 i = 0; i < N && A.Bon(); ++i) { uint16 K = 0; uint8 X = 0; A.V(K); A.V(X); const int32 Gi = bCles ? Rend(Ta.Gisements, X) : FMath::Min<int32>(X, EGise::Nb - 1); if (Gi >= 0) { Q.Plants.Add(K & 1023, (uint8)Gi); } } } else { for (auto& X : Q.Plants) { uint16 K = X.Key; A.V(K); A.V(X.Value); } } return C;
	};
	if (A.bLit) { for (int32 i = 0; i < Nm && A.Bon(); ++i) { FMobaMarques Q; const FIntPoint C = UneMarque(FIntPoint(0, 0), Q); FMobaMarques& D = M->Marques.FindOrAdd(C); D.Tuiles = Q.Tuiles; D.Cueillis = Q.Cueillis; D.Plants = Q.Plants; ++D.Version; } } else { for (auto& X : M->Marques) { UneMarque(X.Key, X.Value); } }
	int32 Ns = M->Sillons.Num(); A.Nb(Ns); if (A.bLit) { for (int32 i = 0; i < Ns && A.Bon(); ++i) { FIntPoint T(0, 0); FMobaSillon S2; PlieCase(A, T); A.V(S2.Culture); A.R(S2.Pousse); A.R(S2.Eau); A.B(S2.bEngrais); if (bCles && S2.Culture >= 0) { S2.Culture = (int8)Rend(Ta.Cultures, S2.Culture); } if (S2.Culture >= (int32)UE_ARRAY_COUNT(GTerreCultures)) { S2.Culture = -1; } M->Sillons.Add(T, S2); } } else { for (auto& X : M->Sillons) { PlieCase(A, X.Key); A.V(X.Value.Culture); A.R(X.Value.Pousse); A.R(X.Value.Eau); A.B(X.Value.bEngrais); } }
	int32 Nb = 0; for (const FMobaBete& B : Betes) { Nb += B.bAmie; } A.Nb(Nb); auto UneBete = [&](FMobaBete& B) { A.Nb(B.Id); A.V(B.Genre); PlieLoin(A, B.P); A.R(B.PV); A.R(B.Age); A.R(B.Produit); A.R(B.Repos); A.Txt(B.Nom, 40); }; if (A.bLit) { for (int32 i = 0; i < Nb && A.Bon(); ++i) { FMobaBete B; B.bAmie = true; UneBete(B); if (bCles) { const int32 Ge = Rend(Ta.Betes, B.Genre); B.Genre = Ge < 0 ? 255 : (uint8)Ge; } if (B.Genre < UE_ARRAY_COUNT(GTerreBetes)) { Betes.Add(B); } } } else { for (FMobaBete& B : Betes) { if (B.bAmie) { UneBete(B); } } }
	int32 Nt = Sacs.Num(); A.Nb(Nt); if (A.bLit) { Sacs.SetNum(FMath::Clamp(Nt, 0, 4096)); } for (FMobaSac& X : Sacs) { A.Nb(X.Id); PlieLoin(A, X.P); A.V(X.Fin); A.V(X.Qui); A.Txt(X.Nom, 40); A.B(X.bTombe); PliePiles(A, X.C); if (!A.Bon()) { break; } }
	if (A.bLit) { M->Troncons.Reset(); M->Oublie(0); }
}

void AMobaTerres::PlieHabitant(FMobaPli& A, FMobaHabitant& B)
{
	uint32 S = KSceau; uint16 V = KVersion; A.V(S); A.V(V); if (S != KSceau || V < 1 || V > KVersion) { A.bErr = true; return; } A.V(B.Id); A.Txt(B.Nom, 40); A.Nb(B.Hero); A.Nb(B.Chroma); for (FMobaPile& P : B.Sac) { PlieObjet(A, P); } for (FMobaPile& P : B.Port) { PlieObjet(A, P); }
	A.R(B.Faim); A.R(B.PV); A.R(B.Mana); A.R(B.XP); A.R(B.Or); A.Nb(B.Niveau); A.Nb(B.Points); for (int32& R : B.Rang) { A.Nb(R); } PlieLoin(A, B.P); A.B(B.bP); A.Nb(B.Lit); PlieLoin(A, B.LitP); if (V >= 2) { FMobaPile Re; if (B.Repas >= 0 && B.Repas < ETerre::NbObjets) { Re.O = (int16)B.Repas; Re.N = 1; } PlieObjet(A, Re); if (A.bLit) { B.Repas = Re.Vide() ? -1 : Re.O; } } else { A.Nb(B.Repas); } A.R(B.RepasT); A.R(B.NuitT); A.R(B.ForceT); A.R(B.GardeT); A.R(B.VentT); A.Tab(B.Vu, FMobaHabitant::CoteVu * FMobaHabitant::CoteVu / 8); A.Nb(B.Morts); A.Nb(B.Tues); A.Nb(B.Boss); A.Nb(B.Poses); A.V(B.Temps);
	int32 N = B.Objets.Num(); A.Nb(N); if (N < 0 || N > 12) { A.bErr = true; return; } if (A.bLit) { B.Objets.SetNum(N); } for (FString& X : B.Objets) { A.Txt(X, 60); } if (A.bLit && B.Vu.Num() != FMobaHabitant::CoteVu * FMobaHabitant::CoteVu / 8) { B.Vu.SetNumZeroed(FMobaHabitant::CoteVu * FMobaHabitant::CoteVu / 8); }
}

/** Met le monde en octets tout de suite, et l'ecrit a cote du jeu. bAttend : ne rend la main qu'une fois sur le disque. */
void AMobaTerres::Sauve(bool bAttend)
{
	if (NomMonde.IsEmpty() || Moba::Miroir() || !M.IsValid()) { return; } const double T0 = FPlatformTime::Seconds(); const TSharedRef<FPaquet> Q = MakeShared<FPaquet>(); Q->D = Dossier(); Q->Nom = NomMonde; if (!Verrouille(Q->D)) { GEchec = true; return; }
	if (bAttend) { Ecrivain().WaitUntilEmpty(); } if (GEchec) { Sceaux.Reset(); }      // la fois d'avant a rate : rien de ce qu'on croyait ecrit ne l'est
	int32 Nm = 0; { FMobaPli A; PlieMonde(A); Nm = A.O.Num(); Scelle(A.O); Q->L.Add({ TEXT("monde.bin"), MoveTemp(A.O) }); }
	for (const auto& B : Habitants)
	{
		if (AMobaHero* H = B->H.Get()) { B->Objets.Reset(); for (int32 I : H->Items) { B->Objets.Add(Moba::Items()[I].Name); } } FMobaPli P; PlieHabitant(P, *B); Scelle(P.O);
		// Celui qui n'a pas bouge depuis la derniere fois est deja sur le disque
		uint32 C = 0; FMemory::Memcpy(&C, P.O.GetData() + P.O.Num() - 4, 4); if (const uint32* Av = Sceaux.Find(B->Id); Av && *Av == C) { continue; } Sceaux.Add(B->Id, C); Q->L.Add({ FString::Printf(TEXT("habitants/%016llx.bin"), B->Id), MoveTemp(P.O) });
	}
	for (const uint64 X : Quittes) { if (!ParId(X)) { Q->Ranges.Add(FString::Printf(TEXT("%016llx.bin"), X)); } }
	// Ce que la liste des mondes montre sans ouvrir le reste
	{
		const TSharedRef<FJsonObject> J = MakeShared<FJsonObject>(); J->SetStringField(TEXT("nom"), NomMonde); J->SetStringField(TEXT("graine"), FString::Printf(TEXT("%lld"), M->G->Graine)); J->SetNumberField(TEXT("jour"), NumJour()); J->SetNumberField(TEXT("vaincus"), Vaincus); J->SetNumberField(TEXT("habitants"), Habitants.Num()); J->SetNumberField(TEXT("difficulte"), Difficulte); J->SetNumberField(TEXT("garde"), bGarde ? 1 : 0);
		FString F; FJsonSerializer::Serialize(J, TJsonWriterFactory<>::Create(&F)); const FTCHARToUTF8 U(*F); TArray<uint8> O; O.Append((const uint8*)U.Get(), U.Length()); Q->L.Add({ TEXT("fiche.json"), MoveTemp(O) });
	}
	const double Ms = (FPlatformTime::Seconds() - T0) * 1000; const int32 Jo = NumJour();
	Ecrivain().Launch(TEXT("MobaSauve"), [Q, Ms, Nm, Jo]()
	{
		const double T1 = FPlatformTime::Seconds(); IFileManager::Get().MakeDirectory(*(Q->D / TEXT("habitants")), true); for (const TPair<FString, TArray<uint8>>& X : Q->L) { if (!EcritSur(Q->D / X.Key, X.Value)) { UE_LOG(LogMoba, Error, TEXT("%s"), *MobaLangue::Tr(FString::Printf(TEXT("MONDE non sauve : %s"), *(Q->D / X.Key)))); GEchec = true; return; } }
		IFileManager& I = IFileManager::Get(); const FString Dh = Q->D / TEXT("habitants"); for (const FString& X : Q->Ranges) { if (I.FileExists(*(Dh / X))) { I.Move(*(Dh / TEXT("avant") / X), *(Dh / X), true, true); } }
		UE_LOG(LogMoba, Display, TEXT("%s"), *MobaLangue::Tr(FString::Printf(TEXT("MONDE sauve « %s » jour %d, %d octets, %d fichiers, %.1f ms dans le jeu, %.0f ms a cote"), *Q->Nom, Jo, Nm, Q->L.Num(), Ms, (FPlatformTime::Seconds() - T1) * 1000)));
	}, UE::Tasks::ETaskPriority::BackgroundNormal); if (bAttend) { Ecrivain().WaitUntilEmpty(); }
}
/** La derniere sauvegarde a echoue : on le dit, et la prochaine recommence tout. */
bool AMobaTerres::SauveRatee() { if (!GEchec.exchange(false)) { return false; } Sceaux.Reset(); return true; }

bool AMobaTerres::Relis(TArray<uint8>& O)
{
	int64 Gr = 0; { FMobaPli T(O); uint32 S = 0; uint16 V = 0; T.V(S); T.V(V); T.V(Gr); if (!T.Bon()) { return false; } } Betes.Reset(); Sacs.Reset(); Vides.Reset(); Abattus.Reset(); Fils = Vaincus = 0; if (!M.IsValid() || Gr != M->G->Graine || M->Pieces.Num() || M->Marques.Num() || M->Sillons.Num()) { M = MakeUnique<FMobaMonde>(Gr); } Moba::GMonde = M.Get(); const FString Nom = NomMonde; FMobaPli A(O); PlieMonde(A); NomMonde = Nom; if (A.Bon()) { return true; }
	Betes.Reset(); Sacs.Reset(); Vides.Reset(); Abattus.Reset(); Fils = Vaincus = 0; M.Reset(); Moba::GMonde = nullptr; return false;
}
/** Vrai : relu. Faux sans refus : ce monde n'existe pas encore. Faux avec un refus : il existe, et ne doit pas etre remplace. */
bool AMobaTerres::Charge(const FString& Nom, FString* Refus)
{
	Ecrivain().WaitUntilEmpty(); FString Rien; FString& Non = Refus ? *Refus : Rien; Non.Reset(); NomMonde = Nom; const FString D = Dossier(); IFileManager& I = IFileManager::Get(); Sceaux.Reset(); Avertit.Reset(); if (!Verrouille(D)) { Non = TEXT("Ce monde est déjà ouvert dans un autre jeu"); return false; }
	static const TCHAR* const Copies[] = { TEXT("monde.bin"), TEXT("monde.bin.neuf"), TEXT("monde_avant.bin"), TEXT("monde_avant2.bin"), TEXT("monde_avant3.bin") }; bool bVu = false; int32 Lu = -1;
	for (int32 k = 0; k < (int32)UE_ARRAY_COUNT(Copies) && Lu < 0; ++k)
	{
		const FString F = D / Copies[k]; TArray<uint8> O; const int32 E = LitFichier(F, O); if (E == 1) { continue; } bVu = true; if (E == 2) { Non = TEXT("Le fichier de ce monde est tenu par un autre programme"); return false; }
		const int32 V = Verifie(O); if (V == 2) { Non = TEXT("Ce monde vient d’une version plus récente du jeu"); return false; } if (!V && Relis(O)) { Lu = k; break; }
		UE_LOG(LogMoba, Error, TEXT("%s"), *MobaLangue::Tr(FString::Printf(TEXT("MONDE abime : %s"), *F))); if (!k) { I.Copy(*(D / TEXT("monde_illisible_") + FDateTime::Now().ToString(TEXT("%Y%m%d_%H%M%S")) + TEXT(".bin")), *F); }      // mis de cote, jamais perdu
	}
	if (Lu < 0 && bVu) { Non = FString::Printf(TEXT("Ce monde est abîmé, et ses copies aussi. Rien n’a été effacé : ses fichiers sont dans « Saved/Mondes/%s »"), *FPaths::GetCleanFilename(D)); return false; }
	auto Age = [&I](const FString& F) { return I.FileExists(*F) ? (FDateTime::UtcNow() - I.GetTimeStamp(*F)).GetTotalDays() : 1e9; };
	if (Lu == 0)      // trois copies d'ages differents : d'avant cette partie, d'un jour au moins, d'une semaine au moins
	{
		const FString C1 = D / Copies[2], C2 = D / Copies[3], C3 = D / Copies[4]; if (Age(C3) > 7 && I.FileExists(*C2)) { I.Copy(*C3, *C2); } if (Age(C2) > 1 && I.FileExists(*C1)) { I.Copy(*C2, *C1); } I.Copy(*C1, *(D / Copies[0]));
	}
	else if (Lu > 0) { const FTimespan Dec = FDateTime::Now() - FDateTime::UtcNow(); Avertit = FString::Printf(TEXT("Ce monde était abîmé. Il reprend comme il était le %s"), *(I.GetTimeStamp(*(D / Copies[Lu])) + Dec).ToString(TEXT("%d/%m à %H:%M"))); UE_LOG(LogMoba, Warning, TEXT("%s"), *MobaLangue::Tr(FString::Printf(TEXT("MONDE repris de la copie %s"), Copies[Lu]))); }
	const FString Dh = D / TEXT("habitants"); TArray<FString> L; I.FindFiles(L, *(Dh / TEXT("*.bin")), true, false);
	for (const FString& F : L)
	{
		if (!F.EndsWith(TEXT(".bin"))) { continue; } bool bOk = false;
		for (int32 k = 0; k < 2 && !bOk; ++k)
		{
			const FString C = k ? Dh / TEXT("avant") / F : Dh / F; TArray<uint8> O; const int32 E = LitFichier(C, O); if (E == 1) { continue; } if (E == 2) { Non = TEXT("Le fichier d’un habitant est tenu par un autre programme"); Habitants.Reset(); return false; }
			if (!Verifie(O)) { TUniquePtr<FMobaHabitant> B = MakeUnique<FMobaHabitant>(); FMobaPli X(O); PlieHabitant(X, *B); if (X.Bon()) { bOk = true; if (!ParId(B->Id)) { Habitants.Add(MoveTemp(B)); } if (!k) { I.Copy(*(Dh / TEXT("avant") / F), *C); } continue; } }
			UE_LOG(LogMoba, Warning, TEXT("%s"), *MobaLangue::Tr(FString::Printf(TEXT("HABITANT illisible : %s"), *C))); if (!k) { I.Copy(*(Dh / TEXT("illisibles") / FPaths::GetBaseFilename(F) + FDateTime::Now().ToString(TEXT("_%Y%m%d_%H%M%S")) + TEXT(".bin")), *C); }
		}
	}
	if (Lu < 0) { return false; } UE_LOG(LogMoba, Display, TEXT("%s"), *MobaLangue::Tr(FString::Printf(TEXT("MONDE relu « %s » jour %d, %d pieces, %d habitants"), *NomMonde, NumJour(), M->Pieces.Num(), Habitants.Num()))); return true;
}

// =====================================================================================
//  La liste des mondes
// =====================================================================================
FMobaChoixMonde Moba::GChoixMonde; FString Moba::GSouciMonde;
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
		if (N.StartsWith(TEXT("_"))) { continue; } FString T; FFileHelper::LoadFileToString(T, *(R / N / TEXT("fiche.json")), FFileHelper::EHashOptions::None, FILEREAD_Silent); TSharedPtr<FJsonObject> J; if (T.IsEmpty() || !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(T), J) || !J.IsValid()) { if (!IFileManager::Get().FileExists(*(R / N / TEXT("monde.bin")))) { continue; } J = MakeShared<FJsonObject>(); }      // sans sa fiche, un monde se montre quand meme
		FMobaFicheMonde F; F.Chemin = R / N; double X = 0; FString G; J->TryGetStringField(TEXT("nom"), F.Nom); if (J->TryGetStringField(TEXT("graine"), G)) { F.Graine = FCString::Atoi64(*G); } if (J->TryGetNumberField(TEXT("jour"), X)) { F.Jour = (int32)X; } if (J->TryGetNumberField(TEXT("vaincus"), X)) { F.Vaincus = (int32)X; } if (J->TryGetNumberField(TEXT("habitants"), X)) { F.Habitants = (int32)X; } if (J->TryGetNumberField(TEXT("difficulte"), X)) { F.Difficulte = (int32)X; } if (J->TryGetNumberField(TEXT("garde"), X)) { F.bGarde = X > 0; }
		F.Quand = IFileManager::Get().GetTimeStamp(*(F.Chemin / TEXT("monde.bin"))); if (F.Quand == FDateTime::MinValue()) { F.Quand = IFileManager::Get().GetTimeStamp(*(F.Chemin / TEXT("fiche.json"))); }
		// Le nom ouvre le dossier : s'il ne mene pas a celui-ci, c'est le dossier qui a raison
		if (F.Nom.IsEmpty() || !FPaths::GetCleanFilename(Moba::DossierMonde(F.Nom)).Equals(N, ESearchCase::IgnoreCase)) { F.Nom = N; } L.Add(F);
	}
	L.Sort([](const FMobaFicheMonde& A, const FMobaFicheMonde& B) { return A.Quand > B.Quand; }); return L;
}
/** Rien n'est vraiment perdu : le dossier part dans « Mondes/_corbeille ». */
bool Moba::EffaceMonde(const FString& Chemin)
{
	for (const FMobaFicheMonde& F : Mondes()) { if (F.Chemin == Chemin) { const FString V = FPaths::ProjectSavedDir() / TEXT("Mondes/_corbeille") / FPaths::GetCleanFilename(F.Chemin) + FDateTime::Now().ToString(TEXT("_%Y%m%d_%H%M%S")); IFileManager::Get().MakeDirectory(*FPaths::GetPath(V), true); return IFileManager::Get().Move(*V, *F.Chemin, true, true); } } return false;
}
