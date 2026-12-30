// Interface de la Nuee : experience et temps en haut, defi en cours, cartes a choisir, armes a la place des objets, coffres, releve, bilan et chargement.
#include "MobaHUD.h"
#include "MobaCartes.h"
#include "MobaClient.h"
#include "MobaGameMode.h"
#include "MobaHero.h"
#include "MobaNuee.h"
#include "MobaPlayerController.h"
#include "MobaReglages.h"
#include "MobaUI.h"
#include "Engine/Canvas.h"
#include "Engine/Texture2D.h"
#include "GameFramework/Pawn.h"
#include "InputCoreTypes.h"

using namespace MobaUI;

namespace
{
	const FLinearColor Braise = Hex(0xFF9A3C), Danger = Hex(0xE0523C), Perle = Hex(0x7FC8FF), Vert = Hex(0x74D88A);
	FString ImE(const FString& Cle) { return TEXT("T_UI_E_") + Cle; }
}

// ================================================================= Haut de l'ecran
void AMobaHUD::HautNuee()
{
	const AMobaNuee* V = G->Nuee(); const AMobaNuee::FJoueur* J = V->Trouve(G->PlayerHero); if (!J) { return; } const float X = SW - 400, CY = 15.5f, CX = SW / 2, T = GetWorld()->GetRealTimeSeconds(); const FLinearColor Sep = Hex(0x6B5630, 0.8f);
	// L'experience, un filet tout en haut
	{ const float F = Ease(Key(2400, V->Niveau), FMath::Clamp(V->XP / FMath::Max(1.f, V->Besoin), 0.f, 1.f), 9); Rect(0, 0, X, 6, FLinearColor(0.001f, 0.0015f, 0.003f, 0.85f)); Rect(0, 0, X * F, 5, Hex(0x3E8FD0)); Rect(0, 0, X * F, 2, Hex(0x9ADCFF, 0.75f)); }
	Tex(TEXT("T_UI_Bandeau"), X, 0, 400, 36, FLinearColor::White); Glyph(TEXT("ECrane"), X + 50, CY, 20, Gold); Text(Num(V->Tues), X + 67, CY, 17, Ivory, 0, Bold, true);
	Rect(X + 152, 6, 1, 19, Sep); Tex(TEXT("T_UI_Coin"), X + 172, CY - 9, 18, 18, FLinearColor::White); Text(Num(J->Or), X + 196, CY, 17, Hex(0xE9C878), 0, Bold, true);
	Rect(X + 292, 6, 1, 19, Sep); Tex(TEXT("T_UI_GClock"), X + 312, CY - 8, 16, 16, Gold); Text(Clock(V->Temps), X + 335, CY, 17, Clair, 0, Body, true);

	// Celui qui mene la nuee
	if (const AMobaBete* B = V->LeBoss())
	{
		const float W = 760, Y = 58, F = FMath::Clamp(B->HP / FMath::Max(1.f, B->Stats.HP), 0.f, 1.f), Late = Ease(Key(2401), F, 2.5f); Tex(TEXT("T_UI_Glow"), CX - W * 0.62f, -110, W * 1.24f, 290, FLinearColor(0, 0, 0, 0.85f)); FString N = B->DisplayName; if (N.Len()) { N[0] = FChar::ToUpper(N[0]); } Text(N, CX, 34, 25, FMath::Lerp(Danger, Ivory, 0.62f), 1, Deco, true);
		Rect(CX - W / 2 - 3, Y - 3, W + 6, 20, Hex(0x5B4828)); Rect(CX - W / 2 - 1, Y - 1, W + 2, 16, FLinearColor(0.001f, 0.0014f, 0.002f, 0.97f)); if (Late > F) { Rect(CX - W / 2, Y, W * Late, 14, Hex(0xE8B48A, 0.85f)); } Rect(CX - W / 2, Y, W * F, 14, B->bInvulnerable ? Hex(0x6A6A72) : Hex(0xB5281E)); Rect(CX - W / 2, Y, W * F, 6, FLinearColor(1, 1, 1, 0.13f)); Rect(CX - 0.5f, Y, 1.5f, 14, FLinearColor(0, 0, 0, 0.75f));
		Text(FString::Printf(TEXT("%d %%"), FMath::CeilToInt(F * 100)), CX, Y + 7, 13, Ivory, 1, Bold, true);
	}
	else if (V->Temps < AMobaNuee::Duree && V->Temps > AMobaNuee::Duree - 60)
	{
		const int32 R = FMath::CeilToInt(AMobaNuee::Duree - V->Temps); Tex(TEXT("T_UI_Glow"), CX - 300, -120, 600, 280, FLinearColor(0, 0, 0, 0.8f)); Text(TEXT("Il arrive dans"), CX, 26, 16, Bone, 1, Body, true); Text(FString::FromInt(R), CX, 60, 40, R <= 10 ? FMath::Lerp(Danger, Ivory, FMath::Frac(AMobaNuee::Duree - V->Temps)) : Ivory, 1, Deco, true);
	}
	// Le defi en cours
	if (V->Defi.Genre >= 0)
	{
		const AMobaNuee::FDefi& D = V->Defi; const AMobaBete* Pr = D.Genre == 1 && V->Foule.IsValidIndex(D.Proie) ? V->Foule[D.Proie].Get() : nullptr; const float Y = 30, W = 250, F = D.Genre == 1 ? (Pr ? 1 - Pr->HP / FMath::Max(1.f, Pr->Stats.HP) : 0.f) : D.Fait / FMath::Max(1.f, D.But); const FString N = D.Genre == 0 ? FString(TEXT("Tenez le cercle")) : D.Genre == 1 ? FString::Printf(TEXT("Abattez %s"), Pr ? *Pr->DisplayName : TEXT("la proie")) : FString::Printf(TEXT("Bobines  %d / %d"), (int32)D.Fait, (int32)D.But);
		const float E = Ease(Key(2402, V->Defi.Genre), 1, 7); Al = E; Tex(TEXT("T_UI_Glow"), CX - 300, -130, 600, 290, FLinearColor(0, 0, 0, 0.82f)); const float L = Measure(N, 18, Deco).X; Glyph(D.Genre == 0 ? TEXT("ECible") : D.Genre == 1 ? TEXT("ECrane") : TEXT("EFil"), CX - L / 2 - 18, Y, 21, GoldHi); Text(N, CX - L / 2, Y, 18, Ivory, 0, Deco, true);
		Rect(CX - W / 2 - 1, Y + 19, W + 2, 7, FLinearColor(0, 0, 0, 0.9f)); Rect(CX - W / 2, Y + 20, W * FMath::Clamp(F, 0.f, 1.f), 5, GoldHi); Text(FString::Printf(TEXT("%d s"), FMath::Max(0, FMath::CeilToInt(D.T))), CX, Y + 40, 14.5f, D.T < 12 ? FMath::Lerp(Braise, Ivory, 0.5f + 0.5f * FMath::Sin(T * 6)) : Mist, 1, Body, true); Al = 1;
	}
}

