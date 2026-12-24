// Interface de la Lice : manche et compte a rebours, liste des duos, cartes a choisir, marche, releve, petite carte, classement et chargement.
#include "MobaHUD.h"
#include "MobaArene.h"
#include "MobaCartes.h"
#include "MobaClient.h"
#include "MobaGameMode.h"
#include "MobaHero.h"
#include "MobaPlayerController.h"
#include "MobaReglages.h"
#include "MobaUI.h"
#include "Engine/Canvas.h"
#include "Engine/Texture2D.h"
#include "GameFramework/Pawn.h"

using namespace MobaUI;

namespace
{
	const FLinearColor Braise = Hex(0xFF9A3C), Rosee = Hex(0x6FE8B0), Epine = Hex(0xC08CFF);
	FString RangA(int32 P) { return P == 1 ? FString(TEXT("1er")) : FString::Printf(TEXT("%de"), P); }
	const TCHAR* const Titre[4] = { TEXT("Choisissez une broderie"), TEXT("Choisissez une relique"), TEXT("Choisissez un don de la forge"), TEXT("Votez pour le décret") };
}

// ================================================================= Haut de l'ecran
void AMobaHUD::HautArene()
{
	const AMobaArene* V = G->Arene(); const AMobaHero* H = G->PlayerHero; const AMobaArene::FLutteur* L = V->Trouve(H); if (!L) { return; } const float X = SW - 400, CY = 15.5f; const FLinearColor Sep = Hex(0x6B5630, 0.8f); const float T = GetWorld()->GetTimeSeconds();
	Tex(TEXT("T_UI_Bandeau"), X, 0, 400, 36, FLinearColor::White); Glyph(TEXT("EDuo"), X + 48, CY, 20, Gold); Text(FString::FromInt(V->EnVie()), X + 64, CY, 19, Ivory, 0, Bold, true);
	Rect(X + 122, 6, 1, 19, Sep); Glyph(TEXT("Swords"), X + 142, CY, 18, Gold); Text(FString::Printf(TEXT("%d/%d/%d"), H->Kills, H->Deaths, H->Assists), X + 157, CY, 16, Clair, 0, Body, true);
	Rect(X + 228, 6, 1, 19, Sep); Glyph(TEXT("EFil"), X + 247, CY, 18, V->CouleurDuo(L->Duo)); Text(FString::FromInt(V->Duos[L->Duo].Vie), X + 262, CY, 16, Clair, 0, Bold, true);
	Rect(X + 308, 6, 1, 19, Sep); Tex(TEXT("T_UI_GClock"), X + 319, CY - 8, 16, 16, Gold); Text(Clock(G->MatchTime), X + 341, CY, 16, Clair, 0, Body, true);

	// Au milieu : ou l'on en est, et ce qui vient
	const AMobaArene::FDuel* D = V->DuelDe(*L); const float CX = SW / 2; Tex(TEXT("T_UI_Glow"), CX - 340, -150, 680, 330, FLinearColor(0, 0, 0, 0.92f)); Tex(TEXT("T_UI_Glow"), CX - 340, -150, 680, 330, FLinearColor(0, 0, 0, 0.7f)); const bool bLutte = V->EnCombat(*L);
	const TArray<FString>& Tr = Moba::Lice().Terrain; const FString Ou = bLutte ? (Tr.IsValidIndex(D->Zone - 1) ? Tr[D->Zone - 1] : FString()) : FString(V->Moment == ELice::Marche ? TEXT("Marché") : TEXT("Les autres se battent")); Text(FString::Printf(TEXT("Manche %d  ·  %s"), V->Manche, *Ou), CX, 18, 16, Bone, 1, Body, true);
	if (!bLutte && V->Moment == ELice::Marche) { const int32 R = FMath::CeilToInt(FMath::Max(0.f, V->Reste)); Text(FString::FromInt(R), CX, 50, 40, R <= 5 ? FMath::Lerp(Braise, Ivory, FMath::Frac(V->Reste)) : Ivory, 1, Deco, true); }
	else if (bLutte && V->Moment == ELice::Combat && !D->bFini)
	{
		const float Av = V->FeuT() - D->T; if (Av > 0) { Glyph(TEXT("EFlamme"), CX - 26, 50, 24, Av < 6 ? Braise : Gold); Text(FString::FromInt(FMath::CeilToInt(Av)), CX - 6, 50, 30, Av < 6 ? Braise : Ivory, 0, Deco, true); } else { const float P = 0.5f + 0.5f * FMath::Sin(T * 5); Glyph(TEXT("EFlamme"), CX, 50, 30, FMath::Lerp(Braise, Hex(0xFFE0A0), P)); }
	}
	// En face : les deux adversaires, cette manche ou la prochaine
	if (D)
	{
		const int32 Au = L->Duo == D->A ? D->B : D->A; const FLinearColor C = V->CouleurDuo(Au); for (int32 k = 0; k < 2; ++k) { const AMobaHero* O = V->Tous[Au * 2 + k].H.Get(); if (!O) { continue; } const float PX = CX + (k ? 24 : -24), PY = 96; Round(O->HeroIdx, PX, PY, 19, FLinearColor(0, 0, 0, 0), O->bDead && bLutte); if (bLutte && !O->bDead) { Ring(PX, PY, 22, O->HP / O->Stats.HP, Hex(0xE0523C)); } else { Ring(PX, PY, 21.5f, 1, A(C, 0.8f), true); } if (Over(PX - 19, PY - 19, 38, 38)) { Tooltip(O->DisplayName, FString::Printf(TEXT("%s  ·  %s"), *O->Def().Role, AMobaArene::NomDuo(Au)), O->Def().Passif, PX, 290); } }
		Text(TEXT("contre"), CX - 56, 97, 14, Mist, 2, Body, true); Text(AMobaArene::NomDuo(Au), CX + 56, 97, 15, FMath::Lerp(C, Ivory, 0.35f), 0, Bold, true);
	}
	else if (V->Moment == ELice::Marche || !D) { Text(TEXT("Pas d’adversaire cette manche"), CX, 94, 15, Mist, 1, Body, true); }
	// Le compte avant que les herses tombent
	if (bLutte && V->Moment == ELice::Entree && V->Reste < 3.05f) { const float F = FMath::Frac(V->Reste); Al = FMath::Min(1.f, F * 3 + 0.15f); Text(FString::FromInt(FMath::Max(1, FMath::CeilToInt(V->Reste))), CX, SH * 0.30f, 84 + 26 * F, GoldHi, 1, Deco, true); Al = 1; }
	// Qui a battu qui
	float FY = HautJournal(); const int32 N = G->KillFeed.Num(); for (int32 i = FMath::Max(0, N - 4); i < N; ++i)
	{
		const FMobaKillLine& Q = G->KillFeed[i]; const auto Trouve = [](const FString& S1) { return Moba::Heroes().IndexOfByPredicate([&](const FMobaHeroDef& X1) { return X1.Name == S1; }); }; const int32 KI = Trouve(Q.Killer), VI = Trouve(Q.Victim); bool bIci = false; for (const AMobaHero* X1 : G->Heroes) { bIci |= X1 && X1->DisplayName == Q.Victim && !X1->IsHidden(); } if (!bIci && Q.Killer != H->DisplayName) { continue; }
		Al = FMath::Clamp(FMath::Min((9 - Q.Age) * 2, Q.Age * 6 + 0.1f), 0.f, 1.f); const float TW = 92, TX = SW - 10 - TW; Pane(TX, FY, TW, 28, 0.85f, Q.Killer == H->DisplayName || Q.Victim == H->DisplayName ? 2 : 0); if (KI >= 0) { Round(KI, TX + 16, FY + 14, 11, FLinearColor(0, 0, 0, 0)); } else { Glyph(TEXT("EFlamme"), TX + 16, FY + 14, 18, Braise); } Glyph(TEXT("Swords"), TX + TW / 2, FY + 14, 14, Gold); if (VI >= 0) { Round(VI, TX + TW - 16, FY + 14, 11, FLinearColor(0, 0, 0, 0), true); } FY += 33; Al = 1;
	}
	DuosArene();
}
/** Les huit fils, du plus solide au plus use, le long du bord gauche. */
void AMobaHUD::DuosArene()
{
	const AMobaArene* V = G->Arene(); const AMobaArene::FLutteur* L = V->Trouve(G->PlayerHero); if (!L) { return; } const AMobaArene::FDuel* D = V->DuelDe(*L); const int32 Moi_ = L->Duo, Face = D ? (Moi_ == D->A ? D->B : D->A) : -1;
	TArray<int32> O; for (int32 i = 0; i < V->Duos.Num(); ++i) { O.Add(i); } O.StableSort([V](int32 a, int32 b) { const AMobaArene::FDuo &P = V->Duos[a], &Q = V->Duos[b]; if ((P.Place > 1) != (Q.Place > 1)) { return P.Place <= 1; } if (P.Place > 1) { return P.Place < Q.Place; } return P.Vie != Q.Vie ? P.Vie > Q.Vie : P.Victoires > Q.Victoires; });
	const float RH = 41, W = 158, Y0 = SH * 0.40f - O.Num() * RH / 2; for (int32 k = 0; k < O.Num(); ++k)
	{
		const int32 i = O[k]; const AMobaArene::FDuo& Q = V->Duos[i]; const float Y = Y0 + RH * k, CY = Y + RH / 2; const bool bMoi = i == Moi_, bF = i == Face, bHors = Q.Place > 1; const FLinearColor C = V->CouleurDuo(i); Al = bHors ? 0.5f : 1;
		Tex(TEXT("T_UI_FadeS"), 0, Y + 1, W + 70, RH - 2, bMoi ? Hex(0x8A6A32, 0.62f) : FLinearColor(0.002f, 0.003f, 0.006f, 0.80f)); Rect(0, Y + 1, 4, RH - 2, bHors ? Hex(0x55504A) : C);
		for (int32 j = 0; j < 2; ++j) { const AMobaHero* H = V->Tous[i * 2 + j].H.Get(); if (H) { Round(H->HeroIdx, 25 + j * 31, CY, 15, FLinearColor(0, 0, 0, 0), bHors, bMoi); } }
		if (bHors) { Text(RangA(Q.Place), 82, CY, 15, Mist, 0, Bold, true); } else
		{
			const float F = Ease(Key(2300, i), Q.Vie / 100.f, 3); Text(FString::FromInt(Q.Vie), 80, CY - 5, 17, bMoi ? GoldHi : Ivory, 0, Bold, true); Rect(80, CY + 8, 66, 4, FLinearColor(0, 0, 0, 0.9f)); Rect(80, CY + 8, 66 * F, 4, C);
			if (Q.DerT > 0) { Al = FMath::Min(1.f, Q.DerT); Text(FString::Printf(TEXT("-%d"), Q.Der), 114, CY - 5 - 6 * (1 - FMath::Min(1.f, 5 - Q.DerT)), 16, Hex(0xFF7A62), 0, Bold, true); Al = 1; } else if (Q.Suite > 2) { Glyph(TEXT("EFlamme"), 122, CY - 5, 15, Braise); }
			if (bF) { Glyph(TEXT("Swords"), W + 6, CY, 17, Hex(0xF0705E)); }
		}
		Al = 1; if (Over(0, Y, W + 14, RH)) { const AMobaHero* A1 = V->Tous[i * 2].H.Get(); const AMobaHero* B1 = V->Tous[i * 2 + 1].H.Get(); if (A1 && B1) { Tooltip(AMobaArene::NomDuo(i), FString::Printf(TEXT("%s et %s"), *A1->DisplayName, *B1->DisplayName), FString::Printf(TEXT("%d manches gagnées."), Q.Victoires), 230, CY + 60); } }
	}
}

