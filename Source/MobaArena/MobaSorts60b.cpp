#include "MobaSorts60.h"

// =====================================================================================
//  Champions 30 a 89 : leurs sorts, leurs relances, et la facon dont l'ordinateur s'en sert.
//  Textes et chiffres : Scripts/champions_60.py. Un sort absent d'ici suit les regles communes (MobaHero.cpp, Execute).
// =====================================================================================

/** Fonce et s'arrete sur le premier ennemi heurte (nul : personne). */
void AMobaHero::Percute(const FVector& Where, const FMobaAbility& Ab, float R, bool bHeros, TFunction<void(AMobaHero*, AMobaUnit*)> Fin)
{
	TSharedPtr<TWeakObjectPtr<AMobaUnit>> Pris = MakeShared<TWeakObjectPtr<AMobaUnit>>(); TWeakObjectPtr<AMobaHero> M(this);
	Fonce(Where, Ab.Range, Ab.Speed, Ab, [Pris, Fin](AMobaHero* X) { Fin(X, Pris->Get()); });
	AMobaZone* Z = AMobaZone::Pose(this, Ground(), 40, 2, Ab.Color); if (!Z) { return; }
	Z->Avance = [M, Pris, R, bHeros](AMobaZone* X, float)
	{
		AMobaHero* Me = M.Get(); if (!Me || !Me->bDashing) { X->Finit(); return; }
		for (AMobaUnit* U : Me->GM()->EnemiesInRadius(Me->Team, Me->GetActorLocation(), R)) { if (U->IsStructure() || (bHeros && !U->IsHero()) || !U->CanBeTargetedBy(Me)) { continue; } *Pris = U; Me->DashDest = Me->Ground(); X->Finit(); return; }
	};
}
/** Le petard de Vauquelin : saute, eclate, repart. */
void AMobaHero::Petard37(const FVector& De, const FVector& Dir, float L, int32 Reste, const FMobaHit& H)
{
	Lance(De, De + Dir * L, 0.38f, 130 - 25 * (3 - Reste), TEXT("SM_P_BombeArtif"), 1, [Dir, Reste, H](AMobaHero* X, const FVector& P) { X->Eclate(P, X->Def().Abilities[0].Splash, H, X->Def().Accent, false); if (Reste > 1) { X->Petard37(P, Dir, 235, Reste - 1, H); } });
}
/** La vague de Maelle passe d'un allie a un ennemi, puis revient. */
void AMobaHero::Ressac88(const FVector& De, bool bAllie, int32 Reste, TSharedPtr<TSet<uint32>> Vus)
{
	if (Reste <= 0) { return; } const FMobaAbility& Ab = Def().Abilities[1]; AMobaUnit* B = nullptr;
	for (int32 Tour = 0; Tour < 2 && !B; ++Tour, bAllie = !bAllie)
	{
		float BD = 1e9f; for (AMobaUnit* U : GM()->Units) { if (!IsValid(U) || U->bDead || U->IsStructure() || Vus->Contains(U->GetUniqueID()) || (U->Team == Team) != bAllie || (bAllie ? !U->IsHero() : !U->CanBeTargetedBy(this))) { continue; } const float D = FVector::Dist2D(U->GetActorLocation(), De); if (D < 620 && D - (U->IsHero() ? 400 : 0) < BD) { BD = D - (U->IsHero() ? 400 : 0); B = U; } }
	}
	if (!B) { return; } Vus->Add(B->GetUniqueID()); const FVector P = B->GetActorLocation(); const int32 R = FMath::Max(1, Rank[1]);
	for (float K = 0; K <= 1; K += 0.12f) { MobaFlux::Sillage(this, Style(), FMath::Lerp(De, P, K) + FVector(0, 0, 30 + 90 * FMath::Sin(K * PI)), (P - De).GetSafeNormal2D(), Ab.Color, 1.5f); } MobaFlux::Impact(this, Style(), P + FVector(0, 0, 30), FVector(0, 0, 1), Ab.Color, 1.2f);
	if (B->Team == Team) { Soigne(B, Ab.Heal + Ab.HealPerLevel * (R - 1) + 0.35f * Stats.AP); B->Accelere(0.15f + 0.0003f * Stats.AP, 1.5f); } else { B->TakeHit(this, CoupS(this, 1)); }
	const bool bSuivant = B->Team != Team; PlusTard(0.28f, [P, bSuivant, Reste, Vus](AMobaHero* X) { X->Ressac88(P, bSuivant, Reste - 1, Vus); });
}
/** Se releve la ou il est tombe. */
void AMobaHero::Releve(float PV)
{
	if (!bDead) { return; } const FVector P = GetActorLocation(); Respawn(); FVector Q; if (Moba::ProjectToNav(this, P, Q, 500)) { SetActorLocation(Q + FVector(0, 0, 100)); } HP = FMath::Clamp(PV, 1.f, Stats.HP); Mana = Stats.Mana * 0.5f; OrderStop();
	AMobaFx::Column(this, GetActorLocation(), 90, 560, FLinearColor(1, 0.75f, 0.35f), 1.6f); Moba::Sound(this, TEXT("S_Buff"), GetActorLocation(), 0.9f); if (FMobaPour Pr(this); bPlayer) { GM()->FocusPlayerCamera(); }
}

