#include "MobaMonde.h"
#include "Math/RandomStream.h"

/**
 * Les terres des deux epreuves. Genre 1 : la Lice, un marche entoure de huit arenes, le tout dans un carre de 256 metres.
 * Genre 10 a 13 : un champ de bataille de la Nuee, un seul grand cercle. Memes outils que les Terres, mais tout y est place a la main.
 */
namespace
{
	using FZone = FMobaGraine::FZone; using FMeuble = FMobaGraine::FMeuble;
	enum ERond : uint8 { Roche, Profond, Gue, Trou, Butte, Pave, Terre };

	float DistSeg(const FVector2D& P, const FVector2D& A, const FVector2D& B) { const FVector2D D = B - A; const double L2 = D.SizeSquared(); const double T = L2 > 1 ? FMath::Clamp(FVector2D::DotProduct(P - A, D) / L2, 0., 1.) : 0; return FVector2D::Distance(P, A + D * T); }
	/** Distance au bord d'une zone, positive dedans. Forme 0 : rond, 1 : carre aux coins ronds, 2 : octogone, 3 : ovale. */
	float Bord(const FZone& Z, const FVector2D& L)
	{
		const double X = FMath::Abs(L.X), Y = FMath::Abs(L.Y);
		switch (Z.Forme)
		{
		case 1: { const double C = Z.R * 0.62; const FVector2D Q(FMath::Max(0., X - C), FMath::Max(0., Y - C)); return Z.R - C - (Q.X > 0 && Q.Y > 0 ? Q.Size() : FMath::Max(X - C, Y - C)); }
		case 2: return Z.R - FMath::Max(FMath::Max(X, Y), (X + Y) * 0.7071);
		case 3: { const FVector2D Q(L.X, L.Y * 1.22); return Z.R - Q.Size(); }
		default: return Z.R - L.Size();
		}
	}
	/** Ce qui entoure et meuble une arene : tout est ecrit une fois, puis repete en face. */
	struct FBati
	{
		FZone& Z; FRandomStream H;
		FBati(FZone& InZ, int32 G) : Z(InZ), H(G) {}
		FIntPoint Ca(const FVector2D& D) const { return FIntPoint(FMath::FloorToInt32((Z.C.X + D.X) / 100), FMath::FloorToInt32((Z.C.Y + D.Y) / 100)); }
		void Met(const TCHAR* M, const FVector2D& D, float Cap, float Large = -1, float Demi = 0, float DemiY = -1) { FMeuble X; X.Modele = M; X.P = Z.C + D; X.Cap = Cap; X.Large = Large; if (Demi > 0) { const float Dy = DemiY < 0 ? Demi : DemiY; X.A = Ca(D - FVector2D(Demi - 20, Dy - 20)); X.B = Ca(D + FVector2D(Demi - 20, Dy - 20)) + FIntPoint(1, 1); static const TCHAR* const Hauts[] = { TEXT("Colonne"), TEXT("Menhir"), TEXT("Muraille"), TEXT("MurSable"), TEXT("Metier"), TEXT("Echoppe"), TEXT("PileGel"), TEXT("Glacon"), TEXT("BlocGel"), TEXT("Ruine"), TEXT("Canon"), TEXT("Givrier"), TEXT("Faucheuse"), TEXT("Fontaine"), TEXT("Stele"), TEXT("Gerbe") }; for (const TCHAR* Q : Hauts) { X.bVue |= FCString::Strstr(M, Q) != nullptr; } } Z.Meubles.Add(X); }
		/** La meme chose en face, par demi-tour : aucun camp n'est mieux servi que l'autre. */
		void Deux(const TCHAR* M, const FVector2D& D, float Cap, float Large = -1, float Demi = 0, float DemiY = -1) { Met(M, D, Cap, Large, Demi, DemiY); Met(M, D * -1, Cap + 180, Large, Demi, DemiY); }
		void Rond(uint8 Q, const FVector2D& A, const FVector2D& B, float R, float K = 0) { FMobaGraine::FRond X; X.Q = Q; X.A = A; X.B = B; X.R = R; X.K = K; Z.Ronds.Add(X); }
		void Ronds(uint8 Q, const FVector2D& A, const FVector2D& B, float R, float K = 0) { Rond(Q, A, B, R, K); Rond(Q, A * -1, B * -1, R, K); }
		void Herbe(const FVector2D& D, float Ex, float Ey, float Cap) { FMobaTouffe T; T.P = Z.C + D; T.Ex = Ex; T.Ey = Ey; T.Cap = Cap; T.No = Z.Rang * 4 + Z.Herbes.Num(); T.No %= 36; Z.Herbes.Add(T); }
		void Herbes(const FVector2D& D, float Ex, float Ey, float Cap) { Herbe(D, Ex, Ey, Cap); Herbe(D * -1, Ex, Ey, Cap); }
		void Feu(const FVector2D& D, float Haut, float R, float F, const FLinearColor& C, bool bFl) { FMobaGraine::FFeu X; X.P = Z.C + D; X.Z = Haut; X.R = R; X.F = F; X.C = C; X.bFlamme = bFl; Z.Feux.Add(X); }
		void Feux(const FVector2D& D, float Haut, float R, float F, const FLinearColor& C, bool bFl) { Feu(D, Haut, R, F, C, bFl); Feu(D * -1, Haut, R, F, C, bFl); }
		/** Point du bord dans une direction. */
		FVector2D AuBord(float A, float Plus) const { const FVector2D D(FMath::Cos(A), FMath::Sin(A)); float R = Z.R * 0.5f; for (int32 k = 0; k < 60 && Bord(Z, D * R) > 0; ++k) { R += Z.R * 0.02f; } for (int32 k = 0; k < 8; ++k) { R += Bord(Z, D * R) * 0.8f; } return D * (R + Plus); }
		/** Enceinte de modules longs de Pas, tournes vers le centre ; Trous : ouvertures (angles). */
		void Enceinte(std::initializer_list<const TCHAR*> Mo, float Pas, float Plus, float Trou = 0.17f)
		{
			float Tour = 0; FVector2D Av = AuBord(0, Plus); TArray<TPair<float, float>> Lg; Lg.Add({ 0.f, 0.f }); for (int32 k = 1; k <= 720; ++k) { const FVector2D P = AuBord(k * PI / 360, Plus); Tour += FVector2D::Distance(Av, P); Av = P; Lg.Add({ Tour, k * PI / 360 }); }
			const int32 N = FMath::Max(4, FMath::RoundToInt(Tour / Pas)); for (int32 i = 0; i < N; ++i)
			{
				const float V = Tour * (i + 0.5f) / N; int32 k = 0; while (k < 719 && Lg[k + 1].Key < V) { ++k; } const float A = Lg[k].Value, Aa = FMath::Abs(FMath::FindDeltaAngleRadians(A, 0.f)), Ab = FMath::Abs(FMath::FindDeltaAngleRadians(A, (float)PI)); if (Aa < Trou || Ab < Trou) { continue; }
				const FVector2D P = AuBord(A, Plus), T = (AuBord(A + 0.02f, Plus) - AuBord(A - 0.02f, Plus)).GetSafeNormal(); const FVector2D No(-T.Y, T.X); const float Ca2 = FMath::RadiansToDegrees(FMath::Atan2(No.Y, No.X)); Met(*(Mo.begin() + H.RandHelper((int32)Mo.size())), P, FVector2D::DotProduct(No, P) > 0 ? Ca2 + 180 : Ca2);
			}
		}
		/** Gradins et foule. */
		void Gradins(float Plein)
		{
			float Tour = 0; FVector2D Av = AuBord(0, 330); TArray<TPair<float, float>> Lg; Lg.Add({ 0.f, 0.f }); for (int32 k = 1; k <= 720; ++k) { const FVector2D P = AuBord(k * PI / 360, 330); Tour += FVector2D::Distance(Av, P); Av = P; Lg.Add({ Tour, k * PI / 360 }); }
			const int32 N = FMath::RoundToInt(Tour / 610); for (int32 i = 0; i < N; ++i)
			{
				const float V = Tour * (i + 0.5f) / N; int32 k = 0; while (k < 719 && Lg[k + 1].Key < V) { ++k; } const float A = Lg[k].Value, Aa = FMath::Abs(FMath::FindDeltaAngleRadians(A, 0.f)), Ab = FMath::Abs(FMath::FindDeltaAngleRadians(A, (float)PI)); if (Aa < 0.21f || Ab < 0.21f) { continue; }
				const FVector2D P = AuBord(A, 330), T = (AuBord(A + 0.03f, 330) - AuBord(A - 0.03f, 330)).GetSafeNormal(); FVector2D De(-T.Y, T.X); if (FVector2D::DotProduct(De, P) > 0) { De *= -1; } Met(TEXT("SM_E_Tribune"), P, FMath::RadiansToDegrees(FMath::Atan2(De.Y, De.X)));
				static const TCHAR* Pu[4] = { TEXT("SM_E_Public0"), TEXT("SM_E_Public1"), TEXT("SM_E_Public2"), TEXT("SM_E_Public3") }; const FVector2D Co(-De.Y, De.X);
				for (int32 r = 0; r < 3; ++r) { for (int32 c = 0; c < 7; ++c) { if (H.FRand() > Plein) { continue; } FMeuble X; X.Modele = Pu[H.RandHelper(4)]; X.P = Z.C + P + De * (95 - r * 95 + H.FRandRange(-10, 10)) + Co * ((c - 3) * 82 + H.FRandRange(-16, 16)); X.Haut = 62 + r * 78; X.Cap = FMath::RadiansToDegrees(FMath::Atan2(De.Y, De.X)) + H.FRandRange(-24, 24); X.Large = -H.FRandRange(0.92f, 1.12f); Z.Meubles.Add(X); } }
			}
		}
		/** Les deux portes, face a face. */
		void Portes() { for (int32 k = 0; k < 2; ++k) { const FVector2D P = AuBord(k ? PI : 0, 40); Met(TEXT("SM_E_Porte"), P, k ? 0 : 180); Z.Portes[k ? 0 : 1] = P * ((P.Size() - 300) / P.Size()); Feu(P + FVector2D(k ? 90 : -90, 240), 210, 620, 0.9f, FLinearColor(1, 0.62f, 0.28f), true); Feu(P + FVector2D(k ? 90 : -90, -240), 210, 620, 0.9f, FLinearColor(1, 0.62f, 0.28f), true); } }
	};
	void Poids(FZone& Z, float Neige, float Sable, float Violet, float Marais, float Cendre, float Lande, float Bois, uint8 Bio) { Z.Neige = Neige; Z.Sable = Sable; Z.Violet = Violet; Z.Marais = Marais; Z.Cendre = Cendre; Z.Lande = Lande; Z.Bois = Bois; Z.Bio = Bio; }
}

