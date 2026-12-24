#include "MobaMods.h"
#include "MobaLangue.h"
#include "MobaEpreuvesDonnees.h"
#include "MobaNueeDonnees.h"
#include "MobaArena.h"
#include "MobaCartes.h"
#include "MobaMiroir.h"
#include "MobaReseau.h"
#include "MobaRunes.h"
#include "Dom/JsonObject.h"
#include "Engine/StaticMesh.h"
#include "Engine/Texture2D.h"
#include "HAL/FileManager.h"
#include "IImageWrapper.h"
#include "IImageWrapperModule.h"
#include "ImageCore.h"
#include "Misc/CommandLine.h"
#include "Misc/ConfigCacheIni.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "Misc/SecureHash.h"
#include "Modules/ModuleManager.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"


namespace
{
	const TCHAR* SectM = TEXT("/Script/MobaArena.Mods");
	constexpr int64 MaxMod = 48ll << 20, MaxFichier = 8ll << 20; constexpr int32 MaxFichiers = 400;
	TArray<FMobaMod> Vus, Service; bool bVus = false; int32 GTour = 1, NbH0 = 0, NbI0 = 0, NbC0 = 0;
	TArray<FMobaMonstreMod> LesMonstres; TArray<FMobaCampMod> LesCamps; TMap<int32, int32> Remplacants;
	TMap<FString, UTexture2D*> Images; TMap<FString, UStaticMesh*> Modeles; TMap<FString, FString> Alias;
	int32 NoRegle = 5000;

	bool Voulu(const FString& F) { const FString E = FPaths::GetExtension(F).ToLower(); return E == TEXT("json") || E == TEXT("png") || E == TEXT("obj") || E == TEXT("md") || E == TEXT("txt"); }
	/** Sans accent, ni majuscule, ni espace : « Épée longue » et « epee longue » sont le meme objet. */
	FString Simple(const FString& S)
	{
		static const FString De = TEXT("àâäáãçéèêëíîïìñóôöòõúûüùýÿœæ’"), Vers = TEXT("aaaaaceeeeiiiinooooouuuuyyoa'"); FString R;
		for (TCHAR C : S.ToLower()) { int32 k; if (De.FindChar(C, k)) { C = Vers[k]; } if (C != ' ' && C != '_' && C != '-') { R.AppendChar(C); } } return R;
	}
	/** Le nom connu le plus proche, pour aider qui s'est trompe d'une lettre. */
	FString Proche(const FString& S, const TArray<FString>& L)
	{
		const FString A = Simple(S); FString M; int32 Mieux = 4;
		for (const FString& X : L)
		{
			const FString B = Simple(X); TArray<int32> P, Q; P.SetNum(B.Len() + 1); Q.SetNum(B.Len() + 1); for (int32 j = 0; j <= B.Len(); ++j) { P[j] = j; }
			for (int32 i = 1; i <= A.Len(); ++i) { Q[0] = i; for (int32 j = 1; j <= B.Len(); ++j) { Q[j] = FMath::Min3(P[j] + 1, Q[j - 1] + 1, P[j - 1] + (A[i - 1] == B[j - 1] ? 0 : 1)); } Swap(P, Q); }
			if (P[B.Len()] < Mieux) { Mieux = P[B.Len()]; M = X; }
		}
		return M;
	}

	/** Lit un objet JSON et note tout ce qui n'est pas compris, avec le nom du fichier. */
	struct FLec
	{
		TSharedPtr<FJsonObject> J; FString Ou; TArray<FString>* Soucis; TSet<FString> Lus;
		FLec(const TSharedPtr<FJsonObject>& InJ, const FString& InOu, TArray<FString>* S) : J(InJ), Ou(InOu), Soucis(S) {}
		~FLec()
		{
			if (!J.IsValid()) { return; }
			for (const auto& P : J->Values) { const FString K(*P.Key); if (!Lus.Contains(K) && !K.StartsWith(TEXT("_"))) { const FString V = Proche(K, Lus.Array()); Dit(V.IsEmpty() ? FString::Printf(TEXT("« %s » n’existe pas ici"), *K) : FString::Printf(TEXT("« %s » n’existe pas ici ; vouliez-vous écrire « %s » ?"), *K, *V)); } }
		}
		void Dit(const FString& S) const { if (Soucis->Num() < 60) { Soucis->Add(FString::Printf(TEXT("%s : %s"), *Ou, *S)); } }
		TSharedPtr<FJsonValue> V(const TCHAR* K) { Lus.Add(K); return J.IsValid() ? J->TryGetField(K) : nullptr; }
		bool A(const TCHAR* K) { return V(K).IsValid(); }
		float N(const TCHAR* K, float D, float Min, float Max)
		{
			const TSharedPtr<FJsonValue> X = V(K); if (!X.IsValid()) { return D; } double R = 0; if (!X->TryGetNumber(R) || !FMath::IsFinite(R)) { Dit(FString::Printf(TEXT("« %s » attend un nombre"), K)); return D; }
			if (R < Min || R > Max) { Dit(FString::Printf(TEXT("« %s » va de %g à %g ; %g est ramené dans ces limites"), K, Min, Max, R)); } return (float)FMath::Clamp(R, (double)Min, (double)Max);
		}
		int32 I(const TCHAR* K, int32 D, int32 Min, int32 Max) { return FMath::RoundToInt(N(K, D, Min, Max)); }
		bool B(const TCHAR* K, bool D) { const TSharedPtr<FJsonValue> X = V(K); bool R = D; if (X.IsValid() && !X->TryGetBool(R)) { Dit(FString::Printf(TEXT("« %s » attend true ou false"), K)); } return R; }
		FString T(const TCHAR* K, const TCHAR* D = TEXT(""), int32 Max = 400)
		{
			const TSharedPtr<FJsonValue> X = V(K); FString R; if (!X.IsValid()) { return D; } if (!X->TryGetString(R)) { Dit(FString::Printf(TEXT("« %s » attend un texte entre guillemets"), K)); return D; }
			FString P; for (TCHAR C : R) { if (C >= 32 || C == '\n') { P.AppendChar(C); } } return P.Left(Max);
		}
		/** Une valeur, ou la liste de ses valeurs par rang : premiere valeur, et pas entre deux rangs. */
		void Rangs(const TCHAR* K, float& Base, float& Pas, float Min, float Max, float Signe = 1)
		{
			const TSharedPtr<FJsonValue> X = V(K); if (!X.IsValid()) { return; } const TArray<TSharedPtr<FJsonValue>>* L; double R = 0;
			if (X->TryGetNumber(R)) { Base = (float)FMath::Clamp(R, (double)Min, (double)Max); Pas = 0; return; }
			if (!X->TryGetArray(L) || !L->Num() || L->Num() > 5) { Dit(FString::Printf(TEXT("« %s » attend un nombre, ou une liste d’un nombre par rang"), K)); return; }
			double P = 0, D = 0; if (!(*L)[0]->TryGetNumber(P) || !L->Last()->TryGetNumber(D)) { Dit(FString::Printf(TEXT("« %s » : la liste ne contient pas que des nombres"), K)); return; }
			P = FMath::Clamp(P, (double)Min, (double)Max); D = FMath::Clamp(D, (double)Min, (double)Max); Base = (float)P; Pas = L->Num() > 1 ? (float)((D - P) / (L->Num() - 1)) * Signe : 0;
		}
		bool C(const TCHAR* K, FLinearColor& Out)
		{
			const FString S = T(K); if (S.IsEmpty()) { return false; } FString H = S; H.RemoveFromStart(TEXT("#")); if (H.Len() != 6) { Dit(FString::Printf(TEXT("« %s » attend une couleur comme \"#ff8030\""), K)); return false; }
			for (TCHAR X : H) { if (!FChar::IsHexDigit(X)) { Dit(FString::Printf(TEXT("« %s » : « %s » n’est pas une couleur"), K, *S)); return false; } } Out = FLinearColor(FColor::FromHex(H)); Out.A = 1; return true;
		}
		bool P(const TCHAR* K, FVector2D& Out)
		{
			const TSharedPtr<FJsonValue> X = V(K); return X.IsValid() && Point(X, Out, K);
		}
		bool Point(const TSharedPtr<FJsonValue>& X, FVector2D& Out, const TCHAR* K) const
		{
			const TArray<TSharedPtr<FJsonValue>>* L; double A0 = 0, B0 = 0; if (!X->TryGetArray(L) || L->Num() != 2 || !(*L)[0]->TryGetNumber(A0) || !(*L)[1]->TryGetNumber(B0)) { Dit(FString::Printf(TEXT("« %s » attend deux nombres : [x, y]"), K)); return false; }
			Out = FVector2D(FMath::Clamp(A0, -30000., 30000.), FMath::Clamp(B0, -30000., 30000.)); return true;
		}
		TArray<TSharedPtr<FJsonValue>> L(const TCHAR* K, int32 Max)
		{
			const TSharedPtr<FJsonValue> X = V(K); if (!X.IsValid()) { return {}; } const TArray<TSharedPtr<FJsonValue>>* R; if (!X->TryGetArray(R)) { Dit(FString::Printf(TEXT("« %s » attend une liste [ … ]"), K)); return {}; }
			TArray<TSharedPtr<FJsonValue>> O = *R; if (O.Num() > Max) { Dit(FString::Printf(TEXT("« %s » : %d au plus"), K, Max)); O.SetNum(Max); } return O;
		}
		/** Une liste de textes, ou un seul texte. */
		TArray<FString> Ts(const TCHAR* K, int32 Max) { TArray<FString> R; const TSharedPtr<FJsonValue> X = V(K); FString S; if (X.IsValid() && X->TryGetString(S)) { R.Add(S); return R; } for (const TSharedPtr<FJsonValue>& Y : L(K, Max)) { if (Y->TryGetString(S)) { R.Add(S.Left(200)); } } return R; }
		TSharedPtr<FJsonObject> O(const TCHAR* K) { const TSharedPtr<FJsonValue> X = V(K); const TSharedPtr<FJsonObject>* R; if (!X.IsValid()) { return nullptr; } if (!X->TryGetObject(R)) { Dit(FString::Printf(TEXT("« %s » attend un bloc { … }"), K)); return nullptr; } return *R; }
		/** Un mot parmi une liste ; -1 : absent ou inconnu. */
		int32 Mot(const TCHAR* K, const TArray<FString>& Mots, int32 D = -1)
		{
			if (!A(K)) { return D; } const FString S = Simple(T(K)); for (int32 i = 0; i < Mots.Num(); ++i) { if (Simple(Mots[i]) == S) { return i; } } Dit(FString::Printf(TEXT("« %s » : choisir parmi %s"), K, *FString::Join(Mots, TEXT(", ")))); return D;
		}
	};

