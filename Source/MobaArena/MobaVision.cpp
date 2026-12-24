#include "MobaVision.h"
#include "MobaMods.h"
#include "MobaArena.h"
#include "MobaCartes.h"
#include "MobaData.h"
#include "MobaMonde.h"
#include "MobaWorld.h"
#include "Algo/Unique.h"
#include "Async/ParallelFor.h"
#include "Camera/CameraComponent.h"
#include "Engine/Texture2D.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Misc/App.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"

int32 UMobaVision::Index(const FVector& P) const
{
	const int32 X = FMath::FloorToInt((P.X - X0) / Case), Y = FMath::FloorToInt((P.Y - Y0) / Case);
	return X < 0 || Y < 0 || X >= W || Y >= H ? -1 : Y * W + X;
}

void UMobaVision::Prepare(const TArray<TObjectPtr<AMobaBrush>>& Brushes)
{
	File.WaitUntilEmpty(); const FMobaCarte& Ca = Moba::Carte(); X0 = Ca.Min.X; Y0 = Ca.Min.Y; W = FMath::RoundToInt((Ca.Max.X - Ca.Min.X) / Case); H = FMath::RoundToInt((Ca.Max.Y - Ca.Min.Y) / Case);
	const int32 N = W * H;
	if (Ca.Plan.IsValid() && Ca.Plan->Murs.Num() == N) { Murs = Ca.Plan->Murs; }      // carte de mod
	else if (Ca.Regle >= EMobaRegle::Terres) { Murs.Init(0, N); }
	else if (!FFileHelper::LoadFileToArray(Murs, *(FPaths::ProjectContentDir() / TEXT("Moba/Donnees") / (FString(TEXT("murs")) + Ca.Suffixe + TEXT(".bin")))) || Murs.Num() != N)
	{
		UE_LOG(LogMoba, Error, TEXT("Vision : murs.bin manque ou n'a pas la bonne taille (%d), la vue passera partout"), Murs.Num());
		Murs.Init(0, N);
	}
	Herbe.Init(-1, N);
	for (const AMobaBrush* B : Brushes)
	{
		if (!B) { continue; } const FVector C = B->GetActorLocation(); const float R = B->Extent.Size() * B->GetActorScale3D().GetAbsMax() + Case;
		const int32 Ax = FMath::Max(0, FMath::FloorToInt((C.X - R - X0) / Case)), Bx = FMath::Min(W - 1, FMath::FloorToInt((C.X + R - X0) / Case)), Ay = FMath::Max(0, FMath::FloorToInt((C.Y - R - Y0) / Case)), By = FMath::Min(H - 1, FMath::FloorToInt((C.Y + R - Y0) / Case));
		for (int32 y = Ay; y <= By; ++y) { for (int32 x = Ax; x <= Bx; ++x) { int16& Q = Herbe[y * W + x]; if (Q < 0 && B->Contains(FVector(X0 + (x + 0.5f) * Case, Y0 + (y + 0.5f) * Case, 0))) { Q = (int16)B->Id; } } }
	}
	for (int32 c = 0; c < 2; ++c) { Lit[c].Init(0, N); Fond[c].Init(0, N); }
	Extra.Init(0, N); Cible.Init(0, N); Montre.Init(0, N); Tmp.Init(0, N);

	auto Fait = [this](EPixelFormat F, const TCHAR* Nom, uint8 Plein)
	{
		UTexture2D* T = UTexture2D::CreateTransient(W, H, F, Nom);
		T->SRGB = false; T->Filter = TF_Bilinear; T->AddressX = TA_Clamp; T->AddressY = TA_Clamp; T->NeverStream = true;
		FTexture2DMipMap& Mip = T->GetPlatformData()->Mips[0];
		void* D = Mip.BulkData.Lock(LOCK_READ_WRITE); FMemory::Memset(D, Plein, Mip.BulkData.GetBulkDataSize()); Mip.BulkData.Unlock();
		T->UpdateResource();
		return T;
	};
	Vue = Fait(PF_G8, TEXT("VueJoueur"), 0); Voile = Fait(PF_B8G8R8A8, TEXT("VoileCarte"), 0);
	if (UMaterialInterface* M = Moba::Material(TEXT("M_Nuit"))) { Nuit = UMaterialInstanceDynamic::Create(M, this); Nuit->SetTextureParameterValue(TEXT("Vue"), Vue); Nuit->SetScalarParameterValue(TEXT("Force"), 0); Nuit->SetVectorParameterValue(TEXT("Cadre"), FLinearColor(X0, Y0, W * Case, H * Case)); }
}

