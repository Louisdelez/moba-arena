#include "MobaSon.h"
#include "Audio.h"
#include "AudioDevice.h"
#include "AudioMixerBlueprintLibrary.h"
#include "Components/AudioComponent.h"
#include "Engine/Engine.h"
#include "Engine/GameInstance.h"
#include "Engine/World.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/App.h"
#include "Misc/FileHelper.h"
#include "Misc/PackageName.h"
#include "Sound/SoundAttenuation.h"
#include "Sound/SoundBase.h"
#include "SubmixEffects/AudioMixerSubmixEffectDynamicsProcessor.h"
#include "MobaArena.h"
#include "MobaArene.h"
#include "MobaCartes.h"
#include "MobaCompagnons.h"
#include "MobaCreatures.h"
#include "MobaFx.h"
#include "MobaGameMode.h"
#include "MobaHero.h"
#include "MobaHUD.h"
#include "MobaLangue.h"
#include "MobaMiroir.h"
#include "MobaMonde.h"
#include "MobaNuee.h"
#include "MobaPlayerController.h"
#include "MobaReglages.h"
#include "MobaSurvie.h"
#include "MobaTerres.h"
#include "MobaTerresBetes.h"

const AMobaHero* FMobaSonSort::Qui = nullptr;

namespace
{
	struct FLigneSon { const TCHAR* Nom; int32 N; };
	const FLigneSon Table[] = {
#define SONS_TABLE
#include "MobaSonsTable.inl"
#undef SONS_TABLE
	};
	struct FHeroSon { const TCHAR* Mat; const TCHAR* Arme; };
	const FHeroSon Heros[] = {
#define SONS_HEROS
#include "MobaSonsTable.inl"
#undef SONS_HEROS
	};
	constexpr int32 NbHeros = UE_ARRAY_COUNT(Heros);

	/** Nombre de variantes ; 0 : ce son n'existe pas. */
	int32 Variantes(const FString& N) { static const TMap<FString, int32> M = [] { TMap<FString, int32> T; for (const FLigneSon& L : Table) { T.Add(L.Nom, L.N); } return T; }(); const int32* V = M.Find(N); return V ? *V : 0; }
	bool EstVoix(const FString& N) { return N.Len() > 1 && ((N[0] == 'V' && FChar::IsDigit(N[1])) || (N[0] == 'N' && N[1] == '_')); }
	bool Debute(const FString& N, const TCHAR* P) { return N.StartsWith(P, ESearchCase::CaseSensitive); }

	const AMobaUnit* DeQui(const UObject* C)
	{
		if (!C) { return nullptr; } if (const AMobaPet* P = Cast<AMobaPet>(C)) { return P->Maitre.IsValid() ? (const AMobaUnit*)P->Maitre.Get() : P; }
		if (const AMobaUnit* U = Cast<AMobaUnit>(C)) { return U; } if (const AMobaProjectile* P = Cast<AMobaProjectile>(C)) { return DeQui(P->Lanceur()); }
		if (const AMobaArea* A = Cast<AMobaArea>(C)) { return DeQui(A->Lanceur()); } if (const AMobaZone* Z = Cast<AMobaZone>(C)) { return DeQui(Z->Source.Get()); } return nullptr;
	}
	/** Nom d'une creature dans la liste des sons ; nul : elle n'en a pas. */
	const TCHAR* Espece(const AMobaUnit* U)
	{
		if (const AMobaMinion* M = Cast<AMobaMinion>(U)) { static const TCHAR* const N[] = { TEXT("sbire"), TEXT("mage"), TEXT("siege"), TEXT("super"), TEXT("belier") }; return N[FMath::Clamp((int32)M->Type, 0, 4)]; }
		if (const AMobaSauvage* S = Cast<AMobaSauvage>(U))
		{
			switch (S->Genre)
			{
			case ESauv::Lainier: return TEXT("lainier"); case ESauv::Cornebrousse: return TEXT("cornebrousse"); case ESauv::Caquet: return TEXT("caquet"); case ESauv::Fouisson: return TEXT("fouisson"); case ESauv::Levraut: return TEXT("levraut");
			case ESauv::Decousu: return TEXT("decousu"); case ESauv::Flecheur: return TEXT("flecheur"); case ESauv::Tisserelle: return TEXT("tisserelle"); case ESauv::Suintant: return TEXT("suintant"); case ESauv::Nocturin: return TEXT("nocturin"); case ESauv::Taupard: return TEXT("taupard");
			case ESauv::Loup: case ESauv::Louvard: return TEXT("loup"); case ESauv::Rapace: return TEXT("rapace"); case ESauv::Vasard: return TEXT("vasard"); case ESauv::Roncier: return TEXT("roncier"); case ESauv::Gardeau: return TEXT("gardeau"); case ESauv::Golem: return TEXT("golem");
			case ESauv::Colosse: return TEXT("colosse"); case ESauv::Filandiere: return TEXT("filandre"); case ESauv::Silure: return TEXT("silure"); case ESauv::Vouivre: return TEXT("vouivre"); case ESauv::Ravaudeur: return TEXT("ravaudeur"); default: return TEXT("decousu");
			}
		}
		if (const AMobaMonster* M = Cast<AMobaMonster>(U)) { static const TCHAR* const N[] = { TEXT("loup"), TEXT("golem"), TEXT("follet"), TEXT("filandre"), TEXT("gardeau"), TEXT("roncier"), TEXT("crapaud"), TEXT("rapace"), TEXT("crabe"), TEXT("vouivre"), TEXT("silure"), TEXT("loup"), TEXT("meulier"), TEXT("vasard"), TEXT("belier") }; const int32 T = (int32)M->Type; return T >= 0 && T < (int32)UE_ARRAY_COUNT(N) ? N[T] : TEXT("golem"); }
		return Cast<AMobaBete>(U) ? TEXT("decousu") : nullptr;
	}
	const TCHAR* NomCarte()
	{
		const FMobaCarte& C = Moba::Carte(); switch (C.Regle) { case EMobaRegle::Melee: return TEXT("pont"); case EMobaRegle::Domination: return TEXT("cratere"); case EMobaRegle::Royale: return TEXT("ile"); case EMobaRegle::Terres: return TEXT("terres"); case EMobaRegle::Arene: return TEXT("lice"); case EMobaRegle::Nuee: return TEXT("nuee"); default: break; }
		const FString N = C.Niveau; return N == TEXT("Val") ? TEXT("val") : N == TEXT("Pont") ? TEXT("pont") : N == TEXT("Cratere") ? TEXT("cratere") : TEXT("bois");
	}
}

