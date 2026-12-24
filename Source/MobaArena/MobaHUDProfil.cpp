// Qui l'on est devenu : le profil d'un joueur, le classement, les voix d'honneur, et ce que rapporte une partie.
#include "MobaHUD.h"
#include "MobaCentral.h"
#include "MobaLangue.h"
#include "MobaArena.h"
#include "MobaCartes.h"
#include "MobaClient.h"
#include "MobaEnLigne.h"
#include "MobaGameMode.h"
#include "MobaHero.h"
#include "MobaPlayerController.h"
#include "MobaUI.h"

using namespace MobaUI;

namespace
{
	double Ici() { return FPlatformTime::Seconds(); }
	FMobaProfil& Moi() { return FMobaProfil::Moi(); }
	FString Im(const TCHAR* P, int32 A1) { return FString::Printf(TEXT("T_UI_%s%d"), P, A1); }
	const TCHAR* Ech[2] = { TEXT("3 contre 3"), TEXT("5 contre 5") };
	const FLinearColor Trait = Hex(0x6B5630, 0.6f);
	/** Le rang en un seul nombre : plus il est grand, plus on est haut. */
	int32 Haut(const FMobaRang& R) { return R.Palier < 0 ? -1 : R.Palier * 10 + (R.Palier > 6 ? 4 : 4 - R.Division); }
	const TCHAR* HonneurDit(int32 N) { return N >= 5 ? TEXT("Modèle pour tous") : N == 4 ? TEXT("Très apprécié") : N == 3 ? TEXT("Honorable") : N == 2 ? TEXT("À reconquérir") : TEXT("Perdu"); }
	FLinearColor NoteC(const FString& N) { return N.StartsWith(TEXT("S")) ? GoldHi : N.StartsWith(TEXT("A")) ? Hex(0x7BD88F) : N.StartsWith(TEXT("B")) ? Hex(0x7FB9DA) : Bone; }
	FString Milliers(int64 V) { FString S = FString::Printf(TEXT("%lld"), V), R; for (int32 i = 0; i < S.Len(); ++i) { if (i && (S.Len() - i) % 3 == 0) { R += TEXT(" "); } R += S[i]; } return R; }
	FString IlYa(int64 Quand) { const int64 S = FMath::Max<int64>(0, FDateTime::UtcNow().ToUnixTimestamp() - Quand), J = S / 86400; return S < 3600 ? FString::Printf(TEXT("Il y a %d min"), (int32)(S / 60)) : S < 86400 ? FString::Printf(TEXT("Il y a %d h"), (int32)(S / 3600)) : J == 1 ? FString(TEXT("Hier")) : FString::Printf(TEXT("Il y a %d jours"), (int32)J); }
}
int64 AMobaHUD::BilanVu = 0;

/** L'embleme d'un palier ; -1 : pas encore classe. */
void AMobaHUD::Embleme(int32 P, float CX, float CY, float Z, float Lu) { Tex(P < 0 ? TEXT("T_UI_RangN") : *Im(TEXT("Rang"), FMath::Min(P, 9)), CX - Z / 2, CY - Z / 2, Z, Z, FLinearColor(Lu, Lu, Lu, 1)); }

