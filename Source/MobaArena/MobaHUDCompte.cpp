// Le compte a l'ecran : la porte d'entree (se connecter, creer un compte, code de secours), sortir, changer de mot de passe, et les nouvelles qui passent.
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
#include "HAL/PlatformApplicationMisc.h"
#include "Kismet/KismetSystemLibrary.h"

using namespace MobaUI;

namespace
{
	double Ici() { return FPlatformTime::Seconds(); }
	/** Les champs de chaque page de la porte, dans l'ordre. Avec un compte Epicube, l'identifiant est l'adresse e-mail, et un mot de passe oublie se change par e-mail. */
	const TArray<int32>& Champs(int32 Ong) { static const TArray<int32> L[4] = { { 15, 17 }, { 15, 16, 17, 18 }, { 15, 19, 17, 18 }, { 15 } }; const UMobaCentral* C = UMobaCentral::Moi(); return L[Ong == 2 && C && C->bEpicube ? 3 : FMath::Clamp(Ong, 0, 2)]; }
}

UMobaCentral* AMobaHUD::Co() const { return UMobaCentral::Moi(); }
/** Les gestes portent un petit nombre : le numero d'un compte est range ici, le temps d'une image. */
int32 AMobaHUD::Cible(int64 Id) { return Cibles.AddUnique(Id); }

