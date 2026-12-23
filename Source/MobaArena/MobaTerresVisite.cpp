// Visite guidee du mode survie, pour les captures (-MobaVisite="bio:0+lieu:1+base:0.5+page:coffre+betes:0,2,4+marchand", -MobaVisiteD=5 secondes par etape).
// Chaque etape peut finir par « @heure » (0 minuit, 0.5 midi).
#include "MobaTerres.h"
#include "MobaArena.h"
#include "MobaGameMode.h"
#include "MobaHero.h"
#include "MobaTerresBetes.h"
#include "Engine/World.h"

using namespace ETerre;

namespace
{
	int32 Trouve(const FString& Cle) { for (int32 i = 0; i < (int32)UE_ARRAY_COUNT(GTerreObjets); ++i) { if (Cle == GTerreObjets[i].Cle) { return i; } } return -1; }
	struct FVisite { TArray<FString> L; int32 I = -1; float T = 0, D = 5; FIntPoint Base = FIntPoint::ZeroValue; TMap<FString, int32> Ids; bool bBase = false; };
	FVisite GTour;
}

void AMobaTerres::Visite(float Dt)
{
	static FString Liste; static const bool bVisite = FParse::Value(FCommandLine::Get(), TEXT("MobaVisite="), Liste, false); FMobaHabitant* Bp = Moi(); if (!bVisite || !Bp || !Bp->H.IsValid()) { return; }
	FMobaHabitant& B = *Bp; AMobaHero* H = B.H.Get(); H->HP = H->Stats.HP; B.Faim = 80; if (!GTour.L.Num()) { Liste.ParseIntoArray(GTour.L, TEXT("+")); FParse::Value(FCommandLine::Get(), TEXT("MobaVisiteD="), GTour.D); }
	GTour.T += FApp::GetDeltaTime(); const int32 N = FMath::FloorToInt(GTour.T / GTour.D); if (N == GTour.I || !GTour.L.IsValidIndex(N)) { return; } GTour.I = N;
	FString Mot = GTour.L[N], Heure, Verbe, Arg; if (Mot.Split(TEXT("@"), &Verbe, &Heure)) { Mot = Verbe; const double J = FCString::Atof(*Heure); M->Heure = (J - 0.27 + (J < 0.275 ? 1 : 0)) * DureeJour; } if (!Mot.Split(TEXT(":"), &Verbe, &Arg)) { Verbe = Mot; Arg.Reset(); }
	for (AMobaSauvage* U : TArray<TObjectPtr<AMobaSauvage>>(Sauvages)) { if (U && !U->bDead && Verbe != TEXT("reste")) { U->Destroy(); } } B.Ouvert = 0; ++B.Version;
	const FVector2D D0(Naissance()); auto Va2 = [&](const FVector2D& P) { FVector Q(P, 0); M->Proche(Q, 2500, true, Q); Teleporte(B, Q); };
	if (Verbe == TEXT("bio"))
	{
		// Le plus proche endroit ou tout ce qu'on voit appartient a la region voulue
		const int32 K = FCString::Atoi(*Arg); bool bOk = false; for (double R = 0; R < FMobaGraine::Rayon * 0.96 && !bOk; R += 1500) { const int32 Nk = FMath::Max(1, FMath::RoundToInt(R * 6.283 / 2500)); for (int32 k = 0; k < Nk && !bOk; ++k) { const double A = k * 6.2832 / Nk; const FVector2D P(FMath::Cos(A) * R, FMath::Sin(A) * R); int32 Bon = 0; for (int32 j = 0; j < 9; ++j) { FMobaGraine::FPoint O; const FVector2D Q = P + FVector2D(j % 3 - 1, j / 3 - 1) * 1300; M->G->Point(Q.X, Q.Y, M->G->LieuxPres(FMobaMonde::De(FMobaMonde::Case(FVector(Q, 0)))), O); Bon += O.Bio == K && !O.bVide && O.Massif < 0.3f && O.Eau < 0.3f; } if (Bon >= 8) { bOk = true; Va2(P); } } }
		if (!bOk) { UE_LOG(LogMoba, Warning, TEXT("VISITE region %d introuvable"), K); }
	}
	else if (Verbe == TEXT("lieu") || Verbe == TEXT("grotte"))
	{
		// lieu:sorte ou grotte:etage/sorte ; le plus proche du depart
		FString X, Y; int32 So = FCString::Atoi(*Arg), Et = 0; if (Verbe == TEXT("grotte")) { if (Arg.Split(TEXT("/"), &X, &Y)) { Et = FCString::Atoi(*X); So = FCString::Atoi(*Y); } else { Et = So; So = -1; } }
		const FMobaLieu* Mieux = nullptr; double Bd = 1e18; int32 Id = -1; for (int32 i = 0; i < M->G->Lieux.Num(); ++i) { const FMobaLieu& L = M->G->Lieux[i]; if ((So >= 0 && L.Sorte != So) || L.Prof != Et) { continue; } const double D = Et ? (double)L.Grotte : FVector2D::Distance(L.P(), D0); if (D < Bd) { Bd = D; Mieux = &L; Id = i; } }
		if (Mieux) { Va2(Mieux->P() + FVector2D(0, Mieux->Sorte >= ELieu::Colosse ? 750 : 380)); UE_LOG(LogMoba, Display, TEXT("VISITE lieu %d sorte %d etage %d en %d,%d"), Id, Mieux->Sorte, Mieux->Prof, Mieux->T.X, Mieux->T.Y); } else { UE_LOG(LogMoba, Warning, TEXT("VISITE lieu %s introuvable"), *Arg); }
	}
	else if (Verbe == TEXT("marchand")) { Va2(FVector2D(Marchand()) + FVector2D(0, 160)); H->Gold = 5000; Donne(B, essence_, 12, false); B.Ouvert = -1; }
	else if (Verbe == TEXT("betes"))
	{
		TArray<FString> L; Arg.ParseIntoArray(L, TEXT(",")); const FVector P = H->GetActorLocation(); for (int32 i = 0; i < L.Num(); ++i) { const double A = i * 6.2832 / L.Num() + 0.4; FVector Q = P + FVector(FMath::Cos(A), FMath::Sin(A), 0) * (L.Num() > 1 ? 330 : 420); M->Proche(Q, 600, false, Q); Lache(FCString::Atoi(*L[i]), Q, 3); }
	}
	else if (Verbe == TEXT("base") || Verbe == TEXT("page"))
	{
		if (!GTour.bBase)
		{
			GTour.bBase = true; const FIntPoint C = FMobaMonde::Case(Naissance()); int32 Bn = 0; const int32 Ge = GTerreObjets[mur_bois_].Pose; for (int32 r = 14; r < 130 && Bn < 700; r += 4) { for (int32 k = 0; k < 24; ++k) { const FIntPoint Q = C + FIntPoint(FMath::RoundToInt(FMath::Cos(k * 0.2618f) * r), FMath::RoundToInt(FMath::Sin(k * 0.2618f) * r)); int32 Nb = 0; for (int32 b = -13; b <= 13; ++b) { for (int32 a = -13; a <= 13; ++a) { const FIntPoint X = Q + FIntPoint(a, b); Nb += !(M->Flags(X) & (EBloc::Terrain | EBloc::Eau)); } } if (Nb > Bn) { Bn = Nb; GTour.Base = Q; } } }
			for (int32 b = -13; b <= 13; ++b) { for (int32 a = -13; a <= 13; ++a) { const FIntPoint X = GTour.Base + FIntPoint(a, b); if (M->Noeud(X) && (FMath::Abs(a) < 12 && FMath::Abs(b) < 12)) { M->Cueille(X, M->Heure + 1e6); } } } (void)Ge;
			auto Pi = [&](const TCHAR* Cle, int32 X, int32 Y, int32 Cap = 1) { const int32 O = Trouve(Cle); if (O < 0 || GTerreObjets[O].Pose < 0) { UE_LOG(LogMoba, Warning, TEXT("VISITE piece inconnue %s"), Cle); return; } FString W; if (!M->PeutPoser(GTerreObjets[O].Pose, GTour.Base + FIntPoint(X, Y), Cap, &W)) { UE_LOG(LogMoba, Warning, TEXT("VISITE %s refuse en %d,%d : %s"), Cle, X, Y, *W); return; } if (FMobaPiece* P = M->Pose(GTerreObjets[O].Pose, GTour.Base + FIntPoint(X, Y), Cap, B.Id)) { GTour.Ids.Add(Cle, P->Id); } };
			auto Maison = [&](const TCHAR* Mur, const TCHAR* Porte, const TCHAR* Sol, int32 X0, int32 Y0, int32 X1, int32 Y1, int32 Xp) { for (int32 y = Y0 + 1; y < Y1; ++y) { for (int32 x = X0 + 1; x < X1; ++x) { Pi(Sol, x, y); } } for (int32 x = X0; x <= X1; ++x) { Pi(Mur, x, Y0); if (x == Xp) { Pi(Porte, x, Y1, 0); } else { Pi(Mur, x, Y1); } } for (int32 y = Y0 + 1; y < Y1; ++y) { Pi(Mur, X0, y); Pi(Mur, X1, y); } };
			Maison(TEXT("mur_bois"), TEXT("porte_bois"), TEXT("sol_bois"), -11, -10, -3, -4, -7); Pi(TEXT("lit"), -10, -9); Pi(TEXT("coffre"), -8, -9); Pi(TEXT("etagere"), -7, -9); Pi(TEXT("table"), -6, -7); Pi(TEXT("chaise"), -6, -6); Pi(TEXT("tonneau"), -4, -9); Pi(TEXT("torche"), -4, -5); Pi(TEXT("metier"), -10, -6);
			Maison(TEXT("mur_pierre"), TEXT("porte_pierre"), TEXT("sol_pierre"), 2, -10, 10, -4, 6); Pi(TEXT("four"), 3, -9); Pi(TEXT("enclume"), 6, -9); Pi(TEXT("etabli"), 8, -9); Pi(TEXT("marmite"), 3, -6); Pi(TEXT("alambic"), 8, -6); Pi(TEXT("grand_coffre"), 5, -7); Pi(TEXT("lampadaire"), 9, -5);
			for (int32 y = -3; y <= 2; ++y) { Pi(TEXT("chemin"), -7, y); Pi(TEXT("chemin"), 6, y); } for (int32 x = -6; x <= 5; ++x) { Pi(TEXT("chemin"), x, 2); }
			Pi(TEXT("feu"), 0, -1); Pi(TEXT("puits"), -3, -1); Pi(TEXT("foyer"), 2, -1); Pi(TEXT("statue"), 0, -8); Pi(TEXT("banniere"), -1, -5); Pi(TEXT("pot"), 1, -5); Pi(TEXT("brasero"), 0, 4); Pi(TEXT("autel_fils"), 9, 0); Pi(TEXT("balise"), -11, 0);
			for (int32 x = -11; x <= -2; ++x) { Pi(TEXT("cloture"), x, 4); if (x == -5) { Pi(TEXT("portillon"), x, 11, 0); } else { Pi(TEXT("cloture"), x, 11); } } for (int32 y = 5; y < 11; ++y) { Pi(TEXT("cloture"), -11, y); Pi(TEXT("cloture"), -2, y); } Pi(TEXT("epouvantail"), -6, 5);
			for (int32 y = 6; y <= 9; ++y) { for (int32 x = -10; x <= -3; ++x) { const FIntPoint T = GTour.Base + FIntPoint(x, y); M->Laboure(T, true); if (FMobaSillon* S = M->Sillons.Find(T)) { S->Culture = (int8)(y - 6); S->Pousse = FMath::Min(3.f, (x + 10) / 2 + 0.f); S->Eau = x & 1 ? 1.f : 0.f; } } }
			for (int32 x = 2; x <= 11; ++x) { Pi(TEXT("cloture"), x, 4); Pi(TEXT("cloture"), x, 11); } for (int32 y = 5; y < 11; ++y) { Pi(TEXT("cloture"), 2, y); Pi(TEXT("cloture"), 11, y); } Pi(TEXT("mangeoire"), 4, 5); Pi(TEXT("nid"), 9, 6);
			Pi(TEXT("tour_bois"), -13, -12); Pi(TEXT("tour_pierre"), 12, -12); Pi(TEXT("tour_etoile"), -13, 12); Pi(TEXT("mur_fort"), 5, 13); Pi(TEXT("mur_fort"), 6, 13); Pi(TEXT("mur_fort"), 7, 13); for (int32 x = -1; x <= 1; ++x) { Pi(TEXT("pics"), x, 9); }
			for (int32 y = -13; y <= 13; ++y) { for (int32 x = -13; x <= 13; ++x) { M->Touche(GTour.Base + FIntPoint(x, y), true); } }
			H->Gold = 5000; for (const TCHAR* K : { TEXT("bois"), TEXT("pierre"), TEXT("planche"), TEXT("bloc"), TEXT("fibre"), TEXT("charbon"), TEXT("m_cuivre"), TEXT("cuivre"), TEXT("fer"), TEXT("cuir"), TEXT("tissu"), TEXT("ble"), TEXT("carotte"), TEXT("viande"), TEXT("oeuf"), TEXT("baies"), TEXT("resine"), TEXT("essence"), TEXT("etoile"), TEXT("lune"), TEXT("soie"), TEXT("hache_pierre"), TEXT("pioche_pierre"), TEXT("seau"), TEXT("torche"), TEXT("mur_bois") }) { const int32 O = Trouve(K); if (O >= 0) { Donne(B, O, GTerreObjets[O].Pile > 1 ? 37 : 1, false); } }
			for (const TCHAR* K : { TEXT("coffre"), TEXT("grand_coffre") }) { if (const int32* I = GTour.Ids.Find(K)) { if (FMobaPiece* P = M->Pieces.Find(*I)) { P->Cases.SetNum(FString(K) == TEXT("coffre") ? 24 : 48); for (int32 i = 0; i < 9; ++i) { P->Cases[i * 2].O = (int16)(i * 3 + 1); P->Cases[i * 2].N = 5 + i; } } } }
		}
		if (Verbe == TEXT("base")) { Va2(FVector2D(FMobaMonde::Milieu(GTour.Base + (Arg.IsEmpty() ? FIntPoint(-1, 1) : FIntPoint(FCString::Atoi(*Arg), 1))))); for (int32 k = 0; k < 3; ++k) { FVector Q = FMobaMonde::Milieu(GTour.Base + FIntPoint(5 + k * 2, 8)); Lache(k == 0 ? ESauv::Lainier : (k == 1 ? ESauv::Cornebrousse : ESauv::Caquet), Q, 1); } }
		else if (const int32* I = GTour.Ids.Find(Arg)) { const FMobaPiece* P = M->Pieces.Find(*I); Va2(P->Centre() + FVector2D(0, 150)); B.Ouvert = *I; } else { UE_LOG(LogMoba, Warning, TEXT("VISITE pas de %s"), *Arg); }
	}
	UE_LOG(LogMoba, Display, TEXT("VISITE %d %s en %.0f,%.0f"), N, *GTour.L[N], H->GetActorLocation().X, H->GetActorLocation().Y);
}