	void Stats(const TSharedPtr<FJsonObject>& J, const FString& Ou, TArray<FString>* So, FMobaStats& S, bool bPart)
	{
		FLec L(J, Ou, So); const float M = bPart ? 5 : 20;
		S.HP = L.N(TEXT("pv"), S.HP, -5000, 60000); S.HPRegen = L.N(TEXT("pv_regen"), S.HPRegen, -500, 500); S.Mana = L.N(TEXT("mana"), S.Mana, -5000, 10000); S.ManaRegen = L.N(TEXT("mana_regen"), S.ManaRegen, -100, 200);
		S.AD = L.N(TEXT("attaque"), S.AD, -500, 3000); S.AP = L.N(TEXT("puissance"), S.AP, -500, 3000); S.Armor = L.N(TEXT("armure"), S.Armor, -200, 1000); S.MR = L.N(TEXT("resistance"), S.MR, -200, 1000);
		S.AS = L.N(TEXT("cadence"), S.AS, -1, M); S.MS = L.N(TEXT("vitesse"), S.MS, -400, 900); S.MSPct = L.N(TEXT("vitesse_part"), S.MSPct, -0.9f, 3); S.Range = L.N(TEXT("portee"), S.Range, -500, 1500);
		S.LifeSteal = L.N(TEXT("vol_de_vie"), S.LifeSteal, 0, 1); S.Omni = L.N(TEXT("soin_sur_degats"), S.Omni, 0, 1); S.Hate = L.N(TEXT("hate"), S.Hate, -100, 500); S.Crit = L.N(TEXT("critique"), S.Crit, 0, 1); S.DegCrit = L.N(TEXT("degats_critiques"), S.DegCrit, 0, 3);
		S.Letalite = L.N(TEXT("letalite"), S.Letalite, 0, 300); S.PenArm = L.N(TEXT("perce_armure"), S.PenArm, 0, 0.9f); S.PenMag = L.N(TEXT("perce_magie"), S.PenMag, 0, 300); S.PenMagPct = L.N(TEXT("perce_magie_part"), S.PenMagPct, 0, 0.9f);
		S.SoinP = L.N(TEXT("force_des_soins"), S.SoinP, 0, 2); S.Tenacity = L.N(TEXT("tenacite"), S.Tenacity, 0, 0.8f); S.ResRal = L.N(TEXT("contre_ralentissement"), S.ResRal, 0, 0.9f);
	}
	/** Ce que donne un objet, ecrit comme ceux du jeu. */
	FString Phrase(const FMobaStats& S)
	{
		TArray<FString> R; auto Nb = [&R](float V, const TCHAR* T) { if (V != 0) { R.Add(FString::Printf(TEXT("%+g %s"), FMath::RoundToFloat(V * 10) / 10, T)); } }; auto Pc = [&R](float V, const TCHAR* T) { if (V != 0) { R.Add(FString::Printf(TEXT("%+d %% %s"), FMath::RoundToInt(V * 100), T)); } };
		Nb(S.AD, TEXT("attaque")); Nb(S.AP, TEXT("puissance")); Nb(S.HP, TEXT("PV")); Nb(S.HPRegen, TEXT("PV par seconde")); Nb(S.Mana, TEXT("mana")); Nb(S.ManaRegen, TEXT("mana par seconde")); Nb(S.Armor, TEXT("armure")); Nb(S.MR, TEXT("résistance magique")); Pc(S.AS, TEXT("vitesse d'attaque")); Nb(S.MS, TEXT("vitesse")); Pc(S.MSPct, TEXT("vitesse")); Nb(S.Range, TEXT("portée"));
		Nb(S.Hate, TEXT("hâte")); Pc(S.Crit, TEXT("chance de critique")); Pc(S.DegCrit, TEXT("dégâts critiques")); Pc(S.LifeSteal, TEXT("vol de vie")); Pc(S.Omni, TEXT("soin sur tous les dégâts")); Nb(S.Letalite, TEXT("létalité")); Pc(S.PenArm, TEXT("pénétration d'armure")); Nb(S.PenMag, TEXT("pénétration magique")); Pc(S.PenMagPct, TEXT("pénétration magique")); Pc(S.SoinP, TEXT("force des soins et boucliers")); Pc(S.Tenacity, TEXT("ténacité")); Pc(S.ResRal, TEXT("résistance aux ralentissements"));
		return FString::Join(R, TEXT(", "));
	}

	const TArray<FString>& NomsCC() { static const TArray<FString> L = { TEXT("projete"), TEXT("silence"), TEXT("aveugle"), TEXT("desarme"), TEXT("charme"), TEXT("effraie"), TEXT("provoque"), TEXT("endort"), TEXT("neutralise"), TEXT("cloue") }; return L; }
	/** Les controles s'ecrivent de la meme facon dans un sort et dans une action. */
	template<class X> void Controles(FLec& L, X& A)
	{
		A.Stun = L.N(TEXT("etourdit"), A.Stun, 0, 5); A.Root = L.N(TEXT("immobilise"), A.Root, 0, 5); A.SlowPct = L.N(TEXT("ralentit"), A.SlowPct, 0, 0.95f); A.SlowDur = L.N(TEXT("ralentit_duree"), A.SlowPct > 0 && A.SlowDur <= 0 ? 1.5f : A.SlowDur, 0, 10);
		for (int32 i = 0; i < ECC::Nb; ++i) { A.CC[i] = L.N(*NomsCC()[i], A.CC[i], 0, 5); } A.Pousse = L.N(TEXT("pousse"), A.Pousse, -900, 900); A.bPull = L.B(TEXT("grappin"), A.bPull);
	}

	const TArray<FString>& NomsFaire() { static const TArray<FString> L = { TEXT("degats"), TEXT("brulure"), TEXT("etat"), TEXT("soin"), TEXT("bouclier"), TEXT("mana"), TEXT("or"), TEXT("experience"), TEXT("vitesse"), TEXT("cadence"), TEXT("stats"), TEXT("invisible"), TEXT("intouchable"), TEXT("purifie"), TEXT("zone"), TEXT("projectile"), TEXT("creature"), TEXT("ruee"), TEXT("saut"), TEXT("recharge"), TEXT("revele"), TEXT("annonce"), TEXT("son"), TEXT("effet"), TEXT("marque"), TEXT("si"), TEXT("attends"), TEXT("hasard") }; return L; }
	const TArray<FString>& NomsQuand() { static const TArray<FString> L = { TEXT("attaque"), TEXT("touche"), TEXT("sort"), TEXT("sort_touche"), TEXT("elimination"), TEXT("acheve"), TEXT("mort"), TEXT("recu"), TEXT("chaque"), TEXT("apparait"), TEXT("actif") }; return L; }
	const TArray<FString>& NomsVers() { static const TArray<FString> L = { TEXT("soi"), TEXT("cible"), TEXT("allies"), TEXT("ennemis"), TEXT("champions_ennemis"), TEXT("equipe"), TEXT("point") }; return L; }

	void Actions(FLec& De, const TCHAR* K, TArray<FMobaAction>& Out, int32 Prof = 0)
	{
		if (Prof > 5) { De.Dit(TEXT("les actions s’emboîtent trop profondément")); return; } int32 n = 0;
		for (const TSharedPtr<FJsonValue>& X : De.L(K, 16))
		{
			++n; const TSharedPtr<FJsonObject>* J; if (!X->TryGetObject(J)) { De.Dit(FString::Printf(TEXT("« %s » : chaque action est un bloc { … }"), K)); continue; }
			FLec L(*J, FString::Printf(TEXT("%s, %s %d"), *De.Ou, K, n), De.Soucis); FMobaAction A; const int32 Q = L.Mot(TEXT("action"), NomsFaire()); if (Q < 0) { if (!L.A(TEXT("action"))) { L.Dit(TEXT("il manque « action »")); } L.J.Reset(); continue; } A.Quoi = (EFaire)Q; A.Id = ++NoRegle;
			static constexpr EVers D[] = { EVers::Cible, EVers::Cible, EVers::Cible, EVers::Soi, EVers::Soi, EVers::Soi, EVers::Soi, EVers::Soi, EVers::Soi, EVers::Soi, EVers::Soi, EVers::Soi, EVers::Soi, EVers::Soi, EVers::Point, EVers::Cible, EVers::Soi, EVers::Point, EVers::Point, EVers::Soi, EVers::Point, EVers::Soi, EVers::Soi, EVers::Soi, EVers::Cible, EVers::Cible, EVers::Soi, EVers::Soi };
			static_assert(UE_ARRAY_COUNT(D) == (int32)EFaire::Nb); A.Vers = (EVers)L.Mot(TEXT("vers"), NomsVers(), (int32)D[Q]);
			L.Rangs(TEXT("valeur"), A.V, A.VNiv, -100000, 100000); A.VNiv = L.N(TEXT("par_niveau"), A.VNiv, -10000, 10000); A.AP = L.N(TEXT("puissance"), 0, -20, 20); A.AD = L.N(TEXT("attaque"), 0, -20, 20); A.PV = L.N(TEXT("mes_pv"), 0, -5, 5); A.PVCible = L.N(TEXT("ses_pv"), 0, 0, 1); A.Manque = L.N(TEXT("pv_manquants"), 0, 0, 1);
			A.Duree = L.N(TEXT("duree"), A.Duree, 0, 300); A.Rayon = L.N(TEXT("rayon"), A.Rayon, 0, 3000); A.Portee = L.N(TEXT("portee"), A.Portee, 0, 20000); A.Vitesse = L.N(TEXT("vitesse"), A.Vitesse, 0, 6000); A.Periode = L.N(TEXT("periode"), A.Periode, 0.1f, 30); A.Angle = L.N(TEXT("angle"), A.Angle, 0, 360); A.Nombre = L.I(TEXT("nombre"), 1, 1, 24); A.Chance = L.N(TEXT("chance"), 1, 0, 1); A.Max = L.I(TEXT("jusqu_a"), A.Quoi == EFaire::Stats ? 1 : 3, 1, 100); A.Slot = L.I(TEXT("numero"), -1, -1, 3);
			A.bMagie = L.B(TEXT("magie"), true); A.bVrai = L.B(TEXT("brut"), false); A.bPerce = L.B(TEXT("traverse"), false); A.bSuit = L.B(TEXT("suit"), false); A.bMoi = L.B(TEXT("autour_de_moi"), false); A.bCouleur = L.C(TEXT("couleur"), A.C); A.Texte = L.T(TEXT("texte"), TEXT(""), 80); A.Nom = L.T(TEXT("nom"), TEXT(""), 60); A.Echelle = L.N(TEXT("echelle"), 1, 0.1f, 8);
			Controles(L, A); if (const TSharedPtr<FJsonObject> S = L.O(TEXT("stats"))) { Stats(S, L.Ou + TEXT(", stats"), De.Soucis, A.S, true); }
			if (A.Quoi == EFaire::Si) { static const TArray<FString> T = { TEXT("pv_sous"), TEXT("pv_au_dessus"), TEXT("mana_sous"), TEXT("champion"), TEXT("sbire"), TEXT("monstre"), TEXT("en_combat"), TEXT("hors_combat"), TEXT("buisson") }; A.Test = L.Mot(TEXT("test"), T, 0); }
			Actions(L, TEXT("faire"), A.Puis, Prof + 1); Actions(L, TEXT("allies"), A.Allies, Prof + 1); Actions(L, TEXT("sinon"), A.Sinon, Prof + 1); Out.Add(MoveTemp(A));
		}
	}
	void Regles(FLec& De, const TCHAR* K, TArray<FMobaRegleMod>& Out)
	{
		int32 n = 0;
		for (const TSharedPtr<FJsonValue>& X : De.L(K, 24))
		{
			++n; const TSharedPtr<FJsonObject>* J; if (!X->TryGetObject(J)) { De.Dit(FString::Printf(TEXT("« %s » : chaque règle est un bloc { … }"), K)); continue; }
			FLec L(*J, FString::Printf(TEXT("%s, règle %d"), *De.Ou, n), De.Soucis); FMobaRegleMod R; const int32 Q = L.Mot(TEXT("quand"), NomsQuand()); if (Q < 0) { if (!L.A(TEXT("quand"))) { L.Dit(TEXT("il manque « quand »")); } L.J.Reset(); continue; }
			R.Quand = (EQuand)Q; R.Id = ++NoRegle; R.Recharge = L.N(TEXT("recharge"), 0, 0, 600); R.Chance = L.N(TEXT("chance"), 1, 0, 1); R.Chaque = L.I(TEXT("un_sur"), 1, 1, 100); R.Periode = L.N(TEXT("secondes"), 1, 0.2f, 600); R.Sort = L.I(TEXT("numero"), -1, -1, 3); R.bChampions = L.B(TEXT("champions_seulement"), false); Actions(L, TEXT("faire"), R.Faire);
			if (R.Quand == EQuand::Chaque && R.Recharge > 0) { R.Periode = FMath::Max(R.Periode, R.Recharge); } if (!R.Faire.Num()) { L.Dit(TEXT("cette règle ne fait rien")); continue; } Out.Add(MoveTemp(R));
		}
	}