/** Au bord de l'ecran, une pastille montre ou aller. */
void AMobaHUD::FlecheNuee(const FVector2D& Ou, const TCHAR* Signe_, const FLinearColor& C)
{
	const AMobaNuee* V = G->Nuee(); const FVector P = Project(V->Sol(Ou) + FVector(0, 0, 60)); const float X = P.X / S, Y = P.Y / S; if (P.Z > 0 && X > 40 && X < SW - 40 && Y > 40 && Y < SH - 170) { return; }
	const APawn* Cam = PC->GetPawn(); if (!Cam) { return; } const FVector2D D = (Ou - FVector2D(Cam->GetActorLocation())).GetSafeNormal(); if (D.IsNearlyZero()) { return; } const FVector2D O(SW / 2, SH / 2 - 40); const float Hx = SW / 2 - 70, Hy = SH / 2 - 150, K = FMath::Min(Hx / FMath::Max(0.001f, (float)FMath::Abs(D.X)), Hy / FMath::Max(0.001f, (float)FMath::Abs(D.Y))); const FVector2D Q = O + D * K, N(-D.Y, D.X), Bt = Q + D * 33, B0 = Q + D * 23;
	Tex(TEXT("T_UI_Disc"), Q.X - 21, Q.Y - 21, 42, 42, FLinearColor(0.002f, 0.003f, 0.005f, 0.86f)); Ring(Q.X, Q.Y, 20, 1, A(C, 0.8f)); Glyph(Signe_, Q.X, Q.Y, 22, C); Segment(B0 + N * 9, Bt, 3, C); Segment(B0 - N * 9, Bt, 3, C);
}

// ================================================================= Sur le terrain
void AMobaHUD::CorpsNuee()
{
	const AMobaNuee* V = G->Nuee(); const AMobaHero* H = G->PlayerHero; const AMobaNuee::FJoueur* L = V->Trouve(H); if (!L) { return; }
	for (const AMobaNuee::FJoueur& X : V->Tous)
	{
		const AMobaHero* O = X.H.Get(); if (!O || !O->bDead || X.ContactT > 0 || V->Tous.Num() < 2) { continue; } const FVector P = Project(O->GetActorLocation() + FVector(0, 0, 60)); if (P.Z <= 0) { continue; } const float PX = P.X / S, PY = P.Y / S; const FLinearColor C = Perle;
		Tex(TEXT("T_UI_Disc"), PX - 23, PY - 23, 46, 46, FLinearColor(0.002f, 0.003f, 0.005f, 0.80f)); Ring(PX, PY, 22, 1, A(C, 0.28f)); if (X.ReleveT > 0.02f) { Ring(PX, PY, 22, FMath::Clamp(X.ReleveT / 2.2f, 0.f, 1.f), C); } if (X.RetourT > 0) { Text(FString::FromInt(FMath::CeilToInt(X.RetourT)), PX, PY, 21, GoldHi, 1, Bold, true); } else { Glyph(TEXT("ECrane"), PX, PY, 23, C); } if (O != H) { FlecheNuee(FVector2D(O->GetActorLocation()), TEXT("ECrane"), C); }
	}
	// Une machine se met en marche quand on reste pres d'elle
	if (!H->bDead) { for (const AMobaNuee::FMachine& X : V->Machines)
	{
		if (FVector2D::DistSquared(X.P, FVector2D(H->GetActorLocation())) > 900 * 900 || X.Actif > 0) { continue; } const FVector P = Project(V->Sol(X.P) + FVector(0, 0, 330)); if (P.Z <= 0) { continue; } const float PX = P.X / S, PY = P.Y / S; Tex(TEXT("T_UI_Disc"), PX - 21, PY - 21, 42, 42, FLinearColor(0.002f, 0.003f, 0.005f, 0.80f));
		if (X.CD > 0) { Ring(PX, PY, 20, 1 - X.CD / 75, Hex(0x8E8876, 0.8f)); Text(FString::FromInt(FMath::CeilToInt(X.CD)), PX, PY, 17, Mist, 1, Bold, true); } else { Ring(PX, PY, 20, 1, A(GoldHi, 0.35f)); if (X.Charge > 0.01f) { Ring(PX, PY, 20, FMath::Clamp(X.Charge / 1.1f, 0.f, 1.f), GoldHi); } Glyph(TEXT("Rouage"), PX, PY, 23, GoldHi); }
	} }
	if (!V->bPause && !V->bFinie)
	{
		if (const AMobaBete* B = V->LeBoss()) { FlecheNuee(FVector2D(B->GetActorLocation()), TEXT("ECrane"), Danger); } if (V->Defi.Genre >= 0) { FlecheNuee(V->Defi.P, TEXT("ECible"), GoldHi); }
		for (const AMobaNuee::FRamasse& R : V->Sol_) { if (R.Sorte == AMobaNuee::Coffre && R.Vers < 0) { FlecheNuee(R.P, TEXT("Etoile"), Hex(0xFFD36A)); } }
	}
	if (H->bDead && !V->bFinie)
	{
		const bool bFil = L->ContactT > 0, bAutres = V->Vivants() > 0; Text(TEXT("À terre"), SW / 2, SH * 0.37f, 38, Ivory, 1, Deco, true); Text(bFil ? TEXT("Votre fil de secours vous relève") : bAutres ? TEXT("Un compagnon peut vous relever") : TEXT("La nuée se referme"), SW / 2, SH * 0.37f + 40, 18, Bone, 1, Body, true);
	}
	else if (H->HP < H->Stats.HP * 0.30f && !H->bDead) { const float K = 1 - H->HP / (H->Stats.HP * 0.30f); Tex(TEXT("T_UI_Vignette"), 0, 0, SW, SH, Hex(0xC02418, 0.20f + 0.34f * K + 0.07f * FMath::Sin(GetWorld()->GetRealTimeSeconds() * 6))); }

	// Ce que le coffre vient de donner
	if (L->ButinT > 0 && L->Butin.Num() && !L->Offre.Num())
	{
		const float E = FMath::Clamp(FMath::Min(L->ButinT * 2, (5 - L->ButinT) * 5), 0.f, 1.f), W = 250, X0 = SW / 2 - L->Butin.Num() * W / 2, Y = SH * 0.20f - 14 * (1 - E); Al = E; Tex(TEXT("T_UI_Glow"), X0 - 130, Y - 90, L->Butin.Num() * W + 260, 300, FLinearColor(0, 0.001f, 0.002f, 0.85f));
		for (int32 i = 0; i < L->Butin.Num(); ++i) { FString N, Sous, Tx, Im; FLinearColor C; V->Carte(*L, L->Butin[i], N, Sous, Tx, Im, C); const float CX = X0 + (i + 0.5f) * W; Tex(TEXT("T_UI_Glow"), CX - 90, Y - 48, 180, 180, A(C, 0.32f)); Tex(*Im, CX - 42, Y, 84, 84, FLinearColor::White); Cadre(CX - 43, Y - 1, 86, 86, A(C, 0.95f), 2); Tient(N, CX, Y + 104, W - 16, 19, GoldHi, 1, Deco); Text(Sous, CX, Y + 127, 14.5f, FMath::Lerp(C, Ivory, 0.35f), 1, Bold, true); } Al = 1;
	}
}