// ================================================================= Cartes a choisir, marche
void AMobaHUD::OffresArene()
{
	AMobaArene* V = G->Arene(); AMobaHero* H = G->PlayerHero; const AMobaArene::FLutteur* L = V->Trouve(H); if (!L || V->Duos[L->Duo].Place || V->EnCombat(*L) || V->bFinie) { return; } const float CX = SW / 2; const FMobaLice& T = Moba::Lice(); const bool bChoix = L->File.Num() > 0;
	if (!bChoix) { bOffreCache = false; }
	if (V->Moment == ELice::Marche)
	{
		// La barre du marche, juste au-dessus des sorts
		const float W = 166, Gap = 10, BY = SH - 252, X0 = CX - (4 * W + 3 * Gap) / 2; const bool bBout = V->Comptoir(H); int32 Vu = -1; auto Prix = [&](int32 i, const TCHAR* N, int32 P, int32 Arg) { const float X = X0 + i * (W + Gap); const bool bOk = bBout && H->Gold >= P; Simple(FString(), X, BY, W, 44, EAct::EpVeut, Arg, false, bOk); const FString S1 = FString::FromInt(P); const float L1 = Measure(N, 17, Bold).X, L2 = Measure(S1, 16, Bold).X, X1 = X + W / 2 - (L1 + L2 + 32) / 2; Text(N, X1, BY + 22, 17, bOk ? Ivory : Fog, 0, Bold, true); Tex(TEXT("T_UI_Coin"), X1 + L1 + 9, BY + 13, 18, 18, bOk ? FLinearColor::White : FLinearColor(0.35f, 0.35f, 0.35f, 1)); Text(S1, X1 + L1 + 31, BY + 22, 16, bOk ? Hex(0xE9C878) : Fog, 0, Bold, true); if (Over(X, BY, W, 44)) { Vu = i; } };
		Simple(TEXT("Boutique"), X0, BY, W, 44, EAct::OpenShop); Prix(1, TEXT("Forge"), T.PrixForge, EVeut::Forge); Prix(2, TEXT("Relique"), T.PrixRelique, EVeut::Relique); Simple(L->bPret ? TEXT("En attente") : TEXT("Prêt"), X0 + 3 * (W + Gap), BY, W, 44, EAct::EpVeut, EVeut::Pret, !L->bPret && !bChoix);
		if (Vu == 1) { Tooltip(TEXT("Forge"), FString(), TEXT("Un don parmi trois : des statistiques gardées toute la partie."), X0 + W * 1.5f + Gap, BY - 8); } if (Vu == 2) { Tooltip(TEXT("Relique"), FString(), TEXT("Une broderie unique parmi trois, plus forte que les autres."), X0 + W * 2.5f + 2 * Gap, BY - 8); }
	}
	if (!bChoix) { return; } const AMobaArene::FOffre O = L->File[0]; const FLinearColor Pc = O.Sorte == 2 || O.Sorte == 3 ? Gold : FMobaLice::Teinte(O.Palier);
	if (bOffreCache) { Simple(O.Sorte == 3 ? TEXT("Voter") : TEXT("Choisir une carte"), CX - 130, SH - 312, 260, 46, EAct::EpCache, 0, true); return; }
	const float W = 272, HH = 376, Gap = 22, X0 = CX - (3 * W + 2 * Gap) / 2, Y = SH * 0.5f - HH / 2 - 54, E0 = Ease(Key(2310, L->File.Num()), 1, 9); Al = E0;
	Tex(TEXT("T_UI_Glow"), CX - 760, Y - 220, 1520, HH + 440, FLinearColor(0, 0.001f, 0.003f, 0.80f)); Text(Titre[FMath::Min<int32>(O.Sorte, 3)], CX, Y - 40, 28, FMath::Lerp(Pc, GoldHi, 0.45f), 1, Deco, true); if (L->File.Num() > 1) { Text(FString::Printf(TEXT("encore %d"), L->File.Num() - 1), X0 + 3 * W + 2 * Gap, Y - 36, 15, Mist, 2, Body, true); }
	for (int32 i = 0; i < 3; ++i)
	{
		if (O.C[i] < 0) { continue; } const float X = X0 + i * (W + Gap); const bool bO = Over(X, Y, W, HH); const float E = Ease(Key(2320, i), bO ? 1 : 0), YY = Y - 8 * E + 30 * (1 - E0); FString N, Tx, Im; FLinearColor C = Pc; V->Carte(O, i, N, Tx, Im, C);
		if (E > 0) { Tex(TEXT("T_UI_Glow"), X - 70, YY - 60, W + 140, HH + 120, A(C, 0.30f * E)); } Rect(X, YY, W, HH, FLinearColor(0.004f, 0.006f, 0.010f, 0.97f)); Tex(TEXT("T_UI_FadeV"), X, YY, W, HH * 0.62f, A(C, 0.13f + 0.10f * E), 0, 1, 1, 0); Cadre(X, YY, W, HH, FMath::Lerp(A(C, 0.85f), GoldHi, E), 1.6f); Cadre(X + 6, YY + 6, W - 12, HH - 12, Hex(0x6B5630, 0.45f));
		const float Z = 136, IX = X + W / 2 - Z / 2, IY = YY + 26; Rect(IX - 3, IY - 3, Z + 6, Z + 6, FLinearColor(0, 0, 0, 0.9f)); Tex(*Im, IX, IY, Z, Z, FLinearColor::White); Cadre(IX - 2, IY - 2, Z + 4, Z + 4, A(C, 0.95f), 2);
		Tient(N, X + W / 2, YY + 191, W - 30, 22, FMath::Lerp(Ivory, GoldHi, E), 1, Deco); if (O.Sorte < 3) { Text(O.Sorte == 2 ? FString::Printf(TEXT("%s"), FMobaLice::NomPalier(O.P[i])) : FString(FMobaLice::NomPalier(O.Palier)), X + W / 2, YY + 215, 14, FMath::Lerp(C, Ivory, 0.15f), 1, Bold, true); }
		Wrap(Tx, X + 20, YY + 234, W - 40, 15.5f, Bone, true, 1); if (O.Sorte == 3 && L->Vote == O.C[i]) { Cadre(X, YY, W, HH, Teal, 3); } Click(X, Y - 8, W, HH + 8, EAct::EpChoix, i);
		if (O.Sorte < 3) { const float RX = X + W / 2, RY = Y + HH + 28; if (L->Relances > 0) { RoundButton(TEXT("EDe"), RX, RY, 19, EAct::EpRelance, i); } else { Glyph(TEXT("EDe"), RX, RY, 20, Hex(0x55504A)); } }
	}
	if (O.Sorte < 3) { Text(FString::Printf(TEXT("%d relance%s"), L->Relances, L->Relances > 1 ? TEXT("s") : TEXT("")), X0, Y + HH + 28, 15, L->Relances ? Bone : Fog, 0, Body, true); } { const float RX = X0 + 3 * W + 2 * Gap; const bool bO = Over(RX - 84, Y + HH + 12, 90, 32); Text(TEXT("Masquer"), RX, Y + HH + 28, 15, bO ? GoldHi : Mist, 2, Body, true); Click(RX - 84, Y + HH + 12, 90, 32, EAct::EpCache); }
	Al = 1;
}
bool AMobaHUD::ClicArene(EAct Act, int32 Arg)
{
	AMobaEpreuve* V = G ? G->Epreuve.Get() : nullptr; if (!V) { return false; }
	switch (Act) { case EAct::EpChoix: V->Demande(EVeut::Choix, Arg); return true; case EAct::EpRelance: V->Demande(EVeut::Relance, Arg); return true; case EAct::EpVeut: V->Demande(Arg, 0); Son(); return true; case EAct::EpCache: bOffreCache = !bOffreCache; Son(); return true; default: return false; }
}
/** Les broderies portees, a la place des runes. */
void AMobaHUD::BrodArene(float& FX, float FY)
{
	const AMobaArene* V = G->Arene(); const AMobaArene::FLutteur* L = V->Trouve(G->PlayerHero); if (!L) { return; } const FMobaLice& T = Moba::Lice(); const float Z = L->Brod.Num() > 9 ? 25 : 29; int32 Vu = -1; float VX = 0;
	for (int32 i = 0; i < L->Brod.Num(); ++i)
	{
		const FMobaBroderie& B = T.Brod[L->Brod[i]]; Rect(FX - 1, FY - 1, Z + 2, Z + 2, FLinearColor(0, 0, 0, 0.9f)); Tex(*(TEXT("T_UI_E_") + B.Cle), FX, FY, Z, Z, FLinearColor::White); Cadre(FX, FY, Z, Z, FMobaLice::Teinte(B.Palier), 1.6f); if (B.Cumul >= 0 && L->Cumul[i] > 0) { Text(FString::FromInt((int32)L->Cumul[i]), FX + Z - 1, FY + Z - 7, 12.5f, Ivory, 2, Bold, true); }
		if (Over(FX, FY, Z, Z)) { Vu = i; VX = FX + Z / 2; } FX += Z + 5;
	}
	if (const FMobaDecret* D = V->LeDecret()) { Tex(*(TEXT("T_UI_E_") + D->Cle), FX + 4, FY, Z, Z, FLinearColor::White); Cadre(FX + 4, FY, Z, Z, GoldHi, 1.6f); if (Over(FX + 4, FY, Z, Z)) { Tooltip(D->Nom, TEXT("Décret, pour tous les duos"), D->Texte, FX + 4 + Z / 2, FY - 8); } FX += Z + 10; }
	if (Vu >= 0) { const FMobaBroderie& B = T.Brod[L->Brod[Vu]]; Tooltip(B.Nom, FMobaLice::NomPalier(B.Palier), B.Texte, VX, FY - 8); }
}