// ================================================================= Le bon nom
bool MobaSon::Precise(const UObject* Ctx, FString& N, float& V, bool bAuteur)
{
	const AMobaUnit* U = bAuteur ? DeQui(Ctx) : nullptr; const AMobaHero* H = Cast<AMobaHero>(U);
	if (H && FMobaSonSort::Qui == H && (Debute(N, TEXT("S_")) || N == TEXT("J_eclair"))) { return false; }      // son sort s'entend deja
	if (!Debute(N, TEXT("S_"))) { return true; }
	const FString G = N.Mid(2); auto Devient = [&N, &V](const TCHAR* X, float K = 1) { N = X; V *= K; return true; };
	if (G == TEXT("Gold")) { return Devient(TEXT("J_or")); } if (G == TEXT("LevelUp")) { const AMobaGameMode* M = AMobaGameMode::Get(Ctx); return M && M->Nuee() ? false : Devient(TEXT("J_niveau")); }      // la Nuee a le sien
	if (G == TEXT("Warning")) { return Devient(TEXT("J_alerte")); }
	if (G == TEXT("Death")) { return Devient(TEXT("J_mort")); } if (G == TEXT("Horn")) { return Devient(TEXT("J_cor")); } if (G == TEXT("Recall")) { return Devient(TEXT("J_passage")); }
	if (G == TEXT("Click")) { return Devient(TEXT("U_clic")); } if (G == TEXT("Announce")) { return Devient(TEXT("U_message"), 0.7f); } if (G == TEXT("Turret")) { return Devient(TEXT("J_tour")); }
	if (U && U->IsStructure()) { return G == TEXT("Boom") ? Devient(U->Kind == EMobaKind::Nexus ? TEXT("J_nexus") : U->Kind == EMobaKind::Inhibitor ? TEXT("J_inhibiteur") : TEXT("J_tour_tombe")) : Devient(TEXT("J_tour")); }
	if (U && !H) { const TCHAR* E = Espece(U); if (!E) { return true; } N = FString::Printf(TEXT("K_%s_a"), E); return Variantes(N) > 0; }

	const bool bCoup = G == TEXT("Hit") || G == TEXT("Shoot"); const TCHAR* Mat = TEXT("pierre"); const TCHAR* Arme = TEXT("epee");
	if (H) { const FHeroSon& X = Heros[FMath::Clamp(H->Style() - 1, 0, NbHeros - 1)]; Mat = X.Mat; Arme = X.Arme; }
	else if (G == TEXT("Buff") || G == TEXT("Cast")) { Mat = TEXT("lumiere"); }
	if (G == TEXT("Dash")) { N = TEXT("J_elan"); }
	else if (bCoup) { N = Arme[0] == '@' ? FString::Printf(TEXT("T_%s"), Mat) : FString::Printf(TEXT("F_%s"), Arme); }
	else if (G == TEXT("Slash")) { N = FCString::Strcmp(Mat, TEXT("acier")) ? FString::Printf(TEXT("I_%s"), Mat) : FString(TEXT("J_taille")); }
	else if (G == TEXT("Boom")) { N = FString::Printf(TEXT("B_%s"), Mat); } else if (G == TEXT("Impact")) { N = FString::Printf(TEXT("I_%s"), Mat); }
	else if (G == TEXT("Cast") || G == TEXT("Buff")) { N = FString::Printf(TEXT("L_%s"), Mat); V *= 0.8f; }
	return true;
}
FString MobaSon::NomSort(const AMobaHero* H, int32 S)
{
	// Le numero du sort dans la fiche : une autre forme a les siens, et un ultime vole garde le bruit de son vrai champion.
	const FMobaAbility* A = &H->Sort(S); int32 Qui = H->Style() - 1, I = -1; const TArray<FMobaAbility>& L = H->Def().Abilities; for (int32 k = 0; k < L.Num(); ++k) { if (&L[k] == A) { I = k; } }
	if (I < 0) { const TArray<FMobaHeroDef>& T = Moba::Heroes(); for (int32 h = 0; h < T.Num(); ++h) { if (T[h].Abilities.IsValidIndex(S) && &T[h].Abilities[S] == A) { Qui = T[h].Corps(h); I = S; } } }
	return FString::Printf(TEXT("C%d_%d"), Qui, I);
}
void MobaSon::Sort(AMobaHero* H, int32 S, const FString& N)
{
	const FVector P = H->GetActorLocation(); static const bool bNote = FString(FCommandLine::Get()).Contains(TEXT("MobaSonEssai=")); if (bNote) { UE_LOG(LogMoba, Display, TEXT("SORT %s"), *N); }      // essais : meme lance trop loin pour etre entendu
	if (!H->Def().bMod && Variantes(N) > 0) { Moba::Sound(H, N, P, 0.7f); } else { Moba::Sound(H, TEXT("S_Cast"), P, 0.6f); }
	if (S == 3 && !H->Def().bMod) { Cri(H, TEXT("ultime"), 0.95f); }
}
uint16 MobaSon::Numero(const FString& Nom) { static const TMap<FString, uint16> M = [] { TMap<FString, uint16> T; for (int32 i = 0; i < (int32)UE_ARRAY_COUNT(Table); ++i) { T.Add(Table[i].Nom, (uint16)i); } return T; }(); const uint16* N = M.Find(Nom); return N ? *N : 0xFFFF; }
FString MobaSon::ParNumero(uint16 N) { return N < UE_ARRAY_COUNT(Table) ? FString(Table[N].Nom) : FString(); }
void MobaSon::Ici(const UObject* Ctx, const TCHAR* Nom, const FVector& P, float V)
{
	UMobaSon* M = UMobaSon::Get(Ctx); const APlayerController* PC = M ? Ctx->GetWorld()->GetFirstPlayerController() : nullptr; const APawn* Cam = PC ? PC->GetPawn() : nullptr; if (!Cam) { return; }
	const float A = FMath::Clamp(1.f - ((float)FVector::Dist2D(Cam->GetActorLocation(), P) - 700.f) / Portee(Nom), 0.f, 1.f); if (A > 0.02f) { M->Joue(Nom, V * A, FMath::FRandRange(0.96f, 1.04f), &P); }
}
void MobaSon::Bete(const AMobaUnit* U, TCHAR Quoi, float V) { if (const TCHAR* E = Espece(U)) { const FString N = FString::Printf(TEXT("K_%s_%c"), E, Quoi); if (Variantes(N) > 0) { Moba::Sound(U, N, U->GetActorLocation(), V); } } }
void MobaSon::Cri(const AMobaHero* H, const TCHAR* Moment, float V) { if (!H->bDisplay && !H->Def().bMod) { Moba::Sound(H, FString::Printf(TEXT("V%d_%s"), H->Style() - 1, Moment), H->GetActorLocation(), V, 1); } }
float MobaSon::Portee(const FString& N) { return N == TEXT("J_tour_tombe") || N == TEXT("J_inhibiteur") || N == TEXT("J_nexus") || N == TEXT("J_belier") ? 5200.f : EstVoix(N) || (Debute(N, TEXT("K_")) && N.EndsWith(TEXT("_c"))) ? 2000.f : 1300.f; }
float MobaSon::Volume(const FString& N)
{
	auto Fam = [](EOpt Muet, EOpt Vol) { return MobaOpt::Oui(Muet) ? 0.f : MobaOpt::Val(Vol) / 100; };
	if (Debute(N, TEXT("M_"))) { return Fam(EOpt::MuetMusique, EOpt::VolMusique); }
	if (Debute(N, TEXT("N_")) || N == TEXT("J_alerte") || N == TEXT("J_meurtre")) { return Fam(EOpt::MuetAnnonce, EOpt::VolAnnonce); } if (EstVoix(N)) { return Fam(EOpt::MuetVoix, EOpt::VolVoix); }
	if (Debute(N, TEXT("U_")) || N == TEXT("J_or") || N == TEXT("J_niveau")) { return Fam(EOpt::MuetInterface, EOpt::VolInterface); } return Fam(EOpt::MuetEffets, EOpt::VolEffets);
}
void MobaSon::Parle(const UObject* Ctx, int32 Hero, const TCHAR* Moment, float Dans) { if (UMobaSon* M = UMobaSon::Get(Ctx)) { M->Parle(Hero, Moment, Dans); } }
void MobaSon::Dit(const UObject* Ctx, const TCHAR* Cle, float Dans) { if (UMobaSon* M = UMobaSon::Get(Ctx)) { M->Dit(Cle, Dans); } }
void MobaSon::Ordre(const AMobaHero* H, bool bAttaque) { if (UMobaSon* M = UMobaSon::Get(H)) { M->Ordre(H, bAttaque); } }

