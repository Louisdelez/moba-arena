// Reglages et boutique : les deux grandes fenetres de la partie, rangees comme dans League of Legends.
#include "MobaHUD.h"
#include "MobaLangue.h"
#include "MobaArena.h"
#include "MobaEnLigne.h"
#include "MobaGameMode.h"
#include "MobaHero.h"
#include "MobaPlayerController.h"
#include "MobaReglages.h"
#include "MobaRunes.h"
#include "MobaUI.h"
#include "InputCoreTypes.h"
#include "Kismet/KismetSystemLibrary.h"

using namespace MobaUI;

namespace
{
	const FMobaOption* Option(int32 Id) { return MobaOpt::Liste().FindByPredicate([Id](const FMobaOption& D) { return (int32)D.Id == Id; }); }
	/** Traduits tous ensemble : « Haut » seul est aussi une direction. */
	TArray<FString> Choix(const FMobaOption& D) { FString C = D.Choix; if (C == TEXT("*")) { return MobaOpt::Resolutions(); } C = MobaLangue::Tr(C); TArray<FString> L; C.ParseIntoArray(L, TEXT("|")); return L; }
	/** Sorts et objets qui ont un lancement rapide : quatre sorts, deux sorts d'invocateur, six objets, la balise. */
	EOpt Rapide(int32 i) { return i < 6 ? (EOpt)((int32)EOpt::RapideQ + i) : (EOpt)((int32)EOpt::RapideO1 + i - 6); }
	/** Rang d'une touche parmi celles qui lancent quelque chose, ou -1. */
	int32 RangRapide(ETouche T) { const int32 I = (int32)T; if (I < 6) { return I; } if (T == ETouche::Objet) { return 6; } return T >= ETouche::Objet2 && T <= ETouche::Balise ? 7 + I - (int32)ETouche::Objet2 : -1; }

	// --- Boutique ---
	const TCHAR* Classes[7] = { TEXT("Toutes"), TEXT("Combattant"), TEXT("Tireur"), TEXT("Assassin"), TEXT("Mage"), TEXT("Tank"), TEXT("Soutien") };
	constexpr int32 NF = 14;
	const TCHAR* FiltreNom[NF] = { TEXT("Attaque"), TEXT("Critique"), TEXT("Vitesse d'attaque"), TEXT("Létalité et pénétration"), TEXT("Vol de vie"), TEXT("Puissance"), TEXT("Pénétration magique"), TEXT("Mana"), TEXT("Hâte des sorts"), TEXT("Vie"), TEXT("Armure"), TEXT("Résistance magique"), TEXT("Soins et boucliers"), TEXT("Vitesse") };
	const TCHAR* FiltreImg[NF] = { TEXT("T_UI_sAD"), TEXT("T_UI_sCR"), TEXT("T_UI_sAS"), TEXT("T_UI_sLT"), TEXT("T_UI_sLS"), TEXT("T_UI_sAP"), TEXT("T_UI_sPM"), TEXT("T_UI_GGoutte"), TEXT("T_UI_sCD"), TEXT("T_UI_GPlus"), TEXT("T_UI_sAR"), TEXT("T_UI_sMR"), TEXT("T_UI_sSO"), TEXT("T_UI_sMS") };
	const uint32 FiltreCol[NF] = { 0xE79A48, 0xE0604A, 0xE5CB72, 0xC9786A, 0xDD5148, 0x9C95F2, 0xB07AE0, 0x5C9DF0, 0xC6CCD0, 0x5FCB74, 0xDDBA52, 0x5FBFDC, 0x7FE0B0, 0xC8A56C };
	uint32 Bits(const FMobaItem& I)
	{
		const FMobaStats& B = I.Bonus; uint32 R = 0; auto P = [&R](int32 k, bool b) { if (b) { R |= 1u << k; } };
		P(0, B.AD > 0); P(1, B.Crit > 0 || B.DegCrit > 0); P(2, B.AS > 0); P(3, B.Letalite > 0 || B.PenArm > 0); P(4, B.LifeSteal > 0 || B.Omni > 0); P(5, B.AP > 0); P(6, B.PenMag > 0 || B.PenMagPct > 0); P(7, B.Mana > 0 || B.ManaRegen > 0); P(8, B.Hate > 0); P(9, B.HP > 0 || B.HPRegen > 0 || I.Ef(EEff::Potion)); P(10, B.Armor > 0); P(11, B.MR > 0); P(12, B.SoinP > 0); P(13, B.MS > 0 || B.MSPct > 0); return R;
	}
	bool Convient(const FMobaItem& I, int32 Classe)
	{
		if (Classe == 0 || I.Conso() || I.Rang == 6 || I.Ef(EEff::Jungle)) { return true; }
		const uint32 B = Bits(I); auto A1 = [B](int32 k) { return ((B >> k) & 1) != 0; }; const bool bAD = A1(0), bCrit = A1(1), bAS = A1(2), bLet = A1(3), bVol = A1(4), bAP = A1(5) || A1(6), bMana = A1(7), bCD = A1(8), bVie = A1(9), bDef = A1(10) || A1(11), bSoin = A1(12), bMS = A1(13), bRien = !bAD && !bCrit && !bAS && !bLet && !bVol && !bAP && !bSoin;
		switch (Classe)
		{
		case 1: return !bCrit && !bAP && !bSoin && !(bLet && !bVie) && (bAD || bAS || bVol || (bRien && !bMana));
		case 2: return !bAP && !bSoin && !(bVie && !bAD) && !bDef && (bAD || bAS || bCrit || bVol || (bMS && bRien));
		case 3: return !bAP && !bSoin && !bAS && !bCrit && !bDef && (bAD || bLet || (bMS && bRien) || (bCD && bRien && !bVie && !bMana));
		case 4: return !bAD && !bAS && !bSoin && (bAP || (bMana && !bDef) || (bRien && (bMS || (bCD && !bVie && !bDef))));
		case 5: return bRien && !(bMana && !bVie && !bDef);
		default: return !bAD && !bAS && !bCrit && (bSoin || (bMana && (bAP || bCD || !bVie)) || (bRien && (bCD || bMS || I.Cost < 1300)) || I.Ef(EEff::Quete) || I.Ef(EEff::QueteFin));
		}
	}
	const TCHAR* Familles[7] = { TEXT("Consommables"), TEXT("Pour commencer"), TEXT("Bottes"), TEXT("Objets de base"), TEXT("Objets avancés"), TEXT("Objets majeurs"), TEXT("Balises gratuites") };
	/** Un objet complet et celui qu'il devient quand la larme est pleine. */
	bool Porte(const AMobaHero* H, int32 B) { return H->Items.Contains(B) || (B == 174 && H->Items.Contains(175)) || (B == 176 && H->Items.Contains(177)) || (B == 192 && H->Items.Contains(193)); }
}