// =====================================================================================
//  Sorts
// =====================================================================================
bool AMobaHero::Sort60(int32 Slot, const FVector& Where, AMobaUnit* Vise, FMobaHit& H, const FMobaAbility& Ab)
{
	AMobaGameMode* G = GM(); const FVector Ici = GetActorLocation(), Off(Where.X - Ici.X, Where.Y - Ici.Y, 0); FVector Dir = Off.GetSafeNormal2D(); if (Dir.IsNearlyZero()) { Dir = GetActorForwardVector().GetSafeNormal2D(); }
	FVector Sol = Ground() + Off.GetClampedToMaxSize(Ab.Range); Sol.Z = Moba::FloorZ(this, Sol); const FVector N = LatS(Dir), Haut3(0, 0, 1); const int32 R = FMath::Max(1, Rank[Slot]), St = Style(); const float AP = Stats.AP; const FLinearColor C = Ab.Color; TWeakObjectPtr<AMobaHero> M(this); TWeakObjectPtr<AMobaUnit> V(Vise);
	auto Son = [&](const TCHAR* Nom, float Fort = 0.6f) { Moba::Sound(this, Nom, Ici, Fort); };
	auto Benit = [&](AMobaUnit* T) { AMobaFx::Column(this, T->GetActorLocation(), 55, 260, C, 0.6f); MobaFlux::Depart(this, St, T->GetActorLocation(), Haut3, C); };
	const float K3 = Slot == 3 && A(2, 3) ? 1.12f : 1.f, Bouclier = (Ab.Shield + Ab.ShieldPerLevel * (R - 1) + 0.25f * AP + 0.03f * Stats.HP) * K3, Soin = (Ab.Heal + Ab.HealPerLevel * (R - 1) + Ab.APRatio * AP) * K3;
	auto Rayon = [&](const FVector& De, const FVector& D, float L, float W, float K) { for (float X = 60; X < L; X += 190) { MobaFlux::Impact(this, St, De + D * X + FVector(0, 0, 25), D, C, K); } for (int32 i = -1; i <= 1; ++i) { MobaFlux::Foudre(this, De + LatS(D) * W * 0.45f * i + FVector(0, 0, 40), De + D * L + LatS(D) * W * 0.45f * i + FVector(0, 0, 40), C); } };
	auto Allies = [&](const FVector& P, float Rr, TFunctionRef<void(AMobaHero*)> F) { for (AMobaHero* X : G->Heroes) { if (X && !X->bDead && X->Team == Team && FVector::Dist2D(X->GetActorLocation(), P) < Rr + X->Radius()) { F(X); } } };
	auto Gerbe = [&](float L, float Ang, float K) { for (int32 k = 1; k < 5; ++k) { for (int32 j = -2; j <= 2; ++j) { const FVector D = Dir.RotateAngleAxis(j * Ang * 0.23f, Haut3); MobaFlux::Sillage(this, St, Ici + D * L * k * 0.23f, D, C, 1.1f + 0.15f * k); } } MobaFlux::Impact(this, St, Ici + Dir * L * 0.45f + FVector(0, 0, 25), Dir, C, K); };
	auto Balaye = [&](const FVector& D, float L, float W, const FMobaHit& X) { int32 Nb = 0; for (AMobaUnit* U : Bande(Ici, D, L, W)) { U->TakeHit(this, X); Nb += !U->bDead || U->IsHero(); } for (float x = 90; x < L; x += 130) { MobaFlux::Entaille(this, Ici + D * x + FVector(0, 0, 20), D, C, 1.2f + W / 160); MobaFlux::Pas(this, Ground() + D * x, 1.1f); } return Nb; };
	auto Salve = [&](FName Mod) { for (int32 i = 0; i < Ab.Count; ++i) { Trait(Ici, Dir.RotateAngleAxis(Ab.Count > 1 ? (i - (Ab.Count - 1) * 0.5f) * Ab.Angle / (Ab.Count - 1) : 0.f, Haut3), H, Ab, Mod); } Son(TEXT("S_Cast")); };
	auto Echange = [&](AMobaUnit* U) { const FVector P = U->GetActorLocation(); FVector Q; if (!Moba::ProjectToNav(this, P, Q, 300)) { return false; } U->SetActorLocation(Ici); HaltMove(); SetActorLocation(Q + FVector(0, 0, 94)); MobaFlux::Impact(this, St, Ici, Haut3, C, 1.4f); MobaFlux::Impact(this, St, P, Haut3, C, 1.4f); Moba::Sound(this, TEXT("S_Dash"), P, 0.7f); if (Order == EMobaOrder::Move) { OrderStop(); } return true; };

	switch (HeroIdx * 10 + Slot)
	{
	// ----------------------------------------------------------------- Tibalt
	case 300:
	{
		AMobaUnit* T = nullptr; float BD = 130; for (AMobaUnit* U : G->Units) { if (!IsValid(U) || U->bDead || U->IsStructure() || U->Kind == EMobaKind::Ward || (U->Team != Team && !U->CanBeTargetedBy(this))) { continue; } const float D = FVector::Dist2D(U->GetActorLocation(), Sol) - U->Radius() - (U->IsHero() ? 60 : 0); if (D < BD) { BD = D; T = U; } }
		const FVector P = T ? T->Ground() : Sol;
		for (const TWeakObjectPtr<AMobaZone>& W : TArray<TWeakObjectPtr<AMobaZone>>(Posees)) { AMobaZone* Z = W.Get(); if (!Z || Z->Code != QBombe || Z->Reste <= 0 || (FVector::Dist2D(Z->GetActorLocation(), P) > 150 && (!T || Z->Suit != T))) { continue; } Z->Code = 0; Z->Fin = nullptr; Z->Finit(); FMobaHit X = H; X.Stun = 1.3f + 0.1f * R; Eclate(Z->GetActorLocation(), Ab.Radius, X, C, true); G->ShakeCamera(P, 0.5f); break; }
		if (AMobaZone* Z = Champ(P, Ab.Radius, 2.5f, 1, nullptr, TEXT("SM_P_Bombe"), QBombe, true)) { Z->bEffets = false; Z->Suit = T; Z->Hauteur = T ? T->HeadHeight() + 10 : 30; Z->Tourne = 90; Z->Fin = [M, H, Ab](AMobaZone* X) { if (M.IsValid()) { M->Eclate(X->GetActorLocation(), Ab.Radius, H, Ab.Color, false); } }; } Son(TEXT("S_Cast")); return true;
	}
	case 301: for (int32 i : { 0, 2 }) { Cooldown[i] = FMath::Max(0.f, Cooldown[i] - 10); } Benit(this); Son(TEXT("S_Buff")); return true;
	case 302:
	{
		AMobaUnit* T = nullptr; float BD = 260; for (AMobaUnit* U : G->Units) { if (!IsValid(U) || U->bDead || U->IsStructure() || U->Kind == EMobaKind::Ward || (U->Team == Team ? !U->IsHero() : !U->CanBeTargetedBy(this))) { continue; } const float D = FVector::Dist2D(U->GetActorLocation(), Sol) - (U->IsHero() ? 120 : 0); if (D < BD) { BD = D; T = U; } }
		if (!T) { T = this; } const float K = Ab.BuffMS + 0.1f * (R - 1); if (T->Team == Team) { T->Accelere(K, Ab.BuffDur); } else { T->Ralentit(FMath::Min(0.9f, K), Ab.BuffDur); FMobaHit X = CtrlS(0); X.Damage = 1; T->TakeHit(this, X); } Benit(T); Son(TEXT("S_Buff")); return true;
	}
	case 303: if (AMobaHero* T = Cast<AMobaHero>(Vise ? Vise : this)) { T->RenaitT = Ab.BuffDur; T->RenaitPV = Soin; if (AMobaZone* Z = AMobaZone::Pose(this, T->Ground(), 95, Ab.BuffDur, C)) { Z->Suit = T; } Benit(T); Son(TEXT("S_Buff"), 0.9f); } return true;

	// ----------------------------------------------------------------- Morwenna
	case 310: for (AMobaUnit* U : Eventail(Dir, Ab.Range, Ab.Angle)) { FMobaHit X = H; X.Damage *= 1 + 1.1f * FMath::Clamp(1 - EdgeDist(U) / Ab.Range, 0.f, 1.f); U->TakeHit(this, X); } Gerbe(Ab.Range, Ab.Angle, 1.3f); Son(TEXT("S_Slash"), 0.7f); return true;
	case 311: G->Regarde(Team, Sol, 550, 3, true); return false;
	case 312: if (AMobaProjectile* P = Trait(Ici, Dir, H, Ab, ModS(TEXT("SM_P_Corbeau")))) { P->bRetour = true; const float Rt = 1.f + 0.12f * R; P->Demi = [Rt](AMobaProjectile* X) { X->Hit.Root = Rt; }; } Son(TEXT("S_Cast")); return true;
	case 313: PT[0] = Ab.BuffDur; Ouvre(3, 1, Ab.BuffDur); Benit(this); MobaFlux::Onde(this, St, Ici, Ab.Radius, C, true); Son(TEXT("S_Boom")); return true;

	// ----------------------------------------------------------------- Kaoru
	case 320:
		if (AMobaZone* Z = AMobaZone::Pose(this, Ground() + Dir * 80, 95, 3, C))
		{
			PZ[0] = Z; Ouvre(0, 1, 3); Z->Avance = [T = 0.f](AMobaZone* X, float Dt) mutable { if ((T -= Dt) <= 0) { T = 0.03f; const float A0 = X->Age * 640; for (int32 i = 0; i < 2; ++i) { const FVector D = FVector(1, 0, 0).RotateAngleAxis(A0 + i * 180, FVector::UpVector); MobaFlux::Sillage(X, X->Style, X->GetActorLocation() + D * (35 + 14 * X->Age) + FVector(0, 0, FMath::Fmod(X->Age * 260 + i * 60, 170.f)), LatS(D), X->Couleur, 1.2f + 0.3f * X->Age); } } };
			Z->Fin = [M, H, Ab, Dir](AMobaZone* X) { AMobaHero* Me = M.Get(); if (!Me) { return; } Me->PhaseT[0] = 0; const float K = FMath::Min(1.f, X->Age / 3); FMobaHit Y = H; Y.Damage *= 1 + 0.55f * K; Y.CC[ECC::Air] += 0.55f * K; FMobaAbility B = Ab; B.Range *= 1 + 0.7f * K; B.Speed *= 1 + 0.25f * K; Me->Trait(X->GetActorLocation() + FVector(0, 0, 80), Dir, Y, B); Moba::Sound(Me, TEXT("S_Dash"), X->GetActorLocation(), 0.8f); };
		}
		Son(TEXT("S_Cast")); return true;
	case 321:
		if (AMobaZone* Z = AMobaZone::Pose(this, Sol, 40, 3.5f, C))
		{
			Z->Axe = N; Z->DemiLong = 170 + 25 * R; Z->bArrete = true; Z->Avance = [N, Dir, L = Z->DemiLong, T = 0.f](AMobaZone* X, float Dt) mutable { X->SetActorLocation(X->GetActorLocation() + Dir * 40 * Dt); if ((T -= Dt) <= 0) { T = 0.03f; for (int32 i = 0; i < 3; ++i) { MobaFlux::Sillage(X, X->Style, X->GetActorLocation() + N * FMath::FRandRange(-L, L) + FVector(0, 0, FMath::FRandRange(10.f, 190.f)), N, X->Couleur, 1.4f); } } };
		}
		Son(TEXT("S_Dash")); return true;
	case 323:
	{
		FMobaHit X = CtrlS(0.35f); X.Pousse = -340; X.PousseDe = Ici; X.Damage = H.Damage * 0.15f; X.bMagic = true; for (AMobaUnit* U : G->EnemiesInRadius(Team, Ici, Ab.Radius)) { if (!U->IsStructure()) { U->TakeHit(this, X); } } MobaFlux::Prepare(this, St, Ici, Ab.Radius, C, 0.7f); Son(TEXT("S_Dash"), 0.9f);
		PlusTard(0.55f, [H, Ab, Soin](AMobaHero* Me)
		{
			if (Me->bDead) { return; } const FVector P = Me->GetActorLocation(); FMobaHit Y = H; Y.PousseDe = P; Me->Eclate(P, Ab.Radius, Y, Ab.Color, true); Me->GM()->ShakeCamera(P, 1.f);
			TWeakObjectPtr<AMobaHero> W(Me); if (AMobaZone* Z = Me->Champ(P, Ab.Radius, 3, 0.5f, nullptr)) { Z->Allie = [W, Soin](AMobaZone*, AMobaUnit* U) { if (W.IsValid() && U->IsHero()) { W->Soigne(U, Soin / 6); } }; }
		});
		return true;
	}

	// ----------------------------------------------------------------- Thessaly
	case 330: if (Vise) { MobaFlux::Foudre(this, Ici + FVector(0, 0, 50), Vise->GetActorLocation() + FVector(0, 0, 40), C); Vise->TakeHit(this, H); Chaine(Vise, H, 3, 430); Son(TEXT("S_Cast")); } return true;
	case 331: Protege(this, Bouclier, Ab.BuffDur); if (AMobaZone* Z = Champ(Ground(), 110, Ab.BuffDur, 1, nullptr)) { Z->Suit = this; } Benit(this); Son(TEXT("S_Buff")); PlusTard(Ab.BuffDur, [H, Ab](AMobaHero* X) { if (!X->bDead) { X->Eclate(X->GetActorLocation(), Ab.Radius, H, Ab.Color, true); } }); return true;
	case 332: MobaFlux::Foudre(this, Ici + FVector(0, 0, 600), Ici, C); SautEclair(Where, Ab.Range); EstompeT = IntouchT = 0.35f; MobaFlux::Prepare(this, St, GetActorLocation(), Ab.Radius, C, 0.6f); PlusTard(0.35f, [H, Ab](AMobaHero* X) { if (X->bDead) { return; } const FVector P = X->GetActorLocation(); MobaFlux::Foudre(X, P + FVector(0, 0, 800), P, Ab.Color); X->Eclate(P, Ab.Radius, H, Ab.Color, true); }); return true;
	case 333:
		if (!Vise) { return true; }
		if (AMobaZone* Z = Champ(Vise->Ground(), Ab.Radius, 5, 0.5f, [H](AMobaHero* X, AMobaUnit* U) { FMobaHit Y = H; Y.bZone = true; U->TakeHit(X, Y); MobaFlux::Foudre(X, U->GetActorLocation() + FVector(FMath::FRandRange(-80.f, 80.f), 0, 520), U->GetActorLocation(), X->Def().Accent); }, nullptr, 0, true))
		{
			Z->Avance = [V, T = 0.f](AMobaZone* X, float Dt) mutable { if (V.IsValid() && !V->bDead) { X->SetActorLocation(V->Ground()); } if ((T -= Dt) <= 0) { T = 0.05f; const FVector D = FVector(1, 0, 0).RotateAngleAxis(FMath::FRandRange(0.f, 360.f), FVector::UpVector); MobaFlux::Sillage(X, X->Style, X->GetActorLocation() + D * X->Rayon * FMath::FRandRange(0.1f, 0.7f) + FVector(0, 0, 420), LatS(D), X->Couleur * 0.4f, 2.4f); } };
		}
		Son(TEXT("S_Boom"), 0.7f); return true;

	// ----------------------------------------------------------------- Balthazar
	case 340:
	{
		int32 Nb = 0; for (const TWeakObjectPtr<AMobaPet>& W : Compagnons)
		{
			AMobaPet* E = W.Get(); if (!E || E->bDead || E->Type != EPet::Figurant || FVector::Dist2D(E->GetActorLocation(), Ici) > 1500) { continue; } E->Croise = [M, H](AMobaPet* P, AMobaUnit* U) { if (M.IsValid()) { U->TakeHit(M.Get(), H); P->Proie = U; } };
			E->VaA(Sol + FVector(60, 0, 0).RotateAngleAxis(Nb * 120.f, Haut3), Ab.Speed); ++Nb;
		}
		if (!Nb) { Rembourse(0, TEXT("Aucun figurant en scène")); } Son(TEXT("S_Dash")); return true;
	}
	case 341: while (Combien(EPet::Figurant) >= 3) { AMobaPet* O = Premier(EPet::Figurant); if (!O) { break; } Champ(O->GetActorLocation(), 170, 5, 1, nullptr, nullptr, QRideau); Compagnons.Remove(O); O->Destroy(); } AMobaPet::Invoque(this, EPet::Figurant, Sol, 20, R); Son(TEXT("S_Buff")); return true;
	case 342:
	{
		AMobaPet* B = nullptr; float BD = 1e9f; for (const TWeakObjectPtr<AMobaPet>& W : Compagnons) { if (W.IsValid() && !W->bDead && W->Type == EPet::Figurant && FVector::Dist2D(W->GetActorLocation(), Ici) < Ab.Range + 60) { const float D = FVector::Dist2D(W->GetActorLocation(), Where); if (D < BD) { BD = D; B = W.Get(); } } }
		if (!B || !Echange(B)) { Rembourse(2, TEXT("Aucun figurant à portée")); return true; } Protege(this, Bouclier, Ab.BuffDur); return true;
	}
	case 343: H.PousseDe = Ici - Dir * 400; for (int32 i = -2; i <= 2; ++i) { FMobaAbility X = Ab; X.Radius = 85; X.bPierce = true; Trait(Ici + N * i * 125, Dir, H, X); } Son(TEXT("S_Boom")); G->ShakeCamera(Ici, 0.8f); return true;

	// ----------------------------------------------------------------- Perle
	case 350:
		if (AMobaZone* Z = AMobaZone::Pose(this, Ground(), 40, 3.6f, C, ObjS(TEXT("SM_P_Perle"))))
		{
			Z->Hauteur = 60; Z->Tourne = 200; PZ[0] = Z; Ouvre(0, 1, 3.5f); Z->Avance = [Sol, T = 0.f](AMobaZone* X, float Dt) mutable { const FVector D(Sol.X - X->GetActorLocation().X, Sol.Y - X->GetActorLocation().Y, 0); if (D.Size() > 8) { FVector P = X->GetActorLocation() + D.GetClampedToMaxSize(1500 * Dt); P.Z = Moba::FloorZ(X, P); X->SetActorLocation(P); } if ((T -= Dt) <= 0) { T = 0.05f; MobaFlux::Sillage(X, X->Style, X->GetActorLocation() + FVector(0, 0, 62), D.GetSafeNormal(), X->Couleur, 1.1f); } };
		}
		Son(TEXT("S_Cast")); return true;
	case 351: Lucioles(Ici, H, Ab, 3, Ab.Radius); Accelere(Ab.BuffMS, Ab.BuffDur); Son(TEXT("S_Cast")); return true;
	case 352: H.Suite = [M, R](AMobaUnit* U) { U->Ralentit(0.35f, 1.f); TWeakObjectPtr<AMobaUnit> W(U); if (M.IsValid()) { M->PlusTard(1.f, [W, R](AMobaHero* X) { if (W.IsValid() && !W->bDead) { W->TakeHit(X, CtrlCC(ECC::Endormi, 1.5f + 0.15f * R)); MobaFlux::Onde(X, X->Style(), W->GetActorLocation(), 100, X->Def().Accent, true); } }); } }; Salve(ModS(TEXT("SM_P_BulleEau"))); return true;
	case 353: Lieux[1] = Ground(); if (AMobaZone* Z = AMobaZone::Pose(this, Ground(), 80, 1.05f, C)) { Z->Tourne = 100; } SautEclair(Where, Ab.Range); PlusTard(1, [](AMobaHero* X) { if (!X->bDead && !X->Fige()) { X->SautEclair(X->Lieux[1], 4000); } }); return true;

	// ----------------------------------------------------------------- Grimald
	case 361: TraverseT = IntouchT = EstompeT = 0.9f; for (int32 i = 0; i < 6; ++i) { MobaFlux::Pas(this, Ground() + FVector(50, 0, 0).RotateAngleAxis(i * 60.f, Haut3), 1.2f); } return false;
	case 363:
		while (Compte(QChampi) >= 10) { for (const TWeakObjectPtr<AMobaZone>& Z : Posees) { if (Z.IsValid() && Z->Code == QChampi) { Z->Code = 0; Z->Finit(); break; } } }
		if (AMobaZone* Z = Champ(Sol, Ab.Radius, 240, 1, nullptr, TEXT("SM_P_ChampiPiege"), QChampi))
		{
			Z->bCache = true; Z->bEffets = false; Z->Arme = 1.2f; Z->Avance = [T = 0.f](AMobaZone* X, float Dt) mutable { if ((T -= Dt) <= 0) { T = 1; AMobaGameMode::Get(X)->Regarde(X->Team, X->GetActorLocation(), 330, 1.1f, false); } };
			Z->Piege = [M, H](AMobaZone* X, AMobaUnit*)
			{
				AMobaHero* Me = M.Get(); if (!Me) { return true; } const FVector P = X->GetActorLocation(); for (AMobaUnit* U : Me->GM()->EnemiesInRadius(Me->Team, P, 320)) { if (U->IsStructure()) { continue; } FMobaHit Y = H; const float D = Y.Damage; Y.Damage *= 0.2f; Y.SlowDur = 4; U->TakeHit(Me, Y); U->BruleId(Me, QChampi, D * 0.8f, 4, false); U->VuT = FMath::Max(U->VuT, 4.f); }
				MobaFlux::Onde(X, X->Style, P, 320, X->Couleur, true); Moba::Sound(X, TEXT("S_Boom"), P, 0.6f); return true;
			};
		}
		Son(TEXT("S_Impact"), 0.4f); return true;

	// ----------------------------------------------------------------- Vauquelin
	case 370: Petard37(Ground() + Dir * 40, Dir, FMath::Clamp((float)Off.Size2D(), 230.f, Ab.Range), 3, H); Son(TEXT("S_Cast")); return true;
	case 371:
		Lance(Ground(), Sol, 0.35f, 160, TEXT("SM_P_Petard"), 1.4f, [H, Ab](AMobaHero* X, const FVector& P)
		{
			MobaFlux::Prepare(X, X->Style(), P, Ab.Radius, Ab.Color, 0.6f); X->Champ(P, Ab.Radius, 0.55f, 1, nullptr, TEXT("SM_P_Petard"), 0, true); X->PlusTard(0.55f, [H, Ab, P](AMobaHero* Y)
			{
				FMobaHit Q = H; Q.PousseDe = P; Y->Eclate(P, Ab.Radius, Q, Ab.Color, true); Y->GM()->ShakeCamera(P, 0.5f);
				if (!Y->bDead && FVector::Dist2D(Y->GetActorLocation(), P) < Ab.Radius + 20) { FVector D = (Y->GetActorLocation() - P).GetSafeNormal2D(); if (D.IsNearlyZero()) { D = -Y->GetActorForwardVector(); } Y->Projette(Y->Ground() + D * 420, 1400); }
			});
		}); return true;
	case 372:
		for (int32 i = 0; i < 9; ++i)
		{
			const FVector P = i == 0 ? Sol : Sol + FVector(i < 4 ? 130.f : 255.f, 0, 0).RotateAngleAxis((i < 4 ? i * 120.f : i * 72.f) + 20, Haut3); if (AMobaZone* Z = Champ(P, 55, 10, 1, nullptr, TEXT("SM_P_Petard"), QMine)) { Z->Arme = 0.3f + 0.03f * i; Z->bEffets = false; Z->Piege = [M, H](AMobaZone* X, AMobaUnit* U) { if (!M.IsValid()) { return true; } U->TakeHit(M.Get(), H); MobaFlux::Onde(X, X->Style, X->GetActorLocation(), 90, X->Couleur, true); Moba::Sound(X, TEXT("S_Impact"), X->GetActorLocation(), 0.4f); X->Code = 0; return true; }; }
			MobaFlux::Impact(this, St, P + FVector(0, 0, 20), Haut3, C, 0.5f);
		}
		Son(TEXT("S_Cast")); return true;
	case 373: MobaFlux::Colonne(this, Ici, 40, 900, C, 0.7f); return false;

	// ----------------------------------------------------------------- Anouk
	case 380: if (AMobaProjectile* P = Trait(Ici, Dir, H, Ab)) { P->bRetour = true; const float S = 0.9f + 0.1f * R; P->Demi = [S](AMobaProjectile* X) { X->Hit.Stun = S; }; } Son(TEXT("S_Cast")); return true;
	case 381: Rempart(Sol, N, 200 + 35 * R, 5, TEXT("SM_P_MurGlace"), false); for (int32 i = -3; i <= 3; ++i) { MobaFlux::Impact(this, St, Sol + N * i * 70 + FVector(0, 0, 40), Haut3, C, 1.f); } Son(TEXT("S_Impact"), 0.9f); return true;
	case 383:
	{
		H.Damage *= 0.55f; H.bZone = true; if (AMobaZone* Z = Champ(Sol, Ab.Radius * 0.5f, 7, 0.5f, [H](AMobaHero* X, AMobaUnit* U) { U->TakeHit(X, H); }, nullptr, 0, true))
		{
			const float Rf = Ab.Radius, Tr0 = Z->Trait->GetRelativeScale3D().X; Z->Avance = [Rf, Tr0, T = 0.f](AMobaZone* X, float Dt) mutable
			{
				const float K = 0.5f + 0.5f * FMath::Clamp(X->Age / 2.5f, 0.f, 1.f); X->Rayon = Rf * K; X->Trait->SetRelativeScale3D(FVector(Tr0 * K * 2, Tr0 * K * 2, 1)); if ((T -= Dt) <= 0) { T = 0.03f; const FVector D = FVector(1, 0, 0).RotateAngleAxis(FMath::FRandRange(0.f, 360.f), FVector::UpVector); MobaFlux::Sillage(X, X->Style, X->GetActorLocation() + D * X->Rayon * FMath::FRandRange(0.1f, 1.f) + FVector(0, 0, FMath::FRandRange(10.f, 210.f)), LatS(D) - FVector(0, 0, 0.4f), X->Couleur, 1.5f); }
			};
		}
		Son(TEXT("S_Dash"), 0.8f); return true;
	}

	// ----------------------------------------------------------------- Zephyrine
	case 390:
		if (AMobaPet* E = Pantin())
		{
			E->Croise = [M, H](AMobaPet*, AMobaUnit* U) { if (M.IsValid()) { U->TakeHit(M.Get(), H); } }; E->VaA(Sol, Ab.Speed);
			E->Arrive = [M, H, Ab](AMobaPet* P) { AMobaHero* X = M.Get(); if (!X) { return; } for (AMobaUnit* U : X->GM()->EnemiesInRadius(X->Team, P->GetActorLocation(), Ab.Radius)) { if (!U->IsStructure() && !P->Deja.Contains(U)) { U->TakeHit(X, H); } } MobaFlux::Onde(X, X->Style(), P->GetActorLocation(), Ab.Radius, Ab.Color); P->Croise = nullptr; }; Ouvre(0, 1, 4);
		}
		Son(TEXT("S_Dash")); return true;
	case 391:
		if (AMobaPet* E = Pantin())
		{
			H.bZone = true; const float Ms = Ab.BuffMS; if (AMobaZone* Z = Champ(E->GetActorLocation(), Ab.Radius, Ab.BuffDur, 0.5f, [H](AMobaHero* X, AMobaUnit* U) { U->TakeHit(X, H); }, nullptr, 0, true)) { Z->Suit = E; Z->Allie = [Ms](AMobaZone*, AMobaUnit* U) { if (U->IsHero()) { U->Accelere(Ms, 0.8f); } }; TWeakObjectPtr<AMobaPet> W(E); Z->Avance = [W, T = 0.f](AMobaZone* X, float Dt) mutable { if (W.IsValid()) { W->AddActorWorldRotation(FRotator(0, 900 * Dt, 0)); } if ((T -= Dt) <= 0) { T = 0.05f; const FVector D = FVector(1, 0, 0).RotateAngleAxis(X->Age * 900, FVector::UpVector); MobaFlux::Entaille(X, X->GetActorLocation() + D * 170 + FVector(0, 0, 60), LatS(D), X->Couleur, 1.1f); } }; }
		}
		Son(TEXT("S_Slash")); return true;
	case 392:
		if (AMobaPet* E = Pantin())
		{
			TWeakObjectPtr<AMobaUnit> W(Vise ? Vise : this); const float B = Bouclier, Du = Ab.BuffDur; E->Croise = nullptr; E->VaA((W.Get())->Ground() - W->GetActorForwardVector() * 70, Ab.Speed); E->Arrive = [M, W, B, Du](AMobaPet* P) { if (M.IsValid() && W.IsValid()) { M->Protege(W.Get(), B, Du); MobaFlux::Onde(P, P->StyleTir(), W->GetActorLocation(), 130, M->Def().Accent, true); } };
		}
		Son(TEXT("S_Buff")); return true;
	case 393:
		if (AMobaPet* E = Pantin())
		{
			TWeakObjectPtr<AMobaPet> W(E); const FVector P = E->GetActorLocation(); for (AMobaUnit* U : G->EnemiesInRadius(Team, P, Ab.Radius)) { if (U->IsStructure()) { continue; } U->Ralentit(Ab.SlowPct, Ab.SlowDur); U->Marquer(this, QChaine, 1.2f); MobaFlux::Foudre(this, P + FVector(0, 0, 60), U->GetActorLocation() + FVector(0, 0, 40), C); } MobaFlux::Prepare(this, St, P, Ab.Radius, C, 0.9f); Son(TEXT("S_Cast"), 0.8f);
			PlusTard(1, [W, H, Ab](AMobaHero* X)
			{
				if (!W.IsValid()) { return; } const FVector Q = W->GetActorLocation(); TArray<AMobaUnit*> L; FVector Mi = FVector::ZeroVector; for (AMobaUnit* U : X->GM()->EnemiesInRadius(X->Team, Q, Ab.Radius * 1.5f)) { if (!U->IsStructure() && U->Marque(X, QChaine) > 0) { L.Add(U); Mi += U->GetActorLocation(); } } if (L.Num()) { Mi /= L.Num(); }
				for (AMobaUnit* U : L) { MobaFlux::Foudre(X, Q + FVector(0, 0, 60), U->GetActorLocation() + FVector(0, 0, 40), Ab.Color); U->Projette(Mi, 1300); U->TakeHit(X, H); } W->Frappe(L.Num() ? L[0] : nullptr); MobaFlux::Onde(X, X->Style(), Mi.IsZero() ? Q : Mi, 220, Ab.Color, true); Moba::Sound(X, TEXT("S_Boom"), Q, 0.9f); X->GM()->ShakeCamera(Q, 1.f);
			});
		}
		return true;

	// ----------------------------------------------------------------- Nefret
	case 400:
	{
		bool bUse = false; for (const TWeakObjectPtr<AMobaZone>& Z : Posees) { bUse |= Z.IsValid() && Z->Code == QUse && FVector::Dist2D(Z->GetActorLocation(), Ici) < 330; }
		if (bUse) { H.Damage *= 2; Trait(Ici, Dir, H, Ab); } else { for (int32 i = 0; i < 5; ++i) { PlusTard(0.02f + 0.22f * i, [H, Ab, Dir](AMobaHero* X) { if (!X->bDead && !X->Fige()) { X->Trait(X->GetActorLocation(), Dir, H, Ab); Moba::Sound(X, TEXT("S_Cast"), X->GetActorLocation(), 0.4f); } }); } if (AMobaZone* Z = Champ(Ground(), 330, 20, 1, nullptr, nullptr, QUse)) { Z->bEffets = false; } } Son(TEXT("S_Cast")); return true;
	}
	case 401: H.PousseDe = Ici; if (Off.Size2D() < Ab.Range * 0.45f) { H.Pousse = -H.Pousse; } return false;
	case 402:
	{
		FMobaHit X = H; X.Damage *= 0.4f; X.Stun = 0; Champ(Sol, Ab.Radius, 5, 0.2f, [H, X](AMobaHero* Me, AMobaUnit* U)
		{
			U->Ralentit(H.SlowPct, 0.5f); if (U->EnDash() || U->CCt[ECC::Air] > 0) { if (U->Marque(Me, QMine) <= 0) { U->Marquer(Me, QMine, 2); U->Marquer(Me, QUse, 5); U->TakeHit(Me, H); MobaFlux::Onde(Me, Me->Style(), U->GetActorLocation(), 130, Me->Def().Accent, true); Moba::Sound(Me, TEXT("S_Boom"), U->GetActorLocation(), 0.4f); } } else if (U->Marque(Me, QUse) <= 0) { U->Marquer(Me, QUse, 5); U->TakeHit(Me, X); }
		}, nullptr, 0, true); for (int32 i = 0; i < 8; ++i) { MobaFlux::Pas(this, Sol + FVector(FMath::FRandRange(40.f, Ab.Radius), 0, 0).RotateAngleAxis(i * 45.f, Haut3), 1.6f); } Son(TEXT("S_Impact")); return true;
	}
	case 403:
	{
		FVector F; float L = 0; for (float X = 200; X <= Ab.Range; X += 200) { if (Moba::ProjectToNav(this, Ground() + Dir * X, F, 220)) { L = X; } } if (L < 400) { L = 400; }
		for (float X = 0; X < L; X += 400) { PlusTard(0.02f + X / 1500, [P = Ground() + Dir * (X + 200), Dir](AMobaHero* Me) { Me->Rempart(P, Dir, 200, 6, TEXT("SM_P_MurSable"), false); for (int32 i = -2; i <= 2; ++i) { MobaFlux::Pas(Me, P + Dir * i * 80, 2.2f); } }); }
		if (RootT <= 0) { TraverseT = L / 1300 + 0.3f; Fonce(Ground() + Dir * L + N * 90, L + 150, 1300, Ab, nullptr); } Son(TEXT("S_Boom"), 0.9f); G->ShakeCamera(Ici, 1.f); return true;
	}

	// ----------------------------------------------------------------- Ombeline
	case 411: Lieux[1] = Ground(); Ouvre(1, 1, 4); if (AMobaZone* Z = AMobaZone::Pose(this, Ground(), 75, 4, C)) { PZ[0] = Z; } return false;
	case 412: H.Suite = [M, H](AMobaUnit* U) { if (M.IsValid()) { M->Lien(U, 1.5f, 620, [H](AMobaHero* X, AMobaUnit* Q) { FMobaHit Y = H; Y.Suite = nullptr; Y.Root = 1.3f + 0.1f * X->Rank[2]; Q->TakeHit(X, Y); MobaFlux::Onde(X, X->Style(), Q->GetActorLocation(), 110, X->Def().Accent, true); }); } }; return false;
	case 413:
	{
		if (Vole < 0 || PhaseT[3] <= 0)
		{
			AMobaHero* T = Cast<AMobaHero>(Vise); if (!T || T->HeroIdx == HeroIdx) { Rembourse(3, TEXT("Visez un champion ennemi")); return true; }
			Vole = T->HeroIdx; Ouvre(3, 1, 30); MobaFlux::Foudre(this, T->GetActorLocation() + FVector(0, 0, 60), Ici + FVector(0, 0, 60), C); Benit(this); Son(TEXT("S_Buff"), 0.9f); if (FMobaPour Pr(this); bPlayer) { G->AddFloatingText(this, T->Def().Abilities[3].Name, C, 1.2f); } return true;
		}
		// Le sort vole suit les regles communes ; ses ratios d'attaque comptent en puissance.
		H.Damage = Ab.Damage + Ab.DamagePerLevel * (R - 1) + (Ab.APRatio + 0.5f * Ab.ADRatio + 0.7f * Ab.BADRatio) * AP; H.bMagic = true; if (H.Damage < 60) { H.Damage = 120 + 90 * (R - 1) + 0.7f * AP; }
		if (Ab.Type == EMobaCast::Line && Ab.Speed <= 0) { Balaye(Dir, FMath::Max(400.f, Ab.Range), FMath::Max(100.f, Ab.Radius), H); Son(TEXT("S_Boom")); return true; }
		if (Ab.Type == EMobaCast::Buff || Ab.Type == EMobaCast::Nova || Ab.Type == EMobaCast::Blink || (Ab.Type == EMobaCast::Dash && Ab.Radius < 80)) { if (Ab.BuffMS > 0) { Accelere(Ab.BuffMS, FMath::Max(2.f, Ab.BuffDur)); } if (Ab.Type == EMobaCast::Blink || Ab.Type == EMobaCast::Dash) { SautEclair(Where, Ab.Range); } Eclate(GetActorLocation(), FMath::Clamp(Ab.Radius, 330.f, 600.f), H, C, true); G->ShakeCamera(Ici, 1.f); return true; }
		return false;
	}

	// ----------------------------------------------------------------- Ferreol
	case 420: if (AMobaProjectile* P = Trait(Ici, Dir, H, Ab)) { P->Touche = [](AMobaProjectile* X, AMobaUnit*) { if (X->Touches() == 1) { X->Hit.Damage *= 0.65f; } }; } Son(TEXT("S_Boom"), 0.6f); MobaFlux::Depart(this, St, MuzzleLocation(), Dir, C); return true;
	case 421:
		while (Compte(QRail) >= 5) { for (const TWeakObjectPtr<AMobaZone>& Z : Posees) { if (Z.IsValid() && Z->Code == QRail) { Z->Code = 0; Z->Finit(); break; } } }
		if (AMobaZone* Z = Champ(Sol, Ab.Radius, 60, 1, nullptr, TEXT("SM_P_PiegeRail"), QRail)) { Z->bEffets = false; Z->Arme = 0.8f; Z->Piege = [M, H](AMobaZone* X, AMobaUnit* U) { if (!U->IsHero() || !M.IsValid()) { return false; } U->TakeHit(M.Get(), H); U->Marquer(M.Get(), QPris, 4, 1, 1); U->VuT = FMath::Max(U->VuT, 3.f); MobaFlux::Impact(X, X->Style, X->GetActorLocation() + FVector(0, 0, 20), FVector(0, 0, 1), X->Couleur, 1.3f); Moba::Sound(X, TEXT("S_Slash"), X->GetActorLocation(), 0.8f); return true; }; } Son(TEXT("S_Impact"), 0.4f); return true;
	case 422: H.Suite = [M](AMobaUnit* U) { if (M.IsValid()) { U->Marquer(M.Get(), QPris, 4, 1, 1); } }; Trait(Ici, Dir, H, Ab); if (RootT <= 0) { Fonce(Ici - Dir * 400, 400, 1400, Ab, nullptr); } Son(TEXT("S_Cast")); return true;
	case 423: if (Vise) { Vise->VuT = FMath::Max(Vise->VuT, 1.5f); if (AMobaProjectile* P = Fleche(MuzzleLocation(), Vise, H, Ab.Speed, NAME_None, 1.8f)) { P->Speed = Ab.Speed; } MobaFlux::Depart(this, St, MuzzleLocation(), Dir, C); Son(TEXT("S_Boom"), 0.9f); G->ShakeCamera(Ici, 0.7f); } return true;

	// ----------------------------------------------------------------- Calixte
	case 430: if (PN[0] < 4) { Rembourse(0, TEXT("Attaquez pour vous concentrer")); return true; } PN[0] = 0; PT[1] = Ab.BuffDur; Cadence(Ab.BuffAS + 0.07f * (R - 1), Ab.BuffDur); Benit(this); Son(TEXT("S_Buff")); return true;
	case 431: Salve(ModS(TEXT("SM_P_FlecheVerre"))); return true;
	case 432:
	{
		const FVector D0 = Dir; if (AMobaZone* Z = AMobaZone::Pose(this, Ground(), 40, 30, C, ObjS(TEXT("SM_P_OiseauVerre")), 1, Dir.Rotation().Yaw)) { Z->Hauteur = 260; Z->Avance = [Sol, D0, V0 = Ab.Speed, T = 0.f, T2 = 0.f](AMobaZone* X, float Dt) mutable { const FVector D(Sol.X - X->GetActorLocation().X, Sol.Y - X->GetActorLocation().Y, 0); if (D.Size() < 20) { AMobaGameMode::Get(X)->Regarde(X->Team, X->GetActorLocation(), 950, 5, false); X->Finit(); return; } FVector P = X->GetActorLocation() + D.GetClampedToMaxSize(V0 * Dt); P.Z = Moba::FloorZ(X, P); X->SetActorLocation(P); if ((T -= Dt) <= 0) { T = 0.25f; AMobaGameMode::Get(X)->Regarde(X->Team, P, 700, 1.2f, false); } if ((T2 -= Dt) <= 0) { T2 = 0.05f; MobaFlux::Sillage(X, X->Style, P + FVector(0, 0, 260), D0, X->Couleur, 0.9f); } }; } Son(TEXT("S_Cast")); return true;
	}
	case 433: if (AMobaProjectile* P = Trait(Ici, Dir, H, Ab)) { H.Stun = 1; P->Avance = [De = Ici](AMobaProjectile* X, float) { X->Hit.Stun = 1 + 2.5f * FMath::Clamp((float)FVector::Dist2D(De, X->GetActorLocation()) / 5000, 0.f, 1.f); }; } Son(TEXT("S_Boom"), 0.9f); return true;

	// ----------------------------------------------------------------- Rhodia
	case 440: Allume[0] = !Allume[0]; bStats = true; MobaFlux::Impact(this, St, MuzzleLocation(), Haut3, C, 1.f); Son(TEXT("S_Impact"), 0.5f); return true;
	case 441: PT[3] = 2.5f; PN[4] = 0; Lieux[0] = Dir; return true;
	case 442: for (int32 i = 0; i < 3; ++i) { const FVector P = Sol + FVector(120, 0, 0).RotateAngleAxis(Dir.Rotation().Yaw + i * 120.f, Haut3); if (AMobaZone* Z = Champ(P, 70, 5, 1, nullptr, TEXT("SM_P_PinceOurs"), QPince)) { Z->bEffets = false; Z->Arme = 0.5f + 0.08f * i; Z->Piege = [M, H](AMobaZone* X, AMobaUnit* U) { if (!M.IsValid()) { return true; } U->TakeHit(M.Get(), H); MobaFlux::Onde(X, X->Style, X->GetActorLocation(), 100, X->Couleur, true); Moba::Sound(X, TEXT("S_Slash"), X->GetActorLocation(), 0.6f); return true; }; } MobaFlux::Pas(this, P, 1.2f); } Son(TEXT("S_Impact")); return true;
	case 443: H.Suite = [M, Sol](AMobaUnit* U) { if (M.IsValid() && U->IsHero() && U->HP > 0 && PvS(U) < 0.2f && FVector::Dist2D(U->GetActorLocation(), Sol) < 190) { M->FrappePlus(U, U->HP + U->Shield + 10, false, true); } }; MobaFlux::Colonne(this, Ici, 40, 900, C, 0.7f); G->ShakeCamera(Ici, 0.7f); return false;

	// ----------------------------------------------------------------- Tomoe
	case 450: for (int32 s = -1; s <= 1; s += 2) { PlusTard(s < 0 ? 0.01f : 0.1f, [H, Ab, Dir, s](AMobaHero* X) { FMobaHit Y = H; if (s > 0) { Y.Damage *= 0.6f; } if (AMobaProjectile* P = X->Trait(X->GetActorLocation() + LatS(Dir) * s * 32, Dir, Y, Ab, ModS(TEXT("SM_P_EventailLame")))) { P->Tourne = 900; TWeakObjectPtr<AMobaHero> W(X); P->Fin = [W](AMobaProjectile* Q) { if (W.IsValid()) { W->Lame45(Q->GetActorLocation()); } }; } }); } Son(TEXT("S_Slash")); return true;
	case 451: PT[1] = Ab.BuffDur; Cadence(Ab.BuffAS + 0.05f * (R - 1), Ab.BuffDur); Benit(this); Son(TEXT("S_Buff")); return true;
	case 452:
	{
		TSharedPtr<TMap<uint32, int32>> Nb = MakeShared<TMap<uint32, int32>>(); int32 K = 0;
		for (const TWeakObjectPtr<AMobaZone>& Z : TArray<TWeakObjectPtr<AMobaZone>>(Posees)) { if (!Z.IsValid() || Z->Code != QLame || Z->Reste <= 0) { continue; } ++K; const FVector P = Z->GetActorLocation() + FVector(0, 0, 80), D = (Ici - P).GetSafeNormal2D(); FMobaAbility X = Ab; X.Range = FMath::Max(80.f, (float)FVector::Dist2D(Ici, P)); X.Radius = 50; X.Speed = 2600; X.bPierce = true; if (AMobaProjectile* T = Trait(P, D, H, X, ModS(TEXT("SM_P_EventailLame")))) { T->Tourne = 1100; T->Touche = [M, Nb](AMobaProjectile*, AMobaUnit* U) { if (++Nb->FindOrAdd(U->GetUniqueID()) == 3 && M.IsValid() && !U->bDead) { U->TakeHit(M.Get(), CtrlS(0, 1.2f)); MobaFlux::Onde(M.Get(), M->Style(), U->GetActorLocation(), 100, M->Def().Accent, true); } }; } }
		Enleve(QLame); if (!K) { Rembourse(2, TEXT("Aucune lame au sol")); } Son(TEXT("S_Slash"), 0.8f); return true;
	}
	case 453:
		IntouchT = 1; Haut = 0; MobaFlux::Impact(this, St, Ici, Haut3, C, 1.4f); if (AMobaZone* Z = AMobaZone::Pose(this, Ground(), 80, 1, C)) { Z->Suit = this; } Son(TEXT("S_Dash"));
		PlusTard(0.4f, [H, Ab, Dir](AMobaHero* X)
		{
			if (X->bDead) { return; } X->FaceTo(X->GetActorLocation() + Dir * 100, 0); X->PlayAttackAnim(0.4f); for (AMobaUnit* U : X->Eventail(Dir, Ab.Range, Ab.Angle)) { U->TakeHit(X, H); }
			for (int32 j = -3; j <= 3; ++j) { const FVector D = Dir.RotateAngleAxis(j * Ab.Angle * 0.155f, FVector::UpVector); X->Lame45(X->GetActorLocation() + D * Ab.Range * 0.86f); for (int32 k = 1; k < 5; ++k) { MobaFlux::Entaille(X, X->GetActorLocation() + D * Ab.Range * k * 0.2f + FVector(0, 0, 30), D, Ab.Color, 1.2f); } } Moba::Sound(X, TEXT("S_Slash"), X->GetActorLocation(), 0.9f); X->GM()->ShakeCamera(X->GetActorLocation(), 0.6f);
		}); return true;

	// ----------------------------------------------------------------- Basile
	case 460:
	{
		int32 K = 0; for (AMobaUnit* U : G->EnemiesInRadius(Team, Ici, 1300))
		{
			const float Nb = U->Marque(this, QPiquant); if (Nb <= 0) { continue; } ++K; U->Demarquer(this, QPiquant); FMobaHit X = H; X.Damage *= 0.6f + 0.55f * Nb; const FVector P = U->GetActorLocation(); U->TakeHit(this, X); X.Damage *= 0.35f; for (AMobaUnit* W : G->EnemiesInRadius(Team, P, 240)) { if (W != U && !W->IsStructure()) { W->TakeHit(this, X); } } MobaFlux::Onde(this, St, P, 100 + 16 * Nb, C, Nb >= 5);
		}
		if (!K) { Rembourse(0, TEXT("Aucun piquant planté")); } Son(TEXT("S_Boom"), 0.5f); return true;
	}
	case 461: PT[1] = Ab.BuffDur; bStats = true; return false;
	case 462: H.bZone = true; Champ(Sol, Ab.Radius, 4, 0.5f, [H](AMobaHero* X, AMobaUnit* U) { U->TakeHit(X, H); }, nullptr, 0, true); for (int32 i = 0; i < 9; ++i) { if (AMobaZone* Z = AMobaZone::Pose(this, Sol + FVector(i ? FMath::FRandRange(80.f, Ab.Radius * 0.9f) : 0.f, 0, 0).RotateAngleAxis(i * 45.f, Haut3), 40, 4, C, ObjS(TEXT("SM_P_Piquant")), 1.4f, i * 40.f)) { Z->Modele->SetRelativeRotation(FRotator(80, 0, 0)); } } Son(TEXT("S_Impact")); return true;
	case 463: PT[2] = Ab.BuffDur; Ouvre(3, 1, Ab.BuffDur); OrderStop(); AttackCD = 0; Benit(this); MobaFlux::Onde(this, St, Ici, 160, C, true); Son(TEXT("S_Boom")); return true;

	// ----------------------------------------------------------------- Vesna
	case 470: { const FVector D = Vise ? VersS(this, Vise) : Dir; for (AMobaUnit* U : Bande(Ici, D, 950, Ab.Radius)) { U->TakeHit(this, H); } Rayon(Ici, D, 950, Ab.Radius, 1.1f); Son(TEXT("S_Cast"), 0.8f); return true; }
	case 471: H.Suite = [M](AMobaUnit* U) { if (M.IsValid()) { U->Marquer(M.Get(), QCroix, 4, 1, 1); const FVector P = U->GetActorLocation() + FVector(0, 0, 35); for (int32 i = 0; i < 4; ++i) { MobaFlux::Entaille(M.Get(), P, FVector(1, 0, 0).RotateAngleAxis(45 + i * 90.f, FVector::UpVector), M->Def().Accent, 1.5f); } } }; return false;
	case 472: case 682: Fonce(Where, Ab.Range, Ab.Speed, Ab, nullptr); return true;
	case 473: PT[1] = 3; PN[1] = 0; PN[2] = 14; Lieux[0] = Dir; Ouvre(3, 1, 3); Son(TEXT("S_Boom"), 0.5f); return true;

	// ----------------------------------------------------------------- Kwame
	case 480:
	{
		TSharedPtr<float> Sac = MakeShared<float>(1.f); FMobaAbility X = Ab; H.Suite = [M, Sac](AMobaUnit* U) { if (!M.IsValid()) { return; } const float Nb = FMath::Max(*Sac, U->Marque(M.Get(), QJavelot) + 1); *Sac = Nb; if (U->HP > 0) { U->Demarquer(M.Get(), QJavelot); U->Marquer(M.Get(), QJavelot, 5, Nb); } }; Trait(Ici, Dir, H, X, ModS(TEXT("SM_P_JavelotFer"))); Son(TEXT("S_Cast"), 0.8f); return true;
	}
	case 481:
	{
		AMobaUnit* T = Vise; if (!T || T == this) { T = nullptr; float BD = Ab.Range; for (AMobaHero* X : G->Heroes) { if (X && X != this && !X->bDead && X->Team == Team && EdgeDist(X) < BD) { BD = EdgeDist(X); T = X; } } } if (!T) { Rembourse(1, TEXT("Aucun allié à portée")); return true; }
		PU[0] = T; MobaFlux::Foudre(this, Ici + FVector(0, 0, 60), T->GetActorLocation() + FVector(0, 0, 60), C); Benit(T); Son(TEXT("S_Buff")); return true;
	}
	case 482:
	{
		int32 K = 0; bool bMort = false; for (AMobaUnit* U : G->EnemiesInRadius(Team, Ici, Ab.Radius)) { const float Nb = U->Marque(this, QJavelot); if (Nb <= 0) { continue; } ++K; U->Demarquer(this, QJavelot); FMobaHit X = H; X.Damage *= 1 + 0.38f * (Nb - 1); const FVector P = U->GetActorLocation(); U->TakeHit(this, X); bMort |= U->bDead; MobaFlux::Foudre(this, P + FVector(0, 0, 40), Ici + FVector(0, 0, 40), C); MobaFlux::Impact(this, St, P + FVector(0, 0, 30), VersS(U, this), C, 0.9f + 0.1f * FMath::Min(10.f, Nb)); }
		if (!K) { Rembourse(2, TEXT("Aucun javelot planté")); } else if (bMort) { Cooldown[2] = 0.3f; Mana = FMath::Min(Stats.Mana, Mana + Ab.Mana); } Son(TEXT("S_Slash"), 0.8f); return true;
	}
	case 483:
	{
		AMobaUnit* T = PU[0].Get(); if (!T || T->bDead || FVector::Dist2D(T->GetActorLocation(), Ici) > Ab.Range + 100) { Rembourse(3, TEXT("Votre allié lié est trop loin")); return true; } T->Purifie(true); T->IntouchT = 1.7f; T->DashTo(Ground() + Dir * 60, 2300, nullptr); MobaFlux::Foudre(this, Ici + FVector(0, 0, 60), T->GetActorLocation() + FVector(0, 0, 60), C); Son(TEXT("S_Dash"), 0.9f); TWeakObjectPtr<AMobaUnit> W(T);
		PlusTard(0.85f, [W, H, Ab, Dir](AMobaHero* X) { AMobaUnit* U = W.Get(); if (!U || U->bDead) { return; } FVector P; if (!Moba::ProjectToNav(X, X->Ground() + Dir * 950, P, 600)) { P = X->Ground(); } TWeakObjectPtr<AMobaHero> Me(X); U->DashTo(P, 1700, [W, Me, H, Ab]() { if (W.IsValid() && Me.IsValid() && Me->GM()) { W->IntouchT = 0; Me->Eclate(W->GetActorLocation(), Ab.Radius, H, Ab.Color, true); Me->GM()->ShakeCamera(W->GetActorLocation(), 0.8f); } }); Moba::Sound(X, TEXT("S_Boom"), X->GetActorLocation(), 0.7f); }); return true;
	}

	// ----------------------------------------------------------------- Lazare
	case 490:
		if (PN[0] == 1) { H.Damage *= 0.75f; H.Suite = [M](AMobaUnit* U) { if (M.IsValid()) { M->Heal(M->Par(10, 32) + 0.08f * M->Bonus.AD, false); } }; TArray<AMobaUnit*> L; for (int32 i = 0; i < 5; ++i) { AMobaUnit* U = Proche(Ici, 680, false, &L); if (!U) { break; } L.Add(U); Fleche(Ici + FVector(0, 0, 40), U, H, 1700, NAME_None, 1.f); } if (!L.Num()) { Rembourse(0, TEXT("Personne à portée")); } }
		else if (PN[0] == 2) { int32 K = 0; H.Root = 1.3f; for (AMobaUnit* U : G->EnemiesInRadius(Team, Ici, 1800)) { if (U->Marque(this, QLune) > 0) { ++K; U->Demarquer(this, QLune); U->TakeHit(this, H); MobaFlux::Onde(this, St, U->GetActorLocation(), 110, C, true); } } if (!K) { Rembourse(0, TEXT("Touchez d'abord avec la lune")); } }
		else { FMobaAbility X = Ab; X.bPierce = true; Trait(Ici, Dir, H, X); Rayon(Ici, Dir, 260, 30, 0.5f); } Son(TEXT("S_Boom"), 0.6f); return true;
	case 491: { PN[0] = FMath::Fmod(PN[0] + 1, 3.f); PN[1] = 40; bStats = true; if (FMobaPour Pr(this); bPlayer) { static const TCHAR* Nm[3] = { TEXT("Canon d'os"), TEXT("Canon de sang"), TEXT("Canon de lune") }; G->AddFloatingText(this, Nm[(int32)PN[0]], C, 1.1f); } return false; }
	case 492: { const float T = FMath::Min((float)Off.Size2D(), Ab.Range) / Ab.Speed + 0.12f; IntouchT = EstompeT = T; if (AMobaZone* Z = AMobaZone::Pose(this, Ground(), 40, T, C, ObjS(TEXT("SM_P_Cercueil")), 1, Dir.Rotation().Yaw)) { Z->Suit = this; } Fonce(Where, Ab.Range, Ab.Speed, Ab, [C](AMobaHero* X) { MobaFlux::Onde(X, X->Style(), X->GetActorLocation(), 120, C, true); }); return true; }
	case 493:
		if (AMobaProjectile* P = Trait(Ici, Dir, H, Ab))
		{
			P->bHerosSeul = true; const int32 Ca = (int32)PN[0]; P->Touche = [M, H, Ca](AMobaProjectile* X, AMobaUnit* T)
			{
				AMobaHero* Me = M.Get(); if (!Me) { return; } const FVector Q = T->GetActorLocation(); for (AMobaUnit* U : Me->GM()->EnemiesInRadius(Me->Team, Q, 400)) { if (U->IsStructure()) { continue; } FMobaHit Y = H; Y.Damage *= U == T ? (Ca == 0 ? 0.35f : 0.01f) : (Ca == 0 ? 1.f : 0.65f); if (Ca == 2) { Y.Root = 1.3f; } U->TakeHit(Me, Y); if (Ca == 1) { Me->Heal((U->IsHero() ? 60 : 15) + 0.2f * Me->Bonus.AD); } } MobaFlux::Onde(Me, Me->Style(), Q, 400, Me->Def().Accent, true); Me->GM()->ShakeCamera(Q, 0.8f);
			};
		}
		Son(TEXT("S_Boom"), 0.8f); return true;

	// ----------------------------------------------------------------- Pepin
	case 500: Cadence(Ab.BuffAS + 0.08f * (R - 1), Ab.BuffDur); Benit(this); Son(TEXT("S_Buff")); return true;
	case 502:
		if (!Vise) { return true; } if (PZ[0].IsValid()) { PZ[0]->Finit(); } PU[0] = Vise; PT[0] = 4; PN[0] = 0;
		if (AMobaZone* Z = AMobaZone::Pose(this, Vise->Ground(), 90, 4, C, ObjS(TEXT("SM_P_Bille")), 2.2f)) { Z->bEffets = false; Z->Suit = Vise; Z->Hauteur = Vise->HeadHeight() + 5; Z->Tourne = 220; PZ[0] = Z; Z->Fin = [M, H, Ab, V](AMobaZone* X) { AMobaHero* Me = M.Get(); if (!Me) { return; } if (Me->PU[0] == V) { Me->PT[0] = 0; Me->PU[0] = nullptr; } FMobaHit Y = H; Y.Damage *= 1 + 0.35f * FMath::Min(4.f, Me->PN[0]); Me->Eclate(X->GetActorLocation(), Ab.Radius, Y, Ab.Color, true); if (Me->PN[0] >= 4) { Me->Cooldown[1] = 0; } }; } Son(TEXT("S_Impact")); return true;
	case 503: { FMobaHit X = H; X.Damage *= 0.5f; H.Suite = [M, X, Ab, Ici](AMobaUnit* U) { if (!M.IsValid()) { return; } FMobaHit Y = X; Y.PousseDe = Ici; for (AMobaUnit* W : M->GM()->EnemiesInRadius(M->Team, U->GetActorLocation(), Ab.Radius)) { if (W != U && !W->IsStructure()) { W->TakeHit(M.Get(), Y); } } M->GM()->ShakeCamera(U->GetActorLocation(), 0.7f); }; return false; }

	// ----------------------------------------------------------------- Noor
	case 511: if (AMobaZone* Z = Champ(Sol, Ab.Radius, Ab.BuffDur, 1, nullptr, nullptr, QSpectre, true)) { Z->Avance = [T = 0.f](AMobaZone* X, float Dt) mutable { if ((T -= Dt) <= 0) { T = 0.03f; const FVector D = FVector(1, 0, 0).RotateAngleAxis(FMath::FRandRange(0.f, 360.f), FVector::UpVector); MobaFlux::Pas(X, X->GetActorLocation() + D * X->Rayon * FMath::FRandRange(0.f, 0.95f) + FVector(0, 0, FMath::FRandRange(0.f, 120.f)), 2.4f); } }; } Son(TEXT("S_Dash")); return true;
	case 512: if (AMobaProjectile* P = Trait(Ici, Dir, H, Ab, ModS(TEXT("SM_P_Dague")))) { P->Touche = [M](AMobaProjectile*, AMobaUnit* U) { if (M.IsValid() && !U->bDead) { M->PU[1] = U; M->Ouvre(2, 1, 4); } }; } if (RootT <= 0) { Fonce(Ici - Dir * 320, 320, 1300, Ab, nullptr); } Son(TEXT("S_Slash")); return true;
	case 513:
		if (!Vise) { return true; } Vise->VuT = FMath::Max(Vise->VuT, 2.f); Fonce(Vise->GetActorLocation() + VersS(this, Vise) * 190, 1100, Ab.Speed, Ab, nullptr); PlusTard(0.14f, [V, H](AMobaHero* X) { if (V.IsValid() && !V->bDead) { V->TakeHit(X, H); MobaFlux::Entaille(X, V->GetActorLocation() + FVector(0, 0, 30), X->GetActorForwardVector(), X->Def().Accent, 2.f); } });
		PlusTard(2, [](AMobaHero* X) { if (!X->bDead) { X->Ouvre(3, 1, 8); } }); Son(TEXT("S_Slash"), 0.8f); return true;

	// ----------------------------------------------------------------- Cassien
	case 520: for (int32 i = 0; i < Ab.Count; ++i) { if (AMobaProjectile* P = Trait(Ici, Dir.RotateAngleAxis((i - (Ab.Count - 1) * 0.5f) * Ab.Angle / (Ab.Count - 1), Haut3), H, Ab, ModS(TEXT("SM_P_EtoileCuivre")))) { P->bRetour = true; P->Tourne = 1200; } } Son(TEXT("S_Slash")); return true;
	case 521: Lieux[1] = Ground(); if (AMobaPet* E = AMobaPet::Invoque(this, EPet::Clone, Ici, 5, R)) { E->bVole = false; PU[0] = E; } Ouvre(1, 1, 5); return false;
	case 522: { TArray<AMobaUnit*> L; for (AMobaUnit* U : G->EnemiesInRadius(Team, Ici, Ab.Radius)) { if (!U->IsStructure()) { L.Add(U); } } if (L.Num() == 1) { H.Damage *= 1.6f; } for (AMobaUnit* U : L) { U->TakeHit(this, H); } MobaFlux::Onde(this, St, Ici, Ab.Radius, C); for (int32 i = 0; i < 6; ++i) { const FVector D = FVector(1, 0, 0).RotateAngleAxis(i * 60.f, Haut3); MobaFlux::Entaille(this, Ici + D * Ab.Radius * 0.6f + FVector(0, 0, 25), LatS(D), C, 1.4f); } PlayAttackAnim(0.4f); Son(TEXT("S_Slash"), 0.7f); return true; }
	case 523: if (Vise) { if (!Vise->IsHero()) { Rembourse(3, TEXT("Visez un champion")); return true; } PU[1] = Vise; PT[2] = 6; PN[2] = 0; H.Damage *= 0.2f; Bondit(Vise, H, Ab); Vise->VuT = FMath::Max(Vise->VuT, 6.f); } return true;

	// ----------------------------------------------------------------- Mireille
	case 530: if (Vise) { H.Suite = [M](AMobaUnit* U) { if (M.IsValid()) { U->Marquer(M.Get(), QCousu, 5, 1, 1); } }; const FName Mo = ModS(TEXT("SM_P_Aiguille")); if (AMobaProjectile* P = Fleche(MuzzleLocation(), Vise, H, Ab.Speed, Mo)) { P->Touche = [M, H, Mo](AMobaProjectile*, AMobaUnit* U) { if (M.IsValid()) { M->Rebond(U, H, 3, 520, Mo, nullptr); } }; } Son(TEXT("S_Cast")); } return true;
	case 531: PN[0] = 1; PT[0] = 5; return false;
	case 532:
		if (!Vise) { return true; } if (Vise->Team == Team) { Fonce(Vise->GetActorLocation() - Dir * 70, 1200, Ab.Speed, Ab, [H, Ab](AMobaHero* X) { X->Eclate(X->GetActorLocation(), 220, H, Ab.Color, false); }); return true; }
		if (Vise->Marque(this, QCousu) > 0) { Cooldown[2] *= 0.2f; } MobaFlux::Foudre(this, Ici + FVector(0, 0, 50), Vise->GetActorLocation() + FVector(0, 0, 40), C); Bondit(Vise, H, Ab, 200); return true;
	case 533: PT[1] = 2.5f; TraverseT = 2.5f; Benit(this); Son(TEXT("S_Slash"), 0.8f); return true;

	// ----------------------------------------------------------------- Ruadh
	case 540: SautEclair(Where, Ab.Range); StealthT = 2.2f; PN[0] = 1; PT[1] = 5; AttackCD = 0; return true;
	case 541:
		while (Compte(QBoite) >= 5) { for (const TWeakObjectPtr<AMobaZone>& Z : Posees) { if (Z.IsValid() && Z->Code == QBoite) { Z->Code = 0; Z->Finit(); break; } } }
		if (AMobaZone* Z = Champ(Sol, 190, 60, 1, nullptr, TEXT("SM_P_BoiteSurprise"), QBoite))
		{
			Z->bCache = true; Z->bEffets = false; Z->Arme = 1.5f; Z->Trait->SetVisibility(false); const float Pe = 0.7f + 0.15f * R; Z->Piege = [M, H, Pe](AMobaZone* X, AMobaUnit*)
			{
				AMobaHero* Me = M.Get(); if (!Me) { return true; } const FVector P = X->GetActorLocation(); for (AMobaUnit* U : Me->GM()->EnemiesInRadius(Me->Team, P, 300)) { if (!U->IsStructure()) { U->TakeHit(Me, CtrlCC(ECC::Peur, Pe)); } } MobaFlux::Onde(X, X->Style, P, 300, X->Couleur, true); Moba::Sound(X, TEXT("S_Boom"), P, 0.6f);
				if (AMobaZone* B = Me->Champ(P, 330, 3.5f, 0.5f, nullptr, TEXT("SM_P_BoiteSurprise"))) { B->Avance = [M, H, P, T = 0.3f](AMobaZone* Q, float Dt) mutable { if ((T -= Dt) > 0 || !M.IsValid()) { return; } T = 0.5f; if (AMobaUnit* U = M->Proche(P, 420, false)) { M->Fleche(P + FVector(0, 0, 60), U, H, 1500, NAME_None, 0.8f); } }; } X->Code = 0; return true;
			};
		}
		MobaFlux::Pas(this, Sol, 1.2f); Son(TEXT("S_Impact"), 0.4f); return true;
	case 542: if (Vise) { Fleche(MuzzleLocation(), Vise, H, Ab.Speed, ModS(TEXT("SM_P_Dague")), 1); Son(TEXT("S_Slash")); } return true;
	case 543:
	{
		EstompeT = IntouchT = 0.6f; StealthT = 1.6f; const AMobaUnit* T = Proche(Ici, 1200, true); const FVector P = T ? T->Ground() : Ground() + Dir * 700; if (AMobaPet* E = AMobaPet::Invoque(this, EPet::Clone, Ici, 4, R))
		{
			const float Pe = 0.9f + 0.15f * R; E->VaA(P, FMath::Max(520.f, MoveSpeed() * 1.25f)); E->Arrive = [M, H, Ab, Pe](AMobaPet* X) { AMobaHero* Me = M.Get(); if (!Me) { return; } FMobaHit Y = H; Y.CC[ECC::Peur] = Pe; Me->Eclate(X->GetActorLocation(), Ab.Radius, Y, Ab.Color, true); Me->GM()->ShakeCamera(X->GetActorLocation(), 0.6f); X->Duree = 0.05f; };
		}
		MobaFlux::Impact(this, St, Ici, Haut3, C, 1.8f); Son(TEXT("S_Dash"), 0.8f); return true;
	}

	// ----------------------------------------------------------------- Shizue
	case 550:
	{
		if (!Vise) { return true; } TArray<AMobaUnit*> L = { Vise }; while (L.Num() < 4) { AMobaUnit* U = Proche(Vise->GetActorLocation(), Ab.Radius, false, &L); if (!U) { break; } L.Add(U); } OrderStop(); IntouchT = EstompeT = 0.92f; TraverseT = 1;
		for (int32 i = 0; i < 4; ++i)
		{
			const bool bBis = i >= L.Num(); TWeakObjectPtr<AMobaUnit> W(L[i % L.Num()]); PlusTard(0.03f + 0.22f * i, [W, H, bBis, i](AMobaHero* X) { AMobaUnit* U = W.Get(); if (!U || U->bDead || X->bDead) { return; } FMobaHit Y = H; if (bBis) { Y.Damage *= 0.35f; } const FVector P = U->GetActorLocation() + FVector(0, 0, 30), D = FVector(1, 0, 0).RotateAngleAxis(i * 105.f, FVector::UpVector); for (int32 k = -1; k <= 1; ++k) { MobaFlux::Entaille(X, P + LatS(D) * k * 25, D, X->Def().Accent, 1.9f); } U->TakeHit(X, Y); Moba::Sound(X, TEXT("S_Slash"), P, 0.7f); });
		}
		PlusTard(0.92f, [V](AMobaHero* X) { if (X->bDead) { return; } X->EstompeT = X->IntouchT = 0; if (V.IsValid()) { X->SautEclair(V->GetActorLocation() + FVector(FMath::FRandRange(-1.f, 1.f), FMath::FRandRange(-1.f, 1.f), 0).GetSafeNormal() * (V->Radius() + 60), 2500); if (!V->bDead) { X->OrderAttack(V.Get()); } } }); return true;
	}
	case 551: OrderStop(); CanalT = 4; PN[1] = 1; Benit(this); Son(TEXT("S_Buff")); return true;
	case 552: PT[0] = Ab.BuffDur; Benit(this); Son(TEXT("S_Buff")); return true;
	case 553: PT[1] = Ab.BuffDur; SlowT = 0; TraverseT = Ab.BuffDur; return false;

	// ----------------------------------------------------------------- Octave
	case 560: PN[0] = 3; PT[0] = 6; AttackCD = 0; bStats = true; Benit(this); Son(TEXT("S_Buff"), 0.5f); return true;
	case 561: Heal(FMath::Min(PN[2] * 0.5f, 0.35f * Stats.HP)); PN[2] = 0; return false;
	case 562: if (AMobaProjectile* P = Trait(Ici, Dir, H, Ab, ModS(TEXT("SM_P_Grappin")))) { P->Touche = [M, Ab](AMobaProjectile*, AMobaUnit* U) { AMobaHero* X = M.Get(); if (!X || X->bDead || X->RootT > 0 || X->Fige()) { return; } MobaFlux::Foudre(X, X->GetActorLocation() + FVector(0, 0, 50), U->GetActorLocation() + FVector(0, 0, 40), Ab.Color); TWeakObjectPtr<AMobaUnit> W(U); X->Fonce(U->GetActorLocation() - VersS(X, U) * (U->Radius() + 60), 1100, 2000, Ab, [W](AMobaHero* Y) { if (W.IsValid() && !W->bDead) { Y->OrderAttack(W.Get()); } }); }; } Son(TEXT("S_Cast")); return true;
	case 563: PT[1] = Ab.BuffDur; PN[1] = 1; CamoT = Ab.BuffDur; Accelere(0.22f + 0.04f * R, Ab.BuffDur); MobaFlux::Impact(this, St, Ici, Haut3, C, 1.2f); Son(TEXT("S_Dash")); return true;

	// ----------------------------------------------------------------- Viperine
	case 570: PT[0] = Ab.BuffDur; IntouchT = EstompeT = TraverseT = Ab.BuffDur; return false;
	case 571: Lance(Ground() + FVector(0, 0, 40), Sol, 0.32f, 170, TEXT("SM_P_Fiole"), 1, [Ab](AMobaHero* X, const FVector& P) { MobaFlux::Onde(X, X->Style(), P, Ab.Radius, Ab.Color, true); Moba::Sound(X, TEXT("S_Impact"), P, 0.6f); const float Sl = Ab.SlowPct + 0.04f * X->Rank[1]; X->Champ(P, Ab.Radius, 3.5f, 0.5f, [Sl](AMobaHero* Me, AMobaUnit* U) { U->Ralentit(Sl, 0.7f); if (U->Marque(Me, QTrainee) <= 0) { U->Marquer(Me, QTrainee, 0.9f); Me->Venin57(U, 1); } }, nullptr, 0, true); }); Son(TEXT("S_Cast")); return true;
	case 572:
	{
		int32 K = 0; for (AMobaUnit* U : G->EnemiesInRadius(Team, Ici, Ab.Radius)) { const float Nb = U->Marque(this, QVenin); if (Nb <= 0) { continue; } ++K; U->Demarquer(this, QVenin); U->Feux.RemoveAll([this](const FFeu& F) { return F.Id == QVenin && F.Src == this; }); FMobaHit X = H; X.Damage *= Nb; Heal((3 + 3 * R + 0.05f * AP) * Nb * (U->IsHero() ? 1.f : 0.3f), U->IsHero()); const FVector P = U->GetActorLocation(); U->TakeHit(this, X); MobaFlux::Onde(this, St, P, 60 + 16 * Nb, C, Nb >= 4); }
		if (!K) { Rembourse(2, TEXT("Personne n'est empoisonné")); } Son(TEXT("S_Boom"), 0.5f); return true;
	}
	case 573: PT[2] = Ab.BuffDur; PN[3] = 0; return false;

	// ----------------------------------------------------------------- Dorian
	case 580: if (AMobaProjectile* P = Trait(Ici, Dir, H, Ab, ModS(TEXT("SM_P_Dague")))) { P->Avance = [M, L = 0.f](AMobaProjectile* X, float Dt) mutable { if ((L -= X->Speed * Dt) <= 0 && M.IsValid()) { L = 170; if (AMobaZone* Z = M->Champ(X->GetActorLocation(), 130, 5, 1, nullptr, nullptr, QTrainD)) { Z->bEffets = false; Z->Avance = [T = 0.f](AMobaZone* Q, float D2) mutable { if ((T -= D2) <= 0) { T = 0.22f; MobaFlux::Sillage(Q, Q->Style, Q->GetActorLocation() + FVector(FMath::FRandRange(-80.f, 80.f), FMath::FRandRange(-50.f, 50.f), 14), FVector(0, 0, 1), Q->Couleur, 1.2f); } }; } } }; } Son(TEXT("S_Slash")); return true;
	case 581: PT[7] = Ab.BuffDur; if (AMobaZone* Z = AMobaZone::Pose(this, Ground(), 85, Ab.BuffDur, C)) { Z->Suit = this; } Benit(this); Son(TEXT("S_Buff")); return true;
	case 582: if (Vise) { const float D = H.Damage, Pe = 1.1f + 0.1f * R; H.Damage = 1; Vise->TakeHit(this, H); Vise->BruleId(this, QSpectre, D, 2, false); Lien(Vise, 2, Ab.Range + 170, [Pe](AMobaHero* X, AMobaUnit* U) { U->TakeHit(X, CtrlCC(ECC::Peur, Pe)); MobaFlux::Onde(X, X->Style(), U->GetActorLocation(), 120, X->Def().Accent, true); }); Son(TEXT("S_Cast")); } return true;
	case 583: { if (G->Survie) { for (AMobaHero* X : G->Heroes) { if (X && X->Team != Team && !X->bDead && FVector::DistSquared2D(X->GetActorLocation(), Ici) < 3000.0 * 3000.0) { X->NoirH = 4; } } } else { const int32 E = Team == EMobaTeam::Blue ? 1 : 0; G->NoirT[E] = FMath::Max(G->NoirT[E], 4.f); } G->VisionT = 0; Ouvre(3, 1, 4.5f); Benit(this); MobaFlux::Onde(this, St, Ici, 500, C, true); Son(TEXT("S_Boom"), 0.8f); return true; }

	// ----------------------------------------------------------------- Sixtine
	case 590: Salve(ModS(TEXT("SM_P_CarteJeu"))); return true;
	case 591: Ouvre(1, 1, 6); PN[3] = -1; if (AMobaZone* Z = AMobaZone::Pose(this, Ground(), 40, 6, C, TEXT("SM_P_De"), 1)) { Z->Suit = this; Z->Hauteur = HeadHeight() + 25; Z->Tourne = 300; PZ[0] = Z; } Son(TEXT("S_Cast"), 0.4f); return true;
	case 593: for (AMobaHero* X : G->Heroes) { if (X && !X->bDead && X->Team != Team) { TWeakObjectPtr<AMobaHero> W(X); if (AMobaZone* Z = AMobaZone::Pose(this, X->Ground(), 40, 6, C)) { Z->Avance = [W, T = 0.f](AMobaZone* Q, float Dt) mutable { if (!W.IsValid() || W->bDead) { Q->Finit(); return; } if ((T -= Dt) <= 0) { T = 0.25f; AMobaGameMode::Get(Q)->Regarde(Q->Team, W->GetActorLocation(), 260, 0.6f, true); MobaFlux::Impact(Q, Q->Style, W->GetActorLocation() + FVector(0, 0, W->HeadHeight()), FVector(0, 0, 1), Q->Couleur, 0.3f); } }; } } } Ouvre(3, 1, 6); Son(TEXT("S_Buff"), 0.9f); return true;

	// ----------------------------------------------------------------- Hagen
	case 600: Balaye(Dir, Ab.Range, Ab.Radius, H); MobaFlux::Onde(this, St, Ici + Dir * Ab.Range * 0.65f, Ab.Radius * 1.2f, C, true); G->ShakeCamera(Ici, 0.6f); Son(TEXT("S_Boom"), 0.7f); return true;
	case 601: PN[0] = 1; PT[0] = 5; AttackCD = 0; Benit(this); Son(TEXT("S_Buff"), 0.5f); return true;
	case 602: H.PousseDe = Ici; Balaye(Dir, Ab.Range, Ab.Radius, H); for (int32 i = -1; i <= 1; ++i) { MobaFlux::Foudre(this, Ici + N * i * 40 + FVector(0, 0, 45), Ici + Dir * Ab.Range + N * i * 60 + FVector(0, 0, 45), C); } Son(TEXT("S_Slash"), 0.8f); return true;
	case 603: H.bTrue = true; H.Suite = [M, R](AMobaUnit* U) { AMobaHero* X = M.Get(); if (!X || !U->IsHero()) { return; } if (U->HP > 0 && PvS(U) < 0.25f) { X->FrappePlus(U, U->HP + U->Shield + 10, false, true); } if (U->HP <= 0 || U->bDead) { for (AMobaHero* Y : X->GM()->Heroes) { if (Y && !Y->bDead && Y->Team == X->Team && FVector::Dist2D(Y->GetActorLocation(), U->GetActorLocation()) < 750) { X->Soigne(Y, 80 + 70 * R + 0.4f * X->Bonus.AD); } } } }; return false;

	// ----------------------------------------------------------------- Bodil
	case 610: Bondit(Vise, H, Ab); return true;
	case 611: PT[1] = Ab.BuffDur; Lieux[0] = Dir; if (AMobaZone* Z = AMobaZone::Pose(this, Ground(), 40, Ab.BuffDur, C)) { Z->Avance = [M, Dir, N, T = 0.f](AMobaZone* X, float Dt) mutable { if (!M.IsValid() || M->bDead) { X->Finit(); return; } if ((T -= Dt) <= 0) { T = 0.05f; for (int32 i = -2; i <= 2; ++i) { MobaFlux::Sillage(X, X->Style, M->GetActorLocation() + Dir * (95 - 6 * i * i) + N * i * 38 + FVector(0, 0, FMath::FRandRange(-50.f, 80.f)), FVector(0, 0, 1), X->Couleur, 0.9f); } } }; } Son(TEXT("S_Impact"), 0.8f); return true;
	case 612: Allume[2] = !Allume[2]; bStats = true; Benit(this); if (FMobaPour Pr(this); bPlayer) { G->AddFloatingText(this, Allume[2] ? TEXT("Garde haute") : TEXT("Garde d'attaque"), C, 1.f); } Son(TEXT("S_Buff"), 0.4f); return true;
	case 613: { Allies(Ici, Ab.Radius, [&](AMobaHero* X) { X->Accelere(Ab.BuffMS, Ab.BuffDur); FMobaStats B; if (X == this) { B.AD = 20 + 20 * R; } X->Donne(QClan, B, Ab.BuffDur); X->SlowT = 0; Benit(X); }); PT[2] = Ab.BuffDur; MobaFlux::Onde(this, St, Ici, Ab.Radius, C, true); Son(TEXT("S_Boom"), 0.7f); return true; }

	// ----------------------------------------------------------------- Anatole
	case 620: PN[1] = 2; PT[0] = 6; AttackCD = 0; return false;
	case 621: { const float K = PN[2]; PN[2] = 0; Protege(this, FMath::Max(30.f, K), 2.5f); H.Damage += K * 0.5f; H.bTrue = true; PlusTard(0.25f, [H, Ab, Dir](AMobaHero* X) { if (X->bDead) { return; } const FVector P = X->GetActorLocation(); X->PlayAttackAnim(0.4f); for (AMobaUnit* U : X->Bande(P, Dir, Ab.Range, Ab.Radius)) { U->TakeHit(X, H); } for (float x = 90; x < Ab.Range; x += 110) { MobaFlux::Impact(X, X->Style(), P + Dir * x + FVector(0, 0, 30), Dir, Ab.Color, 0.9f + x / 700); } Moba::Sound(X, TEXT("S_Boom"), P, 0.7f); X->GM()->ShakeCamera(P, 0.6f); }); return true; }
	case 622:
	{
		TArray<AMobaUnit*> L1 = Bande(Ici, Dir, Ab.Range, Ab.Radius), L2 = Bande(Ici, -Dir, Ab.Range, Ab.Radius); L2.RemoveAll([&L1](AMobaUnit* U) { return L1.Contains(U); }); if (L1.Num() && L2.Num()) { H.Stun = 1; } H.Pousse = -260; H.PousseDe = Ici; for (AMobaUnit* U : L1) { U->TakeHit(this, H); } for (AMobaUnit* U : L2) { U->TakeHit(this, H); }
		for (int32 s = -1; s <= 1; s += 2) { for (float x = 120; x < Ab.Range; x += 130) { MobaFlux::Entaille(this, Ici + Dir * s * x + FVector(0, 0, 25), -Dir * s, C, 1.6f); } } MobaFlux::Onde(this, St, Ici, 130, C, H.Stun > 0); Son(TEXT("S_Impact"), 0.8f); return true;
	}
	case 623:
		if (Vise)
		{
			if (!Vise->IsHero()) { Rembourse(3, TEXT("Visez un champion")); return true; } const FVector D = VersS(this, Vise), P = Ground() + D * 720; FMobaHit X = CtrlCC(ECC::Supprime, 0.75f); Vise->TakeHit(this, X); InarretT = FMath::Max(InarretT, 0.8f); TWeakObjectPtr<AMobaUnit> W(Vise);
			Fonce(P, 720, Ab.Speed, Ab, [W, H, Ab, D](AMobaHero* Y) { const FVector Q = Y->GetActorLocation() + D * 90; if (W.IsValid() && !W->bDead) { W->CCt[ECC::Supprime] = 0; } Y->Eclate(Q, Ab.Radius, H, Ab.Color, true); Y->GM()->ShakeCamera(Q, 1.f); }); FVector Q; if (Vise->InarretT <= 0 && Moba::ProjectToNav(this, P + D * 90, Q, 400)) { Vise->DashTo(Q, Ab.Speed, nullptr); } Son(TEXT("S_Impact"), 0.8f);
		}
		return true;

	// ----------------------------------------------------------------- Jinpa
	case 630: H.Suite = [M](AMobaUnit* U) { if (M.IsValid() && U->HP > 0) { M->PU[0] = U; M->Ouvre(0, 1, 3); U->VuT = FMath::Max(U->VuT, 3.f); } }; Salve(NAME_None); return true;
	case 631: { AMobaUnit* T = Vise ? Vise : this; Protege(this, Bouclier, Ab.BuffDur); if (T != this) { Protege(T, Bouclier, Ab.BuffDur); if (RootT <= 0) { Fonce(T->GetActorLocation() - VersS(this, T) * 80, 1200, Ab.Speed, Ab, nullptr); } Benit(T); } Benit(this); Ouvre(1, 1, 3); Son(TEXT("S_Buff")); return true; }
	case 632: { H.SlowPct = H.SlowDur = 0; bool bT = false; for (AMobaUnit* U : G->EnemiesInRadius(Team, Ici, Ab.Radius)) { if (U->IsStructure()) { continue; } bT = true; U->TakeHit(this, H); U->VuT = FMath::Max(U->VuT, 3.f); U->Marquer(this, QTremble, 4); } if (bT) { Ouvre(2, 1, 3); } MobaFlux::Onde(this, St, Ici, Ab.Radius, C, true); for (int32 i = 0; i < 8; ++i) { MobaFlux::Pas(this, Ground() + FVector(Ab.Radius * 0.6f, 0, 0).RotateAngleAxis(i * 45.f, Haut3), 1.5f); } Son(TEXT("S_Boom"), 0.6f); return true; }
	case 633:
		if (Vise)
		{
			const FVector D = VersS(this, Vise), P = Vise->GetActorLocation(); PlayAttackAnim(0.4f); Vise->TakeHit(this, H); MobaFlux::Impact(this, St, P + FVector(0, 0, 40), D, C, 2.f); G->ShakeCamera(P, 0.8f); Son(TEXT("S_Boom"), 0.8f); FMobaHit X = H; X.Damage *= 0.5f; X.Pousse = 0; X.CC[ECC::Air] = 0.9f;
			for (AMobaUnit* U : Bande(P, D, Ab.Pousse, 95)) { if (U == Vise) { continue; } TWeakObjectPtr<AMobaUnit> W(U); PlusTard(FVector::Dist2D(P, U->GetActorLocation()) / 1700, [W, X](AMobaHero* Y) { if (W.IsValid() && !W->bDead) { W->TakeHit(Y, X); MobaFlux::Onde(Y, Y->Style(), W->GetActorLocation(), 110, Y->Def().Accent, true); } }); }
		}
		return true;

	// ----------------------------------------------------------------- Esteban
	case 640:
		Fonce(Where, Ab.Range, Ab.Speed, Ab, [H, Ab](AMobaHero* X)
		{
			AMobaUnit* B = nullptr; float BD = 1e9f; for (AMobaUnit* U : X->GM()->EnemiesInRadius(X->Team, X->GetActorLocation(), 280)) { if (U->IsStructure() || !U->CanBeTargetedBy(X)) { continue; } const float D = X->EdgeDist(U) - (U->IsHero() ? 400 : 0) - (U->Marque(X, QFaible) > 0 ? 200 : 0); if (D < BD) { BD = D; B = U; } } if (!B) { return; }
			X->FaceTo(B->GetActorLocation(), 0); X->PlayAttackAnim(0.3f); X->Cooldown[0] *= 0.5f; B->TakeHit(X, H); MobaFlux::Entaille(X, B->GetActorLocation() + FVector(0, 0, 30), VersS(X, B), Ab.Color, 1.8f); Moba::Sound(X, TEXT("S_Slash"), B->GetActorLocation(), 0.7f); if (!B->bDead) { X->OrderAttack(B); }
		}); return true;
	case 641: PT[0] = 0.75f; PN[0] = 0; if (AMobaZone* Z = AMobaZone::Pose(this, Ground(), 90, 0.75f, C)) { Z->Suit = this; } HaltMove(); Son(TEXT("S_Buff")); PlusTard(0.75f, [H, Ab, Dir](AMobaHero* X) { if (X->bDead) { return; } FMobaHit Y = H; if (X->PN[0] > 0) { Y.Stun = 1.5f; X->PN[0] = 0; } X->FaceTo(X->GetActorLocation() + Dir * 100, 0); X->PlayAttackAnim(0.3f); X->Trait(X->GetActorLocation(), Dir, Y, Ab); Moba::Sound(X, TEXT("S_Slash"), X->GetActorLocation(), 0.7f); }); return true;
	case 642: PN[1] = 2; PT[1] = 4; AttackCD = 0; bStats = true; Benit(this); Son(TEXT("S_Buff"), 0.5f); return true;
	case 643: if (Vise) { if (!Vise->IsHero()) { Rembourse(3, TEXT("Visez un champion")); return true; } PU[1] = Vise; PT[2] = Ab.BuffDur; PN[2] = 0; Point64(Vise, 15, Ab.BuffDur); Vise->VuT = FMath::Max(Vise->VuT, 3.f); Accelere(0.2f, 3); MobaFlux::Onde(this, St, Vise->GetActorLocation(), 170, C, true); Son(TEXT("S_Boom"), 0.6f); } return true;

	// ----------------------------------------------------------------- Gwenael
	case 650: { bool bT = false; H.Damage *= 1 + 0.07f * PN[0]; for (AMobaUnit* U : G->EnemiesInRadius(Team, Ici, Ab.Radius)) { if (!U->IsStructure()) { bT = true; U->TakeHit(this, H); } } if (bT) { PN[0] = FMath::Min(3.f, PN[0] + 1); PT[0] = 6; Cooldown[0] *= 1 - 0.15f * PN[0]; } for (int32 i = 0; i < 8; ++i) { const FVector D = FVector(1, 0, 0).RotateAngleAxis(i * 45.f, Haut3); MobaFlux::Entaille(this, Ici + D * Ab.Radius * 0.65f + FVector(0, 0, 25), LatS(D), C, 1.6f); } PlayAttackAnim(0.4f); Son(TEXT("S_Slash"), 0.7f); return true; }
	case 651: H.bZone = true; if (AMobaZone* Z = Champ(Ground(), Ab.Radius, Ab.BuffDur, 0.5f, [H](AMobaHero* X, AMobaUnit* U) { U->TakeHit(X, H); }, nullptr, 0, true)) { Z->Suit = this; } Benit(this); Son(TEXT("S_Buff")); return true;
	case 652: PT[1] = Ab.BuffDur; PN[1] = 1; PN[2] = 0; Benit(this); Son(TEXT("S_Dash")); return true;
	case 653:
	{
		InarretT = FMath::Max(InarretT, 1.f); for (int32 i = -1; i <= 1; ++i) { FMobaAbility X = Ab; X.Radius = 95; X.bPierce = true; X.Range = Ab.Range + 250; Trait(Ici - Dir * 60 + N * i * 170, Dir, H, X, ModS(TEXT("SM_P_CerfFantome"))); } Fonce(Where, Ab.Range, Ab.Speed, Ab, [H, Ab](AMobaHero* X) { X->Eclate(X->GetActorLocation(), Ab.Radius, H, Ab.Color, true); X->GM()->ShakeCamera(X->GetActorLocation(), 0.9f); }); Son(TEXT("S_Boom"), 0.8f); return true;
	}

	// ----------------------------------------------------------------- Magda
	case 660:
		if (!Forme) { Bondit(Vise, H, Ab, Ab.Radius); return true; }
		{ FMobaAbility X = Ab; for (const TWeakObjectPtr<AMobaZone>& Z : Posees) { if (Z.IsValid() && Z->Code == QPorte && Z->Coupe(Ici, Ici + Dir * 800)) { X.Range *= 1.45f; X.Speed *= 1.5f; X.Splash *= 1.25f; H.Damage *= 1.4f; MobaFlux::Onde(this, St, Z->GetActorLocation(), 170, C, true); break; } } Trait(Ici, Dir, H, X); Son(TEXT("S_Boom"), 0.7f); } return true;
	case 661: if (Forme) { PN[0] = 3; PT[0] = 5; AttackCD = 0; bStats = true; Benit(this); Son(TEXT("S_Buff"), 0.5f); return true; } H.bZone = true; if (AMobaZone* Z = Champ(Ground(), Ab.Radius, Ab.BuffDur, 0.5f, [H](AMobaHero* X, AMobaUnit* U) { U->TakeHit(X, H); if (FMath::FRand() < 0.4f) { MobaFlux::Foudre(X, X->GetActorLocation() + FVector(0, 0, 50), U->GetActorLocation() + FVector(0, 0, 40), X->Def().Accent); } }, nullptr, 0, true)) { Z->Suit = this; } Son(TEXT("S_Buff")); return true;
	case 662:
		if (!Forme) { if (Vise) { PlayAttackAnim(0.4f); Vise->TakeHit(this, H); MobaFlux::Impact(this, St, Vise->GetActorLocation() + FVector(0, 0, 40), VersS(this, Vise), C, 2.f); G->ShakeCamera(Vise->GetActorLocation(), 0.5f); Son(TEXT("S_Boom"), 0.8f); } return true; }
		if (AMobaZone* Z = Champ(Sol, Ab.Radius, Ab.BuffDur, 0.25f, nullptr, nullptr, QPorte)) { const float Ms = Ab.BuffMS; Z->Axe = N; Z->DemiLong = 200; Z->bEffets = false; Z->Allie = [Ms](AMobaZone*, AMobaUnit* U) { if (U->IsHero()) { U->Accelere(Ms, 1.6f); } }; Z->Avance = [N, T = 0.f](AMobaZone* X, float Dt) mutable { if ((T -= Dt) <= 0) { T = 0.04f; for (int32 i = 0; i < 3; ++i) { const float A0 = FMath::FRandRange(0.f, PI); MobaFlux::Sillage(X, X->Style, X->GetActorLocation() + N * FMath::Cos(A0) * 190 + FVector(0, 0, FMath::Sin(A0) * 200), FVector(0, 0, 1), X->Couleur, 1.1f); } } }; } Son(TEXT("S_Buff")); return true;
	case 663: ChangeForme(1 - Forme); Accelere(0.12f + 0.03f * R, 1.5f); TraverseT = 1.5f; return true;

	// ----------------------------------------------------------------- Sabran
	case 670:
	{
		const bool bFort = PN[1] > 0; if (bFort) { H.Damage *= 1.45f; } H.Suite = [M, bFort](AMobaUnit* U) { if (bFort && M.IsValid() && U->HP > 0 && PvS(U) < 0.15f) { M->FrappePlus(U, M->Par(30, 160) + 0.6f * M->Bonus.AD, false); } };
		if (Off.Size2D() < 440) { Cooldown[0] *= 0.55f; Balaye(Dir, 440, 80, H); MobaFlux::Impact(this, St, Ici + Dir * 380 + FVector(0, 0, 40), Dir, C, 1.4f); PlayAttackAnim(0.3f); Son(TEXT("S_Slash"), 0.8f); } else { Trait(Ici, Dir, H, Ab); Son(TEXT("S_Cast")); } return true;
	}
	case 671: if (PN[1] > 0) { PN[2] = 3; PT[2] = 5; } Bondit(Vise, H, Ab); return true;
	case 672: PT[1] = PN[1] > 0 ? 2.3f : 1.5f; Lieux[0] = Dir; Son(TEXT("S_Buff")); return true;
	case 673:
	{
		FVector P; if (!Moba::ProjectToNav(this, Sol, P, 900)) { P = Ground(); } Lieux[0] = P; OrderStop(); IntouchT = EstompeT = 1.7f; MobaFlux::Colonne(this, Ici, 60, 1400, C, 0.8f); if (AMobaZone* Z = AMobaZone::Pose(this, P, Ab.Radius, 1.6f, C)) { Z->Arme = 0; } Son(TEXT("S_Dash"), 0.9f);
		PlusTard(1.55f, [H, Ab, Dir](AMobaHero* X)
		{
			if (X->bDead) { return; } const FVector Q = X->Lieux[0]; X->HaltMove(); X->SetActorLocation(Q + FVector(0, 0, 98)); X->EstompeT = X->IntouchT = 0; FMobaHit Y = H; Y.Damage *= 0.5f; for (AMobaUnit* U : X->Bande(Q - Dir * 1100, Dir, 900, 150)) { U->TakeHit(X, Y); }
			for (float x = 0; x < 1100; x += 120) { MobaFlux::Impact(X, X->Style(), Q - Dir * x + FVector(0, 0, 30), Dir, Ab.Color, 1.4f); } X->Eclate(Q, Ab.Radius, H, Ab.Color, true); X->GM()->ShakeCamera(Q, 1.2f); if (FMobaPour Pr(X); X->bPlayer) { X->GM()->FocusPlayerCamera(); }
		}); return true;
	}

	// ----------------------------------------------------------------- Ulrike
	case 680: Coupe68(0, Dir); Ouvre(0, 1, 4); return true;
	case 681: H.Suite = [M, H](AMobaUnit* U) { if (M.IsValid() && (U->IsHero() || GrosS(U))) { const FVector P = U->Ground(); M->Champ(P, 300, 1.5f, 1, nullptr, nullptr, 0, true); TWeakObjectPtr<AMobaUnit> W(U); M->PlusTard(1.5f, [W, P, H](AMobaHero* X) { AMobaUnit* Q = W.Get(); if (!Q || Q->bDead || FVector::Dist2D(Q->GetActorLocation(), P) > 330) { return; } FMobaHit Y = H; Y.Suite = nullptr; Q->TakeHit(X, Y); Q->Projette(P, 1300); MobaFlux::Foudre(X, Q->GetActorLocation() + FVector(0, 0, 40), P + FVector(0, 0, 20), X->Def().Accent); }); } }; return false;
	case 683: PT[1] = Ab.BuffDur; bStats = true; MobaFlux::Onde(this, St, Ici, 350, C, true); for (AMobaUnit* U : G->EnemiesInRadius(Team, Ici, 600)) { if (U->Kind == EMobaKind::Minion) { U->TakeHit(this, CtrlCC(ECC::Peur, 2)); } } return false;

	// ----------------------------------------------------------------- Azhar
	case 690: PN[0] = 1; PT[0] = 5; AttackCD = 0; Benit(this); Son(TEXT("S_Buff"), 0.5f); return true;
	case 691: PT[1] = Ab.BuffDur; return false;
	case 692:
	{
		H.Suite = [M](AMobaUnit* U) { if (M.IsValid()) { U->Marquer(M.Get(), QBrule, 5, 1, 1); } }; FMobaAbility X = Ab; if (Forme) { X.Radius *= 1.7f; X.Range *= 1.15f; }
		if (AMobaProjectile* P = Trait(Ici, Dir, H, X)) { if (Forme) { FMobaHit Y = H; Y.Suite = nullptr; Y.Damage *= 0.12f; Y.bZone = true; P->Avance = [M, Y, L = 0.f](AMobaProjectile* Q, float Dt) mutable { if ((L -= Q->Speed * Dt) <= 0 && M.IsValid()) { L = 190; M->Champ(Q->GetActorLocation(), 130, 4, 0.5f, [Y](AMobaHero* Me, AMobaUnit* U) { if (U->Marque(Me, QTrainee) <= 0) { U->Marquer(Me, QTrainee, 0.4f); U->TakeHit(Me, Y); } }); } }; } } Son(TEXT("S_Boom"), 0.6f); return true;
	}
	case 693: ChangeForme(1); PT[2] = Ab.BuffDur; H.PousseDe = FVector::ZeroVector; return false;

	// ----------------------------------------------------------------- Naima
	case 700: if (Vise) { const bool bM = Vise->Marque(this, QMarqueL) > 0; const float Mn = Ab.Mana; Bondit(Vise, H, Ab, 0, [bM, Mn](AMobaHero* X, AMobaUnit* U) { if (U->bDead || bM) { U->Demarquer(X, QMarqueL); X->Cooldown[0] = 0.2f; X->Mana = FMath::Min(X->Stats.Mana, X->Mana + Mn); } }); } return true;
	case 701: PT[1] = 1; HaltMove(); if (AMobaZone* Z = AMobaZone::Pose(this, Ground(), 100, 1, C)) { Z->Suit = this; } Son(TEXT("S_Buff")); PlusTard(1, [H, Ab, Dir](AMobaHero* X) { if (X->bDead) { return; } const FVector P = X->GetActorLocation(); X->PlayAttackAnim(0.4f); for (AMobaUnit* U : X->Bande(P, Dir, Ab.Range, Ab.Radius)) { U->TakeHit(X, H); } for (float x = 90; x < Ab.Range; x += 120) { MobaFlux::Entaille(X, P + Dir * x + FVector(0, 0, 30), Dir, Ab.Color, 1.9f); } Moba::Sound(X, TEXT("S_Slash"), P, 0.9f); }); return true;
	case 702: Lieux[0] = Sol; if (AMobaZone* Z = AMobaZone::Pose(this, Sol, 40, 3.5f, C, ObjS(TEXT("SM_P_LameObsidienne")))) { PZ[0] = Z; } MobaFlux::Impact(this, St, Sol + FVector(0, 0, 40), Haut3, C, 1.2f); Ouvre(2, 1, 3.5f); Son(TEXT("S_Impact")); return true;
	case 703:
		H.Suite = [M](AMobaUnit* U) { if (M.IsValid()) { U->Marquer(M.Get(), QMarqueL, 5, 1, 1); } };
		if (AMobaProjectile* P = Trait(Ici, Dir, H, Ab, ModS(TEXT("SM_P_LameObsidienne")))) { P->Touche = [M, Ab](AMobaProjectile*, AMobaUnit* U) { AMobaHero* X = M.Get(); if (!X) { return; } const FVector Q = U->GetActorLocation(); X->Champ(Q, Ab.Splash, 3, 0.25f, [](AMobaHero*, AMobaUnit* W) { W->Ralentit(0.35f, 0.5f); }, nullptr, 0, true); for (int32 i = 0; i < 9; ++i) { const FVector D = FVector(Ab.Splash * 0.92f, 0, 0).RotateAngleAxis(i * 40.f, FVector::UpVector); AMobaZone::Pose(X, Q + D, 40, 3, Ab.Color, ObjS(TEXT("SM_P_LameObsidienne")), 1, i * 40.f); MobaFlux::Impact(X, X->Style(), Q + D + FVector(0, 0, 40), FVector(0, 0, 1), Ab.Color, 0.9f); } X->GM()->ShakeCamera(Q, 0.8f); }; } Son(TEXT("S_Boom"), 0.8f); return true;

	// ----------------------------------------------------------------- Theodule
	case 710:
		if (AMobaProjectile* P = Trait(Ici, Dir, H, Ab, ModS(TEXT("SM_P_HarponTreuil"))))
		{
			P->Touche = [M, Ab](AMobaProjectile*, AMobaUnit* U) { AMobaHero* X = M.Get(); if (!X || X->bDead) { return; } const FVector Mi = (X->Ground() + U->Ground()) * 0.5f, D = VersS(X, U); MobaFlux::Foudre(X, X->GetActorLocation() + FVector(0, 0, 50), U->GetActorLocation() + FVector(0, 0, 40), Ab.Color); if (!U->bDead) { U->Projette(Mi + D * 75, 1500); } if (X->RootT <= 0) { X->Fonce(Mi - D * 75, 900, 1500, Ab, nullptr); } };
			P->Avance = [M, Ab, Ici, bVu = false](AMobaProjectile* X, float) mutable { AMobaHero* Me = M.Get(); if (bVu || !Me || Me->bDead || Me->RootT > 0 || FVector::Dist2D(X->GetActorLocation(), Ici) < 280) { return; } FVector Q; const FVector L = X->GetActorLocation(); if (Moba::ProjectToNav(Me, L, Q, 60) && FVector::Dist2D(L, Q) < 45) { return; } bVu = true; MobaFlux::Foudre(Me, Me->GetActorLocation() + FVector(0, 0, 50), L, Ab.Color); Me->Fonce(L - VersS(Me, Me) - (L - Ici).GetSafeNormal2D() * 60, 1200, 1700, Ab, nullptr); X->Destroy(); };      // plante dans le mur : il n'accroche plus personne derriere
		}
		Son(TEXT("S_Slash"), 0.8f); return true;
	case 711: PT[0] = Ab.BuffDur; Protege(this, Bouclier + 0.06f * Stats.HP, Ab.BuffDur); Benit(this); Son(TEXT("S_Buff")); return true;
	case 712: for (int32 i = 0; i < 3; ++i) { PlusTard(0.02f + 0.28f * i, [H, Ab, i](AMobaHero* X) { if (!X->bDead) { X->Eclate(X->GetActorLocation(), Ab.Radius * (0.45f + 0.275f * i), H, Ab.Color, i == 2); } }); } return true;
	case 713:
		if (AMobaZone* Z = Vise ? AMobaZone::Pose(this, Ground() + Dir * 90, 120, 5, C) : nullptr)
		{
			Z->bEffets = false; TSharedPtr<TSet<uint32>> Vus = MakeShared<TSet<uint32>>(); Z->Avance = [M, V, H, Vus, T = 0.f](AMobaZone* X, float Dt) mutable
			{
				AMobaHero* Me = M.Get(); AMobaUnit* U = V.Get(); if (!Me || !U || U->bDead) { X->Finit(); return; } const FVector D = (U->GetActorLocation() - X->GetActorLocation()).GetSafeNormal2D(); FVector P = X->GetActorLocation() + D * (520 + 160 * X->Age) * Dt; P.Z = Moba::FloorZ(X, P); X->SetActorLocation(P); if ((T -= Dt) <= 0) { T = 0.05f; MobaFlux::Pas(X, P, 2.2f); MobaFlux::Sillage(X, X->Style, P + FVector(0, 0, 20), D, X->Couleur, 1.8f); }
				const bool bLa = FVector::Dist2D(P, U->GetActorLocation()) < 60; for (AMobaUnit* W : Me->GM()->EnemiesInRadius(Me->Team, P, bLa ? 230 : 110)) { if (W->IsStructure() || Vus->Contains(W->GetUniqueID()) || (W == U && !bLa)) { continue; } Vus->Add(W->GetUniqueID()); FMobaHit Y = H; if (W != U) { Y.Damage *= 0.6f; } W->TakeHit(Me, Y); MobaFlux::Onde(Me, X->Style, W->GetActorLocation(), 130, X->Couleur, true); } if (bLa) { Moba::Sound(Me, TEXT("S_Boom"), P, 0.9f); Me->GM()->ShakeCamera(P, 0.9f); X->Finit(); }
			};
		}
		Son(TEXT("S_Boom"), 0.7f); return true;

	// ----------------------------------------------------------------- Olga
	case 720: PN[0] = 1; PT[2] = Ab.BuffDur; return false;
	case 721: if (Vise) { PlayAttackAnim(0.35f); H.Execute = Ab.Execute; } return false;
	case 722: H.Suite = [M](AMobaUnit* U) { if (M.IsValid() && !U->IsHero()) { U->TakeHit(M.Get(), CtrlCC(ECC::Peur, 2)); } }; return false;
	case 723: PT[3] = Ab.BuffDur; Benit(this); MobaFlux::Foudre(this, Ici + FVector(0, 0, 900), Ici, C); MobaFlux::Onde(this, St, Ici, Ab.Radius, C, true); G->ShakeCamera(Ici, 0.7f); Son(TEXT("S_Boom"), 0.9f); return true;

	// ----------------------------------------------------------------- Boniface
	case 730:
		if (AMobaZone* Z = AMobaZone::Pose(this, Ground() + Dir * 60, Ab.Radius, 4, C, ObjS(TEXT("SM_P_Fut")), 1, Dir.Rotation().Yaw))
		{
			PZ[0] = Z; Z->bEffets = false; Z->Hauteur = 48; Ouvre(0, 1, 4); Z->Avance = [Sol, T = 0.f](AMobaZone* X, float Dt) mutable { const FVector D(Sol.X - X->GetActorLocation().X, Sol.Y - X->GetActorLocation().Y, 0); if (D.Size() > 10) { FVector P = X->GetActorLocation() + D.GetClampedToMaxSize(850 * Dt); P.Z = Moba::FloorZ(X, P); X->SetActorLocation(P); X->Modele->AddLocalRotation(FRotator(-420 * Dt, 0, 0)); } if ((T -= Dt) <= 0) { T = 0.09f; MobaFlux::Sillage(X, X->Style, X->GetActorLocation() + FVector(0, 0, 55), FVector(0, 0, 1), X->Couleur, 0.8f + 0.3f * X->Age); } };
			Z->Fin = [M, H, Ab](AMobaZone* X) { AMobaHero* Me = M.Get(); if (!Me) { return; } if (Me->PZ[0] == X) { Me->PhaseT[0] = 0; } FMobaHit Y = H; const float K = FMath::Min(1.f, X->Age / 2.5f); Y.Damage *= 1 + 0.5f * K; Y.SlowPct *= 1 + 0.5f * K; Me->Eclate(X->GetActorLocation(), Ab.Radius, Y, Ab.Color, true); };
		}
		Son(TEXT("S_Impact")); return true;
	case 731: PT[1] = 2.5f; PN[1] = 1; PT[2] = 5; Benit(this); Son(TEXT("S_Buff")); return true;
	case 732: Percute(Where, Ab, 95, false, [H, Ab](AMobaHero* X, AMobaUnit* U) { if (!U) { return; } X->Eclate(X->GetActorLocation(), Ab.Radius, H, Ab.Color, true); X->Cooldown[2] = FMath::Max(0.f, X->Cooldown[2] - 3); }); return true;
	case 733: H.PousseDe = Sol; return false;

	// ----------------------------------------------------------------- Ferrante
	case 740: { const TArray<AMobaUnit*> L = Bande(Ici, Dir, Ab.Range, Ab.Radius); if (L.Num() == 1) { H.Damage *= 1.5f; } Balaye(Dir, Ab.Range, Ab.Radius, H); MobaFlux::Onde(this, St, Ici + Dir * Ab.Range * 0.7f, Ab.Radius * 1.2f, C, true); G->ShakeCamera(Ici, 0.5f); Son(TEXT("S_Boom"), 0.7f); return true; }
	case 741: Protege(this, Bouclier + PN[1] * 0.8f, Ab.BuffDur); PN[1] = 0; Ouvre(1, 1, Ab.BuffDur); Benit(this); Son(TEXT("S_Buff")); return true;
	case 742: H.PousseDe = Ici; if (AMobaZone* Z = AMobaZone::Pose(this, Ground() + Dir * Ab.Range, 40, 0.5f, C, ObjS(TEXT("SM_P_MainFantome")), 1, Dir.Rotation().Yaw + 180)) { Z->Avance = [Dir](AMobaZone* X, float Dt) { X->SetActorLocation(X->GetActorLocation() - Dir * 900 * Dt); }; } Balaye(Dir, Ab.Range, Ab.Radius, H); Son(TEXT("S_Slash"), 0.8f); return true;
	case 743:
		if (Vise)
		{
			if (!Vise->IsHero()) { Rembourse(3, TEXT("Visez un champion")); return true; } Vise->TakeHit(this, H); if (Vise->bDead) { return true; } const FVector Mi = (Ground() + Vise->Ground()) * 0.5f; Duel = Vise; DuelT = 7; Vise->Duel = this; Vise->DuelT = 7;
			if (AMobaZone* Z = AMobaZone::Pose(this, Mi, Ab.Radius, 7, C))
			{
				PZ[0] = Z; Z->bEffets = false; Z->Avance = [M, V, T = 0.f](AMobaZone* X, float Dt) mutable
				{
					AMobaHero* Me = M.Get(); AMobaUnit* U = V.Get(); if (!Me || !U || Me->bDead || U->bDead) { X->Finit(); return; } for (AMobaUnit* W : { (AMobaUnit*)Me, U }) { const FVector D = W->GetActorLocation() - X->GetActorLocation(); const float L = D.Size2D(), Lm = X->Rayon - 45; if (L > Lm) { const FVector P = X->GetActorLocation() + D.GetSafeNormal2D() * Lm; W->SetActorLocation(FVector(P.X, P.Y, W->GetActorLocation().Z)); } }
					if ((T -= Dt) <= 0) { T = 0.03f; for (int32 i = 0; i < 3; ++i) { const FVector D = FVector(1, 0, 0).RotateAngleAxis(FMath::FRandRange(0.f, 360.f), FVector::UpVector); MobaFlux::Sillage(X, X->Style, X->GetActorLocation() + D * X->Rayon + FVector(0, 0, FMath::FRandRange(0.f, 160.f)), FVector(0, 0, 1), X->Couleur, 1.4f); } }
				};
				Z->Fin = [M, V](AMobaZone*) { if (M.IsValid()) { M->DuelT = 0; } if (V.IsValid()) { V->DuelT = 0; } };
			}
			MobaFlux::Onde(this, St, Mi, Ab.Radius, C, true); G->ShakeCamera(Mi, 1.f); Son(TEXT("S_Boom"), 0.9f);
		}
		return true;

	// ----------------------------------------------------------------- Kahiko
	case 750: if (Vise) { H.Suite = [M](AMobaUnit*) { if (M.IsValid()) { M->Accelere(0.3f, 3); } }; Fleche(Ici + Dir * 60, Vise, H, Ab.Speed, ModS(TEXT("SM_P_GaletLave")), 1.6f); Son(TEXT("S_Cast")); } return true;
	case 751: { PT[1] = Ab.BuffDur; FMobaStats B; B.Armor = 15 + 10 * R; Donne(QCroute, B, Ab.BuffDur); Benit(this); Son(TEXT("S_Buff")); return true; }
	case 752: H.Damage += 0.4f * Stats.Armor; H.Suite = [](AMobaUnit* U) { FMobaStats B; B.AS = -0.35f; U->Donne(QLenteur, B, 3); }; for (int32 i = 0; i < 8; ++i) { MobaFlux::Pas(this, Ground() + FVector(Ab.Radius * 0.6f, 0, 0).RotateAngleAxis(i * 45.f, Haut3), 1.7f); } G->ShakeCamera(Ici, 0.4f); return false;
	case 753: InarretT = FMath::Max(InarretT, 0.9f); return false;

	// ----------------------------------------------------------------- Gudrun
	case 760: if (AMobaProjectile* P = Trait(Ici, Dir, H, Ab, ModS(TEXT("SM_P_BlocMur")))) { P->Tourne = 300; P->Fin = [M, N](AMobaProjectile* X) { if (M.IsValid()) { M->Rempart(X->GetActorLocation(), N, 70, 4, TEXT("SM_P_BlocMur"), false); } }; } Son(TEXT("S_Impact"), 0.8f); return true;
	case 761: { AMobaUnit* T = Vise ? Vise : this; FMobaStats B; B.Armor = B.MR = 10 + 8 * R; const AMobaUnit* E = Proche(T->GetActorLocation(), 1000, true); if (T != this) { T->Donne(QMur, B, Ab.BuffDur); Benit(T); if (RootT <= 0) { Fonce(T->GetActorLocation() + (E ? VersS(T, E) : VersS(this, T) * -1) * 95, 1100, Ab.Speed, Ab, nullptr); } } Donne(QMur, B, Ab.BuffDur); Benit(this); Son(TEXT("S_Buff")); return true; }
	case 762: Rempart(Sol, N, 190 + 15 * R, 3.5f, TEXT("SM_P_PorteMur"), true); for (int32 i = -3; i <= 3; ++i) { MobaFlux::Pas(this, Sol + N * i * 60, 2.f); } G->ShakeCamera(Sol, 0.6f); Son(TEXT("S_Boom"), 0.7f); return true;
	case 763: if (AMobaProjectile* P = Trait(Ici, Dir, H, Ab)) { P->Avance = [M, L = 0.f](AMobaProjectile* X, float Dt) mutable { if ((L -= X->Speed * Dt) <= 0 && M.IsValid()) { L = 210; const FVector Q = X->GetActorLocation(); M->Champ(Q, 150, 3.5f, 0.5f, [](AMobaHero*, AMobaUnit* U) { U->Ralentit(0.45f, 0.7f); }); for (int32 i = 0; i < 3; ++i) { MobaFlux::Pas(X, Q + FVector(FMath::FRandRange(-90.f, 90.f), FMath::FRandRange(-90.f, 90.f), 0), 2.2f); } } }; } G->ShakeCamera(Ici, 1.2f); Son(TEXT("S_Boom"), 1.f); return true;

	// ----------------------------------------------------------------- Sigebert
	case 770: if (RootT > 0) { Rembourse(0, TEXT("Immobilisé")); return true; } InarretT = FMath::Max(InarretT, 0.6f); Percute(Where, Ab, 105, true, [H, Ab](AMobaHero* X, AMobaUnit* U) { X->Eclate(X->GetActorLocation(), Ab.Radius + (U ? 60 : 0), H, Ab.Color, U != nullptr); if (U && !U->bDead) { X->OrderAttack(U); } }); return true;
	case 771: for (AMobaUnit* U : Eventail(Dir, Ab.Range, Ab.Angle)) { U->TakeHit(this, H); } Gerbe(Ab.Range, Ab.Angle, 1.3f); PlayAttackAnim(0.4f); Son(TEXT("S_Slash"), 0.7f); PlusTard(0.45f, [H, Ab](AMobaHero* X) { if (X->bDead) { return; } FMobaHit Y = H; Y.Damage *= 1.4f; Y.SlowDur = 1.5f; X->PlayAttackAnim(0.4f); X->Eclate(X->GetActorLocation(), Ab.Range * 0.85f, Y, Ab.Color, false); }); return true;
	case 772: if (Vise) { if (Vise->Marque(this, QGlace) < 3) { Rembourse(2, TEXT("Il faut trois marques")); return true; } Vise->Demarquer(this, QGlace); Vise->Marquer(this, QGlaceFin, 6); Vise->TakeHit(this, H); MobaFlux::Onde(this, St, Vise->GetActorLocation(), 130, C, true); Son(TEXT("S_Impact"), 0.9f); } return true;
	case 773: if (AMobaProjectile* P = Trait(Ici, Dir, H, Ab, ModS(TEXT("SM_P_BouletRoi")))) { P->bHerosSeul = true; P->Tourne = 500; P->Touche = [M](AMobaProjectile* X, AMobaUnit* U) { if (M.IsValid()) { M->GM()->ShakeCamera(U->GetActorLocation(), 0.8f); } }; } Son(TEXT("S_Boom"), 0.7f); return true;

	// ----------------------------------------------------------------- Moussa
	case 780: PT[0] = Ab.BuffDur; Ouvre(0, 1, Ab.BuffDur); Benit(this); Son(TEXT("S_Dash")); return true;
	case 781: { PT[1] = Ab.BuffDur; FMobaStats B; B.Armor = 25 + 14 * R; B.MR = 10 + 6 * R; Donne(QLaine, B, Ab.BuffDur); Benit(this); Son(TEXT("S_Buff")); return true; }
	case 783: Fonce(Where, Ab.Range, Ab.Speed, Ab, [H, Ab](AMobaHero* X) { for (int32 i = 0; i < 4; ++i) { X->PlusTard(0.01f + 0.5f * i, [H, Ab, i](AMobaHero* Y) { if (Y->bDead) { return; } FMobaHit Z = H; if (i == 0) { Z.CC[ECC::Air] = 0.6f; } Y->Eclate(Y->GetActorLocation(), Ab.Radius, Z, Ab.Color, true); MobaFlux::Foudre(Y, Y->GetActorLocation() + FVector(0, 0, 700), Y->GetActorLocation(), Ab.Color); Y->GM()->ShakeCamera(Y->GetActorLocation(), 0.7f); }); } }); return true;

	// ----------------------------------------------------------------- Nacre
	case 791: PT[0] = Ab.BuffDur; if (AMobaZone* Z = AMobaZone::Pose(this, Ground(), Ab.Radius, Ab.BuffDur, C)) { Z->Suit = this; } Benit(this); Son(TEXT("S_Buff")); return true;
	case 792: Protege(this, 0.03f * Stats.HP, Ab.BuffDur); Allies(Ici, Ab.Radius, [&](AMobaHero* X) { if (X != this) { Protege(X, 0.025f * Stats.HP, Ab.BuffDur); } }); for (AMobaUnit* U : G->EnemiesInRadius(Team, Ici, Ab.Radius)) { if (!U->IsStructure()) { U->Ralentit(Ab.SlowPct, Ab.SlowDur); } } return false;
	case 793:
		H.PousseDe = Sol; Eclate(Sol, Ab.Radius, H, C, true); for (int32 i = 0; i < 8; ++i) { const FVector D = FVector(1, 0, 0).RotateAngleAxis(i * 45.f, Haut3); if (AMobaZone* Z = AMobaZone::Pose(this, Sol + D * Ab.Radius * 0.96f, 40, 4, C)) { Z->Axe = LatS(D); Z->DemiLong = Ab.Radius * 0.42f; Z->bArrete = true; } }
		if (AMobaZone* Z = AMobaZone::Pose(this, Sol, Ab.Radius, 4, C)) { Z->Avance = [T = 0.f](AMobaZone* X, float Dt) mutable { if ((T -= Dt) <= 0) { T = 0.03f; for (int32 i = 0; i < 3; ++i) { const float A0 = FMath::FRandRange(0.f, 360.f), B0 = FMath::FRandRange(0.f, 80.f); const FVector D = FVector(1, 0, 0).RotateAngleAxis(A0, FVector::UpVector); MobaFlux::Sillage(X, X->Style, X->GetActorLocation() + D * X->Rayon * FMath::Cos(FMath::DegreesToRadians(B0)) + FVector(0, 0, X->Rayon * 0.6f * FMath::Sin(FMath::DegreesToRadians(B0))), LatS(D), X->Couleur, 1.f); } } }; } Son(TEXT("S_Boom"), 0.8f); return true;

	// ----------------------------------------------------------------- Hector
	case 800: H.Suite = [M](AMobaUnit* U) { if (M.IsValid()) { U->Marquer(M.Get(), QPeurR, 5, 1, 1); } }; return false;
	case 801: OrderStop(); CanalT = 2.1f; PN[0] = 1; MobaFlux::Onde(this, St, Ici, Ab.Radius, C); Son(TEXT("S_Cast"), 0.8f); return true;
	case 802: H.Suite = [M, Sol](AMobaUnit* U) { if (M.IsValid() && FVector::Dist2D(U->GetActorLocation(), Sol) < 120) { U->TakeHit(M.Get(), CtrlCC(ECC::Silence, 1.25f)); } }; return false;
	case 803:
	{
		SautEclair(Where, Ab.Range); PT[0] = 5; PN[4] = 0; const FVector P = GetActorLocation(); for (AMobaUnit* U : G->EnemiesInRadius(Team, P, Ab.Radius)) { if (U->IsStructure()) { continue; } U->Marquer(this, QPeurR, 5, 1, 1); FMobaHit X = CtrlCC(ECC::Peur, 1.25f + 0.1f * R); X.Damage = H.Damage; X.bMagic = true; U->TakeHit(this, X); } if (AMobaZone* Z = AMobaZone::Pose(this, P, Ab.Radius, 5, C)) { Z->Suit = this; } MobaFlux::Onde(this, St, P, Ab.Radius, C, true); G->ShakeCamera(P, 1.f); Son(TEXT("S_Boom"), 0.9f); return true;
	}

	// ----------------------------------------------------------------- Celestine
	case 810: Salve(ModS(TEXT("SM_P_Abeille"))); return true;
	case 811: { AMobaUnit* T = Vise ? Vise : this; Soigne(T, Soin * (2 - PvS(T))); Benit(T); Son(TEXT("S_Buff")); return true; }
	case 813: { H.PousseDe = Sol; Eclate(Sol, Ab.Radius, H, C, true); if (AMobaZone* Z = Champ(Sol, Ab.Radius, 5, 0.5f, nullptr, TEXT("SM_P_Abeille"), 0, true)) { Z->Hauteur = 150; Z->Tourne = 60; Z->Modele->SetRelativeScale3D(FVector(5)); const float K = Soin * 0.5f; Z->Allie = [M, K](AMobaZone*, AMobaUnit* U) { if (M.IsValid() && U->IsHero()) { M->Soigne(U, K); } }; } Son(TEXT("S_Boom"), 0.6f); return true; }

	// ----------------------------------------------------------------- Bram
	case 821:
		if (AMobaZone* Z = Champ(Sol, Ab.Radius, 10, 1, nullptr, TEXT("SM_P_Assiette"), QRation)) { Z->bEffets = false; const float K = Soin, Ms = Ab.BuffMS, Du = Ab.BuffDur; Z->Avance = [M, K, Ms, Du](AMobaZone* X, float) { AMobaHero* Me = M.Get(); if (!Me || X->Age < 0.35f || X->Reste <= 0) { return; } for (AMobaHero* U : Me->GM()->Heroes) { if (U && !U->bDead && U->Team == X->Team && PvS(U) < 0.95f && FVector::Dist2D(U->GetActorLocation(), X->GetActorLocation()) < 115) { Me->Soigne(U, K); U->Accelere(Ms, Du); MobaFlux::Onde(X, X->Style, X->GetActorLocation(), 90, X->Couleur, true); Moba::Sound(X, TEXT("S_Buff"), X->GetActorLocation(), 0.5f); X->Finit(); return; } } }; } Son(TEXT("S_Impact"), 0.4f); return true;
	case 822: { AMobaUnit* T = Vise ? Vise : this; T->Marquer(this, QPiment, Ab.BuffDur, 1, 1); FMobaStats B; B.AD = 6 + 5 * R; B.AP = 10 + 8 * R; T->Donne(QPiment, B, Ab.BuffDur); Benit(T); Son(TEXT("S_Buff")); return true; }
	case 823: { const float K = Soin; Champ(Sol, Ab.Radius, 4, 0.2f, nullptr, TEXT("SM_P_Assiette"), 0, true); if (AMobaZone* Z = AMobaZone::Pose(this, Sol, Ab.Radius, 4, C)) { Z->Periode = 0.1f; Z->Allie = [](AMobaZone*, AMobaUnit* U) { if (AMobaHero* X = Cast<AMobaHero>(U)) { X->PlancherT = 0.35f; X->PlancherPV = FMath::Max(1.f, 0.1f * X->Stats.HP); } }; Z->Fin = [M, K](AMobaZone* X) { if (!M.IsValid()) { return; } for (AMobaHero* U : M->GM()->Heroes) { if (U && !U->bDead && U->Team == X->Team && FVector::Dist2D(U->GetActorLocation(), X->GetActorLocation()) < X->Rayon + 40) { M->Soigne(U, K); } } MobaFlux::Onde(X, X->Style, X->GetActorLocation(), X->Rayon, X->Couleur, true); }; } Son(TEXT("S_Buff"), 0.9f); return true; }

	// ----------------------------------------------------------------- Yumeko
	case 830:
	{
		const AMobaUnit* De = Hote83(); if (AMobaProjectile* P = Trait(De->GetActorLocation(), Dir, H, Ab)) { P->Avance = [M, Age = 0.f](AMobaProjectile* X, float Dt) mutable { AMobaHero* Me = M.Get(); if (!Me) { return; } Age += Dt; const FVector Ve = (Me->Curs() - X->GetActorLocation()).GetSafeNormal2D(), D = X->GetActorForwardVector().GetSafeNormal2D(); if (!Ve.IsNearlyZero() && FVector::Dist2D(Me->Curs(), X->GetActorLocation()) > 60) { const float E = FMath::FindDeltaAngleDegrees(D.Rotation().Yaw, Ve.Rotation().Yaw); X->Vers(D.RotateAngleAxis(FMath::Clamp(E, -260 * Dt, 260 * Dt), FVector::UpVector)); } if (Age > 1) { X->Hit.SlowPct = 0.6f; X->Hit.SlowDur = 1.6f; X->Speed = FMath::Min(1300.f, X->Speed + 500 * Dt); } }; } Son(TEXT("S_Cast")); return true;
	}
	case 831: if (!Vise || Vise == this) { Rembourse(1, TEXT("Visez un allié")); return true; } PN[0] = 1; PU[0] = Vise; Ouvre(1, 1, 600); OrderStop(); IntouchT = 0.2f; MobaFlux::Impact(this, St, Ici, Haut3, C, 1.2f); Benit(Vise); Son(TEXT("S_Dash")); return true;
	case 832: { AMobaUnit* T = Hote83(); Soigne(T, Soin); if (T != this) { Soigne(this, Soin * 0.4f); } T->Accelere(Ab.BuffMS, Ab.BuffDur); T->Cadence(Ab.BuffAS, Ab.BuffDur); Benit(T); Son(TEXT("S_Buff")); return true; }
	case 833:
	{
		TSharedPtr<TMap<uint32, int32>> Nb = MakeShared<TMap<uint32, int32>>(); for (int32 i = 0; i < 7; ++i) { PlusTard(0.02f + 0.42f * i, [H, Ab, Dir, Nb](AMobaHero* X) { if (X->bDead || X->Fige()) { return; } const FVector P = X->Hote83()->GetActorLocation(); TWeakObjectPtr<AMobaHero> W(X); if (AMobaProjectile* T = X->Trait(P, Dir, H, Ab)) { T->Touche = [W, Nb](AMobaProjectile*, AMobaUnit* U) { if (++Nb->FindOrAdd(U->GetUniqueID()) == 3 && W.IsValid() && !U->bDead) { U->TakeHit(W.Get(), CtrlS(0, 1.75f)); MobaFlux::Onde(W.Get(), W->Style(), U->GetActorLocation(), 120, W->Def().Accent, true); } }; } for (int32 j = -2; j <= 2; ++j) { MobaFlux::Sillage(X, X->Style(), P + Dir * 70 + LatS(Dir) * j * 60, Dir, Ab.Color, 1.6f); } Moba::Sound(X, TEXT("S_Cast"), P, 0.5f); }); } return true;
	}

	// ----------------------------------------------------------------- Florimond
	case 840: { FMobaStats B; B.AD = 6 + 4 * R; B.AP = 10 + 6 * R; Donne(QMarche, B, 5); if (AMobaProjectile* P = Trait(Ici, Dir, H, Ab)) { P->Croise = [M, B](AMobaProjectile*, AMobaUnit* U) { U->Donne(QMarche, B, 5); if (M.IsValid()) { MobaFlux::Impact(M.Get(), M->Style(), U->GetActorLocation() + FVector(0, 0, 50), FVector(0, 0, 1), M->Def().Accent, 0.9f); } }; } Son(TEXT("S_Cast")); return true; }
	case 841:
	{
		TArray<AMobaHero*> L; if (AMobaHero* T = Cast<AMobaHero>(Vise ? Vise : this)) { L.Add(T); } while (L.Num() < 3) { AMobaHero* B = nullptr; for (AMobaHero* X : G->Heroes) { if (X && !X->bDead && X->Team == Team && !L.Contains(X) && L.Num() && FVector::Dist2D(X->GetActorLocation(), L.Last()->GetActorLocation()) < 700 && (!B || PvS(X) < PvS(B))) { B = X; } } if (!B) { break; } L.Add(B); }
		for (int32 i = 0; i < L.Num(); ++i) { TWeakObjectPtr<AMobaUnit> W(L[i]), Av(i ? (AMobaUnit*)L[i - 1] : (AMobaUnit*)this); PlusTard(0.02f + 0.2f * i, [W, Av, Soin, C](AMobaHero* X) { if (!W.IsValid() || W->bDead) { return; } X->Soigne(W.Get(), Soin * (1.3f - 0.3f * PvS(W.Get()))); if (Av.IsValid() && Av != W) { MobaFlux::Foudre(X, Av->GetActorLocation() + FVector(0, 0, 60), W->GetActorLocation() + FVector(0, 0, 60), C); } AMobaFx::Column(X, W->GetActorLocation(), 55, 260, C, 0.6f); }); } Son(TEXT("S_Buff")); return true;
	}
	case 843: Allies(Ici, Ab.Radius + 100, [&](AMobaHero* X) { X->Cadence(Ab.BuffAS, Ab.BuffDur); Benit(X); }); return false;

	// ----------------------------------------------------------------- Solveig
	case 850: if (Vise) { if (AMobaProjectile* P = Fleche(MuzzleLocation(), Vise, H, Ab.Speed)) { P->Touche = [M, H](AMobaProjectile*, AMobaUnit* U) { if (M.IsValid()) { M->Rebond(U, H, 3, 520, NAME_None, nullptr); } }; } Son(TEXT("S_Cast")); } return true;
	case 851: { TWeakObjectPtr<AMobaUnit> W(Vise ? Vise : this); Protege(W.Get(), Bouclier, Ab.BuffDur); if (AMobaZone* Z = AMobaZone::Pose(this, W->Ground(), 95, Ab.BuffDur, C)) { Z->Suit = W; } Benit(W.Get()); Son(TEXT("S_Buff")); PlusTard(Ab.BuffDur, [W, H, Ab](AMobaHero* X) { if (W.IsValid() && !W->bDead) { X->Eclate(W->GetActorLocation(), Ab.Radius, H, Ab.Color, true); } }); return true; }
	case 852: { const float Ms = Ab.BuffMS + 0.04f * (R - 1); for (int32 i = 0; i < 6; ++i) { const FVector P = Ground() + Dir * (40 + i * Ab.Range / 5.5f); if (AMobaZone* Z = Champ(P, Ab.Radius, Ab.BuffDur + 0.06f * i, 0.2f, nullptr)) { Z->bEffets = false; Z->Allie = [Ms](AMobaZone*, AMobaUnit* U) { U->Accelere(Ms, 0.6f); }; Z->Avance = [T = 0.f](AMobaZone* X, float Dt) mutable { if ((T -= Dt) <= 0) { T = 0.09f; MobaFlux::Sillage(X, X->Style, X->GetActorLocation() + FVector(FMath::FRandRange(-95.f, 95.f), FMath::FRandRange(-95.f, 95.f), 10), FVector(0, 0, 1), X->Couleur, 1.1f); } }; } } Son(TEXT("S_Dash")); return true; }
	case 853:
	{
		AMobaHero* T = nullptr; float BD = Ab.Range + 60; for (AMobaHero* X : G->Heroes) { if (X && X->bDead && X->Team == Team && X != this && X->RespawnT > 1) { const float D = FVector::Dist2D(X->GetActorLocation(), Ici); if (D < BD) { BD = D; T = X; } } }
		if (T) { MobaFlux::Onde(this, St, T->GetActorLocation(), 300, C, true); T->Releve(Soin); } else if (AMobaHero* X = Cast<AMobaHero>(Vise ? Vise : this)) { X->RenaitT = Ab.BuffDur; X->RenaitPV = Soin; if (AMobaZone* Z = AMobaZone::Pose(this, X->Ground(), 95, Ab.BuffDur, C)) { Z->Suit = X; } Benit(X); } Son(TEXT("S_Buff"), 1.f); return true;
	}

	// ----------------------------------------------------------------- Nayeli
	case 860: case 863:
	{
		const bool bUlt = Slot == 3; const float Rr = Ab.Radius; PlusTard(Ab.Delay, [Sol, Rr, bUlt](AMobaHero* X)
		{
			X->Eclot86(Sol, Rr, EPet::Plante); if (!bUlt) { return; } for (const TWeakObjectPtr<AMobaPet>& P : X->Compagnons) { if (P.IsValid() && !P->bDead && (P->Type == EPet::Plante || P->Type == EPet::Liane) && FVector::Dist2D(P->GetActorLocation(), Sol) < Rr) { P->Stats.AS *= 1.7f; P->HP = P->Stats.HP; P->Duree = 10; P->SetActorScale3D(FVector(1.35f)); MobaFlux::Impact(X, X->Style(), P->GetActorLocation(), FVector(0, 0, 1), X->Def().Accent, 1.3f); } }
		}); return false;
	}
	case 861: Graine86(Sol); MobaFlux::Pas(this, Sol, 1.f); Son(TEXT("S_Impact"), 0.4f); return true;
	case 862: if (AMobaProjectile* P = Trait(Ici, Dir, H, Ab)) { P->Avance = [M](AMobaProjectile* X, float) { if (M.IsValid()) { M->Eclot86(X->GetActorLocation(), 110, EPet::Liane); } }; } Son(TEXT("S_Cast")); return true;

	// ----------------------------------------------------------------- Absalon
	case 870: Salve(ModS(TEXT("SM_P_Menottes"))); return true;
	case 871: { AMobaUnit* T = Vise ? Vise : this; T->Purifie(false); Protege(T, Bouclier, Ab.BuffDur, true); T->Marquer(this, QNoir, Ab.BuffDur, 1, 1); T->InarretT = FMath::Max(T->InarretT, 0.2f); Benit(T); Son(TEXT("S_Buff")); return true; }
	case 872: H.bZone = true; Champ(Sol, Ab.Radius, 5, 0.5f, [H](AMobaHero* X, AMobaUnit* U) { FMobaHit Y = H; Y.Damage *= 2 - PvS(U); U->TakeHit(X, Y); }, nullptr, 0, true); Son(TEXT("S_Cast"), 0.8f); return true;
	case 873: { const float Max = Ab.Radius + 60; for (AMobaUnit* U : G->EnemiesInRadius(Team, Ici, Ab.Radius)) { if (!U->IsHero()) { continue; } U->TakeHit(this, H); Lien(U, 3, Max, [H](AMobaHero* X, AMobaUnit* Q) { FMobaHit Y = H; Y.SlowDur = 0; Y.Stun = 1.5f; Q->TakeHit(X, Y); MobaFlux::Onde(X, X->Style(), Q->GetActorLocation(), 140, X->Def().Accent, true); Moba::Sound(X, TEXT("S_Boom"), Q->GetActorLocation(), 0.7f); }); } MobaFlux::Onde(this, St, Ici, Ab.Radius, C, true); G->ShakeCamera(Ici, 0.9f); Son(TEXT("S_Boom"), 0.8f); return true; }

	// ----------------------------------------------------------------- Maelle
	case 880: PlusTard(Ab.Delay, [Sol, Ab](AMobaHero* X) { for (AMobaHero* Y : X->GM()->Heroes) { if (Y && !Y->bDead && Y->Team == X->Team && FVector::Dist2D(Y->GetActorLocation(), Sol) < Ab.Radius + 60) { Y->Accelere(0.15f, 1.5f); } } }); return false;
	case 881: { TSharedPtr<TSet<uint32>> Vus = MakeShared<TSet<uint32>>(); AMobaUnit* T = Vise ? Vise : this; Vus->Add(T->GetUniqueID()); Soigne(T, Soin); T->Accelere(0.15f + 0.0003f * AP, 1.5f); Benit(T); const FVector P = T->GetActorLocation(); PlusTard(0.28f, [P, Vus](AMobaHero* X) { X->Ressac88(P, false, 2, Vus); }); Son(TEXT("S_Buff")); return true; }
	case 882: { AMobaUnit* T = Vise ? Vise : this; T->Demarquer(this, QBenit); T->Marquer(this, QBenit, Ab.BuffDur, 3); T->Accelere(0.15f, 1.5f); Benit(T); Son(TEXT("S_Buff")); return true; }
	case 883: if (AMobaProjectile* P = Trait(Ici - Dir * 120, Dir, H, Ab)) { P->Croise = [](AMobaProjectile*, AMobaUnit* U) { U->Accelere(0.4f, 2.5f); }; P->Avance = [N, Dir, C, St, Lg = Ab.Radius, T = 0.f](AMobaProjectile* X, float Dt) mutable { if ((T -= Dt) <= 0) { T = 0.035f; for (int32 i = 0; i < 6; ++i) { const float L = FMath::FRandRange(-1.f, 1.f); MobaFlux::Sillage(X, St, X->GetActorLocation() + N * L * Lg - Dir * 60 * L * L + FVector(0, 0, FMath::FRandRange(-70.f, 120.f)), Dir, C, 2.2f); } } }; } G->ShakeCamera(Ici, 1.f); Son(TEXT("S_Boom"), 0.9f); return true;

	// ----------------------------------------------------------------- Tancrede
	case 890: { const float K = Soin + 0.01f * Stats.HP; TSet<AMobaHero*> Faits; auto De = [&](const FVector& P) { Allies(P, Ab.Radius, [&](AMobaHero* X) { if (!Faits.Contains(X)) { Faits.Add(X); Soigne(X, K); Benit(X); } }); MobaFlux::Onde(this, St, P, Ab.Radius, C); }; De(Ici); if (PT[1] > 0 && PU[0].IsValid()) { De(PU[0]->GetActorLocation()); } Son(TEXT("S_Buff")); return true; }
	case 891: { AMobaUnit* T = Vise ? Vise : this; PU[0] = T; PT[1] = 9; Protege(T, Bouclier, Ab.BuffDur); FMobaStats B; B.Armor = 8 + 5 * R; T->Donne(QLienA, B, 9); Benit(T); if (T != this) { MobaFlux::Foudre(this, Ici + FVector(0, 0, 50), T->GetActorLocation() + FVector(0, 0, 50), C); } Son(TEXT("S_Buff")); return true; }
	case 892:
	{
		auto Trace60 = [this, St, C, Dir, Ab](const FVector& P) { for (float x = 60; x < Ab.Range; x += 100) { MobaFlux::Prepare(this, St, P + Dir * x, Ab.Radius, C, 0.9f); } }; Trace60(Ground()); if (PT[1] > 0 && PU[0].IsValid()) { Trace60(PU[0]->Ground()); } Son(TEXT("S_Cast"));
		PlusTard(1, [H, Ab, Dir](AMobaHero* X)
		{
			TArray<FVector> Ps; if (!X->bDead) { Ps.Add(X->GetActorLocation()); } if (X->PT[1] > 0 && X->PU[0].IsValid() && !X->PU[0]->bDead) { Ps.Add(X->PU[0]->GetActorLocation()); } TSet<AMobaUnit*> Vus;
			for (const FVector& P : Ps) { for (AMobaUnit* U : X->Bande(P, Dir, Ab.Range, Ab.Radius)) { if (!Vus.Contains(U)) { Vus.Add(U); U->TakeHit(X, H); } } for (float x = 60; x < Ab.Range; x += 120) { MobaFlux::Impact(X, X->Style(), P + Dir * x + FVector(0, 0, 25), Dir, Ab.Color, 1.3f); } for (int32 i = -1; i <= 1; ++i) { MobaFlux::Foudre(X, P + LatS(Dir) * i * 30 + FVector(0, 0, 40), P + Dir * Ab.Range + LatS(Dir) * i * 30 + FVector(0, 0, 40), Ab.Color); } Moba::Sound(X, TEXT("S_Boom"), P, 0.7f); }
		}); return true;
	}
	case 893:
		if (AMobaZone* Z = AMobaZone::Pose(this, Ground(), Ab.Radius, 2.5f, C)) { Z->Suit = this; } Benit(this); Son(TEXT("S_Cast"), 0.9f); PlusTard(2.5f, [Ab](AMobaHero* X)
		{
			TArray<FVector> Ps; if (!X->bDead) { Ps.Add(X->GetActorLocation()); } if (X->PT[1] > 0 && X->PU[0].IsValid()) { Ps.Add(X->PU[0]->GetActorLocation()); } for (const FVector& P : Ps) { for (AMobaHero* Y : X->GM()->Heroes) { if (Y && !Y->bDead && Y->Team == X->Team && FVector::Dist2D(Y->GetActorLocation(), P) < Ab.Radius + 40) { Y->ProtegeT = FMath::Max(Y->ProtegeT, 2.5f); AMobaFx::Column(X, Y->GetActorLocation(), 70, 420, Ab.Color, 2.4f); } } MobaFlux::Onde(X, X->Style(), P, Ab.Radius, Ab.Color, true); } Moba::Sound(X, TEXT("S_Buff"), X->GetActorLocation(), 1.f);
		}); return true;
	default: return false;
	}
}

