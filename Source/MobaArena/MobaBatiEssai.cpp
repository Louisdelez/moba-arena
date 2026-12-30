// Essais des batiments ou l'on entre.
//   -MobaVisiteBati=Theatre+Maison0      photos : devant la porte, puis dans la plus grande piece (Shots/bati_<Nom>_0.png et _1.png) ; Nom:2 = le deuxieme de ce nom ; -MobaVisiteD= secondes par vue
//   -MobaVisiteBati=compte               partie normale : toutes les dix secondes, qui est dans une maison, qui n'en sort plus, et combien de caisses du dedans sont prises
//   -MobaVisiteBati=entre:0/3            le champion arrive a pied, entre, ressort et fait le tour : temps passe cache par un toit (un tiers des batiments) ; entre:Donjon+Maison0 : ceux-la, avec cinq photos a l'approche de la porte
//   -MobaVisiteBati=marche:0/2           sans images : tous les chemins de la rue a chaque piece et a chaque caisse, puis le champion les parcourt pour de vrai (ici, une moitie des batiments)
#include "MobaBati.h"
#include "MobaArena.h"
#include "MobaGameMode.h"
#include "MobaHero.h"
#include "MobaPlayerController.h"
#include "MobaSurvie.h"
#include "EngineUtils.h"
#include "NavigationPath.h"
#include "NavigationSystem.h"
#include "UnrealClient.h"

