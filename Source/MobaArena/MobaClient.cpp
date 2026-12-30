// Le client : tout ce qui se passe avant et apres la partie, dans le jeu et en plein ecran, avec le deroule de League of Legends.
#include "MobaClient.h"
#include "MobaLangue.h"
#include "MobaMods.h"
#include "MobaHUD.h"
#include "MobaTerres.h"
#include "MobaArena.h"
#include "MobaCartes.h"
#include "MobaEnLigne.h"
#include "Engine/Canvas.h"
#include "Kismet/GameplayStatics.h"
#include "MobaGameMode.h"
#include "MobaHero.h"
#include "MobaNuee.h"
#include "MobaPlayerController.h"
#include "MobaReglages.h"
#include "MobaRunes.h"
#include "MobaSon.h"
#include "MobaSurvie.h"
#include "MobaUI.h"
#include "Kismet/KismetSystemLibrary.h"
#include "Misc/App.h"
#include "Misc/ConfigCacheIni.h"

using namespace MobaUI;

namespace
{
	const TCHAR* SectP = TEXT("MobaArena.Profil");
	const TCHAR* PosteG[5] = { TEXT("PHaut"), TEXT("PBas"), TEXT("PJungle"), TEXT("PMilieu"), TEXT("PSoutien") };
	const TCHAR* Niveaux[3] = { TEXT("Débutants"), TEXT("Intermédiaires"), TEXT("Experts") };
	const TCHAR* NiveauxT[3] = { TEXT("Des adversaires calmes, qui laissent le temps d'apprendre."), TEXT("Des adversaires qui se battent et prennent les objectifs."), TEXT("Des adversaires rapides, qui punissent chaque erreur.") };
	const TCHAR* Roles[7] = { TEXT("Tous"), TEXT("Combattant"), TEXT("Tireur"), TEXT("Assassin"), TEXT("Mage"), TEXT("Tank"), TEXT("Soutien") };
	const TCHAR* RolesG[7] = { TEXT("Toutes"), TEXT("Combattant"), TEXT("Tireur"), TEXT("Assassin"), TEXT("Mage"), TEXT("Tank"), TEXT("Soutien") };
	FMobaProfil& Moi() { return FMobaProfil::Moi(); }
	FString Im(const TCHAR* P, int32 A1) { return FString::Printf(TEXT("T_UI_%s%d"), P, A1); }
	int32 RoleDe(int32 H) { const FString R = Moba::Heroes()[H].Role; for (int32 i = 1; i < 7; ++i) { if (R.Left(5) == FString(Roles[i]).Left(5)) { return i; } } return 0; }
	const FMobaCarte& MaCarte() { return Moba::Cartes()[FMath::Clamp(Moi().Carte, 0, Moba::Cartes().Num() - 1)]; }
	int32 MonPoste() { return MaCarte().Postes.Contains(Moi().Poste) ? Moi().Poste : MaCarte().Postes[0]; }
	/** Les allies prennent les postes que le joueur laisse. */
	int32 PosteAllie(int32 i) { TArray<int32> L = MaCarte().Postes; L.RemoveSingle(MonPoste()); return L.IsValidIndex(i) ? L[i] : (L.Num() ? L[0] : MaCarte().Postes[0]); }
	/** Un champion qui sait tenir ce poste, parmi ceux qui restent. */
	int32 Tire(const TArray<int32>& L, int32 Poste) { if (MaCarte().Regle == EMobaRegle::Classique) { for (int32 m = 3; m > 0; --m) { const TArray<int32> B = L.FilterByPredicate([&](int32 h) { return AMobaGameMode::Convient(h, Poste) >= m; }); if (B.Num()) { return B[FMath::RandRange(0, B.Num() - 1)]; } } } return L.Num() ? L[FMath::RandRange(0, L.Num() - 1)] : 0; }
}

// ================================================================= Profil
FMobaProfil& FMobaProfil::Moi() { static FMobaProfil P; static bool b = false; if (!b) { b = true; P.Charge(); } return P; }
FString FMobaPartie::Ecrit() const
{
	FString S = FString::Printf(TEXT("%d,%d,%d,%d,%d,%d,%d,%d,%lld"), Hero, K, D, A, CS, Duree, Diff, bGagne ? 1 : 0, Jour); for (int32 I : Items) { S += FString::Printf(TEXT(",%d"), I); } return S;
}
bool FMobaPartie::Lit(const FString& S)
{
	TArray<FString> P; S.ParseIntoArray(P, TEXT(",")); if (P.Num() < 9) { return false; }
	auto N = [&](int32 i) { return FCString::Atoi(*P[i]); }; Hero = FMath::Clamp(N(0), 0, Moba::Heroes().Num() - 1); K = N(1); D = N(2); A = N(3); CS = N(4); Duree = N(5); Diff = FMath::Clamp(N(6), 0, 2); bGagne = N(7) != 0; Jour = FCString::Atoi64(*P[8]);
	for (int32 i = 9; i < P.Num() && i < 15; ++i) { if (Moba::Items().IsValidIndex(N(i))) { Items.Add(N(i)); } } return true;
}
int32 FMobaProfil::Rang(int32 Points, float* Part)
{
	static const int32 T[8] = { 0, 300, 900, 1800, 3000, 4600, 6600, 9000 }; int32 R = 0; while (R < 7 && Points >= T[R + 1]) { ++R; }
	if (Part) { *Part = R >= 7 ? 1.f : (float)(Points - T[R]) / (T[R + 1] - T[R]); } return R;
}
int32 FMobaProfil::RangDe(int32 H, float* Part) const
{
	const UMobaCentral* C = UMobaCentral::Moi(); if (!C) { return Rang(Maitrise[H], Part); } const FMobaMaitrise* M = C->Maitrise(H); if (Part) { *Part = M ? M->Part() : 0.f; } return M && M->Points > 0 ? M->Niveau : 0;
}
FString FMobaProfil::ImageIcone(int32 I) { return I < NbHeros ? Im(TEXT("P"), I) : (I < NbHeros + 5 ? FString::Printf(TEXT("T_UI_R%d0"), I - NbHeros) : Moba::IconeSort(I - NbHeros - 5, 3)); }
FString FMobaProfil::NomIcone(int32 I) { return I < NbHeros ? Moba::Heroes()[I].Name : (I < NbHeros + 5 ? FString(Moba::Voies()[I - NbHeros].Nom) : Moba::Heroes()[I - NbHeros - 5].Abilities[3].Name); }
bool FMobaProfil::AcheteTenue(int32 H, int32 C)
{
	if (ATenue(H, C) || Essence < PrixChroma) { return false; }
	if (UMobaCentral* Ce = UMobaCentral::Moi()) { Ce->Dit(FMobaEnvoi(TEXT("achete_tenue")).N(TEXT("hero"), H).N(TEXT("chroma"), C), [Ce, H, C](const FMobaJ&, const FString& Non) { if (!Non.IsEmpty()) { Ce->Avise(Non, 4); return; } FMobaProfil& P = Moi(); P.Tenues[H] |= 1u << C; P.Chroma[H] = C; Ce->GardePrefs(); }); return true; }
	Essence -= PrixChroma; Tenues[H] |= 1u << C; Chroma[H] = C; Sauve(); return true; }
bool FMobaProfil::AcheteIcone(int32 I)
{
	if (AIcone(I) || Essence < PrixIcone) { return false; }
	if (UMobaCentral* Ce = UMobaCentral::Moi()) { Ce->Dit(FMobaEnvoi(TEXT("achete_icone")).N(TEXT("icone"), I), [Ce, I](const FMobaJ&, const FString& Non) { if (!Non.IsEmpty()) { Ce->Avise(Non, 4); return; } FMobaProfil& P = Moi(); P.Icones[I] = true; P.Icone = I; Ce->Dit(FMobaEnvoi(TEXT("icone")).N(TEXT("icone"), I)); }); return true; }
	Essence -= PrixIcone; Icones[I] = true; Icone = I; Sauve(); return true; }
void FMobaProfil::FinDePartie(AMobaGameMode* G)
{
	const AMobaHero* H = G->PlayerHero; if (!H) { return; }
	auto Nuee = [&]() { GainNuee = 0; const AMobaNuee* N = G->Nuee(); const AMobaNuee::FJoueur* J = N ? N->Trouve(H) : nullptr; if (!J) { return; } GainNuee = FMath::RoundToInt(J->Or); OrNuee += GainNuee; NueeT[N->Terre & 3] = FMath::Max(NueeT[N->Terre & 3], (int32)N->Temps); if (N->bGagne) { NueeG[N->Terre & 3] = FMath::Max(NueeG[N->Terre & 3], G->Difficulte + 1); } };
	if (UMobaCentral* C = UMobaCentral::Moi())      // le service compte ; le jeu dit seulement ce qu'il a vu
	{
		XPAvant = XP; NiveauAvant = Niveau; GainXP = GainEssence = GainMaitrise = 0; Nuee(); const UMobaEnLigne* L = UMobaEnLigne::Get(G); const bool bGagne = G->Winner == EMobaTeam::Blue;
		if (L && (L->PartieDuCentral() || (L->EnPartie() && C->Manche))) { C->VuFin(bGagne); } else if (!L || !L->EnPartie()) { C->SoloFin(FMobaEnvoi(TEXT("solo_fin")).B(TEXT("oui"), true).B(TEXT("gagne"), bGagne).N(TEXT("hero"), Moba::Heroes()[H->HeroIdx].Corps(H->HeroIdx)).N(TEXT("duree"), (int32)G->MatchTime).O(TEXT("stats"), UMobaEnLigne::FicheDe(G, G->Heroes.IndexOfByKey(H)).J)); }
		Sauve(); return;
	}
	FMobaPartie P; P.Hero = H->HeroIdx; P.K = H->Kills; P.D = H->Deaths; P.A = H->Assists; P.CS = H->CS; P.Duree = (int32)G->MatchTime; P.Diff = G->Difficulte; P.bGagne = G->Winner == EMobaTeam::Blue; P.Jour = FDateTime::UtcNow().ToUnixTimestamp(); P.Items = H->Items;
	P.Hero = Moba::Heroes()[P.Hero].Corps(P.Hero); P.Items.RemoveAll([](int32 i) { return i >= MobaMods::Objets0(); }); Histo.Insert(P, 0); if (Histo.Num() > 20) { Histo.SetNum(20); } (P.bGagne ? Victoires : Defaites) += 1;
	const float Min = P.Duree / 60.f; XPAvant = XP; NiveauAvant = Niveau;
	GainXP = 60 + FMath::RoundToInt(Min * 11) + (P.bGagne ? 90 : 30) + 20 * P.Diff; GainEssence = 25 + FMath::RoundToInt(Min * 4) + (P.bGagne ? 45 : 15) + 10 * P.Diff; GainMaitrise = FMath::Clamp(80 + 14 * (P.K + P.A) - 8 * P.D + (P.bGagne ? 90 : 0), 40, 420);
	if (G->Survie) { if (const AMobaSurvie::FCombattant* C = G->Survie->Trouve(H)) { const int32 Pl = FMath::Max(1, C->Place); GainXP += (50 - Pl) * 2; GainEssence += (50 - Pl) / 2; GainMaitrise = FMath::Clamp(40 + 18 * P.K + (50 - Pl) * 3, 40, 420); } }
	Nuee(); if (const AMobaNuee* N = G->Nuee()) { if (const AMobaNuee::FJoueur* J = N->Trouve(H)) { GainMaitrise = FMath::Clamp(40 + J->Tues / 12 + (N->bGagne ? 120 : 0), 40, 420); } }
	XP += GainXP; while (XP >= XPNiveau(Niveau)) { XP -= XPNiveau(Niveau); ++Niveau; GainEssence += 50; } Essence += GainEssence; Maitrise[FMath::Min(H->HeroIdx, NbPlaces - 1)] += GainMaitrise; Sauve();
}
void FMobaProfil::Charge()
{
	Nom = TEXT("Joueur"); if (Moba::Essai()) { return; }
	auto Lit = [](const TCHAR* K, int32& V, int32 Min, int32 Max) { int32 N = 0; if (GConfig->GetInt(SectP, K, N, GGameUserSettingsIni)) { V = FMath::Clamp(N, Min, Max); } };
	auto Liste = [](const TCHAR* K, int32* V, int32 N) { FString S; if (GConfig->GetString(SectP, K, S, GGameUserSettingsIni)) { TArray<FString> P; S.ParseIntoArray(P, TEXT(",")); for (int32 i = 0; i < N && i < P.Num(); ++i) { V[i] = FCString::Atoi(*P[i]); } } };
	FString S; if (GConfig->GetString(SectP, TEXT("Nom"), S, GGameUserSettingsIni) && !S.TrimStartAndEnd().IsEmpty()) { Nom = S; }
	Lit(TEXT("Niveau"), Niveau, 1, 999); Lit(TEXT("XP"), XP, 0, 99999); Lit(TEXT("Essence"), Essence, 0, 9999999); Lit(TEXT("Poste"), Poste, 0, 4); Lit(TEXT("Carte"), Carte, 0, MobaMods::Cartes0() - 1); Lit(TEXT("Difficulte"), Difficulte, 0, 2); Lit(TEXT("Taille"), Taille, 1, 5); Lit(TEXT("Hero"), Hero, 0, MobaMods::Heros0() - 1); Lit(TEXT("Victoires"), Victoires, 0, 999999); Lit(TEXT("Defaites"), Defaites, 0, 999999);
	int32 Te[NbHeros] = {}; Liste(TEXT("Tenues"), Te, NbHeros); Liste(TEXT("Chroma"), Chroma, NbHeros); Liste(TEXT("Maitrise"), Maitrise, NbHeros); Liste(TEXT("Sorts"), Sorts, 2);
	Lit(TEXT("OrNuee"), OrNuee, 0, 9999999); Lit(TEXT("TerreN"), TerreN, 0, 3); Lit(TEXT("NueeN"), NueeN, 1, 4); Liste(TEXT("Atelier"), Atelier, 20); Liste(TEXT("NueeT"), NueeT, 4); Liste(TEXT("NueeG"), NueeG, 4); for (int32& V : Atelier) { V = FMath::Clamp(V, 0, 20); }
	for (int32 i = 0; i < NbHeros; ++i) { Tenues[i] = ((uint32)Te[i] & 0x7F) | 1; if (Chroma[i] < 0 || Chroma[i] > 6 || !ATenue(i, Chroma[i])) { Chroma[i] = 0; } Maitrise[i] = FMath::Max(0, Maitrise[i]); }
	if (GConfig->GetString(SectP, TEXT("MesIcones"), S, GGameUserSettingsIni))
	{
		const int32 V = (S.Len() - 5) / 2; if (V > 0 && V < NbHeros) { S = S.Left(V) + FString::ChrN(NbHeros - V, TEXT('0')) + S.Mid(V, 5 + V) + FString::ChrN(NbHeros - V, TEXT('0')); int32 Ic = 0; Lit(TEXT("Icone"), Ic, 0, NbIcones - 1); if (Ic >= V) { GConfig->SetInt(SectP, TEXT("Icone"), Ic + NbHeros - V, GGameUserSettingsIni); } }
		for (int32 i = 0; i < NbIcones && i < S.Len(); ++i) { Icones[i] = S[i] == TEXT('1'); }
	}
	else
	{
		// Profil d'avant les trente champions : 6 portraits, 5 voies, 6 ultimes
		int32 Vx = 0; Lit(TEXT("Icones"), Vx, 0, 0x1FFFF); auto Neuf = [](int32 i) { return i < 6 ? i : (i < 11 ? NbHeros + i - 6 : NbHeros + 5 + i - 11); }; for (int32 i = 0; i < 17; ++i) { if ((Vx >> i) & 1) { Icones[Neuf(i)] = true; } }
		int32 Vi = 0; Lit(TEXT("Icone"), Vi, 0, 16); GConfig->SetInt(SectP, TEXT("Icone"), Neuf(Vi), GGameUserSettingsIni);
	}
	Lit(TEXT("Icone"), Icone, 0, NbIcones - 1); if (!AIcone(Icone)) { Icone = 0; } const int32 NS = Moba::Invocateurs().Num(); for (int32& V : Sorts) { V = FMath::Clamp(V, 0, NS - 1); } if (Sorts[0] == Sorts[1]) { Sorts[0] = 0; Sorts[1] = 1; }
	for (int32 i = 0; i < 20; ++i) { FMobaPartie P; if (GConfig->GetString(SectP, *FString::Printf(TEXT("Partie%d"), i), S, GGameUserSettingsIni) && P.Lit(S)) { Histo.Add(P); } }
}
void FMobaProfil::Sauve() const
{
	if (UMobaCentral* C = UMobaCentral::Moi()) { C->GardePrefs(); return; } if (Moba::Essai()) { return; }
	auto Met = [](const TCHAR* K, int32 V) { GConfig->SetInt(SectP, K, V, GGameUserSettingsIni); };
	auto Liste = [](const TCHAR* K, const int32* V, int32 N) { FString S; for (int32 i = 0; i < N; ++i) { S += (i ? TEXT(",") : TEXT("")) + FString::FromInt(V[i]); } GConfig->SetString(SectP, K, *S, GGameUserSettingsIni); };
	GConfig->SetString(SectP, TEXT("Nom"), *Nom, GGameUserSettingsIni); Met(TEXT("Niveau"), Niveau); Met(TEXT("XP"), XP); Met(TEXT("Essence"), Essence); Met(TEXT("Icone"), Icone); Met(TEXT("Poste"), Poste); Met(TEXT("Carte"), [this] { const int32 C = CarteSolo >= 0 ? CarteSolo : Carte; return C < MobaMods::Cartes0() ? C : 0; }()); Met(TEXT("Difficulte"), Difficulte); Met(TEXT("Taille"), Taille); Met(TEXT("Hero"), Moba::Heroes()[Hero].Corps(Hero)); Met(TEXT("Victoires"), Victoires); Met(TEXT("Defaites"), Defaites);
	int32 Te[NbHeros]; for (int32 i = 0; i < NbHeros; ++i) { Te[i] = (int32)Tenues[i]; } Liste(TEXT("Tenues"), Te, NbHeros); Liste(TEXT("Chroma"), Chroma, NbHeros); Liste(TEXT("Maitrise"), Maitrise, NbHeros); { FString I; for (bool b : Icones) { I += b ? TEXT("1") : TEXT("0"); } GConfig->SetString(SectP, TEXT("MesIcones"), *I, GGameUserSettingsIni); } Liste(TEXT("Sorts"), Sorts, 2);
	Met(TEXT("OrNuee"), OrNuee); Met(TEXT("TerreN"), TerreN); Met(TEXT("NueeN"), NueeN); Liste(TEXT("Atelier"), Atelier, 20); Liste(TEXT("NueeT"), NueeT, 4); Liste(TEXT("NueeG"), NueeG, 4);
	for (int32 i = 0; i < Histo.Num(); ++i) { GConfig->SetString(SectP, *FString::Printf(TEXT("Partie%d"), i), *Histo[i].Ecrit(), GGameUserSettingsIni); }
	GConfig->Flush(false, GGameUserSettingsIni);
}