// ================================================================= Trois cartes, le temps arrete
void AMobaHUD::CartesNuee()
{
	AMobaNuee* V = G->Nuee(); const AMobaNuee::FJoueur* L = V->Trouve(G->PlayerHero); const float CX = SW / 2; if (!L || V->bFinie) { return; }
	if (!L->Offre.Num()) { Eases.Remove(Key(2410)); if (V->bPause) { Tex(TEXT("T_UI_Glow"), CX - 360, SH * 0.30f - 110, 720, 220, FLinearColor(0, 0, 0, 0.85f)); Text(TEXT("Un compagnon choisit sa carte"), CX, SH * 0.30f, 24, Ivory, 1, Deco, true); } return; }
	const float W = 288, HH = 392, Gap = 24; const int32 N = L->Offre.Num(); const float X0 = CX - (N * W + (N - 1) * Gap) / 2, Y = SH * 0.5f - HH / 2 - 40, E0 = Ease(Key(2410), 1, 9); const bool bPret = E0 > 0.7f; Al = E0;
	Rect(0, 0, SW, SH, FLinearColor(0.001f, 0.0015f, 0.004f, 0.52f)); Tex(TEXT("T_UI_Glow"), CX - 820, Y - 240, 1640, HH + 480, FLinearColor(0, 0.001f, 0.003f, 0.80f)); const FLinearColor Rouge_ = Hex(0xF0705E); Text(L->bPacte ? FString(TEXT("Un pacte, pour toute la partie")) : FString::Printf(TEXT("Niveau %d"), V->Niveau), CX, Y - 46, 34, L->bPacte ? FMath::Lerp(Rouge_, Ivory, 0.4f) : GoldHi, 1, Deco, true); if (L->AChoisir > 0) { Text(FString::Printf(TEXT("encore %d"), L->AChoisir), X0 + N * W + (N - 1) * Gap, Y - 40, 15, Mist, 2, Body, true); }
	int32 Choix = -1; static const FKey Cles[3][3] = { { EKeys::One, EKeys::NumPadOne, EKeys::Ampersand }, { EKeys::Two, EKeys::NumPadTwo, EKeys::E_AccentAigu }, { EKeys::Three, EKeys::NumPadThree, EKeys::Quote } };
	for (int32 i = 0; i < N; ++i)
	{
		const AMobaNuee::FCarteN& Q = L->Offre[i]; FString Nom, Sous, Tx, Im; FLinearColor C; V->Carte(*L, Q, Nom, Sous, Tx, Im, C); const float X = X0 + i * (W + Gap); const bool bO = Over(X, Y, W, HH), bEvo = Q.Sorte == 2; const float E = Ease(Key(2420, i), bO ? 1 : 0), YY = Y - 8 * E + 34 * (1 - E0) * (1 + i * 0.5f);
		if (E > 0 || bEvo) { Tex(TEXT("T_UI_Glow"), X - 74, YY - 64, W + 148, HH + 128, A(C, FMath::Max(0.30f * E, bEvo ? 0.26f + 0.08f * FMath::Sin(GetWorld()->GetRealTimeSeconds() * 3) : 0.f))); } Rect(X, YY, W, HH, FLinearColor(0.004f, 0.006f, 0.010f, 0.97f)); Tex(TEXT("T_UI_FadeV"), X, YY, W, HH * 0.62f, A(C, 0.13f + 0.10f * E), 0, 1, 1, 0); Cadre(X, YY, W, HH, FMath::Lerp(A(C, 0.85f), GoldHi, E), 1.6f); Cadre(X + 6, YY + 6, W - 12, HH - 12, Hex(0x6B5630, 0.45f));
		const float Z = 132, IX = X + W / 2 - Z / 2, IY = YY + 26; Rect(IX - 3, IY - 3, Z + 6, Z + 6, FLinearColor(0, 0, 0, 0.9f)); Tex(*Im, IX, IY, Z, Z, FLinearColor::White); Cadre(IX - 2, IY - 2, Z + 4, Z + 4, A(C, 0.95f), 2);
		if (Q.Sorte < 2) { for (int32 k = 0; k < 5; ++k) { const float PX = X + W / 2 + (k - 2) * 17; Tex(TEXT("T_UI_Disc"), PX - 6, YY + 171, 12, 12, FLinearColor(0, 0, 0, 0.95f)); Tex(TEXT("T_UI_Disc"), PX - 4.5f, YY + 172.5f, 9, 9, k < Q.Niv - 1 ? A(C, 0.55f) : (k == Q.Niv - 1 ? GoldHi : Hex(0x2A2F38))); } }
		Tient(Nom, X + W / 2, YY + 205, W - 30, 23, FMath::Lerp(Ivory, GoldHi, E), 1, Deco); Text(Sous, X + W / 2, YY + 230, 14.5f, FMath::Lerp(C, Ivory, 0.2f), 1, Bold, true); Wrap(Tx, X + 22, YY + 250, W - 44, 16, Bone, true, 1); Text(FString::FromInt(i + 1), X + 20, YY + 22, 15, A(Mist, 0.8f), 1, Bold, true);
		if (bPret) { Click(X, Y - 8, W, HH + 8, EAct::EpChoix, i); for (const FKey& K : Cles[FMath::Min(i, 2)]) { if (PC->WasInputKeyJustPressed(K)) { Choix = i; } } }
	}
	const float BY = Y + HH + 30; if (L->bPacte) { Simple(TEXT("Refuser"), CX - 90, BY, 180, 44, EAct::EpVeut, EVeutN::Refus); }
	else { const FString R = FString::Printf(TEXT("%d relance%s"), L->Relances, L->Relances > 1 ? TEXT("s") : TEXT("")); if (L->Relances > 0) { RoundButton(TEXT("EDe"), CX, BY + 16, 23, EAct::EpRelance, 0); } else { Glyph(TEXT("EDe"), CX, BY + 16, 22, Hex(0x55504A)); } Text(R, CX, BY + 54, 15, L->Relances ? Bone : Fog, 1, Body, true); }
	if (V->PauseT > 18 || V->Tous.Num() > 1) { const float F = FMath::Clamp(1 - V->PauseT / 30, 0.f, 1.f); Rect(CX - 160, Y - 20, 320, 3, FLinearColor(0, 0, 0, 0.8f)); Rect(CX - 160 * F, Y - 20, 320 * F, 3, F < 0.3f ? Braise : Teal); }
	Al = 1; if (Choix >= 0) { V->Demande(EVeutN::Choix, Choix); }
}

