// Jouer avec son compte : le type de partie, le groupe, la recherche, la partie trouvee, la selection menee par le service, la reprise d'une partie, et la liste des serveurs.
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
#include "MobaRunes.h"
#include "MobaSon.h"
#include "MobaTerres.h"
#include "MobaUI.h"
#include "Engine/GameViewportClient.h"
#include "Widgets/SWindow.h"

using namespace MobaUI;

namespace
{
	double Ici() { return FPlatformTime::Seconds(); }
	FMobaProfil& Moi() { return FMobaProfil::Moi(); }
	FString Im(const TCHAR* P, int32 A1) { return FString::Printf(TEXT("T_UI_%s%d"), P, A1); }
	/** Le sixieme : n'importe quel poste. */
	const TCHAR* PosteG[6] = { TEXT("PHaut"), TEXT("PBas"), TEXT("PJungle"), TEXT("PMilieu"), TEXT("PSoutien"), TEXT("De") };
	const TCHAR* NivL[3] = { TEXT("Débutants"), TEXT("Intermédiaires"), TEXT("Experts") };
	const TCHAR* PosteN(int32 P) { return P < 0 || P > 4 ? TEXT("N’importe lequel") : Moba::NomPoste(P); }
	/** Contre l'ordinateur, ou dans la liste : ces deux-la ne passent pas par une file. */
	const FString Solo = TEXT("solo"), Liste = TEXT("liste"); FString GVoulu = TEXT("rapide");
	struct FType { FString Cle, Nom; const FMobaFile* F = nullptr; };
	TArray<FType> Types(const UMobaCentral* C, int32 Carte)
	{
		TArray<FType> L; for (const FMobaFile& F : C->Files) { if (F.IdxCarte() == Carte) { L.Add({ F.Id, F.NomGenre(), &F }); } }
		L.Add({ Solo, Moba::Cartes()[Carte].Regle == EMobaRegle::Terres ? TEXT("Mes mondes") : TEXT("Contre l’ordinateur"), nullptr }); L.Add({ Liste, TEXT("Liste des serveurs"), nullptr }); return L;
	}
	/** Le type garde d'une carte a l'autre : la meme facon de jouer, sinon la premiere. */
	int32 TypeDe(const TArray<FType>& L) { int32 i = L.IndexOfByPredicate([](const FType& T) { return T.Cle == GVoulu; }); if (i < 0) { i = L.IndexOfByPredicate([](const FType& T) { return T.F && (GVoulu == T.F->Genre || GVoulu.EndsWith(TEXT("_") + T.F->Genre)); }); } return FMath::Max(0, i); }
	FString FormeDe(const FMobaFile& F) { return F.Equipes == 2 ? FString::Printf(TEXT("%d contre %d"), F.Equipe, F.Equipe) : FString(Moba::Cartes()[F.IdxCarte()].Format); }
	/** Petite image d'une carte ; Les Terres n'ont pas de carte dessinee, on montre leur paysage. */
	FString MiniDe(int32 i) { const FMobaCarte& C = Moba::Cartes()[i]; return C.Regle == EMobaRegle::Terres ? FString::Printf(TEXT("T_UI_Carte%d"), i) : C.Mini(); }
	FString Sec(double T) { return Clock((float)FMath::Max(0.0, T)); }
	/** De la phase du service a ce que dit l'en-tete. */
	bool Est(const FMobaSelection& C, const TCHAR* P) { return C.Phase == P; }
}

// ================================================================= Quel type de partie
int32 AMobaHUD::CarteMode() const { const FMobaProfil& M = Moi(); return FMath::Clamp(M.Carte, 0, Moba::Cartes().Num() - 1); }
const FMobaFile* AMobaHUD::FileVoulue() { UMobaCentral* C = Co(); if (!C) { return nullptr; } const TArray<FType> L = Types(C, CarteMode()); const FType& T = L[TypeDe(L)]; if (T.F) { return T.F; } return L[0].F; }
/** Vrai quand la partie choisie se joue sur cette machine, contre l'ordinateur. */
bool AMobaHUD::EnSolo() const { const UMobaCentral* C = Co(); if (!C) { return true; } const TArray<FType> L = Types(C, CarteMode()); return L[TypeDe(L)].Cle == Solo; }
/** Sous les cartes : la facon d'y jouer, puis ce qu'elle demande. */
void AMobaHUD::DrawTypes(float CX, float Y)
{
	UMobaCentral* C = Co(); if (!C) { return; } const FMobaCarte& Mc = Moba::Cartes()[CarteMode()]; const TArray<FType> L = Types(C, CarteMode()); const int32 Sel = TypeDe(L), N = L.Num(); const FMobaFile* F = L[Sel].F; const float BW = 238, Gap = 12, X0 = CX - (N * (BW + Gap) - Gap) / 2; const bool bTe = Mc.Regle == EMobaRegle::Terres;
	auto Case1 = [&](const FString& T, float X, float YY, float W, float H, bool bS, bool bA, EAct Ac, int32 Ar, float Z) { const bool bO = bA && Over(X, YY, W, H); const float E = Ease(Key(2200 + (int32)Ac, Ar), bS ? 1 : (bO ? 0.6f : 0)); if (bS) { Tex(TEXT("T_UI_Glow"), X - 30, YY - 24, W + 60, H + 48, A(Teal, 0.18f)); } Rect(X, YY, W, H, A(Encre, 0.94f)); if (bS) { Tex(TEXT("T_UI_FadeV"), X, YY, W, H, A(Teal, 0.32f)); } Cadre(X, YY, W, H, bS ? Teal : FMath::Lerp(Hex(0x6B5630), GoldHi, E), bS ? 2 : 1); Tient(T, X + W / 2, YY + H / 2, W - 24, Z, !bA ? Fog : FMath::Lerp(Bone, GoldHi, E), 1, Deco); if (bA) { Click(X, YY, W, H, Ac, Ar); } };
	for (int32 i = 0; i < N; ++i) { Case1(L[i].Nom, X0 + i * (BW + Gap), Y, BW, 54, i == Sel, true, EAct::JoType, i, 20); }
	const TCHAR* D = TEXT(""); if (!F) { D = L[Sel].Cle == Liste ? TEXT("Toutes les parties ouvertes : choisissez la vôtre, ou ouvrez-en une.") : (bTe ? TEXT("Vos mondes, sur votre machine.") : TEXT("Une partie sur votre machine, sans attendre personne.")); }
	else if (F->Genre == TEXT("rapide")) { D = TEXT("Chacun choisit son champion sans voir ceux d’en face."); } else if (F->Genre == TEXT("draft")) { D = TEXT("Chaque équipe bannit, puis choisit à tour de rôle."); } else if (F->Genre == TEXT("classee")) { D = TEXT("Une draft qui compte pour votre rang."); } else if (F->Genre == TEXT("hasard")) { D = TEXT("Votre champion est tiré au sort ; deux relances."); } else { D = TEXT("Le service vous trouve un monde ouvert, ou en ouvre un."); }
	Text(D, CX, Y + 78, 17, Bone, 1, Body, true); const float Y2 = Y + 102; bool bOk = true; FString Pied;
	if (L[Sel].Cle == Solo && !bTe) { for (int32 i = 0; i < 3; ++i) { Case1(NivL[i], CX + (i - 1) * 222 - 105, Y2, 210, 44, Moi().Difficulte == i, true, EAct::Diff, i, 18); } }
	else if (F)
	{
		const FString T = TEXT("J’accepte d’héberger la partie"); const float W = Measure(T, 19, Body).X + 36, X = CX - W / 2; const bool bO = Over(X - 8, Y2, W + 16, 44); Coche(C->bHeberge, X, Y2 + 22, 22, bO); Text(T, X + 36, Y2 + 22, 19, bO ? GoldHi : (C->bHeberge ? Ivory : Bone), 0, Body, true); Click(X - 8, Y2, W + 16, 44, EAct::JoHote);
		if (F->Niveau > Moi().Niveau) { bOk = false; Pied = FString::Printf(TEXT("À partir du niveau %d"), F->Niveau); } else if (C->BloqueFin > Ici()) { Pied = FString::Printf(TEXT("Vous pourrez rejouer dans %s"), *Sec(C->BloqueFin - Ici())); }
	}
	Button(L[Sel].Cle == Liste ? TEXT("Voir les serveurs") : (L[Sel].Cle == Solo && bTe ? TEXT("Choisir un monde") : TEXT("Confirmer")), CX - 170, Y2 + 62, 340, 76, EAct::Valide, 0, true, bOk); if (!Pied.IsEmpty()) { Text(Pied, CX, Y2 + 156, 16, Hex(0xFFB48A), 1, Body, true); }
}

