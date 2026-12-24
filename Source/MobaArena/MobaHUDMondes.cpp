// Mode survie, hors partie : la liste des mondes, la naissance d'un monde, et l'ecran d'attente.
#include "MobaHUD.h"
#include "MobaLangue.h"
#include "MobaCartes.h"
#include "MobaClient.h"
#include "MobaEnLigne.h"
#include "MobaGameMode.h"
#include "MobaHero.h"
#include "MobaTerres.h"
#include "MobaUI.h"
#include "Misc/App.h"

using namespace MobaUI;

namespace
{
	FMobaProfil& Moi() { return FMobaProfil::Moi(); }
	const TCHAR* const NDiff[3] = { TEXT("Paisible"), TEXT("Normal"), TEXT("Rude") };
	int32 CarteTerres() { for (int32 i = 0; i < Moba::Cartes().Num(); ++i) { if (Moba::Cartes()[i].Regle == EMobaRegle::Terres) { return i; } } return 0; }
	FString Depuis(const FDateTime& Q)
	{
		const FTimespan D = FDateTime::UtcNow() - Q; if (D.GetTotalMinutes() < 2) { return TEXT("à l’instant"); } if (D.GetTotalHours() < 1) { return FString::Printf(TEXT("il y a %d minutes"), (int32)D.GetTotalMinutes()); } if (D.GetTotalHours() < 24) { const int32 H = (int32)D.GetTotalHours(); return FString::Printf(TEXT("il y a %d heure%s"), H, H > 1 ? TEXT("s") : TEXT("")); } const int32 J = (int32)D.GetTotalDays(); return FString::Printf(TEXT("il y a %d jour%s"), J, J > 1 ? TEXT("s") : TEXT(""));
	}
}