// ================================================================= Reglages
void AMobaHUD::OuvreReglages(bool b)
{
	if (bSettings == b) { return; }
	bSettings = b; Attente = Traine = ListeO = -1; bAskLeave = bAskDefaut = false; Champ = 0; Son(b ? TEXT("U_ouvre") : TEXT("U_retour"));
	if (b) { MobaOpt::Relit(); } else { MobaOpt::Sauve(); }
	if (G && PC && PC->bMenu != b && (!b || G->Phase == EMobaPhase::Playing)) { PC->SetGamePaused(b); }      // une partie finie pendant les reglages les laisse se fermer
}
void AMobaHUD::SaisieTouche(const FKey& K, uint8 M)
{
	if (Attente < 0) { return; }
	const ETouche T = (ETouche)Attente; Attente = -1;
	if (K == EKeys::Escape && T != ETouche::Menu) { return; }
	if ((K == EKeys::Delete || K == EKeys::BackSpace) && T != ETouche::Menu) { MobaOpt::Lie(T, FKey(), 0); } else { MobaOpt::Lie(T, K, M); }
	MobaOpt::Sauve(); Son();
}
void AMobaHUD::DrawSettings()
{
	static float Long[6] = {};
	const float Own = Al, W = 1160, H = FMath::Min(880.f, SH - 40), X = FMath::RoundToFloat(SW / 2 - W / 2), Y = FMath::RoundToFloat(SH / 2 - H / 2) + 10 * (1 - Own);
	const FLinearColor Trait = Hex(0x6B5630, 0.8f); const bool bPartie = G->Phase == EMobaPhase::Playing;
	Rect(0, 0, SW, SH, FLinearColor(0.0004f, 0.0008f, 0.0016f, 0.74f)); Click(0, 0, SW, SH, EAct::Block);
	Frame(X, Y, W, H); Text(TEXT("Réglages"), X + 34, Y + 38, 29, GoldHi, 0, Deco, true); RoundButton(TEXT("Close"), X + W - 36, Y + 36, 14, EAct::CloseSettings); Rect(X + 10, Y + 72, W - 20, 1, Trait);

	// Pages
	for (int32 i = 0; i < MobaOpt::Pages().Num(); ++i)
	{
		const float TX = X + 12, TY = Y + 88 + i * 52, TW = 226; const bool bS = i == RegPage; const float E = Ease(Key(1300, i), bS ? 1 : (Over(TX, TY, TW, 48) ? 0.55f : 0));
		if (E > 0) { Tex(TEXT("T_UI_FadeS"), TX, TY, TW, 48, Hex(0xC8923C, 0.26f * E)); } if (bS) { Rect(TX, TY, 3, 48, GoldHi); }
		Text(MobaOpt::Pages()[i], TX + 24, TY + 24, 19, FMath::Lerp(Bone, GoldHi, E), 0, Bold, true); Click(TX, TY, TW, 48, EAct::RegPage, i);
	}
	Rect(X + 248, Y + 73, 1, H - 73 - 82, Trait);

	// Contenu de la page, qui defile et s'efface aux bords
	const float CX = X + 282, CW = W - 282 - 52, Top = Y + 84, Bas = Y + H - 92, Demi = CW / 2; float Q = Top + 6 - Defile(20 + RegPage, CX, Top, CW, Bas - Top, Long[RegPage], 110); const float Debut = Q;
	FString Bulle, BulleT; float BX = 0, BY = 0; int32 Col = 0; FString Groupe;
	auto Vu = [&](float RH) { const float V = Estompe(Q, RH, Top - 4, Bas + 4); Al = Own * V; return V > 0.02f; };
	auto Clic = [&](float RX, float RW, float RH, EAct Ac, int32 Arg) { if (Al > 0.5f * Own && ListeO < 0) { Click(RX, Q, RW, RH, Ac, Arg); return Over(RX, Q, RW, RH) && Mouse.Y > Top && Mouse.Y < Bas; } return false; };
	auto Aide = [&](const TCHAR* Nom, const TCHAR* T, float RX, float RW) { if (T[0]) { BulleT = Nom; Bulle = T; BX = RX + RW / 2; BY = Q - 8; } };
	auto Rang = [&](float RH) { if (Col) { Col = 0; Q += RH; } };
	auto Titre = [&](const TCHAR* T, float RH) { Rang(RH); if (Q > Debut + 1) { Q += 14; } if (Vu(38)) { Text(T, CX, Q + 17, 18.5f, Gold, 0, Bold, true); Rect(CX, Q + 34, CW, 1, Hex(0x6B5630, 0.55f)); } Q += 46; };

	auto Dessine = [&](const FMobaOption& D)
	{
		if (Groupe != D.Groupe) { Groupe = D.Groupe; Titre(D.Groupe, 36); }
		const int32 Id = (int32)D.Id; const float V = MobaOpt::Val(D.Id);
		if (D.Type == 0)
		{
			const float RX = CX + Col * Demi;
			if (Vu(36)) { const bool bO = Clic(RX, Demi - 12, 36, EAct::Opt, Id); Coche(V > 0.5f, RX + 2, Q + 18, 19, bO); Tient(D.Nom, RX + 32, Q + 18, Demi - 50, 16.5f, bO ? Ivory : Clair); if (bO) { Aide(D.Nom, D.Aide, RX, Demi - 12); } }
			if (Col) { Q += 36; } Col ^= 1; return;
		}
		Rang(36); const float RH = 42, BXo = CX + 330;
		if (!Vu(RH)) { Q += RH; return; }
		Tient(D.Nom, CX + 2, Q + RH / 2, 316, 16.5f, Clair); if (Over(CX, Q, 320, RH)) { Aide(D.Nom, D.Aide, CX, 320); }
		if (D.Type == 1)
		{
			const float TW = CW - 330 - 74, F = (V - D.Min) / FMath::Max(0.001f, D.Max - D.Min), CY = Q + RH / 2; Curseurs.Add(Id, FVector2D(BXo * S, TW * S));
			const bool bO = Clic(BXo - 12, TW + 24, RH, EAct::Glisse, Id) || Traine == Id;
			Rect(BXo, CY - 3, TW, 6, FLinearColor(0.0014f, 0.0024f, 0.0045f, 1)); Cadre(BXo - 1, CY - 4, TW + 2, 8, Hex(0x4A3E24)); Rect(BXo, CY - 2, TW * F, 4, bO ? GoldHi : Hex(0xB48A3E));
			Tex(TEXT("T_UI_Disc"), BXo + TW * F - 10, CY - 10, 20, 20, FLinearColor(0, 0, 0, 0.9f)); Tex(TEXT("T_UI_Disc"), BXo + TW * F - 8, CY - 8, 16, 16, bO ? GoldHi : Gold); Tex(TEXT("T_UI_Disc"), BXo + TW * F - 4, CY - 4, 8, 8, Hex(0x3A2B12));
			Text(FString::FromInt(FMath::RoundToInt(V)), CX + CW - 4, CY, 16.5f, Ivory, 2, Bold, true);
		}
		else
		{
			const float BW = 340; const bool bL = ListeO == Id, bO = Clic(BXo, BW, RH - 6, EAct::Liste, Id) || bL; const TArray<FString> L = Choix(D); if (bL) { ListeP = FVector4f(BXo, Q + RH - 5, BW, Al); }
			Rect(BXo, Q + 3, BW, RH - 8, FLinearColor(0.0014f, 0.0024f, 0.0045f, 0.96f)); Cadre(BXo, Q + 3, BW, RH - 8, bO ? Hex(0xC8AA6E) : Hex(0x5A4A2A));
			{ const MobaLangue::FBrut Tel; Tient(L.IsValidIndex((int32)V) ? L[(int32)V] : FString(), BXo + 14, Q + RH / 2 - 1, BW - 54, 16, bO ? Ivory : Clair); } Glyph(TEXT("Chevron"), BXo + BW - 20, Q + RH / 2 - 1, 14, bO ? GoldHi : Mist, bL ? 180 : 0);
		}
		Q += RH;
	};
	auto DessineTouches = [&](int32 Gr)
	{
		Titre(MobaOpt::GroupesTouches()[Gr], 40);
		if (Gr == 0)
		{
			bool bTout = true; for (int32 i = 0; i < 6; ++i) { bTout &= MobaOpt::Oui(Rapide(i)); }
			Q -= 46; if (Vu(38)) { const float TW = Measure(TEXT("Lancement rapide pour tous"), 15, Body).X + 30, TX = CX + CW - TW; const bool bO = Clic(TX, TW, 32, EAct::ViteTout, bTout ? 0 : 1); Coche(bTout, TX, Q + 17, 17, bO); Text(TEXT("Lancement rapide pour tous"), TX + 26, Q + 17, 15, bO ? Ivory : Clair, 0, Body, true); if (bO) { Aide(TEXT("Lancement rapide"), TEXT("Le sort part dès que la touche est enfoncée, vers le curseur. Sinon, la touche montre la visée et le clic gauche lance."), TX, TW); } } Q += 46;
		}
		for (const FMobaTouche& T : MobaOpt::Touches())
		{
			if (T.Groupe != Gr) { continue; }
			const float RX = CX + Col * Demi, RW = Demi - 18, KW = 118; const int32 Id = (int32)T.Id; const int32 Vi = RangRapide(T.Id); const bool bVite = Vi >= 0, bAtt = Attente == Id;
			if (Vu(40))
			{
				const float KX = RX + RW - KW - (bVite ? 34 : 0); Tient(T.Nom, RX + 2, Q + 20, KX - RX - 14, 16, Clair);
				const bool bO = Clic(KX, KW, 34, EAct::Touche, Id) || bAtt; Rect(KX, Q + 4, KW, 31, bAtt ? Hex(0x3A2B12) : FLinearColor(0.0014f, 0.0024f, 0.0045f, 0.96f)); Cadre(KX, Q + 4, KW, 31, bO ? Hex(0xE4C584) : Hex(0x5A4A2A));
				if (!bAtt || FMath::Fmod(GetWorld()->GetRealTimeSeconds(), 0.9f) < 0.6f) { Tient(bAtt ? FString(TEXT("Appuyez…")) : MobaOpt::Nom(T.Id, false), KX + KW / 2, Q + 19.5f, KW - 12, 15.5f, bAtt ? GoldHi : (bO ? Ivory : Bone), 1, Bold); }
				if (bVite) { const bool bC = Clic(RX + RW - 26, 30, 38, EAct::Opt, (int32)Rapide(Vi)); Coche(MobaOpt::Oui(Rapide(Vi)), RX + RW - 22, Q + 19.5f, 19, bC); if (bC) { Aide(TEXT("Lancement rapide"), TEXT("Le sort part dès que la touche est enfoncée, vers le curseur."), RX + RW - 26, 30); } }
			}
			if (Col) { Q += 40; } Col ^= 1;
		}
		Rang(40);
	};

	if (RegPage == 0)
	{
		for (const FMobaOption& D : MobaOpt::Liste()) { if (D.Id == EOpt::Methode) { Dessine(D); } }
		DessineTouches(0); for (const FMobaOption& D : MobaOpt::Liste()) { if (D.Page == 0 && D.Id != EOpt::Methode && D.Nom[0]) { Dessine(D); } } Rang(36); Groupe.Empty();
		for (int32 Gr = 1; Gr < MobaOpt::GroupesTouches().Num(); ++Gr) { if (Gr != 3 || MobaOpt::Clavier()) { DessineTouches(Gr); } }
	}
	else { for (const FMobaOption& D : MobaOpt::Liste()) { if (D.Page == RegPage && (D.Id != EOpt::Latence || MobaOpt::Reflexe())) { Dessine(D); } } Rang(36); }
	Long[RegPage] = Q - Debut + 22; Al = Own;

	// Pied : valeurs d'usine, quitter, terminer
	const float PY = Y + H - 64; Rect(X + 10, Y + H - 82, W - 20, 1, Trait);
	Simple(bAskDefaut ? TEXT("Confirmer ?") : TEXT("Valeurs par défaut"), X + 24, PY, 224, 44, EAct::Defaut, 0, bAskDefaut);
	if (bPartie) { Simple(bAskLeave ? TEXT("Quitter vraiment ?") : (G->Terres ? (!UMobaEnLigne::Get(this) || !UMobaEnLigne::Get(this)->EnLigne() ? TEXT("Sauver et quitter") : (UMobaEnLigne::Get(this)->Heberge() ? TEXT("Fermer le monde") : TEXT("Quitter le monde"))) : TEXT("Quitter la partie")), X + W - 500, PY, 236, 44, EAct::Leave, 0, bAskLeave); if (const UMobaEnLigne* Le = UMobaEnLigne::Get(this); bAskLeave && Le && (Le->PartieDuCentral() || (Le->EnPartie() && Co() && Co()->Manche)) && Le->Accompagne() && G->Phase == EMobaPhase::Playing) { Tooltip(TEXT("Votre équipe jouera sans vous"), FString(), TEXT("Vous ne pourrez pas lancer une autre partie avant la fin de celle-ci. Rester absent baisse votre honneur et ralentit vos prochaines recherches."), X + W - 382, PY - 8); } }
	Simple(TEXT("Terminé"), X + W - 248, PY, 224, 44, EAct::CloseSettings, 1, true); if (bPartie) { BoutonInvite(X + W / 2 - 126, PY, 210); }

	// Curseur tenu par la souris
	if (Traine >= 0)
	{
		const FMobaOption* D = Option(Traine); const FVector2D* C = Curseurs.Find(Traine);
		if (D && C && PC->IsInputKeyDown(EKeys::LeftMouseButton)) { const float F = FMath::Clamp((float)((Souris.X - C->X) / FMath::Max(1.0, C->Y)), 0.f, 1.f), V = FMath::GridSnap(FMath::Lerp(D->Min, D->Max, F), D->Pas); if (V != MobaOpt::Val(D->Id)) { MobaOpt::Met(D->Id, V); MobaOpt::Applique(this, D->Id); } }
		else { Traine = -1; MobaOpt::Sauve(); }
	}
	// Liste ouverte, par-dessus tout
	if (const FMobaOption* D = ListeO >= 0 ? Option(ListeO) : nullptr)
	{
		const TArray<FString> L = Choix(*D); const float RH = 34, LH = FMath::Min(10, L.Num()) * RH; float LX = ListeP.X, LY = ListeP.Y; const float LW = ListeP.Z; if (LY + LH + 8 > Y + H) { LY -= LH + 48; }
		Click(0, 0, SW, SH, EAct::Liste, -1); Slice(TEXT("T_UI_Shadow"), LX - 24, LY - 16, LW + 48, LH + 44, 40, 0.46f, FLinearColor(0, 0, 0, 0.7f)); Rect(LX, LY, LW, LH + 6, FLinearColor(0.0022f, 0.0038f, 0.0070f, 1)); Cadre(LX, LY, LW, LH + 6, Hex(0x8A6F3C));
		const float D0 = Defile(19, LX, LY + 3, LW - 18, LH, L.Num() * RH, RH);
		for (int32 i = 0; i < L.Num(); ++i)
		{
			const float RY = LY + 3 + i * RH - D0; if (RY < LY - 1 || RY + RH > LY + LH + 6) { continue; }
			const bool bO = Over(LX + 1, RY, LW - 20, RH), bS = i == MobaOpt::Num(D->Id); if (bO || bS) { Rect(LX + 1, RY, LW - 2, RH, Hex(0xC8923C, bO ? 0.24f : 0.12f)); }
			{ const MobaLangue::FBrut Tel; Text(L[i], LX + 14, RY + RH / 2, 16, bS ? GoldHi : (bO ? Ivory : Clair), 0, Body, true); } Click(LX, RY, LW - 18, RH, EAct::ListePick, i);
		}
	}
	else if (Attente < 0 && Traine < 0 && !Bulle.IsEmpty()) { Tooltip(BulleT, FString(), Bulle, BX, BY); }
}
bool AMobaHUD::ClicReglages(EAct Act, int32 Arg, bool bRight)
{
	AMobaHero* Me = G->PlayerHero;
	switch (Act)
	{
	case EAct::Settings: OuvreReglages(true); Son(); return true;
	case EAct::Resume: case EAct::CloseSettings: OuvreReglages(false); Son(); return true;
	case EAct::RegPage: RegPage = Arg; ListeO = Attente = -1; Son(); return true;
	case EAct::Opt: { const EOpt O = (EOpt)Arg; MobaOpt::Met(O, MobaOpt::Oui(O) ? 0 : 1); MobaOpt::Applique(this, O); MobaOpt::Sauve(); Son(); return true; }
	case EAct::ViteTout: for (int32 i = 0; i < 6; ++i) { MobaOpt::Met(Rapide(i), Arg); } MobaOpt::Sauve(); Son(); return true;
	case EAct::Glisse: Traine = Arg; return true;
	case EAct::Liste: ListeO = ListeO == Arg ? -1 : Arg; Son(); return true;
	case EAct::ListePick: if (ListeO >= 0) { const EOpt O = (EOpt)ListeO; MobaOpt::Met(O, Arg); MobaOpt::Applique(this, O); MobaOpt::Sauve(); ListeO = -1; Son(); } return true;
	case EAct::Touche: Attente = Attente == Arg ? -1 : Arg; Son(); return true;
	case EAct::Defaut: if (!bAskDefaut) { bAskDefaut = true; } else { bAskDefaut = false; MobaOpt::Usine(RegPage); MobaOpt::Sauve(); for (const FMobaOption& D : MobaOpt::Liste()) { if (D.Page == RegPage && D.Id != EOpt::Fenetre && D.Id != EOpt::Resolution) { MobaOpt::Applique(this, D.Id); } } } Son(); return true;
	case EAct::Leave:
	{
		if (UMobaEnLigne* Le = UMobaEnLigne::Get(this); Le && Le->PartieDuCentral()) { return ClicLigne(Act, Arg, bRight); } UMobaEnLigne* L = UMobaEnLigne::Get(this); const bool bL = L && L->EnLigne(); if (!bAskLeave && G->Phase != EMobaPhase::Ended && (bL || !G->Terres)) { bAskLeave = true; Son(); return true; }
		bAskLeave = false; OuvreReglages(false); if (bL) { L->Quitte(); } else { G->Restart(false); } return true;
	}

	// Boutique
	case EAct::SelectItem:
	{
		if (bRight) { ShopSel = Arg; Acheter(Arg); return true; }
		const double T = FApp::GetCurrentTime(); if (ShopSel == Arg && T - ShopClick < 0.35) { ShopClick = 0; Acheter(Arg); } else { ShopSel = Arg; ShopClick = T; ShopSac = -1; Son(TEXT("S_Click"), 0.3f); } return true;
	}
	case EAct::BuySelected: Acheter(ShopSel); return true;
	case EAct::UndoBuy: if (Me && Me->UndoBuy()) { if (Moba::Essai()) { UE_LOG(LogMoba, Display, TEXT("ANNULE %d or"), (int32)Me->Gold); } Son(TEXT("S_Gold"), 0.6f); ShopSac = -1; } return true;
	case EAct::SellItem:
		if (!Me || !Me->Items.IsValidIndex(Arg)) { ShopSac = -1; return true; }
		if (bRight) { if (Me->Sell(Arg)) { Son(TEXT("S_Gold"), 0.6f); } ShopSac = -1; } else { ShopSac = Arg; ShopSel = Me->Items[Arg]; Son(TEXT("S_Click"), 0.3f); } return true;
	case EAct::SellSel: if (Me && Me->Sell(ShopSac)) { Son(TEXT("S_Gold"), 0.6f); } ShopSac = -1; return true;
	case EAct::ShopTab: ShopOng = Arg; Textes[3].Empty(); Son(); return true;
	case EAct::ShopClasse: ShopClasse = Arg; Son(); return true;
	case EAct::ShopFiltre: if (Arg < 0) { ShopFiltres = 0; } else { ShopFiltres ^= 1u << Arg; } Son(); return true;
	default: return false;
	}
}

