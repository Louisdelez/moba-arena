#include "MobaMonde.h"
#include "Algo/Reverse.h"
#include "Async/Async.h"
#include "Math/RandomStream.h"

// =====================================================================================
//  Hasard et bruit
// =====================================================================================
uint32 FMobaGraine::Mele(int32 X, int32 Y, uint32 S)
{
	uint32 h = (uint32)X * 374761393u + (uint32)Y * 668265263u + S * 2246822519u; h = (h ^ (h >> 13)) * 1274126177u; h ^= h >> 16; h *= 2654435769u; return h ^ (h >> 15);
}
float FMobaGraine::Bruit(uint32 S, double X, double Y)
{
	const int32 Ix = FMath::FloorToInt32(X), Iy = FMath::FloorToInt32(Y); const float Fx = X - Ix, Fy = Y - Iy;
	const float U = Fx * Fx * Fx * (Fx * (Fx * 6 - 15) + 10), V = Fy * Fy * Fy * (Fy * (Fy * 6 - 15) + 10);
	// Trente-deux directions, aucune le long des axes : pas de lignes droites dans le relief
	struct FDir { float X[32], Y[32]; FDir() { for (int32 i = 0; i < 32; ++i) { X[i] = FMath::Cos((i + 0.37f) * PI / 16); Y[i] = FMath::Sin((i + 0.37f) * PI / 16); } } }; static const FDir D;
	auto G = [&](int32 a, int32 b) { const uint32 h = Mele(Ix + a, Iy + b, S) & 31; return D.X[h] * (Fx - a) + D.Y[h] * (Fy - b); };
	return 1.5f * FMath::Lerp(FMath::Lerp(G(0, 0), G(1, 0), U), FMath::Lerp(G(0, 1), G(1, 1), U), V);
}
float FMobaGraine::Fbm(uint32 S, double X, double Y, int32 N)
{
	float R = 0, A = 0.6f, T = 0; for (int32 i = 0; i < N; ++i) { R += A * Bruit(S + i * 101, X, Y); T += A; A *= 0.5f; const double Xx = X; X = X * 1.62 - Y * 1.22 + 17.3; Y = Xx * 1.22 + Y * 1.62 + 9.1; } return R / T;
}

// =====================================================================================
//  La terre en un point
// =====================================================================================
FMobaGraine::FMobaGraine(int64 G, uint8 Ge) : Graine(G), Genre(Ge)
{
	S = Mele((int32)(G & 0xFFFFFFFF), (int32)(G >> 32), 7919); S &= 0x3FFFFFFF; if (Genre) { PoseEpreuve(); } else { PoseLieux(); }
}
float FMobaGraine::Danger(double X, double Y) const { return FMath::Clamp((float)(FMath::Sqrt(X * X + Y * Y) / Rayon) + 0.07f * Bruit(S + 5, X / 21000, Y / 21000), 0.f, 1.3f); }

void FMobaGraine::Point(double X, double Y, const TArray<int32>& Pres, FPoint& O) const
{
	if (Genre) { PointEpreuve(X, Y, O); return; }
	const double Wx = X + 1500 * Bruit(S + 1, X / 5200, Y / 5200), Wy = Y + 1500 * Bruit(S + 2, X / 5200, Y / 5200); const float R = FMath::Sqrt(X * X + Y * Y);
	const float Calme = Lisse(9000, 30000, R), Tc = (Fbm(S + 3, Wx / 47000, Wy / 47000, 2) + 0.03f * Bruit(S + 20, X / 2500, Y / 2500)) * Calme, Hu = (Fbm(S + 4, Wx / 41000, Wy / 41000, 2) + 0.03f * Bruit(S + 21, X / 2300, Y / 2300)) * Calme; O.Dan = Danger(X, Y);
	// Regions : des seuils sur la chaleur, l'eau du ciel et l'eloignement ; leurs bords se fondent
	O.Violet = Lisse(0.885f, 0.915f, O.Dan); O.Cendre = Lisse(0.70f, 0.74f, O.Dan + 0.22f * Bruit(S + 6, Wx / 19000, Wy / 19000)) * (1 - O.Violet);
	const float Reste = 1 - FMath::Max(O.Violet, O.Cendre);
	O.Neige = Lisse(0.13f, 0.20f, -Tc) * Reste; O.Sable = Lisse(0.13f, 0.20f, Tc) * Lisse(0.22f, 0.14f, Hu) * Reste; O.Marais = Lisse(0.17f, 0.24f, Hu) * (1 - O.Neige) * (1 - O.Sable) * Reste; O.Lande = Lisse(0.15f, 0.22f, -Hu) * (1 - O.Neige) * (1 - O.Sable) * Reste;
	O.Bois = Lisse(-0.08f, 0.10f, Fbm(S + 7, Wx / 9000, Wy / 9000, 2) + 0.05f * Calme);
	O.Bio = O.Violet > 0.5f ? EBio::Effiloche : O.Cendre > 0.5f ? EBio::Cendres : O.Neige > 0.5f ? EBio::Givre : O.Sable > 0.5f ? EBio::Sables : O.Marais > 0.5f ? EBio::Marais : O.Lande > 0.5f ? EBio::Lande : (O.Bois > 0.5f ? EBio::Foret : EBio::Prairie);

	// Pres d'un lieu, la terre s'aplanit et se degage
	float Libre = 1, Plan = 0, Hl = 0, Bassin = 0;
	for (int32 i : Pres)
	{
		const FMobaLieu& L = Lieux[i]; if (L.Prof) { continue; } const float D = FVector2D::Distance(L.P(), FVector2D(X, Y)); if (D > L.R + 900) { continue; }
		const float K = Lisse(L.R + 900, L.R, D); if (L.Sorte == ELieu::Silure) { Bassin = FMath::Max(Bassin, Lisse(L.R * 0.62f, L.R * 0.40f, D)); } Libre = FMath::Min(Libre, 1 - K); if (K > Plan) { Plan = K; Hl = L.H; }
	}
	const float Aube = Lisse(1700, 4200, R); Libre = FMath::Min(Libre, Aube);

	// Eau : rivieres sinueuses et lacs
	const float Nr = FMath::Abs(Fbm(S + 8, Wx / 23000, Wy / 23000, 3)), La = Fbm(S + 9, Wx / 12500, Wy / 12500, 2) + 0.05f * Bruit(S + 18, X / 2100, Y / 2100) + 0.02f * Bruit(S + 19, X / 700, Y / 700), Sec = 1 - FMath::Max3(O.Sable * 0.75f, O.Cendre, O.Violet);
	const float Lr = 0.022f * (0.7f + 0.6f * (Bruit(S + 10, X / 4200, Y / 4200) * 0.5f + 0.5f)) * Sec; O.Eau = Sec > 0.05f ? Lisse(Lr * 1.9f, Lr * 0.9f, Nr) * Libre : 0; O.Lac = FMath::Max(Lisse(0.40f, 0.47f, La + 0.10f * O.Marais - 0.25f * (1 - Sec)) * Libre, Bassin); O.Eau = FMath::Max(O.Eau, Lisse(0.f, 0.3f, O.Lac));
	const float Loin = FMath::Min(Lisse(Lr * 1.6f, Lr * 1.6f + 0.075f, Nr + (1 - Sec) * 0.2f), Lisse(0.38f, 0.20f, La)) ;

	// Plateaux : tantot une falaise, tantot une pente douce
	const float Q = FMath::Lerp(0.014f, 0.20f, Lisse(0.10f, 0.42f, Bruit(S + 11, X / 3300, Y / 3300))), Pl = Fbm(S + 12, Wx / 12000, Wy / 12000, 2);
	const float Pb = Fbm(S + 14, Wx / 15000, Wy / 15000, 2);
	float H = (260 * Lisse(0.06f - Q, 0.06f + Q, Pl) + 230 * Lisse(0.16f - Q, 0.16f + Q, Pb)) * Loin * Lisse(3000, 11000, R) + (26 * Bruit(S + 15, X / 2400, Y / 2400) + 9 * Bruit(S + 16, X / 640, Y / 640)) * FMath::Max(0.25f, Loin);
	H = FMath::Lerp(H, Hl, Plan); O.H = H - 56 * Lisse(0.15f, 0.85f, O.Eau);

	// Massifs de roche : on les contourne, ou on les creuse
	static const float Seuil[EBio::Nb] = { 0.27f, 0.23f, 0.36f, 0.24f, 0.20f, 0.27f, 0.17f, 0.25f, 0 };
	O.Massif = (Fbm(S + 13, Wx / 4300, Wy / 4300, 3) - Seuil[O.Bio]) * Lisse(0.02f, 0.f, O.Eau) - (1 - Libre) * 1.5f - (O.Eau > 0.01f ? 1 : 0) + 0.12f * (Loin - 1);
	O.bVide = R + 5200 * Fbm(S + 17, X / 9000, Y / 9000, 3) > Rayon;
}

uint8 FMobaGraine::CaseSol(const FPoint& P, float Pente) const
{
	if (P.Tui != 255) { return P.Tui; } if (P.bVide) { return ETui::Vide; } if (P.Massif > 0) { return ETui::Roche; } if (P.Lac > 0.62f) { return ETui::Profond; } if (P.Eau > 0.55f) { return ETui::Eau; } return Pente > 0.62f ? ETui::Paroi : ETui::Sol;
}

/** Cases et points d'un troncon avec une marge de M cases, tous les cinquante centimetres. */
void FMobaGraine::Cases(FIntPoint C, int32 M, TArray<FPoint>& Pts, TArray<uint8>& T) const
{
	const int32 K = FMobaTroncon::N + 2 * M, L = K * 2 + 1; const FIntPoint O(C.X * 32 - M, C.Y * 32 - M); T.SetNumUninitialized(K * K);
	int32 Gr = 0, Pr = 0;
	if (SousTerre(C * 32 + FIntPoint(16, 16)))
	{
		Pts.SetNum(L * L); for (int32 y = 0; y < L; ++y) { for (int32 x = 0; x < L; ++x) { FPoint& P = Pts[y * L + x]; const double X = (O.X + x * 0.5) * 100, Y = (O.Y + y * 0.5) * 100; P.H = 13 * Bruit(S + 41, X / 520, Y / 520) + 7 * Bruit(S + 42, X / 210, Y / 210); P.Bio = EBio::Grotte; } }
		for (int32 y = 0; y < K; ++y) { for (int32 x = 0; x < K; ++x) { const FIntPoint Q(O.X + x, O.Y + y); uint8 V = ETui::Roche; if (PageDe(Q, Gr, Pr) && Gr < NbGrottes) { const FIntPoint Lo = Q - DansPage(Gr, Pr, FIntPoint::ZeroValue); if (Lo.X >= 0 && Lo.Y >= 0 && Lo.X < Page && Lo.Y < Page) { V = LaPage(Gr, Pr)->T[Lo.Y * Page + Lo.X]; } } T[y * K + x] = V; } }
		for (int32 y = 0; y < L; ++y) { for (int32 x = 0; x < L; ++x) { int32 N = 0; for (int32 b = 0; b < 2; ++b) { for (int32 a = 0; a < 2; ++a) { N += T[FMath::Clamp((y - 1 + b) >> 1, 0, K - 1) * K + FMath::Clamp((x - 1 + a) >> 1, 0, K - 1)] == ETui::Eau; } } Pts[y * L + x].H -= 14.f * N; } }      // les mares se creusent
		return;
	}
	const TArray<int32>& Pres = LieuxPres(C); Pts.SetNum(L * L); for (int32 y = 0; y < L; ++y) { for (int32 x = 0; x < L; ++x) { Point((O.X + x * 0.5) * 100, (O.Y + y * 0.5) * 100, Pres, Pts[y * L + x]); } }
	for (int32 y = 0; y < K; ++y) { for (int32 x = 0; x < K; ++x)
	{
		const FPoint& A = Pts[(2 * y) * L + 2 * x]; const FPoint& B = Pts[(2 * y) * L + 2 * x + 2]; const FPoint& D = Pts[(2 * y + 2) * L + 2 * x]; const FPoint& E = Pts[(2 * y + 2) * L + 2 * x + 2];
		const float Hi = FMath::Max(FMath::Max(A.H, B.H), FMath::Max(D.H, E.H)), Lo = FMath::Min(FMath::Min(A.H, B.H), FMath::Min(D.H, E.H)); T[y * K + x] = CaseSol(Pts[(2 * y + 1) * L + 2 * x + 1], (Hi - Lo) / 100);
	} }
}