// ================================================================= Ce que dit le service, image par image
void AMobaHUD::SuitCentral()
{
	UMobaCentral* C = Co(); UMobaEnLigne* L = UMobaEnLigne::Get(this); if (!C || !C->Dedans()) { bCentre = false; GroupeVu = 0; return; } FMobaProfil& M = Moi(); const FMobaSelection& Ch = C->Choix; const double Now = Ici(); const float Dt = FMath::Min(0.1f, (float)FApp::GetDeltaTime());
	const FMobaSelection::FSiege* Me = Ch.Vive() ? Ch.Mien() : nullptr; const bool b = Me && !C->bChargement && G->Phase == EMobaPhase::Select;
	if (C->Appel.Id != AppelVu) { AppelVu = C->Appel.Id; if (AppelVu) { if (bSettings) { OuvreReglages(false); } MenuAmi = 0; bInvite = bSortie = bCompteOuvert = false; EcranT = 0; Eases.Remove(Key(2210)); Son(TEXT("U_trouvee"), 0.7f); if (UGameViewportClient* V = GetWorld()->GetGameViewport()) { if (const TSharedPtr<SWindow> W = V->GetWindow(); W.IsValid() && !Moba::Essai()) { W->DrawAttention(FWindowDrawAttentionParameters(EWindowDrawAttentionRequestType::UntilActivated)); } } } }
	if (b != bCentre || (b && Ch.Partie != PartieVue))
	{
		bCentre = b; if (b) { PartieVue = Ch.Partie; if (M.CarteSolo < 0) { M.CarteSolo = M.Carte; } M.Carte = FMath::Max(0, Moba::CarteDeNom(Ch.Carte)); Picked = Me->Hero >= 0 ? Me->Hero : Me->Vise; bVerrou = Me->bVerrou; BanSel = Me->Ban; FiltreRole = -1; Textes[1].Empty(); Textes[27].Empty(); Defils.Remove(48); TenueDite.Empty(); TenueT = 0.5f; VoeuT = 0; PhaseVue.Empty(); bAskLeave = false; if (bSettings) { OuvreReglages(false); } Go(EMobaScreen::Choix); Fade = 1; Son(TEXT("U_accepte"), 0.35f); }
		else { if (!bLigne && M.CarteSolo >= 0) { M.Carte = M.CarteSolo; M.CarteSolo = -1; } if (Screen == EMobaScreen::Choix || Screen == EMobaScreen::Final) { Go(C->Groupe.Id ? EMobaScreen::Lobby : EMobaScreen::Accueil); } }
	}
	if (b)
	{
		VoeuT -= Dt; TenueT -= Dt; ChoixT = (float)(Ch.Fin - Now); const bool bHa = Ch.Genre == TEXT("hasard"), bFin1 = Est(Ch, TEXT("final")); if (Ch.Phase != PhaseVue) { if (!PhaseVue.IsEmpty() && (Est(Ch, TEXT("tour")) || Est(Ch, TEXT("ban")) || Est(Ch, TEXT("revele")))) { Son(TEXT("U_onglet"), 0.25f); } PhaseVue = Ch.Phase; TourVue = -1; }
		if (TourVue != Ch.TourI) { TourVue = Ch.TourI; if (Est(Ch, TEXT("tour")) && Ch.MonTour() && !Me->bVerrou) { Son(TEXT("U_tour"), 0.7f); } }
		if (Me->bVerrou && !bVerrou) { Son(TEXT("U_verrou"), 0.7f); if (Moba::Heroes().IsValidIndex(Me->Hero)) { if (!Moba::Heroes()[Me->Hero].bMod) { MobaSon::Parle(this, Moba::Heroes()[Me->Hero].Corps(Me->Hero), TEXT("choix"), 0.7f); } M.Hero = Me->Hero; M.Sauve(); } } bVerrou = Me->bVerrou; Relances = Me->Relances; Banc = Ch.Banc;
		if (Me->Hero >= 0 && (bVerrou || bHa)) { Picked = Me->Hero; } else if (VoeuT <= 0) { Picked = Me->Vise; } if (VoeuT <= 0 && !Me->bBanOk) { BanSel = Me->Ban; } if (!Moba::Heroes().IsValidIndex(Picked)) { Picked = -1; }
		if (bFin1 && Screen == EMobaScreen::Choix && Picked >= 0) { Go(EMobaScreen::Final); Fade = 0.5f; } else if (!bFin1 && Screen == EMobaScreen::Final) { Go(EMobaScreen::Choix); }
		if (TenueT <= 0 && C->EnLien()) { TenueT = 0.35f; const int32 H = FMath::Max(0, Picked); FString Pg = MobaPages::Pour(H).Ecrit() + TEXT("|"); for (int32 i = 0; i < 20; ++i) { Pg += (i ? TEXT(",") : TEXT("")) + FString::FromInt(M.Atelier[i]); } const FString T = FString::Printf(TEXT("%d %d %d %d "), H, M.Chroma[H], M.Sorts[0], M.Sorts[1]) + Pg; if (T != TenueDite) { TenueDite = T; C->Dit(FMobaEnvoi(TEXT("choix_tenue")).N(TEXT("chroma"), M.Chroma[H]).L(TEXT("sorts"), { M.Sorts[0], M.Sorts[1] }).S(TEXT("page"), Pg), [](const FMobaJ&, const FString&) {}); } }
		return;
	}
	if (G->Phase != EMobaPhase::Select || G->Loading()) { return; }
	// Un groupe s'ouvre, ou disparait
	if (C->Groupe.Id != GroupeVu) { const bool bNeuf = C->Groupe.Id != 0; GroupeVu = C->Groupe.Id; if (bNeuf && !(L && L->EnLigne())) { Go(EMobaScreen::Lobby); } else if (!bNeuf && Screen == EMobaScreen::Lobby) { Go(EMobaScreen::Mode); } bInvite = false; }
	if (C->bVersGroupe && C->Groupe.Id) { C->bVersGroupe = false; if (!(L && L->EnLigne())) { Go(EMobaScreen::Lobby); } }
	if (Screen == EMobaScreen::Lobby && !C->Groupe.Id && EcranT > 5) { Go(EMobaScreen::Mode); }
	if (C->Bilan.Partie && !C->Bilan.bSolo && C->Bilan.Partie != BilanVu && !C->EnCours.Partie && !bCentre && !(L && L->EnLigne()) && Now - C->BilanDepuis < 1800) { bBilan = true; } else { bBilan = false; }
}
/** Le service ouvre la partie, ou le jeu s'y relie : rien d'autre a faire que d'attendre. */
bool AMobaHUD::Ouverture() const { const UMobaCentral* C = Co(); const UMobaEnLigne* L = UMobaEnLigne::Get(this); return C && C->Dedans() && ((C->bChargement && C->Choix.Vive()) || (L && L->PartieDuCentral() && L->EnLigne())); }
/** On a quitte une partie qui n'est pas finie : elle passe avant toutes les autres. */
bool AMobaHUD::AReprendre() const { const UMobaCentral* C = Co(); const UMobaEnLigne* L = UMobaEnLigne::Get(this); return C && C->Dedans() && C->EnCours.Partie && !(L && L->EnLigne()); }

void AMobaHUD::DrawOuverture()
{
	UMobaCentral* C = Co(); UMobaEnLigne* L = UMobaEnLigne::Get(this); const FMobaSelection::FSiege* Me = C->Choix.Mien(); const int32 H = Me && Me->Hero >= 0 ? Me->Hero : (Picked >= 0 ? Picked : Moi().Hero); const float CX = SW / 2, CY = SH / 2, T = GetWorld()->GetRealTimeSeconds(); if (OuvreT0 < 1 || Ici() - OuvreVu > 2) { OuvreT0 = Ici(); } OuvreVu = Ici();
	Rect(0, 0, SW, SH, FLinearColor::Black); Cover(Im(TEXT("F"), H), 1.05f + 0.006f * FMath::Sin(T * 0.3f), Drift * -26, FLinearColor(0.62f, 0.62f, 0.66f, 1), Moi().Chroma[H]); Tex(TEXT("T_UI_FadeV"), 0, SH * 0.45f, SW, SH * 0.55f, A(Encre, 0.97f)); Tex(TEXT("T_UI_Vignette"), 0, 0, SW, SH, FLinearColor(0, 0, 0, 0.8f)); Embers(18, FMath::Lerp(Moba::Heroes()[H].Accent, Hex(0xFFD9A0), 0.35f));
	const FMobaCarte& Mc = Moba::Cartes()[CarteMode()]; Text(TEXT("La partie s’ouvre"), CX, CY + 190, 52, GoldHi, 1, Deco, true); Text(Mc.Nom, CX, CY + 236, 22, Bone, 1, Deco, true); Rect(CX - 220, CY + 278, 440, 3, Hex(0x1A2530)); const float P = FMath::Frac(T * 0.5f); Rect(CX - 220 + 330 * P, CY + 278, 110, 3, Teal);
	if (Ici() - OuvreT0 > 40 && L && L->EnLigne()) { Text(TEXT("La machine qui tient la partie est lente à répondre"), CX, CY + 312, 16, Mist, 1, Body, true); Simple(TEXT("Revenir"), CX - 80, CY + 338, 160, 42, EAct::JoRecule); }
}
void AMobaHUD::DrawReprise()
{
	UMobaCentral* C = Co(); const FMobaEnCours& E = C->EnCours; const int32 H = E.Hero >= 0 && Moba::Heroes().IsValidIndex(E.Hero) ? E.Hero : Moi().Hero; const float CX = SW / 2, CY = SH / 2; Cover(Im(TEXT("F"), H), 1.05f, Drift * -24, FLinearColor(0.55f, 0.55f, 0.60f, 1), Moi().Chroma[H]); Tex(TEXT("T_UI_FadeV"), 0, SH * 0.35f, SW, SH * 0.65f, A(Encre, 0.97f)); Tex(TEXT("T_UI_Vignette"), 0, 0, SW, SH, FLinearColor(0, 0, 0, 0.8f)); Embers(16, Hex(0xFFA040));
	const int32 K = Moba::CarteDeNom(E.Carte); const FMobaFile* F = C->File(E.File); const bool bPrep = E.Etat == TEXT("preparation"); Text(bPrep ? TEXT("Votre partie s’ouvre") : TEXT("Votre partie continue"), CX, CY + 40, 58, GoldHi, 1, Deco, true);
	Text(FString::Printf(TEXT("%s  ·  %s"), K >= 0 ? *MobaLangue::Tr(Moba::Cartes()[K].Nom) : TEXT(""), F ? *MobaLangue::Tr(F->NomGenre()) : TEXT("")), CX, CY + 92, 21, Bone, 1, Deco, true); if (E.Debut > 0 && !bPrep) { Text(Sec(Ici() - E.Debut), CX, CY + 128, 24, Ivory, 1, Bold, true); }
	Text(TEXT("Les autres jeux attendent la fin de celle-ci."), CX, CY + 164, 17, Mist, 1, Body, true); Button(TEXT("Reprendre la partie"), CX - 220, CY + 196, 440, 88, EAct::JoReprend, 0, true, C->EnLien());
}