// ================================================================= L'annonceur
void MobaSon::Annonce(AMobaGameMode* G, const FString& T, bool bSon)
{
	UMobaSon* M = UMobaSon::Get(G); if (!M) { return; }
	/** Debut de la phrase affichee, voix, bruit et sa force. L'ordre compte : la premiere qui convient. */
	struct FDit { const TCHAR* Debut; const TCHAR* Cle; const TCHAR* Bruit; float V; };
	static const FDit L[] = {
		{ TEXT("Les sbires sont en route"), TEXT("sbires"), TEXT("J_vague"), 0.5f }, { TEXT("Premier sang"), TEXT("sang"), TEXT("J_meurtre"), 0.6f }, { TEXT("Doublé de"), TEXT("double"), TEXT("J_meurtre"), 0.6f }, { TEXT("TRIPLÉ"), TEXT("triple"), TEXT("J_meurtre"), 0.7f },
		{ TEXT("QUADRUPLÉ"), TEXT("quadruple"), TEXT("J_meurtre"), 0.8f }, { TEXT("QUINTUPLÉ"), TEXT("quintuple"), TEXT("J_meurtre"), 0.9f }, { TEXT("Vous êtes à terre"), TEXT("aterre"), nullptr, 0 }, { TEXT("Vous : éliminé"), TEXT("aterre"), nullptr, 0 }, { TEXT("Vous avez éliminé"), TEXT("elimine"), TEXT("J_meurtre"), 0.6f },
		{ TEXT("Une tour ennemie"), TEXT("tour"), nullptr, 0 }, { TEXT("Votre équipe a perdu une tour"), TEXT("tour_perdue"), nullptr, 0 }, { TEXT("Inhibiteur ennemi"), TEXT("inhib"), nullptr, 0 }, { TEXT("Votre inhibiteur"), TEXT("inhib_perdu"), nullptr, 0 }, { TEXT("Un inhibiteur"), TEXT("inhib_retour"), nullptr, 0 },
		{ TEXT("L'équipe bleue a terrassé"), TEXT("objectif"), nullptr, 0 }, { TEXT("L'équipe rouge a terrassé"), TEXT("objectif_perdu"), nullptr, 0 }, { TEXT("Votre équipe porte l’âme"), TEXT("ame"), TEXT("J_autel"), 0.6f }, { TEXT("L’ennemi porte l’âme"), TEXT("ame_perdue"), TEXT("J_perte"), 0.6f },
		{ TEXT("Le Bélier des écluses combat pour votre"), TEXT("belier"), TEXT("J_belier"), 0.6f }, { TEXT("Le Bélier des écluses combat pour l"), TEXT("belier_perdu"), TEXT("J_belier"), 0.6f }, { TEXT("Les autels"), TEXT("autels"), TEXT("J_autel"), 0.5f },
		{ TEXT("Votre équipe tient "), nullptr, TEXT("J_capture"), 0.45f }, { TEXT("Les deux autels sont à vous"), nullptr, TEXT("J_capture"), 0.5f }, { TEXT("Les deux autels sont à l"), nullptr, TEXT("J_perte"), 0.4f }, { TEXT("Votre équipe domine"), nullptr, TEXT("J_capture"), 0.55f }, { TEXT("L’ennemi domine"), nullptr, TEXT("J_perte"), 0.5f }, { TEXT("L’ennemi tient "), nullptr, TEXT("J_perte"), 0.4f }, { TEXT("L'ennemi a pris"), nullptr, TEXT("J_perte"), 0.4f },
		{ TEXT("La toile se resserre dans"), TEXT("toile_bientot"), nullptr, 0 }, { TEXT("La toile se re"), TEXT("toile"), TEXT("Il_toile"), 0.6f }, { TEXT("Un trésor"), TEXT("tresor"), TEXT("Il_largage"), 0.5f }, { TEXT("De nouveaux coffres"), nullptr, TEXT("Il_coffre"), 0.4f },
		{ TEXT("Ils arrivent"), TEXT("arrivent"), TEXT("Nu_nuee"), 0.6f }, { TEXT("Vous êtes encerclés"), TEXT("encercle"), TEXT("J_alerte"), 0.5f }, { TEXT("Un meneur"), TEXT("meneur"), TEXT("Nu_meneur"), 0.6f },
		{ TEXT("Défi : "), TEXT("defi"), TEXT("Nu_defi"), 0.5f }, { TEXT("Défi relevé"), TEXT("defi_ok"), TEXT("Nu_defi_ok"), 0.6f }, { TEXT("Défi manqué"), TEXT("defi_rate"), TEXT("J_perte"), 0.4f },
		{ TEXT("Manche gagnée"), TEXT("manche_ok"), TEXT("Li_gagne"), 0.6f }, { TEXT("Manche perdue"), TEXT("manche_non"), TEXT("Li_perd"), 0.5f }, { TEXT("Votre fil est rompu"), TEXT("manche_non"), TEXT("Li_perd"), 0.6f }, { TEXT("Décret"), TEXT("decret"), TEXT("Li_decret"), 0.5f },
		{ TEXT("Le jour se lève"), TEXT("jour"), TEXT("Te_jour"), 0.5f }, { TEXT("Nuit décousue"), TEXT("nuit_rouge"), TEXT("Te_nuit_rouge"), 0.7f }, { TEXT("La nuit tombe"), TEXT("nuit"), TEXT("Te_nuit"), 0.5f }, { TEXT("Camp nettoyé"), nullptr, TEXT("Nu_defi_ok"), 0.5f } };
	const AMobaHero* Moi = G->PlayerHero; const TCHAR* Cle = nullptr; const TCHAR* Bruit = nullptr; float V = 0; bool bLu = false;
	for (const FDit& D : L) { if (T.StartsWith(D.Debut, ESearchCase::CaseSensitive)) { Cle = D.Cle; Bruit = D.Bruit; V = D.V; bLu = true; break; } }
	if (!bLu && T == Moba::Carte().Accueil) { Cle = NomCarte(); bLu = true; }
	if (!bLu && T.EndsWith(TEXT(" est là"), ESearchCase::CaseSensitive)) { Cle = TEXT("maitre"); Bruit = TEXT("Nu_maitre"); V = 0.8f; bLu = true; }
	if (!bLu && (T.EndsWith(TEXT(" est vaincu")) || T.EndsWith(TEXT(" est tombé")) || T.Contains(TEXT(" est à terre : ")))) { Bruit = TEXT("Nu_defi_ok"); V = 0.7f; bLu = true; }
	if (!bLu && T.EndsWith(TEXT(" est à terre"))) { Cle = TEXT("allie"); bLu = true; }
	if (FString Q, A; !bLu && T.Split(TEXT(" a éliminé "), &Q, &A)) { bLu = true; for (const AMobaHero* H : G->Heroes) { if (H && H != Moi && Moi && H->Team == Moi->Team && H->DisplayName == A) { Cle = TEXT("allie"); } } }
	if (Bruit) { M->Joue(Bruit, V, 1, nullptr); } if (Cle) { M->Dit(Cle, 0); } if (!bLu && bSon) { M->Joue(TEXT("U_message"), 0.3f, 1, nullptr); }
	if (Moi && Bruit && !FCString::Strcmp(Bruit, TEXT("J_meurtre")) && (T.StartsWith(TEXT("Vous avez"), ESearchCase::CaseSensitive) || T.Contains(Moi->DisplayName))) { M->Parle(Moi->Style() - 1, TEXT("victime"), 1.7f); }
}

