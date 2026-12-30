// Interface du battle royale : survivants et toile, grande carte, butin, marchand, chargement et classement.
#include "MobaHUD.h"
#include "MobaArena.h"
#include "MobaCartes.h"
#include "MobaCentral.h"
#include "MobaClient.h"
#include "MobaEnLigne.h"
#include "MobaGameMode.h"
#include "MobaHero.h"
#include "MobaPlayerController.h"
#include "MobaReglages.h"
#include "MobaSurvie.h"
#include "MobaUI.h"
#include "MobaVision.h"
#include "MobaWorld.h"
#include "CanvasItem.h"
#include "Engine/Canvas.h"

using namespace MobaUI;

namespace
{
	const FLinearColor Toile = FLinearColor(0.36f, 0.16f, 0.74f), Blanche(0.92f, 0.94f, 1.f);
	int32 Champion(const FString& N) { return Moba::Heroes().IndexOfByPredicate([&](const FMobaHeroDef& D) { return D.Name == N; }); }
	FString Rang(int32 P) { return P == 1 ? FString(TEXT("1er")) : FString::Printf(TEXT("%de"), P); }
	/** Couleur d'une qualite, eclaircie pour l'ecran. */
	FLinearColor Teinte(int32 R) { return FMath::Lerp(AMobaSurvie::Couleur(R), FLinearColor::White, R == 0 ? 0.f : 0.12f); }
}

void AMobaHUD::Segment(const FVector2D& P, const FVector2D& Q, float E, const FLinearColor& C)
{
	const FVector2f A0(P * S), B0(Q * S), D = (B0 - A0).GetSafeNormal(); if (D.IsZero() || C.A * Al <= 0.002f) { return; } const FVector2f N = FVector2f(-D.Y, D.X) * FMath::Max(1.f, E * S) * 0.5f * (FMath::Abs(D.X) + FMath::Abs(D.Y)); const FVector2f Co[4] = { A0 - N, B0 - N, B0 + N, A0 + N }, Uv[4] = {}; Toile.Quad(nullptr, Co, Uv, A(C, C.A * Al));
}

// ================================================================= Haut de l'ecran
void AMobaHUD::HautRoyale()
{
	const AMobaSurvie* V = G->Survie; const AMobaHero* H = G->PlayerHero; const float X = SW - 400, CY = 15.5f; const FLinearColor Sep = Hex(0x6B5630, 0.8f);
	Tex(TEXT("T_UI_Bandeau"), X, 0, 400, 36, FLinearColor::White);
	Glyph(TEXT("Profil"), X + 48, CY, 19, Gold); Text(FString::FromInt(V->Vivants), X + 64, CY, 19, Ivory, 0, Bold, true);
	Rect(X + 122, 6, 1, 19, Sep); Glyph(TEXT("Swords"), X + 142, CY, 18, Gold); Text(FString::Printf(TEXT("%d/%d"), H->Kills, H->Assists), X + 157, CY, 16, Clair, 0, Body, true);
	// La toile : anneau violet, temps avant qu'elle bouge ou avant qu'elle s'arrete
	const bool bTout = V->ToileT > 9999; const FLinearColor Tc = V->bFerme ? FMath::Lerp(Hex(0xB78BFF), Ivory, 0.5f + 0.5f * FMath::Sin(GetWorld()->GetTimeSeconds() * 6)) : (V->ToileT < 20 ? Hex(0xD9C4FF) : Clair);
	Rect(X + 208, 6, 1, 19, Sep); Ring(X + 228, CY, 9, 1, Hex(0xA06BFF), false); Text(bTout ? FString(TEXT("fin")) : Clock(V->ToileT), X + 243, CY, 16, Tc, 0, Bold, true);
	Rect(X + 308, 6, 1, 19, Sep); Tex(TEXT("T_UI_GClock"), X + 319, CY - 8, 16, 16, Gold); Text(Clock(G->MatchTime), X + 341, CY, 16, Clair, 0, Body, true);

	float FY = HautJournal(); const int32 N = G->KillFeed.Num();
	for (int32 i = FMath::Max(0, N - 4); i < N; ++i)
	{
		const FMobaKillLine& L = G->KillFeed[i]; Al = FMath::Clamp(FMath::Min((9 - L.Age) * 2, L.Age * 6 + 0.1f), 0.f, 1.f); const float R = 11, TW = 92, TX = SW - 10 - TW; const int32 KI = Champion(L.Killer), VI = Champion(L.Victim); const bool bMoi = L.Killer == H->DisplayName || L.Victim == H->DisplayName;
		Pane(TX, FY, TW, 28, 0.85f, bMoi ? 2 : 0); if (KI >= 0) { Round(KI, TX + 16, FY + 14, R, FLinearColor(0, 0, 0, 0)); } else { Ring(TX + 16, FY + 14, 9, 1, Hex(0xA06BFF)); } Glyph(TEXT("Swords"), TX + TW / 2, FY + 14, 14, Gold); if (VI >= 0) { Round(VI, TX + TW - 16, FY + 14, R, FLinearColor(0, 0, 0, 0), true); }
		FY += 33; Al = 1;
	}
}