// ================================================================= Le profil d'un joueur
void AMobaHUD::DrawFicheJoueur(bool bMoi)
{
	UMobaCentral* C = Co(); if (!C) { return; } const FMobaProfil& M = Moi(); const FMobaFicheVue& V = C->Vue; const float X = SW / 2 - 760, Y = 112, H = SH - Y - 22;
	TArray<FMobaMaitrise> Ma; if (bMoi) { C->Maitrises.GenerateValueArray(Ma); } else { Ma = V.M; } Ma.RemoveAll([](const FMobaMaitrise& Z) { return Z.Points <= 0 || !Moba::Heroes().IsValidIndex(Z.Hero); }); Ma.Sort([](const FMobaMaitrise& P, const FMobaMaitrise& R) { return P.Points > R.Points; }); const int32 Fond = bMoi ? M.Hero : (Ma.Num() ? Ma[0].Hero : 0);
	Cover(Im(TEXT("F"), Fond), 1.06f, Drift * -20, FLinearColor(0.50f, 0.50f, 0.55f, 1), bMoi ? M.Chroma[Fond] : 0); Rect(0, 0, SW, SH, A(Encre, 0.55f)); Tex(TEXT("T_UI_Vignette"), 0, 0, SW, SH, FLinearColor(0, 0, 0, 0.8f));
	if (!bMoi && !V.bVue) { Text(TEXT("Lecture du profil"), SW / 2, SH / 2, 26, Bone, 1, Deco, true); return; }
	const FString Pseudo = bMoi ? C->Pseudo : V.Pseudo, St = bMoi ? C->Statut : V.Statut; const int32 Ic = bMoi ? M.Icone : V.Icone, Ni = bMoi ? M.Niveau : V.Niveau, Ho = bMoi ? C->Honneur : V.Honneur, Vi = bMoi ? M.Victoires : V.Victoires, De = bMoi ? M.Defaites : V.Defaites;

	// La personne
	const float LW = 390, CX = X + LW / 2; Pane(X, Y, LW, H, 0.96f, 1); IconeJoueur(Ic, Ni, CX, Y + 116, 66);
	if (bMoi) { if (Over(CX - 70, Y + 46, 140, 140)) { Text(TEXT("Changer d'icône"), CX, Y + 208, 14, GoldHi, 1, Body, true); } Click(CX - 70, Y + 46, 140, 140, EAct::Onglet, 4); } else { const bool bAmi = C->Ami(V.Id) != nullptr; if (!bAmi && V.Id != C->Id) { Signe(TEXT("AmiPlus"), X + LW - 34, Y + 34, 25, EAct::SoMenu, Cible(V.Id)); } else if (bAmi) { Signe(TEXT("Points"), X + LW - 34, Y + 34, 21, EAct::SoMenu, Cible(V.Id)); } }
	Tient(MobaLangue::Nom(Pseudo), CX, Y + 240, LW - 60, 34, Ivory, 1, Deco);
	if (bMoi && Champ == 26) { Zone(26, TEXT("Votre statut"), X + 34, Y + 264, LW - 68, 38); } else if (bMoi) { const FString T = St.IsEmpty() ? MobaLangue::Tr(TEXT("Écrire un statut")) : St; const float W = FMath::Min(LW - 110, Measure(MobaLangue::Nom(T), 16, Body).X); Tient(MobaLangue::Nom(T), CX - 10, Y + 282, LW - 110, 16, St.IsEmpty() ? Fog : Bone, 1); Signe(TEXT("Crayon"), CX + W / 2 + 14, Y + 282, 14, EAct::Ecrire, 26); } else if (!St.IsEmpty()) { Tient(MobaLangue::Nom(St), CX, Y + 282, LW - 60, 16, Bone, 1); }
	float Q = Y + 322; if (bMoi) { const int32 Nx = M.XPTotal(); Text(FString::Printf(TEXT("Niveau %d"), Ni), X + 34, Q, 17, Gold, 0, Bold, true); Text(FString::Printf(TEXT("%d / %d"), M.XP, Nx), X + LW - 34, Q, 15, Mist, 2, Body, true); Bar(X + 34, Q + 15, LW - 68, 9, (float)M.XP / Nx, Hex(0x2FA6B4)); } else { Text(FString::Printf(TEXT("Niveau %d"), Ni), CX, Q + 8, 19, Gold, 1, Bold, true); } Q += 48; Rect(X + 26, Q, LW - 52, 1, Trait);
	const int32 Tot = Vi + De; const FString V3[3] = { FString::FromInt(Tot), FString::FromInt(Vi), Tot ? FString::Printf(TEXT("%d %%"), FMath::RoundToInt(100.f * Vi / Tot)) : FString(TEXT("—")) }; const TCHAR* N3[3] = { TEXT("Parties"), TEXT("Victoires"), TEXT("Réussite") }; for (int32 i = 0; i < 3; ++i) { const float QX = X + 30 + (LW - 60) * (i + 0.5f) / 3; Text(V3[i], QX, Q + 38, 28, Ivory, 1, Bold, true); Text(N3[i], QX, Q + 66, 14.5f, Mist, 1, Body, true); } Q += 94; Rect(X + 26, Q, LW - 52, 1, Trait);
	// Honneur
	Text(TEXT("Honneur"), X + 34, Q + 28, 18, Gold, 0, Bold, true); const float HZ = 136; Tex(*Im(TEXT("Hon"), FMath::Clamp(Ho, 0, 5)), CX - HZ / 2, Q + 36, HZ, HZ, FLinearColor::White); Text(FString::Printf(TEXT("Niveau %d"), Ho), CX, Q + 188, 22, GoldHi, 1, Deco, true); Text(HonneurDit(Ho), CX, Q + 214, 15.5f, Bone, 1, Body, true);
	if (bMoi) { if (C->HonneurDettes > 0) { Tient(FString::Printf(TEXT("Encore %d {1|partie|parties} sans quitter pour remonter"), C->HonneurDettes), CX, Q + 240, LW - 50, 14.5f, Hex(0xFFB48A), 1); } else if (Ho < 5) { Bar(X + 60, Q + 236, LW - 120, 7, C->HonneurPart, Hex(0x3FC29A)); } }

	// Les deux echelles classees
	const float MX = X + LW + 22, MW = 490, RH = 222; const FMobaRang* Rs = bMoi ? C->Rangs : V.R;
	for (int32 e = 0; e < 2; ++e)
	{
		const FMobaRang& R = Rs[e]; const float RY = Y + e * (RH + 14); Pane(MX, RY, MW, RH, 0.96f, 1); const FLinearColor Te = FMobaRang::Teinte(R.Palier); Tex(TEXT("T_UI_Glow"), MX - 20, RY - 10, 240, RH + 20, A(Te, 0.20f)); Embleme(R.Palier, MX + 108, RY + RH / 2 + 4, 178); Text(FString::Printf(TEXT("Classée %s"), *MobaLangue::Tr(Ech[e])), MX + 212, RY + 36, 16, Mist, 0, Body, true); Tient(R.Nom(), MX + 212, RY + 74, MW - 232, 34, R.Palier < 0 ? Bone : Te, 0, Deco);
		if (R.Palier < 0) { const int32 Fa = FMath::Clamp(5 - R.Placements, 0, 5); for (int32 i = 0; i < 5; ++i) { const float PX = MX + 220 + i * 28; Tex(TEXT("T_UI_Disc"), PX - 9, RY + 104, 18, 18, i < Fa ? Teal : Hex(0x24313C)); } Text(FString::Printf(TEXT("Encore %d {1|partie|parties} de placement"), R.Placements), MX + 212, RY + 144, 15.5f, Bone, 0, Body, true); }
		else { Text(FString::Printf(TEXT("%d LP"), R.LP), MX + 212, RY + 112, 21, Ivory, 0, Bold, true); if (R.Palier < 7) { Bar(MX + 212, RY + 130, MW - 244, 7, R.LP / 100.f, Te); } const int32 N = R.Victoires + R.Defaites; Text(FString::Printf(TEXT("%d {1|victoire|victoires}  ·  %d {2|défaite|défaites}"), R.Victoires, R.Defaites), MX + 212, RY + 160, 15.5f, Bone, 0, Body, true); if (N) { Text(FString::Printf(TEXT("%d %% de réussite"), FMath::RoundToInt(100.f * R.Victoires / N)), MX + 212, RY + 184, 14.5f, Mist, 0, Body, true); } }
	}
	// Maitrises, de la plus forte a la plus faible
	const float AY = Y + 2 * (RH + 14), AH = Y + H - AY; Pane(MX, AY, MW, AH, 0.96f, 1); Text(TEXT("Maîtrise des champions"), MX + 26, AY + 30, 18, Gold, 0, Bold, true); if (!Ma.Num()) { Text(TEXT("Aucun champion joué pour l’instant"), MX + MW / 2, AY + AH / 2 + 10, 17, Mist, 1, Body, true); }
	{
		const float Top = AY + 50, Vis = AH - 74, Rh = 74, D0 = Defile(74, MX + 16, Top, MW - 50, Vis, Ma.Num() * Rh, Rh * 2); int32 Sv = -1; float SvY = 0;
		for (int32 i = 0; i < Ma.Num(); ++i)
		{
			const FMobaMaitrise& Z = Ma[i]; const float RY = Top + i * Rh - D0, CY = RY + Rh / 2; Al = Estompe(RY, Rh, Top, Top + Vis); if (Al <= 0.02f) { continue; } const bool bO = Over(MX + 16, RY, MW - 50, Rh); if (bO) { Rect(MX + 16, RY + 1, MW - 50, Rh - 2, Hex(0xC8923C, 0.12f)); Sv = i; SvY = RY; } Portrait(Z.Hero, MX + 54, CY, 27, Hex(0x8A6F3C)); { const float K = 26; Tex(TEXT("T_UI_Disc"), MX + 76 - K / 2, CY + 20 - K / 2, K, K, Encre); Tex(TEXT("T_UI_CRond"), MX + 76 - K * 0.6f, CY + 20 - K * 0.6f, K * 1.2f, K * 1.2f, FLinearColor::White); Text(FString::FromInt(Z.Niveau), MX + 76, CY + 20, Z.Niveau > 99 ? 10.f : 13.f, GoldHi, 1, Bold, true); }
			Tient(Moba::Heroes()[Z.Hero].Name, MX + 104, CY - 15, 190, 19, bO ? GoldHi : Ivory, 0, Bold); Text(FString::Printf(TEXT("%s points"), *Milliers(Z.Points)), MX + MW - 50, CY - 15, 15, Bone, 2, Body, true); Bar(MX + 104, CY + 4, MW - 154, 6, Z.Part(), Hex(0xC8923C)); for (int32 k = 0; k < FMath::Min(5, Z.MarquesVers); ++k) { Glyph(TEXT("Etoile"), MX + 111 + k * 19, CY + 23, 14, k < Z.Marques ? GoldHi : Hex(0x3A434D)); } if (!Z.Meilleure.IsEmpty()) { Text(MobaLangue::Nom(Z.Meilleure), MX + MW - 50, CY + 23, 15, NoteC(Z.Meilleure), 2, Bold, true); } if (Al > 0.5f) { Click(MX + 16, RY, MW - 50, Rh, EAct::Voir, Z.Hero); }
		}
		Al = 1; if (Sv >= 0) { const FMobaMaitrise& Z = Ma[Sv]; Tooltip(Moba::Heroes()[Z.Hero].Name, FString::Printf(TEXT("Maîtrise %d"), Z.Niveau), FString::Printf(TEXT("%d {1|partie|parties}, %d {2|gagnée|gagnées}. Pour le niveau suivant : %s points et %d {4|bonne note|bonnes notes}."), Z.Jouees, Z.Gagnees, *Milliers(FMath::Max<int64>(0, Z.Vers - Z.Points)), FMath::Max(0, Z.MarquesVers - Z.Marques)), MX + MW / 2, FMath::Max(SvY - 6, 250.f)); }
	}

	// Dernieres parties
	const float RX = MX + MW + 22, RW = X + 1520 - RX, Top = Y + 56, Bas = Y + H - 10; Pane(RX, Y, RW, H, 0.96f, 1); Text(TEXT("Dernières parties"), RX + 26, Y + 30, 21, GoldHi, 0, Deco, true); Rect(RX + 10, Y + 55, RW - 20, 1, Hex(0x6B5630, 0.8f)); if (bMoi && !C->bHisto) { C->PlusHisto(); } const TArray<FMobaPartieVue>& P0 = bMoi ? C->Histo : V.P;
	if (!P0.Num()) { Text(bMoi && !C->bHisto ? TEXT("Lecture de vos parties") : TEXT("Aucune partie en ligne pour l’instant"), RX + RW / 2, Y + 330, 18, Mist, 1, Body, true); if (bMoi && C->bHisto) { Button(TEXT("Jouer"), RX + RW / 2 - 120, Y + 366, 240, 64, EAct::Nav, (int32)EMobaScreen::Mode, true); } return; }
	const float Rh = 104, D0 = Defile(75, RX + 16, Top + 4, RW - 46, Bas - Top - 4, P0.Num() * Rh + 6, Rh * 2); if (bMoi && !C->bHistoFin && (P0.Num() * Rh - D0) < (Bas - Top) + 300) { C->PlusHisto(); }
	for (int32 i = 0; i < P0.Num(); ++i)
	{
		const FMobaPartieVue& P = P0[i]; const float QY = Top + 8 + i * Rh - D0, RL = RW - 46; Al = Estompe(QY, Rh - 8, Top, Bas); if (Al <= 0.02f) { continue; } const FMobaFile* F = C->File(P.File); const bool bPl = P.Place > 0 && F && F->Equipes > 2; const FLinearColor Te = P.bAbandon ? Hex(0x8B8F96) : (P.bGagne ? Hex(0x3FA0D8) : Hex(0xD0524A)); const float CY = QY + (Rh - 8) / 2, X1 = RX + 16; Rect(X1, QY, RL, Rh - 8, FLinearColor(1, 1, 1, 0.018f)); Tex(TEXT("T_UI_FadeS"), X1, QY, RL * 0.7f, Rh - 8, A(Te, 0.20f)); Rect(X1, QY, 4, Rh - 8, Te);
		Portrait(FMath::Clamp(P.Hero, 0, Moba::Heroes().Num() - 1), X1 + 46, CY, 29, Hex(0x8A6F3C)); if (P.Niveau > 0) { Text(FString::FromInt(P.Niveau), X1 + 70, CY + 24, 13, Ivory, 1, Bold, true); } Text(P.bAbandon ? FString(TEXT("Abandon")) : (bPl ? FString::Printf(TEXT("Place %d"), P.Place) : FString(P.bGagne ? TEXT("Victoire") : TEXT("Défaite"))), X1 + 90, QY + 21, 20, Te, 0, Deco, true); if (F) { Tient(FString::Printf(TEXT("%s  ·  %s"), *MobaLangue::Tr(F->NomGenre()), *MobaLangue::Tr(Moba::Cartes()[F->IdxCarte()].Nom)), X1 + 90, QY + 44, 230, 14, Bone); }
		Text(FString::Printf(TEXT("%d / %d / %d"), P.K, P.D, P.A), X1 + RL - 14, QY + 21, 19, Ivory, 2, Bold, true); Text(FString::Printf(TEXT("%s  ·  %s"), *Clock(P.Duree), *IlYa(P.Fin)), X1 + RL - 14, QY + 44, 13.5f, Mist, 2, Body, true); for (int32 k = 0; k < 6; ++k) { Case(P.Objets.IsValidIndex(k) ? Im(TEXT("I"), P.Objets[k]) : FString(), X1 + 92 + k * 33, QY + 60, 26, FLinearColor::White, false); }
		float NX = X1 + RL - 14; if (P.LP) { const FString T = FString::Printf(TEXT("%+d LP"), P.LP); Text(T, NX, QY + 74, 17, P.LP > 0 ? Hex(0x7BD88F) : Hex(0xFF8A7A), 2, Bold, true); NX -= Measure(T, 17, Bold).X + 16; } if (!P.Note.IsEmpty()) { Text(MobaLangue::Nom(P.Note), NX, QY + 74, 21, NoteC(P.Note), 2, Bold, true); }
	}
	Al = 1;
}

