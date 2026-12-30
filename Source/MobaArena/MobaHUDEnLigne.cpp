// Jeu en ligne a l'ecran : chercher ou ouvrir une partie, le salon commun, la discussion, et le suivi du choix des champions.
#include "MobaHUD.h"
#include "MobaLangue.h"
#include "MobaNuee.h"
#include "MobaArena.h"
#include "MobaCartes.h"
#include "MobaClient.h"
#include "MobaEnLigne.h"
#include "MobaGameMode.h"
#include "MobaHero.h"
#include "MobaMods.h"
#include "MobaPlayerController.h"
#include "MobaTerres.h"
#include "MobaUI.h"
#include "MobaViewport.h"
#include "HAL/PlatformApplicationMisc.h"

using namespace MobaUI;

namespace
{
	const TCHAR* NivL[3] = { TEXT("Débutants"), TEXT("Intermédiaires"), TEXT("Experts") };
	const FMobaCarte& Carte_(int32 i) { return Moba::Cartes()[FMath::Clamp(i, 0, Moba::Cartes().Num() - 1)]; }
	FString Forme(const FMobaCarte& C, int32 Taille) { return C.Regle == EMobaRegle::Nuee ? (Taille > 1 ? FString::Printf(TEXT("%d joueurs  ·  la Nuée"), Taille) : FString(TEXT("Seul  ·  la Nuée"))) : C.Regle == EMobaRegle::Melee && !C.bMod ? FString::Printf(TEXT("%d contre %d  ·  une seule voie"), Taille, Taille) : FString(C.Format); }
	int32 Limite(int32 Champ) { switch (Champ) { case 2: case 4: return 18; case 6: return 60; case 8: return 34; case 10: return 5; case 11: case 12: return 110; case 13: return 28; case 14: return 24; case 15: return 24; case 16: return 16; case 17: case 18: case 28: case 29: case 30: case 32: return 128; case 19: return 40; case 20: return 16; case 21: return 500; case 24: return 300; case 25: return 100; case 26: return 60; case 27: return 200; default: return 24; } }
}

// ================================================================= Saisie de texte
bool UMobaViewport::InputChar(FViewport* V, int32 Id, TCHAR C)
{
	const UWorld* W = GetWorld(); const APlayerController* P = W ? W->GetFirstPlayerController() : nullptr; if (AMobaHUD* H = P ? Cast<AMobaHUD>(P->GetHUD()) : nullptr) { if (H->SaisieCar(C)) { return true; } } return Super::InputChar(V, Id, C);
}
/** Une vraie lettre du clavier, accents, point et deux-points compris. */
bool AMobaHUD::SaisieCar(TCHAR C)
{
	if (Champ <= 0 || Champ >= NbTextes) { return false; } FString& T = Textes[Champ]; const int32 Max = Limite(Champ); if (EcritDepuis == GFrameCounter) { return true; }
	if (C == 8) { T.LeftChopInline(1); } else if (C == 22) { FString P; FPlatformApplicationMisc::ClipboardPaste(P); for (TCHAR X : P) { if (X >= 32 && T.Len() < Max) { T.AppendChar(X); } } } else if (C >= 32 && C != 127) { if (T.Len() < Max && (Champ != 10 || FChar::IsDigit(C))) { T.AppendChar(C); } } else { return true; }
	ApresSaisie(); return true;
}
/** Quitte : le champ que l'on vient de fermer ; 0 : une lettre de plus dans celui qui est ouvert. */
void AMobaHUD::ApresSaisie(int32 Quitte)
{
	const int32 C = Quitte ? Quitte : Champ; if ((C != 2 && C != 4) || Textes[C].TrimStartAndEnd().IsEmpty()) { return; }
	if (C == 2) { const int32 P = MobaPages::Active(); if (P > 0) { MobaPages::Toutes()[P].Nom = Textes[2]; if (Quitte) { MobaPages::Sauve(); } } }
	else { FMobaProfil& M = FMobaProfil::Moi(); M.Nom = Textes[4]; if (Quitte) { M.Sauve(); } }
}
/** Entree : ce que le champ sait faire. Vrai : l'ecriture continue. */
bool AMobaHUD::ValideSaisie(int32 Id)
{
	if (Id >= 15) { return ValideCentral(Id); } UMobaEnLigne* L = UMobaEnLigne::Get(this); if (!L) { return false; }
	if (Id == 6) { return ClicJouer(EAct::SvRejoint, 0, false), false; }
	if (Id == 13 || Id == 14) { return false; }
	if (Id == 11) { L->Dire(Textes[11], false); Textes[11].Empty(); return true; }
	if (Id == 12) { FString T = Textes[12].TrimStartAndEnd(); if (UMobaCentral* C = Co(); C && (T.RemoveFromStart(TEXT("/r ")) || T.RemoveFromStart(TEXT("/R ")))) { if (C->MotDe && C->Ami(C->MotDe)) { C->Ecrit(C->MotDe, T.TrimStartAndEnd()); } Textes[12].Empty(); return false; } const bool bTous = T.RemoveFromStart(TEXT("/tous")) || T.RemoveFromStart(TEXT("/all")); L->Dire(T, !bTous); Textes[12].Empty(); return false; } return false;
}
void AMobaHUD::OuvreChat() { if (UMobaEnLigne* L = UMobaEnLigne::Get(this); L && L->EnPartie()) { Champ = 12; Textes[12].Empty(); EcritDepuis = GFrameCounter; } }