// ================================================================= Carte de l'ile, petite ou grande
void AMobaHUD::CarteIle(float X, float Y, float C, bool bGrande)
{
	const AMobaSurvie* V = G->Survie; const FMobaCarte& Ca = Moba::Carte(); const AMobaHero* Me = G->PlayerHero; const float K = C / (Ca.Max.X - Ca.Min.X); const float T = G->MatchTime;
	auto To = [&](const FVector2D& P) { return FVector2D(X + (P.X - Ca.Min.X) * K, Y + (P.Y - Ca.Min.Y) * K); };
	auto Dans = [&](const FVector2D& P, float M = 0) { return P.X >= X + M && P.Y >= Y + M && P.X <= X + C - M && P.Y <= Y + C - M; };
	Tex(*Ca.Mini(), X, Y, C, C, FLinearColor::White); Click(X, Y, C, C, EAct::Minimap);
	auto Cercle = [&](const FVector2D& O, float R, float E, const FLinearColor& Cl)
	{
		const FVector2D P = To(O); const float Rp = R * K; if (Rp < 1) { return; } const int32 N = bGrande ? 144 : 96; FVector2D Av(P.X + Rp, P.Y);
		for (int32 i = 1; i <= N; ++i) { const float An = i * 2 * PI / N; const FVector2D Q(P.X + FMath::Cos(An) * Rp, P.Y + FMath::Sin(An) * Rp); if (Dans(Av) && Dans(Q)) { Segment(Av, Q, E, Cl); } Av = Q; }
	};
	// Ce que la toile a deja pris est voile de violet
	if (V->R0 < 33900)
	{
		const FVector2D O = To(V->C0); const float Rp = V->R0 * K, Pas = bGrande ? 4 : 2.5f; const FLinearColor Vo(0.05f, 0.012f, 0.13f, 0.66f);
		for (float y = Y; y < Y + C; y += Pas) { const float H = FMath::Min(Pas, Y + C - y), Dy = y + H / 2 - O.Y, W2 = FMath::Abs(Dy) < Rp ? FMath::Sqrt(Rp * Rp - Dy * Dy) : -1; if (W2 < 0) { Rect(X, y, C, H, Vo); continue; } const float G0 = FMath::Clamp(O.X - W2, X, X + C), D0 = FMath::Clamp(O.X + W2, X, X + C); if (G0 > X) { Rect(X, y, G0 - X, H, Vo); } if (D0 < X + C) { Rect(D0, y, X + C - D0, H, Vo); } }
		Cercle(V->C0, V->R0, bGrande ? 3 : 2, Hex(0xB07CFF));
	}
	if (V->Etape < 6 && V->R1 > 0) { Cercle(V->C1, V->R1, bGrande ? 2 : 1.4f, A(Blanche, 0.9f)); }
	for (const AMobaSurvie::FCroix& Q : V->Repousses) { const int32 R = V->Regions.IndexOfByPredicate([&](const AMobaSurvie::FRegion& Z) { return Z.P.Equals(Q.P); }); Cercle(FVector2D(Q.P), R >= 0 ? V->Regions[R].R : 2500, bGrande ? 3 : 2, A(GoldHi, 0.55f + 0.35f * FMath::Sin(T * 4))); }
	// Trajet des deux porteurs du ciel, au depart
	for (const AMobaSurvie::FPorteur& P : V->Porteurs)
	{
		if (T > P.Duree) { continue; } const FVector2D D(P.B - P.A); for (float k = FMath::Max(0.f, T / P.Duree); k < 1; k += 0.02f) { const FVector2D M = To(FVector2D(P.A) + D * k), Q = To(FVector2D(P.A) + D * FMath::Min(1.f, k + 0.011f)); if (Dans(M) && Dans(Q)) { Segment(M, Q, bGrande ? 2.5f : 1.6f, A(GoldHi, 0.8f)); } }
		const FVector2D M = To(FVector2D(P.A) + D * (T / P.Duree)); if (Dans(M, 4)) { const float R = bGrande ? 7 : 4.5f; Tex(TEXT("T_UI_Disc"), M.X - R - 1.5f, M.Y - R - 1.5f, 2 * R + 3, 2 * R + 3, FLinearColor(0, 0, 0, 0.95f)); Tex(TEXT("T_UI_Disc"), M.X - R, M.Y - R, 2 * R, 2 * R, GoldHi); }
	}
	auto Signal = [&](const TCHAR* N, const FVector& L, float Z, const FLinearColor& Cl) { const FVector2D P = To(FVector2D(L)); if (Dans(P, 3)) { Glyph(N, P.X, P.Y, Z + 3.5f, FLinearColor(0, 0, 0, 0.95f)); Glyph(N, P.X, P.Y, Z, Cl); } };
	auto Point = [&](const FVector& L, float R, const FLinearColor& Cl) { const FVector2D P = To(FVector2D(L)); if (Dans(P, 3)) { Tex(TEXT("T_UI_Disc"), P.X - R - 1, P.Y - R - 1, 2 * R + 2, 2 * R + 2, FLinearColor(0, 0, 0, 0.9f)); Tex(TEXT("T_UI_Disc"), P.X - R, P.Y - R, 2 * R, 2 * R, Cl); } };
	if (bGrande)
	{
		for (const AMobaSurvie::FLieu& E : V->Fontaines) { Signal(TEXT("Plus"), E.P, 13, E.CD > 0 ? Hex(0x4B6B55) : Hex(0x62F08A)); } for (const AMobaSurvie::FLieu& E : V->Tremplins) { Point(E.P, 3, Hex(0x6FC9FF)); }
		for (const AMobaCamp* Cp : G->Camps) { if (Cp && Cp->IsAlive()) { if (Cp->Type == EMobaMonsterType::Boss) { Signal(TEXT("Skull"), Cp->GetActorLocation(), 24, Hex(0xD9BCF0)); } else { Point(Cp->GetActorLocation(), 2.6f, Hex(0xE0A348)); } } }
	}
	else { for (const AMobaCamp* Cp : G->Camps) { if (Cp && Cp->IsAlive() && Cp->Type == EMobaMonsterType::Boss) { Signal(TEXT("Skull"), Cp->GetActorLocation(), 14, Hex(0xD9BCF0)); } } for (const AMobaSurvie::FLieu& E : V->Fontaines) { Point(E.P, 1.6f, E.CD > 0 ? Hex(0x4B6B55) : Hex(0x62F08A)); } }
	for (const AMobaSurvie::FLieu& E : V->Etals) { Signal(TEXT("Pieces"), E.P, bGrande ? 18 : 10, GoldHi); }
	for (const AMobaSurvie::FCoffre& Q : V->Coffres) { if (Q.Sorte == 2 && Q.bLa) { Signal(TEXT("Etoile"), Q.P, bGrande ? 24 : 15, Hex(0xFFB23C)); } } for (const AMobaSurvie::FColis& Q : V->Colis) { const FVector2D P = To(FVector2D(Q.P)); Ring(P.X, P.Y, (bGrande ? 15 : 10) + 3 * FMath::Sin(T * 5), 1, Hex(0xFFB23C), true); Signal(TEXT("Etoile"), Q.P, bGrande ? 18 : 11, Hex(0xFFB23C)); }
	for (const AMobaSurvie::FCroix& Q : V->Croix) { Signal(TEXT("Close"), Q.P, bGrande ? 14 : 8, A(Hex(0xFF6A58), FMath::Clamp(Q.T / 10, 0.f, 1.f))); }
	if (bGrande) { for (const AMobaSurvie::FRegion& R : V->Regions) { const FVector2D P = To(FVector2D(R.P)); Text(R.Nom, P.X, FMath::Max(Y + 14.f, (float)P.Y - R.R * K * 0.62f), 16.5f, V->Dehors(R.P) ? Hex(0xA99BC9) : Ivory, 1, Deco, true); } }
	for (const AMobaUnit* U : G->Units) { if (IsValid(U) && !U->bDead && U->Kind == EMobaKind::Ward && U->Team == EMobaTeam::Blue) { Signal(TEXT("Etoile"), U->GetActorLocation(), 8, Hex(0x7BE08C)); } }
	for (const AMobaHero* U : G->Heroes)
	{
		if (!U || U == Me || U->bDead || !U->bVisibleToEnemy || U->Vol == 1 || U->Vol == 2) { continue; } const FVector2D P = To(FVector2D(U->GetActorLocation())); if (!Dans(P, 5)) { continue; } const float R = bGrande ? 10 : 7; Tex(TEXT("T_UI_Disc"), P.X - R - 1, P.Y - R - 1, 2 * R + 2, 2 * R + 2, RedC); Portrait(U->HeroIdx, P.X, P.Y, R, FLinearColor(0, 0, 0, 0));
	}
	if (!Me) { return; }
	const FVector2D M = To(FVector2D(Me->GetActorLocation())); const AMobaSurvie::FCombattant* Cb = V->Trouve(Me);
	// Hors du prochain cercle : le plus court chemin pour y entrer
	if (!Me->bDead && Me->Vol == 0 && V->Etape < 6 && V->HorsSuivant(Me->GetActorLocation())) { const FVector2D D = (V->C1 - FVector2D(Me->GetActorLocation())); const float L = D.Size() - V->R1; const FVector2D Q = To(FVector2D(Me->GetActorLocation()) + D.GetSafeNormal() * L); const int32 N = FMath::Clamp(FMath::RoundToInt(FVector2D::Distance(M, Q) / 9), 1, 60); for (int32 i = 0; i < N; ++i) { Segment(FMath::Lerp(M, Q, (i + 0.15f) / N), FMath::Lerp(M, Q, (i + 0.65f) / N), bGrande ? 2 : 1.4f, A(Blanche, 0.75f)); } }
	if (Cb && Me->Vol == 2 && Cb->bVers) { const FVector2D P = To(FVector2D(Cb->Vers)); Ring(P.X, P.Y, bGrande ? 11 : 8, 1, GoldHi, true); Segment(M, P, 1.4f, A(GoldHi, 0.7f)); }
	if (Dans(M)) { const float R = bGrande ? 12 : 8.5f; Tex(TEXT("T_UI_Disc"), M.X - R - 2.2f, M.Y - R - 2.2f, 2 * R + 4.4f, 2 * R + 4.4f, FLinearColor(0, 0, 0, 0.95f)); Tex(TEXT("T_UI_Disc"), M.X - R - 1.4f, M.Y - R - 1.4f, 2 * R + 2.8f, 2 * R + 2.8f, Hex(0xF4F0E2)); Portrait(Me->HeroIdx, M.X, M.Y, R, FLinearColor(0, 0, 0, 0), Me->bDead); }
}
/** Mini-carte : la meme place que sur les autres cartes, plus grande tant qu'on est dans les airs. */
void AMobaHUD::MiniIle()
{
	const AMobaHero* H = G->PlayerHero; const float K0 = TailleCarte(); const float K = K0 * (1 + 0.65f * Ease(Key(71), H->Vol == 1 || H->Vol == 2 ? 1 : 0, 5)), C = 304 * K;
	const bool bG = MobaOpt::Oui(EOpt::CarteGauche); const float X = bG ? 6 : SW - C - 6, Y = SH - C - 6;
	Click(X - 9, Y - 9, C + 15, C + 15, EAct::Block); Rect(X, Y, C, C, Hex(0x05070C)); CarteIle(X, Y, C, false);
	if (const APawn* Cam = PC->GetPawn())
	{
		const FMobaCarte& Ca = Moba::Carte(); const float Z = C / (Ca.Max.X - Ca.Min.X), PX = X + (Cam->GetActorLocation().X - Ca.Min.X) * Z, PY = Y + (Cam->GetActorLocation().Y - Ca.Min.Y) * Z, L = FMath::Max(X, PX - 0.5f * Recul() * Z), T = FMath::Max(Y, PY - 0.36f * Recul() * Z), R = FMath::Min(X + C, PX + 0.5f * Recul() * Z), B = FMath::Min(Y + C, PY + 0.36f * Recul() * Z); const FLinearColor Wh(1, 1, 1, 0.8f);
		if (R > L && B > T) { Rect(L, T, R - L, 1.1f, Wh); Rect(L, B - 1.1f, R - L, 1.1f, Wh); Rect(L, T, 1.1f, B - T, Wh); Rect(R - 1.1f, T, 1.1f, B - T, Wh); }
	}
	Tex(TEXT("T_UI_MiniC"), X - 12 * K, Y - 12 * K, C + 18 * K, C + 18 * K, FLinearColor::White);
	// Ou l'on est
	int32 B = -1; float M = 1.15f; const AMobaSurvie* V = G->Survie; for (int32 i = 0; i < V->Regions.Num(); ++i) { const float D = FVector::Dist2D(V->Regions[i].P, H->GetActorLocation()) / FMath::Max(1.f, V->Regions[i].R); if (D < M) { M = D; B = i; } }
	if (B >= 0 && H->Vol != 1) { Text(V->Regions[B].Nom, X + C / 2, Y - 15 - 6 * K, 17, Bone, 1, Deco, true); }
}