// ================================================================= Le classement
void AMobaHUD::DrawClassement()
{
	UMobaCentral* C = Co(); if (!C) { return; } if (C->TableauQui != OngClasse) { C->DemandeTableau(OngClasse); } Cover(TEXT("T_UI_Accueil"), 1.06f, Drift * -12, FLinearColor(0.20f, 0.22f, 0.29f, 1)); Tex(TEXT("T_UI_Vignette"), 0, 0, SW, SH, FLinearColor(0, 0, 0, 0.8f)); const float X = SW / 2 - 760, Y = 178, H = SH - Y - 22, TW = 1080;
	{ float TX = X + 6; for (int32 i = 0; i < 2; ++i) { const float W = Measure(Ech[i], 23, Deco).X; const bool bS = OngClasse == i; const float E = Ease(Key(2300, i), bS ? 1 : (Over(TX - 14, 106, W + 28, 48) ? 0.6f : 0)); Text(Ech[i], TX, 130, 23, FMath::Lerp(Mist, GoldHi, E), 0, Deco, true); if (bS) { Rect(TX - 2, 153, W + 4, 2, GoldHi); Tex(TEXT("T_UI_Glow"), TX - 20, 139, W + 40, 30, A(Gold, 0.35f)); } Click(TX - 14, 106, W + 28, 48, EAct::ClOng, i); TX += W + 48; } } Rect(X, 158, 1520, 1, Hex(0x6B5630, 0.7f));
	Pane(X, Y, TW, H, 0.96f, 1); const float Co1[6] = { X + 58, X + 104, X + 460, X + 740, X + 900, X + TW - 56 }; { const TCHAR* N[4] = { TEXT("Joueur"), TEXT("Rang"), TEXT("LP"), TEXT("Réussite") }; Text(N[0], Co1[1], Y + 26, 14.5f, Mist, 0, Body, true); Text(N[1], Co1[2], Y + 26, 14.5f, Mist, 0, Body, true); Text(N[2], Co1[3], Y + 26, 14.5f, Mist, 1, Body, true); Text(N[3], Co1[5], Y + 26, 14.5f, Mist, 2, Body, true); } Rect(X + 10, Y + 46, TW - 20, 1, Hex(0x6B5630, 0.8f));
	const TArray<FMobaLigneClassement>& L = C->Tableau; const float Top = Y + 50, Vis = H - 60, Rh = 62; if (!L.Num()) { Text(C->bTableauFin ? TEXT("Personne n’est encore classé") : TEXT("Lecture du classement"), X + TW / 2, Y + 250, 24, Bone, 1, Deco, true); if (C->bTableauFin) { Text(TEXT("Cinq parties classées suffisent pour y entrer."), X + TW / 2, Y + 286, 16.5f, Mist, 1, Body, true); } }
	const float D0 = Defile(76, X + 14, Top, TW - 44, Vis, L.Num() * Rh, Rh * 3); if (L.Num() && !C->bTableauFin && L.Num() * Rh - D0 < Vis + 400) { C->DemandeTableau(OngClasse, true); }
	for (int32 i = 0; i < L.Num(); ++i)
	{
		const FMobaLigneClassement& P = L[i]; const float RY = Top + i * Rh - D0, CY = RY + Rh / 2; Al = Estompe(RY, Rh, Top, Top + Vis); if (Al <= 0.02f) { continue; } const bool bMoi = P.Id == C->Id, bO = Over(X + 14, RY, TW - 44, Rh); if (bMoi) { Rect(X + 14, RY + 1, TW - 44, Rh - 2, Hex(0x1B6F86, 0.34f)); Rect(X + 14, RY + 1, 3, Rh - 2, Teal); } else if (bO) { Rect(X + 14, RY + 1, TW - 44, Rh - 2, Hex(0xC8923C, 0.13f)); } else if (i & 1) { Rect(X + 14, RY + 1, TW - 44, Rh - 2, FLinearColor(1, 1, 1, 0.012f)); }
		Text(FString::FromInt(i + 1), Co1[0], CY, i < 3 ? 25.f : 18.f, i < 3 ? GoldHi : Bone, 1, i < 3 ? Deco : Bold, true); RondIcone(P.Icone, Co1[1] + 22, CY, 21, FLinearColor::White); Tex(TEXT("T_UI_CRond"), Co1[1] - 4, CY - 26, 52, 52, FLinearColor::White); Tient(MobaLangue::Nom(P.Pseudo), Co1[1] + 62, CY - 8, 280, 19, bMoi || bO ? GoldHi : Ivory, 0, Bold); Text(FString::Printf(TEXT("Niveau %d"), P.Niveau), Co1[1] + 62, CY + 14, 13.5f, Mist, 0, Body, true);
		Embleme(P.R.Palier, Co1[2] + 22, CY, 58); Text(P.R.Nom(), Co1[2] + 62, CY, 19, FMobaRang::Teinte(P.R.Palier), 0, Deco, true); Text(FString::FromInt(P.R.LP), Co1[3], CY, 20, Ivory, 1, Bold, true); const int32 N = P.R.Victoires + P.R.Defaites; Text(N ? FString::Printf(TEXT("%d %%"), FMath::RoundToInt(100.f * P.R.Victoires / N)) : FString(TEXT("—")), Co1[5], CY - 8, 18, Ivory, 2, Bold, true); Text(FString::Printf(TEXT("%d {1|victoire|victoires}  ·  %d {2|défaite|défaites}"), P.R.Victoires, P.R.Defaites), Co1[5], CY + 14, 13.5f, Mist, 2, Body, true); if (Al > 0.5f) { Click(X + 14, RY, TW - 44, Rh, EAct::PrVoir, Cible(P.Id)); }
	}
	Al = 1; // Ma place
	const FMobaRang& R = C->Rangs[OngClasse]; const float MX = X + TW + 22, MW = 1520 - TW - 22, CX = MX + MW / 2; const FLinearColor Te = FMobaRang::Teinte(R.Palier); Pane(MX, Y, MW, 560, 0.96f, 1); Text(TEXT("Votre rang"), CX, Y + 34, 18, Mist, 1, Body, true); Tex(TEXT("T_UI_Glow"), CX - 210, Y + 20, 420, 330, A(Te, 0.22f)); Embleme(R.Palier, CX, Y + 178, 260); Tient(R.Nom(), CX, Y + 336, MW - 40, 38, R.Palier < 0 ? Bone : Te, 1, Deco);
	if (R.Palier < 0) { Text(FString::Printf(TEXT("Encore %d {1|partie|parties} de placement"), R.Placements), CX, Y + 376, 17, Bone, 1, Body, true); } else { Text(FString::Printf(TEXT("%d LP"), R.LP), CX, Y + 376, 24, Ivory, 1, Bold, true); if (R.Palier < 7) { Bar(MX + 60, Y + 400, MW - 120, 8, R.LP / 100.f, Te); } if (C->MaPlaceT > 0) { Text(FString::Printf(TEXT("%d sur %d"), C->MaPlaceT, C->TotalT), CX, Y + 432, 18, Bone, 1, Body, true); } }
	Button(TEXT("Jouer en classé"), CX - 150, Y + 466, 300, 68, EAct::ClJoue, OngClasse, true);
}

