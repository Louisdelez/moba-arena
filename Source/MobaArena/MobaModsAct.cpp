#include "MobaMods.h"
#include "MobaArena.h"
#include "MobaCartes.h"
#include "MobaCompagnons.h"
#include "MobaFx.h"
#include "MobaGameMode.h"
#include "MobaHero.h"
#include "MobaEpreuve.h"
#include "MobaParticules.h"
#include "TimerManager.h"

/** Fait ce que disent les actions d'un mod. Tout passe par les memes portes que les champions du jeu, chez le serveur seulement. */
struct FMobaActeur
{
	AMobaUnit* Moi; AMobaHero* H; AMobaGameMode* G; int32 Rang, Sort, Prof;

	/** Garde-fou : un mod mal ecrit ralentit ses propres effets, jamais la partie. */
	static bool Reste() { static uint64 Image = 0; static int32 N = 0; if (Image != GFrameCounter) { Image = GFrameCounter; N = 0; } return ++N <= 400; }
	FLinearColor Couleur(const FMobaAction& A) const { return A.bCouleur ? A.C : (H ? H->Def().Accent : FLinearColor(0.8f, 0.6f, 0.3f)); }
	int32 Style() const { return H ? H->Style() : 0; }

	float Val(const FMobaAction& A, const AMobaUnit* T) const
	{
		float V = A.V + A.VNiv * FMath::Max(0, Rang - 1) + A.AP * Moi->Stats.AP + A.AD * Moi->Stats.AD + A.PV * Moi->Stats.HP;
		if (T) { const float P = A.PVCible * T->Stats.HP + A.Manque * (T->Stats.HP - T->HP); V += T->Kind == EMobaKind::Monster ? FMath::Min(P, 400.f) : P; } return FMath::IsFinite(V) ? FMath::Clamp(V, -100000.f, 100000.f) : 0;
	}
	FMobaHit Coup(const FMobaAction& A, float D) const
	{
		FMobaHit X; X.Damage = FMath::Max(0.f, D); X.bMagic = A.bMagie; X.bTrue = A.bVrai; X.bAbility = true; X.bRune = true; X.bZone = A.Vers == EVers::Ennemis || A.Vers == EVers::ChampionsEnnemis;
		X.Stun = A.Stun; X.Root = A.Root; X.SlowPct = A.SlowPct; X.SlowDur = A.SlowDur; X.bPull = A.bPull; X.Pousse = A.Pousse; for (int32 i = 0; i < ECC::Nb; ++i) { X.CC[i] = A.CC[i]; } return X;
	}
	/** Unites que l'action concerne. */
	TArray<AMobaUnit*> Vises(const FMobaAction& A, AMobaUnit* Cible, const FVector& P) const
	{
		TArray<AMobaUnit*> L; const FVector C = A.bMoi ? Moi->GetActorLocation() : P;
		switch (A.Vers)
		{
		case EVers::Soi: L.Add(Moi); break;
		case EVers::Cible: if (Cible && !Cible->bDead) { L.Add(Cible); } break;
		case EVers::Ennemis: case EVers::ChampionsEnnemis: for (AMobaUnit* U : G->EnemiesInRadius(Moi->Team, C, A.Rayon)) { if (!U->IsStructure() && (A.Vers == EVers::Ennemis || U->IsHero())) { L.Add(U); } } break;
		case EVers::Allies: case EVers::Equipe: for (AMobaHero* U : G->Heroes) { if (IsValid(U) && !U->bDead && U->Team == Moi->Team && (A.Vers == EVers::Equipe || FVector::Dist2D(U->GetActorLocation(), C) <= A.Rayon)) { L.Add(U); } } break;
		default: break;
		}
		return L;
	}
	/** Le point que vise une action : la cible, le point donne, ou devant soi. */
	FVector Vers(const FMobaAction& A, AMobaUnit* Cible, const FVector& P) const { if (A.Vers == EVers::Soi || A.bMoi) { return Moi->Ground(); } if (A.Vers == EVers::Cible && Cible) { return Cible->Ground(); } return P; }
	bool Vrai(const FMobaAction& A, AMobaUnit* T) const
	{
		const float Now = Moi->GetWorld()->GetTimeSeconds();
		switch (A.Test)
		{
		case 0: return T && T->HP < A.V * T->Stats.HP; case 1: return T && T->HP >= A.V * T->Stats.HP; case 2: return T && T->Mana < A.V * T->Stats.Mana; case 3: return T && T->IsHero(); case 4: return T && T->Kind == EMobaKind::Minion; case 5: return T && T->Kind == EMobaKind::Monster;
		case 6: return Now - Moi->LastCombatTime < 4; case 7: return Now - Moi->LastCombatTime >= 4; case 8: return Moi->BrushId >= 0; default: return false;
		}
	}
	void Suite(const TArray<FMobaAction>& L, AMobaUnit* T, const FVector& P) const { if (L.Num()) { MobaMods::Fais(Moi, L, T, P, Rang, Sort, Prof + 1); } }