// ================================================================= Butin
/** Objets au sol, coffre en cours, dernieres trouvailles, brulure de la toile. */
void AMobaHUD::Butin()
{
	const AMobaSurvie* V = G->Survie; const AMobaHero* H = G->PlayerHero; const AMobaSurvie::FCombattant* C = V->Trouve(H); if (!C) { return; } const FVector Ici = H->GetActorLocation(); const float T = GetWorld()->GetTimeSeconds();
	for (const AMobaSurvie::FSol& O : V->AuSol)
	{
		if (FVector::DistSquared2D(O.P, Ici) > 1500.f * 1500.f || (G->Vision && !G->Vision->Voit(0, O.P))) { continue; }
		const FVector P = Project(O.P + FVector(0, 0, 34 + 5 * FMath::Sin(T * 2.4f + O.P.X))); if (P.Z <= 0) { continue; } const float X = P.X / S, Y = P.Y / S, Z = 27; const bool bU = V->Utile(H, O.B); const FLinearColor Cl = Teinte(O.B.Rar);
		Al = FMath::Clamp(O.T / 4, 0.f, 1.f) * (bU ? 1.f : 0.45f); if (O.B.Rar > 0 && bU) { Tex(TEXT("T_UI_Glow"), X - Z * 1.3f, Y - Z * 1.3f, Z * 2.6f, Z * 2.6f, A(Cl, 0.16f + 0.10f * O.B.Rar)); }
		Rect(X - Z / 2 - 2, Y - Z / 2 - 2, Z + 4, Z + 4, FLinearColor(0, 0, 0, 0.9f)); Tex(*V->Image(H, O.B), X - Z / 2, Y - Z / 2, Z, Z, FLinearColor::White); Cadre(X - Z / 2 - 1, Y - Z / 2 - 1, Z + 2, Z + 2, Cl, 1.6f); Al = 1;
	}
	if (C->Ouvre >= 0 && V->Coffres.IsValidIndex(C->Ouvre) && C->OuvreT > 0.05f)
	{
		static const float Du[3] = { 1, 2, 3 }; const int32 So = V->Coffres[C->Ouvre].Sorte; const float W = 230, Y = SH - 216, F = FMath::Clamp(C->OuvreT / Du[So], 0.f, 1.f); Rect(SW / 2 - W / 2 - 2, Y - 2, W + 4, 10, Hex(0x5B4828)); Bar(SW / 2 - W / 2, Y, W, 6, F, So ? Hex(0xE8A23A) : Hex(0xD9C08A));
	}
	// Dernieres trouvailles, au-dessus de la barre, cote gauche
	float Y = SH - 214; for (int32 i = V->Avis.Num() - 1; i >= 0; --i)
	{
		const AMobaSurvie::FAvis& Q = V->Avis[i]; Al = FMath::Clamp(FMath::Min(Q.Age * 7, (5 - Q.Age) * 1.6f), 0.f, 1.f); const FLinearColor Cl = Q.B.Type == ETrouv::Or || Q.B.Type == ETrouv::Potion ? Bone : Teinte(Q.B.Rar); const float X = 26, W = FMath::Max(190.f, Measure(Q.T, 17, Bold).X + 70);
		Tex(TEXT("T_UI_FadeS"), X, Y - 19, W + 40, 38, FLinearColor(0.002f, 0.003f, 0.006f, 0.86f)); Rect(X, Y - 19, 3, 38, Cl); Tex(*V->Image(H, Q.B), X + 9, Y - 15, 30, 30, FLinearColor::White); Cadre(X + 9, Y - 15, 30, 30, A(Cl, 0.9f)); Text(Q.T, X + 50, Y, 17, FMath::Lerp(Cl, Ivory, 0.45f), 0, Bold, true); Y -= 43;
	}
	if (V->Avis.Num()) { PileG = Y + 24; } Al = 1;
	if (!H->bDead && H->Vol == 0 && V->Dehors(Ici)) { Tex(TEXT("T_UI_Vignette"), 0, 0, SW, SH, Hex(0x7A3CF0, 0.42f + 0.10f * FMath::Sin(T * 4))); Text(TEXT("Dans la toile"), SW / 2, SH * 0.24f, 22, Hex(0xD9C4FF), 1, Deco, true); }
	if (H->bDead && C->bFini) { Text(FString::Printf(TEXT("%s sur %d"), *Rang(C->Place), V->Tous.Num()), SW / 2, SH * 0.42f, 44, Ivory, 1, Deco, true); }
}
/** Les quatre pieces d'equipement, a la place des objets. */
void AMobaHUD::Equipement(float IX, float IY, int32& Survol)
{
	const AMobaSurvie* V = G->Survie; const AMobaHero* H = G->PlayerHero; const AMobaSurvie::FCombattant* C = V->Trouve(H); if (!C) { return; }
	for (int32 i = 0; i < 4; ++i)
	{
		const float X = IX + (i % 3) * 42, Y = IY + (i / 3) * 42, Z = 38; FMobaButin B; B.Type = ETrouv::Arme + i; B.Rar = FMath::Max(0, C->Eq[i]); const bool bA = C->Eq[i] >= 0;
		Rect(X, Y, Z, Z, FLinearColor(0.0028f, 0.0042f, 0.0055f, 0.97f)); if (bA || C->Eq[i] < 0) { Tex(*V->Image(H, B), X, Y, Z, Z, bA ? FLinearColor::White : FLinearColor(0.045f, 0.05f, 0.06f)); } if (bA) { Cadre(X + 1, Y + 1, Z - 2, Z - 2, Teinte(B.Rar), 2.2f); }
		Click(X, Y, Z, Z, EAct::Block); if (Over(X, Y, Z, Z)) { Survol = i; }
	}
}
void AMobaHUD::BulleEquipement(int32 i, float CX, float Bas)
{
	const AMobaSurvie* V = G->Survie; const AMobaHero* H = G->PlayerHero; const AMobaSurvie::FCombattant* C = V->Trouve(H); if (!C) { return; } FMobaButin B; B.Type = ETrouv::Arme + i; B.Rar = FMath::Max(0, C->Eq[i]); static const TCHAR* N[4] = { TEXT("Arme"), TEXT("Armure"), TEXT("Bottes"), TEXT("Talisman") };
	if (C->Eq[i] < 0) { Tooltip(N[i], TEXT("Pas encore trouvé"), FString(), CX, Bas); } else { Tooltip(V->Nom(H, B), AMobaSurvie::Qualite(B.Rar), V->Effet(H, B), CX, Bas); }
}