// ================================================================= La porte
/** Vrai tant que personne n'est entre : elle tient tout l'ecran. */
bool AMobaHUD::DrawPorte()
{
	UMobaCentral* C = Co(); if (!C) { return false; } const bool bCode = !C->CodeSecours.IsEmpty();
	if (C->Dedans() && !bCode) { if (bPorte) { bPorte = false; Champ = 0; Fade = 0.6f; for (int32 i = 15; i <= 19; ++i) { Textes[i].Empty(); } } return false; }
	const float T = GetWorld()->GetRealTimeSeconds(), B = FMath::Sin(T * 0.35f); bSortie = bCompteOuvert = false; Reserve = 0; Echelle(1);
	Rect(0, 0, SW, SH, FLinearColor::Black); Cover(TEXT("T_UI_Accueil"), 1.05f + 0.006f * B, Drift * -22, FLinearColor::White); Cover(TEXT("T_UI_Equipe"), 1.05f + 0.004f * FMath::Sin(T * 0.5f + 1), Drift * -48 + FVector2D(0, 6 + 3 * B), FLinearColor::White);
	Tex(TEXT("T_UI_FadeH"), 0, 0, SW * 0.62f, SH, A(Encre, 0.96f)); Tex(TEXT("T_UI_Vignette"), 0, 0, SW, SH, FLinearColor(0, 0, 0, 0.7f)); Embers(20, Hex(0xFFA040), 0.35f, 1);
	const float PW = 620, PH = 980, X = 84, Y = SH / 2 - PH / 2, IX = X + 86, IW = PW - 172, CX = X + PW / 2; Tex(TEXT("T_UI_CPorte"), X, Y, PW, PH, FLinearColor::White); { const float W = 400, LH = W * 740 / 2200; Tex(TEXT("T_UI_Logo"), CX - W / 2, Y + 124, W, LH, FLinearColor::White); }
	Signe(TEXT("Close"), SW - 40, 42, 22, EAct::Quit, 0); Signe(TEXT("Rouage"), SW - 92, 42, 27, EAct::Settings, 0);

	if (bCode)
	{
		float Q = Y + 316; Text(TEXT("Votre code de secours"), CX, Q, 31, GoldHi, 1, Deco, true); Divider(CX, Q + 34, 300); Q = Wrap(TEXT("Il est montré une seule fois. Notez-le : c’est lui qui rouvre votre compte si vous oubliez votre mot de passe."), IX, Q + 56, IW, 18, Bone, true, 1) + 26;
		Rect(IX, Q, IW, 84, FLinearColor(0.0014f, 0.0024f, 0.0045f, 0.96f)); Cadre(IX, Q, IW, 84, Hex(0x8A6F3C)); Tient(MobaLangue::Nom(C->CodeSecours), CX, Q + 42, IW - 30, 30, Ivory, 1, Bold); Q += 108; const bool bC = Ici() - CopieC < 2.5;
		Simple(bC ? TEXT("Code copié") : TEXT("Copier le code"), CX - 130, Q, 260, 48, EAct::PoCopie); Button(TEXT("C’est noté"), CX - 170, Q + 84, 340, 78, EAct::PoVu, 0, true); bPorte = true; return true;
	}
	const bool bAtt = C->Etat == EMobaCompte::Attente, bHors = C->Etat == EMobaCompte::Hors;
	auto Barre1 = [&](float CY) { const float P = FMath::Frac(T * 0.55f); Rect(CX - 130, CY, 260, 3, Hex(0x1A2530)); Rect(CX - 130 + 190 * P, CY, 70, 3, Teal); };
	// Un compte deja ouvert sur cette machine : on entre sans rien demander
	if (!bPorte && (C->AUnJeton() || C->ParHub()) && C->Souci.IsEmpty()) { Text(C->Manques() > 3 ? TEXT("Le service ne répond pas encore") : TEXT("Connexion"), CX, Y + 470, 26, GoldHi, 1, Deco, true); Barre1(Y + 512); return true; }
	if (!bPorte) { bPorte = true; Textes[15] = C->Dernier; OngPorte = C->Dernier.IsEmpty() ? 1 : 0; Champ = C->Dernier.IsEmpty() ? 15 : 17; }
	const bool bEp = C->bEpicube, bMail = bEp && OngPorte == 2; if (!C->Info.IsEmpty() && OngPorte) { OngPorte = 0; for (int32 i = 16; i <= 19; ++i) { Textes[i].Empty(); } }      // la suite est dans l'e-mail recu

	const TCHAR* On[2] = { TEXT("Se connecter"), TEXT("Créer un compte") }; float Q = Y + 312;
	if (OngPorte < 2) { for (int32 i = 0; i < 2; ++i) { const float W = IW / 2, TX = IX + i * W; const bool bS = OngPorte == i; const float E = Ease(Key(2100, i), bS ? 1 : (Over(TX, Q - 24, W, 48) ? 0.6f : 0)); Tient(On[i], TX + W / 2, Q, W - 16, 23, FMath::Lerp(Mist, GoldHi, E), 1, Deco); Rect(TX, Q + 26, W, 1, Hex(0x6B5630, 0.7f)); if (bS) { Rect(TX + 10, Q + 25, W - 20, 2, GoldHi); Tex(TEXT("T_UI_Glow"), TX - 10, Q + 10, W + 20, 32, A(Gold, 0.35f)); } Click(TX, Q - 24, W, 48, EAct::PoOnglet, i); } }
	else { Text(TEXT("Retrouver mon compte"), CX, Q, 25, GoldHi, 1, Deco, true); Divider(CX, Q + 28, 300); }
	Q += 56;
	auto Zo = [&](int32 Id, const TCHAR* N, const TCHAR* Vide) { Text(N, IX, Q, 15, Champ == Id ? GoldHi : Mist, 0, Body, true); Zone(Id, Vide, IX, Q + 13, IW, 44); Q += 77; };
	Zo(15, !bEp ? TEXT("Identifiant") : (OngPorte == 0 ? TEXT("Pseudo ou e-mail") : TEXT("Adresse e-mail")), OngPorte == 1 ? TEXT("Pour vous connecter ; personne d’autre ne le voit") : TEXT(""));
	if (OngPorte == 1) { Zo(16, TEXT("Pseudo"), TEXT("Le nom que verront les autres joueurs")); } if (OngPorte == 2 && !bMail) { Zo(19, TEXT("Code de secours"), TEXT("")); }
	if (!bMail) { Zo(17, OngPorte == 2 ? TEXT("Nouveau mot de passe") : TEXT("Mot de passe"), OngPorte == 0 ? TEXT("") : TEXT("8 caractères au moins")); if (OngPorte > 0) { Zo(18, TEXT("Encore une fois"), TEXT("")); } }
	if (!bMail) { const float CY = Q + 4; const bool bO = Over(IX, CY - 16, 260, 32); Coche(C->bGarde, IX, CY, 19, bO); Text(TEXT("Rester connecté"), IX + 30, CY, 16, bO ? Ivory : Bone, 0, Body, true); Click(IX, CY - 16, 260, 32, EAct::PoGarde); }
	if (OngPorte == 0) { const FString M = TEXT("Mot de passe oublié"); const float W = Measure(M, 15, Body).X; const bool bO = Over(IX + IW - W - 6, Q - 12, W + 12, 32); Text(M, IX + IW, Q + 4, 15, bO ? GoldHi : Mist, 2, Body, true); Click(IX + IW - W - 6, Q - 12, W + 12, 32, EAct::PoOnglet, 2); }
	if (OngPorte == 2) { const FString M = TEXT("Revenir"); const float W = Measure(M, 15, Body).X; const bool bO = Over(IX + IW - W - 6, Q - 12, W + 12, 32); Text(M, IX + IW, Q + 4, 15, bO ? GoldHi : Mist, 2, Body, true); Click(IX + IW - W - 6, Q - 12, W + 12, 32, EAct::PoOnglet, 0); }
	Q += 34; bool bPlein = true; for (int32 k : Champs(OngPorte)) { bPlein &= !Textes[k].TrimStartAndEnd().IsEmpty(); }
	Button(OngPorte == 0 ? TEXT("Entrer") : (OngPorte == 1 ? TEXT("Créer mon compte") : bMail ? TEXT("Envoyer l’e-mail") : TEXT("Changer le mot de passe")), CX - 180, Q, 360, 74, EAct::PoValide, 0, true, bPlein && C->Etat == EMobaCompte::Porte); Q += 84;
	if (bAtt) { Barre1(Q + 10); }
	else if (!C->Souci.IsEmpty()) { Wrap(C->Souci, IX, Q, IW, 16.5f, Hex(0xFF9A86), true, 1); }
	else if (!C->Info.IsEmpty()) { Wrap(C->Info, IX, Q, IW, 16.5f, GoldHi, true, 1); }
	else if (bHors) { Text(C->Manques() > 3 ? TEXT("Le service ne répond pas encore") : TEXT("Connexion au service"), CX, Q + 6, 15.5f, Mist, 1, Body, true); Barre1(Q + 26); }
	return true;
}
void AMobaHUD::EntrePorte()
{
	UMobaCentral* C = Co(); if (!C || C->Etat != EMobaCompte::Porte) { return; } const FString Id = Textes[15].TrimStartAndEnd(), Mdp = Textes[17];
	for (int32 k : Champs(OngPorte)) { if (Textes[k].TrimStartAndEnd().IsEmpty()) { Champ = k; return; } }
	if (OngPorte > 0 && Mdp != Textes[18]) { C->Souci = TEXT("Les deux mots de passe ne sont pas les mêmes"); Textes[18].Empty(); Champ = 18; return; }
	Champ = 0; Son(TEXT("S_Buff"), 0.4f); if (OngPorte == 0) { C->Connecte(Id, Mdp); Textes[17].Empty(); } else if (OngPorte == 1) { C->Inscrit(Id, Textes[16], Mdp); } else { C->Secours(Id, Textes[19], Mdp); }
}
/** Tabulation : le champ d'apres sur la meme page ; 0 s'il n'y en a pas. */
int32 AMobaHUD::ChampSuivant(int32 Id, int32 Sens) const
{
	auto Dans = [&](const TArray<int32>& L) { const int32 i = L.Find(Id); return i < 0 ? 0 : L[(i + Sens + L.Num()) % L.Num()]; }; if (bPorte && Id >= 15 && Id <= 19) { return Dans(Champs(OngPorte)); } if (bCompteOuvert && Id >= 28 && Id <= 30) { return Dans({ 28, 29, 30 }); } return 0;
}

