#include "MobaNuee.h"
#include "MobaArena.h"
#include "MobaBeteAnim.h"
#include "MobaCartes.h"
#include "MobaClient.h"
#include "MobaCompagnons.h"
#include "MobaFx.h"
#include "MobaGameMode.h"
#include "MobaHero.h"
#include "MobaParticules.h"
#include "MobaPaysage.h"
#include "MobaPlayerController.h"
#include "MobaVision.h"
#include "Components/CapsuleComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/World.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/WorldSettings.h"
#include "Materials/MaterialInstanceDynamic.h"

namespace
{
	/** PV et AD : en part de la bete ordinaire du moment. Tir : garde ses distances. */
	struct FSorteN { const TCHAR* Cle; const TCHAR* Nom; const TCHAR* Modele; float PV, AD, Vit, Taille, Rayon, Tete; bool bTir; };
	const FSorteN KS[] = {
		{ TEXT("decousu"), TEXT("Décousu"), TEXT("SM_C_Decousu"), 1.00f, 1.00f, 232, 1.00f, 34, 195, false },
		{ TEXT("flecheur"), TEXT("Flécheur décousu"), TEXT("SM_C_Flecheur"), 0.75f, 0.90f, 205, 1.00f, 32, 195, true },
		{ TEXT("nocturin"), TEXT("Nocturin"), TEXT("SM_C_Nocturin"), 0.55f, 0.75f, 318, 0.90f, 32, 205, false },
		{ TEXT("loup"), TEXT("Brumeloup"), TEXT("SM_C_Brumeloup"), 1.10f, 1.10f, 326, 0.74f, 42, 140, false },
		{ TEXT("louvard"), TEXT("Chef de meute"), TEXT("SM_C_Brumeloup"), 1.10f, 1.20f, 300, 1.00f, 60, 185, false },
		{ TEXT("rapace"), TEXT("Rapace grise"), TEXT("SM_C_Rapace"), 0.90f, 1.00f, 336, 0.80f, 40, 145, false },
		{ TEXT("tisserelle"), TEXT("Tisserelle"), TEXT("SM_C_Tisserelle"), 0.62f, 0.75f, 335, 1.00f, 40, 95, false },
		{ TEXT("suintant"), TEXT("Suintant"), TEXT("SM_C_Suintant"), 1.45f, 1.00f, 176, 1.00f, 46, 120, false },
		{ TEXT("vasard"), TEXT("Vasard"), TEXT("SM_C_Vasard"), 2.30f, 1.30f, 180, 0.72f, 48, 110, false },
		{ TEXT("roncier"), TEXT("Roncier"), TEXT("SM_C_Roncier"), 3.20f, 1.50f, 158, 0.56f, 52, 155, false },
		{ TEXT("taupard"), TEXT("Taupard"), TEXT("SM_C_Taupard"), 1.90f, 1.30f, 205, 0.95f, 44, 160, false },
		{ TEXT("gardeau"), TEXT("Gardeau"), TEXT("SM_C_Gardeau"), 1.40f, 1.50f, 190, 0.78f, 78, 240, false },
		{ TEXT("golem"), TEXT("Golem"), TEXT("SM_Golem"), 1.40f, 1.50f, 185, 1.05f, 62, 200, false },
		{ TEXT("crapaud"), TEXT("Crapaud des lanternes"), TEXT("SM_C_Crapaud"), 1.40f, 1.40f, 195, 0.85f, 78, 170, false },
		{ TEXT("belier"), TEXT("Bélier des cendres"), TEXT("SM_C_Belier"), 1.50f, 1.60f, 215, 0.62f, 80, 215, false },
		{ TEXT("ravaudeur"), TEXT("le Ravaudeur"), TEXT("SM_C_Ravaudeur"), 1, 2.1f, 235, 1.00f, 135, 480, false },
		{ TEXT("vouivre"), TEXT("la Vouivre des dunes"), TEXT("SM_C_Vouivre"), 1, 2.1f, 245, 1.05f, 185, 440, false },
		{ TEXT("silure"), TEXT("le vieux Silure"), TEXT("SM_C_Silure"), 1, 2.4f, 0, 0.95f, 210, 540, false },
		{ TEXT("colosse"), TEXT("le Colosse des cendres"), TEXT("SM_C_Meulier"), 1, 2.3f, 205, 1.80f, 145, 430, false },
	};
	constexpr int32 NbS = UE_ARRAY_COUNT(KS);
	constexpr float KCase = 150, KCote = 21600; constexpr int32 KN = 144;      // quadrille de la foule
	const FLinearColor KDanger(1.f, 0.24f, 0.10f), KPerle(0.35f, 0.85f, 1.f), KOrN(1.f, 0.80f, 0.36f), KVieN(0.45f, 1.f, 0.55f);
	FVector2D Dir2(float A) { return FVector2D(FMath::Cos(A), FMath::Sin(A)); }
	float Al(float A, float B) { return FMath::FRandRange(A, B); }
	/** Les rendez-vous d'une partie, en secondes. */
	enum EQuoi : uint8 { Un_Defi, Une_Ruee, Un_Cercle, Un_Meneur };
	struct FMoment { float T; EQuoi Q; };
	const FMoment KMoments[] = { { 105, Un_Defi }, { 150, Une_Ruee }, { 210, Un_Cercle }, { 255, Un_Defi }, { 300, Un_Meneur }, { 365, Une_Ruee }, { 435, Un_Defi }, { 480, Un_Cercle }, { 540, Une_Ruee }, { 585, Un_Defi }, { 620, Un_Meneur }, { 690, Un_Cercle }, { 750, Un_Defi }, { 810, Une_Ruee }, { 850, Un_Cercle } };
}

int32 AMobaNuee::TerreChoisie = 0;
const TCHAR* AMobaNuee::NomBete(int32 S) { return S >= 0 && S < NbS ? KS[S].Nom : TEXT(""); }
int32 AMobaNuee::SorteDe(const FString& Cle) { for (int32 i = 0; i < NbS; ++i) { if (Cle == KS[i].Cle) { return i; } } return 0; }
float AMobaNuee::KPV() const { static const float K[3] = { 0.85f, 1.7f, 3.4f }; return K[FMath::Clamp(Jeu()->Difficulte, 0, 2)] * (0.72f + 0.28f * FMath::Max(1, Tous.Num())); }
float AMobaNuee::KAD() const { static const float K[3] = { 1.f, 1.45f, 2.1f }; return K[FMath::Clamp(Jeu()->Difficulte, 0, 2)]; }
float AMobaNuee::KOr() const { static const float K[3] = { 1.f, 1.5f, 2.25f }; return K[FMath::Clamp(Jeu()->Difficulte, 0, 2)]; }
float AMobaNuee::PvDe(float T) const { const float M_ = T / 60; return 26 * (1 + 0.55f * M_ + 0.17f * M_ * M_ + 0.044f * M_ * M_ * M_) * KPV(); }

// ================================================================= Une bete
AMobaBete::AMobaBete() { Kind = EMobaKind::Minion; Team = EMobaTeam::Red; AutoPossessAI = EAutoPossessAI::Disabled; GetCapsuleComponent()->InitCapsuleSize(30.f, 50.f); bFantome = true; UnitRadius = 34; }
void AMobaBete::BeginPlay()
{
	NumR = 0xE00000 + Rang; Super::BeginPlay(); SetActorTickEnabled(false); GetCharacterMovement()->SetComponentTickEnabled(false); GetMesh()->SetComponentTickEnabled(false); GetCapsuleComponent()->SetCollisionEnabled(ECollisionEnabled::NoCollision); Range();
}
void AMobaBete::Range() { bLa = false; bDead = true; bPris = false; if (AMobaGameMode* G = GM()) { G->UnregisterUnit(this); } SetActorHiddenInGame(true); bShown = false; if (bCorps && Corps && Grade > 0) { Corps->SetComponentTickEnabled(false); } }
void AMobaBete::Nait(int32 InSorte, uint8 InGrade, const FVector& Ici, AMobaNuee* N)
{
	const FSorteN& S = KS[FMath::Clamp(InSorte, 0, NbS - 1)]; const bool bNeuf = Sorte != InSorte || (Grade > 0) != (InGrade > 0); Sorte = InSorte; Grade = InGrade; static const float KG[4] = { 1.f, 1.42f, 1.75f, 1.f }; BaseScale = S.Taille * KG[Grade]; UnitRadius = S.Rayon * KG[Grade]; Tete = S.Tete * KG[Grade]; Vit = S.Vit; DisplayName = S.Nom;
	if (bNeuf && FApp::CanEverRender()) { ApplyModel(S.Modele, BaseScale); } Model->SetRelativeScale3D(FVector(BaseScale)); Model->SetRelativeRotation(FRotator::ZeroRotator); Model->SetRelativeLocation(FVector(0, 0, -50));
	bDead = false; bLa = true; Chute = 0; StunT = RootT = SlowT = SlowPct = RevealT = VuT = StealthT = CamoT = StaseT = IntouchT = InarretT = BuffMST = BuffAST = FaibleT = SoinT = BriseArmT = BriseRMT = ProtegeT = DuelT = 0; for (float& T : CCt) { T = 0; } Feux.Reset(); Boucliers.Reset(); Shield = 0; Bienfaits.Reset(); Marques.Reset(); bDashing = false; DashEnd = nullptr; Haut = 0; FlashT = 0; FlashV = 1; Elan = FVector2D::ZeroVector; for (float& T : Mord) { T = 0; } for (float& T : Flaque) { T = 0; }
	Coup = Al(0.1f, 0.5f); PenseT = 0; TexteT = TexteS = 0; SautT = Al(2.f, 5.f); Cible = -1; Tangue = 0; Bouge = 0; Vers = FVector2D::ZeroVector; bInvulnerable = false; Team = EMobaTeam::Red;
	if (AMobaGameMode* G = GM()) { G->RegisterUnit(this); } SetActorLocation(Ici + FVector(0, 0, 50)); SetActorHiddenInGame(false); bShown = true; bVisibleToEnemy = true; N->Habille(this);
}
/** Un sort, une attaque ou une brulure l'acheve. */
void AMobaBete::Die(AMobaUnit* Killer)
{
	if (bDead) { return; } AMobaGameMode* G = GM(); AMobaNuee* N = G ? G->Nuee() : nullptr; if (!N) { return; } AMobaHero* H = AMobaGameMode::Auteur(Killer); int32 Qui = -1; for (int32 i = 0; i < N->Tous.Num(); ++i) { if (H && N->Tous[i].H.Get() == H) { Qui = i; } } if (H && !H->bDead) { H->Acheve(this); } N->Tombe(this, Qui);
}
void AMobaBete::TombeMiroir() {}