// ================================================================= Marchand
void AMobaHUD::DrawEtal()
{
	const AMobaSurvie* V = G->Survie; AMobaHero* H = G->PlayerHero; const float Own = Al, W = 1000, HH = 710, X = FMath::RoundToFloat(SW / 2 - W / 2) - 30 * (1 - Own), Y = FMath::RoundToFloat(FMath::Max(16.f, SH * 0.44f - HH / 2)); const FLinearColor Or = Hex(0xE9C878);
	Frame(X, Y, W, HH); Click(X - 4, Y - 4, W + 8, HH + 8, EAct::Block); Text(TEXT("Marchand"), X + 30, Y + 36, 27, GoldHi, 0, Deco, true); Rect(X + 8, Y + 66, W - 16, 1, Hex(0x6B5630, 0.8f));
	{ const FString N = Num(H->Gold); const float L = Measure(N, 22, Bold).X; Tex(TEXT("T_UI_Coin"), X + W - 96 - L, Y + 24, 24, 24, FLinearColor::White); Text(N, X + W - 66 - L, Y + 36, 22, Or, 0, Bold, true); } Signe(TEXT("Close"), X + W - 30, Y + 34, 19, EAct::CloseShop, 0);
	auto Carte = [&](int32 i, float CX, float CY, float CW, float CH)
	{
		FMobaButin B; int32 Cout = 0; FString R; const bool bOk = V->Offre(H, i, B, Cout, R), bMax = B.Rar > 3 || R == TEXT("Au plus haut"); if (bMax) { B.Type = i; B.Rar = 3; } const bool bO = Over(CX, CY, CW, CH); const float E = Ease(Key(1360, i), bO && bOk ? 1 : 0); const bool bConso = i >= 8; const FLinearColor Cl = bConso ? Hex(0x8A7A55) : Teinte(B.Rar);
		Rect(CX, CY, CW, CH, A(Encre, 0.95f)); Tex(TEXT("T_UI_FadeV"), CX, CY + CH * 0.35f, CW, CH * 0.65f, A(Cl, (bOk || bMax ? 0.10f : 0.03f) + 0.12f * E)); Cadre(CX, CY, CW, CH, bOk ? FMath::Lerp(A(Cl, 0.75f), GoldHi, E) : Hex(0x3A3324), bOk ? 1.6f : 1);
		const float Z = 54; const float Lu = bOk || bMax ? 1.f : 0.40f; Tex(*V->Image(H, B), CX + 14, CY + 14, Z, Z, FLinearColor(Lu, Lu, Lu, 1)); Cadre(CX + 13, CY + 13, Z + 2, Z + 2, A(Cl, Lu), 2);
		Tient(V->Nom(H, B), CX + Z + 26, CY + 28, CW - Z - 38, 18, bOk || bMax ? Ivory : Mist, 0, Bold); Text(bConso ? FString(TEXT("Consommable")) : FString(AMobaSurvie::Qualite(B.Rar)), CX + Z + 26, CY + 51, 14, bConso ? Mist : Cl, 0, Bold, true);
		Wrap(V->Effet(H, B), CX + 14, CY + Z + 24, CW - 28, 13.5f, bOk ? Bone : Mist); const float PY = CY + CH - 19;
		if (bMax) { Text(R, CX + CW / 2, PY, 15, Cl, 1, Bold, true); } else { const FString P = FString::FromInt(Cout); const float L = Measure(P, 18, Bold).X; Tex(TEXT("T_UI_Coin"), CX + 14, PY - 9, 18, 18, FLinearColor(Lu, Lu, Lu, 1)); Text(P, CX + 38, PY, 18, H->Gold >= Cout ? Or : Fog, 0, Bold, true); if (!R.IsEmpty()) { Tient(R, CX + CW - 12, PY, CW - 66 - L, 13, Hex(0xC98C84), 2); } }
		if (bOk) { Click(CX, CY, CW, CH, EAct::Etal, i); }
	};
	const float Cw = (W - 60 - 3 * 14) / 4; for (int32 i = 0; i < 8; ++i) { Carte(i, X + 30 + (i % 4) * (Cw + 14), Y + 82 + (i / 4) * 228, Cw, 214); }
	const float Dw = (W - 60 - 14) / 2; for (int32 i = 0; i < 2; ++i) { Carte(8 + i, X + 30 + i * (Dw + 14), Y + 538, Dw, 148); }
}

