// Interface du mode survie : barre, sac, fabrication, coffres, marchand, balises, autel, heure du jour, faim, et la carte que l'on decouvre en marchant.
#include "MobaHUD.h"
#include "MobaCartes.h"
#include "MobaGameMode.h"
#include "MobaHero.h"
#include "MobaPlayerController.h"
#include "MobaPaysage.h"
#include "MobaReglages.h"
#include "MobaTerres.h"
#include "MobaTerresBetes.h"
#include "MobaUI.h"
#include "MobaVision.h"
#include "Async/Async.h"
#include "Async/ParallelFor.h"
#include "CanvasItem.h"
#include "Engine/Canvas.h"
#include "Engine/Texture2D.h"
#include "GameFramework/Pawn.h"
#include "Misc/App.h"
#include "TextureResource.h"

using namespace MobaUI;
using namespace ETerre;

namespace
{
	const FLinearColor Creux(0.0028f, 0.0042f, 0.0055f, 0.97f);
	const TCHAR* const NPoste[8] = { TEXT("À la main"), TEXT("Feu de camp"), TEXT("Établi"), TEXT("Four"), TEXT("Enclume"), TEXT("Marmite"), TEXT("Alambic"), TEXT("Métier à tisser") };
	const TCHAR* const NPalier[6] = { TEXT(""), TEXT("pierre"), TEXT("cuivre"), TEXT("fer"), TEXT("lunargent"), TEXT("étoilite") };
	const TCHAR* const NOutil[7] = { TEXT(""), TEXT("Hache"), TEXT("Pioche"), TEXT("Houe"), TEXT("Ciseaux"), TEXT("Seau"), TEXT("Canne à pêche") };
	const TCHAR* const NFam[12] = { TEXT("Matière"), TEXT("Outil"), TEXT("Arme"), TEXT("Tête"), TEXT("Corps"), TEXT("Bottes"), TEXT("Talisman"), TEXT("Nourriture"), TEXT("Potion"), TEXT("Graine"), TEXT("À poser"), TEXT("Objet rare") };
	const TCHAR* const NBio[EBio::Nb] = { TEXT("Prairie"), TEXT("Forêt"), TEXT("Marais"), TEXT("Lande"), TEXT("Pays de givre"), TEXT("Sables"), TEXT("Cendres"), TEXT("Terres effilochées"), TEXT("Sous la terre") };
	const TCHAR* const NBoss[5] = { TEXT("Le Colosse des meules"), TEXT("La Filandière"), TEXT("Le Silure des eaux mortes"), TEXT("La Vouivre"), TEXT("Le Ravaudeur") };
	/** Rayon des onglets : construire, outils, tenue, vivres, matieres. */
	int32 OngletDe(int32 Fam) { switch (Fam) { case 10: return 0; case 1: case 2: return 1; case 3: case 4: case 5: case 6: return 2; case 7: case 8: case 9: return 3; default: return 4; } }
	FString Icone(int32 O) { return FString::Printf(TEXT("T_UI_TR_%s"), GTerreObjets[O].Cle); }
	/** Ce qu'un objet change, en une ligne. */
	FString Effet(int32 I)
	{
		const FMobaTerreObjet& O = GTerreObjets[I]; TArray<FString> L; auto Plus = [&L](float V, const TCHAR* N) { if (V != 0) { L.Add(FString::Printf(TEXT("+%d %s"), FMath::RoundToInt(V), N)); } };
		Plus(O.Force, TEXT("force")); if (O.VA > 0) { L.Add(FString::Printf(TEXT("+%d %% de vitesse d’attaque"), FMath::RoundToInt(O.VA * 100))); } Plus(O.PV, TEXT("vie")); Plus(O.Armure, TEXT("armure")); Plus(O.RM, TEXT("résistance magique")); Plus(O.MS, TEXT("vitesse"));
		if (O.Faim > 0) { L.Add(FString::Printf(TEXT("+%d faim"), FMath::RoundToInt(O.Faim))); } if (O.Soin > 0) { L.Add(FString::Printf(TEXT("rend %d vie"), FMath::RoundToInt(O.Soin))); } return FString::Join(L, TEXT("  ·  "));
	}
	FString Heure(float J) { const int32 M = FMath::FloorToInt(J * 1440) / 10 * 10; return FString::Printf(TEXT("%02d:%02d"), M / 60, M % 60); }
	/** Envoie un rectangle de pixels a une image. */
	void Televerse(UTexture2D* T, int32 X, int32 Y, int32 W, int32 H, TArray<FColor>&& P)
	{
		if (!T || !T->GetResource()) { return; } FUpdateTextureRegion2D* R = new FUpdateTextureRegion2D(X, Y, 0, 0, W, H); TArray<FColor>* D = new TArray<FColor>(MoveTemp(P)); T->UpdateTextureRegions(0, 1, R, W * 4, 4, reinterpret_cast<uint8*>(D->GetData()), [D](uint8*, const FUpdateTextureRegion2D* Q) { delete D; delete Q; });
	}
	UTexture2D* Neuve(int32 N, bool bTourne)
	{
		UTexture2D* T = UTexture2D::CreateTransient(N, N, PF_B8G8R8A8); if (!T) { return nullptr; } T->SRGB = true; T->Filter = TF_Bilinear; T->AddressX = T->AddressY = bTourne ? TA_Wrap : TA_Clamp; T->NeverStream = true;
		FTexture2DMipMap& M = T->GetPlatformData()->Mips[0]; void* D = M.BulkData.Lock(LOCK_READ_WRITE); FMemory::Memzero(D, (SIZE_T)N * N * 4); M.BulkData.Unlock(); T->UpdateResource(); return T;
	}
	constexpr int32 NMonde = 2048; constexpr double PasMonde = 400000.0 / NMonde;
}

/** Vue entiere du monde, peinte hors du fil du jeu. */
struct FMobaCarteMonde { TArray<FColor> P; std::atomic<bool> bFini{ false }; };

// =====================================================================================
//  Cases et objets
// =====================================================================================
void AMobaHUD::ObjetT(int32 O, int32 N, float X, float Y, float Z, float Lum)
{
	if (O < 0 || O >= NbObjets) { return; } const FString I = Icone(O); const UTexture2D* T = Image(I);
	if (T) { Tex(*I, X, Y, Z, Z, FLinearColor(Lum, Lum, Lum, 1)); } else { Rect(X + 2, Y + 2, Z - 4, Z - 4, FLinearColor(0.05f * Lum, 0.045f * Lum, 0.035f * Lum, 1)); Tient(FString(GTerreObjets[O].Nom).Left(7), X + Z / 2, Y + Z / 2, Z - 6, Z * 0.26f, FLinearColor(Lum, Lum, Lum * 0.9f, 1), 1, Bold); }
	if (N > 1) { Text(FString::FromInt(N), X + Z - 3, Y + Z - 9, FMath::Clamp(Z * 0.30f, 11.f, 17.f), Ivory, 2, Bold, true); }
}
/** Une place du sac, d'un coffre ou de l'equipement. */
void AMobaHUD::CaseT(int32 I, const FMobaPile& P, float X, float Y, float Z, int32 Fond)
{
	const bool bO = Over(X, Y, Z, Z); Rect(X, Y, Z, Z, Creux); if (bO) { Rect(X, Y, Z, Z, FLinearColor(1, 1, 1, 0.035f)); }
	if (P.Vide() && Fond >= 0) { Tex(*Icone(Fond), X + 5, Y + 5, Z - 10, Z - 10, FLinearColor(0.035f, 0.04f, 0.045f, 0.9f)); } if (!P.Vide()) { ObjetT(P.O, P.N, X, Y, Z, I == MainT ? 0.25f : 1.f); }
	Cadre(X, Y, Z, Z, bO ? GoldHi : Hex(0x5B4828, 0.85f), bO ? 1.6f : 1.f); Click(X, Y, Z, Z, EAct::TerCase, I); if (bO) { SurvolT = I; if (!P.Vide()) { BulleO = P.O; BulleP = FVector2D(X + Z / 2, Y - 8); BulleI = I; } }
}
void AMobaHUD::BulleTerre(int32 O, float CX, float Bas, const FString& Pied)
{
	const FMobaTerreObjet& Q = GTerreObjets[O]; FString B = Q.Texte; if (!Pied.IsEmpty()) { B += TEXT(" ") + Pied; } const FString E = Effet(O); FString Sub = NFam[Q.Fam]; if (Q.Fam == 1 && Q.Palier > 0) { Sub = FString::Printf(TEXT("Outil de %s"), NPalier[Q.Palier]); } if (!E.IsEmpty()) { Sub += TEXT("  ·  ") + E; }
	Tooltip(Q.Nom, Sub, B, CX, Bas);
}