// ================================================================= Charger et jouer
/** Le temps que le son prend au jeu, image par image (essais seulement). */
namespace
{
	struct FMobaCout { double Total = 0, Max = 0, Image = 0; int32 N = 0, Longues = 0, Dedans = 0; uint64 Vue = 0; } GCout;
	struct FMobaPese
	{
		const bool b; const double D; FMobaPese(bool bPese) : b(bPese && ++GCout.Dedans == 1), D(b ? FPlatformTime::Seconds() : 0), bCompte(bPese) {} const bool bCompte;
		~FMobaPese()
		{
			if (bCompte) { --GCout.Dedans; } if (!b) { return; } const double X = FPlatformTime::Seconds() - D;
			if (GCout.Vue != GFrameCounter) { GCout.Max = FMath::Max(GCout.Max, GCout.Image); GCout.Longues += GCout.Image > 0.0005; ++GCout.N; GCout.Image = 0; GCout.Vue = GFrameCounter; } GCout.Image += X; GCout.Total += X;
		}
	};
}
UMobaSon* UMobaSon::Get(const UObject* Ctx)
{
	const UWorld* W = Ctx && !Moba::Serveur() ? Ctx->GetWorld() : nullptr; const UGameInstance* I = W ? W->GetGameInstance() : nullptr; return I ? I->GetSubsystem<UMobaSon>() : nullptr;
}
bool UMobaSon::ShouldCreateSubsystem(UObject* Outer) const { return !IsRunningDedicatedServer() && !IsRunningCommandlet() && FApp::CanEverRenderAudio(); }
void UMobaSon::Deinitialize() { Enregistre(true); for (FMobaPiste& P : Pistes) { if (IsValid(P.C)) { P.C->Stop(); } } Pistes.Reset(); Boucles.Reset(); Sons.Reset(); File.Reset(); Super::Deinitialize(); }