	/** Champion du jeu dont le corps, les gestes et les effets sont repris. */
	int32 Champion(FLec& L, const TCHAR* K, int32 D)
	{
		if (!L.A(K)) { return D; } const FString S = L.T(K), Q = Simple(S); TArray<FString> N; for (int32 i = 0; i < NbH0; ++i) { N.Add(Moba::Heroes()[i].Name); if (Simple(N.Last()) == Q) { return i; } }
		const FString P = Proche(S, N); L.Dit(FString::Printf(TEXT("aucun champion du jeu ne s’appelle « %s »%s"), *S, *(P.IsEmpty() ? FString() : FString::Printf(TEXT(" ; peut-être « %s » ?"), *P)))); return D;
	}
	int32 Objet(const FString& S)
	{
		const TArray<FMobaItem>& L = Moba::Items(); auto Va = [&L](const FString& X) { const FString Q = Simple(X); for (int32 i = L.Num() - 1; i >= 0; --i) { if (Simple(L[i].Name) == Q) { return i; } } return (int32)INDEX_NONE; };
		int32 I = Va(S); if (I < 0) { for (const FString& Fr : MobaLangue::Francais(S)) { if (I < 0) { I = Va(Fr); } } } return I;
	}
	int32 Objet(FLec& L, const FString& S)
	{
		const int32 i = Objet(S); if (i >= 0) { return i; } TArray<FString> N; for (const FMobaItem& I : Moba::Items()) { N.Add(I.Name); } const FString P = Proche(S, N);
		L.Dit(FString::Printf(TEXT("aucun objet ne s’appelle « %s »%s"), *S, *(P.IsEmpty() ? FString() : FString::Printf(TEXT(" ; peut-être « %s » ?"), *P)))); return -1;
	}

	/** Pose l'image d'un mod sous le nom que cherche l'interface ; a defaut, montre une image du jeu. */
	void Pose_(FLec& L, const FString& Dossier, const FString& Fichier, const FString& Nom, const FString& Defaut, int32 Max = 2048)
	{
		if (!Fichier.IsEmpty())
		{
			FString P; const FString F = Dossier / Fichier; if (Fichier.Contains(TEXT("..")) || Fichier.Contains(TEXT(":")) || FPaths::GetExtension(Fichier).ToLower() != TEXT("png")) { L.Dit(FString::Printf(TEXT("« %s » : les images sont des .png rangées dans le mod"), *Fichier)); }
			else if (Moba::Serveur()) { return; } else if (UTexture2D* T = MobaMods::Charge(F, Max, P)) { T->AddToRoot(); Images.Add(Nom, T); return; } else { L.Dit(FString::Printf(TEXT("« %s » : %s"), *Fichier, *P)); }
		}
		if (!Defaut.IsEmpty()) { Alias.Add(Nom, Defaut); }
	}

	/** Tous les .json d'un sous-dossier, chacun avec un bloc ou une liste de blocs. */
	void Fichiers(FMobaMod& M, const TCHAR* Sous, TFunctionRef<void(FLec&, const FString&)> F)
	{
		TArray<FString> L; IFileManager::Get().FindFiles(L, *(M.Dossier / Sous / TEXT("*.json")), true, false); if (FPaths::FileExists(M.Dossier / (FString(Sous) + TEXT(".json")))) { L.Add(FString(TEXT("../")) + Sous + TEXT(".json")); } L.Sort();
		for (const FString& N : L)
		{
			const FString Ou = N.StartsWith(TEXT("../")) ? N.Mid(3) : FString(Sous) / N, Chemin = M.Dossier / Ou; FString T; if (IFileManager::Get().FileSize(*Chemin) > MaxFichier || !FFileHelper::LoadFileToString(T, *Chemin)) { M.Soucis.Add(FString::Printf(TEXT("%s : illisible"), *Ou)); continue; }
			TSharedPtr<FJsonValue> V; const TSharedRef<TJsonReader<>> R = TJsonReaderFactory<>::Create(T); if (!FJsonSerializer::Deserialize(R, V) || !V.IsValid()) { M.Soucis.Add(FString::Printf(TEXT("%s : une virgule, une accolade ou un guillemet manque (%s)"), *Ou, *R->GetErrorMessage())); continue; }
			const TSharedPtr<FJsonObject>* O; const TArray<TSharedPtr<FJsonValue>>* A;
			if (V->TryGetObject(O)) { FLec Q(*O, Ou, &M.Soucis); F(Q, FPaths::GetPath(Chemin)); } else if (V->TryGetArray(A)) { int32 n = 0; for (const TSharedPtr<FJsonValue>& X : *A) { ++n; if (X->TryGetObject(O)) { FLec Q(*O, FString::Printf(TEXT("%s, n° %d"), *Ou, n), &M.Soucis); F(Q, FPaths::GetPath(Chemin)); } } }
		}
	}

	// ================================================================= Champions
	const TArray<FString>& NomsType() { static const TArray<FString> L = { TEXT("trait"), TEXT("sol"), TEXT("onde"), TEXT("ruee"), TEXT("bonus"), TEXT("soin"), TEXT("cone"), TEXT("cible"), TEXT("allie"), TEXT("saut") }; return L; }
	void Sort_(FLec& L, FMobaAbility& A, int32 k, const FMobaHeroDef& H)
	{
		A.Name = L.T(TEXT("nom"), *FString::Printf(TEXT("Sort %d"), k + 1), 40); A.Desc = L.T(TEXT("texte"), TEXT(""), 600); A.Type = (EMobaCast)L.Mot(TEXT("type"), NomsType(), 0); A.Color = H.Accent; L.C(TEXT("couleur"), A.Color); const bool bU = k == 3;
		static const float RayonD[] = { 75, 240, 380, 220, 100, 700, 100, 100, 100, 100 }, PorteeD[] = { 950, 850, 0, 520, 0, 0, 600, 600, 750, 450 }, VitesseD[] = { 1500, 0, 0, 1500, 0, 0, 0, 1500, 0, 0 }; const int32 Ty = (int32)A.Type;
		A.CD = bU ? 110 : 10; A.CDPerLevel = 0; L.Rangs(TEXT("recharge"), A.CD, A.CDPerLevel, 0.5f, 600, -1); A.Mana = L.N(TEXT("mana"), bU ? 100 : 50, 0, 1000); A.Range = L.N(TEXT("portee"), PorteeD[Ty], 0, 20000); A.Radius = L.N(TEXT("rayon"), RayonD[Ty], 10, 2500); A.Speed = L.N(TEXT("vitesse"), VitesseD[Ty], 0, 6000); A.Delay = L.N(TEXT("delai"), A.Type == EMobaCast::Ground ? 0.5f : 0, 0, 10);
		L.Rangs(TEXT("degats"), A.Damage, A.DamagePerLevel, 0, 20000); A.APRatio = L.N(TEXT("puissance"), 0, 0, 10); A.ADRatio = L.N(TEXT("attaque"), 0, 0, 10); A.BADRatio = L.N(TEXT("attaque_bonus"), 0, 0, 10); A.PVMoi = L.N(TEXT("mes_pv"), 0, 0, 1); A.PVCible = L.N(TEXT("ses_pv"), 0, 0, 1); A.Execute = L.N(TEXT("pv_manquants"), 0, 0, 1); A.bMagic = L.B(TEXT("magie"), A.ADRatio + A.BADRatio <= A.APRatio);
		A.bPierce = L.B(TEXT("traverse"), false); A.Perce = L.I(TEXT("traverse_combien"), 0, 0, 50); A.Count = L.I(TEXT("nombre"), 1, 1, 24); A.Angle = L.N(TEXT("angle"), A.Type == EMobaCast::Cone ? 60 : 0, 0, 360); A.Splash = L.N(TEXT("explosion"), 0, 0, 1500); Controles(L, A);
		L.Rangs(TEXT("soin"), A.Heal, A.HealPerLevel, 0, 20000); L.Rangs(TEXT("bouclier"), A.Shield, A.ShieldPerLevel, 0, 20000); A.BuffMS = L.N(TEXT("bonus_vitesse"), 0, 0, 3); A.BuffAS = L.N(TEXT("bonus_cadence"), 0, 0, 5); A.BuffDur = L.N(TEXT("duree"), 4, 0, 60); A.bStealth = L.B(TEXT("invisible"), false); A.Charges = L.I(TEXT("reserve"), 0, 0, 10); A.Canal = L.N(TEXT("incantation"), 0, 0, 10); A.bSurCoup = L.B(TEXT("comme_une_attaque"), false); A.bPassif = L.B(TEXT("passif"), false);
		Actions(L, TEXT("faire"), A.Faire); Actions(L, TEXT("sur_touche"), A.SurTouche); if (A.Desc.IsEmpty()) { L.Dit(TEXT("sans « texte », les joueurs ne sauront pas ce que fait ce sort")); }
	}
	void LitChampion(FMobaMod& M, FLec& L, const FString& Do)
	{
		TArray<FMobaHeroDef>& Hs = Moba::HeroesM(); if (Hs.Num() - NbH0 >= MobaMods::MaxHeros) { L.Dit(TEXT("trop de champions en service")); return; }
		const int32 Id = Hs.Num(), Mo = Champion(L, TEXT("modele"), 0); FMobaHeroDef H; const FMobaHeroDef& Mod = Hs[Mo]; H.Modele = Mod.Modele >= 0 ? Mod.Modele : Mo; H.bMod = true;
		H.Name = L.T(TEXT("nom"), TEXT("Sans nom"), 24); H.Title = L.T(TEXT("titre"), TEXT(""), 50); static const TArray<FString> Ro = { TEXT("Combattant"), TEXT("Tireur"), TEXT("Mage"), TEXT("Assassin"), TEXT("Tank"), TEXT("Soutien") }; H.Role = Ro[FMath::Max(0, L.Mot(TEXT("role"), Ro, 0))];
		H.Lore = L.T(TEXT("conseil"), TEXT(""), 300); H.Origin = L.T(TEXT("origine"), TEXT(""), 60); H.Story = L.T(TEXT("histoire"), TEXT(""), 600); H.Recit = L.T(TEXT("recit"), TEXT(""), 8000).Replace(TEXT("\n"), TEXT("|")); H.Liens = L.Ts(TEXT("liens"), 8);
		H.bFemale = Mod.bFemale; H.bRanged = L.B(TEXT("a_distance"), Mod.bRanged); H.AttackAnim = Mod.AttackAnim; H.ColorA = Mod.ColorA; H.ColorB = Mod.ColorB; H.Accent = Mod.Accent; L.C(TEXT("couleur"), H.Accent); H.Scale = L.N(TEXT("taille"), Mod.Scale, 0.6f, 2);
		H.Base = Mod.Base; H.PerLevel = Mod.PerLevel; if (H.bRanged != Mod.bRanged) { H.Base.Range = H.bRanged ? 550 : 140; } if (const TSharedPtr<FJsonObject> S = L.O(TEXT("base"))) { Stats(S, L.Ou + TEXT(", base"), &M.Soucis, H.Base, false); } if (const TSharedPtr<FJsonObject> S = L.O(TEXT("par_niveau"))) { Stats(S, L.Ou + TEXT(", par_niveau"), &M.Soucis, H.PerLevel, true); }
		H.Base.HP = FMath::Max(100.f, H.Base.HP); H.Base.AS = FMath::Clamp(H.Base.AS, 0.2f, 2.f); H.Base.MS = FMath::Clamp(H.Base.MS, 150.f, 600.f); H.Base.Range = FMath::Clamp(H.Base.Range, 80.f, 1200.f);
		if (const TSharedPtr<FJsonObject> P = L.O(TEXT("passif"))) { FLec Q(P, L.Ou + TEXT(", passif"), &M.Soucis); H.PassifNom = Q.T(TEXT("nom"), TEXT("Capacité passive"), 40); H.Passif = Q.T(TEXT("texte"), TEXT(""), 600); Regles(Q, TEXT("regles"), H.Regles); }
		const TArray<TSharedPtr<FJsonValue>> So = L.L(TEXT("sorts"), 4); for (int32 k = 0; k < 4; ++k) { FMobaAbility A; const TSharedPtr<FJsonObject>* J; if (So.IsValidIndex(k) && So[k]->TryGetObject(J)) { FLec Q(*J, FString::Printf(TEXT("%s, sort %d"), *L.Ou, k + 1), &M.Soucis); Sort_(Q, A, k, H); } else { L.Dit(FString::Printf(TEXT("il manque le sort %d sur 4"), k + 1)); A = Mod.Abilities[k]; } A.Style = H.Modele + 1; H.Abilities.Add(MoveTemp(A)); }
		for (const FString& S : L.Ts(TEXT("objets"), 6)) { const int32 i = Objet(L, S); if (i >= 0) { H.Build.Add(i); } } if (!H.Build.Num()) { H.Build = Mod.Build; } H.Debut = Mod.Debut; if (L.A(TEXT("depart"))) { const int32 i = Objet(L, L.T(TEXT("depart"))); if (i >= 0) { H.Debut = i; } }
		// Images : celles du mod, sinon celles du champion dont il prend le corps
		FString Im[3]; TArray<FString> Is; FString Ip; if (const TSharedPtr<FJsonObject> J = L.O(TEXT("images"))) { FLec Q(J, L.Ou + TEXT(", images"), &M.Soucis); Im[0] = Q.T(TEXT("affiche")); Im[1] = Q.T(TEXT("carte")); Im[2] = Q.T(TEXT("portrait")); Ip = Q.T(TEXT("passif")); Is = Q.Ts(TEXT("sorts"), 4); }
		if (Im[1].IsEmpty()) { Im[1] = Im[0]; } if (Im[2].IsEmpty()) { Im[2] = Im[1]; } static const TCHAR* Kn[3] = { TEXT("F"), TEXT("K"), TEXT("P") }; for (int32 k = 0; k < 3; ++k) { Pose_(L, Do, Im[k], FString::Printf(TEXT("T_UI_%s%d"), Kn[k], Id), FString::Printf(TEXT("T_UI_%s%d"), Kn[k], H.Modele)); }
		Pose_(L, Do, Ip, Moba::IconeSort(Id, -1), Moba::IconeSort(H.Modele, -1), 512); for (int32 k = 0; k < 4; ++k) { Pose_(L, Do, Is.IsValidIndex(k) ? Is[k] : FString(), Moba::IconeSort(Id, k), Moba::IconeSort(H.Modele, k), 512); }
		Hs.Add(MoveTemp(H)); ++M.Nb[0];
	}

