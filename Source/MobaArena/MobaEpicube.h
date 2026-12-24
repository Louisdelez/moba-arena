#pragma once
#include "CoreMinimal.h"

/** Compte Epicube : ce qu'Epicube Hub confie au jeu en le lancant. Un jeton signe dit qui joue ; une cle de session, gardee ici, prouve qu'il est bien a nous. */
namespace MobaEpicube
{
	/** Le jeu a ete lance par Epicube Hub, avec un compte. */
	bool Pret();
	const FString& Jeton();
	/** Signe le defi du service. Son adresse en fait partie : la preuve ne vaut rien ailleurs. Vide si la cle ne va pas. */
	FString Preuve(const FString& Hote, const FString& Defi);
}
