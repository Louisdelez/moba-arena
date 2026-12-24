// Les langues : une phrase francaise entre, celle du joueur sort. On cherche d'abord la phrase entiere, puis les modeles a trous (« Niveau %d »), puis on la decoupe.
#include "MobaLangue.h"
#include "MobaArena.h"
#include "MobaData.h"
#include "MobaMods.h"
#include "MobaReglages.h"
#include "MobaRunes.h"
#include "Dom/JsonObject.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Misc/Parse.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"

namespace
{
	/** Majuscules et accents comptent : « Tour » n'est pas « tour ». */
	struct FJuste : TDefaultMapKeyFuncs<FString, FString, false>
	{
		static bool Matches(const FString& A, const FString& B) { return A.Equals(B, ESearchCase::CaseSensitive); }
		static uint32 GetKeyHash(const FString& K) { return FCrc::StrCrc32(*K); }
	};
	using FTable = TMap<FString, FString, FDefaultSetAllocator, FJuste>;
	struct FJusteCle : DefaultKeyFuncs<FString>
	{
		static bool Matches(const FString& A, const FString& B) { return A.Equals(B, ESearchCase::CaseSensitive); }
		static uint32 GetKeyHash(const FString& K) { return FCrc::StrCrc32(*K); }
	};

	/** Une phrase a trous : ses morceaux fixes, ce que chaque trou accepte, et l'anglais ou les trous portent leur rang. */
	struct FMotif { TArray<FString> Fixe; TArray<bool> Nombre; FString Va; int32 Lettres = 0; };

	FTable Exact, Bas, Avant, Apres, Cache; TArray<FMotif> Motifs; TArray<FString> Noms;
	int32 LangueLue = -1, TourLu = -1, Brut = 0, Plus = 0, Fois = 0; TSet<FString> Dits; TArray<FString> Restes;
	/** Premiere passe : rien ne doit rester en francais. Rates : ce qui n'a pas de traduction complete, pour ne pas le rechercher. */
	bool Exigeant = false; TSet<FString, FJusteCle> Rates;

	/** Invisible, devant ce qui ne se traduit pas. */
	constexpr TCHAR Sceau = 0x2060;

	bool Lettre(TCHAR C) { return (C >= 'a' && C <= 'z') || (C >= 'A' && C <= 'Z') || (C >= 0xC0 && C <= 0x17F && C != 0xD7 && C != 0xF7); }
	bool Chiffre(TCHAR C) { return C >= '0' && C <= '9'; }
	int32 Lettres(const FString& T) { int32 N = 0; for (TCHAR C : T) { N += Lettre(C) ? 1 : 0; } return N; }
	bool Pareil(const FString& A, const FString& B) { return A.Equals(B, ESearchCase::CaseSensitive); }
	FString Petit(const FString& T) { FString R = T; for (TCHAR& C : R.GetCharArray()) { if (C >= 0xC0 && C <= 0xDE && C != 0xD7) { C += 0x20; } else if (C == 0x152) { C = 0x153; } else { C = FChar::ToLower(C); } } return R; }
	FString Grand(const FString& T) { FString R = T; for (TCHAR& C : R.GetCharArray()) { if (C >= 0xE0 && C <= 0xFE && C != 0xF7) { C -= 0x20; } else if (C == 0x153) { C = 0x152; } else { C = FChar::ToUpper(C); } } return R; }

	/** « 2,5 » s'ecrit « 2.5 », « 40 % » s'ecrit « 40% », « 1 200 » s'ecrit « 1,200 ». */
	FString Chiffres(const FString& T)
	{
		FString R; R.Reserve(T.Len());
		for (int32 i = 0; i < T.Len(); ++i)
		{
			const TCHAR C = T[i], P = i ? T[i - 1] : 0, S = i + 1 < T.Len() ? T[i + 1] : 0; const bool bVide = C == ' ' || C == 0xA0 || C == 0x202F;
			if (C == ',' && Chiffre(P) && Chiffre(S)) { R += TEXT('.'); continue; }
			if (bVide && Chiffre(P) && S == '%') { continue; }
			if (bVide && Chiffre(P) && i + 3 < T.Len() && Chiffre(T[i + 1]) && Chiffre(T[i + 2]) && Chiffre(T[i + 3]) && (i + 4 >= T.Len() || !Chiffre(T[i + 4]))) { R += TEXT(','); continue; }
			R += C;
		}
		return R;
	}