// ================================================================= Entrer
void AMobaNuee::Prepare()
{
	Mur.Init(false, NbCases * NbCases); for (int32 y = 0; y < NbCases; ++y) { for (int32 x = 0; x < NbCases; ++x) { Mur[y * NbCases + x] = FMath::Max(FMath::Abs(x - 128), FMath::Abs(y - 128)) > 112 || !M->Passe(FIntPoint(x - 128, y - 128), true); } }
	const int32 N = Moba::Carte().Champions(); Tous.SetNum(N); Cases.Tete.Init(-1, KN * KN); for (TArray<uint8>& D : Dist) { D.Init(255, NbCases * NbCases); } for (const FVector2D& P : Zone(0).Piliers) { FMachine X; X.P = P; Machines.Add(X); }
	for (FJoueur& J : Tous) { J.Humeur = FMath::FRand() * 6; }
}
FVector AMobaNuee::Arrivee(int32 K) { const float A = K * 2 * PI / 4 + PI / 2; return Pres(Zone(0).C + Dir2(A) * 150, 900); }
void AMobaNuee::Besoins(TArray<FString>& L) const
{
	Super::Besoins(L); for (const TCHAR* X : { TEXT("SM_E_Perle"), TEXT("SM_E_Piece"), TEXT("SM_E_SoinP"), TEXT("SM_E_AimantP"), TEXT("SM_E_MineP"), TEXT("SM_E_Bobine"), TEXT("SM_E_Colis"), TEXT("SM_E_ColisR"), TEXT("SM_E_Couteau"), TEXT("SM_E_Meule"), TEXT("SM_E_Croissant"), TEXT("SM_E_Papillon"), TEXT("SM_E_Corbeau"), TEXT("SM_E_Automate"), TEXT("SM_E_Comete"), TEXT("SM_P_Carreau"), TEXT("SM_P_Dague"), TEXT("SM_E_LanceG"), TEXT("SM_E_PotFeu"), TEXT("SM_E_Ronce"), TEXT("SM_E_Prisme"), TEXT("SM_P_Etoile"), TEXT("SM_P_Boulet") }) { L.AddUnique(X); }
}
/** Les betes entrent peu a peu pendant le chargement : rien ne saccade une fois dedans. */
void AMobaNuee::Approche(float Dt)
{
	Super::Approche(Dt); if (Super::Pret() && Crees < 150) { const FMobaTerreN& T = LaTerre(); for (int32 k = 0; k < 5 && Crees < 150; ++k, ++Crees) { static const uint8 Part_[10] = { 0, 0, 1, 0, 2, 0, 1, 3, 0, 2 }; const int32 S = SorteDe(T.Betes[Part_[Crees % 10] % T.Betes.Num()]); if (AMobaBete* B = GetWorld()->SpawnActorDeferred<AMobaBete>(AMobaBete::StaticClass(), FTransform(FVector(0, 0, -3000)))) { B->Rang = Foule.Num(); B->FinishSpawning(FTransform(FVector(0, 0, -3000))); Foule.Add(B); B->Nait(S, 0, FVector(0, 0, -3000), this); B->Range(); } } }
}
bool AMobaNuee::Pret() const { return Super::Pret() && Crees >= 150; }
float AMobaNuee::Part() const { return Super::Part() * 0.6f + 0.4f * Crees / 150.f; }
void AMobaNuee::Remplit(int32 (&S)[2]) const { S[0] = Invo::Celerite; S[1] = Invo::Eclair; }
void AMobaNuee::Depart()
{
	AMobaGameMode* G = Jeu(); const FMobaNueeD& T = Moba::Nuee(); if (G->Heroes.Num() != Tous.Num()) { Tous.SetNum(FMath::Clamp(G->Heroes.Num(), 1, 4)); for (FJoueur& J : Tous) { J.Humeur = FMath::FRand() * 6; } } for (int32 i = 0; i < Tous.Num() && i < G->Heroes.Num(); ++i)
	{
		FJoueur& J = Tous[i]; AMobaHero* H = G->Heroes[i]; J.H = H; if (Moba::Miroir()) { if (i == 0) { G->Announce(LaTerre().Nom, KOrN); if (AMobaPlayerController* Pc = Cast<AMobaPlayerController>(GetWorld()->GetFirstPlayerController())) { Pc->bCamLocked = true; } } continue; } if (!H) { continue; } FMemory::Memzero(H->Runes); H->bRunes = false; H->Gold = 0; H->Balise = -1; H->BaliseN = 0; H->Items.Reset(); H->Etat.Reset(); H->bRiposte = true;
		if (!Moba::Serveur()) { const FMobaProfil& P = FMobaProfil::Moi(); for (int32 k = 0; k < FMath::Min(20, T.Atelier.Num()); ++k) { J.Atelier[k] = (uint8)FMath::Clamp(P.Atelier[k], 0, T.Atelier[k].Rangs); } } else if (G->Gens.IsValidIndex(i)) { for (int32 k = 0; k < FMath::Min(20, T.Atelier.Num()); ++k) { J.Atelier[k] = (uint8)FMath::Clamp<int32>(G->Gens[i].Atelier[k], 0, T.Atelier[k].Rangs); } }
		static const TCHAR* Cl[6] = { TEXT("s_combattant"), TEXT("s_tireur"), TEXT("s_mage"), TEXT("s_assassin"), TEXT("s_tank"), TEXT("s_soutien") }; static const TCHAR* Ro[6] = { TEXT("Combattant"), TEXT("Tireur"), TEXT("Mage"), TEXT("Assassin"), TEXT("Tank"), TEXT("Soutien") }; int32 C = 0; for (int32 k = 0; k < 6; ++k) { if (H->Def().Role.Contains(Ro[k])) { C = k; break; } }
		FArme A; A.I = (int16)FMath::Max(0, T.ArmeDe(Cl[C])); J.Armes.Add(A); Additionne(J); J.Relances = 2 + (int32)J.V[EBon::Relances]; J.Vies = (int32)J.V[EBon::Vies] + (G->Difficulte == 0 ? 1 : 0); H->RecomputeStats(); H->HP = H->Stats.HP; H->Mana = H->Stats.Mana;
	}
	if (Moba::Miroir()) { return; } Besoin = 5 * (0.55f + 0.45f * Tous.Num()); Grandit(); Champ(); ReelAvant = FPlatformTime::Seconds(); FParse::Value(FCommandLine::Get(), TEXT("MobaNueeT="), Temps);
	if (AMobaPlayerController* PC = Cast<AMobaPlayerController>(GetWorld()->GetFirstPlayerController())) { PC->bCamLocked = true; }
	G->Announce(LaTerre().Nom, KOrN); UE_LOG(LogMoba, Display, TEXT("NUEE : %s, difficulte %d, %d champions, %d betes pretes"), *LaTerre().Nom, G->Difficulte, Tous.Num(), Foule.Num());
	// Essais : armes et niveau donnes d'avance
	FString Q; if (FParse::Value(FCommandLine::Get(), TEXT("MobaArmes="), Q)) { TArray<FString> L; Q.ParseIntoArray(L, TEXT("+")); FJoueur& J = Tous[0]; J.Armes.Reset(); for (const FString& X : L) { const bool bE = X.StartsWith(TEXT("e_")) || X.StartsWith(TEXT("v_")); const int32 I = bE ? T.Evolutions.IndexOfByPredicate([&](const FMobaArmeN& A) { return A.Cle == X; }) : T.ArmeDe(X); if (I < 0) { continue; } FArme A; A.I = (int16)(bE ? T.Evolutions[I].De : I); A.Niv = bE ? 5 : 3; A.bEvo = bE; J.Armes.Add(A); } }
	int32 Nv = 0, Of = 0; FParse::Value(FCommandLine::Get(), TEXT("MobaNueeN="), Nv); FParse::Value(FCommandLine::Get(), TEXT("MobaOffre="), Of); if (Nv > 1)
	{
		while (Niveau < Nv) { Gagne(Besoin - XP + 0.01f); } for (FJoueur& J : Tous) { for (int32 n = 0; n < 200 && (J.AChoisir > 0 || J.PactesDus > 0); ++n) { Propose(J); int32 B = 0; for (int32 k = 0; k < J.Offre.Num(); ++k) { const uint8 So = J.Offre[k].Sorte, Sb = J.Offre[B].Sorte; if (So == 2 || (Sb != 2 && So < Sb)) { B = k; } } Prend(J, B); } if (J.H.IsValid()) { J.H->RecomputeStats(); J.H->HP = J.H->Stats.HP; } }
	}
	for (FJoueur& J : Tous) { if (Of == 1) { J.AChoisir = 1; } else if (Of == 2) { J.PactesDus = 1; } } if (Of == 3) { OuvreCoffre(0); }
}

// ================================================================= Le terrain, pour la foule
bool AMobaNuee::Bouche(const FVector2D& P) const { const int32 x = FMath::FloorToInt32(P.X / 100) + 128, y = FMath::FloorToInt32(P.Y / 100) + 128; return x < 0 || y < 0 || x >= NbCases || y >= NbCases || Mur[y * NbCases + x]; }
bool AMobaNuee::Direct(const FVector2D& A, const FVector2D& B) const { const FVector2D D = B - A; const int32 N = FMath::CeilToInt32(D.Size() / 60); for (int32 i = 1; i < N; ++i) { if (Bouche(A + D * ((double)i / N))) { return false; } } return true; }
/** Distance de chaque case a chaque champion, en contournant les rochers. */
void AMobaNuee::Champ()
{
	static TArray<int32> File; for (int32 k = 0; k < FMath::Min(4, Tous.Num()); ++k)
	{
		const AMobaHero* H = Tous[k].H.Get(); if (!H || H->bDead) { continue; } const FVector2D P(H->GetActorLocation()); ChampO[k] = P; TArray<uint8>& D = Dist[k]; FMemory::Memset(D.GetData(), 255, D.Num()); const int32 x0 = FMath::Clamp(FMath::FloorToInt32(P.X / 100) + 128, 1, NbCases - 2), y0 = FMath::Clamp(FMath::FloorToInt32(P.Y / 100) + 128, 1, NbCases - 2); File.Reset(); File.Add(y0 * NbCases + x0); D[File[0]] = 0;
		for (int32 i = 0; i < File.Num(); ++i)
		{
			const int32 c = File[i]; const uint8 d = D[c]; if (d >= 46) { break; } static const int32 V[4] = { 1, -1, NbCases, -NbCases }; bool bL[4]; for (int32 q = 0; q < 4; ++q) { const int32 n = c + V[q]; bL[q] = !Mur[n]; if (bL[q] && D[n] == 255) { D[n] = d + 1; File.Add(n); } }
			for (int32 q = 0; q < 2; ++q) { for (int32 r = 2; r < 4; ++r) { const int32 n = c + V[q] + V[r]; if (bL[q] && bL[r] && !Mur[n] && D[n] == 255) { D[n] = d + 1; File.Add(n); } } }
		}
	}
}
FVector2D AMobaNuee::Pente(int32 Qui, const FVector2D& P) const
{
	const TArray<uint8>& D = Dist[FMath::Clamp(Qui, 0, 3)]; const int32 x = FMath::Clamp(FMath::FloorToInt32(P.X / 100) + 128, 1, NbCases - 2), y = FMath::Clamp(FMath::FloorToInt32(P.Y / 100) + 128, 1, NbCases - 2); float Mi = D[y * NbCases + x]; FVector2D O = (ChampO[FMath::Clamp(Qui, 0, 3)] - P).GetSafeNormal(); if (Mi >= 255) { Mi = 254; }
	for (int32 j = -1; j <= 1; ++j) { for (int32 i = -1; i <= 1; ++i) { if (!i && !j) { continue; } const int32 n = (y + j) * NbCases + x + i; if (Mur[n] || (i && j && (Mur[y * NbCases + x + i] || Mur[(y + j) * NbCases + x]))) { continue; } const float V = D[n] + (i && j ? 0.35f : 0.f); if (V < Mi) { Mi = V; O = (FVector2D((x + i - 128) * 100 + 50, (y + j - 128) * 100 + 50) - P).GetSafeNormal(); } } } return O;
}
void AMobaNuee::Quadrille()
{
	for (int32& T : Cases.Tete) { T = -1; } Cases.N = 0; for (int32 i = 0; i < Foule.Num(); ++i) { const AMobaBete* B = Foule[i]; if (!B || !B->bLa || B->bDead) { continue; } const FVector P = B->GetActorLocation(); const int32 x = FMath::Clamp(FMath::FloorToInt32((P.X + KCote / 2) / KCase), 0, KN - 1), y = FMath::Clamp(FMath::FloorToInt32((P.Y + KCote / 2) / KCase), 0, KN - 1); Cases.Suiv[i] = Cases.Tete[y * KN + x]; Cases.Tete[y * KN + x] = i; ++Cases.N; }
}
/** Un point ou faire naitre quelque chose : entre Mi et Ma d'un champion en vie, et qui le rejoint a pied. */
bool AMobaNuee::Endroit(FVector2D& P, float Mi, float Ma, float Cap)
{
	TArray<int32, TInlineAllocator<4>> V; for (int32 i = 0; i < Tous.Num(); ++i) { if (Tous[i].H.IsValid() && !Tous[i].H->bDead) { V.Add(i); } } if (!V.Num()) { return false; }
	for (int32 e = 0; e < 18; ++e)
	{
		const int32 q = V[FMath::RandHelper(V.Num())]; const FVector2D O(Tous[q].H->GetActorLocation()); const float A = Cap >= 0 ? Cap + Al(-0.5f, 0.5f) * (1 + e * 0.25f) : FMath::FRand() * 2 * PI; const FVector2D Q = O + Dir2(A) * Al(Mi, Ma); if (Q.Size() > Zone(0).R - 250 || Bouche(Q)) { continue; }
		const int32 c = (FMath::FloorToInt32(Q.Y / 100) + 128) * NbCases + FMath::FloorToInt32(Q.X / 100) + 128; if (q < 4 && Dist[q][c] == 255 && Ma < 4300) { continue; } bool bOk = true; for (int32 i : V) { bOk &= FVector2D::DistSquared(FVector2D(Tous[i].H->GetActorLocation()), Q) > FMath::Square(Mi * 0.85f); } if (bOk) { P = Q; return true; }
	}
	return false;
}