namespace
{
	struct FTour { FString Mot; TArray<AMobaBati*> L; int32 I = 0, K = -1, Rates = 0, Faits = 0, Chemins = 0, Dedans = 0, Perche = 0; float T = 0, D = 3; double Fin = 0; bool bPret = false, bPhoto = true, bVu = false; TArray<FVector> Pas; TArray<FString> Dit; };
	/** Devant chaque porte du dehors, puis au milieu de chaque piece et devant chaque caisse. */
	void Etapes(const AMobaBati* B, TArray<FVector>& Rue, TArray<FVector>& Buts)
	{
		const FMobaPlanBati* P = FMobaPlanBati::De(B->Nom); const FTransform& T = B->GetActorTransform(); if (!P) { return; }
		for (const FVector2D& Q : P->Portes) { const FVector2D S = Q + (Q - P->Contour[0]).GetSafeNormal() * 0; const FVector2D N = FMath::Abs(Q.X) / P->Demi.X > FMath::Abs(Q.Y) / P->Demi.Y ? FVector2D(FMath::Sign(Q.X), 0) : FVector2D(0, FMath::Sign(Q.Y)); Rue.Add(T.TransformPosition(FVector(S + N * 190, 60))); }
		for (const FVector2D& Q : P->Caisses) { Buts.Add(T.TransformPosition(FVector(Q, 60))); } for (const FBox2D& Q : P->Pieces) { Buts.Add(T.TransformPosition(FVector(Q.GetCenter(), 60))); }
	}
	/** Une vraie partie : les ordinateurs entrent-ils, fouillent-ils, ressortent-ils ? */
	void Compte(AMobaGameMode* G)
	{
		static float Tc = 0; static TMap<AMobaHero*, FVector> Avant; static TMap<AMobaHero*, int32> Fige; static TSet<AMobaHero*> Entres; static int32 Bloques = 0; if (G->MatchTime < Tc) { return; } Tc = G->MatchTime + 10; int32 N = 0, Pris = 0, Tot = 0, Vivants = 0;
		for (AMobaHero* H : G->Heroes)
		{
			if (!H || H->bDead || H->Vol != 0) { continue; } ++Vivants; const FVector P = H->GetActorLocation(); const AMobaBati* Ou = nullptr; for (TActorIterator<AMobaBati> It(G->GetWorld()); It; ++It) { if (It->Contient(P)) { Ou = *It; break; } }
			int32& F = Fige.FindOrAdd(H); const FVector* A = Avant.Find(H); F = Ou && A && FVector::Dist2D(*A, P) < 60 ? F + 1 : 0; Avant.Add(H, P); if (!Ou) { continue; } ++N; Entres.Add(H);
			if (F == 2) { ++Bloques; const FVector L = Ou->GetActorTransform().InverseTransformPosition(P); UE_LOG(LogMoba, Warning, TEXT("BATI fige : %s dans %s en (%.0f, %.0f) a t=%.0f"), *H->DisplayName, *Ou->Nom, L.X, L.Y, G->MatchTime); }
		}
		for (const auto& C : G->Survie->Coffres) { if (C.bDedans) { ++Tot; Pris += !C.bLa; } }
		UE_LOG(LogMoba, Display, TEXT("BATI t=%.0f : %d vivants au sol, %d dedans, %d deja entres, %d/%d caisses du dedans prises, %d figes"), G->MatchTime, Vivants, N, Entres.Num(), Pris, Tot, Bloques);
	}
	/** Le champion arrive de la rue a pied, entre, ressort, puis fait le tour : combien de temps le toit l'a-t-il cache ? */
	void Entre(AMobaGameMode* G, AMobaHero* H, const FString& Mot)
	{
		static TArray<AMobaBati*> L; static int32 I = 0, K = -1, Vue = 0, Ouv = 0, NbCache = 0; static bool bPret = false, bAvant = false, bDans = false, bOuvert = false; static TArray<FVector> Pas; static float T = 0, Seuil = -1, Avance = -1, TOuv = 0, Sous = 0, Der = 0, Pire = 0, Suite = 0, TotSous = 0, TotDer = 0, PireTot = 0; static double Fin = 0;
		AMobaPlayerController* PC = Cast<AMobaPlayerController>(G->GetWorld()->GetFirstPlayerController()); if (!PC || !PC->PlayerCameraManager) { return; } const float Dt = G->GetWorld()->GetDeltaSeconds();
		if (!bPret)
		{
			if (G->MatchTime < 2 || UNavigationSystemV1::IsNavigationBeingBuiltOrLocked(G)) { return; } bPret = true; TArray<AMobaBati*> Tous; for (TActorIterator<AMobaBati> It(G->GetWorld()); It; ++It) { Tous.Add(*It); } Tous.Sort([](const AMobaBati& A, const AMobaBati& B) { return A.GetActorLocation().X < B.GetActorLocation().X; });
			FString A, C, Q; Mot.Split(TEXT(":"), nullptr, &Q); if (Q.Split(TEXT("/"), &A, &C)) { for (int32 i = FCString::Atoi(*A); i < Tous.Num(); i += FMath::Max(1, FCString::Atoi(*C))) { L.Add(Tous[i]); } } else { TArray<FString> M; Q.ParseIntoArray(M, TEXT("+")); for (const FString& S : M) { for (AMobaBati* B : Tous) { if (B->Nom == S) { L.Add(B); break; } } } }
		}
		if (!L.IsValidIndex(I)) { if (Fin == 0) { Fin = 1; } if ((Fin += FApp::GetDeltaTime()) > 2.5) { Fin = -1e9; UE_LOG(LogMoba, Display, TEXT("BATI TERMINE : %d batiments, cache dedans %.2f s, cache derriere %.2f s, %d fois, au pire %.2f s d'affilee"), L.Num(), TotSous, TotDer, NbCache, PireTot); FPlatformMisc::RequestExit(false); } return; }
		AMobaBati* B = L[I]; const FMobaPlanBati* P = FMobaPlanBati::De(B->Nom); const FTransform& X = B->GetActorTransform(); PC->bCamLocked = true;
		const FVector2D Po = P->Portes[0], N = FMath::Abs(Po.X) / P->Demi.X > FMath::Abs(Po.Y) / P->Demi.Y ? FVector2D(FMath::Sign(Po.X), 0) : FVector2D(0, FMath::Sign(Po.Y));
		if (K < 0)
		{
			T += Dt; FVector Y; if (T <= Dt * 1.5f) { FVector D = X.TransformPosition(FVector(Po + N * 640, 60)); if (Moba::ProjectToNav(G, D, Y, 260)) { D = Y; } G->Survie->Depose(H, D); return; } if (T < 1.2f) { return; }      // le toit d'a cote a le temps de se refermer
			K = 0; Pas.Reset(); FBox2D Gr = P->Pieces[0]; for (const FBox2D& Q : P->Pieces) { if (Q.GetArea() > Gr.GetArea()) { Gr = Q; } } TArray<FVector2D> Bu; Bu.Add(Gr.GetCenter()); Bu.Add(Po + N * 420); const float a = P->Demi.X + 170, b = P->Demi.Y + 170; Bu.Append({ FVector2D(a, b), FVector2D(-a, b), FVector2D(-a, -b), FVector2D(a, -b), FVector2D(a, b) });
			for (int32 i = 0; i < Bu.Num(); ++i) { if (Moba::ProjectToNav(G, X.TransformPosition(FVector(Bu[i], 60)), Y, i == 0 ? 330 : 160)) { Pas.Add(Y); } }
			if (FApp::CanEverRender()) { Pas.SetNum(FMath::Min(1, Pas.Num())); }      // avec images : l'entree seulement
			T = 0; Vue = 0; Ouv = 0; Seuil = Avance = -1; TOuv = Sous = Der = Pire = Suite = 0; bDans = false; bOuvert = false; if (Pas.Num()) { H->OrderMove(Pas[0]); } return;
		}
		const FVector Ici = H->GetActorLocation(); const bool bSous = B->Contient(Ici), bDer = !bSous && B->Cache(Ici, PC->PlayerCameraManager->GetCameraLocation()); T += Dt;
		if (B->Ouvert > 0 && !bOuvert) { ++Ouv; } bOuvert = B->Ouvert > 0; TOuv = B->Ouvert >= 1 ? TOuv + Dt : 0; if (bSous && !bDans) { bDans = true; if (Seuil < 0) { Seuil = B->Ouvert; Avance = TOuv; } } if (!bSous) { bDans = false; }
		if ((bSous || bDer) && B->Ouvert < 0.6f) { (bSous ? Sous : Der) += Dt; Suite += Dt; Pire = FMath::Max(Pire, Suite); if (!bAvant) { ++NbCache; } bAvant = true; } else { Suite = 0; bAvant = false; }
		if (FApp::CanEverRender() && K == 0 && Vue < 5) { static const float Dv[5] = { 330, 200, 90, 0, -140 }; const FVector2D Lo(X.InverseTransformPosition(Ici)); if (FVector2D::DotProduct(Lo - Po, N) < Dv[Vue]) { FString Out = FPaths::ProjectSavedDir(); FParse::Value(FCommandLine::Get(), TEXT("MobaOut="), Out); FScreenshotRequest::RequestScreenshot(Out / FString::Printf(TEXT("Shots/entre_%s_%d.png"), *B->Nom, Vue), true, false); UE_LOG(LogMoba, Display, TEXT("BATI vue %s %d, ouvert %.2f"), *B->Nom, Vue, B->Ouvert); ++Vue; } }
		if (FVector::Dist2D(Ici, Pas[K]) < 75 || T > 12) { T = 0; if (Pas.IsValidIndex(++K)) { H->OrderMove(Pas[K]); return; } TotSous += Sous; TotDer += Der; PireTot = FMath::Max(PireTot, Pire); UE_LOG(LogMoba, Display, TEXT("BATI entre %s : au seuil ouvert a %.2f (fini depuis %.2f s), cache %.2f s dedans et %.2f s derriere, au pire %.2f s, %d ouvertures"), *B->Nom, Seuil, Avance, Sous, Der, Pire, Ouv); K = -1; T = 0; ++I; }
	}
}