// =====================================================================================
//  Lieux
// =====================================================================================
void FMobaGraine::PoseLieux()
{
	static const TArray<int32> Rien; FRandomStream R((int32)S);
	auto Ajoute = [&](uint8 So, const FVector2D& P, float Ra) -> int32
	{
		FMobaLieu L; L.Sorte = So; L.T = FIntPoint(FMath::FloorToInt32(P.X / 100), FMath::FloorToInt32(P.Y / 100)); L.R = Ra; FPoint Q; Point(P.X, P.Y, Rien, Q); L.Bio = Q.Bio; L.Dan = Q.Dan; L.H = FMath::Max(8.f, Q.H); L.Cap = R.FRandRange(-40, 40) + 90; return Lieux.Add(L);
	};
	auto Bon = [&](const FVector2D& P, float Ra) { FPoint Q; Point(P.X, P.Y, Rien, Q); if (Q.bVide || Q.Eau > 0.02f || Q.Lac > 0) { return false; } for (const FVector2D& D : { FVector2D(1, 0), FVector2D(-1, 0), FVector2D(0, 1), FVector2D(0, -1) }) { FPoint E; Point(P.X + D.X * Ra, P.Y + D.Y * Ra, Rien, E); if (E.Eau > 0.3f || E.bVide || FMath::Abs(E.H - Q.H) > 150) { return false; } } for (const FMobaLieu& L : Lieux) { if (FVector2D::Distance(L.P(), P) < L.R + Ra + 1500) { return false; } } return true; };
	auto Cherche = [&](float R0, float R1, float Ra, FVector2D& P) { for (int32 k = 0; k < 400; ++k) { const float A = R.FRandRange(0, 2 * PI), D = R.FRandRange(R0, R1) + (k > 200 ? 6000 : 0); P = FVector2D(FMath::Cos(A), FMath::Sin(A)) * D; if (Bon(P, Ra)) { return true; } } return false; };
	FVector2D P(0, 0); Ajoute(ELieu::Depart, P, 1100); Lieux[0].Cap = 0;
	// Antres : de plus en plus loin
	struct FAntre { uint8 S; float A, B, R; }; for (const FAntre& X : { FAntre{ ELieu::Colosse, 42000, 56000, 1500 }, FAntre{ ELieu::Filandiere, 76000, 94000, 700 }, FAntre{ ELieu::Silure, 104000, 120000, 1900 }, FAntre{ ELieu::Vouivre, 134000, 150000, 1700 }, FAntre{ ELieu::Ravaudeur, 172000, 182000, 1900 } }) { if (Cherche(X.A, X.B, X.R, P)) { Ajoute(X.S, P, X.R); } else { P = FVector2D(X.A, 0); Ajoute(X.S, P, X.R); } }
	// Une premiere grotte, toujours a deux pas du depart
	if (Cherche(5200, 9500, 420, P)) { Ajoute(ELieu::Entree, P, 420); }
	// Puis un lieu possible dans chaque carre de cent metres
	constexpr float Pas = 10500; const int32 M = FMath::CeilToInt32(Rayon / Pas);
	for (int32 y = -M; y <= M; ++y) { for (int32 x = -M; x <= M; ++x)
	{
		const float H = Hasard(x, y, S + 200); if (H > 0.80f || FMath::Square(x + 0.5f) + FMath::Square(y + 0.5f) < 1.1f) { continue; } const uint8 So = H < 0.30f ? ELieu::Entree : (H < 0.48f ? ELieu::Ruine : (H < 0.68f ? ELieu::Camp : ELieu::Sanctuaire)); const float Ra = So == ELieu::Entree ? 420 : (So == ELieu::Camp ? 800 : (So == ELieu::Ruine ? 850 : 450));
		for (int32 k = 0; k < 7; ++k) { P = FVector2D((x + 0.12f + 0.76f * Hasard(x + k * 31, y, S + 201)) * Pas, (y + 0.12f + 0.76f * Hasard(x, y + k * 37, S + 202)) * Pas); if (Bon(P, Ra)) { Ajoute(So, P, Ra); break; } }
	} }
	// Chaque entree a sa grotte, un etage par palier de danger
	const int32 Nb = Lieux.Num(); for (int32 i = 0; i < Nb; ++i)
	{
		if (Lieux[i].Sorte != ELieu::Entree && Lieux[i].Sorte != ELieu::Filandiere) { continue; } if (NbGrottes >= 1024) { Lieux[i].Sorte = ELieu::Ruine; continue; }
		const int32 G = NbGrottes++; EntreeDe.Add(i); Lieux[i].Grotte = G; Lieux[i].Cap = 90;
	}
	for (int32 G = 0; G < NbGrottes; ++G)
	{
		const FMobaLieu E = Lieux[EntreeDe[G]]; const bool bArene = E.Sorte == ELieu::Filandiere; const int32 Et = bArene ? 1 : FMath::Clamp(1 + FMath::FloorToInt32(E.Dan * 4.2f + Hasard(G, 3, S + 203) * 0.9f), 1, 4); int32 Avant = EntreeDe[G];
		for (int32 Pr = 1; Pr <= Et; ++Pr)
		{
			const TSharedPtr<const FPage> Pa = LaPage(G, Pr); auto Pose = [&](uint8 So, const FIntPoint& L, float Ra) { FMobaLieu X; X.Sorte = So; X.Bio = EBio::Grotte; X.T = DansPage(G, Pr, L); X.R = Ra; X.H = 0; X.Dan = FMath::Min(1.2f, E.Dan + 0.10f * Pr); X.Grotte = G; X.Prof = Pr; X.Cap = 90; return Lieux.Add(X); };
			const int32 So = Pose(ELieu::Sortie, Pa->Entree, 260); Lieux[Avant].But = Lieux[So].T + FIntPoint(0, 3); Lieux[So].But = Lieux[Avant].T + (Pr == 1 ? FIntPoint(0, 4) : FIntPoint(0, 3)); if (bArene) { Pose(ELieu::Filandiere, FIntPoint(Page / 2, Page / 2 - 6), 1300); }
			if (Pr < Et) { Avant = Pose(ELieu::Descente, Pa->Descente, 220); } for (const FIntPoint& Q : Pa->Coffres) { Pose(ELieu::Coffre, Q, 60); }
		}
	}
	for (int32 i = 0; i < Lieux.Num(); ++i) { const FMobaLieu& L = Lieux[i]; const int32 K = FMath::CeilToInt32((L.R + 900) / 100) + 5; const FIntPoint A(FMath::FloorToInt32((L.T.X - K) / 32.f), FMath::FloorToInt32((L.T.Y - K) / 32.f)), B(FMath::FloorToInt32((L.T.X + K) / 32.f), FMath::FloorToInt32((L.T.Y + K) / 32.f)); for (int32 y = A.Y; y <= B.Y; ++y) { for (int32 x = A.X; x <= B.X; ++x) { LieuxDe.FindOrAdd(FIntPoint(x, y)).Add(i); } } }
}