	void Un(const FMobaAction& A, AMobaUnit* Cible, const FVector& P)
	{
		if (!Reste() || (A.Chance < 1 && FMath::FRand() > A.Chance)) { return; } const FLinearColor C = Couleur(A); UWorld* W = Moi->GetWorld();
		switch (A.Quoi)
		{
		case EFaire::Degats: case EFaire::Etat:
			for (AMobaUnit* T : Vises(A, Cible, P)) { if (T->IsHostileTo(Moi)) { T->TakeHit(Moi, Coup(A, A.Quoi == EFaire::Etat ? 0 : Val(A, T))); if (A.Quoi == EFaire::Degats) { MobaFlux::TirChoc(Moi, Style(), T->GetActorLocation() + FVector(0, 0, 20), (T->GetActorLocation() - Moi->GetActorLocation()).GetSafeNormal2D(), C); } } } break;
		case EFaire::Brulure: for (AMobaUnit* T : Vises(A, Cible, P)) { if (T->IsHostileTo(Moi)) { T->BruleId(Moi, A.Id, Val(A, T), FMath::Max(0.5f, A.Duree), A.bVrai, A.bMagie); } } break;
		case EFaire::Soin: for (AMobaUnit* T : Vises(A, Cible, P)) { if (T->Team == Moi->Team) { const float V = Val(A, T); if (H) { H->Soigne(T, V); } else { T->Heal(V); } } } break;
		case EFaire::Bouclier: for (AMobaUnit* T : Vises(A, Cible, P)) { if (T->Team == Moi->Team) { const float V = Val(A, T); if (H) { H->Protege(T, V, A.Duree); } else { T->AddShield(V, A.Duree); } } } break;
		case EFaire::Mana: for (AMobaUnit* T : Vises(A, Cible, P)) { T->Mana = FMath::Clamp(T->Mana + Val(A, T), 0.f, T->Stats.Mana); } break;
		case EFaire::Or: for (AMobaUnit* T : Vises(A, Cible, P)) { if (AMobaHero* X = Cast<AMobaHero>(T); X && X->Team == Moi->Team) { const float V = Val(A, T); if (V > 0) { X->GainGold(V, true); } else { X->Gold = FMath::Max(0.f, X->Gold + V); } } } break;
		case EFaire::XP: for (AMobaUnit* T : Vises(A, Cible, P)) { if (AMobaHero* X = Cast<AMobaHero>(T); X && X->Team == Moi->Team) { X->GainXP(FMath::Max(0.f, Val(A, T))); } } break;
		case EFaire::Vitesse: for (AMobaUnit* T : Vises(A, Cible, P)) { T->Accelere(FMath::Clamp(Val(A, T), 0.f, 3.f), A.Duree); } break;
		case EFaire::Cadence: for (AMobaUnit* T : Vises(A, Cible, P)) { const float V = FMath::Clamp(Val(A, T), 0.f, 5.f); if (T->BuffAST <= 0 || V >= T->BuffAS) { T->BuffAS = V; T->BuffAST = A.Duree; } } break;
		case EFaire::Stats: for (AMobaUnit* T : Vises(A, Cible, P)) { const float N = A.Max > 1 ? T->Marquer(Moi, A.Id, A.Duree, 1, A.Max) : 1; FMobaStats S; S.Plus(A.S, N); T->Donne(A.Id, S, A.Duree); } break;
		case EFaire::Invisible: for (AMobaUnit* T : Vises(A, Cible, P)) { if (T->Team == Moi->Team) { T->StealthT = FMath::Max(T->StealthT, A.Duree); } } break;
		case EFaire::Intouchable: for (AMobaUnit* T : Vises(A, Cible, P)) { if (T->Team == Moi->Team) { T->IntouchT = FMath::Max(T->IntouchT, FMath::Min(A.Duree, 5.f)); } } break;
		case EFaire::Purifie: for (AMobaUnit* T : Vises(A, Cible, P)) { if (T->Team == Moi->Team) { T->Purifie(true); } } break;
		case EFaire::Recharge: if (H) { for (int32 i = 0; i < 4; ++i) { if (A.Slot < 0 ? i < 3 || A.V > 900 : A.Slot == i) { H->Cooldown[i] = FMath::Max(0.f, H->Cooldown[i] - Val(A, nullptr)); } } } break;
		case EFaire::Revele: G->Regarde(Moi->Team, Vers(A, Cible, P), A.Rayon, A.Duree, true); break;
		case EFaire::Annonce: { static double Dernier = -10; const double T = FPlatformTime::Seconds(); if (T - Dernier > 1.5 && !A.Texte.IsEmpty()) { Dernier = T; G->Announce(A.Texte, C); } break; }
		case EFaire::Son: { static const TSet<FString> Bons = { TEXT("Announce"), TEXT("Boom"), TEXT("Buff"), TEXT("Cast"), TEXT("Dash"), TEXT("Death"), TEXT("Gold"), TEXT("Hit"), TEXT("Horn"), TEXT("Impact"), TEXT("LevelUp"), TEXT("Shoot"), TEXT("Slash"), TEXT("Turret"), TEXT("Warning") }; if (Bons.Contains(A.Texte)) { Moba::Sound(Moi, TEXT("S_") + A.Texte, Vers(A, Cible, P), 0.6f); } break; }
		case EFaire::Effet:
		{
			const FVector O = Vers(A, Cible, P); const FVector D = (O - Moi->GetActorLocation()).GetSafeNormal2D();
			if (A.Texte == TEXT("colonne")) { MobaFlux::Colonne(Moi, O, A.Rayon * 0.4f, A.Rayon * 1.4f, C, 0.7f); } else if (A.Texte == TEXT("foudre")) { MobaFlux::Foudre(Moi, O + FVector(0, 0, 700), O, C); } else if (A.Texte == TEXT("eclat")) { MobaFlux::Impact(Moi, Style(), O + FVector(0, 0, 70), D, C, 1.4f); } else if (A.Texte == TEXT("depart")) { MobaFlux::Depart(Moi, Style(), O + FVector(0, 0, 60), D, C); } else { MobaFlux::Onde(Moi, Style(), O, A.Rayon, C, A.V > 0); }
			break;
		}
		case EFaire::Marque: for (AMobaUnit* T : Vises(A, Cible, P)) { if (T->Marquer(Moi, A.Id, A.Duree, 1, A.Max) >= A.Max) { T->Demarquer(Moi, A.Id); Suite(A.Puis, T, T->Ground()); } } break;
		case EFaire::Si: { AMobaUnit* T = A.Vers == EVers::Soi ? Moi : Cible; Suite(Vrai(A, T) ? A.Puis : A.Sinon, Cible, P); break; }
		case EFaire::Hasard: if (A.Puis.Num()) { const TArray<FMobaAction> L = { A.Puis[FMath::RandRange(0, A.Puis.Num() - 1)] }; Suite(L, Cible, P); } break;
		case EFaire::Attends:
		{
			TWeakObjectPtr<AMobaUnit> M(Moi), T(Cible); const TSharedRef<TArray<FMobaAction>> L = MakeShared<TArray<FMobaAction>>(A.Puis); const int32 Ra = Rang, So = Sort, Pr = Prof + 1; const FVector Pt = P; FTimerHandle Hd;
			W->GetTimerManager().SetTimer(Hd, FTimerDelegate::CreateLambda([M, T, L, Ra, So, Pr, Pt] { if (AMobaUnit* X = M.Get(); X && !X->bDead) { MobaMods::Fais(X, *L, T.Get(), T.IsValid() ? T->Ground() : Pt, Ra, So, Pr); } }), FMath::Max(0.05f, A.Duree), false); break;
		}
		case EFaire::Zone:
		{
			if (H) { H->Posees.RemoveAll([](const TWeakObjectPtr<AMobaZone>& Z) { return !Z.IsValid(); }); if (H->Posees.Num() >= 24) { break; } } const FVector O = Vers(A, Cible, P); AMobaZone* Z = AMobaZone::Pose(Moi, O, FMath::Clamp(A.Rayon, 40.f, 1500.f), FMath::Clamp(A.Duree, 0.2f, 120.f), C); if (!Z) { break; }
			Z->Style = Style(); Z->Periode = A.Periode; if (A.bSuit) { Z->Suit = Moi; } if (H) { H->Posees.Add(Z); } TWeakObjectPtr<AMobaUnit> M(Moi); const int32 Ra = Rang, So = Sort, Pr = Prof + 1;
			auto F = [M, Ra, So, Pr](const TArray<FMobaAction>& X) { const TSharedRef<TArray<FMobaAction>> L = MakeShared<TArray<FMobaAction>>(X); return [M, L, Ra, So, Pr](AMobaZone*, AMobaUnit* U) { if (AMobaUnit* Q = M.Get()) { MobaMods::Fais(Q, *L, U, U->Ground(), Ra, So, Pr); } }; };
			if (A.Puis.Num()) { Z->Ennemi = F(A.Puis); } if (A.Allies.Num()) { Z->Allie = F(A.Allies); } break;
		}
		case EFaire::Projectile:
		{
			TWeakObjectPtr<AMobaUnit> M(Moi); const TSharedRef<TArray<FMobaAction>> L = MakeShared<TArray<FMobaAction>>(A.Puis); const int32 Ra = Rang, So = Sort, Pr = Prof + 1; auto Fin = [M, L, Ra, So, Pr](AMobaUnit* U) { if (AMobaUnit* X = M.Get(); X && L->Num()) { MobaMods::Fais(X, *L, U, U->Ground(), Ra, So, Pr); } };
			if (A.bSuit)
			{
				TArray<AMobaUnit*> Qui = Vises(A, Cible, P); Qui.SetNum(FMath::Min(Qui.Num(), A.Nombre));
				for (AMobaUnit* T : Qui) { if (T == Moi || !T->IsHostileTo(Moi)) { continue; } FMobaHit X = Coup(A, Val(A, T)); X.Suite = Fin; if (AMobaProjectile* Q = W->SpawnActor<AMobaProjectile>(Moi->MuzzleLocation(), Moi->GetActorRotation())) { Q->InitHoming(Moi, T, X, FMath::Max(200.f, A.Vitesse), TEXT("SM_Bolt"), C, A.Echelle); } } break;
			}
			FVector D = (Vers(A, Cible, P) - Moi->GetActorLocation()).GetSafeNormal2D(); if (D.IsNearlyZero()) { D = Moi->GetActorForwardVector(); }
			FMobaAbility Ab; Ab.Style = Style(); Ab.Color = C; Ab.Range = A.Portee; Ab.Speed = FMath::Max(200.f, A.Vitesse); Ab.Radius = FMath::Clamp(A.Rayon > 290 ? 70.f : A.Rayon, 15.f, 290.f); Ab.bPierce = A.bPerce; FMobaHit X = Coup(A, Val(A, nullptr)); X.PVCible = A.PVCible; X.Execute = A.Manque; X.Suite = Fin; const float An = A.Angle > 0 ? A.Angle : 15.f * (A.Nombre - 1); const bool bRond = An > 350;
			for (int32 i = 0; i < A.Nombre; ++i) { const FVector Di = D.RotateAngleAxis(A.Nombre > 1 ? (bRond ? An * i / A.Nombre : An * (float(i) / (A.Nombre - 1) - 0.5f)) : 0, FVector::UpVector); if (AMobaProjectile* Q = W->SpawnActor<AMobaProjectile>(Moi->GetActorLocation() + Di * 60 + FVector(0, 0, 10), Di.Rotation())) { Q->InitLine(Moi, Di, X, Ab); } }
			break;
		}
		case EFaire::Creature:
		{
			if (!H) { break; } static const TPair<const TCHAR*, EPet> Noms[] = { { TEXT("ours"), EPet::Ours }, { TEXT("tourelle"), EPet::Tourelle }, { TEXT("rampant"), EPet::Rampant }, { TEXT("revenant"), EPet::Revenant }, { TEXT("dame"), EPet::Dame }, { TEXT("tour"), EPet::Tour }, { TEXT("figurant"), EPet::Figurant }, { TEXT("plante"), EPet::Plante }, { TEXT("liane"), EPet::Liane } };
			int32 T = -1; for (const auto& X : Noms) { if (A.Nom.Equals(X.Key, ESearchCase::IgnoreCase)) { T = (int32)X.Value; } } if (T < 0) { const int32 X = MobaMods::TypeMonstre(A.Nom); T = X >= MobaMods::Monstre0 ? X : -1; } if (T < 0) { break; }
			H->Compagnons.RemoveAll([](const TWeakObjectPtr<AMobaPet>& X) { return !X.IsValid() || X->bDead; }); const FVector O = Vers(A, Cible, P); for (int32 i = 0; i < A.Nombre && H->Compagnons.Num() < 8; ++i) { AMobaPet::Invoque(H, (EPet)T, O + FVector(140, 0, 0).RotateAngleAxis(360.f * i / A.Nombre, FVector::UpVector) * (A.Nombre > 1 || A.Vers == EVers::Soi ? 1 : 0), A.Duree, FMath::Max(1, Rang)); }
			break;
		}
		case EFaire::Ruee:
		{
			const FVector De = Moi->Ground(); FVector D = P - De; D.Z = 0; if (A.bMoi || D.Size() < 30) { D = Moi->GetActorForwardVector() * A.Portee; } FVector But; if (!Moba::ProjectToNav(Moi, De + D.GetClampedToMaxSize(A.Portee), But, 500)) { break; }
			TWeakObjectPtr<AMobaUnit> M(Moi); const TSharedRef<TArray<FMobaAction>> L = MakeShared<TArray<FMobaAction>>(A.Puis); const int32 Ra = Rang, So = Sort, Pr = Prof + 1; TWeakObjectPtr<AMobaUnit> T(Cible); MobaFlux::Elan(Moi, Style(), Moi->GetActorLocation(), D.GetSafeNormal2D(), C);
			Moi->DashTo(But, FMath::Clamp(A.Vitesse, 400.f, 4000.f), [M, L, T, Ra, So, Pr] { if (AMobaUnit* X = M.Get(); X && L->Num()) { MobaMods::Fais(X, *L, T.Get(), X->Ground(), Ra, So, Pr); } }); break;
		}
		case EFaire::Saut: { FVector D = P - Moi->Ground(); D.Z = 0; FVector But; if (Moba::ProjectToNav(Moi, Moi->Ground() + D.GetClampedToMaxSize(A.Portee), But, 500)) { MobaFlux::Depart(Moi, Style(), Moi->GetActorLocation(), -D.GetSafeNormal2D(), C); Moi->TeleportTo(But + FVector(0, 0, Moi->GetActorLocation().Z - Moi->FeetZ() + 2), Moi->GetActorRotation(), false, true); MobaFlux::Onde(Moi, Style(), But, 90, C); Suite(A.Puis, Cible, But); } break; }
		default: break;
		}
	}
};