void MobaVisiteBatis(AMobaGameMode* G)
{
	static FTour V; static const bool bVisite = FParse::Value(FCommandLine::Get(), TEXT("MobaVisiteBati="), V.Mot, false); AMobaHero* H = G->PlayerHero; if (!bVisite || !H || !G->Survie || !G->IsPlaying()) { return; }
	if (V.Mot == TEXT("compte")) { Compte(G); return; }
	for (AMobaHero* O : G->Heroes) { if (O && O != H) { O->bBot = false; } } H->HP = H->Stats.HP; H->ProtegeT = 1; const float Dt = V.bPhoto ? FApp::GetDeltaTime() : G->GetWorld()->GetDeltaSeconds();
	if (V.Mot.StartsWith(TEXT("entre"))) { Entre(G, H, V.Mot); return; }
	if (!V.bPret)
	{
		if (G->MatchTime < 2 || UNavigationSystemV1::IsNavigationBeingBuiltOrLocked(G)) { return; } V.bPret = true; FParse::Value(FCommandLine::Get(), TEXT("MobaVisiteD="), V.D); TArray<AMobaBati*> Tous; for (TActorIterator<AMobaBati> It(G->GetWorld()); It; ++It) { Tous.Add(*It); }
		Tous.Sort([](const AMobaBati& A, const AMobaBati& B) { return A.GetActorLocation().X < B.GetActorLocation().X; }); UE_LOG(LogMoba, Display, TEXT("BATI %d batiments dans la carte"), Tous.Num());
		FString A, C; V.bPhoto = !V.Mot.StartsWith(TEXT("marche"));
		if (!V.bPhoto) { int32 a = 0, n = 1; if (V.Mot.Split(TEXT(":"), nullptr, &C) && C.Split(TEXT("/"), &A, &C)) { a = FCString::Atoi(*A); n = FMath::Max(1, FCString::Atoi(*C)); } for (int32 i = a; i < Tous.Num(); i += n) { V.L.Add(Tous[i]); } }
		else { TArray<FString> M; V.Mot.ParseIntoArray(M, TEXT("+")); for (FString& S : M) { int32 Rang = 1; if (S.Split(TEXT(":"), &A, &C)) { S = A; Rang = FCString::Atoi(*C); } for (AMobaBati* B : Tous) { if (B->Nom == S && --Rang == 0) { V.L.Add(B); } } } }
	}
	if (!V.L.IsValidIndex(V.I)) { if (V.Fin == 0) { V.Fin = 1; UE_LOG(LogMoba, Display, TEXT("BATI TERMINE : %d batiments, %d chemins, %d marches reussies, %d rates, %d instants dans un mur, %d perche"), V.L.Num(), V.Chemins, V.Faits, V.Rates, V.Dedans, V.Perche); FPlatformMisc::RequestExit(false); } return; }
	AMobaBati* B = V.L[V.I]; const FMobaPlanBati* P = FMobaPlanBati::De(B->Nom); TArray<FVector> Rue, Buts; Etapes(B, Rue, Buts); V.T += Dt; const FTransform& T = B->GetActorTransform();
	if (V.bPhoto)
	{
		const int32 K = FMath::FloorToInt(V.T / V.D); FString Out = FPaths::ProjectSavedDir(); FParse::Value(FCommandLine::Get(), TEXT("MobaOut="), Out);
		if (K != V.K && K < 2) { V.K = K; V.bVu = false; FBox2D Gr = P->Pieces[0]; for (const FBox2D& Q : P->Pieces) { if (Q.GetArea() > Gr.GetArea()) { Gr = Q; } } const FVector Ou = K == 0 ? T.TransformPosition(FVector(P->Portes[0].X + 420, P->Portes[0].Y, 0)) : T.TransformPosition(FVector(Gr.GetCenter() + FVector2D(0, 110), 0)); G->Survie->Depose(H, Ou); H->SetActorRotation(FRotator(0, 90, 0)); }
		if (AMobaPlayerController* PC = Cast<AMobaPlayerController>(G->GetWorld()->GetFirstPlayerController())) { PC->bCamLocked = false; PC->LookAt(V.K == 0 ? FMath::Lerp(H->GetActorLocation(), B->GetActorLocation(), 0.6f) : FMath::Lerp(H->GetActorLocation(), B->GetActorLocation(), 0.7f)); }
		static int32 Mi = -1; if (V.K == 1 && Mi != V.I && B->Ouvert > 0.3f) { Mi = V.I; FScreenshotRequest::RequestScreenshot(Out / FString::Printf(TEXT("Shots/bati_%s_t.png"), *B->Nom), true, false); }
		if (!V.bVu && V.T > (V.K + 1) * V.D - 0.35f) { V.bVu = true; FScreenshotRequest::RequestScreenshot(Out / FString::Printf(TEXT("Shots/bati_%s_%d.png"), *B->Nom, V.K), true, false); UE_LOG(LogMoba, Display, TEXT("BATI photo %s %d, ouvert %.2f"), *B->Nom, V.K, B->Ouvert); }
		if (V.T >= 2 * V.D) { V.T = 0; V.K = -1; ++V.I; } return;
	}
	// --- La marche
	const FVector2D L(T.InverseTransformPosition(H->GetActorLocation()));
	auto Dans = [P](const FVector2D& Q, float M) { for (const FMobaPlanBati::FBloc& K : P->Blocs) { const FVector2D R = (Q - K.P).GetRotated(-K.A); if (FMath::Abs(R.X) < K.E.X - M && FMath::Abs(R.Y) < K.E.Y - M) { return true; } } return false; };
	if (V.K < 0)
	{
		V.K = 0; V.Pas.Reset(); int32 Nu = 0; float Lg = 0; G->Survie->Depose(H, Rue[0]);
		for (const FVector& X : Rue) { V.Pas.Add(X); } for (int32 i = 0; i < Buts.Num(); ++i) { V.Pas.Add(Buts[i]); }
		// Le plan des chemins d'abord : de la rue a chaque but
		for (int32 i = V.Pas.Num() - 1; i >= 0; --i)
		{
			FVector X, Y; const bool bCaisse = i >= Rue.Num() && i < Rue.Num() + P->Caisses.Num(); const float Tol = bCaisse || i < Rue.Num() ? 130 : 330;
			const bool bN = Moba::ProjectToNav(G, V.Pas[i], X, Tol) && Moba::ProjectToNav(G, Rue[0], Y, 200); UNavigationPath* C = bN ? UNavigationSystemV1::FindPathToLocationSynchronously(G, Y, X, H) : nullptr;
			if (i == 0 && bN) { V.Pas[i] = X; continue; }
			if (C && C->IsValid() && !C->IsPartial() && FVector::Dist2D(C->PathPoints.Last(), X) < 60) { ++V.Chemins; Lg += C->GetPathLength(); V.Pas[i] = X; } else { ++Nu; ++V.Rates; UE_LOG(LogMoba, Error, TEXT("BATI %s en %s : pas de chemin vers %s %d (%.0f, %.0f)%s"), *B->Nom, *B->GetActorLocation().ToCompactString(), i < Rue.Num() ? TEXT("la porte") : (bCaisse ? TEXT("la caisse") : TEXT("la piece")), i, T.InverseTransformPosition(V.Pas[i]).X, T.InverseTransformPosition(V.Pas[i]).Y, bN ? TEXT("") : TEXT(", hors du sol")); V.Pas.RemoveAt(i); }
		}
		UE_LOG(LogMoba, Display, TEXT("BATI %d/%d %s : %d buts, %d sans chemin, %.0f cm de chemins"), V.I + 1, V.L.Num(), *B->Nom, V.Pas.Num(), Nu, Lg); V.T = 0; if (V.Pas.Num()) { H->OrderMove(V.Pas[0]); } return;
	}
	if (B->Contient(H->GetActorLocation())) { if (Dans(L, 2)) { ++V.Dedans; if (V.Dedans < 12) { UE_LOG(LogMoba, Warning, TEXT("BATI %s : dans un mur en (%.0f, %.0f)"), *B->Nom, L.X, L.Y); } } if (H->FeetZ() - B->GetActorLocation().Z > 14) { ++V.Perche; if (V.Perche < 12) { UE_LOG(LogMoba, Warning, TEXT("BATI %s : perche a %.0f en (%.0f, %.0f)"), *B->Nom, H->FeetZ() - B->GetActorLocation().Z, L.X, L.Y); } } }
	if (V.Pas.IsValidIndex(V.K))
	{
		const float D = FVector::Dist2D(H->GetActorLocation(), V.Pas[V.K]); const bool bOk = D < 75, bTard = V.T > 14; if (!bOk && !bTard) { return; }
		if (bOk) { ++V.Faits; } else { ++V.Rates; const FVector Q = T.InverseTransformPosition(V.Pas[V.K]); UE_LOG(LogMoba, Error, TEXT("BATI %s : le champion n'arrive pas en (%.0f, %.0f), reste a %.0f, bloque en (%.0f, %.0f)"), *B->Nom, Q.X, Q.Y, D, L.X, L.Y); G->Survie->Depose(H, V.Pas[V.K]); }
		V.T = 0; if (V.Pas.IsValidIndex(++V.K)) { H->OrderMove(V.Pas[V.K]); return; }
	}
	V.K = -1; V.T = 0; ++V.I;
}