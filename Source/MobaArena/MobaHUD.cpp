#include "MobaHUD.h"
#include "MobaCentral.h"
#include "MobaLangue.h"
#include "MobaNuee.h"
#include "MobaEnLigne.h"
#include "MobaTerresDonnees.h"
#include "MobaMods.h"
#include "MobaArena.h"
#include "MobaCartes.h"
#include "MobaDomination.h"
#include "MobaClient.h"
#include "MobaCompagnons.h"
#include "MobaGameMode.h"
#include "MobaHero.h"
#include "MobaPlayerController.h"
#include "MobaReglages.h"
#include "MobaRunes.h"
#include "MobaSurvie.h"
#include "MobaTerres.h"
#include "MobaArene.h"
#include "MobaSon.h"
#include "MobaUI.h"
#include "MobaVision.h"
#include "MobaWorld.h"
#include "CanvasItem.h"
#include "CanvasTypes.h"
#include "Engine/Canvas.h"
#include "Engine/Engine.h"
#include "Engine/Font.h"
#include "Engine/GameViewportClient.h"
#include "Engine/Texture2D.h"
#include "Fonts/FontMeasure.h"
#include "Framework/Application/SlateApplication.h"
#include "Kismet/KismetSystemLibrary.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Misc/App.h"
#include "Misc/ConfigCacheIni.h"
#include "Hash/CityHash.h"

using namespace MobaUI;

namespace
{
	constexpr float CarteC = 304;
	const TCHAR* Sect = TEXT("MobaArena");
	bool UILog() { static const bool b = FParse::Param(FCommandLine::Get(), TEXT("MobaUILog")); return b; }
	int32 HeroByName(const FString& N) { return Moba::Heroes().IndexOfByPredicate([&](const FMobaHeroDef& D) { return D.Name == N; }); }
	FString Touche(ETouche T) { return MobaOpt::Nom(T); }
	/** Le controle le plus fort que subit une unite. */
	const TCHAR* Etat(const AMobaUnit* U)
	{
		static const TPair<ECC::Type, const TCHAR*> L[] = { { ECC::Supprime, TEXT("Neutralisé") }, { ECC::Air, TEXT("Projeté") }, { ECC::Endormi, TEXT("Endormi") }, { ECC::Charme, TEXT("Charmé") }, { ECC::Peur, TEXT("Effrayé") }, { ECC::Provoque, TEXT("Provoqué") } };
		if (U->StaseT > 0) { return TEXT("Stase"); } for (const auto& P : L) { if (U->CCt[P.Key] > 0) { return P.Value; } } if (U->StunT > 0) { return TEXT("Étourdi"); } if (U->RootT > 0 && U->ProtegeT <= 0) { return TEXT("Immobilisé"); }
		if (U->CCt[ECC::Silence] > 0) { return TEXT("Silence"); } if (U->CCt[ECC::Desarme] > 0) { return TEXT("Désarmé"); } if (U->CCt[ECC::Aveugle] > 0) { return TEXT("Aveuglé"); } if (U->CCt[ECC::Cloue] > 0) { return TEXT("Cloué au sol"); } return U->SlowT > 0 ? TEXT("Ralenti") : nullptr;
	}
}
bool AMobaHUD::bDirectPick = false;
bool AMobaHUD::bDirectChoix = false;

void AMobaHUD::BeginPlay()
{
	Super::BeginPlay();
	Screen = bDirectPick ? EMobaScreen::Salon : EMobaScreen::Accueil; bDirectPick = false;
	MobaOpt::AppliqueTout(this); Vedette = FMobaProfil::Moi().Hero; Moba::FixeCarte(GetWorld()); if (Moba::Essai()) { FMobaProfil::Moi().Carte = Moba::CarteIci(); }
	TailleSolo(); if (bDirectChoix) { bDirectChoix = false; if (FMobaProfil::Moi().Carte == Moba::CarteIci()) { DebutChoix(); } else { Screen = EMobaScreen::Salon; } }
	TourVu = MobaMods::Tour(); Precharge();
	if (UGameViewportClient* V = Moba::Serveur() ? nullptr : GetWorld()->GetGameViewport())
	{
		V->SetHardwareCursor(EMouseCursor::Default, TEXT("Moba/Curseurs/Fleche"), FVector2D(0.05f, 0.05f));
		V->SetHardwareCursor(EMouseCursor::Hand, TEXT("Moba/Curseurs/Attaque"), FVector2D(0.05f, 0.05f));                // un ennemi : l'epee (Art/curseurs_combat.py)
		V->SetHardwareCursor(EMouseCursor::GrabHand, TEXT("Moba/Curseurs/EpeeMode"), FVector2D(0.05f, 0.05f));           // touche d'attaque
		V->SetHardwareCursor(EMouseCursor::GrabHandClosed, TEXT("Moba/Curseurs/EpeeOr"), FVector2D(0.05f, 0.05f));       // la prochaine attaque tue ce sbire
		V->SetHardwareCursor(EMouseCursor::SlashedCircle, TEXT("Moba/Curseurs/EpeeGrise"), FVector2D(0.05f, 0.05f));     // batiment encore protege
		V->SetHardwareCursor(EMouseCursor::CardinalCross, TEXT("Moba/Curseurs/Agir"), FVector2D(0.05f, 0.05f));          // boutique, recolte
		V->SetHardwareCursor(EMouseCursor::Crosshairs, TEXT("Moba/Curseurs/Visee"), FVector2D(0.5f, 0.5f));
	}
}
/** Toutes les images de l'interface sont pretes avant d'etre affichees. */
void AMobaHUD::Precharge()
{
	auto Pre = [this](const FString& N) { if (!Texs.Contains(N)) { Texs.Add(N, Moba::Texture(N)); } };
	const int32 NH = Moba::Heroes().Num();
	for (int32 h = 0; h < NH; ++h) { for (int32 k = -1; k < Moba::Heroes()[h].Abilities.Num(); ++k) { Pre(Moba::IconeSort(h, k)); } for (const TCHAR* K : { TEXT("F"), TEXT("K"), TEXT("P") }) { Pre(FString::Printf(TEXT("T_UI_%s%d"), K, h)); } }
	for (int32 i = 0; i < Moba::Items().Num(); ++i) { Pre(FString::Printf(TEXT("T_UI_I%d"), i)); }
	for (int32 i = 0; i < Moba::Invocateurs().Num(); ++i) { Pre(FString::Printf(TEXT("T_UI_S%d"), i)); }
	for (int32 v = 0; v < Moba::Voies().Num(); ++v) { Pre(FString::Printf(TEXT("T_UI_RV%d"), v)); Pre(FString::Printf(TEXT("T_UI_RB%d"), v)); for (int32 k = 0; k < Moba::RunesParVoie; ++k) { if (Moba::Voies()[v].R[k].Nom) { Pre(FString::Printf(TEXT("T_UI_R%d%d"), v, k)); } } }
	for (int32 i = 0; i < 7; ++i) { Pre(FString::Printf(TEXT("T_UI_RF%d"), i)); }
	static const TCHAR* Noms = TEXT("B0 B1 B2 B3 Accueil Equipe Logo Victoire Defaite VictoireEn DefaiteEn Barre MiniC MiniFond Bandeau Cible Pan PanO PanL Loge LogeO LogeV Bague BagueO Niv Plus VieC Annonce Shadow Vignette Glow Disc Ring RingThin Mask FadeH FadeV FadeS ")
		TEXT("GHome GClock GSwords GMinion GTower GSkull GAltar GPlus GClose GUndo sAD sAP sAR sMR sAS sCD sLS sMS sCR sLT sPM sSO Plaque Ruban Filet Coin BtnA BtnA1 ")
		TEXT("CJouer CJouerS CVerrou CVerrouS CVerrouD CBouton CBoutonS CBoutonD CEntete CSocle CBanniere CBanniereS CCharge CChargeS CNiveau CAccepte CRune CRuneS CRond CRondS CCarre CCarreS CEssence CMaitrise ")
		TEXT("GCombattant GTireur GAssassin GMage GTank GSoutien GToutes GPHaut GPBas GPJungle GPMilieu GPSoutien GSac GPieces GProfil GRouage GLoupe GCadenas GCrayon GCorbeille GDe GChevron GEFil GEDuo GECrane GETemps GEPiece GECible GEDe GEFlamme GCoche GMaison GLivre GGoutte GTrophee GEtoile GCamV GCamL ")
		TEXT("RangN Rang0 Rang1 Rang2 Rang3 Rang4 Rang5 Rang6 Rang7 Rang8 Rang9 Hon0 Hon1 Hon2 Hon3 Hon4 Hon5 CPorte GAmiPlus GDossier GBulle GCouronne GLaurier GBan GEchange GSortie GServeur GPoints GEnvoi GClasse");
	TArray<FString> L; FString(Noms).ParseIntoArray(L, TEXT(" ")); for (const FString& N : L) { Pre(TEXT("T_UI_") + N); } for (int32 i = 0; i < Moba::Cartes().Num(); ++i) { Pre(Moba::Cartes()[i].Mini()); Pre(FString::Printf(TEXT("T_UI_Carte%d"), i)); }
	if (Moba::Carte().Regle == EMobaRegle::Arene) { const FMobaLice& T = Moba::Lice(); for (const FMobaBroderie& B : T.Brod) { Pre(TEXT("T_UI_E_") + B.Cle); } for (const FMobaDonForge& B : T.Forge) { Pre(TEXT("T_UI_E_") + B.Cle); } for (const FMobaDecret& B : T.Decrets) { Pre(TEXT("T_UI_E_") + B.Cle); } }
	if (Moba::Carte().Regle == EMobaRegle::Nuee) { const FMobaNueeD& T = Moba::Nuee(); for (const TArray<FMobaArmeN>* La : { &T.Armes, &T.Evolutions }) { for (const FMobaArmeN& B : *La) { Pre(TEXT("T_UI_E_") + B.Cle); } } for (const TArray<FMobaBonusN>* La : { &T.Passifs, &T.Pactes, &T.Atelier, &T.Faveurs }) { for (const FMobaBonusN& B : *La) { Pre(TEXT("T_UI_E_") + B.Cle); } } Pre(TEXT("T_UI_GTCoeur")); }
	for (int32 i = 0; i < 4; ++i) { Pre(FString::Printf(TEXT("T_UI_NT%d"), i)); }
	if (Moba::Carte().Regle == EMobaRegle::Terres) { for (const FMobaTerreObjet& O : GTerreObjets) { Pre(FString::Printf(TEXT("T_UI_TR_%s"), O.Cle)); } for (const TCHAR* K : { TEXT("TLune"), TEXT("TSoleil"), TEXT("TFaim"), TEXT("TCoeur"), TEXT("TGraine"), TEXT("TMarteau"), TEXT("TPorte"), TEXT("TSac") }) { Pre(FString::Printf(TEXT("T_UI_G%s"), K)); } }
}
void AMobaHUD::Allege()
{
	auto Suit = [](const FString& N, const TCHAR* P) { const int32 L = FCString::Strlen(P); return N.StartsWith(P) && N.Len() > L && FChar::IsDigit(N[L]); };
	for (auto It = Texs.CreateIterator(); It; ++It) { const FString& N = It.Key(); if (Suit(N, TEXT("T_UI_F")) || Suit(N, TEXT("T_UI_K")) || Suit(N, TEXT("T_UI_Carte")) || Suit(N, TEXT("T_UI_NT")) || N == TEXT("T_UI_Accueil") || N == TEXT("T_UI_Equipe")) { It.RemoveCurrent(); } }
}
void AMobaHUD::Son(const TCHAR* N, float Vol) { Moba::Sound2D(this, SonDe(N), Vol); }
/** Un clic general prend le bruit de ce que fait le bouton. */
const TCHAR* AMobaHUD::SonDe(const TCHAR* N) const
{
	const bool bClic = !FCString::Strcmp(N, TEXT("S_Click")), bOui = !FCString::Strcmp(N, TEXT("S_Buff")), bOr = !FCString::Strcmp(N, TEXT("S_Gold")); if (!bClic && !bOui && !bOr) { return N; }
	const EAct A = SonActe < 0 ? EAct::Block : (EAct)SonActe;
	if (bOr) { return A == EAct::SellSel || A == EAct::SellItem || A == EAct::Objet ? TEXT("U_vente") : A == EAct::UndoBuy ? TEXT("U_annule") : A == EAct::AchatOk ? TEXT("U_debloque") : TEXT("U_achat"); }
	if (bOui)
	{
		switch (A)
		{
		case EAct::RankUp: case EAct::Sort: return TEXT("U_rang"); case EAct::Cherche: case EAct::JoCherche: return TEXT("U_cherche"); case EAct::JoAccepte: case EAct::Accepte: return TEXT("U_accepte");
		case EAct::HoDonne: return TEXT("U_honneur"); case EAct::SoInvite: case EAct::SoDemOui: case EAct::InvOui: return TEXT("U_ami"); case EAct::Relance: return TEXT("U_relance"); case EAct::Pret: case EAct::GrLance: return TEXT("U_lance"); default: return TEXT("U_valide");
		}
	}
	switch (A)
	{
	case EAct::Nav: case EAct::Onglet: case EAct::RegPage: case EAct::ShopTab: case EAct::ShopClasse: case EAct::ShopFiltre: case EAct::Filtre: case EAct::FiltreHero: case EAct::PageCartes: case EAct::PageMenu: case EAct::SvCarte: case EAct::PoOnglet: case EAct::ClOng: case EAct::TerOnglet: return TEXT("U_onglet");
	case EAct::Annule: case EAct::Refuse: case EAct::Resume: case EAct::CloseSettings: case EAct::RuneFerme: case EAct::AchatNon: case EAct::LigneAnnule: case EAct::GrQuitte: case EAct::SoFerme: case EAct::SoFilX: case EAct::SoDemNon: case EAct::InvNon: case EAct::JoArrete: case EAct::JoQuitte: case EAct::JoRefuse: case EAct::JoRecule: case EAct::HoSuite: case EAct::BiFerme: case EAct::Leave: return TEXT("U_retour");
	case EAct::OpenShop: return TEXT("U_boutique"); case EAct::CloseShop: return TEXT("U_ferme"); case EAct::Settings: case EAct::Voir: case EAct::CoOuvre: case EAct::JoInvite: case EAct::SoFils: case EAct::SoOutil: case EAct::PageEdit: return TEXT("U_ouvre");
	case EAct::PickHero: case EAct::Banc: case EAct::Icone: case EAct::ChromaPick: return TEXT("U_choisi"); case EAct::Carte: case EAct::JoMode: case EAct::NuTerre: return TEXT("U_carte"); case EAct::SelectItem: return TEXT("U_prend"); default: return TEXT("U_clic");
	}
}
/** Dans les menus, un tout petit bruit quand la souris arrive sur un bouton. */
void AMobaHUD::SonSurvol()
{
	const bool bMenu = bSettings || (G->Phase == EMobaPhase::Select ? !G->Loading() : (G->Phase == EMobaPhase::Ended || PC->bShopOpen)); int32 V = -1;
	for (int32 i = Hits.Num() - 1; bMenu && i >= 0; --i) { const FHit& H = Hits[i]; if (H.Box.IsInside(Souris)) { if (H.Act != EAct::Block && H.Act != EAct::Minimap && H.Act != EAct::Defile && H.Act != EAct::Ecrire && H.Box.GetArea() < 0.2 * Canvas->ClipX * Canvas->ClipY) { V = (int32)H.Act * 10000 + H.Arg; } break; } }
	const double T = FPlatformTime::Seconds(); if (V != SonVu && V >= 0 && T - SonVuT > 0.07 && FApp::GetDeltaTime() < 0.2) { SonVuT = T; Son(TEXT("U_survol"), 0.22f); } SonVu = V;
	const int32 Rebours = G->Phase == EMobaPhase::Select && !G->Loading() && (Screen == EMobaScreen::Choix || Screen == EMobaScreen::Final) && ChoixT > 0 && ChoixT < 5 ? FMath::CeilToInt(ChoixT) : 0; if (Rebours && Rebours != SonT) { Son(TEXT("U_compte"), 0.4f); } SonT = Rebours;
}