void UMobaSon::Borne()
{
	const UWorld* W = GetWorld(); if (Limite || !W || !W->GetAudioDeviceRaw()) { return; } Limite = NewObject<USubmixEffectDynamicsProcessorPreset>(this); FSubmixEffectDynamicsProcessorSettings R;
	R.DynamicsProcessorType = ESubmixEffectDynamicsProcessorType::Limiter; R.PeakMode = ESubmixEffectDynamicsPeakMode::Peak; R.LinkMode = ESubmixEffectDynamicsChannelLinkMode::Peak; R.InputGainDb = 5; R.ThresholdDb = -4; R.KneeBandwidthDb = 4; R.LookAheadMsec = 4; R.AttackTimeMsec = 1; R.ReleaseTimeMsec = 120;
	Limite->SetSettings(R); UAudioMixerBlueprintLibrary::AddMasterSubmixEffect(this, Limite);
}
void UMobaSon::Enregistre(bool bFin)
{
	UWorld* W = GetWorld(); FAudioDevice* D = W ? W->GetAudioDeviceRaw() : nullptr; if (!D) { return; }
	if (!bFin) { if (Essai.IsEmpty() && FParse::Value(FCommandLine::Get(), TEXT("MobaSonEssai="), Essai)) { GEngine->SetMaxFPS(30); D->StartRecording(nullptr, 180); } return; }      // ce rendu avance de 1/30 s par image
	if (Essai.IsEmpty()) { return; }
	float Voies = 2, Hz = 48000; Audio::FAlignedFloatBuffer& B = D->StopRecording(nullptr, Voies, Hz); TArray<int16> P; P.Reserve(B.Num()); for (float X : B) { P.Add((int16)FMath::Clamp(X * 32767.f, -32768.f, 32767.f)); }
	TArray<uint8> F; SerializeWaveFile(F, (const uint8*)P.GetData(), P.Num() * 2, (int32)Voies, (int32)Hz); FFileHelper::SaveArrayToFile(F, *Essai); UE_LOG(LogMoba, Display, TEXT("SON enregistre : %.1f s"), P.Num() / FMath::Max(1.f, Voies * Hz)); Essai.Reset();
	UE_LOG(LogMoba, Display, TEXT("SON cout : %.4f ms par image, au plus %.3f ms, %d images au-dessus de 0.5 ms sur %d"), GCout.Total * 1000 / FMath::Max(1, GCout.N), GCout.Max * 1000, GCout.Longues, GCout.N);
}

/** Une voix a un fichier par langue ; le reste est le meme pour tous. */
FName UMobaSon::Fichier(const FString& N) const { return EstVoix(N) ? FName(*FString::Printf(TEXT("%s/%s"), MobaLangue::Active() == 1 ? TEXT("en") : TEXT("fr"), *N)) : FName(*N); }
USoundBase* UMobaSon::Prend(FName Cle) { const TObjectPtr<USoundBase>* S = Sons.Find(Cle); return S ? S->Get() : nullptr; }
void UMobaSon::Demande(FName Cle, bool bVite)
{
	if (Cle.IsNone() || Sons.Contains(Cle) || EnRoute.Contains(Cle) || Absents.Contains(Cle)) { return; }
	const FString F = Cle.ToString(), Base = FPaths::GetBaseFilename(F), P = FString::Printf(TEXT("/Game/Moba/Audio/%s%s"), F.Contains(TEXT("/")) ? TEXT("Voix/") : TEXT(""), *F);
	if (!FPackageName::DoesPackageExist(P)) { Absents.Add(Cle); if (Moba::Essai()) { UE_LOG(LogMoba, Display, TEXT("SON absent : %s"), *F); } return; }
	EnRoute.Add(Cle); const FSoftObjectPath O(P + TEXT(".") + Base);
	Flux.RequestAsyncLoad(O, FStreamableDelegate::CreateWeakLambda(this, [this, Cle, O]() { EnRoute.Remove(Cle); if (USoundBase* S = Cast<USoundBase>(O.ResolveObject())) { Sons.Add(Cle, S); } else { Absents.Add(Cle); } }), bVite ? FStreamableManager::AsyncLoadHighPriority : FStreamableManager::DefaultAsyncLoadPriority);
}
float UMobaSon::Lance(USoundBase* S, float V, float H, const FVector* Ou)
{
	if (!Essai.IsEmpty()) { UE_LOG(LogMoba, Display, TEXT("SON %.2f %s %.3f"), FPlatformTime::Seconds() - GStartTime, *S->GetName(), V); }
	UWorld* W = GetWorld(); if (!W) { return 0; } const APlayerController* PC = Ou ? W->GetFirstPlayerController() : nullptr; const APawn* Cam = PC ? PC->GetPawn() : nullptr;
	if (Cam)
	{
		// La distance est deja dans le volume : la place ne sert qu'a la gauche et a la droite.
		if (!Cote) { Cote = NewObject<USoundAttenuation>(this); FSoundAttenuationSettings& A = Cote->Attenuation; A.bAttenuate = false; A.bSpatialize = true; A.bAttenuateWithLPF = false; A.bEnableListenerFocus = false; A.bEnableOcclusion = false; A.bEnableReverbSend = false; }
		FVector L, F, R; PC->GetAudioListenerPosition(L, F, R); const float X = FMath::Clamp((float)FVector::DotProduct(*Ou - Cam->GetActorLocation(), R) / 1500.f, -1.f, 1.f);
		UGameplayStatics::PlaySoundAtLocation(W, S, L + F * 1000 + R * (X * 620), FRotator::ZeroRotator, V, H, 0, Cote);
	}
	else { UGameplayStatics::PlaySound2D(W, S, V, H); }
	return S->GetDuration() / FMath::Max(0.1f, H);
}
void UMobaSon::Joue(const FString& Nom, float V, float H, const FVector* Ou)
{
	FMobaPese Pese(!Essai.IsEmpty());
	const float K = V * MobaSon::Volume(Nom); if (K <= 0.004f || Nom.IsEmpty()) { return; }
	const double T = FPlatformTime::Seconds(); const bool bVoix = EstVoix(Nom); FPasse& P = Passes.FindOrAdd(FName(*Nom));
	const bool bCoup = Debute(Nom, TEXT("K_")) || Debute(Nom, TEXT("Nu_")) || Debute(Nom, TEXT("F_")) || Debute(Nom, TEXT("T_"));
	if (T - P.Avant < (bVoix ? 9.0 : Nom == TEXT("Nu_perle") ? 0.09 : bCoup ? 0.06 : 0.04)) { return; }
	int32 Ici = -1; for (int32 k = 0; k < (bVoix ? 1 : bCoup ? 3 : 4); ++k) { if (P.Fin[k] <= T) { Ici = k; break; } } if (Ici < 0) { return; }
	FString N = Nom; if (const int32 Nb = Variantes(Nom); Nb > 1) { int32 Q = FMath::RandRange(1, Nb - 1); if (Q >= P.Der) { ++Q; } P.Der = Q; N += FString::Printf(TEXT("_v%d"), Q); }      // jamais deux fois la meme de suite
	const FName Cle = Fichier(N); P.Avant = T;
	if (USoundBase* S = Prend(Cle)) { P.Fin[Ici] = T + FMath::Min(1.5f, Lance(S, K, H, Ou)); return; }
	Demande(Cle, true); if (!Essai.IsEmpty() && Absents.Contains(Cle)) { UE_LOG(LogMoba, Display, TEXT("SON %.2f %s %.3f (absent)"), FPlatformTime::Seconds() - GStartTime, *N, K); } if (!Absents.Contains(Cle) && Retards.Num() < 40) { Retards.Add({ Cle, K, H, Ou != nullptr, Ou ? *Ou : FVector::ZeroVector, T + (bVoix ? 0.7 : 0.2) }); }
}
/** Ce qui servira dans cette partie d'abord ; tout le reste suit doucement. */
void UMobaSon::Prepare(const AMobaGameMode* G)
{
	TArray<FName> D; auto Met = [&D](const FString& N) { const int32 V = Variantes(N); if (V == 1) { D.Add(FName(*N)); } for (int32 k = 1; V > 1 && k <= V; ++k) { D.Add(FName(*FString::Printf(TEXT("%s_v%d"), *N, k))); } };
	for (const FLigneSon& L : Table) { if (L.Nom[0] == 'U' && L.Nom[1] == '_') { Met(L.Nom); } }
	// L'interface tout de suite, d'un coup : au lancement, elle attendrait derriere des milliers de fichiers et les premiers clics seraient muets.
	const double T0 = FPlatformTime::Seconds(); int32 Nb = 0; for (const FName& C : D) { if (!Sons.Contains(C) && !Absents.Contains(C)) { const FString F = C.ToString(); if (USoundBase* S = LoadObject<USoundBase>(nullptr, *FString::Printf(TEXT("/Game/Moba/Audio/%s.%s"), *F, *F))) { Sons.Add(C, S); ++Nb; } } }
	if (Nb && Moba::Essai()) { UE_LOG(LogMoba, Display, TEXT("SON interface : %d sons en %.0f ms"), Nb, (FPlatformTime::Seconds() - T0) * 1000); }
	if (G && (G->Loading() || G->IsPlaying()))
	{
		TArray<int32> Qui; for (const AMobaHero* H : G->Heroes) { if (H && Qui.Num() < 16) { Qui.AddUnique(H->Style() - 1); } } for (int32 H : G->Roster) { if (Moba::Heroes().IsValidIndex(H) && Qui.Num() < 16) { Qui.AddUnique(Moba::Heroes()[H].Corps(H)); } }
		for (int32 H : Qui)
		{
			if (H < 0 || H >= NbHeros) { continue; } for (int32 k = 0; k < 7; ++k) { Met(FString::Printf(TEXT("C%d_%d"), H, k)); } const FHeroSon& X = Heros[H]; Met(X.Arme[0] == '@' ? FString::Printf(TEXT("T_%s"), X.Mat) : FString::Printf(TEXT("F_%s"), X.Arme)); for (TCHAR K : { 'L', 'I', 'B' }) { Met(FString::Printf(TEXT("%c_%s"), K, X.Mat)); }
			for (const TCHAR* M : { TEXT("ultime"), TEXT("mort") }) { D.Add(Fichier(FString::Printf(TEXT("V%d_%s"), H, M))); }
		}
	}
	for (const FLigneSon& L : Table) { if (FString N = L.Nom; !Debute(N, TEXT("A_")) && !Debute(N, TEXT("M_"))) { Met(N); } }
	TSet<FName> Vu; File.Reset(); for (int32 i = D.Num() - 1; i >= 0; --i) { File.Add(D[i]); }      // on prend par la fin
}