float FMobaGraine::BordDe(int32 I, const FVector2D& P) const { return Zones.IsValidIndex(I) ? Bord(Zones[I], P - Zones[I].C) : -1e9f; }
int32 FMobaGraine::ZoneDe(const FVector2D& P) const { int32 M = 0; double Bd = 1e30; for (int32 i = 0; i < Zones.Num(); ++i) { const double D = FVector2D::DistSquared(Zones[i].C, P); if (D < Bd) { Bd = D; M = i; } } return M; }

void FMobaGraine::PoseEpreuve()
{
	using V = FVector2D; const FLinearColor Or(1, 0.62f, 0.28f), Bleu(0.40f, 0.66f, 1), Vi(0.70f, 0.34f, 1), Vert(0.36f, 0.92f, 0.70f);
	if (Genre == 1)
	{
		constexpr double E = 8533; const V Ce[9] = { V(0, 0), V(-E, -E), V(0, -E), V(E, -E), V(-E, 0), V(E, 0), V(-E, E), V(0, E), V(E, E) }; Zones.SetNum(9);
		for (int32 i = 0; i < 9; ++i) { Zones[i].C = Ce[i]; Zones[i].R = 1900; Zones[i].Rang = i; }
		{   // Le marche : une place ronde autour du Grand Metier
			FZone& Z = Zones[0]; Z.R = 1750; Z.Pave = 0.95f; Z.Jour = 0.735f; Poids(Z, 0, 0, 0, 0, 0, 0, 0.35f, EBio::Foret); FBati B(Z, 11);
			B.Rond(Butte, V(0, -720), V(0, -720), 620, 46); B.Met(TEXT("SM_E_Metier"), V(0, -860), 90, -1, 540, 230); B.Met(TEXT("SM_E_Echoppe0"), V(-1130, -330), 20, -1, 170, 210); B.Met(TEXT("SM_E_Echoppe1"), V(1130, -330), 160, -1, 170, 210); B.Met(TEXT("SM_E_ForgeDons"), V(1080, 520), 205, -1, 190, 170); B.Met(TEXT("SM_E_CoffreR"), V(-1080, 520), -25, -1, 90, 110);
			B.Met(TEXT("SM_E_Echoppe1"), V(-760, 1060), -60, -1, 180, 170); B.Met(TEXT("SM_E_Echoppe0"), V(760, 1060), -120, -1, 180, 170); B.Enceinte({ TEXT("SM_K_Muraille0"), TEXT("SM_K_Muraille1") }, 300, 60, 0);
			for (int32 k = 0; k < 8; ++k) { const float A = PI * (0.125f + k * 0.25f); const V P(FMath::Cos(A) * 1480, FMath::Sin(A) * 1480); B.Met(k & 1 ? TEXT("SM_E_Bannerole1") : TEXT("SM_E_Bannerole0"), P, FMath::RadiansToDegrees(A) + 180, -1, 50); }
			for (const V& P : { V(-470, 180), V(470, 180), V(-470, -470), V(470, -470) }) { B.Met(TEXT("SM_E_Vasque"), P, 0, -1, 50); B.Feu(P, 190, 780, 1.0f, Or, true); } B.Feu(V(0, -760), 420, 1300, 1.5f, FLinearColor(1, 0.78f, 0.45f), false); B.Feu(V(980, 470), 150, 620, 1.1f, FLinearColor(1, 0.55f, 0.16f), true); B.Feu(V(-1000, 480), 150, 560, 0.9f, FLinearColor(0.9f, 0.9f, 1), false); Z.Portes[0] = V(0, 200); Z.Portes[1] = V(0, 200);
		}
		{   // Le Cloitre moussu
			FZone& Z = Zones[1]; Z.Forme = 1; Z.Pave = 0.85f; Z.Jour = 0.30f; Poids(Z, 0, 0, 0, 0, 0, 0, 0.85f, EBio::Foret); FBati B(Z, 21); B.Portes(); B.Enceinte({ TEXT("SM_K_Muraille0"), TEXT("SM_K_Muraille1"), TEXT("SM_K_Muraille1") }, 300, 50); B.Gradins(0.62f);
			B.Rond(Butte, V(0, 0), V(0, 0), 430, 42); B.Rond(Terre, V(0, 0), V(0, 0), 640); B.Met(TEXT("SM_K_AutelMousse"), V(0, 0), 90, -1, 85); B.Feu(V(0, 0), 170, 700, 0.9f, Vert, false);
			for (const V& P : { V(-950, -950), V(-320, -1000), V(-1000, -330), V(950, -950), V(-950, 320), V(330, -1000) }) { B.Deux(H2(P) ? TEXT("SM_K_Colonne0") : TEXT("SM_K_Colonne1"), P, 40, -1, 75); }
			B.Herbes(V(-560, -560), 250, 150, -45); B.Herbes(V(560, -560), 250, 150, 45); Z.Fleurs = { V(0, -1420), V(0, 1420) }; Z.Cardons = { V(-1380, -1250), V(1380, 1250), V(1380, -1250), V(-1380, 1250) };
		}
		{   // La Cour de givre
			FZone& Z = Zones[2]; Z.Forme = 2; Z.Pave = 0.35f; Z.Jour = 0.760f; Poids(Z, 1, 0, 0, 0, 0, 0, 0, EBio::Givre); FBati B(Z, 22); B.Portes(); B.Enceinte({ TEXT("SM_K_Parapet0"), TEXT("SM_K_Parapet1"), TEXT("SM_K_Parapet2") }, 300, 40); B.Gradins(0.5f);
			B.Rond(Gue, V(-260, 60), V(260, -60), 420); B.Deux(TEXT("SM_E_BlocGel"), V(-700, -620), 25, -1, 125, 105); B.Deux(TEXT("SM_E_BlocGel"), V(-520, 700), 100, -1, 110, 120); B.Deux(TEXT("SM_K_Glacon1"), V(0, -1080), 0, -1, 110); B.Deux(TEXT("SM_K_PileGel"), V(-1130, -160), 0, -1, 80); B.Feux(V(-1130, -160), 330, 720, 1.0f, Bleu, true); B.Feu(V(0, 0), 120, 900, 0.6f, Bleu, false);
			B.Herbes(V(-1230, 720), 270, 150, 70); B.Herbes(V(-230, -720), 230, 130, 10); Z.Fleurs = { V(-60, -1480), V(60, 1480) }; Z.Cardons = { V(-1150, -1050), V(1150, 1050) }; Z.Sol = 1;
		}
		{   // Les Piliers d'Ocre : ils tombent
			FZone& Z = Zones[3]; Z.Pave = 0.35f; Z.Jour = 0.60f; Poids(Z, 0, 1, 0, 0, 0, 0, 0, EBio::Sables); FBati B(Z, 23); B.Portes(); B.Enceinte({ TEXT("SM_K_MurSable0"), TEXT("SM_K_MurSable1") }, 310, 160); B.Gradins(0.6f);
			for (const V& P : { V(-880, -560), V(-300, -960), V(-420, -180), V(-900, 420) }) { Z.Piliers.Add(P); Z.Piliers.Add(P * -1); } B.Rond(Butte, V(0, 0), V(0, 0), 260, 38); B.Herbes(V(-1290, -760), 240, 140, 60); B.Herbes(V(130, -1430), 270, 130, 5); Z.Fleurs = { V(-640, 1290), V(640, -1290) }; Z.Cardons = { V(0, 700), V(0, -700) }; Z.Meca = 1; B.Feux(V(-1250, 950), 200, 640, 0.7f, Or, true); B.Deux(TEXT("SM_E_Vasque"), V(-1250, 950), 0, -1, 50);
		}
		{   // L'Etang aux lotus : quatre bassins, une croix de terre
			FZone& Z = Zones[4]; Z.Forme = 3; Z.R = 2050; Z.Pave = 0.15f; Z.Jour = 0.26f; Poids(Z, 0, 0, 0, 0.75f, 0, 0, 0.35f, EBio::Marais); FBati B(Z, 24); B.Portes(); B.Enceinte({ TEXT("SM_K_Haie") }, 300, 40); B.Gradins(0.5f);
			B.Ronds(Profond, V(-760, -560), V(-560, -720), 280); B.Ronds(Profond, V(700, -640), V(560, -520), 250); B.Rond(Gue, V(0, -250), V(0, 250), 210); for (const V& P : { V(-760, -600), V(-560, -700), V(-640, -480), V(700, -620), V(560, -560) }) { B.Deux(H2(P) ? TEXT("SM_K_Nenuphar0") : TEXT("SM_K_Nenuphar1"), P, (float)(P.X * 0.3), -1); } B.Deux(TEXT("SM_K_Lanternes"), V(-250, -520), 90, -1, 50); B.Feux(V(-250, -520), 260, 780, 1.0f, FLinearColor(1, 0.72f, 0.36f), false);
			B.Herbes(V(-1300, 420), 270, 150, 60); B.Herbes(V(-120, -1230), 270, 140, 0); Z.Fleurs = { V(0, 0) }; Z.Cardons = { V(-1180, -560), V(1180, 560) };
		}
		{   // La Forge froide : deux paires de passes et des bouches de feu
			FZone& Z = Zones[5]; Z.Forme = 2; Z.Pave = 0.45f; Z.Jour = 0.764f; Poids(Z, 0, 0, 0, 0, 1, 0, 0, EBio::Cendres); FBati B(Z, 25); B.Portes(); B.Enceinte({ TEXT("SM_K_Muret0"), TEXT("SM_K_Muret0"), TEXT("SM_K_Muret1") }, 300, 30); B.Gradins(0.55f);
			B.Met(TEXT("SM_S_Enclume"), V(0, 0), 90, 260, 130); B.Rond(Butte, V(0, 0), V(0, 0), 300, 44); for (const V& P : { V(-760, -260), V(-420, 760) }) { B.Deux(TEXT("SM_E_Fosse"), P, 30); Z.Laves.Add(P); Z.Laves.Add(P * -1); B.Feux(P, 60, 640, 1.2f, FLinearColor(1, 0.40f, 0.10f), true); } Z.Passes = { V(-1150, -1080), V(1150, 1080), V(1150, -1080), V(-1150, 1080) };
			B.Deux(TEXT("SM_K_Colonne0"), V(-300, -760), 0, -1, 70); B.Herbes(V(-1330, 330), 240, 140, 90); B.Herbes(V(250, -1330), 260, 130, 0); Z.Fleurs = { V(-690, -1230), V(690, 1230) }; Z.Cardons = { V(420, -300), V(-420, 300) }; Z.Meca = 2;
		}
		{   // Le Theatre effiloche : la scene a des trous
			FZone& Z = Zones[6]; Z.Pave = 0.8f; Z.Jour = 0.758f; Poids(Z, 0, 0, 0.85f, 0, 0, 0, 0, EBio::Effiloche); FBati B(Z, 26); B.Portes(); B.Enceinte({ TEXT("SM_K_Muraille0") }, 300, 50); B.Gradins(0.75f);
			B.Ronds(Trou, V(-640, -480), V(-520, -600), 210); B.Ronds(Trou, V(-620, 600), V(-560, 660), 170); for (int32 k = 0; k < 6; ++k) { const float A = k * PI / 3 + PI / 6; const V P = V(FMath::Cos(A), FMath::Sin(A)); B.Met(TEXT("SM_E_RideauT"), P * 1990, FMath::RadiansToDegrees(A) + 180); } B.Deux(TEXT("SM_S_FilsPendus"), V(-330, -330), 30); B.Deux(TEXT("SM_K_Cristal1"), V(-1180, -200), 20, -1, 80); B.Feux(V(-1180, -200), 130, 760, 1.1f, Vi, false); B.Feu(V(0, 0), 320, 1100, 1.0f, FLinearColor(1, 0.80f, 0.60f), false);
			B.Herbes(V(-1180, 900), 250, 140, -40); B.Herbes(V(0, -930), 280, 130, 0); Z.Fleurs = { V(0, 1450), V(0, -1450) }; Z.Cardons = { V(-1250, -850), V(1250, 850) };
		}
		{   // La Lande aux menhirs
			FZone& Z = Zones[7]; Z.Pave = 0.12f; Z.Jour = 0.725f; Poids(Z, 0, 0, 0, 0, 0, 1, 0, EBio::Lande); FBati B(Z, 27); B.Portes(); B.Enceinte({ TEXT("SM_K_Muraille1"), TEXT("SM_K_Haie") }, 300, 50); B.Gradins(0.5f);
			B.Deux(TEXT("SM_E_Menhir0"), V(-520, -420), 30, -1, 95, 75); B.Deux(TEXT("SM_E_Menhir1"), V(-900, 250), 100, -1, 80, 95); B.Deux(TEXT("SM_E_Menhir0"), V(-120, -850), 80, -1, 80, 95); B.Deux(TEXT("SM_E_Menhir1"), V(-1050, -820), 10, -1, 95, 75); B.Rond(Butte, V(0, 0), V(0, 0), 340, 62);
			B.Herbe(V(0, 0), 270, 190, 20); B.Herbes(V(-520, 860), 290, 150, 30); B.Herbes(V(-1330, -280), 240, 150, 80); Z.Fleurs = { V(-350, -1400), V(350, 1400) }; Z.Cardons = { V(-420, 300), V(420, -300) }; B.Feux(V(-900, 250), 120, 560, 0.7f, Bleu, false);
		}
		{   // Le Champ des serments
			FZone& Z = Zones[8]; Z.Forme = 1; Z.Pave = 0.05f; Z.Jour = 0.68f; Poids(Z, 0, 0, 0, 0, 0, 0.35f, 0.05f, EBio::Prairie); FBati B(Z, 28); B.Portes(); B.Enceinte({ TEXT("SM_K_Haie") }, 300, 40); B.Gradins(0.55f);
			B.Rond(Terre, V(-1500, 0), V(1500, 0), 170); B.Deux(TEXT("SM_E_Gerbe"), V(-560, 330), 0, -1, 70); B.Deux(TEXT("SM_E_Gerbe"), V(-380, 440), 60, -1, 70); B.Deux(TEXT("SM_E_Gerbe"), V(-1040, -930), 20, -1, 70); B.Deux(TEXT("SM_K_Charrette"), V(-160, -880), 60, -1, 130, 100); B.Met(TEXT("SM_S_Epouvantail"), V(0, 0), 90, -1, 45);
			B.Herbes(V(-820, -420), 330, 210, 15); B.Herbes(V(-900, 940), 300, 180, -20); B.Herbe(V(0, -420), 240, 130, 0); B.Herbe(V(0, 420), 240, 130, 0); Z.Fleurs = { V(-1450, -1200), V(1450, 1200) }; Z.Cardons = { V(0, 1400), V(0, -1400) }; B.Feux(V(-1250, 60), 160, 600, 0.6f, Or, false);
		}
	}
	else
	{
		Zones.SetNum(1); FZone& Z = Zones[0]; Z.C = V(0, 0); Z.R = 10300; Z.bSauvage = true; FBati B(Z, 31 + Genre); const int32 K = FMath::Clamp((int32)Genre - 10, 0, 3); Z.Pave = 0;
		static const float Jours[4] = { 0.745f, 0.655f, 0.245f, 0.765f }; Z.Jour = Jours[K];
		if (K == 0) { Poids(Z, 0, 0, 0, 0, 0, 0.45f, 0.10f, EBio::Prairie); } else if (K == 1) { Poids(Z, 0, 1, 0, 0, 0, 0, 0, EBio::Sables); } else if (K == 2) { Poids(Z, 0, 0, 0, 0.9f, 0, 0, 0.2f, EBio::Marais); } else { Poids(Z, 0, 0, 0, 0, 0.95f, 0, 0, EBio::Cendres); }
		B.Rond(Pave, V(0, 0), V(0, 0), 420);
		// Quatre machines, une par quartier ; un decor propre a chaque champ
		static const TCHAR* Ma[4] = { TEXT("SM_E_Faucheuse"), TEXT("SM_E_Canon"), TEXT("SM_E_Fontaine"), TEXT("SM_E_Givrier") }; for (int32 q = 0; q < 4; ++q) { const float A = q * PI / 2 + 0.62f + 0.3f * B.H.FRand(); const V P(FMath::Cos(A) * 5600, FMath::Sin(A) * 5600); Z.Piliers.Add(P); B.Met(Ma[K], P, 90, -1, K == 0 ? 160 : 130); B.Rond(Pave, P, P, 260); B.Feu(P + V(0, 150), 200, 760, 0.9f, K == 2 ? Vert : (K == 3 ? Bleu : Or), false); }
		static const TCHAR* De[4][5] = { { TEXT("SM_S_Epouvantail"), TEXT("SM_E_Gerbe"), TEXT("SM_K_Charrette"), TEXT("SM_S_RuineA"), TEXT("SM_E_Gerbe") }, { TEXT("SM_E_Menhir1"), TEXT("SM_K_Stele"), TEXT("SM_S_Ossements"), TEXT("SM_S_RuineA"), TEXT("SM_Carcasse") }, { TEXT("SM_K_Lanternes"), TEXT("SM_K_Stele"), TEXT("SM_S_RuineB"), TEXT("SM_K_Barque"), TEXT("SM_K_Lanternes") }, { TEXT("SM_S_Pics"), TEXT("SM_K_Caisse0"), TEXT("SM_S_RuineA"), TEXT("SM_K_Colonne0"), TEXT("SM_K_Muret1") } };
		for (int32 n = 0, k = 0; n < 34 && k < 400; ++k)
		{
			const float A = B.H.FRandRange(0, 2 * PI), D = 1300 + 8300 * FMath::Sqrt(B.H.FRand()); const V P(FMath::Cos(A) * D, FMath::Sin(A) * D); bool bOk = true; for (const V& Q : Z.Piliers) { bOk &= FVector2D::Distance(P, Q) > 1100; } for (const FMeuble& Q : Z.Meubles) { bOk &= FVector2D::Distance(P, Q.P) > 900; } if (!bOk) { continue; }
			const int32 T = B.H.RandHelper(5); const TCHAR* Mo = De[K][T]; const bool bPlat = FCString::Strstr(Mo, TEXT("Osse")) || FCString::Strstr(Mo, TEXT("Carcasse")); const bool bLong = FCString::Strstr(Mo, TEXT("MurSable")) || FCString::Strstr(Mo, TEXT("Ruine")) || FCString::Strstr(Mo, TEXT("Muret")); const bool bY = FCString::Strstr(Mo, TEXT("SM_K_M")) != nullptr; const float Cap = bLong ? (bY ? 90.f : 0.f) : B.H.FRandRange(0, 360);
			B.Met(Mo, P, Cap, -1, bPlat ? 0 : (bLong ? 155 : 60), bLong ? 60 : -1); if (FCString::Strstr(Mo, TEXT("Lanternes"))) { B.Feu(P, 260, 860, 1.0f, FLinearColor(1, 0.70f, 0.34f), false); } ++n;
		}
	}
	// Un lieu par zone : le monde vivant et le paysage y trouvent les meubles et les cases bouchees
	for (int32 i = 0; i < Zones.Num(); ++i)
	{
		FMobaLieu L; L.Sorte = ELieu::Zone; L.Bio = Zones[i].Bio; L.T = FIntPoint(FMath::FloorToInt32(Zones[i].C.X / 100), FMath::FloorToInt32(Zones[i].C.Y / 100)); L.R = Zones[i].R + 700; Lieux.Add(L); for (V* P : { &Zones[i].Portes[0], &Zones[i].Portes[1] }) { *P += Zones[i].C; }
		for (TArray<V>* A : { &Zones[i].Fleurs, &Zones[i].Cardons, &Zones[i].Piliers, &Zones[i].Laves, &Zones[i].Passes }) { for (V& P : *A) { P += Zones[i].C; } }
		const int32 Kt = FMath::CeilToInt32((L.R + 200) / 100); for (int32 y = (L.T.Y - Kt) >> 5; y <= (L.T.Y + Kt) >> 5; ++y) { for (int32 x = (L.T.X - Kt) >> 5; x <= (L.T.X + Kt) >> 5; ++x) { LieuxDe.FindOrAdd(FIntPoint(x, y)).Add(i); } }
	}
}