// ================================================================= Suivi du salon
bool AMobaHUD::AuHasard() const { if (bCentre) { return Co()->Choix.Genre == TEXT("hasard"); } const FMobaCarte& C = Carte_(FMobaProfil::Moi().Carte); return C.bHasard || (C.Regle == EMobaRegle::Melee && (bLigne ? UMobaEnLigne::Get(this)->Salon.bHasard : C.Equipe > 1)); }
/** Hors ligne : la taille d'equipe retenue par le joueur, sur la carte a une seule voie. */
void AMobaHUD::TailleSolo()
{
	const UMobaEnLigne* L = UMobaEnLigne::Get(this); if ((L && L->Relie()) || Moba::Serveur()) { return; } int32 N = FMobaProfil::Moi().Taille; if (Moba::Essai()) { N = 5; FParse::Value(FCommandLine::Get(), TEXT("MobaTaille="), N); }
	for (int32 i = 0; i < Moba::Cartes().Num(); ++i) { if (Moba::Cartes()[i].Regle == EMobaRegle::Melee && !Moba::Cartes()[i].bMod) { Moba::RegleTaille(i, N); } }
	int32 Nu = FMobaProfil::Moi().NueeN; if (Moba::Essai()) { FParse::Value(FCommandLine::Get(), TEXT("MobaNombre="), Nu); } Moba::RegleNuee(Nu); AMobaNuee::TerreChoisie = FMobaProfil::Moi().TerreN;
}
void AMobaHUD::SuitSalon()
{
	UMobaEnLigne* L = UMobaEnLigne::Get(this); const bool b = L && L->Relie(); FMobaProfil& M = FMobaProfil::Moi();
	if (b != bLigne) { bLigne = b; EtapeVue = -1; if (b) { if (M.CarteSolo < 0) { M.CarteSolo = M.Carte; } Champ = 0; } else { if (M.CarteSolo >= 0) { M.Carte = M.CarteSolo; M.CarteSolo = -1; } if (Screen == EMobaScreen::Choix || Screen == EMobaScreen::Final || Screen == EMobaScreen::Groupe) { Go(EMobaScreen::EnLigne); } TailleSolo(); } }
	if (!b) { return; }
	const FMobaSalon& Sa = L->Salon; M.Carte = Sa.Carte; ChoixT = Sa.Reste; const float Dt = FMath::Min(0.1f, (float)FApp::GetDeltaTime()); VoeuT -= Dt; TenueT -= Dt; const bool bChoix = Sa.Etape == EMobaEtape::Choix && Sa.MaPlace >= 0;
	if ((int32)Sa.Etape != EtapeVue)
	{
		const bool bPremier = EtapeVue < 0; EtapeVue = (int32)Sa.Etape;
		if (bChoix) { Picked = -1; bVerrou = false; FiltreRole = -1; Textes[1].Empty(); Defils.Remove(48); Banc.Reset(); Relances = 2; RecuVu = -1; for (int32& X : Allie) { X = -1; } Go(EMobaScreen::Choix); Son(TEXT("U_tour"), 0.35f); }
		else if (bPremier || Screen == EMobaScreen::Choix || Screen == EMobaScreen::Final) { Go(EMobaScreen::Groupe); }
	}
	if (bChoix)
	{
		const FMobaSalon::FSiege& Me = Sa.S[Sa.MaPlace];
		if (L->Recu != RecuVu)
		{
			RecuVu = L->Recu; if (Me.Hero >= 0 && (VoeuT <= 0 || Sa.bHasard || Me.bVerrou)) { Picked = Me.Hero; } bVerrou = Me.bVerrou; Relances = Sa.Relances; Banc = Sa.Banc;
			for (int32 i = 0; i < 4; ++i) { const FMobaSalon::FSiege* X = SiegeAllie(i); const int32 H = X && X->Num >= 0 && X->bVerrou ? X->Hero : -1; if (H >= 0 && Allie[i] < 0) { Son(TEXT("U_choisi"), 0.35f); } Allie[i] = H; }
		}
		if (Screen == EMobaScreen::Choix && bVerrou && AlliesPrets() && Sa.Reste <= 12.5f && Carte_(Sa.Carte).Regle != EMobaRegle::Terres) { Go(EMobaScreen::Final); Fade = 0.5f; }
	}
	if (TenueT <= 0 && Sa.Etape <= EMobaEtape::Choix && Sa.MaPlace >= 0) { TenueT = 0.35f; const int32 H = FMath::Max(0, Picked); const FString T = FString::Printf(TEXT("%d %d %d %d %d "), H, M.Chroma[H], M.Sorts[0], M.Sorts[1], M.Poste) + MobaPages::Pour(H).Ecrit(); if (T != TenueDite) { TenueDite = T; L->EnvoieTenue(); } }
}
/** La i-eme personne de mon equipe, apres moi. */
const FMobaSalon::FSiege* AMobaHUD::SiegeAllie(int32 i) const { const UMobaEnLigne* L = UMobaEnLigne::Get(this); if (!L) { return nullptr; } const FMobaSalon& Sa = L->Salon; if (Carte_(Sa.Carte).Total > 0 && !Carte_(Sa.Carte).bEpreuve()) { return nullptr; } for (int32 k = 0; k < Sa.S.Num(); ++k) { if (k != Sa.MaPlace && Sa.Allies(k, Sa.MaPlace) && i-- == 0) { return &Sa.S[k]; } } return nullptr; }
const FMobaSalon::FSiege* AMobaHUD::SiegeAdverse(int32 i) const { const UMobaEnLigne* L = UMobaEnLigne::Get(this); if (!L) { return nullptr; } const FMobaSalon& Sa = L->Salon; if (Carte_(Sa.Carte).Total > 0) { return nullptr; } for (int32 k = 0; k < Sa.S.Num(); ++k) { if (!Sa.Allies(k, Sa.MaPlace) && i-- == 0) { return &Sa.S[k]; } } return nullptr; }
/** Pendant le chargement : qui tient cette place, et ou en est sa machine. */
FString AMobaHUD::NomPlace(int32 i) const { if (G && G->Gens.IsValidIndex(i)) { return G->Gens[i].Nom.IsEmpty() ? FString(TEXT("Ordinateur")) : G->Gens[i].Nom; } return FString(); }
float AMobaHUD::ChargePlace(int32 i, float Defaut) const { const UMobaEnLigne* L = UMobaEnLigne::Get(this); if (!L || !L->EnPartie() || i == 0) { return Defaut; } for (int32 k = 0; k < L->Salon.S.Num(); ++k) { if (Moba::Place(k) == i) { const FMobaSalon::FSiege& X = L->Salon.S[k]; return X.Num < 0 ? Defaut : X.bLa ? X.Charge / 100.f : 0.f; } } return Defaut; }

