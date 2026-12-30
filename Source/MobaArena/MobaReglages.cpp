#include "MobaReglages.h"
#include "MobaArena.h"
#include "MobaCartes.h"
#include "MobaData.h"
#include "MobaLangue.h"
#include "MobaMiroir.h"
#include "MobaSon.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "Engine/World.h"
#include "Features/IModularFeatures.h"
#include "Framework/Commands/InputChord.h"
#include "GameFramework/GameUserSettings.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/PlayerInput.h"
#include "HAL/IConsoleManager.h"
#include "Kismet/KismetSystemLibrary.h"
#include "Misc/App.h"
#include "Misc/ConfigCacheIni.h"
#include "Performance/LatencyMarkerModule.h"
#include "Performance/MaxTickRateHandlerModule.h"
#include "Scalability.h"

#if PLATFORM_WINDOWS
#include "Windows/WindowsHWrapper.h"
#endif

namespace
{
	const TCHAR* Sect = TEXT("MobaArena.Reglages");
	const TCHAR* SectT[2] = { TEXT("MobaArena.Touches"), TEXT("MobaArena.TouchesClavier") };
	float Vals[(int32)EOpt::Nb];
	FMobaCombo Combos[2][(int32)ETouche::Nb];
	bool bCharge = false;

	template <class T> void Chacun(TFunctionRef<void(T&)> F) { for (T* M : IModularFeatures::Get().GetModularFeatureImplementations<T>(T::GetModularFeatureName())) { if (M && M->GetAvailable()) { F(*M); } } }

	FKey ToucheAu(uint32 Scan)
	{
#if PLATFORM_WINDOWS
		const HKL L = ::GetKeyboardLayout(0); const UINT Vk = ::MapVirtualKeyExW(Scan, 1, L), Ch = ::MapVirtualKeyExW(Vk, 2, L) & 0xFFFF;
		const FKey K = FInputKeyManager::Get().GetKeyFromCodes(Vk, Ch); if (K.IsValid()) { return K; }
#endif
		static const TMap<uint32, FKey> Secours = { {0x02, EKeys::One}, {0x03, EKeys::Two}, {0x04, EKeys::Three}, {0x05, EKeys::Four}, {0x06, EKeys::Five}, {0x07, EKeys::Six}, {0x08, EKeys::Seven}, {0x10, EKeys::Q}, {0x11, EKeys::W}, {0x12, EKeys::E}, {0x13, EKeys::R}, {0x15, EKeys::Y}, {0x19, EKeys::P}, {0x1E, EKeys::A}, {0x1F, EKeys::S}, {0x20, EKeys::D}, {0x21, EKeys::F}, {0x24, EKeys::J}, {0x29, EKeys::Tilde}, {0x2D, EKeys::X}, {0x2E, EKeys::C}, {0x30, EKeys::B} };
		const FKey* F = Secours.Find(Scan); return F ? *F : FKey();
	}
	/** « ^#10 » : Ctrl et la touche a la place physique 0x10. ^ Ctrl, ! Alt, + Maj ; sinon le nom Unreal de la touche. */
	FMobaCombo Lit(FString S)
	{
		FMobaCombo C;
		while (S.Len() > 1 && (S[0] == '^' || S[0] == '!' || S[0] == '+')) { C.Mods |= S[0] == '^' ? 1 : (S[0] == '!' ? 2 : 4); S.RightChopInline(1); }
		if (S.StartsWith(TEXT("#"))) { C.Scan = FParse::HexNumber(*S.Mid(1)); C.Key = ToucheAu(C.Scan); } else if (S.Len()) { C.Key = FKey(FName(*S)); }
		return C;
	}
	FString Ecrit(const FMobaCombo& C)
	{
		FString S; if (C.Mods & 1) { S += TEXT("^"); } if (C.Mods & 2) { S += TEXT("!"); } if (C.Mods & 4) { S += TEXT("+"); }
		return S + (C.Scan ? FString::Printf(TEXT("#%02X"), C.Scan) : (C.Key.IsValid() ? C.Key.GetFName().ToString() : FString()));
	}
	UGameUserSettings* Moteur() { return GEngine ? GEngine->GetGameUserSettings() : nullptr; }
	void Cvar(const TCHAR* N, float V) { if (IConsoleVariable* C = IConsoleManager::Get().FindConsoleVariable(N)) { C->Set(V, ECVF_SetByGameOverride); } }
	/** L'anticrenelage qui va avec chaque cran de la qualite generale. */
	const float LissageDe[5] = { 1, 1, 2, 3, 4 };
	/** Ce que chaque cran vaut pour le moteur, au lancement comme au menu. Les cinq crans different tous.
	    Le dernier calcule la lumiere indirecte a chaque image. Aux autres, un ciel un peu plus faible donne la meme teinte a la camera du jeu (moins de 1 % d'ecart sur les six cartes), pour trois fois moins de travail. */
	void Image(UGameUserSettings* U)
	{
		auto N = [](EOpt Q) { return FMath::Clamp(MobaOpt::Num(Q), 0, 4); }; const int32 P = N(EOpt::QPerso), E = N(EOpt::QEffets), D = N(EOpt::QDecor), O = N(EOpt::QOmbres), L = N(EOpt::Lissage); static const int32 Bas[5] = { 0, 0, 1, 2, 3 }, Mi[5] = { 0, 1, 1, 2, 3 }, Om[5] = { 0, 1, 1, 2, 3 }; bool bAutre = false; const bool bPlein = D >= 4;
		auto Met = [&](int32 (UGameUserSettings::*Lit)() const, void (UGameUserSettings::*Ecrit)(int32), int32 V) { if ((U->*Lit)() != V) { (U->*Ecrit)(V); bAutre = true; } }; using UU = UGameUserSettings;
		Met(&UU::GetTextureQuality, &UU::SetTextureQuality, Mi[P]); Met(&UU::GetShadingQuality, &UU::SetShadingQuality, Bas[P]); Met(&UU::GetVisualEffectQuality, &UU::SetVisualEffectQuality, Mi[E]); Met(&UU::GetPostProcessingQuality, &UU::SetPostProcessingQuality, Bas[E]);
		Met(&UU::GetFoliageQuality, &UU::SetFoliageQuality, Mi[D]); Met(&UU::GetReflectionQuality, &UU::SetReflectionQuality, bPlein ? 3 : FMath::Min(1, Mi[D])); Met(&UU::GetViewDistanceQuality, &UU::SetViewDistanceQuality, Bas[D]); Met(&UU::GetGlobalIlluminationQuality, &UU::SetGlobalIlluminationQuality, bPlein ? 3 : 0);
		Met(&UU::GetShadowQuality, &UU::SetShadowQuality, Om[O]); Met(&UU::GetAntiAliasingQuality, &UU::SetAntiAliasingQuality, FMath::Max(0, L - 1)); if (bAutre) { U->ApplyNonResolutionSettings(); if (!Moba::Essai()) { U->SaveSettings(); } }
		static const float Finesse[5] = { 512, 1024, 1536, 2048, 2048 }, Force[5] = { 0, 3, 5, 5, 5 }, Petits[5] = { 0.06f, 0.04f, 0.02f, 0.01f, 0.01f }, Halo[5] = { 0, 4, 4, 5, 5 }, Facon[5] = { 0, 1, 2, 2, 4 };
		Cvar(TEXT("r.ShadowQuality"), Force[O]); Cvar(TEXT("r.Shadow.MaxCSMResolution"), Finesse[O]); Cvar(TEXT("r.Shadow.RadiusThreshold"), Petits[O]); Cvar(TEXT("r.DistanceFieldShadowing"), 0); Cvar(TEXT("r.BloomQuality"), Halo[E]);
		const FMobaCarte& Ca = Moba::Carte(); const bool bJour = Ca.Regle == EMobaRegle::Terres || Ca.bEpreuve();
		Cvar(TEXT("r.SkylightIntensityMultiplier"), bPlein ? 1.f : (bJour ? 0.65f : 0.8f)); Cvar(TEXT("r.AmbientOcclusionLevels"), bPlein ? -1 : 0); Cvar(TEXT("r.VolumetricFog"), bPlein ? 1 : 0); Cvar(TEXT("r.Nanite"), bPlein ? 1 : 0); Cvar(TEXT("r.SSR.Quality"), bPlein ? 3 : 0); Cvar(TEXT("r.AllowOcclusionQueries"), bPlein ? 1 : 0);
		// Rien ne s'en sert : aucun effet transparent du jeu ne recoit la lumiere, et les ombres en capsules ne sont demandees que pour leur marque (Moba::Marque)
		Cvar(TEXT("r.TranslucencyLightingVolume"), 0); Cvar(TEXT("r.CapsuleShadows"), 0);
		// Le lissage dans le temps, net : le dernier cran garde celui du moteur, dix fois plus lourd. Sans lui, les herbes n'ont pas a dire de combien elles bougent.
		const bool bNet = Facon[L] == 2; Cvar(TEXT("r.AntiAliasingMethod"), Facon[L]); Cvar(TEXT("r.TemporalAACurrentFrameWeight"), 0.12f); Cvar(TEXT("r.Tonemapper.Sharpen"), bNet ? 0.5f : -1.f); Cvar(TEXT("r.Velocity.EnableVertexDeformation"), L >= 4 ? 1 : 0);
		Cvar(TEXT("r.ScreenPercentage"), FMath::Clamp(MobaOpt::Val(EOpt::Rendu), 50.f, 100.f));
	}
	/** Images par seconde que l'ecran sait montrer. */
	int32 Ecran()
	{
#if PLATFORM_WINDOWS
		DEVMODEW M; FMemory::Memzero(M); M.dmSize = sizeof(M); if (::EnumDisplaySettingsW(nullptr, ENUM_CURRENT_SETTINGS, &M) && M.dmDisplayFrequency > 1) { return (int32)M.dmDisplayFrequency; }
#endif
		return 60;
	}
	/** Le plus beau cran qui suit l'ecran de la personne : la carte graphique est notee une fois, au premier lancement. Durees d'une image en ms sur une RTX 3060, que le moteur note 280 : part fixe, et part par ecran de 1920 x 1080.
	    Cible : images par seconde au-dela desquelles descendre d'un cran n'apporte plus assez. Un ecran a 240 Hz ne condamne pas une carte moyenne au cran le plus bas. */
	int32 Devine(UGameUserSettings* U)
	{
		static int32 Q = -1; if (Q >= 0) { return Q; }
		const double T0 = FPlatformTime::Seconds(); U->RunHardwareBenchmark(); const float Note = FMath::Max(1.f, U->GetLastGPUBenchmarkResult()), Cpu = U->GetLastCPUBenchmarkResult(); const FIntPoint P = U->GetDesktopResolution(); const float Px = FMath::Max(0.3f, P.X * (float)P.Y / (1920 * 1080)), Hz = FMath::Clamp(Ecran(), 60, 240);
		static const float Fixe[5] = { 1.5f, 1.8f, 2.0f, 2.2f, 5.0f }, Point[5] = { 0.9f, 1.2f, 1.7f, 2.0f, 8.0f }, Cible[5] = { 30, 60, 100, 144, 240 }; for (Q = 4; Q > 0; --Q) { if ((Fixe[Q] + Point[Q] * Px) * 280 / Note <= 1050 / FMath::Min(Hz, Cible[Q])) { break; } }
		UE_LOG(LogMoba, Display, TEXT("QUALITE choisie : %d (carte graphique %.0f, processeur %.0f, ecran %d x %d a %.0f Hz, essai de %.1f s)"), Q, Note, Cpu, P.X, P.Y, Hz, FPlatformTime::Seconds() - T0); return Q;
	}
}