/** Les graines touchees deviennent des plantes. */
void AMobaHero::Eclot86(const FVector& P, float R, EPet Sorte)
{
	TArray<FVector> L; for (const TWeakObjectPtr<AMobaZone>& Z : Posees) { if (Z.IsValid() && Z->Code == QGraine && Z->Reste > 0 && FVector::Dist2D(Z->GetActorLocation(), P) < R + 30) { L.Add(Z->GetActorLocation()); Z->Code = 0; Z->Finit(); } } for (const FVector& Q : L) { AMobaPet::Invoque(this, Sorte, Q, 8, FMath::Max(1, Rank[Sorte == EPet::Plante ? 0 : 2])); }
}

// =====================================================================================
//  Relances
// =====================================================================================
bool AMobaHero::Relance60(int32 Slot, const FVector& Where, AMobaUnit* Vise)
{
	AMobaGameMode* G = GM(); const FMobaAbility Ab = Sort(Slot); const FVector Ici = GetActorLocation(), Off(Where.X - Ici.X, Where.Y - Ici.Y, 0); FVector Dir = Off.GetSafeNormal2D(); if (Dir.IsNearlyZero()) { Dir = GetActorForwardVector(); } const int32 St = Style(); const FLinearColor C = Ab.Color; TWeakObjectPtr<AMobaHero> M(this);
	switch (HeroIdx * 10 + Slot)
	{
	case 313: { PhaseT[3] = 0; PT[0] = 0; FMobaHit H = CoupS(this, 3); H.Damage *= 0.55f; H.bZone = true; H.SlowPct = 0.6f; H.SlowDur = 1.5f; Eclate(Ici, Ab.Radius, H, C, true); G->ShakeCamera(Ici, 0.9f); return true; }
	case 320: case 730: if (!PZ[0].IsValid()) { PhaseT[Slot] = 0; return false; } PZ[0]->Finit(); PhaseT[Slot] = 0; return true;
	case 350:
	{
		AMobaZone* Z = PZ[0].Get(); PhaseT[0] = 0; if (!Z) { return false; } const FVector P = Z->GetActorLocation(); Z->Finit(); FMobaAbility X = Ab; X.Range = 1900; const FMobaHit H = CoupS(this, 0); const float D0 = H.Damage;
		if (AMobaProjectile* T = Trait(P + FVector(0, 0, 60), (FVector(Where.X, Where.Y, 0) - FVector(P.X, P.Y, 0)).GetSafeNormal2D(), H, X, ModS(TEXT("SM_P_Perle")))) { T->Avance = [P, D0](AMobaProjectile* Y, float) { Y->Hit.Damage = D0 * (1 + 1.5f * FMath::Clamp((float)FVector::Dist2D(P, Y->GetActorLocation()) / 1400, 0.f, 1.f)); }; } Moba::Sound(this, TEXT("S_Cast"), P, 0.8f); return true;
	}
	case 390:
	{
		AMobaPet* E = Premier(EPet::Pantin); if (!E) { return false; } PhaseT[0] = 0; const FVector D = VersS(this, E); const float L = FVector::Dist2D(Ici, E->GetActorLocation()); FMobaHit H = CoupS(this, 0); H.Damage *= 0.9f; for (AMobaUnit* U : Bande(Ici, D, L, 75)) { U->TakeHit(this, H); } for (int32 i = -1; i <= 1; ++i) { MobaFlux::Foudre(this, Ici + LatS(D) * i * 18 + FVector(0, 0, 50), E->GetActorLocation() + LatS(D) * i * 18 + FVector(0, 0, 50), C); }
		for (float x = 100; x < L; x += 150) { MobaFlux::Entaille(this, Ici + D * x + FVector(0, 0, 40), D, C, 1.4f); } Moba::Sound(this, TEXT("S_Slash"), Ici, 0.8f); return true;
	}
	case 411: if (RootT > 0) { return false; } PhaseT[1] = 0; if (PZ[0].IsValid()) { PZ[0]->Finit(); } MobaFlux::Impact(this, St, Ici, FVector(0, 0, 1), C, 1.2f); return SautEclair(Lieux[1], 5000);
	case 413: { AMobaUnit* T = nullptr; if (Ab.Type == EMobaCast::Unit || Ab.Type == EMobaCast::Ally) { T = CibleSort(3, Where, Vise); if (!T && Ab.Type == EMobaCast::Ally) { T = this; } if (!T || (T != this && EdgeDist(T) > Ab.Range + 40)) { return false; } } if (Ab.Type != EMobaCast::Buff) { FaceTo(Where, 0); } PlayAttackAnim(0.4f); Execute(3, Where, T); PhaseT[3] = 0; Vole = -1; return true; }
	case 463: PT[2] = 0; PhaseT[3] = 0; RootT = 0; return true;
	case 473: PT[1] = 0; PhaseT[3] = 0; return true;
	case 512: { AMobaUnit* U = PU[1].Get(); PhaseT[2] = 0; if (!U || U->bDead || RootT > 0 || EdgeDist(U) > 1500) { return false; } FMobaHit H = CoupS(this, 2); H.Damage *= 0.7f; Bondit(U, H, Ab); return true; }
	case 513: { AMobaUnit* T = CibleSort(3, Where, Vise); if (!T || RootT > 0 || EdgeDist(T) > Ab.Range + 80) { return false; } PhaseT[3] = 0; FMobaHit H = CoupS(this, 3); H.Damage *= 1 + 2 * (1 - PvS(T)); const FVector D = VersS(this, T); TWeakObjectPtr<AMobaUnit> W(T); Fonce(T->GetActorLocation() + D * 190, 1200, Ab.Speed, Ab, nullptr); PlusTard(0.14f, [W, H](AMobaHero* X) { if (W.IsValid() && !W->bDead) { W->TakeHit(X, H); MobaFlux::Entaille(X, W->GetActorLocation() + FVector(0, 0, 30), X->GetActorForwardVector(), X->Def().Accent, 2.6f); Moba::Sound(X, TEXT("S_Boom"), W->GetActorLocation(), 0.6f); } }); return true; }
	case 521: { PhaseT[1] = 0; if (AMobaPet* E = Cast<AMobaPet>(PU[0].Get())) { E->Duree = 0.05f; } MobaFlux::Impact(this, St, Ici, FVector(0, 0, 1), C, 1.3f); return SautEclair(Lieux[1], 6000); }
	case 583: { AMobaUnit* T = CibleSort(3, Where, Vise); if (!T || !T->IsHero() || RootT > 0 || EdgeDist(T) > Ab.Range) { return false; } PhaseT[3] = 0; const FMobaHit H = CoupS(this, 3); const FVector D = VersS(this, T); TWeakObjectPtr<AMobaUnit> W(T); InarretT = FMath::Max(InarretT, 0.5f); Fonce(T->GetActorLocation() - D * (T->Radius() + 60), 2700, Ab.Speed, Ab, [W, H](AMobaHero* X) { AMobaUnit* U = W.Get(); if (!U || U->bDead) { return; } if (X->EdgeDist(U) < 500) { U->TakeHit(X, H); MobaFlux::Onde(X, X->Style(), U->GetActorLocation(), 150, X->Def().Accent, true); } if (!U->bDead) { X->OrderAttack(U); } }); return true; }
	case 591: PN[1] = FMath::Clamp((int32)PN[3], 0, 2) + 1; PT[0] = 6; PhaseT[1] = 0; if (PZ[0].IsValid()) { PZ[0]->Finit(); } AttackCD = 0; { static const FLinearColor De[3] = { FLinearColor(0.2f, 0.5f, 1), FLinearColor(1, 0.2f, 0.15f), FLinearColor(1, 0.78f, 0.2f) }; MobaFlux::Impact(this, 0, Ici + FVector(0, 0, 130), FVector(0, 0, 1), De[(int32)PN[1] - 1], 1.6f); } Moba::Sound(this, TEXT("S_Impact"), Ici, 0.5f); return true;
	case 593: { FVector P; if (RootT > 0 || !Moba::ProjectToNav(this, Ground() + Off.GetClampedToMaxSize(Ab.Range), P, 700)) { return false; } Lieux[0] = P; PhaseT[3] = 0; OrderStop(); PT[1] = 1.5f; CanalT = 1.8f; Moba::Sound(this, TEXT("S_Buff"), Ici, 0.7f); return true; }
	case 630: { AMobaUnit* U = PU[0].Get(); PhaseT[0] = 0; if (!U || U->bDead || RootT > 0) { return false; } FMobaHit H = CoupS(this, 0); H.Damage *= 0.7f + 0.8f * (1 - PvS(U)); Bondit(U, H, Ab); return true; }
	case 631: { PhaseT[1] = 0; FMobaStats B; B.LifeSteal = B.Omni = 0.06f + 0.03f * Rank[1]; Donne(QGardeB, B, 4); MobaFlux::Onde(this, St, Ici, 110, C, true); Moba::Sound(this, TEXT("S_Buff"), Ici, 0.5f); return true; }
	case 632: PhaseT[2] = 0; for (AMobaUnit* U : G->EnemiesInRadius(Team, Ici, 700)) { if (U->Marque(this, QTremble) > 0) { U->Ralentit(Ab.SlowPct + 0.06f * Rank[2], Ab.SlowDur); MobaFlux::Pas(this, U->Ground(), 1.6f); } } MobaFlux::Onde(this, St, Ici, 350, C); Moba::Sound(this, TEXT("S_Impact"), Ici, 0.6f); return true;
	case 680: { const int32 P = Phase[0]; PlayAttackAnim(0.4f); Coupe68(FMath::Clamp(P, 0, 2), Dir); if (P >= 2) { PhaseT[0] = 0; } else { Ouvre(0, P + 1, 4); } return true; }
	case 702:
	{
		FVector P = Ground() + Off.GetClampedToMaxSize(Ab.Range + 100); const FVector A0 = Lieux[0], D = (P - A0).GetSafeNormal2D(); const float L = FVector::Dist2D(A0, P); PhaseT[2] = 0; FMobaHit H = CoupS(this, 2); H.bZone = true; H.Suite = [M](AMobaUnit* U) { if (M.IsValid()) { U->Marquer(M.Get(), QMarqueL, 5, 1, 1); } };
		AMobaZone::Pose(this, P, 40, 0.6f, C, ObjS(TEXT("SM_P_LameObsidienne"))); if (PZ[0].IsValid()) { PZ[0]->Reste = 0.6f; } for (AMobaUnit* U : Bande(A0, D.IsNearlyZero() ? Dir : D, FMath::Max(60.f, L), Ab.Radius)) { U->TakeHit(this, H); } for (int32 i = -1; i <= 1; ++i) { MobaFlux::Foudre(this, A0 + LatS(D) * i * 25 + FVector(0, 0, 50), P + LatS(D) * i * 25 + FVector(0, 0, 50), C); } for (float x = 0; x <= L; x += 140) { MobaFlux::Impact(this, St, A0 + D * x + FVector(0, 0, 40), D, C, 1.1f); } Moba::Sound(this, TEXT("S_Slash"), P, 0.8f); return true;
	}
	case 741: { PhaseT[1] = 0; float K = 0; for (FBouclier& B : Boucliers) { K += B.bMagie ? 0 : B.V; } Boucliers.RemoveAll([](const FBouclier& B) { return !B.bMagie; }); Shield = 0; for (const FBouclier& B : Boucliers) { Shield += B.V; } Heal(K * 0.6f); MobaFlux::Onde(this, St, Ici, 120, C, true); Moba::Sound(this, TEXT("S_Buff"), Ici, 0.6f); return true; }
	case 780: PT[0] = 0; PhaseT[0] = 0; return true;
	case 831: { AMobaUnit* U = PU[0].Get(); PN[0] = 0; PU[0] = nullptr; PhaseT[1] = 0; TraverseT = 0.5f; Cooldown[1] = AbilityCD(1); FVector P; const FVector Q = U ? U->Ground() + Dir * 120 : Ground(); if (Moba::ProjectToNav(this, Q, P, 500)) { SetActorLocation(P + FVector(0, 0, 98)); } MobaFlux::Impact(this, St, GetActorLocation(), FVector(0, 0, 1), C, 1.f); return true; }
	default: PhaseT[Slot] = 0; return false;
	}
}