// ================================================================= Dans l'arene
/** Au-dessus des corps, l'anneau de releve ; et la toile quand elle brule. */
void AMobaHUD::CorpsArene()
{
	const AMobaArene* V = G->Arene(); const AMobaHero* H = G->PlayerHero; const AMobaArene::FLutteur* L = V->Trouve(H); const AMobaArene::FDuel* D = L && V->EnCombat(*L) ? V->DuelDe(*L) : nullptr; if (!D || V->Moment != ELice::Combat) { return; } const float T = GetWorld()->GetTimeSeconds();
	for (int32 Du : { D->A, D->B }) { for (int32 k = 0; k < 2; ++k)
	{
		const AMobaArene::FLutteur& X = V->Tous[Du * 2 + k]; const AMobaHero* O = X.H.Get(); const AMobaHero* E = V->Tous[Du * 2 + 1 - k].H.Get(); if (!O || !O->bDead || O->IsHidden() || !E || E->bDead || D->bFini || (X.bReleve && X.RetourT <= 0)) { continue; } const FVector P = Project(O->GetActorLocation() + FVector(0, 0, 60)); if (P.Z <= 0) { continue; }
		const float PX = P.X / S, PY = P.Y / S; const FLinearColor C = Du == L->Duo ? Hex(0x6FB8FF) : Hex(0xFF7A62); Tex(TEXT("T_UI_Disc"), PX - 21, PY - 21, 42, 42, FLinearColor(0.002f, 0.003f, 0.005f, 0.78f)); Ring(PX, PY, 20, 1, A(C, 0.28f)); if (X.ReleveT > 0.02f) { Ring(PX, PY, 20, FMath::Clamp(X.ReleveT / 3, 0.f, 1.f), C); } if (X.RetourT > 0) { Text(FString::FromInt(FMath::CeilToInt(X.RetourT)), PX, PY, 20, GoldHi, 1, Bold, true); } else { Glyph(TEXT("ECrane"), PX, PY, 22, C); }
	} }
	if (D->bFini) { return; } if (!H->bDead && D->T > V->FeuT() && FVector2D::Distance(FVector2D(H->GetActorLocation()), D->C0) > D->R) { Tex(TEXT("T_UI_Vignette"), 0, 0, SW, SH, Hex(0xFF6A1C, 0.46f + 0.12f * FMath::Sin(T * 6))); Text(TEXT("Revenez dans le cercle"), SW / 2, SH * 0.24f, 22, Hex(0xFFD9A0), 1, Deco, true); }
	if (H->bDead) { const AMobaArene::FLutteur* E = V->Equipier(*L); const bool bVif = E && E->H.IsValid() && !E->H->bDead; Text(TEXT("À terre"), SW / 2, SH * 0.39f, 36, Ivory, 1, Deco, true); Text(!bVif ? TEXT("La manche est perdue") : (L->RetourT > 0 ? TEXT("Votre lanterne vous ramène") : (L->bReleve ? TEXT("Votre équipier finit seul") : TEXT("Votre équipier peut vous relever"))), SW / 2, SH * 0.39f + 38, 18, Bone, 1, Body, true); }
}
void AMobaHUD::MiniArene()
{
	const AMobaEpreuve* V = G->Epreuve; const AMobaArene* Ar = G->Arene(); const AMobaHero* Me = G->PlayerHero; const FMobaGraine::FZone& Z = V->Zone(V->ZoneVue()); const float K = TailleCarte(), C = 304 * K, X = MobaOpt::Oui(EOpt::CarteGauche) ? 6 : SW - C - 6, Y = SH - C - 6;
	const float L = 2 * Z.R + 1300; const FVector2D O = Z.C - FVector2D(L / 2); CarteO[0] = O; CarteL[0] = L; Click(X - 9, Y - 9, C + 15, C + 15, EAct::Block); Rect(X, Y, C, C, Hex(0x05070C)); const double Cote = 25600; const FVector2D U0((O.X + Cote / 2) / Cote, (O.Y + Cote / 2) / Cote), U1 = U0 + FVector2D(L / Cote); Tex(*FString::Printf(TEXT("T_UI_MiniE%d"), V->Genre()), X, Y, C, C, FLinearColor::White, U0.X, U0.Y, U1.X, U1.Y); Click(X, Y, C, C, EAct::Minimap, 0);
	auto To = [&](const FVector2D& P) { return FVector2D(X + (P.X - O.X) / L * C, Y + (P.Y - O.Y) / L * C); }; auto Point = [&](const FVector2D& W, float R, const FLinearColor& Cl) { const FVector2D P = To(W); Tex(TEXT("T_UI_Disc"), P.X - R - 1, P.Y - R - 1, 2 * R + 2, 2 * R + 2, FLinearColor(0, 0, 0, 0.9f)); Tex(TEXT("T_UI_Disc"), P.X - R, P.Y - R, 2 * R, 2 * R, Cl); };
	const AMobaArene::FLutteur* Lu = Ar ? Ar->Trouve(Me) : nullptr; const AMobaArene::FDuel* D = Lu && Ar->EnCombat(*Lu) ? Ar->DuelDe(*Lu) : nullptr;
	if (D) { for (const AMobaArene::FPlante& P : D->Fleurs) { Point(FVector2D(P.P), P.bOuverte ? 4.2f : 2.4f, P.bOuverte ? Rosee : Hex(0x3F6A58)); } for (const AMobaArene::FPlante& P : D->Cardons) { Point(FVector2D(P.P), P.bOuverte ? 3.8f : 2.4f, P.bOuverte ? Epine : Hex(0x4E3F66)); } }
	FVector2D Cc; float R = 0; if (V->Cercle(Cc, R) && R > 5) { const FVector2D P = To(Cc); const float Rr = R / L * C; for (int32 i = 0; i < 48; ++i) { const float A0 = i * 2 * PI / 48, A1 = (i + 1) * 2 * PI / 48; const FVector2D P0 = P + FVector2D(FMath::Cos(A0), FMath::Sin(A0)) * Rr, P1 = P + FVector2D(FMath::Cos(A1), FMath::Sin(A1)) * Rr; if (P0.X > X && P0.X < X + C && P0.Y > Y && P0.Y < Y + C) { Segment(P0, P1, 1.8f, Braise); } } }
	if (G->Nuee()) { SignesNuee(To, FBox2D(FVector2D(X + 5, Y + 5), FVector2D(X + C - 5, Y + C - 5))); }
	for (const AMobaHero* U : G->Heroes) { if (!U || U == Me || U->IsHidden() || (U->bDead && !D)) { continue; } const FVector2D P = To(FVector2D(U->GetActorLocation())); if (P.X < X + 4 || P.Y < Y + 4 || P.X > X + C - 4 || P.Y > Y + C - 4) { continue; } const FLinearColor Cl = U->Team == Me->Team ? BlueC : (D ? RedC : (Ar ? Ar->CouleurDuo(Ar->Trouve(U)->Duo) : RedC)); Tex(TEXT("T_UI_Disc"), P.X - 9.6f, P.Y - 9.6f, 19.2f, 19.2f, FLinearColor(0, 0, 0, 0.95f)); Tex(TEXT("T_UI_Disc"), P.X - 8.8f, P.Y - 8.8f, 17.6f, 17.6f, Cl); Portrait(U->HeroIdx, P.X, P.Y, 7.4f, FLinearColor(0, 0, 0, 0), U->bDead); }
	{ const FVector2D P = To(FVector2D(Me->GetActorLocation())); Tex(TEXT("T_UI_Disc"), P.X - 11.2f, P.Y - 11.2f, 22.4f, 22.4f, FLinearColor(0, 0, 0, 0.95f)); Tex(TEXT("T_UI_Disc"), P.X - 10.4f, P.Y - 10.4f, 20.8f, 20.8f, Hex(0xF4F0E2)); Portrait(Me->HeroIdx, P.X, P.Y, 9, FLinearColor(0, 0, 0, 0), Me->bDead); }
	if (const APawn* Cam = PC->GetPawn()) { const float Q = C / L, PX = X + (Cam->GetActorLocation().X - O.X) * Q, PY = Y + (Cam->GetActorLocation().Y - O.Y) * Q, Lx = FMath::Max(X, PX - 0.5f * Recul() * Q), Tx = FMath::Max(Y, PY - 0.36f * Recul() * Q), Rx = FMath::Min(X + C, PX + 0.5f * Recul() * Q), Bx = FMath::Min(Y + C, PY + 0.36f * Recul() * Q); const FLinearColor Wh(1, 1, 1, 0.5f); if (Rx > Lx && Bx > Tx) { Rect(Lx, Tx, Rx - Lx, 1.1f, Wh); Rect(Lx, Bx - 1.1f, Rx - Lx, 1.1f, Wh); Rect(Lx, Tx, 1.1f, Bx - Tx, Wh); Rect(Rx - 1.1f, Tx, 1.1f, Bx - Tx, Wh); } }
	Tex(TEXT("T_UI_MiniC"), X - 12 * K, Y - 12 * K, C + 18 * K, C + 18 * K, FLinearColor::White);
}