// ================================================================= Grande carte, chargement, classement
void AMobaHUD::GrandeIle()
{
	const float C = FMath::Min(SH - 150.f, 900.f), X = SW / 2 - C / 2, Y = SH / 2 - C / 2 - 20; Rect(0, 0, SW, SH, FLinearColor(0.001f, 0.0015f, 0.003f, 0.55f)); Frame(X - 12, Y - 12, C + 24, C + 24); Click(X - 12, Y - 12, C + 24, C + 24, EAct::Block); CarteIle(X, Y, C, true);
	const AMobaSurvie* V = G->Survie; const FString T = V->Etape >= 6 ? FString(TEXT("La toile ne laisse plus rien")) : (V->bFerme ? FString::Printf(TEXT("La toile se resserre encore %s"), *Clock(V->ToileT)) : FString::Printf(TEXT("Fermeture %d sur 6 dans %s"), V->Etape + 1, *Clock(V->ToileT)));
	Text(T, SW / 2, Y + C + 36, 20, Hex(0xD9C4FF), 1, Deco, true);
}
void AMobaHUD::ChargeIle()
{
	const float Pc = G->LoadProgress(); Rect(0, 0, SW, SH, FLinearColor::Black); Cover(TEXT("T_UI_Accueil"), 1.06f, Drift * -14, FLinearColor(0.24f, 0.25f, 0.32f, 1)); Tex(TEXT("T_UI_Vignette"), 0, 0, SW, SH, FLinearColor(0, 0, 0, 0.9f)); Embers(18, Hex(0xB07CFF));
	const FMobaProfil& M = FMobaProfil::Moi(); const float W = FMath::Min(SW * 0.235f, (SH - 260) * 340 / 600), HH = W * 600 / 340, C = FMath::Min(HH, SW * 0.36f), Gap = 44, R = 26, Lp = 5 * 58, Tot = W + Gap + C + Gap + Lp, X = SW / 2 - Tot / 2, Y = SH / 2 - HH / 2 + 26;
	Text(Moba::Carte().Nom, SW / 2, Y - 82, 44, GoldHi, 1, Deco, true); Text(TEXT("Cinquante combattants, un seul reste debout"), SW / 2, Y - 40, 19, Bone, 1, Body, true);
	if (G->Roster.Num()) { const int32 h = G->Roster[0]; Tex(TEXT("T_UI_Glow"), X - 60, Y - 40, W + 120, HH + 80, A(Gold, 0.28f)); CarteHero(h, M.Chroma[h], X, Y, W, Moba::Heroes()[h].Name, M.Nom, 1, 1); }
	const float MX = X + W + Gap, MY = Y + (HH - C) / 2; Frame(MX - 8, MY - 8, C + 16, C + 16); Tex(*Moba::Carte().Mini(), MX, MY, C, C, FLinearColor(0.9f, 0.9f, 0.9f, 1));
	const float PX = MX + C + Gap; const int32 Nl = 10; const float PasY = FMath::Min(60.f, HH / Nl), Y1 = Y + (HH - Nl * PasY) / 2;
	for (int32 i = 1; i < FMath::Min(50, G->Roster.Num()); ++i) { const float E = Ease(Key(1840, i), Pc * 1.25f > i / 50.f ? 1 : 0, 6); Al = 0.18f + 0.82f * E; Round(G->Roster[i], PX + ((i - 1) % 5) * 58 + R, Y1 + ((i - 1) / 5) * PasY + R, R * (0.9f + 0.1f * E), FLinearColor(0, 0, 0, 0), E < 0.5f); } Al = 1;
	const float Bw = Tot; Rect(X, Y + HH + 34, Bw, 4, FLinearColor(0, 0, 0, 0.8f)); Rect(X, Y + HH + 34, Bw * Ease(Key(1839), Pc, 5), 4, Hex(0xB07CFF)); Text(FString::Printf(TEXT("%d %%"), FMath::RoundToInt(Pc * 100)), X + Bw, Y + HH + 54, 15, Ivory, 2, Bold, true);
}
/** Classement des cinquante, du premier tombe au dernier debout. */
void AMobaHUD::ClassementIle(float Y)
{
	const AMobaSurvie* V = G->Survie; const AMobaHero* Me = G->PlayerHero; const AMobaSurvie::FCombattant* Moi = V->Trouve(Me); if (!Moi) { return; } const float W = 1180, X = SW / 2 - W / 2, HH = 316; Frame(X, Y, W, HH);
	const TPair<FString, const TCHAR*> L[5] = { { FString::FromInt(Me->Kills), TEXT("éliminations") }, { FString::FromInt(Me->Assists), TEXT("assistances") }, { Num(Moi->Degats), TEXT("dégâts") }, { FString::FromInt(Moi->Coffres), TEXT("coffres ouverts") }, { FString::Printf(TEXT("%d / 20"), V->Puissance(Me)), TEXT("force") } };
	for (int32 i = 0; i < 5; ++i) { const float CX = X + W * (i + 0.5f) / 5; Text(L[i].Key, CX, Y + 36, 30, GoldHi, 1, Bold, true); Text(L[i].Value, CX, Y + 64, 15, Mist, 1, Body, true); if (i) { Rect(X + W * i / 5, Y + 20, 1, 50, Hex(0x6B5630, 0.6f)); } }
	Rect(X + 10, Y + 84, W - 20, 1, Hex(0x6B5630, 0.8f));
	TArray<int32> O; for (int32 i = 0; i < V->Tous.Num(); ++i) { if (V->Tous[i].H.IsValid()) { O.Add(i); } } O.Sort([V](int32 a, int32 b) { const AMobaSurvie::FCombattant &P = V->Tous[a], &Q = V->Tous[b]; const int32 Pa = P.Place > 0 ? P.Place : 0, Pb = Q.Place > 0 ? Q.Place : 0; return Pa != Pb ? Pa < Pb : P.H->Kills > Q.H->Kills; });
	const int32 Nc = 17; const float Pas = (W - 30) / Nc; for (int32 k = 0; k < O.Num(); ++k)
	{
		const AMobaSurvie::FCombattant& C = V->Tous[O[k]]; const AMobaHero* H = C.H.Get(); const float CX = X + 15 + (k % Nc + 0.5f) * Pas, CY = Y + 118 + (k / Nc) * 72; Round(H->HeroIdx, CX, CY, 21, FLinearColor(0, 0, 0, 0), C.Place > 1 && H != Me, H == Me);
		Text(C.Place > 0 ? Rang(C.Place) : FString(TEXT("debout")), CX, CY + 32, 13, H == Me ? GoldHi : (C.Place == 1 ? Hex(0xFFB24A) : Mist), 1, Bold, true); if (H->Kills > 0) { Tex(TEXT("T_UI_Disc"), CX + 9, CY - 24, 17, 17, FLinearColor(0.002f, 0.003f, 0.005f, 0.95f)); Text(FString::FromInt(H->Kills), CX + 17.5f, CY - 15.5f, 12, Hex(0xF0705E), 1, Bold, true); }
	}
}
/** Une seule vie : la partie finie, on rentre. Un serveur prive ramene a son salon, un groupe reste ensemble. */
bool AMobaHUD::EnGroupe() const { const UMobaCentral* C = Co(); return C && C->Groupe.Id && C->Groupe.M.Num() > 1; }
void AMobaHUD::BoutonLobby(float X, float Y, float W, float H)
{
	const UMobaEnLigne* L = UMobaEnLigne::Get(this); const bool bCentral = L && L->PartieDuCentral(), bSalon = L && L->EnPartie() && !bCentral; Button(bSalon ? TEXT("Retour au salon") : TEXT("Retour au lobby"), X, Y, W, H, bSalon || (bCentral && EnGroupe()) ? EAct::Replay : EAct::Leave, 0, true);
}
void AMobaHUD::BoutonsIle(float CX, float Y)
{
	const UMobaEnLigne* L = UMobaEnLigne::Get(this); const bool bCentral = L && L->PartieDuCentral(), bEnsemble = (L && L->EnPartie() && !bCentral) || (bCentral && EnGroupe()); BoutonLobby(CX - 310, Y, 300, 76); if (bEnsemble) { Button(TEXT("Accueil"), CX + 10, Y, 300, 76, EAct::Leave); } else { Button(TEXT("Rejouer"), CX + 10, Y, 300, 76, EAct::Replay); } Al = 1;
}
/** Titre de fin : la place obtenue. */
void AMobaHUD::TitreIle(float CX, float CY, float Z)
{
	const AMobaSurvie::FCombattant* C = G->Survie->Trouve(G->PlayerHero); const int32 P = C && C->Place > 0 ? C->Place : 1; Text(P == 1 ? FString(TEXT("Dernier debout")) : FString::Printf(TEXT("%s sur %d"), *Rang(P), G->Survie->Tous.Num()), CX, CY, Z, P == 1 ? GoldHi : (P <= 10 ? Ivory : Bone), 1, Deco, true);
}