// ================================================================= Le groupe et la recherche
void AMobaHUD::DrawLobby()
{
	UMobaCentral* C = Co(); if (!C) { return; } const FMobaGroupe& Gr = C->Groupe; const FMobaFile* F = C->File(Gr.File); const float CX = SW / 2, Y0 = SH / 2 - 540, T = GetWorld()->GetRealTimeSeconds(); const double Now = Ici();
	Cover(TEXT("T_UI_Accueil"), 1.06f, Drift * -16, FLinearColor(0.44f, 0.45f, 0.54f, 1)); Tex(TEXT("T_UI_Vignette"), 0, 0, SW, SH, FLinearColor(0, 0, 0, 0.75f)); Embers(14, Hex(0x7FD8E8)); if (!Gr.Id || !F) { Text(TEXT("Ouverture du groupe"), CX, SH / 2, 26, Bone, 1, Deco, true); return; }
	const FMobaCarte& Mc = Moba::Cartes()[F->IdxCarte()]; const bool bCl = F->Genre == TEXT("classee"), bChef = C->ChefIci(), bCh = C->Cherche.bEn; { const FString De = FString::Printf(TEXT("%s  ·  %s"), *MobaLangue::Tr(Mc.Nom), *MobaLangue::Tr(FormeDe(*F))); const float W1 = Measure(F->NomGenre(), 29, Deco).X, W2 = Measure(De, 17, Body).X, X0 = CX - (W1 + 22 + W2) / 2; Text(F->NomGenre(), X0, 116, 29, GoldHi, 0, Deco, true); Text(De, X0 + W1 + 22, 118, 17, Bone, 0, Body, true); if (bChef && !bCh) { Signe(TEXT("Crayon"), X0 + W1 + 22 + W2 + 28, 117, 19, EAct::JoMode, 0); } }
	// Les bannieres : soi au milieu, les autres autour
	const int32 Ns = FMath::Clamp(FMath::Max(F->GroupeMax, Gr.M.Num()), 1, 5), Mil = Ns / 2; int32 Place[5] = { -1, -1, -1, -1, -1 }; { int32 Pas = 1; for (int32 i = 0; i < Gr.M.Num(); ++i) { if (Gr.M[i].Id == C->Id) { Place[Mil] = i; continue; } for (; Pas < 2 * Ns + 2; ++Pas) { const int32 k = Mil + ((Pas & 1) ? -1 : 1) * ((Pas + 1) / 2); if (k >= 0 && k < Ns) { Place[k] = i; ++Pas; break; } } } } int32 Inv = 0;
	for (int32 k = 0; k < Ns; ++k)
	{
		const FMobaMembre* P = Place[k] >= 0 ? &Gr.M[Place[k]] : nullptr; const bool bMoi = P && P->Id == C->Id; const float Q = (k == Mil ? 0.80f : 0.72f) * (Ns > 3 ? 0.88f : 1.f), W = 360 * Q, HH = 760 * Q, E = Ease(Key(2230, k), 1, 4.f + k), X = CX - W / 2 + (k - (Ns % 2 ? Mil : Mil - 0.5f)) * (Ns > 3 ? FMath::Min(292.f, (SW - 240) / 5) : 370), Y = Y0 + (k == Mil ? 148 : 172) - 40 * (1 - E), HX = X + 180 * Q, HY = Y + 250 * Q, R = 96 * Q; Al = E;
		Tex(TEXT("T_UI_Disc"), HX - R, HY - R, 2 * R, 2 * R, Hex(0x0C1622)); const bool bO = Over(X + 20 * Q, Y + 90 * Q, W - 40 * Q, HH - 150 * Q);
		if (!P)
		{
			const bool bI = Gr.Invites.IsValidIndex(Inv), bA = !bCh && !bI; if (bI) { RondIcone(Gr.Invites[Inv].Icone, HX, HY, R, FLinearColor(0.35f, 0.35f, 0.38f)); } else if (bA) { Glyph(TEXT("Plus"), HX, HY, R * (0.62f + 0.08f * Ease(Key(2231, k), bO ? 1 : 0)), bO ? GoldHi : Hex(0x8C8468)); } else { Glyph(TEXT("Profil"), HX, HY + 4, R * 1.05f, Hex(0x3E4C58)); }
			Tex(TEXT("T_UI_CBanniere"), X, Y, W, HH, FLinearColor(0.62f, 0.62f, 0.66f, 0.92f)); if (bI) { Tient(MobaLangue::Nom(Gr.Invites[Inv].Pseudo), HX, Y + 424 * Q, W * 0.70f, 28 * Q, Mist, 1, Deco); Text(TEXT("Invitation envoyée"), HX, Y + 462 * Q, 18 * Q, Fog, 1, Body, true); ++Inv; } else if (bA) { Text(TEXT("Inviter"), HX, Y + 424 * Q, 27 * Q, bO ? GoldHi : Mist, 1, Deco, true); Click(X + 20 * Q, Y + 90 * Q, W - 40 * Q, HH - 150 * Q, EAct::JoInvite); } Al = 1; continue;
		}
		const float Lu = P->bLa ? 1.f : 0.35f; RondIcone(P->Icone, HX, HY, R, FLinearColor(Lu, Lu, Lu)); Tex(bMoi ? TEXT("T_UI_CBanniereS") : TEXT("T_UI_CBanniere"), X, Y, W, HH, FLinearColor::White); if (P->Id == Gr.Chef && Gr.M.Num() > 1) { Glyph(TEXT("Couronne"), HX, HY - R - 26 * Q, 40 * Q, GoldHi); }
		Tient(MobaLangue::Nom(P->Pseudo), HX, Y + 424 * Q, W * 0.70f, 33 * Q, bMoi ? GoldHi : Ivory, 1, Deco); Text(P->bLa ? FString::Printf(TEXT("Niveau %d"), P->Niveau) : FString(TEXT("Absent")), HX, Y + 462 * Q, 19 * Q, Mist, 1, Body, true); float Qy = Y + 508 * Q;
		if (bCl && P->bRang) { const float Z = 88 * Q; Embleme(P->R.Palier, HX, Y + 521 * Q, Z); Text(P->R.Nom(), HX, Y + 580 * Q, 20 * Q, FMobaRang::Teinte(P->R.Palier), 1, Deco, true); Qy = Y + 616 * Q; } else { Qy += 26 * Q; }
		if (F->bPostes) { const bool bTout = P->Postes[0] < 0; const float Z = (bCl ? 32 : 44) * Q; if (bTout) { Glyph(PosteG[5], HX, Qy, Z, bMoi ? GoldHi : Hex(0xA89C7C)); } else { Glyph(PosteG[P->Postes[0]], HX - 34 * Q, Qy, Z, bMoi ? GoldHi : Hex(0xA89C7C)); Glyph(PosteG[P->Postes[1] < 0 ? 5 : P->Postes[1]], HX + 34 * Q, Qy, Z * 0.8f, Hex(0x8C8468)); } }
		if (P->bHeberge) { const float SX = HX + R * 0.74f, SY = HY + R * 0.74f; Tex(TEXT("T_UI_Disc"), SX - 19 * Q, SY - 19 * Q, 38 * Q, 38 * Q, Encre); Tex(TEXT("T_UI_CRond"), SX - 24 * Q, SY - 24 * Q, 48 * Q, 48 * Q, FLinearColor::White); Glyph(TEXT("Serveur"), SX, SY, 23 * Q, Teal); if (Over(SX - 24 * Q, SY - 24 * Q, 48 * Q, 48 * Q)) { Tooltip(TEXT("Accepte d’héberger"), FString(), TEXT("Sa machine peut tenir la partie. Personne n’a de port à ouvrir."), SX, SY - 30 * Q); } }
		if (!bMoi) { Click(X + 20 * Q, Y + 90 * Q, W - 40 * Q, HH - 150 * Q, EAct::SoMenu, Cible(P->Id)); if (bO && bChef && !bCh) { Signe(TEXT("Couronne"), HX - 30 * Q, Y + 128 * Q, 26 * Q, EAct::JoChef, Cible(P->Id)); Signe(TEXT("Close"), HX + 30 * Q, Y + 128 * Q, 22 * Q, EAct::JoRetire, Cible(P->Id)); } } Al = 1;
	}
	if (Gr.M.Num() > 5) { Text(FString::Printf(TEXT("et %d autres"), Gr.M.Num() - 5), CX, Y0 + 770, 18, Bone, 1, Body, true); }
	// Postes voulus, recherche, hebergement
	const float PY = Y0 + 806, BY = PY + 96; Halo(CX, PY + 90, 860, 330, 0.85f);
	if (F->bPostes && !bCh)
	{
		const bool bT = C->MesPostes[0] > 4; for (int32 s = 0; s < (bT ? 1 : 2); ++s) { const float QX = CX + (bT ? 0 : (s ? 46 : -46)), QY = PY + 44; const int32 Po = FMath::Clamp(C->MesPostes[s], 0, 5); const bool bO = Over(QX - 36, QY - 36, 72, 72) || MenuPoste == s; Tex(s == 0 || bO ? TEXT("T_UI_CRondS") : TEXT("T_UI_CRond"), QX - 38, QY - 38, 76, 76, FLinearColor::White); Glyph(PosteG[Mc.Postes.Contains(Po) ? Po : 5], QX, QY, s ? 25 : 30, bO || s == 0 ? GoldHi : Hex(0xA89C7C)); Click(QX - 36, QY - 36, 72, 72, EAct::JoPosteMenu, s); if (bO && MenuPoste < 0) { Text(s ? TEXT("Second choix") : TEXT("Premier choix"), QX, PY - 8, 15, GoldHi, 1, Body, true); } }
		if (MenuPoste >= 0)
		{
			TArray<int32> L; static const int32 Rg[5] = { 0, 2, 3, 1, 4 }; for (int32 p : Rg) { if (Mc.Postes.Contains(p)) { L.Add(p); } } L.Add(5); const float W = L.Num() * 78 + 20, X = CX - W / 2, Y = PY - 134; Click(0, 0, SW, SH, EAct::JoPosteMenu, -1); Frame(X, Y, W, 124); Click(X, Y, W, 124, EAct::Block); int32 Sv = -1;
			for (int32 i = 0; i < L.Num(); ++i) { const float QX = X + 49 + i * 78, QY = Y + 48; const bool bS = C->MesPostes[MenuPoste] == L[i], bO = Over(QX - 34, QY - 34, 68, 68); if (bO) { Sv = L[i]; } Tex(bS ? TEXT("T_UI_CRondS") : TEXT("T_UI_CRond"), QX - 34, QY - 34, 68, 68, FLinearColor::White); Glyph(PosteG[L[i]], QX, QY, 27, bS || bO ? GoldHi : Hex(0xA89C7C)); Click(QX - 34, QY - 34, 68, 68, EAct::JoPoste, MenuPoste * 10 + L[i]); } Text(PosteN(Sv >= 0 ? Sv : C->MesPostes[MenuPoste]), CX, Y + 103, 16, Sv >= 0 ? GoldHi : Bone, 1, Body, true);
		}
	}
	const bool bBloc = C->BloqueFin > Now; FString Dit1; FLinearColor DitC = Hex(0xFFB48A);
	if (!bCh)
	{
		if (bChef) { Button(Mc.Regle == EMobaRegle::Terres ? TEXT("Trouver un monde") : TEXT("Lancer la recherche"), CX - 210, BY, 420, 82, EAct::JoCherche, 0, true, Gr.Souci.IsEmpty() && !bBloc && C->EnLien()); if (bBloc) { Dit1 = FString::Printf(TEXT("Vous pourrez rejouer dans %s"), *Sec(C->BloqueFin - Now)); } else { Dit1 = Gr.Souci; } }
		else { const FMobaMembre* Ch = Gr.M.FindByPredicate([&](const FMobaMembre& X) { return X.Id == Gr.Chef; }); Trois(TEXT("T_UI_CBoutonD"), CX - 210, BY, 420, 82, 40, 360, 72, FLinearColor::White); Tient(FString::Printf(TEXT("%s lancera la recherche"), Ch ? *MobaLangue::Nom(Ch->Pseudo) : TEXT("")), CX, BY + 41, 360, 21, Bone, 1, Deco); }
		if (Dit1.IsEmpty() && C->LenteParties > 0) { Dit1 = FString::Printf(TEXT("File lente : %d min d’attente, encore %d {2|partie|parties}"), C->LenteMinutes, C->LenteParties); }
	}
	else
	{
		Trois(TEXT("T_UI_CBoutonS"), CX - 210, BY, 420, 82, 40, 360, 72, FLinearColor(1, 1, 1, 0.55f)); Trois(TEXT("T_UI_CBouton"), CX - 210, BY, 420, 82, 40, 360, 72, FLinearColor::White); { const float P = FMath::Frac(T * 0.45f), W1 = 110; Rect(CX - 190 + (380 - W1) * P, BY + 70, W1, 3, Teal); }
		Text(TEXT("Recherche d'une partie"), CX - 30, BY + 33, 22, GoldHi, 1, Deco, true); Text(Sec(Now - C->Cherche.Depuis), CX + 154, BY + 34, 22, Ivory, 1, Bold, true); if (C->Cherche.Lente > Now) { Tient(FString::Printf(TEXT("File lente : encore %s"), *Sec(C->Cherche.Lente - Now)), CX - 30, BY + 56, 260, 14, Hex(0xFFB48A), 1); } else if (C->Cherche.Estime > 0) { Text(FString::Printf(TEXT("Attente habituelle : %s"), *Sec(C->Cherche.Estime)), CX - 30, BY + 56, 14, Mist, 1, Body, true); }
		if (C->Cherche.Manque == TEXT("hote")) { Dit1 = C->bHeberge ? TEXT("Votre machine va tenir la partie") : TEXT("Il ne manque plus qu’une machine pour héberger : la vôtre ?"); DitC = GoldHi; }
	}
	RoundButton(TEXT("Close"), CX - 252, BY + 41, 22, bCh ? EAct::JoArrete : EAct::JoQuitte);
	{ const FString N = TEXT("J’accepte d’héberger la partie"); const float W = Measure(N, 18, Body).X + 32, X = CX - W / 2, Y = BY + 92; const bool bO = Over(X - 8, Y, W + 16, 36), bAp = C->Cherche.Manque == TEXT("hote") && !C->bHeberge; if (bAp) { Tex(TEXT("T_UI_Glow"), X - 60, Y - 30, W + 120, 96, A(Gold, 0.25f + 0.15f * FMath::Sin(T * 4))); } Coche(C->bHeberge, X, Y + 18, 20, bO || bAp); Text(N, X + 32, Y + 18, 18, bO || bAp ? GoldHi : (C->bHeberge ? Ivory : Bone), 0, Body, true); Click(X - 8, Y, W + 16, 36, EAct::JoHote); if (bO) { Tooltip(TEXT("Héberger la partie"), FString(), TEXT("S’il n’y a pas de serveur libre, votre machine ouvre la partie et les autres vous rejoignent. Aucun port à ouvrir : tout passe par le relais."), CX, Y - 8); } }
	if (!Dit1.IsEmpty()) { Tient(Dit1, CX, BY + 144, 820, 16.5f, DitC, 1); }
	// Discussion du groupe
	if (Gr.M.Num() > 1 || C->GroupeDit.Num()) { const float X = 34, W = FMath::Min(400.f, CX - 290 - X), HH = 232, Y = SH - HH - 26; Pane(X, Y, W, HH, 0.92f, 1); Mots(C->GroupeDit, X + 16, Y + HH - 62, W - 32, Y + 12); Zone(24, TEXT("Écrire un message"), X + 12, Y + HH - 50, W - 24, 38); }
}
/** Une discussion courte, la plus recente en bas ; les phrases longues passent a la ligne. */
void AMobaHUD::Mots(const TArray<FMobaMot>& L, float X, float Bas, float W, float Haut)
{
	const MobaLangue::FBrut Tel; float Q = Bas; for (int32 i = L.Num() - 1; i >= 0 && Q > Haut; --i)
	{
		const FMobaMot& M = L[i]; const FString N = M.Qui + (MobaLangue::Active() ? TEXT(": ") : TEXT(" : ")); if (M.Qui.IsEmpty()) { const float h = Wrap(M.Texte, 0, 0, W, 15, Mist, false); Q -= h; if (Q < Haut) { break; } Wrap(M.Texte, X, Q, W, 15, Hex(0xA89C7C)); continue; }
		const float NW = Measure(N, 15, Bold).X; const bool bUne = NW + Measure(M.Texte, 15, Body).X < W; const float h = bUne ? 22 : Wrap(M.Texte, 0, 0, W, 15, Ivory, false) + 21; Q -= h; if (Q < Haut) { break; } Text(N, X, Q + 10, 15, Gold, 0, Bold, true); if (bUne) { Text(M.Texte, X + NW, Q + 10, 15, Ivory, 0, Body, true); } else { Wrap(M.Texte, X, Q + 20, W, 15, Ivory); }
	}
}
/** Qui inviter : les amis en ligne. */
void AMobaHUD::DrawInvite()
{
	UMobaCentral* C = Co(); const bool bIci = PeutInviter(); if (!C || (!C->Groupe.Id && !bIci)) { bInvite = false; return; } const FMobaSalon& Sa = UMobaEnLigne::Get(this)->Salon; auto Deja = [&](const FMobaAmi& A1) { return bIci ? Sa.S.ContainsByPredicate([&](const FMobaSalon::FSiege& P) { return P.Num >= 0 && P.bLa && P.Nom == A1.Pseudo; }) : C->Groupe.M.ContainsByPredicate([&](const FMobaMembre& M) { return M.Id == A1.Id; }); }; const float W = 520, H = 640, X = SW / 2 - W / 2, Y = SH / 2 - H / 2; Rect(0, 0, SW, SH, FLinearColor(0, 0.001f, 0.003f, 0.70f)); Click(0, 0, SW, SH, EAct::SoFerme); Frame(X, Y, W, H); Click(X, Y, W, H, EAct::Block); Text(TEXT("Inviter des amis"), X + 34, Y + 44, 28, GoldHi, 0, Deco, true); Signe(TEXT("Close"), X + W - 30, Y + 30, 17, EAct::SoFerme, 0); Rect(X + 30, Y + 74, W - 60, 1, Hex(0x6B5630, 0.7f));
	TArray<const FMobaAmi*> L; for (const FMobaAmi& A1 : C->Amis) { if (!A1.Hors() && !Deja(A1)) { L.Add(&A1); } } L.Sort([](const FMobaAmi& P, const FMobaAmi& R) { return P.Pseudo.Compare(R.Pseudo, ESearchCase::IgnoreCase) < 0; });
	if (!L.Num()) { Glyph(TEXT("AmiPlus"), X + W / 2, Y + 270, 54, Hex(0x4F5A66)); Text(TEXT("Aucun ami libre en ce moment"), X + W / 2, Y + 334, 19, Bone, 1, Deco, true); return; }
	const float Top = Y + 86, Vis = H - 110, RH = 62, D0 = Defile(73, X + 20, Top, W - 56, Vis, L.Num() * RH, RH * 2);
	for (int32 i = 0; i < L.Num(); ++i)
	{
		const FMobaAmi& P = *L[i]; const float RY = Top + i * RH - D0, CY = RY + RH / 2; Al = Estompe(RY, RH, Top, Top + Vis); if (Al <= 0.02f) { continue; } if (Over(X + 20, RY, W - 56, RH)) { Rect(X + 20, RY + 2, W - 56, RH - 4, Hex(0xC8923C, 0.1f)); } RondIcone(P.Icone, X + 52, CY, 21, FLinearColor::White); Tient(MobaLangue::Nom(P.Pseudo), X + 88, CY - 9, 230, 18, Ivory, 0, Bold); Text(P.Etat == TEXT("ligne") ? TEXT("En ligne") : (P.Etat == TEXT("absent") ? TEXT("Absent") : (P.Etat == TEXT("salon") ? TEXT("Au salon") : TEXT("Indisponible"))), X + 88, CY + 12, 14, P.Etat == TEXT("ligne") ? Hex(0x4FD07A) : Mist, 0, Body, true);
		const double* Ap = C->Appeles.Find(P.Id); const bool bI = bIci ? Ap && Ici() - *Ap < 30 : C->Groupe.Invites.ContainsByPredicate([&](const FMobaPersonne& Z) { return Z.Id == P.Id; }), bL = P.Etat == TEXT("ligne") || P.Etat == TEXT("absent") || P.Etat == TEXT("salon"); if (bI) { Text(TEXT("Invitation envoyée"), X + W - 42, CY, 15, Teal, 2, Bold, true); } else if (Al > 0.5f) { Simple(TEXT("Inviter"), X + W - 146, CY - 19, 104, 38, EAct::SoInvite, Cible(P.Id), true, bL); }
	}
	Al = 1;
}
/** Partie trouvee : chacun accepte, ou tout le monde repart dans la file. */
void AMobaHUD::DrawAppel()
{
	UMobaCentral* C = Co(); const FMobaAppel& Ap = C->Appel; const FMobaFile* F = C->File(Ap.File); const float E = Ease(Key(2210), 1, 7), CX = SW / 2, CY = SH / 2 - 20, Z = 640 * (0.90f + 0.10f * E); Al = E; Rect(0, 0, SW, SH, FLinearColor(0, 0.002f, 0.004f, 0.80f)); Click(0, 0, SW, SH, EAct::Block); Tex(TEXT("T_UI_Glow"), CX - 560, CY - 560, 1120, 1120, A(Teal, 0.20f));
	Tex(TEXT("T_UI_CAccepte"), CX - Z / 2, CY - Z / 2, Z, Z, FLinearColor::White); RondImage(TEXT("T_UI_MiniFond"), CX, CY, Z * 0.335f, FLinearColor(0.62f, 0.62f, 0.68f, 0.95f), 0.98f); Ring(CX, CY, Z * 0.375f, FMath::Clamp((float)(Ap.Fin - Ici()) / Ap.Duree, 0.f, 1.f), Teal, true); Text(TEXT("Partie trouvée"), CX, CY - 78, 46, GoldHi, 1, Deco, true);
	if (F) { Text(FString::Printf(TEXT("%s  ·  %s"), *MobaLangue::Tr(Moba::Cartes()[F->IdxCarte()].Nom), *MobaLangue::Tr(F->NomGenre())), CX, CY - 32, 18, Ivory, 1, Body, true); }
	if (!Ap.bMoi) { Button(TEXT("Accepter"), CX - 150, CY + 4, 300, 72, EAct::JoAccepte, 0, true); const float RW = Measure(TEXT("Refuser"), 18, Body).X; const bool bO = Over(CX - RW / 2 - 14, CY + 82, RW + 28, 32); Text(TEXT("Refuser"), CX, CY + 97, 17, bO ? GoldHi : Mist, 1, Body, true); Click(CX - RW / 2 - 14, CY + 82, RW + 28, 32, EAct::JoRefuse); }
	else
	{
		Text(TEXT("Acceptée"), CX, CY + 26, 27, Teal, 1, Deco, true); const int32 N = Ap.Total; if (N <= 16) { const float P = 24, X0 = CX - (N - 1) * P / 2; for (int32 i = 0; i < N; ++i) { const bool bO = i < Ap.Oui; if (bO) { Tex(TEXT("T_UI_Glow"), X0 + i * P - 17, CY + 49, 34, 34, A(Teal, 0.6f)); } Tex(TEXT("T_UI_Disc"), X0 + i * P - 7, CY + 59, 14, 14, bO ? Teal : Hex(0x24313C)); } } else { Text(FString::Printf(TEXT("%d / %d"), Ap.Oui, N), CX, CY + 66, 24, Ivory, 1, Bold, true); }
	}
	Al = 1;
}

