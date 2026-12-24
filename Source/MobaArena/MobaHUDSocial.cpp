// Le bandeau des amis, a droite de toutes les pages : liste par dossiers, demandes, invitations, messages.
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
	int64 Heure() { return FDateTime::UtcNow().ToUnixTimestamp(); }
	const TCHAR* General = TEXT("Général"); const TCHAR* Dem = TEXT("\x01""demandes");
	FString Depuis(int64 De) { const int32 M = (int32)FMath::Max<int64>(0, (Heure() - De) / 60); return M < 60 ? FString::Printf(TEXT("%d min"), M) : FString::Printf(TEXT("%d h %02d"), M / 60, M % 60); }
	FString LaCarte(const FString& File)
	{
		FString N = File; N.RemoveFromStart(TEXT("carte:")); if (const UMobaCentral* C = UMobaCentral::Moi()) { if (const FMobaFile* F = C->File(File)) { N = F->Carte; } } const int32 K = Moba::CarteDeNom(N); return K >= 0 ? MobaLangue::Tr(Moba::Cartes()[K].Nom) : FString();
	}
	/** Ce que fait cette personne, en une ligne. */
	FString Fait(const FMobaAmi& A)
	{
		const FString Ca = LaCarte(A.File), S = Ca.IsEmpty() ? FString() : TEXT("  ·  ") + Ca;
		if (A.Hors()) { return MobaLangue::Tr(TEXT("Hors ligne")); } if (A.Etat == TEXT("absent")) { return MobaLangue::Tr(TEXT("Absent")); } if (A.Etat == TEXT("salon")) { return MobaLangue::Tr(TEXT("Au salon")) + S; } if (A.Etat == TEXT("file")) { return MobaLangue::Tr(TEXT("Cherche une partie")) + S; } if (A.Etat == TEXT("choix")) { return MobaLangue::Tr(TEXT("Choisit son champion")) + S; }
		if (A.Etat == TEXT("partie")) { return MobaLangue::Tr(TEXT("En partie")) + S + (A.Depuis > 0 ? TEXT("  ·  ") + Depuis(A.Depuis) : FString()); } return A.Statut.IsEmpty() ? MobaLangue::Tr(TEXT("En ligne")) : A.Statut;
	}
	FLinearColor Lueur(const FMobaAmi& A) { return A.Hors() ? Hex(0x59636E) : (A.Etat == TEXT("absent") ? Hex(0xE0705E) : (A.Etat == TEXT("ligne") ? Hex(0x4FD07A) : Hex(0x5FB8E8))); }
	int32 Ordre(const FMobaAmi& A) { return A.Hors() ? 2 : (A.Etat == TEXT("absent") ? 1 : 0); }
	FString QuandDit(int64 Q) { const FTimespan D = FDateTime::Now() - FDateTime::UtcNow(); const FDateTime T = FDateTime::FromUnixTimestamp(Q) + D, N = FDateTime::Now(); return T.GetDate() == N.GetDate() ? FString::Printf(TEXT("%02d:%02d"), T.GetHour(), T.GetMinute()) : FString::Printf(TEXT("%02d/%02d %02d:%02d"), T.GetDay(), T.GetMonth(), T.GetHour(), T.GetMinute()); }
}
TSet<FString> AMobaHUD::Plies;

/** Petit point de couleur au coin d'une icone. */
void AMobaHUD::Pastille(float X, float Y, float R, const FLinearColor& C) { Tex(TEXT("T_UI_Disc"), X - R - 2, Y - R - 2, 2 * R + 4, 2 * R + 4, Encre); Tex(TEXT("T_UI_Disc"), X - R, Y - R, 2 * R, 2 * R, C); }