// ================================================================= Deroule
void AMobaHUD::Go(EMobaScreen Sc)
{
	if (Sc == Screen) { VoirHero = -1; return; }
	const bool bPlein = Sc == EMobaScreen::Choix || Sc == EMobaScreen::Final || Screen == EMobaScreen::Choix || Screen == EMobaScreen::Final; Fade = bPlein ? 1.f : 0.35f;
	if (Moba::Essai()) { UE_LOG(LogMoba, Display, TEXT("ECRAN %d"), (int32)Sc); }
	Avant = Screen; Screen = Sc; EcranT = 0; MenuSort = -1; bPages = bRunes = false; VoirHero = AchatH = -1; Champ = 0; FicheTip = 0; FiltreH = -1; bMien = false; Eases.Remove(Key(1400));
}
void AMobaHUD::DebutChoix()
{
	if (Moi().Carte != Moba::CarteIci() && !Moba::Essai()) { bDirectChoix = true; Moba::OuvreCarte(this, Moi().Carte); return; }
	// Un monde ou l'on a deja vecu : on y retourne tel qu'on l'a quitte
	if (G && G->Terres) { if (const FMobaHabitant* B = G->Terres->ParId(Moba::MonIdentite()); B && B->Hero >= 0 && Moba::Heroes().IsValidIndex(B->Hero)) { Picked = B->Hero; Screen = EMobaScreen::Choix; G->StartMatch(Picked); return; } }
	Picked = -1; bVerrou = false; ChoixT = 60; FiltreRole = -1; Textes[1].Empty(); Defils.Remove(48); for (int32 i = 0; i < 4; ++i) { Allie[i] = -1; AllieT[i] = 5 + i * 4 + FMath::FRandRange(0.f, 5.f); }
	if (AuHasard())      // tout le monde est tire au sort ; deux relances, et un banc commun
	{
		TArray<int32> L; for (int32 h = 0; h < Moba::Heroes().Num(); ++h) { L.Add(h); } auto Pioche = [&L]() { const int32 k = FMath::RandRange(0, L.Num() - 1), H = L[k]; L.RemoveAtSwap(k); return H; };
		Picked = Pioche(); for (int32 i = 0; i < NbAllies(); ++i) { Allie[i] = Pioche(); } Banc.Reset(); Relances = 2; ChoixT = 45;
	}
	Go(EMobaScreen::Choix); Son(TEXT("U_tour"), 0.35f);
}
int32 AMobaHUD::NbAllies() const { return MaCarte().Equipe - 1; }
int32 AMobaHUD::Pris(int32 Hero) const { if (bCentre) { return PrisCentre(Hero); } for (int32 i = 0; i < NbAllies(); ++i) { if (Allie[i] == Hero) { return i; } } return -1; }
bool AMobaHUD::AlliesPrets() const { if (bLigne) { for (int32 i = 0; i < 4; ++i) { const FMobaSalon::FSiege* X = SiegeAllie(i); if (X && X->Num >= 0 && X->bLa && !X->bVerrou) { return false; } } return true; } for (int32 i = 0; i < NbAllies(); ++i) { if (Allie[i] < 0) { return false; } } return true; }
void AMobaHUD::Verrouille()
{
	if (bCentre) { VerrouCentre(); return; } if (bVerrou || Picked < 0 || Pris(Picked) >= 0) { return; } if (bLigne) { UMobaEnLigne::Get(this)->Verrouille(); }
	bVerrou = true; Moi().Hero = Picked; Moi().Sauve(); Son(TEXT("U_verrou"), 0.7f); if (!Moba::Heroes()[Picked].bMod) { MobaSon::Parle(this, Moba::Heroes()[Picked].Corps(Picked), TEXT("choix"), 0.7f); } ChoixT = FMath::Min(ChoixT, 14.f); for (float& T : AllieT) { T = FMath::Min(T, FMath::FRandRange(0.4f, 1.2f)); }
}
bool AMobaHUD::Back()
{
	if (ListeO >= 0) { ListeO = -1; return true; } if (bInvite) { bInvite = false; return true; } if (!bSettings && (bSortie || bCompteOuvert || MenuAmi || bInvite || MenuPoste >= 0 || bFils)) { if (bSortie || bCompteOuvert || MenuAmi || bInvite) { bSortie = bCompteOuvert = bInvite = false; MenuAmi = 0; } else if (MenuPoste >= 0) { MenuPoste = -1; } else { bFils = false; } return true; }
	if (bSettings) { OuvreReglages(false); return true; }
	if (bAskLeave) { bAskLeave = false; return true; }
	if (!G || G->Phase != EMobaPhase::Select) { return false; }
	if (G->Loading()) { return true; } if (bPorte) { if (OngPorte == 2) { OngPorte = 0; } else { OuvreReglages(true); } return true; }
	if (AchatH >= 0) { AchatH = -1; return true; } if (bAtelier) { bAtelier = false; return true; } if (bRunes) { bRunes = false; MobaPages::Sauve(); return true; } if (MenuSort >= 0 || bPages) { MenuSort = -1; bPages = false; return true; } if (VoirHero >= 0) { VoirHero = -1; return true; }
	switch (Screen)
	{
	case EMobaScreen::Accueil: OuvreReglages(true); break;
	case EMobaScreen::Salon: case EMobaScreen::Mondes: Go(EMobaScreen::Mode); break;
	case EMobaScreen::File: case EMobaScreen::Trouvee: Go(EMobaScreen::Salon); break; case EMobaScreen::Groupe: OuvreReglages(true); break;
	case EMobaScreen::Choix: case EMobaScreen::Final: OuvreReglages(true); break; case EMobaScreen::Vue: Go(Avant == EMobaScreen::Vue ? EMobaScreen::Accueil : Avant); break;
	default: Go(EMobaScreen::Accueil); break;
	}
	return true;
}
void AMobaHUD::Confirm()
{
	if (!G || bSettings) { return; }
	if (G->Phase == EMobaPhase::Ended) { if (!bFin) { bFin = true; } return; }
	if (G->Phase != EMobaPhase::Select || G->Loading() || AchatH >= 0 || bRunes) { return; } if (bPorte) { if (Co() && !Co()->CodeSecours.IsEmpty()) { return; } EntrePorte(); return; }
	if (UMobaCentral* C = Co(); C && (C->Appel.Id || bCentre || Screen == EMobaScreen::Lobby || Ouverture() || AReprendre() || bBilan)) { if (C->Appel.Id) { if (!C->Appel.bMoi) { ClicJouer(EAct::JoAccepte, 0, false); } } else if (bCentre) { Champ = 27; EcritDepuis = GFrameCounter; } else if (bBilan) { ClicProfil(EAct::BiFerme, 0, false); } else if (Screen == EMobaScreen::Lobby && C->Groupe.M.Num() > 1) { Champ = 24; EcritDepuis = GFrameCounter; } return; }
	switch (Screen)
	{
	case EMobaScreen::Accueil: Go(EMobaScreen::Mode); break; case EMobaScreen::Mode: if (!ClicJouer(EAct::Valide, 0, false)) { ClicClient(EAct::Valide, 0, false); } break; case EMobaScreen::Mondes: ClicMondes(EAct::MdJoue, 0); break; case EMobaScreen::Salon: Go(EMobaScreen::File); break;
	case EMobaScreen::Trouvee: DebutChoix(); break; case EMobaScreen::Choix: Verrouille(); break; default: break;
	}
}
void AMobaHUD::Step(int32 D)
{
	if (!G || bSettings || G->Phase != EMobaPhase::Select || G->Loading()) { return; } const int32 N = Moba::Heroes().Num();
	if (bCentre || bPorte || (Screen == EMobaScreen::Choix && (AuHasard() || bLigne))) { return; }
	if (Screen == EMobaScreen::Choix && !bVerrou) { for (int32 k = 0; k < N; ++k) { Picked = (FMath::Max(Picked, 0) + D + N) % N; if (Pris(Picked) < 0) { break; } } Son(TEXT("U_choisi"), 0.4f); }
	else if (Screen == EMobaScreen::Accueil) { Vedette = (Vedette + D + N + 1) % (N + 1); VedetteT = 0; Son(TEXT("S_Click"), 0.3f); }
}
void AMobaHUD::Auto(const FString& N)
{
	auto Va = [this](EMobaScreen Sc) { if (G && G->Phase == EMobaPhase::Select) { Go(Sc); } Fade = 0; };
	auto Nb = [&N](const TCHAR* P) { return FCString::Atoi(*N.Mid(FCString::Strlen(P))); };
	if (PC) { PC->bForceTarget = N == TEXT("cible"); }
	bInvite = bSortie = bCompteOuvert = bFils = false; MenuAmi = 0; bSettings = false; if (N.StartsWith(TEXT("settings"))) { RegPage = FMath::Clamp(Nb(TEXT("settings")), 0, 5); bSettings = true; } else if (N == TEXT("pause")) { bSettings = true; }
	if (N == TEXT("shop")) { ShopOng = 0; } else if (N == TEXT("shopall")) { ShopOng = 1; }
	if (N == TEXT("title") || N == TEXT("accueil")) { Vedette = 0; Va(EMobaScreen::Accueil); } else if (N.StartsWith(TEXT("vedette"))) { Vedette = Nb(TEXT("vedette")); VedetteT = 0; Va(EMobaScreen::Accueil); }
	else if (N == TEXT("mode")) { Va(EMobaScreen::Mode); } else if (N == TEXT("salon")) { Va(EMobaScreen::Salon); } else if (N == TEXT("file")) { Va(EMobaScreen::File); } else if (N == TEXT("trouvee")) { Va(EMobaScreen::Trouvee); } else if (N == TEXT("ligne") || N == TEXT("ligneprivee")) { bOuvrePrivee = N != TEXT("ligne"); Va(EMobaScreen::EnLigne); } else if (N == TEXT("mods")) { Va(EMobaScreen::Mods); } else if (N == TEXT("mondes")) { RelisMondes(); Va(EMobaScreen::Mondes); }
	else if (N.StartsWith(TEXT("pick")) && G && G->Phase == EMobaPhase::Select) { if (Screen != EMobaScreen::Choix) { DebutChoix(); } Picked = FMath::Clamp(Nb(TEXT("pick")), -1, Moba::Heroes().Num() - 1); Allie[0] = Picked == 1 ? 2 : 1; Fade = 0; }
	else if (N.StartsWith(TEXT("final"))) { Picked = FMath::Clamp(Nb(TEXT("final")), 0, Moba::Heroes().Num() - 1); bVerrou = true; Allie[0] = Picked == 1 ? 2 : 1; Allie[1] = Picked == 3 ? 4 : 3; Allie[2] = Picked == 6 ? 7 : 6; Allie[3] = Picked == 8 ? 9 : 8; ChoixT = 11; Va(EMobaScreen::Final); }
	else if (N == TEXT("runes")) { if (Picked < 0) { Picked = 0; } if (Screen != EMobaScreen::Choix) { DebutChoix(); Picked = 0; } bRunes = true; Fade = 0; }
	else if (N == TEXT("sorts")) { if (Screen != EMobaScreen::Choix) { DebutChoix(); } Picked = 0; MenuSort = 0; Fade = 0; }
	else if (N == TEXT("lobby")) { if (UMobaCentral* C = Co()) { C->OuvreGroupe(Moi().Carte == 1 ? TEXT("val_classee") : TEXT("bois_classee")); } Va(EMobaScreen::Lobby); } else if (N.StartsWith(TEXT("type"))) { Va(EMobaScreen::Mode); ClicJouer(EAct::JoType, Nb(TEXT("type")), false); } else if (N == TEXT("classement")) { Va(EMobaScreen::Classement); } else if (N == TEXT("fils")) { if (UMobaCentral* C = Co(); C && C->Amis.Num()) { int64 Q = C->Amis[0].Id; for (const auto& X : C->NonLus) { if (X.Value > 0) { Q = X.Key; } } OuvreFil(Q); } } else if (N == TEXT("vue")) { if (UMobaCentral* C = Co(); C && C->Amis.Num()) { C->Voir(C->Amis[0].Id); Va(EMobaScreen::Vue); } } else if (N == TEXT("menuami")) { if (UMobaCentral* C = Co(); C && C->Amis.Num()) { OuvreMenu(C->Amis[0].Id, C->Amis[0].Pseudo); MenuP = FVector2D(SW - 40, 300); } } else if (N == TEXT("compte")) { ClicCompte(EAct::CoOuvre, 0); } else if (N == TEXT("sortie")) { bSortie = true; } else if (N == TEXT("inviter")) { bInvite = true; }
	else if (N == TEXT("profil")) { Va(EMobaScreen::Profil); } else if (N == TEXT("magasin")) { Va(EMobaScreen::Magasin); } else if (N == TEXT("achat")) { Va(EMobaScreen::Magasin); AchatH = 0; AchatC = 1; }
	else if (N == TEXT("collection")) { Ong[0] = 0; Va(EMobaScreen::Collection); } else if (N == TEXT("apparences")) { Ong[0] = 1; Va(EMobaScreen::Collection); } else if (N == TEXT("colrunes")) { Ong[0] = 2; Va(EMobaScreen::Collection); } else if (N == TEXT("colsorts")) { Ong[0] = 3; Va(EMobaScreen::Collection); } else if (N == TEXT("icones")) { Ong[0] = 4; Va(EMobaScreen::Collection); }
	else if (N.StartsWith(TEXT("voir"))) { Ong[0] = 0; Va(EMobaScreen::Collection); VoirHero = FMath::Clamp(Nb(TEXT("voir")), 0, Moba::Heroes().Num() - 1); Ong[2] = N.EndsWith(TEXT("_1")) ? 1 : (N.EndsWith(TEXT("_2")) ? 2 : 0); }
	else if (N == TEXT("load") && G) { G->bHoldLoad = true; G->StartMatch(FMath::Max(0, Picked)); }
	else if (N == TEXT("bilan")) { bFin = true; if (G && G->Phase == EMobaPhase::Select && Co() && Co()->Bilan.Partie) { bBilan = true; } } else if (N == TEXT("gains")) { bFin = bHonneurFini = true; }
	else if (N.StartsWith(TEXT("porte"))) { if (UMobaCentral* C = Co()) { const int32 P = Nb(TEXT("porte")); bPorte = true; OngPorte = FMath::Clamp(P, 0, 2); Champ = 0; Textes[15] = TEXT("brume.des.bois"); Textes[16] = P == 1 ? TEXT("Brume") : TEXT(""); Textes[17] = Textes[18] = P ? TEXT("essaiessai") : TEXT(""); C->CodeSecours = P == 3 ? TEXT("7K4M-Q2XD-9HTR-WB6P") : TEXT(""); } }
	else if (N == TEXT("atelier")) { bAtelier = true; }
	else if (N.StartsWith(TEXT("carte"))) { Moi().Carte = FMath::Clamp(Nb(TEXT("carte")), 0, Moba::Cartes().Num() - 1); if (Moba::Essai()) { Moi().OrNuee = 1840; for (int32 i = 0; i < 15; ++i) { Moi().Atelier[i] = i * 3 % 5; } Moi().NueeG[0] = 2; Moi().NueeT[1] = 512; } TailleSolo(); }
	// tipX_Y : fait comme si la souris survolait ce point (en pixels), pour controler les bulles d'aide.
	FString TX, TY; TestMouse = N.StartsWith(TEXT("tip")) && N.Mid(3).Split(TEXT("_"), &TX, &TY) ? FVector2D(FCString::Atof(*TX), FCString::Atof(*TY)) : FVector2D(-1, -1);
}
bool AMobaHUD::ClicClient(EAct Act, int32 Arg, bool bRight)
{
	if (ClicMods(Act, Arg) || ClicNuee(Act, Arg) || ClicLigne(Act, Arg, bRight)) { return true; } const int32 N = Moba::Heroes().Num(); FMobaProfil& M = Moi();
	// Page conseillee : la premiere retouche en fait une copie
	auto PageLibre = [this, &M]() -> FMobaPage& { TArray<FMobaPage>& L = MobaPages::Toutes(); if (MobaPages::Active() == 0) { FMobaPage P = MobaPages::Conseil(Picked >= 0 ? Picked : M.Hero); P.Nom = FString::Printf(TEXT("Page %d"), L.Num()); if (L.Num() <= 12) { L.Add(P); MobaPages::Active() = L.Num() - 1; } } return MobaPages::Toutes()[FMath::Max(1, MobaPages::Active())]; };
	switch (Act)
	{
	case EAct::Nav: { const EMobaScreen Sc = (EMobaScreen)Arg; if (Sc != Screen || VoirHero >= 0) { Son(); } Go(Sc); return true; }
	case EAct::Quit: UKismetSystemLibrary::QuitGame(this, PC, EQuitPreference::Quit, false); return true;
	case EAct::Carte: M.Carte = FMath::Clamp(Arg, 0, Moba::Cartes().Num() - 1); M.Sauve(); Son(); return true;
	case EAct::GrTaille: M.Taille = FMath::Clamp(Arg, 1, 5); M.Sauve(); TailleSolo(); Son(); return true;
	case EAct::Relance: if (Relances > 0 && !bVerrou) { --Relances; Banc.AddUnique(Picked); TArray<int32> L; for (int32 i = 0; i < N; ++i) { if (Pris(i) < 0 && !Banc.Contains(i)) { L.Add(i); } } Picked = L[FMath::RandRange(0, L.Num() - 1)]; Son(TEXT("S_Buff"), 0.5f); } return true;
	case EAct::Banc: if (Banc.IsValidIndex(Arg) && !bVerrou) { Swap(Banc[Arg], Picked); Son(); } return true;
	case EAct::Diff: M.Difficulte = Arg; M.Sauve(); Son(); return true;
	case EAct::Valide: if (MaCarte().Regle == EMobaRegle::Terres) { RelisMondes(); Go(EMobaScreen::Mondes); } else { Go(EMobaScreen::Salon); } Son(); return true;
	case EAct::Poste: M.Poste = Arg; M.Sauve(); Son(); return true;
	case EAct::Cherche: Go(EMobaScreen::File); Son(TEXT("S_Buff"), 0.4f); return true;
	case EAct::Annule: case EAct::Refuse: Go(EMobaScreen::Salon); Son(); return true;
	case EAct::Accepte: DebutChoix(); return true;
	case EAct::PickHero:
	{
		if (bVerrou || AuHasard()) { return true; } int32 H = Arg; if (H == 999) { TArray<int32> L; for (int32 i = 0; i < N; ++i) { if (Pris(i) < 0 && i != Picked) { L.Add(i); } } H = L[FMath::RandRange(0, L.Num() - 1)]; }
		if (Pris(H) < 0) { Picked = H; FicheTip = 0; Son(); } return true;
	}
	case EAct::Verrou: Verrouille(); return true;
	case EAct::Filtre: FiltreRole = FiltreRole == Arg ? -1 : (Arg == 0 ? -1 : Arg); Son(TEXT("S_Click"), 0.3f); return true;
	case EAct::SortMenu: MenuSort = MenuSort == Arg ? -1 : Arg; bPages = false; Son(); return true;
	case EAct::SortPick: if (MenuSort >= 0) { if (M.Sorts[1 - MenuSort] == Arg) { M.Sorts[1 - MenuSort] = M.Sorts[MenuSort]; } M.Sorts[MenuSort] = Arg; M.Sauve(); } MenuSort = -1; Son(); return true;
	case EAct::PageMenu: bPages = !bPages; MenuSort = -1; Son(); return true;
	case EAct::PagePick: MobaPages::Active() = FMath::Clamp(Arg, 0, MobaPages::Toutes().Num() - 1); MobaPages::Sauve(); bPages = false; RuneVue = -1; Son(); return true;
	case EAct::PageEdit: bRunes = true; bPages = false; MenuSort = -1; RuneVue = -1; Son(); return true;
	case EAct::RuneVoie: { FMobaPage& P = PageLibre(); P.Voie(Arg >= 10, Arg % 10); RuneVue = -1; MobaPages::Sauve(); Son(); return true; }
	case EAct::Rune: { FMobaPage& P = PageLibre(); P.Prend(Arg >= 100, Arg % 100); RuneVue = Moba::Ix(Arg >= 100 ? P.V2 : P.V1, Arg % 100); MobaPages::Sauve(); Son(); return true; }
	case EAct::RuneFrag: { FMobaPage& P = PageLibre(); P.F[Arg / 3] = Arg % 3; MobaPages::Sauve(); Son(); return true; }
	case EAct::RuneNouv: { TArray<FMobaPage>& L = MobaPages::Toutes(); if (L.Num() <= 12) { FMobaPage P = MobaPages::Pour(Picked >= 0 ? Picked : M.Hero); P.Nom = FString::Printf(TEXT("Page %d"), L.Num()); L.Add(P); MobaPages::Active() = L.Num() - 1; MobaPages::Sauve(); } bPages = false; Son(); return true; }
	case EAct::RuneSuppr: { TArray<FMobaPage>& L = MobaPages::Toutes(); const int32 P = MobaPages::Active(); if (P > 0) { L.RemoveAt(P); MobaPages::Active() = FMath::Min(P, L.Num() - 1); MobaPages::Sauve(); } Son(); return true; }
	case EAct::RuneFerme: bRunes = false; MobaPages::Sauve(); Son(); return true;
	case EAct::ChromaPick: { const int32 H = VoirHero >= 0 ? VoirHero : Picked; if (H >= 0) { if (M.ATenue(H, Arg)) { M.Chroma[H] = Arg; M.Sauve(); Son(); } else { AchatH = H; AchatC = Arg; Son(); } } return true; }
	case EAct::Pret: if (Screen == EMobaScreen::Final) { ChoixT = 0; Son(TEXT("S_Buff"), 0.5f); } return true;
	case EAct::Onglet: Ong[Arg / 10] = Arg % 10; if (Arg < 20) { EcranT = 0; VoirHero = -1; } Son(); return true;
	case EAct::Voir: if (Arg >= 0 && Screen != EMobaScreen::Collection) { Ong[0] = 0; Go(EMobaScreen::Collection); } if (Arg >= 0 && VoirHero < 0) { Ong[2] = 0; } VoirHero = Arg; Defils.Remove(46); Defils.Remove(47); Son(); return true;
	case EAct::FiltreHero: FiltreH = Arg; Son(); return true;
	case EAct::Mien: bMien = !bMien; Son(); return true;
	case EAct::Achat: if (Arg >= 1000) { AchatH = 100; AchatC = Arg - 1000; } else { AchatH = Arg / 10; AchatC = Arg % 10; } Son(); return true;
	case EAct::AchatNon: AchatH = -1; Son(); return true;
	case EAct::AchatOk: if (AchatH == 100 ? M.AcheteIcone(AchatC) : (AchatH >= 0 && M.AcheteTenue(AchatH, AchatC))) { Son(TEXT("S_Gold"), 0.7f); } AchatH = -1; return true;
	case EAct::Icone: if (M.AIcone(Arg)) { M.Icone = Arg; M.Sauve(); if (UMobaCentral* Ce = UMobaCentral::Moi()) { Ce->Dit(FMobaEnvoi(TEXT("icone")).N(TEXT("icone"), Arg)); } Son(); } else { AchatH = 100; AchatC = Arg; Son(); } return true;
	case EAct::Suite: if (G->Phase == EMobaPhase::Ended) { bFin = true; } else { Vedette = Arg; VedetteT = 0; } Son(); return true;
	case EAct::Replay: Son(); G->Restart(true); return true;
	default: return false;
	}
}

