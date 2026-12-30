#include "MobaSurvie.h"
#include "MobaBati.h"
#include "MobaArena.h"
#include "MobaBeteAnim.h"
#include "MobaCartes.h"
#include "MobaCompagnons.h"
#include "MobaCreatures.h"
#include "MobaFx.h"
#include "MobaGameMode.h"
#include "MobaHero.h"
#include "MobaMarche.h"
#include "MobaMiroir.h"
#include "MobaParticules.h"
#include "MobaPlayerController.h"
#include "MobaVision.h"
#include "MobaWorld.h"
#include "Animation/AnimSequence.h"
#include "Components/BoxComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "NavAreas/NavArea_Null.h"

namespace
{
	// La toile : rayons, attente avant chaque fermeture, duree de la fermeture, morsure (part des PV par seconde), survivants attendus a la fin de chacune.
	constexpr int32 KNb = 6;
	constexpr float KRayon[KNb + 1] = { 34000, 18000, 12500, 8000, 4500, 2000, 0 }, KAttente[KNb] = { 180, 140, 115, 95, 70, 50 }, KDuree[KNb] = { 80, 60, 55, 50, 45, 60 }, KMorsure[KNb] = { 0.02f, 0.03f, 0.05f, 0.075f, 0.10f, 0.125f };
	constexpr float KVague[3] = { 300, 510, 660 }, KOuvre[3] = { 1.f, 2.f, 3.f };
	constexpr float KVol = 1800, KPlane = 1500, KPortee = 150;
	constexpr int32 KCaisses = 420, KEtals = 18, KSac = 2;
	const FLinearColor KOr(1.f, 0.78f, 0.30f), KVert(0.30f, 0.95f, 0.50f), KToile(0.62f, 0.36f, 0.95f);

	/** 0 tireur, 1 mage, 2 assassin, 3 combattant, 4 tank, 5 soutien. */
	int32 Famille(const AMobaHero* H)
	{
		const FString& R = H->Def().Role; return R.StartsWith(TEXT("Tir")) ? 0 : (R.StartsWith(TEXT("Mage")) ? 1 : (R.StartsWith(TEXT("Assas")) ? 2 : (R.StartsWith(TEXT("Comb")) ? 3 : (R.StartsWith(TEXT("Tank")) ? 4 : 5))));
	}
	int32 Rand(int32 N) { return FMath::RandRange(0, FMath::Max(0, N - 1)); }
}