// ================================================================= La foule
AMobaBete* AMobaNuee::Lache(int32 Sorte, uint8 Grade, const FVector2D& P)
{
	AMobaBete* L = nullptr; for (AMobaBete* B : Foule) { if (B && !B->bLa && (B->Grade > 0) == (Grade > 0)) { if (B->Sorte == Sorte) { L = B; break; } if (!L) { L = B; } } }
	if ((!L || (L->Sorte != Sorte && Foule.Num() < MaxFoule - 40)) && Foule.Num() < MaxFoule - (Grade ? 0 : 14)) { if (AMobaBete* B = GetWorld()->SpawnActorDeferred<AMobaBete>(AMobaBete::StaticClass(), FTransform(Sol(P)))) { B->Rang = Foule.Num(); B->FinishSpawning(FTransform(Sol(P))); Foule.Add(B); L = B; } } if (!L) { return nullptr; }
	const FSorteN& S = KS[Sorte]; L->Nait(Sorte, Grade, Sol(P), this); L->Level = Niveau; static const float Kp[4] = { 1, 11, 34, 1 }, Ka[4] = { 1, 1.7f, 2.1f, 1 }; const float T = Temps / 60; FMobaStats& X = L->Stats; X = FMobaStats(); X.HP = PvDe(Temps) * S.PV * Kp[Grade]; if (Grade == 3) { X.HP = PvDe(Duree) * 72; }
	X.AD = L->Force = 6 * (1 + 0.68f * T) * S.AD * Ka[Grade] * KAD(); X.MS = S.Vit; X.AS = 1; X.Range = 60; L->HP = X.HP; L->Vit = S.Vit * (1 + 0.012f * T) * (Grade == 1 ? 0.92f : Grade == 2 ? 0.85f : 1.f) * Al(0.94f, 1.06f); ++EnVie; return L;
}
int32 AMobaNuee::SorteDuMoment() const
{
	const TArray<FString>& B = LaTerre().Betes; const float T = Temps / 60; const int32 Ph = FMath::FloorToInt32(Temps / 75); float P[4] = { 1.f, T > 1.2f ? 0.30f : 0.f, T > 2.6f ? 0.40f : 0.f, T > 4.5f ? 0.45f : 0.f }; if (T > 2.6f) { P[Ph % (T > 4.5f ? 4 : 3)] += 1.6f; }      // chaque minute a sa bete
	float S = 0; for (int32 i = 0; i < FMath::Min(4, B.Num()); ++i) { S += P[i]; } S *= FMath::FRand(); for (int32 i = 0; i < FMath::Min(4, B.Num()); ++i) { if ((S -= P[i]) <= 0) { return SorteDe(B[i]); } } return SorteDe(B[0]);
}
void AMobaNuee::Peuple(float Dt)
{
	float Fo = 0; for (const FJoueur& J : Tous) { Fo = FMath::Max(Fo, J.V[EBon::Foule]); } const float T = Temps / 60; const int32 But = FMath::Min(MaxFoule - 30, FMath::RoundToInt((18 + 13.5f * T) * (0.78f + 0.17f * Jeu()->Difficulte) * (0.7f + 0.3f * Tous.Num()) * (1 + Fo) * (Boss >= 0 ? 0.40f : 1.f)));
	FluxT -= Dt; if (FluxT > 0) { return; } FluxT = 0.35f; int32 N = FMath::Min(But - EnVie, 3 + FMath::FloorToInt32(T * 0.4f)); if (Temps < 3) { N = FMath::Min(N, 3); } for (int32 g = 0; g < 3 && N > 0; ++g)
	{
		FVector2D P; if (!Endroit(P, 1650, 2050)) { continue; } const int32 S = SorteDuMoment(), K = FMath::Min(N, FMath::RandRange(2, 5)); for (int32 k = 0; k < K; ++k) { const FVector2D Q = P + Dir2(FMath::FRand() * 6.28f) * Al(0, 170); if (!Bouche(Q)) { Lache(S, 0, Q); } } N -= K;
	}
}
void AMobaNuee::Tire(AMobaBete* B, const FVector2D& V, float Vi, float Deg, uint8 Mod) { FBalle X; X.P = FVector2D(B->GetActorLocation()) + V * (B->Radius() * 0.6f); X.V = V * Vi; X.Deg = Deg; X.Mod = Mod; X.R = Mod ? 34 : 24; X.Vie = 1500 / Vi + (Mod ? 1.5f : 0.f); X.Id = ProchaineId++; X.De = X.P; X.Ne = Jeu()->MatchTime; Balles.Add(X); }
void AMobaNuee::Menace(const FVector2D& P, float R, float Delai, float Deg) { FChute C; C.P = C.De = P; C.R = R; C.T = C.T0 = Delai; C.Deg = Deg; C.bNous = true; C.Style = 0; C.C = KDanger; C.Id = ProchaineId++; C.Quand = Jeu()->MatchTime + Delai; Chutes.Add(C); MobaFlux::Prepare(this, 0, Sol(P), R, KDanger, Delai); }
void AMobaNuee::Affaisse(AMobaBete* B, float Dt)
{
	B->Chute -= Dt; const float Du = B->Grade ? 1.5f : 0.42f, U = 1 - FMath::Clamp(B->Chute / Du, 0.f, 1.f); if (B->Chute <= 0) { B->Range(); return; } if (!B->Grade) { const float E = 1 - FMath::Square(1 - U); B->Model->SetRelativeRotation(FRotator(0, 0, B->Tangue * 82 * E)); B->Model->SetRelativeLocation(FVector(0, 0, -50 - 34 * U * U)); B->Model->SetRelativeScale3D(FVector(B->BaseScale) * FVector(1, 1, 1 - 0.45f * U * U)); } else { B->Model->SetRelativeLocation(FVector(0, 0, -50 - 90 * FMath::Square(FMath::Max(0.f, U - 0.55f) / 0.45f))); }
}
void AMobaNuee::MeneFoule(float Dt)
{
	static uint32 Image_ = 0; ++Image_; for (int32 i = 0; i < Foule.Num(); ++i)
	{
		AMobaBete* B = Foule[i]; if (!B || !B->bLa) { continue; }
		if (B->bDead)      // elle s'affaisse, puis revient au vestiaire
		{
			Affaisse(B, Dt); continue;
		}
		Conduis(B, Dt); if (B->bDead) { continue; }
		// Ecart entre voisines : un pas sur deux
		if (((i + Image_) & 1) == 0 && !B->Grade) { FVector2D P(B->GetActorLocation()), Q = P; int32 n = 0; Autour(P, 90, [&](AMobaBete* O) { if (O == B || n > 7) { return; } FVector2D D = P - FVector2D(O->GetActorLocation()); const float L = D.Size(), Mi = (B->Radius() + O->Radius()) * (O->Grade ? 1.f : 1.22f); if (L < Mi) { ++n; D = L > 1 ? D / L : Dir2(i * 2.4f); Q += D * (Mi - L) * (O->Grade ? 0.8f : 0.42f); } }); if (n && !Bouche(Q)) { FVector3d Z = Sol(Q); Z.Z += 50; B->SetActorLocation(Z); } }
	}
}
void AMobaNuee::Conduis(AMobaBete* B, float Dt)
{
	auto Dec = [Dt](float& V) { V = FMath::Max(0.f, V - Dt); }; Dec(B->StunT); Dec(B->RootT); if (B->SlowT > 0) { Dec(B->SlowT); if (B->SlowT <= 0) { B->SuiteLent(); } } Dec(B->RevealT); Dec(B->VuT); Dec(B->FaibleT); Dec(B->BriseArmT); Dec(B->BriseRMT); Dec(B->ProtegeT); Dec(B->StaseT); Dec(B->IntouchT); Dec(B->DuelT); Dec(B->Coup); for (float& T : B->CCt) { Dec(T); } for (float& T : B->Mord) { Dec(T); } for (float& T : B->Flaque) { Dec(T); }
	if (B->FlashT > 0 || B->FlashV > 0) { B->FlashT = FMath::Max(0.f, B->FlashT - Dt * 5); if (FMath::Abs(B->FlashT - B->FlashV) > 0.02f || B->FlashT <= 0) { B->FlashV = B->FlashT; for (UMaterialInstanceDynamic* D : B->ModelMats) { if (D) { D->SetScalarParameterValue(TEXT("Flash"), B->FlashT * 0.5f); } } } }
	if (B->Feux.Num() && (B->FeuNueeT -= Dt) <= 0) { B->FeuNueeT = 0.5f; const TArray<AMobaUnit::FFeu> L = B->Feux; for (AMobaUnit::FFeu& F : B->Feux) { F.T -= 0.5f; } B->Feux.RemoveAll([](const AMobaUnit::FFeu& F) { return F.T <= 0.01f; }); for (const AMobaUnit::FFeu& F : L) { FMobaHit H; H.Damage = F.DPS * FMath::Min(0.5f, F.T); H.bMagic = F.bMagie; H.bTrue = F.bVrai; H.bAbility = H.bRune = true; B->TakeHit(F.Src.Get(), H); if (B->bDead) { return; } } }
	if (B->Boucliers.Num()) { B->Shield = 0; for (AMobaUnit::FBouclier& X : B->Boucliers) { X.T -= Dt; } B->Boucliers.RemoveAll([](const AMobaUnit::FBouclier& X) { return X.T <= 0 || X.V <= 0; }); for (const AMobaUnit::FBouclier& X : B->Boucliers) { B->Shield += X.V; } }
	if (B->TexteS > 0 && (B->TexteT -= Dt) <= 0) { Jeu()->AddFloatingText(B, FString::FromInt(FMath::RoundToInt(B->TexteS)), FLinearColor(1, 0.93f, 0.78f), 0.95f); B->TexteS = 0; B->TexteT = 0.45f; }
	const FVector P0 = B->GetActorLocation(); const FVector2D P(P0); FVector2D N = P; const FSorteN& S = KS[B->Sorte]; float Lacet = B->GetActorRotation().Yaw; FVector2D Face = FVector2D::ZeroVector;
	// Projetee en l'air
	const float Hv = B->CCt[ECC::Air] > 0 && B->AirTotal > 0 ? FMath::Sin(PI * FMath::Clamp(1 - B->CCt[ECC::Air] / B->AirTotal, 0.f, 1.f)) * FMath::Clamp(B->AirTotal * 150.f, 60.f, 230.f) : 0.f; if (Hv != B->Haut) { B->Haut = Hv; B->Model->SetRelativeLocation(FVector(0, 0, -50 + Hv)); }
	if (B->bDashing) { const FVector2D D = FVector2D(B->DashDest) - P; const float Pas = B->DashSpeed * Dt; if (D.Size() <= Pas + 1) { N = FVector2D(B->DashDest); B->bDashing = false; if (B->DashEnd) { TFunction<void()> F = MoveTemp(B->DashEnd); B->DashEnd = nullptr; F(); } } else { N = P + D.GetSafeNormal() * Pas; } B->SetActorLocation(Sol(N) + FVector(0, 0, 50)); return; }
	B->PenseT -= Dt; if (B->PenseT <= 0)
	{
		B->PenseT = Al(0.24f, 0.38f); float Mi = 1e12f; int32 C = -1; for (int32 k = 0; k < Tous.Num(); ++k) { const AMobaHero* H = Tous[k].H.Get(); if (!H || H->bDead || (H->IsStealthed() && H->RevealT <= 0)) { continue; } const float D = FVector2D::DistSquared(P, FVector2D(H->GetActorLocation())) * (k == B->Cible ? 0.8f : 1.f); if (D < Mi) { Mi = D; C = k; } } B->Cible = (int8)C;
		if (C >= 0) { const FVector2D T(Tous[C].H->GetActorLocation()); B->bDroit = Mi < 9000000 && Direct(P, T); if (!B->bDroit) { B->Vers = Pente(C, P); }
			// Trop loin : elle revient par un autre cote
			if (Mi > FMath::Square(3300.f) && !B->Grade) { FVector2D Q; if (Endroit(Q, 1700, 2100)) { B->SetActorLocation(Sol(Q) + FVector(0, 0, 50)); B->bDroit = false; B->Vers = Pente(C, Q); return; } } }
	}
	const AMobaHero* T = Tous.IsValidIndex(B->Cible) ? Tous[B->Cible].H.Get() : nullptr; const bool bLibre = !B->Fige(); float Vi = B->Vit * (B->SlowT > 0 ? 1 - FMath::Clamp(B->SlowPct, 0.f, 0.9f) : 1.f); FVector2D V = FVector2D::ZeroVector; float Dt2 = 1e9f;
	if (B->CCt[ECC::Peur] > 0 || B->CCt[ECC::Charme] > 0) { if (const AMobaUnit* De = B->CCDe.Get()) { V = (FVector2D(De->GetActorLocation()) - P).GetSafeNormal() * (B->CCt[ECC::Peur] > 0 ? -1 : 1); Vi *= 0.6f; } }
	else if (T)
	{
		const FVector2D D = FVector2D(T->GetActorLocation()) - P; Dt2 = D.Size(); if (B->bDroit) { B->Vers = D / FMath::Max(1.f, Dt2); } V = B->Vers; Face = V; const float Bord_ = Dt2 - B->Radius() - T->Radius();
		// Chacune vient par son propre chemin : la foule arrive en nappe et entoure, au lieu de se suivre a la file
		if (B->Grade < 3 && Dt2 > 130) { const float Ec = FMath::Frac(B->Rang * 0.618034f) * 2 - 1, An = Ec * (B->bDroit ? 0.62f * FMath::Clamp((Dt2 - 130) / 700, 0.f, 1.f) : 0.30f); V = V.GetRotated(FMath::RadiansToDegrees(An)); }
		if (S.bTir && B->bDroit && Dt2 < 640) { if (Dt2 > 380) { V = FVector2D::ZeroVector; } else { V = V * -0.5f; } if (B->Coup <= 0 && bLibre && B->Grade < 2) { B->Coup = Al(2.3f, 3.1f); B->Bouge = 3; B->SautT = 0.5f; Tire(B, B->Vers, 560, B->Force, 0); } }
		else if (Bord_ < 12) { V = FVector2D::ZeroVector; }
		if (bLibre && Bord_ < 26 && B->Coup <= 0 && B->CCt[ECC::Desarme] <= 0)
		{
			B->Coup = B->Grade ? 1.1f : 1.0f; B->Bouge = 3; if (B->Grade < 1) { B->SautT = 0.5f; } if (UMobaBeteAnim* An = B->Bete()) { An->Coup(0.8f, 0.05f); } ++B->NbCoups; FMobaHit H; H.Damage = B->Force * (B->FaibleT > 0 ? 1 - B->Faible : 1.f); Recu[B->Grade ? 1 : 0] += const_cast<AMobaHero*>(T)->TakeHit(B, H); if (B->bDead) { return; }
		}
	}
	if (!B->Grade && B->Bouge == 3 && (B->SautT -= Dt) <= 0) { B->Bouge = 0; }
	// Une elite marque le sol devant elle
	if ((B->Grade == 1 || B->Grade == 2) && T && bLibre && Dt2 < 900 && (B->SautT -= Dt) <= 0) { B->SautT = B->Grade == 2 ? Al(3.2f, 4.4f) : Al(5.f, 7.f); Anime1(B, EGeste::Attaque2, 0.95f); const FVector2D Q = FVector2D(T->GetActorLocation()) + FVector2D(T->GetVelocity()) * 0.35f; Menace(Q, B->Grade == 2 ? 250 : 185, 0.95f, B->Force * 1.6f); if (B->Grade == 2) { for (int32 k = 0; k < 10; ++k) { Tire(B, Dir2(k * 2 * PI / 10 + Temps), 430, B->Force * 0.8f, 1); } } }
	if (!bLibre || B->RootT > 0 || (B->Grade == 3 && B->Bouge == 9)) { V = FVector2D::ZeroVector; } if (B->Grade == 3 && ChargeT > 0) { V = ChargeV; Vi = 980; Face = ChargeV; }
	N = P + V * Vi * Dt + B->Elan * Dt; B->Elan *= FMath::Exp(-7 * Dt); if (Bouche(N) && !Bouche(P)) { if (!Bouche(FVector2D(N.X, P.Y))) { N.Y = P.Y; } else if (!Bouche(FVector2D(P.X, N.Y))) { N.X = P.X; } else { N = P; B->PenseT = FMath::Min(B->PenseT, 0.05f); } B->bDroit = false; }
	if (!Face.IsNearlyZero() && bLibre) { const float Vo = FMath::RadiansToDegrees(FMath::Atan2(Face.Y, Face.X)); Lacet = FMath::FixedTurn(Lacet, Vo, Dt * (B->Grade ? 260 : 560)); } FVector Z = Sol(N); Z.Z += 50; B->SetActorLocationAndRotation(Z, FRotator(0, Lacet, 0));
}