// ================================================================= Pieces communes
/** Grande carte verticale d'un champion, son nom dans le bandeau du bas. */
void AMobaHUD::CarteHero(int32 H, int32 Chroma, float X, float Y, float W, const FString& Nom, const FString& Sous, float On, float Lum)
{
	const float K = W / 340, HH = 600 * K; const FLinearColor C(Lum, Lum, Lum, 1); Rect(X + 10 * K, Y + 10 * K, W - 20 * K, HH - 20 * K, Encre);
	Remplit(Im(TEXT("K"), H), Chroma, X + 12 * K, Y + 12 * K, 316 * K, 492 * K, C, 432.f / 704, 0.5f, 0.40f, 1 + 0.05f * On);
	Tex(TEXT("T_UI_CCharge"), X, Y, W, HH, FLinearColor(FMath::Lerp(Lum, 1.f, 0.5f), FMath::Lerp(Lum, 1.f, 0.5f), FMath::Lerp(Lum, 1.f, 0.5f), 1)); if (On > 0) { Tex(TEXT("T_UI_CChargeS"), X, Y, W, HH, FLinearColor(1, 1, 1, On)); }
	const float CY = Y + 545 * K; if (Sous.IsEmpty()) { Tient(Nom, X + W / 2, CY, W - 44 * K, 34 * K, FMath::Lerp(Bone, GoldHi, On), 1, Deco); } else { Tient(Nom, X + W / 2, CY - 13 * K, W - 44 * K, 32 * K, FMath::Lerp(Bone, GoldHi, On), 1, Deco); Tient(Sous, X + W / 2, CY + 20 * K, W - 44 * K, FMath::Max(12.f, 17 * K), Mist, 1); }
}
/** Ombre large et douce sous un texte pose sur une illustration. */
void AMobaHUD::Halo(float CX, float CY, float W, float H, float V) { for (int32 i = 0; i < 2; ++i) { Tex(TEXT("T_UI_Glow"), CX - W / 2, CY - H / 2, W, H, FLinearColor(0, 0.001f, 0.003f, V)); } }
/** Onglets de page, soulignes d'or. */
float AMobaHUD::Sous(const TArray<const TCHAR*>& L, int32 Page, float X, float CY)
{
	for (int32 i = 0; i < L.Num(); ++i)
	{
		const float W = Measure(L[i], 21, Deco).X; const bool bS = Ong[Page] == i; const float E = Ease(Key(1410 + Page, i), bS ? 1 : (Over(X - 14, CY - 24, W + 28, 48) ? 0.6f : 0));
		Text(L[i], X, CY, 21, FMath::Lerp(Mist, GoldHi, E), 0, Deco, true); if (bS) { Rect(X - 2, CY + 22, W + 4, 2, GoldHi); Tex(TEXT("T_UI_Glow"), X - 20, CY + 8, W + 40, 30, A(Gold, 0.35f)); } Click(X - 14, CY - 24, W + 28, 48, EAct::Onglet, Page * 10 + i); X += W + 44;
	}
	return X;
}
void AMobaHUD::Essences(int32 N, float X, float CY, float Z, const FLinearColor& C, int32 Align)
{
	FString T = FString::FromInt(N); for (int32 k = T.Len() - 3; k > 0; k -= 3) { T.InsertAt(k, TEXT(' ')); } const float W = Measure(T, Z, Bold).X + Z * 1.55f; if (Align) { X -= Align == 1 ? W / 2 : W; } Tex(TEXT("T_UI_CEssence"), X, CY - Z * 0.68f, Z * 1.36f, Z * 1.36f, FLinearColor::White); Text(T, X + Z * 1.55f, CY, Z, C, 0, Bold, true);
}
/** Icone du joueur dans l'anneau de son niveau. */
/** Icone de joueur : les emblemes de runes, dessines sur fond transparent, recoivent un fond a la couleur de leur voie. */
void AMobaHUD::RondIcone(int32 I, float CX, float CY, float R, const FLinearColor& C, float Uv)
{
	if (I >= FMobaProfil::NbHeros && I < FMobaProfil::NbHeros + 5) { const FLinearColor V = Moba::Voies()[I - FMobaProfil::NbHeros].C; Tex(TEXT("T_UI_Disc"), CX - R, CY - R, 2 * R, 2 * R, FLinearColor(V.R * 0.10f * C.R, V.G * 0.10f * C.G, V.B * 0.10f * C.B, C.A)); RondImage(FMobaProfil::ImageIcone(I), CX, CY, R * 0.90f, C); return; }
	RondImage(FMobaProfil::ImageIcone(I), CX, CY, R, C, Uv);
}
void AMobaHUD::IconeJoueur(int32 I, int32 Niv, float CX, float CY, float R, bool bAnneau)
{
	RondIcone(I, CX, CY, R, FLinearColor::White, I >= 6 && I < 11 ? 1.f : 1.06f); if (!bAnneau) { return; }
	const float Z = R * 160 / 58; Tex(TEXT("T_UI_CNiveau"), CX - Z / 2, CY - Z / 2, Z, Z, FLinearColor::White); if (Niv > 0) { Text(FString::FromInt(Niv), CX, CY + Z * 0.41f, FMath::Max(11.f, Z * 0.115f), GoldHi, 1, Bold, true); }
}
/** Barre du haut, commune a toutes les pages hors partie. */
void AMobaHUD::Barre()
{
	const FMobaProfil& M = Moi(); const bool bJeu = Screen == EMobaScreen::Mode || Screen == EMobaScreen::Salon || Screen == EMobaScreen::File || Screen == EMobaScreen::Trouvee || Screen == EMobaScreen::Groupe || Screen == EMobaScreen::Lobby; const float H = 86; const UMobaCentral* Ce = Co(); const bool bGr = Ce && Ce->Groupe.Id && !bLigne, bCh = bGr && Ce->Cherche.bEn;
	Tex(TEXT("T_UI_FadeV"), 0, H, SW, 46, FLinearColor(0, 0, 0, 0.55f), 0, 1, 1, 0); Rect(0, 0, SW, H, A(Encre, 0.975f)); Rect(0, H, SW, 1, Hex(0x8A6F3C, 0.75f));
	const float BW = 306, BH = BW * 128 / 460, BY = (H - BH) / 2; const float E = Ease(Key(1401), Over(14, BY, BW, BH) || bJeu ? 1 : 0); Tex(TEXT("T_UI_CJouer"), 14, BY, BW, BH, FLinearColor::White); if (E > 0) { Tex(TEXT("T_UI_CJouerS"), 14, BY, BW, BH, FLinearColor(1, 1, 1, E)); }
	if (bCh) { Text(TEXT("Recherche"), 14 + BW * 0.60f, H / 2 - 13, 15, Mist, 1, Body, true); Text(Clock((float)(FPlatformTime::Seconds() - Ce->Cherche.Depuis)), 14 + BW * 0.60f, H / 2 + 9, 25, Teal, 1, Bold, true); } else Text(Screen == EMobaScreen::Salon || Screen == EMobaScreen::File || bLigne || bGr ? TEXT("Groupe") : TEXT("Jouer"), 14 + BW * 0.60f, H / 2, 27, FMath::Lerp(GoldHi, FLinearColor(1, 0.98f, 0.90f), E), 1, Deco, true); Click(14, BY, BW, BH, EAct::Nav, (int32)(bJeu && Screen != EMobaScreen::Mode && Screen != EMobaScreen::Lobby ? EMobaScreen::Salon : EMobaScreen::Mode));
	auto Marque = [&](float CX, float W, float On) { if (On > 0) { Tex(TEXT("T_UI_Glow"), CX - W * 0.7f, H - 40, W * 1.4f, 60, A(Gold, 0.38f * On)); Rect(CX - W / 2, H - 2, W, 3, A(GoldHi, On)); } };
	if (Ce) { const TCHAR* On[4] = { TEXT("Accueil"), TEXT("Classement"), TEXT("Serveurs"), TEXT("Mods") }; const EMobaScreen Os[4] = { EMobaScreen::Accueil, EMobaScreen::Classement, EMobaScreen::EnLigne, EMobaScreen::Mods }; const bool bSe = SW < 1750; float TX = bSe ? 346 : 368; for (int32 i = 0; i < 4; ++i) { const float W = Measure(On[i], bSe ? 21.f : 23.f, Deco).X; const bool bS = Screen == Os[i] || (i == 2 && Screen == EMobaScreen::Groupe); const float O = Ease(Key(1420, i), bS ? 1 : (Over(TX - 14, 0, W + 28, H) ? 0.6f : 0)); Marque(TX + W / 2, W + 20, bS ? 1 : 0); Text(On[i], TX, H / 2, bSe ? 21 : 23, FMath::Lerp(Bone, GoldHi, O), 0, Deco, true); Click(TX - 14, 0, W + 28, H, EAct::Nav, (int32)Os[i]); TX += W + (bSe ? 28 : 44); } }
	else { const TCHAR* On[3] = { TEXT("Accueil"), TEXT("En ligne"), TEXT("Mods") }; const EMobaScreen Os[3] = { EMobaScreen::Accueil, EMobaScreen::EnLigne, EMobaScreen::Mods }; float TX = 372; for (int32 i = 0; i < 3; ++i) { const float W = Measure(On[i], 23, Deco).X; const bool bS = Screen == Os[i] || (i == 1 && Screen == EMobaScreen::Groupe); const float O = Ease(i ? Key(1403 + i) : Key(1402), bS ? 1 : (Over(TX - 16, 0, W + 32, H) ? 0.6f : 0)); Marque(TX + W / 2, W + 20, bS ? 1 : 0); Text(On[i], TX, H / 2, 23, FMath::Lerp(Bone, GoldHi, O), 0, Deco, true); Click(TX - 16, 0, W + 32, H, EAct::Nav, (int32)Os[i]); TX += W + 48; } }
	// A droite : pages, essence, joueur, reglages, quitter
	Signe(TEXT("Close"), SW - 32, H / 2, 20, EAct::Quit, 0); Signe(TEXT("Rouage"), SW - 78, H / 2, 25, EAct::Settings, 0); Rect(SW - 108, 20, 1, H - 40, Hex(0x6B5630, 0.7f));
	const float PX = SW - 330; const bool bP = Over(PX - 34, 4, 250, H - 8); IconeJoueur(M.Icone, M.Niveau, PX, H / 2 - 3, 25); Tient(MobaLangue::Nom(M.Nom), PX + 46, H / 2 - 11, 160, 19, bP ? GoldHi : Ivory, 0, Bold); Text(FString::Printf(TEXT("Niveau %d"), M.Niveau), PX + 46, H / 2 + 13, 14, Mist, 0, Body, true); Click(PX - 34, 4, 250, H - 8, EAct::Nav, (int32)EMobaScreen::Profil);
	Rect(PX - 58, 20, 1, H - 40, Hex(0x6B5630, 0.7f)); Essences(M.Essence, PX - 78, H / 2, 18, Ivory, 2);
	const TCHAR* Sg[3] = { TEXT("Profil"), TEXT("Livre"), TEXT("Pieces") }; const TCHAR* Nm[3] = { TEXT("Profil"), TEXT("Collection"), TEXT("Magasin") }; const EMobaScreen Sc[3] = { EMobaScreen::Profil, EMobaScreen::Collection, EMobaScreen::Magasin };
	for (int32 i = 0; i < 3; ++i) { const float CX = PX - 420 + i * 66; const bool bS = Screen == Sc[i], bO = Over(CX - 32, 0, 64, H); Marque(CX, 50, bS ? 1 : 0); Glyph(Sg[i], CX, H / 2 - (bO ? 8 : 0), 28, FMath::Lerp(Hex(0xA89C7C), GoldHi, Ease(Key(1403, i), bS || bO ? 1 : 0))); if (bO) { Text(Nm[i], CX, H / 2 + 20, 13, GoldHi, 1, Body, true); } Click(CX - 32, 0, 64, H, EAct::Nav, (int32)Sc[i]); }
}

