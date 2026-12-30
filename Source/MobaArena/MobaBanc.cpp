// Banc d'essai : une seule partie, une scene toujours la meme, et beaucoup de reglages essayes l'un apres l'autre.
//   -MobaBanc=fichier      une ligne par cas : nom | reglage valeur ; reglage valeur ... [| photo]
//   -MobaBancT=12          secondes de partie avant de commencer          -MobaBancVif      la partie continue (sinon le temps s'arrete, tout le reste tourne)
// Ordres en plus des reglages du moteur : vue 0.3 0.7 (camera, en part de la carte) ; pres -400 0 (camera, a partir du champion) ; va 9000 0 (le champion, a partir du depart) ; jour 0.5 (Terres : 0 minuit, 0.5 midi) ; vitesse 1 (celle du temps : avec -MobaSpeed=8 et -MobaBancT=900, la partie arrive vite a sa quinzieme minute, puis se mesure a vitesse normale) ; qualite 2 (le niveau de qualite, dans la meme scene) ; recul 2500 (distance de la camera) ; glisse 350 0 (la vue avance a cette vitesse pendant la mesure et la photo) ; matiere avant (les matieres rangees dans Content/Moba/Avant remplacent les actuelles) ; galerie 3 (la page 3 des modeles nommes dans -MobaGalerie=fichier, poses sur un plancher au-dessus du champion, ou a ses pieds avec galerie 3 0 ; survol 1 (toutes les unites avec le lisere du curseur) ; leurs cadres a l'ecran vont dans le journal) ; echange MI_Buisson M_Plant (toutes les matieres dont le nom commence ainsi sont remplacees, sans retour) ; clic 1 (le champion, sans robot, recoit des ordres de marche : on compte les images avant son premier pas ; avec -MobaBancVif, seul ou en ligne) ; suit 1 (tout ce qui marche a l'ecran avance-t-il d'un pas regulier ?) ; course 0.7 (toutes les 0,7 seconde, un ordre de marche au hasard) ; chasse 0.7 (de meme, mais en attaquant) ; clavier 0.7 (de meme, avec les touches de direction : quatorze ordres par seconde, puis on lache)
//   -MobaBancPause=0.8     attente apres chaque changement                -MobaBancDuree=1.4  duree de chaque mesure
// Le profil (banc.csv, a cote des captures) porte un repere au debut et a la fin de chaque mesure : Scripts\banc.py en fait un tableau.
#include "CoreMinimal.h"
#if !UE_BUILD_SHIPPING && CSV_PROFILER
#include "MobaArena.h"
#include "MobaCartes.h"
#include "MobaEnLigne.h"
#include "MobaGameMode.h"
#include "MobaHero.h"
#include "MobaMarche.h"
#include "MobaMonde.h"
#include "MobaPlayerController.h"
#include "MobaReglages.h"
#include "MobaTerres.h"
#include "MobaPrevu.h"
#include "MobaVision.h"
#include "Components/MeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/Engine.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/World.h"
#include "GameFramework/WorldSettings.h"
#include "HAL/IConsoleManager.h"
#include "Materials/Material.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Misc/App.h"
#include "Misc/CommandLine.h"
#include "Misc/CoreDelegates.h"
#include "Misc/FileHelper.h"
#include "Misc/PackageName.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "ProfilingDebugging/CsvProfiler.h"
#include "UObject/UObjectIterator.h"
#include "UnrealClient.h"