// ================================================================= Apres la partie : honorer
/** Vrai tant que l'on peut encore donner une voix, avant les gains. */
bool AMobaHUD::DrawHonneur()
{
	UMobaCentral* C = Co(); if (!C || bHonneurFini) { return false; } const FMobaBilan& B = C->Bilan; if (!B.Partie || B.bSolo || B.bAbandon || (B.Votes <= 0 && !B.Honores.Num())) { return false; }
	int32 Mien = 0; for (const FMobaBilan::FAvec& P : B.Avec) { if (P.Id == C->Id) { Mien = P.Equipe; } } TArray<const FMobaBilan::FAvec*> L; for (int32 Pass = 0; Pass < 2; ++Pass) { for (const FMobaBilan::FAvec& P : B.Avec) { if (P.Id != C->Id && (P.Equipe == Mien) == (Pass == 0)) { L.Add(&P); } } } if (!L.Num()) { return false; } if (L.Num() > 9) { L.SetNum(9); }
	const float E = Ease(Key(2310), 1, 4), CX = SW / 2, CY = SH / 2; const int32 h = G->PlayerHero ? G->PlayerHero->HeroIdx : 0; Rect(0, 0, SW, SH, FLinearColor::Black); Cover(Im(TEXT("F"), h), 1.05f, Drift * -20, FLinearColor(0.30f, 0.30f, 0.34f, 1), Moi().Chroma[h]); Rect(0, 0, SW, SH, A(Encre, 0.55f)); Tex(TEXT("T_UI_Vignette"), 0, 0, SW, SH, FLinearColor(0, 0, 0, 0.85f)); Embers(14, Hex(0x3FC29A)); Al = E;
	Text(TEXT("Qui a rendu cette partie meilleure ?"), CX, CY - 380, 46, GoldHi, 1, Deco, true); Divider(CX, CY - 336, 460); Text(B.Votes > 0 ? FString::Printf(TEXT("Il vous reste %d voix"), B.Votes) : FString(TEXT("Merci pour eux")), CX, CY - 300, 19, Bone, 1, Body, true);
	const int32 N = L.Num(); const float W = FMath::Min(214.f, (SW - 120) / N - 20), Gap = 20, HH = W * 600 / 340, X0 = CX - (N * (W + Gap) - Gap) / 2, Y = CY - 235;
	for (int32 i = 0; i < N; ++i)
	{
		const FMobaBilan::FAvec& P = *L[i]; const float X = X0 + i * (W + Gap); const bool bH = B.Honores.Contains(P.Id), bA = P.Equipe == Mien, bO = Over(X, Y, W, HH + 74); const float O = Ease(Key(2311, i), bH ? 1 : (bO ? 0.7f : 0)); if (O > 0) { Tex(TEXT("T_UI_Glow"), X - 50, Y - 44, W + 100, HH + 88, A(bH ? Teal : Gold, 0.32f * O)); } const int32 He = Moba::Heroes().IsValidIndex(P.Hero) ? P.Hero : 0; CarteHero(He, 0, X, Y - 5 * O, W, MobaLangue::Nom(P.Pseudo), Moba::Heroes()[He].Name, O, bH || B.Votes > 0 ? 0.82f + 0.18f * O : 0.5f); Rect(X + 13, Y + 10 - 5 * O, W - 26, 3, bA ? BlueC : RedC);
		if (bH) { const float Z = 62; Tex(TEXT("T_UI_Hon5"), X + W / 2 - Z / 2, Y + HH + 4, Z, Z, FLinearColor::White); } else if (B.Votes > 0) { Simple(TEXT("Honorer"), X + W / 2 - 66, Y + HH + 14, 132, 42, EAct::HoDonne, Cible(P.Id), true); }
	}
	Button(TEXT("Continuer"), CX - 160, CY + 300, 320, 74, EAct::HoSuite, 0, true); Al = 1; return true;
}