// ================================================================= La selection menee par le service
FString AMobaHUD::TitreChoix() const
{
	const FMobaSelection& Ch = Co()->Choix; const FMobaSelection::FSiege* Me = Ch.Mien(); if (!Me) { return FString(); } if (Est(Ch, TEXT("declare"))) { return TEXT("Montrez le champion que vous voulez"); } if (Est(Ch, TEXT("ban"))) { return Me->bBanOk ? TEXT("Les autres bannissent") : TEXT("Bannissez un champion"); } if (Est(Ch, TEXT("revele"))) { return TEXT("Champions bannis"); } if (Est(Ch, TEXT("final"))) { return TEXT("Préparez votre équipement"); }
	if (Est(Ch, TEXT("tour"))) { if (Ch.MonTour() && !Me->bVerrou) { return TEXT("À vous de choisir"); } bool bAmi = false; for (int32 N : Ch.Tour) { if (const FMobaSelection::FSiege* X = Ch.Siege(N)) { bAmi |= X->Equipe == Me->Equipe; } } return bAmi ? TEXT("Vos alliés choisissent") : TEXT("Les adversaires choisissent"); }
	return Ch.Genre == TEXT("hasard") ? TEXT("Votre champion est tiré au sort") : (Me->bVerrou ? TEXT("Vos alliés choisissent") : TEXT("Choisissez votre champion"));
}
/** C'est le moment de bannir. */
bool AMobaHUD::BanCentre() const { return bCentre && Est(Co()->Choix, TEXT("ban")); }
/** Qui a deja pris ce champion, ou s'il est banni ; -1 : libre. */
int32 AMobaHUD::PrisCentre(int32 H) const
{
	const FMobaSelection& Ch = Co()->Choix; const FMobaSelection::FSiege* Me = Ch.Mien(); if (!Me) { return -1; } for (const FMobaSelection::FSiege& X : Ch.S) { if (X.Num != Ch.Moi && X.bVerrou && X.Hero == H) { return X.Num; } } if (Ch.Pris.Contains(H)) { return 200; } for (int32 k = 0; k < 2; ++k) { if (Ch.Bans[k].Contains(H)) { return 100; } } if (Est(Ch, TEXT("ban"))) { for (const FMobaSelection::FSiege& X : Ch.S) { if (X.Num != Ch.Moi && X.Equipe == Me->Equipe && X.bBanOk && X.Ban == H) { return 100; } } } return -1;
}
void AMobaHUD::EquipesCentre()
{
	UMobaCentral* C = Co(); const FMobaSelection& Ch = C->Choix; const FMobaSelection::FSiege* Me = Ch.Mien(); if (!Me) { return; } const FMobaProfil& M = Moi(); const FMobaFile* F = C->File(Ch.File); const bool bPostes = F && F->bPostes, bHa = Ch.Genre == TEXT("hasard"), bBan = Est(Ch, TEXT("ban")), bDeux = F && F->Equipes == 2; const float T = GetWorld()->GetRealTimeSeconds(), Pu = 0.5f + 0.5f * FMath::Sin(T * 4);
	TArray<const FMobaSelection::FSiege*> L[2]; for (const FMobaSelection::FSiege& X : Ch.S) { if (X.Equipe == Me->Equipe) { L[0].Add(&X); } else if (bDeux) { L[1].Add(&X); } } const int32 Eq = FMath::Min(5, L[0].Num()); const float RH = Eq > 3 ? 126 : 156, Y0 = SH / 2 - (Eq > 3 ? 336 : 330), LW = 350, R = 47, Z = R * 128 / 53; const bool bEch = bHa || (Est(Ch, TEXT("tour")) || Est(Ch, TEXT("choix")) || Est(Ch, TEXT("final")));
	for (int32 k = 0; k < Eq; ++k)
	{
		const FMobaSelection::FSiege& X = *L[0][k]; const bool bMoi = X.Num == Ch.Moi, bTour = Ch.Tour.Contains(X.Num) && !X.bVerrou, bOk = X.bVerrou || (bHa && X.Hero >= 0); int32 H = bMoi ? (bBan ? Me->Vise : Picked) : (X.Hero >= 0 ? X.Hero : X.Vise); if (!Moba::Heroes().IsValidIndex(H)) { H = -1; } const float Y = Y0 + k * RH, CY = Y + RH / 2 - 8, PX = 122;
		if (bMoi || bTour) { Tex(TEXT("T_UI_FadeS"), 0, Y + 4, LW + 60, RH - 24, bTour ? Hex(0xC8923C, 0.28f + 0.16f * Pu) : Hex(bOk ? 0x1B6F86 : 0xC8923C, 0.30f)); Rect(0, Y + 4, 4, RH - 24, bOk ? Teal : GoldHi); }
		const int32 So[2] = { bMoi ? M.Sorts[0] : X.Sorts[0], bMoi ? M.Sorts[1] : X.Sorts[1] }; for (int32 i = 0; i < 2; ++i) { const float SX = 22, SY = CY - 35 + i * 37; Tex(*Im(TEXT("S"), FMath::Clamp(So[i], 0, Moba::Invocateurs().Num() - 1)), SX, SY, 33, 33, X.bOrdi && H < 0 ? FLinearColor(0.25f, 0.25f, 0.28f) : FLinearColor::White); Cadre(SX, SY, 33, 33, Hex(0x5A4A2A)); }
		Tex(TEXT("T_UI_Disc"), PX - R, CY - R, 2 * R, 2 * R, Hex(0x0C1622)); if (H >= 0) { const float Lu = bOk ? 1.f : 0.45f; RondImage(Im(TEXT("P"), H), PX, CY, R, FLinearColor(Lu, Lu, Lu, 1)); } else { Glyph(bPostes && X.Poste >= 0 && X.Poste < 5 ? PosteG[X.Poste] : TEXT("Profil"), PX, CY, 38, Hex(0x5C6B78)); } Tex(bOk || bTour ? TEXT("T_UI_CRondS") : TEXT("T_UI_CRond"), PX - Z / 2, CY - Z / 2, Z, Z, FLinearColor::White); if (bTour || (bBan && !X.bBanOk)) { Ring(PX, CY, R + 8, 1, A(bBan ? RedC : Teal, 0.25f + 0.35f * Pu), true); }
		if (F && F->Choisit() && X.Ban >= 0 && Moba::Heroes().IsValidIndex(X.Ban) && (bBan || Est(Ch, TEXT("revele")))) { const float BX = PX + 34, BY = CY + 32; RondImage(Im(TEXT("P"), X.Ban), BX, BY, 17, X.bBanOk ? FLinearColor(0.75f, 0.45f, 0.45f) : FLinearColor(0.4f, 0.3f, 0.3f)); Tex(TEXT("T_UI_CRond"), BX - 21, BY - 21, 42, 42, FLinearColor(1, 0.6f, 0.6f, 1)); Glyph(TEXT("Ban"), BX, BY, 26, Hex(0xFF6A5A, X.bBanOk ? 1.f : 0.5f)); }
		const FString Qui = bMoi ? C->Pseudo : (X.bOrdi ? MobaLangue::Tr(TEXT("Ordinateur")) : X.Pseudo); Tient(MobaLangue::Nom(Qui), PX + 68, CY - 24, 160, 15, X.bAbsent ? Hex(0xE0705E) : Mist, 0, Body); Tient(H >= 0 ? Moba::Heroes()[H].Name : FString(bBan ? (X.bBanOk ? TEXT("Prêt") : TEXT("Bannit…")) : (bTour ? TEXT("Choisit…") : TEXT("En attente"))), PX + 68, CY + 1, 160, 25, H >= 0 ? (bOk ? GoldHi : Hex(0xB9B2A0)) : (bTour || bBan ? Hex(0x7FD8E8) : Fog), 0, Deco);
		Text(bPostes && X.Poste >= 0 && X.Poste < 5 ? FString(Moba::NomPoste(X.Poste)) : (H >= 0 ? Moba::Heroes()[H].Role : FString()), PX + 68, CY + 27, 14.5f, Bone, 0, Body, true);
		if (!bMoi && bEch && (bHa || (Me->bVerrou && X.bVerrou)))      // echanger son champion avec celui-ci
		{
			const bool bRecu = Ch.Echanges.Contains(FIntPoint(X.Num, Ch.Moi)), bDit = Ch.Echanges.Contains(FIntPoint(Ch.Moi, X.Num)); const float EX = 330; if (bRecu) { Tex(TEXT("T_UI_Glow"), EX - 60, CY - 60, 130, 120, A(Gold, 0.3f + 0.2f * Pu)); Signe(TEXT("Coche"), EX - 16, CY, 24, EAct::JoEchange, X.Num * 2 + 1, true); Signe(TEXT("Close"), EX + 22, CY, 19, EAct::JoEchange, X.Num * 2, false); Text(TEXT("Échanger ?"), EX + 2, CY + 30, 13.5f, GoldHi, 1, Body, true); } else { if (Signe(TEXT("Echange"), EX, CY, 24, EAct::JoEchange, X.Num * 2 + (bDit ? 0 : 1), bDit)) { Text(bDit ? TEXT("Annuler") : TEXT("Échanger"), EX, CY + 26, 13.5f, GoldHi, 1, Body, true); } }
		}
	}
	// En face : cache jusqu'au chargement, sauf en draft
	const int32 En = !bDeux ? (F && F->Equipes > 1 ? 1 : 0) : (F ? FMath::Min(5, F->Equipe) : 0); for (int32 k = 0; k < En; ++k)
	{
		const FMobaSelection::FSiege* X = L[1].IsValidIndex(k) ? L[1][k] : nullptr; const float Y = Y0 + k * RH, CY = Y + RH / 2 - 8, QX = SW - 122; const bool bTour = X && Ch.Tour.Contains(X->Num) && !X->bVerrou; const int32 H = X && X->bVerrou && Moba::Heroes().IsValidIndex(X->Hero) ? X->Hero : -1; if (bTour) { Tex(TEXT("T_UI_FadeS"), SW - LW - 60, Y + 4, LW + 60, RH - 24, Hex(0xB0402E, 0.24f + 0.16f * Pu), 1, 0, 0, 1); Rect(SW - 4, Y + 4, 4, RH - 24, Hex(0xE0705E)); }
		Tex(TEXT("T_UI_Disc"), QX - R, CY - R, 2 * R, 2 * R, Hex(0x160E12)); if (H >= 0) { RondImage(Im(TEXT("P"), H), QX, CY, R, FLinearColor::White); } else { Glyph(TEXT("Profil"), QX, CY + 2, 48, Hex(0x5C4046)); } Tex(TEXT("T_UI_CRond"), QX - Z / 2, CY - Z / 2, Z, Z, FLinearColor(0.9f, 0.62f, 0.62f, 1)); if (bTour) { Ring(QX, CY, R + 8, 1, A(RedC, 0.25f + 0.35f * Pu), true); }
		if (!bDeux) { Text(F->Id == TEXT("lice") ? FString(TEXT("7 duos en face")) : FString::Printf(TEXT("%d adversaires"), F->Places() - F->Equipe), QX - 68, CY - 6, 19, Hex(0xC98C84), 2, Deco, true); Text(TEXT("Choix caché"), QX - 68, CY + 18, 14, Mist, 2, Body, true); continue; }
		Text(FString::Printf(TEXT("Adversaire %d"), k + 1), QX - 68, CY - (X ? 24 : 6), X ? 15 : 19, X ? Mist : Hex(0xC98C84), 2, X ? Body : Deco, true); if (!X) { Text(TEXT("Choix caché"), QX - 68, CY + 18, 14, Mist, 2, Body, true); continue; } Tient(H >= 0 ? Moba::Heroes()[H].Name : FString(bBan ? (X->bBanOk ? TEXT("Prêt") : TEXT("Bannit…")) : (bTour ? TEXT("Choisit…") : TEXT("En attente"))), QX - 68, CY + 1, 160, 25, H >= 0 ? Hex(0xFFB0A2) : (bTour || bBan ? Hex(0xE08A7C) : Fog), 2, Deco); if (H >= 0) { Text(Moba::Heroes()[H].Role, QX - 68, CY + 27, 14.5f, Bone, 2, Body, true); }
	}
	// Champions bannis, en haut de chaque cote
	if (F && F->Choisit() && !Est(Ch, TEXT("declare")))
	{
		for (int32 c = 0; c < 2; ++c)
		{
			const int32 Ca = c == 0 ? Me->Equipe : 1 - Me->Equipe; const TArray<int32>& B = Ch.Bans[Ca & 1]; for (int32 i = 0; i < F->Equipe; ++i) { const float W = 46, X = c == 0 ? 40 + i * (W + 8) : SW - 40 - W - i * (W + 8), Y = 46; const int32 H = B.IsValidIndex(i) && Moba::Heroes().IsValidIndex(B[i]) ? B[i] : -1; Rect(X, Y, W, W, Hex(0x0A0E14)); if (H >= 0) { Tex(*Im(TEXT("P"), H), X, Y, W, W, FLinearColor(0.55f, 0.48f, 0.48f)); } if (H >= 0 || B.IsValidIndex(i)) { Glyph(TEXT("Ban"), X + W / 2, Y + W / 2, 36, Hex(0xE0503E, H >= 0 ? 0.9f : 0.3f)); } Cadre(X, Y, W, W, c == 0 ? Hex(0x4E7A94) : Hex(0x8A4038)); if (H >= 0 && Over(X, Y, W, W)) { Text(Moba::Heroes()[H].Name, X + W / 2, Y + W + 14, 14, Ivory, 1, Bold, true); } }
		}
	}
	// Discussion de l'equipe
	int32 Gens = 0; for (const FMobaSelection::FSiege* X : L[0]) { Gens += X->bOrdi ? 0 : 1; } if (Gens > 1 || C->ChoixDit.Num()) { const float W = 330, HH = 206, X = 14, Y = SH - HH - 14; Pane(X, Y, W, HH, 0.90f, 1); Mots(C->ChoixDit, X + 14, Y + HH - 56, W - 28, Y + 10); Zone(27, TEXT("Écrire à l’équipe"), X + 10, Y + HH - 46, W - 20, 36); }
}
/** Le grand bouton : bannir, puis verrouiller. */
void AMobaHUD::BoutonCentre()
{
	const FMobaSelection& Ch = Co()->Choix; const FMobaSelection::FSiege* Me = Ch.Mien(); if (!Me || Ch.Genre == TEXT("hasard") || Est(Ch, TEXT("final"))) { return; } const bool bBan = Est(Ch, TEXT("ban")), bChoix = Est(Ch, TEXT("choix")) || Est(Ch, TEXT("tour")), bPeut = bBan ? !Me->bBanOk && BanSel != -1 : ((Est(Ch, TEXT("choix")) || Ch.MonTour()) && !Me->bVerrou && Picked >= 0 && PrisCentre(Picked) < 0); const float T = GetWorld()->GetRealTimeSeconds(), CX = SW / 2, W = 400, HH = W * 120 / 460, X = CX - W / 2, Y = SH - 200 - HH - 2; const float E = Ease(Key(1580), bPeut && Over(X, Y, W, HH) ? 1 : 0); const FLinearColor Co1 = bBan ? FLinearColor(1, 0.62f, 0.56f, 1) : FLinearColor::White;
	Tex(bPeut ? TEXT("T_UI_CVerrou") : TEXT("T_UI_CVerrouD"), X, Y, W, HH, Co1); const float Pu = bPeut ? 0.35f + 0.15f * FMath::Sin(T * 3) + 0.5f * E : 0; if (Pu > 0) { Tex(TEXT("T_UI_CVerrouS"), X, Y, W, HH, A(Co1, Pu)); }
	Text(bBan ? (Me->bBanOk ? TEXT("Banni") : (BanSel == 999 ? TEXT("Ne rien bannir") : TEXT("Bannir"))) : (Me->bVerrou ? TEXT("Verrouillé") : (bChoix ? TEXT("Verrouiller") : TEXT("Bientôt"))), CX, Y + HH * 0.51f, 29, bPeut ? FMath::Lerp(GoldHi, FLinearColor(1, 0.98f, 0.92f), E) : Fog, 1, Deco, true); if (bPeut) { Click(X + 30, Y + 8, W - 60, HH - 16, EAct::Verrou); }
}

