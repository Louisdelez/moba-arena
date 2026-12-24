#pragma once
#include "CoreMinimal.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Tasks/Pipe.h"
#include "Tasks/Task.h"
#include "UObject/Object.h"
#include "MobaVision.generated.h"

class AMobaBrush;
class UTexture2D;
class UMaterialInstanceDynamic;
class UCameraComponent;
class FMobaMonde;

/** Ce que voit chaque camp : une grille de 50 cm eclairee depuis chaque unite ; les murs arretent la vue, les hautes herbes la cachent. */
UCLASS()
class UMobaVision : public UObject
{
	GENERATED_BODY()
public:
	int32 W = 304, H = 192;
	static constexpr float Case = 50.f;
	/** Jusqu'ou l'on voit le buisson ou l'on se tient, en portees : les plus longs depassent celle d'une balise. */
	static constexpr float PortHerbe = 1.5f;
	float X0 = -7600.f, Y0 = -4800.f;

	void Prepare(const TArray<TObjectPtr<AMobaBrush>>& Brushes);
	/** Mode survie : la grille ne couvre que cent vingt-huit metres, et se deplace par bonds de seize avec la personne. */
	void Recentre(const FVector& P, FMobaMonde& M);
	/** Ce qui reste de lumiere la ou l'on ne voit pas : 0 noir. */
	void Sombre(float V) { if (Nuit) { Nuit->SetScalarParameterValue(TEXT("Sombre"), V); } }
	/** 1 en plein jour (mode survie) : les couleurs ne tirent plus vers le bleu de la nuit. */
	void Soleil(float K) { if (Calme) { Calme->SetScalarParameterValue(TEXT("Soleil"), K); } }
	/** Un tour de vue : Efface, les regards (Eclaire, EclaireTout), puis Puis(F). Les rayons se calculent hors du fil du jeu : plusieurs millisecondes, huit fois par seconde.
	    F est appelee a l'image d'apres, sur le fil du jeu, quand Voit() repond pour ce tour : c'est elle qui montre, cache et pose les halos. */
	void Efface();
	void Puis(TFunction<void()>&& F);
	/** A chaque image : rend le tour demande s'il est pret (bAttend : maintenant, coute que coute). */
	void Suite(bool bAttend = false);
	/** Regard d'une unite : portee en cm, et buisson ou elle se tient (-1 : aucun). */
	void Eclaire(int32 Camp, const FVector& At, float R, int32 Brush);
	/** Tous les regards d'un tour, sur une carte dont les murs ne bougent pas : les deux camps en meme temps, et ce qui est reste sur place se relit. */
	struct FRegardU { int32 Camp; FVector At; float R; int32 Brush; uint32 Cle; };
	void EclaireTout(const TArray<FRegardU>& L);
	/** Buisson sous un point (-1 : aucun) ; et ligne de vue entre deux points, murs compris. */
	int32 HerbeEn(const FVector& P) const { const int32 i = Index(P); return Herbe.IsValidIndex(i) ? Herbe[i] : -1; }
	/** Mode survie : numero de la touffe dans le monde. */
	int32 TouffeDe(int32 Rang) const { return Rangs.IsValidIndex(Rang) ? Rangs[Rang] : -1; }
	bool Ligne(const FVector& A, const FVector& B) const;
	/** Battle royale : cercle hors duquel la toile recouvre tout ; Part 0 l'eteint. */
	void Toile(const FVector2D& C, float R, float Part);
	/** Petit halo autour d'un ennemi visible : jamais un personnage montre dans le noir. */
	void Halo(const FVector& At, float R);
	virtual void BeginDestroy() override;
	/** bRevele : une unite qui vient de frapper se voit meme dans l'herbe. */
	bool Voit(int32 Camp, const FVector& P, bool bRevele = false) const;
	/** Fondu de l'ombre a l'ecran ; Voulu = 0 l'eteint. */
	void Avance(float Dt, float Voulu);
	bool Eteinte() const { return Force < 0.5f; }
	void Branche(UCameraComponent* Cam);

	/** Vue du joueur (blanc = vu), et la meme en voile noir pour la mini-carte. */
	UPROPERTY() TObjectPtr<UTexture2D> Vue;
	UPROPERTY() TObjectPtr<UTexture2D> Voile;
	UPROPERTY() TObjectPtr<UMaterialInstanceDynamic> Nuit;
	UPROPERTY() TObjectPtr<UMaterialInstanceDynamic> Calme;
	/** Unite sous le curseur : le lisere ne se calcule que s'il y en a une. */
	void Survol(bool b) { if (Calme && b != bSurvol) { bSurvol = b; Calme->SetScalarParameterValue(TEXT("Survol"), b ? 1.f : 0.f); } }
	bool bVoile = false;            // vrai des que la mini-carte peut l'afficher

private:
	int32 Index(const FVector& P) const;
	TArray<uint8> Murs, Lit[2], Extra;
	/** Les calculs passent un par un, dans l'ordre : rayons, bords adoucis, image envoyee. Le fil du jeu ne lit que Lit ; les rayons s'ecrivent dans Fond, echange au retour. */
	TArray<uint8> Fond[2]; TArray<FRegardU> Demandes; TFunction<void()> Apres; UE::Tasks::FPipe File{ UE_SOURCE_LOCATION }; UE::Tasks::FTask TRegards, TImage; bool bEnVol = false, bBouge = false;
	struct FRendue { FIntRect Z; uint8* A = nullptr; FColor* B = nullptr; bool bCadre = false; FLinearColor Cadre = FLinearColor::Black; } Rendue;
	void Note(const FRegardU& Q); void Calcule(const TArray<FRegardU>& L, uint32 No); void Termine(); void Floute(const FIntRect& Z, bool bPlein); void Peint(const FRendue& D, float K, float F);
	struct FGarde { FVector At = FVector::ZeroVector; float R = -1; int32 Brush = -2; int32 Vu = 0; uint32 Passe = 0; TArray<int32> Cases; };
	TMap<uint32, FGarde> Gardes[2]; uint32 Passe = 0;
	void Rayonne(int32 Camp, const FVector& At, float R, int32 Brush, TArray<int32>* Garde);
	TArray<int16> Herbe; TArray<int32> Rangs; TArray<FIntPoint> Manquent;
	TArray<float> Cible, Montre, Tmp;
	float Force = 0, EnvoiT = 0;
	bool bPremier = true, bSurvol = false, bCadre = false, bFenetre = false;
	/** Rectangles de cases (haut exclu) : eclaire ce tour-ci, eclaire au tour d'avant, encore en mouvement a l'ecran. Tout le reste est deja noir. */
	FIntRect Lue, LueAvant, Vive, ViveSuite; float VivePour = 0, ForceVue = -1, PleinT = 0;
	void Etend(FIntRect& R, int32 Ax, int32 Ay, int32 Bx, int32 By) const;
};