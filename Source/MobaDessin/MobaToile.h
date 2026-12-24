#pragma once
#include "CoreMinimal.h"
#include "Fonts/SlateFontInfo.h"

class FCanvas;
class FMobaToileLot;
class FTexture;

/** L'interface part vers la carte graphique en une seule liste et un seul passage.
    La toile du moteur ouvre un passage par image et par mot : plus de cent par image affichee, pres d'une milliseconde perdue. */
class MOBADESSIN_API FMobaToile
{
public:
	/** Au debut de chaque image affichee. */
	void Commence(FCanvas* C);
	/** Un element du moteur va etre dessine : la suite devra passer par-dessus. */
	void Coupe() { Lot = nullptr; }
	/** Rectangle droit, en points d'ecran. Im vide : couleur seule. */
	void Rect(const FTexture* Im, float X, float Y, float W, float H, float U0, float V0, float U1, float V1, const FLinearColor& C);
	/** Quatre coins, a la suite ; pour un secteur de disque, le premier est le centre. */
	void Quad(const FTexture* Im, const FVector2f* P, const FVector2f* UV, const FLinearColor& C, bool bOpaque = false);

	/** Une phrase composee : ses lettres sont placees une fois pour toutes. */
	struct FMot { struct FLettre { FVector2f P, T, U0, U1; const FTexture* Im; bool bCouleur; }; TArray<FLettre> L; FVector2D Taille; uint32 Vu = 0; };
	/** Retrouve ou compose une phrase. Cle : ce qui la distingue (texte, police, taille) ; Lit donne le texte a composer, s'il le faut. */
	const FMot& Mot(uint64 Cle, const FSlateFontInfo& F, TFunctionRef<FString()> Lit);
	void Ecrit(const FMot& M, float X, float Y, const FLinearColor& C, const FLinearColor* Ombre = nullptr, float Decale = 0);
	/** Les phrases ont change (langue, mods). */
	void Oublie() { Mots.Reset(); }
	/** Ce que la derniere image a demande : rectangles, puis envois separes. */
	static int32 NbQuads;
	static int32 NbLots;

private:
	void Pose(const FTexture* Im, float Genre, const FVector2f* P, const FVector2f* UV, const FLinearColor& C);
	FCanvas* Toile = nullptr; FMobaToileLot* Lot = nullptr; TMap<uint64, FMot> Mots; uint32 Image = 0, Police = 0; float DPI = 1;
};