void MobaMods::Fais(AMobaUnit* Moi, const TArray<FMobaAction>& L, AMobaUnit* Cible, const FVector& Point, int32 Rang, int32 Sort, int32 Prof)
{
	if (!IsValid(Moi) || Moba::Miroir() || Prof > 6 || !L.Num()) { return; } AMobaGameMode* G = AMobaGameMode::Get(Moi); if (!G || !G->IsPlaying()) { return; }
	FMobaActeur X{ Moi, Cast<AMobaHero>(Moi), G, FMath::Max(1, Rang), Sort, Prof }; if (!X.H) { if (AMobaPet* P = Cast<AMobaPet>(Moi)) { X.Rang = P->Rang; } } for (const FMobaAction& A : L) { if (Cible && !IsValid(Cible)) { Cible = nullptr; } X.Un(A, Cible, Point); }
}

void MobaMods::Reunit(AMobaHero* H, TArray<const FMobaRegleMod*>& Out)
{
	Out.Reset(); auto Prend = [&Out](const TArray<FMobaRegleMod>& L) { for (const FMobaRegleMod& R : L) { if (R.Quand != EQuand::Actif) { Out.Add(&R); } } };
	Prend(H->Def().Regles); TSet<int32> Vus; for (int32 i : H->Items) { if (i >= Objets0() && Moba::Items().IsValidIndex(i) && !Vus.Contains(i)) { Vus.Add(i); Prend(Moba::Items()[i].Regles); } }
	for (int32 v = 5; v < Moba::Voies().Num(); ++v) { for (int32 k = 0; k < Moba::RunesParVoie; ++k) { if (H->A(v, k)) { Prend(Moba::Voies()[v].R[k].Regles); } } } if (Moba::Carte().Regles.IsValid()) { Prend(*Moba::Carte().Regles); } if (const AMobaGameMode* G = AMobaGameMode::Get(H); G && G->Epreuve) { G->Epreuve->Regles(H, Out); }
}