// ================================================================= Sortir, et le compte
void AMobaHUD::DrawSortie()
{
	const float E = Ease(Key(2110), 1, 12), W = 560, H = 236, X = SW / 2 - W / 2, Y = SH / 2 - H / 2; Al = E; Rect(0, 0, SW, SH, FLinearColor(0, 0.001f, 0.003f, 0.74f)); Click(0, 0, SW, SH, EAct::SoFerme); Frame(X, Y, W, H); Click(X, Y, W, H, EAct::Block);
	Text(TEXT("Quitter Moba Arena"), SW / 2, Y + 54, 29, GoldHi, 1, Deco, true); Button(TEXT("Quitter le jeu"), X + 40, Y + 92, 230, 66, EAct::Sortir, 0, true); Button(TEXT("Se déconnecter"), X + 290, Y + 92, 230, 66, EAct::Sortir, 1); Simple(TEXT("Annuler"), SW / 2 - 80, Y + 176, 160, 40, EAct::SoFerme); Al = 1;
}
void AMobaHUD::DrawCompte()
{
	UMobaCentral* C = Co(); if (!C) { return; } const bool bEp = C->bEpicube; const float E = Ease(Key(2111), 1, 12), W = 640, H = 640, X = SW / 2 - W / 2, Y = SH / 2 - H / 2, IX = X + 50, IW = W - 100; Al = E; Rect(0, 0, SW, SH, FLinearColor(0, 0.001f, 0.003f, 0.74f)); Click(0, 0, SW, SH, EAct::SoFerme); Frame(X, Y, W, H); Click(X, Y, W, H, EAct::Block);
	Text(TEXT("Mon compte"), IX, Y + 50, 30, GoldHi, 0, Deco, true); Text(MobaLangue::Nom(bEp ? C->Pseudo : C->Dernier), X + W - 50, Y + 52, 17, Mist, 2, Body, true); Signe(TEXT("Close"), X + W - 24, Y + 24, 16, EAct::SoFerme, 0); Rect(IX, Y + 80, IW, 1, Hex(0x6B5630, 0.7f));
	float Q = Y + 110; auto Zo = [&](int32 Id, const TCHAR* N) { Text(N, IX, Q, 15, Champ == Id ? GoldHi : Mist, 0, Body, true); Zone(Id, TEXT(""), IX, Q + 13, IW, 42); Q += 74; }; Zo(28, TEXT("Mot de passe actuel")); Zo(29, TEXT("Nouveau mot de passe")); Zo(30, TEXT("Encore une fois"));
	Button(TEXT("Changer le mot de passe"), SW / 2 - 170, Q - 2, 340, 60, EAct::CoMdp, 0, true, !Textes[28].IsEmpty() && !Textes[29].IsEmpty() && !Textes[30].IsEmpty()); Q += 84; Rect(IX, Q, IW, 1, Hex(0x6B5630, 0.7f)); Q += 28;
	Text(bEp ? TEXT("Effacer mes amis et ma progression") : TEXT("Effacer mon compte, mes amis et ma progression"), IX, Q, 16, Bone, 0, Body, true); Zone(32, TEXT("Mot de passe"), IX, Q + 18, 300, 42); Simple(bSupprSur ? TEXT("Effacer pour toujours ?") : (bEp ? TEXT("Tout effacer") : TEXT("Effacer le compte")), IX + 316, Q + 18, IW - 316, 42, EAct::CoSuppr, 0, bSupprSur, !Textes[32].IsEmpty());
	Text(CompteDit, SW / 2, Y + H - 34, 16, bCompteBon ? Hex(0x7BD88F) : Hex(0xFF9A86), 1, Body, true); Al = 1;
}

