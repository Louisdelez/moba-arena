// Jeu en ligne a l'ecran : chercher ou ouvrir une partie, le salon commun, la discussion, et le suivi du choix des champions.
#include "MobaHUD.h"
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
	FString Forme(const FMobaCarte& C, int32 Taille) { return C.Regle == EMobaRegle::Melee && !C.bMod ? FString::Printf(TEXT("%d contre %d  ·  une seule voie"), Taille, Taille) : FString(C.Format); }
	int32 Limite(int32 Champ) { switch (Champ) { case 2: case 4: return 18; case 6: return 60; case 7: case 9: return 24; case 8: return 34; case 10: return 5; case 11: case 12: return 110; case 13: return 28; case 14: return 24; default: return 24; } }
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
void AMobaHUD::ApresSaisie()
{
	if (Champ == 0 || Champ == 2) { const int32 P = MobaPages::Active(); if (P > 0 && !Textes[2].TrimStartAndEnd().IsEmpty()) { MobaPages::Toutes()[P].Nom = Textes[2]; if (Champ == 0) { MobaPages::Sauve(); } } }
	if (Champ == 0 || Champ == 4) { FMobaProfil& M = FMobaProfil::Moi(); if (!Textes[4].TrimStartAndEnd().IsEmpty()) { M.Nom = Textes[4]; if (Champ == 0) { M.Sauve(); } } }
}
/** Entree : ce que le champ sait faire. Vrai : l'ecriture continue. */
bool AMobaHUD::ValideSaisie(int32 Id)
{
	UMobaEnLigne* L = UMobaEnLigne::Get(this); if (!L) { return false; }
	if (Id == 6 || Id == 7) { ClicLigne(EAct::LigneRejoint, 0, false); return false; }
	if (Id == 13 || Id == 14) { return false; }
	if (Id == 11) { L->Dire(Textes[11], false); Textes[11].Empty(); return true; }
	if (Id == 12) { FString T = Textes[12].TrimStartAndEnd(); const bool bTous = T.RemoveFromStart(TEXT("/tous")) || T.RemoveFromStart(TEXT("/all")); L->Dire(T, !bTous); Textes[12].Empty(); return false; } return false;
}
void AMobaHUD::OuvreChat() { if (UMobaEnLigne* L = UMobaEnLigne::Get(this); L && L->EnPartie()) { Champ = 12; Textes[12].Empty(); EcritDepuis = GFrameCounter; } }