// ================================================================= Clics
bool AMobaHUD::ClicLigne(EAct Act, int32 Arg, bool bRight)
{
	UMobaEnLigne* L = UMobaEnLigne::Get(this); if (!L) { return false; } const FMobaSalon& Sa = L->Salon; const bool bHote = bLigne && L->Hote(); auto Regle = [&](int32 C, int32 T, int32 D, bool bH) { L->Regle(C, T, D, bH, Sa.Terre); Son(); };
	switch (Act)
	{
	case EAct::LigneCarte: { const bool bMo = Carte_(Arg).Regle == EMobaRegle::Terres && (HoteCarte == Arg || Moba::GChoixMonde.Nom.IsEmpty()); HoteCarte = Arg; Son(); if (bMo) { RelisMondes(); Go(EMobaScreen::Mondes); } return true; }      // un monde a choisir
	case EAct::LigneHeberge: if (Carte_(HoteCarte).Regle == EMobaRegle::Terres && Moba::GChoixMonde.Nom.IsEmpty()) { RelisMondes(); Go(EMobaScreen::Mondes); Son(); return true; } { const int32 P = FCString::Atoi(*Textes[10]); L->Heberge(Textes[8].TrimStartAndEnd().IsEmpty() ? MobaLangue::Tr(FString::Printf(TEXT("Partie de %s"), *FMobaProfil::Moi().Nom)) : Textes[8], HoteCarte, bOuvrePrivee, P ? P : FMobaPrise::PortDefaut); Champ = 0; Son(TEXT("S_Buff"), 0.4f); return true; }
	case EAct::LigneAnnule: case EAct::GrQuitte: L->Quitte(); Son(); return true;
	case EAct::LigneSouci: if (L->Souci.IsEmpty()) { Moba::GSouciMonde.Empty(); } L->Souci.Empty(); Son(); return true;
	case EAct::GrPlace: L->Place(Arg); Son(); return true;
	case EAct::GrChasse: L->Chasse(Arg); Son(); return true;
	case EAct::GrCarte: if (bHote) { const int32 N = Moba::Cartes().Num(); int32 C = (Sa.Carte + Arg + N) % N; if (Carte_(C).Regle == EMobaRegle::Terres) { C = (C + Arg + N) % N; } Regle(C, Carte_(C).Equipe, Sa.Difficulte, true); } return true;
	case EAct::GrDiff: if (bHote) { Regle(Sa.Carte, Sa.Taille, Arg, Sa.bHasard); } return true;
	case EAct::GrTaille: if (bHote) { Regle(Sa.Carte, Arg, Sa.Difficulte, Arg > 1); } return true;
	case EAct::GrTerre: if (bHote) { L->Regle(Sa.Carte, Sa.Taille, Sa.Difficulte, Sa.bHasard, Arg); Son(); } return true;
	case EAct::GrHasard: if (bHote) { Regle(Sa.Carte, Sa.Taille, Sa.Difficulte, !Sa.bHasard); } return true;
	case EAct::GrLance: if (bHote) { L->Lance(); Son(TEXT("S_Buff"), 0.5f); } return true;
	case EAct::GrRemplace: L->Remplace(); Son(TEXT("S_Buff"), 0.5f); return true;
	default: break;
	}
	if (!L->EnLigne()) { return false; }
	switch (Act)
	{
	case EAct::Nav: if (Arg == (int32)EMobaScreen::Mode || Arg == (int32)EMobaScreen::Salon || Arg == (int32)EMobaScreen::EnLigne) { Go(EMobaScreen::Groupe); Son(); return true; } return false;
	case EAct::Leave: if (!bAskLeave && G->Phase != EMobaPhase::Ended) { bAskLeave = true; Son(); } else { bAskLeave = false; OuvreReglages(false); if (UMobaCentral* C = Co(); C && L->PartieDuCentral() && G->Phase == EMobaPhase::Ended && C->Groupe.Id) { C->Dit(FMobaEnvoi(TEXT("groupe_quitte")), [](const FMobaJ&, const FString&) {}); C->Groupe = {}; } L->Quitte(); } return true;
	case EAct::Replay: Son(); if (L->PartieDuCentral()) { L->Quitte(); } else { L->AuSalon(); } return true;
	case EAct::PickHero:
	{
		if (bVerrou || Sa.bHasard) { return true; } int32 H = Arg; if (H == 999) { TArray<int32> R; for (int32 i = 0; i < Moba::Heroes().Num(); ++i) { if (Pris(i) < 0 && i != Picked) { R.Add(i); } } H = R[FMath::RandRange(0, R.Num() - 1)]; } if (Pris(H) < 0) { Picked = H; FicheTip = 0; VoeuT = 0.8f; L->Vise(H); Son(); } return true;
	}
	case EAct::Relance: if (Sa.Relances > 0 && !bVerrou) { L->Relance(); Son(TEXT("S_Buff"), 0.5f); } return true;
	case EAct::Banc: if (!bVerrou) { L->PrendBanc(Arg); Son(); } return true;
	case EAct::Refuse: L->Quitte(); Son(); return true;
	case EAct::Pret: case EAct::Cherche: case EAct::Accepte: case EAct::Annule: case EAct::Carte: case EAct::Diff: case EAct::Valide: return true;
	default: return false;
	}
}

