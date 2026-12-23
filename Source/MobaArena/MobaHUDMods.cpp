// Les mods a l'ecran : ceux du dossier, ce qu'ils ajoutent, ce qui cloche, et la mise a jour des menus quand ils changent.
#include "MobaHUD.h"
#include "MobaCartes.h"
#include "MobaClient.h"
#include "MobaEnLigne.h"
#include "MobaGameMode.h"
#include "MobaMods.h"
#include "MobaUI.h"
#include "HAL/FileManager.h"
#include "HAL/PlatformProcess.h"

using namespace MobaUI;

/** Les tables viennent de changer : images relues, et rien de choisi qui n'existe plus. */
void AMobaHUD::SuitMods()
{
	if (TourVu == MobaMods::Tour()) { return; } TourVu = MobaMods::Tour(); Texs.Reset(); Teintes.Reset(); Precharge(); FMobaProfil& M = FMobaProfil::Moi(); const int32 Nh = Moba::Heroes().Num(), Nc = Moba::Cartes().Num();
	if (M.Carte >= Nc) { M.Carte = 0; } if (M.CarteSolo >= Nc) { M.CarteSolo = 0; } if (M.Hero >= Nh) { M.Hero = 0; } HoteCarte = HoteCarte < Nc ? HoteCarte : 0; Vedette = FMath::Min(Vedette, Nh); if (Picked >= Nh) { Picked = -1; }
	VoirHero = FiltreH = RuneVue = ShopSel = AchatH = PageCarte = -1; Banc.Reset(); for (int32& X : Allie) { X = -1; } Defils.Reset(); TailleSolo();
}
bool AMobaHUD::ClicMods(EAct Act, int32 Arg)
{
	const UMobaEnLigne* L = UMobaEnLigne::Get(this); const bool bLibre = !L || !L->EnLigne(); const TArray<FMobaMod>& Ms = MobaMods::Trouves();
	switch (Act)
	{
	case EAct::ModSel: ModVu = Arg; Defils.Remove(63); Son(); return true;
	case EAct::ModMet:
	{
		if (!bLibre || !Ms.IsValidIndex(Arg)) { return true; } ModVu = Arg; FMobaProfil& M = FMobaProfil::Moi(); const FMobaCarte& Ca = Moba::Cartes()[FMath::Clamp(M.Carte, 0, Moba::Cartes().Num() - 1)]; const FString Av = Ca.Cle ? Ca.Cle : Ca.Niveau;
		if (Moba::Carte().bMod) { Moba::OuvreCarte(this, 0); return true; }      // on ne retire pas la carte sur laquelle on se tient
		MobaMods::Active(Ms[Arg].Id, !MobaMods::Actif(Ms[Arg].Id)); MobaMods::Locaux(); M.Carte = FMath::Max(0, Moba::CarteDeNom(Av)); SuitMods(); Son(TEXT("S_Buff"), 0.4f); return true;
	}
	case EAct::ModDossier: IFileManager::Get().MakeDirectory(*MobaMods::Dossier(), true); FPlatformProcess::ExploreFolder(*MobaMods::Dossier()); Son(); return true;
	case EAct::ModRelis: if (bLibre && !Moba::Carte().bMod) { MobaMods::Trouves(true); MobaMods::Locaux(); SuitMods(); } Son(TEXT("S_Buff"), 0.4f); return true;
	case EAct::PageCartes: PageCarte = FMath::Max(0, PageCarte + Arg); Son(); return true;
	default: return false;
	}
}
void AMobaHUD::DrawMods()
{
	const UMobaEnLigne* L = UMobaEnLigne::Get(this); const bool bLibre = !L || !L->EnLigne(); const TArray<FMobaMod>& Ms = bLibre ? MobaMods::Trouves() : MobaMods::EnService(); const float CX = SW / 2, Y0 = SH / 2 - 420, HH = 830, LX = CX - 772, LW = 720, RX = LX + LW + 24, RW = 800;
	Cover(TEXT("T_UI_Accueil"), 1.06f, Drift * -16, FLinearColor(0.32f, 0.34f, 0.42f, 1)); Tex(TEXT("T_UI_Vignette"), 0, 0, SW, SH, FLinearColor(0, 0, 0, 0.8f)); Embers(12, Hex(0x7FD8E8)); const FLinearColor Fin = Hex(0x6B5630, 0.7f);
	Pane(LX, Y0, LW, HH, 0.95f, 1); Text(bLibre ? TEXT("Mods") : TEXT("Mods du serveur"), LX + 34, Y0 + 44, 31, GoldHi, 0, Deco, true); Rect(LX + 34, Y0 + 76, LW - 68, 1, Fin);
	const float RY = Y0 + 92, RH = 80, Vue = bLibre ? 620 : 700, D0 = Defile(62, LX + 24, RY, LW - 48, Vue, Ms.Num() * RH, RH);
	for (int32 i = 0; i < Ms.Num(); ++i)
	{
		const FMobaMod& M = Ms[i]; const float Y = RY + i * RH - D0; Al = Estompe(Y, RH, RY, RY + Vue); if (Al <= 0.02f) { continue; } const bool bS = ModVu == i, bO = Over(LX + 28, Y, LW - 70, RH - 8), bMis = !bLibre || MobaMods::Actif(M.Id); const float E = Ease(Key(1940, i), bS ? 1 : (bO ? 0.5f : 0));
		Rect(LX + 28, Y, LW - 70, RH - 8, FMath::Lerp(Hex(0x0B131C, 0.75f), Hex(0x1A3540, 0.9f), E)); Rect(LX + 28, Y, 3, RH - 8, bMis ? Teal : Hex(0x4A3E24)); if (Al > 0.5f) { Click(LX + 28, Y, LW - 70, RH - 8, EAct::ModSel, i); }
		float TX = LX + 50; if (bLibre) { Coche(bMis, TX, Y + (RH - 8) / 2, 28, Over(TX - 12, Y, 52, RH - 8)); if (Al > 0.5f) { Click(TX - 12, Y, 52, RH - 8, EAct::ModMet, i); } TX += 52; }
		Tient(M.Nom, TX, Y + 25, LW - 260, 22, bMis ? FMath::Lerp(Ivory, GoldHi, E) : FMath::Lerp(Mist, Bone, E), 0, Deco); Tient(M.Auteur.IsEmpty() ? FString::Printf(TEXT("Version %s"), *M.Version) : FString::Printf(TEXT("%s  ·  version %s"), *M.Auteur, *M.Version), TX, Y + 51, LW - 260, 15, Mist);
		const FMobaMod* Se = MobaMods::EnService().FindByPredicate([&M](const FMobaMod& X) { return X.Marque == M.Marque; }); const int32 Nr = Se ? Se->Soucis.Num() : M.Soucis.Num(); if (Nr) { Text(Nr > 1 ? FString::Printf(TEXT("%d remarques"), Nr) : FString(TEXT("1 remarque")), LX + LW - 62, Y + 36, 15, Hex(0xE8B060), 2, Body, true); }
	}
	Al = 1; if (!Ms.Num()) { Text(bLibre ? TEXT("Aucun mod pour le moment") : TEXT("Ce serveur joue sans mod"), LX + LW / 2, RY + 230, 23, Bone, 1, Deco, true); if (bLibre) { Text(TEXT("Déposez un mod dans le dossier, puis relisez-le."), LX + LW / 2, RY + 266, 16, Mist, 1, Body, true); } }
	if (bLibre) { Rect(LX + 34, Y0 + HH - 102, LW - 68, 1, Fin); Simple(TEXT("Ouvrir le dossier"), LX + 34, Y0 + HH - 78, 316, 52, EAct::ModDossier, 0, true); Simple(TEXT("Relire"), LX + LW - 350, Y0 + HH - 78, 316, 52, EAct::ModRelis); }
	// Le mod regarde
	Pane(RX, Y0, RW, HH, 0.95f, 1); ModVu = FMath::Clamp(ModVu, 0, FMath::Max(0, Ms.Num() - 1)); if (!Ms.IsValidIndex(ModVu)) { Glyph(TEXT("Livre"), RX + RW / 2, Y0 + 300, 90, Hex(0x4F6475)); Wrap(TEXT("Un mod ajoute des champions, des objets, des runes, des monstres, des cartes ou des modes de jeu. Tout s’écrit dans des fichiers texte et des images : le guide est dans le dossier des mods."), RX + 120, Y0 + 380, RW - 240, 19, Bone, true, 1); return; }
	const FMobaMod& V = Ms[ModVu]; const FMobaMod* Sv = MobaMods::EnService().FindByPredicate([&V](const FMobaMod& X) { return X.Marque == V.Marque; });
	Tient(V.Nom, RX + 40, Y0 + 58, RW - 80, 38, GoldHi, 0, Deco); Text(FString::Printf(TEXT("%s%sversion %s  ·  %s"), *V.Auteur, V.Auteur.IsEmpty() ? TEXT("") : TEXT("  ·  "), *V.Version, *(V.Taille > (1 << 20) ? FString::Printf(TEXT("%.1f Mo"), V.Taille / 1048576.0) : FString::Printf(TEXT("%d Ko"), (int32)FMath::Max<int64>(1, V.Taille >> 10)))), RX + 40, Y0 + 94, 16, Mist, 0, Body, true); Rect(RX + 40, Y0 + 118, RW - 80, 1, Fin);
	float Y = Wrap(V.Texte.IsEmpty() ? FString(TEXT("Pas de description.")) : V.Texte, RX + 40, Y0 + 134, RW - 80, 19, Ivory) + 28;
	Text(TEXT("Ce qu’il ajoute"), RX + 40, Y, 17, Gold, 0, Bold, true); Y += 34;
	if (!Sv) { Text(TEXT("Cochez-le pour le mettre en service."), RX + 40, Y, 17, Mist, 0, Body, true); Y += 34; }
	else
	{
		static const TCHAR* Un[6] = { TEXT("champion"), TEXT("objet"), TEXT("voie de runes"), TEXT("monstre"), TEXT("carte"), TEXT("mode de jeu") }; static const TCHAR* Pl[6] = { TEXT("champions"), TEXT("objets"), TEXT("voies de runes"), TEXT("monstres"), TEXT("cartes"), TEXT("modes de jeu") }; int32 k = 0;
		for (int32 i = 0; i < 6; ++i) { if (!Sv->Nb[i]) { continue; } const float X = RX + 40 + (k % 3) * 240, Yy = Y + (k / 3) * 74; Rect(X, Yy, 226, 62, Hex(0x0B131C, 0.8f)); Cadre(X, Yy, 226, 62, Hex(0x4A3E24)); Text(FString::FromInt(Sv->Nb[i]), X + 20, Yy + 31, 28, GoldHi, 0, Bold, true); Tient(Sv->Nb[i] > 1 ? Pl[i] : Un[i], X + 66, Yy + 31, 150, 17, Bone); ++k; } if (!k) { Text(TEXT("Rien pour l’instant."), RX + 40, Y, 17, Mist, 0, Body, true); Y += 34; } else { Y += ((k + 2) / 3) * 74 + 18; }
	}
	const TArray<FString>& So = Sv ? Sv->Soucis : V.Soucis; if (!So.Num()) { return; }
	Text(TEXT("À corriger"), RX + 40, Y, 17, Hex(0xE8B060), 0, Bold, true); Y += 24; const float Bas = Y0 + HH - 30; float Tot = 0; for (const FString& T : So) { Tot += Wrap(T, 0, 0, RW - 110, 16, Bone, false) + 10; } const float D1 = Defile(63, RX + 36, Y, RW - 72, Bas - Y, Tot, 60); float Yy = Y - D1;
	for (const FString& T : So) { const float Hh = Wrap(T, 0, 0, RW - 110, 16, Bone, false); Al = Estompe(Yy, Hh, Y, Bas); if (Al > 0.02f) { Rect(RX + 42, Yy + 8, 4, 4, Hex(0xE8B060)); Wrap(T, RX + 58, Yy, RW - 110, 16, Bone); } Yy += Hh + 10; } Al = 1;
}