	// ================================================================= Objets
	void LitObjet(FMobaMod& M, FLec& L, const FString& Do)
	{
		TArray<FMobaItem>& Is = Moba::ItemsM(); if (Is.Num() - NbI0 >= MobaMods::MaxObjets) { L.Dit(TEXT("trop d’objets en service")); return; } const int32 Id = Is.Num(); FMobaItem I; I.Name = L.T(TEXT("nom"), TEXT("Objet sans nom"), 40); I.Texte = L.T(TEXT("texte"), TEXT(""), 400); I.Cost = L.I(TEXT("prix"), 1000, 0, 20000);
		static const TArray<FString> R = { TEXT("consommable"), TEXT("depart"), TEXT("bottes"), TEXT("base"), TEXT("avance"), TEXT("majeur") }; I.Rang = L.Mot(TEXT("rang"), R, 5); if (const TSharedPtr<FJsonObject> S = L.O(TEXT("stats"))) { Stats(S, L.Ou + TEXT(", stats"), &M.Soucis, I.Bonus, true); } I.Desc = Phrase(I.Bonus); I.Groupe = L.T(TEXT("un_seul_de"), TEXT(""), 40);
		for (const FString& S : L.Ts(TEXT("composants"), 4)) { const int32 K = Objet(L, S); if (K >= 0) { I.De.Add(K); } } if (I.Rang == 5 && !I.De.Num()) { I.De = { 22, 23 }; I.De.SetNum(1); I.De[0] = I.Bonus.AP > I.Bonus.AD ? 23 : (I.Bonus.HP > 0 && I.Bonus.AD <= 0 ? 24 : 22); }
		Regles(L, TEXT("regles"), I.Regles); if (const TSharedPtr<FJsonObject> J = L.O(TEXT("actif"))) { FLec Q(J, L.Ou + TEXT(", actif"), &M.Soucis); I.Actif = Q.T(TEXT("nom"), TEXT("Actif"), 40); I.ActifCD = Q.N(TEXT("recharge"), 60, 1, 600); I.ActifPortee = Q.N(TEXT("portee"), 0, 0, 2000); static const TArray<FString> V = { TEXT("soi"), TEXT("ennemi"), TEXT("sol"), TEXT("allie") }; I.ActifCible = Q.Mot(TEXT("cible"), V, 0); FMobaRegleMod X; X.Quand = EQuand::Actif; X.Id = ++NoRegle; Actions(Q, TEXT("faire"), X.Faire); I.Regles.Add(MoveTemp(X)); }
		int32 Som = 0; for (int32 K : I.De) { Som += Is[K].Cost; } if (I.De.Num() && Som > I.Cost) { L.Dit(FString::Printf(TEXT("ses composants coûtent %d, plus que son prix"), Som)); I.Cost = Som + 100; }
		Pose_(L, Do, L.T(TEXT("image")), FString::Printf(TEXT("T_UI_I%d"), Id), FString::Printf(TEXT("T_UI_I%d"), I.De.Num() ? I.De[0] : (I.Rang == 0 ? 0 : 1)), 512); const TArray<int32> De = I.De; Is.Add(MoveTemp(I)); for (int32 K : De) { Is[K].Vers.AddUnique(Id); } ++M.Nb[1];
	}

	// ================================================================= Runes
	void LitVoie(FMobaMod& M, FLec& L, const FString& Do)
	{
		TArray<FMobaVoie>& Vs = Moba::VoiesM(); if (Vs.Num() >= Moba::NbVoies) { L.Dit(TEXT("trop de voies de runes en service")); return; } const int32 V = Vs.Num(); FMobaVoie X; X.Nom = MobaMods::Garde(L.T(TEXT("nom"), TEXT("Voie sans nom"), 24)); X.Devise = MobaMods::Garde(L.T(TEXT("devise"), TEXT(""), 60)); X.C = FLinearColor(0.7f, 0.6f, 0.4f); L.C(TEXT("couleur"), X.C);
		Pose_(L, Do, L.T(TEXT("image")), FString::Printf(TEXT("T_UI_RV%d"), V), TEXT("T_UI_RV0"), 512); Pose_(L, Do, L.T(TEXT("fond")), FString::Printf(TEXT("T_UI_RB%d"), V), TEXT("T_UI_RB0")); const TArray<TSharedPtr<FJsonValue>> Rs = L.L(TEXT("runes"), 13); if (Rs.Num() < 12) { L.Dit(TEXT("une voie compte 12 runes : 3 majeures, puis 3 rangs de 3 (une 13e fait une quatrième majeure)")); }
		for (int32 k = 0; k < 12 || k < Rs.Num(); ++k)
		{
			const TSharedPtr<FJsonObject>* J; if (!Rs.IsValidIndex(k) || !Rs[k]->TryGetObject(J)) { X.R[k].Nom = TEXT("—"); X.R[k].Desc = TEXT("Rune absente du mod."); Alias.Add(FString::Printf(TEXT("T_UI_R%d%d"), V, k), FString::Printf(TEXT("T_UI_R0%d"), k == 12 ? 0 : k)); continue; }
			FLec Q(*J, FString::Printf(TEXT("%s, rune %d"), *L.Ou, k + 1), &M.Soucis); X.R[k].Nom = MobaMods::Garde(Q.T(TEXT("nom"), TEXT("Rune sans nom"), 40)); X.R[k].Desc = MobaMods::Garde(Q.T(TEXT("texte"), TEXT(""), 400)); if (const TSharedPtr<FJsonObject> S = Q.O(TEXT("stats"))) { Stats(S, Q.Ou + TEXT(", stats"), &M.Soucis, X.R[k].Bonus, true); }
			Regles(Q, TEXT("regles"), X.R[k].Regles); Pose_(Q, Do, Q.T(TEXT("image")), FString::Printf(TEXT("T_UI_R%d%d"), V, k), FString::Printf(TEXT("T_UI_R0%d"), k == 12 ? 0 : k), 512);
		}
		Vs.Add(MoveTemp(X)); ++M.Nb[2];
	}

	// ================================================================= Monstres
	const TArray<FString>& NomsMonstre() { static const TArray<FString> L = { TEXT("loup"), TEXT("golem"), TEXT("feu follet"), TEXT("Filandre"), TEXT("Gardeau"), TEXT("Roncier"), TEXT("Crapaud"), TEXT("Rapace"), TEXT("Crabe"), TEXT("Vouivre"), TEXT("Silure"), TEXT("Brumeloup"), TEXT("Meulier"), TEXT("Vasard"), TEXT("Bélier") }; return L; }
	void LitMonstre(FMobaMod& M, FLec& L, const FString& Do)
	{
		if (LesMonstres.Num() >= MobaMods::MaxMonstres) { L.Dit(TEXT("trop de monstres en service")); return; } FMobaMonstreMod X; X.Nom = L.T(TEXT("nom"), TEXT("Monstre"), 40); X.Id = L.T(TEXT("id"), *X.Nom, 40);
		static const TCHAR* Corps[] = { TEXT("SM_Wolf"), TEXT("SM_Golem"), TEXT("SM_Wisp"), TEXT("SM_Boss"), TEXT("SM_C_Gardeau"), TEXT("SM_C_Roncier"), TEXT("SM_C_Crapaud"), TEXT("SM_C_Rapace"), TEXT("SM_C_Crabe"), TEXT("SM_C_Vouivre"), TEXT("SM_C_Silure"), TEXT("SM_C_Brumeloup"), TEXT("SM_C_Meulier"), TEXT("SM_C_Vasard"), TEXT("SM_C_Belier"), TEXT("SM_C_Ours"), TEXT("SM_C_Dragon"), TEXT("SM_C_Dame"), TEXT("SM_C_Rampant"), TEXT("SM_C_Revenant"), TEXT("SM_C_Tourelle") };
		static const TArray<FString> Noms = [] { TArray<FString> N = NomsMonstre(); N.Append({ TEXT("ours"), TEXT("dragon"), TEXT("dame"), TEXT("rampant"), TEXT("revenant"), TEXT("tourelle") }); return N; }();
		const FString Ob = L.T(TEXT("modele_obj")); X.Modele = Corps[FMath::Max(0, L.Mot(TEXT("modele"), Noms, 0))];
		if (!Ob.IsEmpty()) { FString P; const FString N = FString::Printf(TEXT("MOD_%s_%s"), *M.Id, *Ob); if (Ob.Contains(TEXT("..")) || Ob.Contains(TEXT(":")) || FPaths::GetExtension(Ob).ToLower() != TEXT("obj")) { L.Dit(FString::Printf(TEXT("« %s » : un modèle est un .obj rangé dans le mod"), *Ob)); } else if (Moba::Serveur()) { X.Modele = N; } else if (UStaticMesh* S = MobaMods::LitObj(Do / Ob, P)) { Modeles.Add(N, S); X.Modele = N; } else { L.Dit(FString::Printf(TEXT("« %s » : %s"), *Ob, *P)); } }
		X.Base.HP = 900; X.Base.AD = 30; X.Base.AS = 0.7f; X.Base.Range = 110; X.Base.MS = 380; X.ParNiveau.HP = 80; X.ParNiveau.AD = 2.5f; if (const TSharedPtr<FJsonObject> S = L.O(TEXT("base"))) { Stats(S, L.Ou + TEXT(", base"), &M.Soucis, X.Base, false); } if (const TSharedPtr<FJsonObject> S = L.O(TEXT("par_niveau"))) { Stats(S, L.Ou + TEXT(", par_niveau"), &M.Soucis, X.ParNiveau, false); }
		X.Echelle = L.N(TEXT("taille"), 1, 0.2f, 5); X.Rayon = L.N(TEXT("rayon"), 60, 15, 400); X.Tete = L.N(TEXT("hauteur"), 180, 40, 900); X.Petit = L.N(TEXT("force_des_petits"), 0.4f, 0.05f, 1); X.Or = L.I(TEXT("or"), 60, 0, 2000); X.XP = L.I(TEXT("experience"), 150, 0, 3000); X.bGrand = L.B(TEXT("grand"), false); X.bCouleur = L.C(TEXT("couleur"), X.Couleur);
		static const TArray<FString> Em = { TEXT("aucun"), TEXT("braise"), TEXT("maree") }; X.Embleme = (EMobaBuff)L.Mot(TEXT("embleme"), Em, 0); Regles(L, TEXT("regles"), X.Regles); const int32 Ty = MobaMods::Monstre0 + LesMonstres.Num(); if (L.A(TEXT("remplace"))) { const int32 R = L.Mot(TEXT("remplace"), NomsMonstre()); if (R >= 0) { Remplacants.Add(R, Ty); } }
		for (const TSharedPtr<FJsonValue>& V : L.L(TEXT("camps"), 24)) { const TSharedPtr<FJsonObject>* J; if (!V->TryGetObject(J)) { continue; } FLec Q(*J, L.Ou + TEXT(", camp"), &M.Soucis); FMobaCampMod C; C.Monstre = X.Id; C.Carte = Q.T(TEXT("carte"), TEXT(""), 40); Q.P(TEXT("ou"), C.Ou); C.Angle = Q.N(TEXT("angle"), 0, -360, 360); C.Premier = Q.N(TEXT("premier"), 60, 0, 3600); C.Retour = Q.N(TEXT("retour"), 90, 0, 3600); C.Petits = Q.I(TEXT("petits"), 0, 0, 6); LesCamps.Add(C); }
		LesMonstres.Add(MoveTemp(X)); ++M.Nb[3];
	}