const TArray<const TCHAR*>& MobaOpt::Pages() { static const TArray<const TCHAR*> P = { TEXT("Raccourcis"), TEXT("Caméra"), TEXT("Son"), TEXT("Vidéo"), TEXT("Interface"), TEXT("Jeu") }; return P; }
const TArray<const TCHAR*>& MobaOpt::GroupesTouches() { static const TArray<const TCHAR*> P = { TEXT("Sorts et objets"), TEXT("Améliorer un sort"), TEXT("Déplacement et attaque"), TEXT("Déplacement au clavier"), TEXT("Caméra"), TEXT("Affichage") }; return P; }

const TArray<FMobaOption>& MobaOpt::Liste()
{
	static const TCHAR* Q5 = TEXT("Très basse|Basse|Moyenne|Haute|Très haute"); static const TCHAR* Vide = TEXT("");
	static const TArray<FMobaOption> L = {
		{ EOpt::Methode, TEXT("Methode"), 0, TEXT("Méthode"), TEXT("Se déplacer avec"), TEXT("Au clavier, le clic gauche attaque et chaque méthode garde ses propres touches."), 2, 0, 0, 1, 1, TEXT("La souris (clic droit)|Le clavier (ZQSD)") },
		{ EOpt::RapideQ, TEXT("RapideQ"), 0, Vide, Vide, Vide, 0, 0 }, { EOpt::RapideW, TEXT("RapideW"), 0, Vide, Vide, Vide, 0, 0 }, { EOpt::RapideE, TEXT("RapideE"), 0, Vide, Vide, Vide, 0, 0 },
		{ EOpt::RapideR, TEXT("RapideR"), 0, Vide, Vide, Vide, 0, 0 }, { EOpt::RapideD, TEXT("RapideD"), 0, Vide, Vide, Vide, 0, 1 }, { EOpt::RapideF, TEXT("RapideF"), 0, Vide, Vide, Vide, 0, 1 },
		{ EOpt::RapideO1, TEXT("RapideO1"), 0, Vide, Vide, Vide, 0, 0 },		{ EOpt::RapideO2, TEXT("RapideO2"), 0, Vide, Vide, Vide, 0, 0 },		{ EOpt::RapideO3, TEXT("RapideO3"), 0, Vide, Vide, Vide, 0, 0 },
		{ EOpt::RapideO4, TEXT("RapideO4"), 0, Vide, Vide, Vide, 0, 0 },		{ EOpt::RapideO5, TEXT("RapideO5"), 0, Vide, Vide, Vide, 0, 0 },		{ EOpt::RapideO6, TEXT("RapideO6"), 0, Vide, Vide, Vide, 0, 0 },
		{ EOpt::RapideO7, TEXT("RapideO7"), 0, Vide, Vide, Vide, 0, 0 },
		{ EOpt::AvecIndicateur, TEXT("AvecIndicateur"), 0, TEXT("Lancement rapide"), TEXT("Lancement rapide avec indicateur"), TEXT("La zone du sort s'affiche tant que la touche est tenue ; il part quand vous la relâchez. Clic droit : annuler."), 0, 0 },
		{ EOpt::SortSuivant, TEXT("SortSuivant"), 0, TEXT("Lancement rapide"), TEXT("Un second sort lance celui qui est tenu"), TEXT("Appuyer sur un autre sort envoie d'abord le sort dont l'indicateur est affiché."), 0, 0 },
		{ EOpt::GaucheAttaque, TEXT("GaucheAttaque"), 0, TEXT("Lancement rapide"), TEXT("Avancer en attaquant avec le clic gauche"), TEXT("Le clic gauche sur le terrain vaut la touche d'attaque suivie d'un clic."), 0, 0 },

		{ EOpt::CamDefaut, TEXT("CamDefaut"), 1, TEXT("Mode"), TEXT("Caméra au début de la partie"), Vide, 2, 1, 0, 1, 1, TEXT("Libre|Verrouillée") },
		{ EOpt::CamMode, TEXT("CamMode"), 1, TEXT("Mode"), TEXT("Mode de verrouillage"), TEXT("Décalage par côté : la vue est poussée vers le camp adverse. Fixe : le champion est au centre. Semi-verrouillée : libre, mais le champion reste à l'écran."), 2, 0, 0, 2, 1, TEXT("Décalage par côté|Décalage fixe|Semi-verrouillée") },
		{ EOpt::CamSouris, TEXT("CamSouris"), 1, TEXT("Déplacement"), TEXT("Vitesse à la souris"), Vide, 1, 50, 0, 100, 1 },
		{ EOpt::CamClavier, TEXT("CamClavier"), 1, TEXT("Déplacement"), TEXT("Vitesse au clavier"), Vide, 1, 50, 0, 100, 1 },
		{ EOpt::CamBords, TEXT("CamBords"), 1, TEXT("Déplacement"), TEXT("Défiler au bord de l'écran"), Vide, 0, 1 },
		{ EOpt::CamDouce, TEXT("CamDouce"), 1, TEXT("Déplacement"), TEXT("Caméra fluide"), TEXT("La vue accélère et freine en douceur."), 0, 0 },
		{ EOpt::CamGlisse, TEXT("CamGlisse"), 1, TEXT("Déplacement"), TEXT("Glisser la vue avec un bouton de la souris"), TEXT("Tenez le bouton du milieu et tirez."), 0, 1 },
		{ EOpt::CamMolette, TEXT("CamMolette"), 1, TEXT("Déplacement"), TEXT("Zoomer avec la molette"), Vide, 0, 1 },
		{ EOpt::CamRevie, TEXT("CamRevie"), 1, TEXT("Déplacement"), TEXT("Revenir sur le champion quand il réapparaît"), Vide, 0, 1 },
		{ EOpt::CamDyn, TEXT("CamDyn"), 1, TEXT("Caméra dynamique"), TEXT("Caméra dynamique"), TEXT("Verrouillée, la vue suit légèrement le curseur."), 0, 0 },
		{ EOpt::CamDynVit, TEXT("CamDynVit"), 1, TEXT("Caméra dynamique"), TEXT("Vitesse de la caméra dynamique"), Vide, 1, 50, 0, 100, 1 },
		{ EOpt::CamEclaireur, TEXT("CamEclaireur"), 1, TEXT("Caméra dynamique"), TEXT("Éclaireur"), TEXT("Tenir le bouton du milieu regarde plus loin ; la vue revient quand vous le relâchez."), 0, 0 },

		{ EOpt::VolTout, TEXT("VolTout"), 2, TEXT("Volumes"), TEXT("Volume général"), Vide, 1, 80, 0, 100, 1 },
		{ EOpt::VolMusique, TEXT("VolMusique"), 2, TEXT("Volumes"), TEXT("Musique"), Vide, 1, 70, 0, 100, 1 },
		{ EOpt::VolVoix, TEXT("VolVoix"), 2, TEXT("Volumes"), TEXT("Voix des champions"), Vide, 1, 90, 0, 100, 1 },
		{ EOpt::VolAnnonce, TEXT("VolAnnonce"), 2, TEXT("Volumes"), TEXT("Annonces"), Vide, 1, 100, 0, 100, 1 },
		{ EOpt::VolEffets, TEXT("VolEffets"), 2, TEXT("Volumes"), TEXT("Sorts et combats"), Vide, 1, 100, 0, 100, 1 },
		{ EOpt::VolInterface, TEXT("VolInterface"), 2, TEXT("Volumes"), TEXT("Interface"), Vide, 1, 100, 0, 100, 1 },
		{ EOpt::MuetTout, TEXT("MuetTout"), 2, TEXT("Couper"), TEXT("Couper tout le son"), Vide, 0, 0 },
		{ EOpt::MuetMusique, TEXT("MuetMusique"), 2, TEXT("Couper"), TEXT("Couper la musique"), Vide, 0, 0 },
		{ EOpt::MuetVoix, TEXT("MuetVoix"), 2, TEXT("Couper"), TEXT("Couper les voix des champions"), Vide, 0, 0 },
		{ EOpt::MuetAnnonce, TEXT("MuetAnnonce"), 2, TEXT("Couper"), TEXT("Couper les annonces"), Vide, 0, 0 },
		{ EOpt::MuetEffets, TEXT("MuetEffets"), 2, TEXT("Couper"), TEXT("Couper les sorts et les combats"), Vide, 0, 0 },
		{ EOpt::MuetInterface, TEXT("MuetInterface"), 2, TEXT("Couper"), TEXT("Couper l'interface"), Vide, 0, 0 },

		{ EOpt::Fenetre, TEXT("Fenetre"), 3, TEXT("Écran"), TEXT("Mode d'affichage"), Vide, 2, 1, 0, 2, 1, TEXT("Plein écran|Sans bordure|Fenêtré") },
		{ EOpt::Resolution, TEXT("Resolution"), 3, TEXT("Écran"), TEXT("Résolution"), TEXT("Sans bordure, le jeu prend la taille de l'écran."), 2, 0, 0, 99, 1, TEXT("*") },
		{ EOpt::Ips, TEXT("Ips"), 3, TEXT("Écran"), TEXT("Images par seconde au maximum"), Vide, 2, 11, 0, 11, 1, TEXT("25|30|60|80|120|144|165|200|240|300|360|Sans limite") },
		{ EOpt::Synchro, TEXT("Synchro"), 3, TEXT("Écran"), TEXT("Attendre la synchro verticale"), Vide, 0, 0 },
		{ EOpt::Latence, TEXT("Latence"), 3, TEXT("Écran"), TEXT("Faible latence (NVIDIA Reflex)"), TEXT("Réduit le délai entre un clic et l'écran. Renforcée : la carte graphique garde toute sa vitesse."), 2, 1, 0, 2, 1, TEXT("Désactivée|Activée|Renforcée") },
		{ EOpt::Qualite, TEXT("Qualite"), 3, TEXT("Qualité"), TEXT("Qualité générale"), Vide, 2, 3, 0, 5, 1, TEXT("Très basse|Basse|Moyenne|Haute|Très haute|Personnalisée") },
		{ EOpt::QPerso, TEXT("QPerso"), 3, TEXT("Qualité"), TEXT("Personnages et textures"), Vide, 2, 3, 0, 4, 1, Q5 },
		{ EOpt::QEffets, TEXT("QEffets"), 3, TEXT("Qualité"), TEXT("Effets"), Vide, 2, 3, 0, 4, 1, Q5 },
		{ EOpt::QDecor, TEXT("QDecor"), 3, TEXT("Qualité"), TEXT("Environnement"), Vide, 2, 3, 0, 4, 1, Q5 },
		{ EOpt::QOmbres, TEXT("QOmbres"), 3, TEXT("Qualité"), TEXT("Ombres"), Vide, 2, 3, 0, 4, 1, TEXT("Aucune|Basse|Moyenne|Haute|Très haute") },
		{ EOpt::Lissage, TEXT("QLissage"), 3, TEXT("Qualité"), TEXT("Anticrénelage"), Vide, 2, 3, 0, 4, 1, TEXT("Aucun|Bas|Moyen|Haut|Très haut") },
		{ EOpt::Rendu, TEXT("Rendu"), 3, TEXT("Qualité"), TEXT("Résolution de rendu"), TEXT("Sous 100, l'image est calculée plus petite puis agrandie : plus rapide, mais moins nette."), 1, 100, 50, 100, 5 },
		{ EOpt::Couleurs, TEXT("Couleurs"), 3, TEXT("Image"), TEXT("Couleurs"), Vide, 1, 50, 0, 100, 1 },
		{ EOpt::Gamma, TEXT("Gamma"), 3, TEXT("Image"), TEXT("Gamma"), Vide, 1, 50, 0, 100, 1 },
		{ EOpt::Lumiere, TEXT("Lumiere"), 3, TEXT("Image"), TEXT("Luminosité"), Vide, 1, 50, 0, 100, 1 },
		{ EOpt::Contraste, TEXT("Contraste"), 3, TEXT("Image"), TEXT("Contraste"), Vide, 1, 50, 0, 100, 1 },
		{ EOpt::Daltonien, TEXT("Daltonien"), 3, TEXT("Confort"), TEXT("Mode daltonien"), TEXT("Votre barre de vie devient jaune, plus facile à distinguer du rouge."), 0, 0 },
		{ EOpt::Secousse, TEXT("Secousse"), 3, TEXT("Confort"), TEXT("Secousses de l'écran"), Vide, 0, 1 },
		{ EOpt::SansAmbiance, TEXT("SansAmbiance"), 3, TEXT("Confort"), TEXT("Masquer les petits effets d'ambiance"), TEXT("Braises, pollen et lucioles du décor."), 0, 0 },

		{ EOpt::TailleHud, TEXT("TailleHud"), 4, TEXT("Tailles"), TEXT("Taille de l'interface"), Vide, 1, 50, 0, 100, 1 },
		{ EOpt::TailleCarte, TEXT("TailleCarte"), 4, TEXT("Tailles"), TEXT("Taille de la mini-carte"), Vide, 1, 33, 0, 100, 1 },
		{ EOpt::TailleBoutique, TEXT("TailleBoutique"), 4, TEXT("Tailles"), TEXT("Taille de la boutique"), Vide, 1, 50, 0, 100, 1 },
		{ EOpt::Barres, TEXT("Barres"), 4, TEXT("Barres de vie"), TEXT("Afficher les barres de vie"), Vide, 0, 1 },
		{ EOpt::BarresAnim, TEXT("BarresAnim"), 4, TEXT("Barres de vie"), TEXT("Animer les barres de vie"), TEXT("La vie perdue s'efface en douceur."), 0, 1 },
		{ EOpt::Noms, TEXT("Noms"), 4, TEXT("Barres de vie"), TEXT("Nom au-dessus de la barre"), Vide, 2, 1, 0, 1, 1, TEXT("Aucun|Champion") },
		{ EOpt::DernierCoup, TEXT("AideDernierCoup"), 4, TEXT("Barres de vie"), TEXT("Aide au dernier coup"), TEXT("Un trait marque la vie que votre attaque enlève. Barre claire et épée dorée : elle tue."), 0, 1 },      // nouvelle cle : l'ancienne, eteinte par defaut, etait deja ecrite chez tout le monde
		{ EOpt::HudAnim, TEXT("HudAnim"), 4, TEXT("Alertes"), TEXT("Animer l'interface"), Vide, 0, 1 },
		{ EOpt::FlashDegats, TEXT("FlashDegats"), 4, TEXT("Alertes"), TEXT("Bord rouge quand la vie est basse"), Vide, 0, 1 },
		{ EOpt::FlashControle, TEXT("FlashControle"), 4, TEXT("Alertes"), TEXT("Signaler l'étourdissement à l'écran"), Vide, 0, 1 },
		{ EOpt::CercleCentre, TEXT("CercleCentre"), 4, TEXT("Alertes"), TEXT("Montrer le champion quand on recentre la vue"), TEXT("Un cercle fin sous ses pieds, tant que la touche est tenue."), 0, 1 },
		{ EOpt::CadreCible, TEXT("CadreCible"), 4, TEXT("Sorts et attaques"), TEXT("Fiche de la cible quand vous attaquez"), Vide, 0, 1 },
		{ EOpt::PorteeAttaque, TEXT("PorteeAttaque"), 4, TEXT("Sorts et attaques"), TEXT("Afficher la portée d'attaque"), TEXT("Avec la touche d'attaque ou celle des statistiques."), 0, 1 },
		{ EOpt::LigneTir, TEXT("LigneTir"), 4, TEXT("Sorts et attaques"), TEXT("Afficher la ligne des projectiles"), TEXT("Sinon, seulement le cercle de portée."), 0, 1 },
		{ EOpt::CoutSorts, TEXT("CoutSorts"), 4, TEXT("Sorts et attaques"), TEXT("Afficher le coût des sorts"), Vide, 0, 1 },
		{ EOpt::Recharge, TEXT("Recharge"), 4, TEXT("Sorts et attaques"), TEXT("Temps de recharge"), Vide, 2, 1, 0, 2, 1, TEXT("Aucun|Secondes|Minutes et secondes") },
		{ EOpt::BullesLongues, TEXT("BullesLongues"), 4, TEXT("Sorts et attaques"), TEXT("Toujours les bulles détaillées"), TEXT("Sinon, tenez Maj."), 0, 0 },
		{ EOpt::SansClicSort, TEXT("SansClicSort"), 4, TEXT("Sorts et attaques"), TEXT("Ignorer les clics sur les sorts de la barre"), Vide, 0, 0 },
		{ EOpt::CarteCamps, TEXT("CarteCamps"), 4, TEXT("Mini-carte"), TEXT("Afficher les camps neutres"), Vide, 0, 1 },
		{ EOpt::CarteDelais, TEXT("CarteDelais"), 4, TEXT("Mini-carte"), TEXT("Afficher le retour des camps"), Vide, 0, 0 },
		{ EOpt::CarteOrdres, TEXT("CarteOrdres"), 4, TEXT("Mini-carte"), TEXT("Se déplacer avec un clic droit sur la mini-carte"), Vide, 0, 1 },
		{ EOpt::CarteGauche, TEXT("CarteGauche"), 4, TEXT("Mini-carte"), TEXT("Mini-carte à gauche"), Vide, 0, 0 },
		{ EOpt::AlliesGauche, TEXT("AlliesGauche"), 4, TEXT("Équipe et scores"), TEXT("Portraits des alliés à gauche"), Vide, 0, 0 },
		{ EOpt::ScoreMiroir, TEXT("ScoreMiroir"), 4, TEXT("Équipe et scores"), TEXT("Tableau des scores en miroir"), Vide, 0, 0 },
		{ EOpt::ScoreNoms, TEXT("ScoreNoms"), 4, TEXT("Équipe et scores"), TEXT("Noms dans le tableau des scores"), Vide, 0, 1 },
		{ EOpt::FpsPing, TEXT("FpsPing"), 4, TEXT("Équipe et scores"), TEXT("Images par seconde et ping, sous le score"), Vide, 0, 1 },
		{ EOpt::TxDegats, TEXT("TxDegats"), 4, TEXT("Textes de combat"), TEXT("Dégâts infligés"), Vide, 0, 1 }, { EOpt::TxDegatsEnnemis, TEXT("TxDegatsEnnemis"), 4, TEXT("Textes de combat"), TEXT("Dégâts reçus"), Vide, 0, 1 },
		{ EOpt::TxOr, TEXT("TxOr"), 4, TEXT("Textes de combat"), TEXT("Or"), Vide, 0, 1 }, { EOpt::TxNiveau, TEXT("TxNiveau"), 4, TEXT("Textes de combat"), TEXT("Niveau gagné"), Vide, 0, 1 },
		{ EOpt::TxSoin, TEXT("TxSoin"), 4, TEXT("Textes de combat"), TEXT("Soins"), Vide, 0, 1 }, { EOpt::TxEtat, TEXT("TxEtat"), 4, TEXT("Textes de combat"), TEXT("États (étourdi, ralenti)"), Vide, 0, 1 },
		{ EOpt::TxExperience, TEXT("TxExperience"), 4, TEXT("Textes de combat"), TEXT("Expérience"), Vide, 0, 0 },

		{ EOpt::Langue, TEXT("Langue"), 5, TEXT("Langue"), TEXT("Langue (language)"), Vide, 2, (float)MobaLangue::DuSysteme(), 0, 1, 1, TEXT("Français|English") },
		{ EOpt::AttaqueAuto, TEXT("AttaqueAuto"), 5, TEXT("Attaque"), TEXT("Attaque automatique"), TEXT("Un champion immobile attaque l'ennemi le plus proche."), 0, 1 },
		{ EOpt::AttaqueCurseur, TEXT("AttaqueCurseur"), 5, TEXT("Attaque"), TEXT("Avancer en attaquant : viser près du curseur"), TEXT("Attaque l'ennemi le plus proche du curseur, et non du champion."), 0, 1 },
		{ EOpt::CibleBascule, TEXT("CibleBascule"), 5, TEXT("Attaque"), TEXT("« Champions seulement » : appuyer pour basculer"), TEXT("Sinon, tant que la touche est tenue."), 0, 0 },
		{ EOpt::PorteeTours, TEXT("PorteeTours"), 5, TEXT("Aides"), TEXT("Afficher la portée des tours ennemies"), TEXT("Un cercle fin quand vous approchez."), 0, 0 },
		{ EOpt::ApercuSorts, TEXT("ApercuSorts"), 5, TEXT("Aides"), TEXT("Aperçu des sorts au survol"), TEXT("Passer la souris sur un sort montre sa portée."), 0, 1 },
		{ EOpt::BorneSort, TEXT("BorneSort"), 5, TEXT("Sorts"), TEXT("Limiter les sorts à leur portée maximale"), TEXT("Sinon, le champion s'approche avant de lancer un sort visé trop loin."), 0, 1 },
		{ EOpt::ApprendSort, TEXT("ApprendSort"), 5, TEXT("Sorts"), TEXT("Apprendre un sort en appuyant sur sa touche"), TEXT("Quand un point est disponible et que le sort n'est pas encore connu."), 0, 0 },
		{ EOpt::AchatPieces, TEXT("AchatPieces"), 5, TEXT("Boutique"), TEXT("Acheter les composants quand l'or manque"), TEXT("Acheter un objet trop cher achète le composant le plus cher possible."), 0, 0 },
	};
	return L;
}

