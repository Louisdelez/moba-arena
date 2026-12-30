#include "MobaData.h"
#include "MobaMonde.h"
#include "MobaMods.h"
#include "MobaMiroir.h"
#include "MobaArena.h"
#include "MobaReglages.h"
#include "MobaSon.h"
#include "Animation/AnimSequence.h"
#include "Components/SkinnedMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/Texture2D.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/Pawn.h"
#include "Kismet/GameplayStatics.h"
#include "Materials/MaterialInterface.h"
#include "Misc/PackageName.h"
#include "NavigationSystem.h"
#include "Sound/SoundBase.h"

namespace
{
	FLinearColor C(float R, float G, float B) { return FLinearColor(R, G, B, 1.f); }

	FMobaStats Base(float HP, float HPR, float Mana, float ManaR, float AD, float Armor, float MR, float AS, float MS, float Range)
	{
		FMobaStats S;
		S.HP = HP; S.HPRegen = HPR; S.Mana = Mana; S.ManaRegen = ManaR; S.AD = AD;
		S.Armor = Armor; S.MR = MR; S.AS = AS; S.MS = MS; S.Range = Range;
		return S;
	}
	FMobaStats Growth(float HP, float HPR, float Mana, float ManaR, float AD, float Armor, float MR, float ASPct)
	{
		return Base(HP, HPR, Mana, ManaR, AD, Armor, MR, ASPct, 0, 0);
	}