	/** « L'Envers » s'ecrit avec l'une ou l'autre apostrophe. */
	FString Droite(const FString& T) { FString R = T; for (TCHAR& C : R.GetCharArray()) { if (C == 0x2019) { C = '\''; } } return R; }

	void Range(const FString& Fr0, const FString& En)
	{
		const FString Fr = Droite(Fr0); if (Fr.IsEmpty() || En.IsEmpty()) { return; }
		// Un modele a trous ; les blancs du bord sont ranges a part (voir Dit)
		if (Fr.Contains(TEXT("%")))
		{
			if (const FString Tf = Fr.TrimStartAndEnd(); Tf.Len() != Fr.Len()) { Range(Tf, En.TrimStartAndEnd()); return; }
			FMotif M; FString F; int32 i = 0;
			while (i < Fr.Len())
			{
				if (Fr[i] != '%') { F += Fr[i++]; continue; } if (i + 1 < Fr.Len() && Fr[i + 1] == '%') { F += TEXT('%'); i += 2; continue; }
				int32 j = i + 1; while (j < Fr.Len() && (Chiffre(Fr[j]) || Fr[j] == '.' || Fr[j] == '+' || Fr[j] == '-' || Fr[j] == '#')) { ++j; } while (j < Fr.Len() && Fr[j] == 'l') { ++j; }
				if (j >= Fr.Len() || !FCString::Strchr(TEXT("sdifguxXc"), Fr[j])) { F += TEXT('%'); ++i; continue; }
				M.Fixe.Add(F); F.Reset(); M.Nombre.Add(Fr[j] != 's' && Fr[j] != 'c'); i = j + 1;
			}
			M.Fixe.Add(F);
			if (M.Nombre.Num()) { M.Va = En; for (const FString& X : M.Fixe) { M.Lettres += Lettres(X); } Motifs.Add(MoveTemp(M)); return; }
			Exact.Add(F, En); Bas.FindOrAdd(Petit(F)) = En; return;
		}
		Exact.Add(Fr, En); if (FString& B = Bas.FindOrAdd(Petit(Fr)); B.IsEmpty()) { B = En; }
		const FString Tf = Fr.TrimStartAndEnd(), Te = En.TrimStartAndEnd();
		if (Tf.Len() != Fr.Len() && Tf.Len())
		{
			if (!Exact.Contains(Tf)) { Exact.Add(Tf, Te); } if (FString& B = Bas.FindOrAdd(Petit(Tf)); B.IsEmpty()) { B = Te; }
			if (Lettres(Tf) > 1) { if (FChar::IsWhitespace(Fr[Fr.Len() - 1])) { Avant.Add(Fr.TrimStart(), En.TrimStart()); } if (FChar::IsWhitespace(Fr[0])) { Apres.Add(Fr.TrimEnd(), En.TrimEnd()); } }
		}
		// Les listes « a|b|c » et les paragraphes d'une histoire se montrent un par un
		for (const TCHAR* Q : { TEXT("|"), TEXT("\n") }) { if (!Fr.Contains(Q)) { continue; } TArray<FString> A, B; Fr.ParseIntoArray(A, Q); En.ParseIntoArray(B, Q); if (A.Num() == B.Num()) { for (int32 k = 0; k < A.Num(); ++k) { if (!Exact.Contains(A[k])) { Exact.Add(A[k], B[k]); } } } }
	}
	void DeMod(const FMobaMod& M, const TCHAR* L)
	{
		FString S; if (!FFileHelper::LoadFileToString(S, *(M.Dossier / TEXT("langues") / (FString(L) + TEXT(".json"))))) { return; }
		TSharedPtr<FJsonObject> J; const TSharedRef<TJsonReader<>> R = TJsonReaderFactory<>::Create(S); if (!FJsonSerializer::Deserialize(R, J) || !J.IsValid()) { return; }
		for (const auto& X : J->Values) { FString V; if (X.Value.IsValid() && X.Value->TryGetString(V)) { Range(FString(X.Key), V); } }
	}
	bool Lignes(TArray<FString>& T) { const bool b = FFileHelper::LoadFileToStringArray(T, *(FPaths::ProjectContentDir() / TEXT("Moba/Donnees/langues/en.txt"))); if (!b) { UE_LOG(LogMoba, Error, TEXT("LANGUE : en.txt est introuvable")); } return b; }
	void Charge(int32 L)
	{
		const TArray<FMobaMod>& Ici = MobaMods::Trouves(); Exact.Reset(); Bas.Reset(); Avant.Reset(); Apres.Reset(); Cache.Reset(); Motifs.Reset(); Noms.Reset(); LangueLue = L; TourLu = MobaMods::Tour(); ++Fois;
		const TCHAR* Code = L ? TEXT("en") : TEXT("fr"); for (const FMobaMod& M : MobaMods::EnService()) { DeMod(M, Code); }
		for (const FMobaMod& M : Ici) { if (!MobaMods::EnService().ContainsByPredicate([&M](const FMobaMod& X) { return X.Dossier == M.Dossier; })) { DeMod(M, Code); } } if (!L) { return; }
		TArray<FString> T; if (!Lignes(T)) { return; }
		Exact.Reserve(T.Num() + 1024); Bas.Reserve(T.Num() + 1024);
		for (const FString& S : T) { FString A, B; if (!S.StartsWith(TEXT("#")) && S.Split(TEXT("\t"), &A, &B)) { Range(A.Replace(TEXT("\\n"), TEXT("\n")), B.Replace(TEXT("\\n"), TEXT("\n"))); } }
		for (const FMobaHeroDef& H : Moba::Heroes()) { Noms.Add(H.Name); if (!Exact.Contains(H.Name)) { Exact.Add(H.Name, H.Name); } }
		// « Odile : Un seul coup, tres leger. » : la phrase se montre aussi sans le nom
		for (const FMobaHeroDef& H : Moba::Heroes()) { for (const FString& X : H.Liens) { FString N, D; if (X.Split(TEXT(" : "), &N, &D)) { const FString* E = Exact.Find(Droite(X)); if (E && E->StartsWith(N + TEXT(": "))) { const FString V = E->Mid(N.Len() + 2); Exact.Add(Droite(D), V); } } } }
		Motifs.StableSort([](const FMotif& A, const FMotif& B) { return A.Lettres > B.Lettres; }); Noms.StableSort([](const FString& A, const FString& B) { return A.Len() > B.Len(); });
		UE_LOG(LogMoba, Display, TEXT("LANGUE : %d phrases, %d modeles"), Exact.Num(), Motifs.Num());
	}

