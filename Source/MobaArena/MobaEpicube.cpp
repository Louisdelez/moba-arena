// Le compte Epicube, confie par Epicube Hub au lancement du jeu.
#include "MobaEpicube.h"
#include "MobaArena.h"
#include "HAL/PlatformMisc.h"
#include "Misc/Base64.h"

#if PLATFORM_WINDOWS
#include "Windows/AllowWindowsPlatformTypes.h"
#endif
THIRD_PARTY_INCLUDES_START
#define UI UI_ST
#include <openssl/evp.h>
#undef UI
THIRD_PARTY_INCLUDES_END
#if PLATFORM_WINDOWS
#include "Windows/HideWindowsPlatformTypes.h"
#endif

namespace
{
	struct FConfie
	{
		FString Jeton; TArray<uint8> Cle;
		FConfie()
		{
			auto Prend = [](const TCHAR* N) { const FString V = FPlatformMisc::GetEnvironmentVariable(N).TrimStartAndEnd(); FPlatformMisc::SetEnvironmentVar(N, TEXT("")); return V; };      // rien n'en reste pour les programmes lances ensuite
			Jeton = Prend(TEXT("EPICUBE_JETON")); FString S = Prend(TEXT("EPICUBE_CLE_SESSION")); while (S.Len() % 4) { S += TEXT("="); }
			if (!FBase64::Decode(S, Cle, EBase64Mode::UrlSafe) || Cle.Num() != 32) { Cle.Reset(); } if (Jeton.IsEmpty() || !Cle.Num()) { Jeton.Reset(); Cle.Reset(); }
		}
	};
	const FConfie& Confie() { static const FConfie C; return C; }
}

bool MobaEpicube::Pret() { return !Confie().Jeton.IsEmpty(); }
const FString& MobaEpicube::Jeton() { return Confie().Jeton; }

FString MobaEpicube::Preuve(const FString& Hote, const FString& Defi)
{
	const FTCHARToUTF8 M(*FString::Printf(TEXT("moba-arena/central/1\n%s\n%s"), *Hote.ToLower(), *Defi)); const TArray<uint8>& K = Confie().Cle; if (K.Num() != 32 || Defi.IsEmpty()) { return FString(); }
	uint8 S[64]; size_t N = sizeof(S); bool bBon = false;
	if (EVP_PKEY* P = EVP_PKEY_new_raw_private_key(EVP_PKEY_ED25519, nullptr, K.GetData(), K.Num()))
	{
		if (EVP_MD_CTX* C = EVP_MD_CTX_new()) { bBon = EVP_DigestSignInit(C, nullptr, nullptr, nullptr, P) == 1 && EVP_DigestSign(C, S, &N, reinterpret_cast<const uint8*>(M.Get()), M.Length()) == 1 && N == sizeof(S); EVP_MD_CTX_free(C); }
		EVP_PKEY_free(P);
	}
	return bBon ? FBase64::Encode(S, sizeof(S), EBase64Mode::UrlSafe) : FString();
}