void FMobaGraine::PointEpreuve(double X, double Y, FPoint& O) const
{
	const FZone& Z = Zones[ZoneDe(FVector2D(X, Y))]; const FVector2D L(X - Z.C.X, Y - Z.C.Y); const float N1 = Bruit(S + 501, X / 900, Y / 900), N2 = Bruit(S + 502, X / 260, Y / 260), N3 = Bruit(S + 503, X / 2600, Y / 2600);
	O.Neige = Z.Neige; O.Sable = Z.Sable; O.Violet = Z.Violet; O.Marais = Z.Marais; O.Cendre = Z.Cendre; O.Lande = Z.Lande * (Z.bSauvage ? 0.6f + 0.6f * N3 : 1.f); O.Bois = Z.Bois; O.Bio = Z.Bio; O.Dan = 0.4f; O.Tui = ETui::Sol; O.Eau = O.Lac = 0; O.Massif = -1;
	O.H = (Z.bSauvage ? 46 * N3 : 0) + 15 * N1 + 5 * N2; O.Pave = Z.Pave * Lisse(-0.75f, -0.05f, N1 + 0.5f * N2 + (Z.Pave - 0.5f));
	const float D = Bord(Z, L); float Gu = 0, Pr = 0;
	for (const FRond& R : Z.Ronds)
	{
		const float Dr = DistSeg(L, R.A, R.B); switch (R.Q)
		{
		case Butte: O.H += R.K * Lisse(R.R + 190, R.R - 20, Dr); break; case Pave: O.Pave = FMath::Max(O.Pave, 0.95f * Lisse(R.R + 60, R.R - 140, Dr + 90 * N2)); break; case Terre: O.Pave *= Lisse(R.R - 60, R.R + 40, Dr + 60 * N2); break;
		case Profond: Pr = FMath::Max(Pr, Lisse(R.R + 45, R.R - 95, Dr + 26 * N2)); Gu = FMath::Max(Gu, Lisse(R.R + 100, R.R - 20, Dr + 26 * N2)); break; case Gue: Gu = FMath::Max(Gu, Lisse(R.R + 90, R.R - 90, Dr + 50 * N2)); break;
		case Trou: if (Dr + 22 * N2 < R.R) { O.Tui = ETui::Vide; O.bVide = true; } break; case Roche: if (Dr + 40 * N2 < R.R) { O.Tui = ETui::Roche; O.Massif = 1; } break; default: break;
		}
	}
	if (Z.bSauvage)
	{
		// Rochers epars, jamais de couloir ; de l'eau dans le marais, du sable nu dans les dunes
		const float Loin = L.Size(); float Libre = Lisse(900, 1700, Loin); for (const FVector2D& P : Z.Piliers) { Libre = FMath::Min(Libre, Lisse(500, 1000, FVector2D::Distance(P, FVector2D(X, Y)))); }
		const float Ro = Fbm(S + 510, X / 1500, Y / 1500, 3) - (Z.Bio == EBio::Sables ? 0.47f : 0.44f) - (1 - Libre); if (Ro > 0) { O.Tui = ETui::Roche; O.Massif = 1; }
		if (Z.Bio == EBio::Marais) { const float Ea = Fbm(S + 511, X / 2300, Y / 2300, 3); Gu = FMath::Max(Gu, Lisse(0.12f, 0.26f, Ea) * Libre); Pr = FMath::Max(Pr, Lisse(0.40f, 0.50f, Ea) * Libre); }
		const float Bo = D + 700 * N3 + 160 * N1; if (Bo < 0) { O.Tui = ETui::Roche; O.Massif = 1; Gu = Pr = 0; } if (Bo < -1500) { O.Tui = ETui::Vide; O.bVide = true; }
	}
	else
	{
		if (D < 0) { O.Tui = ETui::Paroi; O.Pave = FMath::Max(O.Pave, 0.5f); Gu = Pr = 0; } if (D < -760 + 70 * N1) { O.Tui = ETui::Roche; O.Massif = 1; O.Pave = 0; } if (D < -1450 + 260 * N1 + 90 * N2) { O.Tui = ETui::Vide; O.bVide = true; }
	}
	if (O.H < -6) { O.H = -6 + 0.15f * (O.H + 6); }      // un creux ne passe jamais sous le niveau de l'eau : seules les vraies mares sont mouillees
	if (O.Tui == ETui::Sol && Gu > 0) { O.Eau = Gu; O.Lac = Pr; O.H -= 46 * Lisse(0.15f, 0.85f, Gu); if (Pr > 0.5f) { O.Tui = ETui::Profond; } else if (Gu > 0.55f) { O.Tui = ETui::Eau; } O.Pave *= 1 - Gu; }
}