// ================================================================= Mourir
void AMobaNuee::Anime1(AMobaBete* B, EGeste Q, float Du) { ++B->NbGestes; B->GesteQ = (uint8)Q; if (UMobaBeteAnim* An = B->Bete()) { An->Geste(An->A(Q) ? Q : EGeste::Attaque, Du); } }
void AMobaNuee::Tombe(AMobaBete* B, int32 Qui)
{
	if (!B || B->bDead) { return; } const FMobaParle Pa; B->bDead = true; B->HP = 0; B->Chute = B->Grade ? 1.5f : 0.42f; B->Tangue = FMath::RandBool() ? 1.f : -1.f; B->StunT = B->RootT = B->SlowT = 0; B->Feux.Reset(); B->Boucliers.Reset(); B->Shield = 0; B->DashEnd = nullptr; B->bDashing = false; --EnVie; ++Tues; const FVector2D P(B->GetActorLocation());
	if (B->TexteS > 0) { Jeu()->AddFloatingText(B, FString::FromInt(FMath::RoundToInt(B->TexteS)), FLinearColor(1, 0.93f, 0.78f), 1.05f); B->TexteS = 0; }
	if (Tous.IsValidIndex(Qui)) { FJoueur& J = Tous[Qui]; ++J.Tues; if (AMobaHero* H = J.H.Get()) { ++H->CS; if (J.V[EBon::Vampire] > 0 && !H->bDead) { H->HP = FMath::Min(H->Stats.HP, H->HP + J.V[EBon::Vampire]); } } }
	if (UMobaBeteAnim* An = B->Bete()) { An->Geste(EGeste::Mort, 1.1f); }
	const FVector S = Sol(P); if (B->Grade) { MobaFlux::Mort(this, S, KDanger, B->Radius(), true); Moba::Sound(this, TEXT("S_Boom"), S, 0.6f); } else { Grain(S + FVector(0, 0, 55), Img::Fumee, Pose::Face, FLinearColor(0.10f, 0.08f, 0.12f), 26, 62, 0.42f, 0.55f, 0); Grain(S + FVector(0, 0, 60), Img::Eclat, Pose::Face, FLinearColor(0.75f, 0.35f, 0.30f), 16, 30, 0.22f, 0.65f); }
	if (Defi.Genre == 1 && Defi.Proie == B->Rang) { Defi.Proie = -1; GagneDefi(true); }
	if (B->Grade == 0) { const float T = Temps / 60; const bool bG = FMath::FRand() < 0.02f * T; Seme(bG ? Perle2 : Perle1, P, bG ? 4.f : 1.f); if (FMath::FRand() < 0.022f) { Seme(Piece, P + Dir2(FMath::FRand() * 6) * 40, 1); } }
	else if (B->Grade < 3) { Seme(Perle3, P, B->Grade == 2 ? 30.f : 12.f); if (B->Grade == 2 || FMath::FRand() < 0.6f) { Seme(Coffre, P + FVector2D(60, 40), 1); } for (int32 k = 0; k < (B->Grade == 2 ? 8 : 3); ++k) { Seme(Piece, P + Dir2(k * 0.9f) * 110, B->Grade == 2 ? 4 : 2); } if (B->Grade == 2) { Jeu()->Announce(FString::Printf(TEXT("%s est tombé"), *B->DisplayName), KOrN); } }
	else { Boss = -1; ApresT = 2.6f; bGagne = true; for (AMobaBete* O : Foule) { if (O && O->bLa && !O->bDead) { Tombe(O, -1); } } bBalaye = true; Jeu()->Announce(FString::Printf(TEXT("%s est vaincu"), *B->DisplayName), KOrN); }
}
void AMobaNuee::Mort(AMobaUnit* V, AMobaHero* Par)
{
	AMobaHero* H = Cast<AMobaHero>(V); FJoueur* J = Trouve(H); if (!J || bFinie) { return; } ++H->Deaths; ++J->Chutes; J->ATerre = 0.01f; J->ReleveT = 0; const bool bVie = J->Vies > 0; if (bVie) { --J->Vies; } J->RetourT = bVie ? 2.2f : 15 + 9 * (J->Chutes - 1); J->ContactT = bVie ? 1.f : 0.f;
	if (Tous.Num() > 1 || bVie) { Jeu()->Announce(bVie ? FString::Printf(TEXT("%s se relève"), *H->DisplayName) : FString::Printf(TEXT("%s est à terre"), *H->DisplayName), bVie ? KOrN : KDanger, !bVie); } FluxT = FMath::Max(FluxT, 1.f);
}
/** Relever ceux qui sont tombes. ContactT vaut 1 quand un fil de secours joue. */
void AMobaNuee::AvanceCorps(float Dt)
{
	bool bAttend = false; for (FJoueur& J : Tous)
	{
		AMobaHero* H = J.H.Get(); if (!H || !H->bDead) { J.ATerre = 0; continue; } J.ATerre += Dt; bAttend |= J.ContactT > 0; const FVector2D P(H->GetActorLocation()); bool bAide = false; if (J.ContactT <= 0) { for (const FJoueur& O : Tous) { const AMobaHero* A = O.H.Get(); bAide |= A && !A->bDead && FVector2D::DistSquared(FVector2D(A->GetActorLocation()), P) < 220 * 220; } }
		J.ReleveT = bAide ? J.ReleveT + Dt : FMath::Max(0.f, J.ReleveT - Dt * 0.5f); J.RetourT -= Dt; const bool bSeul = Vivants() == 0; if (J.ReleveT < 2.2f && (J.RetourT > 0 || (bSeul && J.ContactT <= 0))) { continue; }
		const bool bFil = J.ContactT > 0; J.ContactT = 0; if (J.ReleveT < 2.2f && !bFil) { for (const FJoueur& O : Tous) { const AMobaHero* A = O.H.Get(); if (A && !A->bDead) { H->SetActorLocation(Pres(FVector2D(A->GetActorLocation()) + Dir2(J.Humeur) * 130, 700) + FVector(0, 0, 90)); break; } } }
		J.ReleveT = 0; J.ATerre = 0; Ranime(H, bFil ? 0.7f : 0.5f, 2.2f); const FVector2D Q(H->GetActorLocation()); const int32 Qui = (int32)(&J - Tous.GetData()); Eclat(Q, 720, PvDe(Temps) * 1.5f, Qui, -1, 420, 1.0f); MobaFlux::Onde(this, 4, Sol(Q), 640, H->Def().Accent, true);
	}
	if (ApresT < 0 && !bAttend && Vivants() == 0 && Tous.Num()) { ApresT = 2.0f; bGagne = false; } if (ApresT >= 0 && (ApresT -= Dt) < 0) { ApresT = -1; Finit(bGagne); }
}
void AMobaNuee::Finit(bool bG)
{
	if (bFinie) { return; } bFinie = true; bGagne = bG; if (bPause) { bPause = false; GetWorldSettings()->SetTimeDilation(Jeu()->AutoSpeed); } AMobaGameMode* G = Jeu(); FString L; const FMobaNueeD& T = Moba::Nuee(); for (FJoueur& J : Tous) { J.Or = (J.Or + Tues * 0.03f + (bG ? 120 : 0) + FMath::Min(Temps, (float)Duree) / 60 * 9) * KOr() * (1 + J.V[EBon::Or]); for (const FArme& A : J.Armes) { L += FString::Printf(TEXT(" %s%d:%.0f"), *(A.bEvo ? T.Evolutions[T.Armes[A.I].Evo].Cle : T.Armes[A.I].Cle), A.Niv, A.Donne); } }
	UE_LOG(LogMoba, Display, TEXT("NUEE FIN %s a %.0f s : niveau %d, %d betes, %.0f or |%s"), bG ? TEXT("gagnee") : TEXT("perdue"), Temps, Niveau, Tues, Tous.Num() ? Tous[0].Or : 0.f, *L); if (Moba::Serveur()) { for (const FJoueur& J : Tous) { if (AMobaHero* H = J.H.Get(); H && H->bPlayer) { FMobaDit::Fini(H, FMath::RoundToInt(J.Or)); } } } G->EndMatch(bG ? EMobaTeam::Blue : EMobaTeam::Red, G->PlayerHero ? G->PlayerHero->GetActorLocation() : Naissance());
}
void AMobaNuee::Acheve(bool bG) { Finit(bG); }

// ================================================================= Coups et statistiques
float AMobaNuee::Mesure(AMobaUnit* V, AMobaUnit* S, const FMobaHit& Hit)
{
	if (const FJoueur* J = Trouve(Cast<AMobaHero>(V))) { return (1 - FMath::Clamp(J->V[EBon::Armure], -0.8f, 0.78f)) * (J->Faveur[2] > 0 ? 0.12f : 1.f); }
	if (V->Team == EMobaTeam::Red) { if (const FJoueur* J = Trouve(AMobaGameMode::Auteur(S))) { return (1 + J->V[EBon::Degats]) * (J->Faveur[0] > 0 ? 2.f : 1.f) * (1 + 0.012f * Niveau); } } return 1;
}
void AMobaNuee::Blesse(AMobaUnit* V, AMobaUnit* S, float Total, const FMobaHit& Hit) { if (V->Team != EMobaTeam::Red) { return; } if (FJoueur* J = Trouve(AMobaGameMode::Auteur(S))) { J->Donne += Total; DegatsT += Total; if (AMobaBete* B = Cast<AMobaBete>(V); B && B->Grade) { B->TexteS += Total; } } }
void AMobaNuee::Stats(const AMobaHero* H, FMobaStats& S) const
{
	const FJoueur* J = Trouve(H); if (!J) { return; } const float N = Niveau - 1; S.AD += 2.6f * N; S.AP += 6.f * N; S.HP += J->V[EBon::Pv] + 10 * N; S.HP += (H->Nu.HP + S.HP) * J->V[EBon::PvPart]; S.HPRegen = (S.HPRegen + J->V[EBon::Regen] + 1.5f + 0.10f * N) * FMath::Max(0.f, 1 + J->V[EBon::Soins]); S.MSPct += J->V[EBon::Vitesse] + (J->Faveur[1] > 0 ? 0.28f : 0.f); S.Hate += 25 + 1.2f * N + 100 * J->V[EBon::Hate] + (J->Faveur[1] > 0 ? 60.f : 0.f); S.Crit += J->V[EBon::Critique]; S.Mana += 400; S.ManaRegen += 45;
}
void AMobaNuee::Additionne(FJoueur& J)
{
	const FMobaNueeD& T = Moba::Nuee(); const bool bVent = J.H.IsValid(); for (float& X : J.V) { X = 0; } auto Plus = [&](const FMobaBonusN& B, float K) { for (int32 i = 0; i < EBon::Nb; ++i) { J.V[i] += B.V[i] * K; } }; for (int32 i = 0; i < FMath::Min(20, T.Atelier.Num()); ++i) { Plus(T.Atelier[i], J.Atelier[i]); } for (const FPassif& P : J.Passifs) { Plus(T.Passifs[P.I], P.Niv); } for (int16 P : J.Pactes) { Plus(T.Pactes[P], 1); } if (bVent && !Moba::Miroir()) { J.H->DemandeStats(); }
}

