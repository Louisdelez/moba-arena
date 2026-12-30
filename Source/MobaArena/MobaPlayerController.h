#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerController.h"
#include "MobaPlayerController.generated.h"

class AMobaHero;
class AMobaUnit;
class UCameraComponent;
class UStaticMeshComponent;
class UMaterialInstanceDynamic;

/** Camera libre facon MOBA. L'acteur est pose au sol, la camera le regarde de haut. */
UCLASS()
class MOBAARENA_API AMobaCameraPawn : public APawn
{
	GENERATED_BODY()
public:
	AMobaCameraPawn();
	virtual void Tick(float Dt) override;
	virtual void CalcCamera(float Dt, struct FMinimalViewInfo& V) override;
	void SetView(float Pitch, float Distance, float Height, bool bInstant);
	UPROPERTY() TObjectPtr<UCameraComponent> Camera;
	float WantPitch = -56, WantDist = 2500, WantHeight = 0;
	float CurPitch = -56, CurDist = 1900, CurHeight = 0;
	float Shake = 0;
};

/** Cercles et fleches de visee poses au sol. */
UCLASS()
class AMobaIndicator : public AActor
{
	GENERATED_BODY()
public:
	AMobaIndicator();
	virtual void BeginPlay() override;
	void Hide();
	void ShowRange(const FVector& At, float R);
	void ShowArea(const FVector& At, float R, const FLinearColor& C);
	void ShowLine(const FVector& From, const FVector& Dir, float Len, float Width, const FLinearColor& C);
private:
	UPROPERTY() TObjectPtr<UStaticMeshComponent> Range;
	UPROPERTY() TObjectPtr<UStaticMeshComponent> Area;
	UPROPERTY() TObjectPtr<UStaticMeshComponent> Line;
	UPROPERTY() TArray<TObjectPtr<UMaterialInstanceDynamic>> Mats;
};

UCLASS()
class MOBAARENA_API AMobaPlayerController : public APlayerController
{
	GENERATED_BODY()
public:
	AMobaPlayerController();
	virtual void BeginPlay() override;
	virtual void PlayerTick(float Dt) override;

	void OnMatchStarted(AMobaHero* H);
	void CenterOnHero();
	/** Verrouille la camera sur le champion, ou la libere. */
	void BasculeCam();
	void LookAt(const FVector& P);
	float ViewFloor(const FVector& P) const;
	void AddShake(const FVector& At, float Strength);
	void Say(const FString& T) { Message = T; MessageT = 1.8f; }
	void SetGamePaused(bool b);

	UPROPERTY() TObjectPtr<AMobaHero> Hero;
	TWeakObjectPtr<AMobaUnit> Hovered;
	TWeakObjectPtr<AMobaUnit> Selected;  // unite cliquee : sa fiche s'affiche en haut a gauche
	int32 Aiming = -1;               // 0-3 sorts, 5 avancer en attaquant, 10-11 sorts d'invocateur, 20-26 objets
	bool bCamLocked = true;
	bool bShopOpen = false, bScoreboard = false, bMenu = false, bForceScore = false, bForceStats = false, bForceTarget = false;
	bool bStats = false;             // touche des statistiques tenue
	bool bChampions = false;         // le curseur ne prend que les champions
	bool bSourisTenue = false;       // la souris ne sort pas de la fenetre
	bool bMapDrag = false;           // la vue suit la souris sur la mini-carte tant que le bouton est tenu
	FString Message; float MessageT = 0;

	/** Regarde un allie un instant (portrait clique) ; la vue verrouillee revient ensuite. */
	void Regarde(AMobaHero* H, float T) { Vu = H; VuT = T; }
	/** Confirme la visee en cours a cet endroit (terrain ou mini-carte). */
	void Confirme(const FVector& P);
	/** Clic sur un sort de la barre : le vise, ou le lance s'il n'a pas besoin de cible. */
	void ClicSort(int32 S);
	/** Ordre donne sur la mini-carte. */
	void OrdreCarte(const FVector& P);
	/** Mode survie : case de la barre (0-5), et mode demolition. */
	void BarreTerres(int32 i); void Demonte(); int32 BarreSel = 0;

private:
	bool CursorGround(FVector& Out) const;
	void RightClick(const FVector& P, bool bFirst);
	void AttaqueVers(const FVector& P);
	void PressSlot(int32 Slot, const FVector& P, bool bVite, bool bIndic, bool bSoi);
	void Fire(int32 Slot, const FVector& P);
	bool SansVisee(int32 Slot) const;
	void Clavier(const FVector& P, bool bPris, float Dt);
	void UpdateIndicators(const FVector& P);
	void UpdateCamera(float Dt, bool bEcrit);
	void UpdateMenuCamera(float Dt);
	/** Unite sous la souris, et a defaut celle que l'attaque prendrait : un seul lisere a la fois. */
	void Survole(AMobaUnit* U, AMobaUnit* Vise = nullptr); TWeakObjectPtr<AMobaUnit> Cerne;
	AMobaUnit* CibleAttaque(const FVector& P) const;
	EMouseCursor::Type Curseur(bool bAgir) const;
	AMobaUnit* PresDuCurseur(const FVector& P, float Marge) const;

	UPROPERTY() TObjectPtr<AMobaIndicator> Indicator;
	float KeyT = 0, HoldT = 0, MenuT = 0; int32 MenuView = -1;
	float OmbreBuisson = 0;
	int32 Tenu = -1; FKey TenuKey;                       // sort lance au relachement de sa touche
	int32 ApprocheS = -1; FVector ApprocheP;             // sort vise trop loin : on avance puis on lance
	TWeakObjectPtr<AMobaHero> Vu; float VuT = 0; TWeakObjectPtr<AMobaHero> Suit;
	bool PoseTerres(const FVector& P, bool bGround, bool bOverUI); FIntPoint PoseEn = FIntPoint(INT32_MAX, 0);
	FVector2D PanV = FVector2D::ZeroVector, Dyn = FVector2D::ZeroVector, Glisse = FVector2D::ZeroVector;
	bool bGlisse = false, bMarche = false, bEclaire = false, bRecul = false; float MarcheT = 0;
};