// ================================================================= Formes
/** Change la taille de tout ce qui suit ; la souris et la taille virtuelle de l'ecran suivent. */
void AMobaHUD::Echelle(float K)
{
	S = S0 * K; SW = (Canvas->ClipX - Reserve) / S; SH = Canvas->ClipY / S; Mouse = Souris.X < 0 ? FVector2D(-1, -1) : Souris / S;
}
void AMobaHUD::Rect(float X, float Y, float W, float H, const FLinearColor& C)
{
	if (C.A * Al <= 0.002f) { return; }
	Toile.Rect(nullptr, X * S, Y * S, W * S, H * S, 0, 0, 0, 0, A(C, C.A * Al));
}
void AMobaHUD::Cadre(float X, float Y, float W, float H, const FLinearColor& C, float T) { Rect(X, Y, W, T, C); Rect(X, Y + H - T, W, T, C); Rect(X, Y + T, T, H - 2 * T, C); Rect(X + W - T, Y + T, T, H - 2 * T, C); }
UTexture2D* AMobaHUD::Image(FStringView Name)
{
	if (const TObjectPtr<UTexture2D>* F = Texs.FindByHash(GetTypeHash(Name), Name)) { return F->Get(); }
	const FString N(Name); return Texs.Add(N, Moba::Texture(N)).Get();
}
void AMobaHUD::Calque(const UTexture* T, float X, float Y, float W, float H, const FVector2D& U0, const FVector2D& U1)
{
	if (!T || !T->GetResource()) { return; }
	Toile.Rect(T->GetResource(), X * S, Y * S, W * S, H * S, U0.X, U0.Y, U1.X, U1.Y, FLinearColor(1, 1, 1, Al));
}
void AMobaHUD::TexTenue(const FString& Name, int32 Chroma, float X, float Y, float W, float H, const FLinearColor& C, float U0, float V0, float U1, float V1)
{
	if (Chroma <= 0 || !Moba::Chromas().IsValidIndex(Chroma)) { Tex(*Name, X, Y, W, H, C, U0, V0, U1, V1); return; }
	if (C.A * Al <= 0.002f || W <= 0 || H <= 0) { return; }
	TObjectPtr<UMaterialInstanceDynamic>& M = Teintes.FindOrAdd(Name + FString::FromInt(Chroma));
	if (!M)
	{
		UMaterialInterface* P = Moba::Material(TEXT("M_UI_Chroma")); UTexture2D* I = Image(Name); if (!P || !I) { Tex(*Name, X, Y, W, H, C, U0, V0, U1, V1); return; }
		M = UMaterialInstanceDynamic::Create(P, this); M->SetTextureParameterValue(TEXT("Image"), I); M->SetVectorParameterValue(TEXT("Chroma"), Moba::Chromas()[Chroma].V);
	}
	FCanvasTileItem I(FVector2D(X * S, Y * S), M->GetRenderProxy(), FVector2D(W * S, H * S), FVector2D(U0, V0), FVector2D(U1, V1)); I.SetColor(A(C, C.A * Al)); I.BlendMode = SE_BLEND_Translucent;
	Toile.Coupe(); Canvas->DrawItem(I);
}
void AMobaHUD::Remplit(const FString& Name, int32 Chroma, float X, float Y, float W, float H, const FLinearColor& C, float Rap, float CX, float CY, float Zoom)
{
	float U = 1, V = 1; if (W / H > Rap) { V = Rap * H / W; } else { U = W / H / Rap; } U /= Zoom; V /= Zoom;
	const float U0 = FMath::Clamp(CX - U / 2, 0.f, 1 - U), V0 = FMath::Clamp(CY - V / 2, 0.f, 1 - V); TexTenue(Name, Chroma, X, Y, W, H, C, U0, V0, U0 + U, V0 + V);
}
void AMobaHUD::Trois(const TCHAR* Name, float X, float Y, float W, float H, float Bord, float TexW, float TexH, const FLinearColor& C)
{
	const float B = FMath::Min(Bord * H / TexH, W / 2), a = Bord / TexW; Tex(Name, X, Y, B, H, C, 0, 0, a, 1); Tex(Name, X + B, Y, W - 2 * B, H, C, a, 0, 1 - a, 1); Tex(Name, X + W - B, Y, B, H, C, 1 - a, 0, 1, 1);
}
void AMobaHUD::Tex(const TCHAR* Name, float X, float Y, float W, float H, const FLinearColor& C, float U0, float V0, float U1, float V1)
{
	if (C.A * Al <= 0.002f || W <= 0 || H <= 0) { return; }
	UTexture2D* T = Image(Name);
	if (!T || !T->GetResource()) { return; }
	Toile.Rect(T->GetResource(), X * S, Y * S, W * S, H * S, U0, V0, U1, V1, A(C, C.A * Al));
}
void AMobaHUD::Slice(const TCHAR* Name, float X, float Y, float W, float H, float Corner, float UV, const FLinearColor& C)
{
	const float K = FMath::Min3(Corner, W * 0.5f, H * 0.5f);
	const float PX[4] = { X, X + K, X + W - K, X + W }, PY[4] = { Y, Y + K, Y + H - K, Y + H }, T[4] = { 0, UV, 1 - UV, 1 };
	for (int32 i = 0; i < 3; ++i) { for (int32 j = 0; j < 3; ++j) { Tex(Name, PX[i], PY[j], PX[i + 1] - PX[i], PY[j + 1] - PY[j], C, T[i], T[j], T[i + 1], T[j + 1]); } }
}
void AMobaHUD::Frame(float X, float Y, float W, float H)
{
	Slice(TEXT("T_UI_Shadow"), X - 34, Y - 26, W + 68, H + 74, 60, 0.46f, FLinearColor(0, 0, 0, 0.75f)); Pane(X, Y, W, H, 1, 2);
}
void AMobaHUD::Cover(const FString& Name, float Zoom, const FVector2D& Off, const FLinearColor& C, int32 Chroma) { const float K = FMath::Max(SW / 1920.f, SH / 1080.f) * Zoom, W = 1920 * K, H = 1080 * K; TexTenue(Name, Chroma, (SW - W) / 2 + Off.X, (SH - H) / 2 + Off.Y, W, H, C); }
void AMobaHUD::Embers(int32 N, const FLinearColor& C, float X0, float X1)
{
	const float T = GetWorld()->GetRealTimeSeconds();
	for (int32 i = 0; i < N; ++i)
	{
		auto Rnd = [i](float Q) { return FMath::Frac(FMath::Sin(i * 12.9898f + Q * 78.233f) * 43758.5453f); };
		const float P = FMath::Frac(T * (0.030f + 0.055f * Rnd(1)) + Rnd(2)), X = SW * (X0 + (X1 - X0) * Rnd(3)) + FMath::Sin(T * (0.4f + Rnd(4)) + i) * 26, Y = SH * (1.04f - 1.1f * P), Z = 5 + 15 * FMath::Square(Rnd(5));
		const float F = FMath::Sin(P * PI) * (0.55f + 0.45f * FMath::Sin(T * (3 + 4 * Rnd(6)) + i));
		Tex(TEXT("T_UI_Glow"), X - Z, Y - Z, 2 * Z, 2 * Z, A(C, F * 0.55f)); Tex(TEXT("T_UI_Disc"), X - 1.3f, Y - 1.3f, 2.6f, 2.6f, A(FMath::Lerp(C, FLinearColor::White, 0.5f), F));
	}
}
/** Secteur d'une image carree, dans le sens des aiguilles depuis le haut. bDisc : contour rond au lieu de carre. */
void AMobaHUD::Pie(const FTexture* T, float X, float Y, float Sz, float From, float To, const FLinearColor& C, bool bOpaque, bool bDisc, float Zoom)
{
	From = FMath::Clamp(From, 0.f, 1.f); To = FMath::Clamp(To, 0.f, 1.f);
	if (!T || To <= From || C.A * Al <= 0.002f) { return; }
	constexpr int32 Np = 48; auto Bord = [](float K, bool bRond) { const float An = K * 2 * PI; const FVector2f D(FMath::Sin(An), -FMath::Cos(An)); return bRond ? D : D / FMath::Max(FMath::Abs(D.X), FMath::Abs(D.Y)); };
	static const TArray<FVector2f> Tour = [&Bord] { TArray<FVector2f> R; for (int32 k = 0; k < 2; ++k) { for (int32 i = 0; i <= Np; ++i) { R.Add(Bord((float)i / Np, k == 1)); } } return R; }(); const FVector2f* Tb = &Tour[bDisc ? Np + 1 : 0];
	const float Ra = Sz * S * 0.5f, Ru = 0.5f / Zoom; const FVector2f Ce(X * S + Ra, Y * S + Ra), Mi(0.5f, 0.5f); const FLinearColor Te = A(C, C.A * Al); FVector2f P[4] = { Ce }, Uv[4] = { Mi }; int32 n = 1;
	auto Va = [&](const FVector2f& D) { P[n] = Ce + D * Ra; Uv[n] = Mi + D * Ru; if (++n == 4) { Toile.Quad(T, P, Uv, Te, bOpaque); P[1] = P[3]; Uv[1] = Uv[3]; n = 2; } };
	Va(Bord(From, bDisc)); for (int32 i = FMath::FloorToInt(From * Np) + 1; i < To * Np - 0.001f; ++i) { Va(Tb[i]); } Va(Bord(To, bDisc)); if (n == 3) { P[3] = P[2]; Uv[3] = Uv[2]; Toile.Quad(T, P, Uv, Te, bOpaque); }
}
void AMobaHUD::Ring(float CX, float CY, float R, float F, const FLinearColor& C, bool bThin)
{
	const TCHAR* N = bThin ? TEXT("T_UI_RingThin") : TEXT("T_UI_Ring");
	if (F >= 0.999f) { Tex(N, CX - R, CY - R, 2 * R, 2 * R, C); return; }
	if (UTexture2D* T = Image(N)) { Pie(T->GetResource(), CX - R, CY - R, 2 * R, 0, F, C); }
}
void AMobaHUD::Portrait(int32 Idx, float CX, float CY, float R, const FLinearColor& Border, bool bGray)
{
	Tex(TEXT("T_UI_Disc"), CX - R, CY - R, 2 * R, 2 * R, FLinearColor(0.002f, 0.003f, 0.006f, 1));
	if (UTexture2D* T = Image(FString::Printf(TEXT("T_UI_P%d"), Idx))) { const float K = bGray ? 0.16f : 1.f, Q = R * 0.975f; Pie(T->GetResource(), CX - Q, CY - Q, 2 * Q, 0, 1, FLinearColor(K, K, K * 1.1f, 1), false, true); }
	if (Border.A > 0) { Ring(CX, CY, R, 1, Border, R > 26); }
}
void AMobaHUD::Divider(float CX, float CY, float W) { Tex(TEXT("T_UI_Filet"), CX - W / 2, CY - W * 13 / 420, W, W * 26 / 420, FLinearColor::White); }
void AMobaHUD::Glyph(const TCHAR* Name, float CX, float CY, float Sz, const FLinearColor& C, float Tourne)
{
	const FString N = FString(TEXT("T_UI_G")) + Name; if (Tourne == 0) { Tex(*N, CX - Sz / 2, CY - Sz / 2, Sz, Sz, C); return; }
	UTexture2D* T = Image(N); if (!T || !T->GetResource() || C.A * Al <= 0.002f) { return; }
	float Si, Co; FMath::SinCos(&Si, &Co, FMath::DegreesToRadians(Tourne)); const float R = Sz * S * 0.5f; const FVector2f Ce(CX * S, CY * S), Uv[4] = { { 0, 0 }, { 1, 0 }, { 1, 1 }, { 0, 1 } }; FVector2f P[4];
	for (int32 i = 0; i < 4; ++i) { const float a = (Uv[i].X * 2 - 1) * R, b = (Uv[i].Y * 2 - 1) * R; P[i] = Ce + FVector2f(a * Co - b * Si, a * Si + b * Co); } Toile.Quad(T->GetResource(), P, Uv, A(C, C.A * Al));
}
void AMobaHUD::RondImage(const FString& Name, float CX, float CY, float R, const FLinearColor& C, float Zoom) { if (UTexture2D* T = Image(Name)) { Pie(T->GetResource(), CX - R, CY - R, 2 * R, 0, 1, C, false, true, Zoom); } }

// ================================================================= Texte
UFont* AMobaHUD::Face()
{
	if (!UIFont)
	{
		UIFont = NewObject<UFont>(this); UIFont->FontCacheType = EFontCacheType::Runtime; UIFont->LegacyFontSize = 12;
		const FString Dir = FPaths::ProjectContentDir() / TEXT("Moba/Polices/");
		FTypeface& T = UIFont->GetMutableInternalCompositeFont().DefaultTypeface;
		T.AppendFont(TEXT("Medium"), Dir + TEXT("Roboto-Medium.ttf"), EFontHinting::Default, EFontLoadingPolicy::LazyLoad);
		T.AppendFont(TEXT("Bold"), Dir + TEXT("Roboto-Bold.ttf"), EFontHinting::Default, EFontLoadingPolicy::LazyLoad);
		T.AppendFont(TEXT("Title"), Dir + TEXT("Roboto-BoldCondensed.ttf"), EFontHinting::Default, EFontLoadingPolicy::LazyLoad);
		T.AppendFont(TEXT("Deco"), Dir + TEXT("BoisTordu.ttf"), EFontHinting::None, EFontLoadingPolicy::LazyLoad);
	}
	return UIFont;
}
const FSlateFontInfo& AMobaHUD::Font(float Size, EFace F, int32& K)
{
	const int32 Px = FMath::Max(6, FMath::RoundToInt(Size * S * 0.75f)); K = Px * 4 + F;
	if (const FSlateFontInfo* I = Fonts.Find(K)) { return *I; }
	return Fonts.Add(K, FSlateFontInfo(Face(), Px, F == Title ? TEXT("Title") : (F == Bold ? TEXT("Bold") : (F == Deco ? TEXT("Deco") : TEXT("Medium")))));
}
/** Une phrase, traduite et composee une seule fois. */
const FMobaToile::FMot& AMobaHUD::Mot(const FString& T, float Size, EFace F)
{
	int32 K = 0; const FSlateFontInfo& Po = Font(Size, F, K); return Toile.Mot(CityHash64WithSeed(reinterpret_cast<const char*>(*T), T.Len() * sizeof(TCHAR), (uint64)K * 2 + (MobaLangue::Brute() ? 1 : 0)), Po, [&T] { return MobaLangue::Tr(T); });
}
FVector2D AMobaHUD::Measure(const FString& T, float Size, EFace F)
{
	return FSlateApplication::IsInitialized() ? FVector2D(Mot(T, Size, F).Taille / S) : FVector2D(T.Len() * Size * 0.5f, Size);
}
/** CY : milieu vertical du texte. */
void AMobaHUD::Text(const FString& T, float X, float CY, float Size, const FLinearColor& C, int32 Align, EFace F, bool bShadow)
{
	if (T.IsEmpty() || C.A * Al <= 0.004f) { return; }
	const FMobaToile::FMot& W = Mot(T, Size, F); if (Align != 0) { X -= (Align == 1 ? W.Taille.X * 0.5f : W.Taille.X) / S; } const FLinearColor Te = A(C, C.A * Al), Om(0, 0, 0, C.A * Al);
	Toile.Ecrit(W, FMath::RoundToFloat(X * S), FMath::RoundToFloat(CY * S - W.Taille.Y * 0.5f), Te, bShadow ? &Om : nullptr, FMath::Max(1.f, (F == Deco ? FMath::Max(1.3f, Size * 0.045f) : 1.3f) * S));
}
void AMobaHUD::Tient(const FString& T, float X, float CY, float W, float Size, const FLinearColor& C, int32 Align, EFace F, bool bShadow) { const float L = Measure(T, Size, F).X; Text(T, X, CY, L > W ? FMath::Max(9.f, Size * W / L) : Size, C, Align, F, bShadow); }
/** Titre aux lettres espacees. Renvoie sa largeur. */
float AMobaHUD::Spaced(const FString& Tx, float X, float CY, float Size, const FLinearColor& C, int32 Align, float Track, EFace F)
{
	const FString T = MobaLangue::Tr(Tx); const MobaLangue::FBrut Tel; float W = 0; TArray<float> P;
	for (int32 i = 0; i < T.Len(); ++i) { P.Add(W); W += Measure(T.Mid(i, 1), Size, F).X + Size * Track; }
	W -= Size * Track; if (Align != 0) { X -= Align == 1 ? W * 0.5f : W; }
	for (int32 i = 0; i < T.Len(); ++i) { if (T[i] != ' ') { Text(T.Mid(i, 1), X + P[i], CY, Size, C, 0, F, F == Deco); } }
	return W;
}
float AMobaHUD::Wrap(const FString& T, float X, float Y, float W, float Size, const FLinearColor& C, bool bDraw, int32 Align)
{
	TArray<FString> Words; MobaLangue::Tr(T).ParseIntoArray(Words, TEXT(" ")); const MobaLangue::FBrut Tel; FString L; const float LH = Size * 1.42f;
	auto Out = [&]() { if (bDraw) { Text(L, Align == 1 ? X + W / 2 : X, Y + LH * 0.5f, Size, C, Align, Body, true); } Y += LH; };
	for (const FString& Wd : Words)
	{
		const FString Try = L.IsEmpty() ? Wd : L + TEXT(" ") + Wd;
		if (Measure(Try, Size, Body).X > W && !L.IsEmpty()) { Out(); L = Wd; } else { L = Try; }
	}
	if (!L.IsEmpty()) { Out(); }
	return Y;
}
/** Touche de clavier en metal. Renvoie sa largeur. */
float AMobaHUD::KeyCap(const FString& T, float X, float CY, float H, const FLinearColor& C)
{
	const float W = FMath::Max(H, Measure(T, H * 0.58f, Bold).X + H * 0.7f), K = H / 40;
	Slice(TEXT("T_UI_Plaque"), X - 5 * K, CY - H / 2 - 5 * K, W + 10 * K, H + 10 * K, 20 * K, 0.25f, FLinearColor::White);
	Text(T, X + W / 2, CY, H * 0.58f, C, 1, Bold, true);
	return W;
}