// =====================================================================================
//  Comment l'ordinateur s'en sert
// =====================================================================================
bool AMobaHero::Bot60(int32 S, AMobaHero* Foe, float D, bool& bFait)
{
	AMobaGameMode* G = GM(); const FMobaAbility& Ab = Sort(S); const FVector Ici = GetActorLocation(), F = Foe->GetActorLocation(), Dir = (F - Ici).GetSafeNormal2D(), N = LatS(Dir); const float Moi = PvS(this), Lui = PvS(Foe);
	auto Va = [&](const FVector& P, AMobaUnit* T = nullptr) { bFait = CastSpell(S, P, T); return true; };
	auto Si = [&](bool b, const FVector& P, AMobaUnit* T = nullptr) { if (b) { bFait = CastSpell(S, P, T); } return true; };
	const FVector Avant = F + Foe->GetVelocity() * FMath::FRandRange(0.25f, 0.6f), Fuite = Ici + (Home - Ici).GetSafeNormal2D() * 600; const bool bTour = G->UnderEnemyTurret(this, F) != nullptr;
	AMobaHero* Al = nullptr; for (AMobaHero* X : G->Heroes) { if (X && !X->bDead && X != this && X->Team == Team && EdgeDist(X) < 900 && (!Al || PvS(X) < PvS(Al))) { Al = X; } } const float Lal = Al ? PvS(Al) : 1.f;
	if (PhaseT[S] > 0)
	{
		switch (HeroIdx * 10 + S)
		{
		case 313: return Si(PT[0] < 0.7f || (D < Ab.Radius && Moi < 0.2f), F);
		case 320: return Si(PhaseT[0] < 2.1f || D < 400, F);
		case 350: return Si(PZ[0].IsValid() && PZ[0]->Age > 0.45f, Avant);
		case 390: { const AMobaPet* E = Premier(EPet::Pantin); return Si(E && !E->bVole && Bande(Ici, VersS(this, E), FVector::Dist2D(Ici, E->GetActorLocation()), 75).Contains(Foe), F); }
		case 411: return Si(Moi < 0.6f || PhaseT[1] < 1.2f, Ici);
		case 413: return Si(Lui < 0.75f && D < FMath::Clamp(Ab.Range, 300.f, 1100.f), Ab.Type == EMobaCast::Ally ? Ici : Avant, Ab.Type == EMobaCast::Ally ? (AMobaUnit*)this : (AMobaUnit*)Foe);
		case 463: return Si(D > 1150, F);
		case 512: return Si(Moi > 0.4f && !bTour, F);
		case 513: return Si(Lui < 0.6f && D < Ab.Range, F, Foe);
		case 521: return Si(Moi < 0.35f && FVector::Dist2D(Lieux[1], F) > D + 150, Ici);
		case 583: return Si(Moi > 0.3f, F, Foe);
		case 591: return Si(((int32)PN[3] == 2 || PhaseT[1] < 1.6f) && D < Stats.Range + 150, F);
		case 630: return Si(Moi > 0.4f && !bTour, F);
		case 631: return Si(D < 260, F);
		case 632: case 680: return Si(D < 520, Avant);
		case 702: return Si(true, F - N * 190);
		case 730: return Si(PZ[0].IsValid() && PZ[0]->Age > 1.1f && FVector::Dist2D(PZ[0]->GetActorLocation(), F) < Ab.Radius * 0.85f, F);
		case 741: return Si(Shield > 0 && (Moi < 0.6f || PhaseT[1] < 0.8f), F);
		default: return true;
		}
	}
	switch (HeroIdx * 10 + S)
	{
	case 301: return Si(Cooldown[0] > 3 && D < 900, F);
	case 302: return Si(D < Ab.Range, Moi < 0.35f ? Ici : F);
	case 303: case 853:
		if (S == 3 && HeroIdx == 85) { for (AMobaHero* X : G->Heroes) { if (X && X->bDead && X->Team == Team && X->RespawnT > 8 && FVector::Dist2D(X->GetActorLocation(), Ici) < Ab.Range) { return Va(Ici, this); } } }
		return Moi < 0.28f && D < 700 ? Va(Ici, this) : Si(Al && Lal < 0.28f && EdgeDist(Al) < Ab.Range, Al ? Al->GetActorLocation() : Ici, Al);
	case 313: return Si(D < 480 && Moi < 0.8f, F);
	case 321: return Si(D < 950 && Foe->Stats.Range > 250 && Moi < 0.75f, Ici + Dir * 220);
	case 322: case 411: return Moi < 0.3f && HeroIdx == 32 ? Va(Fuite) : Si(Moi > 0.5f && Lui < 0.5f && D < Ab.Range + 100 && !bTour, F);
	case 323: return Si(D < 480 && (Moi < 0.5f || Lal < 0.4f), F);
	case 331: return Si(D < 360 || (Moi < 0.55f && D < 650), F);
	case 340: return Si(Combien(EPet::Figurant) > 0 && D < Ab.Range, Avant);
	case 341: return Si(D < 800 && Combien(EPet::Figurant) < 3, Ici + Dir * 260);
	case 342: { const AMobaPet* E = Premier(EPet::Figurant); return Si(Moi < 0.4f && E && FVector::Dist2D(E->GetActorLocation(), F) > D + 150, Fuite); }
	case 351: return Si(D < Ab.Radius, F);
	case 353: case 432: case 593: return true;
	case 361: return Si(Moi < 0.35f || (Lui < 0.3f && D > 550), F);
	case 363: return Si(D < 900 && Reserve[3] > 0, Ici + Dir * 180);
	case 370: return Si(D < 930, Avant);
	case 371: return Si(D < 270, Ici + Dir * 90);
	case 381: return Moi < 0.4f ? Si(D < 700, Ici + Dir * 240) : Si(Lui < 0.45f && D < 700, F + Dir * 170);
	case 382: return Si(D < Ab.Range && (Foe->Marque(this, QGel) > 0 || Lui < 0.2f), F, Foe);
	case 390: return Si(D < Ab.Range, Avant);
	case 391: { const AMobaPet* E = Premier(EPet::Pantin); return Si(E && FVector::Dist2D(E->GetActorLocation(), F) < Ab.Radius, F); }
	case 392: return Moi < 0.6f && D < 700 ? Va(Ici, this) : Si(Al && Lal < 0.6f, Al ? Al->GetActorLocation() : Ici, Al);
	case 393: { const AMobaPet* E = Premier(EPet::Pantin); return Si(E && !E->bVole && Lui < 0.8f && FVector::Dist2D(E->GetActorLocation(), F) < Ab.Radius * 0.85f, F); }
	case 403: return Si((Moi < 0.3f || Lui < 0.35f) && D < 900, Moi < 0.3f ? Fuite : F);
	case 413: return Si(D < Ab.Range, F, Foe);
	case 421: return Si(D < 850 && Compte(QRail) < 5, Avant);
	case 422: return Si(D < 380 || (D < 700 && Lui < 0.4f), F);
	case 423: return Si(D > 450 && Foe->HP + Foe->Shield < AbilityDamage(3) * Foe->Passe(this, false) * 1.15f, F, Foe);
	case 430: return Si(PN[0] >= 4 && D < Stats.Range + 80, F);
	case 440: { const bool bVeut = D > 590 && PT[1] <= 0; return Si(bVeut != Allume[0], F); }
	case 451: case 500: return Si(D < Stats.Range + 80, F);
	case 452: { int32 K = 0; for (const TWeakObjectPtr<AMobaZone>& Z : Posees) { if (Z.IsValid() && Z->Code == QLame) { const FVector P = Z->GetActorLocation(); K += FMath::PointDistToSegment(F, FVector(P.X, P.Y, F.Z), FVector(Ici.X, Ici.Y, F.Z)) < 85; } } return Si(K >= 3 || (K >= 1 && Lui < 0.2f), F); }
	case 453: return Si(D < 800 && (Moi < 0.4f || Lui < 0.5f), F);
	case 460: { const float K = Foe->Marque(this, QPiquant); return Si(K >= 5 || (K >= 1 && Lui < 0.15f), F); }
	case 461: return Si((Moi < 0.45f && D < 400) || (Lui < 0.3f && D > 500), F);
	case 463: return Si(D < 750 && D > 250 && Moi > 0.5f && Lui < 0.85f, F);
	case 472: return Si(D < Stats.Range + 150, Moi < 0.35f ? Fuite : Ici + (D < 330 ? -Dir : Dir * 0.4f) * 200 + N * (FMath::RandBool() ? 260 : -260));
	case 481: return Si(Al && (!PU[0].IsValid() || PU[0]->bDead || EdgeDist(PU[0].Get()) > 2500), Al ? Al->GetActorLocation() : Ici, Al);
	case 482: { const float K = Foe->Marque(this, QJavelot); return Si(K >= 6 || (K >= 1 && Foe->HP < AbilityDamage(2) * (1 + 0.38f * (K - 1)) * Foe->Passe(this, false)), F); }
	case 483: return Si(PU[0].IsValid() && !PU[0]->bDead && EdgeDist(PU[0].Get()) < Ab.Range && (PvS(PU[0].Get()) < 0.25f || (D < 800 && Lui < 0.6f)), F);
	case 490: return PN[0] == 1 ? Si(D < 620, F) : (PN[0] == 2 ? Si(Foe->Marque(this, QLune) > 0, F) : Si(D < 1200, Avant));
	case 491: return Si(D < Stats.Range && Cooldown[0] > 2, F);
	case 492: return Si(Moi < 0.35f && D < 600, Fuite);
	case 501: return Moi < 0.3f ? Va(Fuite) : Si(Lui < 0.3f && Moi > 0.45f && D > 400 && D < Ab.Range && !bTour, F);
	case 503: return Si((Moi < 0.4f && D < 380) || (D < Ab.Range && Foe->HP < AbilityDamage(3) * Foe->Passe(this, true)), F, Foe);
	case 511: return Si(D < 360 && Moi < 0.65f, Ici);
	case 513: case 523: return Si(D < Ab.Range && Lui < 0.65f && Moi > 0.35f && !bTour, F, Foe);
	case 521: return Si(D < 550 && (Moi < 0.45f || Lui < 0.6f), F);
	case 531: return Si(D < 850 && D > 200, F);
	case 532: case 610: case 671: return Si(D < Ab.Range && Moi > 0.4f && !bTour, F, Foe);
	case 533: return Si(D < 420 && (Lui < 0.75f || Moi < 0.4f), F);
	case 540: return Moi < 0.25f ? Va(Fuite) : Si(D > 160 && D < Ab.Range + 200 && Moi > 0.4f && !bTour, F + Foe->GetActorForwardVector() * -90);
	case 541: return Si(D < 800 && Compte(QBoite) < 5, Ici + Dir * 120);
	case 543: return Si(D < 600 && (Moi < 0.45f || Lui < 0.4f), F);
	case 551: return Si(Moi < 0.35f && D < 500, F);
	case 552: case 560: case 601: case 642: case 690: return Si(D < Stats.Range + 130, F);
	case 553: return Si(D < 1000 && (Lui < 0.65f || Moi < 0.3f), F);
	case 563: return Si(D > 500 && Lui < 0.65f && Moi > 0.45f, F);
	case 570: return Si((D < 380 && Moi > 0.35f) || Moi < 0.25f, F);
	case 572: { const float K = Foe->Marque(this, QVenin); return Si(D < Ab.Radius && (K >= 5 || (K >= 2 && Foe->HP < AbilityDamage(2) * K)), F); }
	case 573: return Si(D < 650 && (Lui < 0.75f || Moi < 0.35f), F);
	case 581: return Si(D < 750 && FMath::FRand() < 0.18f, F);
	case 583: return Si(Lui < 0.5f && Moi > 0.35f, F);
	case 591: return Si(D < Stats.Range + 280, F);
	case 603: return Si(D < Ab.Range && Lui < 0.38f, Avant);
	case 611: case 641: return Si(D < 380 && Moi < 0.8f && (Foe->Arme() || FMath::FRand() < 0.12f), F);
	case 612: return Si((Moi < 0.55f) != Allume[2], F);
	case 613: return Si(D < 600 && Lui < 0.8f, F);
	case 620: case 720: return Si(D < 750, F);
	case 621: return Si(D < Ab.Range * 0.85f && PN[2] > 0.1f * Stats.HP, F);
	case 623: case 743: return Si(D < Ab.Range && Moi > 0.35f && Lui < 0.75f, F, Foe);
	case 631: return Moi < 0.6f ? Si(D < 700, Ici, this) : Si(Al && Lal < 0.4f, Al ? Al->GetActorLocation() : Ici, Al);
	case 633: return Si(D < Ab.Range && (Moi < 0.3f || Foe->HP < AbilityDamage(3) * Foe->Passe(this, false) * 1.1f), F, Foe);
	case 640: return Si(D < Ab.Range + 60 && Moi > 0.3f && !bTour, F);
	case 643: return Si(D < Ab.Range && Moi > 0.35f && Lui < 0.9f, F, Foe);
	case 651: return Si(D < 460, F);
	case 652: return Si(D > 180 && D < 1100, F);
	case 661: return Si(Forme ? D < 600 : D < 330, F);
	case 662: return Forme ? Si(D < 1100, Ici + Dir * 240) : Si(D < Ab.Range && (Moi < 0.5f || Lui < 0.4f), F, Foe);
	case 663: return Si(Forme ? (D < 330 && Moi > 0.45f) : (D > 480 || Moi < 0.35f), F);
	case 672: return Si(D < Ab.Range * 0.9f, F);
	case 673: return Si(D > 600 && Lui < 0.35f && Moi > 0.5f && !bTour, F);
	case 680: return Si(D < 520, F);
	case 682: return Moi < 0.25f ? Va(Fuite) : Si(D > 220 && D < 520 && !bTour, F);
	case 683: return Si(D < 420 && (Lui < 0.8f || Moi < 0.5f), F);
	case 691: case 731: return Si(D < 330, F);
	case 693: return Si(D < Ab.Range && Moi > 0.3f && Lui < 0.9f, F);
	case 700: return Si(D < Ab.Range && !bTour && Moi > 0.35f && (Foe->Marque(this, QMarqueL) > 0 || PN[0] >= 3 || Lui < 0.5f), F, Foe);
	case 701: return Si(D < 600, F);
	case 702: return Si(D < Ab.Range, F + N * 190);
	case 711: case 751: case 781: return Si(D < 360, F);
	case 723: return Si(D < 400, F);
	case 730: return Si(D < Ab.Range, Avant);
	case 741: return Si(D < 500 && (PN[1] > 0.08f * Stats.HP || Moi < 0.5f), F);
	case 761: return Si(Al && Lal < 0.65f && EdgeDist(Al) < Ab.Range, Al ? Al->GetActorLocation() : Ici, Al);
	case 762: return Si(D < 850 && Foe->Stats.Range > 250, Ici + Dir * 210);
	case 772: return Si(D < Ab.Range && Foe->Marque(this, QGlace) >= 3, F, Foe);
	case 780: return Si(D > 350 && D < 1250 && Moi > 0.4f, F);
	case 791: return Si(D < 450 && (Moi < 0.55f || Lal < 0.45f), F);
	case 792: case 842: return Si(D < 750 || Moi < 0.6f || Lal < 0.6f, F);
	case 793: return Si(D < 700 && (Moi < 0.5f || Lal < 0.4f), Moi < 0.5f || !Al ? Ici : Al->GetActorLocation());
	case 801: return Si(D < Ab.Radius * 0.75f && Moi < 0.9f, F);
	case 803: return Si(D < Ab.Range && D > 250 && Lui < 0.85f, F);
	case 813: case 823: return Si(D < 900 && (Moi < 0.4f || Lal < 0.4f), Moi < 0.4f || !Al ? Ici : Al->GetActorLocation());
	case 821: return Moi < 0.75f ? Va(Ici) : Si(Al && Lal < 0.8f, Al ? Al->GetActorLocation() : Ici);
	case 822: return Al && Al->Order == EMobaOrder::Attack ? Va(Al->GetActorLocation(), Al) : Si(D < 260, Ici, this);
	case 831: return Si(Al != nullptr && Al->Stats.HP > 0 && Lal > 0.3f, Al ? Al->GetActorLocation() : Ici, Al);
	case 832: return Si(Moi < 0.75f || PvS(Hote83()) < 0.8f || Lui < 0.35f, F);
	case 843: return Si(D < Ab.Radius * 0.85f, F);
	case 852: return Si(D > 350 && D < 1100, Moi < 0.35f ? Fuite : F);
	case 861: return Si(D < 1000 && Compte(QGraine) < 6, Avant);
	case 863: return Si(D < Ab.Range && Lui < 0.8f, Avant);
	case 871: return Foe->Magique() && Moi < 0.8f && D < 800 ? Va(Ici, this) : Si(Al && Lal < 0.6f, Al ? Al->GetActorLocation() : Ici, Al);
	case 873: return Si(D < Ab.Radius * 0.7f, F);
	case 882: return Al && Al->Order == EMobaOrder::Attack ? Va(Al->GetActorLocation(), Al) : Si(D < Stats.Range + 60, Ici, this);
	case 890: return Si(Moi < 0.85f || Lal < 0.85f, Ici);
	case 891: return Al && Lal < 0.8f ? Va(Al->GetActorLocation(), Al) : Si(!Al && Moi < 0.6f, Ici, this);
	case 893: return Si(D < 900 && (Moi < 0.45f || Lal < 0.45f), Ici);
	default: return false;
	}
}