// =====================================================================================
//  Grottes : une salle par etage, creusee par un automate, toujours d'un seul tenant
// =====================================================================================
TSharedPtr<const FMobaGraine::FPage> FMobaGraine::LaPage(int32 G, int32 Pr) const
{
	const int32 Cle = G * 8 + Pr; { FScopeLock V(&Verrou); if (const TSharedPtr<const FPage>* X = Pages.Find(Cle)) { return *X; } }
	TSharedPtr<FPage> P = MakeShared<FPage>(); constexpr int32 L = Page; FRandomStream R((int32)Mele(G, Pr, S + 300)); P->T.Init(ETui::Roche, L * L); P->NoeudT.Init(-1, L * L); TArray<uint8> A, B; A.Init(1, L * L); auto I = [](int32 x, int32 y) { return y * L + x; };
	const bool bArene = Lieux.IsValidIndex(EntreeDe.IsValidIndex(G) ? EntreeDe[G] : -1) && Lieux[EntreeDe[G]].Sorte == ELieu::Filandiere; P->bArene = bArene; const float Dan = EntreeDe.IsValidIndex(G) ? Lieux[EntreeDe[G]].Dan : 0;
	if (bArene) { for (int32 y = 3; y < L - 3; ++y) { for (int32 x = 3; x < L - 3; ++x) { const float D = FMath::Sqrt(FMath::Square(x - L / 2.f) + FMath::Square((y - L / 2.f + 6) * 1.15f)) + 2.2f * Bruit(S + 301, x / 7.f, y / 7.f); if (D < 19 || (FMath::Abs(x - L / 2 + 2 * Bruit(S + 302, 0, y / 9.f)) < 3 && y > L / 2 && y < L - 8)) { A[I(x, y)] = 0; } } } }
	else
	{
		for (int32 y = 2; y < L - 2; ++y) { for (int32 x = 2; x < L - 2; ++x) { const float Bo = FMath::Min(FMath::Min(x, y), FMath::Min(L - 1 - x, L - 1 - y)); A[I(x, y)] = R.FRand() < 0.455f + 0.25f * FMath::Clamp(1 - Bo / 9, 0.f, 1.f) - 0.07f * Bruit(S + 303 + G * 9 + Pr, x / 13.f, y / 13.f); } }
		for (int32 k = 0; k < 6; ++k) { B = A; for (int32 y = 1; y < L - 1; ++y) { for (int32 x = 1; x < L - 1; ++x) { int32 N = 0; for (int32 b = -1; b <= 1; ++b) { for (int32 a = -1; a <= 1; ++a) { N += B[I(x + a, y + b)]; } } A[I(x, y)] = N >= 5; } } }
	}
	// Reunir les salles : la plus grande garde les autres au bout d'un boyau
	TArray<int32> Ou; Ou.Init(-1, L * L); TArray<TArray<int32>> Salles; for (int32 i = 0; i < L * L; ++i) { if (A[i] || Ou[i] >= 0) { continue; } TArray<int32> F = { i }; Ou[i] = Salles.Num(); for (int32 k = 0; k < F.Num(); ++k) { const int32 c = F[k]; for (int32 d : { 1, -1, L, -L }) { const int32 n = c + d; if (n >= 0 && n < L * L && !A[n] && Ou[n] < 0) { Ou[n] = Salles.Num(); F.Add(n); } } } Salles.Add(MoveTemp(F)); }
	if (!Salles.Num()) { TArray<int32> F; for (int32 y = -6; y <= 6; ++y) { for (int32 x = -6; x <= 6; ++x) { F.Add(I(L / 2 + x, L / 2 + y)); A[F.Last()] = 0; } } Salles.Add(F); }
	Salles.Sort([](const TArray<int32>& X, const TArray<int32>& Y) { return X.Num() > Y.Num(); });
	for (int32 k = 1; k < Salles.Num(); ++k)
	{
		if (Salles[k].Num() < 26) { for (int32 c : Salles[k]) { A[c] = 1; } continue; } const int32 De = Salles[k][R.RandHelper(Salles[k].Num())]; int32 Mieux = Salles[0][0]; float Bd = 1e9f; for (int32 t = 0; t < 260; ++t) { const int32 V = Salles[0][R.RandHelper(Salles[0].Num())]; const float D = FMath::Square(V % L - De % L) + FMath::Square(V / L - De / L); if (D < Bd) { Bd = D; Mieux = V; } }
		float X = De % L, Y = De / L; for (int32 t = 0; t < 400 && FVector2D::Distance(FVector2D(X, Y), FVector2D(Mieux % L, Mieux / L)) > 1.2f; ++t) { const FVector2D D = (FVector2D(Mieux % L - X, Mieux / L - Y)).GetSafeNormal().GetRotated(R.FRandRange(-48, 48)); X += D.X; Y += D.Y; for (int32 b = 0; b <= 1; ++b) { for (int32 a = 0; a <= 1; ++a) { A[I(FMath::Clamp((int32)X + a, 2, L - 3), FMath::Clamp((int32)Y + b, 2, L - 3))] = 0; } } }
	}
	// Distances depuis l'entree : la descente est au plus loin
	auto Large = [&](int32 c, int32 Q) { const int32 x = c % L, y = c / L; if (x < Q + 1 || y < Q + 1 || x > L - Q - 2 || y > L - Q - 2) { return false; } for (int32 b = -Q; b <= Q; ++b) { for (int32 a = -Q; a <= Q; ++a) { if (A[I(x + a, y + b)]) { return false; } } } return true; };
	TArray<int32> Sols; for (int32 i = 0; i < L * L; ++i) { if (!A[i]) { Sols.Add(i); } } int32 En = Sols[R.RandHelper(Sols.Num())]; for (int32 Q = 3; Q >= 1; --Q) { bool bOk = false; for (int32 t = 0; t < 500 && !bOk; ++t) { const int32 c = Sols[R.RandHelper(Sols.Num())]; if (Large(c, Q) && (!bArene || c / L > L - 24)) { En = c; bOk = true; } } if (bOk) { break; } }
	TArray<int32> Dist; Dist.Init(-1, L * L); TArray<int32> File = { En }; Dist[En] = 0; for (int32 k = 0; k < File.Num(); ++k) { const int32 c = File[k]; for (int32 d : { 1, -1, L, -L }) { const int32 n = c + d; if (n >= 0 && n < L * L && !A[n] && Dist[n] < 0) { Dist[n] = Dist[c] + 1; File.Add(n); } } }
	int32 Fd = En, Df = -1; for (int32 c : File) { if (Dist[c] > Df && Large(c, 1)) { Df = Dist[c]; Fd = c; } } P->Entree = FIntPoint(En % L, En / L); P->Descente = FIntPoint(Fd % L, Fd / L);
	for (int32 i = 0; i < L * L; ++i) { P->T[i] = A[i] ? ETui::Roche : ETui::Sol; }
	// Mares souterraines
	if (!bArene) { for (int32 c : File) { const float M = Fbm(S + 310 + G * 13 + Pr, (c % L) / 11.f, (c / L) / 11.f, 2); if (M > 0.40f && Dist[c] > 7 && FMath::Abs(Dist[c] - Df) > 5 && FMath::Abs(c - Fd) > 4) { P->T[c] = ETui::Eau; } } }
	// Filons contre les parois, cristaux et champignons sur le sol
	auto Prend = [&](int32 c, int32 Ge) { FMobaNoeud N; N.I = (uint16)c; N.G = (uint8)Ge; N.V = (uint8)R.RandHelper(256); P->NoeudT[c] = P->Noeuds.Add(N); };
	const float Pd = FMath::Min(1.1f, Dan + 0.13f * (Pr - 1)); for (int32 c : File)
	{
		if (P->T[c] != ETui::Sol || Dist[c] < 5 || (bArene && R.FRand() < 0.6f)) { continue; } const FIntPoint Q(c % L, c / L); if (FMath::Max(FMath::Abs(Q.X - P->Descente.X), FMath::Abs(Q.Y - P->Descente.Y)) < 3) { continue; }
		int32 Mu = 0, No = 0; for (int32 b = -1; b <= 1; ++b) { for (int32 a = -1; a <= 1; ++a) { Mu += A[c + b * L + a]; No += P->NoeudT[c + b * L + a] >= 0; } } if (No) { continue; } const float H = R.FRand();
		if (Mu >= 3 && Mu <= 5 && H < 0.17f)
		{
			const float K = R.FRand(); int32 Ge = EGise::g_charbon_; if (K < 0.30f) { Ge = EGise::g_charbon_; } else if (K < 0.62f - Pd * 0.4f) { Ge = EGise::g_cuivre_; } else if (K < 0.88f - Pd * 0.15f || Pr + Pd * 4 < 2.2f) { Ge = Pr + Pd * 5 > 1.7f ? EGise::g_fer_ : EGise::g_cuivre_; } else if (K < 0.95f) { Ge = Pd > 0.38f ? EGise::g_lune_ : EGise::g_fer_; } else { Ge = Pd > 0.68f ? EGise::g_etoile_ : (Pd > 0.3f ? EGise::g_gemme_ : EGise::g_charbon_); } if (Pd > 0.68f && K > 0.78f && K < 0.88f) { Ge = EGise::g_etoile_; } if (Pd > 0.42f && K > 0.60f && K < 0.72f) { Ge = EGise::g_lune_; } Prend(c, Ge);
		}
		else if (Mu <= 3 && H > 0.988f - 0.006f * Pd) { Prend(c, H > 0.996f ? EGise::cristal_ : EGise::champignons_); } else if (Mu <= 4 && H > 0.955f && H < 0.968f) { Prend(c, EGise::cailloux_); }
	}
	if (!bArene) { for (int32 t = 0, n = 0; t < 300 && n < 1 + Pr / 2 + (Pd > 0.5f ? 1 : 0); ++t) { const int32 c = File[R.RandHelper(File.Num())]; if (Dist[c] > Df / 3 && P->T[c] == ETui::Sol && P->NoeudT[c] < 0 && Large(c, 1) && FMath::Abs(c - Fd) > 3) { P->Coffres.Add(FIntPoint(c % L, c / L)); ++n; } } }
	FScopeLock V(&Verrou); if (const TSharedPtr<const FPage>* X = Pages.Find(Cle)) { return *X; } if (EntreeDe.IsValidIndex(G)) { if (Pages.Num() > 60) { Pages.Reset(); } Pages.Add(Cle, P); } return P;
}

// =====================================================================================
//  Troncon : cases, hauteurs, et ce qui pousse dessus
// =====================================================================================
void FMobaGraine::Genere(FIntPoint C, FMobaTroncon& O) const
{
	constexpr int32 N = FMobaTroncon::N, NH = FMobaTroncon::NH, M = 1, K = N + 2 * M, L = K * 2 + 1; TArray<FPoint> P; TArray<uint8> T; Cases(C, M, P, T); O.C = C; O.Noeuds.Reset(); O.Touffes.Reset(); for (int16& X : O.Ni) { X = -1; }
	for (int32 y = 0; y < NH; ++y) { for (int32 x = 0; x < NH; ++x) { O.H[y * NH + x] = P[(y + 2 * M) * L + x + 2 * M].H; } }
	for (int32 y = 0; y < N; ++y) { for (int32 x = 0; x < N; ++x) { O.T[y * N + x] = T[(y + M) * K + x + M]; O.B[y * N + x] = P[(2 * (y + M) + 1) * L + 2 * (x + M) + 1].Bio; } }
	auto Met = [&](int32 i, int32 Ge, uint8 V) { FMobaNoeud X; X.I = (uint16)i; X.G = (uint8)Ge; X.V = V; O.Ni[i] = (int16)O.Noeuds.Add(X); }; const FIntPoint Or(C.X * N, C.Y * N);
	if (SousTerre(Or + FIntPoint(16, 16)))
	{
		int32 G = 0, Pr = 0; if (PageDe(Or + FIntPoint(16, 16), G, Pr) && G < NbGrottes) { const TSharedPtr<const FPage> Pa = LaPage(G, Pr); const FIntPoint D = Or - DansPage(G, Pr, FIntPoint::ZeroValue); for (int32 y = 0; y < N; ++y) { for (int32 x = 0; x < N; ++x) { const FIntPoint Q = D + FIntPoint(x, y); if (Q.X < 0 || Q.Y < 0 || Q.X >= Page || Q.Y >= Page) { continue; } const int32 k = Pa->NoeudT[Q.Y * Page + Q.X]; if (k >= 0) { Met(y * N + x, Pa->Noeuds[k].G, Pa->Noeuds[k].V); } } } O.Dan = Lieux[EntreeDe[G]].Dan + 0.1f * Pr; }
		return;
	}
	if (Genre)      // epreuves : les herbes sont posees a la main ; dans les champs de la Nuee, quelques arbres et rochers epars
	{
		for (const FZone& Z : Zones) { for (const FMobaTouffe& X : Z.Herbes) { if (FMath::FloorToInt32(X.P.X / 3200) == C.X && FMath::FloorToInt32(X.P.Y / 3200) == C.Y && O.Touffes.Num() < FMobaMonde::MaxTouffes) { O.Touffes.Add(X); } } }
		if (Genre >= 10) { for (int32 y = 1; y < N; y += 4) { for (int32 x = 1; x < N; x += 4) { const int32 a = x + (Mele(Or.X + x, Or.Y + y, S + 520) & 1), i = y * N + a; const float R = Hasard(Or.X + x, Or.Y + y, S + 521); const FVector2D Q((Or.X + a) * 100, (Or.Y + y) * 100); if (O.T[i] != ETui::Sol || Q.SizeSquared() < 1200 * 1200) { continue; } bool bOk = true; for (const FVector2D& Pi : Zones[0].Piliers) { bOk &= FVector2D::DistSquared(Pi, Q) > 700 * 700; } if (!bOk) { continue; } const uint8 Bi = O.B[i]; const float Pa = Bi == EBio::Sables ? 0.030f : (Bi == EBio::Cendres ? 0.f : 0.085f); if (R < Pa) { Met(i, EGise::arbre_, (uint8)(R * 9000)); } else if (R < Pa + 0.045f) { Met(i, Bi == EBio::Sables ? EGise::rocher_ : EGise::souche_, (uint8)(R * 9000)); } else if (R < Pa + 0.075f) { Met(i, EGise::rocher_, (uint8)(R * 9000)); } } } }
		return;
	}
	const FPoint& Mi = P[(L / 2) * L + L / 2]; O.Dan = Mi.Dan; const TArray<int32>& Pres = LieuxPres(C);
	auto Degage = [&](const FVector2D& Q, float Plus) { if (Q.SizeSquared() < 700 * 700) { return false; } for (int32 i : Pres) { const FMobaLieu& X = Lieux[i]; if (!X.Prof && X.Sorte != ELieu::Depart && FVector2D::DistSquared(X.P(), Q) < FMath::Square(X.R * (X.Sorte >= ELieu::Colosse ? 0.95f : 0.72f) + Plus)) { return false; } } return true; };
	//                                    arbre   vieux   souche  rocher  cailloux branche herbes buisson champi carottes argile dune    cristal
	static const float Pb[EBio::Nb][13] = { { 0.050f, 0.000f, 0.006f, 0.012f, 0.022f, 0.016f, 0.055f, 0.018f, 0.002f, 0.010f, 0.f, 0.f, 0.f },
		{ 0.215f, 0.006f, 0.018f, 0.010f, 0.014f, 0.038f, 0.040f, 0.016f, 0.026f, 0.f, 0.f, 0.f, 0.f }, { 0.080f, 0.f, 0.045f, 0.008f, 0.012f, 0.026f, 0.080f, 0.006f, 0.040f, 0.f, 0.030f, 0.f, 0.f },
		{ 0.034f, 0.f, 0.012f, 0.032f, 0.032f, 0.012f, 0.060f, 0.026f, 0.f, 0.014f, 0.f, 0.f, 0.f }, { 0.100f, 0.004f, 0.014f, 0.026f, 0.026f, 0.022f, 0.f, 0.010f, 0.f, 0.f, 0.f, 0.f, 0.f },
		{ 0.012f, 0.f, 0.012f, 0.032f, 0.022f, 0.006f, 0.f, 0.f, 0.f, 0.f, 0.f, 0.045f, 0.f }, { 0.f, 0.f, 0.055f, 0.040f, 0.034f, 0.014f, 0.f, 0.f, 0.f, 0.f, 0.f, 0.f, 0.006f }, { 0.f, 0.f, 0.032f, 0.030f, 0.020f, 0.f, 0.f, 0.f, 0.f, 0.f, 0.f, 0.f, 0.020f }, {} };
	static const int32 Ge[13] = { EGise::arbre_, EGise::arbre_vieux_, EGise::souche_, EGise::rocher_, EGise::cailloux_, EGise::branche_, EGise::herbes_, EGise::buisson_, EGise::champignons_, EGise::carottes_, EGise::argile_, EGise::dune_, EGise::cristal_ };
	// Touffes ou l'on se cache : posees d'abord, le reste les evite
	if (Mi.Bio != EBio::Cendres && Mi.Bio != EBio::Effiloche && Mi.Bio != EBio::Sables) { for (int32 k = 0; k < 2; ++k)
	{
		if (Hasard(C.X * 7 + k, C.Y, S + 401) > 0.62f) { continue; } FMobaTouffe X; X.P = FVector2D((Or.X + 5 + 22 * Hasard(C.X, C.Y * 5 + k, S + 402)) * 100, (Or.Y + 5 + 22 * Hasard(C.X + k * 3, C.Y, S + 403)) * 100); X.Ex = 210 + 130 * Hasard(C.X, C.Y + k * 9, S + 404); X.Ey = 120 + 70 * Hasard(C.X + k * 9, C.Y, S + 405); X.Cap = 180 * Hasard(C.X, C.Y + k * 7, S + 406); X.No = (int32)(Mele(C.X, C.Y * 2 + k, S + 407) % 36);
		bool bOk = Degage(X.P, 500) && (k == 0 || !O.Touffes.Num() || FVector2D::Distance(O.Touffes[0].P, X.P) > 800); for (int32 a = 0; a < 8 && bOk; ++a) { const FVector2D Q = X.P + FVector2D(FMath::Cos(a * PI / 4) * X.Ex, FMath::Sin(a * PI / 4) * X.Ey).GetRotated(X.Cap); const int32 x = FMath::FloorToInt32(Q.X / 100) - Or.X, y = FMath::FloorToInt32(Q.Y / 100) - Or.Y; bOk = x >= 0 && y >= 0 && x < N && y < N && O.T[y * N + x] == ETui::Sol; } if (bOk) { O.Touffes.Add(X); }
	} }
	auto DansTouffe = [&](const FVector2D& Q) { for (const FMobaTouffe& X : O.Touffes) { const FVector2D D = (Q - X.P).GetRotated(-X.Cap); if (FMath::Square(D.X / (X.Ex + 60)) + FMath::Square(D.Y / (X.Ey + 60)) < 1) { return true; } } return false; };
	for (int32 cy = 0; cy < N / 2; ++cy) { for (int32 cx = 0; cx < N / 2; ++cx)
	{
		const int32 Gx = Or.X / 2 + cx, Gy = Or.Y / 2 + cy; const uint32 H = Mele(Gx, Gy, S + 410); const int32 x = cx * 2 + (H & 1), y = cy * 2 + ((H >> 1) & 1), i = y * N + x; if (O.T[i] != ETui::Sol) { continue; }
		const FVector2D Q((Or.X + x + 0.5) * 100, (Or.Y + y + 0.5) * 100); const FPoint& X = P[(2 * (y + M) + 1) * L + 2 * (x + M) + 1]; int32 Mu = 0, Pa = 0; for (int32 b = -1; b <= 1; ++b) { for (int32 a = -1; a <= 1; ++a) { const uint8 V = T[(y + M + b) * K + x + M + a]; Mu += V == ETui::Roche; Pa += V == ETui::Paroi; } }
		if (!Degage(Q, 60) || DansTouffe(Q)) { continue; } float R = Hasard(Gx, Gy, S + 411); const uint8 V = (uint8)(H >> 9);
		if (Mu && !Pa)          // filons au pied des massifs
		{
			if (R < 0.085f + 0.05f * X.Dan) { const float Kr = Hasard(Gx, Gy, S + 412), D = X.Dan; int32 Mi2 = Kr < 0.34f ? EGise::g_charbon_ : EGise::g_cuivre_; if (D > 0.17f && Kr > 0.62f) { Mi2 = EGise::g_fer_; } if (D > 0.42f && Kr > 0.80f) { Mi2 = EGise::g_lune_; } if (D > 0.70f && Kr > 0.88f) { Mi2 = EGise::g_etoile_; } if (D > 0.28f && Kr > 0.965f) { Mi2 = EGise::g_gemme_; } Met(i, Mi2, V); }
			else if (R > 0.90f) { Met(i, EGise::cailloux_, V); } continue;
		}
		if (X.Eau > 0.03f && X.Eau < 0.5f && R < 0.10f && X.Bio != EBio::Givre) { Met(i, X.Bio == EBio::Sables ? EGise::dune_ : EGise::argile_, V); continue; }
		const float Dense = FMath::Lerp(0.45f, 1.45f, Lisse(-0.35f, 0.35f, Bruit(S + 420, Q.X / 1300, Q.Y / 1300))); for (int32 k = 0; k < 13; ++k) { const float Pk = Pb[X.Bio][k] * (k == 0 ? Dense : (k == 6 ? 2 - Dense : 1)); if (R < Pk) { if (!(k == 1 && X.Dan < 0.16f) && !(Pa && k < 2)) { Met(i, Ge[k], V); } break; } R -= Pk; }
	} }
}