// ================================================================= Le bandeau
void AMobaHUD::DrawSocial()
{
	UMobaCentral* C = Co(); if (!C) { return; } const float W = LargeurSocial, X = SW - W, Y = 87, H = SH - Y; SurvolAmi = 0;
	Tex(TEXT("T_UI_FadeH"), X - 40, Y, 40, H, FLinearColor(0, 0, 0, 0.5f), 1, 0, 0, 1); Rect(X, Y, W, H, Hex(0x070C14, 0.985f)); Tex(TEXT("T_UI_FadeV"), X, Y, W, 160, Hex(0x14303C, 0.45f), 0, 1, 1, 0); Rect(X, Y, 1, H, Hex(0x8A6F3C, 0.65f)); Click(X, Y, W, H, EAct::Block);
	Spaced(TEXT("Amis"), X + 20, Y + 30, 21, GoldHi, 0, 0.08f, Deco);
	{ static const TCHAR* G3[3] = { TEXT("AmiPlus"), TEXT("Dossier"), TEXT("Loupe") }; static const TCHAR* N3[3] = { TEXT("Ajouter un ami"), TEXT("Nouveau dossier"), TEXT("Chercher") }; for (int32 i = 0; i < 3; ++i) { const float CX = SW - 98 + i * 38; if (Signe(G3[i], CX, Y + 30, i == 0 ? 23 : 20, EAct::SoOutil, i + 1, SoOutil == i + 1)) { Text(N3[i], CX + 12, Y + 58, 13, GoldHi, 2, Body, true); } } }
	float Q = Y + 58; Rect(X + 14, Q, W - 28, 1, Hex(0x6B5630, 0.55f)); Q += 8;
	if (!C->EnLien()) { const float P = 0.5f + 0.5f * FMath::Sin(GetWorld()->GetRealTimeSeconds() * 4); Rect(X + 1, Q - 7, W - 1, 34, Hex(0x5A3A12, 0.5f)); Text(TEXT("Reconnexion au service"), X + W / 2, Q + 10, 15, A(Hex(0xFFC98A), 0.65f + 0.35f * P), 1, Body, true); Q += 36; }
	if (SoOutil == 1) { Zone(20, TEXT("Pseudo du joueur"), X + 14, Q, W - 74, 38); const bool bT = !Textes[20].TrimStartAndEnd().IsEmpty(); if (Signe(TEXT("Coche"), SW - 34, Q + 19, 20, EAct::SoAjoute, 0, bT)) {} Q += 48; }
	else if (SoOutil == 2) { Zone(23, DossierEd.IsEmpty() ? TEXT("Nom du dossier") : *DossierEd, X + 14, Q, W - 74, 38); Signe(TEXT("Coche"), SW - 34, Q + 19, 20, EAct::SoDossierOk, 0, !Textes[23].TrimStartAndEnd().IsEmpty()); Q += 48; }
	else if (SoOutil == 3) { Zone(22, TEXT("Chercher un ami"), X + 14, Q, W - 28, 38); Q += 48; }

	// Les lignes, d'abord comptees puis dessinees
	struct FLigne { uint8 T; int64 Id; float H; FString N; int32 A, B; }; TArray<FLigne> L; const FString Mot = SoOutil == 3 ? Nu(Textes[22].TrimStartAndEnd()) : FString();
	for (const FMobaInvitation& V : C->Invitations) { L.Add({ 0, V.Cle(), 84, FString(), 0, 0 }); }
	if (Mot.IsEmpty() && C->Demandes.Num() + C->Envoyees.Num() > 0)
	{
		L.Add({ 1, 0, 34, Dem, C->Demandes.Num(), 0 }); if (!Plies.Contains(Dem)) { for (const FMobaPersonne& P : C->Demandes) { L.Add({ 2, P.Id, 48, P.Pseudo, P.Icone, P.Niveau }); } for (const FMobaPersonne& P : C->Envoyees) { L.Add({ 3, P.Id, 44, P.Pseudo, P.Icone, 0 }); } }
	}
	TArray<FString> Ds = C->Dossiers; Ds.Add(FString());
	for (const FString& D : Ds)
	{
		TArray<const FMobaAmi*> A1; int32 La = 0; for (const FMobaAmi& A2 : C->Amis) { const bool bI = D.IsEmpty() ? A2.Dossier.IsEmpty() || !C->Dossiers.Contains(A2.Dossier) : A2.Dossier == D; if (bI && (Mot.IsEmpty() || Nu(A2.Pseudo).Contains(Mot) || Nu(A2.Note).Contains(Mot))) { A1.Add(&A2); La += A2.Hors() ? 0 : 1; } } if (!Mot.IsEmpty() && !A1.Num()) { continue; }
		A1.Sort([](const FMobaAmi& P, const FMobaAmi& R) { const int32 a = Ordre(P), b = Ordre(R); return a != b ? a < b : P.Pseudo.Compare(R.Pseudo, ESearchCase::IgnoreCase) < 0; });
		L.Add({ 4, 0, 34, D, La, A1.Num() }); if (Mot.IsEmpty() && Plies.Contains(D)) { continue; } for (const FMobaAmi* P : A1) { L.Add({ 5, P->Id, 54, FString(), 0, 0 }); }
	}
	float Tot = 8; for (const FLigne& V : L) { Tot += V.H; } const float Bas = SH - 52, HL = Bas - Q; float LY = Q - Defile(70, X + 6, Q, W - 32, HL, Tot, 108); const float LX = X + 8, LW = W - 34; const bool bLobby = (Screen == EMobaScreen::Lobby && C->Groupe.Id != 0) || PeutInviter();
	for (const FLigne& V : L)
	{
		const float RY = LY, CY = RY + V.H / 2; LY += V.H; Al = Estompe(RY, V.H, Q, Bas); if (Al <= 0.02f) { continue; } const bool bO = Over(LX, RY, LW, V.H) && Mouse.Y > Q && Mouse.Y < Bas, bCl = Al > 0.5f;
		if (V.T == 0)
		{
			const FMobaInvitation* I = C->Invitations.FindByPredicate([&](const FMobaInvitation& Z) { return Z.Cle() == V.Id; }); if (!I) { continue; } const FMobaFile* F = I->Serveur ? nullptr : C->File(I->File); const int32 Ci = I->Serveur ? Moba::CarteDeNom(I->Carte) : -1; Pane(LX + 2, RY + 3, LW - 4, V.H - 8, 0.98f, 2); Tex(TEXT("T_UI_FadeS"), LX + 6, RY + 7, LW * 0.7f, V.H - 16, A(Teal, 0.16f)); RondIcone(I->De.Icone, LX + 32, CY - 1, 19, FLinearColor::White);
			Tient(MobaLangue::Nom(I->De.Pseudo), LX + 60, RY + 23, LW - 68, 16.5f, GoldHi, 0, Bold); if (F) { Tient(LaCarte(I->File) + TEXT("  ·  ") + MobaLangue::Tr(F->NomGenre()), LX + 60, RY + 42, LW - 68, 13.5f, Bone); } else if (I->Serveur) { Tient(Ci >= 0 ? MobaLangue::Tr(Moba::Cartes()[Ci].Nom) : MobaLangue::Nom(I->Nom), LX + 60, RY + 42, LW - 68, 13.5f, Bone); } Rect(LX + 60, RY + 56, (LW - 150) * FMath::Clamp((float)(I->Fin - Ici()) / I->Duree, 0.f, 1.f), 2, Teal);
			Signe(TEXT("Coche"), LX + LW - 58, RY + 60, 19, EAct::InvOui, Cible(V.Id), true); Signe(TEXT("Close"), LX + LW - 26, RY + 60, 16, EAct::InvNon, Cible(V.Id)); continue;
		}
		if (V.T == 1 || V.T == 4)
		{
			const bool bPl = Plies.Contains(V.N), bDo = V.T == 4 && !V.N.IsEmpty(); Glyph(TEXT("Chevron"), LX + 14, CY, 11, bO ? GoldHi : Mist, bPl ? -90.f : 0.f); const FString N = V.T == 1 ? MobaLangue::Tr(TEXT("Demandes d’amis")) : (V.N.IsEmpty() ? MobaLangue::Tr(General) : V.N), Nb = V.T == 1 ? (V.A ? FString::FromInt(V.A) : FString()) : FString::Printf(TEXT("%d/%d"), V.A, V.B);
			const float NW = FMath::Min(LW - 110, Measure(MobaLangue::Nom(N), 15.5f, Bold).X); Tient(MobaLangue::Nom(N), LX + 28, CY, LW - 110, 15.5f, bO ? GoldHi : (V.T == 1 && V.A ? GoldHi : Hex(0xB9AE90)), 0, Bold); if (V.T == 1 && V.A) { Tex(TEXT("T_UI_Disc"), LX + 36 + NW, CY - 10, 20, 20, Hex(0xC2452F)); Text(Nb, LX + 46 + NW, CY, 13, Ivory, 1, Bold, true); } else { Text(Nb, LX + 38 + NW, CY, 13.5f, Fog, 0, Body, true); }
			if (bCl) { Click(LX, RY, LW, V.H, V.T == 1 ? EAct::SoPlieDem : EAct::SoPlie, V.T == 1 ? 0 : C->Dossiers.IndexOfByKey(V.N)); } if (bO && bDo && bCl) { const int32 k = C->Dossiers.IndexOfByKey(V.N); Signe(TEXT("Crayon"), LX + LW - 40, CY, 14, EAct::SoDossierNom, k); Signe(TEXT("Corbeille"), LX + LW - 16, CY, 14, EAct::SoDossierX, k); } continue;
		}
		if (V.T == 2 || V.T == 3)
		{
			if (bO) { Rect(LX, RY + 1, LW, V.H - 2, Hex(0xC8923C, 0.10f)); } const float L1 = V.T == 3 ? 0.55f : 1.f; RondIcone(V.A, LX + 28, CY, 16, FLinearColor(L1, L1, L1)); if (bCl) { Click(LX, RY, LW, V.H, EAct::SoMenu, Cible(V.Id)); }
			if (V.T == 2) { Tient(MobaLangue::Nom(V.N), LX + 54, CY - 8, LW - 124, 16, Ivory, 0, Bold); Text(FString::Printf(TEXT("Niveau %d"), V.B), LX + 54, CY + 11, 13, Mist, 0, Body, true); Signe(TEXT("Coche"), LX + LW - 50, CY, 18, EAct::SoDemOui, Cible(V.Id)); Signe(TEXT("Close"), LX + LW - 20, CY, 15, EAct::SoDemNon, Cible(V.Id)); }
			else { Tient(MobaLangue::Nom(V.N), LX + 54, CY - 8, LW - 90, 15.5f, Mist, 0, Bold); Text(TEXT("Demande envoyée"), LX + 54, CY + 10, 12.5f, Fog, 0, Body, true); if (bO) { Signe(TEXT("Close"), LX + LW - 20, CY, 14, EAct::SoAnnule, Cible(V.Id)); } } continue;
		}
		const FMobaAmi* P = C->Ami(V.Id); if (!P) { continue; } const bool bH = P->Hors(), bM = MenuAmi == V.Id; const int32 Nl = C->NonLus.FindRef(V.Id); const float Lu = bH ? 0.42f : 1.f;
		if (bO || bM) { Rect(LX, RY + 1, LW, V.H - 2, Hex(0xC8923C, 0.13f)); Rect(LX, RY + 1, 2, V.H - 2, GoldHi); if (bO) { SurvolAmi = V.Id; SurvolY = RY; } }
		RondIcone(P->Icone, LX + 30, CY, 19, FLinearColor(Lu, Lu, Lu)); if (!bH) { Tex(TEXT("T_UI_CRond"), LX + 30 - 24, CY - 24, 48, 48, FLinearColor(1, 1, 1, 0.8f)); } Pastille(LX + 44, CY + 13, 5, Lueur(*P));
		const float Dr = Nl ? 34 : (bO ? 58 : 8); Tient(MobaLangue::Nom(P->Pseudo), LX + 60, CY - 9, LW - 60 - Dr, 16.5f, bO ? GoldHi : (bH ? Fog : Ivory), 0, Bold); const FString Fa = Fait(*P); float Zf = 13.5f; Tient(MobaLangue::Nom(Fa), LX + 60, CY + 10, LW - 62 - (bO || Nl ? Dr : 4), Zf, bH ? Hex(0x59636E) : FMath::Lerp(Lueur(*P), Bone, 0.25f));
		if (bCl) { Click(LX, RY, LW, V.H, EAct::SoAmi, Cible(V.Id)); } if (Nl) { Tex(TEXT("T_UI_Disc"), LX + LW - 28, CY - 11, 22, 22, Teal); Text(FString::FromInt(FMath::Min(99, Nl)), LX + LW - 17, CY, 13, Encre, 1, Bold); }
		else if (bO && bCl) { Signe(TEXT("Points"), LX + LW - 14, CY, 17, EAct::SoMenu, Cible(V.Id)); if (bLobby && !bH) { Signe(TEXT("Plus"), LX + LW - 40, CY, 17, EAct::SoInvite, Cible(V.Id)); } }
	}
	Al = 1; if (!C->Amis.Num() && !C->Demandes.Num() && !C->Invitations.Num() && SoOutil != 1) { Glyph(TEXT("AmiPlus"), X + W / 2, Q + 118, 46, Hex(0x4F5A66)); Text(TEXT("Votre liste est vide"), X + W / 2, Q + 166, 17, Bone, 1, Deco, true); Simple(TEXT("Ajouter un ami"), X + W / 2 - 84, Q + 190, 168, 42, EAct::SoOutil, 1); }
	// Pied : messages, et presence
	Rect(X + 1, Bas, W - 1, 52, Hex(0x04070C, 0.98f)); Rect(X + 1, Bas, W - 1, 1, Hex(0x6B5630, 0.6f)); int32 Nt = 0; for (const TPair<int64, int32>& Z : C->NonLus) { Nt += Z.Value; }
	{ const float CX = X + 34, CY = Bas + 26; Signe(TEXT("Bulle"), CX, CY, 25, EAct::SoFils, 0, bFils); if (Nt) { Tex(TEXT("T_UI_Disc"), CX + 5, CY - 19, 20, 20, Hex(0xC2452F)); Text(FString::FromInt(FMath::Min(99, Nt)), CX + 15, CY - 9, 12, Ivory, 1, Bold); } }
	{ const FString N = C->bAbsent ? TEXT("Absent") : TEXT("En ligne"); const float NW = Measure(N, 15, Body).X, CX = SW - 22 - NW; const bool bO = Over(CX - 26, Bas + 8, NW + 40, 36); Pastille(CX - 12, Bas + 26, 5, C->bAbsent ? Hex(0xE0705E) : Hex(0x4FD07A)); Text(N, CX, Bas + 26, 15, bO ? GoldHi : Bone, 0, Body, true); Click(CX - 26, Bas + 8, NW + 40, 36, EAct::SoEtat); }
	if (bFils) { DrawFils(); } if (MenuAmi) { DrawMenuAmi(); } else if (SurvolAmi) { DrawBulleAmi(SurvolAmi, X - 14, SurvolY); }
}
/** Ce que l'on sait d'un ami, a cote de la liste. */
void AMobaHUD::DrawBulleAmi(int64 Id, float Droite, float Haut)
{
	const UMobaCentral* C = Co(); const FMobaAmi* P = C ? C->Ami(Id) : nullptr; if (!P) { return; } const bool bN = !P->Note.IsEmpty(), bS = !P->Statut.IsEmpty() && P->Etat != TEXT("ligne"); const float W = 330, HN = bN ? Wrap(P->Note, 0, 0, W - 40, 14, Bone, false) + 14 : 0, H = 178 + (bS ? 22 : 0) + HN, X = Droite - W, Y = FMath::Clamp(Haut - 20, 96.f, SH - H - 12); Frame(X, Y, W, H);
	IconeJoueur(P->Icone, P->Niveau, X + 56, Y + 58, 30); Tient(MobaLangue::Nom(P->Pseudo), X + 108, Y + 34, W - 124, 23, Ivory, 0, Deco); Pastille(X + 114, Y + 63, 5, Lueur(*P)); Tient(MobaLangue::Nom(Fait(*P)), X + 126, Y + 63, W - 142, 14.5f, Bone); float Q = Y + 86; if (bS) { Tient(MobaLangue::Nom(P->Statut), X + 108, Q, W - 124, 14, Mist); Q += 22; }
	Rect(X + 18, Q + 14, W - 36, 1, Hex(0x6B5630, 0.6f)); Tex(P->R.Palier < 0 ? TEXT("T_UI_RangN") : *FString::Printf(TEXT("T_UI_Rang%d"), P->R.Palier), X + 24, Q + 22, 62, 62, FLinearColor::White); Text(P->R.Nom(), X + 108, Q + 42, 18, FMobaRang::Teinte(P->R.Palier), 0, Deco, true); if (P->R.Palier >= 0) { Text(FString::Printf(TEXT("%d LP"), P->R.LP), X + 108, Q + 64, 14.5f, Bone, 0, Body, true); }
	if (bN) { Rect(X + 18, Q + 92, W - 36, 1, Hex(0x6B5630, 0.4f)); const MobaLangue::FBrut Tel; Wrap(P->Note, X + 20, Q + 98, W - 40, 14, Hex(0xC9BE9E)); }
}