// ================================================================= Classement, fin, chargement
void AMobaHUD::ScoresArene(float Y, bool bGrand)
{
	const AMobaArene* V = G->Arene(); const FMobaLice& T = Moba::Lice(); TArray<int32> O; for (int32 i = 0; i < V->Duos.Num(); ++i) { O.Add(i); } O.StableSort([V](int32 a, int32 b) { const AMobaArene::FDuo &P = V->Duos[a], &Q = V->Duos[b]; const int32 Pa = P.Place, Pb = Q.Place; if (Pa != Pb) { return Pa == 0 ? Pb > 1 : (Pb == 0 ? Pa <= 1 : Pa < Pb); } return P.Vie != Q.Vie ? P.Vie > Q.Vie : P.Victoires > Q.Victoires; });
	const float W = bGrand ? 1300 : 1180, RH = bGrand ? 72 : 40, HH = O.Num() * RH + 16, X = SW / 2 - W / 2, Lc = (W - 190) / 2; Frame(X, Y, W, HH); int32 TipI = -1, TipB = -1; float TX = 0, TY = 0;
	for (int32 k = 0; k < O.Num(); ++k)
	{
		const int32 i = O[k]; const AMobaArene::FDuo& Q = V->Duos[i]; const float RY = Y + 8 + k * RH, CY = RY + RH / 2; const bool bMoi = V->Tous[i * 2].H.Get() == G->PlayerHero || V->Tous[i * 2 + 1].H.Get() == G->PlayerHero, bHors = Q.Place > 1; const FLinearColor C = V->CouleurDuo(i); Rect(X + 10, RY + 1, W - 20, RH - 2, bMoi ? Hex(0x8A6A32, 0.26f) : FLinearColor(1, 1, 1, k & 1 ? 0.010f : 0.022f)); Rect(X + 10, RY + 1, 4, RH - 2, C);
		Text(Q.Place ? RangA(Q.Place) : RangA(k + 1), X + 42, CY, bGrand ? 22 : 18, Q.Place == 1 ? GoldHi : (bHors ? Mist : Ivory), 1, Bold, true); Text(FString::FromInt(Q.Vie), X + 100, CY - (bGrand ? 7 : 5), bGrand ? 20 : 16, bHors ? Fog : Ivory, 1, Bold, true); Rect(X + 72, CY + (bGrand ? 9 : 7), 56, 4, FLinearColor(0, 0, 0, 0.9f)); Rect(X + 72, CY + (bGrand ? 9 : 7), 56 * Q.Vie / 100.f, 4, C);
		for (int32 j = 0; j < 2; ++j)
		{
			const AMobaArene::FLutteur& L = V->Tous[i * 2 + j]; const AMobaHero* H = L.H.Get(); if (!H) { continue; } const float LX = X + 146 + j * (Lc + 14), R = bGrand ? 24 : 16; Round(H->HeroIdx, LX + 26, CY, R, FLinearColor(0, 0, 0, 0), bHors, H->bPlayer); Tient(H->DisplayName, LX + 58, CY - (bGrand ? 17 : 8), 108, bGrand ? 17 : 15, H->bPlayer ? GoldHi : Clair, 0, Bold); const FString Kd = FString::Printf(TEXT("%d / %d / %d"), H->Kills, H->Deaths, H->Assists);
			if (bGrand) { Text(Kd, LX + 58, CY + 3, 15, Bone, 0, Body, true); Text(FString::Printf(TEXT("%s dégâts"), *Num(L.Donne)), LX + 58, CY + 22, 13, Mist, 0, Body, true); } else { Text(Kd, LX + 58, CY + 9, 13, Bone, 0, Body, true); }
			const float Zi = bGrand ? 28 : 22, IX = LX + 176, IY = bGrand ? CY - 31 : CY - 11; for (int32 q = 0; q < 6; ++q) { const int32 It = H->ObjetEn(q); const float QX = IX + q * (Zi + 3); Case(It >= 0 ? FString::Printf(TEXT("T_UI_I%d"), It) : FString(), QX, IY, Zi, FLinearColor::White, false); if (It >= 0 && Over(QX, IY, Zi, Zi)) { TipI = It; TX = QX + Zi / 2; TY = IY - 6; } }
			const int32 Nb = L.Brod.Num(); const float Zb = bGrand ? FMath::Min(26.f, (Lc - 180) / FMath::Max(1, Nb) - 3) : FMath::Min(22.f, (Lc - 180 - 6 * 25 - 10) / FMath::Max(1, Nb) - 2), BX = bGrand ? IX : IX + 6 * 25 + 8, BY = bGrand ? CY + 3 : CY - Zb / 2; for (int32 q = 0; q < Nb; ++q) { const FMobaBroderie& B = T.Brod[L.Brod[q]]; const float QX = BX + q * (Zb + (bGrand ? 3 : 2)); Tex(*(TEXT("T_UI_E_") + B.Cle), QX, BY, Zb, Zb, FLinearColor::White); Cadre(QX, BY, Zb, Zb, FMobaLice::Teinte(B.Palier), 1.3f); if (Over(QX, BY, Zb, Zb)) { TipB = L.Brod[q]; TX = QX + Zb / 2; TY = BY - 6; } }
		}
	}
	if (TipI >= 0) { BulleObjet(TipI, TX, TY, FString()); } if (TipB >= 0) { const FMobaBroderie& B = T.Brod[TipB]; Tooltip(B.Nom, FMobaLice::NomPalier(B.Palier), B.Texte, TX, TY); }
}
void AMobaHUD::TitreArene(float CX, float CY, float Z)
{
	const AMobaArene* V = G->Arene(); const int32 P = FMath::Max(1, V->MaPlace); Text(P == 1 ? FString(TEXT("Dernier fil debout")) : FString::Printf(TEXT("%s sur %d"), *RangA(P), V->Duos.Num()), CX, CY, Z, P == 1 ? GoldHi : (P <= 4 ? Ivory : Bone), 1, Deco, true);
}
/** Seize combattants, deux par deux. */
void AMobaHUD::ChargeArene()
{
	const float Pc = G->LoadProgress(); const AMobaArene* V = G->Arene(); Rect(0, 0, SW, SH, FLinearColor::Black); Cover(TEXT("T_UI_Accueil"), 1.06f, Drift * -14, FLinearColor(0.22f, 0.22f, 0.28f, 1)); Tex(TEXT("T_UI_Vignette"), 0, 0, SW, SH, FLinearColor(0, 0, 0, 0.9f)); Embers(20, Hex(0xFFA040)); Text(Moba::Carte().Nom, SW / 2, 60, 42, GoldHi, 1, Deco, true); Text(TEXT("Huit duos, huit fils : le dernier qui tient l’emporte"), SW / 2, 104, 19, Bone, 1, Body, true);
	const float W = FMath::Min((SW - 160) / 8.9f, (SH - 280) / 2 * 340 / 600), HH = W * 600 / 340, G1 = 4, G2 = (FMath::Min(SW - 120, W * 9.2f) - 8 * W - 4 * G1) / 3, Tot = 8 * W + 4 * G1 + 3 * G2, X0 = SW / 2 - Tot / 2, Y0 = 146;
	for (int32 i = 0; i < FMath::Min(16, G->Roster.Num()); ++i)
	{
		const int32 Du = i / 2, Co = Du % 4, Li = Du / 4, h = G->Roster[i]; const bool bMoi = i == 0; const float E = Ease(Key(1840, i), 1, 3.f + Du * 0.6f), X = X0 + Co * (2 * W + G1 + G2) + (i & 1) * (W + G1), Y = Y0 + Li * (HH + 34) + 30 * (1 - E); Al = E; const FLinearColor C = V ? V->CouleurDuo(Du) : Gold; if (!(i & 1)) { Tex(TEXT("T_UI_Glow"), X - 40, Y - 30, 2 * W + 84, HH + 60, A(C, Du == 0 ? 0.30f : 0.14f)); }
		const FString Np = NomPlace(i); CarteHero(h, G->Gens.IsValidIndex(i) ? G->Gens[i].Chroma : (bMoi ? FMobaProfil::Moi().Chroma[h] : 0), X, Y, W, Moba::Heroes()[h].Name, bMoi ? FMobaProfil::Moi().Nom : Np, bMoi ? 1.f : 0.f, 1);
		if (!(i & 1)) { Rect(X + 4, Y + HH + 5, 2 * W + G1 - 8, 3, A(C, 0.9f)); Text(AMobaArene::NomDuo(V ? V->TeinteDe[Du] : Du), X + W + G1 / 2, Y + HH + 19, 14, FMath::Lerp(C, Ivory, 0.35f), 1, Bold, true); } Al = 1;
	}
	const float BY = SH - 40; Rect(X0, BY, Tot, 4, FLinearColor(0, 0, 0, 0.8f)); Rect(X0, BY, Tot * Ease(Key(1839), Pc, 5), 4, Braise); Text(FString::Printf(TEXT("%d %%"), FMath::RoundToInt(Pc * 100)), X0 + Tot, BY + 18, 15, Ivory, 2, Bold, true);
}