	TArray<FMobaHeroDef> MakeHeroes()
	{
		TArray<FMobaHeroDef> Out;

		{ // 0 - KALDOR
			FMobaHeroDef H;
			H.Name = TEXT("Kaldor"); H.Title = TEXT("la Lame du Crépuscule"); H.Role = TEXT("Combattant");
			H.Lore = TEXT("Fonce dans la mêlée, encaisse et tranche. Simple et solide : idéal pour débuter.");
			H.Origin = TEXT("Hautegarde"); H.Story = TEXT("Capitaine déchu. Il a brisé son épée plutôt que d'obéir, puis en a forgé une meilleure autour d'un morceau de soleil couchant.");
			H.ColorA = C(0.10f, 0.12f, 0.18f); H.ColorB = C(0.42f, 0.10f, 0.07f); H.Accent = C(1.0f, 0.45f, 0.12f);
			H.Scale = 1.15f; H.AttackAnim = TEXT("Unarmed/Attack/MM_Attack_01");
			H.Base = Base(610, 1.8f, 280, 1.6f, 62, 32, 30, 0.66f, 345, 140);
			H.PerLevel = Growth(94, 0.18f, 40, 0.12f, 3.7f, 3.6f, 1.3f, 0.028f);
			FMobaAbility Q; Q.Name = TEXT("Taillade"); Q.Icon = TEXT("Slash"); Q.Type = EMobaCast::Nova; Q.Color = H.Accent;
			Q.Desc = TEXT("Tournoie et tranche tous les ennemis proches."); Q.CD = 7; Q.CDPerLevel = 0.6f; Q.Mana = 40; Q.Radius = 330;
			Q.Damage = 65; Q.DamagePerLevel = 32; Q.ADRatio = 0.75f; Q.bMagic = false;
			FMobaAbility W; W.Name = TEXT("Rempart"); W.Icon = TEXT("Shield"); W.Type = EMobaCast::Buff; W.Color = C(1.0f, 0.75f, 0.3f);
			W.Desc = TEXT("Gagne un bouclier et de la vitesse de déplacement."); W.CD = 14; W.CDPerLevel = 1; W.Mana = 50;
			W.Shield = 80; W.ShieldPerLevel = 45; W.BuffMS = 0.25f; W.BuffDur = 3.5f;
			FMobaAbility E; E.Name = TEXT("Charge"); E.Icon = TEXT("Dash"); E.Type = EMobaCast::Dash; E.Color = H.Accent;
			E.Desc = TEXT("Fonce dans une direction, blesse et ralentit à l'arrivée."); E.CD = 12; E.CDPerLevel = 0.8f; E.Mana = 45; E.Range = 520; E.Radius = 230; E.Speed = 1500;
			E.Damage = 60; E.DamagePerLevel = 32; E.ADRatio = 0.6f; E.bMagic = false; E.SlowPct = 0.35f; E.SlowDur = 1.5f;
			FMobaAbility R; R.Name = TEXT("Jugement"); R.Icon = TEXT("Burst"); R.Type = EMobaCast::Dash; R.Color = C(1.0f, 0.25f, 0.05f);
			R.Desc = TEXT("Bondit au loin et s'écrase, étourdissant tout le monde autour."); R.CD = 110; R.CDPerLevel = 15; R.Mana = 100; R.Range = 800; R.Radius = 380; R.Speed = 1300;
			R.Damage = 200; R.DamagePerLevel = 125; R.ADRatio = 1.0f; R.bMagic = false; R.Stun = 1.1f;
			H.Abilities = { Q, W, E, R };
			H.Build = { 33, 37, 7, 10, 11, 13 }; H.Debut = 15;
			Out.Add(H);
		}
		{ // 1 - SYLVE
			FMobaHeroDef H;
			H.Name = TEXT("Sylve"); H.Title = TEXT("l'Arbalétrière des Brumes"); H.Role = TEXT("Tireuse"); H.bFemale = true; H.bRanged = true;
			H.Lore = TEXT("Attaque de très loin et fait fondre les tours. Fragile : restez derrière vos sbires.");
			H.Origin = TEXT("Les Marches"); H.Story = TEXT("Chasseuse de primes. Elle ne rate jamais, elle ne paie jamais. Son renard de brume, lui, a des principes.");
			H.ColorA = C(0.06f, 0.20f, 0.10f); H.ColorB = C(0.24f, 0.13f, 0.06f); H.Accent = C(0.28f, 1.0f, 0.66f);
			H.Scale = 1.08f; H.AttackAnim = TEXT("Pistol/MM_Pistol_Fire");
			H.Base = Base(510, 0.8f, 290, 1.7f, 56, 22, 28, 0.68f, 330, 575);
			H.PerLevel = Growth(80, 0.12f, 38, 0.12f, 3.1f, 3.2f, 0.6f, 0.035f);
			FMobaAbility Q; Q.Name = TEXT("Trait perçant"); Q.Icon = TEXT("Arrow"); Q.Color = H.Accent;
			Q.Desc = TEXT("Tire un carreau qui traverse tous les ennemis."); Q.CD = 9; Q.CDPerLevel = 0.8f; Q.Mana = 50; Q.Range = 1150; Q.Radius = 70; Q.Speed = 2000; Q.bPierce = true;
			Q.Damage = 60; Q.DamagePerLevel = 40; Q.ADRatio = 0.9f; Q.bMagic = false;
			FMobaAbility W; W.Name = TEXT("Cadence"); W.Icon = TEXT("Haste"); W.Type = EMobaCast::Buff; W.Color = C(1.0f, 0.95f, 0.4f);
			W.Desc = TEXT("Augmente fortement la vitesse d'attaque et de déplacement."); W.CD = 16; W.CDPerLevel = 1.2f; W.Mana = 45; W.BuffAS = 0.55f; W.BuffMS = 0.15f; W.BuffDur = 5;
			FMobaAbility E; E.Name = TEXT("Pluie de carreaux"); E.Icon = TEXT("Rain"); E.Type = EMobaCast::Ground; E.Color = H.Accent;
			E.Desc = TEXT("Une volée tombe sur la zone et ralentit les ennemis."); E.CD = 13; E.CDPerLevel = 0.8f; E.Mana = 60; E.Range = 850; E.Radius = 240; E.Delay = 0.55f;
			E.Damage = 60; E.DamagePerLevel = 35; E.ADRatio = 0.5f; E.bMagic = false; E.SlowPct = 0.4f; E.SlowDur = 2;
			FMobaAbility R; R.Name = TEXT("Flèche du couchant"); R.Icon = TEXT("Comet"); R.Color = C(1.0f, 0.8f, 0.25f);
			R.Desc = TEXT("Un trait géant traverse toute la carte et étourdit le premier champion touché."); R.CD = 100; R.CDPerLevel = 12; R.Mana = 100; R.Range = 16000; R.Radius = 140; R.Speed = 1900; R.Splash = 250;
			R.Damage = 230; R.DamagePerLevel = 140; R.ADRatio = 1.0f; R.bMagic = false; R.Stun = 1.6f;
			H.Abilities = { Q, W, E, R };
			H.Build = { 31, 35, 10, 8, 7, 12 }; H.Debut = 15;
			Out.Add(H);
		}
		{ // 2 - IGNARA
			FMobaHeroDef H;
			H.Name = TEXT("Ignara"); H.Title = TEXT("la Dernière Braise"); H.Role = TEXT("Mage"); H.bFemale = true; H.bRanged = true;
			H.Lore = TEXT("Enchaîne les sorts pour brûler un ennemi en quelques secondes.");
			H.Origin = TEXT("Sahr-Vey"); H.Story = TEXT("Née dans le dernier four d'une cité de verre. Fière, théâtrale, et terrifiée par la pluie.");
			H.ColorA = C(0.30f, 0.05f, 0.04f); H.ColorB = C(0.10f, 0.05f, 0.09f); H.Accent = C(1.0f, 0.30f, 0.05f);
			H.Scale = 1.08f; H.AttackAnim = TEXT("Unarmed/Attack/MM_Attack_02");
			H.Base = Base(520, 0.9f, 380, 2.6f, 50, 20, 30, 0.61f, 330, 550);
			H.PerLevel = Growth(78, 0.11f, 52, 0.2f, 2.8f, 3.2f, 0.6f, 0.016f);
			FMobaAbility Q; Q.Name = TEXT("Boule de feu"); Q.Icon = TEXT("Flame"); Q.Color = H.Accent;
			Q.Desc = TEXT("Projectile qui explose sur la première cible."); Q.CD = 5.5f; Q.CDPerLevel = 0.4f; Q.Mana = 45; Q.Range = 975; Q.Radius = 70; Q.Speed = 1500; Q.Splash = 200;
			Q.Damage = 75; Q.DamagePerLevel = 38; Q.APRatio = 0.75f;
			FMobaAbility W; W.Name = TEXT("Pilier ardent"); W.Icon = TEXT("Pillar"); W.Type = EMobaCast::Ground; W.Color = C(1.0f, 0.55f, 0.1f);
			W.Desc = TEXT("Une colonne de feu jaillit du sol et étourdit."); W.CD = 12; W.CDPerLevel = 0.6f; W.Mana = 65; W.Range = 850; W.Radius = 200; W.Delay = 0.65f;
			W.Damage = 70; W.DamagePerLevel = 40; W.APRatio = 0.65f; W.Stun = 1.1f;
			FMobaAbility E; E.Name = TEXT("Nova de braises"); E.Icon = TEXT("Ring"); E.Type = EMobaCast::Nova; E.Color = H.Accent;
			E.Desc = TEXT("Repousse les assaillants dans une vague de chaleur qui ralentit."); E.CD = 10; E.CDPerLevel = 0.5f; E.Mana = 60; E.Radius = 400;
			E.Damage = 60; E.DamagePerLevel = 35; E.APRatio = 0.5f; E.SlowPct = 0.4f; E.SlowDur = 1.8f; E.Pousse = 160;
			FMobaAbility R; R.Name = TEXT("Météore"); R.Icon = TEXT("Comet"); R.Type = EMobaCast::Ground; R.Color = C(1.0f, 0.2f, 0.02f);
			R.Desc = TEXT("Un météore s'écrase et ravage une large zone."); R.CD = 100; R.CDPerLevel = 14; R.Mana = 100; R.Range = 1000; R.Radius = 420; R.Delay = 1.0f;
			R.Damage = 260; R.DamagePerLevel = 140; R.APRatio = 0.95f; R.SlowPct = 0.3f; R.SlowDur = 1.5f;
			H.Abilities = { Q, W, E, R };
			H.Build = { 32, 14, 9, 36, 12, 38 }; H.Debut = 16;
			Out.Add(H);
		}
		{ // 3 - GORN
			FMobaHeroDef H;
			H.Name = TEXT("Gorn"); H.Title = TEXT("le Gardien de Granit"); H.Role = TEXT("Tank");
			H.Lore = TEXT("Attrape une cible, la ramène dans son équipe et encaisse tout.");
			H.Origin = TEXT("Les Carrières de Grom"); H.Story = TEXT("Tailleur de pierre, il devient pierre à son tour. Il a bâti la moitié des ponts du monde et garde les jolis cailloux.");
			H.ColorA = C(0.17f, 0.18f, 0.19f); H.ColorB = C(0.08f, 0.16f, 0.17f); H.Accent = C(1.0f, 0.68f, 0.20f);
			H.Scale = 1.32f; H.AttackAnim = TEXT("Unarmed/Attack/MM_Attack_03");
			H.Base = Base(660, 2.0f, 300, 1.7f, 58, 38, 32, 0.62f, 335, 150);
			H.PerLevel = Growth(105, 0.2f, 42, 0.13f, 3.4f, 4.0f, 1.4f, 0.02f);
			FMobaAbility Q; Q.Name = TEXT("Grappin de pierre"); Q.Icon = TEXT("Hook"); Q.Color = H.Accent;
			Q.Desc = TEXT("Attire vers lui le premier ennemi touché."); Q.CD = 15; Q.CDPerLevel = 1; Q.Mana = 70; Q.Range = 950; Q.Radius = 75; Q.Speed = 1700;
			Q.Damage = 70; Q.DamagePerLevel = 40; Q.APRatio = 0.6f; Q.Stun = 0.7f; Q.bPull = true;
			FMobaAbility W; W.Name = TEXT("Peau de granit"); W.Icon = TEXT("Shield"); W.Type = EMobaCast::Buff; W.Color = C(0.6f, 0.8f, 0.8f);
			W.Desc = TEXT("Se couvre de roche : gros bouclier temporaire."); W.CD = 15; W.CDPerLevel = 1; W.Mana = 55; W.Shield = 100; W.ShieldPerLevel = 60; W.BuffDur = 4;
			FMobaAbility E; E.Name = TEXT("Secousse"); E.Icon = TEXT("Ring"); E.Type = EMobaCast::Nova; E.Color = H.Accent;
			E.Desc = TEXT("Frappe le sol : dégâts et ralentissement autour de lui."); E.CD = 8; E.CDPerLevel = 0.5f; E.Mana = 45; E.Radius = 380;
			E.Damage = 60; E.DamagePerLevel = 32; E.APRatio = 0.5f; E.SlowPct = 0.35f; E.SlowDur = 2;
			FMobaAbility R; R.Name = TEXT("Séisme"); R.Icon = TEXT("Burst"); R.Type = EMobaCast::Nova; R.Color = C(1.0f, 0.80f, 0.35f);
			R.Desc = TEXT("La terre se brise : tous les ennemis proches sont étourdis."); R.CD = 115; R.CDPerLevel = 15; R.Mana = 100; R.Radius = 560;
			R.Damage = 180; R.DamagePerLevel = 110; R.APRatio = 0.8f; R.Stun = 1.6f;
			H.Abilities = { Q, W, E, R };
			H.Build = { 34, 11, 13, 12, 38, 37 }; H.Debut = 17;
			Out.Add(H);
		}
		{ // 4 - VESPER
			FMobaHeroDef H;
			H.Name = TEXT("Vesper"); H.Title = TEXT("l'Ombre de Minuit"); H.Role = TEXT("Assassin");
			H.Lore = TEXT("Disparaît, surgit, exécute. Redoutable contre les cibles blessées.");
			H.Origin = TEXT("Noctaine"); H.Story = TEXT("Vedette le soir, tueur à minuit. Il annonce toujours ses entrées, jamais ses sorties.");
			H.ColorA = C(0.05f, 0.04f, 0.09f); H.ColorB = C(0.17f, 0.05f, 0.25f); H.Accent = C(0.70f, 0.25f, 1.0f);
			H.Scale = 1.08f; H.AttackAnim = TEXT("Unarmed/Attack/MM_Attack_02");
			H.Base = Base(560, 1.4f, 290, 1.9f, 61, 27, 30, 0.68f, 350, 130);
			H.PerLevel = Growth(86, 0.15f, 38, 0.13f, 3.5f, 3.4f, 1.2f, 0.028f);
			FMobaAbility Q; Q.Name = TEXT("Éventail de lames"); Q.Icon = TEXT("Daggers"); Q.Color = H.Accent; Q.Count = 3;
			Q.Desc = TEXT("Lance trois dagues en éventail."); Q.CD = 7; Q.CDPerLevel = 0.5f; Q.Mana = 40; Q.Range = 700; Q.Radius = 55; Q.Speed = 1800; Q.bPierce = true;
			Q.Damage = 55; Q.DamagePerLevel = 30; Q.ADRatio = 0.7f; Q.bMagic = false;
			FMobaAbility W; W.Name = TEXT("Voile d'ombre"); W.Icon = TEXT("Moon"); W.Type = EMobaCast::Buff; W.Color = H.Accent;
			W.Desc = TEXT("Devient invisible et accélère. Attaquer rompt l'invisibilité."); W.CD = 18; W.CDPerLevel = 1.5f; W.Mana = 50; W.BuffMS = 0.35f; W.BuffDur = 2.8f; W.bStealth = true;
			FMobaAbility E; E.Name = TEXT("Pas de l'ombre"); E.Icon = TEXT("Dash"); E.Type = EMobaCast::Dash; E.Color = H.Accent;
			E.Desc = TEXT("Glisse à travers les ennemis et les murs fins."); E.CD = 11; E.CDPerLevel = 1; E.Mana = 45; E.Range = 560; E.Radius = 190; E.Speed = 2400;
			E.Damage = 55; E.DamagePerLevel = 30; E.ADRatio = 0.6f; E.bMagic = false;
			FMobaAbility R; R.Name = TEXT("Exécution"); R.Icon = TEXT("Skull"); R.Type = EMobaCast::Dash; R.Color = C(0.9f, 0.1f, 0.5f);
			R.Desc = TEXT("Bondit et frappe : plus la cible est blessée, plus ça fait mal."); R.CD = 95; R.CDPerLevel = 15; R.Mana = 100; R.Range = 700; R.Radius = 230; R.Speed = 2600;
			R.Damage = 160; R.DamagePerLevel = 100; R.ADRatio = 1.0f; R.bMagic = false; R.Execute = 0.28f;
			H.Abilities = { Q, W, E, R };
			H.Build = { 33, 7, 10, 37, 8, 13 }; H.Debut = 15;
			Out.Add(H);
		}
		{ // 5 - ELWEN
			FMobaHeroDef H;
			H.Name = TEXT("Elwen"); H.Title = TEXT("la Veilleuse de Lune"); H.Role = TEXT("Soutien"); H.bFemale = true; H.bRanged = true;
			H.Lore = TEXT("Soigne ses alliés et immobilise ceux qui les poursuivent.");
			H.Origin = TEXT("Hoshira"); H.Story = TEXT("Infirmière des quais. Elle a volé un éclat de lune pour soigner ceux qui ne peuvent pas payer.");
			H.ColorA = C(0.35f, 0.38f, 0.50f); H.ColorB = C(0.10f, 0.16f, 0.38f); H.Accent = C(0.45f, 0.75f, 1.0f);
			H.Scale = 1.06f; H.AttackAnim = TEXT("Unarmed/Attack/MM_Attack_01");
			H.Base = Base(520, 1.1f, 370, 2.7f, 49, 23, 30, 0.63f, 332, 550);
			H.PerLevel = Growth(78, 0.13f, 50, 0.2f, 2.6f, 3.4f, 0.6f, 0.018f);
			FMobaAbility Q; Q.Name = TEXT("Éclat lunaire"); Q.Icon = TEXT("Star"); Q.Color = H.Accent;
			Q.Desc = TEXT("Projectile qui blesse et ralentit."); Q.CD = 6; Q.CDPerLevel = 0.4f; Q.Mana = 45; Q.Range = 950; Q.Radius = 75; Q.Speed = 1500; Q.Splash = 180;
			Q.Damage = 70; Q.DamagePerLevel = 35; Q.APRatio = 0.65f; Q.SlowPct = 0.3f; Q.SlowDur = 1.5f;
			FMobaAbility W; W.Name = TEXT("Bénédiction"); W.Icon = TEXT("Heart"); W.Type = EMobaCast::Heal; W.Color = C(0.4f, 1.0f, 0.6f);
			W.Desc = TEXT("Soigne tous les champions alliés proches."); W.CD = 13; W.CDPerLevel = 0.8f; W.Mana = 75; W.Radius = 650; W.Heal = 65; W.HealPerLevel = 32; W.APRatio = 0.45f;
			FMobaAbility E; E.Name = TEXT("Racines d'argent"); E.Icon = TEXT("Roots"); E.Color = C(0.7f, 0.85f, 1.0f);
			E.Desc = TEXT("Immobilise le premier ennemi touché."); E.CD = 13; E.CDPerLevel = 0.6f; E.Mana = 65; E.Range = 950; E.Radius = 80; E.Speed = 1350;
			E.Damage = 65; E.DamagePerLevel = 40; E.APRatio = 0.6f; E.Root = 1.6f;
			FMobaAbility R; R.Name = TEXT("Clair de lune"); R.Icon = TEXT("Moon"); R.Type = EMobaCast::Heal; R.Color = C(0.6f, 0.8f, 1.0f);
			R.Desc = TEXT("Un grand halo soigne, protège et accélère toute l'équipe."); R.CD = 120; R.CDPerLevel = 15; R.Mana = 100; R.Radius = 1300; R.Heal = 180; R.HealPerLevel = 100; R.APRatio = 0.6f;
			R.Shield = 120; R.ShieldPerLevel = 80; R.BuffMS = 0.3f; R.BuffDur = 4;
			H.Abilities = { Q, W, E, R };
			H.Build = { 32, 14, 36, 38, 9, 13 }; H.Debut = 16;
			Out.Add(H);
		}
#define CHAMPIONS_TABLE
#include "MobaChampionsTable.inl"
#undef CHAMPIONS_TABLE
		for (int32 i = 0; i < Out.Num(); ++i) { for (FMobaAbility& X : Out[i].Abilities) { X.Style = i + 1; } }
		return Out;
	}