const TArray<FMobaTouche>& MobaOpt::Touches()
{
	static const TArray<FMobaTouche> L = {
		{ ETouche::SortQ, TEXT("SortQ"), 0, TEXT("Premier sort"), TEXT("#10"), TEXT("RightMouseButton") }, { ETouche::SortW, TEXT("SortW"), 0, TEXT("Deuxième sort"), TEXT("#11"), TEXT("LeftShift") },
		{ ETouche::SortE, TEXT("SortE"), 0, TEXT("Troisième sort"), TEXT("#12"), TEXT("#12") }, { ETouche::SortR, TEXT("SortR"), 0, TEXT("Sort ultime"), TEXT("#13"), TEXT("#13") },
		{ ETouche::InvoD, TEXT("InvoD"), 0, TEXT("Sort d'invocateur 1"), TEXT("#20"), TEXT("#10") }, { ETouche::InvoF, TEXT("InvoF"), 0, TEXT("Sort d'invocateur 2"), TEXT("#21"), TEXT("#21") },
		{ ETouche::Objet, TEXT("Objet"), 0, TEXT("Objet 1"), TEXT("#02"), TEXT("#02") }, { ETouche::Objet2, TEXT("Objet2"), 0, TEXT("Objet 2"), TEXT("#03"), TEXT("#03") }, { ETouche::Objet3, TEXT("Objet3"), 0, TEXT("Objet 3"), TEXT("#04"), TEXT("#04") }, { ETouche::Balise, TEXT("Balise"), 0, TEXT("Balise"), TEXT("#05"), TEXT("#05") },
		{ ETouche::Objet4, TEXT("Objet4"), 0, TEXT("Objet 4"), TEXT("#06"), TEXT("#06") }, { ETouche::Objet5, TEXT("Objet5"), 0, TEXT("Objet 5"), TEXT("#07"), TEXT("#07") }, { ETouche::Objet6, TEXT("Objet6"), 0, TEXT("Objet 6"), TEXT("#08"), TEXT("#08") }, { ETouche::Rappel, TEXT("Rappel"), 0, TEXT("Rappel à la base"), TEXT("#30"), TEXT("#30") },
		{ ETouche::NiveauQ, TEXT("NiveauQ"), 1, TEXT("Améliorer le premier sort"), TEXT("^#10"), TEXT("^#02") }, { ETouche::NiveauW, TEXT("NiveauW"), 1, TEXT("Améliorer le deuxième sort"), TEXT("^#11"), TEXT("^#03") },
		{ ETouche::NiveauE, TEXT("NiveauE"), 1, TEXT("Améliorer le troisième sort"), TEXT("^#12"), TEXT("^#12") }, { ETouche::NiveauR, TEXT("NiveauR"), 1, TEXT("Améliorer l'ultime"), TEXT("^#13"), TEXT("^#13") },
		{ ETouche::AttaqueMouv, TEXT("AttaqueMouv"), 2, TEXT("Avancer en attaquant"), TEXT("#1E"), TEXT("") }, { ETouche::AttaqueClic, TEXT("AttaqueClic"), 2, TEXT("Avancer en attaquant, sans viser"), TEXT("+RightMouseButton"), TEXT("") },
		{ ETouche::AttaqueCurs, TEXT("AttaqueCurs"), 2, TEXT("Attaquer sous le curseur"), TEXT(""), TEXT("LeftMouseButton") },
		{ ETouche::Stop, TEXT("Stop"), 2, TEXT("S'arrêter"), TEXT("#1F"), TEXT("#2D") }, { ETouche::Tenir, TEXT("Tenir"), 2, TEXT("Tenir la position"), TEXT("#24"), TEXT("") },
		{ ETouche::ChampionsSeuls, TEXT("ChampionsSeuls"), 2, TEXT("Viser les champions seulement"), TEXT("#29"), TEXT("#29") },
		{ ETouche::Haut, TEXT("Haut"), 3, TEXT("Haut"), TEXT(""), TEXT("#11") }, { ETouche::Gauche, TEXT("Gauche"), 3, TEXT("Gauche"), TEXT(""), TEXT("#1E") }, { ETouche::Bas, TEXT("Bas"), 3, TEXT("Bas"), TEXT(""), TEXT("#1F") }, { ETouche::Droite, TEXT("Droite"), 3, TEXT("Droite"), TEXT(""), TEXT("#20") },
		{ ETouche::Centre, TEXT("Centre"), 4, TEXT("Recentrer sur le champion"), TEXT("SpaceBar"), TEXT("SpaceBar") }, { ETouche::Verrou, TEXT("Verrou"), 4, TEXT("Verrouiller ou libérer la caméra"), TEXT("#15"), TEXT("#15") },
		{ ETouche::Moi, TEXT("Moi"), 4, TEXT("Regarder mon champion"), TEXT("F1"), TEXT("F1") }, { ETouche::Allie1, TEXT("Allie1"), 4, TEXT("Regarder le premier allié"), TEXT("F2"), TEXT("F2") }, { ETouche::Allie2, TEXT("Allie2"), 4, TEXT("Regarder le deuxième allié"), TEXT("F3"), TEXT("F3") }, { ETouche::Allie3, TEXT("Allie3"), 4, TEXT("Regarder le troisième allié"), TEXT("F4"), TEXT("F4") }, { ETouche::Allie4, TEXT("Allie4"), 4, TEXT("Regarder le quatrième allié"), TEXT("F5"), TEXT("F5") },
		{ ETouche::CamHaut, TEXT("CamHaut"), 4, TEXT("Vue vers le haut"), TEXT("Up"), TEXT("Up") }, { ETouche::CamBas, TEXT("CamBas"), 4, TEXT("Vue vers le bas"), TEXT("Down"), TEXT("Down") }, { ETouche::CamGauche, TEXT("CamGauche"), 4, TEXT("Vue vers la gauche"), TEXT("Left"), TEXT("Left") }, { ETouche::CamDroite, TEXT("CamDroite"), 4, TEXT("Vue vers la droite"), TEXT("Right"), TEXT("Right") },
		{ ETouche::Glisser, TEXT("Glisser"), 4, TEXT("Glisser la vue"), TEXT("MiddleMouseButton"), TEXT("MiddleMouseButton") },
		{ ETouche::Boutique, TEXT("Boutique"), 5, TEXT("Boutique"), TEXT("#19"), TEXT("#19") }, { ETouche::Scores, TEXT("Scores"), 5, TEXT("Tableau des scores"), TEXT("Tab"), TEXT("Tab") },
		{ ETouche::Stats, TEXT("Stats"), 5, TEXT("Statistiques et portée d'attaque"), TEXT("#2E"), TEXT("") }, { ETouche::Menu, TEXT("Menu"), 5, TEXT("Menu"), TEXT("Escape"), TEXT("Escape") },
	};
	return L;
}