	// ================================================================= Modes et cartes
	const TArray<FString>& NomsRegle() { static const TArray<FString> L = { TEXT("classique"), TEXT("melee"), TEXT("domination"), TEXT("royale") }; return L; }
	/** Reglages communs aux modes et aux cartes. */
	void Mode(FMobaMod& M, FLec& L, FMobaCarte& C)
	{
		C.Nom = MobaMods::Garde(L.T(TEXT("nom"), TEXT("Mode sans nom"), 40)); C.Accueil = MobaMods::Garde(L.T(TEXT("accueil"), *(FString(TEXT("Bienvenue : ")) + C.Nom), 60)); C.Texte = MobaMods::Garde(L.T(TEXT("texte"), C.Texte, 300)); C.Format = MobaMods::Garde(L.T(TEXT("format"), C.Format, 40));
		if (C.Total == 0) { C.Equipe = L.I(TEXT("par_equipe"), C.Equipe, 1, 5); static const TArray<int32> P[5] = { { 3 }, { 0, 1 }, { 1, 0, 2 }, { 0, 3, 1, 2 }, { 0, 2, 3, 1, 4 } }; if (C.Postes.Num() != C.Equipe) { C.Postes = P[C.Equipe - 1]; } } else { C.Total = L.I(TEXT("combattants"), C.Total, 2, 50); }
		C.NiveauDepart = L.I(TEXT("niveau_depart"), C.NiveauDepart, 1, 18); C.OrDepart = L.N(TEXT("or_depart"), C.OrDepart, 0, 100000); C.OrPlus = L.N(TEXT("or_par_seconde"), C.OrPlus, 0, 1000); C.XPPlus = L.N(TEXT("experience_par_seconde"), C.XPPlus, 0, 1000); C.PremiereVague = L.N(TEXT("premiere_vague"), C.PremiereVague, 0, 1e9f); C.Vague = L.N(TEXT("entre_les_vagues"), 0, 0, 600);
		C.bSansSbires = L.B(TEXT("sans_sbires"), false); C.KRetour = L.N(TEXT("attente_apres_la_mort"), 1, 0.05f, 5); C.KRecharge = L.N(TEXT("recharge_des_sorts"), 1, 0.05f, 5); C.KDegats = L.N(TEXT("degats"), 1, 0.1f, 5); C.KVitesse = L.N(TEXT("vitesse"), 1, 0.4f, 2.5f); C.KSoins = L.N(TEXT("soins"), 1, 0, 5); C.bHasard = L.B(TEXT("champions_au_hasard"), false); C.ButElim = L.I(TEXT("victoire_eliminations"), 0, 0, 1000); C.Temps = L.N(TEXT("victoire_temps"), 0, 0, 7200);
		TArray<FMobaRegleMod> R; Regles(L, TEXT("regles"), R); C.Regles = MakeShared<TArray<FMobaRegleMod>>(MoveTemp(R)); C.bMod = true;
	}
	void ImageCarte(FLec& L, const FString& Do, const FMobaPlanMod* P, int32 Id, int32 De)
	{
		Pose_(L, Do, L.T(TEXT("image")), FString::Printf(TEXT("T_UI_Carte%d"), Id), FString::Printf(TEXT("T_UI_Carte%d"), De)); if (!P || Moba::Serveur()) { return; }
		if (UTexture2D* T = MobaMods::Mini(*P)) { T->AddToRoot(); Images.Add(FString(TEXT("T_Minimap")) + Moba::Cartes()[Id].Suffixe, T); }
	}
	void LitMode(FMobaMod& M, FLec& L, const FString& Do)
	{
		TArray<FMobaCarte>& Cs = Moba::CartesM(); if (Cs.Num() - NbC0 >= MobaMods::MaxCartes) { L.Dit(TEXT("trop de cartes et de modes en service")); return; } TArray<FString> N; for (const FMobaCarte& C : Cs) { N.Add(C.Niveau); } int32 De = -1; const FString Q = Simple(L.T(TEXT("carte"), TEXT("Pont")));
		for (int32 i = 0; i < Cs.Num(); ++i) { if (Simple(Cs[i].Niveau) == Q || Simple(Cs[i].Nom) == Q || Simple(Cs[i].Cle) == Q) { De = i; } } if (De < 0) { N.SetNum(NbC0); L.Dit(FString::Printf(TEXT("« carte » : choisir parmi %s, ou l’« id » d’une carte de mod"), *FString::Join(N, TEXT(", ")))); De = 0; }
		FMobaCarte C = Cs[De]; C.Cle = MobaMods::Garde(M.Id / L.T(TEXT("id"), *L.T(TEXT("nom")), 40)); Mode(M, L, C); const int32 Id = Cs.Add(MoveTemp(C)); ImageCarte(L, Do, nullptr, Id, De < NbC0 ? De : 0); ++M.Nb[5];
	}
	void Pieces(FLec& L, const TCHAR* K, const TCHAR* Quoi, FMobaPlanMod& P, int32 Max)
	{
		for (const TSharedPtr<FJsonValue>& V : L.L(K, Max))
		{
			const TSharedPtr<FJsonObject>* J; FMobaPlanMod::FPiece X; X.Quoi = Quoi; if (!V->TryGetObject(J)) { if (L.Point(V, X.Ou, K)) { P.Pieces.Add(X); } continue; }
			FLec Q(*J, L.Ou + TEXT(", ") + K, L.Soucis); Q.P(TEXT("ou"), X.Ou); X.Angle = Q.N(TEXT("angle"), 0, -360, 360); X.Echelle = Q.N(TEXT("taille"), 1, 0.1f, 10); X.Haut = Q.N(TEXT("hauteur"), 0, -1000, 3000); static const TArray<FString> Ca = { TEXT("bleu"), TEXT("rouge"), TEXT("neutre") }; X.Camp = Q.Mot(TEXT("camp"), Ca, 2); X.Voie = Q.I(TEXT("voie"), 0, -1, 3); X.Rang = Q.I(TEXT("rang"), 0, 0, 9);
			if (Q.A(TEXT("modele"))) { X.Quoi = Q.T(TEXT("modele"), TEXT(""), 80); } P.Pieces.Add(X);
		}
	}
	void LitCarte(FMobaMod& M, FLec& L, const FString& Do)
	{
		TArray<FMobaCarte>& Cs = Moba::CartesM(); if (Cs.Num() - NbC0 >= MobaMods::MaxCartes) { L.Dit(TEXT("trop de cartes et de modes en service")); return; } FMobaCarte C = Cs[0]; const int32 Id = Cs.Num(); C.Niveau = TEXT("Atelier"); C.Suffixe = MobaMods::Garde(FString::Printf(TEXT("Mod%d"), Id)); C.Cle = MobaMods::Garde(M.Id / L.T(TEXT("id"), *L.T(TEXT("nom")), 40));
		C.Regle = (EMobaRegle)L.Mot(TEXT("regle"), NomsRegle(), 0); if (C.Regle == EMobaRegle::Royale) { L.Dit(TEXT("une carte de mod ne peut pas être « royale » ; faites plutôt un mode sur la carte Ile")); C.Regle = EMobaRegle::Classique; } C.Texte = TEXT("Une carte faite par un joueur."); C.Format = TEXT("Carte de mod"); C.Postes.Reset(); C.Equipe = 3; Mode(M, L, C);
		TSharedPtr<FMobaPlanMod> P = MakeShared<FMobaPlanMod>(); P->Dossier = Do; P->Cote = L.N(TEXT("cote"), 9000, 3000, 20000); P->HautMax = L.N(TEXT("hauteur_max"), 250, 0, 900); P->Plan = L.T(TEXT("plan")); P->Hauteurs = L.T(TEXT("hauteurs")); P->Sol = L.T(TEXT("sol")); static const TArray<FString> Th = { TEXT("foret"), TEXT("neige"), TEXT("desert"), TEXT("ruines") }; P->Theme = Th[FMath::Max(0, L.Mot(TEXT("decor_auto"), Th, 0))];
		if (const TSharedPtr<FJsonObject> J = L.O(TEXT("lumiere"))) { FLec Q(J, L.Ou + TEXT(", lumiere"), &M.Soucis); Q.C(TEXT("soleil"), P->Soleil); Q.C(TEXT("brume"), P->Brume); P->Lumiere = Q.N(TEXT("force"), 1, 0.1f, 4); }
		for (const FString& F : { P->Plan, P->Hauteurs, P->Sol }) { if (F.Contains(TEXT("..")) || F.Contains(TEXT(":"))) { L.Dit(TEXT("les images restent dans le dossier du mod")); return; } } if (P->Plan.IsEmpty() || !FPaths::FileExists(Do / P->Plan)) { L.Dit(TEXT("il faut un « plan » : une image .png où chaque couleur dit ce qu’il y a au sol")); return; }
		static const TCHAR* K[] = { TEXT("fontaines"), TEXT("boutiques"), TEXT("nexus"), TEXT("tours"), TEXT("inhibiteurs"), TEXT("autels"), TEXT("sources"), TEXT("points"), TEXT("decor") }; for (const TCHAR* X : K) { Pieces(L, X, X, *P, FCString::Strcmp(X, TEXT("decor")) ? 40 : 600); }
		for (const TSharedPtr<FJsonValue>& V : L.L(TEXT("voies"), 4)) { const TArray<TSharedPtr<FJsonValue>>* A; TArray<FVector2D> Pt; if (V->TryGetArray(A)) { for (const TSharedPtr<FJsonValue>& Y : *A) { FVector2D Q; if (L.Point(Y, Q, TEXT("voies"))) { Pt.Add(Q); } } } if (Pt.Num() >= 2) { P->Voies.Add(Pt); } else { L.Dit(TEXT("une voie demande au moins deux points, du camp bleu vers le camp rouge")); } }
		for (const TSharedPtr<FJsonValue>& V : L.L(TEXT("camps"), 40)) { const TSharedPtr<FJsonObject>* J; if (!V->TryGetObject(J)) { continue; } FLec Q(*J, L.Ou + TEXT(", camp"), &M.Soucis); FMobaCampMod X; X.Monstre = Q.T(TEXT("monstre"), TEXT("loup"), 40); Q.P(TEXT("ou"), X.Ou); X.Angle = Q.N(TEXT("angle"), 0, -360, 360); X.Premier = Q.N(TEXT("premier"), 60, 0, 3600); X.Retour = Q.N(TEXT("retour"), 90, 0, 3600); X.Petits = Q.I(TEXT("petits"), 2, 0, 6); P->Camps.Add(X); }
		auto Nb = [&P](const TCHAR* Q, int32 Camp) { return P->Pieces.ContainsByPredicate([&](const FMobaPlanMod::FPiece& X) { return X.Quoi == Q && X.Camp == Camp; }); };
		for (int32 c = 0; c < 2; ++c) { const TCHAR* Nc = c ? TEXT("rouge") : TEXT("bleu"); if (!Nb(TEXT("fontaines"), c)) { L.Dit(FString::Printf(TEXT("il manque la fontaine du camp %s"), Nc)); return; } if (!Nb(TEXT("nexus"), c) && C.ButElim <= 0 && C.Temps <= 0) { L.Dit(FString::Printf(TEXT("il manque le Nexus du camp %s (ou une autre façon de gagner)"), Nc)); return; } }
		const float De = P->Cote / 2; C.Min = FVector2D(-De, -De); C.Max = FVector2D(De, De); C.VueMin = C.Min; C.VueMax = C.Max; C.BandeY = 0; C.BandeH = 1; C.CamMin = C.Min + FVector2D(500, 500); C.CamMax = C.Max - FVector2D(500, 700);
		FVector2D Bl(-1, 0), Rg(1, 0); for (const FMobaPlanMod::FPiece& X : P->Pieces) { if (X.Quoi == TEXT("fontaines")) { (X.Camp == 0 ? Bl : Rg) = X.Ou; } } C.Axe = (Rg - Bl).GetSafeNormal(); if (C.Axe.IsNearlyZero()) { C.Axe = FVector2D(1, 0); } C.Plan = P; Cs.Add(MoveTemp(C)); ImageCarte(L, Do, P.Get(), Id, 0); ++M.Nb[4];
	}