void FMobaRegleur::Joue(AMobaUnit* Moi, EQuand Q, AMobaUnit* Cible, int32 Sort)
{
	if (!L.Num() || Tour != MobaMods::Tour() || Moba::Miroir()) { return; } const double T = Moi->GetWorld()->GetTimeSeconds();
	for (int32 i = 0; i < L.Num(); ++i)
	{
		const FMobaRegleMod& R = *L[i]; if (R.Quand != Q || (R.Sort >= 0 && R.Sort != Sort) || (R.bChampions && !(Cible && Cible->IsHero()))) { continue; }
		FEtat& X = E.FindOrAdd(R.Id); if (T < X.Pret || ++X.N % R.Chaque) { continue; } if (R.Chance < 1 && FMath::FRand() > R.Chance) { continue; } X.Pret = T + R.Recharge;
		MobaMods::Fais(Moi, R.Faire, Cible, Cible ? Cible->Ground() : Moi->Ground(), Moi->Level, Sort); if (Tour != MobaMods::Tour()) { return; }
	}
}
void FMobaRegleur::Avance(AMobaUnit* Moi, float Dt)
{
	if (Tour != MobaMods::Tour()) { L.Reset(); return; }
	for (int32 i = 0; i < L.Num(); ++i) { const FMobaRegleMod& R = *L[i]; if (R.Quand != EQuand::Chaque) { continue; } FEtat& X = E.FindOrAdd(R.Id); X.T += Dt; if (X.T < R.Periode) { continue; } X.T = 0; if (R.Chance < 1 && FMath::FRand() > R.Chance) { continue; } AMobaUnit* C = Moi->EngagedTarget.Get(); if (R.bChampions && !(C && C->IsHero())) { continue; } MobaMods::Fais(Moi, R.Faire, C, C ? C->Ground() : Moi->Ground(), Moi->Level); if (i >= L.Num()) { return; } }
}