float MobaOpt::Val(EOpt O) { if (!bCharge) { Charge(); } return Vals[(int32)O]; }
void MobaOpt::Met(EOpt O, float V)
{ if (Moba::Essai() && bCharge) { UE_LOG(LogMoba, Display, TEXT("REGLAGE %d %.0f"), (int32)O, V); }
	if (!bCharge) { Charge(); }
	const FMobaOption* D = Liste().FindByPredicate([O](const FMobaOption& Q) { return Q.Id == O; }); if (!D) { return; }
	Vals[(int32)O] = D->Type == 0 ? (V > 0.5f ? 1.f : 0.f) : FMath::Clamp(V, D->Min, D->Max);
	// La qualite generale regle les autres ; toucher a l'une d'elles la rend « Personnalisée ».
	if (O == EOpt::Qualite && V < 4.5f) { for (EOpt Q : { EOpt::QPerso, EOpt::QEffets, EOpt::QDecor, EOpt::QOmbres }) { Vals[(int32)Q] = V; } Vals[(int32)EOpt::Lissage] = LissageDe[FMath::Clamp(FMath::RoundToInt(V), 0, 4)]; }
	if (O == EOpt::QPerso || O == EOpt::QEffets || O == EOpt::QDecor || O == EOpt::QOmbres || O == EOpt::Lissage)
	{
		const float A = Vals[(int32)EOpt::QPerso]; Vals[(int32)EOpt::Qualite] = A == Vals[(int32)EOpt::QEffets] && A == Vals[(int32)EOpt::QDecor] && A == Vals[(int32)EOpt::QOmbres] && Vals[(int32)EOpt::Lissage] == LissageDe[FMath::Clamp(FMath::RoundToInt(A), 0, 4)] ? A : 5.f;
	}
}
void MobaOpt::Usine(int32 Page)
{
	for (const FMobaOption& D : Liste()) { if ((Page < 0 || (D.Page == Page && D.Id != EOpt::Fenetre && D.Id != EOpt::Langue)) && D.Id != EOpt::Resolution) { Vals[(int32)D.Id] = D.Def; } }
	if (UGameUserSettings* U = Page == 3 && !Moba::Essai() ? Moteur() : nullptr) { Met(EOpt::Qualite, Devine(U)); }
	if (Page <= 0) { for (const FMobaTouche& T : Touches()) { Combos[0][(int32)T.Id] = Lit(T.Def); Combos[1][(int32)T.Id] = Lit(T.DefClavier); } }
}
void MobaOpt::Charge()
{
	bCharge = true; Usine(-1); Vals[(int32)EOpt::Resolution] = 0;
	if (Moba::Essai()) { float Q = 0; if (FParse::Value(FCommandLine::Get(), TEXT("MobaQualite="), Q)) { Met(EOpt::Qualite, FMath::Clamp(Q, 0.f, 4.f)); } return; }      // un essai part des valeurs d'usine, a la qualite qu'il demande
	// Reglages d'une version precedente
	float V = 0; bool b = false; if (GConfig->GetFloat(TEXT("MobaArena"), TEXT("Volume"), V, GGameUserSettingsIni)) { Vals[(int32)EOpt::VolTout] = V * 100; }
	if (GConfig->GetBool(TEXT("MobaArena"), TEXT("SortsDirects"), b, GGameUserSettingsIni) && b) { for (EOpt O : { EOpt::RapideQ, EOpt::RapideW, EOpt::RapideE, EOpt::RapideR }) { Vals[(int32)O] = 1; } }
	if (UGameUserSettings* U = Moteur())
	{
		const EWindowMode::Type M = U->GetFullscreenMode(); Vals[(int32)EOpt::Fenetre] = M == EWindowMode::Fullscreen ? 0 : (M == EWindowMode::Windowed ? 2 : 1);
		const TArray<FString> R = Resolutions(); const FIntPoint P = U->GetScreenResolution(); const int32 I = R.Find(FString::Printf(TEXT("%d x %d"), P.X, P.Y)); if (I >= 0) { Vals[(int32)EOpt::Resolution] = I; }
		const int32 Q = U->GetOverallScalabilityLevel(); if (Q >= 0) { Met(EOpt::Qualite, FMath::Min(4, Q + 1)); }
	}
	for (const FMobaOption& D : Liste()) { if (D.Id != EOpt::Resolution && GConfig->GetFloat(Sect, D.Cle, V, GGameUserSettingsIni)) { Vals[(int32)D.Id] = FMath::Clamp(V, D.Min, D.Max); } }
	if (!GConfig->GetFloat(Sect, TEXT("QLissage"), V, GGameUserSettingsIni)) { const int32 Q = Num(EOpt::Qualite); Vals[(int32)EOpt::Lissage] = GConfig->GetFloat(Sect, TEXT("Lissage"), V, GGameUserSettingsIni) && V < 0.5f ? 0.f : (Q < 5 ? LissageDe[Q] : 4.f); }      // avant, une simple case a cocher
	for (int32 M = 0; M < 2; ++M) { for (const FMobaTouche& T : Touches()) { FString S; if (GConfig->GetString(SectT[M], T.Cle, S, GGameUserSettingsIni)) { Combos[M][(int32)T.Id] = Lit(S == TEXT("-") ? FString() : S); } } if (!Combos[M][(int32)ETouche::Menu].Key.IsValid()) { Combos[M][(int32)ETouche::Menu] = Lit(TEXT("Escape")); } }
}
void MobaOpt::Sauve()
{
	if (Moba::Essai()) { return; }
	for (const FMobaOption& D : Liste()) { GConfig->SetFloat(Sect, D.Cle, Vals[(int32)D.Id], GGameUserSettingsIni); }
	for (int32 M = 0; M < 2; ++M) { for (const FMobaTouche& T : Touches()) { const FString S = Ecrit(Combos[M][(int32)T.Id]); GConfig->SetString(SectT[M], T.Cle, S.IsEmpty() ? TEXT("-") : *S, GGameUserSettingsIni); } }
	GConfig->Flush(false, GGameUserSettingsIni);
}