// ================================================================= Butin
void AMobaNuee::Seme(uint8 So, const FVector2D& P0, float V)
{
	FVector2D P = P0; if (Bouche(P)) { P = FVector2D(Pres(P, 900)); } if (So <= Perle3)
	{
		int32 N = 0; for (const FRamasse& R : Sol_) { N += R.Sorte <= Perle3; } if (N > 210) { int32 B = -1; float Mi = 1e12f; for (int32 e = 0; e < 40; ++e) { const int32 i = FMath::RandHelper(Sol_.Num()); if (Sol_[i].Sorte > Perle3 || Sol_[i].Vers >= 0) { continue; } const float D = FVector2D::DistSquared(Sol_[i].P, P); if (D < Mi) { Mi = D; B = i; } } if (B >= 0) { FRamasse& R = Sol_[B]; R.V += V; R.Sorte = R.V >= 10 ? Perle3 : (R.V >= 3 ? Perle2 : R.Sorte); return; } }
	}
	FRamasse R; R.P = P; R.Sorte = So; R.V = V; R.Id = ProchainRam++; Sol_.Add(R);
}
void AMobaNuee::Rend(int32 Qui, float V, bool bTous)
{
	if (Moba::Miroir()) { return; } for (int32 i = 0; i < Tous.Num(); ++i) { if (i != Qui && !bTous) { continue; } AMobaHero* H = Tous[i].H.Get(); if (H && !H->bDead) { H->HP = FMath::Min(H->Stats.HP, H->HP + V * FMath::Max(0.f, 1 + Tous[i].V[EBon::Soins])); } }
}
void AMobaNuee::Ramasse(float Dt)
{
	AMobaGameMode* G = Jeu(); for (int32 i = Sol_.Num() - 1; i >= 0; --i)
	{
		FRamasse& R = Sol_[i]; R.T += Dt; const bool bPerle = R.Sorte <= Piece; if (!bPerle && R.Sorte != Coffre && R.Sorte != Bobine && R.T > 75) { Sol_.RemoveAtSwap(i); continue; }
		if (R.Vers < 0) { if (R.T < 0.12f) { continue; } float Mi = 1e12f; for (int32 k = 0; k < Tous.Num(); ++k) { const AMobaHero* H = Tous[k].H.Get(); if (!H || H->bDead) { continue; } const float D = FVector2D::DistSquared(R.P, FVector2D(H->GetActorLocation())), Po = bPerle ? 190 * (1 + Tous[k].V[EBon::Aimant]) : 115; if (D < Po * Po && D < Mi) { Mi = D; R.Vers = (int8)k; R.Vi = bPerle ? -260 : 400; } } continue; }
		AMobaHero* H = Tous.IsValidIndex(R.Vers) ? Tous[R.Vers].H.Get() : nullptr; if (!H || H->bDead) { R.Vers = -1; continue; } const FVector2D D = FVector2D(H->GetActorLocation()) - R.P; const float L = D.Size(); R.Vi += 3400 * Dt; if (L > FMath::Max(48.f, R.Vi * Dt)) { R.P += D / L * R.Vi * Dt; continue; }
		const FRamasse Q = R; const int32 Qui = R.Vers; Sol_.RemoveAtSwap(i); FJoueur& J = Tous[Qui]; const FVector Ici = H->GetActorLocation();
		switch (Q.Sorte)
		{
		case Perle1: case Perle2: case Perle3: Gagne(Q.V * (1 + J.V[EBon::Savoir])); Grain(Ici + FVector(0, 0, 20), Img::Etoile, Pose::Face, KPerle, 16, 4, 0.2f, 0.7f); break;
		case Piece: for (FJoueur& O : Tous) { O.Or += Q.V; } Moba::Sound(this, TEXT("S_Gold"), Ici, 0.16f, Al(0.95f, 1.1f)); break;
		case Soin: Rend(Qui, H->Stats.HP * 0.30f, false); MobaFlux::Onde(this, 6, Ici, 150, KVieN); Moba::Sound(this, TEXT("S_Buff"), Ici, 0.5f); break;
		case Aimant: case Appel: for (FRamasse& O : Sol_) { if (O.Sorte <= Piece && O.Vers < 0) { O.Vers = (int8)Qui; O.Vi = -200; } } MobaFlux::Onde(this, 0, Ici, 520, KPerle); Moba::Sound(this, TEXT("S_Buff"), Ici, 0.5f); break;
		case Mine: Eclat(FVector2D(Ici), 1500, PvDe(Temps) * 5, Qui, -1, 200, 0.4f); MobaFlux::Onde(this, 4, Sol(FVector2D(Ici)), 1100, FLinearColor(1, 0.55f, 0.2f), true); Moba::Sound(this, TEXT("S_Boom"), Ici, 0.9f); break;
		case Fureur: case Vent: case Pierre: J.Faveur[Q.Sorte - Fureur] = 15; H->DemandeStats(); G->AddFloatingText(H, Moba::Nuee().Faveurs[Q.Sorte - Fureur].Nom, KOrN, 1.2f); Moba::Sound(this, TEXT("S_Buff"), Ici, 0.6f); break;
		case Coffre: OuvreCoffre(Qui); break;
		case Bobine: if (Defi.Genre == 2 && ++Defi.Fait >= Defi.But) { GagneDefi(true); } Moba::Sound(this, TEXT("S_Gold"), Ici, 0.4f, 1.2f); break;
		default: break;
		}
	}
}
void AMobaNuee::Gagne(float V)
{
	if (bFinie || ApresT >= 0) { return; } XP += V; bool b = false; while (XP >= Besoin) { XP -= Besoin; ++Niveau; Besoin = (4 + 4.6f * Niveau + 0.17f * Niveau * Niveau) * (0.55f + 0.45f * Tous.Num()); b = true; for (FJoueur& J : Tous) { ++J.AChoisir; if (Niveau == 8 || Niveau == 20) { ++J.PactesDus; } } }
	if (b) { Grandit(); for (FJoueur& J : Tous) { if (AMobaHero* H = J.H.Get(); H && !H->bDead) { MobaFlux::Colonne(this, H->GetActorLocation(), 60, 300, KPerle, 0.6f); if (FMobaPour Pr(H); H->bPlayer) { Moba::Sound2D(this, TEXT("S_LevelUp"), 0.5f); } } } }
}
/** Le champion suit le niveau de l'equipe ; ses sorts montent seuls. */
void AMobaNuee::Grandit()
{
	for (FJoueur& J : Tous) { AMobaHero* H = J.H.Get(); if (!H) { continue; } const int32 But = FMath::Min(18, Niveau); while (H->Level < But) { const int32 Av = H->Level; H->XP = AMobaHero::XPForLevel(H->Level) - 0.25f; H->GainXP(0.5f); if (H->Level == Av) { break; } } for (int32 n = 0; n < 24 && H->SkillPoints > 0; ++n) { int32 S = H->CanRankUp(3) ? 3 : -1; for (int32 k = 0; k < 3 && S != 3; ++k) { if (H->CanRankUp(k) && (S < 0 || H->Rank[k] < H->Rank[S])) { S = k; } } if (S < 0 || !H->RankUp(S)) { break; } } H->DemandeStats(); }
}