void UMobaVision::Recentre(const FVector& P, FMobaMonde& M)
{
	Suite(true); File.WaitUntilEmpty(); constexpr float Bond = 1600; const double Lx = P.X - (X0 + W * Case * 0.5), Ly = P.Y - (Y0 + H * Case * 0.5);
	if (!bFenetre || FMath::Abs(Lx) > Bond || FMath::Abs(Ly) > Bond)
	{
		const float Nx = FMath::FloorToFloat(P.X / Bond + 0.5f) * Bond - W * Case * 0.5f, Ny = FMath::FloorToFloat(P.Y / Bond + 0.5f) * Bond - H * Case * 0.5f; const int32 Dx = FMath::RoundToInt((Nx - X0) / Case), Dy = FMath::RoundToInt((Ny - Y0) / Case);
		auto Glisse = [&](TArray<float>& L) { TArray<float> N; N.Init(0, L.Num()); for (int32 y = FMath::Max(0, -Dy); y < FMath::Min(H, H - Dy); ++y) { const int32 Ax = FMath::Max(0, -Dx), Bx = FMath::Min(W, W - Dx); if (Bx > Ax) { FMemory::Memcpy(&N[y * W + Ax], &L[(y + Dy) * W + Ax + Dx], (Bx - Ax) * sizeof(float)); } } L = MoveTemp(N); };
		if (bFenetre && FMath::Abs(Dx) < W && FMath::Abs(Dy) < H) { Glisse(Cible); Glisse(Montre); } else { FMemory::Memzero(Montre.GetData(), Montre.Num() * 4); FMemory::Memzero(Cible.GetData(), Cible.Num() * 4); bPremier = true; }
		X0 = Nx; Y0 = Ny; bFenetre = true; bCadre = true; bBouge = true; LueAvant = Vive = ViveSuite = FIntRect(0, 0, W, H); VivePour = 0; ForceVue = -1; EnvoiT = 1;
		for (int32 y = 0; y < H; ++y) { for (int32 x = 0; x < W; ++x) { Herbe[y * W + x] = -1; } }
		// Les touffes ont des numeros trop grands pour la grille : elle retient leur rang dans la fenetre
		Rangs.Reset(); Manquent.Reset(); const FIntPoint A(FMath::FloorToInt32(X0 / 3200), FMath::FloorToInt32(Y0 / 3200)); const int32 Nt = W * Case / 3200 + 1; for (int32 b = 0; b <= Nt; ++b) { for (int32 a = 0; a <= Nt; ++a) { Manquent.Add(A + FIntPoint(a, b)); } }
		Manquent.Sort([Ici = FMobaMonde::De(FMobaMonde::Case(P))](const FIntPoint& U, const FIntPoint& V) { return (U - Ici).SizeSquared() > (V - Ici).SizeSquared(); });      // les plus proches a la fin : ils se demandent d'abord
	}
	// Un troncon qui n'est pas encore ne se prepare hors du fil du jeu ; ses touffes arrivent avec lui
	for (int32 j = Manquent.Num() - 1; j >= 0; --j)
	{
		const FMobaTroncon* T = M.Attend(Manquent[j]); if (!T) { continue; } Manquent.RemoveAt(j); for (int32 k = 0; k < T->Touffes.Num(); ++k)
		{
			const FMobaTouffe& Q = T->Touffes[k]; const int32 No = Rangs.Add(FMobaMonde::IdTouffe(T->C, k)); const float R = FMath::Max(Q.Ex, Q.Ey) * 1.3f;
			for (int32 y = FMath::Max(0, FMath::FloorToInt32((Q.P.Y - R - Y0) / Case)); y <= FMath::Min(H - 1, FMath::FloorToInt32((Q.P.Y + R - Y0) / Case)); ++y) { for (int32 x = FMath::Max(0, FMath::FloorToInt32((Q.P.X - R - X0) / Case)); x <= FMath::Min(W - 1, FMath::FloorToInt32((Q.P.X + R - X0) / Case)); ++x)
			{
				const FVector2D D = (FVector2D(X0 + (x + 0.5f) * Case, Y0 + (y + 0.5f) * Case) - Q.P).GetRotated(-Q.Cap); if (FMath::Pow(FMath::Abs(D.X) / Q.Ex, 4) + FMath::Pow(FMath::Abs(D.Y) / Q.Ey, 4) < 1) { Herbe[y * W + x] = (int16)No; }
			} }
		}
	}
	// Les murs changent des qu'on mine ou qu'on batit : ils sont relus a chaque fois
	const FIntPoint O(FMath::FloorToInt32(X0 / 100), FMath::FloorToInt32(Y0 / 100)); const int32 Nx2 = W / 2, Ny2 = H / 2;
	for (int32 y = 0; y < Ny2; ++y) { for (int32 x = 0; x < Nx2; )
	{
		const FIntPoint T = O + FIntPoint(x, y); const FMobaTroncon* Q = M.Attend(FMobaMonde::De(T)); const int32 Fin = FMath::Min(Nx2, x + 32 - (T.X & 31));
		for (; x < Fin; ++x) { const uint8 V = Q && Q->F[FMobaMonde::Dans(O + FIntPoint(x, y))] & EBloc::Opaque ? 1 : 0; const int32 i = y * 2 * W + x * 2; Murs[i] = Murs[i + 1] = Murs[i + W] = Murs[i + W + 1] = V; }
	} }
}