// ================================================================= Boutique
/** Ce qu'il faut acheter maintenant ; Suite : les objets majeurs a viser ensuite. */
TArray<int32> AMobaHUD::Conseils(TArray<int32>* Suite) const
{
	const AMobaHero* H = G->PlayerHero; const FMobaHeroDef& D = H->Def(); const TArray<FMobaItem>& All = Moba::Items(); TArray<int32> R, But;
	for (int32 B : D.Build) { if (!Porte(H, B)) { But.Add(B); } }
	if (Suite) { *Suite = But; }
	if (!H->Items.Num()) { if (H->Invo[0] == Invo::Foudre || H->Invo[1] == Invo::Foudre) { R.Append({ 55, 56, 57 }); } else { R.Add(D.Role == TEXT("Soutien") ? 54 : D.Debut); } R.Add(0); }
	if (H->Ef(EEff::Quete) && H->QueteN() >= 900) { R.Append({ 209, 210, 211, 212, 213 }); }
	// Les pieces de l'objet vise, de la moins chere a la plus chere, puis l'objet lui-meme
	TArray<int32> Inv = H->Items; int32 N = 0;
	for (int32 B : But)
	{
		if (N++ >= 2) { break; }
		TArray<int32> P; TFunction<void(int32)> Voit = [&](int32 K) { for (int32 C : All[K].De) { const int32 F = Inv.Find(C); if (F != INDEX_NONE) { Inv[F] = -1; continue; } P.AddUnique(C); Voit(C); } };
		Voit(B); P.Sort([&](int32 A1, int32 B1) { return All[A1].Cost < All[B1].Cost; }); for (int32 K : P) { if (All[K].Rang != 2 || !H->Items.ContainsByPredicate([&](int32 Q) { return All[Q].Rang == 2; })) { R.AddUnique(K); } } R.AddUnique(B);
	}
	if (H->Items.Num() && H->Potions() < 1 && H->Level < 9) { R.Insert(0, 0); } if (H->Level >= 6 && !H->Items.Contains(41)) { R.Add(41); }
	if (R.Num() > 10) { R.SetNum(10); } if (!R.Num()) { R.Add(0); }
	return R;
}
void AMobaHUD::SelectBestItem()
{
	const TArray<int32> R = Conseils(); ShopSel = R[0]; ShopSac = -1; float P = 0;
	for (int32 I : R) { const float C = G->PlayerHero->Prix(I); if (!Moba::Items()[I].Conso() && G->PlayerHero->Gold >= C && C > P) { P = C; ShopSel = I; } }
}
void AMobaHUD::Acheter(int32 I)
{
	AMobaHero* H = G->PlayerHero; if (!H || !Moba::Items().IsValidIndex(I)) { return; }
	if (MobaOpt::Oui(EOpt::AchatPieces) && H->Gold < H->Prix(I)) { const int32 P = H->Piece(I); if (P >= 0) { I = P; } }
	if (H->Buy(I)) { Son(TEXT("U_achat"), 0.7f); ShopSac = -1; } else { PC->Say(H->Refus(I)); Son(TEXT("U_erreur"), 0.4f); }
}
void AMobaHUD::BulleObjet(int32 I, float CX, float Bottom, const FString& Pied)
{
	const FMobaItem& It = Moba::Items()[I]; TArray<FString> L; It.Desc.ParseIntoArray(L, TEXT(", ")); const float W = 330, HT = It.Texte.IsEmpty() ? 0 : Wrap(It.Texte, 0, 0, W - 32, 14.5f, Bone, false) + 8, H = 76 + L.Num() * 21 + HT + (Pied.IsEmpty() ? 0 : 28), X = FMath::Clamp(CX - W / 2, 10.f, SW - W - 10), Y = FMath::Max(8.f, Bottom - H);
	Pane(X, Y, W, H, 1, 1); Case(FString::Printf(TEXT("T_UI_I%d"), I), X + 14, Y + 13, 42, FLinearColor::White, false); Tient(It.Name, X + 70, Y + 24, W - 84, 17.5f, GoldHi, 0, Bold); if (It.Cost > 0) { Tex(TEXT("T_UI_Coin"), X + 69, Y + 35, 18, 18, FLinearColor::White); Text(FString::FromInt(It.Cost), X + 91, Y + 44, 14.5f, Hex(0xE9C878), 0, Bold, true); } else { Text(TEXT("Gratuit"), X + 70, Y + 44, 14.5f, Mist, 0, Body, true); }
	for (int32 i = 0; i < L.Num(); ++i) { Text(L[i], X + 16, Y + 76 + i * 21, 15, Hex(0xA9D9AC), 0, Body, true); }
	if (HT > 0) { Wrap(It.Texte, X + 16, Y + 66 + L.Num() * 21, W - 32, 14.5f, Bone); }
	if (!Pied.IsEmpty()) { Rect(X + 14, Y + H - 32, W - 28, 1, Hex(0x6B5630, 0.6f)); Text(Pied, X + 16, Y + H - 17, 13.5f, Mist, 0, Body, true); }
}
void AMobaHUD::DrawShop()
{
	AMobaHero* H = G->PlayerHero; const TArray<FMobaItem>& Its = Moba::Items(); const float Own = Al; const int32 NHits = Hits.Num(), NZones = Zones.Num();
	const float W = 1220, HH = 860, LW = 800, X = FMath::RoundToFloat(SW * 0.5f - W / 2) - 30 * (1 - Own), Y = FMath::RoundToFloat(FMath::Max(16.f, SH * 0.46f - HH / 2)); const FLinearColor Trait = Hex(0x6B5630, 0.8f), Fin = Hex(0x6B5630, 0.45f), Or = Hex(0xE9C878);
	Frame(X, Y, W, HH); Click(X - 4, Y - 4, W + 8, HH + 8, EAct::Block); int32 TipF = -1, Survol = -1; float SvX = 0, SvY = 0;

	// Un objet : son image, son prix (composants deduits), une coche s'il est deja porte
	auto Objet = [&](int32 I, float TX, float TY, float Z, float V)
	{
		const float P = H->Prix(I); const bool bO = Over(TX - 5, TY - 4, Z + 10, Z + 26) && V > 0.5f, bAff = H->Gold >= P, bSel = I == ShopSel, bA = H->Items.Contains(I) || H->Balise == I;
		Al = Own * V; if (bO || bSel) { Rect(TX - 5, TY - 5, Z + 10, Z + 27, Hex(bSel ? 0x9A7434 : 0x53616A, bSel ? 0.34f : 0.26f)); }
		Case(FString::Printf(TEXT("T_UI_I%d"), I), TX, TY, Z, bAff || bA ? FLinearColor::White : FLinearColor(0.32f, 0.33f, 0.37f), bSel);
		if (bA) { Tex(TEXT("T_UI_Disc"), TX + Z - 15, TY - 3, 18, 18, FLinearColor(0, 0, 0, 0.9f)); Glyph(TEXT("Coche"), TX + Z - 6, TY + 6, 13, Hex(0x7BE08C)); }
		Text(P > 0 ? FString::FromInt((int32)P) : FString(TEXT("0")), TX + Z / 2, TY + Z + 13, 14, bAff ? Or : Fog, 1, Bold, true); Al = Own;
		if (V > 0.5f) { Click(TX - 5, TY - 4, Z + 10, Z + 26, EAct::SelectItem, I); if (bO) { Survol = I; SvX = TX + Z / 2; SvY = TY - 8; } }
	};

	// Onglets et recherche
	const TCHAR* Onglets[2] = { TEXT("Recommandé"), TEXT("Tous les objets") }; float OX = X + 26; const bool bCherche = !Textes[3].TrimStartAndEnd().IsEmpty(); const int32 Page = bCherche ? 1 : ShopOng;
	for (int32 i = 0; i < 2; ++i)
	{
		const float TW = Measure(Onglets[i], 21, Deco).X; const bool bS = i == Page; const float E = Ease(Key(1330, i), bS ? 1 : (Over(OX - 12, Y + 6, TW + 24, 48) ? 0.6f : 0));
		Text(Onglets[i], OX, Y + 32, 21, FMath::Lerp(Mist, GoldHi, E), 0, Deco, true); if (bS) { Rect(OX - 4, Y + 55, TW + 8, 3, GoldHi); } Click(OX - 12, Y + 6, TW + 24, 50, EAct::ShopTab, i); OX += TW + 40;
	}
	Zone(3, TEXT("Chercher un objet"), X + LW - 262, Y + 13, 242, 34); Rect(X + 8, Y + 58, W - 16, 1, Trait); Rect(X + LW, Y + 59, 1, HH - 59 - 92, Trait); RoundButton(TEXT("Close"), X + W - 32, Y + 30, 13, EAct::CloseShop);

	if (Page == 0)
	{
		TArray<int32> Suite; const TArray<int32> C = Conseils(&Suite); float RY = Y + 84;
		auto Rangee = [&](const FString& T, const TArray<int32>& L, float Z) { Text(T, X + 28, RY, 17, Gold, 0, Bold, true); Rect(X + 28, RY + 16, LW - 56, 1, Fin); for (int32 i = 0; i < L.Num(); ++i) { Objet(L[i], X + 32 + i * (Z + 18), RY + 30, Z, 1); } RY += Z + 80; };
		Rangee(H->Items.Num() ? FString(TEXT("À acheter maintenant")) : FString(TEXT("Pour commencer")), C, 56);
		if (Suite.Num()) { Rangee(FString::Printf(TEXT("Objets majeurs pour %s"), *H->Def().Name), Suite, 60); }
		TArray<int32> Bottes; for (int32 i = 0; i < Its.Num(); ++i) { if (Its[i].Rang == 2 && !Its[i].Ef(EEff::Sup)) { Bottes.Add(i); } } Rangee(TEXT("Bottes"), Bottes, 52);
		// Contre l'equipe d'en face : armure ou resistance magique selon ce qu'elle inflige
		int32 Mag = 0, Phy = 0; for (const AMobaHero* E : G->Heroes) { if (E && E->Team == EMobaTeam::Red) { (E->Magique() ? Mag : Phy) += 1; } }
		const bool bM = H->Magique(), bT = H->Def().Role == TEXT("Tank") || H->Def().Role == TEXT("Soutien"); const TArray<int32> Contre = Phy >= Mag ? (bT ? TArray<int32>{ 33, 100, 182, 185, 11, 188 } : (bM ? TArray<int32>{ 33, 94, 168 } : TArray<int32>{ 33, 84, 140, 195 })) : (bT ? TArray<int32>{ 34, 28, 186, 184, 187, 12 } : (bM ? TArray<int32>{ 34, 95, 167 } : TArray<int32>{ 34, 79, 141, 122, 123 }));
		Rangee(Phy >= Mag ? FString(TEXT("Contre leurs attaques")) : FString(TEXT("Contre leur magie")), Contre, 52);
	}
	else
	{
		for (int32 i = 0; i < 7; ++i) { const float CX = X + 116 + i * 50, CY = Y + 86; if (ShopClasse == i) { Tex(TEXT("T_UI_Glow"), CX - 30, CY - 30, 60, 60, A(Gold, 0.30f)); } if (Signe(*(FString(TEXT("")) + (i == 0 ? TEXT("Toutes") : Classes[i])), CX, CY, 27, EAct::ShopClasse, i, ShopClasse == i)) { Text(i == 0 ? TEXT("Toutes les classes") : Classes[i], X + 116 + 7 * 50, CY, 15, Bone, 0, Body, true); } }
		Rect(X + 78, Y + 112, LW - 100, 1, Fin); Rect(X + 72, Y + 72, 1, HH - 72 - 104, Fin);
		for (int32 i = 0; i < NF; ++i)
		{
			const float FX = X + 24, FY = Y + 74 + i * 44; const bool bS = (ShopFiltres >> i) & 1, bO = Over(FX, FY, 38, 40); if (bS || bO) { Rect(FX, FY, 38, 40, Hex(0xC8923C, bS ? 0.30f : 0.14f)); if (bS) { Cadre(FX, FY, 38, 40, Hex(0xC8AA6E)); } }
			Tex(FiltreImg[i], FX + 6, FY + 7, 26, 26, Hex(FiltreCol[i], bS || bO ? 1.f : 0.72f)); Click(FX, FY, 38, 40, EAct::ShopFiltre, i); if (bO) { TipF = i; }
		}
		if (ShopFiltres) { Signe(TEXT("Close"), X + 43, Y + 74 + NF * 44 + 14, 17, EAct::ShopFiltre, -1); }
		static float Long = 0; const float IX = X + 96, IW = LW - 96 - 30, Top = Y + 114, Bas = Y + HH - 96, Pas = 69, Q0 = Top + 8 - Defile(30, IX, Top, IW, Bas - Top, Long, 100); const int32 Cols = FMath::FloorToInt(IW / Pas); float Q = Q0; const FString Mot = Nu(Textes[3].TrimStartAndEnd());
		for (int32 F : { 1, 0, 6, 2, 3, 4, 5 })
		{
			TArray<int32> L; for (int32 i = 0; i < Its.Num(); ++i) { if (Its[i].Rang == F && (F != 0 || Its[i].Cost > 0) && (bCherche || Convient(Its[i], ShopClasse)) && (Bits(Its[i]) & ShopFiltres) == ShopFiltres && (Mot.IsEmpty() || Nu(Its[i].Name).Contains(Mot) || Nu(Its[i].Desc).Contains(Mot) || Nu(Its[i].Texte).Contains(Mot) || (MobaLangue::Active() && (Nu(MobaLangue::Tr(Its[i].Name)).Contains(Mot) || Nu(MobaLangue::Tr(Its[i].Desc)).Contains(Mot) || Nu(MobaLangue::Tr(Its[i].Texte)).Contains(Mot))))) { L.Add(i); } }
			if (!L.Num()) { continue; } L.Sort([&](int32 A1, int32 B1) { return Its[A1].Cost < Its[B1].Cost; });
			Al = Own * Estompe(Q, 24, Top, Bas); Text(Familles[F], IX, Q + 12, 16, Gold, 0, Bold, true); Al = Own; Q += 32;
			for (int32 i = 0; i < L.Num(); ++i) { const float TY = Q + (i / Cols) * 82; Objet(L[i], IX + 4 + (i % Cols) * Pas, TY, 50, Estompe(TY, 68, Top, Bas)); } Q += FMath::DivideAndRoundUp(L.Num(), Cols) * 82 + 10;
		}
		if (Q == Q0) { Text(TEXT("Aucun objet ne correspond."), IX + IW / 2, Top + 80, 18, Mist, 1, Body, true); } Long = Q - Q0 + 16;
	}

	// Fiche : ce qu'il sert a fabriquer, sa recette, son prix
	const FMobaItem& It = Its[ShopSel]; const float DX = X + LW + 22, DW = W - LW - 44, CX = DX + DW / 2; float DY = Y + 82;
	Text(TEXT("Sert à fabriquer"), DX, DY, 15, Mist, 0, Body, true); if (!It.Vers.Num()) { Text(TEXT("—"), DX + DW, DY, 15, Fog, 2, Body, true); }
	for (int32 i = 0; i < FMath::Min(8, It.Vers.Num()); ++i) { const float TX = DX + 2 + i * 46, TY = DY + 16; const bool bO = Over(TX, TY, 36, 36); Case(FString::Printf(TEXT("T_UI_I%d"), It.Vers[i]), TX, TY, 36, FLinearColor::White, bO); Click(TX, TY, 36, 36, EAct::SelectItem, It.Vers[i]); if (bO) { Survol = It.Vers[i]; SvX = TX + 18; SvY = TY + 190; } }
	Rect(DX, DY + 64, DW, 1, Fin); DY += 78;
	{
		TArray<int32> Inv = H->Items; TFunction<int32(int32)> Feuilles = [&](int32 K) { int32 N = 0; for (int32 C : Its[K].De) { N += Feuilles(C); } return FMath::Max(1, N); };
		TFunction<void(int32, float, float, float, int32, bool)> Arbre = [&](int32 K, float AX, float AW, float AY, int32 Niv, bool bPorte)
		{
			const float Z = Niv == 0 ? 60 : (Niv == 1 ? 48 : 40), MX = AX + AW / 2; bool bA = bPorte; if (Niv > 0 && !bA) { const int32 F = Inv.Find(K); if (F != INDEX_NONE) { Inv[F] = -1; bA = true; } }
			const TArray<int32>& De = Its[K].De; const float PasY = 98; const int32 NFe = Feuilles(K); float PX = AX;
			if (De.Num())
			{
				const float LY = AY + Z + 28; Rect(MX - 0.5f, AY + Z + 20, 1, 8, Hex(0x8A7850)); float G0 = 0, G1 = 0;
				for (int32 i = 0; i < De.Num(); ++i) { const float QW = AW * Feuilles(De[i]) / NFe, QX = PX + QW / 2; if (i == 0) { G0 = QX; } G1 = QX; Rect(QX - 0.5f, LY, 1, 8, Hex(0x8A7850)); PX += QW; } if (G1 > G0) { Rect(G0, LY, G1 - G0 + 1, 1, Hex(0x8A7850)); }
				PX = AX; for (int32 i = 0; i < De.Num(); ++i) { const float QW = AW * Feuilles(De[i]) / NFe; Arbre(De[i], PX, QW, AY + PasY, Niv + 1, bA); PX += QW; }
			}
			const float TX = MX - Z / 2; const bool bO = Over(TX, AY, Z, Z); Case(FString::Printf(TEXT("T_UI_I%d"), K), TX, AY, Z, FLinearColor::White, Niv == 0 || bO); if (bA) { Rect(TX, AY, Z, Z, FLinearColor(0, 0, 0, 0.45f)); Glyph(TEXT("Coche"), MX, AY + Z / 2, Z * 0.52f, Hex(0x7BE08C)); }
			Text(FString::FromInt(Its[K].Cost), MX, AY + Z + 11, 13.5f, bA ? Hex(0x7BE08C) : Or, 1, Bold, true); if (Niv > 0) { Click(TX, AY, Z, Z, EAct::SelectItem, K); if (bO) { Survol = K; SvX = MX; SvY = AY - 8; } }
		};
		Arbre(ShopSel, DX, DW, DY, 0, false);
	}
	const float PY = Y + 432, Prix = H->Prix(ShopSel); Rect(DX, PY - 12, DW, 1, Fin); Case(FString::Printf(TEXT("T_UI_I%d"), ShopSel), DX + 2, PY + 4, 54, FLinearColor::White, true); Tient(It.Name, DX + 72, PY + 19, DW - 74, 21, Ivory, 0, Bold);
	Tex(TEXT("T_UI_Coin"), DX + 71, PY + 35, 20, 20, FLinearColor::White); Text(FString::FromInt((int32)Prix), DX + 95, PY + 45, 17, Or, 0, Bold, true); if (Prix < It.Cost) { Text(FString::Printf(TEXT("au lieu de %d"), It.Cost), DX + 101 + Measure(FString::FromInt((int32)Prix), 17, Bold).X, PY + 45, 14, Mist, 0, Body, true); }
	TArray<FString> B; It.Desc.ParseIntoArray(B, TEXT(", ")); for (int32 i = 0; i < B.Num(); ++i) { Tient(B[i], DX + 4 + (i % 2) * DW / 2, PY + 80 + (i / 2) * 21, DW / 2 - 10, 15, Hex(0xA9D9AC)); }
	if (!It.Texte.IsEmpty()) { const float TY = PY + 74 + FMath::DivideAndRoundUp(B.Num(), 2) * 21, TH = Y + HH - 160 - TY; float Z = 16; while (Z > 11.5f && Wrap(It.Texte, 0, 0, DW - 8, Z, Clair, false) > TH) { Z -= 0.5f; } Wrap(It.Texte, DX + 4, TY, DW - 8, Z, Clair); }
	int32 Acht = ShopSel; if (MobaOpt::Oui(EOpt::AchatPieces) && H->Gold < Prix) { const int32 P = H->Piece(ShopSel); if (P >= 0) { Acht = P; } }
	const FString Non = H->Refus(Acht); { const FString T = Non.IsEmpty() ? (Acht == ShopSel ? FString::Printf(TEXT("Acheter  ·  %d"), (int32)Prix) : FString::Printf(TEXT("Acheter %s"), *Its[Acht].Name)) : Non; Simple(T, DX, Y + HH - 150, DW, 48, EAct::BuySelected, 0, true, Non.IsEmpty()); }

	// Sac, vente, annulation, or
	const float SY = Y + HH - 72; Rect(X + 8, Y + HH - 92, W - 16, 1, Trait); if (!H->Items.IsValidIndex(ShopSac)) { ShopSac = -1; }
	for (int32 i = 0; i < 6; ++i) { const float SX = X + 28 + i * 58; const bool bHas = H->Items.IsValidIndex(i), bO = bHas && Over(SX, SY, 48, 48); Case(bHas ? FString::Printf(TEXT("T_UI_I%d"), H->Items[i]) : FString(), SX, SY, 48, FLinearColor::White, bO || ShopSac == i); Click(SX, SY, 48, 48, EAct::SellItem, i); if (bHas && H->NombreEn(i) > 1) { Text(FString::FromInt(H->NombreEn(i)), SX + 44, SY + 39, 14, Ivory, 2, Bold, true); } if (bO) { Survol = H->Items[i]; SvX = SX + 24; SvY = SY - 8; } }
	const bool bIci = H->InFountain() || H->bDead; Simple(ShopSac >= 0 ? FString::Printf(TEXT("Vendre  ·  %d"), (int32)H->Revente(ShopSac)) : FString(TEXT("Vendre")), X + 392, SY + 3, 176, 42, EAct::SellSel, 0, false, ShopSac >= 0 && bIci); Simple(TEXT("Annuler"), X + 580, SY + 3, 150, 42, EAct::UndoBuy, 0, false, H->CanUndoBuy());
	const FString Or1 = Num(H->Gold); Text(Or1, X + W - 34, SY + 24, 27, Or, 2, Bold, true); Tex(TEXT("T_UI_Coin"), X + W - 34 - Measure(Or1, 27, Bold).X - 42, SY + 8, 32, 32, FLinearColor::White);
	Text(TEXT("Double-clic ou clic droit : acheter"), DX, SY + 24, 13.5f, Fog, 0, Body, true);
	if (Survol >= 0 && Survol != ShopSel) { BulleObjet(Survol, SvX, SvY, FString()); }
	if (TipF >= 0) { Tooltip(FiltreNom[TipF], FString(), FString(), X + 24 + 190, Y + 74 + TipF * 44 + 38); }
	if (!PC->bShopOpen) { Hits.SetNum(NHits); Zones.SetNum(NZones); }
	Al = Own;
}