// ================================================================= Le salon
void AMobaHUD::DrawGroupe()
{
	UMobaEnLigne* L = UMobaEnLigne::Get(this); if (!L || !L->Relie()) { DrawServeurs(); return; } const FMobaSalon& Sa = L->Salon; const FMobaCarte& C = Carte_(Sa.Carte); const bool bHote = L->Hote() && Sa.Etape == EMobaEtape::Salon, bIle = C.Total > 0; const float CX = SW / 2, Y0 = SH / 2 - 540 + 108, X = CX - 772, W = 1544;
	Cover(TEXT("T_UI_Accueil"), 1.06f, Drift * -16, FLinearColor(0.34f, 0.36f, 0.44f, 1)); Tex(TEXT("T_UI_Vignette"), 0, 0, SW, SH, FLinearColor(0, 0, 0, 0.78f)); Embers(12, Hex(0x7FD8E8));
	// La carte et ses reglages
	Pane(X, Y0, W, 142, 0.95f, 1); Tex(*C.Mini(), X + 16, Y0 + 14, 114, 114, FLinearColor::White); Cadre(X + 16, Y0 + 14, 114, 114, Hex(0x8A6F3C)); Tient(C.Nom, X + 156, Y0 + 50, 470, 36, GoldHi, 0, Deco); Text(Forme(C, Sa.Taille), X + 156, Y0 + 86, 18, Bone, 0, Body, true); if (Sa.bPrivee) { Glyph(TEXT("Cadenas"), X + 164, Y0 + 113, 14, Gold); } Tient(MobaLangue::Nom(Sa.Nom), X + (Sa.bPrivee ? 180 : 156), Y0 + 114, 440, 15, Mist, 0, Body);
	if (bHote && !Sa.bAuto) { RoundButton(TEXT("Chevron"), X + 660, Y0 + 48, 20, EAct::GrCarte, -1); RoundButton(TEXT("Chevron"), X + 710, Y0 + 48, 20, EAct::GrCarte, 1); Text(TEXT("Changer de carte"), X + 685, Y0 + 88, 14, Mist, 1, Body, true); }
	auto Choix = [&](const FString& N, float BX, float BY, float BW, bool bS, EAct Ac, int32 Ar) { const bool bPeut = bHote && !(Sa.bAuto && Ac == EAct::GrTaille), bO = bPeut && Over(BX, BY, BW, 38); Rect(BX, BY, BW, 38, A(Encre, 0.92f)); if (bS) { Tex(TEXT("T_UI_FadeV"), BX, BY, BW, 38, A(Teal, 0.32f)); } Cadre(BX, BY, BW, 38, bS ? Teal : (bO ? GoldHi : Hex(0x5A4A2A)), bS ? 2 : 1); Tient(N, BX + BW / 2, BY + 19, BW - 14, 16, bS || bO ? GoldHi : (bPeut ? Bone : Fog), 1, Bold); if (bPeut) { Click(BX, BY, BW, 38, Ac, Ar); } };
	const float OX = X + W - 580; Text(C.Regle == EMobaRegle::Terres ? TEXT("Monstres") : TEXT("Ordinateur"), OX, Y0 + 26, 15, Mist, 0, Body, true); static const TCHAR* NivT[3] = { TEXT("Paisible"), TEXT("Normal"), TEXT("Rude") }; for (int32 i = 0; i < 3; ++i) { Choix(C.Regle == EMobaRegle::Terres ? NivT[i] : NivL[i], OX + i * 186, Y0 + 40, 176, Sa.Difficulte == i, EAct::GrDiff, i); }
	if (C.Regle == EMobaRegle::Melee && !C.bMod) { for (int32 i = 1; i <= 5; ++i) { Choix(FString::Printf(TEXT("%d c %d"), i, i), OX + (i - 1) * 72, Y0 + 90, 64, Sa.Taille == i, EAct::GrTaille, i); } Choix(Sa.bHasard ? TEXT("Tirés au sort") : TEXT("Au choix"), OX + 372, Y0 + 90, 176, Sa.bHasard, EAct::GrHasard, 0); }
	else if (C.Regle == EMobaRegle::Terres) { Text(TEXT("Chacun entre et sort quand il veut. Le monde garde tout."), OX, Y0 + 108, 16, Mist, 0, Body, true); }
	else if (C.Regle == EMobaRegle::Nuee)
	{
		for (int32 i = 1; i <= 4; ++i) { Choix(FString::FromInt(i), OX + (i - 1) * 52, Y0 + 90, 46, Sa.Taille == i, EAct::GrTaille, i); } const FMobaNueeD& T = Moba::Nuee(); const int32 Nt = T.Terres.Num();
		Choix(T.Terres.IsValidIndex(Sa.Terre) ? T.Terres[Sa.Terre].Nom : FString(TEXT("Terrain au hasard")), OX + 216, Y0 + 90, 332, false, EAct::GrTerre, Sa.Terre + 1 >= Nt ? -1 : Sa.Terre + 1); if (bHote) { Glyph(TEXT("Chevron"), OX + 530, Y0 + 109, 13, Gold); }
	}
	else if (C.Regle == EMobaRegle::Arene) { Text(TEXT("Huit équipes de deux. L’ordinateur tient les places libres."), OX, Y0 + 108, 16, Mist, 0, Body, true); }
	else { Text(bIle ? TEXT("Chacun pour soi. L’ordinateur tient les places libres.") : TEXT("L’ordinateur tient les places libres."), OX, Y0 + 108, 16, Mist, 0, Body, true); }
	// Les places
	const float PY = Y0 + 162, PH = 402;
	auto Siege = [&](int32 k, float BX, float BY, float BW, float BH)
	{
		if (!Sa.S.IsValidIndex(k)) { return; } const FMobaSalon::FSiege& P = Sa.S[k]; const float CY = BY + BH / 2; const bool bQ = P.Num >= 0, bMoi = k == Sa.MaPlace, bLibre = !bQ && Sa.Etape == EMobaEtape::Salon, bO = Over(BX, BY, BW, BH); Rect(BX, BY, BW, BH, bMoi ? Hex(0x1B6F86, 0.34f) : (bO && bLibre ? Hex(0xC8923C, 0.16f) : Hex(0x0B131C, 0.7f))); if (bMoi) { Rect(BX, BY, 3, BH, Teal); }
		if (!bQ) { Glyph(TEXT("Profil"), BX + 32, CY, 22, Hex(0x3E4C58)); Tient(bO && bLibre ? TEXT("Prendre cette place") : TEXT("Ordinateur"), BX + 62, CY, BW - 76, 17, bO && bLibre ? GoldHi : Hex(0x6C7A84), 0, Body); if (bLibre) { Click(BX, BY, BW, BH, EAct::GrPlace, k); } return; }
		RondIcone(P.Icone, BX + 32, CY, 20, P.bLa ? FLinearColor::White : FLinearColor(0.3f, 0.3f, 0.3f)); Tient(MobaLangue::Nom(P.Nom), BX + 62, CY, BW - 62 - 108, 19, bMoi ? GoldHi : Ivory, 0, Deco); if (P.bHote) { Glyph(TEXT("Etoile"), BX + BW - 94, CY, 15, Gold); } Text(P.bLa ? FString::Printf(TEXT("%d ms"), P.Ping) : FString(TEXT("Absent")), BX + BW - 34, CY, 14, Mist, 2, Body, true); if (bHote && !bMoi) { Signe(TEXT("Close"), BX + BW - 16, CY, 13, EAct::GrChasse, P.Num); }
	};
	if (C.Regle == EMobaRegle::Arene)
	{
		const float CW = (W - 60) / 4, CH = (PH - 20) / 2;
		for (int32 d = 0; d < 8; ++d) { const float BX = X + (d % 4) * (CW + 20), BY = PY + (d / 4) * (CH + 20); const bool bM = Sa.MaPlace >= 0 && Sa.MaPlace / 2 == d; Pane(BX, BY, CW, CH, 0.94f, 1); Rect(BX + 2, BY + 2, CW - 4, 2, A(bM ? Teal : Hex(0x8A6F3C), 0.7f)); Text(FString::Printf(TEXT("Équipe %d"), d + 1), BX + 20, BY + 28, 19, bM ? GoldHi : Bone, 0, Deco, true); Siege(d * 2, BX + 12, BY + 52, CW - 24, 60); Siege(d * 2 + 1, BX + 12, BY + 118, CW - 24, 60); }
	}
	else if (C.Regle == EMobaRegle::Nuee)
	{
		Pane(X, PY, W, PH, 0.94f, 1); Text(TEXT("Les survivants"), X + 24, PY + 32, 22, Bone, 0, Deco, true); for (int32 k = 0; k < Sa.S.Num(); ++k) { Siege(k, X + 20, PY + 60 + k * 82, W - 40, 72); }
	}
	else if (bIle)
	{
		Pane(X, PY, W, PH, 0.94f, 1); const int32 Co = 10; const float CW = (W - 40) / Co, CH = (PH - 24) / 5;
		for (int32 k = 0; k < Sa.S.Num(); ++k) { const FMobaSalon::FSiege& P = Sa.S[k]; const float BX = X + 20 + (k % Co) * CW, BY = PY + 12 + (k / Co) * CH; const bool bQ = P.Num >= 0, bMoi = k == Sa.MaPlace, bO = Over(BX, BY, CW - 8, CH - 8); Rect(BX, BY, CW - 8, CH - 8, bMoi ? Hex(0x1B6F86, 0.35f) : (bO && !bQ ? Hex(0xC8923C, 0.16f) : Hex(0x0B131C, 0.7f))); if (bMoi) { Rect(BX, BY, 2, CH - 8, Teal); } if (bQ) { RondIcone(P.Icone, BX + 30, BY + CH / 2 - 4, 20, FLinearColor::White); Tient(MobaLangue::Nom(P.Nom), BX + 58, BY + CH / 2 - 5, CW - 74, 15, bMoi ? GoldHi : Ivory, 0, Bold); if (P.bHote) { Glyph(TEXT("Etoile"), BX + CW - 20, BY + 12, 12, Gold); } if (bHote && !bMoi && bO) { Signe(TEXT("Close"), BX + CW - 22, BY + CH - 22, 13, EAct::GrChasse, P.Num); } } else { Text(FString::FromInt(k + 1), BX + (CW - 8) / 2, BY + CH / 2 - 4, 17, bO ? GoldHi : Hex(0x3E4C58), 1, Bold, true); if (Sa.Etape == EMobaEtape::Salon) { Click(BX, BY, CW - 8, CH - 8, EAct::GrPlace, k); } } }
	}
	else
	{
		const float PW = W / 2 - 10, RH = 65;
		for (int32 t = 0; t < 2; ++t)
		{
			const float BX = X + t * (PW + 20); const FLinearColor Co = t == 0 ? BlueC : RedC; Pane(BX, PY, PW, PH, 0.94f, 1); Rect(BX + 2, PY + 2, PW - 4, 3, A(Co, 0.8f)); Text(t == 0 ? TEXT("Équipe bleue") : TEXT("Équipe rouge"), BX + 24, PY + 32, 22, FMath::Lerp(Co, Ivory, 0.45f), 0, Deco, true);
			for (int32 i = 0; i < Sa.Taille; ++i)
			{
				const int32 k = t * Sa.Taille + i; if (!Sa.S.IsValidIndex(k)) { continue; } const FMobaSalon::FSiege& P = Sa.S[k]; const float RY = PY + 58 + i * RH, CY = RY + 28; const bool bQ = P.Num >= 0, bMoi = k == Sa.MaPlace, bO = Over(BX + 16, RY, PW - 32, RH - 8); Rect(BX + 16, RY, PW - 32, RH - 8, bMoi ? Hex(0x1B6F86, 0.34f) : (bO && !bQ && Sa.Etape == EMobaEtape::Salon ? Hex(0xC8923C, 0.16f) : Hex(0x0B131C, 0.7f))); if (bMoi) { Rect(BX + 16, RY, 3, RH - 8, Teal); }
				if (!bQ) { Tex(TEXT("T_UI_Disc"), BX + 30, CY - 21, 42, 42, Hex(0x0C1622)); Glyph(TEXT("Profil"), BX + 51, CY + 1, 24, Hex(0x3E4C58)); Text(bO && Sa.Etape == EMobaEtape::Salon ? TEXT("Prendre cette place") : TEXT("Ordinateur"), BX + 90, CY, 18, bO && Sa.Etape == EMobaEtape::Salon ? GoldHi : Hex(0x6C7A84), 0, Body, true); if (Sa.Etape == EMobaEtape::Salon) { Click(BX + 16, RY, PW - 32, RH - 8, EAct::GrPlace, k); } continue; }
				RondIcone(P.Icone, BX + 51, CY, 21, P.bLa ? FLinearColor::White : FLinearColor(0.3f, 0.3f, 0.3f)); Tient(MobaLangue::Nom(P.Nom), BX + 90, CY, 330, 21, bMoi ? GoldHi : Ivory, 0, Deco); if (P.bHote) { Glyph(TEXT("Etoile"), BX + 440, CY, 17, Gold); Text(TEXT("Hôte"), BX + 456, CY, 15, Gold, 0, Body, true); }
				Text(P.bLa ? FString::Printf(TEXT("%d ms"), P.Ping) : FString(TEXT("Absent")), BX + PW - 74, CY, 15, Mist, 2, Body, true); if (bHote && !bMoi) { Signe(TEXT("Close"), BX + PW - 40, CY, 16, EAct::GrChasse, P.Num); }
			}
		}
	}
	// Discussion a gauche, depart a droite
	const float DY = PY + PH + 20, DH = SH / 2 + 540 - 26 - DY, DW = 950; Pane(X, DY, DW, DH, 0.94f, 1); DrawPhrases(X + 22, DY + DH - 66, DW - 44, FMath::FloorToInt((DH - 82) / 25), 1e9f); Zone(11, TEXT("Écrire un message"), X + 18, DY + DH - 54, DW - 36, 40);
	const float BX = X + DW + 20, BW = W - DW - 20, BC = BX + BW / 2; Pane(BX, DY, BW, DH, 0.94f, 1);
	if (C.Regle == EMobaRegle::Terres) { Text(Sa.Etape == EMobaEtape::Partie ? TEXT("Vous entrez dans le monde") : TEXT("Le monde s’ouvre"), BC, DY + 72, 23, Bone, 1, Deco, true); }
	else if (Sa.Etape == EMobaEtape::Partie && Sa.MaPlace < 0) { Text(TEXT("Une partie est en cours"), BC, DY + 40, 21, Bone, 1, Deco, true); Button(TEXT("Remplacer l’ordinateur"), BC - 190, DY + 62, 380, 76, EAct::GrRemplace, 0, true); }
	else if (Sa.Etape != EMobaEtape::Salon) { Text(Sa.MaPlace < 0 ? TEXT("La partie se prépare : vous jouerez la prochaine") : TEXT("Fin de la partie"), BC, DY + 78, 19, Bone, 1, Deco, true); }
	else if (bHote) { Button(Sa.bAuto && Sa.Reste > 0 ? FString::Printf(TEXT("Lancer la partie  ·  %d"), FMath::CeilToInt(Sa.Reste)) : FString(TEXT("Lancer la partie")), BC - 190, DY + 26, 380, 84, EAct::GrLance, 0, true); }
	else { Text(Sa.bAuto ? (Sa.Reste > 0 ? FString::Printf(TEXT("Départ dans %d"), FMath::CeilToInt(Sa.Reste)) : FString(TEXT("En attente d’autres joueurs"))) : FString(TEXT("L’hôte lancera la partie")), BC, DY + 72, 23, Bone, 1, Deco, true); }
	BoutonInvite(BC, DY + 128, 260);
	if (Sa.Debout.Num()) { FString N; for (const FMobaSalon::FSiege& P : Sa.Debout) { N += (N.IsEmpty() ? TEXT("") : TEXT(", ")) + P.Nom; } Tient(TEXT("En attente : ") + N, BC, DY + DH - 82, BW - 40, 15, Mist, 1, Body); } Simple(TEXT("Quitter le salon"), BC - 100, DY + DH - 58, 200, 42, EAct::GrQuitte);
}
/** Est-on dans une partie ouverte, ou l'on peut faire venir ses amis ? */
bool AMobaHUD::PeutInviter() const { const UMobaEnLigne* L = UMobaEnLigne::Get(this); return Co() && L && L->Relie() && !L->PartieDuCentral() && (L->Heberge() || L->ParLeService().Serveur); }
void AMobaHUD::BoutonInvite(float CX, float Y, float W) { if (PeutInviter()) { Simple(TEXT("Inviter des amis"), CX - W / 2, Y, W, 44, EAct::JoInvite, 0, true); } }
/** Les dernieres phrases, la plus recente en bas. */
void AMobaHUD::DrawPhrases(float X, float Bas, float W, int32 Nb, float Duree)
{
	const UMobaEnLigne* L = UMobaEnLigne::Get(this); if (!L) { return; } const float Av = Al; int32 n = 0;
	for (int32 i = L->Phrases.Num() - 1; i >= 0 && n < Nb; --i, ++n)
	{
		const FMobaPhrase& P = L->Phrases[i]; if (P.Age > Duree) { break; } Al = Av * FMath::Clamp((Duree - P.Age) * 1.5f, 0.f, 1.f); const float Y = Bas - n * 25 - 8;
		if (P.bSysteme) { Tient(P.Texte, X, Y, W, 15.5f, Hex(0xA89C7C), 0, Body); continue; } const FString Q = (P.bEquipe && G && G->IsPlaying() ? TEXT("[Équipe] ") : TEXT("")) + MobaLangue::Nom(P.Qui + (MobaLangue::Active() ? TEXT(":") : TEXT(" :"))); const float QW = Measure(Q, 16, Bold).X; Text(Q, X, Y, 16, P.bEquipe ? Hex(0x7FD8E8) : Gold, 0, Bold, true); Tient(MobaLangue::Nom(P.Texte), X + QW + 8, Y, W - QW - 8, 16, Ivory, 0, Body);
	}
	Al = Av;
}
/** En partie : les phrases passent a gauche, au-dessus de la barre et de ce qu'on vient de ramasser ; Entree pour ecrire. */
void AMobaHUD::DrawChatPartie()
{
	const UMobaEnLigne* L = UMobaEnLigne::Get(this); if (!L || !L->EnPartie()) { return; } if (L->Silence() > 3) { Text(TEXT("Connexion interrompue"), SW / 2, SH * 0.2f, 24, Hex(0xFFB48A), 1, Deco, true); }
	const bool bE = Champ == 12; const float Vise = FMath::Min(SH - 250.f, PileG - (bE ? 74.f : 22.f)); PileV = PileV < 1 || FMath::Abs(PileV - Vise) < 0.5f ? Vise : FMath::Lerp(PileV, Vise, 1 - FMath::Exp(-14.f * FMath::Min(0.05f, (float)FApp::GetDeltaTime()))); const float X = 26, Bas = FMath::RoundToFloat(PileV), W = 520; if (bE) { Rect(X - 10, Bas - 8 * 25 - 12, W + 20, 8 * 25 + 18, FLinearColor(0.002f, 0.004f, 0.007f, 0.62f)); Zone(12, TEXT(""), X - 10, Bas + 10, W + 20, 36); Text(TEXT("/tous pour parler à tout le monde"), X - 6, Bas + 60, 13, Mist, 0, Body, true); } DrawPhrases(X, Bas, W, bE ? 8 : 6, bE ? 1e9f : 9.f);
}
/** Ouverture d'un serveur, liaison, ou raison d'une coupure. */
void AMobaHUD::DrawAttente()
{
	UMobaEnLigne* L = UMobaEnLigne::Get(this); if (!L || (L->PartieDuCentral() && L->Souci.IsEmpty())) { return; } const int32 At = L->Attente(); const bool bMonde = L->Souci.IsEmpty(); if (!At && bMonde && (Moba::GSouciMonde.IsEmpty() || Moba::Serveur())) { Eases.Remove(Key(1930)); return; } const float E = Ease(Key(1930), 1, 9), CX = SW / 2, CY = SH / 2, T = GetWorld()->GetRealTimeSeconds(); Al = E;
	Rect(0, 0, SW, SH, FLinearColor(0, 0.002f, 0.004f, 0.74f)); Click(0, 0, SW, SH, EAct::Block); const float W = 640, HH = 270; Frame(CX - W / 2, CY - HH / 2, W, HH);
	if (At) { Text(At == 1 ? TEXT("Ouverture de la partie") : (At == 3 ? TEXT("Mods du serveur") : TEXT("Connexion au serveur")), CX, CY - 72, 30, GoldHi, 1, Deco, true); Text(At == 1 ? FString(TEXT("Votre machine prépare le serveur, quelques secondes suffisent")) : (At == 3 ? (L->ModsNom().IsEmpty() ? FString(TEXT("Mise en place")) : FString::Printf(TEXT("%s arrive  ·  %d %%"), *L->ModsNom(), FMath::FloorToInt(L->ModsPart() * 100))) : (L->ParLeService().Serveur ? MobaLangue::Nom(L->ParLeService().Nom) : L->Ou)), CX, CY - 32, 16, Mist, 1, Body, true); Rect(CX - 200, CY + 4, 400, 3, Hex(0x1A2530)); const float P = FMath::Frac(T * 0.6f); if (At == 3) { Rect(CX - 200, CY + 4, 400 * L->ModsPart(), 3, Teal); } else { Rect(CX - 200 + 300 * P, CY + 4, 100, 3, Teal); } Simple(TEXT("Annuler"), CX - 90, CY + 54, 180, 46, EAct::LigneAnnule); }
	else { Text(bMonde ? TEXT("Vos mondes") : TEXT("Partie en ligne"), CX, CY - 76, 28, GoldHi, 1, Deco, true); Wrap(bMonde ? Moba::GSouciMonde : L->Souci, CX - W / 2 + 50, CY - 38, W - 100, 19, Bone, true, 1); Simple(TEXT("Fermer"), CX - 90, CY + 54, 180, 46, EAct::LigneSouci, 0, true); }
	Al = 1;
}