// ================================================================= Elements
bool AMobaHUD::Over(float X, float Y, float W, float H) const { return Mouse.X >= X && Mouse.X < X + W && Mouse.Y >= Y && Mouse.Y < Y + H; }
void AMobaHUD::Click(float X, float Y, float W, float H, EAct Ac, int32 Arg) { Hits.Add({ FBox2D(FVector2D(X, Y) * S, FVector2D(X + W, Y + H) * S), Ac, Arg }); }
float AMobaHUD::Ease(uint32 K, float Target, float Speed)
{
	float& V = Eases.FindOrAdd(K, 0.f); if (bEnJeu && !MobaOpt::Oui(EOpt::HudAnim)) { V = Target; return V; }
	V = FMath::Abs(V - Target) < 0.004f ? Target : FMath::Lerp(V, Target, 1 - FMath::Exp(-Speed * FMath::Min(0.05f, (float)FApp::GetDeltaTime())));
	return V;
}
/** Bouton du client : bords sculptes fixes, milieu etire ; le principal est rempli de lumiere. */
void AMobaHUD::Button(const FString& T, float X, float Y, float W, float H, EAct Ac, int32 Arg, bool bPrimary, bool bEnabled)
{
	const float E = Ease(Key(100 + (int32)Ac, Arg), bEnabled && Over(X, Y, W, H) ? 1 : 0), P = bPrimary && bEnabled ? 0.55f + 0.45f * E : E;
	if (bPrimary && bEnabled) { Tex(TEXT("T_UI_Glow"), X - W * 0.1f, Y - H * 0.7f, W * 1.2f, H * 2.4f, A(Teal, 0.08f + 0.14f * E)); }
	Trois(bEnabled ? TEXT("T_UI_CBouton") : TEXT("T_UI_CBoutonD"), X, Y, W, H, 40, 360, 72, FLinearColor::White); if (P > 0 && bEnabled) { Trois(TEXT("T_UI_CBoutonS"), X, Y, W, H, 40, 360, 72, FLinearColor(1, 1, 1, P)); }
	Tient(T, X + W / 2, Y + H / 2, W - 34, FMath::Clamp(H * 0.42f, 14.f, 27.f), !bEnabled ? Fog : FMath::Lerp(bPrimary ? GoldHi : Bone, FLinearColor(1, 0.97f, 0.86f), E), 1, Deco); if (bEnabled) { Click(X, Y, W, H, Ac, Arg); } else { Click(X, Y, W, H, EAct::Block); }
}
bool AMobaHUD::Signe(const TCHAR* Gl, float CX, float CY, float Z, EAct Ac, int32 Arg, bool bOn)
{
	const float R = Z * 0.72f; const bool bO = Over(CX - R, CY - R, 2 * R, 2 * R); const float E = Ease(Key(100 + (int32)Ac, Arg), bO || bOn ? 1 : 0);
	Glyph(Gl, CX, CY, Z, FMath::Lerp(Hex(0x8C8468), GoldHi, E)); Click(CX - R, CY - R, 2 * R, 2 * R, Ac, Arg); return bO;
}
/** Case a cocher : petit carre d'or, coche claire. */
void AMobaHUD::Coche(bool bOn, float X, float CY, float Z, bool bO)
{
	Rect(X, CY - Z / 2, Z, Z, FLinearColor(0.002f, 0.004f, 0.007f, 1)); Cadre(X, CY - Z / 2, Z, Z, bO ? GoldHi : Hex(0x8A6F3C)); if (bOn) { Glyph(TEXT("Coche"), X + Z / 2, CY, Z * 0.86f, bO ? FLinearColor(1, 0.97f, 0.86f) : GoldHi); }
}
/** Champ de texte ; un clic y place la saisie. */
void AMobaHUD::Zone(int32 Id, const TCHAR* Vide, float X, float Y, float W, float H)
{
	const bool bF = Champ == Id, bO = Over(X, Y, W, H), bCle = Id == 7 || Id == 9 || Id == 17 || Id == 18 || (Id >= 28 && Id <= 32); Rect(X, Y, W, H, FLinearColor(0.0014f, 0.0024f, 0.0045f, 0.96f)); Cadre(X, Y, W, H, bF ? Hex(0xC8AA6E) : (bO ? Hex(0x8A6F3C) : Hex(0x4A3E24)));
	const bool bLoupe = (Id != 2 && Id != 4 && Id < 6) || Id == 22; const float TX = X + (bLoupe ? 34 : 12), Z = FMath::Clamp(H * 0.44f, 13.f, 20.f); if (bLoupe) { Glyph(TEXT("Loupe"), X + 19, Y + H / 2, 15, bF ? GoldHi : Mist); }
	const FString T = MobaLangue::Nom(bCle ? FString::ChrN(Textes[Id].Len(), TEXT('•')) : Textes[Id]); if (Textes[Id].IsEmpty() && !bF) { Text(Vide, TX, Y + H / 2, Z, Fog, 0, Body, true); } else { Tient(T, TX, Y + H / 2, W - (TX - X) - 14, Z, Ivory); }
	if (bF && FMath::Fmod(GetWorld()->GetRealTimeSeconds(), 1.f) < 0.55f) { Rect(TX + FMath::Min(Measure(T, Z, Body).X, W - (TX - X) - 14) + 2, Y + H * 0.24f, 1.5f, H * 0.52f, GoldHi); }
	Click(X, Y, W, H, EAct::Ecrire, Id);
}
float AMobaHUD::Defile(int32 Id, float X, float Y, float W, float H, float Contenu, float Pas)
{
	const float Max = FMath::Max(0.f, Contenu - H); FVector2D& D = Defils.FindOrAdd(Id, FVector2D::ZeroVector);      // X : position montree, Y : position voulue
	Zones.Add({ FBox2D(FVector2D(X, Y) * S, FVector2D(X + W + 16, Y + H) * S), Id, Max, Pas });
	const float HB = FMath::Max(36.f, H * H / FMath::Max(H, Contenu)), RX = X + W + 6;
	if (Ascenseur == Id) { if (PC && PC->IsInputKeyDown(EKeys::LeftMouseButton)) { D.Y = D.X = (Mouse.Y - AscPrise - Y) / FMath::Max(1.f, H - HB) * Max; } else { Ascenseur = -1; } }
	D.Y = FMath::Clamp<float>(D.Y, 0, Max); D.X = FMath::Lerp((float)D.X, (float)D.Y, 1 - FMath::Exp(-16 * FMath::Min(0.05f, (float)FApp::GetDeltaTime()))); if (FMath::Abs(D.X - D.Y) < 0.5f) { D.X = D.Y; }
	if (Max > 1)
	{
		const float BY = Y + (H - HB) * D.X / Max; const bool bO = Over(RX - 6, Y, 18, H) || Ascenseur == Id;
		Rect(RX + 2, Y, 1, H, Hex(0x6B5630, 0.45f)); Rect(RX, BY, 5, HB, bO ? GoldHi : Hex(0x8A6F3C)); Click(RX - 6, Y, 18, H, EAct::Defile, Id);
	}
	return D.X;
}
bool AMobaHUD::Molette(int32 Dir)
{
	if (G && G->Terres && PC && PC->bScoreboard) { ZoomT = FMath::Clamp(ZoomT * (Dir < 0 ? 1.35f : 1 / 1.35f), 1.f, 14.f); return true; }
	for (int32 i = Zones.Num() - 1; i >= 0; --i) { if (Zones[i].Box.IsInside(Souris)) { if (Zones[i].Max <= 1) { return true; } FVector2D& D = Defils.FindOrAdd(Zones[i].Id); D.Y = FMath::Clamp<float>(D.Y + Dir * Zones[i].Pas, 0, Zones[i].Max); return true; } }
	return bSettings || (PC && PC->bShopOpen && IsOverUI(Souris));
}
bool AMobaHUD::RoundButton(const TCHAR* Gl, float CX, float CY, float R, EAct Ac, int32 Arg)
{
	const bool bO = Over(CX - R, CY - R, 2 * R, 2 * R); const float E = Ease(Key(100 + (int32)Ac, Arg), bO ? 1 : 0), K = R / 26 * (1 + 0.06f * E);
	Tex(TEXT("T_UI_CRond"), CX - 32 * K, CY - 32 * K, 64 * K, 64 * K, FLinearColor::White); Tex(TEXT("T_UI_Disc"), CX - 25 * K, CY - 25 * K, 50 * K, 50 * K, FLinearColor(0.003f, 0.006f, 0.010f, 0.9f)); if (E > 0) { Tex(TEXT("T_UI_Glow"), CX - R * 1.7f, CY - R * 1.7f, R * 3.4f, R * 3.4f, A(Gold, 0.35f * E)); }
	Glyph(Gl, CX, CY, R * 0.95f, FMath::Lerp(Gold, GoldHi, E), FCString::Strcmp(Gl, TEXT("Chevron")) ? 0.f : Arg < 0 ? 90.f : -90.f);      // la fleche montre ou l'on va
	Click(CX - R, CY - R, 2 * R, 2 * R, Ac, Arg);
	return bO;
}
void AMobaHUD::Tooltip(const FString& Ti, const FString& Sub, const FString& B, float CX, float Bottom)
{
	const float W = 316, BH = B.IsEmpty() ? 0 : Wrap(B, 0, 0, W - 32, 15, Ivory, false) + 4, H = 36 + (Sub.IsEmpty() ? 0 : 20) + (BH > 0 ? BH + 12 : 0);
	const float X = FMath::Clamp(CX - W / 2, 10.f, SW - W - 10), Y = Bottom - H; Pane(X, Y, W, H, 1, 1);
	Text(Ti, X + 16, Y + 19, 18, GoldHi, 0, Bold, true);
	if (!Sub.IsEmpty()) { Text(Sub, X + 16, Y + 39, 13.5f, Hex(0x7FB9DA), 0, Body, true); }
	if (BH > 0) { const float LY = Y + (Sub.IsEmpty() ? 34 : 53); Rect(X + 14, LY, W - 28, 1, Hex(0x6B5630, 0.6f)); Wrap(B, X + 16, LY + 5, W - 32, 15, Bone); }
}

// ================================================================= Clics et clavier
bool AMobaHUD::IsOverUI(const FVector2D& M) const
{
	for (const FHit& H : Hits) { if (H.Box.IsInside(M)) { return true; } }
	return false;
}
void AMobaHUD::SaisieLettre(const FKey& K, bool bClic)
{
	// Les lettres arrivent par la fenetre (SaisieCar) ; ici, les touches qui ferment le champ
	if (K != EKeys::Escape && K != EKeys::Enter && K != EKeys::Tab) { return; } const int32 Id = Champ;
	if (K == EKeys::Tab && !bClic) { if (const int32 Su = ChampSuivant(Id, PC && PC->IsInputKeyDown(EKeys::LeftShift) ? -1 : 1)) { Champ = Su; return; } }
	if (K == EKeys::Escape && Id != 2 && Id != 4 && Id != 10) { Textes[Id].Empty(); } Champ = 0; ApresSaisie(Id); if (K == EKeys::Enter && Id >= 6 && ValideSaisie(Id)) { Champ = Id; }
}
/** Le point du monde que montre cet endroit d'une carte. */
FVector AMobaHUD::SurCarte(const FHit& H, const FVector2D& M) const
{
	const FVector2D T = (M - H.Box.Min) / (H.Box.Max - H.Box.Min); const int32 Q = H.Arg & 1; const bool b = G->Terres || G->Epreuve; const FVector2D A0 = b ? CarteO[Q] : Moba::Carte().VueMin, B0 = b ? CarteO[Q] + FVector2D(CarteL[Q]) : Moba::Carte().VueMax;
	return FVector(FMath::Lerp(A0.X, B0.X, FMath::Clamp(T.X, 0.0, 1.0)), FMath::Lerp(A0.Y, B0.Y, FMath::Clamp(T.Y, 0.0, 1.0)), 0);
}
/** Bouton tenu depuis une carte : seule la vue suit, meme quand la souris en deborde. */
void AMobaHUD::GlisseCarte(const FVector2D& M) { if (!G || !PC) { return; } for (int32 i = Hits.Num() - 1; i >= 0; --i) { if (Hits[i].Act == EAct::Minimap && Hits[i].Arg == CarteTenue) { PC->LookAt(SurCarte(Hits[i], M)); return; } } }
bool AMobaHUD::HandleClick(const FVector2D& M, bool bRight)
{
	if (!G || !PC) { return false; }
	AMobaHero* Me = G->PlayerHero; const int32 AvantC = Champ;
	for (int32 i = Hits.Num() - 1; i >= 0; --i)
	{
		const FHit H = Hits[i];
		if (!H.Box.IsInside(M)) { continue; }
		if (H.Act != EAct::Leave && !(bCentre && H.Act == EAct::Refuse)) { bAskLeave = false; } if (H.Act != EAct::Defaut) { bAskDefaut = false; }
		if (AvantC > 0 && H.Act != EAct::Ecrire) { SaisieLettre(EKeys::Tab, true); }
		const TGuardValue<int32> Clic(SonActe, (int32)H.Act); if (UILog()) { UE_LOG(LogMoba, Display, TEXT("CLIC %d/%d"), (int32)H.Act, H.Arg); }
		if (ClicCompte(H.Act, H.Arg) || ClicSocial(H.Act, H.Arg, bRight) || ClicJouer(H.Act, H.Arg, bRight) || ClicProfil(H.Act, H.Arg, bRight)) { return true; }
		if (ClicArene(H.Act, H.Arg) || ClicReglages(H.Act, H.Arg, bRight) || ClicTerres(H.Act, H.Arg, bRight) || ClicMondes(H.Act, H.Arg) || ClicClient(H.Act, H.Arg, bRight)) { return true; }
		switch (H.Act)
		{
		case EAct::Ecrire: Champ = H.Arg; if (H.Arg == 4) { Textes[4] = FMobaProfil::Moi().Nom; } else if (H.Arg == 2 && MobaPages::Active() > 0) { Textes[2] = MobaPages::Toutes()[MobaPages::Active()].Nom; } else if (H.Arg == 26 && Co()) { Textes[26] = Co()->Statut; } break;
		case EAct::Defile: Ascenseur = H.Arg; for (const FZone& Z : Zones) { if (Z.Id == H.Arg) { const float ZH = Z.Box.GetSize().Y, HB = FMath::Max(36.f * S, ZH * ZH / FMath::Max(1.f, ZH + Z.Max * S)), Haut = Z.Box.Min.Y + (ZH - HB) * Defils[Z.Id].X / FMath::Max(1.f, Z.Max); AscPrise = (M.Y >= Haut && M.Y <= Haut + HB ? M.Y - Haut : HB / 2) / S; } } break;
		case EAct::RankUp: if (Me && Me->RankUp(H.Arg)) { Son(TEXT("S_Buff"), 0.35f); } break;
		case EAct::Sort: if (Me && !bRight) { if (PC->IsInputKeyDown(EKeys::LeftControl) && H.Arg < 4) { if (Me->RankUp(H.Arg)) { Son(TEXT("S_Buff"), 0.35f); } } else if (!MobaOpt::Oui(EOpt::SansClicSort)) { PC->ClicSort(H.Arg); } } break;
		case EAct::OpenShop: if (!G->Survie || PC->bShopOpen || G->Survie->EtalPres(Me) >= 0) { PC->bShopOpen = !PC->bShopOpen; Son(); } break;
		case EAct::Etal: if (Me && G->Survie) { G->Survie->Achete(Me, H.Arg); } break;
		case EAct::CloseShop: PC->bShopOpen = false; Son(); break;
		case EAct::Minimap:
		{
			const FVector W = SurCarte(H, M);
			if (!bRight && Me && (PC->Aiming >= 20 || (PC->Aiming >= 10 && Moba::Invocateurs()[Me->Invo[PC->Aiming - 10]].Cible == 3))) { PC->Confirme(W); }
			else if (bRight) { if (MobaOpt::Oui(EOpt::CarteOrdres)) { PC->OrdreCarte(W); } }
			else { PC->bMapDrag = true; CarteTenue = H.Arg; PC->LookAt(W); }
			break;
		}
		case EAct::Ally: if (G->Heroes.IsValidIndex(H.Arg)) { PC->Regarde(G->Heroes[H.Arg], 1.2f); } break;
		case EAct::Objet: if (Me) { if (bRight) { if (H.Arg < 6 && Me->Items.IsValidIndex(H.Arg) && Me->Sell(H.Arg)) { Son(TEXT("S_Gold"), 0.6f); } } else { PC->ClicSort(20 + H.Arg); } } break;
		case EAct::Recall: if (Me) { Me->StartRecall(); } break;
		case EAct::CamVerrou: if (!bRight) { PC->BasculeCam(); Son(TEXT("S_Click"), 0.4f); } break;
		default: break;
		}
		return true;
	}
	if (Champ > 0) { SaisieLettre(EKeys::Tab, true); }
	return false;
}