// ================================================================= Pages
void AMobaHUD::DrawClient()
{
	const float Dt = FMath::Min(0.1f, (float)FApp::GetDeltaTime()); EcranT += Dt; Rect(0, 0, SW, SH, FLinearColor::Black);
	const bool bPleine = Screen == EMobaScreen::Choix || Screen == EMobaScreen::Final; const float Entre = Ease(Key(1400), 1, 7); UMobaCentral* Ce = Co(); if (Ouverture()) { DrawOuverture(); DrawAvis(); return; }
	// Le bandeau des amis prend la droite : les pages se dessinent dans ce qui reste
	const bool bAmis = Ce && !bPleine; if (bAmis) { Reserve = LargeurSocial * S0; Echelle(FMath::Min(1.f, (Canvas->ClipX / S0 - LargeurSocial) / 1600)); }
	if (AReprendre() && Screen != EMobaScreen::Profil && Screen != EMobaScreen::Vue && Screen != EMobaScreen::Classement && Screen != EMobaScreen::Collection && Screen != EMobaScreen::Magasin && Screen != EMobaScreen::Mods) { DrawReprise(); }
	else switch (Screen)
	{
	case EMobaScreen::Accueil: DrawAccueil(); break; case EMobaScreen::Mode: DrawMode(); break; case EMobaScreen::Salon: case EMobaScreen::File: DrawSalon(); break;
	case EMobaScreen::Trouvee: DrawSalon(); break; case EMobaScreen::Choix: case EMobaScreen::Final: DrawChoix(); break;
	case EMobaScreen::Lobby: DrawLobby(); break; case EMobaScreen::Classement: DrawClassement(); break; case EMobaScreen::Vue: DrawFicheJoueur(false); break; case EMobaScreen::Profil: if (Ce) { DrawFicheJoueur(true); } else { DrawProfil(); } break; case EMobaScreen::Collection: DrawCollection(); break; case EMobaScreen::Magasin: DrawMagasin(); break; case EMobaScreen::EnLigne: DrawServeurs(); break; case EMobaScreen::Groupe: DrawGroupe(); break; case EMobaScreen::Mods: DrawMods(); break; case EMobaScreen::Mondes: DrawMondes(); break;
	}
	if (bAmis) { Reserve = 0; Echelle(1); } if (!bPleine) { Barre(); }
	if (Entre < 1 && !bPleine) { Rect(0, 87, SW, SH - 87, FLinearColor(0, 0, 0, 0.6f * (1 - Entre))); }
	if (Screen == EMobaScreen::File && EcranT > 1.8f) { Go(EMobaScreen::Trouvee); Son(TEXT("U_trouvee"), 0.5f); }
	if (Screen == EMobaScreen::Trouvee) { DrawTrouvee(); if (EcranT > 12) { Go(EMobaScreen::Salon); } }
	if (bAmis) { DrawSocial(); } if (AchatH >= 0) { DrawAchat(); } if (!Ce) { return; }
	if (bInvite) { DrawInvite(); } if (bBilan) { DrawBilan(); } if (bCompteOuvert) { DrawCompte(); } if (bSortie) { DrawSortie(); } if (Ce->Appel.Id) { DrawAppel(); } DrawAvis();
}
void AMobaHUD::DrawAccueil()
{
	const float T = GetWorld()->GetRealTimeSeconds(), B = FMath::Sin(T * 0.35f); const int32 N = Moba::Heroes().Num(); VedetteT += FMath::Min(0.1f, (float)FApp::GetDeltaTime()); if (VedetteT > 11 && !Moba::Essai()) { Vedette = (Vedette + 1) % (N + 1); VedetteT = 0; }
	for (int32 Pass = 0; Pass < 2; ++Pass) { for (int32 v = 0; v <= N; ++v)
	{
		if ((v == Vedette) != (Pass == 1)) { continue; } const float E = Ease(Key(1500, v), v == Vedette ? 1 : 0, 5); if (E <= 0) { continue; } const FLinearColor C(1, 1, 1, E);
		if (v == 0) { Cover(TEXT("T_UI_Accueil"), 1.05f + 0.006f * B, Drift * -22, C); Cover(TEXT("T_UI_Equipe"), 1.05f + 0.004f * FMath::Sin(T * 0.5f + 1), Drift * -48 + FVector2D(0, 6 + 3 * B), C); }
		else { Cover(Im(TEXT("F"), v - 1), 1.05f + 0.03f * (1 - E), Drift * -30, C, Moi().Chroma[v - 1]); }
	} }
	Tex(TEXT("T_UI_FadeH"), 0, 0, SW * 0.60f, SH, A(Encre, 0.94f)); Tex(TEXT("T_UI_FadeV"), 0, SH * 0.66f, SW, SH * 0.34f, A(Encre, 0.95f)); Embers(22, Vedette == 0 ? Hex(0xFFA040) : FMath::Lerp(Moba::Heroes()[Vedette - 1].Accent, Hex(0xFFD9A0), 0.4f), 0.3f, 1);
	const float X = 96, CY = SH * 0.5f - 30;
	if (Vedette == 0)
	{
		const float W = 620, LH = W * 740 / 2200; Tex(TEXT("T_UI_Logo"), X - 26, CY - 250, W, LH, FLinearColor::White); Text(FString::Printf(TEXT("%s  ·  %s"), MaCarte().Nom, MaCarte().Format), X, CY - 26, 21, Gold, 0, Bold, true); Wrap(MaCarte().Texte, X, CY - 8, 500, 20, Bone);
		Button(TEXT("Jouer"), X, CY + 110, 300, 78, EAct::Nav, (int32)EMobaScreen::Mode, true);
	}
	else
	{
		const FMobaHeroDef& D = Moba::Heroes()[Vedette - 1]; Glyph(RolesG[RoleDe(Vedette - 1)], X + 14, CY - 186, 28, Gold); Text(D.Role + TEXT("  ·  ") + D.Origin, X + 42, CY - 186, 20, Gold, 0, Bold, true);
		Text(D.Name, X - 5, CY - 116, 112, Ivory, 0, Deco, true); Text(D.Title, X, CY - 46, 29, Gold, 0, Deco, true); Wrap(D.Story, X, CY - 14, 480, 19, Bone); Button(TEXT("Découvrir"), X, CY + 110, 260, 68, EAct::Voir, Vedette - 1, false);
	}
	const float TW = 168, TH = 94, TY = SH - TH - 42; const int32 Nb = FMath::Min(N + 1, FMath::FloorToInt((SW - 80) / (TW + 12))), Deb = FMath::Clamp(Vedette - Nb / 2, 0, N + 1 - Nb); const float G0 = SW / 2 - (Nb * (TW + 12) - 12) / 2;
	for (int32 v = Deb; v < Deb + Nb; ++v)
	{
		const float TX = G0 + (v - Deb) * (TW + 12); const bool bS = v == Vedette; const float E = Ease(Key(1510, v), bS ? 1 : (Over(TX, TY, TW, TH) ? 0.6f : 0)), L = 0.45f + 0.55f * E, Y = TY - 6 * E;
		if (v == 0) { for (const TCHAR* Couche : { TEXT("T_UI_Accueil"), TEXT("T_UI_Equipe") }) { Remplit(Couche, 0, TX, Y, TW, TH, FLinearColor(L, L, L, 1), 1920.f / 1080, 0.70f, 0.50f, 1.55f); } }		// meme montage que la grande image
		else { Remplit(Im(TEXT("F"), v - 1), Moi().Chroma[v - 1], TX, Y, TW, TH, FLinearColor(L, L, L, 1), 1920.f / 1080, 0.60f, 0.32f, 1.35f); }
		Tex(TEXT("T_UI_FadeV"), TX, Y + TH * 0.4f, TW, TH * 0.6f, FLinearColor(0, 0, 0, 0.9f)); Cadre(TX, Y, TW, TH, FMath::Lerp(Hex(0x4A3E24), GoldHi, E), bS ? 2 : 1); Text(v == 0 ? FString(TEXT("Les cartes")) : Moba::Heroes()[v - 1].Name, TX + 10, Y + TH - 15, 16, FMath::Lerp(Bone, GoldHi, E), 0, Deco, true);
		if (bS) { Rect(TX, Y + TH + 3, TW * FMath::Min(1.f, VedetteT / 11), 2, Gold); } Click(TX, TY, TW, TH, EAct::Suite, v);
	}
}
/** Les quatre cartes, puis le niveau des adversaires. */
void AMobaHUD::DrawMode()
{
	Cover(TEXT("T_UI_Accueil"), 1.06f, Drift * -16, FLinearColor(0.30f, 0.32f, 0.40f, 1)); Tex(TEXT("T_UI_Vignette"), 0, 0, SW, SH, FLinearColor(0, 0, 0, 0.8f)); const float CX = SW / 2, Y0 = SH / 2 - 420;
	Text(TEXT("Choisissez votre carte"), CX, Y0 + 26, 44, GoldHi, 1, Deco, true); Divider(CX, Y0 + 64, 420);
	const TArray<FMobaCarte>& Cs = Moba::Cartes(); const int32 Nt = Cs.Num(), Np = FMath::Min(5, Nt), NPages = FMath::DivideAndRoundUp(Nt, Np); if (PageCarte < 0) { PageCarte = Moi().Carte / Np; } PageCarte = FMath::Clamp(PageCarte, 0, NPages - 1); const int32 De0 = FMath::Min(PageCarte * Np, Nt - Np), N = Np; const float Gap = 26, W = FMath::Min(392.f, (SW - 120 - (N - 1) * Gap) / N), HH = 500, X0 = CX - (N * W + (N - 1) * Gap) / 2, Y = Y0 + 92;
	if (NPages > 1) { if (PageCarte > 0) { RoundButton(TEXT("Chevron"), X0 - 34, Y + HH / 2, 24, EAct::PageCartes, -1); } if (PageCarte < NPages - 1) { RoundButton(TEXT("Chevron"), X0 + N * (W + Gap) - Gap + 34, Y + HH / 2, 24, EAct::PageCartes, 1); } }
	for (int32 i = De0; i < De0 + N; ++i)
	{
		const FMobaCarte& C = Cs[i]; const float X = X0 + (i - De0) * (W + Gap); const bool bS = Moi().Carte == i; const float E = Ease(Key(1525, i), bS ? 1 : (Over(X, Y, W, HH) ? 0.45f : 0), 11), L = 0.60f + 0.40f * E;
		if (E > 0) { Tex(TEXT("T_UI_Glow"), X - 80, Y - 70, W + 160, HH + 140, A(bS ? Teal : Gold, 0.24f * E)); }
		Rect(X, Y, W, HH, Hex(0x070C14)); Remplit(FString::Printf(TEXT("T_UI_Carte%d"), i), 0, X, Y, W, HH, FLinearColor(L, L, L, 1), 800.f / 1024, 0.5f, 0.5f, 1 + 0.04f * E); Tex(TEXT("T_UI_FadeV"), X, Y + HH * 0.42f, W, HH * 0.58f, FLinearColor(0.004f, 0.006f, 0.012f, 0.97f));
		Tient(C.Nom, X + W / 2, Y + HH - 150, W - 36, 29, FMath::Lerp(Bone, GoldHi, E), 1, Deco); Text(C.Format, X + W / 2, Y + HH - 120, 17, Gold, 1, Bold, true); Wrap(C.Texte, X + 22, Y + HH - 101, W - 44, Wrap(C.Texte, 0, 0, W - 44, 15.5f, Bone, false) > 90 ? 13.5f : 15.5f, FMath::Lerp(Mist, Ivory, E), true, 1);
		Cadre(X, Y, W, HH, bS ? Teal : FMath::Lerp(Hex(0x6B5630), GoldHi, E), bS ? 3 : 1); Cadre(X + 6, Y + 6, W - 12, HH - 12, A(bS ? GoldHi : Hex(0x6B5630), 0.55f)); Click(X, Y, W, HH, EAct::Carte, i);
			if (bS && C.Regle == EMobaRegle::Melee && !C.bMod && EnSolo()) { const float BW = (W - 56) / 5; for (int32 k = 1; k <= 5; ++k) { const float BX = X + 20 + (k - 1) * (BW + 4), BY = Y + 20; const bool bT = C.Equipe == k, bO = Over(BX, BY, BW, 34); Rect(BX, BY, BW, 34, A(Encre, 0.94f)); if (bT) { Tex(TEXT("T_UI_FadeV"), BX, BY, BW, 34, A(Teal, 0.34f)); } Cadre(BX, BY, BW, 34, bT ? Teal : (bO ? GoldHi : Hex(0x6B5630)), bT ? 2 : 1); Tient(FString::Printf(TEXT("%d c %d"), k, k), BX + BW / 2, BY + 17, BW - 8, 15, bT || bO ? GoldHi : Bone, 1, Bold); Click(BX, BY, BW, 34, EAct::GrTaille, k); } }
	}
	const bool bTe = MaCarte().Regle == EMobaRegle::Terres; const float DY = Y + HH + 34; if (Co()) { DrawTypes(CX, DY - 4); return; } if (!bTe) { Text(TEXT("Adversaires"), CX, DY + 6, 16, Mist, 1, Body, true); }
	for (int32 i = 0; i < 3 && !bTe; ++i) { const float BW = 230, BX = CX + (i - 1) * (BW + 16) - BW / 2, BY = DY + 24; const bool bS = Moi().Difficulte == i, bO = Over(BX, BY, BW, 50); Rect(BX, BY, BW, 50, A(Encre, 0.92f)); if (bS) { Tex(TEXT("T_UI_FadeV"), BX, BY, BW, 50, A(Teal, 0.30f)); } Cadre(BX, BY, BW, 50, bS ? Teal : (bO ? GoldHi : Hex(0x6B5630)), bS ? 2 : 1); Text(Niveaux[i], BX + BW / 2, BY + 25, 20, bS || bO ? GoldHi : Bone, 1, Deco, true); Click(BX, BY, BW, 50, EAct::Diff, i); }
	if (!bTe) { static const TCHAR* Du[3] = { TEXT("Des duos calmes, pour apprendre les manches."), TEXT("Des duos qui se battent et se relèvent."), TEXT("Des duos rapides, qui punissent chaque erreur.") }; static const TCHAR* Nu[3] = { TEXT("Une foule clairsemée, pour apprendre."), TEXT("Une foule dense, qui rapporte plus d’or."), TEXT("Une foule sans pitié, qui rapporte plus du double.") }; const EMobaRegle Rg = MaCarte().Regle; Text((Rg == EMobaRegle::Arene ? Du : Rg == EMobaRegle::Nuee ? Nu : NiveauxT)[Moi().Difficulte], CX, DY + 96, 16.5f, Bone, 1, Body, true); } Button(bTe ? TEXT("Choisir un monde") : TEXT("Confirmer"), CX - 170, DY + (bTe ? 48 : 118), 340, 76, EAct::Valide, 0, true);
}
void AMobaHUD::DrawSalon()
{
	const FMobaProfil& M = Moi(); const bool bCherche = Screen != EMobaScreen::Salon; const float CX = SW / 2, Y0 = SH / 2 - 540;
	Cover(TEXT("T_UI_Accueil"), 1.06f, Drift * -16, FLinearColor(0.44f, 0.45f, 0.54f, 1)); Tex(TEXT("T_UI_Vignette"), 0, 0, SW, SH, FLinearColor(0, 0, 0, 0.75f)); Embers(14, Hex(0x7FD8E8));
	// Mode choisi, en haut a gauche
	Rect(40, 118, 3, 58, Gold); const FMobaCarte& Mc = MaCarte(); const bool bPostes = Mc.Regle == EMobaRegle::Classique, bNu = Mc.Regle == EMobaRegle::Nuee; const int32 Eq = bNu ? 0 : Mc.Equipe; if (bNu) { SalonNuee(bCherche); } Text(Mc.Nom, 58, 134, 25, GoldHi, 0, Deco, true); Text(FString::Printf(TEXT("%s  ·  %s"), Mc.Format, Niveaux[M.Difficulte]), 58, 163, 16.5f, Bone, 0, Body, true); if (!bCherche) { Signe(TEXT("Crayon"), 58 + FMath::Max(Measure(Mc.Nom, 25, Deco).X, 230.f) + 30, 136, 19, EAct::Nav, (int32)EMobaScreen::Mode); }
	for (int32 k = 0; k < Eq; ++k)
	{
		const bool bMoi = k == Eq / 2; const int32 Al1 = k < Eq / 2 ? k : k - 1; const float Q = (bMoi ? 0.86f : 0.72f) * (Eq > 3 ? 0.90f : 1.f), W = 360 * Q, HH = 760 * Q, E = Ease(Key(1530, k), 1, 4.f + k), X = CX - W / 2 + (k - Eq / 2) * (Eq > 3 ? FMath::Min(296.f, (SW - 260) / 5) : 370), Y = Y0 + (bMoi ? 106 : 140) - 40 * (1 - E); Al = E;
		const float HX = X + 180 * Q, HY = Y + 250 * Q, R = 96 * Q; const int32 Po = bMoi ? MonPoste() : PosteAllie(Al1);
		Tex(TEXT("T_UI_Disc"), HX - R, HY - R, 2 * R, 2 * R, Hex(0x0C1622)); if (bMoi) { IconeJoueur(M.Icone, 0, HX, HY, R, false); } else { Glyph(TEXT("Profil"), HX, HY + 4, R * 1.05f, Hex(0x4F6475)); }
		Tex(bMoi ? TEXT("T_UI_CBanniereS") : TEXT("T_UI_CBanniere"), X, Y, W, HH, FLinearColor::White);
		Tient(bMoi ? MobaLangue::Nom(M.Nom) : FString::Printf(TEXT("Allié %d"), Al1 + 1), HX, Y + 424 * Q, W * 0.70f, 33 * Q, bMoi ? GoldHi : Bone, 1, Deco); Text(bMoi ? FString::Printf(TEXT("Niveau %d"), M.Niveau) : FString(TEXT("Joué par l'ordinateur")), HX, Y + 462 * Q, 19 * Q, Mist, 1, Body, true);
		if (bPostes) { Glyph(PosteG[Po], HX, Y + 525 * Q, 46 * Q, bMoi ? GoldHi : Hex(0xA89C7C)); Text(Moba::NomPoste(Po), HX, Y + 570 * Q, 20 * Q, bMoi ? Ivory : Bone, 1, Body, true); } Al = 1;
	}
	const float PY = Y0 + 812;
	if (!bCherche)
	{
		if (!bNu) { Halo(CX, PY + 34, 760, 260, 0.85f); } if (bNu) {} else if (bPostes) { Text(TEXT("Votre poste"), CX, PY - 6, 16, Mist, 1, Body, true); } else { Text(Mc.Regle == EMobaRegle::Melee ? (Mc.Equipe == 1 ? TEXT("Un duel : à vous de choisir votre champion") : TEXT("Votre champion sera tiré au sort")) : Mc.Regle == EMobaRegle::Royale ? TEXT("Chacun pour soi : cinquante combattants, un seul vainqueur") : Mc.Regle == EMobaRegle::Arene ? TEXT("À deux contre sept duos : le dernier fil qui tient l’emporte") : TEXT("Pas de poste : prenez les tours, tenez-les"), CX, PY + 40, 20, Bone, 1, Deco, true); }
		static const int32 Rg3[3] = { 0, 2, 1 }, Rg5[5] = { 0, 2, 3, 1, 4 };
		for (int32 i = 0; bPostes && i < Eq; ++i) { const int32 Po = Eq > 3 ? Rg5[i] : Rg3[i]; const float BX = CX + (i - (Eq - 1) / 2.f) * 96, BY = PY + 48; const bool bS = MonPoste() == Po, bO = Over(BX - 36, BY - 36, 72, 72); Tex(bS ? TEXT("T_UI_CRondS") : TEXT("T_UI_CRond"), BX - 38, BY - 38, 76, 76, FLinearColor::White); Glyph(PosteG[Po], BX, BY, 30, bS || bO ? GoldHi : Hex(0x8C8468)); Click(BX - 36, BY - 36, 72, 72, EAct::Poste, Po); if (bO) { Text(Moba::NomPoste(Po), BX, BY + 50, 15, GoldHi, 1, Body, true); } }
		Button(TEXT("Lancer la recherche"), CX - 210, PY + 122, 420, 82, EAct::Cherche, 0, true); RoundButton(TEXT("Close"), CX - 252, PY + 163, 22, EAct::Nav, (int32)EMobaScreen::Accueil); if (bNu && bAtelier) { AtelierNuee(); }
	}
	else if (Screen == EMobaScreen::File)
	{
		Trois(TEXT("T_UI_CBouton"), CX - 210, PY + 122, 420, 82, 40, 360, 72, FLinearColor::White); Rect(CX - 196, PY + 192, 392 * FMath::Frac(EcranT * 0.7f), 3, Teal);
		Text(TEXT("Recherche d'une partie"), CX - 24, PY + 163, 23, GoldHi, 1, Deco, true); Text(Clock(EcranT), CX + 150, PY + 163, 21, Ivory, 1, Bold, true); RoundButton(TEXT("Close"), CX - 252, PY + 163, 22, EAct::Annule);
	}
}
void AMobaHUD::DrawTrouvee()
{
	const float E = Ease(Key(1540), 1, 7), CX = SW / 2, CY = SH / 2 - 20, Z = 640 * (0.90f + 0.10f * E); Al = E; Rect(0, 0, SW, SH, FLinearColor(0, 0.002f, 0.004f, 0.78f)); Click(0, 0, SW, SH, EAct::Block); Tex(TEXT("T_UI_Glow"), CX - 560, CY - 560, 1120, 1120, A(Teal, 0.20f));
	Tex(TEXT("T_UI_CAccepte"), CX - Z / 2, CY - Z / 2, Z, Z, FLinearColor::White); RondImage(TEXT("T_UI_MiniFond"), CX, CY, Z * 0.335f, FLinearColor(0.62f, 0.62f, 0.68f, 0.95f), 0.98f); Ring(CX, CY, Z * 0.375f, 1 - EcranT / 12, Teal, true);
	Text(TEXT("Partie trouvée"), CX, CY - 78, 46, GoldHi, 1, Deco, true); Text(FString::Printf(TEXT("%s  ·  %s"), MaCarte().Nom, MaCarte().Format), CX, CY - 32, 18, Ivory, 1, Body, true); Button(TEXT("Accepter"), CX - 150, CY + 4, 300, 72, EAct::Accepte, 0, true);
	const float RW = Measure(TEXT("Refuser"), 18, Body).X; const bool bO = Over(CX - RW / 2 - 14, CY + 82, RW + 28, 32); Text(TEXT("Refuser"), CX, CY + 97, 17, bO ? GoldHi : Mist, 1, Body, true); Click(CX - RW / 2 - 14, CY + 82, RW + 28, 32, EAct::Refuse); Al = 1; if (Screen != EMobaScreen::Trouvee) { Eases.Remove(Key(1540)); }
}