	TArray<FMobaItem> MakeItems()
	{
		TArray<FMobaItem> Out;
		auto Add = [&Out](const TCHAR* N, const TCHAR* D, const TCHAR* T, int32 Cost, int32 Rang, TArray<int32> De, const TCHAR* G, TFunctionRef<void(FMobaItem&)> F)
		{
			FMobaItem I; I.Name = N; I.Desc = D; I.Texte = T; I.Cost = Cost; I.Rang = Rang; I.De = MoveTemp(De); I.Groupe = G; F(I); Out.Add(I);
		};
#define OBJETS_TABLE
#include "MobaObjetsTable.inl"
#undef OBJETS_TABLE
		for (int32 i = 0; i < Out.Num(); ++i) { for (int32 K : Out[i].De) { Out[K].Vers.AddUnique(i); } }
		return Out;
	}

	template <class T> T* LoadCached(const FString& Path)
	{
		// Ce qui n'existe pas n'est cherche qu'une fois.
		static TSet<FString> Absents; T* Obj = FindObject<T>(nullptr, *Path); if (Obj || Absents.Contains(Path)) { return Obj; }
		if (const FString Pq = FPackageName::ObjectPathToPackageName(Path); FindPackage(nullptr, *Pq) || FPackageName::DoesPackageExist(Pq)) { Obj = LoadObject<T>(nullptr, *Path, nullptr, LOAD_NoWarn | LOAD_Quiet); }
		if (!Obj) { Absents.Add(Path); UE_LOG(LogMoba, Verbose, TEXT("Ressource absente : %s"), *Path); }
		return Obj;
	}
}