void AMobaHUD::RelisMondes() { FichesM = MakeShared<TArray<FMobaFicheMonde>>(Moba::Mondes()); if (MdSel >= FichesM->Num()) { MdSel = FichesM->Num() - 1; } if (MdSel < 0 && FichesM->Num()) { MdSel = 0; } bMdSuppr = false; }
void AMobaHUD::DrawMondes()
{
	if (!FichesM.IsValid()) { RelisMondes(); } const TArray<FMobaFicheMonde>& L = *FichesM; const float CX = SW / 2, Y0 = SH / 2 - 420, HH = 830; Cover(Image(TEXT("T_UI_Carte5")) ? TEXT("T_UI_Carte5") : TEXT("T_UI_Accueil"), 1.06f, Drift * -16, FLinearColor(0.32f, 0.34f, 0.42f, 1)); Tex(TEXT("T_UI_Vignette"), 0, 0, SW, SH, FLinearColor(0, 0, 0, 0.8f)); Embers(12, Hex(0x7FD8E8));
	// Les mondes deja nes
	const float LX = CX - 772, LW = 940; Pane(LX, Y0, LW, HH, 0.95f, 1); Text(TEXT("Vos mondes"), LX + 34, Y0 + 44, 31, GoldHi, 0, Deco, true); Rect(LX + 34, Y0 + 76, LW - 68, 1, Hex(0x6B5630, 0.7f));
	const float RY = Y0 + 92, RH = 96, Vue = 6 * RH, D0 = Defile(62, LX + 24, RY, LW - 48, Vue, L.Num() * RH, RH);
	for (int32 i = 0; i < L.Num(); ++i)
	{
		const FMobaFicheMonde& F = L[i]; const float Y = RY + i * RH - D0; Al = Estompe(Y, RH, RY, RY + Vue); if (Al <= 0.02f) { continue; } const bool bS = MdSel == i, bO = Over(LX + 28, Y, LW - 70, RH - 8); const float E = Ease(Key(2200, i), bS ? 1 : (bO ? 0.5f : 0));
		Rect(LX + 28, Y, LW - 70, RH - 8, FMath::Lerp(Hex(0x0B131C, 0.75f), Hex(0x1A3540, 0.9f), E)); Rect(LX + 28, Y, 3, RH - 8, bS ? Teal : Hex(0x6B5630)); Tient(MobaLangue::Nom(F.Nom), LX + 52, Y + 29, 470, 25, FMath::Lerp(Bone, GoldHi, E), 0, Deco); Text(FString::Printf(TEXT("Jour %d  ·  %s  ·  graine %lld"), F.Jour, NDiff[FMath::Clamp(F.Difficulte, 0, 2)], F.Graine), LX + 52, Y + 62, 16, Mist, 0, Body, true);
		// Un fil par boss vaincu
		for (int32 k = 0; k < 5; ++k) { const float X = LX + LW - 262 + k * 38; const bool bV = F.Vaincus >> k & 1; const FString Fi = FString::Printf(TEXT("T_UI_TR_%s"), GTerreObjets[ETerre::fil_meule_ + k].Cle); if (Image(Fi)) { Tex(*Fi, X - 15, Y + 14, 30, 30, bV ? FLinearColor::White : FLinearColor(0.05f, 0.05f, 0.06f, 0.9f)); } else { Glyph(TEXT("Skull"), X, Y + 29, 22, bV ? GoldHi : Hex(0x2C2A30)); } } Text(Depuis(F.Quand), LX + LW - 66, Y + 62, 15, Mist, 2, Body, true); if (Al > 0.5f) { Click(LX + 28, Y, LW - 70, RH - 8, EAct::MdSel, i); }
	}
	Al = 1; if (!L.Num()) { Text(TEXT("Aucun monde pour l’instant"), LX + LW / 2, RY + 230, 24, Bone, 1, Deco, true); Text(TEXT("Donnez-lui un nom, et une graine si vous en avez une."), LX + LW / 2, RY + 266, 16, Mist, 1, Body, true); }
	const float FY = Y0 + HH - 112; Rect(LX + 34, FY - 12, LW - 68, 1, Hex(0x6B5630, 0.7f)); const bool bA = L.IsValidIndex(MdSel); Button(TEXT("Jouer"), LX + 30, FY + 8, 300, 76, EAct::MdJoue, 0, true, bA); Button(TEXT("Ouvrir à mes amis"), LX + 346, FY + 14, 300, 64, EAct::MdOuvre, 0, false, bA); if (bA) { Simple(bMdSuppr ? TEXT("Supprimer vraiment ?") : TEXT("Supprimer"), LX + LW - 250, FY + 24, 220, 44, EAct::MdSuppr, 0, bMdSuppr); }
	// En faire naitre un
	const float RX = LX + LW + 24, RW = 580; Pane(RX, Y0, RW, HH, 0.95f, 1); Text(TEXT("Nouveau monde"), RX + 34, Y0 + 44, 31, GoldHi, 0, Deco, true); Rect(RX + 34, Y0 + 76, RW - 68, 1, Hex(0x6B5630, 0.7f));
	float Y = Y0 + 112; Text(TEXT("Nom"), RX + 34, Y, 15, Mist, 0, Body, true); Zone(13, *FString::Printf(TEXT("Monde de %s"), *Moi().Nom), RX + 34, Y + 16, RW - 68, 48); Y += 100; Text(TEXT("Graine"), RX + 34, Y, 15, Mist, 0, Body, true); Zone(14, TEXT("Au hasard"), RX + 34, Y + 16, RW - 68, 48); Y += 78; Wrap(TEXT("Un nombre ou un mot. La même graine donne toujours le même monde."), RX + 34, Y, RW - 68, 15, Mist); Y += 62;
	Text(TEXT("Monstres"), RX + 34, Y, 15, Mist, 0, Body, true); for (int32 i = 0; i < 3; ++i) { const float BW = (RW - 68 - 20) / 3, BX = RX + 34 + i * (BW + 10); const bool bS = MdDiff == i, bO = Over(BX, Y + 16, BW, 46); Rect(BX, Y + 16, BW, 46, A(Encre, 0.92f)); if (bS) { Tex(TEXT("T_UI_FadeV"), BX, Y + 16, BW, 46, A(Teal, 0.32f)); } Cadre(BX, Y + 16, BW, 46, bS ? Teal : (bO ? GoldHi : Hex(0x5A4A2A)), bS ? 2 : 1); Text(NDiff[i], BX + BW / 2, Y + 39, 18, bS || bO ? GoldHi : Bone, 1, Deco, true); Click(BX, Y + 16, BW, 46, EAct::MdDiff, i); }
	Y += 100; { const bool bO = Over(RX + 34, Y, RW - 68, 40); Coche(bMdGarde, RX + 34, Y + 20, 20, bO); Text(TEXT("Garder son sac en mourant"), RX + 68, Y + 20, 18, bO ? GoldHi : Clair, 0, Body, true); Click(RX + 34, Y, RW - 68, 40, EAct::MdGarde, 0); }
	Button(TEXT("Créer ce monde"), RX + 110, Y0 + HH - 106, RW - 220, 76, EAct::MdCree, 0, true);
}
bool AMobaHUD::ClicMondes(EAct Act, int32 Arg)
{
	auto Entre = [this](const FMobaFicheMonde& F) { FMobaChoixMonde& C = Moba::GChoixMonde; C.Nom = F.Nom; C.Graine = F.Graine; C.Difficulte = F.Difficulte; C.bGarde = F.bGarde; Moi().Carte = CarteTerres(); Moi().Sauve(); Champ = 0; Son(TEXT("S_Buff"), 0.5f); bDirectChoix = true; Moba::OuvreCarte(this, CarteTerres()); };
	switch (Act)
	{
	case EAct::MdSel: { const double Now = FPlatformTime::Seconds(); const bool bD = MdSel == Arg && Now - LigneClic < 0.4; LigneClic = Now; MdSel = Arg; bMdSuppr = false; Son(); if (bD) { ClicMondes(EAct::MdJoue, 0); } return true; }
	case EAct::MdJoue: if (FichesM.IsValid() && FichesM->IsValidIndex(MdSel)) { Entre((*FichesM)[MdSel]); } return true;
	case EAct::MdDiff: MdDiff = Arg; Son(); return true;
	case EAct::MdGarde: bMdGarde = !bMdGarde; Son(); return true;
	case EAct::MdSuppr: if (!FichesM.IsValid() || !FichesM->IsValidIndex(MdSel)) { return true; } if (!bMdSuppr) { bMdSuppr = true; Son(); return true; } 
		{
			// Le monde regarde derriere les menus se rend d'abord
			const FMobaFicheMonde F = (*FichesM)[MdSel]; if (G && G->Terres && !G->Terres->bParti) { G->Terres->Libere(); if (G->Terres->NomMonde == F.Nom) { G->Terres->NomMonde.Reset(); } } if (Moba::GChoixMonde.Nom == F.Nom) { Moba::GChoixMonde = FMobaChoixMonde(); }
			if (!Moba::EffaceMonde(F.Chemin)) { Moba::GSouciMonde = TEXT("Ce monde est encore ouvert dans un autre jeu"); } RelisMondes(); Son(); return true;
		}
	case EAct::MdCree:
	{
		FString N = Moba::NomDeMonde(Textes[13]); if (N.IsEmpty()) { N = Moba::NomDeMonde(MobaLangue::Tr(FString::Printf(TEXT("Monde de %s"), *Moi().Nom))); } const FString Racine = N.Left(34).TrimEnd(); for (int32 k = 2; FichesM.IsValid() && FichesM->ContainsByPredicate([&N](const FMobaFicheMonde& F) { return F.Nom.Equals(N, ESearchCase::IgnoreCase) || F.Chemin.Equals(Moba::DossierMonde(N), ESearchCase::IgnoreCase); }); ++k) { N = FString::Printf(TEXT("%s %d"), *Racine, k); }
		FMobaFicheMonde F; F.Nom = N; F.Graine = Moba::GraineDe(Textes[14]); F.Difficulte = MdDiff; F.bGarde = bMdGarde; Textes[13].Empty(); Textes[14].Empty(); Entre(F); return true;
	}
	case EAct::MdOuvre: if (FichesM.IsValid() && FichesM->IsValidIndex(MdSel)) { const FMobaFicheMonde& F = (*FichesM)[MdSel]; FMobaChoixMonde& C = Moba::GChoixMonde; C.Nom = F.Nom; C.Graine = F.Graine; C.Difficulte = F.Difficulte; C.bGarde = F.bGarde; HoteCarte = CarteTerres(); Textes[8] = F.Nom; Defils.Remove(61); Go(EMobaScreen::EnLigne); Son(); } return true;
	default: return false;
	}
}
/** Une seule personne, et le monde qui se deplie derriere. */
void AMobaHUD::ChargeTerres()
{
	const float T = GetWorld()->GetRealTimeSeconds(), Pc = Ease(Key(2210), G->LoadProgress(), 4); Rect(0, 0, SW, SH, FLinearColor::Black); Cover(Image(TEXT("T_UI_Carte5")) ? TEXT("T_UI_Carte5") : TEXT("T_UI_Accueil"), 1.07f, Drift * -14, FLinearColor(0.30f, 0.31f, 0.38f, 1)); Tex(TEXT("T_UI_Vignette"), 0, 0, SW, SH, FLinearColor(0, 0, 0, 0.9f)); Embers(18, Hex(0x7FD8E8));
	const int32 h = G->Roster.Num() ? G->Roster[0] : 0; const float W = FMath::Min(420.f, (SH - 260) * 340 / 600), HH = W * 600 / 340, X = SW / 2 - W / 2, Y = SH / 2 - HH / 2 - 46; Tex(TEXT("T_UI_Glow"), X - 100, Y - 70, W + 200, HH + 140, A(Gold, 0.24f)); CarteHero(h, G->Gens.Num() ? G->Gens[0].Chroma : Moi().Chroma[h], X, Y, W, Moba::Heroes()[h].Name, Moi().Nom, 1, 1);
	const FString N = G->Terres && !G->Terres->NomMonde.IsEmpty() ? G->Terres->NomMonde : FString(Moba::Carte().Nom); Text(N, SW / 2, Y + HH + 44, 32, GoldHi, 1, Deco, true); const float L = 420; Rect(SW / 2 - L / 2, Y + HH + 78, L, 4, Hex(0x1A2530)); Rect(SW / 2 - L / 2, Y + HH + 78, L * Pc, 4, Teal); if (G->Terres) { Text(G->Terres->NumJour() > 1 ? FString::Printf(TEXT("Jour %d"), G->Terres->NumJour()) : FString(TEXT("Un monde neuf")), SW / 2, Y + HH + 104, 17, Mist, 1, Body, true); } (void)T;
}