// =====================================================================================
//  Dalle : le relief et le sol peint que l'on voit
// =====================================================================================
namespace
{
	enum EDec : int32 { RockA, RockB, RockC, Talus0, Talus1, RocheG0, RocheG1, Congere0, Congere1, Congere2, Falaise0, Falaise1, Falaise2, RocNoir0, RocNoir1, RocNoir2, TreeT0, TreeT1, TreeT2, TreeT3, TreeN0, TreeN1, TreeN2, TreeN3, TreeR0, TreeR1, TreeDead, Sapin0, Sapin1, Sapin2, Cristal0, Cristal1, Cristal2,
		Fern, Tuft0, Tuft1, Tuft2, Mushroom, Grass0, Grass1, Grass2, FlowerA, FlowerB, Broad, Roseau0, Roseau1, Glacon0, Galet0, Galet1, Gravats0, Gravats1, Gravats2, Shard, Stalag0, Stalag1, ChampiLum0, ChampiLum1, Ossements, Balafre, FilsPendus, RocS0, RocS1, RocS2, RocC0, RocC1, RocC2, NbDec };
	struct FPousse { TArray<int32> Bord, Coeur, Pied, Sol; float DSol, LBord0, LBord1; };
	const FPousse& Pousse(int32 B)
	{
		static const FPousse P[EBio::Nb] = {
			{ { RockA, RockB, RockC, Talus0, Talus1 }, { TreeT0, TreeT1, TreeT2, TreeT3 }, { Fern, Tuft0, Tuft1 }, { Grass0, Grass1, Grass2, Tuft0, Tuft1, FlowerA, FlowerB, Grass0, Grass1 }, 0.30f, 190, 330 },
			{ { RockA, RockB, RockC, Talus0, Talus1 }, { TreeT0, TreeT1, TreeT2, TreeT3, TreeN0, TreeN1 }, { Fern, Tuft0, Tuft1, Fern }, { Fern, Tuft1, Broad, Grass1, Fern, Tuft0, Tuft2 }, 0.17f, 190, 330 },
			{ { RockA, RockC, Talus0, Talus1 }, { TreeN0, TreeN1, TreeN2, TreeDead }, { Fern, Tuft0, Tuft2 }, { Tuft0, Tuft1, Fern, Broad, Grass2 }, 0.20f, 180, 300 },
			{ { RockA, RockB, RockC, Talus1 }, { TreeR0, TreeR1, TreeDead }, { Tuft0, Tuft2 }, { Tuft0, Tuft1, Tuft2, Grass2, FlowerA }, 0.26f, 190, 330 },
			{ { RocheG0, RocheG1, Congere0, Congere1 }, { Sapin0, Sapin1, Sapin2 }, { Glacon0, Galet0, Congere2 }, { Galet0, Congere2, Galet1 }, 0.025f, 190, 340 },
			{ { RocS0, RocS1, RocS2, RocS0 }, { RocS1, RocS2, RocS0 }, { Gravats0, Gravats1, Galet1 }, { Gravats0, Galet1, Gravats1 }, 0.020f, 200, 360 },
			{ { RocC0, RocC1, RocC2, RocC0 }, { TreeDead, RocC1, RocC2, TreeDead }, { Gravats0, Gravats1, Gravats2 }, { Gravats0, Gravats1, Gravats2 }, 0.035f, 200, 350 },
			{ { RockA, RockB, Falaise2 }, { TreeDead, Cristal0, Cristal1, Cristal2 }, { Gravats1, Shard }, { Shard, Gravats0, Shard }, 0.030f, 190, 340 },
			{ { RocNoir0, RocNoir1, RocNoir2 }, {}, { Gravats0, Stalag0, Stalag1, Gravats2, ChampiLum0, ChampiLum1, Ossements }, { Gravats0, Gravats1 }, 0.030f, 170, 260 } };
		return P[FMath::Clamp(B, 0, EBio::Nb - 1)];
	}
	uint8 Oct(float V) { return (uint8)FMath::Clamp(FMath::RoundToInt(V * 255), 0, 255); }
}
/** Une place vide (Shard) : ces eclats a facettes ne se sont jamais vus dans le jeu fabrique. Elle reste, pour que rien d'autre ne change de place dans les mondes deja commences. */
const TArray<FMobaGraine::FDecor>& FMobaGraine::Decors()
{
	static const TArray<FDecor> L = { { TEXT("SM_RockA"), true }, { TEXT("SM_RockB"), true }, { TEXT("SM_RockC"), true }, { TEXT("SM_Talus0"), false }, { TEXT("SM_Talus1"), false }, { TEXT("SM_K_RocheG0"), true }, { TEXT("SM_K_RocheG1"), true }, { TEXT("SM_K_Congere0"), true }, { TEXT("SM_K_Congere1"), true }, { TEXT("SM_K_Congere2"), false },
		{ TEXT("SM_K_Falaise0"), true }, { TEXT("SM_K_Falaise1"), true }, { TEXT("SM_K_Falaise2"), true }, { TEXT("SM_S_RocNoir0"), true }, { TEXT("SM_S_RocNoir1"), true }, { TEXT("SM_S_RocNoir2"), true }, { TEXT("SM_TreeT0"), true }, { TEXT("SM_TreeT1"), true }, { TEXT("SM_TreeT2"), true }, { TEXT("SM_TreeT3"), true }, { TEXT("SM_TreeN0"), true }, { TEXT("SM_TreeN1"), true }, { TEXT("SM_TreeN2"), true }, { TEXT("SM_TreeN3"), true }, { TEXT("SM_TreeR0"), true }, { TEXT("SM_TreeR1"), true }, { TEXT("SM_TreeDead"), true },
		{ TEXT("SM_K_Sapin0"), true }, { TEXT("SM_K_Sapin1"), true }, { TEXT("SM_K_Sapin2"), true }, { TEXT("SM_K_Cristal0"), true }, { TEXT("SM_K_Cristal1"), true }, { TEXT("SM_K_Cristal2"), true }, { TEXT("SM_Fern"), false }, { TEXT("SM_Tuft0"), false }, { TEXT("SM_Tuft1"), false }, { TEXT("SM_Tuft2"), false }, { TEXT("SM_Mushroom"), false }, { TEXT("SM_Grass0"), false }, { TEXT("SM_Grass1"), false }, { TEXT("SM_Grass2"), false }, { TEXT("SM_FlowerA"), false }, { TEXT("SM_FlowerB"), false }, { TEXT("SM_Broad"), false },
		{ TEXT("SM_K_Roseau0"), false }, { TEXT("SM_K_Roseau1"), false }, { TEXT("SM_K_Glacon0"), true }, { TEXT("SM_K_Galet0"), false }, { TEXT("SM_K_Galet1"), false }, { TEXT("SM_Gravats0"), false }, { TEXT("SM_Gravats1"), false }, { TEXT("SM_Gravats2"), false }, { TEXT(""), false }, { TEXT("SM_S_Stalagmite0"), true }, { TEXT("SM_S_Stalagmite1"), true }, { TEXT("SM_S_ChampiLum0"), false }, { TEXT("SM_S_ChampiLum1"), false }, { TEXT("SM_S_Ossements"), false }, { TEXT("SM_S_Balafre"), true }, { TEXT("SM_S_FilsPendus"), true }, { TEXT("SM_E_RocS0"), true }, { TEXT("SM_E_RocS1"), true }, { TEXT("SM_E_RocS2"), true }, { TEXT("SM_E_RocC0"), true }, { TEXT("SM_E_RocC1"), true }, { TEXT("SM_E_RocC2"), true } };
	return L;
}

