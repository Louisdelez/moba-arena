#pragma once
#include "CoreMinimal.h"

/** Les langues du jeu. Tout le code et toutes les donnees parlent francais ; au moment de dessiner un texte, Tr rend sa version dans la langue du joueur.
    L'anglais est dans Content/Moba/Donnees/langues/en.txt (voir Scripts/langues.py) ; un mod apporte le sien dans langues/en.json. */
namespace MobaLangue
{
	/** 0 francais, 1 anglais. */
	int32 Active();
	/** La langue du systeme, pour un premier lancement. */
	int32 DuSysteme();
	/** Les mots changent (langue, mods) : on relit a la prochaine phrase. */
	void Oublie();
	FString Tr(const FString& T);
	/** Change des que les mots changent : ce qui garde des phrases traduites doit alors les oublier. */
	int32 Epoque();
	/** Vrai si les textes passent tels quels en ce moment (voir FBrut). */
	bool Brute();
	/** Les textes francais qui se disent ainsi en anglais : un mod peut nommer un objet dans les deux langues. Ne depend pas de la langue du joueur. */
	TArray<FString> Francais(const FString& Anglais);
	/** Ce qu'un joueur a ecrit (son nom, une phrase, un monde) : a dessiner tel quel. */
	FString Nom(const FString& T);

	/** Tant qu'il existe, les textes passent tels quels : une phrase deja traduite, coupee en lignes ou en lettres. */
	struct FBrut { FBrut(); ~FBrut(); FBrut(const FBrut&) = delete; FBrut& operator=(const FBrut&) = delete; };
}