// ================================================================= Les voix
void UMobaSon::Parle(int32 Hero, const TCHAR* Moment, float Dans)
{
	if (Hero < 0 || Hero >= NbHeros) { return; } const FName C = Fichier(FString::Printf(TEXT("V%d_%s"), Hero, Moment)); Demande(C, true); const double T = FPlatformTime::Seconds();
	Suite.RemoveAll([](const FPhrase& P) { return !P.bAnnonce; }); Suite.Add({ C, T + Dans, T + Dans + (FCString::Strcmp(Moment, TEXT("debut")) ? 2.5 : 7), false });      // il n'a qu'une bouche : la derniere phrase remplace celle qui attendait
}
void UMobaSon::Dit(const TCHAR* Cle, float Dans)
{
	const FName C = Fichier(FString(TEXT("N_")) + Cle); Demande(C, true); const double T = FPlatformTime::Seconds(); int32 N = 0; for (const FPhrase& P : Suite) { if (P.bAnnonce) { if (P.Cle == C) { return; } ++N; } }
	if (N < 3) { Suite.Add({ C, T + Dans, T + Dans + 5, true }); }
}
void UMobaSon::Ordre(const AMobaHero* H, bool bAttaque)
{
	const double T = FPlatformTime::Seconds(); if (T < OrdreT || T < VoixFin + 3 || Suite.Num() || !H || H->bDead || H->Def().bMod) { return; }
	OrdreT = T + (bAttaque ? 5 : 8); if (FMath::FRand() < (bAttaque ? 0.35f : 0.30f)) { OrdreT = T + (bAttaque ? 14 : 22); Parle(H->Style() - 1, bAttaque ? TEXT("attaque") : FMath::RandBool() ? TEXT("marche1") : TEXT("marche2"), 0); }
}
void UMobaSon::Phrases(double T)
{
	for (int32 i = 0; i < Suite.Num(); ++i)
	{
		const FPhrase P = Suite[i]; if (T > P.Fin || Absents.Contains(P.Cle)) { if (!Essai.IsEmpty()) { UE_LOG(LogMoba, Display, TEXT("SON %.2f %s 0.000 (%s)"), FPlatformTime::Seconds() - GStartTime, *FPaths::GetBaseFilename(P.Cle.ToString()), Absents.Contains(P.Cle) ? TEXT("absent") : TEXT("trop tard")); } Suite.RemoveAt(i--); continue; } if (T < P.Des || T < AnnonceFin || (!P.bAnnonce && T < VoixFin)) { continue; }
		USoundBase* S = Prend(P.Cle); if (!S) { continue; } Suite.RemoveAt(i--); const float V = MobaSon::Volume(FPaths::GetBaseFilename(P.Cle.ToString())) * (P.bAnnonce ? 0.85f : 0.75f);
		if (V > 0.004f) { (P.bAnnonce ? AnnonceFin : VoixFin) = T + Lance(S, V, 1, nullptr) + 0.2; }
	}
}