// =====================================================================================
//  Toujours a l'ecran : barre, faim, heure, trouvailles
// =====================================================================================
/** Les six places de la barre, a la place des objets, et la faim a la place de la balise. */
void AMobaHUD::BarreTerres(float IX, float IY, float TX)
{
	const FMobaHabitant* B = G->Terres->Moi(); if (!B) { return; } static const ETouche To[6] = { ETouche::Objet, ETouche::Objet2, ETouche::Objet3, ETouche::Objet4, ETouche::Objet5, ETouche::Objet6 };
	for (int32 i = 0; i < 6; ++i)
	{
		const float X = IX + (i % 3) * 42, Y = IY + (i / 3) * 42, Z = 38; const FMobaPile& P = B->Sac[i]; Rect(X, Y, Z, Z, Creux); if (!P.Vide()) { ObjetT(P.O, P.N, X, Y, Z, i == MainT ? 0.25f : 1.f); } if (G->Terres->PoseSlot == i) { Cadre(X, Y, Z, Z, GoldHi, 2.5f); }
		Click(X, Y, Z, Z, PC->bShopOpen ? EAct::TerCase : EAct::TerBarre, i); if (Over(X, Y, Z, Z)) { SurvolT = i; if (!P.Vide()) { BulleO = P.O; BulleP = FVector2D(IX + 61, IY - 19); BulleI = 1000 + i; } }
	}
	const float F = FMath::Clamp(B->Faim / 100, 0.f, 1.f), H = 38; Rect(TX, IY, 32, H, Creux); const FLinearColor C = F < 0.25f ? Hex(0xD0402C) : Hex(0xC98A34); Rect(TX + 1, IY + 1 + (H - 2) * (1 - F), 30, (H - 2) * F, A(C, F < 0.25f ? 0.55f + 0.30f * FMath::Sin(GetWorld()->GetRealTimeSeconds() * 5) : 0.62f)); Glyph(TEXT("TFaim"), TX + 16, IY + H / 2, 25, F < 0.25f ? Ivory : Hex(0xF3E2BE)); if (!Image(TEXT("T_UI_GTFaim"))) { Text(FString::FromInt(FMath::RoundToInt(B->Faim)), TX + 16, IY + H / 2, 15, Ivory, 1, Bold, true); }
	Click(TX, IY, 32, H, EAct::Block); if (Over(TX, IY, 32, H)) { BulleFaim = true; }
	for (int32 i = 0; i < 6; ++i) { const float X = IX + (i % 3) * 42, Y = IY + (i / 3) * 42; if (!B->Sac[i].Vide() || PC->bShopOpen) { Tient(MobaOpt::Nom(To[i]), X + 3, Y + 7, 26, 11.f, A(Ivory, 0.85f), 0, Bold, true); } }
}
/** Repas et potions en cours, a la suite des bonus. */
void AMobaHUD::BonusTerres(float& FX, float FY)
{
	const FMobaHabitant* B = G->Terres->Moi(); if (!B) { return; } auto Un = [&](int32 O, float T) { if (T <= 0 || O < 0) { return; } Rect(FX, FY, 28, 28, Creux); ObjetT(O, 1, FX, FY, 28); Cadre(FX, FY, 28, 28, Hex(0x6B5630)); Text(T >= 60 ? FString::Printf(TEXT("%dm"), FMath::CeilToInt(T / 60)) : FString::FromInt(FMath::CeilToInt(T)), FX + 27, FY + 22, 12.f, Ivory, 2, Bold, true); if (Over(FX, FY, 28, 28)) { BulleO = O; BulleP = FVector2D(FX + 14, FY - 8); BulleI = 2000; } FX += 34; };
	Un(B->Repas, B->RepasT); Un(p_force_, B->ForceT); Un(p_garde_, B->GardeT); Un(p_vitesse_, B->VentT); Un(p_nuit_, B->NuitT);
}
void AMobaHUD::HautTerres()
{
	const AMobaTerres* T = G->Terres; const float X = SW - 400, CY = 15.5f, J = T->Jour(); const FLinearColor Sep = Hex(0x6B5630, 0.8f); const bool bN = T->FaitNuit(), bDec = T->NuitDecousue() && (bN || J > 0.7f); Tex(TEXT("T_UI_Bandeau"), X, 0, 400, 36, FLinearColor::White);
	const FLinearColor Ac = bDec ? Hex(0xC98CFF) : (bN ? Hex(0x9DB6F2) : Hex(0xFFCF6E)); if (Image(bN ? TEXT("T_UI_GTLune") : TEXT("T_UI_GTSoleil"))) { Glyph(bN ? TEXT("TLune") : TEXT("TSoleil"), X + 52, CY, 21, Ac); } else { Tex(TEXT("T_UI_Disc"), X + 45, CY - 7, 14, 14, Ac); } Text(Heure(J), X + 68, CY, 17, Ivory, 0, Bold, true);
	// Le jour avance le long d'un filet : la part sombre est la nuit
	const float LX = X + 128, LW = 104; Rect(LX, CY - 2, LW, 4, Hex(0x5E6E9C, 0.8f)); Rect(LX + LW * 0.215f, CY - 2, LW * 0.57f, 4, Hex(0xD9A94E, 0.85f)); Rect(LX + LW * J - 1.5f, CY - 6, 3, 12, Ivory);
	Rect(X + 250, 6, 1, 19, Sep); Text(FString::Printf(TEXT("Jour %d"), T->NumJour()), X + 262, CY, 16, Clair, 0, Body, true); const FMobaHabitant* B = T->Moi(); Rect(X + 330, 6, 1, 19, Sep); Glyph(TEXT("Skull"), X + 346, CY, 17, Gold); Text(FString::FromInt(B ? B->Tues : 0), X + 359, CY, 16, Clair, 0, Body, true);
	// Le boss que l'on affronte : son nom et sa vie, en haut au milieu
	const AMobaHero* H = G->PlayerHero; const AMobaSauvage* Bo = nullptr; double Bd = 2400; if (H) { for (const AMobaSauvage* U : T->Sauvages) { if (!IsValid(U) || U->bDead || U->Genre < ESauv::Colosse || U->IsHidden()) { continue; } const double D = FVector::Dist2D(U->GetActorLocation(), H->GetActorLocation()); if (D < Bd && (U->HP < U->Stats.HP - 1 || D < 1500)) { Bd = D; Bo = U; } } }
	if (Bo) { const float BW = 480, BX = SW / 2 - BW / 2, BY = 40, K = FMath::Clamp(Bo->HP / FMath::Max(1.f, Bo->Stats.HP), 0.f, 1.f); Text(Bo->DisplayName, SW / 2, BY - 14, 22, GoldHi, 1, Deco, true); Rect(BX, BY, BW, 13, FLinearColor(0.004f, 0.004f, 0.006f, 0.88f)); Rect(BX + 2, BY + 2, (BW - 4) * K, 9, Hex(0xB3261C)); Rect(BX + 2, BY + 2, (BW - 4) * K, 3, Hex(0xE0604A, 0.55f)); Cadre(BX, BY, BW, 13, Hex(0x8A7340), 1.2f); }
}
/** Dernieres trouvailles, nom de ce que la souris designe, travail en cours, pieces abimees. */
void AMobaHUD::TrouvaillesTerres()
{
	AMobaTerres* T = G->Terres; const AMobaHero* H = G->PlayerHero; const FMobaHabitant* B = T->Moi(); if (!B || !H) { return; }
	auto Ecran = [&](const FVector& L, float& X, float& Y) { const FVector P = Project(L); X = P.X / S; Y = P.Y / S; return P.Z > 0; }; float X = 0, Y = 0;
	if (B->bDort) { Rect(0, 0, SW, SH, FLinearColor(0.001f, 0.0015f, 0.004f, 0.72f)); Text(TEXT("Vous dormez"), SW / 2, SH * 0.42f, 34, Hex(0xC9D6FF), 1, Deco, true); }
	else if (B->Faim <= 0 && !H->bDead) { Tex(TEXT("T_UI_Vignette"), 0, 0, SW, SH, Hex(0x7A4A18, 0.30f)); }
	if (const FMobaVisee& V = T->Survolee; V.Sorte && !PC->bShopOpen && T->PoseSlot < 0)
	{
		float Ha = 110; FString Manque; if (V.Sorte == EVise::Noeud && V.Id >= 0 && V.Id < EGise::Nb) { const FMobaTerreGisement& Q = GTerreGisements[V.Id]; Ha = V.Id == EGise::arbre_ ? 250 : (V.Id == EGise::arbre_vieux_ ? 380 : 120); int32 Pal = 0; if (Q.Outil && Q.Palier) { AMobaTerres::Outil(*B, Q.Outil, Pal); if (Pal < Q.Palier) { Manque = FString::Printf(TEXT("%s de %s"), NOutil[Q.Outil], NPalier[Q.Palier]); } } }
		else if (V.Sorte == EVise::Roche) { int32 Pal = 0; AMobaTerres::Outil(*B, 2, Pal); if (Pal < 1) { Manque = TEXT("Pioche de pierre"); } } else if (V.Sorte == EVise::Lieu) { Ha = 330; }
		if ((V.Sorte != EVise::Roche || !Manque.IsEmpty()) && Ecran(V.P + FVector(0, 0, Ha), X, Y)) { Text(V.Nom, X, Y, 16, T->bDemonte ? Hex(0xFF8A6A) : Ivory, 1, Bold, true); if (!Manque.IsEmpty()) { Text(Manque, X, Y + 18, 14, Hex(0xF08A6C), 1, Body, true); } }
	}
	if (const float F = T->Avancement(*B); F > 0.01f) { const FVector C = FMobaMonde::Milieu(B->Tache.T); if (Ecran(FVector(C.X, C.Y, T->M->Sol(C) + 130), X, Y)) { Rect(X - 31, Y - 1, 62, 7, FLinearColor(0, 0, 0, 0.88f)); Rect(X - 30, Y, 60 * F, 5, Hex(0xE8C070)); } }
	for (const auto& Q : T->M->Pieces) { const FMobaPiece& P = Q.Value; if (T->M->Heure - P.Frappe > 6 || P.PV >= P.Def().PV) { continue; } const FVector2D C = P.Centre(); if (FVector2D::DistSquared(C, FVector2D(H->GetActorLocation())) > 4000000 || !Ecran(FVector(C, T->M->Sol(C.X, C.Y) + 170), X, Y)) { continue; } Rect(X - 26, Y - 1, 52, 6, FLinearColor(0, 0, 0, 0.88f)); Rect(X - 25, Y, 50 * FMath::Clamp(P.PV / P.Def().PV, 0.f, 1.f), 4, Hex(0xC9A25E)); }
	if (B->Canal) { const float W = 300, RY = SH - 216, D = B->Canal == 1 ? 2.2f : 5.f; Rect(SW / 2 - W / 2 - 2, RY - 2, W + 4, 11, Hex(0x5B4828)); Bar(SW / 2 - W / 2, RY, W, 7, 1 - B->CanalT / D, Hex(0x7A8CF0)); Text(TEXT("Voyage"), SW / 2 - W / 2, RY - 15, 15, Ivory, 0, Body, true); }
	float Ay = SH - 214; for (int32 i = T->Avis.Num() - 1; i >= 0; --i)
	{
		const AMobaTerres::FAvis& Q = T->Avis[i]; Al = FMath::Clamp(FMath::Min(Q.Age * 8 + 0.15f, (4.5f - Q.Age) * 1.8f), 0.f, 1.f); const FString N = FString::Printf(TEXT("+%d  %s"), Q.N, GTerreObjets[Q.O].Nom); const float W = Measure(N, 16, Bold).X + 62;
		Tex(TEXT("T_UI_FadeS"), 22, Ay - 16, W + 40, 32, FLinearColor(0.002f, 0.003f, 0.006f, 0.82f)); ObjetT(Q.O, 1, 28, Ay - 14, 28); Text(N, 64, Ay, 16, Bone, 0, Bold, true); Ay -= 35;
	}
	Al = 1;
}