AMobaSurvie::AMobaSurvie() { PrimaryActorTick.bCanEverTick = false; RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root")); }
AMobaGameMode* AMobaSurvie::Jeu() const { return AMobaGameMode::Get(this); }

AMobaSurvie* AMobaSurvie::Ouvre(AMobaGameMode* G)
{
	AMobaSurvie* S = G->GetWorld()->SpawnActor<AMobaSurvie>(); if (!S) { return nullptr; }
	S->bJusquAuBout = FParse::Param(FCommandLine::Get(), TEXT("MobaJusquAuBout")); FParse::Value(FCommandLine::Get(), TEXT("MobaMort="), S->MeurtA); S->Lit(); S->Peuple(); return S;
}

// ================================================================= Lieux
void AMobaSurvie::Lit()
{
	TArray<FString> L; if (!FFileHelper::LoadFileToStringArray(L, *(FPaths::ProjectContentDir() / TEXT("Moba/Donnees/ile.txt")))) { UE_LOG(LogMoba, Error, TEXT("Survie : ile.txt est introuvable")); return; }
	auto Reg = [this](const FString& K) { return Regions.IndexOfByPredicate([&K](const FRegion& R) { return R.Cle == K; }); };
	for (const FString& S : L)
	{
		TArray<FString> V; S.TrimStartAndEnd().ParseIntoArray(V, TEXT("|")); if (V.Num() < 3) { continue; }
		auto N = [&V](int32 i) { return V.IsValidIndex(i) ? FCString::Atof(*V[i]) : 0.f; }; const FVector P(N(1), N(2), N(3));
		if (V[0] == TEXT("region")) { FRegion R; R.Cle = V[1]; R.Nom = V[2]; R.P = FVector(N(3), N(4), 0); R.R = N(5); R.C = FLinearColor(N(6), N(7), N(8)); Regions.Add(R); }
		else if (V[0] == TEXT("caisse")) { FCoffre K; K.P = P; K.Sorte = N(4) > 0.5f ? 1 : 0; K.Region = V.IsValidIndex(5) ? Reg(V[5]) : -1; K.bDedans = N(6) > 0.5f; K.Cap = FMath::FRand() * 360; Coffres.Add(K); }
		else if (V[0] == TEXT("marchand")) { FLieu E; E.P = P; E.Region = V.IsValidIndex(4) ? Reg(V[4]) : -1; Etals.Add(E); }
		else if (V[0] == TEXT("source")) { FLieu E; E.P = P; Fontaines.Add(E); }
		else if (V[0] == TEXT("ressort")) { FLieu E; E.P = P; E.CD = 45; Tremplins.Add(E); }
		else if (V[0] == TEXT("lien")) { const int32 A = Reg(V[1]), B = Reg(V[2]); if (A >= 0 && B >= 0) { Regions[A].Liens.Add(B); Regions[B].Liens.Add(A); } }
	}
	NbLus = Coffres.Num();
	// D'une region a l'autre par les routes : premiere etape du plus court chemin
	const int32 N = Regions.Num(); TArray<float> D; D.Init(1e12f, N * N); Prochain.Init(-1, N * N);
	for (int32 a = 0; a < N; ++a) { D[a * N + a] = 0; Prochain[a * N + a] = a; for (int32 b : Regions[a].Liens) { D[a * N + b] = FVector::Dist2D(Regions[a].P, Regions[b].P); Prochain[a * N + b] = b; } }
	for (int32 k = 0; k < N; ++k) { for (int32 a = 0; a < N; ++a) { for (int32 b = 0; b < N; ++b) { if (D[a * N + k] + D[k * N + b] < D[a * N + b]) { D[a * N + b] = D[a * N + k] + D[k * N + b]; Prochain[a * N + b] = Prochain[a * N + k]; } } } }
}

/** Cote ou l'on peut se tenir devant un etal : la direction la plus degagee. */
float AMobaSurvie::Lacet(const FVector& P) const
{
	float L[16] = {}; for (int32 i = 0; i < 16; ++i) { const FVector D = FRotator(0, i * 22.5f, 0).Vector(); for (float d = 80; d <= 480; d += 80) { FVector Q; const FVector T = P + D * d; if (!Moba::NavNear(this, FVector(T.X, T.Y, Moba::FloorZ(this, T)), Q) || FVector::Dist2D(Q, T) > 45) { break; } L[i] = d; } }
	int32 B = 0; float M = -1; for (int32 i = 0; i < 16; ++i) { const float S = L[i] * 2 + L[(i + 1) % 16] + L[(i + 15) % 16] + FMath::FRand(); if (S > M) { M = S; B = i; } } return B * 22.5f;
}
UStaticMeshComponent* AMobaSurvie::Decor(const TCHAR* Nom, const FVector& P, float Yaw, float Echelle)
{
	UStaticMesh* M = Moba::Mesh(Nom); if (!M) { return nullptr; }
	UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(this); C->SetStaticMesh(M); C->SetupAttachment(RootComponent); C->SetCollisionEnabled(ECollisionEnabled::NoCollision); C->SetCanEverAffectNavigation(false); C->SetRelativeLocationAndRotation(P, FRotator(0, Yaw, 0)); C->SetRelativeScale3D(FVector(Echelle)); C->LDMaxDrawDistance = 9000; C->RegisterComponent(); Decors.Add(C); return C;
}

void AMobaSurvie::Bouche(const FVector& P, float Yaw, const FVector& E)
{
	UBoxComponent* B = NewObject<UBoxComponent>(this); B->SetupAttachment(RootComponent); B->InitBoxExtent(E); B->SetRelativeLocationAndRotation(P, FRotator(0, Yaw, 0)); B->SetCollisionProfileName(TEXT("BlockAll")); B->SetCollisionResponseToAllChannels(ECR_Ignore); B->SetCollisionResponseToChannel(ECC_Pawn, ECR_Block);
	B->SetCanEverAffectNavigation(true); B->bDynamicObstacle = true; B->SetAreaClassOverride(UNavArea_Null::StaticClass()); B->RegisterComponent(); FMobaSol::Ici().Oublie(P, E.Size2D());
}
void AMobaSurvie::MonteEtal(const FLieu& E)
{
	const float Y = E.CD; Decor(TEXT("SM_K_Etal"), E.P, Y); Decor(TEXT("SM_Marchand"), E.P + FRotator(0, Y, 0).RotateVector(FVector(10, 0, 2)), Y, 1.15f); Bouche(E.P + FVector(0, 0, 60), Y, FVector(100, 145, 160));
	UPointLightComponent* Lu = NewObject<UPointLightComponent>(this); Lu->SetupAttachment(RootComponent); Lu->SetRelativeLocation(E.P + FRotator(0, Y, 0).RotateVector(FVector(110, 0, 200))); Lu->SetAttenuationRadius(620); Lu->SetIntensityUnits(ELightUnits::Candelas); Lu->SetIntensity(14); Lu->SetLightColor(FLinearColor(1, 0.58f, 0.22f)); Lu->SetCastShadows(false); Lu->MaxDrawDistance = 9000; Lu->RegisterComponent();
}
void AMobaSurvie::Peuple()
{
	for (const TCHAR* Nom : { TEXT("SM_K_CoffreC"), TEXT("SM_K_CoffreR"), TEXT("SM_K_Largage") })
	{
		UInstancedStaticMeshComponent* C = NewObject<UInstancedStaticMeshComponent>(this); C->SetStaticMesh(Moba::Mesh(Nom)); C->SetupAttachment(RootComponent); C->SetCollisionEnabled(ECollisionEnabled::NoCollision); C->SetCanEverAffectNavigation(false); C->SetCullDistances(9000, 11000); C->RegisterComponent(); Caisses.Add(C);
		if (!C->GetStaticMesh()) { UE_LOG(LogMoba, Warning, TEXT("Survie : %s manque"), Nom); }
	}
	// Les coffres riches et ceux des batiments sont tous la ; les autres, tires au sort jusqu'au compte. En ligne, c'est le serveur qui tire au sort.
	TArray<int32> Simples; int32 Nb = 0; if (Moba::Miroir()) { Etals.Reset(); } else for (int32 i = 0; i < Coffres.Num(); ++i) { if (Coffres[i].Sorte || Coffres[i].bDedans) { Pose(i, Coffres[i].Sorte); ++Nb; } else { Simples.Add(i); } }
	while (Simples.Num() && Nb < KCaisses) { const int32 k = Rand(Simples.Num()); Pose(Simples[k], 0); Simples.RemoveAtSwap(k); ++Nb; }
	// Dix-huit marchands ouverts, un par region d'abord
	for (int32 i = Etals.Num() - 1; i > 0; --i) { Etals.Swap(i, Rand(i + 1)); }
	{ TArray<FLieu> Un, Reste; TSet<int32> Vu; for (const FLieu& E : Etals) { if (Vu.Contains(E.Region)) { Reste.Add(E); } else { Vu.Add(E.Region); Un.Add(E); } } Un.Append(Reste); Un.SetNum(FMath::Min(KEtals, Un.Num())); Etals = Un; }
	for (FLieu& E : Etals) { E.CD = Lacet(E.P); MonteEtal(E); }
	for (const FLieu& E : Fontaines) { Decor(TEXT("SM_K_Source"), E.P, FMath::FRand() * 360); Bouche(E.P + FVector(0, 0, 60), 0, FVector(70, 70, 100)); }
	for (const FLieu& E : Tremplins) { Decor(TEXT("SM_K_Ressort"), E.P, FMath::FRand() * 360); }
	Assis = UMobaBeteAnim::Cavalier();
	UE_LOG(LogMoba, Display, TEXT("Survie : %d regions, %d coffres poses sur %d places, %d marchands, %d sources, %d tremplins"), Regions.Num(), Nb, Coffres.Num(), Etals.Num(), Fontaines.Num(), Tremplins.Num());
}

void AMobaSurvie::Pose(int32 i, int32 Sorte)
{
	FCoffre& K = Coffres[i]; UInstancedStaticMeshComponent* C = Caisses[Sorte]; const FTransform T(FRotator(0, K.Cap, 0), K.P, FVector(0.8f));
	if (K.Inst >= 0 && K.Sorte == Sorte) { C->UpdateInstanceTransform(K.Inst, T, true, true, true); } else { K.Inst = C->AddInstance(T, true); }
	K.Sorte = Sorte; K.bLa = true; K.Pour = -1;
}
void AMobaSurvie::Enleve(int32 i)
{
	FCoffre& K = Coffres[i]; K.bLa = false; if (K.Inst >= 0) { Caisses[K.Sorte]->UpdateInstanceTransform(K.Inst, FTransform(FRotator::ZeroRotator, K.P - FVector(0, 0, 3000), FVector(0.01f)), true, true, true); }
}
FVector AMobaSurvie::Sol(const FVector2D& P, float Ecart) const
{
	FVector N; if (Moba::ProjectToNav(this, FVector(P.X, P.Y, 0), N, Ecart)) { return N; }
	const FVector A(P.X, P.Y, 0); const int32 R = Region1(A); const FVector B = R >= 0 ? FVector(Regions[R].P.X, Regions[R].P.Y, 0) : FVector::ZeroVector;      // au large : on revient vers la terre, pas a pas
	for (int32 k = 1; k <= 48; ++k) { if (Moba::ProjectToNav(this, k <= 24 ? FMath::Lerp(A, B, k / 24.f) : FMath::Lerp(B, FVector::ZeroVector, (k - 24) / 24.f), N, 900)) { return N; } } return A;
}
FVector AMobaSurvie::Hasard(const FVector2D& C, float R) const
{
	for (int32 k = 0; k < 14; ++k)
	{
		const float A = FMath::FRand() * 2 * PI, D = R * FMath::Sqrt(FMath::FRand()); const FVector2D P = C + FVector2D(FMath::Cos(A), FMath::Sin(A)) * D; FVector N;
		if (FMath::Max(FMath::Abs(P.X), FMath::Abs(P.Y)) < 23000 && Moba::ProjectToNav(this, FVector(P.X, P.Y, 0), N, 500) && FVector::Dist2D(N, FVector(P.X, P.Y, 0)) < 600) { return N; }
	}
	return Sol(C);
}
int32 AMobaSurvie::Region1(const FVector& P) const { int32 B = -1; float M = 1e18f; for (int32 i = 0; i < Regions.Num(); ++i) { const float D = FVector::Dist2D(Regions[i].P, P) / FMath::Max(1.f, Regions[i].R); if (D < M) { M = D; B = i; } } return B; }
int32 AMobaSurvie::RegionDe(const FVector& P) const { const int32 R = Region1(P); return R >= 0 && FVector::Dist2D(Regions[R].P, P) < Regions[R].R * 1.1f ? R : -1; }

// ================================================================= Combattants
AMobaSurvie::FCombattant* AMobaSurvie::Trouve(const AMobaHero* H)
{
	if (!H) { return nullptr; } const int32 i = H->Team == EMobaTeam::Blue ? 0 : (int32)H->Team - 3; return Tous.IsValidIndex(i) && Tous[i].H.Get() == H ? &Tous[i] : nullptr;
}
const AMobaSurvie::FCombattant* AMobaSurvie::Trouve(const AMobaHero* H) const { return const_cast<AMobaSurvie*>(this)->Trouve(H); }

int32 AMobaSurvie::Puissance(const AMobaHero* H) const
{
	const FCombattant* C = Trouve(H); if (!C) { return 1; } int32 N = 0; for (int32 i = 0; i < 4; ++i) { N += (i < 3 ? C->Q[i] + 1 : C->Q[3]) + C->Eq[i] + 1; } return FMath::Clamp(1 + N * 19 / 31, 1, 20);
}
int32 AMobaSurvie::Prix(const FMobaButin& B) const
{
	static const int32 P[4] = { 60, 150, 320, 700 }; if (B.Type == ETrouv::Or) { return B.N; } if (B.Type == ETrouv::Potion) { return 45 * B.N; } return B.Type == ETrouv::Elixir ? 220 : P[FMath::Clamp(B.Rar, 0, 3)];
}
FLinearColor AMobaSurvie::Couleur(int32 Rar)
{
	static const FLinearColor C[4] = { FLinearColor(0.55f, 0.58f, 0.62f), FLinearColor(0.10f, 0.38f, 0.95f), FLinearColor(0.50f, 0.14f, 0.92f), FLinearColor(1.f, 0.52f, 0.06f) }; return C[FMath::Clamp(Rar, 0, 3)];
}
const TCHAR* AMobaSurvie::Qualite(int32 Rar) { static const TCHAR* Q[4] = { TEXT("Commun"), TEXT("Rare"), TEXT("Épique"), TEXT("Légendaire") }; return Q[FMath::Clamp(Rar, 0, 3)]; }

int32 AMobaSurvie::ObjetLegende(const AMobaHero* H, int32 Piece) const
{
	static const int32 O[4][6] = { { 125, 155, 134, 118, 142, 157 }, { 114, 174, 128, 139, 181, 174 }, { 62, 62, 62, 62, 62, 62 }, { 110, 158, 130, 146, 187, 13 } }; return O[FMath::Clamp(Piece, 0, 3)][Famille(H)];
}
FString AMobaSurvie::Nom(const AMobaHero* H, const FMobaButin& B) const
{
	static const TCHAR* N[4] = { TEXT("Arme"), TEXT("Armure"), TEXT("Bottes"), TEXT("Talisman") }; static const TCHAR* A[4][3] = { { TEXT("commune"), TEXT("rare"), TEXT("épique") }, { TEXT("commune"), TEXT("rare"), TEXT("épique") }, { TEXT("communes"), TEXT("rares"), TEXT("épiques") }, { TEXT("commun"), TEXT("rare"), TEXT("épique") } };
	if (B.Type <= ETrouv::SortR) { return H->Def().Abilities[B.Type].Name; }
	if (B.Type <= ETrouv::Talisman) { const int32 p = B.Type - ETrouv::Arme; return B.Rar >= 3 ? Moba::Items()[ObjetLegende(H, p)].Name : FString::Printf(TEXT("%s %s"), N[p], A[p][FMath::Clamp(B.Rar, 0, 2)]); }
	return B.Type == ETrouv::Potion ? TEXT("Potion de vie") : (B.Type == ETrouv::Elixir ? Moba::Items()[Famille(H) == 4 ? 42 : (H->Magique() ? 43 : 44)].Name : FString::Printf(TEXT("%d pièces d’or"), B.N));
}
FString AMobaSurvie::Image(const AMobaHero* H, const FMobaButin& B) const
{
	if (B.Type <= ETrouv::SortR) { return Moba::IconeSort(H->HeroIdx, B.Type); }
	if (B.Type <= ETrouv::Talisman) { return FString::Printf(TEXT("T_UI_I%d"), ObjetLegende(H, B.Type - ETrouv::Arme)); }
	return B.Type == ETrouv::Potion ? TEXT("T_UI_I0") : (B.Type == ETrouv::Elixir ? FString::Printf(TEXT("T_UI_I%d"), Famille(H) == 4 ? 42 : (H->Magique() ? 43 : 44)) : FString(TEXT("T_UI_CEssence")));
}
FMobaStats AMobaSurvie::Bonus(int32 Classe, int32 Piece, int32 Rar) const
{
	static const float K[4] = { 1.f, 1.35f, 1.75f, 2.2f }; const float F = K[FMath::Clamp(Rar, 0, 3)]; FMobaStats S; const bool bMage = Classe == 1 || Classe == 5;
	switch (Piece)
	{
	case 0: if (bMage) { S.AP = (Classe == 5 ? 32 : 42) * F; } else if (Classe == 4) { S.AD = 14 * F; S.HP = 90 * F; } else { S.AD = 22 * F; } break;
	case 1: S.HP = (Classe == 4 ? 210 : 160) * F; S.Armor = (Classe == 4 ? 18 : 13) * F; S.MR = (Classe == 4 ? 16 : 12) * F; break;
	case 2: S.MS = 16 + 9 * F; S.Hate = 5 * F; break;
	default:
		if (Classe == 0) { S.AS = 0.15f * F; S.Crit = 0.07f * F; } else if (Classe == 1) { S.Hate = 9 * F; S.PenMag = 5 * F; } else if (Classe == 2) { S.Letalite = 7 * F; S.Hate = 6 * F; }
		else if (Classe == 3) { S.Omni = 0.035f * F; S.HP = 80 * F; } else if (Classe == 4) { S.HP = 150 * F; S.Tenacity = 0.07f * F; } else { S.Hate = 9 * F; S.SoinP = 0.07f * F; S.HP = 60 * F; }
	}
	return S;
}
FString AMobaSurvie::Effet(const AMobaHero* H, const FMobaButin& B) const
{
	if (B.Type <= ETrouv::SortR) { static const int32 Rgs[4] = { 1, 2, 4, 5 }; return B.Type == ETrouv::SortR ? FString::Printf(TEXT("Sort ultime, rang %d sur 3"), FMath::Max(1, B.Rar)) : FString::Printf(TEXT("Sort, rang %d sur 5"), Rgs[FMath::Clamp(B.Rar, 0, 3)]); }
	if (B.Type == ETrouv::Potion) { return TEXT("Rend la moitié de la vie en cinq secondes"); } if (B.Type == ETrouv::Elixir) { return Moba::Items()[Famille(H) == 4 ? 42 : (H->Magique() ? 43 : 44)].Texte; } if (B.Type == ETrouv::Or) { return FString(); }
	const FMobaStats S = Bonus(Famille(H), B.Type - ETrouv::Arme, B.Rar); TArray<FString> L; auto E = [&L](float V, const TCHAR* T) { if (V >= 0.5f) { L.Add(FString::Printf(TEXT("+%d %s"), FMath::RoundToInt(V), T)); } };
	E(S.AD, TEXT("attaque")); E(S.AP, TEXT("puissance")); E(S.HP, TEXT("PV")); E(S.Armor, TEXT("armure")); E(S.MR, TEXT("résistance magique")); E(S.MS, TEXT("vitesse")); E(S.AS * 100, TEXT("% vitesse d’attaque")); E(S.Crit * 100, TEXT("% critique")); E(S.Hate, TEXT("hâte")); E(S.Letalite, TEXT("létalité")); E(S.PenMag, TEXT("pénétration magique")); E(S.Omni * 100, TEXT("% omnivampirisme")); E(S.Tenacity * 100, TEXT("% ténacité")); E(S.SoinP * 100, TEXT("% soins et boucliers"));
	FString T = FString::Join(L, TEXT(", ")); if (B.Rar >= 3) { const FString X = Moba::Items()[ObjetLegende(H, B.Type - ETrouv::Arme)].Texte; if (!X.IsEmpty()) { T += TEXT(". ") + X; } } return T;
}
bool AMobaSurvie::Utile(const AMobaHero* H, const FMobaButin& B) const
{
	const FCombattant* C = Trouve(H); if (!C) { return false; } if (B.Type <= ETrouv::SortR) { return B.Rar > C->Q[B.Type] && !(B.Type == ETrouv::SortR && B.Rar < 2); } if (B.Type <= ETrouv::Talisman) { return B.Rar > C->Eq[B.Type - ETrouv::Arme]; }
	return B.Type == ETrouv::Or || H->Items.Num() < KSac || (B.Type == ETrouv::Potion && H->Potions() < 5);
}
void AMobaSurvie::Stats(const AMobaHero* H, FMobaStats& S) const
{
	const FCombattant* C = Trouve(H); if (!C) { return; } S.HP += 280; S.ManaRegen += 9; const int32 F = Famille(H); for (int32 i = 0; i < 4; ++i) { if (C->Eq[i] >= 0) { S.Plus(Bonus(F, i, C->Eq[i])); } }
}
/** La qualite d'un sort est son rang. */
void AMobaSurvie::Rangs(FCombattant& C)
{
	AMobaHero* H = C.H.Get(); if (!H) { return; } static const int32 R[4] = { 1, 2, 4, 5 }; for (int32 i = 0; i < 3; ++i) { H->Rank[i] = C.Q[i] < 0 ? 0 : R[C.Q[i]]; } H->Rank[3] = FMath::Clamp(C.Q[3], 1, 3) + (H->HeroIdx == 13 || H->HeroIdx == 66 ? 1 : 0); if (C.Q[0] >= 0 && C.Q[1] >= 0 && C.Q[2] >= 0) { H->SkillPoints = 0; } H->RecomputeStats();
}
void AMobaSurvie::Choisi(AMobaHero* H, int32 S) { if (FMobaOrdre::Part(EOrdre::Choix, S)) { return; } if (FCombattant* C = Trouve(H); C && S >= 0 && H->SkillPoints > 0) { if (S < 3 && C->Q[S] < 0) { C->Q[S] = 0; } H->SkillPoints = 0; Rangs(*C); } }

// ================================================================= Depart
void AMobaSurvie::MontePorteur(FPorteur& P)
{
	FString Court; if (USkeletalMesh* SK = UMobaBeteAnim::Corps(TEXT("C_Porteciel"), Court))
	{
		USkeletalMeshComponent* C = NewObject<USkeletalMeshComponent>(this); C->SetupAttachment(RootComponent); C->SetCollisionEnabled(ECollisionEnabled::NoCollision); C->SetCanEverAffectNavigation(false); Moba::Marque(C); C->SetBoundsScale(1.6f); C->SetSkeletalMeshAsset(SK); C->SetAnimInstanceClass(UMobaBeteAnim::StaticClass()); C->RegisterComponent();
		if (UMobaBeteAnim* B = Cast<UMobaBeteAnim>(C->GetAnimInstance())) { B->Prepare(Court); } P.Corps = C; Betes.Add(C);
	}
}
void AMobaSurvie::Depart()
{
	AMobaGameMode* G = Jeu(); const int32 N = G->Heroes.Num(); Tous.SetNum(N); Vivants = N;
	if (Moba::Miroir()) { for (int32 i = 0; i < N; ++i) { Tous[i].H = G->Heroes[i]; if (AMobaHero* H = G->Heroes[i]) { H->Level = 9; H->Gold = 0; H->Items.Reset(); H->Etat.Reset(); } } return; }
	C0 = FVector2D::ZeroVector; R0 = KRayon[0]; R1 = KRayon[1]; { const FVector P = Hasard(FVector2D::ZeroVector, 6500); C1 = FVector2D(P); } ToileT = KAttente[0]; Etape = 0;
	// Deux porteurs du ciel se croisent au-dessus de l'ile
	const float A0 = FMath::FRand() * PI; Porteurs.SetNum(2);
	for (int32 k = 0; k < 2; ++k)
	{
		const float A = A0 + k * PI / 2 + FMath::FRandRange(-0.2f, 0.2f); const FVector D(FMath::Cos(A), FMath::Sin(A), 0), L(-D.Y, D.X, 0); const FVector M = L * FMath::FRandRange(-2600.f, 2600.f) + FVector(0, 0, KVol + k * 260); FPorteur& P = Porteurs[k]; P.A = M - D * 25000; P.B = M + D * 25000; P.Duree = 50000 / 1250.f;
		MontePorteur(P);
	}
	TArray<int32> Foule; Foule.Init(0, Regions.Num());
	for (int32 i = 0; i < N; ++i)
	{
		FCombattant& C = Tous[i]; AMobaHero* H = G->Heroes[i]; C.H = H; if (!H) { continue; }
		H->Level = 9; H->XP = 0; H->Gold = 0; H->SkillPoints = 1; H->Items.Reset(); H->Etat.Reset(); C.Q[0] = C.Q[1] = C.Q[2] = -1; C.Q[3] = 0; Rangs(C); H->HP = H->Stats.HP; H->Mana = H->Stats.Mana; H->Cooldown[3] = 120; C.Plafond = H->HP; H->Recoit(0);
		C.Humeur = i % 5; const float X = FMath::FRand(); C.Force = G->Difficulte == 0 ? (X < 0.6f ? 0 : 1) : (G->Difficulte == 2 ? (X < 0.6f ? 2 : 1) : (X < 0.3f ? 0 : (X < 0.75f ? 1 : 2)));
		C.Porteur = i % 2; const int32 R = i / 2; C.Siege = FVector(480 - (R / 3) * 120, (R % 3 - 1) * 95, 0); H->Vol = 1; H->bHasGood = false; H->GetCharacterMovement()->SetMovementMode(MOVE_None); H->GetCharacterMovement()->SetComponentTickEnabled(false); H->SetActorEnableCollision(false);
		if (H->bPlayer && !H->bBot) { C.SautT = 0; continue; }
		// Ou descendre : chacun son temperament, pas plus de six au meme endroit
		const FPorteur& P = Porteurs[C.Porteur]; float Mieux = -1e9f;
		for (int32 k = 0; k < 24 && Coffres.Num(); ++k)
		{
			const int32 Q = Rand(Coffres.Num()); if (!Coffres[Q].bLa || Coffres[Q].Region < 0) { continue; } const int32 Re = Coffres[Q].Region; FVector Pr = FMath::ClosestPointOnSegment(FVector(Coffres[Q].P.X, Coffres[Q].P.Y, P.A.Z), P.A, P.B); const float D = FVector::Dist2D(Pr, Coffres[Q].P); if (D > 9000 || Foule[Re] >= 6) { continue; }
			const float Vie = Regions[Re].R / 1000.f, Note = (C.Humeur == 1 ? Vie * 0.6f : (C.Humeur == 2 ? -Vie * 0.5f : 0)) - Foule[Re] * (C.Humeur == 1 ? 0.2f : 0.7f) + Coffres[Q].Sorte * (C.Humeur == 0 ? 1.4f : 0.5f) - D / 9000 + FMath::FRand() * 2;
			if (Note > Mieux) { Mieux = Note; C.Vers = Coffres[Q].P + FVector(FMath::FRandRange(-160.f, 160.f), FMath::FRandRange(-160.f, 160.f), 0); C.bVers = true; C.ButI = Re; C.SautT = FMath::Clamp(FVector::Dist2D(P.A, Pr) / 1250.f - FMath::FRandRange(0.f, 2.f) - D / 9000 * 2.5f, 1.5f, P.Duree * 0.95f); }
		}
		if (C.ButI >= 0) { ++Foule[C.ButI]; } else { C.SautT = FMath::FRandRange(3.f, P.Duree - 3); } C.ButI = -1;
	}
	for (FCombattant& C : Tous) { Vole(C, 0); }
}

float AMobaSurvie::Morsure() const { return Etape > 0 ? KMorsure[FMath::Min(Etape, KNb) - 1] : 0.f; }

// ================================================================= Chaque image
void AMobaSurvie::BougePorteurs()
{
	const float T = Jeu()->MatchTime;
	for (int32 k = 0; k < Porteurs.Num(); ++k)
	{
		FPorteur& P = Porteurs[k]; if (!P.Corps) { continue; } const float K = T / (P.Duree * 1.12f); if (K > 1) { P.Corps->DestroyComponent(); P.Corps = nullptr; continue; }
		P.Corps->SetWorldLocationAndRotation(FMath::Lerp(P.A, P.B, T / P.Duree) + FVector(0, 0, FMath::Sin(T * 0.7f + k) * 35), (P.B - P.A).Rotation());
	}
}
void AMobaSurvie::EtalOuvert(FCombattant& C, AMobaHero* H)
{
	AMobaPlayerController* PC = Cast<AMobaPlayerController>(GetWorld()->GetFirstPlayerController()); if (!PC) { return; } const int32 E = EtalPres(H);
	if (C.VersEtal >= 0 && E == C.VersEtal) { C.VersEtal = -1; PC->bShopOpen = true; H->OrderStop(); } if (E < 0 && PC->bShopOpen) { PC->bShopOpen = false; }
}
void AMobaSurvie::Avance(float Dt)
{
	AMobaGameMode* G = Jeu(); if (!G || !Tous.Num() || bFinie) { return; }
	const float T = G->MatchTime; Toile(Dt); if (!G->IsPlaying()) { return; }
	BougePorteurs();
	for (FCombattant& C : Tous)
	{
		AMobaHero* H = C.H.Get(); if (!H) { continue; }
		if (C.bFini) { if (C.RetourT > 0 && (C.RetourT -= Dt) <= 0) { H->SetVisibleForPlayer(false); H->SetActorTickEnabled(false); if (H->bPlayer && Moba::Serveur()) { FMobaDit::Fini(H, C.Place); } else if (H->bPlayer && !bJusquAuBout) { bFinie = true; G->EndMatch(EMobaTeam::Red, C.Tombe); return; } } continue; }
		if (H->bDead) { continue; }
		if (H->Vol > 0) { Vole(C, Dt); continue; }
		Fouille(C, Dt); Rend(C, Dt);
		if (H->bPlayer) { EtalOuvert(C, H); if (MeurtA > 0 && T > MeurtA) { FMobaHit X; X.bTrue = true; X.Damage = 1e6f; H->TakeHit(nullptr, X); } }
	}
	Ramasse(Dt);
	for (FLieu& E : Fontaines)
	{
		if (E.CD > 0) { E.CD -= Dt; continue; }
		for (FCombattant& C : Tous) { AMobaHero* H = C.H.Get(); if (H && !H->bDead && H->Vol == 0 && H->HP < H->Stats.HP * 0.96f && FVector::Dist2D(H->GetActorLocation(), E.P) < 230) { E.CD = 90; H->Heal(H->Stats.HP * 0.45f); H->Mana = FMath::Min(H->Stats.Mana, H->Mana + H->Stats.Mana * 0.4f); C.Plafond = FMath::Max(C.Plafond, H->HP); if (H->Montre()) { AMobaFx::Ring(this, H->GetActorLocation(), 120, KVert, 0.8f, 0.5f); Moba::Sound(this, TEXT("J_soin"), E.P, 0.5f); } break; } }
	}
	for (FLieu& E : Tremplins) { E.CD = FMath::Max(0.f, E.CD - Dt); }
	// Lieu d'une elimination : un temps pour souffler
	SoinT -= Dt; if (SoinT <= 0)
	{
		SoinT = 0.5f; for (FSoin& S : Soins) { S.T -= 0.5f; for (FCombattant& C : Tous) { AMobaHero* H = C.H.Get(); if (H && !H->bDead && H->Vol == 0 && FVector::DistSquared2D(H->GetActorLocation(), S.P) < 240 * 240) { H->Heal(H->Stats.HP * 0.042f, false); C.Plafond = FMath::Max(C.Plafond, H->HP); } } if (FMath::Fmod(S.T, 1.5f) < 0.01f && (Moba::Serveur() || (G->PlayerHero && FVector::DistSquared2D(S.P, G->PlayerHero->GetActorLocation()) < 4e6f))) { AMobaFx::Ring(this, S.P, 240, KVert, 1.4f, 0.32f); } } Soins.RemoveAll([](const FSoin& S) { return S.T <= 0; });
	}
	for (int32 i = Colis.Num() - 1; i >= 0; --i)
	{
		FColis& L = Colis[i]; const float Av = L.T; L.T -= Dt; if (FMath::FloorToInt(Av) != FMath::FloorToInt(L.T) && (Moba::Serveur() || (G->PlayerHero && FVector::DistSquared2D(L.P, G->PlayerHero->GetActorLocation()) < 1.6e7f))) { AMobaFx::Ring(this, L.P, 150, KOr, 1.1f, 0.4f); }
		if (Coffres.IsValidIndex(L.Coffre) && L.T > 0 && L.T < 8) { FCoffre& K = Coffres[L.Coffre]; Caisses[2]->UpdateInstanceTransform(K.Inst, FTransform(FRotator(0, K.Cap + L.T * 25, 0), K.P + FVector(0, 0, L.T * 330), FVector(0.8f)), true, true, true); }
		if (L.T <= 0) { Pose(L.Coffre, 2); AMobaFx::Column(this, L.P, 90, 600, KOr, 0.8f); Moba::Sound(this, TEXT("Il_coffre"), L.P, 0.5f); Colis.RemoveAt(i); }
	}
	if (Vague < 3 && T >= KVague[Vague]) { ++Vague; NouvelleVague(); }
	for (FCroix& X : Croix) { X.T -= Dt; } Croix.RemoveAll([](const FCroix& X) { return X.T <= 0; }); for (FCroix& X : Repousses) { X.T -= Dt; } Repousses.RemoveAll([](const FCroix& X) { return X.T <= 0; });
	for (FAvis& A : Avis) { A.Age += Dt; } Avis.RemoveAll([](const FAvis& A) { return A.Age > 5; });
	JournalT -= Dt; if (JournalT <= 0 && Moba::Essai())
	{
		JournalT = 15; int32 Pui = 0, NbV = 0, La = 0, Or2 = 0; for (const FCombattant& C : Tous) { const AMobaHero* H = C.H.Get(); if (H && !C.bFini) { Pui += Puissance(H); Or2 += (int32)H->Gold; ++NbV; } } for (const FCoffre& K : Coffres) { La += K.bLa; }
		UE_LOG(LogMoba, Display, TEXT("SURVIE t=%.0f vivants=%d fermeture=%d rayon=%.0f force=%.1f or=%d coffres=%d ardeur=%.2f"), T, Vivants, Etape, R0, (float)Pui / FMath::Max(1, NbV), Or2 / FMath::Max(1, NbV), La, Ardeur);
	}
}

void AMobaSurvie::Toile(float Dt)
{
	AMobaGameMode* G = Jeu(); ToileT -= Dt;
	if (!bFerme && Etape < KNb)
	{
		if (!bAlerte && ToileT < 20) { bAlerte = true; G->Announce(TEXT("La toile se resserre dans 20 secondes"), KToile); }
		if (ToileT <= 0) { bFerme = true; bAlerte = false; ++Etape; Ca = C0; Ra = R0; ToileT = KDuree[Etape - 1]; G->Announce(Etape == KNb ? TEXT("La toile se referme pour de bon") : TEXT("La toile se resserre"), KToile); }
	}
	else if (bFerme)
	{
		const float K = FMath::Clamp(1 - ToileT / KDuree[Etape - 1], 0.f, 1.f); C0 = FMath::Lerp(Ca, C1, K); R0 = FMath::Lerp(Ra, R1, K);
		if (ToileT <= 0)
		{
			bFerme = false; C0 = C1; R0 = R1; ToileT = Etape < KNb ? KAttente[Etape] : 1e9f;
			if (Etape < KNb) { R1 = KRayon[Etape + 1]; C1 = FVector2D(Hasard(C0, (R0 - R1) * 0.85f)); if (FVector2D::Distance(C0, C1) > R0 - R1) { C1 = C0 + (C1 - C0).GetSafeNormal() * (R0 - R1) * 0.95f; } if (Etape <= 4) { Largue(); } }
		}
	}
	// Ardeur : si trop de monde reste debout, on se cherche davantage ; trop peu, on s'evite.
	static const FVector2D Cible[8] = { { 40, 50 }, { 260, 36 }, { 460, 24 }, { 630, 15 }, { 775, 8 }, { 890, 4 }, { 1000, 1.5f }, { 1e6f, 1 } }; float V = 50; const float T = G->MatchTime;
	for (int32 i = 1; i < 8; ++i) { if (T < Cible[i].X) { V = FMath::Lerp(Cible[i - 1].Y, Cible[i].Y, FMath::Clamp((T - Cible[i - 1].X) / (Cible[i].X - Cible[i - 1].X), 0.f, 1.f)); break; } } Ardeur = FMath::Clamp(1 + (Vivants - V) * 0.045f, 0.6f, 1.7f);
	MorsT -= Dt; if (MorsT > 0) { return; } MorsT = 0.5f; const float M = Morsure(); if (M <= 0) { return; }
	for (int32 i = 0; i < Tous.Num() && !bFinie; ++i)
	{
		AMobaHero* H = Tous[i].H.Get(); if (!H || H->bDead || H->Vol == 1 || H->Vol == 2 || !Dehors(H->GetActorLocation())) { continue; }
		const float Combat = H->LastCombatTime; FMobaHit X; X.bTrue = X.bRune = X.bAbility = true; X.Damage = H->Stats.HP * M * 0.5f; H->TakeHit(nullptr, X); if (!H->bDead) { H->LastCombatTime = Combat; }
	}
}

// ================================================================= Dans les airs
void AMobaSurvie::Saute(AMobaHero* H)
{
	FCombattant* C = Trouve(H); if (!C || H->Vol != 1) { return; }
	H->Vol = 2; C->ChuteT = 0; const FPorteur& P = Porteurs[C->Porteur]; C->Vit = (P.B - P.A).GetSafeNormal() * 700 + FVector(0, 0, 120); H->GetCharacterMovement()->SetMovementMode(MOVE_Falling); if (!C->bVers) { C->Vers = Sol(FVector2D(H->GetActorLocation() + C->Vit * 2.5f)); C->bVers = true; } Moba::Sound(this, TEXT("Il_saute"), H->GetActorLocation(), 0.4f);
}
void AMobaSurvie::Bondit(FCombattant& C, const FVector& Vers)
{
	AMobaHero* H = C.H.Get(); H->OrderStop(); H->Vol = 3; C.De = H->Ground(); C.Vers = Vers; C.ChuteT = 0; H->GetCharacterMovement()->SetMovementMode(MOVE_Falling); H->GetCharacterMovement()->SetComponentTickEnabled(false); if (H->Montre()) { MobaFlux::Pas(this, C.De, 1.6f); AMobaFx::Ring(this, C.De, 150, FLinearColor(0.4f, 0.8f, 1), 0.5f, 0.5f); } Moba::Sound(this, TEXT("S_Dash"), C.De, 0.6f);
}
void AMobaSurvie::Vole(FCombattant& C, float Dt)
{
	AMobaHero* H = C.H.Get(); if (!H || H->Vol <= 0) { return; } const float Demi = H->GetCapsuleComponent()->GetScaledCapsuleHalfHeight(), T = Jeu()->MatchTime; UCharacterMovementComponent* M = H->GetCharacterMovement(); C.ChuteT += Dt;
	if (H->Vol == 1)
	{
		const FPorteur& P = Porteurs[C.Porteur]; const FRotator R = (P.B - P.A).Rotation(); H->SetActorLocationAndRotation(FMath::Lerp(P.A, P.B, T / P.Duree) + R.RotateVector(C.Siege) + FVector(0, 0, Demi + FMath::Sin(T * 0.7f + C.Porteur) * 35), R); M->Velocity = FVector::ZeroVector;
		if ((H->bBot && C.SautT > 0 && T >= C.SautT) || T > P.Duree * 0.97f) { Saute(H); return; }
		if (!H->bBot && T > P.Duree * 0.5f) { const FVector Av = (P.B - P.A).GetSafeNormal() * 1500, Ici = H->GetActorLocation(); FVector N; if (!Moba::ProjectToNav(this, Ici + Av, N, 1500) && !Moba::ProjectToNav(this, Ici + Av * 2, N, 1500)) { Saute(H); } } return;      // plus que la mer devant : on descend
	}
	if (H->Vol == 3)
	{
		const float K = FMath::Min(1.f, C.ChuteT / 1.1f); FVector P = FMath::Lerp(C.De, C.Vers, K); P.Z += FMath::Sin(K * PI) * 560 + Demi; H->SetActorLocationAndRotation(P, FRotator(0, (C.Vers - C.De).Rotation().Yaw, 0)); M->Velocity = (C.Vers - C.De) / 1.1f; if (K >= 1) { Atterrit(C); } return;
	}
	FVector P = H->GetActorLocation(); const float Haut = P.Z - Demi - Moba::FloorZ(this, P); const FVector D(C.Vers.X - P.X, C.Vers.Y - P.Y, 0); const float L = D.Size();
	const FVector Vh = D.GetSafeNormal() * FMath::Min(KPlane, L * 2.4f); C.Vit.X = FMath::FInterpTo(C.Vit.X, Vh.X, Dt, 3.2f); C.Vit.Y = FMath::FInterpTo(C.Vit.Y, Vh.Y, Dt, 3.2f);
	const float Vz = FMath::Clamp(Haut / FMath::Max(L / KPlane, 0.35f), 215.f, Haut < 350 ? 620.f : 950.f); C.Vit.Z = FMath::FInterpTo(C.Vit.Z, -Vz, Dt, 3.f); P += C.Vit * Dt; M->Velocity = C.Vit;
	H->SetActorLocationAndRotation(P, FMath::RInterpTo(H->GetActorRotation(), FRotator(0, C.Vit.Rotation().Yaw, 0), Dt, 6)); if (P.Z - Demi <= Moba::FloorZ(this, P) + 6) { Atterrit(C); }
}
void AMobaSurvie::Depose(AMobaHero* H, const FVector& P) { if (FCombattant* C = Trouve(H)) { H->Vol = 3; C->Vers = P; Atterrit(*C); } }
void AMobaSurvie::Atterrit(FCombattant& C)
{
	AMobaHero* H = C.H.Get(); FVector N; const FVector P = H->Vol == 3 ? C.Vers : H->GetActorLocation(); if (!Moba::ProjectToNav(this, P, N, 700) && !Moba::ProjectToNav(this, P, N, 3500)) { N = Sol(FVector2D(C.Vers)); } if (H == Jeu()->PlayerHero) { UE_LOG(LogMoba, Display, TEXT("ATTERRIT de %s vers %s : pose en %s"), *P.ToCompactString(), *C.Vers.ToCompactString(), *N.ToCompactString()); }
	const bool bBond = H->Vol == 3; H->SetActorEnableCollision(true); H->SetActorLocation(N + FVector(0, 0, H->GetCapsuleComponent()->GetScaledCapsuleHalfHeight() + 3)); H->GetCharacterMovement()->Velocity = FVector::ZeroVector; H->GetCharacterMovement()->SetComponentTickEnabled(true); H->GetCharacterMovement()->SetMovementMode(MOVE_Walking);
	H->Vol = 0; H->bHasGood = false; H->LastMoveDest = FVector(1e9f); H->OrderStop(); C.bVers = false; C.But = 0; C.FixeP = N; if (!bBond) { H->ProtegeT = 1.f; }
	if (H->Montre()) { MobaFlux::Pas(this, N, 2.f); Moba::Sound(this, TEXT("Il_atterrit"), N, 0.4f); }
}

// ================================================================= Coffres et objets
int32 AMobaSurvie::Tirage(int32 Sorte) const
{
	const float X = FMath::FRand(), B = Etape * 0.03f; if (Sorte == 2) { return X < 0.42f ? 3 : 2; } if (Sorte == 1) { return X < 0.05f + B ? 3 : (X < 0.34f + 2 * B ? 2 : 1); } return X < 0.008f + B * 0.4f ? 3 : (X < 0.07f + B ? 2 : (X < 0.34f + B * 1.5f ? 1 : 0));
}
/** Contenu taille pour celui qui ouvre : d'abord un sort qui manque, puis ce qui manque d'equipement, puis mieux. */
FMobaButin AMobaSurvie::Tire(const FCombattant& C, int32 Sorte) const
{
	FMobaButin B; B.Rar = Tirage(Sorte); TArray<int32> Manque, Vide, Mieux; for (int32 i = 0; i < 3; ++i) { if (C.Q[i] < 0) { Manque.Add(i); } else if (C.Q[i] < B.Rar) { Mieux.Add(i); } } if (B.Rar >= 2 && C.Q[3] < B.Rar) { Mieux.Add(3); }
	for (int32 i = 0; i < 4; ++i) { if (C.Eq[i] < 0) { Vide.Add(4 + i); } else if (C.Eq[i] < B.Rar) { Mieux.Add(4 + i); } }
	if (Manque.Num() && (C.Coffres % 2 == 0 || !Vide.Num())) { B.Type = Manque[Rand(Manque.Num())]; } else if (Vide.Num() && FMath::FRand() < 0.75f) { B.Type = Vide[Rand(Vide.Num())]; } else if (Mieux.Num()) { B.Type = Mieux[Rand(Mieux.Num())]; } else { B.Type = Rand(8); if (B.Type == 3 && B.Rar < 2) { B.Type = 4; } }
	return B;
}
void AMobaSurvie::Prend(FCombattant& C, const FMobaButin& B, bool bAvis)
{
	AMobaHero* H = C.H.Get(); if (!H) { return; } const float Avant = H->Gold; bool bPris = true;
	if (B.Type == ETrouv::Or) { H->Gold += B.N; }
	else if (B.Type == ETrouv::Potion) { for (int32 i = 0; i < B.N; ++i) { if ((H->Items.Num() >= KSac && !H->Items.Contains(0)) || !H->Recoit(0)) { H->Gold += 20; } } }
	else if (B.Type == ETrouv::Elixir) { const int32 I = Famille(H) == 4 ? 42 : (H->Magique() ? 43 : 44); if (H->Items.Num() >= KSac || H->Items.Contains(I) || !H->Recoit(I)) { H->Gold += 90; bPris = false; } }
	else
	{
		int32& Q = B.Type < 4 ? C.Q[B.Type] : C.Eq[B.Type - 4]; FMobaButin Vieux = B; Vieux.Rar = Q; bPris = Utile(H, B);
		if (bPris) { if (Q >= 0 && !(B.Type == ETrouv::SortR && Q < 2)) { H->Gold += Prix(Vieux) / 2; } Q = B.Rar; Rangs(C); } else { H->Gold += Prix(B) / 4; }
	}
	if (H->bPlayer && bAvis)
	{
		FAvis A; A.B = B; A.T = bPris ? Nom(H, B) : FString::Printf(TEXT("%s : +%d or"), *Nom(H, B), FMath::RoundToInt(H->Gold - Avant));
		if (Moba::Serveur()) { FMobaPli W; uint8 K = (uint8)EDit::Avis, Ty = (uint8)B.Type, Qu = (uint8)FMath::Max(0, B.Rar); W.V(K); W.V(Ty); W.V(Qu); W.Nb(A.B.N); W.Txt(A.T, 80); FMobaDit::Envoie(H, W); } else { Trouvaille(A); }
	}
}
void AMobaSurvie::Trouvaille(const FAvis& A)
{
	const AMobaHero* H = Jeu()->PlayerHero; if (!H) { return; }
	if (A.B.Type == ETrouv::Or && Avis.Num() && Avis.Last().B.Type == ETrouv::Or && Avis.Last().Age < 0.6f) { Avis.Last().B.N += A.B.N; Avis.Last().T = Nom(H, Avis.Last().B); } else { Avis.Add(A); if (Avis.Num() > 5) { Avis.RemoveAt(0); } }
}
void AMobaSurvie::Fouille(FCombattant& C, float Dt)
{
	AMobaHero* H = C.H.Get(); const FVector P = H->GetActorLocation();
	if (H->IsMovingNow() || H->Order != EMobaOrder::Idle || !H->CanAct() || H->RecallT > 0 || H->Arme() || GetWorld()->GetTimeSeconds() - H->LastHeroHitTime < 0.4f) { C.Ouvre = -1; C.OuvreT = 0; return; }
	if (C.Ouvre >= 0 && (!Coffres[C.Ouvre].bLa || FVector::Dist2D(P, Coffres[C.Ouvre].P) > KPortee + 20)) { C.Ouvre = -1; C.OuvreT = 0; }
	if (C.Ouvre < 0) { float B = KPortee; for (int32 i = 0; i < Coffres.Num(); ++i) { if (Coffres[i].bLa) { const float D = FVector::Dist2D(P, Coffres[i].P); if (D < B && !(Coffres[i].bDedans && AMobaBati::Mur(GetWorld(), P, Coffres[i].P))) { B = D; C.Ouvre = i; } } } C.OuvreT = 0; if (C.Ouvre < 0) { return; } if (H->bMonte) { Descend(H, false); } }
	const FVector V = Coffres[C.Ouvre].P - P; H->FaceTo(Coffres[C.Ouvre].P, Dt); C.OuvreT += Dt; const int32 S = Coffres[C.Ouvre].Sorte; if (C.OuvreT < KOuvre[S]) { return; }
	const int32 i = C.Ouvre; const FVector Ici = Coffres[i].P; C.Ouvre = -1; C.OuvreT = 0; Enleve(i); if (H->Montre()) { AMobaFx::Spark(this, Ici + FVector(0, 0, 45), S == 0 ? KOr : Couleur(S + 1), S ? 1.3f : 0.9f); MobaFlux::Pas(this, Ici, 1.2f); Moba::Sound(this, TEXT("Il_coffre"), Ici, 0.7f); }
	const int32 Nb = S + 1; for (int32 k = 0; k < Nb; ++k) { Prend(C, Tire(C, S)); if (k == 0) { ++C.Coffres; } }
	FMobaButin O; O.Type = ETrouv::Or; O.N = FMath::RandRange(12, 26) * (S == 2 ? 6 : (S == 1 ? 2 : 1)); Prend(C, O); if (FMath::FRand() < (S == 0 ? 0.26f : 0.65f)) { FMobaButin Po; Po.Type = ETrouv::Potion; Prend(C, Po); } if (S == 2) { FMobaButin E; E.Type = ETrouv::Elixir; E.Rar = 2; Prend(C, E); }
}
void AMobaSurvie::Jette(const FMobaButin& B, const FVector& P, int32 k)
{
	FSol S; S.B = B; S.T = 60; const float A = k * 2.4f + FMath::FRand() * 0.6f; S.P = Sol(FVector2D(P) + FVector2D(FMath::Cos(A), FMath::Sin(A)) * (70 + 28 * k), 300); AuSol.Add(S); if (AuSol.Num() > 260) { AuSol.RemoveAt(0); }
}
void AMobaSurvie::Ramasse(float Dt)
{
	SolT -= Dt; if (SolT > 0) { return; } SolT = 0.2f; for (FSol& S : AuSol) { S.T -= 0.2f; }
	for (int32 i = AuSol.Num() - 1; i >= 0; --i)
	{
		if (AuSol[i].T <= 0) { AuSol.RemoveAt(i); continue; }
		for (FCombattant& C : Tous) { AMobaHero* H = C.H.Get(); if (!H || H->bDead || H->Vol > 0 || FVector::DistSquared2D(H->GetActorLocation(), AuSol[i].P) > 115 * 115 || !Utile(H, AuSol[i].B)) { continue; } const FMobaButin B = AuSol[i].B; if (H->Montre()) { AMobaFx::Spark(this, AuSol[i].P + FVector(0, 0, 30), Couleur(B.Rar), 0.7f); } if (FMobaPour Pr(H); H->bPlayer) { Moba::Sound2D(this, TEXT("Te_ramasse"), 0.5f); } AuSol.RemoveAt(i); Prend(C, B); break; }
	}
}
/** La vie ne revient plus toute seule : le repos rend un tiers au plus, le reste vient des potions et des sources. */
void AMobaSurvie::Rend(FCombattant& C, float Dt)
{
	AMobaHero* H = C.H.Get(); const float PV = H->Stats.HP; if (H->HP >= C.Plafond) { C.Plafond = H->HP; return; } C.Plafond = FMath::Min(C.Plafond, PV);
	if (GetWorld()->GetTimeSeconds() - H->LastCombatTime > 6 && !Dehors(H->GetActorLocation())) { H->HP = FMath::Min(C.Plafond, H->HP + PV * 0.08f * Dt); }
}
void AMobaSurvie::Largue()
{
	FColis L; L.P = Hasard(C1, FMath::Max(600.f, R1 * 0.7f)); FCoffre K; K.P = L.P; K.Cap = FMath::FRand() * 360; K.Region = RegionDe(L.P); K.Sorte = 2; K.Inst = Caisses[2]->AddInstance(FTransform(FRotator::ZeroRotator, L.P - FVector(0, 0, 3000), FVector(0.01f)), true); L.Coffre = Coffres.Add(K); Colis.Add(L);
	Jeu()->Announce(K.Region >= 0 ? FString::Printf(TEXT("Un trésor descend du ciel : %s"), *Regions[K.Region].Nom) : FString(TEXT("Un trésor descend du ciel")), KOr);
}
void AMobaSurvie::NouvelleVague()
{
	TArray<int32> L; for (int32 i = 0; i < Regions.Num(); ++i) { if (!HorsSuivant(Regions[i].P, -Regions[i].R * 0.5f)) { L.Add(i); } } if (!L.Num()) { return; }
	for (int32 k = 0; k < 4 && L.Num(); ++k)
	{
		const int32 j = Rand(L.Num()), R = L[j]; L.RemoveAtSwap(j); TArray<int32> Libre; for (int32 i = 0; i < Coffres.Num(); ++i) { if (!Coffres[i].bLa && Coffres[i].Region == R && Coffres[i].Sorte < 2) { Libre.Add(i); } }
		for (int32 n = 0; n < 10 && Libre.Num(); ++n) { const int32 q = Rand(Libre.Num()); Pose(Libre[q], n < 2 ? 1 : 0); Libre.RemoveAtSwap(q); } Repousses.Add({ Regions[R].P, 60.f });
	}
	Jeu()->Announce(TEXT("De nouveaux coffres sont apparus : regardez la carte"), KOr);
}

// ================================================================= Marchands
int32 AMobaSurvie::EtalPres(const AMobaHero* H, float R) const { if (!H || H->bDead || H->Vol > 0) { return -1; } for (int32 i = 0; i < Etals.Num(); ++i) { if (FVector::Dist2D(H->GetActorLocation(), Etals[i].P) < R) { return i; } } return -1; }
bool AMobaSurvie::Offre(const AMobaHero* H, int32 i, FMobaButin& B, int32& Cout, FString& Refus) const
{
	const FCombattant* C = Trouve(H); Refus.Reset(); Cout = 0; B = FMobaButin(); if (!C || i < 0 || i >= NbOffres) { return false; }
	if (i == 8) { B.Type = ETrouv::Potion; Cout = 45; if (H->Potions() >= 5 || (H->Items.Num() >= KSac && !H->Items.Contains(0))) { Refus = TEXT("Sac plein"); } }
	else if (i == 9) { B.Type = ETrouv::Elixir; B.Rar = 2; Cout = 220; if (H->Items.Num() >= KSac) { Refus = TEXT("Sac plein"); } }
	else
	{
		const int32 Q = i < 4 ? C->Q[i] : C->Eq[i - 4]; B.Type = i; B.Rar = FMath::Min(3, i == 3 ? FMath::Max(2, Q + 1) : Q + 1); if (Q >= 3) { Refus = TEXT("Au plus haut"); return false; }
		FMobaButin V = B; V.Rar = Q; Cout = Prix(B) - (Q >= 0 && !(i == 3 && Q < 2) ? Prix(V) / 2 : 0); if (B.Rar > 1 + Etape) { Refus = TEXT("Après la prochaine fermeture"); }
	}
	if (Refus.IsEmpty() && H->Gold < Cout) { Refus = TEXT("Pas assez d’or"); } return Refus.IsEmpty();
}
bool AMobaSurvie::Achete(AMobaHero* H, int32 i)
{
	FMobaButin B; int32 Cout = 0; FString R; FCombattant* C = Trouve(H); if (!C || EtalPres(H) < 0 || !Offre(H, i, B, Cout, R)) { return false; } if (FMobaOrdre::Part(EOrdre::Etal, i)) { return true; }
	H->Gold -= Cout; const float Reste = H->Gold; Prend(*C, B, false); H->Gold = Reste; if (FMobaPour Pr(H); H->bPlayer) { Moba::Sound2D(this, TEXT("Il_etal"), 0.6f); } return true;      // la reprise de l'ancien est deja dans le prix
}

// ================================================================= Montures
void AMobaSurvie::Selle(AMobaHero* H, bool bMonte, TMap<TObjectPtr<AMobaHero>, TObjectPtr<USkeletalMeshComponent>>& Montures, UAnimSequence* Assis)
{
	if (!H) { return; }
	if (!bMonte) { if (TObjectPtr<USkeletalMeshComponent>* X = Montures.Find(H)) { (*X)->SetVisibility(false); (*X)->SetComponentTickEnabled(false); if (Assis && !H->bDead) { H->GetMesh()->SetAnimationMode(EAnimationMode::AnimationBlueprint); } } return; }
	FString Court;
	if (USkeletalMesh* SK = UMobaBeteAnim::Corps(TEXT("C_Monture"), Court))
	{
		USkeletalMeshComponent* K = nullptr; if (TObjectPtr<USkeletalMeshComponent>* X = Montures.Find(H)) { K = *X; }
		if (!K)
		{
			K = NewObject<USkeletalMeshComponent>(H); K->SetupAttachment(H->GetRootComponent()); K->SetRelativeLocation(FVector(0, 0, -H->GetCapsuleComponent()->GetUnscaledCapsuleHalfHeight())); K->SetCollisionEnabled(ECollisionEnabled::NoCollision); K->SetCanEverAffectNavigation(false); Moba::Marque(K); K->SetBoundsScale(1.6f);
			K->VisibilityBasedAnimTickOption = EVisibilityBasedAnimTickOption::OnlyTickPoseWhenRendered; K->SetSkeletalMeshAsset(SK); K->SetAnimInstanceClass(UMobaBeteAnim::StaticClass()); K->RegisterComponent(); Montures.Add(H, K);
		}
		K->SetVisibility(true); K->SetComponentTickEnabled(true); if (UMobaBeteAnim* B = Cast<UMobaBeteAnim>(K->GetAnimInstance())) { B->Prepare(Court); B->Geste(EGeste::Appel, 0.7f); }
		if (Assis) { H->GetMesh()->PlayAnimation(Assis, true); }
	}
}
void AMobaSurvie::EnSelle(AMobaHero* H)
{
	if (!H || H->bDead || H->Vol > 0 || H->bMonte) { return; } H->bMonte = true; Harnache(H, true);
	if (H->Montre()) { MobaFlux::Pas(this, H->Ground(), 2); } Moba::Sound(this, TEXT("Il_monture"), H->GetActorLocation(), 0.4f);
}
void AMobaSurvie::Descend(AMobaHero* H, bool bChoc)
{
	if (!H || !H->bMonte) { return; } H->bMonte = false; Harnache(H, false);
	if (H->Montre()) { MobaFlux::Pas(this, H->Ground(), 1.6f); } if (bChoc) { H->Ralentit(0.3f, 1.f); }
}

// ================================================================= Coups et morts
void AMobaSurvie::Blesse(AMobaUnit* V, AMobaUnit* Src, float Total)
{
	if (FCombattant* A = Src ? Trouve(AMobaGameMode::Auteur(Src)) : nullptr) { if (V->IsHero()) { A->Degats += Total; } if (AMobaHero* H = A->H.Get()) { Descend(H, false); } }
	AMobaHero* H = Cast<AMobaHero>(V); FCombattant* C = Trouve(H); if (!C) { return; } C->Plafond = FMath::Min(C->Plafond, FMath::Max(0.f, H->HP) + H->Stats.HP / 3); if (Src) { Descend(H, true); C->TouchePar = Jeu()->MatchTime; }
}
void AMobaSurvie::Mort(AMobaUnit* V, AMobaHero* KH)
{
	AMobaGameMode* G = Jeu(); FCombattant* K = Trouve(KH);
	if (const AMobaMonster* M = Cast<AMobaMonster>(V))
	{
		if (!K || !M->bCampLeader) { return; } const FVector P = M->GetActorLocation(); const bool bGros = M->Grand(), bMoyen = !bGros && M->GoldValue() >= 60;
		FMobaButin O; O.Type = ETrouv::Or; O.N = bGros ? 220 : (bMoyen ? 85 : 45); Prend(*K, O); const int32 Nb = bGros ? 3 : (bMoyen ? 1 : (FMath::FRand() < 0.35f ? 1 : 0));
		for (int32 i = 0; i < Nb; ++i) { FMobaButin B = Tire(*K, bGros ? 2 : 1); if (!bGros && !bMoyen) { B.Rar = FMath::Min(B.Rar, 1); if (!Utile(KH, B)) { B = FMobaButin(); B.Type = ETrouv::Potion; } } Jette(B, P, i); }
		if (M->Type == EMobaMonsterType::Boss) { G->Announce(FString::Printf(TEXT("%s a terrassé %s"), *KH->DisplayName, *M->NomPropre()), KOr); } return;
	}
	AMobaHero* H = Cast<AMobaHero>(V); FCombattant* C = Trouve(H); if (!C || C->bFini) { return; }
	const FVector P = H->Ground(); C->Tombe = P; C->Ouvre = -1; if (H->Vol > 0) { H->Vol = 0; H->SetActorEnableCollision(true); } if (H->bMonte) { Descend(H, false); }
	Croix.Add({ P, 75.f });
	// Ce qu'il laisse : ses plus belles pieces, une potion, une part de son or, et un endroit ou souffler
	TArray<FMobaButin> L; for (int32 i = 0; i < 8; ++i) { FMobaButin B; B.Type = i; B.Rar = i < 4 ? C->Q[i] : C->Eq[i - 4]; if (B.Rar >= (i == 3 ? 2 : 0)) { L.Add(B); } } L.Sort([](const FMobaButin& A, const FMobaButin& B) { return A.Rar > B.Rar; });
	int32 k = 0; for (; k < FMath::Min(L.Num(), 4); ++k) { Jette(L[k], P, k); } FMobaButin Po; Po.Type = ETrouv::Potion; Jette(Po, P, k++); FMobaButin O; O.Type = ETrouv::Or; O.N = FMath::RoundToInt(H->Gold * 0.6f) + 20; Jette(O, P, k); H->Gold *= 0.4f; Soins.Add({ P, 15.f });
	if (K && K != C) { FMobaButin Pr; Pr.Type = ETrouv::Or; Pr.N = 80; Prend(*K, Pr); }
	--Vivants; C->bFini = true; C->Place = Vivants + 1; C->RetourT = 3.5f;
	if (Moba::Essai()) { UE_LOG(LogMoba, Display, TEXT("ELIMINE %s place=%d t=%.0f par=%s force=%d elim=%d degats=%.0f coffres=%d toile=%d"), *H->DisplayName, C->Place, G->MatchTime, KH ? *KH->DisplayName : TEXT("la toile"), Puissance(H), H->Kills, C->Degats, C->Coffres, Dehors(P) ? 1 : 0); }
	if (Vivants <= 1)
	{
		for (FCombattant& X : Tous) { if (!X.bFini) { X.Place = 1; AMobaHero* W = X.H.Get(); if (!W) { continue; } bFinie = true; UE_LOG(LogMoba, Display, TEXT("DERNIER DEBOUT %s t=%.0f force=%d elim=%d coffres=%d humeur=%d niveau=%d"), *W->DisplayName, G->MatchTime, Puissance(W), W->Kills, X.Coffres, X.Humeur, X.Force); G->EndMatch(Moba::Serveur() ? W->Team : (W->bPlayer ? EMobaTeam::Blue : EMobaTeam::Red), W->GetActorLocation()); return; } }
	}
	else if (Vivants == 10 || Vivants == 5 || Vivants == 3 || Vivants == 2) { G->Announce(FString::Printf(TEXT("Il reste %d combattants"), Vivants), FLinearColor(1, 0.85f, 0.5f)); }
}

// ================================================================= Joueur
bool AMobaSurvie::Clic(AMobaHero* H, const FVector& P, bool bPremier)
{
	FCombattant* C = Trouve(H); if (!C || H->bDead) { return false; }
	if (Moba::Miroir())          // le serveur decide ; ici on montre seulement ou l'on a clique
	{
		if (H->Vol > 0) { if (H->Vol < 3 && (bPremier || H->Vol == 2)) { FMobaOrdre::Part(EOrdre::Clic, bPremier ? 1 : 0, &P); if (bPremier) { MobaFlux::Clic(this, P, KOr, 60); } } return true; }
		if (!bPremier) { return false; } C->VersEtal = -1; const FVector Ou = H->Ground(); bool bLieu = false;
		for (const FLieu& E : Tremplins) { bLieu |= E.CD <= 0 && FVector::Dist2D(Ou, E.P) < 170 && FVector::Dist2D(P, E.P) > 420; }
		for (const FCoffre& K : Coffres) { if (!bLieu && K.bLa && FVector::Dist2D(P, K.P) < 95) { bLieu = true; MobaFlux::Clic(this, K.P, KOr, 60); } }
		for (int32 i = 0; i < Etals.Num() && !bLieu; ++i) { if (FVector::Dist2D(P, Etals[i].P) < 190) { bLieu = true; C->VersEtal = i; MobaFlux::Clic(this, Etals[i].P, KOr, 90); } }
		for (const FLieu& E : Fontaines) { if (!bLieu && FVector::Dist2D(P, E.P) < 130) { bLieu = true; MobaFlux::Clic(this, E.P, KVert, 80); } }
		return bLieu && FMobaOrdre::Part(EOrdre::Clic, 1, &P);
	}
	if (H->Vol == 1) { if (bPremier && Jeu()->MatchTime > 1) { C->Vers = Sol(FVector2D(P)); C->bVers = true; Saute(H); MobaFlux::Clic(this, C->Vers, KOr, 60); } return true; }
	if (H->Vol == 2)
	{
		const FVector Ici = H->GetActorLocation(); const float Portee = FMath::Max(300.f, (Ici.Z - Moba::FloorZ(this, Ici)) / 230 * KPlane * 0.9f); FVector D = P - Ici; D.Z = 0; C->Vers = Sol(FVector2D(Ici + D.GetClampedToMaxSize(Portee))); if (bPremier) { MobaFlux::Clic(this, C->Vers, KOr, 60); } return true;
	}
	if (H->Vol > 0) { return true; } if (!bPremier) { return false; }
	const FVector Ici = H->Ground(); auto Devant = [&Ici](const FVector& Q, float R) { return Q + (Ici - Q).GetSafeNormal2D() * R; };
	for (FLieu& E : Tremplins) { if (E.CD <= 0 && FVector::Dist2D(Ici, E.P) < 170 && FVector::Dist2D(P, E.P) > 420) { E.CD = 60; const FVector D = (P - Ici).GetClampedToMaxSize2D(2600); Bondit(*C, Sol(FVector2D(Ici + D), 700)); return true; } }
	// Dans une maison, on se place du bon cote du mur
	auto Cote = [&](const FCoffre& K) { FVector B = Devant(K.P, 95); if (!K.bDedans) { return B; } float M = 1e9f; for (int32 i = -1; i < 12; ++i) { const FVector Q = i < 0 ? B : K.P + FRotator(0, i * 30.f, 0).Vector() * 95; FVector N; const float D = i < 0 ? 0 : FVector::Dist2D(Q, Ici); if (D < M && !AMobaBati::Mur(GetWorld(), K.P, Q) && Moba::NavNear(this, Q, N) && FVector::Dist2D(N, Q) < 30) { M = D; B = N; if (i < 0) { break; } } } return M < 1e8f ? B : K.P; };
	for (const FCoffre& K : Coffres) { if (K.bLa && FVector::Dist2D(P, K.P) < 95) { if (FVector::Dist2D(Ici, K.P) < KPortee - 10 && !(K.bDedans && AMobaBati::Mur(GetWorld(), Ici, K.P))) { H->OrderStop(); } else { H->OrderMove(Cote(K)); } MobaFlux::Clic(this, K.P, KOr, 60); return true; } }
	for (int32 i = 0; i < Etals.Num(); ++i) { if (FVector::Dist2D(P, Etals[i].P) < 190) { C->VersEtal = i; H->OrderMove(Etals[i].P + FRotator(0, Etals[i].CD, 0).Vector() * 230); MobaFlux::Clic(this, Etals[i].P, KOr, 90); return true; } }
	for (const FLieu& E : Fontaines) { if (FVector::Dist2D(P, E.P) < 130) { H->OrderMove(Devant(E.P, 150)); MobaFlux::Clic(this, E.P, KVert, 80); return true; } }
	C->VersEtal = -1; return false;
}

// ================================================================= Ordinateur
/** Loin du joueur et sans personne en vue, un champion reflechit moins souvent. */
float AMobaSurvie::Lenteur(const AMobaHero* H) const
{
	const FCombattant* C = Trouve(H); if (!C || C->Vu.IsValid()) { return 1; } float D = 1e9f; for (const AMobaHero* J : Jeu()->Heroes) { if (J && J->bPlayer) { D = FMath::Min(D, (float)FVector::Dist2D(H->GetActorLocation(), J->GetActorLocation())); } } if (D > 1e8f) { return 1; } return D > 7000 ? 3.2f : (D > 3500 ? 1.8f : 1.f);
}
FVector AMobaSurvie::Etapes(const FVector& De, const FVector& Vers) const
{
	const float D = FVector::Dist2D(De, Vers); if (D < 4200) { return Vers; } FVector But = Vers; const int32 N = Regions.Num(), A = Region1(De), B = Region1(Vers);
	if (A >= 0 && B >= 0 && A != B) { const int32 S = Prochain[A * N + B]; if (S >= 0 && FVector::Dist2D(Regions[S].P, Vers) < D + 3000) { But = Regions[S].P; } }
	const FVector V = But - De; return V.Size2D() > 4200 ? Sol(FVector2D(De + V.GetSafeNormal2D() * 3800), 1500) : (But.Equals(Vers) ? Vers : Sol(FVector2D(But), 1500));
}
bool AMobaSurvie::Bloque(FCombattant& C, AMobaHero* H)
{
	const FVector P = H->GetActorLocation(); C.FixeT += C.Ecoule;
	if (C.FixeT > 1.6f) { const float M = FVector::Dist2D(P, C.FixeP); C.FixeP = P; C.FixeT = 0; if (M < 80 && H->RecallT <= 0 && H->CanMove()) { if (++C.Fixe >= 2) { C.Fixe = 0; C.DetourT = 2.4f; C.Detour = Hasard(FVector2D(P), 1300); C.But = 0; } } else { C.Fixe = 0; } }
	if (C.DetourT > 0) { C.DetourT -= C.Ecoule; H->OrderMove(C.Detour); return true; } return false;
}
void AMobaSurvie::Va(FCombattant& C, AMobaHero* H, const FVector& P, bool bVite)
{
	if (H->RecallT > 0) { C.FixeT = 0; return; } const float D = FVector::Dist2D(H->GetActorLocation(), P), Calme = GetWorld()->GetTimeSeconds() - H->LastCombatTime;
	if (!H->bMonte && D > (bVite ? 1300 : 2100) && Calme > 3.5f && H->CanMove() && !Dehors(H->GetActorLocation(), -400)) { H->StartRecall(); C.FixeT = 0; return; }
	if (Bloque(C, H)) { return; }
	for (FLieu& E : Tremplins) { if (E.CD <= 0 && D > 3200 && FVector::Dist2D(H->GetActorLocation(), E.P) < 170) { E.CD = 60; Bondit(C, Sol(FVector2D(H->Ground() + (P - H->Ground()).GetSafeNormal2D() * 2500), 900)); return; } }
	H->OrderMove(Etapes(H->Ground(), P));
}
void AMobaSurvie::Fuit(FCombattant& C, AMobaHero* H, const FVector& Danger)
{
	const FVector P = H->Ground(); FVector D = (P - Danger).GetSafeNormal2D(); FVector Q = P + D * 1500; if (Dehors(Q, 400) || HorsSuivant(Q)) { D = (D * 0.55f + (FVector(C1.X, C1.Y, 0) - P).GetSafeNormal2D()).GetSafeNormal2D(); Q = P + D * 1500; }
	if (Bloque(C, H)) { return; } if (!H->bMonte && FVector::Dist2D(P, Danger) > 1000 && GetWorld()->GetTimeSeconds() - H->LastCombatTime > 3) { if (H->RecallT <= 0) { H->StartRecall(); } return; } if (H->RecallT <= 0) { H->OrderMove(Sol(FVector2D(Q), 900)); }
}
bool AMobaSurvie::Bataille(FCombattant& C, AMobaHero* H, AMobaHero* Foe, float FoeD)
{
	C.But = 9; C.FixeT = 0; if (H->RecallT > 0) { H->CancelRecall(); } if (H->bMonte) { if (FoeD > 900) { H->OrderMove(Foe->Ground()); return true; } Descend(H, false); }
	if ((C.Force > 0 || FMath::FRand() < 0.5f) && H->BotFight(Foe)) { return true; }
	const FVector P = H->Ground(), D = (P - Foe->Ground()).GetSafeNormal2D(); const float Po = H->Stats.Range;
	// Tireurs et mages gardent leurs distances entre deux coups ; les meilleurs se decalent sans cesse
	if (H->Def().bRanged && !H->PretAFrapper() && !H->Arme()) { if (FoeD < Po * 0.55f && !Foe->Def().bRanged) { H->OrderMove(Sol(FVector2D(P + D * 380), 300)); return true; } if (C.Force == 2) { const float Cote = FMath::Fmod(Jeu()->MatchTime + C.Humeur, 3.f) < 1.5f ? 1.f : -1.f; H->OrderMove(Sol(FVector2D(P + FVector(-D.Y, D.X, 0) * Cote * 190 + D * (FoeD < Po * 0.8f ? 60 : -60)), 300)); return true; } }
	H->OrderAttack(Foe); return true;
}
bool AMobaSurvie::Emplette(FCombattant& C, AMobaHero* H)
{
	bool bFait = false; static const int32 Ordre[8] = { 0, 1, 2, 4, 5, 7, 6, 3 };
	for (int32 k = 0; k < 6; ++k) { int32 Choix = -1, Moins = 99999; for (int32 i : Ordre) { FMobaButin B; int32 Cout = 0; FString R; if (Offre(H, i, B, Cout, R) && Cout < Moins) { Moins = Cout; Choix = i; } } if (Choix < 0 || !Achete(H, Choix)) { break; } bFait = true; }
	while (H->Potions() < 2 && Achete(H, 8)) { bFait = true; } return bFait;
}
/** Prochain but : objet au sol, coffre, marchand, camp, tresor, ou vers le centre a venir. */
bool AMobaSurvie::Choisit(FCombattant& C, AMobaHero* H, const FVector& P)
{
	AMobaGameMode* G = Jeu(); const int32 Moi = (int32)(&C - Tous.GetData()); const float T = G->MatchTime, HPf = H->HP / H->Stats.HP; float Mieux = 1e9f; C.But = 0; C.ButI = -1; C.ButT = 25;
	auto Prend1 = [&](int32 But, int32 I, const FVector& Q, float Note) { if (Note < Mieux) { Mieux = Note; C.But = But; C.ButI = I; C.ButP = Q; } };
	auto Sur = [&](const FVector& Q) { return !Dehors(Q, 300) && !(HorsSuivant(Q) && (bFerme || ToileT < 40)); };
	for (const FSol& S : AuSol) { const float D = FVector::Dist2D(P, S.P); if (D < 2200 && Utile(H, S.B) && Sur(S.P)) { Prend1(4, -1, S.P, D * 0.45f); } }
	const float Loin = C.Coffres < 5 ? 6500 : 4500;
	for (int32 i = 0; i < Coffres.Num(); ++i)
	{
		FCoffre& K = Coffres[i]; if (!K.bLa) { continue; } const float D = FVector::Dist2D(P, K.P); if (D > Loin || !Sur(K.P)) { continue; }
		if (K.Pour >= 0 && K.Pour != Moi && K.PourT > T) { const AMobaHero* A = Tous[K.Pour].H.Get(); if (A && !A->bDead && FVector::Dist2D(A->GetActorLocation(), K.P) < D) { continue; } }
		Prend1(1, i, K.P, D * (K.Sorte == 2 ? 0.35f : (K.Sorte == 1 ? 0.6f : 1.f)) * (C.Humeur == 0 ? 0.85f : (Puissance(H) > 12 ? 1.6f : 1.f)));
	}
	for (const FColis& L : Colis) { const float D = FVector::Dist2D(P, L.P); if (D < 6500 && (C.Humeur == 1 || C.Humeur == 3) && HPf > 0.6f) { Prend1(8, -1, L.P + FVector(FMath::FRandRange(-350.f, 350.f), FMath::FRandRange(-350.f, 350.f), 0), D * 0.6f); } }
	{ int32 Bon = 0; for (int32 i = 0; i < 8; ++i) { FMobaButin B; int32 Cout = 0; FString R; Bon += Offre(H, i, B, Cout, R); } if (Bon > 0) { for (int32 i = 0; i < Etals.Num(); ++i) { const float D = FVector::Dist2D(P, Etals[i].P); if (D < 6500 && Sur(Etals[i].P)) { Prend1(2, i, Etals[i].P + FRotator(0, Etals[i].CD, 0).Vector() * 240, D * (Bon > 2 ? 0.5f : 0.9f)); } } } }
	if (HPf > 0.72f && Puissance(H) >= 5) { for (int32 i = 0; i < G->Camps.Num(); ++i) { const AMobaCamp* X = G->Camps[i]; if (!X || !X->IsAlive()) { continue; } const bool bBoss = X->Type == EMobaMonsterType::Boss; const float D = FVector::Dist2D(P, X->GetActorLocation()); if (D < 3600 && Sur(X->GetActorLocation()) && (!bBoss || Puissance(H) > 14)) { Prend1(3, i, X->GetActorLocation(), D * 1.4f + 500); } } }
	if (C.But == 1) { Coffres[C.ButI].Pour = Moi; Coffres[C.ButI].PourT = T + 25; }
	if (C.But) { return true; }
	// Rien a prendre : les chasseurs vont vers le bruit, les autres vers le prochain cercle
	C.But = 6; C.ButT = 22; AMobaHero* Pres = nullptr; float D1 = C.Humeur == 1 || Ardeur > 1.15f ? 7500 : (C.Humeur == 3 ? 4000 : 0);
	for (AMobaHero* O : G->Heroes) { if (O && O != H && !O->bDead && O->Vol == 0 && Sur(O->GetActorLocation())) { if (O->bPlayer && T < 240) { continue; } const float D = FVector::Dist2D(P, O->GetActorLocation()); if (D < D1) { D1 = D; Pres = O; } } }
	C.ButP = Pres && FMath::FRand() < 0.75f ? Hasard(FVector2D(Pres->GetActorLocation()), 500) : Hasard(C1, FMath::Max(400.f, R1 * (C.Humeur == 2 ? 0.95f : 0.7f))); return true;
}

void AMobaSurvie::Pense(AMobaHero* H)
{
	AMobaGameMode* G = Jeu(); FCombattant* X = Trouve(H); if (!G || !X || H->bDead || H->Vol > 0) { return; }
	FCombattant& C = *X; const float T = G->MatchTime; C.Ecoule = C.Pense > 0 ? FMath::Min(1.5f, float(T - C.Pense)) : 0.2f; C.Pense = T; const FVector P = H->Ground(); const float HPf = H->HP / H->Stats.HP, Moi = HPf * (8 + Puissance(H));
	// Qui est la, a portee de vue
	AMobaHero* Foe = nullptr; float Note = 1e9f; int32 Nb = 0;
	for (AMobaHero* O : G->Heroes)
	{
		if (!O || O == H || O->bDead || O->Vol > 0) { continue; } const float D = FVector::Dist2D(P, O->GetActorLocation()); if (D > 1250 || !O->CanBeTargetedBy(H)) { continue; } ++Nb;
		// Au debut, pas plus de deux adversaires a la fois sur la personne qui joue
		if (O->bPlayer && !O->bBot && T < 180 && D > 420) { int32 Sur = 0; for (const FCombattant& A : Tous) { Sur += A.H.Get() != H && A.But == 9 && A.Vu.Get() == O && A.H.IsValid() && !A.H->bDead; } if (Sur >= 2) { continue; } }
		const float S = D * (0.5f + O->HP / O->Stats.HP) * (H->RecentAttackers.Contains(O) ? 0.65f : 1.f); if (S < Note) { Note = S; Foe = O; }
	}
	const float FoeD = Foe ? FVector::Dist2D(P, Foe->GetActorLocation()) : 1e9f;
	if (Foe != C.Vu.Get()) { C.Vu = Foe; C.VuT = Foe ? FMath::FRandRange(0.45f, 0.75f) - 0.17f * C.Force : 0; } C.VuT -= C.Ecoule; C.FuiteT -= C.Ecoule; C.ButT -= C.Ecoule;
	const bool bDehors = Dehors(P, 150); const float Reste = FVector2D::Distance(FVector2D(P), C1) - R1 * 0.92f; const bool bPresse = Reste > 0 && (bFerme || ToileT < Reste / 330 + 14);
	if (Nb || HPf < 0.95f) { if (C.Force > 0 || FMath::FRand() < 0.3f) { H->BotInvo(Foe, FoeD); H->BotObjets(Foe, FoeD); } }
	if (HPf < 0.62f && H->PotionT <= 0 && H->Potions() > 0 && (HPf < 0.4f || !Foe)) { H->BoitPotion(); }

	// Se battre, ou filer
	if (Foe && C.VuT <= 0 && !(bDehors && HPf < 0.75f))
	{
		static const float Envie[5] = { 0.95f, 1.30f, 0.80f, 1.05f, 1.00f }; const float Fp = Foe->HP / Foe->Stats.HP; float R = Moi / FMath::Max(0.1f, Fp * (8 + Puissance(Foe))) * Envie[C.Humeur] * Ardeur;
		bool bMele = false; for (const auto& A : Foe->RecentAttackers) { bMele |= A.Key.IsValid() && A.Key.Get() != H && GetWorld()->GetTimeSeconds() - A.Value < 4; } if (C.Humeur == 3 && (Fp < 0.55f || bMele)) { R *= 1.4f; } if (C.Humeur == 4 && H->BrushId >= 0) { R *= 1.25f; } if (Nb >= 3 && !bMele) { R *= 0.8f; } if (Fp < 0.25f && HPf > 0.3f) { R *= 1.5f; } if (C.FuiteT > 0) { R *= 0.72f; }
		if (R > 0.93f || (FoeD < 330 && R > 0.68f)) { Bataille(C, H, Foe, FoeD); return; }
		if (FoeD < 1050 || C.FuiteT > 0) { C.FuiteT = 3.5f; C.But = 0; if (FoeD < 550 && FMath::FRand() < 0.4f && !H->bMonte && H->BotFight(Foe)) { return; } Fuit(C, H, Foe->Ground()); return; }
	}
	if (bDehors || bPresse) { C.But = 5; const FVector2D D = (FVector2D(P) - C1).GetSafeNormal(); Va(C, H, Sol(C1 + D * R1 * 0.72f), true); return; }

	// Souffler : potion, source, ou un moment immobile
	if (HPf < 0.6f && !Foe)
	{
		const FLieu* S = nullptr; float B = 3000; for (const FLieu& E : Fontaines) { const float D = FVector::Dist2D(P, E.P); if (E.CD <= 0 && D < B && !Dehors(E.P, 200) && !(HorsSuivant(E.P) && ToileT < 40)) { B = D; S = &E; } }
		if (S) { C.But = 0; Va(C, H, S->P + (P - S->P).GetSafeNormal2D() * 160, false); return; }
		if (H->HP < C.Plafond * 0.94f && Reste < 0) { C.FixeT = 0; if (H->Order != EMobaOrder::Idle) { H->OrderStop(); } return; }
	}
	if (C.Ouvre >= 0) { C.FixeT = 0; return; }
	if (EtalPres(H) >= 0) { Emplette(C, H); if (C.But == 2) { C.But = 0; } }

	bool bBon = C.ButT > 0; const float D = FVector::Dist2D(P, C.ButP);
	switch (C.But) { case 1: bBon &= Coffres.IsValidIndex(C.ButI) && Coffres[C.ButI].bLa; break; case 2: break; case 3: bBon &= G->Camps.IsValidIndex(C.ButI) && G->Camps[C.ButI]->IsAlive() && HPf > 0.4f; break; case 4: bBon &= D > 60; break; case 6: case 8: bBon &= D > 260; break; default: bBon = false; }
	if (!bBon) { Choisit(C, H, P); }
	if (C.But == 1 && FVector::Dist2D(P, C.ButP) < KPortee - 25 && !(Coffres.IsValidIndex(C.ButI) && Coffres[C.ButI].bDedans && AMobaBati::Mur(GetWorld(), P, C.ButP))) { C.FixeT = 0; if (H->Order != EMobaOrder::Idle) { H->OrderStop(); } return; }
	if (C.But == 3 && FVector::Dist2D(P, C.ButP) < 800)
	{
		AMobaUnit* M = nullptr; float B = 1300; for (AMobaUnit* U : G->Units) { AMobaMonster* Q = Cast<AMobaMonster>(U); if (IsValid(Q) && !Q->bDead && Q->Camp.Get() == G->Camps[C.ButI]) { const float E = FVector::Dist2D(P, Q->GetActorLocation()); if (E < B) { B = E; M = Q; } } }
		if (M) { C.FixeT = 0; C.ButT = FMath::Max(C.ButT, 3.f); if (H->bMonte) { Descend(H, false); } H->BotVoie(M); if (H->PendingSlot < 0) { H->OrderAttack(M); } return; }
	}
	Va(C, H, C.ButP, false);
}

// ================================================================= Partie en ligne : ce que chacun recoit
namespace
{
	void Plan(FMobaPli& A, FVector2D& P) { float X = P.X, Y = P.Y; A.Q16(X, 1.6f); A.Q16(Y, 1.6f); if (A.bLit) { P = FVector2D(X, Y); } }
	template<class T> int32 Combien(FMobaPli& A, TArray<T>& L, int32 Max) { int32 N = FMath::Min(L.Num(), Max); A.Nb(N); N = FMath::Clamp(N, 0, Max); return N; }
}
void AMobaSurvie::PlieToile(FMobaPli& A)
{
	Plan(A, C0); Plan(A, C1); A.Q16(R0, 1.6f); A.Q16(R1, 1.6f); A.Nb(Etape); A.B(bFerme); int32 T = FMath::CeilToInt(FMath::Min(ToileT, 9999.f)); A.Nb(T); A.Nb(Vivants); if (A.bLit) { Etape = FMath::Clamp(Etape, 0, KNb); ToileT = T >= 9999 ? 1e9f : T; }
	const TArray<FColis> Avant = Colis; int32 N = Combien(A, Colis, 8); if (A.bLit) { Colis.SetNum(N); }
	for (int32 i = 0; i < N; ++i) { FColis& L = Colis[i]; int32 S = FMath::CeilToInt(L.T); MobaMiroir::Lieu(A, L.P); A.Nb(S); A.Nb(L.Coffre); if (A.bLit) { L.T = S; for (const FColis& V : Avant) { if (V.Coffre == L.Coffre && FMath::Abs(V.T - S) < 1.5f) { L.T = V.T; } } } }
	for (TArray<FCroix>* C : { &Croix, &Repousses }) { N = Combien(A, *C, 60); if (A.bLit) { C->SetNum(N); } for (int32 i = 0; i < N; ++i) { FCroix& X = (*C)[i]; int32 S = FMath::CeilToInt(X.T / 5); MobaMiroir::Lieu(A, X.P); A.Nb(S); if (A.bLit) { X.T = S * 5; } } }
}
void AMobaSurvie::PlieLieux(FMobaPli& A)
{
	TArray<FPorteur> P = Porteurs; int32 N = Combien(A, P, 4); if (A.bLit) { P.SetNum(N); } for (int32 i = 0; i < N; ++i) { MobaMiroir::Lieu(A, P[i].A); MobaMiroir::Lieu(A, P[i].B); A.R(P[i].Duree); }
	TArray<FLieu> E = Etals; N = Combien(A, E, 64); if (A.bLit) { E.SetNum(N); } for (int32 i = 0; i < N; ++i) { MobaMiroir::Lieu(A, E[i].P); A.Nb(E[i].Region); A.Q16(E[i].CD, 0.1f); }
	for (TArray<FLieu>* L : { &Fontaines, &Tremplins }) { for (FLieu& X : *L) { bool bPret = X.CD <= 0; A.B(bPret); if (A.bLit) { X.CD = bPret ? 0 : 1; } } }
	if (!A.bLit || !A.Bon()) { return; }
	if (!Etals.Num() && E.Num()) { Etals = E; for (const FLieu& X : Etals) { MonteEtal(X); } }
	if (!Porteurs.Num() && P.Num()) { Porteurs = P; for (FPorteur& X : Porteurs) { X.Duree = FMath::Clamp(X.Duree, 5.f, 200.f); if (Jeu()->MatchTime < X.Duree) { MontePorteur(X); } } }
}
/** Deux bits par coffre : absent, ordinaire, riche, tombe du ciel. */
void AMobaSurvie::PlieCoffres(FMobaPli& A)
{
	int32 N = Coffres.Num(); A.Nb(N); if (A.bLit && (!A.Bon() || N < NbLus || N > NbLus + 200)) { return; }
	TArray<uint8> E; E.SetNumZeroed(N); if (!A.bLit) { for (int32 i = 0; i < N; ++i) { E[i] = Coffres[i].bLa ? Coffres[i].Sorte + 1 : 0; } }
	for (int32 i = 0; i < N; i += 4) { uint8 B = 0; for (int32 k = 0; k < 4 && i + k < N; ++k) { B |= (E[i + k] & 3) << (2 * k); } A.V(B); for (int32 k = 0; k < 4 && i + k < N; ++k) { E[i + k] = (B >> (2 * k)) & 3; } }
	for (int32 i = NbLus; i < N; ++i) { FCoffre K; if (Coffres.IsValidIndex(i)) { K = Coffres[i]; } MobaMiroir::Lieu(A, K.P); A.Q16(K.Cap, 0.1f); if (A.bLit && A.Bon() && !Coffres.IsValidIndex(i)) { K.Sorte = 2; K.Region = RegionDe(K.P); Coffres.Add(K); } }
	if (!A.bLit || !A.Bon()) { return; }
	for (int32 i = 0; i < N && i < Coffres.Num(); ++i) { const int32 S = E[i] - 1; FCoffre& K = Coffres[i]; if (S < 0) { if (K.bLa) { Enleve(i); } } else if (!K.bLa || K.Sorte != S) { if (K.bLa) { Enleve(i); } Pose(i, S); } }
}
void AMobaSurvie::PlieCombattant(FMobaPli& A, int32 i)
{
	FCombattant Vide; FCombattant& C = Tous.IsValidIndex(i) ? Tous[i] : Vide; for (int32 k = 0; k < 4; ++k) { int8 Q = (int8)C.Q[k], E = (int8)C.Eq[k]; A.V(Q); A.V(E); if (A.bLit) { C.Q[k] = FMath::Clamp<int32>(Q, -1, 3); C.Eq[k] = FMath::Clamp<int32>(E, -1, 3); } }
	A.B(C.bFini); A.Nb(C.Place); A.Nb(C.Porteur);
}
void AMobaSurvie::PlieSol(FMobaPli& A, AMobaHero* H)
{
	TArray<FSol> L; if (!A.bLit) { for (const FSol& S : AuSol) { if (L.Num() < 60 && FVector::DistSquared2D(S.P, H->GetActorLocation()) < 3500.0 * 3500.0) { L.Add(S); } } }
	int32 N = Combien(A, L, 60); if (A.bLit) { L.SetNum(N); } for (FSol& S : L) { uint8 T = (uint8)S.B.Type, R = (uint8)S.B.Rar; A.V(T); A.V(R); A.Nb(S.B.N); MobaMiroir::Lieu(A, S.P); if (A.bLit) { S.B.Type = FMath::Min<int32>(T, ETrouv::Or); S.B.Rar = FMath::Min<int32>(R, 3); S.T = 60; } }
	if (A.bLit && A.Bon()) { AuSol = MoveTemp(L); }
}
void AMobaSurvie::PlieMoi(FMobaPli& A, AMobaHero* H)
{
	FCombattant Vide; FCombattant* X = Trouve(H); FCombattant& C = X ? *X : Vide; int32 Pl = FMath::CeilToInt(C.Plafond), De = FMath::RoundToInt(C.Degats); A.Nb(Pl); A.Nb(C.Ouvre); A.Q16(C.OuvreT, 0.01f); A.Q16(C.RetourT, 0.05f); A.B(C.bVers); MobaMiroir::Lieu(A, C.Vers); MobaMiroir::Lieu(A, C.Tombe); A.Nb(De); A.Nb(C.Coffres);
	if (A.bLit) { C.Plafond = Pl; C.Degats = De; if (!Coffres.IsValidIndex(C.Ouvre)) { C.Ouvre = -1; } }
}

/** Chez un joueur : tout ce qui bouge entre deux nouvelles du serveur. */
void AMobaSurvie::AvanceMiroir(float Dt)
{
	AMobaGameMode* G = Jeu(); if (!G || !Tous.Num()) { return; } if (ToileT < 1e8f) { ToileT = FMath::Max(0.f, ToileT - Dt); } BougePorteurs();
	for (FColis& L : Colis) { L.T -= Dt; if (Coffres.IsValidIndex(L.Coffre) && !Coffres[L.Coffre].bLa && L.T > 0 && L.T < 8) { FCoffre& K = Coffres[L.Coffre]; const FTransform T(FRotator(0, K.Cap + L.T * 25, 0), K.P + FVector(0, 0, L.T * 330), FVector(0.8f)); if (K.Inst < 0) { K.Inst = Caisses[2]->AddInstance(T, true); } else { Caisses[2]->UpdateInstanceTransform(K.Inst, T, true, true, true); } } }
	for (FCroix& X : Croix) { X.T -= Dt; } for (FCroix& X : Repousses) { X.T -= Dt; } for (FAvis& A : Avis) { A.Age += Dt; } Avis.RemoveAll([](const FAvis& A) { return A.Age > 5; });
	for (FCombattant& C : Tous) { if (C.bFini && C.SautT < 3.5f && (C.SautT += Dt) >= 3.5f) { if (AMobaHero* H = C.H.Get()) { H->SetActorHiddenInGame(true); } } }
	if (AMobaHero* H = G->PlayerHero; H && !H->bDead && H->Vol == 0) { if (FCombattant* C = Trouve(H)) { EtalOuvert(*C, H); } }
}