namespace
{
	struct FCas { FString Nom; TArray<TPair<FString, FString>> V; bool bPhoto = false; };
	struct FBanc
	{
		TArray<FCas> Cas; TMap<FString, FString> Avant; FString Sortie; float Debut = 12, Pause = 0.8f, Duree = 1.4f; bool bVif = false; int32 I = -1, Etat = 0, Images = 0; double T = 0; FVector Glisse = FVector::ZeroVector; TSharedFuture<FString> Fin;
		bool bClic = false, bRobot = false; uint64 ClicA = 0; double ClicT = 0, Arret = 0; float Tour = 0; FVector ClicDe = FVector::ZeroVector; TArray<int32> Imgs; TArray<double> Ms;
		struct FTrace { FVector P = FVector::ZeroVector; float S0 = -1, S1 = -1; uint64 Img = 0; }; TMap<TWeakObjectPtr<AMobaUnit>, FTrace> Traces; int64 NbPas = 0, Arrets = 0, Bonds = 0; double Acoups = 0; bool bSuit = false; int32 RecuesA = 0;
		int64 MesPas = 0, MesArrets = 0, MesBonds = 0; double MesAcoups = 0, CourseT = 0; float Course = 0, Chasse = 0; FRandomStream Des{ 11 }; FVector2D Cap = FVector2D::ZeroVector; double CapT = 0;