	bool Dit(const FString& T, FString& Out, int32 Prof);

	/** -MobaLangueManque : ce qui n'a pas d'anglais, meme au milieu d'une phrase traduite. */
	bool Guette() { static const bool b = FParse::Param(FCommandLine::Get(), TEXT("MobaLangueManque")); return b; }
	const FString& Retient(const FString& T) { if (Guette() && Lettres(T) > 1) { Restes.AddUnique(T); } return T; }
	void Avoue(const FString& T) { if (!Dits.Contains(T)) { Dits.Add(T); UE_LOG(LogMoba, Display, TEXT("SANS ANGLAIS : %s"), *T.Replace(TEXT("\n"), TEXT("\\n"))); } }

	/** Les trous d'un modele, dans l'ordre ; faux si la phrase n'est pas de ce modele. */
	bool Colle(const FMotif& M, const FString& T, int32 k, int32 p, TArray<FString>& A)
	{
		const FString& F = M.Fixe[k]; if (F.Len() && (p + F.Len() > T.Len() || FCString::Strncmp(*T + p, *F, F.Len()) != 0)) { return false; } p += F.Len();
		if (k == M.Nombre.Num()) { return p == T.Len(); }
		if (M.Nombre[k])
		{
			int32 q = p; if (q < T.Len() && (T[q] == '-' || T[q] == '+')) { ++q; } const int32 d = q; while (q < T.Len() && (Chiffre(T[q]) || ((T[q] == '.' || T[q] == ',') && q > d && q + 1 < T.Len() && Chiffre(T[q + 1])))) { ++q; } if (q == d) { return false; }
			A.Add(T.Mid(p, q - p)); if (Colle(M, T, k + 1, q, A)) { return true; } A.Pop(); return false;
		}
		const FString& S = M.Fixe[k + 1]; const bool bFin = k + 1 == M.Nombre.Num();
		if (bFin && S.IsEmpty()) { A.Add(T.Mid(p)); return true; }
		for (int32 q = p; q <= T.Len(); ++q)
		{
			if (S.Len()) { q = T.Find(S, ESearchCase::CaseSensitive, ESearchDir::FromStart, q); if (q < 0) { return false; } if (bFin) { q = T.Len() - S.Len(); if (q < p || !T.EndsWith(S, ESearchCase::CaseSensitive)) { return false; } } }
			A.Add(T.Mid(p, q - p)); if (Colle(M, T, k + 1, q, A)) { return true; } A.Pop(); if (bFin) { return false; }
		}
		return false;
	}
	/** L'anglais d'un modele : %1 est le premier trou, {1|game|games} choisit selon ce nombre. */
	FString Remplit(const FString& V, const TArray<FString>& A)
	{
		FString R;
		for (int32 i = 0; i < V.Len(); ++i)
		{
			if (V[i] == '%' && i + 1 < V.Len() && V[i + 1] >= '1' && V[i + 1] <= '9' && A.IsValidIndex(V[i + 1] - '1')) { R += A[V[i + 1] - '1']; ++i; continue; }
			if (V[i] == '{' && i + 2 < V.Len() && Chiffre(V[i + 1]) && V[i + 2] == '|')
			{
				const int32 F = V.Find(TEXT("}"), ESearchCase::CaseSensitive, ESearchDir::FromStart, i), B = V.Find(TEXT("|"), ESearchCase::CaseSensitive, ESearchDir::FromStart, i + 3);
				if (F > B && B > 0 && A.IsValidIndex(V[i + 1] - '1')) { const float N = FMath::Abs(FCString::Atof(*A[V[i + 1] - '1'])); R += N == 1 ? V.Mid(i + 3, B - i - 3) : V.Mid(B + 1, F - B - 1); i = F; continue; }
			}
			R += V[i];
		}
		return R;
	}
	/** Vrai si un modele a donne la phrase. Sans bLarge, chaque trou doit lui-meme se comprendre. */
	bool ParMotif(const FString& T, FString& Out, int32 Prof, bool bLarge)
	{
		for (const FMotif& M : Motifs)
		{
			if (bLarge && M.Lettres < 4) { return false; } const FString& F = M.Fixe[0]; if (F.Len() && (T.Len() < F.Len() || T[0] != F[0])) { continue; }
			TArray<FString> A; if (!Colle(M, T, 0, 0, A)) { continue; } bool bBon = true;
			for (int32 k = 0; k < A.Num() && bBon; ++k)
			{
				if (M.Nombre[k]) { A[k] = Chiffres(A[k]); continue; } if (A[k].Contains(TEXT("  ·  ")) || A[k].Contains(TEXT("\n"))) { bBon = false; break; }
				if (A[k].Len() <= 2 && M.Fixe[k].Len() && Lettre(M.Fixe[k][M.Fixe[k].Len() - 1])) { continue; }      // « jour%s » : la marque du pluriel
				FString X; const bool b = Dit(A[k], X, Prof + 1); if (b) { A[k] = X; } else if (!bLarge || Exigeant) { bBon = false; } else { Retient(A[k]); }
			}
			if (bBon) { Out = Remplit(M.Va, A); return true; }
		}
		return false;
	}
	bool Mot(const FString& T, FString& Out)
	{
		if (const FString* X = Exact.Find(T)) { Out = *X; return true; }
		// La meme phrase, avec d'autres majuscules
		const FString* X = Bas.Find(Petit(T)); if (!X) { return false; }
		if (T.Len() > 1 && Pareil(T, Grand(T))) { Out = Grand(*X); } else if (Pareil(T, Petit(T))) { Out = Petit(*X); } else { Out = *X; if (Lettre(T[0]) && Pareil(T.Left(1), Grand(T.Left(1)))) { Out = Grand(Out.Left(1)) + Out.Mid(1); } } return true;
	}
	/** Coupe a chaque Sep et recolle le plus long qui se comprenne. */
	bool Suite(const FString& T, const TCHAR* Sep, const TCHAR* Va, int32 Garde, FString& Out, int32 Prof)
	{
		TArray<FString> P; const int32 L = FCString::Strlen(Sep); int32 De = 0; for (int32 i; (i = T.Find(Sep, ESearchCase::CaseSensitive, ESearchDir::FromStart, De)) >= 0; ) { P.Add(T.Mid(De, i - De + Garde)); De = i + L; } if (!P.Num()) { return false; } P.Add(T.Mid(De));
		bool bUn = false; FString R; const FString Entre = FString(Sep).Mid(Garde), Met = FString(Va).Mid(Garde);
		for (int32 i = 0; i < P.Num(); )
		{
			int32 n = 0; FString X;
			for (int32 j = FMath::Min(P.Num(), i + 6); j > i && !n; --j) { if (j - i == P.Num()) { continue; } FString C = P[i]; for (int32 k = i + 1; k < j; ++k) { C += Entre + P[k]; } if (Mot(C, X) || (j - i > 1 && ParMotif(C, X, Prof + 1, false))) { n = j - i; } }
			if (n) { bUn = true; } else { n = 1; if (Dit(P[i], X, Prof + 1)) { bUn |= Lettres(P[i]) > 0; } else if (Exigeant) { return false; } else { X = Chiffres(Retient(P[i])); } }
			R += (i ? Met : FString()) + X; i += n;
		}
		if (bUn) { Out = R; } return bUn;
	}
	bool DitTout(const FString& T, FString& Out, int32 Prof);
	bool Dit(const FString& T, FString& Out, int32 Prof)
	{
		if (Exigeant && Rates.Contains(T)) { return false; } if (DitTout(T, Out, Prof)) { return true; } if (Exigeant) { Rates.Add(T); } return false;
	}
	bool DitTout(const FString& T, FString& Out, int32 Prof)
	{
		if (!Lettres(T)) { Out = Chiffres(T); return true; }
		if (Mot(T, Out)) { return true; } if (Lettres(T) < 2) { Out = Chiffres(T); return true; } if (Prof > 7) { return false; }
		// Les blancs du bord restent
		if (FChar::IsWhitespace(T[0]) || FChar::IsWhitespace(T[T.Len() - 1])) { const FString C = T.TrimStartAndEnd(); FString X; if (!Dit(C, X, Prof + 1)) { return false; } const int32 A = T.Len() - T.TrimStart().Len(), B = T.Len() - T.TrimEnd().Len(); Out = T.Left(A) + X + T.Right(B); return true; }
		if (ParMotif(T, Out, Prof, false)) { return true; }
		if (Suite(T, TEXT("\n"), TEXT("\n"), 0, Out, Prof) || Suite(T, TEXT("  ·  "), TEXT("  ·  "), 0, Out, Prof)) { return true; }
		// « +35 puissance », « +10 % de vitesse »
		{
			int32 q = 0; if (T[0] == '+' || T[0] == '-') { ++q; } const int32 d = q; while (q < T.Len() && (Chiffre(T[q]) || ((T[q] == ',' || T[q] == '.') && q + 1 < T.Len() && Chiffre(T[q + 1])))) { ++q; }
			if (q > d && q < T.Len()) { int32 r = q; while (r < T.Len() && (T[r] == ' ' || T[r] == 0xA0 || T[r] == '%')) { ++r; } if (r > q && r < T.Len()) { FString X; if (Dit(T.Mid(r), X, Prof + 1)) { Out = Chiffres(T.Left(r)) + X; return true; } } }
		}
		if (Suite(T, TEXT(" · "), TEXT(" · "), 0, Out, Prof) || Suite(T, TEXT(". "), TEXT(". "), 1, Out, Prof)) { return true; }
		if (ParMotif(T, Out, Prof, true)) { return true; }
		// Un nom de champion suivi de sa couleur : « Kaldor Émeraude »
		for (const FString& N : Noms) { if (T.Len() > N.Len() + 1 && T[N.Len()] == ' ' && T.StartsWith(N, ESearchCase::CaseSensitive)) { FString X; if (Mot(T.Mid(N.Len() + 1), X)) { Out = X + TEXT(" ") + N; return true; } } }
		// « Mods : » puis la suite ; ou la fin d'une annonce
		const FString* Mieux = nullptr; const FString* Va = nullptr; for (const auto& X : Avant) { if (T.Len() > X.Key.Len() && (!Mieux || X.Key.Len() > Mieux->Len()) && T.StartsWith(X.Key, ESearchCase::CaseSensitive)) { Mieux = &X.Key; Va = &X.Value; } }
		if (Mieux) { FString X; const FString R = T.Mid(Mieux->Len()); const bool b = Dit(R, X, Prof + 1); if (b || !Exigeant) { Out = *Va + (b ? X : Retient(R)); return true; } Mieux = nullptr; }
		for (const auto& X : Apres) { if (T.Len() > X.Key.Len() && (!Mieux || X.Key.Len() > Mieux->Len()) && T.EndsWith(X.Key, ESearchCase::CaseSensitive)) { Mieux = &X.Key; Va = &X.Value; } }
		if (Mieux) { FString X; const FString R = T.Left(T.Len() - Mieux->Len()); const bool b = Dit(R, X, Prof + 1); if (b || !Exigeant) { Out = (b ? X : Retient(R)) + *Va; return true; } }
		// Un point au bout, une parenthese autour
		if (const TCHAR C = T[T.Len() - 1]; C == '.' || C == ':' || C == '!' || C == ',') { FString X; if (Dit(T.LeftChop(1).TrimEnd(), X, Prof + 1)) { Out = X + T.Right(1); return true; } }
		if (T.EndsWith(TEXT(")"))) { const int32 i = T.Find(TEXT(" ("), ESearchCase::CaseSensitive, ESearchDir::FromEnd); FString X, Y; if (i > 0 && Dit(T.Left(i), X, Prof + 1)) { const FString R = T.Mid(i + 2, T.Len() - i - 3); const bool b = Dit(R, Y, Prof + 1); if (b || !Exigeant) { Out = X + TEXT(" (") + (b ? Y : Retient(R)) + TEXT(")"); return true; } } }
		if (Suite(T, TEXT(" : "), TEXT(": "), 0, Out, Prof) || Suite(T, TEXT(", "), TEXT(", "), 0, Out, Prof) || Suite(T, TEXT(" / "), TEXT(" / "), 0, Out, Prof) || Suite(T, TEXT(" + "), TEXT(" + "), 0, Out, Prof) || Suite(T, TEXT("  "), TEXT("  "), 0, Out, Prof)) { return true; }
		if (T[0] != '+' && T.Len() < 28 && Suite(T, TEXT("+"), TEXT("+"), 0, Out, Prof)) { return true; }      // Ctrl+Maj+A
		return false;
	}
}