// ================================================================= Cartes
void AMobaNuee::Carte(const FJoueur& J, const FCarteN& C, FString& Nom, FString& Sous, FString& Texte, FString& Image_, FLinearColor& Cl) const
{
	const FMobaNueeD& T = Moba::Nuee(); Cl = FLinearColor(0.42f, 0.66f, 0.95f); switch (C.Sorte)
	{
	case 0: { const FMobaArmeN& A = T.Armes[C.I]; Nom = A.Nom; Texte = A.Texte; Image_ = TEXT("T_UI_E_") + A.Cle; Sous = C.Niv <= 1 ? FString(TEXT("Nouvelle arme")) : FString::Printf(TEXT("Arme, niveau %d"), C.Niv); if (C.Niv > 1) { const int32 a = C.Niv - 2, b = C.Niv - 1; TArray<FString> L; if (A.Degats[b] > A.Degats[a]) { L.Add(FString::Printf(TEXT("+%d %% de dégâts"), FMath::RoundToInt((A.Degats[b] / A.Degats[a] - 1) * 100))); } if (A.Nombre[b] > A.Nombre[a]) { L.Add(TEXT("un de plus")); } if (A.Recharge[b] < A.Recharge[a] * 0.99f) { L.Add(FString::Printf(TEXT("%d %% plus vite"), FMath::RoundToInt((A.Recharge[a] / A.Recharge[b] - 1) * 100))); } if (A.Rayon[b] > A.Rayon[a] * 1.01f) { L.Add(TEXT("plus large")); } Texte = FString::Join(L, TEXT(", ")) + TEXT("."); if (L.Num()) { Texte[0] = FChar::ToUpper(Texte[0]); } } break; }
	case 1: { const FMobaBonusN& P = T.Passifs[C.I]; Nom = P.Nom; Texte = P.Texte; Image_ = TEXT("T_UI_E_") + P.Cle; Sous = C.Niv <= 1 ? FString(TEXT("Nouvel outil")) : FString::Printf(TEXT("Outil, niveau %d"), C.Niv); Cl = FLinearColor(0.50f, 0.85f, 0.55f); for (const FArme& A : J.Armes) { if (T.Armes[A.I].Passif == C.I && !A.bEvo && C.Niv <= 1) { Texte += FString::Printf(TEXT(" Fait évoluer : %s."), *T.Armes[A.I].Nom); } } break; }
	case 2: { const FMobaArmeN& A = T.Evolutions[T.Armes[C.I].Evo]; Nom = A.Nom; Texte = A.Texte; Image_ = TEXT("T_UI_E_") + A.Cle; Sous = TEXT("Évolution"); Cl = KOrN; break; }
	case 3: { const FMobaBonusN& P = T.Pactes[C.I]; Nom = P.Nom; Texte = P.Texte; Image_ = TEXT("T_UI_E_") + P.Cle; Sous = TEXT("Pour toute la partie"); Cl = FLinearColor(0.95f, 0.30f, 0.32f); break; }
	case 4: Nom = TEXT("Une poignée d’or"); Texte = TEXT("25 pièces pour l’atelier."); Image_ = TEXT("T_UI_E_u_or"); Sous = TEXT("Or"); Cl = KOrN; break;
	default: Nom = TEXT("Un bol chaud"); Texte = TEXT("Rend 30 % de vos PV."); Image_ = TEXT("T_UI_E_p_regen"); Sous = TEXT("Soin"); Cl = KVieN; break;
	}
}
void AMobaNuee::TireCartes(FJoueur& J, bool bPacte)
{
	const FMobaNueeD& T = Moba::Nuee(); J.Offre.Reset(); J.bPacte = bPacte; struct FC { FCarteN C; float P; }; TArray<FC> L; auto Met_ = [&](uint8 S, int32 I, int32 N, float P) { FC X; X.C.Sorte = S; X.C.I = (int16)I; X.C.Niv = (uint8)N; X.P = P; L.Add(X); };
	if (bPacte) { for (int32 i = 0; i < T.Pactes.Num(); ++i) { if (!J.Pactes.Contains((int16)i)) { Met_(3, i, 1, 1); } } }
	else
	{
		const int32 Ma = MaxArmes + (int32)J.V[EBon::Places]; for (const FArme& A : J.Armes) { if (A.bEvo) { continue; } if (A.Niv < 5) { Met_(0, A.I, A.Niv + 1, 1.5f); } else if (J.Passifs.ContainsByPredicate([&](const FPassif& P) { return P.I == T.Armes[A.I].Passif; })) { Met_(2, A.I, 5, 7); } }
		if (J.Armes.Num() < Ma) { for (int32 i = 0; i < T.Armes.Num(); ++i) { if (!T.Armes[i].bClasse && !J.Armes.ContainsByPredicate([i](const FArme& A) { return A.I == i; })) { Met_(0, i, 1, Niveau < 6 ? 0.42f : 0.28f); } } }
		for (const FPassif& P : J.Passifs) { if (P.Niv < 5) { Met_(1, P.I, P.Niv + 1, 1.1f); } } if (J.Passifs.Num() < MaxPassifs) { for (int32 i = 0; i < T.Passifs.Num(); ++i) { if (!J.Passifs.ContainsByPredicate([i](const FPassif& P) { return P.I == i; })) { bool bV = false; for (const FArme& A : J.Armes) { bV |= !A.bEvo && T.Armes[A.I].Passif == i; } Met_(1, i, 1, bV ? 0.85f : 0.26f); } } }
	}
	for (int32 k = 0; k < 3 && L.Num(); ++k) { float S = 0; for (const FC& X : L) { S += X.P; } S *= FMath::FRand(); int32 Q = L.Num() - 1; for (int32 i = 0; i < L.Num(); ++i) { if ((S -= L[i].P) <= 0) { Q = i; break; } } J.Offre.Add(L[Q].C); L.RemoveAt(Q); }
	while (J.Offre.Num() < (bPacte ? 1 : 2)) { FCarteN C; C.Sorte = J.Offre.Num() && J.Offre.Last().Sorte == 4 ? 5 : 4; J.Offre.Add(C); }
}
void AMobaNuee::Propose(FJoueur& J) { if (J.Offre.Num()) { return; } if (J.PactesDus > 0) { --J.PactesDus; TireCartes(J, true); } else if (J.AChoisir > 0) { --J.AChoisir; TireCartes(J, false); } J.ChoixT = FApp::CanEverRender() && J.H.IsValid() && J.H->bPlayer ? 1.1f : 0; }
void AMobaNuee::Applique(FJoueur& J, const FCarteN& C)
{
	switch (C.Sorte)
	{
	case 0: if (FArme* A = J.Armes.FindByPredicate([&](const FArme& X) { return X.I == C.I; })) { A->Niv = FMath::Max(A->Niv, C.Niv); } else { FArme X; X.I = C.I; J.Armes.Add(X); } break;
	case 1: if (FPassif* P = J.Passifs.FindByPredicate([&](const FPassif& X) { return X.I == C.I; })) { P->Niv = FMath::Max(P->Niv, C.Niv); } else { FPassif X; X.I = C.I; J.Passifs.Add(X); } break;
	case 2: if (FArme* A = J.Armes.FindByPredicate([&](const FArme& X) { return X.I == C.I; })) { A->bEvo = true; A->Niv = 5; A->CD = 0.2f; } break;
	case 3: J.Pactes.AddUnique(C.I); break;
	case 4: J.Or += 25; break;
	default: if (J.H.IsValid()) { Rend((int32)(&J - Tous.GetData()), J.H->Stats.HP * 0.3f, false); } break;
	}
	const float Av = J.H.IsValid() ? J.H->Stats.HP : 0; Additionne(J); if (J.H.IsValid() && !J.H->bDead) { J.H->RecomputeStats(); if (J.H->Stats.HP > Av) { J.H->HP = FMath::Min(J.H->Stats.HP, J.H->HP + J.H->Stats.HP - Av); } }
}
void AMobaNuee::Prend(FJoueur& J, int32 i) { if (!J.Offre.IsValidIndex(i)) { return; } const FCarteN C = J.Offre[i]; J.Offre.Reset(); Applique(J, C); if (J.H.IsValid()) { if (FMobaPour Pr(J.H.Get()); J.H->bPlayer) { Moba::Sound2D(this, C.Sorte == 2 ? TEXT("S_Victory") : TEXT("S_Buff"), C.Sorte == 2 ? 0.45f : 0.4f); } if (C.Sorte == 2) { FString N, S, T, Im; FLinearColor Cl; Carte(J, C, N, S, T, Im, Cl); if (FMobaPour Pr(J.H.Get()); true) { Jeu()->Announce(N, KOrN); } } } }
/** Un coffre donne tout de suite : une evolution si elle est prete, sinon des niveaux. */
void AMobaNuee::OuvreCoffre(int32 Qui)
{
	const FMobaNueeD& T = Moba::Nuee(); const float R = FMath::FRand(); const int32 Nb = R < 0.12f ? 3 : (R < 0.42f ? 2 : 1); for (FJoueur& J : Tous)
	{
		J.Butin.Reset(); for (int32 n = 0; n < Nb; ++n)
		{
			FCarteN C; bool bOk = false; for (const FArme& A : J.Armes) { if (!A.bEvo && A.Niv >= 5 && J.Passifs.ContainsByPredicate([&](const FPassif& P) { return P.I == T.Armes[A.I].Passif; })) { C.Sorte = 2; C.I = A.I; C.Niv = 5; bOk = true; break; } }
			if (!bOk) { TArray<FCarteN> L; for (const FArme& A : J.Armes) { if (!A.bEvo && A.Niv < 5) { FCarteN X; X.Sorte = 0; X.I = A.I; X.Niv = A.Niv + 1; L.Add(X); } } for (const FPassif& P : J.Passifs) { if (P.Niv < 5) { FCarteN X; X.Sorte = 1; X.I = P.I; X.Niv = P.Niv + 1; L.Add(X); } } if (L.Num()) { C = L[FMath::RandHelper(L.Num())]; } else { C.Sorte = 4; } } Applique(J, C); J.Butin.Add(C);
		}
		J.ButinT = 5; for (FJoueur& O : Tous) { if (&O == &J) { O.Or += 5; } } if (AMobaHero* H = J.H.Get(); H && H->bPlayer) { if (FMobaPour Pr(H); true) { Moba::Sound2D(this, TEXT("S_LevelUp"), 0.6f); } }
	}
	if (Tous.IsValidIndex(Qui) && Tous[Qui].H.IsValid()) { MobaFlux::Colonne(this, Tous[Qui].H->GetActorLocation(), 90, 520, KOrN, 1.1f); }
}
/** Le temps s'arrete pendant que quelqu'un choisit. */
void AMobaNuee::Attente(float)
{
	const double R = FPlatformTime::Seconds(); const float D = FMath::Clamp((float)(R - ReelAvant), 0.f, 0.25f); ReelAvant = R; bool bAttend = false; for (FJoueur& J : Tous)
	{
		AMobaHero* H = J.H.Get(); if (!H) { continue; } Propose(J); if (!J.Offre.Num()) { continue; } const bool bPersonne = H->bPlayer && !H->bBot;
		if (!bPersonne)
		{
			J.ChoixT -= D; if (J.ChoixT > 0) { bAttend = true; continue; } int32 B = 0; float Mx = -1e9f; for (int32 k = 0; k < J.Offre.Num(); ++k) { const FCarteN& C = J.Offre[k]; float V = FMath::FRand(); switch (C.Sorte) { case 2: V += 10; break; case 0: V += C.Niv == 1 ? (J.Armes.Num() < 4 ? 2.6f : 1.2f) : 1.8f; break; case 1: V += C.Niv == 1 ? 1.2f : 1.0f; for (const FArme& A : J.Armes) { if (Moba::Nuee().Armes[A.I].Passif == C.I) { V += 1.1f; } } break; case 3: V += C.I == 0 || C.I == 2 ? 1.f : (C.I == 7 ? -1.f : 0.3f); break; default: V -= 1; } if (V > Mx) { Mx = V; B = k; } } Prend(J, B); for (int32 n = 0; n < 40 && !J.Offre.Num() && (J.AChoisir > 0 || J.PactesDus > 0) && !FApp::CanEverRender(); ++n) { Propose(J); Prend(J, FMath::RandHelper(J.Offre.Num())); }
		}
		else { bAttend = true; }
	}
	if (bAttend && !bPause) { PauseT = 0; } if (bAttend) { PauseT += D; if (PauseT > 30) { PauseT = 0; for (FJoueur& J : Tous) { if (J.Offre.Num()) { Prend(J, 0); } } } }
	if (bAttend != bPause) { bPause = bAttend; GetWorldSettings()->SetTimeDilation(bPause ? 0.0005f : FMath::Max(0.05f, Jeu()->AutoSpeed)); }
}
void AMobaNuee::Fait(AMobaHero* H, int32 Quoi, int32 A)
{
	FJoueur* J = Trouve(H); if (!J || bFinie) { return; } switch (Quoi) { case EVeutN::Choix: Prend(*J, A); break; case EVeutN::Relance: if (J->Offre.Num() && J->Relances > 0 && !J->bPacte) { --J->Relances; TireCartes(*J, false); if (FMobaPour Pr(H); true) { Moba::Sound2D(this, TEXT("S_Cast"), 0.4f); } } break; case EVeutN::Refus: if (J->bPacte) { J->Offre.Reset(); J->bPacte = false; } break; default: break; }
}

