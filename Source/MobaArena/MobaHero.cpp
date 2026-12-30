#include "MobaHero.h"
#include "MobaMarche.h"
#include "MobaMods.h"
#include "MobaSurvie.h"
#include "MobaTerres.h"
#include "MobaEpreuve.h"
#include "MobaReglages.h"
#include "MobaArena.h"
#include "MobaCartes.h"
#include "MobaDomination.h"
#include "MobaCompagnons.h"
#include "MobaFx.h"
#include "MobaParticules.h"
#include "MobaGameMode.h"
#include "MobaSon.h"
#include "MobaWorld.h"
#include "Animation/AnimInstance.h"
#include "Animation/AnimSequence.h"
#include "Components/CapsuleComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Materials/MaterialInstanceDynamic.h"

AMobaHero::AMobaHero(const FObjectInitializer& O) : Super(O.SetDefaultSubobjectClass<UMobaMarche>(ACharacter::CharacterMovementComponentName))
{
	Kind = EMobaKind::Hero;
	GetCapsuleComponent()->InitCapsuleSize(40.f, 96.f);
	GetMesh()->SetRelativeLocationAndRotation(FVector(0, 0, -96), FRotator(0, -90, 0));
	Model->SetVisibility(false);
	UnitRadius = 45;

	TeamRing = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("TeamRing"));
	TeamRing->SetupAttachment(GetCapsuleComponent());
	TeamRing->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	TeamRing->SetCanEverAffectNavigation(false);
	TeamRing->SetCastShadow(false);
	TeamRing->SetRelativeLocation(FVector(0, 0, -91));
	TeamRing->SetRelativeScale3D(FVector(1.35f, 1.35f, 1));
}