TArray<FString> MobaOpt::Resolutions()
{
	static TArray<FString> L;
	if (!L.Num())
	{
		TArray<FIntPoint> R; UKismetSystemLibrary::GetSupportedFullscreenResolutions(R);
		for (const FIntPoint& P : R) { if (P.X >= 1024 && P.Y >= 720) { L.AddUnique(FString::Printf(TEXT("%d x %d"), P.X, P.Y)); } }
		if (!L.Num()) { L = { TEXT("1280 x 720"), TEXT("1600 x 900"), TEXT("1920 x 1080") }; }
	}
	return L;
}

void MobaOpt::Applique(const UObject* Ctx, EOpt O)
{
	UGameUserSettings* U = Moteur(); if (!U) { return; }
	auto N = [](EOpt Q) { return Num(Q); };
	// Une partie de test ou de capture (-MobaHero, -MobaOut) garde la fenetre et la qualite demandees en ligne de commande.
	const bool bEssai = Moba::Essai();
	switch (O)
	{
	case EOpt::VolTout: case EOpt::MuetTout: FApp::SetVolumeMultiplier(Oui(EOpt::MuetTout) ? 0.f : Val(EOpt::VolTout) / 100.f); break;
	case EOpt::Fenetre: case EOpt::Resolution:
		if (!bEssai)
		{
			const int32 M = N(EOpt::Fenetre); FIntPoint P = U->GetDesktopResolution();
			if (M != 1) { FString A, B; const TArray<FString> L = Resolutions(); const int32 I = FMath::Clamp(N(EOpt::Resolution), 0, L.Num() - 1); if (L[I].Split(TEXT(" x "), &A, &B)) { P = FIntPoint(FCString::Atoi(*A), FCString::Atoi(*B)); } }
			U->SetFullscreenMode(M == 0 ? EWindowMode::Fullscreen : (M == 1 ? EWindowMode::WindowedFullscreen : EWindowMode::Windowed)); U->SetScreenResolution(P); U->ApplyResolutionSettings(false); U->ConfirmVideoMode(); U->SaveSettings();
		}
		break;
	case EOpt::Ips: Rythme(false); break;
	case EOpt::Synchro: U->SetVSyncEnabled(Oui(O)); U->ApplyNonResolutionSettings(); U->SaveSettings(); break;
	case EOpt::Latence: { const int32 L = N(O); Chacun<IMaxTickRateHandlerModule>([L](IMaxTickRateHandlerModule& M) { M.SetFlags(L > 1 ? 3 : 1); M.SetEnabled(L > 0); }); Chacun<ILatencyMarkerModule>([L](ILatencyMarkerModule& M) { M.SetEnabled(L > 0); }); break; }
	case EOpt::Qualite: case EOpt::QPerso: case EOpt::QEffets: case EOpt::QDecor: case EOpt::QOmbres: case EOpt::Lissage: case EOpt::Rendu: Image(U); break;
	default: break;
	}
}
void MobaOpt::AppliqueTout(const UObject* Ctx)
{
	if (!bCharge) { Charge(); }
	// Les crans ont change de contenu le 24/12/2026 : qui n'avait rien choisi recoit, une seule fois, celui qui suit son ecran. La liste des images par seconde s'est allongee : chacun garde la sienne.
	if (int32 Ver = 0; !Moba::Essai() && !Moba::Serveur() && (!GConfig->GetInt(Sect, TEXT("Image"), Ver, GGameUserSettingsIni) || Ver < 3))
	{
		if (Ver < 2) { float Q = 4; GConfig->GetFloat(Sect, TEXT("Qualite"), Q, GGameUserSettingsIni); if (UGameUserSettings* U = Moteur(); U && FMath::RoundToInt(Q) == 4) { Met(EOpt::Qualite, Devine(U)); } }
		static const float Rang[9] = { 0, 1, 2, 3, 4, 5, 7, 8, 11 }; if (float I = 0; GConfig->GetFloat(Sect, TEXT("Ips"), I, GGameUserSettingsIni)) { Met(EOpt::Ips, Rang[FMath::Clamp(FMath::RoundToInt(I), 0, 8)]); }
		GConfig->SetInt(Sect, TEXT("Image"), 3, GGameUserSettingsIni); Sauve();
	}
	if (Moba::Essai() && FParse::Param(FCommandLine::Get(), TEXT("MobaDevine"))) { if (UGameUserSettings* U = Moteur()) { Devine(U); } }      // essai : la note de cette machine, sans rien enregistrer
	Applique(Ctx, EOpt::VolTout); if (!Moba::Serveur()) { Applique(Ctx, EOpt::Qualite); Applique(Ctx, EOpt::Latence); Rythme(false); }
}
void MobaOpt::Rythme(bool bMenu)
{
	if (Moba::Essai() || Moba::Serveur()) { return; } static const float F[12] = { 25, 30, 60, 80, 120, 144, 165, 200, 240, 300, 360, 0 }; static float Avant = -1; const float V = F[FMath::Clamp(Num(EOpt::Ips), 0, 11)], X = bMenu && (V <= 0 || V > 120) ? 120.f : V; if (X != Avant) { Avant = X; Cvar(TEXT("t.MaxFPS"), X); }
}
bool MobaOpt::Reflexe() { bool b = false; Chacun<IMaxTickRateHandlerModule>([&b](IMaxTickRateHandlerModule&) { b = true; }); return b; }
float MobaOpt::Delai() { float D = 0; Chacun<ILatencyMarkerModule>([&D](ILatencyMarkerModule& M) { if (M.GetEnabled()) { D = FMath::Max(D, M.GetTotalLatencyInMs()); } }); return D; }
void MobaOpt::Cadre(float Dist)
{
	// Les ombres de la carte vont a 9000, en plusieurs zones. La vue de jeu s'arrete a 1,2 fois le recul de la camera : une seule zone, serree sur elle, est aussi fine pour le tiers du travail. Au bout, un dixieme s'efface en douceur.
	static float Avant = -1; const float X = Dist > 0 ? FMath::Clamp(Dist * 1.42f / 9000, 0.1f, 1.f) : 1.f;
	if (FMath::Abs(X - Avant) > 0.004f || (Dist > 0) != (Avant < 1)) { Avant = Dist > 0 ? FMath::Min(X, 0.9999f) : 1.f; Cvar(TEXT("r.Shadow.DistanceScale"), X); Cvar(TEXT("r.Shadow.CSM.MaxCascades"), Dist > 0 ? 1 : 4); }
}