// ================================================================= Les nouvelles qui passent
void AMobaHUD::DrawAvis()
{
	UMobaCentral* C = Co(); if (!C || !C->Dedans() || !C->Avis.Num()) { return; } const double Now = Ici(); const bool bMenu = G->Phase == EMobaPhase::Select && !G->Loading();
	if (!bMenu)      // en partie : une ligne discrete au-dessus de la barre, comme les phrases des joueurs
	{
		if (!G->IsPlaying()) { return; } float Q = FMath::Min(SH - 250.f, PileG - 22.f) - (UMobaEnLigne::Get(this) && UMobaEnLigne::Get(this)->EnPartie() ? 168 : 0);
		for (int32 i = C->Avis.Num() - 1; i >= 0; --i) { const UMobaCentral::FAvis& V = C->Avis[i]; if (V.Genre < 2) { continue; } Al = FMath::Clamp((float)(8 - (Now - V.Quand)) * 1.5f, 0.f, 1.f); Tient(V.T, 26, Q, 520, 16, V.Genre == 2 ? Hex(0xC9A8F0) : (V.Genre == 3 ? GoldHi : Hex(0xFFB48A)), 0, Body); Q -= 25; } Al = 1; return;
	}
	const bool bPleine = Screen == EMobaScreen::Choix || Screen == EMobaScreen::Final; const float W = 380, X = bPleine ? SW / 2 - W / 2 : SW - LargeurSocial - W - 18; float Q = bPleine ? 236 : SH - 22 - (bFils ? HautFils + 14 : 0);
	static const TCHAR* Gl[5] = { TEXT("Etoile"), TEXT("Profil"), TEXT("Bulle"), TEXT("EDuo"), TEXT("Cadenas") }; static const uint32 Te[5] = { 0xD9AC5E, 0x7BD88F, 0x7FD8E8, 0xFFE3A6, 0xFF8A7A };
	for (int32 i = C->Avis.Num() - 1; i >= 0; --i)
	{
		const UMobaCentral::FAvis& V = C->Avis[i]; if (V.Genre == 3 && C->Invitations.ContainsByPredicate([&](const FMobaInvitation& I) { return I.De.Id == V.Qui; }) && !bPleine) { continue; }      // l'invitation est deja en haut de la liste
		const float A0 = (float)(Now - V.Quand), HT = Wrap(V.T, 0, 0, W - 78, 16.5f, Ivory, false), H = FMath::Max(58.f, HT + 26), Et = FMath::Clamp(A0 * 6, 0.f, 1.f), Dx = 40 * (1 - Et); const int32 g = FMath::Clamp(V.Genre, 0, 4); if (!bPleine) { Q -= H; } Al = Et * FMath::Clamp((9 - A0) * 2, 0.f, 1.f);
		const bool bO = Over(X, Q, W, H); Pane(X + Dx, Q, W, H, 0.98f, 1); Rect(X + Dx + 2, Q + 3, 3, H - 6, Hex(Te[g])); Tex(TEXT("T_UI_FadeS"), X + Dx + 5, Q + 3, W * 0.5f, H - 6, Hex(Te[g], bO ? 0.16f : 0.09f)); Glyph(Gl[g], X + Dx + 34, Q + H / 2, 22, Hex(Te[g])); Wrap(V.T, X + Dx + 62, Q + (H - HT) / 2, W - 78, 16.5f, Ivory); Click(X, Q, W, H, EAct::AvisVa, i); Q += bPleine ? H + 10 : -10;
	}
	Al = 1;
}