void AMobaHero::Setup(int32 InHeroIdx, EMobaTeam InTeam, const FVector& InHome, bool bInDisplay)
{
	HeroIdx = InHeroIdx; Team = InTeam; Home = InHome; bDisplay = bInDisplay;
	const FMobaHeroDef& D = Def();
	DisplayName = D.Name;
	Scale = D.Scale;

	const TCHAR* Skel = D.bFemale ? TEXT("/Game/Characters/Mannequins/Meshes/SKM_Quinn_Simple.SKM_Quinn_Simple") : TEXT("/Game/Characters/Mannequins/Meshes/SKM_Manny_Simple.SKM_Manny_Simple");
	// Corps sculpte du champion ; a defaut, le mannequin et ses pieces d'armure.
	const FString Own = FString::Printf(TEXT("/Game/Moba/Meshes/SK_H%d.SK_H%d"), D.Corps(HeroIdx), D.Corps(HeroIdx));
	USkeletalMesh* Body = LoadObject<USkeletalMesh>(nullptr, *Own, nullptr, LOAD_NoWarn | LOAD_Quiet);
	const bool bSculpted = Body != nullptr;
	if (!Body) { Body = LoadObject<USkeletalMesh>(nullptr, Skel); }
	if (Body) { GetMesh()->SetSkeletalMeshAsset(Body); }
	if (UClass* Abp = LoadClass<UAnimInstance>(nullptr, TEXT("/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed.ABP_Unarmed_C"))) { GetMesh()->SetAnimInstanceClass(Abp); }
	GetMesh()->SetRelativeScale3D(FVector(Scale));
	GetMesh()->VisibilityBasedAnimTickOption = Moba::Serveur() || Moba::Carte().Regle == EMobaRegle::Royale ? EVisibilityBasedAnimTickOption::OnlyTickMontagesWhenNotRendered : EVisibilityBasedAnimTickOption::AlwaysTickPose;      // hors de l'image, les os attendent
	GetMesh()->bEnableUpdateRateOptimizations = true; GetMesh()->OnAnimUpdateRateParamsCreated.BindLambda([](FAnimUpdateRateParameters* P) { P->BaseNonRenderedUpdateRate = 8; P->BaseVisibleDistanceFactorThesholds.Reset(); });      // a l'ecran, chaque image compte ; ailleurs, une sur huit

	BodyMats.Reset();
	for (int32 i = 0; i < GetMesh()->GetNumMaterials(); ++i)
	{
		if (bSculpted)
		{
			UMaterialInstanceDynamic* Dyn = GetMesh()->CreateDynamicMaterialInstance(i);
			if (!Dyn) { continue; }
			Dyn->SetVectorParameterValue(TEXT("Accent"), D.Accent);
			Dyn->SetVectorParameterValue(TEXT("TeamColor"), Moba::TeamColor(Team));
			BodyMats.Add(Dyn);
			continue;
		}
		if (UMaterialInterface* M = Moba::Material(FString::Printf(TEXT("MI_Hero%s_%d"), D.bFemale ? TEXT("F") : TEXT("M"), FMath::Min(i, 1))))
		{
			UMaterialInstanceDynamic* Dyn = UMaterialInstanceDynamic::Create(M, this);
			Dyn->SetVectorParameterValue(TEXT("ColorA"), i == 0 ? D.ColorA : D.ColorB);
			Dyn->SetVectorParameterValue(TEXT("ColorB"), i == 0 ? D.ColorB : D.ColorA);
			Dyn->SetVectorParameterValue(TEXT("Accent"), D.Accent);
			GetMesh()->SetMaterial(i, Dyn);
			BodyMats.Add(Dyn);
		}
	}
	AttackAnimSeq = Moba::Anim(D.AttackAnim);
	CastAnim = Moba::Anim(TEXT("Unarmed/Attack/MM_ChargedAttack"));
	DeathAnim = Moba::Anim(TEXT("Death/MM_Death_Front_01"));
	if (!bSculpted) { AttachGear(); }

	if (UStaticMesh* P = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Plane.Plane"))) { TeamRing->SetStaticMesh(P); }
	if (UMaterialInterface* M = Moba::Material(TEXT("M_FxRing")))
	{
		UMaterialInstanceDynamic* Dyn = UMaterialInstanceDynamic::Create(M, this);
		Dyn->SetVectorParameterValue(TEXT("Color"), FLinearColor(0.40f, 0.60f, 0.72f));
		Dyn->SetScalarParameterValue(TEXT("Opacity"), 0); Dyn->SetScalarParameterValue(TEXT("Fill"), 0); Dyn->SetScalarParameterValue(TEXT("Thin"), 0.9f);
		TeamRing->SetMaterial(0, Dyn); CercleMat = Dyn;
	}
	TeamRing->SetVisibility(false);

	TeinteChroma(); if (HeroIdx == 13 || HeroIdx == 66) { Rank[3] = 1; }
	RecomputeStats();
	HP = Stats.HP; Mana = Stats.Mana;
}

/** Variante de couleur choisie dans le client : la matiere deplace la teinte des etoffes, pas celle de la peau. */
void AMobaHero::TeinteChroma()
{
	for (UMaterialInstanceDynamic* M : BodyMats) { if (M) { M->SetVectorParameterValue(TEXT("Chroma"), Moba::Chromas()[FMath::Clamp(Chroma, 0, Moba::Chromas().Num() - 1)].V); } }
}

void AMobaHero::AttachGear()
{
	for (UStaticMeshComponent* G : Gear) { if (G) { G->DestroyComponent(); } }
	Gear.Reset();
	USkeletalMesh* SK = GetMesh()->GetSkeletalMeshAsset();
	if (!SK) { return; }
	const FReferenceSkeleton& Ref = SK->GetRefSkeleton();

	// Les pieces d'equipement sont modelisees dans l'espace du mannequin (pose de reference) :
	// on calcule la transformation qui les rend solidaires de l'os choisi.
	auto RefCS = [&Ref](int32 Bone)
	{
		FTransform T = FTransform::Identity;
		while (Bone != INDEX_NONE) { T = T * Ref.GetRefBonePose()[Bone]; Bone = Ref.GetParentIndex(Bone); }
		return T;
	};
	auto Add = [&](const FString& Suffix, FName Bone, bool bInHand)
	{
		UStaticMesh* SM = Moba::Mesh(FString::Printf(TEXT("SM_H%d_%s"), HeroIdx, *Suffix));
		const int32 Idx = Ref.FindBoneIndex(Bone);
		if (!SM || Idx == INDEX_NONE) { return; }
		UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(this);
		C->SetStaticMesh(SM);
		C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		C->SetCanEverAffectNavigation(false);
		C->SetupAttachment(GetMesh(), Bone);
		C->RegisterComponent();
		if (bInHand)
		{
			// Arme : origine dans la paume, axe long perpendiculaire aux doigts.
			C->SetRelativeLocationAndRotation(FVector(Bone == TEXT("hand_l") ? 9.f : -9.f, Bone == TEXT("hand_l") ? -3.f : 3.f, 0), FRotator(0, 0, 0));
		}
		else { C->SetRelativeTransform(RefCS(Idx).Inverse()); }
		for (int32 i = 0; i < C->GetNumMaterials(); ++i)
		{
			if (UMaterialInstanceDynamic* D = C->CreateDynamicMaterialInstance(i)) { D->SetVectorParameterValue(TEXT("TeamColor"), Moba::TeamColor(Team)); }
		}
		Gear.Add(C);
	};
	Add(TEXT("Head"), TEXT("head"), false);
	Add(TEXT("Body"), TEXT("spine_05"), false);
	Add(TEXT("ArmL"), TEXT("upperarm_l"), false);
	Add(TEXT("ArmR"), TEXT("upperarm_r"), false);
	Add(TEXT("Hips"), TEXT("pelvis"), false);
	Add(TEXT("Weapon"), TEXT("hand_r"), true);
	Add(TEXT("WeaponL"), TEXT("hand_l"), true);
}

void AMobaHero::RecomputeStats()
{
	bStats = false;
	const FMobaHeroDef& D = Def();
	const float L = Level - 1, OldMax = Stats.HP, OldMana = Stats.Mana;
	FMobaStats N = D.Base;
	N.HP += D.PerLevel.HP * L; N.HPRegen += D.PerLevel.HPRegen * L; N.Mana += D.PerLevel.Mana * L; N.ManaRegen += D.PerLevel.ManaRegen * L;
	N.AD += D.PerLevel.AD * L; N.Armor += D.PerLevel.Armor * L; N.MR += D.PerLevel.MR * L; Nu = N;
	CompteEffets();
	FMobaStats B; B.AS = D.PerLevel.AS * L;
	if (const AMobaGameMode* G5 = GM(); G5 && (int32)Team < 2 && G5->Vouivres[(int32)Team].Num())
	{
		const bool bAme = G5->Ame(Team); const float K = bAme ? 1.5f : 1.f; const int32 Br = G5->NbVouivres(Team, 0), On = G5->NbVouivres(Team, 1), Ro = G5->NbVouivres(Team, 2), Ve = G5->NbVouivres(Team, 3);
		B.AD += (3 + Level * 0.9f) * Br * K; B.AP += (6 + Level * 1.5f) * Br * K; B.HPRegen += (4 + Level * 0.8f) * On * K; B.ManaRegen += 3.f * On * K; B.Armor += (4 + Level * 0.45f) * Ro * K; B.MR += (4 + Level * 0.45f) * Ro * K; B.MSPct += 0.035f * Ve * K; B.Hate += 5.f * Ve * K;
	}
	if (Crest == EMobaBuff::Tide) { B.Hate += 20; B.ManaRegen += 6; }
	StatsRunes(B); PassifStats(B); ObjetsStats(B); const AMobaGameMode* Gr = GM(); if (Gr && Gr->Survie) { Gr->Survie->Stats(this, B); } if (Gr && Gr->Terres) { Gr->Terres->Stats(this, B); } if (Gr && Gr->Epreuve) { Gr->Epreuve->Stats(this, B); }
	for (const FBienfait& X : Bienfaits) { B.Plus(X.S); }
	PassifFin(B); Bonus = B; const float AS = D.Base.AS * FMath::Max(0.2f, 1 + B.AS); N.Plus(B); N.AS = AS; if (Gr && Gr->Survie) { N.HPRegen = 0; } if (Gr && Gr->Terres) { N.HPRegen *= Gr->Terres->Regain(this); } Stats = N;
	if (OldMax > 0 && !bDead) { HP = FMath::Clamp(HP + FMath::Max(0.f, N.HP - OldMax), 1.f, N.HP); Mana = FMath::Clamp(Mana + FMath::Max(0.f, N.Mana - OldMana), 0.f, N.Mana); }
}

int32 AMobaHero::GoldValue() const { return FMath::Clamp(280 + Streak * 60 - (Streak == 0 ? FMath::Max(0, Deaths - Kills - 2) * 35 : 0), 120, 700); }

bool AMobaHero::AuComptoir() const { const AMobaGameMode* G = GM(); if (G && G->Epreuve) { return G->Epreuve->Comptoir(this); } return InFountain() || bDead || (G && G->Terres && G->Terres->PresFoyer(this)); }
bool AMobaHero::InFountain() const { if (Moba::Carte().Regle >= EMobaRegle::Royale) { return false; } return FVector::Dist2D(GetActorLocation(), Home) < 700; }

void AMobaHero::GainXP(float Amount)
{
	if (Level >= 18 || Moba::Carte().Regle == EMobaRegle::Royale) { return; }
	XP += Amount;
	if (FMobaPour Pr(this); bPlayer && Amount >= 1 && MobaOpt::Oui(EOpt::TxExperience)) { if (AMobaGameMode* G = GM()) { G->AddFloatingText(this, FString::Printf(TEXT("+%d exp"), FMath::RoundToInt(Amount)), FLinearColor(0.55f, 0.45f, 1), 0.8f); } }
	while (Level < 18 && XP >= XPForLevel(Level))
	{
		XP -= XPForLevel(Level);
		++Level; ++SkillPoints;
		RecomputeStats(); if (const float* P = Ef(EEff::Chapitre)) { Mana = FMath::Min(Stats.Mana, Mana + Stats.Mana * P[0] / 100); }
		AMobaFx::Column(this, GetActorLocation(), 60, 420, FLinearColor(1, 0.8f, 0.25f), 0.9f);
		AMobaFx::Ring(this, GetActorLocation(), 120, FLinearColor(1, 0.8f, 0.25f), 0.7f, 0.32f);
		if (FMobaPour Pr(this); bPlayer) { Moba::Sound2D(this, TEXT("S_LevelUp"), 0.7f); if (AMobaGameMode* G = MobaOpt::Oui(EOpt::TxNiveau) ? GM() : nullptr) { G->AddFloatingText(this, TEXT("Niveau supérieur !"), FLinearColor(1, 0.85f, 0.35f), 1.15f); } }
	}
}

void AMobaHero::GainGold(float Amount, bool bShow, AMobaUnit* Sur)
{
	Gold += Amount; OrGagne += FMath::Max(0.f, Amount);
	if (FMobaPour Pr(this); bShow && bPlayer && MobaOpt::Oui(EOpt::TxOr))
	{
		if (AMobaGameMode* G = GM()) { G->AddFloatingText(Sur && !Sur->IsHidden() ? Sur : this, FString::Printf(TEXT("+%d or"), FMath::RoundToInt(Amount)), FLinearColor(1, 0.82f, 0.2f), 1.1f, true); }
		Moba::Sound2D(this, TEXT("S_Gold"), 0.35f);
	}
}

bool AMobaHero::CanRankUp(int32 S) const
{
	if (SkillPoints <= 0 || S < 0 || S > 3) { return false; }
	if (Moba::Carte().Regle == EMobaRegle::Royale) { return S < 3 && Rank[S] == 0; }
	const int32 K = HeroIdx == 13 || HeroIdx == 66;     // Ysra et Magda changent de forme des le premier niveau
	if (S == 3) { return Rank[3] < 3 + K && Level >= 6 + 5 * (Rank[3] - K); }
	return Rank[S] < 5 && Level >= Rank[S] * 2 + 1;
}
bool AMobaHero::RankUp(int32 S)
{
	if (!CanRankUp(S)) { return false; } if (FMobaOrdre::Part(EOrdre::Rang, S)) { return true; }
	if (AMobaGameMode* G = GM(); G && G->Survie) { G->Survie->Choisi(this, S); return true; }
	++Rank[S]; --SkillPoints; return true;
}

float AMobaHero::Prix(int32 I, TArray<int32>* Prises) const
{
	const TArray<FMobaItem>& All = Moba::Items(); TArray<int32> Inv = Items; float P = All[I].Cost;
	TFunction<void(int32)> Voit = [&](int32 K) { for (int32 C : All[K].De) { const int32 F = Inv.Find(C); if (F != INDEX_NONE) { Inv[F] = -1; P -= All[C].Cost; if (Prises) { Prises->Add(F); } } else { Voit(C); } } };
	Voit(I); return P;
}
FString AMobaHero::Conflit(int32 I, const TArray<int32>& Prises) const
{
	const TArray<FMobaItem>& All = Moba::Items(); const FMobaItem& It = All[I];
	for (int32 k = 0; k < Items.Num(); ++k)
	{
		if (Prises.Contains(k)) { continue; }
		if (It.Rang == 2 && All[Items[k]].Rang == 2) { return TEXT("Une seule paire de bottes"); }
		if (It.Rang == 5 && Items[k] == I) { return TEXT("Vous avez déjà cet objet"); }
		if (!It.Groupe.IsEmpty() && All[Items[k]].Groupe == It.Groupe) { return FString::Printf(TEXT("Un seul objet « %s » à la fois"), *It.Groupe); }
	}
	return FString();
}
FString AMobaHero::Refus(int32 I, bool bIci, bool* Plein) const
{
	const TArray<FMobaItem>& All = Moba::Items(); if (!All.IsValidIndex(I)) { return TEXT("Objet inconnu"); } if (Moba::Carte().Regle == EMobaRegle::Royale) { return TEXT("Seuls les marchands vendent ici"); }
	const FMobaItem& It = All[I]; TArray<int32> Prises; const float P = Prix(I, &Prises);
	if (bIci && !AuComptoir()) { return Moba::Carte().Regle == EMobaRegle::Terres ? TEXT("Il faut être près de votre foyer") : (Moba::Carte().bEpreuve() ? TEXT("La boutique ouvre au marché") : TEXT("La boutique est à la fontaine")); }
	if (Moba::Carte().bEpreuve() && (It.Rang == 6 || It.Ef(EEff::Jungle) || It.Ef(EEff::Quete) || I == 41)) { return TEXT("Ne sert à rien dans la Lice"); }
	if (It.Rang == 6) { return Balise == I ? TEXT("Déjà équipée") : (I == 49 && Level < 9 ? TEXT("Disponible au niveau 9") : TEXT("")); }
	if (It.Cost <= 0)
	{
		if (It.Ef(EEff::QueteFin)) { return Items.Contains(54) && QueteN() >= 900 ? TEXT("") : TEXT("Récompense de la quête du Carnet des routes"); }
		return TEXT("Ne s'achète pas");
	}
	if (It.De.Num() == 0 && It.Rang == 5) { return TEXT("S'obtient en améliorant un autre objet"); }
	const bool bPile = It.Conso() && Items.Contains(I); const int32 Max = It.Pile() + (It.Ef(EEff::BaliseC) && Ef(EEff::Veille) ? 1 : 0);
	if (bPile && NombreEn(Items.Find(I)) >= Max) { return Max > 1 ? FString::Printf(TEXT("%d au maximum"), Max) : TEXT("Vous avez déjà cet objet"); }
	int32 Majeurs = 0; for (int32 K : Items) { Majeurs += All[K].Rang == 5; }
	if (It.Ef(EEff::Sup) && Majeurs < 2) { return TEXT("Demande deux objets majeurs terminés"); }
	if (It.Ef(EEff::Jungle) && Invo[0] != Invo::Foudre && Invo[1] != Invo::Foudre) { return TEXT("Demande le sort Foudre sauvage"); }
	if (const FString Non = Conflit(I, Prises); !Non.IsEmpty()) { return Non; }
	if (Gold < P) { return FString::Printf(TEXT("Il manque %d or"), FMath::CeilToInt(P - Gold)); }
	if (!bPile && Items.Num() - Prises.Num() >= 6) { if (Plein) { *Plein = true; } return TEXT("Inventaire plein"); }
	return FString();
}
int32 AMobaHero::Piece(int32 I) const
{
	const TArray<FMobaItem>& All = Moba::Items(); if (Gold >= Prix(I)) { return I; }
	TArray<int32> Inv = Items; int32 Best = -1; float BP = 0;
	TFunction<void(int32)> Voit = [&](int32 K)
	{
		for (int32 C : All[K].De)
		{
			const int32 F = Inv.Find(C); if (F != INDEX_NONE) { Inv[F] = -1; continue; }
			const float P = Prix(C); if (Gold >= P && All[C].Cost > BP) { BP = All[C].Cost; Best = C; } else if (Gold < P) { Voit(C); }
		}
	};
	Voit(I); return Best;
}
bool AMobaHero::Buy(int32 I)
{
	if (!Refus(I).IsEmpty()) { return false; } if (FMobaOrdre::Part(EOrdre::Achat, I)) { return true; }
	const FMobaItem& It = Moba::Items()[I]; TArray<int32> Prises; const float P = Prix(I, &Prises);
	FAchat Av; Av.Items = Items; Av.Etat = Etat; Av.Balise = Balise; Av.Rendu = P;
	if (It.Rang == 6) { Balise = I; BaliseN = FMath::Min(BaliseN, 1); if (BaliseN < 1) { BaliseCD = FMath::Max(BaliseCD, 60.f); } }
	else if (It.Conso() && Items.Contains(I)) { ++Etat.FindOrAdd(I).N; }
	else
	{
		if (It.Ef(EEff::QueteFin)) { const int32 C = Items.Find(54); Items[C] = I; Etat.FindOrAdd(I).N = 4; }
		else { Prises.Sort([](int32 X, int32 Y) { return X > Y; }); const int32 Case = Prises.Num() ? Prises.Last() : Items.Num(); for (int32 K : Prises) { Items.RemoveAt(K); } Items.Insert(I, FMath::Min(Case, Items.Num())); }
		FEtat& E = Etat.FindOrAdd(I); if (It.Conso()) { const float* G = It.Ef(EEff::Gourde); E.N = G ? (int32)G[2] : 1; } if (Items.FilterByPredicate([I](int32 X) { return X == I; }).Num() == 1) { E.CD = 0; }
		if (const float* X = It.Ef(EEff::Premier)) { EffCD[(int32)EEff::Premier] = 0; }
	}
	Gold -= P; if (It.Rang == 5 && A(4, 5)) { const float R = It.Cost * 0.06f; Gold += R; Av.Rendu -= R; }
	Achats.Add(Av); RecomputeStats();
	return true;
}
bool AMobaHero::UndoBuy()
{
	if (!CanUndoBuy() || Gold + Achats.Last().Rendu < 0) { return false; } if (FMobaOrdre::Part(EOrdre::Annule)) { return true; }
	const FAchat Av = Achats.Pop(); Items = Av.Items; Etat = Av.Etat; Balise = Av.Balise; Gold += Av.Rendu; RecomputeStats();
	return true;
}
float AMobaHero::Revente(int32 Slot) const { const FMobaItem& It = Moba::Items()[Items[Slot]]; return FMath::FloorToFloat(It.Cost * (It.Rang <= 1 ? 0.4f : 0.7f)); }
bool AMobaHero::Sell(int32 Slot)
{
	if (!Items.IsValidIndex(Slot) || !AuComptoir() || Moba::Items()[Items[Slot]].Cost <= 0) { return false; } if (FMobaOrdre::Part(EOrdre::Vente, Slot)) { return true; }
	FAchat Av; Av.Items = Items; Av.Etat = Etat; Av.Balise = Balise; Av.Rendu = -Revente(Slot); Gold += Revente(Slot);
	const int32 I = Items[Slot]; if (Moba::Items()[I].Conso() && NombreEn(Slot) > 1) { --Etat[I].N; } else { Items.RemoveAt(Slot); if (!Items.Contains(I)) { Etat.Remove(I); } }
	Achats.Add(Av); RecomputeStats();
	return true;
}

float AMobaHero::AbilityCD(int32 S) const
{
	const FMobaAbility& X = Sort(S); const float H = FMath::Max(0.f, Stats.Hate + (S == 3 ? HateUltime() : (Ef(EEff::Chojin) ? 25.f : 0.f)));
	return FMath::Max(0.5f, (X.CD - X.CDPerLevel * FMath::Max(0, Rank[S] - 1)) * 100 / (100 + H) * Moba::Carte().KRecharge);
}
float AMobaHero::AbilityDamage(int32 S) const
{
	const FMobaAbility& X = Sort(S);
	return X.Damage + X.DamagePerLevel * FMath::Max(0, Rank[S] - 1) + X.ADRatio * Stats.AD + X.APRatio * Stats.AP + X.BADRatio * Bonus.AD + X.PVMoi * Stats.HP;
}

bool AMobaHero::CanCast(int32 S, FString* Why) const
{
	auto No = [Why](const TCHAR* T) { if (Why) { *Why = T; } return false; };
	if (bDead) { return No(TEXT("")); }
	const FMobaAbility& X = Sort(S);
	if (X.bPassif) { return No(TEXT("Cette capacité agit toute seule")); }
	if (Rank[S] <= 0) { return No(TEXT("Sort pas encore appris")); }
	if (Silencieux()) { return No(TEXT("Réduit au silence")); }
	if (PhaseT[S] <= 0)
	{
		if (Cooldown[S] > 0 && X.Charges == 0) { return No(TEXT("Sort en recharge")); } if (X.Charges > 0 && (Reserve[S] <= 0 || Cooldown[S] > 0)) { return No(TEXT("Sort en recharge")); }
		if (Mana < X.Mana * (EffT[(int32)EEff::Actualise] > 0 ? 2 : 1)) { return No(TEXT("Pas assez de mana")); }
	}
	if (!CanAct() || PendingSlot >= 0) { return No(TEXT("Impossible pour le moment")); }
	if ((X.Type == EMobaCast::Dash || X.Type == EMobaCast::Blink) && (RootT > 0 || CCt[ECC::Cloue] > 0)) { return No(TEXT("Immobilisé")); }
	return true;
}

/** Cible d'un sort vise sur une unite : celle sous le curseur, sinon la plus proche du curseur. */
AMobaUnit* AMobaHero::CibleSort(int32 S, const FVector& Where, AMobaUnit* Vise) const
{
	const bool bAllie = Sort(S).Type == EMobaCast::Ally;
	const bool bTous = HeroIdx == 53 && S == 2;                       // le fil de Mireille s'accroche aux deux camps
	auto Bon = [&](const AMobaUnit* U) { if (bTous && U != this && IsValid(U) && !U->bDead && U->Team == Team && (U->IsHero() || U->Kind == EMobaKind::Minion)) { return true; } return IsValid(U) && !U->bDead && !U->IsStructure() && U->Kind != EMobaKind::Ward && (bAllie ? U->Team == Team && U->IsHero() : U->Team != Team && U->CanBeTargetedBy(this)); };
	if (Bon(Vise)) { return Vise; }
	AMobaUnit* B = nullptr; float BD = 240; for (AMobaUnit* U : GM()->Units) { if (!Bon(U)) { continue; } const float D = FVector::Dist2D(U->GetActorLocation(), Where) - U->Radius() - (U->IsHero() ? 60 : 0); if (D < BD) { BD = D; B = U; } }
	return B;
}

bool AMobaHero::CastSpell(int32 S, const FVector& Where, AMobaUnit* Vise, FString* Why)
{
	if (!CanCast(S, Why)) { return false; }
	if (Moba::Miroir())
	{
		if (PhaseT[S] <= 0 && Sort(S).Type == EMobaCast::Unit) { Vise = CibleSort(S, Where, Vise); if (!Vise) { if (Why) { *Why = TEXT("Visez une cible"); } return false; } }
		FMobaOrdre::Part(EOrdre::Sort, S, &Where, Vise); if (GM()->PlayerHero == this) { Annonce(S, Where, Vise); } return true;
	}
	if (bMonte) { if (AMobaGameMode* G = GM(); G && G->Survie) { G->Survie->Descend(this, false); } else if (G && G->Terres) { G->Terres->Descend(this, false); } }
	const FMobaAbility& X = Sort(S); ApprocheS = -1;
	if (PhaseT[S] > 0) { const float Tenu = CanalT; CanalT = 0; if (!Relance(S, Where, Vise)) { CanalT = Tenu; return false; } CancelRecall(); return true; }
	if (X.Type == EMobaCast::Unit || X.Type == EMobaCast::Ally)
	{
		Vise = CibleSort(S, Where, Vise); if (!Vise && X.Type == EMobaCast::Ally) { Vise = this; }
		if (!Vise) { if (Why) { *Why = TEXT("Visez une cible"); } return false; }
		if (Vise != this && EdgeDist(Vise) > X.Range) { if (bBot) { return false; } OrderMove(Vise->Ground()); ApprocheS = S; ApprocheU = Vise; ApprocheLoc = OrderLoc; return true; }      // trop loin : on s'approche d'abord
	}
	Paye = X.Mana * (EffT[(int32)EEff::Actualise] > 0 ? 2 : 1); Mana -= Paye;
	if (X.Charges > 0) { if (Reserve[S] == X.Charges) { ReserveT[S] = AbilityCD(S); } --Reserve[S]; Cooldown[S] = 0.6f; } else { Cooldown[S] = AbilityCD(S); }
	CancelRecall(); PassageT = 0; BrumeT = 0;
	AnnuleElan(); CanalT = 0;
	LastCombatTime = GetWorld()->GetTimeSeconds();
	if (!X.bStealth) { StealthT = CamoT = 0; }          // un sort non cible ne montre pas qui le lance depuis un buisson
	if (PassifAvant()) { PassifSort(S); }

	const bool bInstant = X.Type == EMobaCast::Buff || X.Type == EMobaCast::Dash || X.Type == EMobaCast::Blink || X.bBascule;
	if (X.Type != EMobaCast::Buff && X.Type != EMobaCast::Heal) { FaceTo(Vise ? Vise->GetActorLocation() : Where, 0); }
	if (bInstant) { LanceSort(S, Where, Vise); }
	else
	{
		HaltMove();
		PendingSlot = S; PendingWhere = Where; PendingVise = Vise; CastLockT = X.Canal > 0 ? X.Canal : 0.2f;
		++NbGestes; if (CastAnim && !Bete()) { JoueGeste(); }
	}
	return true;
}

void AMobaHero::LanceSort(int32 S, const FVector& Where, AMobaUnit* Vise)
{
	// La lame ensorcelee s'arme avant : un sort qui touche tout de suite s'en sert deja.
	float& Lame = EffT[(int32)EEff::LameSort]; const float Avant = Lame; if (Ef(EEff::LameSort) && EffCD[(int32)EEff::LameSort] <= 0) { Lame = 10; }
	const FString Bruit = MobaSon::NomSort(this, S); const TWeakObjectPtr<AMobaUnit> V(Vise); bRendu = false; { const FMobaSonSort Tait(this); Execute(S, Where, Vise); } if (bRendu) { Lame = Avant; return; } MobaSon::Sort(this, S, Bruit); if (bDead) { return; }
	ObjetsSort(S); if (!PassifAvant()) { PassifSort(S); } Mods.Joue(this, EQuand::Sort, V.Get(), S);
}

void AMobaHero::Execute(int32 S, const FVector& Where, AMobaUnit* Vise)
{
	const FMobaAbility A = Sort(S);
	AMobaGameMode* G = GM();
	if (!G) { return; }
	FMobaHit H = FMobaHit::De(A, AbilityDamage(S)); H.Sort = S; H.bZone = A.Type != EMobaCast::Unit && A.Type != EMobaCast::Line;
	const int32 R = FMath::Max(1, Rank[S]);
	FVector Dir = (Where - GetActorLocation()).GetSafeNormal2D();
	if (Dir.IsNearlyZero()) { Dir = GetActorForwardVector(); }

	if (SortSpecial(S, Where, Vise, H, A)) { return; }
	switch (A.Type)
	{
	case EMobaCast::Line:
	{
		for (int32 i = 0; i < A.Count; ++i)
		{
			const float Ang = A.Count > 1 ? (i - (A.Count - 1) * 0.5f) * (A.Angle > 0 ? A.Angle / (A.Count - 1) : 15.f) : 0.f;
			const FVector D = Dir.RotateAngleAxis(Ang, FVector::UpVector);
			if (AMobaProjectile* P = GetWorld()->SpawnActor<AMobaProjectile>(GetActorLocation() + D * 60 + FVector(0, 0, 10), D.Rotation())) { P->InitLine(this, D, H, A); }
		}
		Moba::Sound(this, A.Range > 5000 ? TEXT("S_Boom") : TEXT("S_Cast"), GetActorLocation(), 0.6f);
		break;
	}
	case EMobaCast::Ground:
	{
		FVector P = Where; const FVector Off = FVector(P.X - GetActorLocation().X, P.Y - GetActorLocation().Y, 0);
		P = Ground() + Off.GetClampedToMaxSize(A.Range);
		if (AMobaArea* Z = GetWorld()->SpawnActor<AMobaArea>(FVector(P.X, P.Y, Moba::FloorZ(this, P)), FRotator::ZeroRotator)) { Z->Init(this, A, H); }
		MobaFlux::Depart(this, A.Style, GetActorLocation() + Dir * 40 + FVector(0, 0, 50), FVector(0, 0, 1), A.Color);
		Moba::Sound(this, TEXT("S_Cast"), GetActorLocation(), 0.6f);
		break;
	}
	case EMobaCast::Nova:
		for (AMobaUnit* U : G->EnemiesInRadius(Team, GetActorLocation(), A.Radius)) { U->TakeHit(this, H); }
		MobaFlux::Onde(this, A.Style, GetActorLocation(), A.Radius, A.Color, S == 3);
		Moba::Sound(this, S == 3 ? TEXT("S_Boom") : TEXT("S_Slash"), GetActorLocation(), 0.7f);
		if (S == 3) { G->ShakeCamera(GetActorLocation(), 1.f); }
		break;
	case EMobaCast::Dash:
	{
		const FVector Off = FVector(Where.X - GetActorLocation().X, Where.Y - GetActorLocation().Y, 0);
		FVector Dest = Ground() + Off.GetClampedToMaxSize(A.Range), P;
		if (!Moba::ProjectToNav(this, Dest, P, 500)) { P = Ground(); }
		const FMobaAbility Ab = A; const bool bUlt = S == 3;
		TWeakObjectPtr<AMobaHero> Self(this);
		DashTo(P, A.Speed, [Self, Ab, H, bUlt]()
		{
			AMobaHero* Me = Self.Get(); AMobaGameMode* Gm = Me ? Me->GM() : nullptr;
			if (!Gm) { return; }
			for (AMobaUnit* U : Gm->EnemiesInRadius(Me->Team, Me->GetActorLocation(), Ab.Radius)) { U->TakeHit(Me, H); }
			MobaFlux::Onde(Me, Ab.Style, Me->GetActorLocation(), Ab.Radius, Ab.Color, bUlt);
			Moba::Sound(Me, bUlt ? TEXT("S_Boom") : TEXT("S_Slash"), Me->GetActorLocation(), 0.7f);
			if (bUlt) { Gm->ShakeCamera(Me->GetActorLocation(), 0.8f); }
		});
		ElanRuneT = 4; MobaFlux::Depart(this, A.Style, GetActorLocation(), -Dir, A.Color); ElanStyle = A.Style; ElanC = A.Color; ElanT = 0;
		Moba::Sound(this, TEXT("S_Dash"), GetActorLocation(), 0.6f);
		break;
	}
	case EMobaCast::Cone:
		for (AMobaUnit* U : G->EnemiesInRadius(Team, GetActorLocation(), A.Range)) { if (FVector::DotProduct((U->GetActorLocation() - GetActorLocation()).GetSafeNormal2D(), Dir) > FMath::Cos(FMath::DegreesToRadians(A.Angle * 0.5f)) || EdgeDist(U) < 10) { U->TakeHit(this, H); } }
		for (int32 k = 1; k < 5; ++k) { for (int32 j = -1; j <= 1; ++j) { const FVector V = Dir.RotateAngleAxis(j * A.Angle * 0.36f, FVector::UpVector); MobaFlux::Impact(this, A.Style, GetActorLocation() + V * A.Range * k * 0.23f, V, A.Color, 0.7f + 0.14f * k); } }
		Moba::Sound(this, TEXT("S_Slash"), GetActorLocation(), 0.7f);
		break;
	case EMobaCast::Unit:
		if (!Vise || Vise->bDead) { break; }
		if (Stats.Range > 250 && A.Speed > 0) { if (AMobaProjectile* P = GetWorld()->SpawnActor<AMobaProjectile>(MuzzleLocation(), GetActorRotation())) { P->InitHoming(this, Vise, H, A.Speed, TEXT("SM_Bolt"), A.Color, 1.2f); } }
		else { Vise->TakeHit(this, H); MobaFlux::Impact(this, A.Style, Vise->GetActorLocation() + FVector(0, 0, 20), Dir, A.Color, 1.3f); }
		Moba::Sound(this, TEXT("S_Cast"), GetActorLocation(), 0.6f);
		break;
	case EMobaCast::Blink:
		SautEclair(Where, A.Range); break;
	case EMobaCast::Ally:
	case EMobaCast::Buff:
	case EMobaCast::Heal:
	{
		TArray<AMobaHero*> Targets;
		if (A.Type == EMobaCast::Buff) { Targets.Add(this); } else if (A.Type == EMobaCast::Ally) { if (AMobaHero* Al = Cast<AMobaHero>(Vise)) { Targets.Add(Al); } }
		else { for (AMobaHero* Ally : G->Heroes) { if (Ally && !Ally->bDead && Ally->Team == Team && FVector::Dist2D(Ally->GetActorLocation(), GetActorLocation()) <= A.Radius) { Targets.Add(Ally); } } }
		const float HealAmt = A.Heal > 0 ? A.Heal + A.HealPerLevel * (R - 1) + A.APRatio * Stats.AP : 0;
		const float ShieldAmt = A.Shield > 0 ? A.Shield + A.ShieldPerLevel * (R - 1) + 0.2f * Stats.AP + 0.04f * Stats.HP : 0;
		for (AMobaHero* T : Targets)
		{
				if (HealAmt > 0) { Soigne(T, HealAmt * (S == 3 && this->A(2, 3) ? 1.12f : 1.f)); }
				if (ShieldAmt > 0) { Protege(T, ShieldAmt * (S == 3 && this->A(2, 3) ? 1.12f : 1.f), A.BuffDur); }
			if (A.BuffMS > 0) { T->Accelere(A.BuffMS, A.BuffDur); }
			if (A.BuffAS > 0) { T->Cadence(A.BuffAS, A.BuffDur); }
			if (A.bStealth) { T->StealthT = A.BuffDur; }
			AMobaFx::Column(this, T->GetActorLocation(), 55, 260, A.Color, 0.6f);
			MobaFlux::Depart(this, A.Style, T->GetActorLocation(), FVector(0, 0, 1), A.Color);
		}
		if (A.Type == EMobaCast::Heal) { MobaFlux::Onde(this, A.Style, GetActorLocation(), A.Radius, A.Color, S == 3); }
		Moba::Sound(this, TEXT("S_Buff"), GetActorLocation(), 0.6f);
		break;
	}
	}
	if (A.Faire.Num()) { MobaMods::Fais(this, A.Faire, Vise, Ground() + FVector(Where.X - GetActorLocation().X, Where.Y - GetActorLocation().Y, 0).GetClampedToMaxSize(A.Range), R, S); }      // sort de mod
}
void AMobaHero::SortPorte(AMobaUnit* T, int32 S) { if (Def().bMod && S < 4 && Sort(S).SurTouche.Num()) { MobaMods::Fais(this, Sort(S).SurTouche, T, T->Ground(), Rank[S], S); } }

bool AMobaHero::SautEclair(const FVector& Where, float Portee)
{
	const FVector Off = FVector(Where.X - GetActorLocation().X, Where.Y - GetActorLocation().Y, 0);
	FVector P; if (!Moba::ProjectToNav(this, Ground() + Off.GetClampedToMaxSize(Portee), P, 400)) { return false; }
	PendingSlot = -1; ElanRuneT = 4;
	AMobaFx::Burst(this, GetActorLocation(), 110, FLinearColor(1, 0.9f, 0.4f));
	HaltMove();
	SetActorLocation(P + FVector(0, 0, GetCapsuleComponent()->GetScaledCapsuleHalfHeight() + 4));
	AMobaFx::Burst(this, GetActorLocation(), 110, FLinearColor(1, 0.9f, 0.4f));
	Moba::Sound(this, TEXT("J_eclair"), GetActorLocation(), 0.8f);
	if (Order == EMobaOrder::Move) { OrderStop(); }
	return true;
}

// =====================================================================================
//  Calculs de combat : runes, objets et capacite passive se combinent
// =====================================================================================
float AMobaHero::Facteur(const AMobaUnit* T, const FMobaHit& H) const { return RunesFacteur(T, H) * ObjetsFacteur(T, H) * PassifFacteur(T, H) * (T->IsStructure() && GM() && (int32)Team < 2 ? 1 + 0.08f * GM()->Vasards[(int32)Team] : 1.f); }
float AMobaHero::Reduit(float Dmg, const AMobaUnit* Src, const FMobaHit& H) { return ObjetsReduit(PassifReduit(Garde60(RunesReduit(Dmg, Src, H), const_cast<AMobaUnit*>(Src), H), Src, H), Src, H); }
void AMobaHero::ApresCoup(AMobaUnit* T, float Total, const FMobaHit& H)
{
	if (H.bRune) { if (Stats.Omni > 0 && !T->IsStructure()) { Heal(Total * Stats.Omni * 0.33f, false); } return; }      // un effet n'en declenche pas d'autres
	Allies60(T, H); PassifCoup(T, Total, H); ObjetsCoup(T, Total, H); RunesCoup(T, Total, H);
}
void AMobaHero::ApresRecu(AMobaUnit* Src, float Total, const FMobaHit& H) { if (H.bRune && Src && Src->IsHero()) { DernierRecu = GetWorld()->GetTimeSeconds(); return; } PassifRecu(Src, Total, H); ObjetsRecu(Src, Total, H); RunesRecu(Src, Total, H); }
float AMobaHero::AttackDamageVs(const AMobaUnit* T) const { float D = Stats.AD; if (T && T->Kind == EMobaKind::Minion) { if (const float* P = Ef(EEff::CoupSbire)) { D += P[0]; } } if (T && T->IsStructure()) { D = FMath::Max(Stats.AD, Nu.AD + 0.6f * Stats.AP); } return D; }
void AMobaHero::PrepareCoup(AMobaUnit* T, FMobaHit& H)
{
	bool bCrit = !T->IsStructure() && FMath::FRand() < Stats.Crit;
	if (!T->IsStructure() && EffN[(int32)EEff::Chasseur] > 0 && EffT[(int32)EEff::Chasseur] > 0) { EffN[(int32)EEff::Chasseur] -= 1; bCrit = true; }
	if (Ef(EEff::CielFendu) && T->IsHero() && T->Marque(this, 1006) <= 0) { bCrit = true; }
	if (bCrit) { H.bCrit = true; H.Damage *= 1.75f + Stats.DegCrit; }
	PassifPrepare(T, H);
}
float AMobaHero::Portee(const AMobaUnit* T) const
{
	float R = Stats.Range; if (EffT[(int32)EEff::Optique] > 0) { R += 100; } if (const float* P = Ef(EEff::Energie)) { if (P[1] == 2 && EffN[(int32)EEff::Energie] >= 100) { R += FMath::Min(150.f, R * 0.35f); } }
	if (Forme && HeroIdx == 13) { R = 110; }
	switch (HeroIdx)
	{
	case 8: break;
	case 16: if (T) { for (const TWeakObjectPtr<AMobaPet>& P : Compagnons) { if (P.IsValid() && !P->bDead && P->Type == EPet::Pion && P->EdgeDist(T) < P->Stats.Range && FVector::Dist2D(P->GetActorLocation(), GetActorLocation()) < 950) { return 1500; } } } break;      // ses pions frappent a sa place
	case 18: if (Allume[0]) { R += 60 + 25 * Rank[0]; } break;
	default: if (HeroIdx >= 30) { R = Portee60(R, T); } break;
	}
	return R;
}
bool AMobaHero::bUsesProjectile() const { return HeroIdx == 66 ? Forme == 1 : !Forme && Def().bRanged && !(HeroIdx == 16 && PN[3] > 0); }
FName AMobaHero::ProjectileMesh() const { switch (HeroIdx) { case 18: return Allume[0] ? TEXT("SM_P_Boulet") : TEXT("SM_Bolt"); case 19: return TEXT("SM_P_Carreau"); case 20: return TEXT("SM_P_Disque"); default: { const FName N = HeroIdx >= 30 ? Tir60() : FName(NAME_None); return N.IsNone() ? FName(TEXT("SM_Bolt")) : N; } } }
void AMobaHero::Interrompu() { if (PendingSlot >= 0 && !Sort(PendingSlot).bBascule) { PendingSlot = -1; } PassageT = 0; BrumeT = 0; CancelRecall(); }
AMobaPet* AMobaHero::Premier(EPet T) const { for (const TWeakObjectPtr<AMobaPet>& P : Compagnons) { if (P.IsValid() && !P->bDead && P->Type == T) { return P.Get(); } } return nullptr; }
int32 AMobaHero::Combien(EPet T) const { int32 N = 0; for (const TWeakObjectPtr<AMobaPet>& P : Compagnons) { N += P.IsValid() && !P->bDead && P->Type == T; } return N; }

void AMobaHero::StartRecall()
{
	if (FMobaOrdre::Part(EOrdre::Rappel)) { if (Order != EMobaOrder::Idle && !InFountain() && CanAct()) { Order = EMobaOrder::Idle; OrderTarget = nullptr; HaltMove(); } return; }
	// Battle royale : la meme touche appelle la monture
	if (AMobaGameMode* G = GM(); G && G->Survie) { if (bMonte) { G->Survie->Descend(this, false); return; } if (bDead || Vol > 0 || RecallT > 0 || !CanMove()) { return; } OrderStop(); RecallT = 1.5f; ApprocheS = -1; return; }
	if (bDead || RecallT > 0 || !CanAct() || InFountain() || Moba::Carte().Regle == EMobaRegle::Melee || Moba::Carte().bEpreuve()) { return; } if (AMobaGameMode* Gt = GM(); Gt && Gt->Terres) { Gt->Terres->Descend(this, false); }
	OrderStop();
	RecallT = DureeRappel(); PassageT = 0; ApprocheS = -1;
	
}

float AMobaHero::TakeHit(AMobaUnit* Source, const FMobaHit& Hit)
{
	if (bDead || bDisplay || Moba::Miroir()) { return 0; }
	if (Hit.Damage > 0) { CancelRecall(); }
	const float Pris = Super::TakeHit(Source, Hit); if (PlancherT > 0 && !bDead) { HP = FMath::Max(HP, FMath::Min(PlancherPV, Stats.HP)); } return Pris;
}

void AMobaHero::Die(AMobaUnit* Killer)
{
	if (bDead) { return; }
	CancelRecall(); PendingSlot = -1; ApprocheS = -1; PotionT = 0; PassageT = 0; BrumeT = 0; RegainT = 0; SursisReste = 0; LentilleT = NoirH = 0; EncensT = 0; ReveT = 0; RenaitT = PlancherT = TraverseT = 0;
	PassifMort(); if (Ef(EEff::Gloire)) { EffN[(int32)EEff::Gloire] = FMath::FloorToFloat(EffN[(int32)EEff::Gloire] * 0.5f); }
	EffT[(int32)EEff::Elixir] = 0; for (float& P : PhaseT) { P = 0; } if (Forme) { ChangeForme(0); }
	RespawnT = Moba::Carte().Regle == EMobaRegle::Domination ? 7.f + Level * 1.1f : (Moba::Carte().Regle == EMobaRegle::Melee ? 6.f + Level * 1.5f : 6.f + Level * 2.0f); RespawnT = FMath::Max(1.f, RespawnT * Moba::Carte().KRetour);
	Super::Die(Killer); MobaSon::Cri(this, TEXT("mort"), 0.75f);
	Crest = EMobaBuff::None; CrestT = 0; bBossBuff = false; BossBuffT = 0;
	GetCapsuleComponent()->SetCollisionResponseToChannel(ECC_Visibility, ECR_Ignore);
	TeamRing->SetVisibility(false);
	if (DeathAnim) { GetMesh()->PlayAnimation(DeathAnim, false); }
}

void AMobaHero::Absente()
{
	if (bAbsent) { return; } for (const TWeakObjectPtr<AMobaPet>& Q : TArray<TWeakObjectPtr<AMobaPet>>(Compagnons)) { if (Q.IsValid()) { Q->Destroy(); } } for (const TWeakObjectPtr<AMobaBalise>& Q : TArray<TWeakObjectPtr<AMobaBalise>>(Balises)) { if (Q.IsValid()) { Q->Destroy(); } } Compagnons.Reset(); Balises.Reset();
	bAbsent = bDead = true; HP = 0; RespawnT = 0; Order = EMobaOrder::Idle; OrderTarget = nullptr; EngagedTarget = nullptr; Personne.Empty(); SetVisibleForPlayer(false); SetActorHiddenInGame(true); SetActorEnableCollision(false); SetActorTickEnabled(false); GetCharacterMovement()->DisableMovement(); GetMesh()->SetComponentTickEnabled(false); GetMesh()->bPauseAnims = true;
}

void AMobaHero::Respawn()
{
	bDead = false; RespawnT = 0; Trace.Reset(); TraceT = 0;      // Retour arriere ne ramene pas a l'endroit de la mort
	RecomputeStats();
	HP = Stats.HP; Mana = Stats.Mana;
	if (AMobaGameMode* Gt = GM(); Gt && Gt->Terres) { Gt->Terres->Revient(this); }
	FVector P = Home; Moba::ProjectToNav(this, Home + FVector(FMath::FRandRange(-150.f, 150.f), FMath::FRandRange(-150.f, 150.f), 0), P);
	SetActorLocation(P + FVector(0, 0, 100));
	GetCharacterMovement()->SetMovementMode(MOVE_Walking);
	GetMesh()->SetAnimationMode(EAnimationMode::AnimationBlueprint);
	bRetreating = false;
	AMobaFx::Column(this, P, 90, 500, Moba::TeamColor(Team), 0.9f); Mods.Joue(this, EQuand::Apparait, nullptr);
	if (FMobaPour Pr(this); bPlayer) { Moba::Sound2D(this, TEXT("J_retour"), 0.6f); if (AMobaGameMode* G = GM(); G && !Moba::Serveur() && MobaOpt::Oui(EOpt::CamRevie)) { G->FocusPlayerCamera(); } }
}

/** Hauteur du corps : projete en l'air, ou assis sur sa monture. */
void AMobaHero::Assiette()
{
	const float Hv = Haut + (bMonte ? AMobaSurvie::HautSelle : 0.f); if (Hv != HautVu) { HautVu = Hv; GetMesh()->SetRelativeLocation(FVector(bMonte ? AMobaSurvie::AvantSelle : 0.f, 0, -96 + Hv)); }       // projete en l'air
}

/** Partie en ligne : corps du lynx et du dragon, que le serveur ne fait pas bouger ici. */
void AMobaHero::CorpsForme()
{
	if (!Forme || !bCorps || HeroIdx == 66) { return; }
	AttackAnimT = FMath::Max(0.f, AttackAnimT - GetWorld()->GetDeltaSeconds()); Model->SetRelativeLocation(FVector(0, 0, -GetCapsuleComponent()->GetUnscaledCapsuleHalfHeight() + Haut)); if (Corps) { Corps->bPauseAnims = StaseT > 0; }
	for (UMaterialInstanceDynamic* D : ModelMats) { if (D) { D->SetScalarParameterValue(TEXT("Opaque"), Opaque); D->SetScalarParameterValue(TEXT("Ghost"), IsStealthed() ? 1.f : 0.f); } }
}

/** Aura, elan, fantome, translucidite et vent dans les habits. */
void AMobaHero::Apparence(float Dt)
{
	// Particules autour du champion, seulement s'il est visible
	AuraT -= Dt; ElanT -= Dt;
	if (bShown && AuraT <= 0) { AuraT = 0.1f; MobaFlux::Aura(this); }
	if (bShown && bDashing && ElanT <= 0) { ElanT = 0.025f; const bool bMi = Moba::Miroir(); MobaFlux::Elan(this, bMi ? Style() : ElanStyle, GetActorLocation(), bMi ? Suivi.V.GetSafeNormal2D() : (DashDest - GetActorLocation()).GetSafeNormal2D(), bMi ? Def().Accent : ElanC); }

	if (bShown)       // ce que personne ne voit ne coute rien
	{
		// Invisibilite : silhouette fantome pour le joueur.
		const bool bWantGhost = IsStealthed() || StaseT > 0;
		if (bWantGhost != bGhost)
		{
			bGhost = bWantGhost;
			for (UMaterialInstanceDynamic* M : BodyMats) { if (M) { M->SetScalarParameterValue(TEXT("Ghost"), bGhost ? 1.f : 0.f); } }
			for (UStaticMeshComponent* C : Gear) { if (C) { C->SetVisibility(!bGhost); } }
		}
		// Invisible, le champion devient translucide pour son equipe ; dans un buisson aussi, et le buisson s'efface autour de lui.
		Opaque = FMath::FInterpTo(Opaque, bGhost ? 0.34f : (BrushId >= 0 ? 0.42f : 1.f), Dt, 9.f);
		for (UMaterialInstanceDynamic* M : BodyMats) { if (M) { M->SetScalarParameterValue(TEXT("Opaque"), Opaque); } }
		CercleA = FMath::FInterpTo(CercleA, bCercle ? 1.f : 0.f, Dt, 10.f); TeamRing->SetVisibility(CercleA > 0.02f); if (CercleMat) { CercleMat->SetScalarParameterValue(TEXT("Opacity"), 0.13f * CercleA); }
		// Capes, robes et cheveux trainent derriere le mouvement.
		const FVector V = GetVelocity();
		Wind = FMath::VInterpTo(Wind, FVector(-V.X, -V.Y, V.Size2D() * 0.35f) * 0.062f, Dt, 6.f);
		for (UMaterialInstanceDynamic* M : BodyMats) { if (M) { M->SetScalarParameterValue(TEXT("Flash"), FlashT); M->SetVectorParameterValue(TEXT("Wind"), FLinearColor(Wind.X, Wind.Y, Wind.Z)); } }
	}
}

/** Essai -MobaPas : ce que font vraiment les jambes du champion, et ce que recoit son animation. */
void AMobaHero::MesurePas()
{
	static const bool bPas = FParse::Param(FCommandLine::Get(), TEXT("MobaPas")); if (!bPas || !bPlayer || GetWorld()->GetTimeSeconds() < PasT) { return; } PasT = GetWorld()->GetTimeSeconds() + 0.1f;
	const USkeletalMeshComponent* K = GetMesh(); UAnimInstance* An = K->GetAnimInstance(); static TArray<FVector> A; const TArray<FTransform>& T = K->GetComponentSpaceTransforms(); float M = 0; if (A.Num() == T.Num()) { for (int32 i = 0; i < T.Num(); ++i) { M = FMath::Max(M, (float)FVector::Dist(A[i], T[i].GetLocation())); } } A.Reset(); for (const FTransform& X : T) { A.Add(X.GetLocation()); }
	FString V; if (An) { for (TFieldIterator<FProperty> It(An->GetClass(), EFieldIteratorFlags::ExcludeSuper); It; ++It) { if (const FBoolProperty* B = CastField<FBoolProperty>(*It)) { V += FString::Printf(TEXT(" %s=%d"), *B->GetName(), B->GetPropertyValue_InContainer(An) ? 1 : 0); } else if (const FNumericProperty* N = CastField<FNumericProperty>(*It)) { if (N->IsFloatingPoint()) { V += FString::Printf(TEXT(" %s=%.1f"), *N->GetName(), N->GetFloatingPointPropertyValue(N->ContainerPtrToValuePtr<void>(An))); } } else if (const FObjectProperty* O = CastField<FObjectProperty>(*It)) { V += FString::Printf(TEXT(" %s=%d"), *O->GetName(), O->GetObjectPropertyValue_InContainer(An) ? 1 : 0); } } }
	UE_LOG(LogMoba, Display, TEXT("PAS champion : vitesse %.0f, acceleration %.0f, mode %d, os le plus mobile %.1f cm, geste %d, visible %d |%s"), GetVelocity().Size2D(), GetCharacterMovement()->GetCurrentAcceleration().Size(), (int32)GetCharacterMovement()->MovementMode.GetValue(), M, An && An->IsAnyMontagePlaying() ? 1 : 0, bShown ? 1 : 0, *V);
}
/** Mort, le champion ne fait plus rien, mais ses recharges continuent : sorts d'invocateur, runes, objets, balises et capacite passive. */
void AMobaHero::Recharges(float Dt)
{
	auto Dec = [Dt](float& V) { V = FMath::Max(0.f, V - Dt); };
	for (float& C : InvoCD) { Dec(C); } for (float& C : RCd) { Dec(C); } for (float& C : EffCD) { Dec(C); } for (float& C : PT) { Dec(C); } for (TPair<int32, FEtat>& P : Etat) { Dec(P.Value.CD); } Dec(BaliseCD);
	if (Foudres < 2) { Dec(FoudreT); }
}
void AMobaHero::Tick(float Dt)
{
	if (bDisplay) { ACharacter::Tick(Dt); return; } MesurePas(); if (Moba::Serveur()) { OrdreAge += Dt; }
	Super::Tick(Dt);
	const AMobaGameMode* G = GM();
	if (!G || !G->IsPlaying()) { return; } if (!Moba::Miroir()) { Sauts(TEXT("maitre"), Dt); }
	if (Moba::Miroir()) { Assiette(); if (!bDead) { Apparence(Dt); CorpsForme(); } return; }

	for (float& C : Cooldown) { C = FMath::Max(0.f, C - Dt); }
	Assiette();
	// Difficulte : les adversaires pilotes par l'ordinateur gagnent un peu moins, ou un peu plus.
	const FMobaCarte& Ca = Moba::Carte(); const bool bRoyale = G->Survie != nullptr; if (Ca.XPPlus > 0 && G->MatchTime > 15) { GainXP(Ca.XPPlus * Dt); }
	if (!bRoyale && !G->Terres && !G->Epreuve) Gold += (1.9f + Ca.OrPlus) * Dt * ((G->bEnLigne ? bBot : Team == EMobaTeam::Red) ? (G->Difficulte == 0 ? 0.75f : (G->Difficulte == 2 ? 1.35f : 1.f)) : 1.f);

	for (int32 i = 0; i < 4; ++i)
	{
		if (PhaseT[i] > 0 && (PhaseT[i] -= Dt) <= 0) { PhaseT[i] = 0; Phase[i] = 0; }
		const int32 Mx = Sort(i).Charges; if (Mx > 0 && Rank[i] > 0) { if (ReserveT[i] <= 0 && Reserve[i] == 0 && Cooldown[i] <= 0) { Reserve[i] = 1; ReserveT[i] = AbilityCD(i); } if (Reserve[i] < Mx && (ReserveT[i] -= Dt) <= 0) { ++Reserve[i]; ReserveT[i] = AbilityCD(i); } }
	}
	if (bDead) { Recharges(Dt); if (bRoyale || G->Epreuve) { return; } RespawnT -= Dt; if (RespawnT <= 0) { Respawn(); } return; }

	if (SoinLT > 0) { Heal(SoinLV * FMath::Min(Dt, SoinLT), false); SoinLT -= Dt; }
	EstompeT = FMath::Max(0.f, EstompeT - Dt); RenaitT = FMath::Max(0.f, RenaitT - Dt); PlancherT = FMath::Max(0.f, PlancherT - Dt);
	if (TraverseT > 0) { TraverseT -= Dt; bFantome = true; if (TraverseT <= 0) { TraverseT = 0; CompteEffets(); } }
	if (CanalT > 0) { CanalT -= Dt; if (IsMovingNow() || Order != EMobaOrder::Idle || Fige() || Force() || Silencieux()) { CanalT = 0; } }
	TickRunes(Dt); TickObjets(Dt); TickPassif(Dt);
	if (bStats) { RecomputeStats(); }
	if (Achats.Num() && !AuComptoir()) { Achats.Reset(); } // on ne se fait plus rembourser une fois parti
	if (InFountain() && Ca.Regle != EMobaRegle::Melee) { HP = FMath::Min(Stats.HP, HP + Stats.HP * 0.14f * Dt); Mana = FMath::Min(Stats.Mana, Mana + Stats.Mana * 0.14f * Dt); }

	if (!Moba::Serveur()) { Apparence(Dt); }

	if (RecallT > 0)
	{
		if (IsMovingNow() || Order != EMobaOrder::Idle) { CancelRecall(); }
		else
		{
			const float Before = RecallT;
			RecallT -= Dt;
			if (bShown && FMath::FloorToInt(Before) != FMath::FloorToInt(RecallT)) { AMobaFx::Ring(this, GetActorLocation(), 64, FLinearColor(0.16f, 0.34f, 0.62f), 1.5f, 0.34f); }      // un seul trait fin au sol
			if (RecallT <= 0)
			{
				RecallT = 0; if (bRoyale) { G->Survie->EnSelle(this); return; }
				AMobaFx::Column(this, GetActorLocation(), 80, 500, FLinearColor(0.3f, 0.6f, 1), 0.7f);
				FVector P = Home; Moba::ProjectToNav(this, Home, P);
				SetActorLocation(P + FVector(0, 0, 100)); Moba::Sound(this, TEXT("J_rappel_fin"), P, 0.6f);
				if (FMobaPour Pr(this); bPlayer) { if (AMobaGameMode* Gm = GM()) { Gm->FocusPlayerCamera(); } }
			}
		}
	}

	if (bBot && Vol == 0)
	{
		BotT -= Dt;
		if (BotT <= 0) { BotT = FMath::FRandRange(0.18f, 0.28f) * ((G->bEnLigne || Team == EMobaTeam::Red) && G->Difficulte == 0 ? 2.4f : 1.f) * (bRoyale ? G->Survie->Lenteur(this) : 1.f); BotThink(); }
	}
}

void AMobaHero::TickOrders(float Dt)
{
	if (PendingSlot >= 0)
	{
		CastLockT -= Dt;
		if (Fige() || Force()) { PendingSlot = -1; }
		else if (CastLockT <= 0)
		{
			const int32 S = PendingSlot; PendingSlot = -1; AMobaUnit* V = PendingVise.Get();
			if (Sort(S).Type == EMobaCast::Unit && (!V || V->bDead)) { Rembourse(S, TEXT("Cible perdue")); } else { LanceSort(S, PendingWhere, V); }
		}
		return;
	}
	if (CanalT > 0) { HaltMove(); return; }
	if (ApprocheS >= 0)
	{
		AMobaUnit* T = ApprocheU.Get(); if (!T || T->bDead || Order != EMobaOrder::Move || !OrderLoc.Equals(ApprocheLoc, 1)) { ApprocheS = -1; }
		else if (EdgeDist(T) <= Sort(ApprocheS).Range) { const int32 S = ApprocheS; ApprocheS = -1; OrderStop(); CastSpell(S, T->GetActorLocation(), T); return; }
		else { OrderLoc = ApprocheLoc = T->Ground(); }
	}
	// Un champion immobile riposte contre ce qui passe a portee.
	if (Order != EMobaOrder::Idle) { bAuRepos = false; }
	if (Order == EMobaOrder::Idle && !bBot && !bTenu && !bAuRepos && (Moba::Serveur() ? bRiposte : MobaOpt::Oui(EOpt::AttaqueAuto)) && RecallT <= 0 && WindupT <= 0 && !IsStealthed() && CanAct())
	{
		if (AMobaUnit* T = GM()->NearestEnemy(this, Portee(nullptr))) { if (T->Kind != EMobaKind::Monster || EngagedTarget == T) { EngagedTarget = T; Engage(T, Dt); return; } }
	}
	Super::TickOrders(Dt);
}

// =====================================================================================
//  Intelligence artificielle des champions
// =====================================================================================
/** Une larme eveillee compte pour son objet d'origine. */
static int32 SuiteObjet(int32 I) { return I == 174 ? 175 : (I == 176 ? 177 : (I == 192 ? 193 : I)); }
/** Un objet du plan que l'inventaire interdit (bottes, groupe) ne sera jamais achete : il ne compte pas. */
bool AMobaHero::PlanFini() const { for (int32 I : Def().Build) { if (Items.Contains(I) || Items.Contains(SuiteObjet(I))) { continue; } TArray<int32> Prises; Prix(I, &Prises); if (Conflit(I, Prises).IsEmpty()) { return false; } } return true; }
int32 AMobaHero::AchatBot(int32& Vend) const
{
	Vend = -1; const TArray<FMobaItem>& All = Moba::Items();
	for (int32 I : Def().Build)
	{
		if (Items.Contains(I) || Items.Contains(SuiteObjet(I))) { continue; } TArray<int32> Prises; Prix(I, &Prises); if (!Conflit(I, Prises).IsEmpty()) { continue; }
		// L'objet entier si l'or suffit, sinon un de ses composants ; rien d'abordable : on economise pour lui.
		const int32 P = Piece(I); if (P < 0) { return -1; } bool bPlein = false; if (Refus(P, false, &bPlein).IsEmpty()) { return P; }
		if (bPlein) { for (int32 k = 0; k < Items.Num(); ++k) { const FMobaItem& O = All[Items[k]]; if (O.Cost > 0 && !Prises.Contains(k) && (O.Rang == 0 || (O.Rang == 1 && !O.Ef(EEff::Jungle)))) { Vend = k; return P; } } }
		if (P != I && !(bPlein && Items.Num() - Prises.Num() >= 6)) { return -1; }      // l'objet entier tiendra : on attend de pouvoir le payer
	}
	return -1;
}
void AMobaHero::BotShop()
{
	if (!AuComptoir() || bDead) { return; }
	const bool bChasseur = BotRole == EMobaRole::Jungle && Moba::Carte().Regle == EMobaRegle::Classique;
	if (!Items.Num() && Level < 3) { Buy(bChasseur ? 55 + (HeroIdx % 3) : (Def().Role.Contains(TEXT("outien")) || Def().Role.Contains(TEXT("upport")) ? 54 : Def().Debut)); }
	if (Ef(EEff::Quete) && QueteN() >= 900) { for (int32 R : { 210, 211, 212, 213, 209 }) { if (Buy(R)) { break; } } }
	if (Level >= 9 && Balise == 47 && Def().bRanged) { Buy(49); }
	for (int32 Tour = 0; Tour < 10; ++Tour) { int32 Vend = -1; const int32 P = AchatBot(Vend); if (P < 0 || (Vend >= 0 ? !Sell(Vend) : !Buy(P))) { break; } }
	while (Potions() < 2 && Gold > (Level < 3 ? 49 : 120) && Level < 9) { if (!Buy(0)) { break; } }
	if (Level >= 6 && Items.Num() < 6 && Gold > 400 && !Items.Contains(41)) { Buy(41); }
	if (PlanFini() && Items.Num() < 6 && Gold > 800 && EffT[(int32)EEff::Elixir] <= 0) { Buy(Magique() ? 43 : (Def().Role.Contains(TEXT("Tank")) ? 42 : 44)); }
}

/** Sorts d'invocateur des bots : fuir, achever, chasser. */
void AMobaHero::BotInvo(AMobaHero* Foe, float FoeD)
{
	const float P = HP / Stats.HP; auto Lance = [&](int32 Id, const FVector& W, AMobaUnit* T) { const int32 S = SlotInvo(Id); return S >= 0 && CastInvo(S, W, T); };
	const FVector Ici = GetActorLocation(), Fuite = Ici + (Home - Ici).GetSafeNormal2D() * 425;
	if ((Fige() || Force() || RootT > 0.5f) && Foe && FoeD < 600 && P < 0.6f && Lance(Invo::Delivrance, Ici, nullptr)) { return; }
	if (Foe && FoeD < 700)
	{
		if (P < 0.25f && (Lance(Invo::Soin, Ici, nullptr) || Lance(Invo::Egide, Ici, nullptr) || Lance(Invo::Retour, Ici, nullptr))) { return; }
		if (P < 0.18f && FoeD < 380 && Lance(Invo::Eclair, Fuite, nullptr)) { return; }
		if (P < 0.35f && bRetreating && (Lance(Invo::Celerite, Ici, nullptr) || Lance(Invo::Fatigue, Foe->GetActorLocation(), Foe) || Lance(Invo::Etouffement, Foe->GetActorLocation(), Foe))) { return; }
		if (Foe->HP < Foe->Stats.HP * 0.33f && !bRetreating && Lance(Invo::Brulure, Foe->GetActorLocation(), Foe)) { return; }
		if (!bRetreating && P > 0.4f && (Lance(Invo::Sursaut, Ici, nullptr) || Lance(Invo::Ralliement, Ici, nullptr) || Lance(Invo::Neige, Foe->GetActorLocation(), Foe))) { return; }
	}
	if (Mana < Stats.Mana * 0.3f && Lance(Invo::Clarte, Ici, nullptr)) { return; }
	if (AMobaMonster* M = Cast<AMobaMonster>(OrderTarget.Get())) { if (!M->bDead && Order == EMobaOrder::Attack && M->HP > 300 && M->HP < DegatsFoudre() * 1.6f && EdgeDist(M) < 480) { Lance(Invo::Foudre, M->GetActorLocation(), M); } }
}

/** Potions, balises et objets actifs des bots. */
void AMobaHero::BotObjets(AMobaHero* Foe, float FoeD)
{
	const float P = HP / Stats.HP; const FVector Ici = GetActorLocation(); auto Use = [&](EEff E, const FVector& W, AMobaUnit* T) { const int32 S = CaseEffet(E); return S >= 0 && UtiliseObjet(S, W, T); };
	if (P < 0.55f && !InFountain()) { BoitPotion(); }
	if ((Fige() || Force()) && Foe && P < 0.7f) { Use(EEff::Purge, Ici, this); return; }
	if (Foe && FoeD < 600)
	{
		if (P < 0.22f && Use(EEff::Stase, Ici, this)) { return; }
		if (P < 0.6f) { Use(EEff::Egide, Ici, this); Use(EEff::Redemption, Ici, this); Use(EEff::Granit, Ici, this); Use(EEff::Mikael, Ici, this); }
		if (!bRetreating) { Use(EEff::Course, Ici, this); Use(EEff::Actualise, Ici, this); Use(EEff::Titan, Ici, this); Use(EEff::Chant, Ici, this); Use(EEff::Elixir, Ici, this); if (FoeD < 420) { Use(EEff::Balayage, Ici, this); Use(EEff::Couperet, Ici, this); } if (FoeD > 250 && P > 0.5f) { Use(EEff::Fusees, Foe->GetActorLocation(), Foe); } }
	}
	// Une balise dans un buisson ou un passage, de temps en temps, jamais deux au meme endroit.
	if (BotBaliseT > 0 || InFountain() || GetWorld()->GetTimeSeconds() - LastCombatTime < 4) { return; } BotBaliseT = 3;
	for (const AMobaBrush* B : GM()->Brushes)
	{
		if (!B || FVector::Dist2D(B->GetActorLocation(), Ici) > 620) { continue; }
		bool bDeja = false; for (const AMobaUnit* U : GM()->Units) { if (IsValid(U) && U->Kind == EMobaKind::Ward && !U->bDead && U->Team == Team && FVector::Dist2D(U->GetActorLocation(), B->GetActorLocation()) < 900) { bDeja = true; break; } } if (bDeja) { continue; }
		const int32 C = Items.Find(41); if (C != INDEX_NONE && UtiliseObjet(C, B->GetActorLocation(), nullptr)) { BotBaliseT = 60; return; }
		if (Balise != 48 && PeutObjet(6) && UtiliseObjet(6, B->GetActorLocation(), nullptr)) { BotBaliseT = 35; return; }
	}
}

FVector AMobaHero::BotLanePoint(bool& bOutSafe) const
{
	const AMobaGameMode* G = GM();
	bOutSafe = true;
	const int32 Lane = !G || G->Lanes.Num() < 2 ? 0 : (BotRole == EMobaRole::Bottom || BotRole == EMobaRole::Soutien ? 1 : (G->Lanes.Num() < 3 || BotRole == EMobaRole::Top ? 0 : (BotRole == EMobaRole::Milieu ? 2 : (G->WaveNum / 3) % 3)));
	return G ? G->LaneFrontline(Lane, Team, this) : Home;
}

bool AMobaHero::BotFight(AMobaHero* Foe)
{
	const float D = FVector::Dist2D(Foe->GetActorLocation(), GetActorLocation());
	// Anticipe le deplacement de la cible, avec une petite imprecision.
	auto Lead = [&](float Speed, float Delay)
	{
		const float T = Delay + 0.2f + (Speed > 0 ? D / Speed : 0);
		return Foe->GetActorLocation() + Foe->GetVelocity() * T * FMath::FRandRange(0.4f, 1.f) + FVector(FMath::FRandRange(-45.f, 45.f), FMath::FRandRange(-45.f, 45.f), 0);
	};
	for (int32 S = 3; S >= 0; --S)
	{
		if (!CanCast(S)) { continue; }
		const FMobaAbility& A = Sort(S);
		{ bool bFait = false; if (BotSpecial(S, Foe, D, bFait)) { if (bFait) { return true; } continue; } }
		if (S == 3 && Foe->HP > Foe->Stats.HP * 0.65f && A.Type != EMobaCast::Heal) { continue; }
		switch (A.Type)
		{
		case EMobaCast::Line: if (D < FMath::Min(A.Range, 1500.f) * 0.9f) { return CastSpell(S, Lead(A.Speed, 0)); } break;
		case EMobaCast::Ground: if (D < A.Range) { return CastSpell(S, Lead(0, A.Delay)); } break;
		case EMobaCast::Nova: if (D < A.Radius * 0.85f) { return CastSpell(S, Foe->GetActorLocation()); } break;
		case EMobaCast::Dash: if (D < A.Range + A.Radius * 0.5f && D > 120 && HP > Stats.HP * 0.4f) { return CastSpell(S, Foe->GetActorLocation()); } break;
		case EMobaCast::Cone: if (D < A.Range * 0.85f) { return CastSpell(S, Foe->GetActorLocation()); } break;
		case EMobaCast::Unit: if (EdgeDist(Foe) < A.Range) { return CastSpell(S, Foe->GetActorLocation(), Foe); } break;
		case EMobaCast::Blink: if (D > Stats.Range + 100 && D < A.Range + Stats.Range && HP > Stats.HP * 0.5f && Foe->HP < Foe->Stats.HP * 0.5f) { return CastSpell(S, Foe->GetActorLocation()); } break;
		case EMobaCast::Ally:
		{
			AMobaHero* B = nullptr; for (AMobaHero* H : GM()->Heroes) { if (H && !H->bDead && H->Team == Team && EdgeDist(H) < A.Range && (!B || H->HP / H->Stats.HP < B->HP / B->Stats.HP)) { B = H; } }
			if (B && B->HP < B->Stats.HP * 0.75f) { return CastSpell(S, B->GetActorLocation(), B); } break;
		}
		case EMobaCast::Buff: if (D < Stats.Range + 350) { return CastSpell(S, Foe->GetActorLocation()); } break;
		case EMobaCast::Heal: if (HP < Stats.HP * 0.6f) { return CastSpell(S, GetActorLocation()); } break;
		}
	}
	return false;
}

void AMobaHero::BotThink()
{
	AMobaGameMode* G = GM();
	if (!G || bDead || PassageT > 0 || CanalT > 0) { return; }
	if (!CanAct()) { { AMobaHero* F = nullptr; float D = 600; for (AMobaHero* H : G->Heroes) { if (H && !H->bDead && H->Team != Team && FVector::Dist2D(H->GetActorLocation(), GetActorLocation()) < D) { F = H; D = FVector::Dist2D(H->GetActorLocation(), GetActorLocation()); } } BotInvo(F, D); BotObjets(F, D); } return; }

	static const int32 Ordres[2][4] = { { 3, 0, 2, 1 }, { 3, 1, 0, 2 } }; const int32* Prio = Ordres[HeroIdx == 16 ? 1 : 0];      // Regnault : ses pions d'abord, tout vient d'eux
	while (SkillPoints > 0)
	{
		bool bDid = false;
		for (int32 i = 0; i < 4 && !bDid; ++i) { const int32 S = HeroIdx == 16 ? Prio[i] : i; if (S < 3 && Rank[S] == 0) { bDid = RankUp(S); } }
		for (int32 i = 0; i < 4 && !bDid; ++i) { bDid = RankUp(Prio[i]); }
		if (!bDid) { break; }
	}
	if (G->Survie) { G->Survie->Pense(this); return; } if (G->Epreuve) { G->Epreuve->Pense(this); return; }
	BotShop();

	const float HPf = HP / Stats.HP;
	BotBaliseT -= 0.23f;

	AMobaHero* Foe = nullptr; float FoeD = 1e9f; int32 NFoes = 0, NAllies = 0;
	for (AMobaHero* H : G->Heroes)
	{
		if (!H || H->bDead) { continue; }
		const float D = FVector::Dist2D(H->GetActorLocation(), GetActorLocation());
		if (H->Team == Team) { if (D < 1200) { ++NAllies; } }
		else if (H->CanBeTargetedBy(this))
		{
			if (D < 1300) { ++NFoes; }
			const float Score = D * (0.5f + H->HP / H->Stats.HP);
			if (D < 1250 && Score < FoeD) { FoeD = Score; Foe = H; }
		}
	}
	if (Foe) { FoeD = FVector::Dist2D(Foe->GetActorLocation(), GetActorLocation()); }
	if (Team == EMobaTeam::Blue || G->Difficulte > 0 || FMath::FRand() < 0.1f) { BotInvo(Foe, FoeD); BotObjets(Foe, FoeD); }

	// --- Repli ---
	const bool bMelee = Moba::Carte().Regle == EMobaRegle::Melee; int32 Vend = -1;
	const bool bCourses = !bMelee && Gold > (G->MatchTime < 420 ? 1500 : 2400) && NFoes == 0 && AchatBot(Vend) >= 0;      // assez d'or pour un vrai achat, et de quoi le ranger
	if (bRetreating && bMelee) { if (HPf > 0.45f || (NFoes == 0 && (RepliT -= 0.23f) <= 0)) { bRetreating = false; } }      // sur le pont, on ne rentre pas : on souffle derriere les autres
	else if (bRetreating)
	{
		if (!bCourses && HPf > 0.92f && Mana > Stats.Mana * 0.7f) { bRetreating = false; }
	}
	else if (HPf < 0.27f || (HPf < 0.42f && NFoes > NAllies)) { bRetreating = true; RepliT = 7; }
	else if (bCourses) { bRetreating = true; }

	// --- Source de soin : un detour quand on est blesse, qu'elle est mure et que personne ne guette ---
	if (RecallT <= 0 && (NFoes == 0 || (bMelee && HPf < 0.4f)) && HPf < 0.62f)
	{
		const AMobaRelic* R = nullptr; float RD = bRetreating ? 3000.f : 1700.f;
		for (const AMobaRelic* Q : G->Relics) { if (!Q || !Q->bReady || G->UnderEnemyTurret(this, Q->GetActorLocation())) { continue; } const float D = FVector::Dist2D(Q->GetActorLocation(), GetActorLocation()); if (D < RD) { RD = D; R = Q; } }
		if (R) { OrderMove(R->GetActorLocation()); return; }
	}

	if (bRetreating)
	{
		if (RecallT > 0) { return; }
		if (InFountain()) { if (Order != EMobaOrder::Idle) { OrderStop(); } if (HPf > 0.92f) { bRetreating = false; } return; }
		if (Foe && FoeD < 650)
		{
			for (int32 S = 0; S < 3; ++S)
			{
				if (!CanCast(S) || PhaseT[S] > 0) { continue; }
				const FMobaAbility& A = Sort(S);
				if (A.Type == EMobaCast::Buff || A.Type == EMobaCast::Heal) { CastSpell(S, Home); break; }
				if (A.Type == EMobaCast::Dash) { CastSpell(S, GetActorLocation() + (Home - GetActorLocation()).GetSafeNormal2D() * A.Range); break; }
				if (A.Type == EMobaCast::Line && (A.Stun > 0 || A.Root > 0 || A.SlowPct > 0) && !A.bPull) { CastSpell(S, Foe->GetActorLocation()); break; }
			}
		}
		if (NFoes == 0 && !G->UnderEnemyTurret(this, GetActorLocation()) && GetWorld()->GetTimeSeconds() - LastCombatTime > 3) { StartRecall(); }
		else if (RecallT <= 0) { OrderMove(Home); }
		return;
	}

	// --- Danger de tour ---
	AMobaUnit* Tower = G->UnderEnemyTurret(this, GetActorLocation());
	const bool bTowerOnMe = Tower && (Tower->EngagedTarget == this || !G->TurretHasMinionTank(Tower));
	const bool bDive = Foe && FoeD < 500 && Foe->HP < Foe->Stats.HP * 0.2f && HPf > 0.65f;
	if (bTowerOnMe && !bDive)
	{
		OrderMove(GetActorLocation() + (Home - GetActorLocation()).GetSafeNormal2D() * 500);
		return;
	}

	// --- Soins de groupe ---
	for (int32 S = 0; S < 4; ++S)
	{
		if (Sort(S).Type != EMobaCast::Heal || !CanCast(S)) { continue; }
		for (AMobaHero* H : G->Heroes)
		{
			if (H && !H->bDead && H->Team == Team && H->HP < H->Stats.HP * (S == 3 ? 0.4f : 0.7f) && FVector::Dist2D(H->GetActorLocation(), GetActorLocation()) < Sort(S).Radius) { CastSpell(S, GetActorLocation()); return; }
		}
	}

	// --- Combat entre champions ---
	if (Foe)
	{
		const float MyPower = (HP + Shield) * (Stats.AD + Stats.AP * 0.8f + 40) * (1 + 0.55f * (NAllies - 1));
		const float HisPower = (Foe->HP + Foe->Shield) * (Foe->Stats.AD + Foe->Stats.AP * 0.8f + 40) * (1 + 0.55f * FMath::Max(0, NFoes - 1));
		const bool bFoeSafe = G->UnderEnemyTurret(this, Foe->GetActorLocation()) != nullptr;
		// Debut de partie prudent : pas de duel a mort avant les premiers niveaux.
		const float Nerve = Level < 4 && Foe->HP > Foe->Stats.HP * 0.4f ? 1.35f : 0.9f;
		if ((!bFoeSafe || bDive) && (MyPower > HisPower * Nerve || (FoeD < 260 && MyPower > HisPower * 0.7f)))
		{
			if (BotFight(Foe)) { return; }
			OrderAttack(Foe);
			return;
		}
		if (MyPower < HisPower * 0.6f && FoeD < 750)
		{
			BotFight(Foe);
			OrderMove(GetActorLocation() + (GetActorLocation() - Foe->GetActorLocation()).GetSafeNormal2D() * 250 + (Home - GetActorLocation()).GetSafeNormal2D() * 350);
			return;
		}
		if (FoeD < 900 && Mana > Stats.Mana * 0.4f && FMath::FRand() < 0.25f && BotFight(Foe)) { return; } // harcelement
	}

	// --- Domination : prendre, tenir, reprendre ---
	if (Moba::Carte().Regle == EMobaRegle::Domination && BotConquete(Foe, FoeD, HPf)) { return; }

	// --- Batiments a portee, tour occupee par nos sbires ---
	if (AMobaUnit* B = G->NearestEnemyStructure(this, Stats.Range + 700))
	{
		if (B->Kind != EMobaKind::Turret || G->TurretHasMinionTank(B)) { OrderAttack(B); return; }
	}

	// --- Autels : le chasseur va prendre celui que son camp ne tient pas ---
	if (BotRole == EMobaRole::Jungle && HPf > 0.45f && G->BossCallT[(int32)Team] <= 0)
	{
		const AMobaAltar* Al = nullptr; float AD = 4200;
		for (const AMobaAltar* A : G->Altars)
		{
			if (!A || A->Holder == Team || A->LockT > 5) { continue; }
			const float D = FVector::Dist2D(A->GetActorLocation(), GetActorLocation()) + ((Team == EMobaTeam::Blue ? 1 : -1) * Moba::Carte().Cote(A->GetActorLocation()) > 0 ? 900.f : 0.f);
			if (D < AD) { AD = D; Al = A; }
		}
		const AMobaMonster* Prey = Order == EMobaOrder::Attack ? Cast<AMobaMonster>(OrderTarget.Get()) : nullptr;
		if (Al && FVector::Dist2D(Al->GetActorLocation(), GetActorLocation()) < 150) { if (Order != EMobaOrder::Idle) { OrderStop(); } return; }
		if (Al && (!Prey || Prey->bDead)) { OrderMove(Al->GetActorLocation()); return; }
	}

	// --- Jungle ---
	AMobaMonster* Boss = G->BossCallT[(int32)Team] > 0 && HPf > 0.4f ? G->LivingBoss() : nullptr;
	if (Boss && Order == EMobaOrder::Attack && OrderTarget.Get() != Boss) { OrderAttack(Boss); }
	if (Boss || (BotRole == EMobaRole::Jungle && HPf > 0.45f && G->MatchTime < (G->Lanes.Num() > 2 ? 1500 : 900) && G->Camps.Num()))
	{
		if (AMobaUnit* M = Cast<AMobaMonster>(OrderTarget.Get())) { if (!M->bDead && Order == EMobaOrder::Attack) { BotVoie(M); for (int32 S = 0; S < 3; ++S) { const FMobaAbility& A = Sort(S); if (CanCast(S) && PhaseT[S] <= 0 && A.Damage > 0 && A.Type != EMobaCast::Dash && A.Type != EMobaCast::Buff && A.Type != EMobaCast::Blink && EdgeDist(M) < FMath::Min(A.Range, A.Type == EMobaCast::Nova ? A.Radius : 700.f)) { CastSpell(S, M->GetActorLocation()); break; } } return; } }
		if (Boss) { OrderAttack(Boss); return; }
		if (AMobaMonster* M = G->BestCampFor(this)) { OrderAttack(M); return; }
	}

	// --- Voie : dernier coup, sinon pousse derriere les sbires ---
	AMobaUnit* Last = nullptr; AMobaUnit* Any = nullptr; float AnyD = 1e9f;
	for (AMobaUnit* U : G->EnemiesInRadius(Team, GetActorLocation(), FMath::Max(Stats.Range, 300.f) + 420))
	{
		if (U->Kind != EMobaKind::Minion || !U->CanBeTargetedBy(this)) { continue; }
		if (G->UnderEnemyTurret(this, U->GetActorLocation()) && !G->TurretHasMinionTank(G->UnderEnemyTurret(this, U->GetActorLocation()))) { continue; }
		const float Eff = Stats.AD * 100.f / (100.f + U->Stats.Armor);
		if (U->HP < Eff * 1.25f && (!Last || U->HP < Last->HP)) { Last = U; }
		const float D = EdgeDist(U); if (D < AnyD) { AnyD = D; Any = U; }
	}
	bool bSafe = true;
	const FVector Front = BotLanePoint(bSafe);
	if (Any) { BotVoie(Any); }
	if (Last) { OrderAttack(Last); return; }
	if (Any)
	{
		// Vide la vague avec un sort de zone quand la mana le permet.
		if (Mana > Stats.Mana * 0.55f)
		{
			for (int32 S = 0; S < 3; ++S)
			{
				const FMobaAbility& A = Sort(S);
				if (A.Damage <= 0 || A.Type == EMobaCast::Dash || A.Type == EMobaCast::Unit || A.Type == EMobaCast::Buff || A.Type == EMobaCast::Blink || A.bPull || PhaseT[S] > 0 || !CanCast(S)) { continue; }
				if (A.Type == EMobaCast::Nova ? G->EnemiesInRadius(Team, GetActorLocation(), A.Radius).Num() >= 3 : (A.bPierce || A.Type == EMobaCast::Ground || A.Splash > 0) && G->EnemiesInRadius(Team, Any->GetActorLocation(), 260).Num() >= 3)
				{
					CastSpell(S, Any->GetActorLocation()); return;
				}
			}
		}
		if (G->AlliedMinionsNear(Team, Any->GetActorLocation(), 700) > 0 || Level >= 6) { OrderAttack(Any); return; }
	}
	if (FVector::Dist2D(Front, GetActorLocation()) > 160) { OrderMove(Front); }
	else if (Order == EMobaOrder::Attack) { OrderStop(); }
}