	bool LitTete(FMobaMod& M)
	{
		FString T; TSharedPtr<FJsonObject> J; M.Nom = M.Id; if (!FFileHelper::LoadFileToString(T, *(M.Dossier / TEXT("mod.json")))) { return false; } const TSharedRef<TJsonReader<>> R = TJsonReaderFactory<>::Create(T);
		if (!FJsonSerializer::Deserialize(R, J) || !J.IsValid()) { M.Soucis.Add(FString::Printf(TEXT("mod.json : une virgule, une accolade ou un guillemet manque (%s)"), *R->GetErrorMessage())); return true; }
		FLec L(J, TEXT("mod.json"), &M.Soucis); M.Nom = L.T(TEXT("nom"), *M.Id, 40); M.Auteur = L.T(TEXT("auteur"), TEXT(""), 40); M.Version = L.T(TEXT("version"), TEXT("1"), 16); M.Texte = L.T(TEXT("description"), TEXT(""), 300); return true;
	}
	void Recense(const FString& D, const FString& Sous, TArray<FString>& Out)
	{
		TArray<FString> F; IFileManager::Get().FindFiles(F, *(D / Sous / TEXT("*")), true, false); for (const FString& X : F) { if (Voulu(X)) { Out.Add(Sous.IsEmpty() ? X : Sous / X); } } if (Out.Num() > MaxFichiers * 2) { return; }
		F.Reset(); IFileManager::Get().FindFiles(F, *(D / Sous / TEXT("*")), false, true); for (const FString& X : F) { if (!X.StartsWith(TEXT("."))) { Recense(D, Sous.IsEmpty() ? X : Sous / X, Out); } }
	}
	FString MarqueDe(const TArray<uint8>& O) { uint8 H[20]; FSHA1::HashBuffer(O.GetData(), O.Num(), H); return BytesToHex(H, 20).ToLower(); }
	bool Pese(FMobaMod& M) { TArray<uint8> O; if (!MobaMods::Emballe(M.Dossier, O)) { M.Soucis.Add(TEXT("ce mod dépasse la taille permise (48 Mo, 400 fichiers, 8 Mo chacun)")); return false; } M.Marque = MarqueDe(O); M.Taille = O.Num(); return true; }
}

const TCHAR* MobaMods::Garde(const FString& S)
{
	static TMap<FString, TUniquePtr<FString>> L; if (const TUniquePtr<FString>* F = L.Find(S)) { return **F->Get(); } return **L.Add(S, MakeUnique<FString>(S)).Get();
}
FString MobaMods::Dossier() { return FPaths::ConvertRelativePathToFull((FPlatformProperties::RequiresCookedData() ? FPaths::RootDir() : FPaths::ProjectDir()) / TEXT("Mods")); }
const TArray<FMobaMod>& MobaMods::EnService() { return Service; }
int32 MobaMods::Tour() { return GTour; }
int32 MobaMods::Heros0() { return NbH0 ? NbH0 : Moba::Heroes().Num(); }
int32 MobaMods::Objets0() { return NbI0 ? NbI0 : Moba::Items().Num(); }
int32 MobaMods::Cartes0() { return NbC0 ? NbC0 : Moba::Cartes().Num(); }
const TArray<FMobaMonstreMod>& MobaMods::Monstres() { return LesMonstres; }
const TArray<FMobaCampMod>& MobaMods::Camps() { return LesCamps; }
const FMobaMonstreMod* MobaMods::Monstre(int32 T) { return LesMonstres.IsValidIndex(T - Monstre0) ? &LesMonstres[T - Monstre0] : nullptr; }
int32 MobaMods::TypeMonstre(const FString& Nom)
{
	auto Va = [](const FString& X) { const FString Q = Simple(X); for (int32 i = LesMonstres.Num() - 1; i >= 0; --i) { if (Simple(LesMonstres[i].Id) == Q || Simple(LesMonstres[i].Nom) == Q) { return Monstre0 + i; } } for (int32 i = 0; i < NomsMonstre().Num(); ++i) { if (Simple(NomsMonstre()[i]) == Q) { return i; } } return (int32)INDEX_NONE; };
	int32 I = Va(Nom); if (I < 0) { for (const FString& Fr : MobaLangue::Francais(Nom)) { if (I < 0) { I = Va(Fr); } } } return I;
}
int32 MobaMods::Remplace(int32 T) { const int32* R = Remplacants.Find(T); return R ? *R : -1; }
UTexture2D* MobaMods::Image(const FString& N) { if (!Images.Num() && !Alias.Num()) { return nullptr; } if (UTexture2D** T = Images.Find(N)) { return *T; } if (const FString* A = Alias.Find(N)) { return Moba::Texture(*A); } return nullptr; }
UStaticMesh* MobaMods::Modele(const FString& N) { UStaticMesh** M = Modeles.Num() ? Modeles.Find(N) : nullptr; return M ? *M : nullptr; }

/** Decode une image avec mefiance : sa taille est lue avant de reserver la moindre memoire. */
UTexture2D* MobaMods::Charge(const FString& F, int32 Max, FString& Pourquoi)
{
	TArray<uint8> O; if (IFileManager::Get().FileSize(*F) > MaxFichier) { Pourquoi = TEXT("plus de 8 Mo"); return nullptr; } if (!FFileHelper::LoadFileToArray(O, *F, FILEREAD_Silent)) { Pourquoi = TEXT("fichier introuvable"); return nullptr; }
	static const uint8 S[8] = { 0x89, 'P', 'N', 'G', 13, 10, 26, 10 }; if (O.Num() < 33 || FMemory::Memcmp(O.GetData(), S, 8)) { Pourquoi = TEXT("ce n’est pas une image .png"); return nullptr; } auto E = [&O](int32 i) { return ((uint32)O[i] << 24) | ((uint32)O[i + 1] << 16) | ((uint32)O[i + 2] << 8) | O[i + 3]; };
	if (E(16) < 1 || E(20) < 1 || E(16) > (uint32)Max || E(20) > (uint32)Max) { Pourquoi = FString::Printf(TEXT("%u × %u : %d de côté au plus"), E(16), E(20), Max); return nullptr; }
	const TSharedPtr<IImageWrapper> W = FModuleManager::LoadModuleChecked<IImageWrapperModule>(TEXT("ImageWrapper")).CreateImageWrapper(EImageFormat::PNG); TArray64<uint8> B; if (!W.IsValid() || !W->SetCompressed(O.GetData(), O.Num()) || !W->GetRaw(ERGBFormat::BGRA, 8, B)) { Pourquoi = TEXT("image abîmée"); return nullptr; }
	const int32 X = W->GetWidth(), Y = W->GetHeight(); UTexture2D* T = UTexture2D::CreateTransient(X, Y, PF_B8G8R8A8); if (!T || B.Num() != (int64)X * Y * 4) { Pourquoi = TEXT("image abîmée"); return nullptr; }
	T->SRGB = true; T->NeverStream = true; T->Filter = TF_Bilinear; T->AddressX = T->AddressY = TA_Clamp; void* D = T->GetPlatformData()->Mips[0].BulkData.Lock(LOCK_READ_WRITE); FMemory::Memcpy(D, B.GetData(), B.Num()); T->GetPlatformData()->Mips[0].BulkData.Unlock(); T->UpdateResource(); return T;
}

bool MobaMods::Emballe(const FString& D, TArray<uint8>& Out)
{
	TArray<FString> L; Recense(D, FString(), L); L.Sort(); if (!L.Num() || L.Num() > MaxFichiers) { return false; } FMobaPli A; uint32 S = 0x4D4F444D, N = L.Num(); A.V(S); A.V(N); int64 T = 0;
	for (FString& F : L) { TArray<uint8> O; const int64 Z = IFileManager::Get().FileSize(*(D / F)); if (Z < 0 || Z > MaxFichier || (T += Z) > MaxMod || !FFileHelper::LoadFileToArray(O, *(D / F))) { return false; } A.Txt(F, 200); uint32 Nb = O.Num(); A.V(Nb); A.Brut(O.GetData(), O.Num()); } Out = MoveTemp(A.O); return true;
}
bool MobaMods::Deballe(const TArray<uint8>& O, const FString& Marque, FString& Pourquoi)
{
	if (MarqueDe(O) != Marque) { Pourquoi = TEXT("le mod reçu est abîmé"); return false; } FMobaPli A(O); uint32 S = 0, N = 0; A.V(S); A.V(N); if (!A.Bon() || S != 0x4D4F444D || N < 1 || N > (uint32)MaxFichiers) { Pourquoi = TEXT("le mod reçu est illisible"); return false; }
	const FString D = FPaths::ConvertRelativePathToFull(FPaths::ProjectSavedDir() / TEXT("ModsServeurs") / Marque); TArray<TPair<FString, TArray<uint8>>> F; int64 T = 0;
	for (uint32 i = 0; i < N; ++i)
	{
		FString P; A.Txt(P, 200); uint32 Nb = 0; A.V(Nb); bool b = A.Bon() && !P.IsEmpty() && Voulu(P) && Nb <= (uint32)MaxFichier && (int32)Nb <= A.Reste() && (T += Nb) <= MaxMod && !P.StartsWith(TEXT("/")) && !P.EndsWith(TEXT("/"));
		TArray<FString> Bouts; P.ParseIntoArray(Bouts, TEXT("/"), false); for (const FString& X : Bouts) { b &= !X.IsEmpty() && !X.StartsWith(TEXT(".")) && !X.EndsWith(TEXT(".")) && !X.EndsWith(TEXT(" ")) && X.Len() < 100; for (TCHAR C : X) { b &= C >= 32 && !FString(TEXT("\\:*?\"<>|")).Contains(FString::Chr(C)); } } if (!b) { Pourquoi = FString::Printf(TEXT("un fichier du mod est refusé (%s)"), *P.Left(60)); return false; }
		TArray<uint8> C; C.SetNumUninitialized(Nb); A.Brut(C.GetData(), Nb); F.Emplace(P, MoveTemp(C));
	}
	for (const auto& X : F) { if (!FFileHelper::SaveArrayToFile(X.Value, *(D / X.Key))) { Pourquoi = TEXT("le disque refuse d’écrire le mod reçu"); return false; } } return true;
}
bool MobaMods::Cherche(const FString& Marque, FMobaMod& Out)
{
	static const bool bSans = FParse::Param(FCommandLine::Get(), TEXT("MobaSansMods")); if (!bSans) { for (const FMobaMod& M : Trouves()) { if (M.Marque == Marque) { Out = M; return true; } } } if (Marque.Len() != 40) { return false; } for (TCHAR C : Marque) { if (!FChar::IsHexDigit(C)) { return false; } }
	FMobaMod M; M.Id = Marque.Left(12); M.Dossier = FPaths::ConvertRelativePathToFull(FPaths::ProjectSavedDir() / TEXT("ModsServeurs") / Marque); M.bRecu = true; if (!FPaths::DirectoryExists(M.Dossier) || !Pese(M) || M.Marque != Marque) { return false; } LitTete(M); Out = M; return true;
}