bool MobaOpt::Clavier() { return Num(EOpt::Methode) == 1; }
const FMobaCombo& MobaOpt::Combo(ETouche T) { if (!bCharge) { Charge(); } return Combos[Clavier() ? 1 : 0][(int32)T]; }
void MobaOpt::Lie(ETouche T, const FKey& K, uint8 M)
{ if (Moba::Essai()) { UE_LOG(LogMoba, Display, TEXT("TOUCHE %d %s"), (int32)T, *K.ToString()); }
	const int32 Mo = Clavier() ? 1 : 0;
	for (FMobaCombo& C : Combos[Mo]) { if (K.IsValid() && C.Key == K && C.Mods == M) { C = FMobaCombo(); } }      // une touche, une seule commande
	if (FMobaCombo& C = Combos[Mo][(int32)ETouche::Menu]; T != ETouche::Menu && !C.Key.IsValid()) { C = Lit(TEXT("Escape")); }      // le menu garde toujours une touche
	FMobaCombo& C = Combos[Mo][(int32)T]; C.Key = K; C.Mods = M; C.Scan = 0;
}
void MobaOpt::Relit() { if (!bCharge) { Charge(); } for (auto& L : Combos) { for (FMobaCombo& C : L) { if (C.Scan) { C.Key = ToucheAu(C.Scan); } } } }
FString MobaOpt::NomTouche(const FMobaCombo& C, bool bCourt)
{
	if (!C.Key.IsValid()) { return bCourt ? FString() : FString(TEXT("—")); }
	FString S; if (C.Mods & 1) { S += TEXT("Ctrl+"); } if (C.Mods & 2) { S += TEXT("Alt+"); } if (C.Mods & 4) { S += TEXT("Maj+"); }
	if (C.Scan >= 0x02 && C.Scan <= 0x0A) { return S + FString::FromInt(C.Scan - 1); }
	static const TMap<FName, const TCHAR*> N = { { TEXT("LeftMouseButton"), TEXT("Clic gauche") }, { TEXT("RightMouseButton"), TEXT("Clic droit") }, { TEXT("MiddleMouseButton"), TEXT("Clic milieu") }, { TEXT("ThumbMouseButton"), TEXT("Souris 4") }, { TEXT("ThumbMouseButton2"), TEXT("Souris 5") },
		{ TEXT("SpaceBar"), TEXT("Espace") }, { TEXT("Escape"), TEXT("Échap") }, { TEXT("LeftShift"), TEXT("Maj") }, { TEXT("RightShift"), TEXT("Maj dr.") }, { TEXT("Up"), TEXT("Haut") }, { TEXT("Down"), TEXT("Bas") }, { TEXT("Left"), TEXT("Gauche") }, { TEXT("Right"), TEXT("Droite") }, { TEXT("Tab"), TEXT("Tab") }, { TEXT("Enter"), TEXT("Entrée") }, { TEXT("BackSpace"), TEXT("Retour") }, { TEXT("Delete"), TEXT("Suppr") } };
	if (const TCHAR* const* F = N.Find(C.Key.GetFName())) { if (bCourt && C.Key.IsMouseButton()) { return S + (C.Key == EKeys::LeftMouseButton ? TEXT("CG") : (C.Key == EKeys::RightMouseButton ? TEXT("CD") : (C.Key == EKeys::MiddleMouseButton ? TEXT("CM") : *F))); } return S + *F; }
	const FString D = C.Key.GetDisplayName(false).ToString(); return S + (D.Len() == 1 ? D.ToUpper() : D);
}
FString MobaOpt::Nom(ETouche T, bool bCourt) { return NomTouche(Combo(T), bCourt); }
uint8 MobaOpt::Mods(const APlayerController* PC)
{
	return (PC->IsInputKeyDown(EKeys::LeftControl) || PC->IsInputKeyDown(EKeys::RightControl) ? 1 : 0) | (PC->IsInputKeyDown(EKeys::LeftAlt) || PC->IsInputKeyDown(EKeys::RightAlt) ? 2 : 0) | (PC->IsInputKeyDown(EKeys::LeftShift) || PC->IsInputKeyDown(EKeys::RightShift) ? 4 : 0);
}
bool MobaOpt::Appuie(const APlayerController* PC, ETouche T, bool bExact)
{
	const FMobaCombo& C = Combo(T); if (!C.Key.IsValid() || !PC->WasInputKeyJustPressed(C.Key)) { return false; }
	const uint8 M = Mods(PC); return bExact ? M == C.Mods : (M & C.Mods) == C.Mods;
}
bool MobaOpt::Tenue(const APlayerController* PC, ETouche T, bool bExact)
{
	const FMobaCombo& C = Combo(T); if (!C.Key.IsValid() || !PC->IsInputKeyDown(C.Key)) { return false; }
	const uint8 M = Mods(PC); return bExact ? M == C.Mods : (M & C.Mods) == C.Mods;
}