// ================================================================= Dessin principal
void AMobaHUD::DrawHUD()
{
	Super::DrawHUD();
	G = AMobaGameMode::Get(this); PC = Cast<AMobaPlayerController>(GetOwningPlayerController());
	if (!Canvas || !G || !PC) { return; }
	Toile.Commence(Canvas->Canvas); if (const int32 E = MobaLangue::Epoque(); E != EpoqueVue) { EpoqueVue = E; Toile.Oublie(); }
	S0 = FMath::Max(0.4f, FMath::Min(Canvas->ClipX / 1600.f, Canvas->ClipY / 1080.f)); Al = 1; bEnJeu = false;
	float MX = -1, MY = -1; Souris = PC->GetMousePosition(MX, MY) ? FVector2D(MX, MY) : FVector2D(-1, -1); if (TestMouse.X >= 0) { Souris = TestMouse; }
	Reserve = 0; Echelle(1); Hits.Reset(); Zones.Reset(); Cibles.Reset(); SortSurvol = -1; PileG = 1e6f; MobaOpt::Rythme(G->Phase == EMobaPhase::Select && !G->Loading()); if (!bAllege && G->IsPlaying()) { bAllege = true; Allege(); }
	// Les decors peints glissent doucement avec la souris
	const FVector2D Want = Mouse.X < 0 ? FVector2D::ZeroVector : FVector2D(Mouse.X / SW - 0.5f, Mouse.Y / SH - 0.5f); Drift = FMath::Lerp(Drift, Want, 1 - FMath::Exp(-3.f * FMath::Min(0.05f, (float)FApp::GetDeltaTime())));
	const FVector2D Vraie = Souris; if (bSettings) { Souris = FVector2D(-1, -1); Echelle(1); } // rien ne reagit sous un menu

	const bool bLoad = G->Loading(); if (bWasLoading != bLoad) { Fade = 1; } bWasLoading = bLoad;
	SuitMods(); SuitSalon(); SuitCentral(); if (bLoad) { DrawLoading(); DrawChatPartie(); }
	else if (G->Phase == EMobaPhase::Select) { if (!DrawPorte()) { DrawClient(); DrawAttente(); } else { Echelle(1); } }
	else
	{
		bEnJeu = true; DrawPlaces(); DrawUnits();
		if (G->PlayerHero && G->Phase != EMobaPhase::Ended)
		{
			const float KH = FMath::GetMappedRangeValueClamped(FVector2f(0, 100), FVector2f(0.75f, 1.25f), MobaOpt::Val(EOpt::TailleHud));
			if (G->Survie) { Butin(); } if (G->Terres) { SuitTerres(); TrouvaillesTerres(); } if (G->Arene()) { CorpsArene(); } if (G->Nuee()) { CorpsNuee(); } DrawMessages(); Echelle(KH); DrawTop(); DrawTarget(); if (G->Arene() && !PC->bShopOpen && !PC->bScoreboard) { OffresArene(); } DrawBottom(); if (G->Points.Num()) { DrawDomination(); } DrawMinimap(); DrawBoutonCam(); DrawAllies(); DrawCadence(); if (G->Nuee() && !PC->bScoreboard) { CartesNuee(); } Echelle(1);
			Al = Ease(1, PC->bShopOpen ? 1 : 0, 18); if (G->Terres && !bBoutT) { if (Al > 0.01f && PC->bShopOpen) { DrawSac(); } bShopWas = PC->bShopOpen; Al = 0; } if (G->Survie) { if (Al > 0.01f && PC->bShopOpen) { DrawEtal(); } bShopWas = PC->bShopOpen; Al = 0; }
			if (PC->bShopOpen && !bShopWas) { SelectBestItem(); } if (!PC->bShopOpen && bShopWas) { Champ = 0; } bShopWas = PC->bShopOpen;
			if (Al > 0.01f && ShopSel >= 0) { Echelle(FMath::GetMappedRangeValueClamped(FVector2f(0, 100), FVector2f(0.8f, 1.2f), MobaOpt::Val(EOpt::TailleBoutique))); DrawShop(); Echelle(1); }
			Al = Ease(2, PC->bScoreboard ? 1 : 0, 22); const int32 AvantS = Hits.Num(); if (Al > 0.01f && G->Terres) { GrandeTerre(); } else if (Al > 0.01f && G->Survie) { GrandeIle(); } else if (Al > 0.01f && G->Arene()) { Rect(0, 0, SW, SH, FLinearColor(0.001f, 0.0015f, 0.003f, 0.45f)); ScoresArene(SH * 0.5f - 330, true); } else if (Al > 0.01f && G->Nuee()) { Rect(0, 0, SW, SH, FLinearColor(0.001f, 0.0015f, 0.003f, 0.45f)); ScoresNuee(SH * 0.5f - 250); } else if (Al > 0.01f) { DrawScores(SH * 0.5f - (Moba::Carte().Equipe > 3 ? 300 : 250)); }
			if (!PC->bScoreboard) { Hits.SetNum(AvantS); }      // la carte qui s'efface ne prend plus les clics
			Al = 1; if (G->Terres) { BullesTerres(); } DrawChatPartie(); DrawAvis();
		}
		if (G->Phase == EMobaPhase::Ended) { bEnJeu = false; DrawEnd(); DrawChatPartie(); }
	}
	bEnJeu = false; Souris = Vraie; Echelle(1);
	if (PC->bMenu && !bSettings) { if (G->Phase == EMobaPhase::Playing) { OuvreReglages(true); } else { PC->SetGamePaused(false); } }
	Al = Ease(3, bSettings ? 1 : 0, 18); if (bSettings) { if (bInvite) { Souris = FVector2D(-1, -1); } DrawSettings(); Souris = Vraie; } Al = 1; if (bInvite && G->Phase != EMobaPhase::Select) { Echelle(1); DrawInvite(); }
	SonSurvol(); if (Fade > 0) { Rect(0, 0, SW, SH, FLinearColor(0, 0, 0, FMath::Min(1.f, Fade * 1.15f))); Fade -= FMath::Min(0.05f, (float)FApp::GetDeltaTime()) * 2.4f; }

	// Journal des zones cliquables, pour les tests a la souris.
	if (UILog() && FApp::GetDeltaTime() > 0.2) { UE_LOG(LogMoba, Display, TEXT("SACCADE %.2f s"), FApp::GetDeltaTime()); }
	if (UILog())
	{
		FString L; for (const FHit& H : Hits) { if (H.Act != EAct::Block) { const FVector2D C = H.Box.GetCenter(); L += FString::Printf(TEXT(" %d/%d=%d,%d"), (int32)H.Act, H.Arg, (int32)C.X, (int32)C.Y); } }
		// 950 = la boutique posee dans le decor, pour verifier qu'on peut cliquer dessus
		if (G && G->IsPlaying() && !PC->bShopOpen) { for (const AMobaShop* B : G->Shops) { if (B && B->Team == EMobaTeam::Blue) { const FVector P = Project(B->GetActorLocation() + FVector(0, 0, 150)); if (P.Z > 0) { L += FString::Printf(TEXT(" 950/0=%d,%d"), (int32)P.X, (int32)P.Y); } } } }
		if (L != HitLog) { HitLog = L; UE_LOG(LogMoba, Display, TEXT("UI%s"), *L); }
	}
}

// ================================================================= Interface de jeu
// Disposition et tailles de League of Legends (pieces dessinees dans Art/hud.py) : petite, sombre, filets fins. Le jeu passe d'abord.
void AMobaHUD::Pane(float X, float Y, float W, float H, float Alpha, int32 Style)
{
	Slice(Style == 0 ? TEXT("T_UI_PanL") : (Style == 1 ? TEXT("T_UI_Pan") : TEXT("T_UI_PanO")), X - 5, Y - 5, W + 10, H + 10, 26, 26.f / 96, FLinearColor(1, 1, 1, Alpha));
}
void AMobaHUD::Case(const FString& Name, float X, float Y, float Sz, const FLinearColor& Tint, bool bGold)
{
	const float K = Sz / 64; if (Name.IsEmpty()) { Tex(TEXT("T_UI_LogeV"), X - 8 * K, Y - 8 * K, 80 * K, 80 * K, FLinearColor::White); return; }
	Tex(*Name, X, Y, Sz, Sz, Tint); Tex(bGold ? TEXT("T_UI_LogeO") : TEXT("T_UI_Loge"), X - 8 * K, Y - 8 * K, 80 * K, 80 * K, FLinearColor::White);
}
void AMobaHUD::Bar(float X, float Y, float W, float H, float F, const FLinearColor& C, float Extra)
{
	F = FMath::Clamp(F, 0.f, 1.f); Rect(X, Y, W, H, FLinearColor(0.0012f, 0.0018f, 0.0025f, 0.94f));
	if (Extra > 0) { Rect(X, Y, W * FMath::Min(1.f, F + Extra), H, Hex(0xC9D3DC)); }
	if (F <= 0.001f) { return; }
	const float Q = W * F; Rect(X, Y, Q, H, C); Rect(X, Y, Q, H * 0.42f, FLinearColor(1, 1, 1, 0.11f)); Rect(X, Y + H * 0.72f, Q, H * 0.28f, FLinearColor(0, 0, 0, 0.22f));
}
void AMobaHUD::Simple(const FString& T, float X, float Y, float W, float H, EAct Ac, int32 Arg, bool bPrimary, bool bEnabled)
{
	const float E = Ease(Key(100 + (int32)Ac, Arg), bEnabled && Over(X, Y, W, H) ? 1 : 0);
	Pane(X, Y, W, H, 1, bEnabled ? 2 : 1); if (bEnabled) { Rect(X + 3, Y + 3, W - 6, H - 6, bPrimary ? Hex(0x1B6F86, 0.45f + 0.25f * E) : Hex(0x2A3A44, 0.25f + 0.35f * E)); }
	const float Z = FMath::Clamp(H * 0.42f, 15.f, 25.f), Fit = FMath::Min(1.f, (W - 24) / FMath::Max(1.f, Measure(T, Z, Deco).X));
	Text(T, X + W / 2, Y + H / 2, Z * Fit, !bEnabled ? Fog : FMath::Lerp(bPrimary ? GoldHi : Bone, FLinearColor(1, 0.97f, 0.86f), E), 1, Deco, true); Click(X, Y, W, H, Ac, Arg);
}
void AMobaHUD::Stat(const TCHAR* Sign, const FLinearColor& C, const FString& V, float X, float CY, float Z) { Tex(*(FString(TEXT("T_UI_s")) + Sign), X, CY - Z * 0.62f, Z * 1.24f, Z * 1.24f, C); Text(V, X + Z * 1.24f + 6, CY, Z, Hex(0xDAD6C8), 0, Body, true); }
void AMobaHUD::StatBlock(const AMobaUnit* U, float X, float Y, float DX, float DY, float Z)
{
	const FMobaStats& Q = U->Stats;
	Stat(TEXT("AD"), Hex(0xE79A48), Num(Q.AD), X, Y, Z); Stat(TEXT("AP"), Hex(0x9C95F2), Num(Q.AP), X + DX, Y, Z);
	Stat(TEXT("AR"), Hex(0xDDBA52), Num(Q.Armor), X, Y + DY, Z); Stat(TEXT("MR"), Hex(0x5FBFDC), Num(Q.MR), X + DX, Y + DY, Z);
	Stat(TEXT("AS"), Hex(0xE5CB72), FString::Printf(TEXT("%.2f"), U->IsStructure() ? Q.AS : U->AttackSpeed()), X, Y + 2 * DY, Z); Stat(TEXT("CD"), Hex(0xC6CCD0), Num(Q.Hate), X + DX, Y + 2 * DY, Z);
	Stat(TEXT("CR"), Hex(0xE0604A), FString::Printf(TEXT("%d%%"), FMath::RoundToInt(Q.Crit * 100)), X, Y + 3 * DY, Z); Stat(TEXT("MS"), Hex(0xC8A56C), U->IsStructure() ? FString(TEXT("0")) : Num(U->MoveSpeed()), X + DX, Y + 3 * DY, Z);
}

// ================================================================= Lieux : autels, source, boutique
void AMobaHUD::DrawPlaces()
{
	const AMobaHero* Me = G->PlayerHero; if (!Me) { return; }
	auto At = [&](const FVector& L, float& X, float& Y) { const FVector P = Project(L); X = FMath::RoundToFloat(P.X / S); Y = FMath::RoundToFloat(P.Y / S); return P.Z > 0 && X > -160 && X < SW + 160 && Y > -60 && Y < SH + 60; };
	float X = 0, Y = 0;
	for (const AMobaShop* B : G->Shops) { if (B && B->bHover && At(B->GetActorLocation() + FVector(0, 0, 400), X, Y)) { Text(FString::Printf(TEXT("Boutique (%s)"), *Touche(ETouche::Boutique)), X, Y, 18, GoldHi, 1, Body, true); } }
}