int32 MobaLangue::DuSysteme()
{
	FString S; if (!FParse::Value(FCommandLine::Get(), TEXT("MobaLangue="), S)) { S = FPlatformMisc::GetDefaultLanguage(); } return S.StartsWith(TEXT("fr")) ? 0 : 1;
}
int32 MobaLangue::Active() { return MobaOpt::Num(EOpt::Langue); }
FString MobaLangue::Nom(const FString& T) { return T == TEXT("Joueur") ? T : FString::Chr(Sceau) + T; }      // « Joueur » : le nom de qui n'en a pas choisi
TArray<FString> MobaLangue::Francais(const FString& Anglais)
{
	static const TMultiMap<FString, FString> M = [] { TMultiMap<FString, FString> R; TArray<FString> T; Lignes(T); for (const FString& S : T) { FString A, B; if (!S.StartsWith(TEXT("#")) && S.Split(TEXT("\t"), &A, &B) && B.Len() < 60) { R.Add(B, A); } } return R; }();
	TArray<FString> L; M.MultiFind(Anglais.TrimStartAndEnd(), L, true); return L;
}
void MobaLangue::Oublie() { LangueLue = -1; }
MobaLangue::FBrut::FBrut() { ++Brut; }
MobaLangue::FBrut::~FBrut() { --Brut; }