/** Changes : nature nouvelle d'une case (bits 0 a 2) ; 64 : un batiment ou un champ s'y trouve, rien n'y pousse. */
void FMobaGraine::Dalle(FIntPoint C, const TMap<FIntPoint, uint8>& Changes, FMobaDalle& O) const
{
	constexpr int32 N = FMobaTroncon::N, M = 5, K = N + 2 * M, L = K * 2 + 1, E = K * 4; const FIntPoint Or(C.X * N, C.Y * N); TArray<FPoint> P; TArray<uint8> T; Cases(C, M, P, T); O.C = C; O.bGrotte = SousTerre(Or + FIntPoint(16, 16)); const bool bG = O.bGrotte;
	TArray<uint8> Bati; Bati.SetNumZeroed(K * K); if (Changes.Num()) { for (int32 y = 0; y < K; ++y) { for (int32 x = 0; x < K; ++x) { if (const uint8* V = Changes.Find(FIntPoint(Or.X - M + x, Or.Y - M + y))) { if ((*V & 7) != 7) { T[y * K + x] = *V & 7; } Bati[y * K + x] = (*V & 64) != 0; } } } }
	auto Ty = [&](int32 a, int32 b) { return T[(b >> 2) * K + (a >> 2)]; };
	// Distances sur une grille de 25 cm : a la roche, au sol libre, au bord du vide
	auto Dist = [&](TArray<float>& D, TFunctionRef<bool(uint8)> F)
	{
		D.SetNumUninitialized(E * E); for (int32 b = 0; b < E; ++b) { for (int32 a = 0; a < E; ++a) { D[b * E + a] = F(Ty(a, b)) ? 0 : 1e5f; } } constexpr float A = 25, B = 35.4f;
		for (int32 y = 0; y < E; ++y) { for (int32 x = 0; x < E; ++x) { float& V = D[y * E + x]; if (x) { V = FMath::Min(V, D[y * E + x - 1] + A); } if (y) { V = FMath::Min(V, D[(y - 1) * E + x] + A); if (x) { V = FMath::Min(V, D[(y - 1) * E + x - 1] + B); } if (x < E - 1) { V = FMath::Min(V, D[(y - 1) * E + x + 1] + B); } } } }
		for (int32 y = E - 1; y >= 0; --y) { for (int32 x = E - 1; x >= 0; --x) { float& V = D[y * E + x]; if (x < E - 1) { V = FMath::Min(V, D[y * E + x + 1] + A); } if (y < E - 1) { V = FMath::Min(V, D[(y + 1) * E + x] + A); if (x) { V = FMath::Min(V, D[(y + 1) * E + x - 1] + B); } if (x < E - 1) { V = FMath::Min(V, D[(y + 1) * E + x + 1] + B); } } } }
	};
	TArray<float> DRo, DSo, DVi; Dist(DRo, [](uint8 V) { return V == ETui::Roche; }); Dist(DSo, [](uint8 V) { return V != ETui::Roche; }); Dist(DVi, [](uint8 V) { return V != ETui::Vide; });
	// Hauteurs montrees, tous les 50 cm, avec un rang de plus tout autour pour les pentes
	auto Haut = [&](int32 a, int32 b)           // a, b : sommets de 50 cm depuis le coin de la dalle
	{
		const int32 u = a + 2 * M, v = b + 2 * M; const FPoint& Q = P[v * L + u]; const double X = (Or.X + a * 0.5) * 100, Y = (Or.Y + b * 0.5) * 100; float H = Q.H - 70 * Lisse(0.55f, 0.95f, Q.Lac);
		auto Moy = [&](const TArray<float>& D) { return (D[(2 * v - 1) * E + 2 * u - 1] + D[(2 * v - 1) * E + 2 * u] + D[2 * v * E + 2 * u - 1] + D[2 * v * E + 2 * u]) * 0.25f; };
		const float Dv = Moy(DVi); if (Dv > 1) { H -= 1100 * Lisse(0, 300, Dv) + 60 * FMath::Max(0.f, Bruit(S + 60, X / 200, Y / 200)); }
		const float D = Moy(DSo); if (D > 1) { const float B1 = Bruit(S + 61, X / 430, Y / 430), B2 = Bruit(S + 62, X / 150, Y / 150); H += bG ? (215 + 60 * B1 + 45 * B2) * Lisse(-8, 105, D) : (165 + 80 * B1 + 55 * B2) * Lisse(-10, 130 + 45 * Bruit(S + 63, X / 300, Y / 300), D) + 70 * Lisse(200, 480, D); } return H;
	};
	constexpr int32 W = 65; TArray<float> Hh; Hh.SetNumUninitialized((W + 2) * (W + 2)); for (int32 b = -1; b <= W; ++b) { for (int32 a = -1; a <= W; ++a) { Hh[(b + 1) * (W + 2) + a + 1] = Haut(a, b); } } auto Hp = [&](int32 a, int32 b) { return Hh[(b + 1) * (W + 2) + a + 1]; };
	O.V.Reserve(W * W); O.Nr.Reserve(W * W); O.Uv.Reserve(W * W); O.Tr.Reserve(64 * 64 * 6);
	for (int32 b = 0; b < W; ++b) { for (int32 a = 0; a < W; ++a) { O.V.Add(FVector(a * 50, b * 50, Hp(a, b))); O.Nr.Add(FVector(Hp(a - 1, b) - Hp(a + 1, b), Hp(a, b - 1) - Hp(a, b + 1), 100).GetSafeNormal()); O.Uv.Add(FVector2D(a / 64.0, b / 64.0)); } }
	for (int32 b = 0; b < 64; ++b) { for (int32 a = 0; a < 64; ++a) { const int32 i = b * W + a, j = i + 1, k = i + W, l = k + 1; if (FMath::Abs(O.V[i].Z - O.V[l].Z) < FMath::Abs(O.V[j].Z - O.V[k].Z)) { O.Tr.Append({ i, k, l, i, l, j }); } else { O.Tr.Append({ i, k, j, j, k, l }); } } }

	// Sol peint : quatre images de 25 cm par point (Sol, Zone, Biomes, Biomes 2)
	constexpr int32 Tx = FMobaDalle::Tx; for (TArray<FColor>& X : O.Tex) { X.SetNumUninitialized(Tx * Tx); } const TArray<int32>& Pres = bG ? LieuxPres(FIntPoint(INT32_MAX, 0)) : LieuxPres(C);
	for (int32 b = 0; b < Tx; ++b) { for (int32 a = 0; a < Tx; ++a)
	{
		const int32 u = a + 4 * M, v = b + 4 * M, i = v * E + u; const float Fu = (u + 0.5f) * 0.5f, Fv = (v + 0.5f) * 0.5f; const int32 Iu = (int32)Fu, Iv = (int32)Fv; const float Ru = Fu - Iu, Rv = Fv - Iv; const double X = (Or.X + (a + 0.5) * 0.25) * 100, Y = (Or.Y + (b + 0.5) * 0.25) * 100;
		auto Me = [&](float FPoint::* Ch) { return FMath::Lerp(FMath::Lerp(P[Iv * L + Iu].*Ch, P[Iv * L + Iu + 1].*Ch, Ru), FMath::Lerp(P[(Iv + 1) * L + Iu].*Ch, P[(Iv + 1) * L + Iu + 1].*Ch, Ru), Rv); };
		const float Pied = Lisse(170, 0, DRo[i]) * (DSo[i] <= 0 ? 1 : 0.6f), Ro = Lisse(0, 90, DSo[i]);
		if (bG)
		{
			const float B1 = Lisse(-0.1f, 0.35f, Bruit(S + 70, X / 420, Y / 420)), Ma = T[(v >> 2) * K + (u >> 2)] == ETui::Eau ? 1.f : 0.f;
			O.Tex[0][b * Tx + a] = FColor(Oct(0.62f * (1 - B1 * 0.5f)), Oct(0.55f * B1), Oct(Pied), Oct(FMath::Lerp(1.f, 0.50f, Pied * 0.8f))); O.Tex[1][b * Tx + a] = FColor(0, 255, Oct(Ma), Oct(Ro)); O.Tex[2][b * Tx + a] = FColor(0, 0, 0, 0); O.Tex[3][b * Tx + a] = FColor(0, 0, 255, Oct(Lisse(0, 220, DSo[i]))); continue;
		}
		const float Ne = Me(&FPoint::Neige), Sa = Me(&FPoint::Sable), Vi = Me(&FPoint::Violet), Mr = Me(&FPoint::Marais), Ce = Me(&FPoint::Cendre), La = Me(&FPoint::Lande), Bo = Me(&FPoint::Bois) * (1 - FMath::Max(FMath::Max3(Ne, Sa, Vi), FMath::Max3(Mr, Ce, La))), Ea = Me(&FPoint::Eau);
		float Dal = 0; for (int32 k : Pres) { const FMobaLieu& Li = Lieux[k]; if (Genre || Li.Prof || Li.Sorte == ELieu::Camp || Li.Sorte == ELieu::Silure) { continue; } const float D = FVector2D::Distance(Li.P(), FVector2D(X, Y)), Q = Li.Sorte == ELieu::Depart ? 520.f : Li.R * 0.62f; Dal = FMath::Max(Dal, Lisse(Q, Q * 0.45f, D + 130 * Bruit(S + 71, X / 260, Y / 260))); } if (Genre) { Dal = Me(&FPoint::Pave); } Dal *= 0.55f + 0.45f * Lisse(-0.35f, 0.05f, Bruit(S + 72, X / 330, Y / 330));
		const float Us = Lisse(0.f, 0.42f, Bruit(S + 73, X / 520, Y / 520) + 0.4f * Bruit(S + 74, X / 170, Y / 170)); const float Ter = FMath::Clamp(0.05f + Us * 0.75f + Bo * 0.30f + Mr * 0.45f + La * 0.20f + Ce * 0.5f + Lisse(0.02f, 0.4f, Ea) * 0.7f, 0.f, 1.f);
		const float Jg = FMath::Clamp(0.16f + Bo * 0.42f + Mr * 0.50f + La * 0.15f + Ce * 0.5f + Vi * 0.4f + Ro, 0.f, 1.f);
		O.Tex[0][b * Tx + a] = FColor(Oct(FMath::Max(Ter * (1 - Dal * 0.6f), Pied * 0.55f)), Oct(Dal * (1 - Pied * 0.35f)), Oct(Pied), Oct(FMath::Lerp(1.f, 0.55f, Pied * 0.8f)));
		O.Tex[1][b * Tx + a] = FColor(0, Oct(Jg * (1 - Dal * 0.4f)), Oct(Ea * 1.6f), Oct(Ro)); O.Tex[2][b * Tx + a] = FColor(Oct(Ne), Oct(Sa), Oct(Vi), Oct(Mr)); O.Tex[3][b * Tx + a] = FColor(Oct(Ce), Oct(La), 0, Oct(Bo));
	} }

	// Decor : roches au bord des massifs, arbres dessus, herbes et cailloux au sol. L'echelle d'une place est sa largeur voulue ; negative : l'echelle meme.
	auto Pose = [&](int32 Q, float X, float Y, float Large, float Cap, float Enfonce, uint32 H) { const float a = X * 2, b = Y * 2; const int32 Ia = FMath::Clamp((int32)a, 0, 63), Ib = FMath::Clamp((int32)b, 0, 63); const float Z = FMath::Lerp(FMath::Lerp(Hp(Ia, Ib), Hp(Ia + 1, Ib), a - Ia), FMath::Lerp(Hp(Ia, Ib + 1), Hp(Ia + 1, Ib + 1), a - Ia), b - Ib); O.Lots.FindOrAdd(Q).Add(FTransform(FRotator(((H >> 4) & 7) - 3.5f, Cap, ((H >> 7) & 7) - 3.5f), FVector(X * 100, Y * 100, Z - Enfonce), FVector(Large))); };
	auto Une = [](const TArray<int32>& A, uint32 H) { return A[H % A.Num()]; };
	for (int32 y = 0; y < N; ++y) { for (int32 x = 0; x < N; ++x)
	{
		const int32 k = (y + M) * K + x + M; if (Bati[k]) { continue; } const uint32 H = Mele(Or.X + x, Or.Y + y, S + 80), H2 = Mele(Or.X + x, Or.Y + y, S + 81); const float R = (H & 0xFFFF) / 65536.f, R2 = (H >> 16) / 65536.f, R3 = (H2 & 0xFFFF) / 65536.f, Jx = x + 0.2f + 0.6f * R2, Jy = y + 0.2f + 0.6f * R3; const FPoint& Q = P[(2 * (y + M) + 1) * L + 2 * (x + M) + 1]; const FPousse& Po = Pousse(Q.Bio); const uint8 V = T[k];
		if (V == ETui::Roche)
		{
			int32 Li = 0; bool bSud = false; for (int32 b = -1; b <= 1; ++b) { for (int32 a = -1; a <= 1; ++a) { Li += T[k + b * K + a] != ETui::Roche; } } bSud = T[k + K] != ETui::Roche || T[k + 2 * K] != ETui::Roche || T[k + 3 * K] != ETui::Roche;
			if (Li) { if (((x + y) & 1) == 0 && R < (bG ? 0.62f : 0.50f)) { Pose(Une(Po.Bord, H2 >> 16), x + 0.35f + 0.3f * R2, y + 0.35f + 0.3f * R3, FMath::Lerp(Po.LBord0, Po.LBord1, R3) * (Li > 4 ? 0.6f : 1.f), 360 * R2, 35, H2); } }
			else if (Po.Coeur.Num() && !bSud && x % 3 == 1 && y % 3 == 1 && R < 0.62f) { Pose(Une(Po.Coeur, H2 >> 16), Jx, Jy, -FMath::Lerp(0.8f, 1.2f, R3), 360 * R2, 18, H2); }
			continue;
		}
		if (V != ETui::Sol) { if (V == ETui::Eau && !bG && Q.Bio != EBio::Givre && R < 0.05f) { Pose((H2 >> 16) & 1 ? Roseau0 : Roseau1, Jx, Jy, -FMath::Lerp(0.7f, 1.05f, R3), 360 * R2, 8, H2); } continue; }
		const float Dr = DRo[(4 * (y + M) + 2) * E + 4 * (x + M) + 2]; if (Dr < 95) { if (R < 0.30f) { Pose(Une(Po.Pied, H2 >> 16), Jx, Jy, FMath::Lerp(45.f, 95.f, R3), 360 * R2, 4, H2); } continue; }
		if (Q.bVide || Q.Eau > 0.4f) { continue; } if (!bG && Q.Bio == EBio::Marais && Q.Eau > 0.02f && R < 0.25f) { Pose((H2 >> 16) & 1 ? Roseau0 : Roseau1, Jx, Jy, -FMath::Lerp(0.6f, 1.0f, R3), 360 * R2, 6, H2); continue; }
		if (Q.Bio == EBio::Effiloche && x % 8 == 3 && y % 8 == 4 && R < 0.22f) { Pose(R3 < 0.6f ? Balafre : FilsPendus, Jx, Jy, -1.f, 360 * R2, 4, H2); continue; }
		const float Tapis = Lisse(-0.25f, 0.30f, Bruit(S + 82, (Or.X + x) / 6.f, (Or.Y + y) / 6.f)); if (Po.Sol.Num() && R < Po.DSol * (0.35f + 1.2f * Tapis)) { Pose(Une(Po.Sol, H2 >> 16), Jx, Jy, FMath::Lerp(42.f, 85.f, R3), 360 * R2, 3, H2); }
	} }
}