void FMobaStats::Plus(const FMobaStats& B, float K)
{
	HP += B.HP * K; HPRegen += B.HPRegen * K; Mana += B.Mana * K; ManaRegen += B.ManaRegen * K; AD += B.AD * K; AP += B.AP * K; Armor += B.Armor * K; MR += B.MR * K; AS += B.AS * K; MS += B.MS * K; MSPct += B.MSPct * K; Range += B.Range * K;
	LifeSteal += B.LifeSteal * K; Omni += B.Omni * K; Hate += B.Hate * K; Crit += B.Crit * K; DegCrit += B.DegCrit * K; Letalite += B.Letalite * K; PenMag += B.PenMag * K; SoinP += B.SoinP * K; Tenacity += B.Tenacity * K; ResRal += B.ResRal * K;
	// Deux penetrations en part se multiplient : elles ne depassent jamais 100 %.
	PenArm = 1 - (1 - PenArm) * (1 - B.PenArm * K); PenMagPct = 1 - (1 - PenMagPct) * (1 - B.PenMagPct * K);
}
int32 FMobaItem::Pile() const { if (const float* P = Ef(EEff::BaliseC)) { return (int32)P[0]; } return Rang == 0 && !Ef(EEff::Gourde) && !Ef(EEff::Elixir) ? 5 : 1; }
FMobaHit FMobaHit::De(const FMobaAbility& A, float Degats)
{
	FMobaHit H; H.Damage = Degats; H.bMagic = A.bMagic; H.bAbility = true; H.Stun = A.Stun; H.Root = A.Root; H.SlowPct = A.SlowPct; H.SlowDur = A.SlowDur; H.bPull = A.bPull; H.Execute = A.Execute;
	for (int32 i = 0; i < ECC::Nb; ++i) { H.CC[i] = A.CC[i]; } H.Pousse = A.Pousse; H.PVCible = A.PVCible; H.bSurCoup = A.bSurCoup; return H;
}