// ================================================================= Suivi du salon
bool AMobaHUD::AuHasard() const { const FMobaCarte& C = Carte_(FMobaProfil::Moi().Carte); return C.bHasard || (C.Regle == EMobaRegle::Melee && (bLigne ? UMobaEnLigne::Get(this)->Salon.bHasard : C.Equipe > 1)); }
/** Hors ligne : la taille d'equipe retenue par le joueur, sur la carte a une seule voie. */
void AMobaHUD::TailleSolo()
{
	const UMobaEnLigne* L = UMobaEnLigne::Get(this); if ((L && L->Relie()) || Moba::Serveur()) { return; } int32 N = FMobaProfil::Moi().Taille; if (Moba::Essai()) { N = 5; FParse::Value(FCommandLine::Get(), TEXT("MobaTaille="), N); }
	for (int32 i = 0; i < Moba::Cartes().Num(); ++i) { if (Moba::Cartes()[i].Regle == EMobaRegle::Melee && !Moba::Cartes()[i].bMod) { Moba::RegleTaille(i, N); } }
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
		if (bChoix) { Picked = -1; bVerrou = false; FiltreRole = -1; Textes[1].Empty(); Defils.Remove(48); Banc.Reset(); Relances = 2; RecuVu = -1; for (int32& X : Allie) { X = -1; } Go(EMobaScreen::Choix); Son(TEXT("S_Horn"), 0.35f); }
		else if (bPremier || Screen == EMobaScreen::Choix || Screen == EMobaScreen::Final) { Go(EMobaScreen::Groupe); }
	}
	if (bChoix)
	{
		const FMobaSalon::FSiege& Me = Sa.S[Sa.MaPlace];
		if (L->Recu != RecuVu)
		{
			RecuVu = L->Recu; if (Me.Hero >= 0 && (VoeuT <= 0 || Sa.bHasard || Me.bVerrou)) { Picked = Me.Hero; } bVerrou = Me.bVerrou; Relances = Sa.Relances; Banc = Sa.Banc;
			for (int32 i = 0; i < 4; ++i) { const FMobaSalon::FSiege* X = SiegeAllie(i); const int32 H = X && X->Num >= 0 && X->bVerrou ? X->Hero : -1; if (H >= 0 && Allie[i] < 0) { Son(TEXT("S_Click"), 0.35f); } Allie[i] = H; }
		}
		if (Screen == EMobaScreen::Choix && bVerrou && AlliesPrets() && Sa.Reste <= 12.5f && Carte_(Sa.Carte).Regle != EMobaRegle::Terres) { Go(EMobaScreen::Final); Fade = 0.5f; }
	}
	if (TenueT <= 0 && Sa.Etape <= EMobaEtape::Choix && Sa.MaPlace >= 0) { TenueT = 0.35f; const int32 H = FMath::Max(0, Picked); const FString T = FString::Printf(TEXT("%d %d %d %d %d "), H, M.Chroma[H], M.Sorts[0], M.Sorts[1], M.Poste) + MobaPages::Pour(H).Ecrit(); if (T != TenueDite) { TenueDite = T; L->EnvoieTenue(); } }
}
/** La i-eme personne de mon equipe, apres moi. */
const FMobaSalon::FSiege* AMobaHUD::SiegeAllie(int32 i) const { const UMobaEnLigne* L = UMobaEnLigne::Get(this); if (!L) { return nullptr; } const FMobaSalon& Sa = L->Salon; if (Carte_(Sa.Carte).Total > 0) { return nullptr; } for (int32 k = 0; k < Sa.S.Num(); ++k) { if (k != Sa.MaPlace && Sa.Allies(k, Sa.MaPlace) && i-- == 0) { return &Sa.S[k]; } } return nullptr; }
const FMobaSalon::FSiege* AMobaHUD::SiegeAdverse(int32 i) const { const UMobaEnLigne* L = UMobaEnLigne::Get(this); if (!L) { return nullptr; } const FMobaSalon& Sa = L->Salon; if (Carte_(Sa.Carte).Total > 0) { return nullptr; } for (int32 k = 0; k < Sa.S.Num(); ++k) { if (!Sa.Allies(k, Sa.MaPlace) && i-- == 0) { return &Sa.S[k]; } } return nullptr; }
/** Pendant le chargement : qui tient cette place, et ou en est sa machine. */
FString AMobaHUD::NomPlace(int32 i) const { if (G && G->Gens.IsValidIndex(i)) { return G->Gens[i].Nom.IsEmpty() ? FString(TEXT("Ordinateur")) : G->Gens[i].Nom; } return FString(); }
float AMobaHUD::ChargePlace(int32 i, float Defaut) const { const UMobaEnLigne* L = UMobaEnLigne::Get(this); if (!L || !L->EnPartie() || i == 0) { return Defaut; } for (int32 k = 0; k < L->Salon.S.Num(); ++k) { if (Moba::Place(k) == i) { const FMobaSalon::FSiege& X = L->Salon.S[k]; return X.Num >= 0 && X.bLa ? X.Charge / 100.f : Defaut; } } return Defaut; }