// ================================================================= Barres au-dessus des unites
void AMobaHUD::DrawUnits()
{
	const FLinearColor Bleu = Hex(0x3F8FE0), Rouge = Hex(0xCE352B), Noir(0, 0, 0, 0.88f); const bool bAnim = MobaOpt::Oui(EOpt::BarresAnim), bCoup = MobaOpt::Oui(EOpt::DernierCoup); const AMobaHero* Me = G->PlayerHero; const bool bPaix = G->Arene() && Me && G->Arene()->Comptoir(Me);
	for (int32 Pass = 0; Pass < (MobaOpt::Oui(EOpt::Barres) ? 2 : 0); ++Pass)
	{
		for (AMobaUnit* U : G->Units)
		{
			if (!IsValid(U) || U->bDead || U->IsHidden() || (U->IsHero() != (Pass == 1)) || (U->Vol == 1 && U != Me)) { continue; }
			const FVector P = Project(U->Ground() + FVector(0, 0, U->HeadHeight()));
			if (P.Z <= 0) { continue; }
			const float X = FMath::RoundToFloat(P.X) / S, Y = FMath::RoundToFloat(P.Y) / S;
			if (X < -120 || X > SW + 120 || Y < -60 || Y > SH + 60) { continue; }
			const float F = U->HP / FMath::Max(1.f, U->Stats.HP);

			if (AMobaHero* H = Cast<AMobaHero>(U))
			{
				// Piece de 136 x 28 : niveau a gauche, vie en (26, 5), mana en (26, 18)
				const float X0 = X - 72, Y0 = Y - 34, HX = X0 + 26, HY = Y0 + 5, W = 104, HH = 11; const FLinearColor C = H->bPlayer ? (MobaOpt::Oui(EOpt::Daltonien) ? Hex(0xE8C22C) : Hex(0x35A83F)) : (H->Team == EMobaTeam::Blue ? Bleu : bPaix ? FMath::Lerp(G->Arene()->CouleurDuo(G->Arene()->Trouve(H)->Duo), Hex(0x202020), 0.35f) : Rouge);
				if (!H->bPlayer && (MobaOpt::Num(EOpt::Noms) == 1 || !H->Personne.IsEmpty())) { Text(H->Personne.IsEmpty() ? H->DisplayName : H->Personne, HX + W / 2 - 10, Y0 - 7, 15, Hex(0xE6E2D6), 1, Body, true); }
				const float Tot = FMath::Max(H->Stats.HP, H->HP + H->Shield), Q = W * H->HP / Tot, Late = bAnim ? Ease(HashCombine(GetTypeHash(H), 77), H->HP / Tot, 4.5f) : 0;
				Rect(HX, HY, W, HH, FLinearColor(0.001f, 0.0014f, 0.002f, 0.95f)); if (Late * W > Q) { Rect(HX, HY, W * Late, HH, Hex(0xE8B48A, 0.85f)); }
				Rect(HX, HY, Q, HH, C); Rect(HX, HY, Q, HH * 0.42f, FLinearColor(1, 1, 1, 0.12f)); if (H->Shield > 0) { Rect(HX + Q, HY, W * H->Shield / Tot, HH, Hex(0xD5DBE2)); }
				for (float T = 100; T < Tot; T += 100) { const bool bK = FMath::Fmod(T, 1000.f) < 1; Rect(HX + W * T / Tot, HY, bK ? 1.5f : 0.9f, bK ? HH : HH * 0.55f, FLinearColor(0, 0, 0, bK ? 0.95f : 0.62f)); }
				Rect(HX, Y0 + 18, W, 4, FLinearColor(0.001f, 0.0014f, 0.002f, 0.95f)); Rect(HX, Y0 + 18, W * H->Mana / FMath::Max(1.f, H->Stats.Mana), 4, Hex(0x3D86D8));
				Tex(TEXT("T_UI_VieC"), X0, Y0, 136, 28, FLinearColor::White); Text(FString::FromInt(G->NiveauDe(H)), X0 + 14, Y0 + 13.5f, 14, Ivory, 1, Bold, true);
				const TCHAR* St = Etat(H);
				if (St && MobaOpt::Oui(EOpt::TxEtat)) { Text(St, HX + W / 2 - 10, Y0 - (H->bPlayer ? 7 : 24), 15, Amber, 1, Bold, true); }
				if (H->RecallT > 0 && !H->bPlayer) { Rect(HX, Y0 + 26, W * (1 - H->RecallT / H->DureeRappel()), 2, Hex(0x7CC4FF)); }
				continue;
			}
			if (const AMobaBete* Be = Cast<AMobaBete>(U)) { if (Be->Grade != 1 && Be->Grade != 2) { continue; } const float Wb = Be->Grade == 2 ? 120 : 74, Hb = Be->Grade == 2 ? 8 : 5; Rect(X - Wb / 2 - 1.5f, Y - 1.5f, Wb + 3, Hb + 3, Be->Grade == 2 ? Hex(0x8A6A32) : Noir); Rect(X - Wb / 2, Y, Wb, Hb, Noir); Rect(X - Wb / 2, Y, Wb * F, Hb, Rouge); if (Be->Grade == 2) { Text(U->DisplayName, X, Y - 11, 15, Hex(0xE6E2D6), 1, Body, true); } continue; }      // la foule n'a pas de barre : on verrait plus de barres que de monstres
			const AMobaMonster* Mo = Cast<AMobaMonster>(U); const bool bBoss = Mo && Mo->Grand();
			if (Mo && !bBoss && F > 0.999f && PC->Hovered != U) { continue; }
			if (bBoss && !G->Vision->Voit(0, U->GetActorLocation())) { continue; }              // on devine l'araignee, pas sa vie
			if (U->IsStructure() && F > 0.999f && PC->Hovered != U) { continue; }        // une tour intacte n'a rien a dire
			if (U->Kind == EMobaKind::Ward) { const int32 NP = FMath::RoundToInt(U->Stats.HP); for (int32 k = 0; k < NP; ++k) { Rect(X - NP * 5 + k * 10, Y - 1, 9, 6, Noir); if (k < U->HP) { Rect(X - NP * 5 + k * 10 + 1, Y, 7, 4, U->Team == EMobaTeam::Blue ? Bleu : Rouge); } } continue; }
			if (U->Kind == EMobaKind::Pet && !static_cast<AMobaPet*>(U)->Combat()) { continue; }
			float W = U->Kind == EMobaKind::Pet ? 62 : 50, HH = 4; if (Mo) { W = bBoss ? 190 : 78; HH = bBoss ? 9 : 6; } else if (U->IsStructure()) { W = U->Kind == EMobaKind::Nexus ? 170 : 130; HH = 8; }
			FLinearColor C = U->Team == EMobaTeam::Blue ? Bleu : (U->Team == EMobaTeam::Neutral ? Hex(0xD08A34) : Rouge);
			// Dernier coup : un trait la ou l'attaque suffira, puis la barre entiere s'eclaire quand elle suffit.
			const float Pv = FMath::Max(1.f, U->Stats.HP), Coup = bCoup && Me && !Me->bDead && U->Kind == EMobaKind::Minion && U->Team != Me->Team ? Me->CoupPrevu(U) : 0.f; const bool bTue = Coup > 0 && Coup >= U->HP + U->Shield;
			if (bTue) { C = Hex(0xFFF6DC); Rect(X - W / 2 - 2.4f, Y - 2.4f, W + 4.8f, HH + 4.8f, Hex(0xE3AE43)); }
			if (HH > 6) { Rect(X - W / 2 - 2, Y - 2, W + 4, HH + 4, Hex(0x5B4828)); }
			Rect(X - W / 2 - 1, Y - 1, W + 2, HH + 2, Noir); const float Wf = bTue ? FMath::Max(W * F, 3.f) : W * F; Rect(X - W / 2, Y, Wf, HH, U->bInvulnerable ? A(C, 0.4f) : C); Rect(X - W / 2, Y, Wf, HH * 0.4f, FLinearColor(1, 1, 1, 0.12f));
			if (Coup > 0 && !bTue && Coup < Pv && FVector::DistSquared2D(Me->GetActorLocation(), U->GetActorLocation()) < FMath::Square(Me->Stats.Range + 700.f)) { Rect(X - W / 2 + W * Coup / Pv - 0.6f, Y - 1, 1.3f, HH + 2, Hex(0xFFE9B0)); }
			if (PC->Hovered == U && (Mo || U->IsStructure())) { Text(U->DisplayName + (U->bInvulnerable ? TEXT(" (protégé)") : TEXT("")), X, Y - 13, 15, Hex(0xE6E2D6), 1, Body, true); }
		}
	}
	for (const FMobaFloatText& F : G->Floating)
	{
		const FVector P = Project(F.Loc); if (P.Z <= 0) { continue; }
		const float T = F.Age / F.Vie, K = F.Age < 0.10f ? 0.7f + F.Age / 0.10f * 0.4f : 1.f;
		Text(F.Text, P.X / S + F.DriftX * T, P.Y / S - 62 * (1 - FMath::Square(1 - T)), 21 * F.Size * K, A(F.Color, 1 - T * T * T), 1, Bold, true);
	}
}

// ================================================================= Haut de l'ecran : score a droite, cible a gauche
void AMobaHUD::DrawTop()
{
	if (G->Survie) { HautRoyale(); return; } if (G->Terres) { HautTerres(); return; } if (G->Arene()) { HautArene(); return; } if (G->Nuee()) { HautNuee(); return; }
	const AMobaHero* H = G->PlayerHero; const float X = SW - 400, CY = 15.5f; const FLinearColor Trait = Hex(0x6B5630, 0.8f);
	Tex(TEXT("T_UI_Bandeau"), X, 0, 400, 36, FLinearColor::White);
	Text(FString::FromInt(G->TeamKills[0]), X + 52, CY, 19, Hex(0x5AA9F5), 1, Bold, true); Text(TEXT("vs"), X + 74, CY + 1, 12, Mist, 1, Body, true); Text(FString::FromInt(G->TeamKills[1]), X + 96, CY, 19, Hex(0xF0584C), 1, Bold, true);
	Rect(X + 122, 6, 1, 19, Trait); Glyph(TEXT("Swords"), X + 142, CY, 18, Gold); Text(FString::Printf(TEXT("%d/%d/%d"), H->Kills, H->Deaths, H->Assists), X + 157, CY, 16, Clair, 0, Body, true);
	Rect(X + 228, 6, 1, 19, Trait); Glyph(TEXT("Minion"), X + 247, CY, 18, Gold); Text(FString::FromInt(H->CS), X + 262, CY, 16, Clair, 0, Body, true);
	Rect(X + 308, 6, 1, 19, Trait); Tex(TEXT("T_UI_GClock"), X + 319, CY - 8, 16, 16, Gold); Text(Clock(G->MatchTime), X + 341, CY, 16, Clair, 0, Body, true);

	float FY = HautJournal();
	for (const FMobaKillLine& L : G->KillFeed)
	{
		Al = FMath::Clamp(FMath::Min((9 - L.Age) * 2, L.Age * 6 + 0.1f), 0.f, 1.f); const float R = 13;
		const FLinearColor KC = L.KC.R > 0.5f ? RedC : BlueC, VC = L.VC.R > 0.5f ? RedC : BlueC; const int32 KI = HeroByName(L.Killer), VI = HeroByName(L.Victim);
		const float LW = KI >= 0 ? 2 * R : Measure(L.Killer, 15, Body).X, RW = VI >= 0 ? 2 * R : Measure(L.Victim, 15, Body).X, TW = LW + RW + 54, TX = SW - 10 - TW;
		Pane(TX, FY, TW, 34, 0.9f, 0); Rect(TX + 1, FY + 1, 2, 32, KC);
		if (KI >= 0) { Round(KI, TX + 11 + R, FY + 17, R, KC); } else { Text(L.Killer, TX + 11, FY + 17, 15, Clair, 0, Body, true); }
		Glyph(TEXT("Swords"), TX + 11 + LW + 16, FY + 17, 17, Gold);
		if (VI >= 0) { Round(VI, TX + TW - 11 - R, FY + 17, R, VC, true); } else { Text(L.Victim, TX + TW - 11, FY + 17, 15, Clair, 2, Body, true); }
		FY += 40; Al = 1;
	}
}
float AMobaHUD::HautJournal() const { return MobaOpt::Oui(EOpt::FpsPing) ? 64.f : 50.f; }
void AMobaHUD::DrawCadence()
{
	const double T = FPlatformTime::Seconds(); ++CadN; if (T - CadT >= 0.5) { Cadence = CadT > 0 ? float(CadN / (T - CadT)) : 0; CadT = T; CadN = 0; }
	if (!MobaOpt::Oui(EOpt::FpsPing)) { return; }
	const UMobaEnLigne* L = UMobaEnLigne::Get(this); const int32 Ms = L && Moba::Miroir() ? FMath::Clamp(FMath::RoundToInt(L->Ping()), 0, 9999) : 0;
	Text(FString::Printf(TEXT("%d ms"), Ms), SW - 14, 48, 14.5f, Clair, 2, Body, true); if (Cadence > 0) { Text(FString::Printf(TEXT("FPS: %d"), FMath::RoundToInt(Cadence)), SW - 80, 48, 14.5f, Clair, 2, Body, true); }
}
/** Portrait rond, petite bague de bronze ; un cheveu de couleur dit l'equipe. */
void AMobaHUD::Round(int32 Idx, float CX, float CY, float R, const FLinearColor& Team, bool bGray, bool bGold)
{
	const float K = R / 40; Portrait(Idx, CX, CY, R * 1.02f, A(Team, 0), bGray); Tex(bGold ? TEXT("T_UI_BagueO") : TEXT("T_UI_Bague"), CX - 48 * K, CY - 48 * K, 96 * K, 96 * K, FLinearColor::White); if (Team.A > 0) { Ring(CX, CY, R * 1.0f, 1, Team, true); }
}
void AMobaHUD::DrawTarget()
{
	AMobaUnit* U = PC->Selected.Get();
	if (PC->bForceTarget) { for (AMobaHero* E : G->Heroes) { if (E && E->Team == EMobaTeam::Red) { U = E; break; } } }
	if (!IsValid(U) || U->bDead || (U->IsHidden() && !PC->bForceTarget)) { PC->Selected = nullptr; return; }
	const AMobaHero* H = Cast<AMobaHero>(U); const FLinearColor C = TeamUI(U->Team);
	Tex(TEXT("T_UI_Disc"), 145, 15, 54, 54, FLinearColor(0.002f, 0.003f, 0.005f, 1));
	if (H) { Portrait(H->HeroIdx, 172, 42, 27.5f, A(C, 0)); }
	Bar(212, 22, 96, 13, U->HP / FMath::Max(1.f, U->Stats.HP), U->Team == EMobaTeam::Neutral ? Hex(0xB97A2E) : (U->Team == EMobaTeam::Blue ? Hex(0x258C35) : Hex(0xB92C24)), U->Shield / FMath::Max(1.f, U->Stats.HP)); Bar(212, 41, 96, 9, U->Stats.Mana > 0 ? U->Mana / U->Stats.Mana : 0, Hex(0x2B6CBE));
	for (int32 i = 0; i < 6; ++i) { const float IX = 148 + i * 27; Rect(IX, 76, 22, 22, FLinearColor(0.002f, 0.003f, 0.005f, 0.95f)); if (H && H->Items.IsValidIndex(i)) { Tex(*FString::Printf(TEXT("T_UI_I%d"), H->Items[i]), IX, 76, 22, 22, FLinearColor::White); } }
	Tex(TEXT("T_UI_Cible"), 0, 0, 330, 112, FLinearColor::White); Click(0, 0, 318, 104, EAct::Block); StatBlock(U, 12, 17, 62, 22, 13);
	if (!H) { Glyph(U->IsStructure() ? TEXT("Tower") : (U->Kind == EMobaKind::Minion ? TEXT("Minion") : TEXT("Skull")), 172, 42, 34, C); }
	else { Tex(TEXT("T_UI_Niv"), 183, 50, 22, 22, FLinearColor::White); Text(FString::FromInt(G->NiveauDe(H)), 194, 61, 11.5f, Ivory, 1, Bold, true); Text(FString::Printf(TEXT("%d/%d/%d"), H->Kills, H->Deaths, H->Assists), 212, 62, 13, Hex(0xDAD6C8), 0, Body, true); Glyph(TEXT("Minion"), 280, 62, 13, Gold); Text(FString::FromInt(H->CS), 290, 62, 13, Hex(0xDAD6C8), 0, Body, true); }
	{ const float Z = FMath::Min(14.f, 14.f * 98 / FMath::Max(1.f, Measure(U->DisplayName, 14, Bold).X)); Text(U->DisplayName, 212, 11, Z, FMath::Lerp(C, Ivory, 0.6f), 0, Bold, true); }
	Text(FString::Printf(TEXT("%d/%d"), (int32)U->HP, (int32)U->Stats.HP), 260, 28.5f, 11, FLinearColor::White, 1, Bold, true);
}