void FMobaGraine::Meubles(int32 I, TArray<FMeuble>& O) const
{
	if (Genre) { O.Append(Zones[I].Meubles); return; } const FMobaLieu& L = Lieux[I]; const FVector2D P = L.P(); const uint32 Q = S + 500; auto Ha = [&](int32 k) { return Hasard(L.T.X + k * 17, L.T.Y, Q); };
	auto Met = [&](const TCHAR* M, const FVector2D& D, float Cap, float Large = -1, int32 Ax = 0, int32 Ay = 0, int32 Bx = 0, int32 By = 0) { FMeuble X; X.Modele = M; X.P = P + D; X.Cap = Cap; X.Large = Large; X.A = L.T + FIntPoint(Ax, Ay); X.B = L.T + FIntPoint(Bx, By); O.Add(X); };
	// Un pan de mur : ses cases se deduisent de sa place et de son sens (long selon Y du modele une fois tourne)
	auto Pan = [&](const TCHAR* M, const FVector2D& D, bool bLong) { const FIntPoint C(FMath::FloorToInt32((P.X + D.X) / 100) - L.T.X, FMath::FloorToInt32((P.Y + D.Y) / 100) - L.T.Y); Met(M, D, bLong ? 0.f : 90.f, -1, bLong ? C.X - 1 : C.X, bLong ? C.Y : C.Y - 1, bLong ? C.X + 2 : C.X + 1, bLong ? C.Y + 1 : C.Y + 2); };
	switch (L.Sorte)
	{
	case ELieu::Depart: Pan(TEXT("SM_S_RuineA"), FVector2D(-650, -350), false); Pan(TEXT("SM_S_RuineB"), FVector2D(-250, -750), true); Met(TEXT("SM_S_Banniere"), FVector2D(300, -600), 90, -1, 3, -6, 4, -5); break;
	case ELieu::Entree: Met(TEXT("SM_S_EntreeGrotte"), FVector2D(0, 0), 90, -1, -2, -2, 3, 1); break;
	case ELieu::Sortie: Met(TEXT("SM_S_SortieGrotte"), FVector2D(0, 0), 90); break;
	case ELieu::Descente: Met(TEXT("SM_S_Descente"), FVector2D(0, 0), 90); break;
	case ELieu::Ruine:
	{
		const float R = 420; for (int32 k = 0; k < 4; ++k) { for (int32 j = 0; j < 2; ++j) { if (Ha(k * 2 + j) < 0.30f) { continue; } const FVector2D N[4] = { FVector2D(0, -R), FVector2D(R, 0), FVector2D(0, R), FVector2D(-R, 0) }; const bool bLong = k == 0 || k == 2; const float De = (j ? 1 : -1) * (170 + 60 * Ha(k + 20)); Pan(Ha(k + j * 5 + 30) < 0.5f ? TEXT("SM_S_RuineA") : TEXT("SM_S_RuineB"), N[k] + (bLong ? FVector2D(De, 0) : FVector2D(0, De)), bLong); } }
		if (Ha(40) < 0.6f) { Met(TEXT("SM_K_Colonne0"), FVector2D(-R - 60, -R - 60), 0, -1, -5, -5, -4, -4); } Met(TEXT("SM_K_CoffreC"), FVector2D(0, 0), 90, -1, 0, 0, 1, 1); break;
	}
	case ELieu::Camp: { const int32 N = 2 + (Ha(1) > 0.5f) + (L.Dan > 0.5f); for (int32 k = 0; k < N; ++k) { const float A = -PI * 0.5f + (k - (N - 1) * 0.5f) * 1.05f + 0.3f * (Ha(k + 3) - 0.5f); const FVector2D D(FMath::Cos(A) * 430, FMath::Sin(A) * 430); const FIntPoint C(FMath::FloorToInt32((D.X + 50) / 100), FMath::FloorToInt32((D.Y + 50) / 100)); Met(TEXT("SM_S_CampTente"), D, FMath::RadiansToDegrees(A) + 180, -1, C.X - 1, C.Y - 1, C.X + 1, C.Y + 1); } Met(TEXT("SM_S_Feu"), FVector2D(0, 0), 0, -1, 0, 0, 1, 1); break; }
	case ELieu::Sanctuaire: { for (int32 k = 0; k < 4; ++k) { const FVector2D D((k & 1 ? 1 : -1) * 260.0, (k & 2 ? 1 : -1) * 200.0); const FIntPoint C(FMath::FloorToInt32((D.X + 50) / 100), FMath::FloorToInt32((D.Y + 50) / 100)); Met(Ha(k + 8) < 0.7f ? TEXT("SM_K_Colonne0") : TEXT("SM_K_Colonne1"), D, 90 * k, -1, C.X, C.Y, C.X + 1, C.Y + 1); } Met(TEXT("SM_K_Cristal2"), FVector2D(0, 0), 30, 150, 0, 0, 1, 1); break; }
	case ELieu::Coffre: Met(Ha(2) < 0.16f + L.Dan * 0.25f ? TEXT("SM_K_CoffreR") : TEXT("SM_K_CoffreC"), FVector2D(0, 0), 90, -1, 0, 0, 1, 1); break;
	case ELieu::Colosse: Met(TEXT("SM_S_CercleBoss"), FVector2D(0, 0), 0, 2100); break;
	case ELieu::Vouivre: Met(TEXT("SM_S_CercleBoss"), FVector2D(0, 0), 40, 2500); break;
	case ELieu::Ravaudeur: Met(TEXT("SM_S_CercleBoss"), FVector2D(0, 0), 80, 2900); for (int32 k = 0; k < 7; ++k) { const float A = k * 0.8976f; Met(TEXT("SM_S_FilsPendus"), FVector2D(FMath::Cos(A), FMath::Sin(A)) * 1650, k * 70); } break;
	case ELieu::Filandiere: if (!L.Prof) { Met(TEXT("SM_S_EntreeGrotte"), FVector2D(0, 0), 90, -1, -2, -2, 3, 1); Met(TEXT("SM_S_Toile"), FVector2D(-340, 120), 20); Met(TEXT("SM_S_Toile"), FVector2D(330, 60), 200); } else { for (int32 k = 0; k < 9; ++k) { const float A = k * 0.698f; Met(TEXT("SM_S_Toile"), FVector2D(FMath::Cos(A), FMath::Sin(A) * 0.85f) * (1250 + 260 * Ha(k)), k * 77); } } break;
	default: break;
	}
}

FLinearColor FMobaGraine::Teinte(const FPoint& P, float Pente) const
{
	static const FLinearColor C[EBio::Nb] = { FLinearColor(0.105f, 0.135f, 0.055f), FLinearColor(0.045f, 0.085f, 0.045f), FLinearColor(0.050f, 0.070f, 0.055f), FLinearColor(0.150f, 0.095f, 0.050f), FLinearColor(0.300f, 0.345f, 0.420f), FLinearColor(0.290f, 0.210f, 0.120f), FLinearColor(0.060f, 0.050f, 0.050f), FLinearColor(0.110f, 0.055f, 0.150f), FLinearColor(0.055f, 0.055f, 0.065f) };
	const uint8 V = CaseSol(P, Pente); if (V == ETui::Vide) { return FLinearColor(0.008f, 0.004f, 0.012f); } if (V == ETui::Profond) { return FLinearColor(0.010f, 0.050f, 0.080f); } if (V == ETui::Eau) { return FLinearColor(0.025f, 0.105f, 0.140f); } FLinearColor R = C[P.Bio]; if (V == ETui::Roche) { R = R * 0.30f + FLinearColor(0.030f, 0.030f, 0.034f); } else if (V == ETui::Paroi) { R *= 0.45f; } else { R *= 0.85f + 0.30f * FMath::Clamp(P.H / 400.f, 0.f, 1.f); } R.A = 1; return R;
}

// =====================================================================================
//  Le monde vivant
// =====================================================================================
FMobaMonde* Moba::GMonde = nullptr;