const TArray<FMobaMod>& MobaMods::Trouves(bool bRelis)
{
	if (bVus && !bRelis) { return Vus; } bVus = true; Vus.Reset(); MobaLangue::Oublie(); const FString D = Dossier(); TArray<FString> L; IFileManager::Get().FindFiles(L, *(D / TEXT("*")), false, true); L.Sort();
	for (const FString& Id : L) { FMobaMod M; M.Id = Id; M.Dossier = D / Id; if (Id.StartsWith(TEXT(".")) || Id.StartsWith(TEXT("_")) || !LitTete(M)) { continue; } if (!Pese(M)) { UE_LOG(LogMoba, Warning, TEXT("MODS : « %s » est laisse de cote : vide, trop gros (%d Mo au plus, 8 Mo par fichier) ou illisible"), *Id, (int32)(MaxMod >> 20)); continue; } Vus.Add(MoveTemp(M)); } return Vus;
}
namespace { TArray<FString> Choisis() { FString S; TArray<FString> L; if (FParse::Value(FCommandLine::Get(), TEXT("MobaMods="), S)) { if (S == TEXT("aucun")) { return L; } if (S == TEXT("tous")) { for (const FMobaMod& M : MobaMods::Trouves()) { L.Add(M.Id); } } else { S.ParseIntoArray(L, TEXT("+")); } } else if (!Moba::Essai() && GConfig->GetString(SectM, TEXT("Actifs"), S, GGameUserSettingsIni)) { S.ParseIntoArray(L, TEXT("|")); } return L; } }
bool MobaMods::Actif(const FString& Id) { return Choisis().Contains(Id); }
void MobaMods::Active(const FString& Id, bool bOui) { if (Moba::Essai()) { return; } TArray<FString> L = Choisis(); L.Remove(Id); if (bOui) { L.Add(Id); } GConfig->SetString(SectM, TEXT("Actifs"), *FString::Join(L, TEXT("|")), GGameUserSettingsIni); GConfig->Flush(false, GGameUserSettingsIni); }
TArray<FMobaMod> MobaMods::Nommes(const TArray<FString>& Ids, bool bTous)
{
	if (bTous) { return Trouves(); } TArray<FMobaMod> L; for (const FString& Id : Ids) { if (const FMobaMod* M = Trouves().FindByPredicate([&Id](const FMobaMod& X) { return X.Id.Equals(Id, ESearchCase::IgnoreCase); })) { L.Add(*M); } else { UE_LOG(LogMoba, Warning, TEXT("MODS : « %s » est introuvable"), *Id); } } return L;
}
TArray<FMobaMod> MobaMods::Choix() { return Nommes(Choisis()); }
bool MobaMods::Pareil(const TArray<FMobaMod>& L) { if (L.Num() != Service.Num()) { return false; } for (int32 i = 0; i < L.Num(); ++i) { if (L[i].Marque != Service[i].Marque) { return false; } } return true; }
void MobaMods::Locaux() { Recompose(Choix()); }

void MobaMods::Recompose(const TArray<FMobaMod>& L)
{
	if (!NbH0) { NbH0 = Moba::HeroesM().Num(); NbI0 = Moba::ItemsM().Num(); NbC0 = Moba::CartesM().Num(); }
	if (Pareil(L)) { return; }
	Moba::RegleTaille(-1, 0); Moba::HeroesM().SetNum(NbH0, EAllowShrinking::No); Moba::ItemsM().SetNum(NbI0, EAllowShrinking::No); for (FMobaItem& I : Moba::ItemsM()) { I.Vers.RemoveAll([](int32 K) { return K >= NbI0; }); } Moba::VoiesM().SetNum(5, EAllowShrinking::No); Moba::CartesM().SetNum(NbC0, EAllowShrinking::No);
	LesMonstres.Reset(); LesCamps.Reset(); Remplacants.Reset(); Alias.Reset(); for (auto& P : Images) { P.Value->RemoveFromRoot(); } Images.Reset(); for (auto& P : Modeles) { P.Value->RemoveFromRoot(); } Modeles.Reset(); NoRegle = 5000; Service = L;
	for (FMobaMod& M : Service)
	{
		// L'ordre compte : les objets avant les champions qui les achetent, les monstres et les cartes avant les modes qui s'en servent
		M.Soucis.Reset(); for (int32& n : M.Nb) { n = 0; } LitTete(M); Fichiers(M, TEXT("objets"), [&M](FLec& Q, const FString& D) { LitObjet(M, Q, D); }); Fichiers(M, TEXT("runes"), [&M](FLec& Q, const FString& D) { LitVoie(M, Q, D); }); Fichiers(M, TEXT("champions"), [&M](FLec& Q, const FString& D) { LitChampion(M, Q, D); });
		Fichiers(M, TEXT("monstres"), [&M](FLec& Q, const FString& D) { LitMonstre(M, Q, D); }); Fichiers(M, TEXT("cartes"), [&M](FLec& Q, const FString& D) { LitCarte(M, Q, D); }); Fichiers(M, TEXT("modes"), [&M](FLec& Q, const FString& D) { LitMode(M, Q, D); });
		UE_LOG(LogMoba, Display, TEXT("MODS : « %s » %s, %d champions, %d objets, %d voies de runes, %d monstres, %d cartes, %d modes, %d remarques"), *M.Nom, *M.Version, M.Nb[0], M.Nb[1], M.Nb[2], M.Nb[3], M.Nb[4], M.Nb[5], M.Soucis.Num()); for (const FString& S : M.Soucis) { UE_LOG(LogMoba, Warning, TEXT("MODS : [%s] %s"), *M.Id, *S); }
	}
	++GTour; Moba::RetientTailles(); MobaPages::Relis();
}

// ================================================================= Epreuves : la Lice
void MobaMods::LitLice(FMobaLice& O)
{
	FString T; TSharedPtr<FJsonValue> V; const TSharedPtr<FJsonObject>* R = nullptr; const FString F = FPaths::ProjectContentDir() / TEXT("Moba/Donnees/lice.json");
	if (!FFileHelper::LoadFileToString(T, *F) || !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(T), V) || !V.IsValid() || !V->TryGetObject(R)) { UE_LOG(LogMoba, Error, TEXT("LICE : %s manque ou ne se lit pas"), *F); return; }
	TArray<FString> So; const int32 Avant = NoRegle; NoRegle = 200000;      // hors des numeros des mods, qui repartent de zero a chaque recomposition
	{
		FLec L(*R, TEXT("lice.json"), &So); auto Entiers = [&](const TCHAR* K, TArray<int32>& X) { for (const TSharedPtr<FJsonValue>& Y : L.L(K, 64)) { double N = 0; if (Y->TryGetNumber(N)) { X.Add(FMath::RoundToInt(N)); } } }; Entiers(TEXT("degats"), O.Degats); Entiers(TEXT("niveaux"), O.Niveaux);
		auto Objets_ = [&](const TCHAR* K, int32 Max, TFunctionRef<void(FLec&)> Fn) { int32 n = 0; for (const TSharedPtr<FJsonValue>& Y : L.L(K, Max)) { ++n; const TSharedPtr<FJsonObject>* J; if (Y->TryGetObject(J)) { FLec X(*J, FString::Printf(TEXT("lice.json, %s %d"), K, n), &So); Fn(X); } } };
		static const TArray<FString> Pour = { TEXT("tous"), TEXT("physique"), TEXT("magie"), TEXT("melee"), TEXT("distance"), TEXT("defense"), TEXT("soutien") };
		Objets_(TEXT("dons"), 40, [&](FLec& X) { FMobaDon D; D.Or = X.N(TEXT("or"), 0, 0, 20000); D.Broderie = X.I(TEXT("broderie"), 0, 0, 5); D.Relique = X.I(TEXT("relique"), 0, 0, 5); D.Forge = X.I(TEXT("forge"), 0, 0, 9); D.Relances = X.I(TEXT("relances"), 0, 0, 9); O.Dons.Add(D); });
		O.PrixForge = L.N(TEXT("prix_forge"), 750, 0, 20000); O.PrixRelique = L.N(TEXT("prix_relique"), 4000, 0, 50000); O.Relances = L.I(TEXT("relances"), 3, 0, 50); O.Marche = L.N(TEXT("marche"), 45, 5, 300); O.Entree = L.N(TEXT("entree"), 4, 1, 30); O.Feu = L.N(TEXT("feu"), 28, 5, 300);
		Objets_(TEXT("broderies"), 400, [&](FLec& X)
		{
			FMobaBroderie B; B.Cle = X.T(TEXT("cle")); B.Nom = X.T(TEXT("nom")); B.Texte = X.T(TEXT("texte")); B.Palier = (uint8)X.I(TEXT("palier"), 0, 0, 3); B.Pour = (EPour)FMath::Max(0, X.Mot(TEXT("pour"), Pour, 0));
			if (const TSharedPtr<FJsonObject> Q = X.O(TEXT("stats"))) { Stats(Q, X.Ou + TEXT(", stats"), &So, B.S, true); } if (const TSharedPtr<FJsonObject> Q = X.O(TEXT("niveau"))) { Stats(Q, X.Ou + TEXT(", niveau"), &So, B.Niveau, true); }
			Regles(X, TEXT("regles"), B.Regles); Actions(X, TEXT("debut"), B.Debut);
			B.Or = X.N(TEXT("or"), 0, 0, 20000); B.Relances = X.I(TEXT("relances"), 0, 0, 20); B.Force = X.N(TEXT("force"), 0, 0, 300); B.Fleurs = X.N(TEXT("fleurs"), 0, 0, 5); B.Invocateurs = X.N(TEXT("invocateurs"), 0, 0, 1); B.Secours = X.N(TEXT("secours"), 0, 0, 600); B.Taille = X.N(TEXT("taille"), 1, 0.5f, 2); B.PvPart = X.N(TEXT("pv_part"), 0, 0, 2); B.PvActuels = X.N(TEXT("pv_actuels"), 0, 0, 0.5f);
			B.Garde = X.N(TEXT("garde"), 0, -1, 0.8f); B.Degats = X.N(TEXT("degats"), 0, 0, 2); B.Loin = X.N(TEXT("loin"), 0, 0, 1); B.TropPlein = X.N(TEXT("trop_plein"), 0, 0, 1); B.Partage = X.N(TEXT("partage"), 0, 0, 1); B.Releve = X.N(TEXT("releve"), 0, 0, 5); B.Acheve = X.N(TEXT("acheve"), 0, 0, 0.3f); B.DonsOr = X.N(TEXT("dons_or"), 0, 0, 3); B.Ralentis = X.N(TEXT("ralentis"), 0, 0, 1);
			B.Souffle = X.N(TEXT("souffle"), 0, 0, 1); B.Ensemble = X.N(TEXT("ensemble"), 0, 0, 0.8f); B.Traque = X.N(TEXT("traque"), 0, 0, 1); B.Passeur = X.N(TEXT("passeur"), 0, 0, 60); B.StatsPart = X.N(TEXT("stats_part"), 0, 0, 2); B.bLames = X.I(TEXT("lames"), 0, 0, 1) > 0; B.bBond = X.I(TEXT("bond"), 0, 0, 1) > 0; B.bVoile = X.I(TEXT("voile"), 0, 0, 1) > 0;
			for (const TSharedPtr<FJsonValue>& Y : X.L(TEXT("tirage"), 6)) { double N = 0; if (Y->TryGetNumber(N)) { B.Tirage.Add(FMath::Clamp((int32)N, 0, 2)); } }
			if (const TSharedPtr<FJsonObject> Q = X.O(TEXT("cumul"))) { FLec C(Q, X.Ou + TEXT(", cumul"), &So); B.Cumul = C.Mot(TEXT("quand"), { TEXT("elimination"), TEXT("defaite"), TEXT("manche") }, 0); B.CumulMax = C.I(TEXT("max"), 99, 1, 999); B.CumulForce = C.N(TEXT("force"), 0, 0, 100); B.bAvant = C.B(TEXT("avant"), false); if (const TSharedPtr<FJsonObject> Q2 = C.O(TEXT("stats"))) { Stats(Q2, C.Ou, &So, B.CumulS, true); } }
			O.Brod.Add(MoveTemp(B));
		});
		Objets_(TEXT("forge"), 40, [&](FLec& X) { FMobaDonForge D; D.Cle = X.T(TEXT("cle")); D.Nom = X.T(TEXT("nom")); D.Stat = X.T(TEXT("stat")); D.Pour = (EPour)FMath::Max(0, X.Mot(TEXT("pour"), Pour, 0)); int32 n = 0; for (const TSharedPtr<FJsonValue>& Y : X.L(TEXT("valeurs"), 3)) { double N = 0; if (Y->TryGetNumber(N) && n < 3) { D.V[n++] = (float)N; } } O.Forge.Add(D); });
		Objets_(TEXT("decrets"), 40, [&](FLec& X) { FMobaDecret D; D.Cle = X.T(TEXT("cle")); D.Nom = X.T(TEXT("nom")); D.Texte = X.T(TEXT("texte")); D.Feu = X.N(TEXT("feu"), 1, 0.1f, 5); D.Or = X.N(TEXT("or"), 0, 0, 5000); D.Taille = X.N(TEXT("taille"), 1, 0.5f, 2); D.PvPart = X.N(TEXT("pv_part"), 0, 0, 2); D.Hate = X.N(TEXT("hate"), 0, 0, 300); D.Fleurs = X.I(TEXT("fleurs"), 1, 1, 5); D.bDons = X.I(TEXT("dons"), 0, 0, 1) > 0; D.bNuit = X.I(TEXT("nuit"), 0, 0, 1) > 0; D.bLien = X.I(TEXT("lien"), 0, 0, 1) > 0; D.bFoudre = X.I(TEXT("foudre"), 0, 0, 1) > 0; O.Decrets.Add(D); });
		Objets_(TEXT("terrains"), 20, [&](FLec& X) { O.TerrainCle.Add(X.T(TEXT("cle"))); O.Terrain.Add(X.T(TEXT("nom"))); });
	}
	NoRegle = Avant; for (const FString& X : So) { UE_LOG(LogMoba, Warning, TEXT("LICE %s"), *X); } UE_LOG(LogMoba, Display, TEXT("LICE : %d broderies, %d dons de forge, %d decrets"), O.Brod.Num(), O.Forge.Num(), O.Decrets.Num());
}
const FMobaLice& Moba::Lice() { static FMobaLice L; static bool bLu = false; if (!bLu) { bLu = true; MobaMods::LitLice(L); } return L; }
void FMobaDonForge::Donne(FMobaStats& S, int32 P) const
{
	const float X = V[FMath::Clamp(P, 0, 2)]; auto Est = [this](const TCHAR* T) { return Stat == T; };
	if (Est(TEXT("attaque"))) { S.AD += X; } else if (Est(TEXT("puissance"))) { S.AP += X; } else if (Est(TEXT("pv"))) { S.HP += X; } else if (Est(TEXT("armure"))) { S.Armor += X; } else if (Est(TEXT("resistance"))) { S.MR += X; } else if (Est(TEXT("cadence"))) { S.AS += X; } else if (Est(TEXT("hate"))) { S.Hate += X; }
	else if (Est(TEXT("vitesse_part"))) { S.MSPct += X; } else if (Est(TEXT("critique"))) { S.Crit += X; } else if (Est(TEXT("soin_sur_degats"))) { S.Omni += X; } else if (Est(TEXT("tenacite"))) { S.Tenacity += X; } else if (Est(TEXT("perce"))) { S.PenArm += X; S.PenMagPct += X; }
}
FString FMobaDonForge::Phrase(int32 P) const { FMobaStats S; Donne(S, P); if (Stat == TEXT("perce")) { return FString::Printf(TEXT("+%d %% de pénétration"), FMath::RoundToInt(S.PenArm * 100)); } return ::Phrase(S); }