// ================================================================= Armes, outils et pactes portes
/** Les armes prennent la place des objets. Deux passages : les images sous la piece de bronze, puis chiffres et bulles. */
void AMobaHUD::ArmesNuee(float IX, float IY, float TX, bool bDessus)
{
	const AMobaNuee* V = G->Nuee(); const AMobaNuee::FJoueur* J = V->Trouve(G->PlayerHero); if (!J) { return; } const FMobaNueeD& T = Moba::Nuee(); const FLinearColor Vide1(0.0028f, 0.0042f, 0.0055f, 0.97f);
	for (int32 i = 0; i < 6; ++i)
	{
		const float X = IX + (i % 3) * 42, Y = IY + (i / 3) * 42, Z = 38; if (!bDessus) { Rect(X, Y, Z, Z, Vide1); } if (!J->Armes.IsValidIndex(i)) { continue; } const AMobaNuee::FArme& A = J->Armes[i]; const FMobaArmeN& D = A.bEvo ? T.Evolutions[T.Armes[A.I].Evo] : T.Armes[A.I];
		if (!bDessus)
		{
			Tex(*ImE(D.Cle), X, Y, Z, Z, FLinearColor::White); const float R = D.Recharge[FMath::Clamp(A.Niv - 1, 0, 4)] / FMath::Max(0.2f, 1 + J->V[EBon::Hate]); if (A.CD > 0.05f && R > 0.7f) { if (UTexture2D* M = Image(TEXT("T_UI_Mask"))) { Pie(M->GetResource(), X, Y, Z, 1 - FMath::Clamp(A.CD / R, 0.f, 1.f), 1, FLinearColor(0.001f, 0.002f, 0.005f, 0.66f)); } } continue;
		}
		if (A.bEvo) { Cadre(X, Y, Z, Z, GoldHi, 2); } else { for (int32 k = 0; k < 5; ++k) { Rect(X + 3 + k * 6.6f, Y + Z - 5, 5.4f, 3, k < A.Niv ? Hex(0xF2C45E) : FLinearColor(0, 0, 0, 0.8f)); } }
		if (Over(X, Y, Z, Z)) { FString Tx = D.Texte; if (!A.bEvo && T.Armes[A.I].Passif >= 0) { Tx += FString::Printf(TEXT(" Au niveau 5, avec %s : %s."), *T.Passifs[T.Armes[A.I].Passif].Nom, *T.Evolutions[T.Armes[A.I].Evo].Nom); } Tx += FString::Printf(TEXT(" %s dégâts depuis le début."), *Num(A.Donne)); Tooltip(D.Nom, A.bEvo ? FString(TEXT("Arme évoluée")) : FString::Printf(TEXT("Arme, niveau %d"), A.Niv), Tx, X + Z / 2, IY - 19); }
	}
	// Relances et fils de secours
	const struct { const TCHAR* G; int32 N; const TCHAR* T; const TCHAR* D; } Q[2] = { { TEXT("EDe"), J->Relances, TEXT("Relances"), TEXT("De quoi tirer trois autres cartes.") }, { TEXT("EFil"), J->Vies, TEXT("Fils de secours"), TEXT("Chacun vous relève une fois quand vous tombez.") } };
	for (int32 k = 0; k < 2; ++k) { const float Y = IY + k * 42; if (!bDessus) { Rect(TX, Y, 32, 38, Vide1); Glyph(Q[k].G, TX + 16, Y + 15, 21, Q[k].N ? Hex(0xD9B871) : Hex(0x3C3A34)); continue; } Text(FString::FromInt(Q[k].N), TX + 28, Y + 30, 13, Q[k].N ? Ivory : Fog, 2, Bold, true); if (Over(TX, Y, 32, 38)) { Tooltip(Q[k].T, FString(), Q[k].D, TX + 16, IY - 19); } }
}
/** Outils et pactes, en petit au-dessus des sorts ; puis les faveurs ramassees. */
void AMobaHUD::OutilsNuee(float& FX, float FY)
{
	const AMobaNuee* V = G->Nuee(); const AMobaNuee::FJoueur* J = V->Trouve(G->PlayerHero); if (!J) { return; } const FMobaNueeD& T = Moba::Nuee(); const float Z = 29; const FMobaBonusN* Vu = nullptr; FString Sous; float VX = 0;
	for (const AMobaNuee::FPassif& P : J->Passifs) { const FMobaBonusN& B = T.Passifs[P.I]; Rect(FX - 1, FY - 1, Z + 2, Z + 2, FLinearColor(0, 0, 0, 0.9f)); Tex(*ImE(B.Cle), FX, FY, Z, Z, FLinearColor::White); Cadre(FX, FY, Z, Z, P.Niv >= 5 ? GoldHi : Hex(0x5E8C66), 1.4f); Text(FString::FromInt(P.Niv), FX + Z - 2, FY + Z - 7, 12.5f, Ivory, 2, Bold, true); if (Over(FX, FY, Z, Z)) { Vu = &B; Sous = FString::Printf(TEXT("Outil, niveau %d"), P.Niv); VX = FX + Z / 2; } FX += Z + 5; }
	for (int16 P : J->Pactes) { const FMobaBonusN& B = T.Pactes[P]; Rect(FX - 1, FY - 1, Z + 2, Z + 2, FLinearColor(0, 0, 0, 0.9f)); Tex(*ImE(B.Cle), FX, FY, Z, Z, FLinearColor::White); Cadre(FX, FY, Z, Z, Hex(0xE0523C), 1.4f); if (Over(FX, FY, Z, Z)) { Vu = &B; Sous = TEXT("Pacte"); VX = FX + Z / 2; } FX += Z + 5; }
	for (int32 k = 0; k < FMath::Min(4, T.Faveurs.Num()); ++k) { if (J->Faveur[k] <= 0) { continue; } const FMobaBonusN& B = T.Faveurs[k]; Tex(TEXT("T_UI_Glow"), FX - 14, FY - 14, Z + 28, Z + 28, A(GoldHi, 0.35f)); Tex(*ImE(B.Cle), FX, FY, Z, Z, FLinearColor::White); Cadre(FX, FY, Z, Z, GoldHi, 1.8f); Text(FString::FromInt(FMath::CeilToInt(J->Faveur[k])), FX + Z / 2, FY + Z / 2, 16, Ivory, 1, Bold, true); if (Over(FX, FY, Z, Z)) { Vu = &B; Sous = TEXT("Faveur"); VX = FX + Z / 2; } FX += Z + 5; }
	if (Vu) { Tooltip(Vu->Nom, Sous, Vu->Texte, VX, FY - 8); }
}
/** Petite carte : seulement ce qui compte. */
void AMobaHUD::SignesNuee(TFunctionRef<FVector2D(const FVector2D&)> To, const FBox2D& Bord)
{
	const AMobaNuee* V = G->Nuee(); auto Signe_ = [&](const TCHAR* N, const FVector2D& W, float Z, const FLinearColor& C) { const FVector2D P = To(W); if (!Bord.IsInside(P)) { return; } Glyph(N, P.X, P.Y, Z + 3, FLinearColor(0, 0, 0, 0.95f)); Glyph(N, P.X, P.Y, Z, C); };
	for (const AMobaNuee::FMachine& X : V->Machines) { Signe_(TEXT("Rouage"), X.P, 13, X.CD > 0 && X.Actif <= 0 ? Hex(0x6E6A5E) : GoldHi); }
	for (const AMobaNuee::FRamasse& R : V->Sol_) { if (R.Sorte == AMobaNuee::Coffre) { Signe_(TEXT("Etoile"), R.P, 15, Hex(0xFFD36A)); } else if (R.Sorte == AMobaNuee::Soin) { Signe_(TEXT("TCoeur"), R.P, 11, Vert); } else if (R.Sorte == AMobaNuee::Bobine) { const FVector2D P = To(R.P); Tex(TEXT("T_UI_Disc"), P.X - 2.6f, P.Y - 2.6f, 5.2f, 5.2f, GoldHi); } }
	for (const AMobaBete* B : V->Foule) { if (!B || !B->bLa || B->bDead || !B->Grade) { continue; } const FVector2D W(B->GetActorLocation()); if (B->Grade == 3) { Signe_(TEXT("ECrane"), W, 22, Danger); } else { const FVector2D P = To(W); if (Bord.IsInside(P)) { const float R = B->Grade == 2 ? 4.6f : 3.2f; Tex(TEXT("T_UI_Disc"), P.X - R - 1, P.Y - R - 1, 2 * R + 2, 2 * R + 2, FLinearColor(0, 0, 0, 0.9f)); Tex(TEXT("T_UI_Disc"), P.X - R, P.Y - R, 2 * R, 2 * R, Danger); } } }
	if (V->Defi.Genre >= 0) { Signe_(TEXT("ECible"), V->Defi.P, 18, GoldHi); }
}

