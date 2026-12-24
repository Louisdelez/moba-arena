#pragma once
#include "CoreMinimal.h"
#include "Performance/MaxTickRateHandlerModule.h"

/**
 * Rythme du serveur. Pour attendre l'image suivante, le moteur dort, puis tourne a vide pendant deux a trois millisecondes pour tomber juste :
 * a 60 images par seconde, le serveur y laissait plus de processeur qu'a calculer la partie. Ici un minuteur precis le reveille a l'heure, et le processeur se repose.
 */
class FMobaCadence : public IMaxTickRateHandlerModule
{
public:
	/** Pour toute la vie du serveur. */
	static void Ouvre(); static void Ferme();
	FMobaCadence(); virtual ~FMobaCadence();
	virtual bool HandleMaxTickRate(float Max) override;
	virtual void Initialize() override {} virtual void SetEnabled(bool) override {} virtual bool GetEnabled() override { return Minuteur != nullptr; } virtual void SetFlags(uint32) override {} virtual uint32 GetFlags() override { return 0; }
	virtual bool GetAvailable() override { return false; }      // ce n'est pas un reglage du joueur
private:
	void* Minuteur = nullptr; double Prochaine = 0;
};
