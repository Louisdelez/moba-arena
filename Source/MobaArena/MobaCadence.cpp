#include "MobaCadence.h"
#include "HAL/PlatformTime.h"
#if PLATFORM_WINDOWS
#include "Windows/AllowWindowsPlatformTypes.h"
#include <windows.h>
#include "Windows/HideWindowsPlatformTypes.h"
#endif

static TUniquePtr<FMobaCadence> GCadence;
void FMobaCadence::Ouvre() { if (!GCadence) { GCadence = MakeUnique<FMobaCadence>(); IModularFeatures::Get().RegisterModularFeature(GetModularFeatureName(), GCadence.Get()); } }
void FMobaCadence::Ferme() { if (GCadence) { IModularFeatures::Get().UnregisterModularFeature(GetModularFeatureName(), GCadence.Get()); GCadence.Reset(); } }

#if PLATFORM_WINDOWS
FMobaCadence::FMobaCadence()
{
	Minuteur = ::CreateWaitableTimerExW(nullptr, nullptr, 0x2 /* CREATE_WAITABLE_TIMER_HIGH_RESOLUTION, Windows 10 1803 */, TIMER_ALL_ACCESS); if (!Minuteur) { Minuteur = ::CreateWaitableTimerExW(nullptr, nullptr, 0, TIMER_ALL_ACCESS); }
}
FMobaCadence::~FMobaCadence() { if (Minuteur) { ::CloseHandle(Minuteur); } }
bool FMobaCadence::HandleMaxTickRate(float Max)
{
	if (!Minuteur || Max <= 0) { return false; } const double Pas = 1.0 / Max, Ici = FPlatformTime::Seconds(); Prochaine += Pas; if (Prochaine < Ici || Prochaine > Ici + Pas) { Prochaine = Ici + (Prochaine < Ici ? 0 : Pas); }
	const double Reste = Prochaine - Ici; if (Reste < 0.0001) { return true; }
	LARGE_INTEGER D; D.QuadPart = -(LONGLONG)(Reste * 1e7); if (!::SetWaitableTimer(Minuteur, &D, 0, nullptr, nullptr, 0)) { return false; }
	::WaitForSingleObject(Minuteur, 1000); return true;
}
#else
FMobaCadence::FMobaCadence() {} FMobaCadence::~FMobaCadence() {} bool FMobaCadence::HandleMaxTickRate(float) { return false; }
#endif