FMobaTroncon& FMobaMonde::Troncon(const FIntPoint& C)
{
	if (C == DC && DT) { DT->Vu = Maintenant; return *DT; }
	TUniquePtr<FMobaTroncon>& X = Troncons.FindOrAdd(C); if (!X.IsValid()) { X = MakeUnique<FMobaTroncon>(); G->Genere(C, *X); Recalcule(*X); } DC = C; DT = X.Get(); DT->Vu = Maintenant; return *DT;
}
void FMobaMonde::Recoit(TUniquePtr<FMobaTroncon>&& X) { if (!X.IsValid()) { return; } const FIntPoint C = X->C; TUniquePtr<FMobaTroncon>& Y = Troncons.FindOrAdd(C); if (Y.IsValid()) { return; } Y = MoveTemp(X); Y->Vu = Maintenant; Recalcule(*Y); }
FMobaTroncon* FMobaMonde::Attend(const FIntPoint& C)
{
	if (FMobaTroncon* X = Charge(C)) { X->Vu = Maintenant; return X; } if (Naissances.Contains(C) || Naissances.Num() >= 6) { bool b = false; for (auto It = Naissances.CreateIterator(); It; ++It) { if (It->Value->bFini) { b |= It->Key == C; Recoit(MoveTemp(It->Value->T)); It.RemoveCurrent(); } } return b ? Charge(C) : nullptr; }
	TSharedPtr<FNaissance, ESPMode::ThreadSafe> N = MakeShared<FNaissance, ESPMode::ThreadSafe>(); Naissances.Add(C, N); Async(EAsyncExecution::ThreadPool, [N, Q = G, C]() { TUniquePtr<FMobaTroncon> T = MakeUnique<FMobaTroncon>(); Q->Genere(C, *T); N->T = MoveTemp(T); N->bFini = true; }); return nullptr;
}
void FMobaMonde::Oublie(double Now) { for (auto It = Troncons.CreateIterator(); It; ++It) { if (Now - It->Value->Vu > 45) { It.RemoveCurrent(); } } DC = FIntPoint(INT32_MAX, 0); DT = nullptr; }

uint8 FMobaMonde::Flags(const FIntPoint& T) { return Troncon(De(T)).F[Dans(T)]; }
uint8 FMobaMonde::Tuile(const FIntPoint& T) { const FMobaMarques* M = Marques.Find(De(T)); const uint8* V = M ? M->Tuiles.Find(Dans(T)) : nullptr; return V ? *V : Troncon(De(T)).T[Dans(T)]; }

void FMobaMonde::Recalcule(FMobaTroncon& X)
{
	const FMobaMarques* M = Marques.Find(X.C); bool bPieces = false; TArray<FMobaGraine::FMeuble> Me; for (int32 i : G->LieuxPres(X.C)) { G->Meubles(i, Me); } Me.RemoveAll([&X](const FMobaGraine::FMeuble& Q) { return Q.A.X >= Q.B.X || Q.B.X <= X.C.X * 32 || Q.B.Y <= X.C.Y * 32 || Q.A.X >= X.C.X * 32 + 32 || Q.A.Y >= X.C.Y * 32 + 32; }); for (int32 b = -1; b <= 1 && !bPieces; ++b) { for (int32 a = -1; a <= 1; ++a) { if (const FMobaMarques* Q = Marques.Find(X.C + FIntPoint(a, b)); Q && Q->Pieces.Num()) { bPieces = true; break; } } }
	if (M) { for (const auto& P : M->Plants) { const int32 i = P.Key & 1023; if (X.Ni[i] >= 0) { X.Noeuds[X.Ni[i]].G = P.Value; } else { FMobaNoeud N; N.I = (uint16)i; N.G = P.Value; N.V = (uint8)FMobaGraine::Mele(X.C.X * 32 + i, X.C.Y, 91); X.Ni[i] = (int16)X.Noeuds.Add(N); } } }
	for (int32 i = 0; i < 1024; ++i)
	{
		const uint8* Vm = M ? M->Tuiles.Find((uint16)i) : nullptr; const uint8 V = Vm ? *Vm : X.T[i]; uint8 F = V == ETui::Roche || V == ETui::Paroi ? EBloc::Terrain | EBloc::Opaque : (V == ETui::Profond || V == ETui::Vide ? EBloc::Terrain : (V == ETui::Eau ? EBloc::Eau : 0));
		if (X.Ni[i] >= 0 && !Vm && GTerreGisements[X.Noeuds[X.Ni[i]].G].bBloque && !(M && M->Cueillis.Contains((uint16)i))) { F |= EBloc::Noeud; }
		const FIntPoint T = Hors(X.C, i); for (const FMobaGraine::FMeuble& Q : Me) { if (T.X >= Q.A.X && T.Y >= Q.A.Y && T.X < Q.B.X && T.Y < Q.B.Y) { F |= EBloc::Piece | (Q.bVue ? EBloc::Opaque : 0); break; } } if (Plus.Num()) { if (const uint8* Pl = Plus.Find(T)) { F |= *Pl; } } if (Sillons.Num() && Sillons.Contains(T)) { F |= EBloc::Champ; }
		if (bPieces)
		{
			if (const int32* I = Planche.Find(T)) { if (const FMobaPiece* P = Pieces.Find(*I)) { F |= EBloc::Plancher; if (P->Def().Genre == EPose::Eau) { F &= ~(EBloc::Terrain | EBloc::Eau); } } }
			if (const int32* I = Bloc.Find(T)) { if (const FMobaPiece* P = Pieces.Find(*I)) { const FMobaTerrePose& D = P->Def(); if (D.Passe == 0) { F |= EBloc::Piece; } else if (D.Passe == 2) { F |= EBloc::Porte; } if (D.bVue && !(D.Passe == 2 && P->bOuvert)) { F |= EBloc::Opaque; } } }
		}
		X.F[i] = F;
	}
}
int32 FMobaMonde::Touffe(const FVector& P)
{
	// Dans les epreuves, une touffe peut deborder du troncon ou se trouve son milieu
	const FIntPoint C0 = De(Case(P)); const int32 V = G->Genre ? 1 : 0; for (int32 b = -V; b <= V; ++b) { for (int32 a = -V; a <= V; ++a)
	{
		const FMobaTroncon& X = Troncon(C0 + FIntPoint(a, b)); for (int32 k = 0; k < X.Touffes.Num(); ++k) { const FMobaTouffe& T = X.Touffes[k]; const FVector2D D = (FVector2D(P) - T.P).GetRotated(-T.Cap); if (FMath::Pow(FMath::Abs(D.X) / T.Ex, 4) + FMath::Pow(FMath::Abs(D.Y) / T.Ey, 4) < 1) { return IdTouffe(X.C, k); } }
	} } return -1;
}
void FMobaMonde::Bouche(const FIntPoint& T, uint8 F) { if (F) { Plus.Add(T, F); } else { Plus.Remove(T); } if (FMobaTroncon* X = Charge(De(T))) { Recalcule(*X); } }
void FMobaMonde::Touche(const FIntPoint& T, bool bSol, bool bReseau)
{
	const FIntPoint C = De(T); if (FMobaTroncon* X = Charge(C)) { Recalcule(*X); } if (bReseau) { ++Marques.FindOrAdd(C).Version; SaleReseau.Add(C); } SaleObjets.Add(C);
	if (bSol) { SaleSol.Add(C); const int32 x = T.X & 31, y = T.Y & 31; for (int32 b = -1; b <= 1; ++b) { for (int32 a = -1; a <= 1; ++a) { if ((a < 0 && x > 5) || (a > 0 && x < 26) || (b < 0 && y > 5) || (b > 0 && y < 26)) { continue; } SaleSol.Add(C + FIntPoint(a, b)); } } }
}

float FMobaMonde::Sol(double X, double Y)
{
	const FIntPoint T(FMath::FloorToInt32(X / 100), FMath::FloorToInt32(Y / 100)); const FMobaTroncon& Q = Troncon(De(T)); const float a = X / 50 - Q.C.X * 64.0, b = Y / 50 - Q.C.Y * 64.0; const int32 Ia = FMath::Clamp((int32)a, 0, 63), Ib = FMath::Clamp((int32)b, 0, 63), i = Ib * 65 + Ia; const uint8 F = Q.F[Dans(T)];
	const float H = FMath::Lerp(FMath::Lerp(Q.H[i], Q.H[i + 1], a - Ia), FMath::Lerp(Q.H[i + 65], Q.H[i + 66], a - Ia), b - Ib); if (F & EBloc::Plancher) { const int32* I = Planche.Find(T); const FMobaPiece* P = I ? Pieces.Find(*I) : nullptr; return P && P->Def().Genre == EPose::Eau ? FMath::Max(H + 6, 2.f) : H + 6; } return H;
}
bool FMobaMonde::Vue(const FVector& A, const FVector& B)
{
	const FVector2D D(B - A); const float L = D.Size(); if (L < 170) { return true; } float Dedans = 0;
	for (float t = 110; t < L - 80; t += 40) { const FIntPoint T(FMath::FloorToInt32((A.X + D.X * t / L) / 100), FMath::FloorToInt32((A.Y + D.Y * t / L) / 100)); if (Flags(T) & EBloc::Opaque) { Dedans += 40; if (Dedans > 60) { return false; } } } return true;
}
bool FMobaMonde::Rayon(const FVector& O, const FVector& D, FVector& Out)
{
	if (D.Z > -0.01) { return false; } double A = FMath::Max(0.0, (1500 - O.Z) / D.Z), B = (-420 - O.Z) / D.Z; const double Pas = 45; for (double t = A; t < B; t += Pas) { const FVector P = O + D * t; if (P.Z <= Sol(P)) { B = t; A = FMath::Max(A, t - Pas); break; } }
	for (int32 k = 0; k < 6; ++k) { const double T = (A + B) * 0.5; const FVector P = O + D * T; (P.Z <= Sol(P) ? B : A) = T; } Out = O + D * B; Out.Z = Sol(Out); return true;
}
bool FMobaMonde::Libre(const FVector2D& A, const FVector2D& B, float R, bool bAmi)
{
	const FVector2D D = B - A; const double L = D.Size(); if (L < 1) { return true; } const FVector2D V = D / L, N(-V.Y, V.X); R = FMath::Clamp(R, 10.f, 140.f); const int32 K = R > 60 ? 2 : 1; FIntPoint Av[5]; for (FIntPoint& X : Av) { X = FIntPoint(INT32_MAX, 0); }
	for (double t = 0; t <= L; t = t < L && t + 28 > L ? L : t + 28) { for (int32 k = -K; k <= K; ++k) { const FVector2D P = A + V * t + N * (R * k / K); const FIntPoint T(FMath::FloorToInt32(P.X / 100), FMath::FloorToInt32(P.Y / 100)); if (T == Av[k + K]) { continue; } Av[k + K] = T; if (!Passe(T, bAmi)) { return false; } } if (t >= L) { break; } } return true;
}
bool FMobaMonde::Proche(const FVector& P, float R, bool bAmi, FVector& Out)
{
	const FIntPoint C = Case(P); if (Passe(C, bAmi)) { Out = FVector(P.X, P.Y, Sol(P)); return true; } const int32 M = FMath::CeilToInt32(R / 100); float Bd = 1e18f; FIntPoint Bt = C; bool bOk = false;
	for (int32 r = 1; r <= M && !(bOk && Bd < FMath::Square((r - 1.5f) * 100)); ++r) { for (int32 k = -r; k <= r; ++k) { for (const FIntPoint& D : { FIntPoint(k, -r), FIntPoint(k, r), FIntPoint(-r, k), FIntPoint(r, k) }) { const FIntPoint T = C + D; if (!Passe(T, bAmi)) { continue; } const FVector Q = Milieu(T); const float Dd = FVector::DistSquared2D(Q, P); if (Dd < Bd) { Bd = Dd; Bt = T; bOk = true; } } } }
	if (bOk) { const FVector Q = Milieu(Bt); Out = FVector(FMath::Clamp(P.X, Q.X - 22, Q.X + 22), FMath::Clamp(P.Y, Q.Y - 22, Q.Y + 22), 0); Out.Z = Sol(Out); } return bOk;
}