namespace Moba
{
	FString IconeSort(int32 H, int32 S) { return S < 0 ? FString::Printf(TEXT("T_UI_p%d_P"), H) : (H < 6 ? FString::Printf(TEXT("T_UI_A%d%d"), H, S) : FString::Printf(TEXT("T_UI_p%d_%d"), H, S)); }
	// Les tables gardent leur place en memoire : un mod s'y ajoute sans deplacer ce que d'autres montrent du doigt.
	TArray<FMobaHeroDef>& HeroesM() { static TArray<FMobaHeroDef> H = [] { TArray<FMobaHeroDef> T = MakeHeroes(); T.Reserve(T.Num() + MobaMods::MaxHeros); return T; }(); return H; }
	TArray<FMobaItem>& ItemsM() { static TArray<FMobaItem> I = [] { TArray<FMobaItem> T = MakeItems(); T.Reserve(T.Num() + MobaMods::MaxObjets); return T; }(); return I; }
	const TArray<FMobaHeroDef>& Heroes() { return HeroesM(); }
	const TArray<FMobaItem>& Items() { return ItemsM(); }

	const TArray<FChroma>& Chromas()
	{
		static const TArray<FChroma> L = {
			{ TEXT("Classique"), FLinearColor(0, 1, 1, 0), FLinearColor(0.55f, 0.45f, 0.28f) }, { TEXT("Rubis"), FLinearColor(-1, 1.25f, 0.95f, 0.98f), FLinearColor(0.62f, 0.03f, 0.05f) },
			{ TEXT("Émeraude"), FLinearColor(-1, 1.10f, 0.95f, 0.40f), FLinearColor(0.02f, 0.38f, 0.14f) }, { TEXT("Saphir"), FLinearColor(-1, 1.20f, 1.0f, 0.60f), FLinearColor(0.03f, 0.13f, 0.62f) },
			{ TEXT("Améthyste"), FLinearColor(-1, 1.10f, 1.0f, 0.76f), FLinearColor(0.28f, 0.07f, 0.52f) }, { TEXT("Obsidienne"), FLinearColor(-2, 0.12f, 0.42f, 0.62f), FLinearColor(0.015f, 0.017f, 0.025f) },
			{ TEXT("Ivoire"), FLinearColor(-2, 0.22f, 1.75f, 0.10f), FLinearColor(0.75f, 0.68f, 0.52f) } };
		return L;
	}