// ================================================================= Le menu d'une personne
void AMobaHUD::OuvreMenu(int64 Id, const FString& Nom) { const UMobaCentral* C = Co(); if (!C || Id == C->Id || Id <= 0) { return; } MenuAmi = Id; MenuNom = Nom; MenuP = FVector2D(Souris / S0); MenuSous = 0; MenuSur = -1; }
void AMobaHUD::DrawMenuAmi()
{
	UMobaCentral* C = Co(); if (!C) { return; } const FMobaAmi* P = C->Ami(MenuAmi); const bool bB = C->Bloques.ContainsByPredicate([this](const FMobaPersonne& X) { return X.Id == MenuAmi; }), bE = C->Envoyees.ContainsByPredicate([this](const FMobaPersonne& X) { return X.Id == MenuAmi; });
	struct FChoix { int32 A; FString N; const TCHAR* G; }; TArray<FChoix> L;
	if (MenuSous == 1) { L.Add({ 100, MobaLangue::Tr(General), TEXT("Dossier") }); for (int32 i = 0; i < C->Dossiers.Num(); ++i) { L.Add({ 101 + i, C->Dossiers[i], TEXT("Dossier") }); } }
	else
	{
		if (P) { L.Add({ 0, MobaLangue::Tr(TEXT("Envoyer un message")), TEXT("Bulle") }); if (!P->Hors()) { L.Add({ 1, MobaLangue::Tr(TEXT("Inviter à jouer")), TEXT("Plus") }); } if (P->Serveur) { L.Add({ 2, MobaLangue::Tr(TEXT("Rejoindre sa partie")), TEXT("Serveur") }); } } else if (!bB) { L.Add({ 8, MobaLangue::Tr(bE ? TEXT("Demande envoyée") : TEXT("Ajouter en ami")), TEXT("AmiPlus") }); }
		L.Add({ 3, MobaLangue::Tr(TEXT("Voir le profil")), TEXT("Profil") }); if (P) { if (C->Dossiers.Num()) { L.Add({ 4, MobaLangue::Tr(TEXT("Changer de dossier")), TEXT("Dossier") }); } L.Add({ 5, MobaLangue::Tr(TEXT("Note personnelle")), TEXT("Crayon") }); L.Add({ 6, MobaLangue::Tr(MenuSur == 6 ? TEXT("Retirer vraiment ?") : TEXT("Retirer de mes amis")), TEXT("Corbeille") }); }
		L.Add({ 7, MobaLangue::Tr(bB ? TEXT("Débloquer") : (MenuSur == 7 ? TEXT("Bloquer vraiment ?") : TEXT("Bloquer"))), TEXT("Ban") });
	}
	const float W = 262, RH = 40, HN = MenuSous == 2 ? 100 : L.Num() * RH, H = HN + 58, X = FMath::Clamp((float)MenuP.X - W + 8, 8.f, SW - W - 8), Y = FMath::Clamp((float)MenuP.Y - 12, 94.f, SH - H - 8); Click(0, 0, SW, SH, EAct::SoFerme); Frame(X, Y, W, H); Click(X, Y, W, H, EAct::Block);
	Tient(MobaLangue::Nom(P ? P->Pseudo : MenuNom), X + 18, Y + 26, W - 36, 18, GoldHi, 0, Deco); Rect(X + 14, Y + 46, W - 28, 1, Hex(0x6B5630, 0.6f)); if (MenuSous == 2) { Zone(25, TEXT("Personne d’autre ne la voit"), X + 14, Y + 58, W - 28, 38); Simple(TEXT("Garder"), X + W - 114, Y + 104, 100, 36, EAct::SoNoteOk, 0, true); return; }
	for (int32 i = 0; i < L.Num(); ++i) { const float RY = Y + 50 + i * RH; const bool bO = Over(X + 4, RY, W - 8, RH), bS = MenuSous == 1 && P && (L[i].A == 100 ? P->Dossier.IsEmpty() : P->Dossier == L[i].N), bR = L[i].A >= 6 && L[i].A <= 7; if (bO) { Rect(X + 4, RY, W - 8, RH, Hex(0xC8923C, 0.2f)); } const FLinearColor Co1 = bO || bS ? GoldHi : (bR ? Hex(0xD9988C) : Bone); Glyph(L[i].G, X + 28, RY + RH / 2, 16, Co1); Tient(MobaLangue::Nom(L[i].N), X + 50, RY + RH / 2, W - 64, 16, Co1); if (L[i].A == 4) { Glyph(TEXT("Chevron"), X + W - 20, RY + RH / 2, 11, Co1, -90); } Click(X + 4, RY, W - 8, RH, EAct::SoGeste, L[i].A); }
}
bool AMobaHUD::GesteAmi(int32 A1)
{
	UMobaCentral* C = Co(); if (!C || !MenuAmi) { return true; } const int64 Id = MenuAmi; const FMobaAmi* P = C->Ami(Id); auto Un = [Id](const TCHAR* Q) { return FMobaEnvoi(Q).N(TEXT("id"), (double)Id); }; auto Ferme = [this]() { MenuAmi = 0; if (Champ == 25) { Champ = 0; } };
	if (A1 >= 100) { C->Dit(Un(TEXT("ami_dossier")).S(TEXT("nom"), A1 == 100 || !C->Dossiers.IsValidIndex(A1 - 101) ? FString() : C->Dossiers[A1 - 101])); Ferme(); return true; }
	switch (A1)
	{
	case 0: OuvreFil(Id); Ferme(); break;
	case 1: Invite(Id); Ferme(); break;
	case 2: if (P && P->Serveur) { C->RejointServeur(P->Serveur); } Ferme(); break;
	case 3: C->Voir(Id); Ferme(); Go(EMobaScreen::Vue); break;
	case 4: MenuSous = 1; break;
	case 5: MenuSous = 2; Textes[25] = P ? P->Note : FString(); Champ = 25; break;
	case 6: if (MenuSur != 6) { MenuSur = 6; break; } C->Dit(Un(TEXT("ami_retire"))); Ferme(); break;
	case 7: { const bool bB = C->Bloques.ContainsByPredicate([Id](const FMobaPersonne& X) { return X.Id == Id; }); if (!bB && MenuSur != 7) { MenuSur = 7; break; } C->Dit(Un(TEXT("bloque")).B(TEXT("oui"), !bB)); Ferme(); break; }
	case 8: C->Dit(FMobaEnvoi(TEXT("ami_ajoute")).S(TEXT("pseudo"), MenuNom), [C](const FMobaJ&, const FString& Non) { C->Avise(Non.IsEmpty() ? FString(TEXT("Demande envoyée")) : Non, Non.IsEmpty() ? 1 : 4); }); Ferme(); break;
	default: Ferme(); break;
	}
	return true;
}
/** Une invitation ouvre au besoin un groupe : celui de la derniere carte choisie. */
void AMobaHUD::Invite(int64 Id)
{
	UMobaCentral* C = Co(); if (!C) { return; } if (PeutInviter()) { C->InviteIci(Id); return; } auto Env = [C, Id]() { C->Dit(FMobaEnvoi(TEXT("groupe_invite")).N(TEXT("id"), (double)Id), [C](const FMobaJ&, const FString& Non) { C->Avise(Non.IsEmpty() ? FString(TEXT("Invitation envoyée")) : Non, Non.IsEmpty() ? 1 : 4); }); };
	if (C->Groupe.Id) { Env(); return; } const FMobaFile* F = FileVoulue(); if (!F) { F = C->Files.Num() ? &C->Files[0] : nullptr; } if (F) { C->OuvreGroupe(F->Id); Env(); }      // les messages arrivent dans l'ordre : le groupe existe deja quand l'invitation passe
}