// ================================================================= Selection des champions
void AMobaHUD::EnTete(const FString& T, float Temps, float Total)
{
	const float CX = SW / 2; Tex(TEXT("T_UI_FadeV"), 0, 0, SW, 210, A(Encre, 0.96f), 0, 1, 1, 0); Tex(TEXT("T_UI_CEntete"), CX - 600, 0, 1200, 220, FLinearColor::White);
	if (Temps < 0) { Text(T, CX, 78, 34, GoldHi, 1, Deco, true); return; } Text(T, CX, 44, 30, GoldHi, 1, Deco, true); const bool bVite = Temps < 10; Text(FString::FromInt(FMath::CeilToInt(FMath::Max(0.f, Temps))), CX, 104, 62, bVite ? FMath::Lerp(Hex(0xFF8A5A), Ivory, FMath::Frac(Temps)) : Ivory, 1, Deco, true);
	const float F = FMath::Clamp(Temps / Total, 0.f, 1.f), W = SW / 2 - 640; for (int32 s = -1; s <= 1; s += 2) { const float X = s < 0 ? CX - 600 - W * F : CX + 600; Rect(s < 0 ? 40 : CX + 600, 22, W, 1, Hex(0x6B5630, 0.5f)); Rect(X, 21, W * F, 3, bVite ? Hex(0xFF8A5A) : Teal); }
}
void AMobaHUD::EquipesChoix()
{
	const FMobaProfil& M = Moi(); const int32 Eq = MaCarte().Equipe; const bool bPostes = MaCarte().Regle == EMobaRegle::Classique; const float RH = Eq > 3 ? 126 : 156, Y0 = SH / 2 - (Eq > 3 ? 336 : 330), LW = 350;
	for (int32 k = 0; k < Eq; ++k)
	{
		const bool bMoi = k == 0; const FMobaSalon::FSiege* Sg = bLigne && !bMoi ? SiegeAllie(k - 1) : nullptr; const bool bOrdi = Sg && Sg->Num < 0; const int32 H = bMoi ? Picked : (Sg ? Sg->Hero : Allie[k - 1]), Po = bMoi ? MonPoste() : PosteAllie(k - 1); const bool bOk = bMoi ? bVerrou : (Sg ? Sg->bVerrou || bOrdi : H >= 0); const float Y = Y0 + k * RH, CY = Y + RH / 2 - 8, PX = 122, R = 47;
		if (bMoi) { Tex(TEXT("T_UI_FadeS"), 0, Y + 4, LW + 60, RH - 24, Hex(bVerrou ? 0x1B6F86 : 0xC8923C, 0.34f)); Rect(0, Y + 4, 4, RH - 24, bVerrou ? Teal : GoldHi); }
		int32 So[2] = { M.Sorts[0], M.Sorts[1] }; if (Sg) { So[0] = Sg->Sorts[0]; So[1] = Sg->Sorts[1]; } else if (!bMoi && H >= 0) { MobaPages::SortsConseil(H, Po == 2 && bPostes, So); }
		for (int32 i = 0; i < 2; ++i) { const float SX = 22, SY = CY - 35 + i * 37; if (bMoi || H >= 0) { Tex(*Im(TEXT("S"), So[i]), SX, SY, 33, 33, FLinearColor::White); } else { Rect(SX, SY, 33, 33, Hex(0x101A24)); } Cadre(SX, SY, 33, 33, Hex(0x5A4A2A)); }
		Tex(TEXT("T_UI_Disc"), PX - R, CY - R, 2 * R, 2 * R, Hex(0x0C1622)); if (H >= 0) { const float L = bOk ? 1.f : 0.62f; RondImage(Im(TEXT("P"), H), PX, CY, R, FLinearColor(L, L, L, 1)); } else { Glyph(bPostes ? PosteG[Po] : TEXT("Profil"), PX, CY, 38, Hex(0x5C6B78)); }
		const float Z = R * 128 / 53; Tex(bOk || bMoi ? TEXT("T_UI_CRondS") : TEXT("T_UI_CRond"), PX - Z / 2, CY - Z / 2, Z, Z, FLinearColor::White);
		if (!bOk) { const float P = 0.5f + 0.5f * FMath::Sin(GetWorld()->GetRealTimeSeconds() * 4); Ring(PX, CY, R + 8, 1, A(Teal, 0.25f + 0.35f * P), true); }
		Text(bMoi ? MobaLangue::Nom(M.Nom) : (Sg ? (bOrdi ? FString(TEXT("Place libre")) : MobaLangue::Nom(Sg->Nom)) : FString::Printf(TEXT("Allié %d"), k)), PX + 68, CY - 24, 15, Mist, 0, Body, true); Tient(H >= 0 ? Moba::Heroes()[H].Name : FString(bOrdi ? TEXT("Ordinateur") : TEXT("Choisit…")), PX + 68, CY + 1, 160, 25, H >= 0 ? (bOk ? GoldHi : Ivory) : Hex(0x7FD8E8), 0, Deco); Text(bPostes ? FString(Moba::NomPoste(Po)) : (H >= 0 ? Moba::Heroes()[H].Role : FString()), PX + 68, CY + 27, 14.5f, Bone, 0, Body, true);
		if (MaCarte().Regle == EMobaRegle::Terres || MaCarte().Regle == EMobaRegle::Nuee || (MaCarte().Regle == EMobaRegle::Arene && k > 0)) { continue; }      // personne en face
		// En face : le choix adverse reste cache jusqu'au chargement
		const float QX = SW - 122; Tex(TEXT("T_UI_Disc"), QX - R, CY - R, 2 * R, 2 * R, Hex(0x160E12)); Glyph(TEXT("Profil"), QX, CY + 2, 48, Hex(0x5C4046)); Tex(TEXT("T_UI_CRond"), QX - Z / 2, CY - Z / 2, Z, Z, FLinearColor(0.8f, 0.62f, 0.62f, 1)); Text(MaCarte().Regle == EMobaRegle::Arene ? FString(TEXT("7 duos en face")) : MaCarte().Total > 0 ? FString::Printf(TEXT("%d adversaires"), MaCarte().Total - 1) : (bLigne && SiegeAdverse(k) ? (SiegeAdverse(k)->Num >= 0 ? SiegeAdverse(k)->Nom : FString(TEXT("Ordinateur"))) : FString::Printf(TEXT("Adversaire %d"), k + 1)), QX - 68, CY - 6, 19, Hex(0xC98C84), 2, Deco, true); Text(TEXT("Choix caché"), QX - 68, CY + 18, 14, Mist, 2, Body, true);
	}
}
/** Bas de l'ecran de selection : page de runes et sorts d'invocateur, leurs menus. */
void AMobaHUD::SocleChoix()
{
	FMobaProfil& M = Moi(); const float CX = SW / 2, Y = SH - 200; Tex(TEXT("T_UI_CSocle"), CX - 700, Y, 1400, 200, FLinearColor::White);
	const int32 H = Picked >= 0 ? Picked : M.Hero; const FMobaPage P = MobaPages::Pour(H); const float BY = SH - 78, PX = CX - 236, PW = 268; const EMobaRegle Rg = MaCarte().Regle; if (Rg == EMobaRegle::Nuee) { return; }      /* ni runes ni sorts a choisir : tout le monde part pareil */ const bool bRu = Rg != EMobaRegle::Arene; if (!bRu) { bPages = false; } const int32 Prem = bRu ? 0 : 1; const float SX0 = bRu ? CX + 116 : CX - 27 - 62;
	{
		if (bRu) { const bool bO = Over(PX, BY - 25, PW, 50) || bPages; Rect(PX, BY - 25, PW, 50, A(Encre, 0.96f)); Cadre(PX, BY - 25, PW, 50, bO ? GoldHi : Hex(0x8A6F3C)); RondImage(FString::Printf(TEXT("T_UI_R%d%d"), P.V1, P.R1[0]), PX + 28, BY, 21, FLinearColor::White); RondImage(Im(TEXT("RV"), P.V2), PX + 54, BY + 11, 10, FLinearColor::White);
		Tient(P.Nom, PX + 72, BY, PW - 108, 17, bO ? Ivory : Bone, 0, Bold); Glyph(TEXT("Chevron"), PX + PW - 19, BY, 14, bO ? GoldHi : Mist, bPages ? 0 : 180); Click(PX, BY - 25, PW, 50, EAct::PageMenu); RoundButton(TEXT("Crayon"), PX + PW + 34, BY, 23, EAct::PageEdit); }
	}
	int32 Sv = -1; float SvX = 0;
	for (int32 i = Prem; i < 2; ++i) { const float SX = SX0 + i * 62; const bool bO = Over(SX, BY - 27, 54, 54) || MenuSort == i; Tex(*Im(TEXT("S"), M.Sorts[i]), SX, BY - 27, 54, 54, FLinearColor::White); Cadre(SX - 1, BY - 28, 56, 56, bO ? GoldHi : Hex(0x8A6F3C), bO ? 2 : 1); Click(SX, BY - 27, 54, 54, EAct::SortMenu, i); if (Over(SX, BY - 27, 54, 54)) { Sv = i; SvX = SX + 27; } }
	if (MenuSort >= 0)
	{
		const TArray<FMobaInvo>& L = Moba::Invocateurs(); const float Z = 56, W = 5 * (Z + 10) + 24, HG = 4 * (Z + 10) + 24, HH = HG + 92, X = SX0 + 27 + MenuSort * 62 - W / 2, MY = BY - 44 - HH; Click(0, 0, SW, SH, EAct::SortMenu, MenuSort); Frame(X, MY, W, HH); Click(X, MY, W, HH, EAct::Block); int32 V = M.Sorts[MenuSort];
		for (int32 i = 0; i < L.Num(); ++i) { const float TX = X + 17 + (i % 5) * (Z + 10), TY = MY + 17 + (i / 5) * (Z + 10); const bool bO = Over(TX, TY, Z, Z), bS = M.Sorts[MenuSort] == i; if (bO) { V = i; } Tex(*Im(TEXT("S"), i), TX, TY, Z, Z, bO || bS ? FLinearColor::White : FLinearColor(0.72f, 0.72f, 0.75f)); Cadre(TX - 1, TY - 1, Z + 2, Z + 2, bS ? Teal : (bO ? GoldHi : Hex(0x5A4A2A)), bS || bO ? 2 : 1); Click(TX, TY, Z, Z, EAct::SortPick, i); }
		Text(L[V].Nom, X + 18, MY + HG + 8, 17, GoldHi, 0, Bold, true); Text(FString::Printf(TEXT("%.0f s"), L[V].CD), X + W - 18, MY + HG + 8, 14, Hex(0x7FB9DA), 2, Body, true); Wrap(L[V].Desc, X + 18, MY + HG + 20, W - 36, 13.5f, Bone); Sv = -1;
	}
	if (bPages)
	{
		const TArray<FMobaPage>& L = MobaPages::Toutes(); const float RH = 42, W = PW, HH = (L.Num() + 1) * RH + 10, MY = BY - 36 - HH; Click(0, 0, SW, SH, EAct::PageMenu); Frame(PX, MY, W, HH); Click(PX, MY, W, HH, EAct::Block);
		for (int32 i = 0; i <= L.Num(); ++i)
		{
			const float RY = MY + 5 + i * RH; const bool bO = Over(PX + 4, RY, W - 8, RH), bS = i == MobaPages::Active(); if (bO || bS) { Rect(PX + 4, RY, W - 8, RH, Hex(0xC8923C, bO ? 0.24f : 0.12f)); }
			if (i == L.Num()) { Glyph(TEXT("Plus"), PX + 25, RY + RH / 2, 16, bO ? GoldHi : Gold); Text(TEXT("Nouvelle page"), PX + 48, RY + RH / 2, 16, bO ? GoldHi : Gold, 0, Bold, true); if (L.Num() <= 12) { Click(PX + 4, RY, W - 8, RH, EAct::RuneNouv); } }
			else { const FMobaPage Q = i == 0 ? MobaPages::Conseil(H) : L[i]; RondImage(FString::Printf(TEXT("T_UI_R%d%d"), Q.V1, Q.R1[0]), PX + 25, RY + RH / 2, 15, FLinearColor::White); Tient(Q.Nom, PX + 48, RY + RH / 2, W - 64, 16, bS ? GoldHi : (bO ? Ivory : Bone)); Click(PX + 4, RY, W - 8, RH, EAct::PagePick, i); }
		}
	}
	if (Sv >= 0) { const FMobaInvo& I = Moba::Invocateurs()[M.Sorts[Sv]]; Tooltip(I.Nom, FString::Printf(TEXT("%.0f s de recharge"), I.CD), I.Desc, SvX, BY - 42); }
}
void AMobaHUD::DrawChoix()
{
	const float Dt = FMath::Min(0.1f, (float)FApp::GetDeltaTime()); const bool bFinal = Screen == EMobaScreen::Final; FMobaProfil& M = Moi(); const TArray<FMobaHeroDef>& Hs = Moba::Heroes(); const int32 N = Hs.Num(); const float CX = SW / 2, T = GetWorld()->GetRealTimeSeconds();
	// Le temps passe ; les allies verrouillent chacun a leur moment
	if (bLigne || bCentre) {} else if (!Moba::Essai() || FParse::Param(FCommandLine::Get(), TEXT("MobaUILog"))) { if (bFinal || MaCarte().Regle != EMobaRegle::Terres) { ChoixT -= Dt; } if (!bFinal) { for (int32 i = 0; i < NbAllies(); ++i) { if (Allie[i] < 0 && (AllieT[i] -= Dt) <= 0) {
		TArray<int32> L; for (int32 h = 0; h < N; ++h) { if (h != Picked && Pris(h) < 0) { L.Add(h); } } Allie[i] = Tire(L, PosteAllie(i)); Son(TEXT("U_choisi"), 0.35f); } } } }
	if (bLigne || bCentre) {}      // le serveur donne le temps et les etapes
	else if (!bFinal && bVerrou && AlliesPrets()) { Go(EMobaScreen::Final); ChoixT = 12; Fade = 0.5f; }
	else if (!bFinal && ChoixT <= 0 && !bVerrou) { if (Picked < 0) { for (int32 k = 0; k < 30 && (Picked < 0 || Pris(Picked) >= 0); ++k) { Picked = FMath::RandRange(0, N - 1); } } Verrouille(); }
	else if (bFinal && ChoixT <= 0 && !G->Loading() && AchatH < 0) { bRunes = false; MobaPages::Sauve(); G->ComposeTeams(Picked, TArray<int32>(Allie, NbAllies())); G->StartMatch(Picked); return; }

	// L'illustration du champion montre remplit l'ecran
	const float Vis = bFinal ? 1.f : 0.52f; Cover(TEXT("T_UI_Accueil"), 1.06f, Drift * -16, FLinearColor(0.36f, 0.38f, 0.46f, 1));
	for (int32 Pass = 0; Pass < 2; ++Pass) { for (int32 i = 0; i < N; ++i) { if ((i == Picked) != (Pass == 1)) { continue; } const float E = Ease(Key(1550, i), i == Picked ? 1 : 0, 6); if (E > 0) { Cover(Im(TEXT("F"), i), 1.04f + 0.03f * (1 - E) + 0.006f * FMath::Sin(T * 0.3f), Drift * -26, FLinearColor(Vis, Vis, Vis, E), M.Chroma[i]); } } }
	Tex(TEXT("T_UI_FadeH"), 0, 0, 520, SH, A(Encre, 0.90f)); Tex(TEXT("T_UI_FadeH"), SW - 520, 0, 520, SH, A(Encre, 0.90f), 1, 0, 0, 1); Tex(TEXT("T_UI_FadeV"), 0, SH - 420, SW, 420, A(Encre, 0.96f)); if (Picked >= 0) { Embers(16, FMath::Lerp(Hs[Picked].Accent, Hex(0xFFD9A0), 0.35f), 0.25f, 0.8f); }
	if (bCentre) { EnTete(TitreChoix(), ChoixT, Co()->Choix.Duree); EquipesCentre(); } else { EnTete(bFinal ? FString(TEXT("Préparez votre équipement")) : (bVerrou ? FString(MaCarte().Regle == EMobaRegle::Terres ? TEXT("Vous entrez dans le monde") : bLigne && AlliesPrets() ? TEXT("Les adversaires choisissent") : TEXT("Vos alliés choisissent")) : FString(TEXT("Choisissez votre champion"))), !bFinal && MaCarte().Regle == EMobaRegle::Terres ? -1.f : ChoixT, bFinal ? 12 : 60); if (bLigne && MaCarte().Regle == EMobaRegle::Terres) { BoutonInvite(CX, 116, 220); } EquipesChoix(); } const bool bBan = BanCentre(); const int32 Montre = bBan && Hs.IsValidIndex(BanSel) ? BanSel : Picked; const bool bFerme = bCentre && bBan ? Co()->Choix.Mien() && Co()->Choix.Mien()->bBanOk : bVerrou;

	if (!bFinal && AuHasard()) { DrawBanc(); }
	else if (!bFinal)
	{
		// Roles et recherche, puis les champions
		const float GW = FMath::Min(1060.f, SW - 2 * 380), GX = CX - GW / 2, FY = 262;
		for (int32 i = 0; i < 7; ++i) { const float X = GX + 18 + i * 46; const bool bS = i == 0 ? FiltreRole < 0 : FiltreRole == i; if (Signe(RolesG[i], X, FY, 25, EAct::Filtre, i, bS)) { Text(Roles[i], X, FY + 26, 13, GoldHi, 1, Body, true); } } Zone(1, TEXT("Chercher"), GX + GW - 230, FY - 18, 230, 36);
		constexpr int32 Cols = 12; static int32 Total = 0; const float Gap = 12, Z = (GW - (Cols - 1) * Gap) / Cols, TY0 = FY + 44, Vis1 = 3.25f * (Z + 26), D0 = Defile(48, GX - 8, TY0 - 6, GW + 34, Vis1, FMath::DivideAndRoundUp(Total, Cols) * (Z + 26) + 6, Z + 26); int32 Case1 = 0; const FString Mot = Nu(Textes[1].TrimStartAndEnd());
		for (int32 k = -1; k < (bCentre ? FMath::Min(N, FMobaProfil::NbHeros) : N); ++k)
		{
			if (k >= 0 && ((FiltreRole > 0 && RoleDe(k) != FiltreRole) || (!Mot.IsEmpty() && !Nu(Hs[k].Name).Contains(Mot)))) { continue; } if (k < 0 && (FiltreRole > 0 || !Mot.IsEmpty())) { continue; }
			const float X = GX + (Case1 % Cols) * (Z + Gap), TY = TY0 + (Case1 / Cols) * (Z + 26) - D0; ++Case1; Al = Estompe(TY, Z + 24, TY0 - 6, TY0 - 6 + Vis1); if (Al <= 0.02f) { continue; } const int32 Pr = k >= 0 ? Pris(k) : -1; const bool bS = bBan ? (k < 0 ? BanSel == 999 : k == BanSel) : k >= 0 && k == Picked, bO = Over(X, TY, Z, Z + 22) && Pr < 0 && !bFerme; const float E = Ease(Key(1560, k + 1), bS ? 1 : (bO ? 0.6f : 0)), L = Pr >= 0 || (bFerme && !bS) ? 0.26f : 0.78f + 0.22f * E;
			if (E > 0) { Tex(TEXT("T_UI_Glow"), X - 24, TY - 24, Z + 48, Z + 48, A(bS ? Teal : Gold, 0.36f * E)); }
			if (k < 0) { Rect(X, TY, Z, Z, Hex(0x0C1826)); Glyph(bBan ? TEXT("Ban") : TEXT("De"), X + Z / 2, TY + Z / 2, Z * 0.5f, FMath::Lerp(Hex(0x9A8E6C), GoldHi, E)); } else { Tex(*Im(TEXT("P"), k), X, TY, Z, Z, FLinearColor(L, L, L, 1)); }
			const float Q = Z * 128 / 116; Tex(bS ? TEXT("T_UI_CCarreS") : TEXT("T_UI_CCarre"), X - (Q - Z) / 2, TY - (Q - Z) / 2, Q, Q, FLinearColor(1, 1, 1, Pr >= 0 ? 0.5f : 1.f)); if (Pr >= 0) { Glyph(Pr == 100 ? TEXT("Ban") : TEXT("Cadenas"), X + Z / 2, TY + Z / 2, Pr == 100 ? Z * 0.72f : 30, Pr == 100 ? Hex(0xE0503E) : Hex(0xB8AE94)); }
			Tient(k < 0 ? FString(bBan ? TEXT("Aucun") : TEXT("Au hasard")) : Hs[k].Name, X + Z / 2, TY + Z + 13, Z + 8, 14, bS ? GoldHi : (Pr >= 0 ? Fog : FMath::Lerp(Bone, GoldHi, E)), 1, Bold); if (Al > 0.5f) { Click(X, TY, Z, Z + 22, EAct::PickHero, k < 0 ? 999 : k); }
		}
		Al = 1; Total = Case1;
		if (!Case1) { Text(TEXT("Aucun champion ne correspond."), CX, TY0 + 60, 18, Mist, 1, Body, true); }
		// Fiche courte du champion montre : son nom a gauche, sa capacite passive et ses sorts a droite
		const float FY2 = TY0 + Vis1 + 8;
		if (Montre >= 0)
		{
			const FMobaHeroDef& D = Hs[Montre]; const float AZ = 58; const ETouche Tq[4] = { ETouche::SortQ, ETouche::SortW, ETouche::SortE, ETouche::SortR };
			Halo(CX, FY2 + 56, 1250, 300, 0.85f); Tient(D.Name, GX + 10, FY2 + 26, 420, 52, Ivory, 0, Deco); Glyph(RolesG[RoleDe(Montre)], GX + 22, FY2 + 70, 20, Gold); Tient(D.Title, GX + 42, FY2 + 70, 400, 19, Gold, 0, Deco); Tient(D.Lore, GX + 10, FY2 + 102, GW - 20, 16.5f, Bone);
			for (int32 i = -1; i < 4; ++i)
			{
				const float X = GX + GW - 5 * (AZ + 12) + (i + 1) * (AZ + 12) + (i < 0 ? -6 : 0), Y = FY2 + 6, Q = i < 0 ? AZ - 12 : AZ, YQ = Y + AZ - Q; const bool bO = Over(X, YQ, Q, Q); Tex(*Moba::IconeSort(Montre, i), X, YQ, Q, Q, FLinearColor::White); Cadre(X - 1, YQ - 1, Q + 2, Q + 2, bO ? GoldHi : Hex(0x8A6F3C), bO ? 2 : 1);
				if (i >= 0) { Tient(MobaOpt::Nom(Tq[i]), X + 5, Y + AZ - 9, AZ - 10, 14, Ivory, 0, Bold); } if (bO) { if (i < 0) { Tooltip(D.PassifNom, TEXT("Capacité passive"), D.Passif, X + Q / 2, Y - 10); } else { Tooltip(D.Abilities[i].Name, FString::Printf(TEXT("%.0f s de recharge"), D.Abilities[i].CD), D.Abilities[i].Desc, X + Q / 2, Y - 10); } }
			}
		}
	}
	else
	{
		// Tenues : meme illustration, repeinte
		const float W = 142, HH = 178, Gap = 12, X0 = CX - (7 * W + 6 * Gap) / 2, Y = SH - 200 - 118 - HH - 44; const TArray<Moba::FChroma>& Cs = Moba::Chromas(); Halo(CX, Y - 56, 760, 260, 0.80f); Text(Hs[Picked].Name, CX, Y - 76, 60, Ivory, 1, Deco, true); Text(Cs[M.Chroma[Picked]].Nom, CX, Y - 30, 21, Gold, 1, Deco, true);
		for (int32 c = 0; c < Cs.Num(); ++c)
		{
			const float X = X0 + c * (W + Gap); const bool bS = M.Chroma[Picked] == c, bA = M.ATenue(Picked, c), bO = Over(X, Y, W, HH); const float E = Ease(Key(1570, c), bS ? 1 : (bO ? 0.5f : 0)), L = bA ? 0.72f + 0.28f * E : 0.34f + 0.2f * E; if (bS) { Tex(TEXT("T_UI_Glow"), X - 34, Y - 34, W + 68, HH + 68, A(Teal, 0.4f)); }
			Remplit(Im(TEXT("K"), Picked), c, X, Y, W, HH, FLinearColor(L, L, L, 1), 432.f / 704, 0.5f, 0.28f, 1.12f); Tex(TEXT("T_UI_FadeV"), X, Y + HH * 0.55f, W, HH * 0.45f, FLinearColor(0, 0, 0, 0.9f)); Cadre(X, Y, W, HH, bS ? Teal : FMath::Lerp(Hex(0x5A4A2A), GoldHi, E), bS ? 2 : 1); Text(Cs[c].Nom, X + W / 2, Y + HH - 18, 16, bS ? GoldHi : Bone, 1, Bold, true);
			if (!bA) { Glyph(TEXT("Cadenas"), X + W / 2, Y + HH * 0.40f, 28, Hex(0xD8CCAA)); Essences(FMobaProfil::PrixChroma, X + W / 2, Y + HH * 0.62f, 15, Ivory, 1); } Click(X, Y, W, HH, EAct::ChromaPick, c);
		}
	}
	// Grand bouton : verrouiller, puis pret
	if (bCentre) { BoutonCentre(); }
	else
	{
		const float W = 400, HH = W * 120 / 460, X = CX - W / 2, Y = SH - 200 - HH - 2; const bool bLibre = bFinal || (!bVerrou && Picked >= 0 && Pris(Picked) < 0), bO = Over(X, Y, W, HH); const float E = Ease(Key(1580), bLibre && bO ? 1 : 0); Tex(bLibre ? TEXT("T_UI_CVerrou") : TEXT("T_UI_CVerrouD"), X, Y, W, HH, FLinearColor::White); const float Pu = bLibre ? 0.35f + 0.15f * FMath::Sin(T * 3) + 0.5f * E : 0; if (Pu > 0) { Tex(TEXT("T_UI_CVerrouS"), X, Y, W, HH, FLinearColor(1, 1, 1, Pu)); }
		Text(bFinal ? TEXT("Prêt") : (bVerrou ? TEXT("Verrouillé") : TEXT("Verrouiller")), CX, Y + HH * 0.51f, 29, bLibre ? FMath::Lerp(GoldHi, FLinearColor(1, 0.98f, 0.92f), E) : Fog, 1, Deco, true); if (bLibre) { Click(X + 30, Y + 8, W - 60, HH - 16, bFinal ? EAct::Pret : EAct::Verrou); }
	}
	if (bCentre) { Simple(bAskLeave ? TEXT("Quitter vraiment ?") : TEXT("Quitter"), SW - 238, SH - 74, 200, 42, EAct::Refuse, 0, bAskLeave); if (bAskLeave) { Tooltip(TEXT("La partie sera annulée"), FString(), Co()->Choix.Genre == TEXT("classee") ? TEXT("Vous perdrez des LP et devrez attendre avant de rejouer.") : TEXT("Vous devrez attendre avant de rejouer."), SW - 160, SH - 84); } } else if (!bFinal) { Simple(TEXT("Quitter"), SW - 188, SH - 74, 150, 42, EAct::Refuse); } SocleChoix();
	if (bRunes) { Rect(0, 0, SW, SH, FLinearColor(0, 0.001f, 0.003f, 0.80f)); Click(0, 0, SW, SH, EAct::Block); const float W = FMath::Min(1480.f, SW - 60), HH = FMath::Min(880.f, SH - 80); DrawRunes(SW / 2 - W / 2, SH / 2 - HH / 2, W, HH, true); }
}

/** Melee generale : le champion tire au sort, les relances et le banc ou l'equipe laisse ce qu'elle rend. */
void AMobaHUD::DrawBanc()
{
	const FMobaHeroDef& D = Moba::Heroes()[FMath::Max(0, Picked)]; const float CX = SW / 2, Y = 250; const ETouche Tq[4] = { ETouche::SortQ, ETouche::SortW, ETouche::SortE, ETouche::SortR };
	const int32 N = 10; const float Z = 72, Gap = 10, X0 = CX - (N * (Z + Gap) - Gap) / 2; Halo(CX, Y + 40, 1060, 200, 0.7f); Text(TEXT("Banc"), CX, Y - 20, 15, Mist, 1, Body, true);
	for (int32 i = 0; i < N; ++i) { const float X = X0 + i * (Z + Gap); const bool bH = Banc.IsValidIndex(i), bO = bH && Over(X, Y, Z, Z) && !bVerrou; Rect(X, Y, Z, Z, Hex(0x0A121C, 0.85f)); if (bH) { Tex(*Im(TEXT("P"), Banc[i]), X, Y, Z, Z, bVerrou ? FLinearColor(0.4f, 0.4f, 0.4f) : FLinearColor::White); Tient(Moba::Heroes()[Banc[i]].Name, X + Z / 2, Y + Z + 13, Z + 8, 14, bO ? GoldHi : Bone, 1, Bold); Click(X, Y, Z, Z, EAct::Banc, i); } Cadre(X, Y, Z, Z, bO ? GoldHi : Hex(0x5A4A2A), bO ? 2 : 1); }
	const float FY = SH - 520; Halo(CX, FY + 70, 1250, 330, 0.85f); Tient(D.Name, CX, FY, 800, 74, Ivory, 1, Deco); Text(FString::Printf(TEXT("%s  ·  %s"), *D.Role, *D.Title), CX, FY + 52, 20, Gold, 1, Deco, true);
	for (int32 i = -1; i < 4; ++i)
	{
		const float Q = i < 0 ? 48 : 60, X = CX - 176 + (i + 1) * 74 - (i < 0 ? 0 : 8), YQ = FY + 80 + 60 - Q; const bool bO = Over(X, YQ, Q, Q); Tex(*Moba::IconeSort(Picked, i), X, YQ, Q, Q, FLinearColor::White); Cadre(X - 1, YQ - 1, Q + 2, Q + 2, bO ? GoldHi : Hex(0x8A6F3C), bO ? 2 : 1); if (i >= 0) { Tient(MobaOpt::Nom(Tq[i]), X + 5, YQ + Q - 9, Q - 10, 14, Ivory, 0, Bold); }
		if (bO) { if (i < 0) { Tooltip(D.PassifNom, TEXT("Capacité passive"), D.Passif, X + Q / 2, YQ - 10); } else { Tooltip(D.Abilities[i].Name, FString::Printf(TEXT("%.0f s de recharge"), D.Abilities[i].CD), D.Abilities[i].Desc, X + Q / 2, YQ - 10); } }
	}
	if (!bVerrou) { Button(FString::Printf(TEXT("Relancer  ·  %d"), Relances), CX + 230, FY + 84, 230, 56, EAct::Relance, 0, false, Relances > 0); }
}