// ================================================================= Epreuves : la Nuee
void MobaMods::LitNuee(FMobaNueeD& O)
{
	FString T; TSharedPtr<FJsonValue> V; const TSharedPtr<FJsonObject>* R = nullptr; const FString F = FPaths::ProjectContentDir() / TEXT("Moba/Donnees/nuee.json");
	if (!FFileHelper::LoadFileToString(T, *F) || !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(T), V) || !V.IsValid() || !V->TryGetObject(R)) { UE_LOG(LogMoba, Error, TEXT("NUEE : %s manque ou ne se lit pas"), *F); return; }
	TArray<FString> So; FLec L(*R, TEXT("nuee.json"), &So);
	static const TArray<FString> Gestes = { TEXT("tir"), TEXT("orbite"), TEXT("foudre"), TEXT("trace"), TEXT("retour"), TEXT("zone"), TEXT("suiveurs"), TEXT("onde"), TEXT("traverse"), TEXT("bombe"), TEXT("tourelle"), TEXT("arc"), TEXT("aspire"), TEXT("aura"), TEXT("rayon"), TEXT("ronde"), TEXT("eventail") };
	static const TArray<FString> Bons = { TEXT("armes"), TEXT("degats"), TEXT("hate"), TEXT("zone"), TEXT("duree"), TEXT("nombre"), TEXT("critique"), TEXT("vitesse"), TEXT("pv"), TEXT("regen"), TEXT("armure"), TEXT("aimant"), TEXT("savoir"), TEXT("pv_part"), TEXT("foule"), TEXT("or"), TEXT("soins"), TEXT("vampire"), TEXT("vies"), TEXT("relances") };
	auto Tous = [&](const TCHAR* K, int32 Max, TFunctionRef<void(FLec&, const TSharedPtr<FJsonObject>&)> Fn) { int32 n = 0; for (const TSharedPtr<FJsonValue>& Y : L.L(K, Max)) { ++n; const TSharedPtr<FJsonObject>* J; if (Y->TryGetObject(J)) { FLec X(*J, FString::Printf(TEXT("nuee.json, %s %d"), K, n), &So); Fn(X, *J); } } };
	// Un tableau donne les cinq niveaux ; un nombre seul vaut pour tous
	auto Cinq = [](const TSharedPtr<FJsonObject>& J, const TCHAR* K, float (&Out)[5]) { const TArray<TSharedPtr<FJsonValue>>* A = nullptr; double N = 0; if (J->TryGetArrayField(K, A) && A->Num()) { for (int32 i = 0; i < 5; ++i) { if ((*A)[FMath::Min(i, A->Num() - 1)]->TryGetNumber(N)) { Out[i] = (float)N; } } } else if (J->TryGetNumberField(K, N)) { for (float& X : Out) { X = (float)N; } } };
	auto Commun = [&](FLec& X, const TSharedPtr<FJsonObject>& J, FMobaArmeN& A)
	{
		for (const TCHAR* K : { TEXT("degats"), TEXT("recharge"), TEXT("nombre"), TEXT("rayon"), TEXT("orbite"), TEXT("duree") }) { X.A(K); } A.Cle = X.T(TEXT("cle")); A.Nom = X.T(TEXT("nom")); A.Texte = X.T(TEXT("texte")); Cinq(J, TEXT("degats"), A.Degats); Cinq(J, TEXT("recharge"), A.Recharge); Cinq(J, TEXT("nombre"), A.Nombre); Cinq(J, TEXT("rayon"), A.Rayon); Cinq(J, TEXT("orbite"), A.Orbite); Cinq(J, TEXT("duree"), A.Duree);
		A.Vitesse = X.N(TEXT("vitesse"), A.Vitesse, 50, 6000); A.Portee = X.N(TEXT("portee"), A.Portee, 100, 4000); A.Pousse = X.N(TEXT("pousse"), A.Pousse, 0, 900); A.Ralentit = X.N(TEXT("ralentit"), A.Ralentit, 0, 0.9f); A.Angle = X.N(TEXT("angle"), A.Angle, 0, 360); A.Cadence = X.N(TEXT("cadence"), A.Cadence, 0.05f, 5); A.Vie = X.N(TEXT("vie"), A.Vie, 0, 20); A.Etourdit = X.N(TEXT("etourdit"), A.Etourdit, 0, 5); A.Chaine = X.I(TEXT("chaine"), A.Chaine, 0, 10);
		A.bPerce = X.B(TEXT("perce"), A.bPerce); A.bEclate = X.B(TEXT("eclate"), A.bEclate); A.bRond = X.B(TEXT("rond"), A.bRond); A.bEquipe = X.B(TEXT("equipe"), A.bEquipe);
	};
	TArray<FString> Evo, Pas;
	Tous(TEXT("armes"), 60, [&](FLec& X, const TSharedPtr<FJsonObject>& J) { FMobaArmeN A; A.Geste = (EGesteArme)FMath::Max(0, X.Mot(TEXT("geste"), Gestes, 0)); Commun(X, J, A); A.bClasse = A.Cle.StartsWith(TEXT("s_")); Evo.Add(X.T(TEXT("evo"))); Pas.Add(X.T(TEXT("passif"))); O.Armes.Add(A); });
	Tous(TEXT("evolutions"), 60, [&](FLec& X, const TSharedPtr<FJsonObject>& J)
	{
		const FString De = X.T(TEXT("de")); const int32 I = O.Armes.IndexOfByPredicate([&](const FMobaArmeN& A) { return A.Cle == De; }); if (I < 0) { So.Add(TEXT("evolution sans arme : ") + De); return; }
		FMobaArmeN A = O.Armes[I]; for (auto* Q : { &A.Degats, &A.Recharge, &A.Nombre, &A.Rayon, &A.Orbite, &A.Duree }) { for (int32 k = 0; k < 4; ++k) { (*Q)[k] = (*Q)[4]; } } Commun(X, J, A); A.De = I; O.Evolutions.Add(A);
	});
	auto Bonus = [&](const TCHAR* K, TArray<FMobaBonusN>& Vers, bool bPacte)
	{
		Tous(K, 60, [&](FLec& X, const TSharedPtr<FJsonObject>& J)
		{
			FMobaBonusN B; X.A(TEXT("valeur")); X.A(TEXT("effets")); X.A(TEXT("effet")); B.Cle = X.T(TEXT("cle")); B.Nom = X.T(TEXT("nom")); B.Texte = X.T(TEXT("texte")); B.Rangs = X.I(TEXT("rangs"), 5, 1, 20); B.Prix = X.I(TEXT("prix"), 100, 0, 100000); double N = 0; auto Pose = [&](const FString& Mo, float Va) { const int32 I = Bons.IndexOfByKey(Mo); if (I < 0) { So.Add(FString(K) + TEXT(", effet inconnu : ") + Mo); return; } B.V[bPacte && I == EBon::Armes ? EBon::Places : I] = Va; };
			if (J->HasField(TEXT("effet")) && J->TryGetNumberField(TEXT("valeur"), N)) { Pose(X.T(TEXT("effet")), (float)N); } const TSharedPtr<FJsonObject>* E = nullptr; if (J->TryGetObjectField(TEXT("effets"), E)) { for (const auto& Q : (*E)->Values) { if (Q.Value->TryGetNumber(N)) { Pose(FString(Q.Key), (float)N); } } } Vers.Add(B);
		});
	};
	Bonus(TEXT("passifs"), O.Passifs, false); Bonus(TEXT("pactes"), O.Pactes, true); Bonus(TEXT("atelier"), O.Atelier, false); Bonus(TEXT("faveurs"), O.Faveurs, false);
	auto Mots = [&](FLec& X, const TCHAR* K, TArray<FString>& Vers) { for (const TSharedPtr<FJsonValue>& Y : X.L(K, 12)) { FString S; if (Y->TryGetString(S)) { Vers.Add(S); } } };
	Tous(TEXT("terres"), 12, [&](FLec& X, const TSharedPtr<FJsonObject>&) { FMobaTerreN A; X.A(TEXT("bio")); A.Cle = X.T(TEXT("cle")); A.Nom = X.T(TEXT("nom")); A.Texte = X.T(TEXT("texte")); A.Machine = X.T(TEXT("machine")); A.Boss = X.T(TEXT("boss")); Mots(X, TEXT("betes"), A.Betes); Mots(X, TEXT("elites"), A.Elites); O.Terres.Add(A); });
	for (int32 i = 0; i < O.Armes.Num(); ++i) { O.Armes[i].Evo = O.Evolutions.IndexOfByPredicate([&](const FMobaArmeN& A) { return A.Cle == Evo[i]; }); O.Armes[i].Passif = O.Passifs.IndexOfByPredicate([&](const FMobaBonusN& A) { return A.Cle == Pas[i]; }); if (O.Armes[i].Evo < 0 || O.Armes[i].Passif < 0) { So.Add(TEXT("arme sans evolution ou sans passif : ") + O.Armes[i].Cle); } }
	for (const FString& X : So) { UE_LOG(LogMoba, Warning, TEXT("NUEE %s"), *X); } UE_LOG(LogMoba, Display, TEXT("NUEE : %d armes, %d evolutions, %d passifs, %d pactes, %d rangs d'atelier, %d terres"), O.Armes.Num(), O.Evolutions.Num(), O.Passifs.Num(), O.Pactes.Num(), O.Atelier.Num(), O.Terres.Num());
}
const FMobaNueeD& Moba::Nuee() { static FMobaNueeD L; static bool bLu = false; if (!bLu) { bLu = true; MobaMods::LitNuee(L); } return L; }
