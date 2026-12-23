#pragma once
#include "CoreMinimal.h"
#include "MobaData.h"

/** Palette et petits outils partages par tous les ecrans : nuit, ivoire, or vieilli, sarcelle. */
namespace MobaUI
{
	inline FLinearColor Hex(uint32 V, float A = 1) { FLinearColor C(FColor((V >> 16) & 255, (V >> 8) & 255, V & 255)); C.A = A; return C; }
	inline FLinearColor A(const FLinearColor& C, float V) { return FLinearColor(C.R, C.G, C.B, V); }

	inline const FLinearColor Night = Hex(0x0A0E16), Ivory = Hex(0xF6EEDC), Bone = Hex(0xD3CBB8), Mist = Hex(0x9A9C9F), Fog = Hex(0x666E7C);
	inline const FLinearColor Gold = Hex(0xD9AC5E), GoldHi = Hex(0xFFE3A6), GoldLo = Hex(0x6B5630), Teal = Hex(0x2FC6C0), TealLo = Hex(0x123A44);
	inline const FLinearColor BlueC = Hex(0x4C9DFF), RedC = Hex(0xFF5A4E), Life = Hex(0x43C46B), ManaC = Hex(0x3D7FF5), Amber = Hex(0xF0A93C), Clair = Hex(0xDAD6C8);
	inline const FLinearColor Encre(0.0022f, 0.0040f, 0.0075f, 1);      // fond des panneaux du client

	inline FLinearColor TeamUI(EMobaTeam T) { return T == EMobaTeam::Blue ? BlueC : (T == EMobaTeam::Neutral ? Amber : RedC); }
	inline FString Clock(float T) { const int32 X = FMath::Max(0, (int32)T); return FString::Printf(TEXT("%d:%02d"), X / 60, X % 60); }
	inline FString Num(float V) { return FString::FromInt((int32)V); }
	inline uint32 Key(int32 A1, int32 B1 = 0) { return HashCombine(GetTypeHash(A1), GetTypeHash(B1 + 7919)); }
	/** Sans accents ni majuscules, pour les recherches. */
	inline FString Nu(FString S)
	{
		S.ToLowerInline(); static const TCHAR* De = TEXT("àâäéèêëîïôöùûüçÀÂÄÉÈÊËÎÏÔÖÙÛÜÇ"); static const TCHAR* Vers = TEXT("aaaeeeeiioouuucaaaeeeeiioouuuc");
		for (TCHAR& C : S.GetCharArray()) { if (const TCHAR* P = C ? FCString::Strchr(De, C) : nullptr) { C = Vers[P - De]; } }
		return S;
	}
}