// ================================================================= Barre principale
void AMobaHUD::DrawBottom()
{
	AMobaHero* H = G->PlayerHero; const FMobaHeroDef& D = H->Def(); const AMobaSurvie* Sv = G->Survie; const AMobaSurvie::FCombattant* Cb = Sv ? Sv->Trouve(H) : nullptr; const AMobaNuee* Nu = G->Nuee(); const int32 Niv = Sv ? Sv->Puissance(H) : Nu ? Nu->Niveau : H->Level; int32 TipEq = -1;
	// Tout est place d'apres la piece dessinee (900 x 150, voir barre() dans Art/hud.py) : statistiques, portrait, sorts, objets.
	const float X = FMath::RoundToFloat(SW / 2 - 524), Y = SH - 150; const FLinearColor Dark(0.0014f, 0.002f, 0.003f, 0.97f);
	Click(X + 20, Y + 38, 230, 112, EAct::Block); Click(X + 250, Y + 26, 628, 124, EAct::Block);

	// Portrait, experience, niveau
	const float PX = X + 230, PY = Y + 90, PR = 44.5f;
	Tex(TEXT("T_UI_Disc"), PX - 54, PY - 54, 108, 108, Dark);
	if (UTexture2D* T = Image(TEXT("T_UI_Ring"))) { const float XP = Sv ? Niv / 20.f : Nu ? FMath::Clamp(Nu->XP / FMath::Max(1.f, Nu->Besoin), 0.f, 1.f) : H->Level >= 18 ? 1.f : H->XP / AMobaHero::XPForLevel(H->Level); for (int32 k = 0; k < 2; ++k) { const float R = 53 - k * 2; Pie(T->GetResource(), PX - R, PY - R, 2 * R, 0, 0.5f, Hex(0x3A2D5C, 0.7f)); Pie(T->GetResource(), PX - R, PY - R, 2 * R, 0.5f - 0.5f * XP, 0.5f, Hex(0xA06BFF)); } }
	Portrait(H->HeroIdx, PX, PY, PR, A(Night, 0), H->bDead);

	// Sorts
	static const ETouche Tq[4] = { ETouche::SortQ, ETouche::SortW, ETouche::SortE, ETouche::SortR }; const bool bCout = MobaOpt::Oui(EOpt::CoutSorts); const float Sz = 52, AX = X + 340, AY = Y + 40, Pas = 58; int32 Tip = -1;
	struct FLabel { FString K; float X, Y, Z, CD; int32 Mana; }; TArray<FLabel> Labels;
	auto Slot = [&](const FString& Ic, float SX, float SY, float Z, float CD, float Max, const FLinearColor& Tint, const FString& K, int32 Mana)
	{
		Tex(*Ic, SX, SY, Z, Z, Tint);
		if (CD > 0) { if (UTexture2D* T = Image(TEXT("T_UI_Mask"))) { Pie(T->GetResource(), SX, SY, Z, 1 - FMath::Clamp(CD / FMath::Max(0.1f, Max), 0.f, 1.f), 1, FLinearColor(0.001f, 0.002f, 0.005f, 0.82f)); } }
		Labels.Add({ K, SX, SY, Z, CD, Mana });
	};
	// Capacite passive, puis les quatre sorts dans la forme du moment
	const float PSx = X + 294, PSy = Y + 54; const int32 NP = H->CompteurPassif(); Tex(*Moba::IconeSort(H->HeroIdx, -1), PSx, PSy, 36, 36, FLinearColor::White); const bool bPassif = Over(PSx, PSy, 36, 36);
	for (int32 i = 0; i < 4; ++i)
	{
		const FMobaAbility& Ab = H->Sort(i); const float BX = AX + i * Pas; const bool bKnown = H->Rank[i] > 0, bMana = H->Mana >= Ab.Mana || H->PhaseT[i] > 0, bRes = Ab.Charges > 0; const float CD = !bKnown ? 0 : (H->PhaseT[i] > 0 ? 0.f : (bRes ? (H->Reserve[i] > 0 ? 0.f : H->ReserveT[i]) : H->Cooldown[i]));
		Slot(Moba::IconeSort(i == 3 && H->Vole >= 0 && H->PhaseT[3] > 0 ? H->Vole : H->HeroIdx, H->ImageSort(i)), BX, AY, Sz, CD, H->AbilityCD(i), !bKnown ? FLinearColor(0.085f, 0.09f, 0.10f) : (bMana && !H->Silencieux() ? FLinearColor::White : FLinearColor(0.12f, 0.20f, 0.62f)), Touche(Tq[i]), bKnown && bCout ? (int32)Ab.Mana : 0); Click(BX, AY, Sz, Sz, EAct::Sort, i);
		if (H->PhaseT[i] > 0 || H->Allume[i]) { Cadre(BX, AY, Sz, Sz, GoldHi, 2.5f); if (H->PhaseT[i] > 0) { Rect(BX + 3, AY + Sz - 5, (Sz - 6) * FMath::Clamp(H->PhaseT[i] / 4, 0.f, 1.f), 3, GoldHi); } }
		if (Over(BX, AY, Sz, Sz)) { Tip = i; SortSurvol = i; }
	}
	const float QX = X + 582, QY = Y + 46;
	for (int32 i = 0; i < 2; ++i)
	{
		const float SX = QX + 46 * i; Slot(FString::Printf(TEXT("T_UI_S%d"), H->Invo[i]), SX, QY, 40, H->InvoCD[i], H->DelaiInvo(i), FLinearColor::White, Touche(i ? ETouche::InvoF : ETouche::InvoD), 0); Click(SX, QY, 40, 40, EAct::Sort, 10 + i);
		if (Over(SX, QY, 40, 40)) { SortSurvol = 10 + i; } if (PC->Aiming == 10 + i) { const float K = 40.f / 64; Tex(TEXT("T_UI_LogeO"), SX - 8 * K, QY - 8 * K, 80 * K, 80 * K, FLinearColor::White); }
	}

	// Vie et mana
	const float BX0 = X + 284, BW = 392; const float HF = H->HP / FMath::Max(1.f, H->Stats.HP), Late = Ease(Key(60), HF, 3.5f); const FLinearColor Vie = MobaOpt::Oui(EOpt::Daltonien) ? Hex(0xB99A1C) : Hex(0x208A34); const bool bBar = Over(BX0, Y + 104, BW, 36);
	Bar(BX0, Y + 105, BW, 16, FMath::Max(HF, Late), Late > HF + 0.002f ? Hex(0xD9A070) : Vie, H->Shield / FMath::Max(1.f, H->Stats.HP)); if (Late > HF + 0.002f) { Bar(BX0, Y + 105, BW * HF, 16, 1, Vie); } if (HF < 0.25f) { Rect(BX0, Y + 105, BW * HF, 16, Hex(0xC02A20)); }
	Bar(BX0, Y + 125, BW, 13, H->Mana / FMath::Max(1.f, H->Stats.Mana), Hex(0x2A63B8));

	// Objets, balise, rappel
	const float IX = X + 706, IY = Y + 37, TX = X + 836; int32 TipItem = -1, TipSlot = -1; const FLinearColor Vide1(0.0028f, 0.0042f, 0.0055f, 0.97f);
	static const ETouche To[7] = { ETouche::Objet, ETouche::Objet2, ETouche::Objet3, ETouche::Objet4, ETouche::Objet5, ETouche::Objet6, ETouche::Balise };
	auto PlaceObjet = [&](int32 i) { const bool bBal = i == 6; if (Sv && !bBal) { i += 4; } return bBal ? FVector4f(TX, IY, 32, 38) : FVector4f(IX + (i % 3) * 42, IY + (i / 3) * 42, 38, 38); };
	if (Sv) { Equipement(IX, IY, TipEq); } const bool bTe = G->Terres != nullptr; if (bTe) { BarreTerres(IX, IY, TX); }
	const int32 NbO = G->Epreuve ? 6 : 7;
	for (int32 i = 0; i < NbO && !bTe && !Nu; ++i)
	{
		if (Sv && i > 1 && i < 6) { continue; }      // sur l'ile : quatre pieces d'equipement, deux places dans le sac
		const FVector4f Q = PlaceObjet(i); Rect(Q.X, Q.Y, Q.Z, Q.W, Vide1); const int32 I = H->ObjetEn(i); Click(Q.X, Q.Y, Q.Z, Q.W, EAct::Objet, i); if (I < 0) { continue; }
		const FMobaItem& O = Moba::Items()[I]; float Tot = 1; const float CD = H->RechargeObjet(i, &Tot); const bool bVide = (i == 6 || O.Conso()) && H->NombreEn(i) <= 0, bOff = bVide || CD > 0; const float Cr = i == 6 ? 0.08f : 0.f;
		Tex(*FString::Printf(TEXT("T_UI_I%d"), I), Q.X, Q.Y, Q.Z, Q.W, bOff ? FLinearColor(0.42f, 0.42f, 0.46f) : FLinearColor::White, Cr, 0, 1 - Cr, 1);
		if (CD > 0) { if (UTexture2D* T = Image(TEXT("T_UI_Mask"))) { Pie(T->GetResource(), Q.X, Q.Y + (Q.W - Q.Z) / 2, Q.Z, 1 - FMath::Clamp(CD / FMath::Max(0.1f, Tot), 0.f, 1.f), 1, FLinearColor(0.001f, 0.002f, 0.005f, 0.82f)); } }
		if (H->PotionT > 0 && H->PotionId == I) { Rect(Q.X, Q.Y + Q.W - 3, Q.Z * FMath::Clamp(H->PotionT / 15, 0.f, 1.f), 3, Life); }
		if (Over(Q.X, Q.Y, Q.Z, Q.W)) { TipItem = I; TipSlot = i; if (O.Active()) { SortSurvol = 20 + i; } } if (PC->Aiming == 20 + i) { Cadre(Q.X, Q.Y, Q.Z, Q.W, GoldHi, 2.5f); }
	}
	const bool bRap = !G->Epreuve && Over(TX, IY + 42, 32, 38); if (G->Epreuve) { Rect(TX, IY, 32, 38, Vide1); } Rect(TX, IY + 42, 32, 38, Vide1); if (!G->Epreuve) { Tex(Sv ? TEXT("T_UI_sMS") : TEXT("T_UI_GHome"), TX + 4, IY + 46, 24, 24, bRap ? GoldHi : Hex(0x7FB4DC)); } if (Sv && H->bMonte) { Cadre(TX, IY + 42, 32, 38, GoldHi, 1.5f); } if (!G->Epreuve) { Click(TX, IY + 42, 32, 38, EAct::Recall); }

	if (Nu) { ArmesNuee(IX, IY, TX, false); }
	// La piece vient par-dessus : les icones sont serties dedans
	Tex(TEXT("T_UI_Barre"), X, Y, 900, 150, FLinearColor::White);
	StatBlock(H, X + 34, Y + 57, 70, 23.5f, 15.5f);

	if (Cb) { for (int32 i = 0; i < 4; ++i) { const int32 Qu = Cb->Q[i]; if (Qu > (i == 3 ? 1 : -1)) { Cadre(AX + i * Pas + 1, AY + 1, Sz - 2, Sz - 2, FMath::Lerp(AMobaSurvie::Couleur(Qu), FLinearColor::White, Qu ? 0.12f : 0.f), 2.4f); } } }
	if (H->bDead && !Sv && !G->Epreuve) { Text(FString::FromInt(FMath::CeilToInt(H->RespawnT)), PX, PY, 40, Ivory, 1, Bold, true); }
	Text(FString::FromInt(Niv), PX + 20, PY + 44, 14, Ivory, 1, Bold, true);
	for (const FLabel& L : Labels)
	{
		if (L.CD > 0) { Text(Delai(L.CD), L.X + L.Z / 2, L.Y + L.Z * 0.47f, L.Z * 0.46f, Ivory, 1, Bold, true); }
		Tient(L.K, L.X + 4, L.Y + L.Z - 8, L.Z - 10, 13, Ivory, 0, Bold, true); if (L.Mana > 0) { Text(FString::FromInt(L.Mana), L.X + L.Z - 3, L.Y + 7.5f, 11.5f, Hex(0xBFD8F5), 2, Bold, true); }
	}
	if (Nu) { ArmesNuee(IX, IY, TX, true); }
	if (NP > 0) { Text(FString::FromInt(NP), PSx + 33, PSy + 29, 13, Ivory, 2, Bold, true); }
	for (int32 i = 0; i < 4; ++i) { if (H->Sort(i).Charges > 0 && H->Rank[i] > 0) { Text(FString::FromInt(H->Reserve[i]), AX + i * Pas + Sz - 4, AY + Sz - 8, 14, GoldHi, 2, Bold, true); } }
	for (int32 i = 0; i < 7 && !bTe && !Nu; ++i)
	{
		const int32 I = H->ObjetEn(i); if (I < 0 || (Sv && i > 1 && i < 6)) { continue; } const FMobaItem& O = Moba::Items()[I]; const FVector4f Q = PlaceObjet(i); const float CD = H->RechargeObjet(i); const int32 N = H->NombreEn(i); if (CD > 0) { Text(Delai(CD), Q.X + Q.Z / 2, Q.Y + Q.W * 0.42f, 15, Ivory, 1, Bold, true); }
		if (O.Active() || I == 54 || O.Ef(EEff::QueteFin)) { Tient(Touche(To[i]), Q.X + 3, Q.Y + Q.W - 7, Q.Z - 12, 11.5f, Ivory, 0, Bold, true); } if ((i == 6 || O.Conso() || N > 1) && N > 0 && (N > 1 || i == 6 || O.Pile() > 1)) { Text(FString::FromInt(N), Q.X + Q.Z - 3, Q.Y + 8, 13, Ivory, 2, Bold, true); }
		int32 Pile = 0; for (EEff E : { EEff::Larme, EEff::Gloire, EEff::BrasArmure, EEff::Orgueil, EEff::CoeurAcier, EEff::Ages, EEff::Quete, EEff::Glaneur }) { if (O.Ef(E)) { Pile = FMath::FloorToInt(H->EffN[(int32)E]); break; } } if (O.Ef(EEff::Jungle)) { Pile = (int32)H->JungleN; } if (Pile > 0 && !O.Conso()) { Text(FString::FromInt(Pile), Q.X + Q.Z - 3, Q.Y + Q.W - 7, 11.5f, GoldHi, 2, Bold, true); }
	}
	if (!G->Epreuve) Tient(Touche(ETouche::Rappel), TX + 3, IY + 73, 26, 11.5f, Ivory, 0, Bold, true);
	bool bRang = false;
	for (int32 i = 0; i < 4; ++i)
	{
		const float BX = AX + i * Pas, CX = BX + 26; const float E = Ease(Key(30, i), Over(BX, AY, Sz, Sz) || PC->Aiming == i ? 1 : 0), K = Sz / 64;
		if (E > 0) { const float OA = Al; Al *= E; Tex(TEXT("T_UI_LogeO"), BX - 8 * K, AY - 8 * K, 80 * K, 80 * K, FLinearColor::White); Al = OA; }
		const int32 Max = i == 3 ? 3 : 5, Rg = H->Rank[i] - (i == 3 && (H->HeroIdx == 13 || H->HeroIdx == 66)); for (int32 r = 0; r < Max && r < Rg; ++r) { Rect(CX + (r - (Max - 1) * 0.5f) * 9.5f - 2.9f, Y + 96.5f, 5.8f, 2.8f, Hex(0xF2C45E)); }
		if (H->CanRankUp(i))
		{
			bRang = true; const float O = Ease(Key(31, i), Over(CX - 18, Y - 12, 36, 36) ? 1 : 0), Z = 40 + 4 * O, UY = Y + 6; Tex(TEXT("T_UI_Plus"), CX - Z / 2, UY - Z / 2, Z, Z, FLinearColor::White); Click(CX - 18, Y - 12, 36, 36, EAct::RankUp, i);
		}
	}
	if (TipSlot >= 0) { const FVector4f Q = PlaceObjet(TipSlot); const float K = 38.f / 64; if (TipSlot < 6) { Tex(TEXT("T_UI_LogeO"), Q.X - 8 * K, Q.Y - 8 * K, 80 * K, 80 * K, FLinearColor::White); } else { Cadre(Q.X, Q.Y, Q.Z, Q.W, GoldHi, 1.5f); } }
	const FLinearColor Blanc(0.95f, 0.95f, 0.92f);
	Text(FString::Printf(TEXT("%d / %d"), (int32)H->HP, (int32)H->Stats.HP), BX0 + BW / 2, Y + 113, 14, Blanc, 1, Bold, true); if (H->Stats.Mana > 0) { Text(FString::Printf(TEXT("%d / %d"), (int32)H->Mana, (int32)H->Stats.Mana), BX0 + BW / 2, Y + 131.5f, 12, Blanc, 1, Bold, true); }
	Text(FString::Printf(TEXT("+%.1f"), H->Stats.HPRegen), BX0 + BW - 7, Y + 113, 12, Hex(0xC4E9C2), 2, Body, true); if (H->Stats.ManaRegen > 0) { Text(FString::Printf(TEXT("+%.1f"), H->Stats.ManaRegen), BX0 + BW - 7, Y + 131.5f, 11, Hex(0xC2D6F2), 2, Body, true); }

	// Or et boutique
	const float GX = X + 704, GY = Y + 121.5f; const bool bCanShop = Nu ? false : bTe ? G->Terres->PresFoyer(H) : Sv ? Sv->EtalPres(H) >= 0 : H->AuComptoir(); const float E = Ease(Key(32), !Nu && Over(GX, GY, 166, 23.5f) ? 1 : 0);
	Rect(GX + 2.5f, GY + 2.5f, 161, 18.5f, Hex(0xC08A35, (bCanShop ? 0.13f + 0.05f * FMath::Sin(GetWorld()->GetRealTimeSeconds() * 3) : 0) + 0.20f * E));
	{ const FString Or = Num(Nu && Nu->Trouve(H) ? Nu->Trouve(H)->Or : H->Gold); const float W = Measure(Or, 16, Bold).X + 23; Tex(TEXT("T_UI_Coin"), GX + 83 - W / 2 - 1, GY + 2.5f, 19, 19, FLinearColor::White); Text(Or, GX + 83 - W / 2 + 23, GY + 12, 16, Hex(0xE9C878), 0, Bold, true); if (!Nu) { Tient(Touche(ETouche::Boutique), GX + 156, GY + 12, 16, 12, Mist, 1, Bold, true); } }
	if (!Nu) { Click(GX, GY, 166, 23.5f, EAct::OpenShop); }

	// Bonus actifs, en petit au-dessus des sorts
	float FX = X + 268; const float FY = Y - (bRang ? 48 : 10); const float RuneX = FX - 1, RuneY = FY - 1;
	if (G->Epreuve) { if (G->Arene()) { BrodArene(FX, FY); } if (Nu) { OutilsNuee(FX, FY); } } else { RondImage(FString::Printf(TEXT("T_UI_R%d%d"), H->Page.V1, H->Page.R1[0]), RuneX + 15, RuneY + 15, 15, FLinearColor::White); { int32 Pile = 0; Pile = (int32)H->RN[Moba::Ix(H->Page.V1, H->Page.R1[0])]; if (Pile > 0) { Text(FString::FromInt(Pile), RuneX + 28, RuneY + 23, 12.5f, Ivory, 2, Bold, true); } } FX += 38; }
	auto Buff = [&](int32 i, const FString& T) { Case(FString::Printf(TEXT("T_UI_B%d"), i), FX, FY, 28, FLinearColor::White, false); Text(T, FX + 27, FY + 22, 12.5f, Ivory, 2, Bold, true); FX += 34; };
	auto Sec = [](float T) { return FString::FromInt(FMath::CeilToInt(T)); };
	if (H->Crest == EMobaBuff::Ember) { Buff(0, Sec(H->CrestT)); } if (H->Crest == EMobaBuff::Tide) { Buff(1, Sec(H->CrestT)); } if (H->bBossBuff) { Buff(2, Sec(H->BossBuffT)); }
	if (const int32 NA = G->AltarsOf(H->Team)) { Buff(3, FString::FromInt(NA)); } if (bTe) { BonusTerres(FX, FY); }

	// Details au survol seulement
	const float TB = Y + (bRang ? -18 : 18);
	if (Tip >= 0)
	{
		const FMobaAbility& Ab = H->Sort(Tip); FString B = Ab.Desc; const bool bLong = MobaOpt::Oui(EOpt::BullesLongues) || PC->IsInputKeyDown(EKeys::LeftShift);
		if (Ab.Damage > 0) { B += FString::Printf(TEXT(" %d dégâts."), (int32)H->AbilityDamage(Tip)); }
		if (Ab.Heal > 0) { B += FString::Printf(TEXT(" Rend %d PV."), (int32)(Ab.Heal + Ab.HealPerLevel * FMath::Max(0, H->Rank[Tip] - 1) + Ab.APRatio * H->Stats.AP)); }
		if (bLong)
		{
			TArray<FString> P; const TCHAR* Q = Ab.bMagic ? TEXT("magiques") : TEXT("physiques");
			if (Ab.Damage > 0) { P.Add(FString::Printf(TEXT("%d de base, +%d par rang (%s)"), (int32)Ab.Damage, (int32)Ab.DamagePerLevel, Q)); } if (Ab.ADRatio > 0) { P.Add(FString::Printf(TEXT("+%d %% de l'attaque"), FMath::RoundToInt(Ab.ADRatio * 100))); } if (Ab.BADRatio > 0) { P.Add(FString::Printf(TEXT("+%d %% de l'attaque bonus"), FMath::RoundToInt(Ab.BADRatio * 100))); } if (Ab.APRatio > 0) { P.Add(FString::Printf(TEXT("+%d %% de la puissance"), FMath::RoundToInt(Ab.APRatio * 100))); } if (Ab.PVMoi > 0) { P.Add(FString::Printf(TEXT("+%.1f %% de vos PV"), Ab.PVMoi * 100)); } if (Ab.PVCible > 0) { P.Add(FString::Printf(TEXT("+%.1f %% des PV de la cible"), Ab.PVCible * 100)); }
			if (Ab.Type != EMobaCast::Buff) { P.Add(FString::Printf(TEXT("portée %d"), (int32)(Ab.Type == EMobaCast::Nova || Ab.Type == EMobaCast::Heal ? Ab.Radius : Ab.Range))); } if (P.Num()) { B += TEXT(" Détail : ") + FString::Join(P, TEXT(", ")) + TEXT("."); }
		}
		if (Sv && H->Rank[Tip] <= 0) { B += TEXT(" À trouver dans un coffre ou chez un marchand."); } else if (Tip == 3 && H->Level < 6) { B += TEXT(" Disponible au niveau 6."); }
		Tooltip(Ab.Name, FString::Printf(TEXT("%d mana  ·  %.0f s de recharge"), (int32)Ab.Mana, H->AbilityCD(Tip)), B, AX + 26 + Tip * Pas, TB);
	}
	else if (SortSurvol >= 10 && SortSurvol < 20) /* a partir de 20, un objet qui s'active : sa bulle est plus bas */ { const int32 i = SortSurvol - 10; const FMobaInvo& I = Moba::Invocateurs()[H->Invo[i]]; Tooltip(I.Nom, FString::Printf(TEXT("%.0f s de recharge"), H->DelaiInvo(i)), I.Desc, QX + 20 + 46 * i, TB); }
	else if (!G->Epreuve && H->Page.V1 >= 0 && Over(RuneX, RuneY, 30, 30)) { const FMobaRune& Q = Moba::Voies()[H->Page.V1].R[H->Page.R1[0]]; Tooltip(Q.Nom, FString::Printf(TEXT("%s et %s"), Moba::Voies()[H->Page.V1].Nom, Moba::Voies()[H->Page.V2].Nom), Q.Desc, RuneX + 15, TB); }
	else if (bPassif) { Tooltip(D.PassifNom, TEXT("Capacité passive"), D.Passif, PSx + 18, TB); }
	else if (TipEq >= 0) { BulleEquipement(TipEq, IX + 61, Y + 18); }
	else if (bRap && Sv) { Tooltip(TEXT("Monture"), FString(), TEXT("Appelle votre monture. Attaquer, lancer un sort ou être touché vous fait descendre."), TX + 16, Y + 18); }
	else if (bRap) { Tooltip(TEXT("Rappel"), FString(), bTe ? TEXT("Vous ramène à votre lit après quelques secondes sans bouger.") : TEXT("Vous ramène à la fontaine après quelques secondes sans bouger."), TX + 16, Y + 18); }
	else if (TipItem >= 0) { BulleObjet(TipItem, TipSlot == 6 ? TX + 16 : IX + 61, Y + 18, bCanShop && TipSlot < 6 && Moba::Items()[TipItem].Cost > 0 ? FString::Printf(TEXT("Clic droit : vendre pour %d or."), (int32)H->Revente(TipSlot)) : FString()); }
	else if (bBar) { Tooltip(TEXT("Vie et mana"), FString(), FString::Printf(TEXT("Récupère %.1f vie et %.1f mana par seconde."), H->Stats.HPRegen, H->Stats.ManaRegen), BX0 + BW / 2, TB); }
	else if (Over(X + 20, Y + 40, 150, 110) || PC->bStats)
	{
		const FMobaStats& Q8 = H->Stats; auto Pc = [](float V) { return FString::Printf(TEXT("%d %%"), FMath::RoundToInt(V * 100)); };
		struct FLigne { const TCHAR* N; const TCHAR* Sg; FString V; }; const FLigne L[16] = {
			{ TEXT("Attaque"), TEXT("AD"), Num(Q8.AD) }, { TEXT("Puissance"), TEXT("AP"), Num(Q8.AP) }, { TEXT("Armure"), TEXT("AR"), Num(Q8.Armor) }, { TEXT("Résistance magique"), TEXT("MR"), Num(Q8.MR) },
			{ TEXT("Coups par seconde"), TEXT("AS"), FString::Printf(TEXT("%.2f"), H->AttackSpeed()) }, { TEXT("Hâte des sorts"), TEXT("CD"), Num(Q8.Hate) }, { TEXT("Chance de critique"), TEXT("CR"), Pc(Q8.Crit) }, { TEXT("Vitesse"), TEXT("MS"), Num(H->MoveSpeed()) },
			{ TEXT("Létalité et pénétration"), TEXT("LT"), FString::Printf(TEXT("%d | %d %%"), FMath::RoundToInt(Q8.Letalite), FMath::RoundToInt(Q8.PenArm * 100)) }, { TEXT("Pénétration magique"), TEXT("PM"), FString::Printf(TEXT("%d | %d %%"), FMath::RoundToInt(Q8.PenMag), FMath::RoundToInt(Q8.PenMagPct * 100)) },
			{ TEXT("Vol de vie"), TEXT("LS"), Pc(Q8.LifeSteal) }, { TEXT("Omnivampirisme"), TEXT("LS"), Pc(Q8.Omni) }, { TEXT("Soins et boucliers"), TEXT("SO"), Pc(Q8.SoinP) }, { TEXT("Ténacité"), TEXT("AR"), Pc(Q8.Tenacity) }, { TEXT("Dégâts critiques"), TEXT("CR"), Pc(1.75f + Q8.DegCrit) }, { TEXT("Portée d'attaque"), TEXT("LT"), Num(H->Portee(nullptr)) } };
		const float W = 560, HH = 212, SX = X + 20, SY = Y + 28 - HH; Pane(SX, SY, W, HH, 1, 1); Rect(SX + W / 2, SY + 12, 1, HH - 24, Hex(0x6B5630, 0.6f));
		for (int32 i = 0; i < 16; ++i) { const float LX = SX + (i / 8) * W / 2, CY = SY + 22 + (i % 8) * 24; Text(L[i].V, LX + W / 2 - 16, CY, 15, Ivory, 2, Bold, true); Tex(*(FString(TEXT("T_UI_s")) + L[i].Sg), LX + 14, CY - 9, 18, 18, Gold); Text(L[i].N, LX + 42, CY, 15, Clair, 0, Body, true); }
	}
}