/** En voie et en jungle, sans adversaire en face. */
void AMobaHero::Voie60(AMobaUnit* Any)
{
	const float D = EdgeDist(Any); const FVector P = Any->GetActorLocation(), Ici = GetActorLocation(), Dir = (P - Ici).GetSafeNormal2D(); const int32 Nb = GM()->EnemiesInRadius(Team, P, 260).Num();
	auto Si = [&](bool b, int32 S, const FVector& Q, AMobaUnit* T = nullptr) { if (b && PhaseT[S] <= 0 && CanCast(S)) { CastSpell(S, Q, T); } };
	switch (HeroIdx)
	{
	case 34: Si(D < 700 && Combien(EPet::Figurant) < 2, 1, Ici + Dir * 260); break;
	case 36: Si(Reserve[3] > 1 && Compte(QChampi) < 8, 3, Ici + Dir * 120); break;
	case 42: Si(Reserve[1] > 1 && Compte(QRail) < 3, 1, Ici + Dir * 250); break;
	case 43: Si(PN[0] >= 4 && D < Stats.Range, 0, P); break;
	case 44: Si((Nb >= 4 && PT[1] <= 0) != Allume[0], 0, P); break;
	case 45: Si(Compte(QLame) >= 5, 2, P); break;
	case 46: Si(Any->Marque(this, QPiquant) >= 5, 0, P); break;
	case 48: Si(Any->Marque(this, QJavelot) >= 5 || (Any->Marque(this, QJavelot) >= 2 && Any->HP < AbilityDamage(2)), 2, P); break;
	case 54: Si(Any->Kind == EMobaKind::Monster && D < 400 && Compte(QBoite) < 3, 1, Ici + Dir * 60); break;
	case 55: Si(D < 60, 2, P); break;
	case 62: case 72: case 69: Si(D < 200, 0, P); break;
	case 66: Si(Forme && Any->Kind == EMobaKind::Monster && D < 400, 3, P); if (!Forme) { Si(D < 200, 1, P); } break;
	case 70: Si(Any->HP < AbilityDamage(0) && D < 550 && !GM()->UnderEnemyTurret(this, P), 0, P, Any); break;
	case 73: case 75: case 78: Si(D < 80, 1, P); break;
	case 86: Si(Reserve[1] > 1 && Compte(QGraine) < 5, 1, Ici + Dir * 300); break;
	default: break;
	}
}
