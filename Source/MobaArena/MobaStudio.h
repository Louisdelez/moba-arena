#pragma once
#include "CoreMinimal.h"

class UWorld;

namespace Moba
{
	/** Mode studio (-MobaStudio=fichier) : une etape par image. Faux si le mode n'est pas demande. */
	bool Studio(UWorld* World);
}