// ================================================================= Messages
void AMobaHUD::OuvreFil(int64 Id)
{
	UMobaCentral* C = Co(); if (!C) { return; } bFils = true; FilA = Id; Causes.Remove(Id); Causes.Insert(Id, 0); if (Causes.Num() > 12) { Causes.SetNum(12); } FilVu = -1; Champ = 21; Textes[21].Empty(); EcritDepuis = GFrameCounter; C->OuvreFil(Id);
}
void AMobaHUD::DrawFils()
{
	UMobaCentral* C = Co(); if (!C) { return; } for (const TPair<int64, int32>& V : C->NonLus) { if (V.Value > 0 && !Causes.Contains(V.Key) && C->Ami(V.Key)) { Causes.Add(V.Key); } } Causes.RemoveAll([C](int64 A1) { return !C->Ami(A1); }); if (!Causes.Contains(FilA)) { FilA = Causes.Num() ? Causes[0] : 0; FilVu = -1; }
	const float W = 700, H = HautFils, X = SW - LargeurSocial - W - 10, Y = SH - H - 8, LW = 208; Frame(X, Y, W, H); Click(X, Y, W, H, EAct::Block); Signe(TEXT("Close"), X + W - 24, Y + 24, 16, EAct::SoFerme, 1);
	Rect(X + LW, Y + 10, 1, H - 20, Hex(0x6B5630, 0.6f)); Text(TEXT("Messages"), X + 18, Y + 26, 19, GoldHi, 0, Deco, true); if (!Causes.Num()) { Text(TEXT("Choisissez un ami pour lui écrire"), X + LW + (W - LW) / 2, Y + H / 2, 17, Mist, 1, Body, true); return; }
	const float D1 = Defile(72, X + 6, Y + 48, LW - 26, H - 58, Causes.Num() * 48, 96); for (int32 i = 0; i < Causes.Num(); ++i)
	{
		const FMobaAmi* P = C->Ami(Causes[i]); const float RY = Y + 48 + i * 48 - D1, CY = RY + 24; Al = Estompe(RY, 48, Y + 48, Y + H - 10); if (Al <= 0.02f || !P) { continue; } const bool bS = FilA == P->Id, bO = Over(X + 6, RY, LW - 26, 48); const int32 Nl = C->NonLus.FindRef(P->Id); if (bS || bO) { Rect(X + 6, RY + 1, LW - 26, 46, Hex(0xC8923C, bS ? 0.2f : 0.1f)); }
		const float Lu = P->Hors() ? 0.45f : 1.f; RondIcone(P->Icone, X + 30, CY, 16, FLinearColor(Lu, Lu, Lu)); Pastille(X + 42, CY + 11, 4, Lueur(*P)); Tient(MobaLangue::Nom(P->Pseudo), X + 54, CY, LW - 104, 15.5f, bS || bO ? GoldHi : Bone, 0, Bold); if (Al > 0.5f) { Click(X + 6, RY, LW - 26, 48, EAct::SoFil, Cible(P->Id)); } if (Nl && !bS) { Tex(TEXT("T_UI_Disc"), X + LW - 44, CY - 9, 18, 18, Teal); Text(FString::FromInt(FMath::Min(99, Nl)), X + LW - 35, CY, 11.5f, Encre, 1, Bold); } else if (bO) { Signe(TEXT("Close"), X + LW - 34, CY, 12, EAct::SoFilX, Cible(P->Id)); }
	}
	Al = 1; const FMobaAmi* P = C->Ami(FilA); if (!P) { return; } const float MX = X + LW + 20, MW = W - LW - 46, MY = Y + 56, MH = H - 56 - 62; if (C->NonLus.FindRef(FilA) > 0 || !C->FilsLus.Contains(FilA)) { C->OuvreFil(FilA); }
	Tient(MobaLangue::Nom(P->Pseudo), MX, Y + 26, 220, 20, Ivory, 0, Deco); Tient(MobaLangue::Nom(Fait(*P)), MX + FMath::Min(220.f, Measure(MobaLangue::Nom(P->Pseudo), 20, Deco).X) + 14, Y + 27, MW - 260, 14, Lueur(*P)); Rect(MX - 8, Y + 46, MW + 10, 1, Hex(0x6B5630, 0.5f));
	static const TArray<FMobaMot> Rien; const TArray<FMobaMot>* F = C->Fils.Find(FilA); const TArray<FMobaMot>& Ms = F ? *F : Rien; const int32 De = FMath::Max(0, Ms.Num() - 80); TArray<float> Hs; float Tot = 6; { const MobaLangue::FBrut Tel; for (int32 i = De; i < Ms.Num(); ++i) { const bool bSu = i > De && Ms[i - 1].De == Ms[i].De && Ms[i].Quand - Ms[i - 1].Quand < 300; const float h = Wrap(Ms[i].Texte, 0, 0, MW - 14, 16, Ivory, false) + (bSu ? 2 : 28); Hs.Add(bSu ? -h : h); Tot += h; } }
	if (const int32 Vu = Ms.Num() * 7 + (int32)(FilA % 1000); Vu != FilVu) { FilVu = Vu; const float Max = FMath::Max(0.f, Tot - MH); Defils.Add(71, FVector2D(Max, Max)); }      // une phrase de plus : on reste en bas
	float Q = MY - Defile(71, MX - 6, MY, MW - 6, MH, Tot, 90); if (Tot < MH) { Q += MH - Tot; }
	for (int32 k = 0; k < Hs.Num(); ++k)
	{
		const FMobaMot& M = Ms[De + k]; const float h = FMath::Abs(Hs[k]); Al = Estompe(Q, h, MY, MY + MH); if (Al > 0.02f) { float T0 = Q; if (Hs[k] > 0) { const bool bMoi = M.De == C->Id; const FString N = bMoi ? C->Pseudo : P->Pseudo; Text(MobaLangue::Nom(N), MX, Q + 15, 15.5f, bMoi ? Hex(0x7FD8E8) : Gold, 0, Bold, true); Text(MobaLangue::Nom(QuandDit(M.Quand)), MX + Measure(MobaLangue::Nom(N), 15.5f, Bold).X + 10, Q + 16, 12, Fog, 0, Body, true); T0 += 26; } const MobaLangue::FBrut Tel; Wrap(M.Texte, MX, T0, MW - 14, 16, Clair); } Q += h;
	}
	Al = 1; Zone(21, TEXT("Écrire un message"), MX - 8, Y + H - 54, MW - 34, 40); Signe(TEXT("Envoi"), MX + MW - 6, Y + H - 34, 22, EAct::SoEnvoie, 0, !Textes[21].TrimStartAndEnd().IsEmpty());
}