// ================================================================= Runes
void AMobaHUD::DrawRunes(float X, float Y, float W, float H, bool bFenetre)
{
	const TArray<FMobaVoie>& Vs = Moba::Voies(); const int32 He = Picked >= 0 && Screen != EMobaScreen::Collection ? Picked : Moi().Hero, Ac = MobaPages::Active(); const FMobaPage P = MobaPages::Pour(He); TArray<FMobaPage>& L = MobaPages::Toutes(); const FLinearColor Fin = Hex(0x6B5630, 0.55f);
	if (bFenetre) { Frame(X, Y, W, H); } Rect(X + 4, Y + 4, W - 8, H - 8, A(Encre, 0.94f)); Remplit(Im(TEXT("RB"), P.V1), 0, X + 4, Y + 4, W - 8, H - 8, FLinearColor(1, 1, 1, 0.42f), 1280.f / 720, 0.5f, 0.5f);
	int32 Sv = -1, SvF = -1;

	// En-tete : la page, son nom, les commandes
	const float TY = Y + 40; float BX = X + 34; const float PW = 250;
	if (bFenetre)
	{
		const bool bO = Over(BX, TY - 21, PW, 42) || bPages; Rect(BX, TY - 21, PW, 42, A(Encre, 0.96f)); Cadre(BX, TY - 21, PW, 42, bO ? GoldHi : Hex(0x8A6F3C)); Tient(P.Nom, BX + 16, TY, PW - 52, 17, bO ? Ivory : Bone, 0, Bold); Glyph(TEXT("Chevron"), BX + PW - 20, TY, 13, bO ? GoldHi : Mist, bPages ? 180 : 0); Click(BX, TY - 21, PW, 42, EAct::PageMenu); BX += PW + 18;
	}
	if (Ac > 0) { if (Champ != 2) { Textes[2] = L[Ac].Nom; } Zone(2, TEXT("Nom de la page"), BX, TY - 21, 250, 42); BX += 250 + 34; } else { Text(TEXT("Conseillée pour votre champion : la première retouche en crée une copie."), BX + 4, TY, 15, Mist, 0, Body, true); BX += 540; }
	if (L.Num() <= 12) { if (Signe(TEXT("Plus"), BX, TY, 21, EAct::RuneNouv, 0)) { Tooltip(TEXT("Nouvelle page"), FString(), FString(), BX, TY + 66); } BX += 46; } if (Ac > 0 && Signe(TEXT("Corbeille"), BX, TY, 22, EAct::RuneSuppr, 0)) { Tooltip(TEXT("Supprimer la page"), FString(), FString(), BX, TY + 66); }
	if (bFenetre) { RoundButton(TEXT("Close"), X + W - 40, TY, 15, EAct::RuneFerme); } Rect(X + 20, Y + 74, W - 40, 1, Fin);

	auto Rune = [&](int32 V, int32 K, bool bSec, float CX, float CY, float R)
	{
		const bool bS = P.A(bSec, K), bO = Over(CX - R, CY - R, 2 * R, 2 * R); const float E = Ease(Key(1600 + V, K + (bSec ? 20 : 0)), bS ? 1 : (bO ? 0.65f : 0)), G1 = FMath::Lerp(0.30f, 1.f, E); if (bS) { Tex(TEXT("T_UI_Glow"), CX - R * 1.7f, CY - R * 1.7f, R * 3.4f, R * 3.4f, A(Vs[V].C, 0.42f)); }
		const bool bMin = !Moba::Majeure(K); if (bMin) { Tex(TEXT("T_UI_Disc"), CX - R, CY - R, 2 * R, 2 * R, FLinearColor(0.001f, 0.002f, 0.004f, 0.92f)); } RondImage(FString::Printf(TEXT("T_UI_R%d%d"), V, K), CX, CY, Moba::Majeure(K) ? R * 1.06f : R * 0.92f, FLinearColor(G1, G1, G1, FMath::Lerp(0.62f, 1.f, E)));
		if (bMin) { const float Z = R * 128 / 52; Tex(bS ? TEXT("T_UI_CRuneS") : TEXT("T_UI_CRune"), CX - Z / 2, CY - Z / 2, Z, Z, FLinearColor(1, 1, 1, FMath::Lerp(0.55f, 1.f, E))); } else if (bS || bO) { Ring(CX, CY, R * 1.16f, 1, A(bS ? Vs[V].C : GoldHi, 0.9f), true); }
		if (bO) { Sv = Moba::Ix(V, K); } Click(CX - R, CY - R, 2 * R, 2 * R, EAct::Rune, (bSec ? 100 : 0) + K);
	};
	auto Voies = [&](bool bSec, float VX, float VY) { int32 n = 0; const int32 NV = Vs.Num(); const float Ec0 = FMath::Min(62.f, 340.f / (NV - (bSec ? 2 : 1))); for (int32 v = 0; v < NV; ++v) { if (bSec && v == P.V1) { continue; } const float CX = VX + n++ * Ec0, R = 23 * FMath::Min(1.f, Ec0 / 52); const bool bS = v == (bSec ? P.V2 : P.V1), bO = Over(CX - 27, VY - 27, 54, 54); Tex(bS ? TEXT("T_UI_CRondS") : TEXT("T_UI_CRond"), CX - 31, VY - 31, 62, 62, FLinearColor(1, 1, 1, bS || bO ? 1.f : 0.55f)); RondImage(Im(TEXT("RV"), v), CX, VY, R, FLinearColor(1, 1, 1, bS || bO ? 1.f : 0.45f)); if (bO) { Text(Vs[v].Nom, CX, VY + 40, 14, GoldHi, 1, Bold, true); } Click(CX - 27, VY - 27, 54, 54, EAct::RuneVoie, (bSec ? 10 : 0) + v); } };

	// Voie principale : une rune majeure, puis trois rangs
	const float CW = FMath::Min(400.f, (W - 440) / 2), X1 = X + 60, X2 = X1 + CW + 50, VY = Y + 122, Pas = CW / 3.3f; const float C1 = X1 + Pas / 2;
	Voies(false, X1 + 28, VY); Text(Vs[P.V1].Nom, X1, VY + 66, 26, FMath::Lerp(Vs[P.V1].C, Ivory, 0.45f), 0, Deco, true); Text(Vs[P.V1].Devise, X1, VY + 92, 14.5f, Mist, 0, Body, true);
	float RY = VY + 168; Rect(X1 - 26, RY - 40, 2, H - (RY - Y) - 20, A(Vs[P.V1].C, 0.55f)); { const bool b4 = Vs[P.V1].R[12].Nom != nullptr; const float P4 = b4 ? (CW - 20) / 4 : Pas; for (int32 k = 0; k < (b4 ? 4 : 3); ++k) { Rune(P.V1, k == 3 ? 12 : k, false, X1 + P4 * (k + 0.5f), RY, b4 ? 38 : 44); } } Rect(X1, RY + 66, CW - 20, 1, Fin); const float Ec = FMath::Min(116.f, (H - (RY - Y) - 150) / 3);
	for (int32 r = 1; r < 4; ++r) { for (int32 k = 0; k < 3; ++k) { Rune(P.V1, r * 3 + k, false, C1 + k * Pas, RY + 28 + r * Ec, 31); } }
	// Voie secondaire et fragments
	Voies(true, X2 + 28, VY); Text(Vs[P.V2].Nom, X2, VY + 66, 26, FMath::Lerp(Vs[P.V2].C, Ivory, 0.45f), 0, Deco, true); Text(TEXT("Deux runes, de rangs différents"), X2, VY + 92, 14.5f, Mist, 0, Body, true); Rect(X2 - 26, RY - 40, 2, H - (RY - Y) - 20, A(Vs[P.V2].C, 0.55f));
	const float C2 = X2 + Pas / 2, Ec2 = FMath::Min(92.f, (H - (RY - Y) - 60) / 6.4f); for (int32 r = 1; r < 4; ++r) { for (int32 k = 0; k < 3; ++k) { Rune(P.V2, r * 3 + k, true, C2 + k * Pas, RY - 8 + (r - 1) * Ec2, 28); } }
	const float FY = RY + 3 * Ec2 + 26, EcF = FMath::Min(58.f, (Y + H - FY - 26) / 2.2f); Rect(X2, FY - 44, CW - 20, 1, Fin);
	for (int32 r = 0; r < 3; ++r) { for (int32 k = 0; k < 3; ++k) { const FMobaFragment& F = Moba::Fragment(r, k); const float CX = C2 + k * Pas, CY = FY + r * EcF, R = 19; const bool bS = P.F[r] == k, bO = Over(CX - R - 4, CY - R - 4, 2 * R + 8, 2 * R + 8); Tex(TEXT("T_UI_Disc"), CX - R, CY - R, 2 * R, 2 * R, FLinearColor(0.001f, 0.002f, 0.004f, 0.95f)); RondImage(Im(TEXT("RF"), F.Image), CX, CY, R * 0.82f, FLinearColor(1, 1, 1, bS || bO ? 1.f : 0.32f)); Ring(CX, CY, R + 2, 1, bS ? GoldHi : (bO ? Bone : Hex(0x5A4A2A)), true); if (bO) { SvF = r * 3 + k; } Click(CX - R - 4, CY - R - 4, 2 * R + 8, 2 * R + 8, EAct::RuneFrag, r * 3 + k); } }

	// A droite : ce que fait la rune sous la souris, ou le resume de la page
	const float DX = X2 + CW + 40, DW = X + W - DX - 40; if (Sv >= 0) { RuneVue = Sv; } float DY = Y + 110;
	if (SvF >= 0) { const FMobaFragment& F = Moba::Fragment(SvF / 3, SvF % 3); RondImage(Im(TEXT("RF"), F.Image), DX + 34, DY + 34, 32, FLinearColor::White); Wrap(F.Nom, DX + 84, DY + 20, DW - 90, 20, GoldHi); DY += 100; }
	else
	{
		const int32 NR = Moba::RunesParVoie, V = RuneVue >= 0 && (RuneVue / NR == P.V1 || RuneVue / NR == P.V2 || Sv >= 0) ? RuneVue : Moba::Ix(P.V1, P.R1[0]); const FMobaRune& Q = Vs[V / NR].R[V % NR]; RondImage(FString::Printf(TEXT("T_UI_R%d%d"), V / NR, V % NR), DX + 44, DY + 44, 44, FLinearColor::White); Tient(Q.Nom, DX + 104, DY + 30, DW - 104, 27, GoldHi, 0, Deco); Text(Moba::Majeure(V % NR) ? TEXT("Rune majeure") : Vs[V / NR].Nom, DX + 104, DY + 62, 15, FMath::Lerp(Vs[V / NR].C, Ivory, 0.4f), 0, Body, true); DY = Wrap(Q.Desc, DX, DY + 108, DW, 18.5f, Ivory) + 26;
	}
	DY = FMath::Max(DY, Y + 380); Rect(DX, DY, DW, 1, Fin); Text(TEXT("Cette page"), DX, DY + 24, 16, Gold, 0, Bold, true); DY += 46; const float Li = FMath::Min(38.f, (Y + H - DY - 20) / 9);
	for (int32 i = 0; i < 9; ++i) { const float CY = DY + i * Li + 14; if (i < 6) { const int32 V = i < 4 ? P.V1 : P.V2, K = i < 4 ? P.R1[i] : P.R2[i - 4]; RondImage(FString::Printf(TEXT("T_UI_R%d%d"), V, K), DX + 14, CY, 14, FLinearColor::White); Tient(Vs[V].R[K].Nom, DX + 40, CY, DW - 40, 16, i == 0 ? GoldHi : Bone); } else { const FMobaFragment& F = Moba::Fragment(i - 6, P.F[i - 6]); RondImage(Im(TEXT("RF"), F.Image), DX + 14, CY, 11, FLinearColor::White); Tient(F.Nom, DX + 40, CY, DW - 40, 15, Mist); } }
	if (bFenetre && bPages)
	{
		const float RH = 42, HH = L.Num() * RH + 10, MX = X + 34, MY = TY + 26; Click(X, Y, W, H, EAct::PageMenu); Frame(MX, MY, PW, HH);
		for (int32 i = 0; i < L.Num(); ++i) { const float QY = MY + 5 + i * RH; const bool bO = Over(MX + 4, QY, PW - 8, RH), bS = i == Ac; if (bO || bS) { Rect(MX + 4, QY, PW - 8, RH, Hex(0xC8923C, bO ? 0.24f : 0.12f)); } const FMobaPage Q = i == 0 ? MobaPages::Conseil(He) : L[i]; RondImage(FString::Printf(TEXT("T_UI_R%d%d"), Q.V1, Q.R1[0]), MX + 25, QY + RH / 2, 15, FLinearColor::White); Tient(Q.Nom, MX + 48, QY + RH / 2, PW - 64, 16, bS ? GoldHi : (bO ? Ivory : Bone)); Click(MX + 4, QY, PW - 8, RH, EAct::PagePick, i); }
	}
}