// ================================================================= Ce que la partie rapporte
/** Un seul panneau, le meme a la fin d'une partie et dans les menus. P : part de l'animation. */
void AMobaHUD::DrawGains(float X, float Y, float W, float H, float P)
{
	UMobaCentral* C = Co(); if (!C) { return; } const FMobaBilan& B = C->Bilan; const FMobaProfil& M = Moi(); Pane(X, Y, W, H, 0.96f, 1); const float T = GetWorld()->GetRealTimeSeconds(), CY = Y + H / 2;
	if (!B.Partie && !B.bSolo && (C->bSansGain || (C->AttendT > 0 && Ici() - C->AttendT > 25))) { Text(TEXT("Cette partie n’a pas été comptée"), X + W / 2, CY - 12, 21, Bone, 1, Deco, true); Text(TEXT("Le service des comptes ne répondait pas."), X + W / 2, CY + 20, 16, Mist, 1, Body, true); return; }
	if (!B.Partie && !B.bSolo) { Text(TEXT("Le service compte vos gains"), X + W / 2, CY - 14, 21, Bone, 1, Deco, true); Rect(X + W / 2 - 130, CY + 18, 260, 3, Hex(0x1A2530)); Rect(X + W / 2 - 130 + 190 * FMath::Frac(T * 0.55f), CY + 18, 70, 3, Teal); return; }
	const bool bCl = B.bClassee; float BX = X; auto Sep = [&](float LX) { Rect(LX, Y + 30, 1, H - 60, Hex(0x6B5630, 0.6f)); };
	if (bCl)
	{
		const float BW = 350; const int32 h0 = Haut(B.Avant), h1 = Haut(B.Apres); const FMobaRang& R = P < 0.5f ? B.Avant : B.Apres; const bool bMonte = h0 >= 0 && h1 > h0, bBaisse = h1 >= 0 && h1 < h0, bPremier = h0 < 0 && h1 >= 0; const float Gz = 1 + 0.10f * FMath::Sin(PI * FMath::Clamp((P - 0.35f) / 0.4f, 0.f, 1.f)); const FLinearColor Te = FMobaRang::Teinte(R.Palier); Tex(TEXT("T_UI_Glow"), BX - 10, Y - 10, 230, H + 20, A(Te, 0.22f)); Embleme(R.Palier, BX + 100, CY + 2, 168 * (bMonte || bPremier ? Gz : 1.f)); const float TX = BX + 192;
		Tient(bPremier ? TEXT("Premier rang obtenu") : bMonte ? TEXT("Promotion") : bBaisse ? TEXT("Rétrogradation") : TEXT("Classée"), TX, Y + 46, BW - 204, 16, bMonte || bPremier ? GoldHi : (bBaisse ? Hex(0xFF8A7A) : Mist)); Tient(R.Nom(), TX, Y + 78, BW - 204, 26, R.Palier < 0 ? Bone : Te, 0, Deco);
		if (B.Apres.Palier < 0) { Wrap(FString::Printf(TEXT("Encore %d {1|partie|parties} de placement"), B.Apres.Placements), TX, Y + 96, BW - 204, 15.5f, Bone); } else { if (B.LP || !bPremier) { Text(FString::Printf(TEXT("%+d LP"), B.LP), TX, Y + 114, 27, B.LP > 0 ? Hex(0x7BD88F) : (B.LP < 0 ? Hex(0xFF8A7A) : Bone), 0, Bold, true); } const float De = h0 == h1 ? B.Avant.LP : (bMonte || bPremier ? 0.f : 100.f); if (R.Palier < 7) { Bar(TX, Y + 140, BW - 214, 8, FMath::Lerp(De, (float)B.Apres.LP, P) / 100, Te); } Text(FString::Printf(TEXT("%d LP"), B.Apres.LP), TX, Y + 166, 15, Mist, 0, Body, true); }
		BX += BW; Sep(BX);
	}
	// Niveau du compte
	{
		const float BW = bCl ? 330 : 460, R = bCl ? 38 : 48, IX = BX + (bCl ? 64 : 92), TX = BX + (bCl ? 122 : 172), TW = BX + BW - TX - 24; const int32 Nx = M.XPTotal(); const bool bNiv = B.Niveaux > 0; const float F0 = bNiv ? 0.f : FMath::Clamp((float)(M.XP - B.XP) / Nx, 0.f, 1.f); IconeJoueur(M.Icone, M.Niveau, IX, CY - 4, R); Tient(MobaLangue::Nom(M.Nom), TX, Y + 58, TW, bCl ? 21 : 25, Ivory, 0, Deco); Tient(bNiv ? FString::Printf(TEXT("Niveau %d atteint !"), M.Niveau) : FString::Printf(TEXT("Niveau %d"), M.Niveau), TX, Y + 88, TW, 17, bNiv ? GoldHi : Mist, 0, Bold); Bar(TX, Y + 108, TW, 10, FMath::Lerp(F0, (float)M.XP / Nx, P), Hex(0x2FA6B4)); Text(FString::Printf(TEXT("+%d expérience"), FMath::RoundToInt(B.XP * P)), TX, Y + 142, 16, Hex(0x7FD8E8), 0, Bold, true); BX += BW; Sep(BX);
	}
	// Essence
	{
		const float BW = bCl ? 180 : 280, QX = BX + BW / 2; Tex(TEXT("T_UI_CEssence"), QX - 27, Y + 34, 54, 54, FLinearColor::White); Text(FString::Printf(TEXT("+%d"), FMath::RoundToInt(B.Essence * P)), QX, Y + 112, 32, Ivory, 1, Bold, true); Tient(FString::Printf(TEXT("essence  ·  %d en tout"), M.Essence), QX, Y + 146, BW - 20, 15, Mist, 1); if (G->Nuee() && bEnFinIci()) { Tex(TEXT("T_UI_Coin"), QX - 78, Y + 164, 18, 18, FLinearColor::White); Text(FString::Printf(TEXT("+%d  ·  %d pour l’atelier"), M.GainNuee, M.OrNuee), QX - 54, Y + 173, 14.5f, Hex(0xE9C878), 0, Bold, true); } BX += BW; Sep(BX);
	}
	// Maitrise et note
	{
		const float BW = X + W - BX; int32 h = B.Champion.Points > 0 ? B.Champion.Hero : (G->PlayerHero && bEnFinIci() ? Moba::Heroes()[G->PlayerHero->HeroIdx].Corps(G->PlayerHero->HeroIdx) : M.Hero); if (!Moba::Heroes().IsValidIndex(h)) { h = 0; } const FMobaMaitrise* Z = B.Champion.Points > 0 ? &B.Champion : C->Maitrise(h); const float IX = BX + 66, TX = BX + 124, TW = BW - 124 - 20 - (B.Note.IsEmpty() ? 0 : 58); const int32 Ni = Z ? Z->Niveau : 1; Portrait(h, IX, CY - 4, 36, FLinearColor(0, 0, 0, 0)); Tex(TEXT("T_UI_CMaitrise"), IX - 50, CY - 54, 100, 100, FLinearColor::White); Text(FString::FromInt(Ni), IX, CY + 42, 15, GoldHi, 1, Bold, true);
		Tient(FString::Printf(TEXT("Maîtrise de %s"), *Moba::Heroes()[h].Name), TX, Y + 58, TW, 19, Ivory, 0, Deco); Text(B.MaitriseNiveaux > 0 ? FString::Printf(TEXT("Maîtrise %d atteinte !"), Ni) : FString::Printf(TEXT("Maîtrise %d"), Ni), TX, Y + 86, 16, GoldHi, 0, Bold, true); Bar(TX, Y + 106, TW, 9, (Z ? Z->Part() : 0) * P, Hex(0xC8923C)); Text(FString::Printf(TEXT("+%d points"), FMath::RoundToInt(B.Maitrise * P)), TX, Y + 140, 16, Gold, 0, Bold, true); if (Z) { for (int32 k = 0; k < FMath::Min(5, Z->MarquesVers); ++k) { Glyph(TEXT("Etoile"), TX + 7 + k * 20, Y + 166, 15, k < Z->Marques ? GoldHi : Hex(0x3A434D)); } }
		if (!B.Note.IsEmpty()) { const float NX = X + W - 44; Tex(TEXT("T_UI_Glow"), NX - 60, Y + 30, 120, 120, A(NoteC(B.Note), 0.3f)); Text(MobaLangue::Nom(B.Note), NX, Y + 84, 48, NoteC(B.Note), 1, Deco, true); Text(TEXT("Note"), NX, Y + 122, 14, Mist, 1, Body, true); }
	}
}
/** Un bilan arrive alors que l'on est deja revenu aux menus. */
void AMobaHUD::DrawBilan()
{
	UMobaCentral* C = Co(); if (!C) { return; } const FMobaBilan& B = C->Bilan; const float E = Ease(Key(2320, (int32)B.Partie), 1, 3), CX = SW / 2, W = 1180, H = 200, Y = SH / 2 - 60; Al = FMath::Min(1.f, E * 2); Rect(0, 0, SW, SH, FLinearColor(0, 0.001f, 0.003f, 0.86f)); Click(0, 0, SW, SH, EAct::Block); const FMobaFile* F = C->File(B.File);
	Text(B.bAbandon ? TEXT("Partie abandonnée") : (B.bGagne ? TEXT("Victoire") : TEXT("Défaite")), CX, Y - 210, 70, B.bGagne && !B.bAbandon ? GoldHi : Hex(0xFF8A7A), 1, Deco, true); if (F) { Text(FString::Printf(TEXT("%s  ·  %s  ·  %s"), *MobaLangue::Tr(Moba::Cartes()[F->IdxCarte()].Nom), *MobaLangue::Tr(F->NomGenre()), *Clock(B.Duree)), CX, Y - 150, 19, Bone, 1, Body, true); } Divider(CX, Y - 118, 460);
	if (B.bAbandon) { Wrap(FString::Printf(TEXT("Une partie quittée pénalise toute l’équipe : votre honneur baisse, et vos %d {1|prochaine partie|prochaines parties} attendront %d min avant de chercher."), B.Parties, B.Minutes), CX - 420, Y - 96, 840, 17, Hex(0xFFB48A), true, 1); }
	DrawGains(CX - W / 2, Y, W, H, FMath::Clamp((E - 0.3f) / 0.7f, 0.f, 1.f)); Button(TEXT("Continuer"), CX - 160, Y + H + 50, 320, 76, EAct::BiFerme, 0, true); Al = 1;
}
/** L'ecran de fin de la partie que l'on vient de jouer est ouvert. */
/** Ce qui vient de se jouer : le type de partie du service, sinon la force de l'ordinateur. */
const TCHAR* AMobaHUD::TypeJoue() const
{
	const UMobaEnLigne* L = UMobaEnLigne::Get(this); if (L && L->EnPartie()) { const FMobaFile* F = L->PartieDuCentral() && Co() ? Co()->File(Co()->Bilan.File) : nullptr; return F ? F->NomGenre() : (L->PartieDuCentral() ? TEXT("En ligne") : TEXT("Personnalisée")); }
	static const TCHAR* N[3] = { TEXT("Débutants"), TEXT("Intermédiaires"), TEXT("Experts") }; return N[FMath::Clamp(G ? G->Difficulte : 0, 0, 2)];
}
bool AMobaHUD::bEnFinIci() const { return G && G->Phase == EMobaPhase::Ended; }