	bool Essai() { static const bool b = [] { const FString C = FCommandLine::Get(); return C.Contains(TEXT("MobaOut=")) || C.Contains(TEXT("MobaHero=")) || C.Contains(TEXT("MobaUILog")); }(); return b; }
	FLinearColor TeamColor(EMobaTeam Team)
	{
		const float A = GServeur ? 1 + ((int32)Team + 1) / 1024.f : 1.f;      // le serveur reconnait ses couleurs d'equipe pour que chacun voie la sienne en bleu
		switch (Team)
		{
		case EMobaTeam::Blue: return FLinearColor(0.05f, 0.30f, 1.0f, A);
		case EMobaTeam::Red: return FLinearColor(1.0f, 0.06f, 0.04f, A);
		case EMobaTeam::Neutral: return FLinearColor(0.85f, 0.65f, 0.15f, A);
		default: return FLinearColor(1.0f, 0.06f, 0.04f, A);
		}
	}

	void Marque(USkinnedMeshComponent* C) { C->SetCastCapsuleIndirectShadow(true); }      // r.CapsuleShadows est a 0 : ce drapeau ne sert que de marque
	UStaticMesh* Mesh(const FString& Name) { if (UStaticMesh* M = MobaMods::Modele(Name)) { return M; } return LoadCached<UStaticMesh>(FString::Printf(TEXT("/Game/Moba/Meshes/%s.%s"), *Name, *Name)); }
	UMaterialInterface* Material(const FString& Name) { return LoadCached<UMaterialInterface>(FString::Printf(TEXT("/Game/Moba/Materials/%s.%s"), *Name, *Name)); }
	UTexture2D* Texture(const FString& Name) { if (UTexture2D* T = MobaMods::Image(Name)) { return T; } return LoadCached<UTexture2D>(FString::Printf(TEXT("/Game/Moba/Textures/%s.%s"), *Name, *Name)); }
	UAnimSequence* Anim(const FString& Rel)
	{
		const FString Leaf = FPaths::GetBaseFilename(Rel);
		return LoadCached<UAnimSequence>(FString::Printf(TEXT("/Game/Characters/Mannequins/Anims/%s.%s"), *Rel, *Leaf));
	}