// ================================================================= Profil, collection, magasin
void AMobaHUD::DrawProfil()
{
	FMobaProfil& M = Moi(); Cover(Im(TEXT("F"), M.Hero), 1.06f, Drift * -20, FLinearColor(0.50f, 0.50f, 0.55f, 1), M.Chroma[M.Hero]); Rect(0, 0, SW, SH, A(Encre, 0.55f)); Tex(TEXT("T_UI_Vignette"), 0, 0, SW, SH, FLinearColor(0, 0, 0, 0.8f)); const float X = SW / 2 - 760, Y = SH / 2 - 400;
	// Carte du joueur
	const float LW = 420; Pane(X, Y, LW, 860, 0.96f, 1); const float CX = X + LW / 2; IconeJoueur(M.Icone, M.Niveau, CX, Y + 140, 72); { const bool bO = Over(CX - 74, Y + 66, 148, 148); if (bO) { Text(TEXT("Changer d'icône"), CX, Y + 236, 14, GoldHi, 1, Body, true); } Click(CX - 74, Y + 66, 148, 148, EAct::Onglet, 4); }
	if (Champ == 4) { Zone(4, TEXT("Votre nom"), CX - 140, Y + 256, 280, 44); } else { Tient(MobaLangue::Nom(M.Nom), CX, Y + 278, 270, 33, Ivory, 1, Deco); Signe(TEXT("Crayon"), CX + FMath::Min(135.f, Measure(MobaLangue::Nom(M.Nom), 33, Deco).X / 2) + 26, Y + 278, 17, EAct::Ecrire, 4); }
	const int32 Nx = M.XPTotal(); Text(FString::Printf(TEXT("Niveau %d"), M.Niveau), X + 40, Y + 338, 17, Gold, 0, Bold, true); Text(FString::Printf(TEXT("%d / %d"), M.XP, Nx), X + LW - 40, Y + 338, 15, Mist, 2, Body, true); Bar(X + 40, Y + 354, LW - 80, 10, (float)M.XP / Nx, Hex(0x2FA6B4)); Rect(X + 30, Y + 394, LW - 60, 1, Hex(0x6B5630, 0.6f));
	const int32 Tot = M.Victoires + M.Defaites; const FString V3[3] = { FString::FromInt(Tot), FString::FromInt(M.Victoires), Tot ? FString::Printf(TEXT("%d %%"), FMath::RoundToInt(100.f * M.Victoires / Tot)) : FString(TEXT("—")) }; const TCHAR* N3[3] = { TEXT("Parties"), TEXT("Victoires"), TEXT("Réussite") };
	for (int32 i = 0; i < 3; ++i) { const float QX = X + 40 + (LW - 80) * (i + 0.5f) / 3; Text(V3[i], QX, Y + 434, 29, Ivory, 1, Bold, true); Text(N3[i], QX, Y + 462, 14.5f, Mist, 1, Body, true); } Rect(X + 30, Y + 492, LW - 60, 1, Hex(0x6B5630, 0.6f));
	// Maitrise : du plus joue au moins joue
	Text(TEXT("Maîtrise des champions"), X + 40, Y + 520, 17, Gold, 0, Bold, true); TArray<int32> Or; for (int32 i = 0; i < Moba::Heroes().Num(); ++i) { Or.Add(i); } Or.Sort([&](int32 A1, int32 B1) { return M.Maitrise[A1] != M.Maitrise[B1] ? M.Maitrise[A1] > M.Maitrise[B1] : A1 < B1; });
	for (int32 i = 0; i < 6; ++i) { const int32 h = Or[i]; float F = 0; const int32 R = FMobaProfil::Rang(M.Maitrise[h], &F); const float QY = Y + 562 + i * 48, IX = X + 62; const bool bO = Over(X + 30, QY - 22, LW - 60, 44); if (bO) { Rect(X + 30, QY - 22, LW - 60, 44, Hex(0xC8923C, 0.12f)); } Portrait(h, IX, QY, 18, Hex(0x8A6F3C)); Text(Moba::Heroes()[h].Name, IX + 32, QY - 8, 16.5f, bO ? GoldHi : Ivory, 0, Bold, true); Bar(IX + 32, QY + 7, 170, 5, F, R >= 7 ? GoldHi : Hex(0xB48A3E)); Text(R ? FString::Printf(TEXT("Rang %d"), R) : FString(TEXT("—")), X + LW - 40, QY - 6, 15, R ? GoldHi : Fog, 2, Bold, true); Text(FString::Printf(TEXT("%d pts"), M.Maitrise[h]), X + LW - 40, QY + 11, 12.5f, Mist, 2, Body, true); Click(X + 30, QY - 22, LW - 60, 44, EAct::Voir, h); }
	// Dernieres parties
	const float RX = X + LW + 26, RW = 1520 - LW - 26, Top = Y + 58, Bas = Y + 850; Pane(RX, Y, RW, 860, 0.96f, 1); Text(TEXT("Dernières parties"), RX + 30, Y + 30, 23, GoldHi, 0, Deco, true); Rect(RX + 10, Y + 57, RW - 20, 1, Hex(0x6B5630, 0.8f));
	if (!M.Histo.Num()) { Text(TEXT("Vos parties apparaîtront ici."), RX + RW / 2, Y + 380, 20, Mist, 1, Body, true); Button(TEXT("Jouer"), RX + RW / 2 - 130, Y + 420, 260, 68, EAct::Nav, (int32)EMobaScreen::Mode, true); }
	const float RH = 96, D0 = Defile(40, RX + 20, Top + 6, RW - 56, Bas - Top - 6, M.Histo.Num() * RH, RH);
	for (int32 i = 0; i < M.Histo.Num(); ++i)
	{
		const FMobaPartie& P = M.Histo[i]; const float QY = Top + 10 + i * RH - D0; Al = Estompe(QY, RH - 8, Top, Bas); if (Al <= 0.02f) { continue; } const FLinearColor C = P.bGagne ? Hex(0x3FA0D8) : Hex(0xD0524A); const float CY = QY + (RH - 8) / 2;
		Rect(RX + 20, QY, RW - 56, RH - 8, FLinearColor(1, 1, 1, 0.018f)); Tex(TEXT("T_UI_FadeS"), RX + 20, QY, 420, RH - 8, A(C, 0.20f)); Rect(RX + 20, QY, 4, RH - 8, C); Portrait(P.Hero, RX + 74, CY, 32, Hex(0x8A6F3C)); Text(P.bGagne ? TEXT("Victoire") : TEXT("Défaite"), RX + 124, CY - 13, 22, C, 0, Deco, true); Text(FString::Printf(TEXT("%s  ·  %s"), *Moba::Heroes()[P.Hero].Name, Niveaux[P.Diff]), RX + 124, CY + 14, 15, Bone, 0, Body, true);
		Text(FString::Printf(TEXT("%d / %d / %d"), P.K, P.D, P.A), RX + 420, CY - 9, 21, Ivory, 1, Bold, true); Text(FString::Printf(TEXT("%d sbires"), P.CS), RX + 420, CY + 14, 14, Mist, 1, Body, true); for (int32 k = 0; k < 6; ++k) { Case(P.Items.IsValidIndex(k) ? FString::Printf(TEXT("T_UI_I%d"), P.Items[k]) : FString(), RX + 520 + k * 44, CY - 18, 36, FLinearColor::White, false); }
		const int64 J = (FDateTime::UtcNow().ToUnixTimestamp() - P.Jour) / 86400; Text(Clock(P.Duree), RX + RW - 60, CY - 9, 18, Ivory, 2, Bold, true); Text(J <= 0 ? FString(TEXT("Aujourd'hui")) : (J == 1 ? FString(TEXT("Hier")) : FString::Printf(TEXT("Il y a %d jours"), (int32)J)), RX + RW - 60, CY + 14, 14, Mist, 2, Body, true);
	}
	Al = 1;
}
/** Fiche complete d'un champion : apercu et tenues, competences, histoire et liens. */
void AMobaHUD::DrawFiche(float X, float Y, int32 H, float W)
{
	const FMobaHeroDef& D = Moba::Heroes()[H]; FMobaProfil& M = Moi(); const ETouche Tq[4] = { ETouche::SortQ, ETouche::SortW, ETouche::SortE, ETouche::SortR };
	Glyph(RolesG[RoleDe(H)], X + 14, Y + 16, 28, Gold); Text(FString::Printf(TEXT("%s  ·  %s  ·  %s"), *D.Role, D.bRanged ? TEXT("À distance") : TEXT("Mêlée"), *D.Origin), X + 42, Y + 16, 19, Gold, 0, Bold, true); Tient(D.Name, X - 4, Y + 86, W + 40, 104, Ivory, 0, Deco); Tient(D.Title, X, Y + 150, W, 28, Gold, 0, Deco);
	Sous({ TEXT("Aperçu"), TEXT("Compétences"), TEXT("Histoire") }, 2, X, Y + 200); Rect(X, Y + 226, W, 1, Hex(0x6B5630, 0.6f)); const float Haut = Y + 244, Bas = SH - 30; float Q = Haut;
	if (Ong[2] == 0)
	{
		Q = Wrap(D.Story, X, Q, W, 19, Ivory) + 10; Q = Wrap(D.Lore, X, Q, W, 17, Bone) + 26;
		for (int32 i = -1; i < 4; ++i) { const float Z = i < 0 ? 52 : 64, AX = X + (i < 0 ? 0 : 74 + i * 80), AY = Q + 64 - Z; const bool bO = Over(AX, AY, Z, Z); Tex(*Moba::IconeSort(H, i), AX, AY, Z, Z, FLinearColor::White); Cadre(AX - 1, AY - 1, Z + 2, Z + 2, bO ? GoldHi : Hex(0x8A6F3C), bO ? 2 : 1); if (bO) { Tooltip(i < 0 ? D.PassifNom : D.Abilities[i].Name, FString(), i < 0 ? D.Passif : D.Abilities[i].Desc, AX + Z / 2, AY - 8); } Click(AX, AY, Z, Z, EAct::Onglet, 21); }
		const TArray<Moba::FChroma>& Cs = Moba::Chromas(); Text(TEXT("Tenues"), X, SH - 208, 17, Gold, 0, Bold, true);
		for (int32 c = 0; c < Cs.Num(); ++c) { const float Z = 62, TX = X + c * (Z + 14), TY = SH - 188; const bool bS = M.Chroma[H] == c, bA = M.ATenue(H, c), bO = Over(TX, TY, Z, Z); Remplit(Im(TEXT("P"), H), c, TX, TY, Z, Z, bA ? FLinearColor::White : FLinearColor(0.42f, 0.42f, 0.46f), 1); Cadre(TX - 1, TY - 1, Z + 2, Z + 2, bS ? Teal : (bO ? GoldHi : Hex(0x6B5630)), bS || bO ? 2 : 1); if (!bA) { Glyph(TEXT("Cadenas"), TX + Z / 2, TY + Z / 2, 22, Hex(0xE8DCBA)); } if (bO) { Text(bA ? FString(Cs[c].Nom) : FString::Printf(TEXT("%s  ·  %d essences"), Cs[c].Nom, FMobaProfil::PrixChroma), X, SH - 106, 16, GoldHi, 0, Body, true); } Click(TX, TY, Z, Z, EAct::ChromaPick, c); }
		return;
	}
	static float Long[2] = {}; const int32 Pg = Ong[2] - 1; Q -= Defile(46 + Pg, X, Haut, W + 26, Bas - Haut, Long[Pg], 90); const float Q0 = Q;
	auto Vu = [&](float H1) { Al = Estompe(Q, H1, Haut - 6, Bas); return Al > 0.02f; };
	if (Pg == 0)
	{
		const int32 NA = D.Abilities.Num();
		for (int32 i = -1; i < NA; ++i)
		{
			const FMobaAbility* Ab = i < 0 ? nullptr : &D.Abilities[i]; const FString& T = i < 0 ? D.Passif : Ab->Desc; const float Hh = FMath::Max(70.f, Wrap(T, 0, 0, W - 88, 16, Bone, false) + 54);
			if (Vu(Hh)) { Tex(*Moba::IconeSort(H, i), X, Q, 64, 64, FLinearColor::White); Cadre(X - 1, Q - 1, 66, 66, Hex(0x8A6F3C)); if (i >= 0) { Tient(MobaOpt::Nom(Tq[i < 4 ? i : i - 4]), X + 6, Q + 54, 54, 15, Ivory, 0, Bold); } Tient(i < 0 ? D.PassifNom : Ab->Name, X + 84, Q + 12, W - 90, 21, GoldHi, 0, Deco); Text(i < 0 ? FString(TEXT("Capacité passive")) : FString::Printf(TEXT("%s%.0f s de recharge"), i > 3 ? TEXT("Autre forme  ·  ") : TEXT(""), Ab->CD) + (Ab->Mana > 0 ? FString::Printf(TEXT("  ·  %d mana"), (int32)Ab->Mana) : FString()), X + 84, Q + 34, 14, Hex(0x7FB9DA), 0, Body, true); Wrap(T, X + 84, Q + 46, W - 88, 16, Bone); } Q += Hh;
		}
	}
	else
	{
		TArray<FString> Ps; (D.Recit.IsEmpty() ? D.Story : D.Recit).ParseIntoArray(Ps, TEXT("|")); for (const FString& P : Ps) { const float Hh = Wrap(P, 0, 0, W, 17.5f, Ivory, false) + 18; Al = FMath::Clamp(FMath::Min((Q + Hh - Haut) / 60, (Bas - Q) / 60), 0.f, 1.f); if (Al > 0.02f) { Wrap(P, X, Q, W, 17.5f, Ivory); } Q += Hh; }
		if (D.Liens.Num()) { if (Vu(30)) { Text(TEXT("Liens"), X, Q + 14, 18, Gold, 0, Bold, true); } Q += 34; }
		for (const FString& L : D.Liens) { FString N, T; if (!L.Split(TEXT(" : "), &N, &T)) { continue; } const int32 Hx = Moba::Heroes().IndexOfByPredicate([&](const FMobaHeroDef& E) { return E.Name == N; }); if (Vu(56) && Hx >= 0) { const bool bO = Over(X, Q, W, 54); Portrait(Hx, X + 26, Q + 27, 23, bO ? GoldHi : Hex(0x8A6F3C)); Text(N, X + 64, Q + 14, 17, bO ? GoldHi : Ivory, 0, Bold, true); Wrap(T, X + 64, Q + 24, W - 66, 14.5f, Bone); if (Al > 0.5f) { Click(X, Q, W, 54, EAct::Voir, Hx); } } Q += 66; }
	}
	Long[Pg] = Q - Q0 + 30; Al = 1;
}
/** Liste des champions a gauche d'une page, qui defile. */
void AMobaHUD::ColonneHeros(float X, float Haut, float Bas)
{
	const TArray<FMobaHeroDef>& Hs = Moba::Heroes(); const float D0 = Defile(44, X, Haut, 214, Bas - Haut, (Hs.Num() + 1) * 48 + 12, 96);
	for (int32 i = -1; i < Hs.Num(); ++i)
	{
		const float CY = Haut + 30 + (i + 1) * 48 - D0; Al = Estompe(CY - 23, 46, Haut, Bas); if (Al <= 0.02f) { continue; } const bool bS = FiltreH == i, bO = Over(X, CY - 23, 194, 46); if (bS || bO) { Tex(TEXT("T_UI_FadeS"), X, CY - 23, 194, 46, Hex(0xC8923C, bS ? 0.28f : 0.14f)); }
		if (i >= 0) { Portrait(i, X + 30, CY, 18, Hex(0x6B5630)); } else { Glyph(TEXT("Toutes"), X + 30, CY, 24, Gold); } Text(i < 0 ? FString(TEXT("Tous")) : Hs[i].Name, X + 60, CY, 17, bS ? GoldHi : Bone, 0, Bold, true); if (Al > 0.5f) { Click(X, CY - 23, 194, 46, EAct::FiltreHero, i); }
	}
	Al = 1;
}
void AMobaHUD::DrawCollection()
{
	FMobaProfil& M = Moi(); const TArray<FMobaHeroDef>& Hs = Moba::Heroes(); const TArray<Moba::FChroma>& Cs = Moba::Chromas();
	if (VoirHero >= 0)
	{
		Cover(Im(TEXT("F"), VoirHero), 1.03f, Drift * -26, FLinearColor::White, M.Chroma[VoirHero]); Tex(TEXT("T_UI_FadeH"), 0, 0, SW * 0.62f, SH, A(Encre, 0.96f)); Tex(TEXT("T_UI_FadeV"), 0, SH - 300, SW, 300, A(Encre, 0.8f)); Embers(18, FMath::Lerp(Hs[VoirHero].Accent, Hex(0xFFD9A0), 0.35f), 0.3f, 1);
		RoundButton(TEXT("Undo"), 62, 134, 21, EAct::Voir, -1); Text(TEXT("Tous les champions"), 96, 134, 16, Mist, 0, Body, true); DrawFiche(96, 176, VoirHero, 560);
		int32 Hv = -1; const float GH0 = SH / 2 - 306, GHh = 700, DG = Defile(49, SW - 236, GH0, 222, GHh, FMath::DivideAndRoundUp(Hs.Num(), 3) * 68 + 8, 136); for (int32 h = 0; h < Hs.Num(); ++h) { const float CX = SW - 60 - (2 - h % 3) * 68, CY = GH0 + 38 + (h / 3) * 68 - DG; Al = Estompe(CY - 32, 64, GH0, GH0 + GHh); if (Al <= 0.02f) { continue; } const bool bS = h == VoirHero, bO = Over(CX - 32, CY - 32, 64, 64); if (bO) { Hv = h; } Portrait(h, CX, CY, 28, bS || bO ? GoldHi : Hex(0x6B5630), !bS && !bO); if (Al > 0.5f) { Click(CX - 32, CY - 32, 64, 64, EAct::Voir, h); } } Al = 1; if (Hv >= 0) { Text(Hs[Hv].Name, SW - 126, SH / 2 - 330, 21, GoldHi, 1, Deco, true); }
		return;
	}
	Cover(TEXT("T_UI_Accueil"), 1.06f, Drift * -12, FLinearColor(0.20f, 0.22f, 0.29f, 1)); Tex(TEXT("T_UI_Vignette"), 0, 0, SW, SH, FLinearColor(0, 0, 0, 0.8f)); const float X = FMath::Max(48.f, SW / 2 - 820), W = SW - 2 * X, Top = 178, Bas = SH - 16; Sous({ TEXT("Champions"), TEXT("Apparences"), TEXT("Runes"), TEXT("Sorts d'invocateur"), TEXT("Icônes") }, 0, X, 130); Rect(X, 158, W, 1, Hex(0x6B5630, 0.7f));
	if (Ong[0] == 0)
	{
		for (int32 i = 0; i < 7; ++i) { const float IX = X + 18 + i * 46; const bool bS = i == 0 ? FiltreRole < 0 : FiltreRole == i; if (Signe(RolesG[i], IX, Top + 24, 25, EAct::Filtre, i, bS)) { Text(Roles[i], X + 18 + 7 * 46, Top + 24, 15, GoldHi, 0, Body, true); } } Zone(5, TEXT("Chercher un champion"), X + W - 280, Top + 6, 254, 36);
		const FString Mot = Nu(Textes[5].TrimStartAndEnd()); TArray<int32> Lh; for (int32 h = 0; h < Hs.Num(); ++h) { if ((FiltreRole <= 0 || RoleDe(h) == FiltreRole) && (Mot.IsEmpty() || Nu(Hs[h].Name).Contains(Mot) || Nu(Hs[h].Title).Contains(Mot) || Nu(MobaLangue::Tr(Hs[h].Title)).Contains(Mot))) { Lh.Add(h); } }
		const int32 Cols = 8; const float Gap = 16, CW = (W - 26 - (Cols - 1) * Gap) / Cols, CH = CW * 600 / 340, Rh = CH + 42, T2 = Top + 58, D0 = Defile(43, X, T2, W, Bas - T2, FMath::DivideAndRoundUp(Lh.Num(), Cols) * Rh + 10, Rh * 0.6f);
		for (int32 i = 0; i < Lh.Num(); ++i)
		{
			const int32 h = Lh[i]; const float CX = X + (i % Cols) * (CW + Gap), Y = T2 + 12 + (i / Cols) * Rh - D0; Al = Estompe(Y - 6, CH + 12, T2, Bas); if (Al <= 0.02f) { continue; } const float E = Ease(Key(1700, h), Over(CX, FMath::Max(Y, T2), CW, CH) ? 1 : 0, 12); float F = 0; const int32 R = M.RangDe(h, &F);
			if (E > 0) { Tex(TEXT("T_UI_Glow"), CX - 40, Y - 36, CW + 80, CH + 72, A(Teal, 0.24f * E)); } CarteHero(h, M.Chroma[h], CX, Y - 5 * E, CW, Hs[h].Name, Hs[h].Role, E, 0.80f + 0.20f * E); if (M.Maitrise[h] > 0) { Bar(CX + 18, Y + CH + 8, CW - 36, 5, F, R >= 7 ? GoldHi : Hex(0xB48A3E)); } if (Al > 0.4f) { Click(CX, FMath::Max(Y, T2), CW, CH, EAct::Voir, h); }
		}
		Al = 1; if (!Lh.Num()) { Text(TEXT("Aucun champion ne correspond."), SW / 2, T2 + 80, 18, Mist, 1, Body, true); }
	}
	else if (Ong[0] == 1)
	{
		// Colonne de gauche : tous, puis chaque champion ; a droite, les tenues
		ColonneHeros(X, Top + 46, Bas);
		{ const float CY = Top + 26; const bool bO = Over(X, CY - 18, 200, 36); Coche(bMien, X + 22, CY, 19, bO); Text(TEXT("Seulement les miennes"), X + 50, CY, 15.5f, bO ? Ivory : Bone, 0, Body, true); Click(X, CY - 18, 200, 36, EAct::Mien); }
		const float GX = X + 236, GW = W - 236 - 26, CW = 232, CH = 148, Gap = 16; const int32 Cols = FMath::Max(1, FMath::FloorToInt((GW + Gap) / (CW + Gap))); TArray<int32> L; for (int32 h = 0; h < Hs.Num(); ++h) { for (int32 c = 0; c < 7; ++c) { if ((FiltreH < 0 || FiltreH == h) && (!bMien || M.ATenue(h, c))) { L.Add(h * 10 + c); } } }
		const float D0 = Defile(41, GX, Top, GW, Bas - Top, FMath::DivideAndRoundUp(L.Num(), Cols) * (CH + Gap) + 10, CH + Gap);
		for (int32 i = 0; i < L.Num(); ++i)
		{
			const int32 h = L[i] / 10, c = L[i] % 10; const float CX = GX + (i % Cols) * (CW + Gap), Y = Top + 8 + (i / Cols) * (CH + Gap) - D0; Al = Estompe(Y, CH, Top, Bas); if (Al <= 0.02f) { continue; } const bool bA = M.ATenue(h, c), bS = M.Chroma[h] == c; const float E = Ease(Key(1710, L[i]), Over(CX, Y, CW, CH) ? 1 : 0), Lu = bA ? 0.80f + 0.2f * E : 0.32f + 0.2f * E;
			Remplit(Im(TEXT("F"), h), c, CX, Y, CW, CH, FLinearColor(Lu, Lu, Lu, 1), 1920.f / 1080, 0.60f, 0.35f, 1.3f + 0.05f * E); Tex(TEXT("T_UI_FadeV"), CX, Y + CH * 0.5f, CW, CH * 0.5f, FLinearColor(0, 0, 0, 0.92f)); Cadre(CX, Y, CW, CH, bS ? Teal : FMath::Lerp(Hex(0x5A4A2A), GoldHi, E), bS ? 2 : 1); Text(FString::Printf(TEXT("%s %s"), *Hs[h].Name, Cs[c].Nom), CX + 12, Y + CH - 18, 16, E > 0.3f ? GoldHi : Ivory, 0, Bold, true); if (!bA) { Glyph(TEXT("Cadenas"), CX + CW - 22, Y + CH - 20, 18, Hex(0xD8CCAA)); } if (bS) { Glyph(TEXT("Coche"), CX + CW - 22, Y + 20, 18, Teal); }
			if (Al > 0.5f) { if (bA) { Click(CX, Y, CW, CH, EAct::Voir, h); } else { Click(CX, Y, CW, CH, EAct::Achat, L[i]); } }
		}
		Al = 1;
	}
	else if (Ong[0] == 2)
	{
		// Pages a gauche, editeur a droite
		TArray<FMobaPage>& L = MobaPages::Toutes(); Text(TEXT("Mes pages"), X + 6, Top + 22, 17, Gold, 0, Bold, true);
		for (int32 i = 0; i < L.Num(); ++i) { const float CY = Top + 66 + i * 52; const bool bS = MobaPages::Active() == i, bO = Over(X, CY - 24, 214, 48); if (bS || bO) { Tex(TEXT("T_UI_FadeS"), X, CY - 24, 214, 48, Hex(0xC8923C, bS ? 0.30f : 0.14f)); } if (bS) { Rect(X, CY - 24, 3, 48, GoldHi); } const FMobaPage P = i == 0 ? MobaPages::Conseil(M.Hero) : L[i]; RondImage(FString::Printf(TEXT("T_UI_R%d%d"), P.V1, P.R1[0]), X + 30, CY, 19, FLinearColor::White); Tient(P.Nom, X + 58, CY, 150, 16, bS ? GoldHi : Bone, 0, Bold); Click(X, CY - 24, 214, 48, EAct::PagePick, i); }
		DrawRunes(X + 232, Top + 4, W - 232, FMath::Min(870.f, Bas - Top - 8), false);
	}
	else if (Ong[0] == 3)
	{
		const TArray<FMobaInvo>& L = Moba::Invocateurs(); const float Gap = 14, CW = FMath::Min(420.f, (W - 3 * Gap) / 4), CH = 162, X0 = SW / 2 - (4 * CW + 3 * Gap) / 2, Y0 = Top + 8;
		for (int32 i = 0; i < L.Num(); ++i) { const float CX = X0 + (i % 4) * (CW + Gap), Y = Y0 + (i / 4) * (CH + Gap); Pane(CX, Y, CW, CH, 0.95f, 1); Tex(*Im(TEXT("S"), i), CX + 16, Y + 18, 64, 64, FLinearColor::White); Cadre(CX + 15, Y + 17, 66, 66, Hex(0x8A6F3C)); Tient(L[i].Nom, CX + 96, Y + 28, CW - 108, 21, GoldHi, 0, Deco); Text(FString::Printf(TEXT("%.0f s de recharge"), L[i].CD), CX + 96, Y + 51, 13.5f, Hex(0x7FB9DA), 0, Body, true); Wrap(L[i].Desc, CX + 96, Y + 62, CW - 110, 14, Bone); }
	}
	else
	{
		const float Z = 118, Gap = 38; const int32 Cols = 10, NH = FMath::Min(Hs.Num(), FMobaProfil::NbHeros), NI = FMobaProfil::NbHeros + 5 + NH; const float X0 = SW / 2 - (Cols * (Z + Gap) - Gap) / 2, Y0 = Top + 20 - Defile(45, X, Top, W, Bas - Top, FMath::DivideAndRoundUp(FMobaProfil::NbIcones, Cols) * (Z + 78) + 20, Z + 78); int32 Place = 0;
		for (int32 i = 0; i < NI; ++i) { if (i >= NH && i < FMobaProfil::NbHeros) { continue; } const float CX = X0 + (Place % Cols) * (Z + Gap) + Z / 2, CY = Y0 + (Place / Cols) * (Z + 78) + Z / 2; ++Place; Al = Estompe(CY - Z / 2, Z + 40, Top, Bas); if (Al <= 0.02f) { continue; } const bool bA = M.AIcone(i), bS = M.Icone == i, bO = Over(CX - Z / 2, CY - Z / 2, Z, Z); if (bS) { Tex(TEXT("T_UI_Glow"), CX - Z, CY - Z, 2 * Z, 2 * Z, A(Teal, 0.4f)); } const float Lu = bA ? (bO || bS ? 1.f : 0.8f) : 0.30f; RondIcone(i, CX, CY, Z * 0.43f, FLinearColor(Lu, Lu, Lu, 1), 1.04f); Tex(bS ? TEXT("T_UI_CRondS") : TEXT("T_UI_CRond"), CX - Z / 2, CY - Z / 2, Z, Z, FLinearColor(1, 1, 1, bA ? 1.f : 0.6f)); Tient(FMobaProfil::NomIcone(i), CX, CY + Z / 2 + 16, Z + 26, 15.5f, bS ? GoldHi : Bone, 1); if (!bA) { Essences(FMobaProfil::PrixIcone, CX, CY + Z / 2 + 38, 14, Ivory, 1); } if (Al > 0.4f) { Click(CX - Z / 2, CY - Z / 2, Z, Z, EAct::Icone, i); } } Al = 1;
	}
}
void AMobaHUD::DrawMagasin()
{
	FMobaProfil& M = Moi(); const TArray<FMobaHeroDef>& Hs = Moba::Heroes(); const TArray<Moba::FChroma>& Cs = Moba::Chromas(); Cover(TEXT("T_UI_Accueil"), 1.06f, Drift * -12, FLinearColor(0.20f, 0.22f, 0.29f, 1)); Tex(TEXT("T_UI_Vignette"), 0, 0, SW, SH, FLinearColor(0, 0, 0, 0.8f));
	const float X = FMath::Max(48.f, SW / 2 - 820), W = SW - 2 * X, Top = 178, Bas = SH - 16; Sous({ TEXT("Apparences"), TEXT("Icônes") }, 1, X, 130); Text(TEXT("Tout s'achète avec l'essence gagnée en jouant."), X + W, 130, 15.5f, Mist, 2, Body, true); Rect(X, 158, W, 1, Hex(0x6B5630, 0.7f)); TArray<int32> L;
	if (Ong[1] == 0)
	{
		ColonneHeros(X, Top, Bas);
		for (int32 c = 1; c < 7; ++c) { for (int32 h = 0; h < Hs.Num(); ++h) { if (FiltreH < 0 || FiltreH == h) { L.Add(h * 10 + (FiltreH < 0 ? (c - 1 + h) % 6 + 1 : c)); } } }
	}
	else { for (int32 i = FMobaProfil::NbHeros; i < FMobaProfil::NbHeros + 5 + FMath::Min(Hs.Num(), FMobaProfil::NbHeros); ++i) { L.Add(1000 + i); } }
	const bool bIc = Ong[1] == 1; const float GX = bIc ? X : X + 236, GW = W - (bIc ? 0 : 236) - 26, CW = 232, CH = bIc ? 262 : 330, Gap = 18; const int32 Cols = FMath::Max(1, FMath::FloorToInt((GW + Gap) / (CW + Gap))); const float D0 = Defile(42, GX, Top, GW, Bas - Top, FMath::DivideAndRoundUp(L.Num(), Cols) * (CH + Gap) + 10, (CH + Gap) * 0.6f);
	for (int32 i = 0; i < L.Num(); ++i)
	{
		const float CX = GX + (i % Cols) * (CW + Gap), Y = Top + 8 + (i / Cols) * (CH + Gap) - D0; Al = Estompe(Y, CH, Top, Bas); if (Al <= 0.02f) { continue; } const int32 h = L[i] / 10, c = L[i] % 10, Ic = L[i] - 1000; const bool bA = bIc ? M.AIcone(Ic) : M.ATenue(h, c); const int32 Prix = bIc ? FMobaProfil::PrixIcone : FMobaProfil::PrixChroma; const float E = Ease(Key(1720, L[i]), Over(CX, Y, CW, CH) ? 1 : 0), Lu = (bA ? 0.45f : 0.86f) + 0.14f * E;
		Rect(CX, Y, CW, CH, A(Encre, 0.96f)); const float IH = CH - 78; if (bIc) { RondIcone(Ic, CX + CW / 2, Y + IH / 2 + 8, 66, FLinearColor(Lu, Lu, Lu, 1), 1.04f); Tex(TEXT("T_UI_CRond"), CX + CW / 2 - 78, Y + IH / 2 + 8 - 78, 156, 156, FLinearColor::White); } else { Remplit(Im(TEXT("K"), h), c, CX, Y, CW, IH, FLinearColor(Lu, Lu, Lu, 1), 432.f / 704, 0.5f, 0.24f, 1.05f + 0.04f * E); Tex(TEXT("T_UI_FadeV"), CX, Y + IH * 0.6f, CW, IH * 0.4f, A(Encre, 1)); }
		Cadre(CX, Y, CW, CH, FMath::Lerp(Hex(0x5A4A2A), GoldHi, E)); Tient(bIc ? FMobaProfil::NomIcone(Ic) : FString::Printf(TEXT("%s %s"), *Hs[h].Name, Cs[c].Nom), CX + CW / 2, Y + CH - 58, CW - 24, 18.5f, E > 0.3f ? GoldHi : Ivory, 1, Deco); if (bA) { Text(TEXT("Déjà à vous"), CX + CW / 2, Y + CH - 27, 15, Mist, 1, Body, true); } else { Essences(Prix, CX + CW / 2, Y + CH - 27, 18, M.Essence >= Prix ? Ivory : Hex(0xC98C84), 1); if (Al > 0.5f) { Click(CX, Y, CW, CH, EAct::Achat, L[i]); } }
	}
	Al = 1;
}
void AMobaHUD::DrawAchat()
{
	FMobaProfil& M = Moi(); const bool bIc = AchatH == 100; const int32 Prix = bIc ? FMobaProfil::PrixIcone : FMobaProfil::PrixChroma; const float W = 620, H = 420, X = SW / 2 - W / 2, Y = SH / 2 - H / 2; const bool bOk = M.Essence >= Prix;
	Rect(0, 0, SW, SH, FLinearColor(0, 0.001f, 0.003f, 0.78f)); Click(0, 0, SW, SH, EAct::AchatNon); Frame(X, Y, W, H); Click(X, Y, W, H, EAct::Block);
	if (bIc) { RondIcone(AchatC, X + 130, Y + 180, 84, FLinearColor::White, 1.04f); Tex(TEXT("T_UI_CRondS"), X + 30, Y + 80, 200, 200, FLinearColor::White); } else { Remplit(Im(TEXT("K"), AchatH), AchatC, X + 24, Y + 24, 214, 372, FLinearColor::White, 432.f / 704, 0.5f, 0.4f); Cadre(X + 24, Y + 24, 214, 372, Hex(0x8A6F3C)); }
	const float TX = X + 268, TW = W - 268 - 30; Text(bIc ? TEXT("Nouvelle icône") : TEXT("Nouvelle tenue"), TX, Y + 50, 16, Mist, 0, Body, true); Tient(bIc ? FMobaProfil::NomIcone(AchatC) : FString::Printf(TEXT("%s %s"), *Moba::Heroes()[AchatH].Name, Moba::Chromas()[AchatC].Nom), TX, Y + 86, TW, 33, GoldHi, 0, Deco); Rect(TX, Y + 118, TW, 1, Hex(0x6B5630, 0.6f));
	Text(TEXT("Prix"), TX, Y + 150, 17, Bone, 0, Body, true); Essences(Prix, TX + TW, Y + 150, 18, Ivory, 2); Text(TEXT("Vous avez"), TX, Y + 184, 17, Bone, 0, Body, true); Essences(M.Essence, TX + TW, Y + 184, 18, bOk ? Ivory : Hex(0xE0705E), 2);
	Text(bOk ? FString::Printf(TEXT("Il vous restera %d essences."), M.Essence - Prix) : FString::Printf(TEXT("Il manque %d essences : jouez pour en gagner."), Prix - M.Essence), TX, Y + 224, 15, bOk ? Mist : Hex(0xE0A090), 0, Body, true); Button(TEXT("Acheter"), TX, Y + 256, TW, 66, EAct::AchatOk, 0, true, bOk); Button(TEXT("Annuler"), TX, Y + 334, TW, 54, EAct::AchatNon);
}