/** A etoile dans un carre de 160 cases autour du depart, puis le fil est tendu d'un angle a l'autre. */
bool FMobaMonde::Chemin(const FVector2D& A, const FVector2D& B, float R, bool bAmi, TArray<FVector2D>& Out)
{
	Out.Reset(); constexpr int32 M = 80, L = 2 * M; static uint32 Marque[L * L]; static float Cout[L * L]; static int16 Dx[L * L], Dy[L * L]; static uint8 Clos[L * L]; static uint32 Tour = 0; ++Tour;
	const FIntPoint Ta(FMath::FloorToInt32(A.X / 100), FMath::FloorToInt32(A.Y / 100)), Or = Ta - FIntPoint(M, M); FIntPoint Tb(FMath::FloorToInt32(B.X / 100), FMath::FloorToInt32(B.Y / 100)); bool bJuste = true;
	if (FMath::Abs(Tb.X - Ta.X) >= M - 1 || FMath::Abs(Tb.Y - Ta.Y) >= M - 1) { const float K = (M - 2) / (float)FMath::Max(FMath::Abs(Tb.X - Ta.X), FMath::Abs(Tb.Y - Ta.Y)); Tb = Ta + FIntPoint(FMath::RoundToInt((Tb.X - Ta.X) * K), FMath::RoundToInt((Tb.Y - Ta.Y) * K)); bJuste = false; }
	const bool bGros = R > 62; auto Va = [&](const FIntPoint& T) { return Passe(T, bAmi) && (!bGros || (Passe(T + FIntPoint(1, 0), bAmi) && Passe(T + FIntPoint(-1, 0), bAmi) && Passe(T + FIntPoint(0, 1), bAmi) && Passe(T + FIntPoint(0, -1), bAmi))); };
	auto H = [&](const FIntPoint& T) { const int32 a = FMath::Abs(T.X - Tb.X), b = FMath::Abs(T.Y - Tb.Y); return FMath::Max(a, b) + 0.414f * FMath::Min(a, b); }; auto I = [&](const FIntPoint& T) { return (T.Y - Or.Y) * L + T.X - Or.X; };
	struct FTas { float F; int32 i; }; static TArray<FTas> Tas; Tas.Reset(); auto Moins = [](const FTas& X, const FTas& Y) { return X.F < Y.F; }; const int32 i0 = I(Ta); Marque[i0] = Tour; Cout[i0] = 0; Dx[i0] = Dy[i0] = 0; Clos[i0] = 0; Tas.HeapPush({ H(Ta), i0 }, Moins); int32 Mieux = i0, Vus = 0; float Bh = H(Ta);
	while (Tas.Num() && Vus < 9000)
	{
		FTas X; Tas.HeapPop(X, Moins, EAllowShrinking::No); if (Clos[X.i]) { continue; } Clos[X.i] = 1; ++Vus; const FIntPoint T = Or + FIntPoint(X.i % L, X.i / L); const float h = H(T); if (h < Bh) { Bh = h; Mieux = X.i; if (h < 0.5f) { break; } }
		for (int32 b = -1; b <= 1; ++b) { for (int32 a = -1; a <= 1; ++a)
		{
			if (!a && !b) { continue; } const FIntPoint Q = T + FIntPoint(a, b); if (Q.X <= Or.X || Q.Y <= Or.Y || Q.X >= Or.X + L - 1 || Q.Y >= Or.Y + L - 1 || !Va(Q) || (a && b && (!Passe(T + FIntPoint(a, 0), bAmi) || !Passe(T + FIntPoint(0, b), bAmi)))) { continue; }
			const int32 k = I(Q); const float C = Cout[X.i] + (a && b ? 1.414f : 1.f) + (Flags(Q) & EBloc::Eau ? 0.25f : 0.f); if (Marque[k] == Tour && (Clos[k] || Cout[k] <= C)) { continue; } Marque[k] = Tour; Clos[k] = 0; Cout[k] = C; Dx[k] = (int16)a; Dy[k] = (int16)b; Tas.HeapPush({ C + H(Q) * 1.02f, k }, Moins);
		} }
	}
	TArray<FVector2D> P; const bool bLa = Bh < 0.5f && bJuste; for (int32 k = Mieux; k != i0; ) { const FIntPoint T = Or + FIntPoint(k % L, k / L); P.Add(FVector2D(T.X * 100.0 + 50, T.Y * 100.0 + 50)); k -= Dy[k] * L + Dx[k]; } Algo::Reverse(P); if (bLa && P.Num()) { if (Passe(FIntPoint(FMath::FloorToInt32(B.X / 100), FMath::FloorToInt32(B.Y / 100)), bAmi)) { P.Last() = B; } }
	// Tendre le fil
	FVector2D De2 = A; const float Rt = FMath::Min(R, 34.f); for (int32 k = 0; k < P.Num(); ) { int32 j = k; for (int32 t = FMath::Min(P.Num() - 1, k + 40); t > k; t -= FMath::Max(1, (t - k) / 4)) { if (Libre(De2, P[t], Rt, bAmi)) { j = t; break; } } Out.Add(P[j]); De2 = P[j]; k = j + 1; } return bLa;
}

const FMobaNoeud* FMobaMonde::Noeud(const FIntPoint& T) { const FMobaTroncon& X = Troncon(De(T)); const uint16 i = Dans(T); if (X.Ni[i] < 0) { return nullptr; } const FMobaMarques* M = Marques.Find(De(T)); return M && (M->Cueillis.Contains(i) || M->Tuiles.Contains(i)) ? nullptr : &X.Noeuds[X.Ni[i]]; }
bool FMobaMonde::Cueilli(const FIntPoint& T) const { const FMobaMarques* M = Marques.Find(De(T)); return M && M->Cueillis.Contains(Dans(T)); }
void FMobaMonde::Mine(const FIntPoint& T, uint8 V) { Marques.FindOrAdd(De(T)).Tuiles.Add(Dans(T), V); Touche(T, true); }
void FMobaMonde::Cueille(const FIntPoint& T, double J) { Marques.FindOrAdd(De(T)).Cueillis.Add(Dans(T), J); Touche(T, false); }
void FMobaMonde::Plante(const FIntPoint& T, uint8 Gise, double J) { FMobaMarques& M = Marques.FindOrAdd(De(T)); M.Plants.Add(Dans(T), Gise); M.Cueillis.Add(Dans(T), J); Touche(T, false); }
void FMobaMonde::Repousse(const FIntPoint& C)
{
	FMobaMarques* M = Marques.Find(C); if (!M) { return; } bool b = false; for (auto It = M->Cueillis.CreateIterator(); It; ++It) { if (It->Value > 0 && It->Value < Heure) { const FIntPoint T = Hors(C, It->Key); if (Bloc.Contains(T) || Planche.Contains(T) || Sillons.Contains(T)) { continue; } It.RemoveCurrent(); b = true; } } if (b) { Touche(Hors(C, 0), false); }
}

bool FMobaMonde::PeutPoser(int32 Ge, const FIntPoint& T, int32 Cap, FString* Why)
{
	FMobaPiece P; P.Genre = (uint8)Ge; P.Cap = (uint8)Cap; const FIntPoint S = P.Taille(); const FMobaTerrePose& D = P.Def(); auto Non = [Why](const TCHAR* X) { if (Why) { *Why = X; } return false; }; const bool bSol = P.Plancher();
	float Lo = 1e9f, Hi = -1e9f; for (int32 y = 0; y < S.Y; ++y) { for (int32 x = 0; x < S.X; ++x)
	{
		const FIntPoint Q = T + FIntPoint(x, y); const uint8 F = Flags(Q), V = Tuile(Q);
		if (V == ETui::Vide || V == ETui::Paroi) { return Non(TEXT("Rien ne tient ici")); } if (V == ETui::Roche) { return Non(TEXT("Il y a de la roche")); } if (F & EBloc::Noeud) { return Non(TEXT("Dégagez d’abord l’endroit")); }
		if (D.Genre == EPose::Eau) { if (V != ETui::Profond && V != ETui::Eau) { return Non(TEXT("Une passerelle se pose sur l’eau")); } } else if ((V == ETui::Profond || V == ETui::Eau) && !(F & EBloc::Plancher)) { return Non(TEXT("Il y a de l’eau")); }
		if (bSol ? Planche.Contains(Q) : Bloc.Contains(Q)) { return Non(TEXT("La place est prise")); } if (Sillons.Contains(Q)) { return Non(TEXT("La terre est labourée ici")); } const FVector M = Milieu(Q); for (const FVector2D& O : { FVector2D(-45, -45), FVector2D(45, -45), FVector2D(-45, 45), FVector2D(45, 45) }) { const float H = Sol(M.X + O.X, M.Y + O.Y); Lo = FMath::Min(Lo, H); Hi = FMath::Max(Hi, H); }
	} }
	if (D.Genre != EPose::Eau && Hi - Lo > 34 * FMath::Max(S.X, S.Y)) { return Non(TEXT("Le terrain est trop en pente")); }
	for (int32 i : G->LieuxPres(De(T))) { const FMobaLieu& L = G->Lieux[i]; if (L.Sorte == ELieu::Depart && FVector2D::Distance(L.P() + FVector2D(520, -380), P.Centre() + FVector2D(T) * 100) < 420) { return Non(TEXT("Le marchand a besoin de place")); } if (L.Sorte != ELieu::Depart && L.Sorte != ELieu::Ruine && FVector2D::Distance(L.P(), P.Centre() + FVector2D(T) * 100) < L.R * (L.Sorte >= ELieu::Colosse ? 1.f : 0.7f)) { return Non(TEXT("On ne bâtit pas ici")); } } return true;
}
FMobaPiece* FMobaMonde::Pose(int32 Ge, const FIntPoint& T, int32 Cap, uint64 Qui, int32 Id)
{
	FMobaPiece P; P.Id = Id > 0 ? Id : ProchainePiece; ProchainePiece = FMath::Max(ProchainePiece, P.Id + 1); P.Genre = (uint8)Ge; P.Cap = (uint8)Cap; P.T = T; P.Qui = Qui; P.PV = P.Def().PV; P.Cases.SetNum(P.Def().Cases > 0 ? P.Def().Cases : (P.Def().Poste > 0 ? 6 : 0));
	const FIntPoint S = P.Taille(); const int32 I = P.Id; const bool bSol = P.Plancher(); Pieces.Add(I, MoveTemp(P)); Marques.FindOrAdd(De(T)).Pieces.AddUnique(I); for (int32 y = 0; y < S.Y; ++y) { for (int32 x = 0; x < S.X; ++x) { const FIntPoint Q = T + FIntPoint(x, y); (bSol ? Planche : Bloc).Add(Q, I); } } for (int32 y = 0; y < S.Y; ++y) { for (int32 x = 0; x < S.X; ++x) { Touche(T + FIntPoint(x, y), true); } } return Pieces.Find(I);
}
void FMobaMonde::Retire(int32 I)
{
	const FMobaPiece* P = Pieces.Find(I); if (!P) { return; } const FIntPoint S = P->Taille(), T = P->T; const bool bSol = P->Plancher(); if (FMobaMarques* M = Marques.Find(De(T))) { M->Pieces.Remove(I); } Pieces.Remove(I); for (int32 y = 0; y < S.Y; ++y) { for (int32 x = 0; x < S.X; ++x) { (bSol ? Planche : Bloc).Remove(T + FIntPoint(x, y)); } } for (int32 y = 0; y < S.Y; ++y) { for (int32 x = 0; x < S.X; ++x) { Touche(T + FIntPoint(x, y), true); } }
}
void FMobaMonde::Laboure(const FIntPoint& T, bool bOui) { if (bOui) { Sillons.FindOrAdd(T); } else { Sillons.Remove(T); } Touche(T, true); }
TMap<FIntPoint, uint8> FMobaMonde::Autour(const FIntPoint& C) const
{
	TMap<FIntPoint, uint8> R; const FIntPoint A = C * 32 - FIntPoint(5, 5), B = A + FIntPoint(42, 42); auto In = [&](const FIntPoint& T) { return T.X >= A.X && T.Y >= A.Y && T.X < B.X && T.Y < B.Y; };
	for (int32 b = -1; b <= 1; ++b) { for (int32 a = -1; a <= 1; ++a) { const FIntPoint Q = C + FIntPoint(a, b); const FMobaMarques* M = Marques.Find(Q); if (!M) { continue; } for (const auto& X : M->Tuiles) { const FIntPoint T = Hors(Q, X.Key); if (In(T)) { R.Add(T, X.Value); } }
		for (int32 I : M->Pieces) { const FMobaPiece* P = Pieces.Find(I); if (!P) { continue; } const FIntPoint S = P->Taille(); for (int32 y = 0; y < S.Y; ++y) { for (int32 x = 0; x < S.X; ++x) { const FIntPoint T = P->T + FIntPoint(x, y); if (In(T)) { uint8& V = R.FindOrAdd(T, 7); V |= 64; } } } } } }
	for (const auto& X : Sillons) { if (In(X.Key)) { uint8& V = R.FindOrAdd(X.Key, 7); V |= 64; } } return R;
}