		bool Ordre(UWorld* W, const FString& N, const FString& V)
		{
			AMobaGameMode* G = W ? W->GetAuthGameMode<AMobaGameMode>() : nullptr; AMobaPlayerController* PC = W ? Cast<AMobaPlayerController>(W->GetFirstPlayerController()) : nullptr; if (!G || !PC || !PC->Hero) { return false; }
			TArray<FString> Q; V.ParseIntoArrayWS(Q); auto X = [&Q](int32 i) { return Q.IsValidIndex(i) ? FCString::Atof(*Q[i]) : 0.f; }; const FMobaCarte& Ca = Moba::Carte(); static FVector Depart = PC->Hero->GetActorLocation();
			if (N == TEXT("vue")) { PC->bCamLocked = false; PC->LookAt(FVector(FMath::Lerp(Ca.CamMin.X, Ca.CamMax.X, X(0)), FMath::Lerp(Ca.CamMin.Y, Ca.CamMax.Y, X(1)), 0)); return true; }
			if (N == TEXT("pres")) { PC->bCamLocked = false; PC->LookAt(PC->Hero->GetActorLocation() + FVector(X(0), X(1), 0)); return true; }
			if (N == TEXT("va")) { FVector P = Depart + FVector(X(0), X(1), 0); if (FMobaMonde* M = Moba::Monde()) { M->Proche(P, 2500, true, P); P.Z = M->Sol(P) + 100; } PC->Hero->SetActorLocation(P); PC->bCamLocked = true; PC->LookAt(P); return true; }
			if (N == TEXT("jour")) { if (FMobaMonde* M = Moba::Monde()) { const double J = X(0); M->Heure = (J - 0.27 + (J < 0.275 ? 1 : 0)) * AMobaTerres::DureeJour; } return true; }
			if (N == TEXT("recul")) { if (AMobaCameraPawn* C = Cast<AMobaCameraPawn>(PC->GetPawn())) { C->SetView(C->WantPitch, X(0), 0, true); } return true; }
			if (N == TEXT("glisse")) { PC->bCamLocked = false; Glisse = FVector(X(0), X(1), 0); return true; }
			if (N == TEXT("clic")) { bClic = X(0) > 0; bRobot = PC->Hero->bBot; PC->Hero->bBot = false; ClicA = 0; ClicT = FPlatformTime::Seconds() + 0.3; Imgs.Reset(); Ms.Reset(); return true; }
			if (N == TEXT("suit")) { bSuit = X(0) > 0; Traces.Reset(); NbPas = Arrets = Bonds = MesPas = MesArrets = MesBonds = 0; Acoups = MesAcoups = 0; return true; }
			if (N == TEXT("course") || N == TEXT("chasse") || N == TEXT("clavier") || N == TEXT("voyage")) { Course = X(0); Chasse = N == TEXT("chasse") ? 1.f : (N == TEXT("clavier") ? 2.f : (N == TEXT("voyage") ? -1.f : 0.f)); CourseT = CapT = 0; PC->Hero->bBot = false; return true; }
			if (N == TEXT("vitesse")) { G->AutoSpeed = FMath::Max(0.05f, X(0)); W->GetWorldSettings()->SetTimeDilation(G->AutoSpeed); return true; }
			if (N == TEXT("qualite")) { MobaOpt::Met(EOpt::Qualite, FMath::Clamp(X(0), 0.f, 4.f)); MobaOpt::Applique(PC, EOpt::Qualite); return true; }
			if (N == TEXT("survol")) { for (AMobaUnit* U : G->Units) { if (IsValid(U) && !U->bDead) { U->Contour(X(0) > 0 ? (U->Team == EMobaTeam::Blue ? 4 : 3) : 0); } } if (G->Vision) { G->Vision->Survol(X(0) > 0); } return true; }
			if (N == TEXT("matiere")) { Matieres(W, V); return true; }
			if (N == TEXT("galerie")) { Galerie(W, PC, (int32)X(0), Q.Num() > 1 ? X(1) : 1300.0); return true; }
			if (N == TEXT("echange")) { UMaterialInterface* A = Q.Num() > 1 ? Moba::Material(Q[1]) : nullptr; int32 Nb = 0; if (A) { for (TObjectIterator<UMeshComponent> It; It; ++It) { if (It->GetWorld() != W) { continue; } for (int32 i = 0; i < It->GetNumMaterials(); ++i) { const UMaterialInterface* M = It->GetMaterial(i); if (M && M->GetName().StartsWith(Q[0])) { It->SetMaterial(i, A); ++Nb; } } } } UE_LOG(LogMoba, Display, TEXT("BANC echange %s : %d"), *V, Nb); return true; }
			return false;
		}
		/** Chaque unite visible qui marche : sa vitesse d'une image a l'autre. Un pas deux fois trop court ou trop long se voit. */
		void Suit(AMobaGameMode* G)
		{
			const double Dt = FApp::GetDeltaTime(); if (!G || Dt <= 0) { return; }
			for (AMobaUnit* U : G->Units)
			{
				if (!IsValid(U) || U->bDead || U->IsStructure() || !U->Montre()) { continue; } FTrace& Tr = Traces.FindOrAdd(U); const FVector P = U->GetActorLocation(); const float S = Tr.Img + 1 == GFrameCounter ? (float)(FVector::Dist2D(P, Tr.P) / Dt) : -1.f;
				if (S > 100 && S < 1200 && Tr.S0 > 100 && Tr.S1 >= 0) { const float M = (Tr.S0 + S) * 0.5f; if (FMath::Abs(S - Tr.S0) < M * 0.35f) { const float Ec = FMath::Min(1.f, FMath::Abs(Tr.S1 - M) / M); ++NbPas; Acoups += Ec; Arrets += Tr.S1 < M * 0.2f; Bonds += Tr.S1 > M * 1.8f; if (U == G->PlayerHero) { ++MesPas; MesAcoups += Ec; MesArrets += Tr.S1 < M * 0.2f; MesBonds += Tr.S1 > M * 1.8f; } } }
				Tr.S0 = Tr.S1; Tr.S1 = S; Tr.P = P; Tr.Img = GFrameCounter;
			}
		}
		// matiere avant : chaque matiere dont une ancienne version attend dans /Game/Moba/Avant prend sa place (a l'essai seulement) ; matiere apres : retour
		static void Matieres(UWorld* W, const FString& V)
		{
			static TMap<TWeakObjectPtr<UMeshComponent>, TArray<TPair<int32, TWeakObjectPtr<UMaterialInterface>>>> Notes; int32 Nb = 0;
			for (auto& X : Notes) { if (UMeshComponent* C = X.Key.Get()) { for (auto& Y : X.Value) { C->SetMaterial(Y.Key, Y.Value.Get()); } } } Notes.Reset(); if (V != TEXT("avant")) { return; }
			for (TObjectIterator<UMeshComponent> It; It; ++It)
			{
				if (It->GetWorld() != W) { continue; }
				for (int32 i = 0; i < It->GetNumMaterials(); ++i)
				{
					UMaterialInterface* M = It->GetMaterial(i); UMaterial* B = M ? M->GetMaterial() : nullptr; if (!B) { continue; } const FString F = B->GetName(); if (!FPackageName::DoesPackageExist(TEXT("/Game/Moba/Avant/") + F)) { continue; }
					UMaterialInterface* A = LoadObject<UMaterialInterface>(nullptr, *(TEXT("/Game/Moba/Avant/") + F + TEXT(".") + F)); if (!A) { continue; }
					if (UMaterialInstance* I = Cast<UMaterialInstance>(M)) { UMaterialInstanceDynamic* D = UMaterialInstanceDynamic::Create(A, W); D->CopyInterpParameters(I); D->AddToRoot(); A = D; }
					Notes.FindOrAdd(*It).Emplace(i, M); It->SetMaterial(i, A); ++Nb;
				}
			}
			UE_LOG(LogMoba, Display, TEXT("BANC matieres d'avant : %d"), Nb);
		}
		// galerie : tous les modeles, ranges par taille, comme on les voit en jeu ; sert a comparer deux facons de les dessiner
		struct FPose { TWeakObjectPtr<AStaticMeshActor> A; FString Nom; }; static TArray<FPose>& Poses() { static TArray<FPose> P; return P; }
		static AStaticMeshActor* Dresse(UWorld* W, UStaticMesh* S, const FVector& P, const FVector& K) { AStaticMeshActor* A = W->SpawnActor<AStaticMeshActor>(P, FRotator::ZeroRotator); if (A) { UStaticMeshComponent* C = A->GetStaticMeshComponent(); C->SetMobility(EComponentMobility::Movable); C->SetStaticMesh(S); C->SetCollisionEnabled(ECollisionEnabled::NoCollision); C->SetCanEverAffectNavigation(false); A->SetActorScale3D(K); } return A; }
		static void Galerie(UWorld* W, AMobaPlayerController* PC, int32 Page, double Etage)
		{
			struct FPiece { FString Nom; UStaticMesh* S; double L, H, U, V; }; static TArray<TArray<FPiece>> Pages; constexpr double Large = 2100, Haut = 1150;
			for (FPose& X : Poses()) { if (X.A.IsValid()) { X.A->Destroy(); } } Poses().Reset();
			if (!Pages.Num())
			{
				FString F, Tout; TArray<FString> Li; TArray<FPiece> P; if (FParse::Value(FCommandLine::Get(), TEXT("MobaGalerie="), F) && FFileHelper::LoadFileToString(Tout, *F)) { Tout.ParseIntoArrayLines(Li); }
				for (FString& N : Li) { N.TrimStartAndEndInline(); if (UStaticMesh* S = Moba::Mesh(N)) { S->AddToRoot(); const FVector T = S->GetBoundingBox().GetSize(); const double M = FMath::Max(T.X, T.Y); P.Add({ N, S, M + 40, M + T.Z * 0.6 + 40, 0, 0 }); } }
				P.Sort([](const FPiece& A, const FPiece& B) { return A.H > B.H; }); double X = 0, Y = 0, Rang = 0; int32 De = 0; auto Centre = [&]() { if (Pages.Num()) { for (int32 i = De; i < Pages.Last().Num(); ++i) { Pages.Last()[i].U += (Large - X) / 2; } } }; auto Finit = [&]() { if (Pages.Num()) { for (FPiece& Z : Pages.Last()) { Z.V += (Haut - Y - Rang) / 2; } } };
				for (FPiece& Q : P) { if (X > 0 && X + Q.L > Large) { Centre(); De = Pages.Last().Num(); Y += Rang; X = Rang = 0; } if (!Pages.Num() || (Y > 0 && Y + Q.H > Haut)) { Finit(); Pages.AddDefaulted(); X = Y = Rang = 0; De = 0; } Q.U = X + Q.L / 2 - Large / 2; Q.V = Y + Q.L / 2 - Haut / 2; X += Q.L; Rang = FMath::Max(Rang, Q.H); Pages.Last().Add(Q); }
				Centre(); Finit(); UE_LOG(LogMoba, Display, TEXT("GALERIE : %d modeles, %d pages"), P.Num(), Pages.Num());
			}
			if (!Pages.IsValidIndex(Page)) { return; } const FVector Ici = PC->Hero->GetActorLocation(), O(Ici.X, Ici.Y, Etage > 0 ? Etage : Ici.Z - PC->Hero->GetSimpleCollisionHalfHeight()); const FRotator R(0, PC->PlayerCameraManager->GetCameraRotation().Yaw, 0);
			PC->bCamLocked = false; if (AMobaCameraPawn* C = Cast<AMobaCameraPawn>(PC->GetPawn())) { C->SetView(-56, 2500, Etage > 0 ? Etage : 0, true); } PC->LookAt(O);
			if (UStaticMesh* Sol = Etage <= 0 ? nullptr : LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Plane.Plane"))) { Poses().Add({ Dresse(W, Sol, O, FVector(60)), TEXT("plancher") }); }
			for (const FPiece& Q : Pages[Page]) { const FBox B = Q.S->GetBoundingBox(); const FVector M = B.GetCenter(); Poses().Add({ Dresse(W, Q.S, O + R.RotateVector(FVector(Q.V, Q.U, 0)) - FVector(M.X, M.Y, B.Min.Z), FVector::OneVector), Q.Nom }); }
		}
		static void Cadres(APlayerController* PC, const FString& Cas)
		{
			for (const FPose& X : Poses())
			{
				if (!PC || !X.A.IsValid() || X.Nom == TEXT("plancher")) { continue; } const FBox B = X.A->GetStaticMeshComponent()->Bounds.GetBox(); FBox2D R(ForceInit); FVector2D S;
				for (int32 k = 0; k < 8; ++k) { if (PC->ProjectWorldLocationToScreen(FVector(k & 1 ? B.Max.X : B.Min.X, k & 2 ? B.Max.Y : B.Min.Y, k & 4 ? B.Max.Z : B.Min.Z), S)) { R += S; } } UE_LOG(LogMoba, Display, TEXT("GALERIE %s %s %d %d %d %d"), *Cas, *X.Nom, (int32)R.Min.X, (int32)R.Min.Y, (int32)R.Max.X, (int32)R.Max.Y);
			}
		}
		// clic : l'ordre arrive au debut du calcul de l'image, comme un vrai clic ; a la fin de chaque image, on regarde si le champion a bouge
		void Clique(UWorld* W)
		{
			AMobaPlayerController* PC = W ? Cast<AMobaPlayerController>(W->GetFirstPlayerController()) : nullptr; AMobaHero* H = PC ? PC->Hero.Get() : nullptr; if (!H || H->bDead || ClicA || FPlatformTime::Seconds() < ClicT) { return; }
			Tour += 137; ClicDe = H->GetActorLocation(); ClicA = GFrameCounter; ClicT = FPlatformTime::Seconds(); PC->OrdreCarte(ClicDe + FRotator(0, Tour, 0).Vector() * 260);
		}
		// course, chasse : des ordres au hasard, comme quelqu'un qui joue vite
		void Court(UWorld* W)
		{
			AMobaPlayerController* PC = W ? Cast<AMobaPlayerController>(W->GetFirstPlayerController()) : nullptr; AMobaHero* H = PC ? PC->Hero.Get() : nullptr; const double Ici = FPlatformTime::Seconds(); if (!H || H->bDead || Ici < CourseT) { return; }
			if (Chasse > 1)      // comme AMobaPlayerController::Clavier
			{
				CourseT = Ici + 0.07; if (Ici >= CapT) { CapT = Ici + Course * Des.FRandRange(0.6f, 1.4f); const int32 K = Des.RandRange(0, 9); Cap = K > 7 ? FVector2D::ZeroVector : FVector2D(FMath::Cos(K * UE_PI / 4), FMath::Sin(K * UE_PI / 4)); if (K > 7) { H->OrderStop(); } }
				FVector N; if (!Cap.IsZero() && Moba::ProjectToNav(H, H->Ground() + FVector(Cap * 280, 0), N, 260)) { H->CancelRecall(); H->OrderMove(N); } return;
			}
			CourseT = Ici + Course * Des.FRandRange(0.6f, 1.4f);
			if (Chasse < 0)      // voyage : de longs trajets d'un bout a l'autre de la carte, murs et pentes compris
			{
				const FMobaCarte& C = Moba::Carte(); FVector N; if (Moba::ProjectToNav(H, FVector(Des.FRandRange(C.CamMin.X, C.CamMax.X), Des.FRandRange(C.CamMin.Y, C.CamMax.Y), 0), N, 1500)) { H->CancelRecall(); H->OrderMove(N); } return;
			}
			const FMobaCarte& Ca = Moba::Carte(); const FVector Milieu((Ca.CamMin + Ca.CamMax) * 0.5, 0), P = H->GetActorLocation(); FVector D = FRotator(0, Des.FRandRange(-180.f, 180.f), 0).Vector() * Des.FRandRange(300.f, 900.f); if (!Moba::Monde() && FVector::DistSquared2D(P + D, Milieu) > FVector::DistSquared2D(P, Milieu)) { D = -D; }
			FVector N; if (!Moba::ProjectToNav(H, P + D, N, 1500)) { return; } H->CancelRecall(); if (Chasse > 0 && Des.FRand() < 0.6f) { H->OrderAttackMove(N); } else { H->OrderMove(N); }
		}
		void Bouge(UWorld* W)
		{
			AMobaPlayerController* PC = W ? Cast<AMobaPlayerController>(W->GetFirstPlayerController()) : nullptr; AMobaHero* H = PC ? PC->Hero.Get() : nullptr; if (!H || !ClicA) { return; } const double Ici = FPlatformTime::Seconds(), D = Ici - ClicT;
			if (FVector::Dist2D(H->GetActorLocation(), ClicDe) > 0.02) { Imgs.Add((int32)(GFrameCounter - ClicA) + 1); Ms.Add(D * 1000); ClicA = 0; ClicT = Ici + (Moba::GMiroir ? 0.75 : 0.28); Arret = Ici + 0.1; } else if (D > (Moba::GMiroir ? 1.5 : 0.6)) { ClicA = 0; ClicT = Ici + 0.1; }
		}
		void Regle(UWorld* W, const FString& Nom, const FString& Val, bool bNote)
		{
			if (Ordre(W, Nom, Val)) { return; }
			if (IConsoleVariable* C = IConsoleManager::Get().FindConsoleVariable(*Nom)) { if (bNote && !Avant.Contains(Nom)) { Avant.Add(Nom, C->GetString()); } C->Set(*Val, ECVF_SetByConsole); }
			else if (GEngine) { GEngine->Exec(W, *(Nom + TEXT(" ") + Val)); }
		}
		void Pose(UWorld* W)
		{
			bClic = bSuit = false; Course = 0; Glisse = FVector::ZeroVector; for (const TPair<FString, FString>& A : Avant) { Regle(W, A.Key, A.Value, false); } Avant.Reset();
			for (const TPair<FString, FString>& V : Cas[I].V) { Regle(W, V.Key, V.Value, true); }
		}
		void Image()
		{
			UWorld* W = GWorld; AMobaGameMode* G = W ? W->GetAuthGameMode<AMobaGameMode>() : nullptr; const double Ici = FPlatformTime::Seconds();
			if (!Glisse.IsZero() && W) { if (APlayerController* PC = W->GetFirstPlayerController()) { if (APawn* P = PC->GetPawn()) { P->AddActorWorldOffset(Glisse * FMath::Min(FApp::GetDeltaTime(), 0.05)); } } }
			switch (Etat)
			{
			case 0:
				if (!G || !G->IsPlaying() || G->MatchTime < Debut) { return; }
				if (!bVif) { W->GetWorldSettings()->MinGlobalTimeDilation = 0.00001f; W->GetWorldSettings()->SetTimeDilation(0.0002f); }
				FCsvProfiler::Get()->BeginCapture(-1, Sortie, TEXT("banc.csv")); Etat = 1; T = Ici; break;
			case 1:
				if (Ici - T < 1) { return; } if (++I >= Cas.Num()) { I = -1; Etat = 5; return; }
				Pose(W); T = Ici; Etat = 2; break;
			case 2:
				if (Ici - T < Pause) { return; } CSV_EVENT_GLOBAL(TEXT("BANC_A %s"), *Cas[I].Nom); T = Ici; Images = 0; Etat = 3; if (const UMobaEnLigne* E = UMobaEnLigne::Get(W)) { RecuesA = E->Reflet.Recues; } FMobaPrevu::Mesures = FMobaPrevu::Recales = 0; FMobaPrevu::Somme = 0; FMobaPrevu::Pire = 0; break;
			case 3:
				CSV_CUSTOM_STAT_GLOBAL(MobaDelai, MobaOpt::Delai(), ECsvCustomStatOp::Set);
				if (bSuit) { Suit(G); } if (bClic) { Bouge(W); if (Arret > 0 && Ici > Arret) { Arret = 0; if (AMobaPlayerController* PC = Cast<AMobaPlayerController>(W->GetFirstPlayerController()); PC && PC->Hero) { PC->Hero->OrderStop(); } } }
				++Images; if (Ici - T < Duree) { return; } CSV_EVENT_GLOBAL(TEXT("BANC_Z %s"), *Cas[I].Nom);
				UE_LOG(LogMoba, Display, TEXT("BANC %s : %.1f images par seconde"), *Cas[I].Nom, Images / (Ici - T));
				if (NbPas) { UE_LOG(LogMoba, Display, TEXT("BANC SUIVI %s : %lld pas, ecart moyen a la vitesse %.1f %%, sur 1000 pas %.1f arrets et %.1f bonds"), *Cas[I].Nom, NbPas, Acoups * 100 / NbPas, Arrets * 1000. / NbPas, Bonds * 1000. / NbPas); NbPas = 0; }
				if (MesPas) { UE_LOG(LogMoba, Display, TEXT("BANC MOI %s : %lld pas de mon champion, ecart moyen a la vitesse %.1f %%, sur 1000 pas %.1f arrets et %.1f bonds"), *Cas[I].Nom, MesPas, MesAcoups * 100 / MesPas, MesArrets * 1000. / MesPas, MesBonds * 1000. / MesPas); MesPas = 0; }
				if (FMobaPrevu::Mesures) { UE_LOG(LogMoba, Display, TEXT("BANC PREVU %s : %d nouvelles du serveur, ecart moyen %.1f cm, pire %.0f cm, %d remises en place, %.0f ms d'avance"), *Cas[I].Nom, FMobaPrevu::Mesures, FMobaPrevu::Somme / FMobaPrevu::Mesures, FMobaPrevu::Pire, FMobaPrevu::Recales, FMobaPrevu::Avance * 1000); }
				if (const UMobaEnLigne* E = UMobaEnLigne::Get(W); E && Moba::GMiroir) { UE_LOG(LogMoba, Display, TEXT("BANC EN LIGNE %s : %.1f images du serveur par seconde, jouees avec %.0f ms de retard, ping %.0f ms"), *Cas[I].Nom, (E->Reflet.Recues - RecuesA) / (Ici - T), E->Reflet.Retard(), E->Ping()); }
				if (Imgs.Num()) { double Mo = 0, Du = 0; int32 Mi = 99, Ma = 0; for (int32 i = 0; i < Imgs.Num(); ++i) { Mo += Imgs[i]; Du += Ms[i]; Mi = FMath::Min(Mi, Imgs[i]); Ma = FMath::Max(Ma, Imgs[i]); } UE_LOG(LogMoba, Display, TEXT("BANC CLIC %s : %d ordres, premier pas visible a l'image %.2f en moyenne (de %d a %d), %.1f ms apres l'ordre"), *Cas[I].Nom, Imgs.Num(), Mo / Imgs.Num(), Mi, Ma, Du / Imgs.Num()); Imgs.Reset(); }
				if (Cas[I].bPhoto) { Cadres(W->GetFirstPlayerController(), Cas[I].Nom); FScreenshotRequest::RequestScreenshot(Sortie / TEXT("Shots") / (Cas[I].Nom + TEXT(".png")), true, false); }
				T = Ici; Etat = 4; break;
			case 4:
				if (Ici - T < (Cas[I].bPhoto ? 0.6 : 0.02)) { return; } T = Ici - 1; Etat = 1; break;
			case 5:
				Fin = FCsvProfiler::Get()->EndCapture(); T = Ici; Etat = 6; break;
			case 6:
				if (!Fin.IsReady() && Ici - T < 40) { return; } UE_LOG(LogMoba, Display, TEXT("%s"), *FMobaSol::Ici().Bilan()); UE_LOG(LogMoba, Display, TEXT("BANC FINI : %s"), Fin.IsReady() ? *Fin.Get() : TEXT("profil jamais ecrit")); Etat = 7; FPlatformMisc::RequestExit(false); break;
			default: break;
			}
		}
		static void Ouvre()
		{
			const TCHAR* L = FCommandLine::Get(); FString F, Tout; if (!FParse::Value(L, TEXT("MobaBanc="), F) || !FFileHelper::LoadFileToString(Tout, *F)) { return; }
			static FBanc B; FParse::Value(L, TEXT("MobaOut="), B.Sortie); FParse::Value(L, TEXT("MobaBancT="), B.Debut); FParse::Value(L, TEXT("MobaBancPause="), B.Pause); FParse::Value(L, TEXT("MobaBancDuree="), B.Duree); B.bVif = FParse::Param(L, TEXT("MobaBancVif"));
			TArray<FString> Li; Tout.ParseIntoArrayLines(Li);
			for (const FString& S : Li)
			{
				TArray<FString> P; S.ParseIntoArray(P, TEXT("|"), false); FCas C; C.Nom = P[0].TrimStartAndEnd(); if (C.Nom.IsEmpty() || C.Nom.StartsWith(TEXT("#"))) { continue; }
				if (P.Num() > 1) { TArray<FString> R; P[1].ParseIntoArray(R, TEXT(";")); for (FString& X : R) { X.TrimStartAndEndInline(); FString N, V; if (X.Split(TEXT(" "), &N, &V)) { C.V.Emplace(N, V.TrimStartAndEnd()); } } }
				C.bPhoto = P.Num() > 2 && P[2].Contains(TEXT("photo")); B.Cas.Add(MoveTemp(C));
			}
			FCoreDelegates::OnEndFrame.AddLambda([]() { B.Image(); });
			FWorldDelegates::OnWorldPreActorTick.AddLambda([](UWorld* W, ELevelTick, float) { if (B.Etat != 3 || W != GWorld) { return; } if (B.bClic) { B.Clique(W); } if (B.Course > 0) { B.Court(W); } });
		}
	};
	FDelayedAutoRegisterHelper GBanc(EDelayedRegisterRunPhase::EndOfEngineInit, []() { FBanc::Ouvre(); });
}
#endif