// ================================================================= Gestes
bool AMobaHUD::ClicProfil(EAct Act, int32 Arg, bool bRight)
{
	UMobaCentral* C = Co(); if (!C) { return false; } const int64 Id = Cibles.IsValidIndex(Arg) ? Cibles[Arg] : 0;
	switch (Act)
	{
	case EAct::PrVoir: if (bRight && Id != C->Id) { ClicSocial(EAct::SoMenu, Arg, false); return true; } if (Id == C->Id) { Go(EMobaScreen::Profil); } else if (Id) { C->Voir(Id); Go(EMobaScreen::Vue); } Son(); return true;
	case EAct::ClOng: OngClasse = Arg & 1; Defils.Remove(76); Son(); return true;
	case EAct::ClJoue: for (const FMobaFile& F : C->Files) { if (F.Genre == TEXT("classee") && UMobaCentral::Echelle(F.Id) == (Arg & 1)) { C->OuvreGroupe(F.Id); Go(EMobaScreen::Lobby); break; } } Son(); return true;
	case EAct::HoDonne: C->Honore(Id); C->Bilan.Votes = FMath::Max(0, C->Bilan.Votes - (C->Bilan.Honores.Contains(Id) ? 1 : 0)); Son(TEXT("S_Buff"), 0.5f); return true;
	case EAct::HoSuite: bHonneurFini = true; Eases.Remove(Key(1820)); Son(); return true;
	case EAct::BiFerme: BilanVu = C->Bilan.Partie; bBilan = false; Son(); return true;
	default: return false;
	}
}