// ================================================================= Domination
/** Les deux Nexus se vident : points restants de part et d'autre, tours tenues au milieu. */
void AMobaHUD::DrawDomination()
{
	const float W = 620, X = SW / 2 - W / 2, H = 62; Tex(TEXT("T_UI_FadeV"), X - 90, 0, W + 180, 104, FLinearColor(0, 0, 0, 0.62f), 0, 1, 1, 0);
	for (int32 T = 0; T < 2; ++T)
	{
		const float BX = T == 0 ? X : X + W - 196, F = FMath::Clamp(G->Score[T] / 500, 0.f, 1.f); const FLinearColor C = T == 0 ? Hex(0x3F8FE0) : Hex(0xD8483C); const bool bPerd = G->Meneur >= 0 && G->Meneur != T;
		const float Pu = bPerd ? 0.65f + 0.35f * FMath::Sin(GetWorld()->GetTimeSeconds() * 4) : 1.f; Text(FString::FromInt(FMath::CeilToInt(G->Score[T])), T == 0 ? BX + 196 : BX, 24, 34, FMath::Lerp(C, Ivory, 0.35f * Pu), T == 0 ? 2 : 0, Bold, true);
		Rect(BX, 44, 196, 8, FLinearColor(0, 0, 0, 0.9f)); Rect(T == 0 ? BX + 1 : BX + 1 + 194 * (1 - F), 45, 194 * F, 6, C);
	}
	const int32 N = G->Points.Num(); for (int32 i = 0; i < N; ++i)
	{
		const AMobaPoint* P = G->Points[i]; if (!P) { continue; } const float A0 = -PI / 2 + (i - N / 2) * 2 * PI / N, CX = SW / 2 + (i - (N - 1) / 2.f) * 38, CY = 30; (void)A0; const FLinearColor C = P->Camp == EMobaTeam::Neutral ? Hex(0x8E8876) : TeamUI(P->Camp);
		Tex(TEXT("T_UI_Disc"), CX - 16, CY - 16, 32, 32, Hex(0x0A0E14)); Ring(CX, CY, 15.5f, 1, A(C, 0.85f)); if (P->Avance > 0) { Ring(CX, CY, 18.5f, P->Avance, P->bDispute ? Amber : TeamUI(P->Preneur), true); } Glyph(TEXT("Tower"), CX, CY, 19, C); if (Over(CX - 16, CY - 16, 32, 32)) { Text(P->Nom, CX, 66, 15, Ivory, 1, Bold, true); }
	}
	(void)H;
}

