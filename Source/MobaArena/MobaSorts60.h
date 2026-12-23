#pragma once
#include "MobaHero.h"
#include "MobaArena.h"
#include "MobaCompagnons.h"
#include "MobaFx.h"
#include "MobaGameMode.h"
#include "MobaParticules.h"
#include "MobaWorld.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/World.h"
#include "Materials/MaterialInstanceDynamic.h"

/** Marques, bienfaits, brulures et objets poses par les champions 30 a 89 (ceux d'avant s'arretent a 165). */
enum EMarque60 : int32
{
	QBombe = 200, QCharge, QChargeFin, QChargeS, QRideau = 207, QScene, QRangee, QPerle, QTrouve, QSomme, QMoisi, QChampi, QMine, QGel, QUse, QTesson, QEclat, QChaine,
	QPris = 230, QRail, QVolee, QPince, QLame, QRappel, QRappelN, QPiquant, QBoule, QCroix, QJavelot, QSerMoi, QSerLui, QSerCD, QLune, QBille,
	QEtoile = 260, QCousu, QBoite, QVenin, QVapeur, QTrainee, QTrainD, QSpectre, QGrace,
	QPlaie = 280, QGardeB, QClan, QOnde, QTremble, QVol, QFaible, QFaibleCD, QHarde, QPorte, QFaux, QBrule, QEnvol, QMarqueL,
	QPlomb = 310, QRemous, QCroute, QLenteur, QLourd, QLourdFin, QMur, QGlace, QGlaceFin, QLaine, QPeurB, QPeurR, QTemps,
	QRation = 340, QPiment, QVague, QChanson, QMarche, QBraise, QGraine, QNoir, QBenit, QLienA, QTarif
};

/** A droite d'une direction. */
inline FVector LatS(const FVector& D) { return FVector(-D.Y, D.X, 0); }
/** Un controle seul, sans degats ni effet en chaine. */
inline FMobaHit CtrlS(float Stun, float Root = 0) { FMobaHit H; H.bAbility = H.bRune = true; H.Stun = Stun; H.Root = Root; return H; }
inline FMobaHit CtrlCC(ECC::Type Q, float Duree) { FMobaHit H; H.bAbility = H.bRune = true; H.CC[Q] = Duree; return H; }
inline FMobaHit CoupS(const AMobaHero* M, int32 S) { FMobaHit H = FMobaHit::De(M->Sort(S), M->AbilityDamage(S)); H.Sort = S; return H; }
inline float PvS(const AMobaUnit* U) { return U->HP / FMath::Max(1.f, U->Stats.HP); }
/** Un accessoire pas encore modelise laisse place a l'effet seul. */
inline const TCHAR* ObjS(const TCHAR* N) { return N && Moba::Mesh(N) ? N : nullptr; }
inline FName ModS(const TCHAR* N) { return Moba::Mesh(N) ? FName(N) : FName(NAME_None); }
inline bool GrosS(const AMobaUnit* U) { const AMobaMinion* B = Cast<AMobaMinion>(U); return U->Kind != EMobaKind::Minion || (B && (B->Type == EMobaMinionType::Siege || B->Type == EMobaMinionType::Super)); }
inline FVector VersS(const AMobaUnit* De, const AMobaUnit* A) { return (A->GetActorLocation() - De->GetActorLocation()).GetSafeNormal2D(); }