void UMobaVision::Branche(UCameraComponent* Cam)
{
	if (!Cam) { return; }
	if (UMaterialInterface* M = Moba::Material(TEXT("M_Calme"))) { Calme = UMaterialInstanceDynamic::Create(M, this); Cam->PostProcessSettings.AddBlendable(Calme, 1.f); }
	if (Nuit) { Cam->PostProcessSettings.AddBlendable(Nuit, 1.f); }
}

void UMobaVision::Etend(FIntRect& R, int32 Ax, int32 Ay, int32 Bx, int32 By) const
{
	Ax = FMath::Clamp(Ax, 0, W); Bx = FMath::Clamp(Bx, 0, W); Ay = FMath::Clamp(Ay, 0, H); By = FMath::Clamp(By, 0, H); if (Ax >= Bx || Ay >= By) { return; }
	if (R.Area() <= 0) { R = FIntRect(Ax, Ay, Bx, By); } else { R.Min.X = FMath::Min(R.Min.X, Ax); R.Min.Y = FMath::Min(R.Min.Y, Ay); R.Max.X = FMath::Max(R.Max.X, Bx); R.Max.Y = FMath::Max(R.Max.Y, By); }
}
bool UMobaVision::Ligne(const FVector& A, const FVector& B) const
{
	const float Ax = (A.X - X0) / Case, Ay = (A.Y - Y0) / Case, Dx = (B.X - A.X) / Case, Dy = (B.Y - A.Y) / Case, L = FMath::Sqrt(Dx * Dx + Dy * Dy); if (L < 3.5f) { return true; }
	for (float t = 2.2f; t < L - 1.6f; t += 0.7f) { const int32 X = FMath::FloorToInt(Ax + Dx * t / L), Y = FMath::FloorToInt(Ay + Dy * t / L); if (X >= 0 && Y >= 0 && X < W && Y < H && Murs[Y * W + X]) { return false; } } return true;
}
void UMobaVision::Toile(const FVector2D& C, float R, float Part) { if (Nuit) { Nuit->SetVectorParameterValue(TEXT("Zone"), FLinearColor(C.X, C.Y, R)); Nuit->SetScalarParameterValue(TEXT("ZoneF"), Part); } }

void UMobaVision::Efface() { Suite(true); Lue = FIntRect(); Demandes.Reset(); }
void UMobaVision::Note(const FRegardU& Q)
{
	if (Q.Camp == 0) { const float Cx = (Q.At.X - X0) / Case, Cy = (Q.At.Y - Y0) / Case, Rc = Q.R / Case * (Q.Brush >= 0 ? PortHerbe : 1.f); Etend(Lue, FMath::FloorToInt(Cx - Rc) - 1, FMath::FloorToInt(Cy - Rc) - 1, FMath::CeilToInt(Cx + Rc) + 2, FMath::CeilToInt(Cy + Rc) + 2); }
	Demandes.Add(Q);
}
void UMobaVision::Eclaire(int32 Camp, const FVector& At, float R, int32 Brush) { Note({ Camp, At, R, Brush, MAX_uint32 }); }
void UMobaVision::EclaireTout(const TArray<FRegardU>& L) { for (const FRegardU& Q : L) { Note(Q); } }
void UMobaVision::Puis(TFunction<void()>&& F)
{
	Apres = MoveTemp(F); bEnVol = true; TRegards = File.Launch(UE_SOURCE_LOCATION, [this, L = MoveTemp(Demandes), No = ++Passe] { Calcule(L, No); }, UE::Tasks::ETaskPriority::High); Demandes.Reset();
	if (bBouge) { bBouge = false; Suite(true); }      // la fenetre vient de sauter : ce que Voit() lit ne serait plus a sa place
}
void UMobaVision::Suite(bool bAttend)
{
	if (!bEnVol || (!bAttend && !TRegards.IsCompleted())) { return; } if (bAttend) { TRegards.Wait(); }
	bEnVol = false; for (int32 c = 0; c < 2; ++c) { Swap(Lit[c], Fond[c]); } const TFunction<void()> F = MoveTemp(Apres); Apres = nullptr; if (F) { F(); } Termine();
}
void UMobaVision::BeginDestroy() { File.WaitUntilEmpty(); FMemory::Free(Rendue.A); FMemory::Free(Rendue.B); Rendue = FRendue(); Super::BeginDestroy(); }