/** Lit d'un coup toutes les infobulles du jeu, composees comme a l'ecran. */
static void Repasse()
{
	const double T0 = FPlatformTime::Seconds();
	const TCHAR* Bouts[] = { TEXT(" 60 dégâts."), TEXT(" Rend 60 PV."), TEXT(" Disponible au niveau 6."), TEXT(" À trouver dans un coffre ou chez un marchand."), TEXT(" Détail : 60 de base, +20 par rang (magiques), +60 % de l'attaque, +40 % de l'attaque bonus, +60 % de la puissance, +3.0 % de vos PV, +4.0 % des PV de la cible, portée 600.") }; FString Fin; for (const TCHAR* B : Bouts) { Fin += B; }
	for (const FMobaHeroDef& H : Moba::Heroes()) { for (const FString& X : { H.Title, H.Role, H.Lore, H.Origin, H.Story, H.PassifNom, H.Passif }) { MobaLangue::Tr(X); } TArray<FString> P; H.Recit.ParseIntoArray(P, TEXT("|")); for (const FString& X : H.Liens) { FString N, D; if (X.Split(TEXT(" : "), &N, &D)) { P.Add(D); } } for (const FString& X : P) { MobaLangue::Tr(X); } for (const FMobaAbility& A : H.Abilities) { MobaLangue::Tr(A.Name); MobaLangue::Tr(A.Desc + Fin); } }
	for (const FMobaItem& I : Moba::Items()) { for (const FString& X : { I.Name, I.Desc, I.Texte, I.Actif }) { MobaLangue::Tr(X); } }
	for (const FMobaVoie& V : Moba::Voies()) { MobaLangue::Tr(V.Nom); MobaLangue::Tr(V.Devise); for (const FMobaRune& Q : V.R) { if (Q.Nom && Q.Desc) { MobaLangue::Tr(Q.Nom); MobaLangue::Tr(Q.Desc); } } }
	for (const FMobaInvo& I : Moba::Invocateurs()) { MobaLangue::Tr(I.Nom); MobaLangue::Tr(I.Desc); }
	UE_LOG(LogMoba, Display, TEXT("LANGUE : tout est repasse en %.0f ms"), (FPlatformTime::Seconds() - T0) * 1000);
}