// ================================================================= Bilan et chargement
/** Qui a fait quoi, arme par arme. */
void AMobaHUD::ScoresNuee(float Y)
{
	const AMobaNuee* V = G->Nuee(); const FMobaNueeD& T = Moba::Nuee(); const int32 N = V->Tous.Num(); const float W = 1180, RH = 104, HH = N * RH + 14, X = SW / 2 - W / 2; Frame(X, Y, W, HH); float Mx = 1; for (const AMobaNuee::FJoueur& J : V->Tous) { for (const AMobaNuee::FArme& A : J.Armes) { Mx = FMath::Max(Mx, A.Donne); } }
	FString Ti, So, Te; float VX = 0, VY = 0;
	for (int32 k = 0; k < N; ++k)
	{
		const AMobaNuee::FJoueur& J = V->Tous[k]; const AMobaHero* H = J.H.Get(); if (!H) { continue; } const float RY = Y + 7 + k * RH, CY = RY + RH / 2; Rect(X + 10, RY + 1, W - 20, RH - 2, H->bPlayer ? Hex(0x8A6A32, 0.20f) : FLinearColor(1, 1, 1, k & 1 ? 0.010f : 0.022f)); Round(H->HeroIdx, X + 58, CY, 34, FLinearColor(0, 0, 0, 0), H->bDead, H->bPlayer);
		const FString Qui = H->bPlayer ? FMobaProfil::Moi().Nom : (H->Personne.IsEmpty() ? H->DisplayName : H->Personne); Tient(Qui, X + 106, CY - 26, 190, 20, H->bPlayer ? GoldHi : Ivory, 0, Deco); Text(FString::Printf(TEXT("%s dégâts"), *Num(J.Donne)), X + 106, CY, 16, Clair, 0, Bold, true);
		Glyph(TEXT("ECrane"), X + 114, CY + 27, 16, Gold); Text(Num(J.Tues), X + 126, CY + 27, 15, Bone, 0, Body, true); Tex(TEXT("T_UI_Coin"), X + 194, CY + 19, 16, 16, FLinearColor::White); Text(Num(J.Or), X + 215, CY + 27, 15, Hex(0xE9C878), 0, Body, true);
		for (int32 i = 0; i < J.Armes.Num(); ++i)
		{
			const AMobaNuee::FArme& A = J.Armes[i]; const FMobaArmeN& D = A.bEvo ? T.Evolutions[T.Armes[A.I].Evo] : T.Armes[A.I]; const float Z = 46, AX = X + 318 + i * 88, AY = CY - 42; Rect(AX - 1, AY - 1, Z + 2, Z + 2, FLinearColor(0, 0, 0, 0.9f)); Tex(*ImE(D.Cle), AX, AY, Z, Z, FLinearColor::White); Cadre(AX, AY, Z, Z, A.bEvo ? GoldHi : Hex(0x6B5630), A.bEvo ? 2 : 1); Text(Num(A.Donne), AX + Z / 2, AY + Z + 13, 14, Ivory, 1, Bold, true); Rect(AX - 8, AY + Z + 24, Z + 16, 4, FLinearColor(0, 0, 0, 0.9f)); Rect(AX - 8, AY + Z + 24, (Z + 16) * A.Donne / Mx, 4, A.bEvo ? GoldHi : Perle);
			if (Over(AX, AY, Z, Z)) { Ti = D.Nom; So = A.bEvo ? FString(TEXT("Arme évoluée")) : FString::Printf(TEXT("Arme, niveau %d"), A.Niv); Te = D.Texte; VX = AX + Z / 2; VY = AY - 6; }
		}
		int32 n = 0; auto Petit = [&](const FMobaBonusN& B, const FString& S1, const FLinearColor& C) { const float Z = 30, PX = X + 868 + (n % 9) * 33, PY = CY - 33 + (n / 9) * 34; Tex(*ImE(B.Cle), PX, PY, Z, Z, FLinearColor::White); Cadre(PX, PY, Z, Z, C, 1.2f); if (Over(PX, PY, Z, Z)) { Ti = B.Nom; So = S1; Te = B.Texte; VX = PX + Z / 2; VY = PY - 6; } ++n; };
		for (const AMobaNuee::FPassif& P : J.Passifs) { Petit(T.Passifs[P.I], FString::Printf(TEXT("Outil, niveau %d"), P.Niv), P.Niv >= 5 ? GoldHi : Hex(0x5E8C66)); } n = FMath::Max(n, 9); for (int16 P : J.Pactes) { Petit(T.Pactes[P], TEXT("Pacte"), Hex(0xE0523C)); }
	}
	if (Ti.Len()) { Tooltip(Ti, So, Te, VX, VY); }
}
void AMobaHUD::ChargeNuee()
{
	const float Pc = G->LoadProgress(), CX = SW / 2; const AMobaNuee* V = G->Nuee(); const FMobaNueeD& T = Moba::Nuee(); const int32 Te = V ? V->Terre : AMobaNuee::TerreChoisie; const FMobaTerreN& Q = T.Terres[FMath::Clamp(Te, 0, T.Terres.Num() - 1)];
	Rect(0, 0, SW, SH, FLinearColor::Black); Cover(FString::Printf(TEXT("T_UI_NT%d"), Te), 1.10f, Drift * -18, FLinearColor(0.34f, 0.34f, 0.40f, 1)); Tex(TEXT("T_UI_Vignette"), 0, 0, SW, SH, FLinearColor(0, 0, 0, 0.95f)); Tex(TEXT("T_UI_FadeV"), 0, 0, SW, 230, FLinearColor(0, 0, 0, 0.75f), 0, 1, 1, 0); Embers(26, Hex(0xFFA040)); Text(Q.Nom, CX, 66, 46, GoldHi, 1, Deco, true); Text(Q.Texte, CX, 114, 19, Bone, 1, Body, true);
	const int32 N = FMath::Clamp(G->Roster.Num(), 1, 4); const float Gap = 44, W = FMath::Min(360.f, (SW - 260 - (N - 1) * Gap) / N), HH = W * 600 / 340, X0 = CX - (N * W + (N - 1) * Gap) / 2, Y = SH / 2 - HH / 2 + 36;
	for (int32 i = 0; i < N && i < G->Roster.Num(); ++i) { const int32 h = G->Roster[i]; const bool bMoi = i == 0; const float E = Ease(Key(2430, i), 1, 3.2f + i); Al = E; const float X = X0 + i * (W + Gap), YY = Y + 34 * (1 - E); Tex(TEXT("T_UI_Glow"), X - 60, YY - 50, W + 120, HH + 100, A(bMoi ? Gold : BlueC, bMoi ? 0.30f : 0.16f)); const FString Np = NomPlace(i); CarteHero(h, G->Gens.IsValidIndex(i) ? G->Gens[i].Chroma : (bMoi ? FMobaProfil::Moi().Chroma[h] : 0), X, YY, W, Moba::Heroes()[h].Name, bMoi ? FMobaProfil::Moi().Nom : (Np.IsEmpty() ? FString(TEXT("Compagnon")) : Np), bMoi ? 1.f : 0.f, 1); Al = 1; }
	const float L = 760, BY = SH - 46; Rect(CX - L / 2, BY, L, 4, FLinearColor(0, 0, 0, 0.8f)); Rect(CX - L / 2, BY, L * Ease(Key(2439), Pc, 5), 4, Braise); Text(FString::Printf(TEXT("%d %%"), FMath::RoundToInt(Pc * 100)), CX, BY + 20, 15, Ivory, 1, Bold, true);
}