// =====================================================================================
//  Sac, fabrication, coffres
// =====================================================================================
void AMobaHUD::DrawSac()
{
	AMobaTerres* T = G->Terres; const FMobaHabitant* B = T->Moi(); const AMobaHero* H = G->PlayerHero; if (!B) { return; } const float W = 1130, HH = 700, X = FMath::RoundToFloat(SW / 2 - W / 2), Y = FMath::RoundToFloat(FMath::Max(12.f, SH * 0.43f - HH / 2)); const FMobaPiece* Pi = B->Ouvert > 0 ? T->M->Pieces.Find(B->Ouvert) : nullptr; const int32 Ge = Pi ? Pi->Def().Genre : 0;
	if (MainT >= 0) { Click(0, 0, SW, SH, EAct::TerJette, 0); } Frame(X, Y, W, HH); Click(X - 4, Y - 4, W + 8, HH + 8, EAct::Block); Signe(TEXT("Close"), X + W - 28, Y + 30, 18, EAct::CloseShop, 0);
	const float Z = 52, Pas = 57, Sx = X + W - 30 - 6 * Pas + 5, Gx = X + 30, Gw = Sx - Gx - 34;

	// --- A droite : ce que l'on porte ---
	Text(TEXT("Sac"), Sx, Y + 32, 24, GoldHi, 0, Deco, true); { const FString Or = Num(H->Gold); const float L = Measure(Or, 18, Bold).X; Tex(TEXT("T_UI_Coin"), X + W - 86 - L, Y + 21, 21, 21, FLinearColor::White); Text(Or, X + W - 60, Y + 32, 18, Hex(0xE9C878), 2, Bold, true); }
	static const int32 Fonds[5] = { arme_pierre_, tete_cuir_, corps_cuir_, bottes_cuir_, tal_racine_ }; float Ly = Y + 58; for (int32 i = 0; i < 5; ++i) { CaseT(FMobaHabitant::Eq0 + i, B->Port[i], Sx + i * Pas, Ly, Z, Fonds[i]); } Signe(TEXT("Toutes"), Sx + 5 * Pas + Z / 2, Ly + Z / 2, 24, EAct::TerRange, 0);
	Ly += Z + 14; Rect(Sx, Ly - 7, 6 * Pas - 5, 1, Hex(0x6B5630, 0.6f)); for (int32 i = 0; i < 36; ++i) { CaseT(FMobaHabitant::NbBarre + i, B->Sac[FMobaHabitant::NbBarre + i], Sx + (i % 6) * Pas, Ly + (i / 6) * Pas, Z); }
	Ly += 6 * Pas + 8; Rect(Sx - 6, Ly - 6, 6 * Pas + 7, Z + 12, Hex(0x8A6A32, 0.20f)); for (int32 i = 0; i < 6; ++i) { CaseT(i, B->Sac[i], Sx + i * Pas, Ly, Z); }
	Ly += Z + 20; const bool bBou = T->PresFoyer(H); for (int32 i = 0; i < 6; ++i) { const float Q = 40, Cx = Sx + i * 45; const int32 It = H->Items.IsValidIndex(i) ? H->Items[i] : -1; Rect(Cx, Ly, Q, Q, Creux); if (It >= 0) { Tex(*FString::Printf(TEXT("T_UI_I%d"), It), Cx, Ly, Q, Q, FLinearColor::White); } const bool bO = Over(Cx, Ly, Q, Q); Cadre(Cx, Ly, Q, Q, bO ? GoldHi : Hex(0x5B4828, 0.85f)); Click(Cx, Ly, Q, Q, EAct::Objet, i); if (bO && It >= 0) { BulleBout = It; BulleP = FVector2D(Cx + Q / 2, Ly - 8); } }
	{ const float Cx = Sx + 6 * 45 + 2, Q = 6 * Pas - 5 - 6 * 45 - 2; const bool bO = Over(Cx, Ly, Q, 40); Rect(Cx, Ly, Q, 40, bBou ? Hex(0x8A6A32, bO ? 0.7f : 0.4f) : Creux); Glyph(TEXT("Shop"), Cx + Q / 2, Ly + 20, 26, bBou ? GoldHi : Hex(0x4A4436)); Cadre(Cx, Ly, Q, 40, bBou ? (bO ? GoldHi : Gold) : Hex(0x5B4828, 0.85f)); Click(Cx, Ly, Q, 40, EAct::TerBoutique, 0); if (bO) { TitreB = TEXT("Boutique"); TexteB = bBou ? TEXT("Les objets de l’arène contre l’or des monstres.") : TEXT("S’ouvre près de votre Cœur du foyer."); BulleP = FVector2D(Cx + Q / 2, Ly - 8); } }
	Rect(Sx - 20, Y + 18, 1, HH - 36, Hex(0x6B5630, 0.6f));

	// --- A gauche : ce qui est ouvert, ou ce que l'on peut faire de ses mains ---
	if (B->Ouvert < 0) { PageMarchand(Gx, Y, Gw, HH); }
	else if (Pi && (Ge == EPose::Coffre || Ge == EPose::Mangeoire))
	{
		Text(GTerreObjets[Pi->Def().Objet].Nom, Gx, Y + 32, 24, GoldHi, 0, Deco, true); const int32 Nc = Pi->Cases.Num(), Co = Nc > 24 ? 9 : (Nc > 6 ? 8 : 6); const float Zc = 58, Pc = 64; for (int32 i = 0; i < Nc; ++i) { CaseT(FMobaHabitant::Coffre0 + i, Pi->Cases[i], Gx + (i % Co) * Pc, Y + 66 + (i / Co) * Pc, Zc); }
	}
	else if (Pi && Ge == EPose::Balise) { PageBalise(Gx, Y, Gw, HH, *Pi); } else if (Pi && Ge == EPose::Autel) { PageAutel(Gx, Y, Gw, HH); } else if (Pi && Ge == EPose::Foyer) { PageFoyer(Gx, Y, Gw, HH, *Pi); }
	else { PageRecettes(Gx, Y, Gw, HH, Pi && Ge == EPose::Poste ? Pi : nullptr); }

	// Ce que l'on tient au bout de la souris
	if (MainT >= 0) { FMobaPiece* Pc = const_cast<FMobaPiece*>(Pi); const FMobaPile* Q = AMobaTerres::Case(*const_cast<FMobaHabitant*>(B), MainT, Pc); if (!Q || Q->Vide()) { MainT = -1; } else { ObjetT(Q->O, Q->N, Mouse.X - 24, Mouse.Y - 24, 48); if (PC->WasInputKeyJustReleased(EKeys::LeftMouseButton) && SurvolT >= 0 && SurvolT != MainT) { DeposeT(SurvolT, 0); } } }
}
void AMobaHUD::PageRecettes(float X, float Y, float W, float HH, const FMobaPiece* Poste)
{
	AMobaTerres* T = G->Terres; const FMobaHabitant* B = T->Moi(); const int32 Np = Poste ? Poste->Def().Poste : 0; Text(Poste ? NPoste[Np] : TEXT("Fabriquer"), X, Y + 32, 24, GoldHi, 0, Deco, true); float Top = Y + 62;
	if (Poste)
	{
		// Ce qui se fait ici, et ce qui attend d'etre pris
		float Px = X; Rect(X, Top, W, 58, FLinearColor(1, 1, 1, 0.022f)); for (int32 i = 0; i < Poste->File.Num(); ++i) { const FMobaPiece::FOuvrage& O = Poste->File[i]; const FMobaTerreRecette& R = GTerreRecettes[O.Recette]; Rect(Px + 5, Top + 5, 48, 48, Creux); ObjetT(R.Objet, O.N * R.N, Px + 5, Top + 5, 48, i ? 0.5f : 0.85f); if (!i && R.T > 0) { Rect(Px + 5, Top + 50, 48 * FMath::Clamp(1 - O.Reste / R.T, 0.f, 1.f), 3, Hex(0xE8A24A)); } Px += 53; }
		Px = X + W - 5; for (int32 i = Poste->Cases.Num() - 1; i >= 0; --i) { if (!Poste->Cases[i].Vide()) { Px -= 52; CaseT(FMobaHabitant::Coffre0 + i, Poste->Cases[i], Px, Top + 4, 50); } } Top += 70;
	}
	else
	{
		static const TCHAR* const Gl[5] = { TEXT("TMarteau"), TEXT("Swords"), TEXT("Tank"), TEXT("TFaim"), TEXT("TSac") }; static const TCHAR* const Se[5] = { TEXT("Home"), TEXT("Swords"), TEXT("Tank"), TEXT("Goutte"), TEXT("Sac") }; static const TCHAR* const Nm[5] = { TEXT("Construire"), TEXT("Outils et armes"), TEXT("Tenue"), TEXT("Vivres et potions"), TEXT("Matières") };
		for (int32 i = 0; i < 5; ++i) { const float Bx = X + i * 74; const bool bS = OngFab == i, bO = Over(Bx, Top, 68, 40); Rect(Bx, Top, 68, 40, bS ? Hex(0x8A6A32, 0.38f) : FLinearColor(1, 1, 1, bO ? 0.05f : 0.018f)); Glyph(Image(FString(TEXT("T_UI_G")) + Gl[i]) ? Gl[i] : Se[i], Bx + 34, Top + 20, 25, bS || bO ? GoldHi : Hex(0x9C8F6E)); if (bS) { Rect(Bx, Top + 38, 68, 2, GoldHi); } Click(Bx, Top, 68, 40, EAct::TerOnglet, i); if (bO) { TitreB = Nm[i]; TexteB.Empty(); BulleP = FVector2D(Bx + 34, Top - 6); } }
		const float Cx = X + W - 150; const bool bO = Over(Cx, Top + 4, 150, 32); Coche(bFabSi, Cx, Top + 20, 17, bO); Text(TEXT("Possibles"), Cx + 27, Top + 20, 16, bO ? GoldHi : Clair, 0, Body, true); Click(Cx, Top + 4, 150, 32, EAct::TerOnglet, 10); Top += 52;
	}
	TArray<TPair<int32, int32>> L; const int32 Nr = (int32)UE_ARRAY_COUNT(GTerreRecettes); for (int32 r = 0; r < Nr; ++r) { const FMobaTerreRecette& R = GTerreRecettes[r]; if (Poste ? R.Poste != Np : OngletDe(GTerreObjets[R.Objet].Fam) != OngFab) { continue; } const int32 N = T->Possible(*B, r); if (bFabSi && !Poste && N <= 0) { continue; } L.Add({ r, N }); }
	const float Bas = Y + HH - 236, Zc = 54, Pc = 60; const int32 Co = FMath::FloorToInt((W - 14) / Pc); const float Hz = Bas - Top - 12, De = Defile(2101, X, Top, W - 18, Hz, FMath::DivideAndRoundUp(L.Num(), Co) * Pc, Pc);
	if (!L.ContainsByPredicate([this](const TPair<int32, int32>& P) { return P.Key == RecSel; })) { RecSel = L.Num() ? L[0].Key : -1; }
	const float OA = Al; for (int32 k = 0; k < L.Num(); ++k)
	{
		const float Cx = X + (k % Co) * Pc, Cy = Top + (k / Co) * Pc - De; const float E = Estompe(Cy, Zc, Top - 6, Top + Hz + 4); if (E <= 0.02f) { continue; } Al = OA * E; const int32 O = GTerreRecettes[L[k].Key].Objet; const bool bO = E > 0.6f && Over(Cx, Cy, Zc, Zc), bS = RecSel == L[k].Key, bOk = L[k].Value > 0;
		Rect(Cx, Cy, Zc, Zc, Creux); ObjetT(O, GTerreRecettes[L[k].Key].N, Cx, Cy, Zc, bOk ? 1.f : 0.26f); Cadre(Cx, Cy, Zc, Zc, bS ? GoldHi : (bO ? Gold : (bOk ? Hex(0x8A7340) : Hex(0x3A3224))), bS ? 2.2f : 1); if (E > 0.6f) { Click(Cx, Cy, Zc, Zc, EAct::TerRecette, L[k].Key); if (bO) { BulleO = O; BulleP = FVector2D(Cx + Zc / 2, Cy - 8); BulleI = 3000; } }
	}
	Al = OA; if (!L.Num()) { Text(bFabSi ? TEXT("Rien à faire avec ce que vous portez") : TEXT("Rien ici"), X + W / 2, Top + Hz / 2, 17, Mist, 1, Body, true); }
	// La recette choisie
	Rect(X, Bas, W, 1, Hex(0x6B5630, 0.7f)); if (RecSel < 0) { return; } const FMobaTerreRecette& R = GTerreRecettes[RecSel]; const FMobaTerreObjet& O = GTerreObjets[R.Objet]; FString Why; const int32 Max = T->Possible(*B, RecSel, &Why); Rect(X, Bas + 16, 72, 72, Creux); ObjetT(R.Objet, R.N, X, Bas + 16, 72); Cadre(X, Bas + 16, 72, 72, Gold);
	Text(O.Nom, X + 90, Bas + 28, 21, GoldHi, 0, Bold, true); const FString Ef = Effet(R.Objet); if (!Ef.IsEmpty()) { Tient(Ef, X + 90, Bas + 52, W - 100, 14.5f, Hex(0x7FB9DA), 0, Body); } Wrap(O.Texte, X + 90, Bas + (Ef.IsEmpty() ? 44 : 64), W - 100, 15, Bone);
	float Ix = X; const float Iy = Bas + 104; for (const FMobaTerreLot& Q : R.De)
	{
		const int32 A0 = AMobaTerres::Compte(*B, Q.O); const bool bA = A0 >= Q.N, bO = Over(Ix, Iy, 44, 44); Rect(Ix, Iy, 44, 44, Creux); ObjetT(Q.O, 1, Ix, Iy, 44, bA ? 1.f : 0.45f); Cadre(Ix, Iy, 44, 44, bO ? GoldHi : (bA ? Hex(0x6B5630) : Hex(0x7A3226))); Text(FString::Printf(TEXT("%d/%d"), A0, Q.N), Ix + 22, Iy + 55, 13.5f, bA ? Clair : Hex(0xF08A6C), 1, Bold, true); if (bO) { BulleO = Q.O; BulleP = FVector2D(Ix + 22, Iy - 8); BulleI = 3000; } Ix += 62;
	}
	if (R.Poste > 0 && !Poste) { const bool bP = T->PostePres(G->PlayerHero, R.Poste) != 0; Text(NPoste[R.Poste], X + W, Iy + 12, 15.5f, bP ? Hex(0x9FD8A0) : Hex(0xF08A6C), 2, Bold, true); } if (R.T > 0) { Text(FString::Printf(TEXT("%d s"), FMath::RoundToInt(R.T)), X + W, Iy + 34, 15, Mist, 2, Body, true); } for (int32 F : R.Fils) { if (!(T->Fils >> (F - fil_meule_) & 1) && AMobaTerres::Compte(*B, F) <= 0) { Text(GTerreObjets[F].Nom, X + W, Iy + 55, 14, Hex(0xC98CFF), 2, Bold, true); } }
	const float By = Bas + 182, Bh = 42; Simple(TEXT("Fabriquer"), X, By, 200, Bh, EAct::TerFait, 1, true, Max > 0); if (Max > 1) { if (Max > 5) { Simple(TEXT("× 5"), X + 212, By, 84, Bh, EAct::TerFait, 5, false, true); } Simple(FString::Printf(TEXT("× %d"), Max), X + (Max > 5 ? 308 : 212), By, 96, Bh, EAct::TerFait, 99, false, true); } else if (Max <= 0 && !Why.IsEmpty()) { Tient(Why, X + 218, By + Bh / 2, W - 222, 15, Hex(0xF08A6C), 0, Body); }
}
void AMobaHUD::PageMarchand(float X, float Y, float W, float HH)
{
	AMobaTerres* T = G->Terres; const FMobaHabitant* B = T->Moi(); const float Or = G->PlayerHero->Gold; Text(TEXT("Marchand de passage"), X, Y + 32, 24, GoldHi, 0, Deco, true); const TArray<AMobaTerres::FOffre> L = T->Offres(); float Cy = Y + 66; bool bVend = true; int32 k = 0; const float Cw = (W - 12) / 2, Ch = 84;
	for (int32 i = 0; i < L.Num(); ++i)
	{
		const AMobaTerres::FOffre& Q = L[i]; if (Q.bVend != bVend) { bVend = Q.bVend; Cy += FMath::DivideAndRoundUp(k, 2) * (Ch + 10) + 14; k = 0; Text(TEXT("Il achète"), X, Cy + 10, 18, Bone, 0, Deco, true); Cy += 32; } const float Cx = X + (k % 2) * (Cw + 12), Yy = Cy + (k / 2) * (Ch + 10); ++k; const int32 A0 = AMobaTerres::Compte(*B, Q.O); const bool bOk = Q.bVend ? Or >= Q.Prix : A0 >= Q.N, bO = Over(Cx, Yy, Cw, Ch); const float E = Ease(Key(2110, i), bO && bOk ? 1 : 0);
		Rect(Cx, Yy, Cw, Ch, A(Encre, 0.95f)); Rect(Cx, Yy, Cw, Ch, Hex(0x8A6A32, 0.10f + 0.20f * E)); Cadre(Cx, Yy, Cw, Ch, bOk ? FMath::Lerp(Hex(0x8A7340), GoldHi, E) : Hex(0x3A3224)); ObjetT(Q.O, Q.N, Cx + 12, Yy + 13, 58, bOk ? 1.f : 0.4f); Tient(GTerreObjets[Q.O].Nom, Cx + 82, Yy + 27, Cw - 92, 17, bOk ? Ivory : Mist, 0, Bold); Tex(TEXT("T_UI_Coin"), Cx + 81, Yy + 45, 19, 19, FLinearColor::White); Text(FString::Printf(TEXT("%s%d"), Q.bVend ? TEXT("") : TEXT("+"), Q.Prix), Cx + 106, Yy + 55, 17, bOk ? Hex(0xE9C878) : Fog, 0, Bold, true); if (!Q.bVend) { Text(FString::Printf(TEXT("%d/%d"), A0, Q.N), Cx + Cw - 12, Yy + 55, 14, bOk ? Clair : Hex(0xF08A6C), 2, Body, true); }
		Click(Cx, Yy, Cw, Ch, EAct::TerOffre, i); if (Over(Cx + 12, Yy + 13, 58, 58)) { BulleO = Q.O; BulleP = FVector2D(Cx + 41, Yy + 4); BulleI = 3000; }
	}
}
void AMobaHUD::PageBalise(float X, float Y, float W, float HH, const FMobaPiece& P)
{
	const AMobaTerres* T = G->Terres; Text(TEXT("Balise de couture"), X, Y + 32, 24, GoldHi, 0, Deco, true); TArray<const FMobaPiece*> L; for (const auto& Q : T->M->Pieces) { if (Q.Value.Def().Genre == EPose::Balise && Q.Key != P.Id) { L.Add(&Q.Value); } } L.Sort([](const FMobaPiece& A0, const FMobaPiece& B0) { return A0.Id < B0.Id; });
	if (!L.Num()) { Text(TEXT("Aucune autre balise pour l’instant"), X + W / 2, Y + HH / 2, 18, Mist, 1, Body, true); return; } const float Hz = HH - 100, De = Defile(2102, X, Y + 66, W - 18, Hz, L.Num() * 66, 66);
	for (int32 i = 0; i < L.Num(); ++i) { const float Cy = Y + 66 + i * 66 - De, E = Estompe(Cy, 58, Y + 62, Y + 70 + Hz); if (E <= 0.02f) { continue; } const float OA = Al; Al *= E; const bool bO = E > 0.6f && Over(X, Cy, W - 18, 58); const double D = FVector2D::Distance(L[i]->Centre(), P.Centre()) / 100; Rect(X, Cy, W - 18, 58, bO ? Hex(0x3C4C8A, 0.35f) : FLinearColor(1, 1, 1, 0.022f)); Cadre(X, Cy, W - 18, 58, bO ? GoldHi : Hex(0x5B4828)); ObjetT(balise_, 1, X + 10, Cy + 8, 42); Tient(L[i]->Texte.IsEmpty() ? FString(TEXT("Balise")) : L[i]->Texte, X + 66, Cy + 29, W - 220, 18, bO ? GoldHi : Ivory, 0, Bold); Text(FString::Printf(TEXT("%d m"), FMath::RoundToInt32(D)), X + W - 34, Cy + 29, 16, Mist, 2, Body, true); if (E > 0.6f) { Click(X, Cy, W - 18, 58, EAct::TerVoyage, L[i]->Id); } Al = OA; }
}
void AMobaHUD::PageFoyer(float X, float Y, float W, float HH, const FMobaPiece& P)
{
	const AMobaTerres* T = G->Terres; const bool bChezMoi = T->Moi() && P.Qui == T->Moi()->Id; Text(P.Texte.IsEmpty() || bChezMoi ? FString(TEXT("Votre foyer")) : FString::Printf(TEXT("Foyer de %s"), *P.Texte), X, Y + 32, 24, GoldHi, 0, Deco, true); const float CX = X + W / 2, CY = Y + 250, R = 150;
	// Les cinq fils de l'atre
	Tex(TEXT("T_UI_Glow"), CX - 210, CY - 210, 420, 420, Hex(0xE07A2C, 0.16f + 0.03f * FMath::Sin(GetWorld()->GetRealTimeSeconds() * 2))); ObjetT(foyer_, 1, CX - 60, CY - 60, 120);
	for (int32 i = 0; i < 5; ++i) { const float An = -PI / 2 + i * 2 * PI / 5, Fx = CX + FMath::Cos(An) * R, Fy = CY + FMath::Sin(An) * R; const bool bA = T->Fils >> i & 1; Tex(TEXT("T_UI_Disc"), Fx - 36, Fy - 36, 72, 72, Hex(0x0A0E14)); if (bA) { Tex(TEXT("T_UI_Glow"), Fx - 60, Fy - 60, 120, 120, Hex(0xFFB45A, 0.45f)); } ObjetT(fil_meule_ + i, 1, Fx - 24, Fy - 24, 48, bA ? 1.f : 0.16f); Ring(Fx, Fy, 36, 1, bA ? GoldHi : Hex(0x5B4828), true); if (Over(Fx - 36, Fy - 36, 72, 72)) { BulleO = fil_meule_ + i; BulleP = FVector2D(Fx, Fy - 42); BulleI = 3000; } }
	if (bChezMoi) { Simple(TEXT("Boutique"), CX - 120, Y + HH - 150, 240, 46, EAct::TerBoutique, 0, true, true); } Wrap(T->bProtege ? TEXT("Autour du foyer, personne d’autre ne construit ni ne casse, et la nuit ne fait naître aucun monstre.") : TEXT("Autour du foyer, la nuit ne fait naître aucun monstre."), X + 60, Y + HH - 82, W - 120, 15.5f, Bone, true, 1);
}
void AMobaHUD::PageAutel(float X, float Y, float W, float HH)
{
	const AMobaTerres* T = G->Terres; const FMobaHabitant* B = T->Moi(); const AMobaHero* H = G->PlayerHero; Text(TEXT("Autel des fils"), X, Y + 32, 24, GoldHi, 0, Deco, true); const int32 N = Moba::Heroes().Num(); const float R = 27, Pc = 62; const int32 Co = FMath::FloorToInt((W - 18) / Pc); const float Top = Y + 62, Hz = HH - 262, De = Defile(2103, X, Top, W - 18, Hz, FMath::DivideAndRoundUp(N, Co) * Pc, Pc); int32 Sv = -1;
	for (int32 i = 0; i < N; ++i) { const float CX = X + (i % Co) * Pc + Pc / 2, CY = Top + (i / Co) * Pc + Pc / 2 - De, E = Estompe(CY - R, 2 * R, Top - 4, Top + Hz + 4); if (E <= 0.02f) { continue; } const float OA = Al; Al *= E; const bool bMoi = i == H->HeroIdx, bO = E > 0.6f && Over(CX - R, CY - R, 2 * R, 2 * R); Round(i, CX, CY, R, FLinearColor(0, 0, 0, 0), false, bMoi || bO || i == ChampT); if (E > 0.6f) { Click(CX - R, CY - R, 2 * R, 2 * R, EAct::TerChampion, i); } if (bO) { Sv = i; } Al = OA; }
	const float By = Y + HH - 180; Rect(X, By - 10, W, 1, Hex(0x6B5630, 0.7f)); const int32 Mo = ChampT >= 0 && ChampT < N ? ChampT : Sv; if (Mo >= 0) { const FMobaHeroDef& D = Moba::Heroes()[Mo]; Text(FString::Printf(TEXT("%s  ·  %s"), *D.Name, *D.Role), X, By + 18, 19, Ivory, 0, Bold, true); } if (ChampT >= 0 && ChampT != H->HeroIdx) { Simple(TEXT("Devenir"), X + W - 180, By, 180, 40, EAct::TerChampion, 1000 + ChampT, true, true); }
	// Ce qui a deja ete vaincu peut etre rappele
	const int32 Ce = AMobaTerres::Compte(*B, essence_), Cg = AMobaTerres::Compte(*B, gemme_); for (int32 i = 0; i < 5; ++i) { const bool bA = T->Vaincus >> i & 1, bOk = bA && Ce >= AMobaTerres::PrixEssence && Cg >= AMobaTerres::PrixGemme; const float Bx = X + i * (W / 5), Bw = W / 5 - 8; const bool bO = Over(Bx, By + 58, Bw, 92); Rect(Bx, By + 58, Bw, 92, bO && bOk ? Hex(0x5A2A66, 0.45f) : FLinearColor(1, 1, 1, 0.022f)); Cadre(Bx, By + 58, Bw, 92, bOk ? (bO ? GoldHi : Gold) : Hex(0x3A3224)); Glyph(TEXT("Skull"), Bx + Bw / 2, By + 90, 34, bA ? Hex(0xD9BCF0) : Hex(0x2C2A30)); Tient(bA ? NBoss[i] : TEXT("?"), Bx + Bw / 2, By + 128, Bw - 8, 13.5f, bA ? Clair : Fog, 1, Body); if (bA) { Click(Bx, By + 58, Bw, 92, EAct::TerAppelle, i); if (bO) { TitreB = NBoss[i]; TexteB = FString::Printf(TEXT("Le rappeler ici : %d essences, %d gemmes."), AMobaTerres::PrixEssence, AMobaTerres::PrixGemme); BulleP = FVector2D(Bx + Bw / 2, By + 50); } } }
}
/** Bulles d'aide, par-dessus tout le reste. */
void AMobaHUD::BullesTerres()
{
	const FMobaHabitant* B = G->Terres->Moi(); const bool bSac = PC->bShopOpen;
	if (MainT < 0 && BulleO >= 0) { FString Pied; const int32 F = GTerreObjets[BulleO].Fam; if (bSac && BulleI < FMobaHabitant::NbSac && B && !B->Ouvert) { if (F == 7 || F == 8 || BulleO == carte_) { Pied = TEXT("Clic droit : s’en servir."); } else if (F >= 2 && F <= 6) { Pied = TEXT("Clic droit : porter."); } } if (F == 10 && BulleI != 2000) { Pied = TEXT("Se pose au clic, la molette le tourne."); } BulleTerre(BulleO, BulleP.X, BulleP.Y, Pied); }
	else if (MainT < 0 && BulleBout >= 0) { BulleObjet(BulleBout, BulleP.X, BulleP.Y, FString()); } else if (!TitreB.IsEmpty()) { Tooltip(TitreB, FString(), TexteB, BulleP.X, BulleP.Y); }
	else if (BulleFaim && B) { Tooltip(TEXT("Faim"), FString::Printf(TEXT("%d sur 100"), FMath::RoundToInt(B->Faim)), TEXT("Le ventre plein, la vie revient vite. À zéro, elle s’en va."), SW / 2 + 330, SH - 132); }
}
void AMobaHUD::DeposeT(int32 Vers, int32 N)
{
	const int32 De = MainT; if (De < 0) { return; } MainT = -1; if (Vers == De) { return; } G->Terres->Fait(G->PlayerHero, EFait::Deplace, De | (Vers << 8), N); Son(TEXT("S_Click"), 0.35f);
}
/** Avant chaque image : ce qui s'ouvre et se ferme avec le sac. */
void AMobaHUD::SuitTerres()
{
	SurvolT = -1; BulleO = -1; BulleBout = -1; BulleI = -1; BulleFaim = false; TitreB.Empty(); TexteB.Empty(); const FMobaHabitant* B = G->Terres->Moi(); if (!B) { return; }
	if (B->Ouvert != OuvertVu) { OuvertVu = B->Ouvert; ChampT = -1; bBoutT = false; if (B->Ouvert) { PC->bShopOpen = true; MainT = -1; } else if (MainT >= FMobaHabitant::Coffre0) { MainT = -1; } }
	if (!PC->bShopOpen) { MainT = -1; bBoutT = false; if (B->Ouvert && bSacVu) { G->Terres->Fait(G->PlayerHero, EFait::Ferme); } } bSacVu = PC->bShopOpen; if (bBoutT && !G->Terres->PresFoyer(G->PlayerHero)) { bBoutT = false; } if (PC->bShopOpen) { G->Terres->PoseSlot = -1; }
}
bool AMobaHUD::ClicTerres(EAct Act, int32 Arg, bool bRight)
{
	if (!G || !G->Terres || !G->PlayerHero) { return false; } AMobaTerres* T = G->Terres; AMobaHero* H = G->PlayerHero; const FMobaHabitant* B = T->Moi(); if (!B) { return false; }
	switch (Act)
	{
	case EAct::TerCase:
	{
		FMobaPiece* Pi = B->Ouvert > 0 ? T->M->Pieces.Find(B->Ouvert) : nullptr; const FMobaPile* P = AMobaTerres::Case(*const_cast<FMobaHabitant*>(B), Arg, Pi);
		if (MainT >= 0) { if (bRight) { const int32 De = MainT; T->Fait(H, EFait::Deplace, De | (Arg << 8), 1); Son(TEXT("S_Click"), 0.3f); } else { DeposeT(Arg, 0); } return true; }
		if (!P || P->Vide()) { return true; } const int32 F = GTerreObjets[P->O].Fam; const bool bMaj = PC->IsInputKeyDown(EKeys::LeftShift);
		if (bRight) { if (!B->Ouvert && Arg < FMobaHabitant::NbSac && (F == 7 || F == 8 || P->O == carte_) && !bMaj) { const FVector Ou = H->GetActorLocation(); T->Fait(H, EFait::Utilise, Arg, 0, &Ou); } else { T->Fait(H, EFait::Transfere, Arg); Son(TEXT("S_Click"), 0.35f); } }
		else if (bMaj) { T->Fait(H, EFait::Transfere, Arg); Son(TEXT("S_Click"), 0.35f); } else { MainT = Arg; Son(TEXT("S_Click"), 0.3f); } return true;
	}
	case EAct::TerBarre: if (bRight) { PC->bShopOpen = true; } else { PC->BarreTerres(Arg); } return true;
	case EAct::TerJette: if (MainT >= 0) { FMobaPiece* Pi = B->Ouvert > 0 ? T->M->Pieces.Find(B->Ouvert) : nullptr; const FMobaPile* P = AMobaTerres::Case(*const_cast<FMobaHabitant*>(B), MainT, Pi); T->Fait(H, EFait::Jette, MainT, bRight || !P ? 1 : P->N); if (!bRight) { MainT = -1; } Son(TEXT("S_Click"), 0.3f); } return true;
	case EAct::TerRange: T->Fait(H, EFait::Range); Son(); return true;
	case EAct::TerOnglet: if (Arg == 10) { bFabSi = !bFabSi; } else { OngFab = Arg; RecSel = -1; } Defils.Remove(2101); Son(); return true;
	case EAct::TerRecette: if (RecSel == Arg && bRight) { T->Fait(H, EFait::Fabrique, Arg, 1); } else { RecSel = Arg; Son(TEXT("S_Click"), 0.35f); } return true;
	case EAct::TerFait: if (RecSel >= 0) { T->Fait(H, EFait::Fabrique, RecSel, Arg); } return true;
	case EAct::TerOffre: T->Fait(H, EFait::Achete, Arg); return true;
	case EAct::TerVoyage: T->Fait(H, EFait::Voyage, 0, Arg); PC->bShopOpen = false; return true;
	case EAct::TerChampion: if (Arg >= 1000) { T->Fait(H, EFait::Champion, Arg - 1000); PC->bShopOpen = false; ChampT = -1; } else { ChampT = Arg; Son(); } return true;
	case EAct::TerAppelle: T->Fait(H, EFait::Appelle, Arg); PC->bShopOpen = false; return true;
	case EAct::TerBoutique: if (T->PresFoyer(H)) { bBoutT = true; SelectBestItem(); Son(TEXT("S_Gold"), 0.4f); } return true;
	default: return false;
	}
}