	void Sound(const UObject* Ctx, const FString& Name, const FVector& At, float Volume, float Pitch)
	{
		FString Nom = Name; if (!MobaSon::Precise(Ctx, Nom, Volume) || FMobaCapte::Son(Nom, &At, Volume, Pitch)) { return; }
		UWorld* World = Ctx ? Ctx->GetWorld() : nullptr;
		if (!World) { return; }
		const APlayerController* PC = World->GetFirstPlayerController();
		const APawn* Cam = PC ? PC->GetPawn() : nullptr;
		if (!Cam) { return; }
		const float Dist = FVector::Dist2D(Cam->GetActorLocation(), At);
		const float Att = FMath::Clamp(1.f - (Dist - 700.f) / MobaSon::Portee(Nom), 0.f, 1.f);
		if (Att <= 0.02f) { return; }
		if (UMobaSon* M = UMobaSon::Get(World))
		{
			M->Joue(Nom, Volume * Att, Nom[0] == 'V' ? Pitch : Pitch * FMath::FRandRange(0.96f, 1.04f), &At);
		}
	}

	void Sound2D(const UObject* Ctx, const FString& Name, float Volume)
	{
		FString Nom = Name; if (!MobaSon::Precise(Ctx, Nom, Volume, false) || FMobaCapte::Son(Nom, nullptr, Volume, 1)) { return; }
		UWorld* World = Ctx ? Ctx->GetWorld() : nullptr;
		if (!World) { return; }
		if (UMobaSon* M = UMobaSon::Get(World))
		{
			M->Joue(Nom, Volume, 1, nullptr);
		}
	}