/** Garde : les cases touchees et ce qu'elles valent, pour les relire tant que rien ne bouge. */
void UMobaVision::Rayonne(int32 Camp, const FVector& At, float R, int32 Brush, TArray<int32>* Garde)
{
	static constexpr int32 Rayons = 224;
	static const TArray<FVector2f> Dir = [] { TArray<FVector2f> D; for (int32 i = 0; i < Rayons; ++i) { const float A = 2 * PI * i / Rayons; D.Add(FVector2f(FMath::Cos(A), FMath::Sin(A))); } return D; }();
	TArray<uint8>& L = Fond[Camp]; const float Cx = (At.X - X0) / Case, Cy = (At.Y - Y0) / Case, Rc = R / Case;
	for (const FVector2f& D : Dir)
	{
		float Dedans = 0;
		for (float t = 0; t < Rc; t += 0.6f)
		{
			const int32 X = FMath::FloorToInt(Cx + D.X * t), Y = FMath::FloorToInt(Cy + D.Y * t);
			if (X < 0 || Y < 0 || X >= W || Y >= H) { break; }
			const int32 i = Y * W + X;
			if (Murs[i] && t > 2.5f) { Dedans += 0.6f; if (Dedans > 3.6f) { break; } }     // on voit la face du mur, pas ce qu'il cache
			else if (Dedans > 0) { break; }
			const bool bNet = Herbe[i] < 0 || Herbe[i] == Brush; if (Garde) { Garde->Add(i * 2 + bNet); } if (bNet) { L[i] = 1; } else if (!L[i]) { L[i] = 2; }      // 2 : a portee, mais cache par l'herbe
		}
	}
	// Qui est dans un buisson le voit en entier : ni un coin de mur ni la portee n'en cachent un bout
	if (Brush >= 0)
	{
		const float Rb = Rc * PortHerbe; for (int32 Y = FMath::Max(0, FMath::FloorToInt(Cy - Rb)); Y <= FMath::Min(H - 1, FMath::FloorToInt(Cy + Rb)); ++Y) { for (int32 X = FMath::Max(0, FMath::FloorToInt(Cx - Rb)); X <= FMath::Min(W - 1, FMath::FloorToInt(Cx + Rb)); ++X)
		{
			const int32 i = Y * W + X; if (Herbe[i] != Brush || Murs[i] || FMath::Square(X + 0.5f - Cx) + FMath::Square(Y + 0.5f - Cy) > Rb * Rb) { continue; } L[i] = 1; if (Garde) { Garde->Add(i * 2 + 1); }
		} }
	}
	if (Garde) { Garde->Sort(); Garde->SetNum(Algo::Unique(*Garde)); Garde->Shrink(); }
}