// =====================================================================================
//  Carte
// =====================================================================================
/** Repeint un troncon de la carte proche : un point par case. */
void AMobaHUD::PeintTroncon(const FIntPoint& C)
{
	FMobaMonde& M = *G->Terres->M; const FMobaTroncon& X = M.Troncon(C); const bool bG = FMobaGraine::SousTerre(FIntPoint(C.X * 32, C.Y * 32)); const uint64 Vus = bG ? VusSous.FindRef(C) : ~0ull; TArray<FColor> P; P.SetNumUninitialized(1024);
	for (int32 i = 0; i < 1024; ++i)
	{
		const int32 x = i & 31, y = i >> 5; const uint8 Tu = X.T[i], F = X.F[i]; FLinearColor Co; const float H0 = X.H[y * 2 * 65 + x * 2], D = X.H[y * 2 * 65 + x * 2 + 2] - H0 + X.H[(y * 2 + 2) * 65 + x * 2] - H0;
		if (bG) { Co = Tu == ETui::Roche || Tu == ETui::Paroi || Tu == ETui::Vide ? FLinearColor(0.004f, 0.005f, 0.008f) : (Tu == ETui::Eau || Tu == ETui::Profond ? FLinearColor(0.02f, 0.07f, 0.12f) : FLinearColor(0.11f, 0.10f, 0.09f)); if (!(Vus >> ((y >> 2) * 8 + (x >> 2)) & 1)) { Co = FLinearColor(0.002f, 0.003f, 0.006f); } }
		else { FMobaGraine::FPoint Z; Z.Bio = X.B[i]; Z.H = H0; Z.Massif = Tu == ETui::Roche ? 1.f : -1.f; Z.Lac = Tu == ETui::Profond; Z.Eau = Tu == ETui::Eau || Tu == ETui::Profond; Z.bVide = Tu == ETui::Vide; Co = M.G->Teinte(Z, Tu == ETui::Paroi ? 1.f : 0.f) * 1.9f * (1 + FMath::Clamp(D / 45, -0.4f, 0.4f)); }
		const bool bVu = !bG || (Vus >> ((y >> 2) * 8 + (x >> 2)) & 1);
		if (bVu) { if ((F & EBloc::Noeud) && X.Ni[i] >= 0) { const uint8 Ge = X.Noeuds[X.Ni[i]].G; if (Ge <= EGise::arbre_vieux_) { Co = FLinearColor(0.012f, 0.045f, 0.020f); } else if (Ge >= EGise::g_charbon_ && Ge <= EGise::g_gemme_) { static const FLinearColor Fi[6] = { FLinearColor(0.02f, 0.02f, 0.02f), FLinearColor(0.55f, 0.20f, 0.06f), FLinearColor(0.42f, 0.36f, 0.33f), FLinearColor(0.45f, 0.62f, 0.85f), FLinearColor(0.85f, 0.70f, 0.25f), FLinearColor(0.75f, 0.12f, 0.45f) }; Co = Fi[Ge - EGise::g_charbon_]; } else if (Ge != EGise::herbes_) { Co = Co * 0.6f + FLinearColor(0.09f, 0.085f, 0.075f) * 0.4f; } } if (F & (EBloc::Piece | EBloc::Porte)) { Co = F & EBloc::Porte ? FLinearColor(0.60f, 0.36f, 0.12f) : FLinearColor(0.50f, 0.42f, 0.30f); } else if (F & EBloc::Plancher) { Co = FLinearColor(0.22f, 0.17f, 0.11f); } else if (F & EBloc::Champ) { Co = FLinearColor(0.16f, 0.10f, 0.04f); } }
		Co.A = 1; P[i] = Co.ToFColor(true);
	}
	Televerse(TexPres, (C.X & 15) * 32, (C.Y & 15) * 32, 32, 32, MoveTemp(P));
}
void AMobaHUD::SuitCarte()
{
	AMobaTerres* T = G->Terres; const AMobaHero* H = G->PlayerHero; const FMobaHabitant* B = T->Moi(); if (!H || !B) { return; } const FVector Ici = H->GetActorLocation(); const FIntPoint Ca0 = FMobaMonde::Case(Ici), C0 = FMobaMonde::De(Ca0); const bool bG = FMobaGraine::SousTerre(Ca0);
	if (!TexPres) { TexPres = Neuve(512, true); PresDe.Reset(); } if (!TexVu) { TexVu = Neuve(FMobaHabitant::CoteVu, false); VuT = 0; }
	if (!Monde.IsValid()) { Monde = MakeShared<FMobaCarteMonde, ESPMode::ThreadSafe>(); Async(EAsyncExecution::ThreadPool, [Q = Monde, Gr = T->M->G]()
	{
		TArray<FColor> P; P.SetNumUninitialized(NMonde * NMonde); constexpr int32 Bl = 16; ParallelFor(NMonde / Bl, [&](int32 b)
		{
			TArray<FMobaGraine::FPoint> A, N; A.SetNum(NMonde + 1); N.SetNum(NMonde + 1); auto Ligne = [&](int32 y, TArray<FMobaGraine::FPoint>& L) { for (int32 x = 0; x <= NMonde; ++x) { const double X = (x + 0.5 - NMonde / 2) * PasMonde, Y = (y + 0.5 - NMonde / 2) * PasMonde; L[x] = FMobaGraine::FPoint(); Gr->Point(X, Y, Gr->LieuxPres(FMobaMonde::De(FMobaMonde::Case(FVector(X, Y, 0)))), L[x]); } };
			Ligne(b * Bl, A); for (int32 y = b * Bl; y < (b + 1) * Bl; ++y) { Ligne(y + 1, N); for (int32 x = 0; x < NMonde; ++x) { const float Dx = A[x + 1].H - A[x].H, Dy = N[x].H - A[x].H, Pe = FMath::Max(FMath::Abs(Dx), FMath::Abs(Dy)) / (float)PasMonde; FLinearColor C = Gr->Teinte(A[x], Pe) * 1.9f * (1 + FMath::Clamp((Dx + Dy) / 160, -0.42f, 0.42f)); if (A[x].Bois > 0.35f && !A[x].Eau) { C = FMath::Lerp(C, FLinearColor(0.012f, 0.045f, 0.022f), FMath::Min(0.55f, A[x].Bois * 0.6f)); } C.A = 1; P[y * NMonde + x] = C.ToFColor(true); } Swap(A, N); }
		}, EParallelForFlags::BackgroundPriority | EParallelForFlags::Unbalanced); Q->P = MoveTemp(P); Q->bFini = true;
	}); }
	if (!TexMonde && Monde->bFini) { TexMonde = Neuve(NMonde, false); if (TexMonde) { FTexture2DMipMap& Mi = TexMonde->GetPlatformData()->Mips[0]; void* D = Mi.BulkData.Lock(LOCK_READ_WRITE); FMemory::Memcpy(D, Monde->P.GetData(), (SIZE_T)NMonde * NMonde * 4); Mi.BulkData.Unlock(); TexMonde->UpdateResource(); } Monde->P.Empty(); }
	// Sous terre, on ne connait que les salles ou l'on est passe
	if (bG) { for (int32 b = -3; b <= 3; ++b) { for (int32 a = -3; a <= 3; ++a) { if (a * a + b * b > 10) { continue; } const FIntPoint Q = Ca0 + FIntPoint(a * 3, b * 3), Cq = FMobaMonde::De(Q); VusSous.FindOrAdd(Cq) |= 1ull << (((Q.Y & 31) >> 2) * 8 + ((Q.X & 31) >> 2)); } } }
	int32 Reste = 2; for (int32 r = 0; r <= 4 && Reste > 0; ++r) { for (int32 b = -r; b <= r && Reste > 0; ++b) { for (int32 a = -r; a <= r && Reste > 0; ++a) { if (FMath::Max(FMath::Abs(a), FMath::Abs(b)) != r) { continue; } const FIntPoint C = C0 + FIntPoint(a, b); const FMobaMarques* Q = T->M->Marques.Find(C); const uint64 V = (Q ? (uint64)Q->Version * 31 : 7) ^ (bG ? VusSous.FindRef(C) * 1099511628211ull : 0); TPair<FIntPoint, uint64>& Pr = PresDe.FindOrAdd((C.Y & 15) * 16 + (C.X & 15), TPair<FIntPoint, uint64>(FIntPoint(INT32_MAX, 0), 0)); if (Pr.Key == C && Pr.Value == V) { continue; } Pr = TPair<FIntPoint, uint64>(C, V); PeintTroncon(C); --Reste; } } }
	if ((VuT -= FApp::GetDeltaTime()) <= 0 && B->Vu.Num()) { VuT = 0.7f; constexpr int32 N = FMobaHabitant::CoteVu; TArray<FColor> P; P.SetNumUninitialized(N * N); for (int32 i = 0; i < N * N; ++i) { P[i] = FColor(10, 13, 20, B->Vu[i >> 3] >> (i & 7) & 1 ? 0 : 255); } Televerse(TexVu, 0, 0, N, N, MoveTemp(P)); }
}
/** Signes poses sur la carte ; bGrande : tout le monde connu. */
void AMobaHUD::SignesTerres(float X, float Y, float C, const FVector2D& O, float L, bool bGrande)
{
	AMobaTerres* T = G->Terres; const AMobaHero* Me = G->PlayerHero; const FMobaHabitant* B = T->Moi(); const FVector Ici = Me->GetActorLocation(); const bool bG = FMobaGraine::SousTerre(FMobaMonde::Case(Ici));
	auto To = [&](const FVector2D& P) { return FVector2D(X + (P.X - O.X) / L * C, Y + (P.Y - O.Y) / L * C); }; auto Dans = [&](const FVector2D& P, float Ma) { return P.X >= X + Ma && P.Y >= Y + Ma && P.X <= X + C - Ma && P.Y <= Y + C - Ma; };
	auto Signal = [&](const TCHAR* N, const FVector2D& W, float Z, const FLinearColor& Cl, bool bBord = false) { FVector2D P = To(W); if (!Dans(P, 7)) { if (!bBord) { return; } P.X = FMath::Clamp(P.X, X + 10.0, X + C - 10.0); P.Y = FMath::Clamp(P.Y, Y + 10.0, Y + C - 10.0); Z *= 0.85f; } Glyph(N, P.X, P.Y, Z + 3.5f, FLinearColor(0, 0, 0, 0.95f)); Glyph(N, P.X, P.Y, Z, Cl); };
	auto Point = [&](const FVector2D& W, float R, const FLinearColor& Cl) { const FVector2D P = To(W); if (Dans(P, 3)) { Tex(TEXT("T_UI_Disc"), P.X - R - 1, P.Y - R - 1, 2 * R + 2, 2 * R + 2, FLinearColor(0, 0, 0, 0.9f)); Tex(TEXT("T_UI_Disc"), P.X - R, P.Y - R, 2 * R, 2 * R, Cl); } };
	const float K = bGrande ? 1.25f : 1.f; const TCHAR* Po = Image(TEXT("T_UI_GTPorte")) ? TEXT("TPorte") : TEXT("Tower"); const TCHAR* Co = Image(TEXT("T_UI_GTCoeur")) ? TEXT("TCoeur") : TEXT("Home");
	for (int32 i = 0; i < T->M->G->Lieux.Num(); ++i)
	{
		const FMobaLieu& Q = T->M->G->Lieux[i]; const FVector2D P = Q.P(); const FVector2D E = To(P); if (!Dans(E, 4)) { continue; } if (Q.Prof > 0 ? !(VusSous.FindRef(FMobaMonde::De(Q.T)) >> (((Q.T.Y & 31) >> 2) * 8 + ((Q.T.X & 31) >> 2)) & 1) : !B->AVu(FMath::FloorToInt32(P.X / 1600) + 128, FMath::FloorToInt32(P.Y / 1600) + 128)) { continue; }
		switch (Q.Sorte) { case ELieu::Entree: Signal(Po, P, 13 * K, Hex(0xE0A348)); break; case ELieu::Sortie: Signal(Po, P, 15, Hex(0x9FE0A0)); break; case ELieu::Descente: Signal(Po, P, 15, Hex(0xE07A48)); break; case ELieu::Sanctuaire: Signal(TEXT("Altar"), P, 14 * K, Hex(0x7FD8E8)); break; case ELieu::Camp: Point(P, 3.f * K, Hex(0xE0523C)); break; case ELieu::Ruine: if (!T->Vides.Contains(i)) { Point(P, 2.4f * K, Hex(0xC9C2B0)); } break; case ELieu::Depart: Signal(TEXT("Pieces"), FVector2D(T->Marchand()), 13 * K, GoldHi); break; default: if (Q.Sorte >= ELieu::Colosse) { Signal(TEXT("Skull"), P, 19 * K, T->Abattus.Contains(i) ? Hex(0x6A6276) : Hex(0xD9BCF0)); } break; }
	}
	if (!bG) { for (const auto& Q : T->M->Pieces) { if (Q.Value.Def().Genre == EPose::Balise) { Signal(TEXT("Etoile"), Q.Value.Centre(), 13 * K, Hex(0x9FA8FF)); } } if (const FMobaPiece* F = T->FoyerDe(B->Id)) { Signal(Co, F->Centre(), 16 * K, Hex(0xFFB45A), true); } else if (B->Lit) { Signal(TEXT("Home"), FVector2D(B->LitP), 15 * K, Hex(0xFFD9A0), true); } }
	for (const FMobaSac& Q : T->Sacs) { if (Q.bTombe && Q.Qui == B->Id && FMobaGraine::SousTerre(FMobaMonde::Case(Q.P)) == bG) { Signal(TEXT("Sac"), FVector2D(Q.P), 16 * K, Hex(0xFF7A62), true); } }
	if (!bGrande) { for (const AMobaUnit* U : G->Units) { if (IsValid(U) && !U->bDead && U->Kind == EMobaKind::Monster && !U->IsHidden()) { Point(FVector2D(U->GetActorLocation()), 2.2f, U->Paisible() ? Hex(0xE8DDBE) : Hex(0xEE4B3E)); } } }
	for (const AMobaHero* U : G->Heroes) { if (!U || U == Me || U->bDead) { continue; } const FVector2D P = To(FVector2D(U->GetActorLocation())); if (Dans(P, 5)) { const float R = 8 * K; Tex(TEXT("T_UI_Disc"), P.X - R - 1, P.Y - R - 1, 2 * R + 2, 2 * R + 2, U->Team == Me->Team ? BlueC : RedC); Portrait(U->HeroIdx, P.X, P.Y, R, FLinearColor(0, 0, 0, 0)); if (bGrande && !U->Personne.IsEmpty()) { Text(U->Personne, P.X, P.Y - R - 9, 13, Ivory, 1, Bold, true); } } }
	FVector2D Mo = FVector2D(Ici); if (bGrande && bG) { int32 Gr = 0, Pf = 0; if (FMobaGraine::PageDe(FMobaMonde::Case(Ici), Gr, Pf) && T->M->G->EntreeDe.IsValidIndex(Gr)) { Mo = T->M->G->Lieux[T->M->G->EntreeDe[Gr]].P(); } }
	{ const FVector2D P = To(Mo); if (Dans(P, 2)) { const float R = 9 * K; Tex(TEXT("T_UI_Disc"), P.X - R - 2.2f, P.Y - R - 2.2f, 2 * R + 4.4f, 2 * R + 4.4f, FLinearColor(0, 0, 0, 0.95f)); Tex(TEXT("T_UI_Disc"), P.X - R - 1.4f, P.Y - R - 1.4f, 2 * R + 2.8f, 2 * R + 2.8f, Hex(0xF4F0E2)); Portrait(Me->HeroIdx, P.X, P.Y, R, FLinearColor(0, 0, 0, 0), Me->bDead); } }
}
void AMobaHUD::MiniTerres()
{
	SuitCarte(); const AMobaHero* H = G->PlayerHero; const float K = FMath::GetMappedRangeValueClamped(FVector2f(0, 100), FVector2f(0.75f, 1.5f), MobaOpt::Val(EOpt::TailleCarte)), C = 304 * K; const float X = MobaOpt::Oui(EOpt::CarteGauche) ? 6 : SW - C - 6, Y = SH - C - 6; const FVector P = H->GetActorLocation(); const FIntPoint Ca = FMobaMonde::Case(P); const bool bG = FMobaGraine::SousTerre(Ca);
	const float L = bG ? 8000.f : 14000.f; const FVector2D O(P.X - L / 2, P.Y - L / 2); CarteO[0] = O; CarteL[0] = L; Click(X - 9, Y - 9, C + 15, C + 15, EAct::Block); Rect(X, Y, C, C, Hex(0x05070C));
	auto Pose2 = [&](UTexture2D* T, const FVector2D& U0, const FVector2D& U1) { if (!T || !T->GetResource()) { return; } FCanvasTileItem I(FVector2D(X * S, Y * S), T->GetResource(), FVector2D(C * S, C * S), U0, U1, FLinearColor(1, 1, 1, Al)); I.BlendMode = SE_BLEND_Translucent; Canvas->DrawItem(I); };
	{ const double Bx = FMath::FloorToDouble(O.X / 51200), By = FMath::FloorToDouble(O.Y / 51200); const FVector2D U(O.X / 51200 - Bx, O.Y / 51200 - By); Pose2(TexPres, U, U + FVector2D(L / 51200)); } if (!bG) { const FVector2D U((O.X + 204800) / 409600, (O.Y + 204800) / 409600); Pose2(TexVu, U, U + FVector2D(L / 409600)); }
	Click(X, Y, C, C, EAct::Minimap, 0); SignesTerres(X, Y, C, O, L, false);
	if (const APawn* Cam = PC->GetPawn()) { const float Z = C / L, PX = X + (Cam->GetActorLocation().X - O.X) * Z, PY = Y + (Cam->GetActorLocation().Y - O.Y) * Z, Lx = FMath::Max(X, PX - 1250 * Z), Tx = FMath::Max(Y, PY - 900 * Z), R = FMath::Min(X + C, PX + 1250 * Z), Bx = FMath::Min(Y + C, PY + 900 * Z); const FLinearColor Wh(1, 1, 1, 0.55f); if (R > Lx && Bx > Tx) { Rect(Lx, Tx, R - Lx, 1.1f, Wh); Rect(Lx, Bx - 1.1f, R - Lx, 1.1f, Wh); Rect(Lx, Tx, 1.1f, Bx - Tx, Wh); Rect(R - 1.1f, Tx, 1.1f, Bx - Tx, Wh); } }
	Tex(TEXT("T_UI_MiniC"), X - 12 * K, Y - 12 * K, C + 18 * K, C + 18 * K, FLinearColor::White); const int32 Et = FMobaGraine::EtageDe(Ca); const uint8 Bi = G->Terres->M->Troncon(FMobaMonde::De(Ca)).B[FMobaMonde::Dans(Ca)];
	Text(bG ? FString::Printf(TEXT("Sous la terre, étage %d"), Et) : FString(NBio[FMath::Min<int32>(Bi, EBio::Nb - 1)]), X + C / 2, Y - 15 - 6 * K, 17, Bone, 1, Deco, true);
}
void AMobaHUD::GrandeTerre()
{
	const AMobaHero* H = G->PlayerHero; const AMobaTerres* T = G->Terres; const float C = FMath::Min(SH - 120.f, 940.f), X = SW / 2 - C / 2, Y = SH / 2 - C / 2 - 14; Rect(0, 0, SW, SH, FLinearColor(0.001f, 0.0015f, 0.003f, 0.55f)); Frame(X - 12, Y - 12, C + 24, C + 24); Click(X - 12, Y - 12, C + 24, C + 24, EAct::Block); Rect(X, Y, C, C, Hex(0x0A0D14));
	const FVector Ici = H->GetActorLocation(); FVector2D Mo = FVector2D(Ici); const bool bG = FMobaGraine::SousTerre(FMobaMonde::Case(Ici)); if (bG) { int32 Gr = 0, Pf = 0; if (FMobaGraine::PageDe(FMobaMonde::Case(Ici), Gr, Pf) && T->M->G->EntreeDe.IsValidIndex(Gr)) { Mo = T->M->G->Lieux[T->M->G->EntreeDe[Gr]].P(); } }
	const float Zo = Ease(Key(2120), ZoomT, 12), L = 400000 / FMath::Max(1.f, Zo); const double M0 = 200000 - L / 2; const FVector2D Ce(FMath::Clamp(Mo.X, -M0, M0), FMath::Clamp(Mo.Y, -M0, M0)), O = Ce - FVector2D(L / 2); CarteO[1] = O; CarteL[1] = L;
	auto Pose2 = [&](UTexture2D* Te, double Cote) { if (!Te || !Te->GetResource()) { return; } const FVector2D U((O.X + Cote / 2) / Cote, (O.Y + Cote / 2) / Cote); FCanvasTileItem I(FVector2D(X * S, Y * S), Te->GetResource(), FVector2D(C * S, C * S), U, U + FVector2D(L / Cote), FLinearColor(1, 1, 1, Al)); I.BlendMode = SE_BLEND_Translucent; Canvas->DrawItem(I); }; Pose2(TexMonde, 400000); Pose2(TexVu, 409600);
	if (!bG) { Click(X, Y, C, C, EAct::Minimap, 1); } SignesTerres(X, Y, C, O, L, true); if (!TexMonde) { Text(TEXT("La carte se dessine"), SW / 2, SH / 2, 20, Mist, 1, Deco, true); }
	Text(FString::Printf(TEXT("%d, %d"), FMath::RoundToInt32(Mo.X / 100), FMath::RoundToInt32(Mo.Y / 100)), X + 14, Y + C - 14, 14, A(Ivory, 0.75f), 0, Body, true); Text(FString::Printf(TEXT("Graine %lld"), T->M->G->Graine), X + C - 14, Y + C - 14, 14, A(Ivory, 0.75f), 2, Body, true); if (!T->NomMonde.IsEmpty()) { Text(T->NomMonde, SW / 2, Y + 20, 22, GoldHi, 1, Deco, true); }
}
void AMobaHUD::EndPlay(const EEndPlayReason::Type R) { Monde.Reset(); Super::EndPlay(R); }