// ================================================================= Gestes
bool AMobaHUD::ClicSocial(EAct Act, int32 Arg, bool bRight)
{
	UMobaCentral* C = Co(); if (!C) { return false; } auto Qui = [this, Arg]() { return Cibles.IsValidIndex(Arg) ? Cibles[Arg] : (int64)0; }; auto Rep = [C](const TCHAR* T, int64 Id, bool bOui) { C->Dit(FMobaEnvoi(T).N(TEXT("id"), (double)Id).B(TEXT("oui"), bOui)); };
	switch (Act)
	{
	case EAct::SoOutil: SoOutil = SoOutil == Arg ? 0 : Arg; DossierEd.Empty(); Textes[20].Empty(); Textes[22].Empty(); Textes[23].Empty(); Champ = SoOutil == 1 ? 20 : (SoOutil == 2 ? 23 : (SoOutil == 3 ? 22 : 0)); Son(); return true;
	case EAct::SoAjoute: ValideCentral(20); Son(); return true;
	case EAct::SoDossierOk: ValideCentral(23); Son(); return true;
	case EAct::SoDossierNom: if (C->Dossiers.IsValidIndex(Arg)) { SoOutil = 2; DossierEd = C->Dossiers[Arg]; Textes[23] = DossierEd; Champ = 23; } Son(); return true;
	case EAct::SoDossierX: if (C->Dossiers.IsValidIndex(Arg)) { C->Dit(FMobaEnvoi(TEXT("dossier_efface")).S(TEXT("nom"), C->Dossiers[Arg])); } Son(); return true;
	case EAct::SoPlie: { const FString N = C->Dossiers.IsValidIndex(Arg) ? C->Dossiers[Arg] : FString(); if (Plies.Contains(N)) { Plies.Remove(N); } else { Plies.Add(N); } Son(); return true; }
	case EAct::SoPlieDem: if (Plies.Contains(Dem)) { Plies.Remove(Dem); } else { Plies.Add(Dem); } Son(); return true;
	case EAct::SoAmi: if (bRight) { const FMobaAmi* P = C->Ami(Qui()); OuvreMenu(Qui(), P ? P->Pseudo : FString()); } else { OuvreFil(Qui()); } Son(); return true;
	case EAct::SoMenu: { const int64 Id = Qui(); FString N; if (const FMobaAmi* P = C->Ami(Id)) { N = P->Pseudo; } auto Dans = [&](const FMobaPersonne& P) { if (P.Id == Id && N.IsEmpty()) { N = P.Pseudo; } }; for (const FMobaPersonne& P : C->Demandes) { Dans(P); } for (const FMobaPersonne& P : C->Envoyees) { Dans(P); } for (const FMobaMembre& P : C->Groupe.M) { Dans(P); } for (const FMobaBilan::FAvec& P : C->Bilan.Avec) { Dans(P); } for (const FMobaLigneClassement& P : C->Tableau) { Dans(P); } Dans(C->Vue); OuvreMenu(Id, N); Son(); return true; }
	case EAct::SoGeste: GesteAmi(Arg); Son(); return true;
	case EAct::SoNoteOk: ValideCentral(25); Son(); return true;
	case EAct::SoInvite: Invite(Qui()); Son(TEXT("S_Buff"), 0.35f); return true;
	case EAct::SoDemOui: Rep(TEXT("ami_repond"), Qui(), true); Son(TEXT("S_Buff"), 0.35f); { const int64 Id = Qui(); C->Demandes.RemoveAll([Id](const FMobaPersonne& P) { return P.Id == Id; }); } return true;
	case EAct::SoDemNon: Rep(TEXT("ami_repond"), Qui(), false); Son(); { const int64 Id = Qui(); C->Demandes.RemoveAll([Id](const FMobaPersonne& P) { return P.Id == Id; }); } return true;
	case EAct::SoAnnule: { const int64 Id = Qui(); C->Dit(FMobaEnvoi(TEXT("ami_annule")).N(TEXT("id"), (double)Id)); C->Envoyees.RemoveAll([Id](const FMobaPersonne& P) { return P.Id == Id; }); Son(); return true; }
	case EAct::InvOui: case EAct::InvNon: { const int64 Id = Qui(); const FMobaInvitation* I = C->Invitations.FindByPredicate([Id](const FMobaInvitation& P) { return P.Cle() == Id; }); if (I && I->Serveur) { if (Act == EAct::InvOui) { C->RejointServeur(I->Serveur); } } else { Rep(TEXT("groupe_repond"), Id, Act == EAct::InvOui); } C->Invitations.RemoveAll([Id](const FMobaInvitation& P) { return P.Cle() == Id; }); Son(Act == EAct::InvOui ? TEXT("S_Buff") : TEXT("S_Click"), 0.4f); return true; }
	case EAct::SoFils: bFils = !bFils; if (bFils && FilA) { OuvreFil(FilA); } else if (Champ == 21) { Champ = 0; } Son(); return true;
	case EAct::SoFil: OuvreFil(Qui()); Son(); return true;
	case EAct::SoFilX: Causes.Remove(Qui()); Son(); return true;
	case EAct::SoEnvoie: ValideCentral(21); Champ = 21; return true;
	case EAct::SoEtat: C->bAbsent = !C->bAbsent; C->Dit(FMobaEnvoi(TEXT("absent")).B(TEXT("oui"), C->bAbsent)); Son(); return true;
	case EAct::SoFerme: if (Arg == 1) { bFils = false; if (Champ == 21) { Champ = 0; } } else { MenuAmi = 0; bSortie = bCompteOuvert = bInvite = false; if (Champ == 25 || (Champ >= 28 && Champ <= 32)) { Champ = 0; } } Son(); return true;
	default: return false;
	}
}
/** Entree dans un champ du compte. Vrai : on continue d'y ecrire. */
bool AMobaHUD::ValideCentral(int32 Id)
{
	UMobaCentral* C = Co(); if (!C) { return false; } const FString T = Textes[Id].TrimStartAndEnd();
	switch (Id)
	{
	case 15: case 16: case 17: case 18: case 19: EntrePorte(); return false;
	case 20:
	{
		if (T.IsEmpty()) { return false; } const TWeakObjectPtr<AMobaHUD> H(this); C->Dit(FMobaEnvoi(TEXT("ami_ajoute")).S(TEXT("pseudo"), T), [H, C, T](const FMobaJ&, const FString& Non) { C->Avise(Non.IsEmpty() ? FString(TEXT("Demande envoyée")) : Non, Non.IsEmpty() ? 1 : 4); if (AMobaHUD* X = H.Get(); X && Non.IsEmpty() && X->Textes[20].TrimStartAndEnd() == T) { X->Textes[20].Empty(); } }); return true;
	}
	case 21: if (!T.IsEmpty() && FilA) { C->Ecrit(FilA, T); Textes[21].Empty(); } return true;
	case 23: if (!T.IsEmpty()) { if (DossierEd.IsEmpty()) { C->Dit(FMobaEnvoi(TEXT("dossier_cree")).S(TEXT("nom"), T)); } else if (DossierEd != T) { C->Dit(FMobaEnvoi(TEXT("dossier_renomme")).S(TEXT("nom"), DossierEd).S(TEXT("neuf"), T)); } } SoOutil = 0; Champ = 0; DossierEd.Empty(); Textes[23].Empty(); return false;
	case 24: if (!T.IsEmpty()) { C->Dit(FMobaEnvoi(TEXT("groupe_dit")).S(TEXT("texte"), T)); Textes[24].Empty(); } return true;
	case 25: if (MenuAmi) { C->Dit(FMobaEnvoi(TEXT("ami_note")).N(TEXT("id"), (double)MenuAmi).S(TEXT("texte"), T)); if (FMobaAmi* P = C->Amis.FindByPredicate([this](const FMobaAmi& X) { return X.Id == MenuAmi; })) { P->Note = T; } MenuAmi = 0; } Champ = 0; return false;
	case 26: C->Statut = T; C->Dit(FMobaEnvoi(TEXT("statut")).S(TEXT("texte"), T)); return false;
	case 27: if (!T.IsEmpty()) { C->Dit(FMobaEnvoi(TEXT("choix_dit")).S(TEXT("texte"), T)); Textes[27].Empty(); } return true;
	case 28: case 29: case 30: ClicCompte(EAct::CoMdp, 0); return false;
	default: return false;
	}
}