// ================================================================= Gestes
bool AMobaHUD::ClicCompte(EAct Act, int32 Arg)
{
	UMobaCentral* C = Co(); if (!C) { return false; }
	switch (Act)
	{
	case EAct::PoOnglet: OngPorte = Arg; C->Souci.Empty(); C->Info.Empty(); Textes[17].Empty(); Textes[18].Empty(); Champ = Textes[15].IsEmpty() || Champs(Arg).Num() < 2 ? 15 : Champs(Arg)[1]; Son(); return true;
	case EAct::PoValide: EntrePorte(); return true;
	case EAct::PoGarde: C->bGarde = !C->bGarde; Son(); return true;
	case EAct::PoCopie: FPlatformApplicationMisc::ClipboardCopy(*C->CodeSecours); CopieC = Ici(); Son(); return true;
	case EAct::PoVu: C->CodeSecours.Empty(); Son(TEXT("S_Buff"), 0.4f); return true;
	case EAct::Quit: if (!C->Dedans()) { return false; } bSortie = true; Eases.Remove(Key(2110)); Son(); return true;
	case EAct::Sortir: bSortie = false; Son(); if (Arg == 1) { C->Deconnecte(); Go(EMobaScreen::Accueil); } else { UKismetSystemLibrary::QuitGame(this, PC, EQuitPreference::Quit, false); } return true;
	case EAct::CoOuvre: bCompteOuvert = true; bSupprSur = false; CompteDit.Empty(); Eases.Remove(Key(2111)); for (int32 i : { 28, 29, 30, 32 }) { Textes[i].Empty(); } Champ = 28; Son(); return true;
	case EAct::CoMdp:
	{
		bCompteBon = false; if (Textes[29] != Textes[30]) { CompteDit = TEXT("Les deux mots de passe ne sont pas les mêmes"); return true; } CompteDit.Empty(); const TWeakObjectPtr<AMobaHUD> H(this);
		C->Dit(FMobaEnvoi(TEXT("change_mdp")).S(TEXT("mdp"), Textes[28]).S(TEXT("neuf"), Textes[29]), [H](const FMobaJ&, const FString& Non) { if (AMobaHUD* X = H.Get()) { X->bCompteBon = Non.IsEmpty(); X->CompteDit = Non.IsEmpty() ? FString(TEXT("Votre mot de passe est changé")) : Non; if (Non.IsEmpty()) { for (int32 i : { 28, 29, 30 }) { X->Textes[i].Empty(); } } } }); Champ = 0; Son(); return true;
	}
	case EAct::CoSuppr:
	{
		if (Textes[32].IsEmpty()) { return true; } if (!bSupprSur) { bSupprSur = true; Son(); return true; } bSupprSur = bCompteBon = false; const TWeakObjectPtr<AMobaHUD> H(this); const TWeakObjectPtr<UMobaCentral> Ce(C);
		C->Dit(FMobaEnvoi(TEXT("supprime_compte")).S(TEXT("mdp"), Textes[32]), [H, Ce](const FMobaJ&, const FString& Non) { if (Non.IsEmpty()) { if (UMobaCentral* Y = Ce.Get()) { Y->Dernier.Empty(); Y->Deconnecte(); } } else if (AMobaHUD* X = H.Get()) { X->CompteDit = Non; } }); Champ = 0; Son(); return true;
	}
	case EAct::AvisVa:
	{
		if (!C->Avis.IsValidIndex(Arg)) { return true; } const UMobaCentral::FAvis V = C->Avis[Arg]; C->Avis.RemoveAt(Arg); if (V.Genre == 2 && V.Qui) { OuvreFil(V.Qui); } Son(); return true;
	}
	default: return false;
	}
}