// ================================================================= La liste des serveurs
void AMobaHUD::DrawServeurs()
{
	UMobaCentral* C = Co(); UMobaEnLigne* L = UMobaEnLigne::Get(this); if (!L) { return; } L->Cherche(); if (C) { C->DemandeServeurs(FiltreSv >= 0 ? UMobaEnLigne::NomCarte(FiltreSv) : FString()); } if (!Textes[6].IsEmpty()) { SvSel = 0; SvOu.Empty(); } const float CX = SW / 2, Y0 = SH / 2 - 420, HH = 830, T = GetWorld()->GetRealTimeSeconds(); if (Textes[10].IsEmpty()) { Textes[10] = FString::FromInt(L->PortHote); }
	Cover(TEXT("T_UI_Accueil"), 1.06f, Drift * -16, FLinearColor(0.32f, 0.34f, 0.42f, 1)); Tex(TEXT("T_UI_Vignette"), 0, 0, SW, SH, FLinearColor(0, 0, 0, 0.8f)); Embers(12, Hex(0x7FD8E8)); const float LX = CX - 772, LW = 1000; Pane(LX, Y0, LW, HH, 0.95f, 1); Text(TEXT("Serveurs"), LX + 34, Y0 + 44, 31, GoldHi, 0, Deco, true);
	// Un seul mode a la fois, ou tous
	{ const int32 N = Moba::Cartes().Num(); const float Z = 38, X0 = LX + LW - 34 - (N + 1) * (Z + 8) + 8; for (int32 i = -1; i < N; ++i) { const float X = X0 + (i + 1) * (Z + 8), Y = Y0 + 25; const bool bS = FiltreSv == i, bO = Over(X, Y, Z, Z); if (i < 0) { Rect(X, Y, Z, Z, Hex(0x0C1826)); Glyph(TEXT("Toutes"), X + Z / 2, Y + Z / 2, 22, bS || bO ? GoldHi : Mist); } else { const float Lu = bS || bO ? 1.f : 0.5f; Tex(*MiniDe(i), X, Y, Z, Z, FLinearColor(Lu, Lu, Lu)); } Cadre(X, Y, Z, Z, bS ? Teal : (bO ? GoldHi : Hex(0x5A4A2A)), bS ? 2 : 1); Click(X, Y, Z, Z, EAct::SvCarte, i); if (bO) { const FString Nm = i < 0 ? FString(TEXT("Tous les modes")) : FString(Moba::Cartes()[i].Nom); Text(Nm, X0 - 16, Y + Z / 2, 16, GoldHi, 2, Body, true); } } }
	Rect(LX + 34, Y0 + 76, LW - 68, 1, Hex(0x6B5630, 0.7f));
	// Ceux du service, puis ceux que l'on a ajoutes a la main par leur adresse
	struct FLigne { int64 Id = 0; FString Nom, Etape, Mods, Hote, Ou, Genre; int32 Carte = -1, J = 0, P = 0, Libres = 0, Amis = 0; bool bPrivee = false, bOff = false, bVieux = false; float Ping = -1; }; TArray<FLigne> Ls; const FString Vers = FString::FromInt(FMobaPrise::Version);
	if (C) for (const FMobaServeurD& S1 : C->Serveurs) { FLigne V; V.Id = S1.Id; V.Nom = S1.Nom; V.Etape = S1.Etape; V.Mods = S1.Mods; V.Hote = S1.Hote; V.Carte = Moba::CarteDeNom(S1.Carte); V.J = S1.Joueurs; V.P = S1.Places; V.Libres = S1.Libres; V.Amis = S1.Amis; V.bPrivee = S1.bPrivee; V.bOff = S1.bOfficiel; const FMobaFile* Fi = S1.File.IsEmpty() ? nullptr : C->File(S1.File); V.Genre = Fi ? MobaLangue::Tr(Fi->NomGenre()) : V.bOff || S1.Hote.IsEmpty() ? FString() : MobaLangue::Tr(TEXT("Personnalisée")); if (V.Nom.IsEmpty()) { V.Nom = V.Hote.IsEmpty() ? V.Carte >= 0 ? MobaLangue::Tr(Moba::Cartes()[V.Carte].Nom) : FString() : MobaLangue::Tr(FString::Printf(TEXT("Partie de %s"), *V.Hote)); V.Hote.Reset(); } V.bVieux = !S1.Version.IsEmpty() && S1.Version != Vers; if (FiltreSv < 0 || V.Carte == FiltreSv) { Ls.Add(V); } }
	if (const TMap<FString, FMobaAffiche>* Tr = L->Trouves()) { static const TCHAR* Et[5] = { TEXT("salon"), TEXT("choix"), TEXT("chargement"), TEXT("partie"), TEXT("bilan") }; for (const TPair<FString, FMobaAffiche>& P : *Tr) { FLigne V; V.Ou = P.Key; V.Nom = P.Value.Nom; V.Etape = Et[FMath::Min<int32>(P.Value.Phase, 4)]; V.Mods = P.Value.Mods; V.Carte = P.Value.Carte < MobaMods::Cartes0() ? P.Value.Carte : -1; V.J = P.Value.Joueurs; V.P = P.Value.Places; V.Libres = V.P - V.J; V.bVieux = P.Value.Version != FMobaPrise::Version; V.Ping = P.Value.Ping; if (FiltreSv < 0 || V.Carte == FiltreSv) { Ls.Add(V); } } }
	Ls.StableSort([](const FLigne& P, const FLigne& R) { return P.Amis != R.Amis ? P.Amis > R.Amis : (P.J != R.J ? P.J > R.J : P.Nom < R.Nom); });
	const float RY = Y0 + 92, RH = 70, Vue1 = 8.f * RH, D0 = Defile(60, LX + 24, RY, LW - 48, Vue1, Ls.Num() * RH, RH); SvVus.Reset(); const FLigne* Choisi = nullptr;
	for (int32 i = 0; i < Ls.Num(); ++i)
	{
		const FLigne& V = Ls[i]; const bool bS = V.Id ? SvSel == V.Id : (SvSel == 0 && SvOu == V.Ou); if (bS) { Choisi = &V; } SvVus.Add({ V.Id, V.Ou }); const float Y = RY + i * RH - D0; Al = Estompe(Y, RH, RY, RY + Vue1); if (Al <= 0.02f) { continue; } const bool bO = Over(LX + 28, Y, LW - 70, RH - 8); const float E = Ease(Key(2240, i), bS ? 1 : (bO ? 0.5f : 0)); Rect(LX + 28, Y, LW - 70, RH - 8, FMath::Lerp(Hex(0x0B131C, 0.75f), Hex(0x1A3540, 0.9f), E)); Rect(LX + 28, Y, 3, RH - 8, bS ? Teal : Hex(0x6B5630));
		if (V.Carte >= 0) { Tex(*MiniDe(V.Carte), LX + 42, Y + 6, 50, 50, FLinearColor::White); } Cadre(LX + 42, Y + 6, 50, 50, Hex(0x5A4A2A)); Tient(MobaLangue::Nom(V.Nom), LX + 110, Y + 21, 380, 20, FMath::Lerp(Bone, GoldHi, E), 0, Deco); float Nx = LX + 122 + FMath::Min(380.f, Measure(MobaLangue::Nom(V.Nom), 20, Deco).X); if (V.bPrivee) { Glyph(TEXT("Cadenas"), Nx, Y + 20, 15, Gold); Nx += 22; } if (V.Amis) { Glyph(TEXT("EDuo"), Nx, Y + 20, 18, Hex(0x7BD88F)); }
		const FString Ho = V.Id ? (V.bOff ? MobaLangue::Tr(TEXT("Serveur officiel")) : (V.Hote.IsEmpty() ? FString() : V.Hote)) : MobaLangue::Tr(TEXT("Ajouté par adresse")); Tient(MobaLangue::Nom((V.Carte >= 0 ? MobaLangue::Tr(Moba::Cartes()[V.Carte].Nom) : MobaLangue::Tr(TEXT("Une carte de mod"))) + (V.Genre.IsEmpty() ? TEXT("") : TEXT("  ·  ") + V.Genre) + (Ho.IsEmpty() ? TEXT("") : TEXT("  ·  ") + Ho)), LX + 110, Y + 45, 420, 14.5f, Mist);
		const bool bMo = V.Carte >= 0 && Moba::Cartes()[V.Carte].Regle == EMobaRegle::Terres, bAt = V.Etape == TEXT("attente"), bSa = bAt || V.Etape == TEXT("salon"); const TCHAR* Ph = bMo ? TEXT("Monde ouvert") : bAt ? TEXT("En attente de joueurs") : bSa ? TEXT("Au salon") : V.Etape == TEXT("choix") ? TEXT("Choix des champions") : V.Etape == TEXT("chargement") ? TEXT("Chargement") : V.Etape == TEXT("bilan") ? TEXT("Fin de partie") : TEXT("Partie en cours"); Text(V.bVieux ? TEXT("Autre version du jeu") : Ph, LX + 570, Y + (V.Mods.IsEmpty() ? 31 : 21), 16, V.bVieux ? Hex(0xFF8A7A) : (bSa || bMo ? Hex(0x7FD8E8) : Mist), 0, Body, true); if (!V.Mods.IsEmpty()) { Tient(MobaLangue::Tr(TEXT("Mods : ")) + V.Mods, LX + 570, Y + 45, 210, 14, Gold); }
		Text(FString::Printf(TEXT("%d / %d"), V.J, V.P), LX + LW - 130, Y + 31, 19, V.Libres <= 0 ? Hex(0xFF8A7A) : Ivory, 1, Bold, true); if (V.Ping >= 0) { Text(FString::Printf(TEXT("%d ms"), FMath::RoundToInt(V.Ping)), LX + LW - 58, Y + 31, 15, V.Ping < 60 ? Hex(0x7BD88F) : Gold, 2, Body, true); } if (Al > 0.5f) { Click(LX + 28, Y, LW - 70, RH - 8, EAct::SvSel, i); }
	}
	Al = 1; if (!Ls.Num()) { if (C && !C->bServeurs) { Text(TEXT("Lecture de la liste"), LX + LW / 2, RY + 220, 22, Bone, 1, Deco, true); Rect(LX + LW / 2 - 100 + 140 * FMath::Frac(T * 0.6f), RY + 250, 60, 3, Teal); } else { Text(TEXT("Aucune partie ouverte pour ce mode"), LX + LW / 2, RY + 210, 22, Bone, 1, Deco, true); Text(TEXT("Ouvrez la vôtre : les autres la verront ici."), LX + LW / 2, RY + 244, 16, Mist, 1, Body, true); } }
	const float FY = Y0 + HH - 100; Rect(LX + 34, FY - 18, LW - 68, 1, Hex(0x6B5630, 0.7f)); Text(TEXT("Adresse IP ou nom de domaine"), LX + 34, FY + 4, 15, Mist, 0, Body, true); Zone(6, TEXT("jeu.exemple.fr:7780"), LX + 34, FY + 20, 460, 46);
	const bool bAd = !Textes[6].TrimStartAndEnd().IsEmpty(); Button(TEXT("Rejoindre"), LX + LW - 274, FY + 4, 246, 68, EAct::SvRejoint, 0, true, bAd || (Choisi && !Choisi->bVieux && Choisi->Libres > 0));
	// Ouvrir la sienne
	const float RX = LX + LW + 24, RW = 520; Pane(RX, Y0, RW, HH, 0.95f, 1); Text(TEXT("Ouvrir une partie"), RX + 34, Y0 + 44, 31, GoldHi, 0, Deco, true); Rect(RX + 34, Y0 + 76, RW - 68, 1, Hex(0x6B5630, 0.7f)); const int32 Nc = Moba::Cartes().Num(); const float Dc = Defile(61, RX + 24, Y0 + 90, RW - 48, 392, Nc * 78, 78);
	for (int32 i = 0; i < Nc; ++i)
	{
		const FMobaCarte& Ca = Moba::Cartes()[i]; const float Y = Y0 + 94 + i * 78 - Dc; Al = Nc > 5 ? Estompe(Y, 70, Y0 + 90, Y0 + 482) : 1; if (Al <= 0.02f) { continue; } const bool bS = HoteCarte == i, bO = Over(RX + 28, Y, RW - 56, 70); const float E = Ease(Key(1920, i), bS ? 1 : (bO ? 0.5f : 0)); Rect(RX + 28, Y, RW - 56, 70, FMath::Lerp(Hex(0x0B131C, 0.75f), Hex(0x1A3540, 0.9f), E)); Cadre(RX + 28, Y, RW - 56, 70, bS ? Teal : FMath::Lerp(Hex(0x4A3E24), GoldHi, E), bS ? 2 : 1);
		Tex(*MiniDe(i), RX + 38, Y + 8, 54, 54, FLinearColor::White); Tient(Ca.Nom, RX + 110, Y + 25, RW - 160, 21, FMath::Lerp(Bone, GoldHi, E), 0, Deco); Tient(Ca.Regle == EMobaRegle::Terres && !Moba::GChoixMonde.Nom.IsEmpty() ? FString::Printf(TEXT("Votre monde : %s"), *Moba::GChoixMonde.Nom) : FString(Ca.Format), RX + 110, Y + 50, RW - 160, 15, Mist); if (Al > 0.5f) { Click(RX + 28, Y, RW - 56, 70, EAct::LigneCarte, i); }
	}
	Al = 1; const float HY = Y0 + 504; Text(TEXT("Nom de la partie"), RX + 34, HY, 15, Mist, 0, Body, true); Zone(8, *FString::Printf(TEXT("Partie de %s"), *Moi().Nom), RX + 34, HY + 16, RW - 68, 46); 
	for (int32 i = 0; i < 2; ++i) { const float BW = (RW - 80) / 2, BX = RX + 34 + i * (BW + 12), BY = HY + 88; const bool bS = bOuvrePrivee == (i == 1), bO = Over(BX, BY, BW, 52); Rect(BX, BY, BW, 52, A(Encre, 0.92f)); if (bS) { Tex(TEXT("T_UI_FadeV"), BX, BY, BW, 52, A(Teal, 0.32f)); } Cadre(BX, BY, BW, 52, bS ? Teal : (bO ? GoldHi : Hex(0x5A4A2A)), bS ? 2 : 1); Text(i ? TEXT("Privée") : TEXT("Publique"), BX + BW / 2, BY + 26, 19, bS || bO ? GoldHi : Bone, 1, Deco, true); Click(BX, BY, BW, 52, EAct::SvPrive, i); }
	Text(bOuvrePrivee ? TEXT("Seuls vos amis la voient et peuvent entrer") : TEXT("Tout le monde peut entrer"), RX + RW / 2, HY + 166, 16, Mist, 1, Body, true); Button(TEXT("Ouvrir la partie"), RX + 90, Y0 + HH - 100, RW - 180, 74, EAct::LigneHeberge, 0, true);
}