// ================================================================= Musique. Aucun fond en boucle (vent, riviere...) : en continu pendant une partie, c'est insupportable.
bool UMobaSon::Ouvre(const FString& Nom, float V)
{
	const FName C(*Nom); USoundBase* S = Prend(C); if (!S) { Demande(C, true); return false; }
	const float D = S->GetDuration(); float De = 0; if (const float* R = Reprise.Find(C); R && *R > 8 && *R < D - 25) { De = *R; } Reprise.Remove(C);
	UAudioComponent* A = UGameplayStatics::CreateSound2D(GetWorld(), S, 0.01f, 1, De, nullptr, false, false); if (!A) { return false; } A->bIsUISound = true; A->Play(De); if (!Essai.IsEmpty()) { UE_LOG(LogMoba, Display, TEXT("SON %.2f %s %.3f (depuis %.0f s)"), FPlatformTime::Seconds() - GStartTime, *Nom, V * MobaSon::Volume(Nom), De); }
	FMobaPiste P; P.C = A; P.Nom = C; P.But = V; P.Duree = D; P.Depart = FPlatformTime::Seconds() - De; P.Fondu = De > 0 ? 3.f : 0.4f; Pistes.Add(P); return true;
}
void UMobaSon::Ferme(float Fondu) { for (FMobaPiste& P : Pistes) { P.But = 0; P.Fondu = Fondu; } }
void UMobaSon::Mene(float Dt, double T)
{
	for (int32 i = Pistes.Num() - 1; i >= 0; --i)
	{
		FMobaPiste& P = Pistes[i]; const float Ou = float(T - P.Depart); const bool bMorte = !IsValid(P.C) || P.C->GetWorld() != GetWorld(), bFinie = P.Duree > 0 && Ou > P.Duree;
		if (!bMorte && !bFinie) { P.V = FMath::FInterpConstantTo(P.V, P.But, Dt, 1.f / FMath::Max(0.05f, P.Fondu)); const float K = P.V * MobaSon::Volume(P.Nom.ToString()) * (T < AnnonceFin ? 0.55f : 1.f); P.C->SetVolumeMultiplier(FMath::Max(0.0001f, K)); if (P.V > 0.0005f || P.But > 0) { continue; } }
		if (!bFinie) { Reprise.Add(P.Nom, Ou); } if (IsValid(P.C)) { P.C->Stop(); } Pistes.RemoveAt(i);
	}
}
void UMobaSon::Fond(AMobaGameMode* G, float Dt, double T)
{
	FString Mu; float Vm = 0.55f, Repos = 8; bool bUne = false; const APlayerController* PC = GetWorld()->GetFirstPlayerController(); const AMobaHUD* Hud = PC ? Cast<AMobaHUD>(PC->GetHUD()) : nullptr; const AMobaHero* Moi = G->PlayerHero;
	if (G->Phase == EMobaPhase::Select)
	{
		const int32 E = Hud ? (int32)Hud->Screen : -1; const bool bChoix = Hud && (Hud->Screen == EMobaScreen::Choix || Hud->Screen == EMobaScreen::Final);
		if (!G->Loading() && Hud) { Mu = bChoix ? TEXT("M_choix") : TEXT("M_accueil"); if (bChoix) { Vm = 0.5f; } if (E != EcranVu) { if (Hud->Screen == EMobaScreen::Choix) { Dit(TEXT("choisir"), 0.6f); } EcranVu = E; } }
	}
	else if (G->Phase == EMobaPhase::Ended) { Mu = G->Winner == EMobaTeam::Blue ? TEXT("M_victoire") : TEXT("M_defaite"); Vm = 0.72f; bUne = true; }
	else
	{
		const FMobaCarte& C = Moba::Carte(); Mu = FString(TEXT("M_")) + NomCarte(); Vm = 0.34f;
		Repos = 70; bool bMaitre = false;
		if (G->Terres && Moi && G->Terres->M)
		{
			const bool bS = FMobaGraine::SousTerre(FMobaMonde::Case(Moi->GetActorLocation())), bN = !bS && G->Terres->FaitNuit();
			Mu = bS ? TEXT("M_grotte") : bN ? TEXT("M_terres_nuit") : TEXT("M_terres_jour"); Repos = 90;
		}
		else if (G->Survie) { if (G->Survie->Etape >= 4) { Mu = TEXT("M_ile_fin"); Repos = 15; } }
		else if (const AMobaArene* Li = G->Arene()) { Mu = Li->Moment == ELice::Combat ? TEXT("M_lice") : TEXT("M_marche"); Repos = 3; }
		else if (const AMobaNuee* Nu = G->Nuee()) { Repos = 3; Vm = 0.38f; bMaitre = Nu->Boss >= 0; }
		if (!C.bEpreuve() && Moi) { for (const AMobaUnit* U : G->Units) { const AMobaMonster* B = Cast<AMobaMonster>(U); if (IsValid(B) && !B->bDead && B->Grand() && B->HP < B->Stats.HP * 0.995f && FVector::Dist2D(B->GetActorLocation(), Moi->GetActorLocation()) < 1700) { MaitreT = T + 5; break; } } bMaitre = T < MaitreT; }
		if (bMaitre) { Mu = TEXT("M_maitre"); Vm = 0.42f; Repos = 2; }
	}
	if (MobaSon::Volume(TEXT("M_")) <= 0) { Mu.Reset(); }
	// La musique finie, on laisse respirer avant de la reprendre.
	if (Mu != MuVue) { Ferme(MuVue.IsEmpty() ? 0.1f : bUne ? 0.8f : 2.2f); MuVue = Mu; MuDes = T + (bUne ? 0.5 : 1.0); bJouait = false; }
	bool bMu = false; for (const FMobaPiste& P : Pistes) { bMu |= P.But > 0; }
	if (bJouait && !bMu) { bJouait = false; MuDes = T + (bUne ? 1e9 : Repos * FMath::FRandRange(0.8f, 1.2f)); } if (!Mu.IsEmpty() && !bMu && T >= MuDes) { bJouait = Ouvre(Mu, Vm); if (!bJouait) { MuDes = T + 0.3; } }
}
/** Le retour a la base dure : son bruit s'arrete net s'il est rompu. */
void UMobaSon::Rappels(AMobaGameMode* G, float Dt)
{
	const APlayerController* PC = GetWorld()->GetFirstPlayerController(); const APawn* Cam = PC ? PC->GetPawn() : nullptr; const float K = MobaSon::Volume(TEXT("J_rappel")); if (!Cam) { return; }
	for (AMobaHero* H : G->Heroes)
	{
		if (!H || G->Survie || H->RecallT <= 0 || H->bDead || !H->Montre()) { continue; } const float V = 0.45f * K * FMath::Clamp(1.f - ((float)FVector::Dist2D(Cam->GetActorLocation(), H->GetActorLocation()) - 700.f) / 1300.f, 0.f, 1.f);
		if (TObjectPtr<UAudioComponent>* A = Boucles.Find(H)) { if (IsValid(*A)) { (*A)->SetVolumeMultiplier(FMath::Max(0.0001f, V)); } continue; } if (V < 0.01f) { continue; }
		if (USoundBase* S = Prend(TEXT("J_rappel"))) { if (UAudioComponent* N = UGameplayStatics::CreateSound2D(GetWorld(), S, V, 1, 0, nullptr, false, true)) { N->Play(); Boucles.Add(H, N); } } else { Demande(TEXT("J_rappel"), true); }
	}
	for (auto It = Boucles.CreateIterator(); It; ++It) { const AMobaHero* H = It.Key(); if (!IsValid(H) || H->RecallT <= 0 || H->bDead) { if (IsValid(It.Value())) { It.Value()->FadeOut(0.15f, 0); } It.RemoveCurrent(); } }
}
/** Ce que l'on entend sans que personne ne l'annonce : le sac et les coffres, la toile qui brule, les pas des geants, les betes. */
void UMobaSon::Autour(AMobaGameMode* G, float Dt)
{
	const APlayerController* PC = GetWorld()->GetFirstPlayerController(); const APawn* Cam = PC ? PC->GetPawn() : nullptr; const AMobaHero* Moi = G->PlayerHero; if (!Cam || !Moi) { return; } const FVector Ici = Cam->GetActorLocation();
	if (G->Terres)
	{
		const AMobaPlayerController* Mc = Cast<AMobaPlayerController>(PC); const FMobaHabitant* B = G->Terres->Moi(); const int32 O = B ? B->Ouvert : 0; const bool bSac = Mc && Mc->bShopOpen;
		if (O != OuvertVu) { const FMobaPiece* P = O > 0 && G->Terres->M ? G->Terres->M->Pieces.Find(O) : nullptr; if (P) { Joue(P->Def().Genre == EPose::Coffre ? TEXT("Te_coffre") : TEXT("Te_sac"), 0.45f, 1, nullptr); } else if (O < 0) { Joue(TEXT("U_boutique"), 0.45f, 1, nullptr); } }
		else if (bSac && !bSacVu) { Joue(TEXT("Te_sac"), 0.4f, 1, nullptr); } OuvertVu = O; bSacVu = bSac;
	}
	if (G->Survie && !Moi->bDead && Moi->Vol == 0 && G->Survie->Etape > 0 && G->Survie->Dehors(Moi->GetActorLocation())) { if ((BrulT -= Dt) <= 0) { BrulT = 1.f; Joue(TEXT("Il_brule"), 0.4f, 1, nullptr); } }
	const bool bPas = (PasT -= Dt) <= 0, bBete = (BeteT -= Dt) <= 0 && !G->Nuee(); if (!bPas && !bBete) { return; } if (bPas) { PasT = 0.72f; } if (bBete) { BeteT = FMath::FRandRange(5.f, 11.f); }
	const AMobaUnit* Geant = nullptr; TArray<const AMobaUnit*, TInlineAllocator<16>> Betes;
	for (const AMobaUnit* U : G->Units)
	{
		if (!IsValid(U) || U->bDead || !U->Montre() || U->IsHero() || U->IsStructure() || FVector::DistSquared2D(U->GetActorLocation(), Ici) > 1300 * 1300) { continue; } const AMobaSauvage* S = Cast<AMobaSauvage>(U); const AMobaMonster* M = Cast<AMobaMonster>(U); const AMobaMinion* K = Cast<AMobaMinion>(U);
		if (!Geant && U->IsMovingNow() && ((S && S->EstBoss()) || (M && !S && M->Grand()) || (K && (int32)K->Type == 4))) { Geant = U; } if (S && Betes.Num() < 16) { Betes.Add(U); }
	}
	if (bPas && Geant) { MobaSon::Ici(this, TEXT("J_pas"), Geant->GetActorLocation(), 0.4f); }
	if (bBete && Betes.Num()) { const AMobaUnit* U = Betes[FMath::RandHelper(Betes.Num())]; if (const TCHAR* E = Espece(U)) { MobaSon::Ici(this, *FString::Printf(TEXT("K_%s_c"), E), U->GetActorLocation(), 0.3f); } }
}
void UMobaSon::Tick(float Dt)
{
	FMobaPese Pese(!Essai.IsEmpty());
	UWorld* W = GetWorld(); if (!W || Moba::Serveur()) { return; } Dt = FMath::Min(0.1f, (float)FApp::GetDeltaTime()); const double T = FPlatformTime::Seconds(); AMobaGameMode* G = AMobaGameMode::Get(W);
	if (Monde.Get() != W) { Borne(); Enregistre(false); Monde = W; Boucles.Reset(); MuVue.Reset(); bJouait = bDebut = bPret = false; MuDes = T + 0.5; MaitreT = 0; EcranVu = -1; PhaseVue = 255; bSacVu = false; OuvertVu = 0; Prepare(G); }
	for (int32 k = 0; k < 3 && File.Num() && EnRoute.Num() < 12; ++k) { Demande(File.Pop(EAllowShrinking::No)); }
	for (int32 i = Retards.Num() - 1; i >= 0; --i) { const FRetard R = Retards[i]; USoundBase* S = Prend(R.Cle); if (S) { Lance(S, R.V, R.H, R.bOu ? &R.Ou : nullptr); } if (S || T > R.Fin) { Retards.RemoveAtSwap(i); } }
	if (G)
	{
		if (!bPret && (G->Loading() || G->IsPlaying()) && G->Heroes.Num() > 1) { bPret = true; Prepare(G); }
		if (const uint8 P = (uint8)G->Phase; P != PhaseVue) { if (G->Phase == EMobaPhase::Ended && PhaseVue == (uint8)EMobaPhase::Playing) { Suite.Reset(); Dit(G->Winner == EMobaTeam::Blue ? TEXT("victoire") : TEXT("defaite"), 0.9f); } PhaseVue = P; }
		if (!bDebut && G->IsPlaying() && G->PlayerHero && G->MatchTime > 2) { bDebut = true; if (G->MatchTime < 25 && !G->PlayerHero->Def().bMod) { Parle(G->PlayerHero->Style() - 1, TEXT("debut"), 2.f); } }
		Fond(G, Dt, T); if (G->IsPlaying()) { Rappels(G, Dt); Autour(G, Dt); }
	}
	Phrases(T); Mene(Dt, T);
}