// ================================================================= Avant la partie : la terre, les compagnons, l'atelier
void AMobaHUD::SalonNuee(bool bCherche)
{
	FMobaProfil& M = FMobaProfil::Moi(); const FMobaNueeD& T = Moba::Nuee(); const float CX = SW / 2, Y0 = SH / 2 - 540; const int32 Nt = FMath::Min(4, T.Terres.Num()); const float Gap = 24, W = FMath::Min(410.f, (SW - 120 - 3 * Gap) / 4), IH = W * 9 / 16, HH = IH + 118, X0 = CX - (Nt * W + (Nt - 1) * Gap) / 2, Y = Y0 + 206;
	for (int32 i = 0; i < Nt; ++i)
	{
		const FMobaTerreN& Q = T.Terres[i]; const float X = X0 + i * (W + Gap); const bool bS = M.TerreN == i, bO = !bCherche && Over(X, Y, W, HH); const float E = Ease(Key(2450, i), bS ? 1 : (bO ? 0.5f : 0), 11), L = (bCherche && !bS ? 0.34f : 0.58f) + 0.42f * E;
		if (E > 0) { Tex(TEXT("T_UI_Glow"), X - 70, Y - 60, W + 140, HH + 120, A(bS ? Teal : Gold, 0.24f * E)); } Rect(X, Y, W, HH, A(Encre, 0.97f)); Remplit(FString::Printf(TEXT("T_UI_NT%d"), i), 0, X, Y, W, IH, FLinearColor(L, L, L, 1), 16.f / 9, 0.5f, 0.5f, 1 + 0.05f * E); Tex(TEXT("T_UI_FadeV"), X, Y + IH * 0.5f, W, IH * 0.5f, A(Encre, 0.97f));
		Tient(Q.Nom, X + W / 2, Y + IH + 6, W - 30, 25, FMath::Lerp(Bone, GoldHi, E), 1, Deco); Wrap(Q.Texte, X + 24, Y + IH + 26, W - 48, 15.5f, FMath::Lerp(Mist, Ivory, E), true, 1);
		// Ce qu'on y a deja fait
		const float RY = Y + HH - 20; if (M.NueeG[i] > 0) { const FString R = FString::Printf(TEXT("Vaincue : %s"), M.NueeG[i] == 1 ? TEXT("Débutants") : M.NueeG[i] == 2 ? TEXT("Intermédiaires") : TEXT("Experts")); const float RW = Measure(R, 15, Bold).X; Glyph(TEXT("Trophee"), X + W / 2 - RW / 2 - 8, RY, 17, GoldHi); Text(R, X + W / 2 - RW / 2 + 8, RY, 15, GoldHi, 0, Bold, true); } else { Text(M.NueeT[i] > 0 ? FString::Printf(TEXT("Meilleur temps : %s"), *Clock(M.NueeT[i])) : FString(TEXT("Jamais tentée")), X + W / 2, RY, 15, Mist, 1, Body, true); }
		Cadre(X, Y, W, HH, bS ? Teal : FMath::Lerp(Hex(0x6B5630), GoldHi, E), bS ? 3 : 1); if (!bCherche) { Click(X, Y, W, HH, EAct::NuTerre, i); }
	}
	auto Bouton = [&](const FString& Nom, float X, float BY, float BW, bool bS, EAct Ac, int32 Arg) { const bool bO = !bCherche && Over(X, BY, BW, 50); Rect(X, BY, BW, 50, A(Encre, 0.92f)); if (bS) { Tex(TEXT("T_UI_FadeV"), X, BY, BW, 50, A(Teal, 0.30f)); } Cadre(X, BY, BW, 50, bS ? Teal : (bO ? GoldHi : Hex(0x6B5630)), bS ? 2 : 1); Tient(Nom, X + BW / 2, BY + 25, BW - 14, 19, bS || bO ? GoldHi : Bone, 1, Deco); if (!bCherche) { Click(X, BY, BW, 50, Ac, Arg); } };
	const float BY = Y0 + 638, LX = CX - 660; Halo(CX, BY + 20, 1600, 260, 0.6f); static const TCHAR* Cb[4] = { TEXT("Seul"), TEXT("À deux"), TEXT("À trois"), TEXT("À quatre") }; Text(TEXT("Équipe"), LX + 315, BY - 20, 16, Mist, 1, Body, true); for (int32 i = 0; i < 4; ++i) { Bouton(Cb[i], LX + i * 160, BY, 150, M.NueeN == i + 1, EAct::NuNombre, i + 1); }
	static const TCHAR* Dn[3] = { TEXT("Débutants"), TEXT("Intermédiaires"), TEXT("Experts") }; static const TCHAR* Dx[3] = { TEXT("Une nuée clairsemée, et un fil de secours offert."), TEXT("Une nuée dense. L’or rapporte moitié plus."), TEXT("Une nuée sans pitié. L’or rapporte plus du double.") }; Text(TEXT("Difficulté"), LX + 1005, BY - 20, 16, Mist, 1, Body, true); for (int32 i = 0; i < 3; ++i) { Bouton(Dn[i], LX + 690 + i * 212, BY, 202, M.Difficulte == i, EAct::Diff, i); }
	Text(M.NueeN > 1 ? FString::Printf(TEXT("%d compagnon%s, joué%s par l’ordinateur."), M.NueeN - 1, M.NueeN > 2 ? TEXT("s") : TEXT(""), M.NueeN > 2 ? TEXT("s") : TEXT("")) : FString(TEXT("Vous contre toute la nuée.")), LX + 315, BY + 72, 16, Bone, 1, Body, true); Text(Dx[FMath::Clamp(M.Difficulte, 0, 2)], LX + 1005, BY + 72, 16, Bone, 1, Body, true);
	// L'atelier
	const float AW = 560, AX = CX - AW / 2, AY = Y0 + 776; const bool bO = !bCherche && !bAtelier && Over(AX, AY, AW, 76); const float E = Ease(Key(2455), bO ? 1 : 0); bool bPeut = false; for (int32 i = 0; i < FMath::Min(20, T.Atelier.Num()); ++i) { if (M.Atelier[i] < T.Atelier[i].Rangs && M.OrNuee >= FMobaProfil::PrixRang(T.Atelier[i].Prix, M.Atelier[i])) { bPeut = true; } }
	Rect(AX, AY, AW, 76, A(Encre, 0.95f)); Tex(TEXT("T_UI_FadeS"), AX, AY, AW * 0.7f, 76, Hex(0xC8923C, 0.16f + 0.16f * E)); Cadre(AX, AY, AW, 76, FMath::Lerp(Hex(0x8A6F3C), GoldHi, E), 1.5f); Glyph(TEXT("TMarteau"), AX + 44, AY + 38, 34, GoldHi); Text(TEXT("L’atelier"), AX + 82, AY + 26, 24, FMath::Lerp(Ivory, GoldHi, E), 0, Deco, true); Text(bPeut ? TEXT("Vous pouvez acheter un rang") : TEXT("Des rangs gardés d’une partie à l’autre"), AX + 82, AY + 53, 15, bPeut ? Teal : Mist, 0, Body, true);
	const FString Or = Num(M.OrNuee); const float OW = Measure(Or, 23, Bold).X; Text(Or, AX + AW - 26, AY + 38, 23, Hex(0xE9C878), 2, Bold, true); Tex(TEXT("T_UI_Coin"), AX + AW - 26 - OW - 34, AY + 25, 26, 26, FLinearColor::White); if (!bCherche) { Click(AX, AY, AW, 76, EAct::NuAtelier, 1); } else { bAtelier = false; }
}
/** Ce qu'un rang d'atelier donne, en chiffres : « +12 % de tous les dégâts ». */
static FString DitRang(const FMobaBonusN& B, int32 Rang)
{
	for (int32 k = 0; k < EBon::Nb; ++k)
	{
		if (B.V[k] == 0) { continue; } const float V = B.V[k] * Rang; const bool bNet = k == EBon::Pv || k == EBon::Regen || k == EBon::Nombre || k == EBon::Vies || k == EBon::Relances || k == EBon::Armes; const float Q = bNet ? V : V * 100; const FString N = FMath::Abs(Q - FMath::RoundToFloat(Q)) < 0.05f ? FString::FromInt(FMath::RoundToInt(Q)) : FString::Printf(TEXT("%.1f"), Q).Replace(TEXT("."), TEXT(","));
		return (k == EBon::Armure ? FString() : FString(TEXT("+"))) + N + (bNet ? TEXT(" ") : TEXT(" % ")) + (bNet && Q > 1.5f ? B.Texte.Replace(TEXT("retour "), TEXT("retours ")).Replace(TEXT("relance "), TEXT("relances ")).Replace(TEXT("projectile"), TEXT("projectiles")) : B.Texte);
	}
	return B.Texte;
}
void AMobaHUD::AtelierNuee()
{
	FMobaProfil& M = FMobaProfil::Moi(); const FMobaNueeD& T = Moba::Nuee(); const int32 N = FMath::Min(20, T.Atelier.Num()), Cols = 5, Li = FMath::DivideAndRoundUp(N, Cols); const float E0 = Ease(Key(2460), 1, 9), W = 1500, CW = (W - 72 - 4 * 16) / 5, CH = 212, HH = 136 + Li * (CH + 16) + 76, X = SW / 2 - W / 2, Y = SH / 2 - HH / 2 + 34 + 20 * (1 - E0); Al = E0;
	Rect(0, 0, SW, SH, FLinearColor(0, 0.001f, 0.003f, 0.80f)); Click(0, 0, SW, SH, EAct::NuAtelier, 0); Frame(X, Y, W, HH); Click(X, Y, W, HH, EAct::Block); Text(TEXT("L’atelier"), X + 40, Y + 46, 36, GoldHi, 0, Deco, true); Text(TEXT("L’or gagné dans la Nuée y achète des rangs, gardés pour toutes vos parties."), X + 40, Y + 84, 17, Bone, 0, Body, true);
	const FString Or = Num(M.OrNuee); const float OW = Measure(Or, 30, Bold).X; Text(Or, X + W - 96, Y + 54, 30, Hex(0xE9C878), 2, Bold, true); Tex(TEXT("T_UI_Coin"), X + W - 96 - OW - 44, Y + 37, 34, 34, FLinearColor::White); RoundButton(TEXT("Close"), X + W - 46, Y + 46, 20, EAct::NuAtelier, 0); Rect(X + 40, Y + 112, W - 80, 1, Hex(0x6B5630, 0.7f)); int32 Mis = 0;
	for (int32 i = 0; i < N; ++i)
	{
		const FMobaBonusN& B = T.Atelier[i]; const int32 R = FMath::Clamp(M.Atelier[i], 0, B.Rangs), Prix = FMobaProfil::PrixRang(B.Prix, R); for (int32 k = 0; k < R; ++k) { Mis += FMobaProfil::PrixRang(B.Prix, k); } const bool bPlein = R >= B.Rangs, bPeut = !bPlein && M.OrNuee >= Prix; const float QX = X + 36 + (i % Cols) * (CW + 16), QY = Y + 130 + (i / Cols) * (CH + 16); const bool bO = Over(QX, QY, CW, CH); const float E = Ease(Key(2470, i), bO && bPeut ? 1 : 0);
		Rect(QX, QY, CW, CH, FLinearColor(0.004f, 0.006f, 0.010f, 0.95f)); if (bPlein || E > 0) { Tex(TEXT("T_UI_FadeV"), QX, QY, CW, CH, A(bPlein ? Gold : Teal, bPlein ? 0.10f : 0.16f * E), 0, 1, 1, 0); } Cadre(QX, QY, CW, CH, bPlein ? GoldHi : FMath::Lerp(Hex(0x4E4228), GoldHi, E), bPlein ? 1.6f : 1.f);
		const float L = bPeut || R > 0 ? 1.f : 0.55f; Tex(*ImE(B.Cle), QX + 16, QY + 16, 68, 68, FLinearColor(L, L, L, 1)); Cadre(QX + 15, QY + 15, 70, 70, R > 0 ? Hex(0xB8924C) : Hex(0x4E4228)); Tient(B.Nom, QX + 98, QY + 34, CW - 110, 20, R > 0 ? GoldHi : Ivory, 0, Deco); Text(FString::Printf(TEXT("Rang %d / %d"), R, B.Rangs), QX + 98, QY + 62, 15, bPlein ? GoldHi : Mist, 0, Bold, true);
		const float PW = (CW - 32 - (B.Rangs - 1) * 4) / B.Rangs; for (int32 k = 0; k < B.Rangs; ++k) { Rect(QX + 16 + k * (PW + 4), QY + 98, PW, 5, k < R ? Hex(0xF2C45E) : (k == R && bO && bPeut ? A(Teal, 0.8f) : Hex(0x20262E))); }
		Wrap(R > 0 ? DitRang(B, R) : FString(TEXT("Chaque rang : ")) + DitRang(B, 1), QX + 16, QY + 112, CW - 32, 15.5f, R > 0 ? Ivory : Mist);
		if (bPlein) { Glyph(TEXT("Coche"), QX + 26, QY + CH - 24, 17, GoldHi); Text(TEXT("Au complet"), QX + 42, QY + CH - 24, 16, GoldHi, 0, Bold, true); }
		else { Tex(TEXT("T_UI_Coin"), QX + 16, QY + CH - 34, 20, 20, FLinearColor(L, L, L, 1)); Text(Num(Prix), QX + 42, QY + CH - 24, 17, bPeut ? Hex(0xE9C878) : Hex(0xB0665A), 0, Bold, true); if (bO && bPeut) { Text(TEXT("Acheter"), QX + CW - 16, QY + CH - 24, 16, Teal, 2, Bold, true); } if (bPeut && E0 > 0.8f) { Click(QX, QY, CW, CH, EAct::NuAchat, i); } }
	}
	const float BY = Y + HH - 62; if (Mis > 0) { Simple(FString::Printf(TEXT("Tout reprendre  ·  %s or rendus"), *Num(Mis)), X + W / 2 - 190, BY, 380, 44, EAct::NuRend); } else { Text(TEXT("Rien n’est définitif : l’or dépensé peut être repris à tout moment."), X + W / 2, BY + 22, 15.5f, Mist, 1, Body, true); } Al = 1;
}
bool AMobaHUD::ClicNuee(EAct Act, int32 Arg)
{
	FMobaProfil& M = FMobaProfil::Moi(); const FMobaNueeD& T = Moba::Nuee();
	switch (Act)
	{
	case EAct::NuTerre: M.TerreN = FMath::Clamp(Arg, 0, 3); break;
	case EAct::NuNombre: M.NueeN = FMath::Clamp(Arg, 1, 4); break;
	case EAct::NuAtelier: bAtelier = Arg != 0; Eases.Remove(Key(2460)); break;
	case EAct::NuAchat: { if (!T.Atelier.IsValidIndex(Arg) || Arg >= 20) { return true; } const int32 P = FMobaProfil::PrixRang(T.Atelier[Arg].Prix, M.Atelier[Arg]); if (M.Atelier[Arg] >= T.Atelier[Arg].Rangs || M.OrNuee < P) { return true; } M.OrNuee -= P; ++M.Atelier[Arg]; M.Sauve(); Son(TEXT("U_achat"), 0.6f); return true; }
	case EAct::NuRend: for (int32 i = 0; i < FMath::Min(20, T.Atelier.Num()); ++i) { for (int32 k = 0; k < M.Atelier[i]; ++k) { M.OrNuee += FMobaProfil::PrixRang(T.Atelier[i].Prix, k); } M.Atelier[i] = 0; } break;
	default: return false;
	}
	M.Sauve(); TailleSolo(); Son(); return true;
}