	float FloorZ(const UObject* Ctx, const FVector& Loc)
	{
		if (FMobaMonde* M = Monde()) { return M->Sol(Loc); }
		const UWorld* W = Ctx ? Ctx->GetWorld() : nullptr;
		FHitResult Hit;
		return W && W->LineTraceSingleByObjectType(Hit, FVector(Loc.X, Loc.Y, 1500), FVector(Loc.X, Loc.Y, -900), FCollisionObjectQueryParams(ECC_WorldStatic)) ? Hit.ImpactPoint.Z : 0.f;
	}

	bool SolMarche(const UObject* Ctx, const FVector& Loc, FVector& Out, float Autour)
	{
		if (FMobaMonde* M = Monde()) { Out = FVector(Loc.X, Loc.Y, M->Sol(Loc)); return true; }
		UWorld* W = Ctx ? Ctx->GetWorld() : nullptr; UNavigationSystemV1* Nav = W ? FNavigationSystem::GetCurrent<UNavigationSystemV1>(W) : nullptr; FNavLocation L;
		if (!Nav || !Nav->ProjectPointToNavigation(Loc, L, FVector(Autour, Autour, 1500))) { return false; }
		Out = L.Location; FHitResult H; if (W->LineTraceSingleByObjectType(H, Out + FVector(0, 0, 60), Out - FVector(0, 0, 90), FCollisionObjectQueryParams(ECC_WorldStatic)) && !H.bStartPenetrating) { Out.Z = H.ImpactPoint.Z; } return true;
	}

	bool NavNear(const UObject* Ctx, const FVector& Feet, FVector& Out)
	{
		if (FMobaMonde* M = Monde()) { return M->Proche(Feet, 100, true, Out); }
		UWorld* World = Ctx ? Ctx->GetWorld() : nullptr;
		UNavigationSystemV1* Nav = World ? FNavigationSystem::GetCurrent<UNavigationSystemV1>(World) : nullptr;
		FNavLocation L; Out = Feet;
		if (!Nav) { return true; }
		if (!Nav->ProjectPointToNavigation(Feet, L, FVector(90, 90, 140))) { return false; }
		Out = L.Location;
		return true;
	}

	bool ProjectToNav(const UObject* Ctx, const FVector& In, FVector& Out, float Extent)
	{
		if (FMobaMonde* M = Monde()) { return M->Proche(In, Extent, true, Out); }
		UWorld* World = Ctx ? Ctx->GetWorld() : nullptr;
		UNavigationSystemV1* Nav = World ? FNavigationSystem::GetCurrent<UNavigationSystemV1>(World) : nullptr;
		if (!Nav) { return false; }
		FNavLocation L;
		// Le dessus des ilots ne fait pas partie de la navigation : on cherche le sol praticable le plus proche.
		const FVector Q(In.X, In.Y, FloorZ(Ctx, In));
		if (Nav->ProjectPointToNavigation(Q, L, FVector(60, 60, 90))
			|| Nav->ProjectPointToNavigation(Q, L, FVector(Extent * 0.5f, Extent * 0.5f, 700))
			|| Nav->ProjectPointToNavigation(Q, L, FVector(Extent, Extent, 700)))
		{
			Out = L.Location;
			return true;
		}
		return false;
	}
}