/** Hors du fil du jeu : les deux camps en meme temps, et ce qui est reste sur place se relit. */
void UMobaVision::Calcule(const TArray<FRegardU>& L, uint32 No)
{
	TRACE_CPUPROFILER_EVENT_SCOPE(Moba_Rayons); FMemory::Memzero(Extra.GetData(), Extra.Num());
	ParallelFor(2, [this, &L, No](int32 Camp)
	{
		TArray<uint8>& Li = Fond[Camp]; TMap<uint32, FGarde>& Ga = Gardes[Camp]; FMemory::Memzero(Li.GetData(), Li.Num());
		for (const FRegardU& Q : L)
		{
			if (Q.Camp != Camp) { continue; } if (Q.Cle == MAX_uint32) { Rayonne(Camp, Q.At, Q.R, Q.Brush, nullptr); continue; } FGarde& G = Ga.FindOrAdd(Q.Cle); G.Passe = No;
			if (G.R != Q.R || G.Brush != Q.Brush || FVector::DistSquared2D(G.At, Q.At) > 1)
			{
				// Une unite qui marche change de place a chaque tour : son regard ne se garde qu'au deuxieme tour sur place
				G.At = Q.At; G.R = Q.R; G.Brush = Q.Brush; G.Vu = 1; G.Cases.Empty(); Rayonne(Camp, Q.At, Q.R, Q.Brush, nullptr); continue;
			}
			if (G.Vu == 1) { G.Vu = 2; Rayonne(Camp, Q.At, Q.R, Q.Brush, &G.Cases); continue; }
			for (const int32 I : G.Cases) { const int32 i = I >> 1; if (I & 1) { Li[i] = 1; } else if (!Li[i]) { Li[i] = 2; } }
		}
		if ((No & 63) == 0) { for (auto It = Ga.CreateIterator(); It; ++It) { if (It.Value().Passe != No) { It.RemoveCurrent(); } } }
	});
}

void UMobaVision::Halo(const FVector& At, float R)
{
	const int32 Cx = FMath::FloorToInt((At.X - X0) / Case), Cy = FMath::FloorToInt((At.Y - Y0) / Case), K = FMath::CeilToInt(R / Case); Etend(Lue, Cx - K - 1, Cy - K - 1, Cx + K + 2, Cy + K + 2);
	for (int32 y = FMath::Max(0, Cy - K); y <= FMath::Min(H - 1, Cy + K); ++y)
	{
		for (int32 x = FMath::Max(0, Cx - K); x <= FMath::Min(W - 1, Cx + K); ++x) { if (FMath::Square(x - Cx) + FMath::Square(y - Cy) <= K * K) { Extra[y * W + x] = 1; } }
	}
}

bool UMobaVision::Voit(int32 Camp, const FVector& P, bool bRevele) const
{
	const int32 i = Index(P); if (i < 0 || !Lit[Camp].Num()) { return false; }
	if (Lit[Camp][i] == 1 || (bRevele && Lit[Camp][i])) { return true; }
	// Une unite collee au mur ou entre deux rayons compte comme vue si la case voisine l'est.
	const int32 X = i % W, Y = i / W;
	return !Murs[i] && Herbe[i] < 0 && ((X > 0 && Lit[Camp][i - 1] == 1) || (X < W - 1 && Lit[Camp][i + 1] == 1) || (Y > 0 && Lit[Camp][i - W] == 1) || (Y < H - 1 && Lit[Camp][i + W] == 1));
}

/** Bords adoucis : deux passes de moyenne sur un metre, la ou quelque chose est ou etait eclaire. */
void UMobaVision::Termine()
{
	FIntRect Neuve; if (Lue.Area() > 0) { Etend(Neuve, Lue.Min.X - 3, Lue.Min.Y - 3, Lue.Max.X + 3, Lue.Max.Y + 3); }
	FIntRect Z = Neuve; if (LueAvant.Area() > 0) { Etend(Z, LueAvant.Min.X, LueAvant.Min.Y, LueAvant.Max.X, LueAvant.Max.Y); } LueAvant = Neuve; if (Z.Area() <= 0 || !FApp::CanEverRender()) { return; }      // un serveur n'a pas d'ecran
	const bool bNeuf = bPremier; if (bPremier) { bPremier = false; ForceVue = -1; }
	// Une case eteinte met un peu plus d'une seconde a redevenir noire : le rectangle vivant ne retrecit qu'apres.
	for (FIntRect* Q : { &Vive, &ViveSuite }) { Etend(*Q, Z.Min.X, Z.Min.Y, Z.Max.X, Z.Max.Y); }
	File.Launch(UE_SOURCE_LOCATION, [this, Z, bNeuf] { Floute(Z, bNeuf); });
}
void UMobaVision::Floute(const FIntRect& Z, bool bPlein)
{
	TRACE_CPUPROFILER_EVENT_SCOPE(Moba_Flou);
	for (int32 y = Z.Min.Y; y < Z.Max.Y; ++y) { for (int32 i = y * W + Z.Min.X; i < y * W + Z.Max.X; ++i) { Cible[i] = Lit[0][i] == 1 || Extra[i] ? 1.f : 0.f; } }
	for (int32 k = 0; k < 2; ++k)
	{
		for (int32 y = Z.Min.Y; y < Z.Max.Y; ++y) { for (int32 x = Z.Min.X; x < Z.Max.X; ++x) { const int32 i = y * W + x; Tmp[i] = (Cible[i] * 2 + Cible[x > Z.Min.X ? i - 1 : i] + Cible[x < Z.Max.X - 1 ? i + 1 : i]) * 0.25f; } }
		for (int32 y = Z.Min.Y; y < Z.Max.Y; ++y) { for (int32 x = Z.Min.X; x < Z.Max.X; ++x) { const int32 i = y * W + x; Cible[i] = (Tmp[i] * 2 + Tmp[y > Z.Min.Y ? i - W : i] + Tmp[y < Z.Max.Y - 1 ? i + W : i]) * 0.25f; } }
	}
	if (bPlein) { Montre = Cible; }
}