// ================================================================= Mini-carte et allies
/** Carre comme sur LoL : la carte est une bande au milieu, une peinture remplit le haut et le bas. */
float AMobaHUD::TailleCarte() const
{
	// La barre du bas va de 504 a gauche du centre a 354 a droite ; il faut encore la place du bouton de camera
	const float K = FMath::GetMappedRangeValueClamped(FVector2f(0, 100), FVector2f(0.75f, 1.5f), MobaOpt::Val(EOpt::TailleCarte)); return FMath::Min(K, FMath::Max(0.6f, (SW / 2 - (MobaOpt::Oui(EOpt::CarteGauche) ? 504 : 354) - 52) / (CarteC + 11)));
}
float AMobaHUD::Recul() const { const AMobaCameraPawn* C = PC ? Cast<AMobaCameraPawn>(PC->GetPawn()) : nullptr; return C ? C->CurDist : 2500.f; }
void AMobaHUD::DrawMinimap()
{
	if (G->Survie) { MiniIle(); return; } if (G->Terres) { MiniTerres(); return; } if (G->Epreuve) { MiniArene(); return; }
	const float K = TailleCarte(), C = CarteC * K; const bool bG = MobaOpt::Oui(EOpt::CarteGauche);
	const float X = bG ? 6 : SW - C - 6, Y0 = SH - C - 6, W = C, H = Moba::Carte().BandeH * C, Y = Y0 + Moba::Carte().BandeY * C; const FMobaCarte& Ca = Moba::Carte(); const FVector2D VueMin = Ca.VueMin, VueMax = Ca.VueMax, MapMin = Ca.Min, MapMax = Ca.Max;
	const FVector2D U0 = (VueMin - MapMin) / (MapMax - MapMin), U1 = (VueMax - MapMin) / (MapMax - MapMin);
	Click(X - 9, Y0 - 9, C + 15, C + 15, EAct::Block); Tex(TEXT("T_UI_MiniFond"), X, Y0, C, C, FLinearColor::White); Tex(*Ca.Mini(), X, Y, W, H, FLinearColor::White, U0.X, U0.Y, U1.X, U1.Y); Click(X, Y, W, H, EAct::Minimap);
	// Ce que l'equipe ne voit pas est sombre aussi sur la carte
	if (G->Vision && G->Vision->bVoile) { Calque(G->Vision->Voile, X, Y, W, H, U0, U1); }
	auto To = [&](const FVector& P) { return FVector2D(X + (P.X - VueMin.X) / (VueMax.X - VueMin.X) * W, Y + (P.Y - VueMin.Y) / (VueMax.Y - VueMin.Y) * H); };
	auto Dot = [&](const FVector2D& P, float R, const FLinearColor& Cl) { Tex(TEXT("T_UI_Disc"), P.X - R - 1.1f, P.Y - R - 1.1f, 2 * R + 2.2f, 2 * R + 2.2f, FLinearColor(0, 0, 0, 0.95f)); Tex(TEXT("T_UI_Disc"), P.X - R, P.Y - R, 2 * R, 2 * R, Cl); };
	auto Sign = [&](const TCHAR* N, const FVector2D& P, float Z, const FLinearColor& Cl) { Glyph(N, P.X, P.Y, Z + 3.5f, FLinearColor(0, 0, 0, 0.95f)); Glyph(N, P.X, P.Y, Z, Cl); };
	if (MobaOpt::Oui(EOpt::CarteCamps))
	{
		for (const AMobaCamp* Cp : G->Camps)
		{
			if (!Cp) { continue; }
			const FVector2D P = To(Cp->GetActorLocation()); if (!Cp->IsAlive()) { if (MobaOpt::Oui(EOpt::CarteDelais) && Cp->Timer > 0) { Text(FString::FromInt(FMath::CeilToInt(Cp->Timer)), P.X, P.Y, 11, Hex(0xE0A348), 1, Bold, true); } continue; }
			if (Cp->Type == EMobaMonsterType::Boss || Cp->Type == EMobaMonsterType::Vouivre || Cp->Type == EMobaMonsterType::Silure || Cp->Type == EMobaMonsterType::Belier) { Sign(TEXT("Skull"), P, 17, Hex(0xD9BCF0)); } else { Dot(P, 2.2f, Hex(0xE0A348)); }
		}
	}
	for (const AMobaAltar* A1 : G->Altars)
	{
		if (!A1) { continue; }
		Sign(TEXT("Altar"), To(A1->GetActorLocation()), 21, A1->Progress > 0 && FMath::Fmod(GetWorld()->GetTimeSeconds(), 0.6f) < 0.3f ? (A1->bContested ? Amber : TeamUI(A1->Taker)) : (A1->Holder == EMobaTeam::Neutral ? Hex(0xB8B2CC) : TeamUI(A1->Holder)));
	}
	for (const AMobaRelic* R : G->Relics) { if (R) { Sign(TEXT("Plus"), To(R->GetActorLocation()), R->Forme == 2 ? 18 : (G->Relics.Num() > 1 ? 11 : 14), R->Forme == 2 ? (R->bReady ? Hex(0xC08CFF) : Hex(0x55456B)) : (R->bReady ? Hex(0x62F08A) : Hex(0x4B6B55))); } }
	for (const AMobaPoint* Q : G->Points)
	{
		if (!Q) { continue; } const FVector2D P = To(Q->GetActorLocation()); const FLinearColor Cl = Q->Camp == EMobaTeam::Neutral ? Hex(0xB8B2A2) : TeamUI(Q->Camp); Dot(P, 11, Hex(0x0C1016)); Ring(P.X, P.Y, 11.5f, 1, A(Cl, 0.9f)); if (Q->Avance > 0) { Ring(P.X, P.Y, 14.5f, Q->Avance, Q->bDispute ? Amber : TeamUI(Q->Preneur), true); } Sign(TEXT("Tower"), P, 15, Cl);
	}
	for (const AMobaUnit* U : G->Units)
	{
		if (!IsValid(U) || U->bDead || U->IsHero() || U->Kind == EMobaKind::Monster || U->IsHidden() || (U->Kind == EMobaKind::Pet && !static_cast<const AMobaPet*>(U)->Combat())) { continue; }
		const FVector2D P = To(U->GetActorLocation()); const FLinearColor Cl = U->Team == EMobaTeam::Blue ? Hex(0x4FA3F5) : Hex(0xEE4B3E);
		if (U->Kind == EMobaKind::Turret) { Sign(TEXT("Tower"), P, 14, Cl); } else if (U->Kind == EMobaKind::Ward) { Glyph(TEXT("Etoile"), P.X, P.Y, 12, FLinearColor(0, 0, 0, 0.95f)); Glyph(TEXT("Etoile"), P.X, P.Y, 9, U->Team == EMobaTeam::Blue ? Hex(0x7BE08C) : Cl); } else { Dot(P, U->Kind == EMobaKind::Minion ? 1.5f : (U->Kind == EMobaKind::Nexus ? 5.f : 3.2f), Cl); }
	}
	for (const AMobaHero* U : G->Heroes)
	{
		if (!U || U->bDead || U->IsHidden()) { continue; }
		const FVector2D P = To(U->GetActorLocation()); const FLinearColor Cl = U->bPlayer ? Hex(0xF4F0E2) : TeamUI(U->Team);
		Tex(TEXT("T_UI_Disc"), P.X - 11.6f, P.Y - 11.6f, 23.2f, 23.2f, FLinearColor(0, 0, 0, 0.95f)); Tex(TEXT("T_UI_Disc"), P.X - 10.8f, P.Y - 10.8f, 21.6f, 21.6f, Cl); Portrait(U->HeroIdx, P.X, P.Y, 9.2f, A(Cl, 0));
	}
	if (const APawn* Cam = PC->GetPawn())
	{
		const FVector2D P = To(Cam->GetActorLocation()); const float VW = Recul() / (VueMax.X - VueMin.X) * W, VH = 0.72f * Recul() / (VueMax.Y - VueMin.Y) * H;
		const float L = FMath::Max(X, P.X - VW / 2), T = FMath::Max(Y, P.Y - VH / 2), R = FMath::Min(X + W, P.X + VW / 2), B = FMath::Min(Y + H, P.Y + VH / 2); const FLinearColor Wh(1, 1, 1, 0.80f);
		Rect(L, T, R - L, 1.1f, Wh); Rect(L, B - 1.1f, R - L, 1.1f, Wh); Rect(L, T, 1.1f, B - T, Wh); Rect(R - 1.1f, T, 1.1f, B - T, Wh);
	}
	Tex(TEXT("T_UI_MiniC"), X - 12 * K, Y0 - 12 * K, C + 18 * K, C + 18 * K, FLinearColor::White);
}
void AMobaHUD::DrawBoutonCam()
{
	// Colle au cadre de la mini-carte, en bas, du cote du champ de bataille
	const float K = TailleCarte(), Z = 34, Marge = MobaOpt::Oui(EOpt::CarteGauche) ? 6 + CarteC * K + 7 * K : SW - 6 - CarteC * K - 11 * K - Z, Y = SH - 4 - Z;
	const bool bO = Over(Marge, Y, Z, Z), bV = PC->bCamLocked; const float E = Ease(Key(1610), bO ? 1 : 0);
	Rect(Marge, Y, Z, Z, FLinearColor(0.004f, 0.006f, 0.009f, 0.92f)); if (bV) { Rect(Marge + 1, Y + 1, Z - 2, Z - 2, Hex(0xC8923C, 0.13f)); } Cadre(Marge, Y, Z, Z, FMath::Lerp(Hex(0x6B5630), GoldHi, E), 1.2f);
	Glyph(bV ? TEXT("CamV") : TEXT("CamL"), Marge + Z / 2, Y + Z / 2, 25, FMath::Lerp(bV ? Gold : Hex(0x9AA3AB), bV ? GoldHi : Ivory, E)); Click(Marge, Y, Z, Z, EAct::CamVerrou);
	if (bO) { Tooltip(bV ? TEXT("Caméra verrouillée") : TEXT("Caméra libre"), FString::Printf(TEXT("Touche %s"), *MobaOpt::Nom(ETouche::Verrou)), FString(), Marge + Z / 2, Y - 10); }
}
/** Portraits des allies, au-dessus de la mini-carte ou le long du bord gauche. */
void AMobaHUD::DrawAllies()
{
	const float KC = TailleCarte(); const bool bG = MobaOpt::Oui(EOpt::AlliesGauche), bMemeCote = bG == MobaOpt::Oui(EOpt::CarteGauche);
	const float R = 22, CY = bMemeCote ? SH - CarteC * KC - 6 - 12 * KC - 46 : SH - 200, Pas = bG ? 60 : -60; float CX = bG ? 34 : SW - 34; int32 Mis = 0;
	for (int32 i = 0; i < G->Heroes.Num() && Mis < 9; ++i)
	{
		const AMobaHero* H = G->Heroes[i]; if (!H || H->bPlayer || H->Team != EMobaTeam::Blue || H->bAbsent) { continue; } ++Mis;
		const bool bO = Over(CX - R, CY - R, 2 * R, 2 * R); const float F = H->bDead ? 0 : H->HP / H->Stats.HP;
		Round(H->HeroIdx, CX, CY, R, FLinearColor(0, 0, 0, 0), H->bDead, bO);
		if (H->bDead && !G->Epreuve) { Text(FString::FromInt(FMath::CeilToInt(H->RespawnT)), CX, CY, 21, Ivory, 1, Bold, true); }
		Rect(CX - 24, CY + R + 6, 48, 12, FLinearColor(0, 0, 0, 0.9f)); Bar(CX - 23, CY + R + 7, 46, 6, F, F < 0.3f ? Hex(0xC02A20) : Hex(0x2A9A3C)); Bar(CX - 23, CY + R + 14, 46, 3, H->bDead ? 0 : H->Mana / FMath::Max(1.f, H->Stats.Mana), Hex(0x2F72CC));
		Tex(TEXT("T_UI_Niv"), CX + 6, CY + 6, 22, 22, FLinearColor::White); Text(FString::FromInt(G->NiveauDe(H)), CX + 17, CY + 17, 11.5f, Ivory, 1, Bold, true);
		if (H->Rank[3] > 0 && !H->bDead) { const bool bUlt = H->Cooldown[3] <= 0; Tex(TEXT("T_UI_Disc"), CX - 5.5f, CY - R - 7.5f, 11, 11, FLinearColor(0, 0, 0, 0.95f)); Tex(TEXT("T_UI_Disc"), CX - 4, CY - R - 6, 8, 8, bUlt ? Hex(0x55E07A) : Hex(0x2B3A34)); }
		Click(CX - R, CY - R, 2 * R, 2 * R, EAct::Ally, i); CX += Pas;
	}
}
FString AMobaHUD::Delai(float T) const
{
	const int32 M = MobaOpt::Num(EOpt::Recharge); if (M == 0) { return FString(); } if (T < 1) { return FString::Printf(TEXT("%.1f"), T); }
	const int32 X = FMath::CeilToInt(T); return M == 2 && X >= 60 ? FString::Printf(TEXT("%d:%02d"), X / 60, X % 60) : FString::FromInt(X);
}

// ================================================================= Tableau des scores : les deux equipes face a face
void AMobaHUD::DrawScores(float Y, float K)
{
	if (G->Survie) { ClassementIle(Y); return; } if (G->Arene()) { ScoresArene(Y, false); return; } if (G->Nuee()) { ScoresNuee(Y); return; }
	const bool bMir = MobaOpt::Oui(EOpt::ScoreMiroir), bNoms = MobaOpt::Oui(EOpt::ScoreNoms); const float W = 1180, RH = Moba::Carte().Equipe > 3 ? 62 : 68, HH = 70 + Moba::Carte().Equipe * RH + 14, X = SW / 2 - W / 2, Col = W / 2; Frame(X, Y, W, HH);
	Text(FString::FromInt(G->TeamKills[0]), SW / 2 - 44, Y + 31, 30, Hex(0x5AA9F5), 2, Bold, true); Glyph(TEXT("Swords"), SW / 2, Y + 25, 26, Gold); Text(FString::FromInt(G->TeamKills[1]), SW / 2 + 44, Y + 31, 30, Hex(0xF0584C), 0, Bold, true); Text(Clock(G->MatchTime), SW / 2, Y + 49, 14, Mist, 1, Body, true);
	Rect(X + 8, Y + 62, W - 16, 1, Hex(0x6B5630, 0.8f)); Rect(SW / 2, Y + 63, 1, HH - 71, Hex(0x6B5630, 0.8f));
	int32 TipI = -1; float TipX = 0, TipY = 0;
	for (int32 T = 0; T < 2; ++T)
	{
		const FLinearColor C = T == 0 ? BlueC : RedC; const float X0 = X + T * Col + 10; float RY = Y + 70;
		Text(T == 0 ? TEXT("Votre équipe") : TEXT("Adversaires"), T == 0 ? X + 24 : X + W - 24, Y + 31, 20, FMath::Lerp(C, Ivory, 0.45f), T == 0 ? 0 : 2, Deco, true);
		{ const float GX = T == 0 ? SW / 2 - 190 : SW / 2 + 166; Glyph(TEXT("Tower"), GX, Y + 31, 20, Mist); Text(FString::FromInt(G->TeamTowers[T]), GX + 15, Y + 31, 17, Clair, 0, Body, true); }
		for (const AMobaHero* H : G->Heroes)
		{
			if (!H || (int32)H->Team != T) { continue; }
			// M : place d'un element depuis le bord du portrait ; l'equipe rouge est retournee si le reglage le demande
			const bool bR = bMir && T == 1; const float LC = Col - 20; auto M = [&](float V, float L = 0) { return bR ? X0 + LC - V - L : X0 + V; };
			const float CY = RY + RH / 2 - 2; Rect(X0, RY, LC, RH - 5, H->bPlayer ? Hex(0x8A6A32, 0.22f) : FLinearColor(1, 1, 1, 0.016f)); Rect(M(0, 2), RY, 2, RH - 5, A(H->bPlayer ? GoldHi : C, 0.8f));
			Round(H->HeroIdx, M(36), CY, 22, FLinearColor(0, 0, 0, 0), H->bDead, H->bPlayer); if (H->bDead && G->IsPlaying()) { Text(FString::FromInt(FMath::CeilToInt(H->RespawnT)), M(36), CY, 20, Ivory, 1, Bold, true); }
			Tex(TEXT("T_UI_Niv"), M(44, 22), CY + 6, 22, 22, FLinearColor::White); Text(FString::FromInt(G->NiveauDe(H)), M(55), CY + 17, 11.5f, Ivory, 1, Bold, true);
			if (T == 0 && H->Rank[3] > 0 && !H->bDead) { Tex(TEXT("T_UI_Disc"), M(9, 9), CY - 25, 9, 9, H->Cooldown[3] <= 0 ? Hex(0x55E07A) : Hex(0x2B3A34)); }
			for (int32 i = 0; i < 2; ++i) { Tex(*FString::Printf(TEXT("T_UI_S%d"), H->Invo[i]), M(72, 21), CY - 23 + i * 24, 21, 21, FLinearColor::White); }
			RondImage(FString::Printf(TEXT("T_UI_R%d%d"), H->Page.V1, H->Page.R1[0]), M(108), CY - 12, 11, FLinearColor::White); RondImage(FString::Printf(TEXT("T_UI_RV%d"), H->Page.V2), M(108), CY + 13, 8, FLinearColor::White);
			if (bNoms) { Tient(H->DisplayName, M(126), CY - 8, 108, 18, H->bPlayer ? GoldHi : Clair, bR ? 2 : 0, Bold); Tient(H->Personne.IsEmpty() ? H->Def().Role : H->Personne, M(126), CY + 11, 108, 12.5f, H->Personne.IsEmpty() ? Mist : Hex(0x7FD8E8), bR ? 2 : 0); }
			Text(FString::Printf(TEXT("%d / %d / %d"), H->Kills, H->Deaths, H->Assists), M(284), CY, 17, Clair, 1, Bold, true); Text(FString::FromInt(H->CS), M(346), CY, 16, Bone, 1, Body, true);
			for (int32 i = 0; i < 7; ++i) { const float IX = M(362 + i * 30 + (i == 6 ? 4 : 0), 27); const int32 It = H->ObjetEn(i); const bool bHas = It >= 0; Case(bHas ? FString::Printf(TEXT("T_UI_I%d"), It) : FString(), IX, CY - 13, 27, FLinearColor::White, false); if (bHas && Over(IX, CY - 13, 27, 27)) { TipI = It; TipX = IX + 13; TipY = CY - 20; } }
			RY += RH;
		}
	}
	if (TipI >= 0) { BulleObjet(TipI, TipX, TipY, FString()); }
}

// ================================================================= Messages
void AMobaHUD::DrawMessages()
{
	const AMobaHero* H = G->PlayerHero;
	if (H->bDead) { Rect(0, 0, SW, SH, FLinearColor(0.006f, 0.008f, 0.012f, 0.42f)); }
	else if (H->HP < H->Stats.HP * 0.25f && MobaOpt::Oui(EOpt::FlashDegats)) { Tex(TEXT("T_UI_Vignette"), 0, 0, SW, SH, Hex(0xC01810, 0.16f + 0.05f * FMath::Sin(GetWorld()->GetTimeSeconds() * 5))); }

	if ((H->Fige() || H->Force()) && H->StaseT <= 0 && !H->bDead && MobaOpt::Oui(EOpt::FlashControle)) { Tex(TEXT("T_UI_Vignette"), 0, 0, SW, SH, Hex(0xE8C24A, 0.20f)); }
	// Une seule annonce a la fois : la derniere
	if (G->Announcements.Num())
	{
		const FMobaFeed& F = G->Announcements.Last(); const float Y = 150; Al = FMath::Clamp(FMath::Min(F.Age * 6, 3.4f - F.Age), 0.f, 1.f);
		const float W = FMath::Max(560.f, Measure(F.Text, 25, Deco).X * 1.75f); Tex(TEXT("T_UI_Annonce"), SW / 2 - W / 2, Y - 32, W, 64, FLinearColor::White); Text(F.Text, SW / 2, Y, 25, FMath::Lerp(F.Color, FLinearColor(1, 0.97f, 0.9f), 0.62f), 1, Deco, true);
	}
	Al = 1;
	const float By = SH - 150;
	if (H->bDead && !G->Survie && !G->Epreuve) { Text(FString::Printf(TEXT("Retour dans %d"), FMath::CeilToInt(H->RespawnT)), SW / 2, SH * 0.42f, 34, Ivory, 1, Deco, true); }
	if (H->RecallT > 0) { const float W = 300, RY = By - 66; Rect(SW / 2 - W / 2 - 2, RY - 2, W + 4, 11, Hex(0x5B4828)); Bar(SW / 2 - W / 2, RY, W, 7, 1 - H->RecallT / (G->Survie ? 1.5f : H->DureeRappel()), Hex(0x3C95DA)); Text(G->Survie ? TEXT("Monture") : TEXT("Rappel"), SW / 2 - W / 2, RY - 15, 15, Ivory, 0, Body, true); Text(FString::Printf(TEXT("%.1f"), H->RecallT), SW / 2 + W / 2, RY - 15, 15, Ivory, 2, Body, true); }
	if (PC->MessageT > 0) { Al = FMath::Clamp(PC->MessageT * 3, 0.f, 1.f); Text(PC->Message, SW / 2, By - (H->RecallT > 0 ? 118 : 74), 18, Hex(0xF2C465), 1, Bold, true); Al = 1; }
}