// ================================================================= Rendez-vous
void AMobaNuee::Rendezvous(float Dt)
{
	if (Boss >= 0 || ApresT >= 0) { return; } AMobaGameMode* G = Jeu();
	for (int32 i = 0; i < UE_ARRAY_COUNT(KMoments); ++i)
	{
		if ((FaitM >> i & 1) || Temps < KMoments[i].T) { continue; } FaitM |= 1u << i; if (Temps > KMoments[i].T + 20) { continue; } switch (KMoments[i].Q)
		{
		case Un_Defi: LanceDefi(); break;
		case Une_Ruee: { RueeT = 9; RueeN = 0; const float A = FMath::FRand() * 2 * PI; RueeV = Dir2(A); RueeS = SorteDe(LaTerre().Betes[Terre == 0 ? 3 : Terre == 1 ? 1 : Terre == 2 ? 0 : 2]); G->Announce(TEXT("Ils arrivent !"), KDanger); Moba::Sound2D(this, TEXT("S_Horn"), 0.5f); break; }
		case Un_Cercle:
			for (const FJoueur& J : Tous) { const AMobaHero* H = J.H.Get(); if (!H || H->bDead) { continue; } const int32 Nb = 26 + FMath::RoundToInt(Temps / 60), S = SorteDe(LaTerre().Betes[Terre == 1 ? 2 : Terre == 2 ? 1 : 0]); for (int32 k = 0; k < Nb && EnVie < MaxFoule - 24; ++k) { const FVector2D P = FVector2D(H->GetActorLocation()) + Dir2(k * 2 * PI / Nb) * 1180; if (!Bouche(P)) { if (AMobaBete* B = Lache(S, 0, P)) { B->Vit *= 0.8f; Grain(Sol(P) + FVector(0, 0, 40), Img::Fumee, Pose::Face, FLinearColor(0.12f, 0.08f, 0.16f), 40, 90, 0.6f, 0.6f, 0); } } } } G->Announce(TEXT("Vous êtes encerclés"), KDanger); break;
		case Un_Meneur: { FVector2D P; if (Endroit(P, 1200, 1700)) { const TArray<FString>& E = LaTerre().Elites; if (AMobaBete* B = Lache(SorteDe(E[Temps > 450 && E.Num() > 1 ? 1 : 0]), 2, P)) { G->Announce(FString::Printf(TEXT("Un meneur approche : %s"), *B->DisplayName), KDanger); Moba::Sound2D(this, TEXT("S_Horn"), 0.6f); } } break; }
		}
	}
	// La ruee : des rangs serres qui viennent tous du meme cote
	if (RueeT > 0) { RueeT -= Dt; RueeN += Dt * (7 + Temps / 60); while (RueeN >= 1) { --RueeN; FVector2D P; if (EnVie < MaxFoule - 20 && Endroit(P, 1550, 1950, FMath::Atan2(RueeV.Y, RueeV.X) + 2 * PI)) { if (AMobaBete* B = Lache(RueeS, 0, P)) { B->Vit *= 1.15f; } } } }
	EliteT -= Dt; if (EliteT <= 0) { EliteT = 72; FVector2D P; const TArray<FString>& E = LaTerre().Elites; if (Endroit(P, 1650, 2050) && E.Num()) { Lache(SorteDe(E[FMath::RandHelper(E.Num())]), 1, P); } }
	if (Temps >= Duree)
	{
		FVector2D P; if (!Endroit(P, 900, 1300)) { return; } const int32 S = SorteDe(LaTerre().Boss); if (AMobaBete* B = Lache(S, 3, P)) { Boss = B->Rang; BossT = 0; BossA = 3.5f; BossB = 6; BossC = 11; Defi.Genre = -1; G->Announce(FString::Printf(TEXT("%s est là"), *(FString(KS[S].Nom).Left(1).ToUpper() + FString(KS[S].Nom).Mid(1))), KDanger); Moba::Sound2D(this, TEXT("S_Horn"), 0.9f); MobaFlux::Onde(this, 4, Sol(P), 700, KDanger, true); int32 n = 0; for (AMobaBete* O : Foule) { if (O && O->bLa && !O->bDead && O != B && O->Grade < 1 && ++n % 2) { Tombe(O, -1); } } }
	}
}
void AMobaNuee::LanceDefi()
{
	if (Defi.Genre >= 0) { return; } FVector2D P; if (!Endroit(P, 1500, 2600)) { return; } static const int8 Ordre[5] = { 0, 2, 1, 0, 2 }; Defi = FDefi(); Defi.Genre = Ordre[NbDefis++ % 5]; Defi.P = P; Defi.T = 70;
	switch (Defi.Genre)
	{
	case 0: Defi.But = 13; Jeu()->Announce(TEXT("Défi : tenez le cercle"), KOrN); break;
	case 1: { const TArray<FString>& E = LaTerre().Elites; if (AMobaBete* B = Lache(SorteDe(E[FMath::RandHelper(E.Num())]), 1, P)) { B->Stats.HP *= 1.5f; B->HP = B->Stats.HP; Defi.Proie = B->Rang; Jeu()->Announce(FString::Printf(TEXT("Défi : abattez %s"), *B->DisplayName), KOrN); } else { Defi.Genre = -1; } break; }
	case 2: { Defi.But = 9; int32 n = 0; for (int32 e = 0; e < 60 && n < 12; ++e) { const FVector2D Q = P + Dir2(FMath::FRand() * 6.28f) * Al(150, 900); if (!Bouche(Q)) { Seme(Bobine, Q, 1); ++n; } } Jeu()->Announce(TEXT("Défi : ramassez les bobines"), KOrN); break; }
	}
	Moba::Sound2D(this, TEXT("S_Announce"), 0.4f);
}
void AMobaNuee::GagneDefi(bool bOui)
{
	if (Defi.Genre < 0) { return; } const FVector2D P = Defi.P; const int8 Ge = Defi.Genre; Defi.Genre = -1; Defi.Proie = -1; Sol_.RemoveAll([](const FRamasse& R) { return R.Sorte == Bobine; }); if (!bOui) { Jeu()->Announce(TEXT("Défi manqué"), FLinearColor(0.7f, 0.7f, 0.7f)); return; }
	FVector2D Q = P; if (Ge == 2) { float Mi = 1e12f; for (const FJoueur& J : Tous) { if (J.H.IsValid() && !J.H->bDead) { const FVector2D H(J.H->GetActorLocation()); const float D = FVector2D::DistSquared(H, P); if (D < Mi) { Mi = D; Q = H + FVector2D(180, 0); } } } } Seme(Coffre, Q, 1); for (int32 k = 0; k < 6; ++k) { Seme(Piece, Q + Dir2(k * 1.05f) * 90, 4); } Jeu()->Announce(TEXT("Défi relevé"), KOrN); MobaFlux::Colonne(this, Sol(Q), 90, 620, KOrN, 1.2f);
}
void AMobaNuee::AvanceDefi(float Dt)
{
	if (Defi.Genre < 0) { return; } Defi.T -= Dt; if (Defi.Genre == 0) { int32 n = 0; for (const FJoueur& J : Tous) { n += J.H.IsValid() && !J.H->bDead && FVector2D::DistSquared(FVector2D(J.H->GetActorLocation()), Defi.P) < 340 * 340; } if (n) { Defi.Fait += Dt * (1 + 0.35f * (n - 1)); Defi.T = FMath::Max(Defi.T, 4.f); } if (Defi.Fait >= Defi.But) { GagneDefi(true); return; } }
	else if (Defi.Genre == 1 && Foule.IsValidIndex(Defi.Proie) && Foule[Defi.Proie]) { Defi.P = FVector2D(Foule[Defi.Proie]->GetActorLocation()); } if (Defi.T <= 0) { GagneDefi(false); }
}
/** Se tenir pres d'une machine la met en marche. */
void AMobaNuee::AvanceMachines(float Dt)
{
	const int32 Q = Terre; for (FMachine& X : Machines)
	{
		X.CD = FMath::Max(0.f, X.CD - Dt); int32 Qui = -1; for (int32 k = 0; k < Tous.Num(); ++k) { const AMobaHero* H = Tous[k].H.Get(); if (H && !H->bDead && FVector2D::DistSquared(FVector2D(H->GetActorLocation()), X.P) < 300 * 300) { Qui = k; } }
		if (X.Actif <= 0) { X.Charge = X.CD <= 0 && Qui >= 0 ? X.Charge + Dt : FMath::Max(0.f, X.Charge - 2 * Dt); if (X.Charge >= 1.1f) { X.Charge = 0; X.CD = 75; X.A = 0; X.TicT = 0; X.Actif = Q == 0 ? 6.f : Q == 1 ? 3.f : Q == 2 ? 6.f : 0.1f; Moba::Sound(this, TEXT("S_Turret"), Sol(X.P), 0.8f); MobaFlux::Onde(this, 0, Sol(X.P), 420, KOrN, true); if (Q == 3) { Autour(X.P, 1500, [&](AMobaBete* B) { B->StunT = FMath::Max(B->StunT, B->Grade ? 1.6f : 4.5f); Frappe(B, PvDe(Temps) * 0.5f, FMath::Max(0, Qui), -1, X.P); }); MobaFlux::Onde(this, 4, Sol(X.P), 1500, FLinearColor(0.55f, 0.85f, 1), true); } } continue; }
		X.Actif -= Dt; X.TicT -= Dt; X.A += Dt; if (X.TicT > 0) { continue; } switch (Q)
		{
		case 0: X.TicT = 0.25f; { const float R = 420 + 620 * FMath::Min(1.f, X.A / 2.2f); Autour(X.P, R, [&](AMobaBete* B) { Frappe(B, PvDe(Temps) * 0.42f, FMath::Max(0, Qui), -1, X.P, 60); }); for (int32 k = 0; k < 6; ++k) { const float A = X.A * 5 + k * PI / 3; Grain(Sol(X.P + Dir2(A) * R * 0.8f) + FVector(0, 0, 60), Img::Entaille, Pose::Sol, FLinearColor(1, 0.85f, 0.5f), 120, 170, 0.28f, 0.7f, 1, A); } } break;
		case 1: X.TicT = 0.30f; { const FVector2D P = Dense(X.P, 2100); FChute C; C.P = P; C.De = X.P; C.R = 330; C.T = C.T0 = 0.75f; C.Deg = PvDe(Temps) * 2.2f; C.Qui = (int8)FMath::Max(0, Qui); C.Arme = -1; C.Pousse = 180; C.Style = 4; C.C = FLinearColor(1, 0.6f, 0.25f); Chutes.Add(C); } break;
		case 2: X.TicT = 0.5f; for (int32 k = 0; k < Tous.Num(); ++k) { AMobaHero* H = Tous[k].H.Get(); if (H && !H->bDead && FVector2D::DistSquared(FVector2D(H->GetActorLocation()), X.P) < 850 * 850) { Rend(k, H->Stats.HP * 0.06f, false); } } Autour(X.P, 1000, [&](AMobaBete* B) { B->Ralentit(0.6f, 0.8f); Frappe(B, PvDe(Temps) * 0.10f, FMath::Max(0, Qui), -1, X.P); }); Grain(Sol(X.P) + FVector(0, 0, 14), Img::Onde, Pose::Sol, FLinearColor(0.4f, 0.95f, 0.75f), 200, 980, 0.9f, 0.45f); break;
		default: break;
		}
	}
	// Les caisses
	CaisseT -= Dt; if (CaisseT <= 0) { CaisseT = Al(17, 25); FVector2D P; if (Caisses.Num() < 7 && Endroit(P, 650, 1700)) { FCaisse C; C.P = P; C.Id = ProchaineId++; Caisses.Add(C); } }
	for (int32 i = Caisses.Num() - 1; i >= 0; --i) { FCaisse& C = Caisses[i]; C.Vu += Dt; bool b = false; for (const FJoueur& J : Tous) { b |= J.H.IsValid() && !J.H->bDead && FVector2D::DistSquared(FVector2D(J.H->GetActorLocation()), C.P) < 130 * 130; } if (!b) { continue; } const float R = FMath::FRand(); Seme(R < 0.34f ? Piece : R < 0.60f ? Soin : R < 0.71f ? Aimant : R < 0.79f ? Mine : R < 0.87f ? Fureur : R < 0.94f ? Vent : Pierre, C.P, R < 0.34f ? 8.f : 1.f); MobaFlux::Ruine(this, Sol(C.P), FLinearColor(0.35f, 0.24f, 0.14f), 40); Moba::Sound(this, TEXT("S_Hit"), Sol(C.P), 0.5f); Caisses.RemoveAt(i); }
}

// ================================================================= Celui de la fin
void AMobaNuee::AvanceBoss(float Dt)
{
	AMobaBete* B = LeBoss(); if (!B) { if (Boss >= 0 && ApresT < 0) { Boss = -1; } return; } BossT += Dt; const FVector2D P(B->GetActorLocation()); const bool bBas = B->HP < B->Stats.HP * 0.5f; if (!bRage && BossT > 300) { bRage = true; B->Force *= 1.8f; B->Vit *= 1.35f; Jeu()->Announce(FString::Printf(TEXT("%s enrage"), *B->DisplayName), KDanger); }
	TArray<AMobaHero*, TInlineAllocator<4>> V; for (const FJoueur& J : Tous) { if (J.H.IsValid() && !J.H->bDead) { V.Add(J.H.Get()); } } if (!V.Num()) { return; } AMobaHero* T = V[0]; for (AMobaHero* H : V) { if (FVector2D::DistSquared(FVector2D(H->GetActorLocation()), P) < FVector2D::DistSquared(FVector2D(T->GetActorLocation()), P)) { T = H; } }
	const FVector2D Tp(T->GetActorLocation()), D = (Tp - P).GetSafeNormal(), N(-D.Y, D.X); const float K = (bBas ? 1.35f : 1.f) * (bRage ? 1.3f : 1.f), Dg = B->Force; BossA -= Dt * K; BossB -= Dt * K; BossC -= Dt * K; auto Geste = [&](EGeste G, float Du) { Anime1(B, G, Du); };
	if (ChargeT > 0) { ChargeT -= Dt; for (AMobaHero* H : V) { if (FVector2D::DistSquared(FVector2D(H->GetActorLocation()), P) < FMath::Square(B->Radius() + 90) && B->Coup <= 0) { B->Coup = 1; FMobaHit X; X.Damage = Dg * 1.8f; X.Pousse = 260; H->TakeHit(B, X); } } if (ChargeT <= 0) { MobaFlux::Onde(this, 4, Sol(P), 380, KDanger, true); } return; }
	auto Appelle = [&](int32 S, int32 Nb, uint8 Gr) { for (int32 k = 0; k < Nb && EnVie < MaxFoule - 10; ++k) { const FVector2D Q = P + Dir2(k * 2 * PI / Nb + Temps) * (B->Radius() + 260); if (!Bouche(Q)) { Lache(S, Gr, Q); } } };
	switch (Terre)
	{
	case 0:      // Ravaudeur : des coutures qui s'ouvrent vers chacun, des aiguilles en couronne
		if (BossA <= 0) { BossA = 5.2f; Geste(EGeste::Attaque, 1.1f); for (AMobaHero* H : V) { const FVector2D W = (FVector2D(H->GetActorLocation()) - P).GetSafeNormal(); for (int32 k = 1; k <= 7; ++k) { Menace(P + W * (170 + k * 190), 150, 0.65f + 0.10f * k, Dg * 1.4f); } } }
		if (BossB <= 0) { BossB = 7.5f; Geste(EGeste::Attaque2, 1.0f); const int32 Nb = bBas ? 26 : 18; for (int32 k = 0; k < Nb; ++k) { Tire(B, Dir2(k * 2 * PI / Nb + BossTour * 0.17f), 460, Dg * 0.8f, 1); } ++BossTour; }
		if (BossC <= 0) { BossC = 17; Geste(EGeste::Appel, 1.3f); Appelle(SorteDe(TEXT("decousu")), 12, 0); if (bBas) { Appelle(SorteDe(TEXT("gardeau")), 1, 1); } } break;
	case 1:      // Vouivre : un eventail de feu, un bond, une spirale
		if (BossA <= 0) { BossA = 5.6f; Geste(EGeste::Attaque, 1.1f); for (int32 k = 0; k < 4; ++k) { for (int32 j = -1; j <= 1; ++j) { Menace(P + D * (300 + k * 250) + N * (j * (90 + 105 * k)), 165, 0.70f + 0.14f * k, Dg * 1.3f); } } }
		if (BossB <= 0) { BossB = 10; Geste(EGeste::Bond, 0.95f); Menace(Tp, 390, 0.95f, Dg * 2.0f); const FVector La = Pres(Tp, 900); TWeakObjectPtr<AMobaBete> W(B); B->bDashing = true; B->DashDest = La; B->DashSpeed = FMath::Max(400.f, FVector2D::Distance(P, FVector2D(La)) / 0.9f); B->DashEnd = nullptr; }
		if (BossC <= 0) { BossC = 1.0f; if (BossTour++ % 14 < 7) { for (int32 k = 0; k < 4; ++k) { Tire(B, Dir2(k * PI / 2 + BossTour * 0.42f), 420, Dg * 0.7f, 1); } } } break;
	case 2:      // Silure : ne marche pas, il plonge
		if (BossA <= 0) { BossA = 4.6f; Geste(EGeste::Attaque, 1.0f); for (AMobaHero* H : V) { const FVector2D Q(H->GetActorLocation()), Ve(H->GetVelocity()); Menace(Q + Ve * 0.5f, 215, 0.95f, Dg * 1.3f); for (int32 k = 0; k < (bBas ? 5 : 3); ++k) { Menace(Q + Dir2(FMath::FRand() * 6.28f) * Al(260, 620), 185, 1.0f + 0.16f * k, Dg * 1.3f); } } }
		if (BossB <= 0) { BossB = 8; Geste(EGeste::Attaque2, 1.0f); for (int32 k = -4; k <= 4; ++k) { Tire(B, D.GetRotated(k * 13.f), 520 - 14 * FMath::Abs(k), Dg * 0.8f, 1); } }
		if (BossC <= 0) { if (!B->bInvulnerable) { B->bInvulnerable = true; BossC = 1.5f * K; Geste(EGeste::Appel, 0.9f); MobaFlux::Onde(this, 4, Sol(P), 420, FLinearColor(0.25f, 0.65f, 0.75f), true); B->Model->SetVisibility(false, true); const FVector2D Q = FVector2D(Pres(Tp + Dir2(FMath::FRand() * 6.28f) * 330, 900)); B->SetActorLocation(Sol(Q) + FVector(0, 0, 50)); Menace(Q, 430, 1.45f, Dg * 1.9f); } else { B->bInvulnerable = false; B->Model->SetVisibility(true, true); BossC = 13; Geste(EGeste::Bond, 0.9f); Appelle(SorteDe(TEXT("tisserelle")), 8, 0); } } break;
	default:     // Colosse : il pietine, il charge, il jette des rochers
		if (BossA <= 0) { BossA = 5.8f; Geste(EGeste::Attaque, 1.15f); Menace(P + D * 160, 430, 1.0f, Dg * 1.7f); if (bBas) { for (int32 k = 0; k < 8; ++k) { Menace(P + D * 160 + Dir2(k * PI / 4) * 690, 170, 1.45f, Dg * 1.2f); } } }
		if (BossB <= 0) { BossB = 10.5f; Geste(EGeste::Course, 1.3f); ChargeT = 1.15f; ChargeV = D; for (int32 k = 0; k < 6; ++k) { MobaFlux::Prepare(this, 0, Sol(P + D * (150 + k * 185)), 130, KDanger, 0.45f); } }
		if (BossC <= 0) { BossC = 9; Geste(EGeste::Attaque2, 1.0f); for (int32 k = 0; k < 6; ++k) { AMobaHero* H = V[k % V.Num()]; const FVector2D Q = FVector2D(H->GetActorLocation()) + Dir2(FMath::FRand() * 6.28f) * (k < V.Num() ? 0.f : Al(250, 700)); Menace(Q, 190, 1.0f + 0.12f * k, Dg * 1.3f); } if (BossTour++ % 2) { Appelle(SorteDe(TEXT("taupard")), 6, 0); } } break;
	}
}