void UMobaVision::Avance(float Dt, float Voulu)
{
	if (!Vue || !Montre.Num()) { return; }
	Force = FMath::FInterpTo(Force, Voulu, Dt, 4.f); if (FMath::Abs(Force - Voulu) < 0.003f) { Force = Voulu; }
	if (Nuit) { Nuit->SetScalarParameterValue(TEXT("Force"), Force); }
	// L'image preparee depuis la derniere fois part vers la carte graphique
	if (Rendue.A && TImage.IsCompleted())
	{
		auto Envoie = [&Z = Rendue.Z](UTexture2D* T, void* D, int32 Octets)
		{
			FUpdateTextureRegion2D* R = new FUpdateTextureRegion2D(Z.Min.X, Z.Min.Y, 0, 0, Z.Width(), Z.Height());
			T->UpdateTextureRegions(0, 1, R, Z.Width() * Octets, Octets, (uint8*)D, [](uint8* Src, const FUpdateTextureRegion2D* Q) { FMemory::Free(Src); delete Q; });
		};
		if (Rendue.bCadre && Nuit) { Nuit->SetVectorParameterValue(TEXT("Cadre"), Rendue.Cadre); } Envoie(Vue, Rendue.A, 1); Envoie(Voile, Rendue.B, 4); bVoile = true; Rendue = FRendue();
	}
	EnvoiT += Dt; PleinT += Dt; VivePour += Dt; if (EnvoiT < 1.f / 40 || Rendue.A) { return; }
	const float K = 1 - FMath::Exp(-EnvoiT * 7.f); EnvoiT = 0;
	// Tout envoyer : au debut, et pendant que l'ombre entiere s'allume ou s'eteint (le voile de la mini-carte en depend)
	const bool bPlein = ForceVue < 0 || (FMath::Abs(Force - ForceVue) > 0.004f && PleinT > (W * H > 200000 ? 0.12f : 0.f)); if (bPlein) { ForceVue = Force; PleinT = 0; }
	const FIntRect Z = bPlein ? FIntRect(0, 0, W, H) : Vive; if (Z.Width() <= 0 || Z.Height() <= 0) { return; }
	Rendue.Z = Z; Rendue.A = (uint8*)FMemory::Malloc(Z.Area()); Rendue.B = (FColor*)FMemory::Malloc(Z.Area() * 4); if (bPlein && bCadre) { bCadre = false; Rendue.bCadre = true; Rendue.Cadre = FLinearColor(X0, Y0, W * Case, H * Case); }
	TImage = File.Launch(UE_SOURCE_LOCATION, [this, D = Rendue, K, F = Force] { Peint(D, K, F); }); if (VivePour > 1.4f) { VivePour = 0; Vive = ViveSuite; ViveSuite = LueAvant; }
}
void UMobaVision::Peint(const FRendue& D, float K, float F)
{
	TRACE_CPUPROFILER_EVENT_SCOPE(Moba_Voile); const FIntRect Z = D.Z; const int32 Lz = Z.Width(), Hz = Z.Height(); uint8* A = D.A; FColor* B = D.B;
	for (int32 y = 0; y < Hz; ++y)
	{
		for (int32 x = 0; x < Lz; ++x)
		{
			const int32 i = (y + Z.Min.Y) * W + x + Z.Min.X, o = y * Lz + x; Montre[i] += (Cible[i] - Montre[i]) * K;
			const uint8 V = (uint8)FMath::Clamp(Montre[i] * 255.f + 0.5f, 0.f, 255.f); A[o] = V; B[o] = FColor(3, 5, 9, Murs[i] ? 0 : (uint8)((255 - V) * 0.62f * F));
		}
	}
}