// ================================================================= Chargement et fin
/** Trois cartes en haut, trois en bas, comme sur LoL. */
void AMobaHUD::DrawLoading()
{
	if (Moba::Carte().Regle == EMobaRegle::Terres) { ChargeTerres(); return; } if (Moba::Carte().Regle == EMobaRegle::Arene) { ChargeArene(); return; } if (Moba::Carte().Regle == EMobaRegle::Nuee) { ChargeNuee(); return; } if (Moba::Carte().Total > 0) { ChargeIle(); return; }
	Rect(0, 0, SW, SH, FLinearColor::Black); Cover(TEXT("T_UI_Accueil"), 1.06f, Drift * -14, FLinearColor(0.26f, 0.27f, 0.34f, 1)); Tex(TEXT("T_UI_Vignette"), 0, 0, SW, SH, FLinearColor(0, 0, 0, 0.9f)); Tex(TEXT("T_UI_FadeV"), 0, 0, SW, SH * 0.5f, A(BlueC, 0.10f), 0, 1, 1, 0); Tex(TEXT("T_UI_FadeV"), 0, SH * 0.5f, SW, SH * 0.5f, A(RedC, 0.10f)); Embers(18, Hex(0xFFA040));
	const int32 Eq = Moba::Carte().Equipe; const float Gap = Eq > 3 ? 34 : 88, W = FMath::Min((SH - 92) / 2 * 340 / 600, (SW - 60 - (Eq - 1) * Gap) / Eq), HH = W * 600 / 340, K = W / 340; static const int32 Or3[3] = { 1, 0, 2 }, Or5[5] = { 3, 1, 0, 2, 4 }; const float Pc = G->LoadProgress();
	for (int32 T = 0; T < 2; ++T)
	{
		for (int32 k = 0; k < Eq; ++k)
		{
			const int32 i = T * Eq + (T == 0 ? (Eq > 3 ? Or5[k] : Or3[k]) : k); if (!G->Roster.IsValidIndex(i)) { continue; } const int32 h = G->Roster[i]; const bool bMoi = i == 0; const float E = Ease(Key(1800, i), 1, 4.f + k), X = SW / 2 - (Eq * W + (Eq - 1) * Gap) / 2 + k * (W + Gap), Y = T == 0 ? 12 - 60 * (1 - E) : SH - 12 - HH + 60 * (1 - E); Al = E; const FLinearColor C = T == 0 ? BlueC : RedC;
			Tex(TEXT("T_UI_Glow"), X - 60, Y - 40, W + 120, HH + 80, A(bMoi ? Gold : C, bMoi ? 0.30f : 0.14f)); const FString Np = NomPlace(i); CarteHero(h, G->Gens.IsValidIndex(i) ? G->Gens[i].Chroma : (bMoi ? Moi().Chroma[h] : 0), X, Y, W, Moba::Heroes()[h].Name, bMoi ? Moi().Nom : !Np.IsEmpty() ? Np : FString::Printf(TEXT("%s %d"), T == 0 ? TEXT("Allié") : TEXT("Adversaire"), T == 0 ? i : i - Eq + 1), bMoi ? 1.f : 0.f, 1); if (T == 1) { Rect(X + 13 * K, Y + 505 * K, W - 26 * K, 79 * K, Hex(0x8A1E1E, 0.42f)); Tient(Moba::Heroes()[h].Name, X + W / 2, Y + 532 * K, W - 44 * K, 32 * K, Bone, 1, Deco); if (!Np.IsEmpty()) { Tient(Np, X + W / 2, Y + 565 * K, W - 44 * K, FMath::Max(12.f, 17 * K), Mist, 1); } }
			// Sorts, rune majeure et poste, le long du bord bas de l'illustration
			const FMobaPage P = G->Gens.IsValidIndex(i) ? G->Gens[i].Page : (bMoi ? MobaPages::Pour(h) : MobaPages::Conseil(h)); const float SY = Y + 500 * K - 44; Tex(TEXT("T_UI_FadeV"), X + 13 * K, SY - 40, W - 26 * K, 500 * K - (SY - 40 - Y), FLinearColor(0, 0, 0, 0.85f)); for (int32 s = 0; s < 2; ++s) { const float SX = X + 24 * K + s * 38; Tex(*Im(TEXT("S"), G->Sorts[i][s]), SX, SY, 33, 33, FLinearColor::White); Cadre(SX, SY, 33, 33, Hex(0x8A6F3C)); }
			RondImage(FString::Printf(TEXT("T_UI_R%d%d"), P.V1, P.R1[0]), X + 24 * K + 96, SY + 16, 18, FLinearColor::White); RondImage(Im(TEXT("RV"), P.V2), X + 24 * K + 122, SY + 23, 9, FLinearColor::White); if (G->Postes.IsValidIndex(i) && Moba::Carte().Regle == EMobaRegle::Classique) { Glyph(PosteG[FMath::Clamp((int32)G->Postes[i], 0, 4)], X + W - 24 * K - 14, SY + 17, 24, A(Ivory, 0.9f)); }
			// Chacun charge a son rythme ; le plus lent finit avec la partie
			const float Q = FMath::Clamp(Pc * (1.f + 0.16f * FMath::Frac(FMath::Sin(i * 7.31f + h) * 43758.5f)), 0.f, 1.f), F = Ease(Key(1810, i), bMoi ? Pc : ChargePlace(i, Q), 5); Rect(X + 13 * K, Y + 497 * K, (W - 26 * K) * F, 2.5f, T == 0 ? Hex(0x5CB8F0) : Hex(0xF0705E)); Text(FString::Printf(TEXT("%d %%"), FMath::RoundToInt(F * 100)), X + W - 24 * K, Y + 30 * K, 14, Ivory, 2, Bold, true); Al = 1;
		}
	}
	const float L = 330; Rect(SW / 2 - 700, SH / 2, 700 - L / 2, 1, Hex(0x8A6F3C, 0.8f)); Rect(SW / 2 + L / 2, SH / 2, 700 - L / 2, 1, Hex(0x8A6F3C, 0.8f)); Text(Moba::Carte().Nom, SW / 2, SH / 2, 25, GoldHi, 1, Deco, true);
}
void AMobaHUD::DrawEnd()
{
	const bool bWin = G->Winner == EMobaTeam::Blue; const FLinearColor C = bWin ? Hex(0xFFB24A) : RedC; Hits.Reset(); Zones.Reset(); const float E = Ease(4, 1, 3); Click(0, 0, SW, SH, EAct::Block); FMobaProfil& M = Moi(); const float CX = SW / 2;
	if (!bFin)
	{
		Al = E; Rect(0, 0, SW, SH, FLinearColor(0.001f, 0.0015f, 0.003f, 0.62f)); Embers(30, C); const float W = 980 * (1.25f - 0.25f * E), H = W * 400 / 1100, CY = SH * 0.5f - 90; Tex(TEXT("T_UI_Glow"), CX - 760, CY - 280, 1520, 560, A(C, 0.24f)); if (G->Survie && !bWin) { TitreIle(CX, CY, 110); } else if (G->Arene() && !bWin) { TitreArene(CX, CY, 110); } else { Tex(MobaLangue::Active() ? (bWin ? TEXT("T_UI_VictoireEn") : TEXT("T_UI_DefaiteEn")) : (bWin ? TEXT("T_UI_Victoire") : TEXT("T_UI_Defaite")), CX - W / 2, CY - H / 2, W, H, FLinearColor::White); }
		if (G->Survie) { BoutonLobby(CX - 350, SH * 0.5f + 190, 340, 80); Button(TEXT("Voir les résultats"), CX + 10, SH * 0.5f + 190, 340, 80, EAct::Suite); Al = 1; return; }
		Button(TEXT("Continuer"), CX - 170, SH * 0.5f + 190, 340, 80, EAct::Suite, 0, true); Al = 1; return;
	}
	if (DrawHonneur()) { return; } const float E2 = Ease(Key(1820), 1, Co() ? 2 : 4), Y = SH / 2 - 470; const int32 h = G->PlayerHero ? G->PlayerHero->HeroIdx : 0; Rect(0, 0, SW, SH, FLinearColor::Black); Cover(Im(TEXT("F"), h), 1.05f, Drift * -20, FLinearColor(0.34f, 0.34f, 0.38f, 1), M.Chroma[h]); Rect(0, 0, SW, SH, A(Encre, 0.50f)); Tex(TEXT("T_UI_Vignette"), 0, 0, SW, SH, FLinearColor(0, 0, 0, 0.85f)); Al = E2;
	if (G->Survie) { TitreIle(CX, Y + 34, 70); } else if (G->Arene()) { TitreArene(CX, Y + 34, 70); } else Text(bWin ? TEXT("Victoire") : TEXT("Défaite"), CX, Y + 34, 74, bWin ? GoldHi : Hex(0xFF8A7A), 1, Deco, true); Text(FString::Printf(TEXT("%s  ·  %s  ·  %s"), Moba::Carte().Nom, TypeJoue(), *Clock(G->MatchTime)), CX, Y + 92, 18, Bone, 1, Body, true); Divider(CX, Y + 122, 460); DrawScores(Y + 160);
	// Ce que la partie rapporte
	Al = FMath::Min(1.f, E2 * 2); const float GY = Y + (Moba::Carte().Equipe > 3 ? 584 : 500), W = 1180, X = CX - W / 2, GH = 210; const UMobaEnLigne* Le = UMobaEnLigne::Get(this); const bool bLui = Le && Le->EnPartie() && !Le->PartieDuCentral(), bSans = bLui && !(Co() && Co()->Manche);
	if (Co()) { if (!bSans) { DrawGains(X, GY, W, GH, FMath::Clamp((E2 - 0.3f) / 0.7f, 0.f, 1.f)); BilanVu = Co()->Bilan.Partie; } if (G->Survie) { BoutonsIle(CX, GY + GH + 44); return; } Button(bLui ? TEXT("Retour au salon") : TEXT("Rejouer"), CX - 310, GY + GH + 44, 300, 76, EAct::Replay, 0, true); Button(TEXT("Accueil"), CX + 10, GY + GH + 44, 300, 76, EAct::Leave); Al = 1; return; }
	Pane(X, GY, W, GH, 0.96f, 1); const float P = FMath::Clamp((E2 - 0.4f) / 0.6f, 0.f, 1.f); const bool bNiv = M.Niveau > M.NiveauAvant; const int32 Nx = M.XPTotal();
	IconeJoueur(M.Icone, M.Niveau, X + 100, GY + 100, 48); Tient(MobaLangue::Nom(M.Nom), X + 186, GY + 62, 220, 25, Ivory, 0, Deco); Text(bNiv ? FString::Printf(TEXT("Niveau %d atteint !"), M.Niveau) : FString::Printf(TEXT("Niveau %d"), M.Niveau), X + 186, GY + 94, 17, bNiv ? GoldHi : Mist, 0, Bold, true); Bar(X + 186, GY + 116, 240, 11, (float)M.XP / Nx * P, Hex(0x2FA6B4)); Text(FString::Printf(TEXT("+%d expérience"), M.GainXP), X + 186, GY + 148, 16, Hex(0x7FD8E8), 0, Bold, true);
	Rect(X + 480, GY + 30, 1, GH - 60, Hex(0x6B5630, 0.6f)); Tex(TEXT("T_UI_CEssence"), X + 536, GY + 58, 64, 64, FLinearColor::White); Text(FString::Printf(TEXT("+%d"), FMath::RoundToInt(M.GainEssence * P)), X + 616, GY + 90, 38, Ivory, 0, Bold, true); Text(FString::Printf(TEXT("essence  ·  %d en tout"), M.Essence), X + 540, GY + 148, 16, Mist, 0, Body, true); if (G->Nuee()) { Tex(TEXT("T_UI_Coin"), X + 540, GY + 168, 20, 20, FLinearColor::White); Text(FString::Printf(TEXT("+%d  ·  %d pour l’atelier"), M.GainNuee, M.OrNuee), X + 566, GY + 178, 16, Hex(0xE9C878), 0, Bold, true); }
	Rect(X + 800, GY + 30, 1, GH - 60, Hex(0x6B5630, 0.6f)); float F = 0; const int32 R = FMobaProfil::Rang(M.Maitrise[h], &F); Portrait(h, X + 884, GY + 100, 42, FLinearColor(0, 0, 0, 0)); Tex(TEXT("T_UI_CMaitrise"), X + 884 - 58, GY + 100 - 58, 116, 116, FLinearColor::White); Text(FString::Printf(TEXT("Maîtrise de %s"), *Moba::Heroes()[h].Name), X + 958, GY + 62, 19, Ivory, 0, Deco, true); Text(R ? FString::Printf(TEXT("Rang %d"), R) : FString(TEXT("Rang 1 bientôt")), X + 958, GY + 92, 16, GoldHi, 0, Bold, true); Bar(X + 958, GY + 114, 190, 9, F * P, Hex(0xC8923C)); Text(FString::Printf(TEXT("+%d points"), M.GainMaitrise), X + 958, GY + 146, 16, Gold, 0, Bold, true);
	if (G->Survie) { BoutonsIle(CX, GY + GH + 44); return; }
	Button(UMobaEnLigne::Get(this) && UMobaEnLigne::Get(this)->EnPartie() ? TEXT("Retour au salon") : TEXT("Rejouer"), CX - 310, GY + GH + 44, 300, 76, EAct::Replay, 0, true); Button(TEXT("Accueil"), CX + 10, GY + GH + 44, 300, 76, EAct::Leave); Al = 1;
}