// ================================================================= Gestes
bool AMobaHUD::ClicJouer(EAct Act, int32 Arg, bool bRight)
{
	UMobaCentral* C = Co(); if (!C) { return false; } UMobaEnLigne* L = UMobaEnLigne::Get(this); FMobaProfil& M = Moi(); auto Qui = [this, Arg]() { return Cibles.IsValidIndex(Arg) ? Cibles[Arg] : (int64)0; }; auto Un = [](const TCHAR* T, int64 Id) { return FMobaEnvoi(T).N(TEXT("id"), (double)Id); };
	const bool bMenu = G->Phase == EMobaPhase::Select && !G->Loading();
	switch (Act)
	{
	case EAct::JoType: { const TArray<FType> Ts = Types(C, CarteMode()); if (Ts.IsValidIndex(Arg)) { GVoulu = Ts[Arg].Cle; } Son(); return true; }
	case EAct::JoHote: C->bHeberge = !C->bHeberge; C->ReglagesGroupe(); Son(); return true;
	case EAct::JoMode: if (C->Groupe.Id) { if (const FMobaFile* F = C->File(C->Groupe.File)) { M.Carte = F->IdxCarte(); PageCarte = -1; GVoulu = F->Id; } } Go(EMobaScreen::Mode); Son(); return true;
	case EAct::JoPosteMenu: MenuPoste = MenuPoste == Arg ? -1 : Arg; Son(); return true;
	case EAct::JoPoste: { const int32 s = Arg / 10, p = Arg % 10; if (p != 5 && C->MesPostes[1 - s] == p) { C->MesPostes[1 - s] = C->MesPostes[s]; } C->MesPostes[s] = p; MenuPoste = -1; if (C->MesPostes[0] < 5) { M.Poste = C->MesPostes[0]; } C->GardePrefs(); C->ReglagesGroupe(); Son(); return true; }
	case EAct::JoCherche: C->Dit(FMobaEnvoi(TEXT("cherche"))); Son(TEXT("S_Buff"), 0.4f); return true;
	case EAct::JoArrete: C->Dit(FMobaEnvoi(TEXT("annule"))); Son(); return true;
	case EAct::JoQuitte: C->Dit(FMobaEnvoi(TEXT("groupe_quitte")), [](const FMobaJ&, const FString&) {}); C->Groupe = {}; GroupeVu = 0; Go(EMobaScreen::Mode); Son(); return true;
	case EAct::JoInvite: bInvite = true; Son(); return true;
	case EAct::JoRetire: C->Dit(Un(TEXT("groupe_retire"), Qui())); Son(); return true;
	case EAct::JoChef: C->Dit(Un(TEXT("groupe_chef"), Qui())); Son(); return true;
	case EAct::JoAccepte: C->Appel.bMoi = true; C->Dit(FMobaEnvoi(TEXT("repond_partie")).B(TEXT("oui"), true)); Son(TEXT("S_Buff"), 0.6f); return true;
	case EAct::JoRefuse: C->Dit(FMobaEnvoi(TEXT("repond_partie")).B(TEXT("oui"), false)); Son(); return true;
	case EAct::JoReprend: C->Revient(); Son(TEXT("S_Buff"), 0.5f); return true;
	case EAct::JoRecule: if (L) { L->Quitte(); } Son(); return true;
	case EAct::JoEchange: C->Dit(Un(TEXT("choix_echange"), Arg / 2).B(TEXT("oui"), (Arg & 1) != 0)); Son(); return true;
	case EAct::SvCarte: FiltreSv = Arg; C->ServeursT = 0; C->bServeurs = false; C->Serveurs.Reset(); Defils.Remove(60); Son(); return true;
	case EAct::SvSel: { if (!SvVus.IsValidIndex(Arg)) { return true; } const double Now = Ici(); const TPair<int64, FString> V = SvVus[Arg]; const bool bDeux = SvSel == V.Key && SvOu == V.Value && Now - LigneClic < 0.4; SvSel = V.Key; SvOu = V.Value; LigneClic = Now; Textes[6].Empty(); Son(); if (bDeux) { ClicJouer(EAct::SvRejoint, 0, false); } return true; }
	case EAct::SvPrive: bOuvrePrivee = Arg != 0; Son(); return true;
	case EAct::SvRejoint: { const FString Ad = Textes[6].TrimStartAndEnd(); Champ = 0; if (!L || (Ad.IsEmpty() && !SvSel && SvOu.IsEmpty())) { return true; } if (!Ad.IsEmpty()) { L->Rejoint(Ad); } else if (SvSel) { C->RejointServeur(SvSel); } else { L->Rejoint(SvOu); } Son(TEXT("S_Buff"), 0.4f); return true; }
	default: break;
	}
	if (!bMenu) { return false; }
	if (Act == EAct::Valide)
	{
		const TArray<FType> Ts = Types(C, CarteMode()); const FType& T = Ts[TypeDe(Ts)]; M.Sauve(); Son(); if (T.F) { C->OuvreGroupe(T.F->Id); Go(EMobaScreen::Lobby); return true; } if (T.Cle == Liste) { ClicJouer(EAct::SvCarte, CarteMode(), false); HoteCarte = CarteMode(); Go(EMobaScreen::EnLigne); return true; }
		if (C->Groupe.Id) { C->Dit(FMobaEnvoi(TEXT("groupe_quitte")), [](const FMobaJ&, const FString&) {}); C->Groupe = {}; GroupeVu = 0; } return false;      // contre l'ordinateur : le deroule d'avant
	}
	if (Act == EAct::Nav && (Arg == (int32)EMobaScreen::Mode || Arg == (int32)EMobaScreen::Salon) && C->Groupe.Id && !(L && L->EnLigne())) { Go(EMobaScreen::Lobby); Son(); return true; }
	if (!bCentre) { return false; } const FMobaSelection& Ch = C->Choix; const FMobaSelection::FSiege* Me = Ch.Mien(); if (!Me) { return false; } const bool bBan = Est(Ch, TEXT("ban")), bHa = Ch.Genre == TEXT("hasard");
	switch (Act)
	{
	case EAct::PickHero:
	{
		if (bHa || (bBan ? Me->bBanOk : Me->bVerrou)) { return true; } int32 H = Arg; if (H == 999 && !bBan) { TArray<int32> R; for (int32 i = 0; i < Moba::Heroes().Num(); ++i) { if (PrisCentre(i) < 0 && i != Picked) { R.Add(i); } } if (!R.Num()) { return true; } H = R[FMath::RandRange(0, R.Num() - 1)]; } if (H != 999 && PrisCentre(H) >= 0) { return true; }
		VoeuT = 0.9f; FicheTip = 0; Son(); if (bBan) { BanSel = H; C->Dit(FMobaEnvoi(TEXT("choix_ban")).N(TEXT("hero"), H == 999 ? -1 : H).B(TEXT("oui"), false), [](const FMobaJ&, const FString&) {}); } else { Picked = H; C->Dit(FMobaEnvoi(TEXT("choix_vise")).N(TEXT("hero"), H), [](const FMobaJ&, const FString&) {}); } return true;
	}
	case EAct::Verrou: VerrouCentre(); return true;
	case EAct::Relance: if (Me->Relances > 0) { C->Dit(FMobaEnvoi(TEXT("choix_relance"))); Son(TEXT("S_Buff"), 0.5f); } return true;
	case EAct::Banc: if (Banc.IsValidIndex(Arg)) { C->Dit(FMobaEnvoi(TEXT("choix_banc")).N(TEXT("hero"), Banc[Arg])); Son(); } return true;
	case EAct::Refuse: if (!bAskLeave) { bAskLeave = true; Son(); } else { bAskLeave = false; C->Dit(FMobaEnvoi(TEXT("choix_quitte"))); Son(); } return true;
	case EAct::Pret: case EAct::Nav: case EAct::Cherche: case EAct::Accepte: case EAct::Annule: case EAct::Carte: return true;
	default: return false;
	}
}
void AMobaHUD::VerrouCentre()
{
	UMobaCentral* C = Co(); if (!C || !bCentre) { return; } const FMobaSelection& Ch = C->Choix; const FMobaSelection::FSiege* Me = Ch.Mien(); if (!Me) { return; }
	if (Est(Ch, TEXT("ban"))) { if (Me->bBanOk || BanSel == -1) { return; } VoeuT = 0.9f; C->Dit(FMobaEnvoi(TEXT("choix_ban")).N(TEXT("hero"), BanSel == 999 ? -1 : BanSel).B(TEXT("oui"), true)); Son(TEXT("U_verrou"), 0.5f); return; }
	if (!Me->bVerrou && Picked >= 0 && PrisCentre(Picked) < 0 && (Est(Ch, TEXT("choix")) || Ch.MonTour())) { VoeuT = 0.9f; C->Dit(FMobaEnvoi(TEXT("choix_verrou")).N(TEXT("hero"), Picked)); }
}
