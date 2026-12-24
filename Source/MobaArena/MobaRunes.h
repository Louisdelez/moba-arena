#pragma once
#include "CoreMinimal.h"
#include "MobaData.h"

/** Sort d'invocateur. Cible : 0 immediat, 1 ennemi designe, 2 point au sol, 3 tour, sbire ou balise alliee (mini-carte comprise). */
struct FMobaInvo { const TCHAR* Nom; const TCHAR* Desc; float CD; float Portee; int32 Cible; };
namespace Invo { enum Type : int32 { Soin, Eclair, Celerite, Egide, Fatigue, Brulure, Delivrance, Foudre, Passage, Clarte, Neige, Clairvoyance, Garnison, Resurrection, Ralliement, Promotion, Sursaut, Fortification, Etouffement, Retour, Nb }; }

struct FMobaRune { const TCHAR* Nom = nullptr; const TCHAR* Desc = nullptr; FMobaStats Bonus; TArray<FMobaRegleMod> Regles; };
/** Une voie : les runes majeures (0-2, et 12 quand il y en a quatre), puis trois rangs de trois runes (3-11). */
struct FMobaVoie { const TCHAR* Nom; const TCHAR* Devise; FLinearColor C; FMobaRune R[13]; };
struct FMobaFragment { const TCHAR* Nom; int32 Image; };

namespace Moba
{
	/** Les cinq voies du jeu, et la place de cinq voies de mods. */
	constexpr int32 RunesParVoie = 13, NbVoies = 10, NbRunes = RunesParVoie * NbVoies;
	constexpr int32 Ix(int32 V, int32 K) { return V * RunesParVoie + K; }
	constexpr int32 RangRune(int32 K) { return K == 12 ? 0 : K / 3; }
	constexpr bool Majeure(int32 K) { return RangRune(K) == 0; }
	const TArray<FMobaInvo>& Invocateurs();
	const TArray<FMobaVoie>& Voies();
	TArray<FMobaVoie>& VoiesM();
	/** Fragment choisi : rang 0 a 2, case 0 a 2. */
	const FMobaFragment& Fragment(int32 Rang, int32 Case);
}

/** Page de runes : une voie principale (4 runes), une secondaire (2 runes de rangs differents), trois fragments. */
struct FMobaPage
{
	FString Nom;
	int32 V1 = 0, V2 = 3; int32 R1[4] = { 0, 3, 6, 9 }; int32 R2[2] = { 3, 6 }; int32 F[3] = { 0, 0, 0 };
	void Remplit(bool (&M)[Moba::NbRunes]) const;
	void Voie(bool bSecond, int32 V);
	void Prend(bool bSecond, int32 K);
	bool A(bool bSecond, int32 K) const { return bSecond ? R2[0] == K || R2[1] == K : R1[Moba::RangRune(K)] == K; }
	FString Ecrit() const;
	bool Lit(const FString& S);
};

/** Pages du joueur, gardees d'une partie a l'autre. La page 0 suit le champion choisi : elle est conseillee, on ne la modifie pas. */
namespace MobaPages
{
	TArray<FMobaPage>& Toutes();
	int32& Active();
	void Sauve();
	/** Les pages que garde le compte. */
	void Pose(const TArray<FString>& L, int32 Choisie);
	/** Relit les pages : les voies de runes viennent de changer. */
	void Relis();
	FMobaPage Conseil(int32 Hero);
	/** Sorts d'invocateur conseilles (le premier va sur la premiere touche). */
	void SortsConseil(int32 Hero, bool bJungle, int32 Out[2]);
	/** Page qui servira avec ce champion. */
	FMobaPage Pour(int32 Hero);
}