// ================================================================= Clics
bool AMobaHUD::ClicLigne(EAct Act, int32 Arg, bool bRight)
{
	UMobaEnLigne* L = UMobaEnLigne::Get(this); if (!L) { return false; } const FMobaSalon& Sa = L->Salon; const bool bHote = bLigne && L->Hote(); auto Regle = [&](int32 C, int32 T, int32 D, bool bH) { L->Regle(C, T, D, bH); Son(); };
	switch (Act)
	{
	case EAct::LigneSel:
	{
		TArray<FString> K; if (const TMap<FString, FMobaAffiche>* T = L->Trouves()) { T->GetKeys(K); } K.Sort(); if (!K.IsValidIndex(Arg)) { return true; } const double Now = FPlatformTime::Seconds(); const bool bDouble = Textes[6] == K[Arg] && Now - LigneClic < 0.4; Textes[6] = K[Arg]; LigneClic = Now; Son(); if (bDouble) { ClicLigne(EAct::LigneRejoint, 0, false); } return true;
	}
	case EAct::LigneRejoint: if (!Textes[6].TrimStartAndEnd().IsEmpty()) { L->Rejoint(Textes[6], Textes[7]); Champ = 0; Son(TEXT("S_Buff"), 0.4f); } return true;
	case EAct::LigneCarte: { const bool bMo = Carte_(Arg).Regle == EMobaRegle::Terres && (HoteCarte == Arg || Moba::GChoixMonde.Nom.IsEmpty()); HoteCarte = Arg; Son(); if (bMo) { RelisMondes(); Go(EMobaScreen::Mondes); } return true; }      // un monde a choisir
	case EAct::LigneHeberge: if (Carte_(HoteCarte).Regle == EMobaRegle::Terres && Moba::GChoixMonde.Nom.IsEmpty()) { RelisMondes(); Go(EMobaScreen::Mondes); Son(); return true; } { const int32 P = FCString::Atoi(*Textes[10]); L->Heberge(Textes[8].TrimStartAndEnd().IsEmpty() ? FString::Printf(TEXT("Partie de %s"), *FMobaProfil::Moi().Nom) : Textes[8], HoteCarte, Textes[9], P ? P : FMobaPrise::PortDefaut); Champ = 0; Son(TEXT("S_Buff"), 0.4f); return true; }
	case EAct::LigneAnnule: case EAct::GrQuitte: L->Quitte(); Son(); return true;
	case EAct::LigneSouci: L->Souci.Empty(); Son(); return true;
	case EAct::GrPlace: L->Place(Arg); Son(); return true;
	case EAct::GrChasse: L->Chasse(Arg); Son(); return true;
	case EAct::GrCarte: if (bHote) { const int32 N = Moba::Cartes().Num(); int32 C = (Sa.Carte + Arg + N) % N; if (Carte_(C).Regle == EMobaRegle::Terres) { C = (C + Arg + N) % N; } Regle(C, Carte_(C).Equipe, Sa.Difficulte, true); } return true;
	case EAct::GrDiff: if (bHote) { Regle(Sa.Carte, Sa.Taille, Arg, Sa.bHasard); } return true;
	case EAct::GrTaille: if (bHote) { Regle(Sa.Carte, Arg, Sa.Difficulte, Arg > 1); } return true;
	case EAct::GrHasard: if (bHote) { Regle(Sa.Carte, Sa.Taille, Sa.Difficulte, !Sa.bHasard); } return true;
	case EAct::GrLance: if (bHote) { L->Lance(); Son(TEXT("S_Buff"), 0.5f); } return true;
	case EAct::GrRemplace: L->Remplace(); Son(TEXT("S_Buff"), 0.5f); return true;
	case EAct::GrCopie: { const TArray<FString> A = UMobaEnLigne::MesAdresses(); if (A.IsValidIndex(Arg)) { FPlatformApplicationMisc::ClipboardCopy(*FString::Printf(TEXT("%s:%d"), *A[Arg], L->PortHote)); CopieT = 1.6f; Son(); } return true; }
	default: break;
	}
	if (!L->EnLigne()) { return false; }
	switch (Act)
	{
	case EAct::Nav: if (Arg == (int32)EMobaScreen::Mode || Arg == (int32)EMobaScreen::Salon || Arg == (int32)EMobaScreen::EnLigne) { Go(EMobaScreen::Groupe); Son(); return true; } return false;
	case EAct::Leave: if (!bAskLeave && G->Phase != EMobaPhase::Ended) { bAskLeave = true; Son(); } else { bAskLeave = false; OuvreReglages(false); L->Quitte(); } return true;
	case EAct::Replay: Son(); L->AuSalon(); return true;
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

// ================================================================= Chercher ou ouvrir une partie
void AMobaHUD::DrawEnLigne()
{
	UMobaEnLigne* L = UMobaEnLigne::Get(this); if (!L) { return; } L->Cherche(); const float CX = SW / 2, Y0 = SH / 2 - 420, HH = 830; if (Textes[10].IsEmpty() && Champ != 10) { Textes[10] = FString::FromInt(L->PortHote); }
	Cover(TEXT("T_UI_Accueil"), 1.06f, Drift * -16, FLinearColor(0.32f, 0.34f, 0.42f, 1)); Tex(TEXT("T_UI_Vignette"), 0, 0, SW, SH, FLinearColor(0, 0, 0, 0.8f)); Embers(12, Hex(0x7FD8E8));
	// Les parties ouvertes
	const float LX = CX - 772, LW = 940; Pane(LX, Y0, LW, HH, 0.95f, 1); Text(TEXT("Rejoindre une partie"), LX + 34, Y0 + 44, 31, GoldHi, 0, Deco, true); Rect(LX + 34, Y0 + 76, LW - 68, 1, Hex(0x6B5630, 0.7f));
	TArray<FString> K; const TMap<FString, FMobaAffiche>* T = L->Trouves(); if (T) { T->GetKeys(K); } K.Sort(); const float RY = Y0 + 92, RH = 74, Vue = 7.4f * RH; const float D0 = Defile(60, LX + 24, RY, LW - 48, Vue, K.Num() * RH, RH);
	for (int32 i = 0; i < K.Num(); ++i)
	{
		const FMobaAffiche& A0 = (*T)[K[i]]; const float Y = RY + i * RH - D0; Al = Estompe(Y, RH, RY, RY + Vue); if (Al <= 0.02f) { continue; } const FMobaCarte& C = Carte_(A0.Carte < MobaMods::Cartes0() ? A0.Carte : 0); const bool bAutre = A0.Carte >= MobaMods::Cartes0(), bS = Textes[6] == K[i], bO = Over(LX + 28, Y, LW - 70, RH - 8), bVieux = A0.Version != FMobaPrise::Version; const float E = Ease(Key(1900, i), bS ? 1 : (bO ? 0.5f : 0));
		Rect(LX + 28, Y, LW - 70, RH - 8, FMath::Lerp(Hex(0x0B131C, 0.75f), Hex(0x1A3540, 0.9f), E)); Rect(LX + 28, Y, 3, RH - 8, bS ? Teal : Hex(0x6B5630)); Tex(*C.Mini(), LX + 42, Y + 7, 52, 52, FLinearColor::White); Cadre(LX + 42, Y + 7, 52, 52, Hex(0x5A4A2A));
		Tient(A0.Nom, LX + 112, Y + 22, 400, 21, FMath::Lerp(Bone, GoldHi, E), 0, Deco); if (A0.bMotDePasse) { Glyph(TEXT("Cadenas"), LX + 124 + FMath::Min(400.f, Measure(A0.Nom, 21, Deco).X), Y + 21, 15, Mist); } Tient(bAutre ? FString(TEXT("Une carte de mod")) : FString::Printf(TEXT("%s  ·  %s"), C.Nom, C.Format), LX + 112, Y + 47, 430, 15, Mist);
		static const TCHAR* Ph[5] = { TEXT("Au salon"), TEXT("Choix des champions"), TEXT("Chargement"), TEXT("Partie en cours"), TEXT("Fin de partie") }; const bool bMo = !bAutre && C.Regle == EMobaRegle::Terres; Text(bVieux ? TEXT("Autre version du jeu") : (bMo ? TEXT("Monde ouvert") : Ph[FMath::Min<int32>(A0.Phase, 4)]), LX + 560, Y + (A0.Mods.IsEmpty() ? 33 : 22), 16, bVieux ? Hex(0xFF8A7A) : (A0.Phase == 0 || bMo ? Hex(0x7FD8E8) : Mist), 0, Body, true);
		if (!A0.Mods.IsEmpty()) { Tient(TEXT("Mods : ") + A0.Mods, LX + 560, Y + 47, 180, 14, Gold); }
		Text(FString::Printf(TEXT("%d / %d"), A0.Joueurs, A0.Places), LX + 780, Y + 33, 19, Ivory, 1, Bold, true); Text(FString::Printf(TEXT("%d ms"), FMath::RoundToInt(A0.Ping)), LX + LW - 58, Y + 33, 16, A0.Ping < 60 ? Hex(0x7BD88F) : (A0.Ping < 130 ? Gold : Hex(0xFF8A7A)), 2, Body, true); if (Al > 0.5f) { Click(LX + 28, Y, LW - 70, RH - 8, EAct::LigneSel, i); }
	}
	Al = 1; if (!K.Num()) { Text(TEXT("Aucune partie ouverte sur votre réseau"), LX + LW / 2, RY + 210, 22, Bone, 1, Deco, true); Text(TEXT("Entrez l’adresse que votre hôte vous a donnée, ou ouvrez votre partie."), LX + LW / 2, RY + 244, 16, Mist, 1, Body, true); }
	const float FY = Y0 + HH - 118; Rect(LX + 34, FY - 18, LW - 68, 1, Hex(0x6B5630, 0.7f)); Text(TEXT("Adresse"), LX + 34, FY + 8, 15, Mist, 0, Body, true); Zone(6, TEXT("192.168.1.20:7780"), LX + 34, FY + 24, 360, 46); Text(TEXT("Mot de passe"), LX + 414, FY + 8, 15, Mist, 0, Body, true); Zone(7, TEXT("Aucun"), LX + 414, FY + 24, 220, 46); Button(TEXT("Rejoindre"), LX + LW - 274, FY + 12, 246, 68, EAct::LigneRejoint, 0, true, !Textes[6].IsEmpty());
	// Ouvrir la sienne
	const float RX = LX + LW + 24, RW = 580; Pane(RX, Y0, RW, HH, 0.95f, 1); Text(TEXT("Ouvrir une partie"), RX + 34, Y0 + 44, 31, GoldHi, 0, Deco, true); Rect(RX + 34, Y0 + 76, RW - 68, 1, Hex(0x6B5630, 0.7f));
	const int32 Nc = Moba::Cartes().Num(); const float Dc = Defile(61, RX + 24, Y0 + 90, RW - 48, 392, Nc * 78, 78);
	for (int32 i = 0; i < Nc; ++i)
	{
		const FMobaCarte& C = Moba::Cartes()[i]; const float Y = Y0 + 94 + i * 78 - Dc; Al = Nc > 5 ? Estompe(Y, 70, Y0 + 90, Y0 + 482) : 1; if (Al <= 0.02f) { continue; } const bool bS = HoteCarte == i, bO = Over(RX + 28, Y, RW - 56, 70); const float E = Ease(Key(1920, i), bS ? 1 : (bO ? 0.5f : 0)); Rect(RX + 28, Y, RW - 56, 70, FMath::Lerp(Hex(0x0B131C, 0.75f), Hex(0x1A3540, 0.9f), E)); Cadre(RX + 28, Y, RW - 56, 70, bS ? Teal : FMath::Lerp(Hex(0x4A3E24), GoldHi, E), bS ? 2 : 1);
		Tex(*C.Mini(), RX + 38, Y + 8, 54, 54, FLinearColor::White); Tient(C.Nom, RX + 110, Y + 25, RW - 160, 21, FMath::Lerp(Bone, GoldHi, E), 0, Deco); Tient(C.Regle == EMobaRegle::Terres && !Moba::GChoixMonde.Nom.IsEmpty() ? FString::Printf(TEXT("Votre monde : %s"), *Moba::GChoixMonde.Nom) : FString(C.Format), RX + 110, Y + 50, RW - 160, 15, Mist); if (Al > 0.5f) { Click(RX + 28, Y, RW - 56, 70, EAct::LigneCarte, i); }
	}
	Al = 1;
	const float HY = Y0 + 504; Text(TEXT("Nom de la partie"), RX + 34, HY, 15, Mist, 0, Body, true); Zone(8, *FString::Printf(TEXT("Partie de %s"), *FMobaProfil::Moi().Nom), RX + 34, HY + 16, RW - 68, 46);
	Text(TEXT("Mot de passe"), RX + 34, HY + 88, 15, Mist, 0, Body, true); Zone(9, TEXT("Aucun"), RX + 34, HY + 104, 320, 46); Text(TEXT("Port"), RX + 374, HY + 88, 15, Mist, 0, Body, true); Zone(10, TEXT("7780"), RX + 374, HY + 104, RW - 408, 46);
	Wrap(TEXT("Par Internet, le port UDP doit être ouvert sur votre box."), RX + 34, HY + 164, RW - 68, 15, Mist, true, 0); Button(TEXT("Ouvrir la partie"), RX + 110, Y0 + HH - 106, RW - 220, 76, EAct::LigneHeberge, 0, true);
}

// ================================================================= Le salon
void AMobaHUD::DrawGroupe()
{
	UMobaEnLigne* L = UMobaEnLigne::Get(this); if (!L || !L->Relie()) { DrawEnLigne(); return; } const FMobaSalon& Sa = L->Salon; const FMobaCarte& C = Carte_(Sa.Carte); const bool bHote = L->Hote() && Sa.Etape == EMobaEtape::Salon, bIle = C.Total > 0; const float CX = SW / 2, Y0 = SH / 2 - 540 + 108, X = CX - 772, W = 1544; CopieT -= FMath::Min(0.1f, (float)FApp::GetDeltaTime());
	Cover(TEXT("T_UI_Accueil"), 1.06f, Drift * -16, FLinearColor(0.34f, 0.36f, 0.44f, 1)); Tex(TEXT("T_UI_Vignette"), 0, 0, SW, SH, FLinearColor(0, 0, 0, 0.78f)); Embers(12, Hex(0x7FD8E8));
	// La carte et ses reglages
	Pane(X, Y0, W, 142, 0.95f, 1); Tex(*C.Mini(), X + 16, Y0 + 14, 114, 114, FLinearColor::White); Cadre(X + 16, Y0 + 14, 114, 114, Hex(0x8A6F3C)); Tient(C.Nom, X + 156, Y0 + 50, 470, 36, GoldHi, 0, Deco); Text(Forme(C, Sa.Taille), X + 156, Y0 + 86, 18, Bone, 0, Body, true); Tient(Sa.Nom, X + 156, Y0 + 114, 470, 15, Mist, 0, Body);
	if (bHote) { RoundButton(TEXT("Chevron"), X + 660, Y0 + 48, 20, EAct::GrCarte, -1); RoundButton(TEXT("Chevron"), X + 710, Y0 + 48, 20, EAct::GrCarte, 1); Text(TEXT("Changer de carte"), X + 685, Y0 + 88, 14, Mist, 1, Body, true); }
	auto Choix = [&](const FString& N, float BX, float BY, float BW, bool bS, EAct Ac, int32 Ar) { const bool bO = bHote && Over(BX, BY, BW, 38); Rect(BX, BY, BW, 38, A(Encre, 0.92f)); if (bS) { Tex(TEXT("T_UI_FadeV"), BX, BY, BW, 38, A(Teal, 0.32f)); } Cadre(BX, BY, BW, 38, bS ? Teal : (bO ? GoldHi : Hex(0x5A4A2A)), bS ? 2 : 1); Tient(N, BX + BW / 2, BY + 19, BW - 14, 16, bS || bO ? GoldHi : (bHote ? Bone : Fog), 1, Bold); if (bHote) { Click(BX, BY, BW, 38, Ac, Ar); } };
	const float OX = X + W - 580; Text(C.Regle == EMobaRegle::Terres ? TEXT("Monstres") : TEXT("Ordinateur"), OX, Y0 + 26, 15, Mist, 0, Body, true); static const TCHAR* NivT[3] = { TEXT("Paisible"), TEXT("Normal"), TEXT("Rude") }; for (int32 i = 0; i < 3; ++i) { Choix(C.Regle == EMobaRegle::Terres ? NivT[i] : NivL[i], OX + i * 186, Y0 + 40, 176, Sa.Difficulte == i, EAct::GrDiff, i); }
	if (C.Regle == EMobaRegle::Melee && !C.bMod) { for (int32 i = 1; i <= 5; ++i) { Choix(FString::Printf(TEXT("%d c %d"), i, i), OX + (i - 1) * 72, Y0 + 90, 64, Sa.Taille == i, EAct::GrTaille, i); } Choix(Sa.bHasard ? TEXT("Tirés au sort") : TEXT("Au choix"), OX + 372, Y0 + 90, 176, Sa.bHasard, EAct::GrHasard, 0); }
	else if (C.Regle == EMobaRegle::Terres) { Text(TEXT("Chacun entre et sort quand il veut. Le monde garde tout."), OX, Y0 + 108, 16, Mist, 0, Body, true); }
	else { Text(bIle ? TEXT("Chacun pour soi. L’ordinateur tient les places libres.") : TEXT("L’ordinateur tient les places libres."), OX, Y0 + 108, 16, Mist, 0, Body, true); }
	// Les places
	const float PY = Y0 + 162, PH = 402;
	if (bIle)
	{
		Pane(X, PY, W, PH, 0.94f, 1); const int32 Co = 10; const float CW = (W - 40) / Co, CH = (PH - 24) / 5;
		for (int32 k = 0; k < Sa.S.Num(); ++k) { const FMobaSalon::FSiege& P = Sa.S[k]; const float BX = X + 20 + (k % Co) * CW, BY = PY + 12 + (k / Co) * CH; const bool bQ = P.Num >= 0, bMoi = k == Sa.MaPlace, bO = Over(BX, BY, CW - 8, CH - 8); Rect(BX, BY, CW - 8, CH - 8, bMoi ? Hex(0x1B6F86, 0.35f) : (bO && !bQ ? Hex(0xC8923C, 0.16f) : Hex(0x0B131C, 0.7f))); if (bMoi) { Rect(BX, BY, 2, CH - 8, Teal); } if (bQ) { RondIcone(P.Icone, BX + 30, BY + CH / 2 - 4, 20, FLinearColor::White); Tient(P.Nom, BX + 58, BY + CH / 2 - 5, CW - 74, 15, bMoi ? GoldHi : Ivory, 0, Bold); if (P.bHote) { Glyph(TEXT("Etoile"), BX + CW - 20, BY + 12, 12, Gold); } if (bHote && !bMoi && bO) { Signe(TEXT("Close"), BX + CW - 22, BY + CH - 22, 13, EAct::GrChasse, P.Num); } } else { Text(FString::FromInt(k + 1), BX + (CW - 8) / 2, BY + CH / 2 - 4, 17, bO ? GoldHi : Hex(0x3E4C58), 1, Bold, true); if (Sa.Etape == EMobaEtape::Salon) { Click(BX, BY, CW - 8, CH - 8, EAct::GrPlace, k); } } }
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
				RondIcone(P.Icone, BX + 51, CY, 21, P.bLa ? FLinearColor::White : FLinearColor(0.3f, 0.3f, 0.3f)); Tient(P.Nom, BX + 90, CY, 330, 21, bMoi ? GoldHi : Ivory, 0, Deco); if (P.bHote) { Glyph(TEXT("Etoile"), BX + 440, CY, 17, Gold); Text(TEXT("Hôte"), BX + 456, CY, 15, Gold, 0, Body, true); }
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
	else if (bHote) { Button(TEXT("Lancer la partie"), BC - 190, DY + 26, 380, 84, EAct::GrLance, 0, true); }
	else { Text(Sa.bAuto ? (Sa.Reste > 0 ? FString::Printf(TEXT("Départ dans %d"), FMath::CeilToInt(Sa.Reste)) : FString(TEXT("En attente d’autres joueurs"))) : FString(TEXT("L’hôte lancera la partie")), BC, DY + 72, 23, Bone, 1, Deco, true); }
	if (L->Heberge()) { const TArray<FString> Ad = UMobaEnLigne::MesAdresses(); Text(CopieT > 0 ? TEXT("Adresse copiée") : TEXT("Votre adresse, à donner à vos amis"), BC, DY + 134, 15, CopieT > 0 ? Teal : Mist, 1, Body, true); for (int32 i = 0; i < FMath::Min(2, Ad.Num()); ++i) { const FString N = FString::Printf(TEXT("%s:%d"), *Ad[i], L->PortHote); const float AY = DY + 160 + i * 28, AW = Measure(N, 20, Bold).X + 24; const bool bO = Over(BC - AW / 2, AY - 14, AW, 28); Text(N, BC, AY, 20, bO ? GoldHi : Ivory, 1, Bold, true); Click(BC - AW / 2, AY - 14, AW, 28, EAct::GrCopie, i); } }
	if (Sa.Debout.Num()) { FString N; for (const FMobaSalon::FSiege& P : Sa.Debout) { N += (N.IsEmpty() ? TEXT("") : TEXT(", ")) + P.Nom; } Tient(TEXT("En attente : ") + N, BC, DY + DH - 82, BW - 40, 15, Mist, 1, Body); } Simple(TEXT("Quitter le salon"), BC - 100, DY + DH - 58, 200, 42, EAct::GrQuitte);
}
/** L'adresse a donner a ses amis, pour qui heberge. Un clic la copie. */
void AMobaHUD::AdresseAmis(float X, float Y)
{
	UMobaEnLigne* L = UMobaEnLigne::Get(this); if (!L || !L->Heberge()) { return; } static TArray<FString> Ad; static double Vu = 0; const double Now = FPlatformTime::Seconds(); if (Now - Vu > 5) { Vu = Now; Ad = UMobaEnLigne::MesAdresses(); } CopieT -= FMath::Min(0.1f, (float)FApp::GetDeltaTime()); if (!Ad.Num()) { return; }
	const FString N = FString::Printf(TEXT("%s:%d"), *Ad[0], L->PortHote); const float W = Measure(N, 18, Bold).X; const TCHAR* T = CopieT > 0 ? TEXT("Adresse copiée") : TEXT("Pour vos amis"); const float W0 = Measure(T, 15, Body).X, X0 = X - (W + W0 + 14) / 2; const bool bO = Over(X0 - 8, Y - 16, W + W0 + 30, 32); Text(T, X0, Y, 15, CopieT > 0 ? Teal : Mist, 0, Body, true); Text(N, X0 + W0 + 14, Y, 18, bO ? GoldHi : Ivory, 0, Bold, true); Click(X0 - 8, Y - 16, W + W0 + 30, 32, EAct::GrCopie, 0);
}
/** Les dernieres phrases, la plus recente en bas. */
void AMobaHUD::DrawPhrases(float X, float Bas, float W, int32 Nb, float Duree)
{
	const UMobaEnLigne* L = UMobaEnLigne::Get(this); if (!L) { return; } const float Av = Al; int32 n = 0;
	for (int32 i = L->Phrases.Num() - 1; i >= 0 && n < Nb; --i, ++n)
	{
		const FMobaPhrase& P = L->Phrases[i]; if (P.Age > Duree) { break; } Al = Av * FMath::Clamp((Duree - P.Age) * 1.5f, 0.f, 1.f); const float Y = Bas - n * 25 - 8;
		if (P.bSysteme) { Tient(P.Texte, X, Y, W, 15.5f, Hex(0xA89C7C), 0, Body); continue; } const FString Q = (P.bEquipe && G && G->IsPlaying() ? TEXT("[Équipe] ") : TEXT("")) + P.Qui + TEXT(" :"); const float QW = Measure(Q, 16, Bold).X; Text(Q, X, Y, 16, P.bEquipe ? Hex(0x7FD8E8) : Gold, 0, Bold, true); Tient(P.Texte, X + QW + 8, Y, W - QW - 8, 16, Ivory, 0, Body);
	}
	Al = Av;
}
/** En partie : les phrases passent a gauche, au-dessus de la barre ; Entree pour ecrire. */
void AMobaHUD::DrawChatPartie()
{
	const UMobaEnLigne* L = UMobaEnLigne::Get(this); if (!L || !L->EnPartie()) { return; } const bool bE = Champ == 12; const float X = 26, Bas = SH - 250, W = 520; if (bE) { Rect(X - 10, Bas - 8 * 25 - 12, W + 20, 8 * 25 + 18, FLinearColor(0.002f, 0.004f, 0.007f, 0.62f)); Zone(12, TEXT(""), X - 10, Bas + 10, W + 20, 36); Text(TEXT("/tous pour parler à tout le monde"), X - 6, Bas + 60, 13, Mist, 0, Body, true); } DrawPhrases(X, Bas, W, bE ? 8 : 6, bE ? 1e9f : 9.f);
}
/** Ouverture d'un serveur, liaison, ou raison d'une coupure. */
void AMobaHUD::DrawAttente()
{
	UMobaEnLigne* L = UMobaEnLigne::Get(this); if (!L) { return; } const int32 At = L->Attente(); if (!At && L->Souci.IsEmpty()) { Eases.Remove(Key(1930)); return; } const float E = Ease(Key(1930), 1, 9), CX = SW / 2, CY = SH / 2, T = GetWorld()->GetRealTimeSeconds(); Al = E;
	Rect(0, 0, SW, SH, FLinearColor(0, 0.002f, 0.004f, 0.74f)); Click(0, 0, SW, SH, EAct::Block); const float W = 640, HH = 270; Frame(CX - W / 2, CY - HH / 2, W, HH);
	if (At) { Text(At == 1 ? TEXT("Ouverture de la partie") : (At == 3 ? TEXT("Mods du serveur") : TEXT("Connexion au serveur")), CX, CY - 72, 30, GoldHi, 1, Deco, true); Text(At == 1 ? FString(TEXT("Votre machine prépare le serveur, quelques secondes suffisent")) : (At == 3 ? (L->ModsNom().IsEmpty() ? FString(TEXT("Mise en place")) : FString::Printf(TEXT("%s arrive  ·  %d %%"), *L->ModsNom(), FMath::FloorToInt(L->ModsPart() * 100))) : L->Ou), CX, CY - 32, 16, Mist, 1, Body, true); Rect(CX - 200, CY + 4, 400, 3, Hex(0x1A2530)); const float P = FMath::Frac(T * 0.6f); if (At == 3) { Rect(CX - 200, CY + 4, 400 * L->ModsPart(), 3, Teal); } else { Rect(CX - 200 + 300 * P, CY + 4, 100, 3, Teal); } Simple(TEXT("Annuler"), CX - 90, CY + 54, 180, 46, EAct::LigneAnnule); }
	else { Text(TEXT("Partie en ligne"), CX, CY - 76, 28, GoldHi, 1, Deco, true); Wrap(L->Souci, CX - W / 2 + 50, CY - 38, W - 100, 19, Bone, true, 1); Simple(TEXT("Fermer"), CX - 90, CY + 54, 180, 46, EAct::LigneSouci, 0, true); }
	Al = 1;
}