/** Le singulier et le pluriel en francais : « 3 {1|partie|parties} » suit le premier nombre de la phrase. */
static FString Accorde(const FString& T)
{
	if (!T.Contains(TEXT("{"))) { return T; } TArray<int64> N; FString R; TArray<TPair<int32, FString>> Trous;
	for (int32 i = 0; i < T.Len(); ++i)
	{
		if (T[i] == '{' && i + 2 < T.Len() && Chiffre(T[i + 1]) && T[i + 2] == '|') { const int32 F = T.Find(TEXT("}"), ESearchCase::CaseSensitive, ESearchDir::FromStart, i); if (F > 0) { Trous.Emplace(R.Len(), T.Mid(i + 1, F - i - 1)); i = F; continue; } }
		if (Chiffre(T[i])) { int64 V = 0; int32 q = i; for (;;) { while (q < T.Len() && Chiffre(T[q])) { V = V * 10 + (T[q] - '0'); ++q; } if (q + 3 < T.Len() && (T[q] == ' ' || T[q] == 0xA0 || T[q] == 0x202F) && Chiffre(T[q + 1]) && Chiffre(T[q + 2]) && Chiffre(T[q + 3])) { ++q; continue; } break; } N.Add(V); R += T.Mid(i, q - i); i = q - 1; continue; }
		R += T[i];
	}
	for (int32 k = Trous.Num() - 1; k >= 0; --k) { const FString& X = Trous[k].Value; const int32 n = X[0] - '1'; FString A, B; X.Mid(2).Split(TEXT("|"), &A, &B); R.InsertAt(Trous[k].Key, N.IsValidIndex(n) && N[n] < 2 ? A : B); } return R;
}
bool MobaLangue::Brute() { return Brut > 0; }
int32 MobaLangue::Epoque() { const int32 L = Active(); if (L != LangueLue || TourLu != MobaMods::Tour()) { Charge(L); if (L && Guette()) { Repasse(); } } return Fois; }
FString MobaLangue::Tr(const FString& T)
{
	if (T.IsEmpty()) { return T; } if (int32 i; T.FindChar(Sceau, i)) { return Tr(T.Left(i)) + T.Mid(i + 1); }
	if (Brut > 0 || !IsInGameThread()) { return T; }
	Epoque(); const int32 L = LangueLue;
	if (!L) { if (Exact.Num()) { if (const FString* X = Exact.Find(Droite(T))) { return *X; } } return Accorde(T); }      // en francais, seul un mod etranger se traduit
	if (const FString* X = Cache.Find(T)) { return *X; } if (Cache.Num() > 6000) { Cache.Reset(); }
	const FString D = Droite(T); FString R; Restes.Reset(); Rates.Reset(); Exigeant = true; const bool bTout = Dit(D, R, 0); Exigeant = false;
	if (!bTout && !Dit(D, R, 0)) { R = Chiffres(T); if (Guette() && Lettres(T) > 1) { Avoue(T); } }
	else if (Restes.Num()) { for (const FString& X : TArray<FString>(Restes)) { if (R.Contains(X, ESearchCase::CaseSensitive)) { Avoue(X); } } }
	return Cache.Add(T, R);
}