// ================================================================= Le temps qui passe
void AMobaNuee::Avance(float Dt)
{
	if (bFinie) { return; } Attente(Dt); if (bPause) { return; } if (Moba::Serveur() && (DitT -= Dt) <= 0) { DitT = 2; for (FJoueur& J : Tous) { for (FArme& X : J.Armes) { X.Dit = FMath::RoundToInt(X.Donne / 100); } } } Dt = FMath::Min(Dt, 0.1f); if (Boss < 0 && ApresT < 0) { Temps += Dt; } Jeu()->MatchTime = FMath::Max(Jeu()->MatchTime, 0.f);
	for (FJoueur& J : Tous) { bool b = false; for (float& F : J.Faveur) { if (F > 0 && (F -= Dt) <= 0) { F = 0; b = true; } } J.ButinT = FMath::Max(0.f, J.ButinT - Dt); if (b && J.H.IsValid()) { J.H->DemandeStats(); } }
	if ((ChampT -= Dt) <= 0) { ChampT = 0.42f; Champ(); } Quadrille(); if (ApresT < 0) { Peuple(Dt); Rendezvous(Dt); } MeneFoule(Dt); Quadrille(); { TOptional<FMuet> Mu; if (Moba::Serveur()) { Mu.Emplace(); /* chaque joueur montre ses armes lui-meme */ } Armes(Dt); Vole(Dt); Nappent(Dt); Tombent(Dt); } Traits.Append(Neufs); Neufs.Reset(); if (bBalaye) { bBalaye = false; Balles.Reset(); Chutes.Reset(); } AvanceBoss(Dt); AvanceMachines(Dt); AvanceDefi(Dt); Ramasse(Dt); AvanceCorps(Dt);
	if (bFinie) { return; } if ((LogT -= Dt) <= 0)
	{
		LogT = Boss >= 0 ? 10.f : 30.f; const FJoueur& J = Tous[0]; const FMobaNueeD& T = Moba::Nuee(); FString L; for (const FArme& A : J.Armes) { L += FString::Printf(TEXT(" %s%d%s"), *T.Armes[A.I].Cle.RightChop(2), A.Niv, A.bEvo ? TEXT("*") : TEXT("")); } L += TEXT(" |"); for (const FPassif& P : J.Passifs) { L += FString::Printf(TEXT(" %s%d"), *T.Passifs[P.I].Cle.RightChop(2), P.Niv); } L += FString::Printf(TEXT(" | recu %.0f+%.0f+%.0f+%.0f"), Recu[0], Recu[1], Recu[2], Recu[3]);
		UE_LOG(LogMoba, Display, TEXT("NUEE %4.0f s : niveau %d, %d en vie, %d tuees, %.0f degats/s, PV %.0f/%.0f, chutes %d, butin %d, boss %.0f |%s"), Temps, Niveau, EnVie, Tues, DegatsT / LogT, J.H.IsValid() ? J.H->HP : 0.f, J.H.IsValid() ? J.H->Stats.HP : 0.f, J.Chutes, Sol_.Num(), LeBoss() ? LeBoss()->HP : 0.f, *L); DegatsT = 0;
	}
}
void AMobaNuee::Vision() { for (AMobaUnit* U : Jeu()->Units) { if (IsValid(U)) { U->BrushId = -1; U->bVisibleToEnemy = true; if (!U->IsA<AMobaBete>()) { U->SetVisibleForPlayer(true); } } } }

// ================================================================= L'ordinateur
void AMobaNuee::Pense(AMobaHero* H)
{
	FJoueur* J = Trouve(H); if (!J || H->bDead || bFinie || bPause) { return; } const float T = GetWorld()->GetTimeSeconds(), E = J->Pense > 0 ? FMath::Clamp(float(T - J->Pense), 0.02f, 1.f) : 0.2f; J->Pense = T; const FVector2D P(H->GetActorLocation()); const float Pv = H->HP / H->Stats.HP; J->SortT -= E;
	// Les sorts tombent la ou la foule est la plus serree
	if (J->SortT <= 0 && !H->bDashing)
	{
		J->SortT = 0.25f; const int32 Pres_ = PlusPres(P, 1100, 0); AMobaBete* Vu = LeBoss() && FVector2D::DistSquared(P, FVector2D(LeBoss()->GetActorLocation())) < 1000 * 1000 ? LeBoss() : (Foule.IsValidIndex(Pres_) ? Foule[Pres_].Get() : nullptr); if (Vu) { for (int32 S = 3; S >= 0; --S)
		{
			if (!H->CanCast(S)) { continue; } const FMobaAbility& A = H->Sort(S); if (A.bPassif || (A.bBascule && H->Allume[S])) { continue; } const float Po = FMath::Clamp(A.Range, 250.f, 1000.f), Dv = FVector2D::Distance(P, FVector2D(Vu->GetActorLocation())); FVector2D Ou = Vu->Grade == 3 ? FVector2D(Vu->GetActorLocation()) : Dense(P, Po); AMobaUnit* Vise = Vu; bool bOk = Dv < Po + 100;
			switch (A.Type) { case EMobaCast::Nova: bOk = Dv < A.Radius; break; case EMobaCast::Dash: case EMobaCast::Blink: bOk = Pv < 0.55f && Dv < 260; Ou = P + (P - FVector2D(Vu->GetActorLocation())).GetSafeNormal() * Po; break; case EMobaCast::Heal: bOk = Pv < 0.7f; break; case EMobaCast::Buff: bOk = Dv < 600; break; case EMobaCast::Ally: { AMobaHero* B = nullptr; for (const FJoueur& O : Tous) { AMobaHero* X = O.H.Get(); if (X && !X->bDead && FVector2D::Distance(FVector2D(X->GetActorLocation()), P) < A.Range && (!B || X->HP / X->Stats.HP < B->HP / B->Stats.HP)) { B = X; } } Vise = B; Ou = B ? FVector2D(B->GetActorLocation()) : P; bOk = B && B->HP < B->Stats.HP * 0.8f; break; } default: break; }
			if (bOk) { H->Curseur = Sol(Ou); if (H->CastSpell(S, Sol(Ou), Vise)) { J->SortT = 0.6f; break; } }
		} }
		if (Pv < 0.35f && H->InvoCD[0] <= 0) { H->CastInvo(0, H->GetActorLocation(), nullptr); }
	}
	// Ou marcher : loin des betes et des coups qui tombent, vers les perles, le defi, l'allie a terre
	FVector2D But = FVector2D::ZeroVector; float Envie = 0; { float Mi = 1e12f; for (const FRamasse& R : Sol_) { if (R.Vers >= 0) { continue; } const float D = FVector2D::Distance(P, R.P), W = R.Sorte == Coffre ? 0.25f : R.Sorte == Soin ? (Pv < 0.6f ? 0.2f : 1.6f) : R.Sorte == Bobine ? 0.3f : R.Sorte > Piece ? 0.5f : R.Sorte == Perle3 ? 0.5f : 1.f; if (D < 2600 && D * W < Mi) { Mi = D * W; But = R.P; Envie = 1; } } }
	if (Defi.Genre == 0 && Pv > 0.4f) { But = Defi.P; Envie = FVector2D::Distance(P, But) < 200 ? 0.2f : 1.7f; } for (const FJoueur& O : Tous) { if (O.H.IsValid() && O.H->bDead && Pv > 0.35f) { But = FVector2D(O.H->GetActorLocation()); Envie = 2; } } if (Pv < 0.45f) { for (const FMachine& X : Machines) { if (Terre >= 2 && X.CD <= 0 && FVector2D::Distance(P, X.P) < 2600) { But = X.P; Envie = 1.6f; } } }
	struct FPres { FVector2D D; float R; }; TArray<FPres, TInlineAllocator<64>> L; Autour(P, 620, [&](AMobaBete* B) { if (L.Num() < 64) { L.Add({ FVector2D(B->GetActorLocation()) + B->Vers * 40, B->Radius() + (B->Grade ? 130.f : 0.f) }); } }); float Mx = -1e9f; FVector2D Mieux = P; const int32 Nd = 16;
	for (int32 k = 0; k <= Nd; ++k)
	{
		const FVector2D V = k == Nd ? FVector2D::ZeroVector : Dir2(k * 2 * PI / Nd); float S = k == Nd ? -0.4f : 0.f; for (int32 q = 1; q <= 3; ++q)
		{
			const FVector2D Q = P + V * (130.f * q); if (Bouche(Q)) { S -= 9.f / q; if (q == 1) { S -= 30; } continue; } for (const FPres& X : L) { const float D = FVector2D::Distance(Q, X.D) - X.R; S -= D < 65 ? 3.4f / q : (D < 260 ? (260 - D) / 260 * 0.75f / q : 0.f); }
			for (const FChute& C : Chutes) { if (C.bNous && C.T < 0.4f * q + 0.7f) { const float D = FVector2D::Distance(Q, C.P); if (D < C.R + 70) { S -= 7.f / q; } } } for (const FBalle& X : Balles) { const FVector2D R = X.P + X.V * (0.33f * q); if (FVector2D::DistSquared(R, Q) < 105 * 105) { S -= 3.2f / q; } } const float Bo = Zone(0).R - 900; if (Q.Size() > Bo) { S -= (Q.Size() - Bo) / 260; }
		}
		if (Envie > 0) { const FVector2D B = Direct(P, But) ? (But - P).GetSafeNormal() : (But - P).GetSafeNormal(); S += FVector2D::DotProduct(B, V) * Envie * (Pv > 0.6f ? 2.3f : Pv > 0.35f ? 1.3f : 0.7f); } S += FVector2D::DotProduct((J->But - P).GetSafeNormal(), V) * 0.55f; if (Tous.Num() > 1) { const AMobaHero* C = Tous[0].H.Get(); if (C && C != H && !C->bDead) { const FVector2D D = FVector2D(C->GetActorLocation()) - P; if (D.Size() > 900) { S += FVector2D::DotProduct(D.GetSafeNormal(), V) * 1.6f; } } } if (S > Mx) { Mx = S; Mieux = P + V * 330; }
	}
	J->But = Mieux; if (FVector2D::Distance(Mieux, P) > 50) { H->OrderMove(Pres(Mieux, 500)); } else if (H->Order != EMobaOrder::Idle) { H->OrderStop(); }
}
