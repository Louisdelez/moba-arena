#pragma once
#include "CoreMinimal.h"
#include "Fonts/SlateFontInfo.h"
#include "GameFramework/HUD.h"
#include "MobaEnLigne.h"
#include "MobaReglages.h"
#include "MobaToile.h"
#include "MobaHUD.generated.h"

class AMobaGameMode;
class AMobaHero;
class AMobaPlayerController;
class AMobaUnit;
class UMobaCentral;
class FTexture;
class UFont;
class UMaterialInstanceDynamic;
class UTexture2D;
struct FMobaCarteMonde;
struct FMobaFicheMonde;
struct FMobaPiece;
struct FMobaPile;
struct FMobaFile;
struct FMobaMot;

/** Ecrans avant la partie, dans l'ordre ou on les traverse, puis les pages du client. */
enum class EMobaScreen : uint8 { Accueil, Mode, Salon, File, Trouvee, Choix, Final, Profil, Collection, Magasin, EnLigne, Groupe, Mods, Mondes, Lobby, Classement, Vue };

/** Toute l'interface, dessinee en code et adaptee a la resolution. */
UCLASS()
class MOBAARENA_API AMobaHUD : public AHUD
{
	GENERATED_BODY()
public:
	virtual void BeginPlay() override;
	virtual void DrawHUD() override;
	virtual void EndPlay(const EEndPlayReason::Type R) override;
	/** Renvoie vrai si le clic a ete absorbe par l'interface. */
	bool HandleClick(const FVector2D& M, bool bRight);
	void GlisseCarte(const FVector2D& M);
	bool IsOverUI(const FVector2D& M) const;

	/** Retour (Echap) : ferme ce qui est ouvert. Faux s'il n'y avait rien a fermer. */
	bool Back();
	void Confirm();
	void Step(int32 D);
	/** Ecran demande par les tests automatiques. */
	void Auto(const FString& Name);

	/** 1 : une touche est attendue dans les reglages ; 2 : le joueur ecrit du texte. */
	int32 Saisie() const { return Attente >= 0 ? 1 : (Champ > 0 ? 2 : 0); }
	void SaisieTouche(const FKey& K, uint8 Mods);
	void SaisieLettre(const FKey& K, bool bClic = false);
	bool SaisieCar(TCHAR C);
	/** En partie partagee : ouvre la ligne de discussion. */
	void OuvreChat();
	bool Molette(int32 Dir);
	/** Sort de la barre survole (0-3, 10-11), ou -1. */
	int32 SortSurvol = -1;

	EMobaScreen Screen = EMobaScreen::Accueil;
	/** Champion montre avant la validation ; -1 : aucun. */
	int32 Picked = -1;
	/** Rejouer : revient directement au salon. */
	static bool bDirectPick;
	/** Une autre carte vient de s'ouvrir : on reprend a la selection des champions. */
	static bool bDirectChoix;

private:
	enum class EAct : uint8 { Block, Nav, Carte, Relance, Banc, Diff, Valide, Poste, Cherche, Annule, Accepte, Refuse, PickHero, Verrou, Filtre, Ecrire, SortMenu, SortPick, PageMenu, PagePick, PageEdit, ChromaPick, Pret, RuneVoie, Rune, RuneFrag, RuneNouv, RuneSuppr, RuneFerme, Onglet, Voir, Achat, AchatOk, AchatNon, Icone, Mien, FiltreHero, RankUp, OpenShop, CloseShop, SelectItem, BuySelected, UndoBuy, SellSel, SellItem, ShopTab, ShopClasse, ShopFiltre, Minimap, Ally, Resume, Settings, CloseSettings, Leave, Replay, Quit, Suite, RegPage, Opt, Glisse, Liste, ListePick, Touche, ViteTout, Defaut, Objet, Recall, Sort, Defile, Etal, LigneCarte, LigneHeberge, LigneAnnule, LigneSouci, GrPlace, GrChasse, GrCarte, GrDiff, GrTaille, GrTerre, GrHasard, GrLance, GrQuitte, GrRemplace, ModSel, ModMet, ModDossier, ModRelis, PageCartes, TerCase, TerBarre, TerJette, TerRange, TerOnglet, TerRecette, TerFait, TerOffre, TerVoyage, TerChampion, TerAppelle, TerBoutique, MdSel, MdJoue, MdCree, MdDiff, MdGarde, MdSuppr, MdOuvre, CamVerrou, EpChoix, EpRelance, EpVeut, EpCache, NuTerre, NuNombre, NuAtelier, NuAchat, NuRend,
		PoOnglet, PoValide, PoGarde, PoCopie, PoVu, Sortir, CoOuvre, CoMdp, CoSuppr, AvisVa, SoFerme, SoOutil, SoAjoute, SoDossierOk, SoDossierNom, SoDossierX, SoPlie, SoPlieDem, SoAmi, SoMenu, SoGeste, SoNoteOk, SoInvite, SoDemOui, SoDemNon, SoAnnule, InvOui, InvNon, SoFils, SoFil, SoFilX, SoEnvoie, SoEtat,
		JoType, JoHote, JoMode, JoPosteMenu, JoPoste, JoCherche, JoArrete, JoQuitte, JoInvite, JoRetire, JoChef, JoAccepte, JoRefuse, JoReprend, JoRecule, JoEchange, SvCarte, SvSel, SvRejoint, SvPrive, PrVoir, ClOng, ClJoue, HoDonne, HoSuite, BiFerme };
	enum EFace : uint8 { Body, Bold, Title, Deco };
	struct FHit { FBox2D Box; EAct Act; int32 Arg; };      // en pixels
	FVector SurCarte(const FHit& H, const FVector2D& M) const; int32 CarteTenue = 0;
	/** Taille de la mini-carte, sans jamais recouvrir la barre ; et recul de la camera. */
	float TailleCarte() const; float Recul() const;

	// --- Formes (MobaHUD.cpp) ---
	void Echelle(float K);
	void Rect(float X, float Y, float W, float H, const FLinearColor& C);
	void Cadre(float X, float Y, float W, float H, const FLinearColor& C, float T = 1);
	void Tex(const TCHAR* Name, float X, float Y, float W, float H, const FLinearColor& C, float U0 = 0, float V0 = 0, float U1 = 1, float V1 = 1);
	UTexture2D* Image(FStringView Name);
	/** Image qui n'est pas un fichier du jeu : brouillard, cartes dessinees en cours de partie. */
	void Calque(const UTexture* T, float X, float Y, float W, float H, const FVector2D& U0, const FVector2D& U1);
	/** Image teinte comme la tenue choisie. */
	void TexTenue(const FString& Name, int32 Chroma, float X, float Y, float W, float H, const FLinearColor& C, float U0 = 0, float V0 = 0, float U1 = 1, float V1 = 1);
	/** Image recadree pour remplir la zone sans deformation ; Rap : largeur sur hauteur de l'image, CX CY : point garde au centre. */
	void Remplit(const FString& Name, int32 Chroma, float X, float Y, float W, float H, const FLinearColor& C, float Rap, float CX = 0.5f, float CY = 0.5f, float Zoom = 1);
	void Slice(const TCHAR* Name, float X, float Y, float W, float H, float Corner, float UV, const FLinearColor& C);
	void Trois(const TCHAR* Name, float X, float Y, float W, float H, float Bord, float TexW, float TexH, const FLinearColor& C);
	/** Fenetre : panneau sombre, filet d'or fin, ombre portee. */
	void Frame(float X, float Y, float W, float H);
	/** Fond sombre a filet fin. Style : 0 ligne sans metal, 1 bronze, 2 or. */
	void Pane(float X, float Y, float W, float H, float Alpha = 1, int32 Style = 1);
	/** Icone carree dans son filet ; nom vide : logement vide. */
	void Case(const FString& Name, float X, float Y, float Sz, const FLinearColor& Tint, bool bGold);
	void Bar(float X, float Y, float W, float H, float F, const FLinearColor& C, float Extra = 0);
	/** Portrait rond dans une fine bague de metal. */
	void Round(int32 HeroIdx, float CX, float CY, float R, const FLinearColor& Team, bool bGray = false, bool bGold = false);
	void RondImage(const FString& Name, float CX, float CY, float R, const FLinearColor& C, float Zoom = 1);
	void Stat(const TCHAR* Sign, const FLinearColor& C, const FString& V, float X, float CY, float Z);
	void StatBlock(const AMobaUnit* U, float X, float Y, float DX, float DY, float Z);
	/** Image plein ecran, qui deborde assez pour bouger. */
	void Cover(const FString& Name, float Zoom, const FVector2D& Off, const FLinearColor& C, int32 Chroma = 0);
	void Embers(int32 N, const FLinearColor& C, float X0 = 0, float X1 = 1);
	void Divider(float CX, float CY, float W);
	void Pie(const FTexture* T, float X, float Y, float Sz, float From, float To, const FLinearColor& C, bool bOpaque = false, bool bDisc = false, float Zoom = 1);
	void Ring(float CX, float CY, float R, float F, const FLinearColor& C, bool bThin = false);
	void Portrait(int32 HeroIdx, float CX, float CY, float R, const FLinearColor& Border, bool bGray = false);
	void Glyph(const TCHAR* Name, float CX, float CY, float Sz, const FLinearColor& C, float Tourne = 0);

	// --- Texte ---
	UFont* Face();
	const FSlateFontInfo& Font(float Size, EFace F, int32& Cle);
	/** Tout ce qui est dessine passe par la, en un seul envoi. */
	FMobaToile Toile; int32 EpoqueVue = 0; const FMobaToile::FMot& Mot(const FString& T, float Size, EFace F);
	FVector2D Measure(const FString& T, float Size, EFace F);
	void Text(const FString& T, float X, float CY, float Size, const FLinearColor& C, int32 Align = 0, EFace F = Body, bool bShadow = false);
	/** Texte reduit au besoin pour tenir dans cette largeur. */
	void Tient(const FString& T, float X, float CY, float W, float Size, const FLinearColor& C, int32 Align = 0, EFace F = Body, bool bShadow = true);
	float Spaced(const FString& T, float X, float CY, float Size, const FLinearColor& C, int32 Align = 0, float Track = 0.12f, EFace F = Title);
	float Wrap(const FString& T, float X, float Y, float W, float Size, const FLinearColor& C, bool bDraw = true, int32 Align = 0);
	float KeyCap(const FString& T, float X, float CY, float H, const FLinearColor& C);

	// --- Elements ---
	/** Bouton principal du client, a bords sculptes. */
	void Button(const FString& T, float X, float Y, float W, float H, EAct A, int32 Arg = 0, bool bPrimary = false, bool bEnabled = true);
	/** Bouton de fenetre : plaque sombre a filet fin. */
	void Simple(const FString& T, float X, float Y, float W, float H, EAct A, int32 Arg = 0, bool bPrimary = false, bool bEnabled = true);
	bool RoundButton(const TCHAR* G, float CX, float CY, float R, EAct A, int32 Arg = 0);
	/** Petit signe cliquable, sans cadre. */
	bool Signe(const TCHAR* G, float CX, float CY, float Z, EAct A, int32 Arg, bool bOn = false);
	void Coche(bool bOn, float X, float CY, float Z, bool bO);
	void Zone(int32 Id, const TCHAR* Vide, float X, float Y, float W, float H);
	/** Zone qui defile : renvoie le decalage, dessine l'ascenseur, prend la molette. */
	float Defile(int32 Id, float X, float Y, float W, float H, float Contenu, float Pas = 96);
	static float Estompe(float Y, float H, float Haut, float Bas) { return FMath::Clamp(1 - FMath::Max(Haut - Y, Y + H - Bas) / FMath::Max(8.f, H * 0.55f), 0.f, 1.f); }
	void Tooltip(const FString& Title, const FString& Sub, const FString& Body, float CX, float Bottom);
	bool Over(float X, float Y, float W, float H) const;
	void Click(float X, float Y, float W, float H, EAct A, int32 Arg = 0);
	/** Valeur qui glisse vers sa cible, pour les survols et les ouvertures. */
	float Ease(uint32 Key, float Target, float Speed = 14.f);
	void Son(const TCHAR* N = TEXT("S_Click"), float Vol = 0.5f); /** Le bouton clique donne son vrai bruit a un clic ; et le bouton survole, le sien. */ const TCHAR* SonDe(const TCHAR* N) const; void SonSurvol(); int32 SonActe = -1, SonVu = -1, SonT = 0; double SonVuT = 0;

	// --- Client (MobaClient.cpp) ---
	void DrawClient();
	void Barre();
	void DrawAccueil();
	void DrawMode();
	void DrawSalon();
	void DrawTrouvee();
	void DrawChoix();
	void DrawProfil();
	void DrawCollection();
	void DrawMagasin();
	void DrawFiche(float X, float Y, int32 Hero, float W);
	void ColonneHeros(float X, float Haut, float Bas);
	void DrawAchat();
	void DrawRunes(float X, float Y, float W, float H, bool bFenetre);
	void DrawLoading();
	void DrawEnd();
	bool ClicClient(EAct Act, int32 Arg, bool bRight);
	void DebutChoix();
	void Verrouille();
	int32 Pris(int32 Hero) const;
	void CarteHero(int32 H, int32 Chroma, float X, float Y, float W, const FString& Nom, const FString& Sous, float On, float Lum);
	float Sous(const TArray<const TCHAR*>& L, int32 Page, float X, float CY);
	void Essences(int32 N, float X, float CY, float Z, const FLinearColor& C, int32 Align = 0);
	void IconeJoueur(int32 I, int32 Niv, float CX, float CY, float R, bool bAnneau = true);
	void RondIcone(int32 I, float CX, float CY, float R, const FLinearColor& C, float Uv = 1.f);
	void EnTete(const FString& T, float Temps, float Total);
	void EquipesChoix();
	void Halo(float CX, float CY, float W, float H, float V);
	void SocleChoix();
	void Go(EMobaScreen S);

	// --- Jeu en ligne (MobaHUDEnLigne.cpp) ---
	void SuitSalon(); void TailleSolo(); void DrawGroupe(); void DrawAttente(); void DrawPhrases(float X, float Bas, float W, int32 Nb, float Duree); void DrawChatPartie(); bool ClicLigne(EAct Act, int32 Arg, bool bRight); void ApresSaisie(int32 Quitte = 0); bool ValideSaisie(int32 Id);
	bool AuHasard() const; const FMobaSalon::FSiege* SiegeAllie(int32 i) const; const FMobaSalon::FSiege* SiegeAdverse(int32 i) const; FString NomPlace(int32 i) const; float ChargePlace(int32 i, float Defaut) const;
	bool bLigne = false; bool bOuvrePrivee = false; int32 EtapeVue = -1, RecuVu = -1, HoteCarte = 0; float VoeuT = 0, TenueT = 0; FString TenueDite; double LigneClic = 0; uint64 EcritDepuis = 0; /** Haut de ce qui s'empile a gauche, au-dessus de la barre ; et ou se tient la discussion. */ float PileG = 1e6f, PileV = 0;

	// --- Le compte (MobaHUDCompte.cpp) ---
	UMobaCentral* Co() const; int32 Cible(int64 Id); bool DrawPorte(); void EntrePorte(); int32 ChampSuivant(int32 Id, int32 Sens) const; void DrawSortie(); void DrawCompte(); void DrawAvis(); bool ClicCompte(EAct Act, int32 Arg);
	/** Numeros de comptes derriere les gestes de cette image. Reserve : place que les pages laissent au bandeau des amis, en pixels. */
	TArray<int64> Cibles; bool bPorte = false, bSortie = false, bCompteOuvert = false, bSupprSur = false, bCompteBon = false; int32 OngPorte = 0; double CopieC = 0; FString CompteDit; float Reserve = 0; static constexpr float LargeurSocial = 300; static constexpr float HautFils = 470;
	// --- Les amis (MobaHUDSocial.cpp) ---
	void Pastille(float X, float Y, float R, const FLinearColor& C); void DrawSocial(); void DrawBulleAmi(int64 Id, float Droite, float Haut); void OuvreMenu(int64 Id, const FString& Nom); void DrawMenuAmi(); bool GesteAmi(int32 A1); void Invite(int64 Id); void OuvreFil(int64 Id); void DrawFils(); bool ClicSocial(EAct Act, int32 Arg, bool bRight); bool ValideCentral(int32 Id);
	static TSet<FString> Plies; bool bFils = false, bInvite = false; int64 SurvolAmi = 0, MenuAmi = 0, FilA = 0; float SurvolY = 0; int32 SoOutil = 0, MenuSous = 0, MenuSur = -1, FilVu = -1; FString DossierEd, MenuNom; FVector2D MenuP = FVector2D::ZeroVector; TArray<int64> Causes;
	// --- Jouer : type de partie, groupe, recherche, selection, serveurs (MobaHUDJouer.cpp) ---
	int32 CarteMode() const; const FMobaFile* FileVoulue(); bool EnSolo() const; void DrawTypes(float CX, float Y); void SuitCentral(); bool Ouverture() const; bool AReprendre() const; void DrawOuverture(); void DrawReprise(); void DrawLobby(); void Mots(const TArray<FMobaMot>& L, float X, float Bas, float W, float Haut); void DrawInvite(); void DrawAppel();
	FString TitreChoix() const; int32 PrisCentre(int32 H) const; bool BanCentre() const; void EquipesCentre(); void BoutonCentre(); void VerrouCentre(); void DrawServeurs(); bool ClicJouer(EAct Act, int32 Arg, bool bRight);
	/** La selection en cours est menee par le service. BanSel : champion vise pour le bannissement ; 999, aucun. */
	bool bCentre = false, bBilan = false; int64 GroupeVu = 0, AppelVu = 0, PartieVue = 0, SvSel = 0; int32 BanSel = -1, TourVue = -1, MenuPoste = -1, FiltreSv = -1; double OuvreT0 = 0, OuvreVu = 0; FString PhaseVue, SvOu; TArray<TPair<int64, FString>> SvVus;
	// --- Profil, classement, honneur, gains (MobaHUDProfil.cpp) ---
	void Embleme(int32 P, float CX, float CY, float Z, float Lu = 1); void DrawFicheJoueur(bool bMoi); void DrawClassement(); bool DrawHonneur(); void DrawGains(float X, float Y, float W, float H, float P); void DrawBilan(); bool bEnFinIci() const; const TCHAR* TypeJoue() const; bool ClicProfil(EAct Act, int32 Arg, bool bRight); static int64 BilanVu; int32 OngClasse = 0; bool bHonneurFini = false;

	// --- Mods (MobaHUDMods.cpp) ---
	void DrawMods(); bool ClicMods(EAct Act, int32 Arg); void SuitMods(); void Precharge(); void Allege(); bool bAllege = false; int32 TourVu = 0, ModVu = 0, PageCarte = -1;

	// --- Reglages et boutique (MobaMenus.cpp) ---
	void DrawSettings();
	bool ClicReglages(EAct Act, int32 Arg, bool bRight);
	void OuvreReglages(bool b);
	void DrawShop();
	void Acheter(int32 I);
	void SelectBestItem();
	TArray<int32> Conseils(TArray<int32>* Suite = nullptr) const;
	/** Bulle d'un objet : nom, prix, bonus. */
	void BulleObjet(int32 I, float CX, float Bottom, const FString& Pied);

	// --- En partie (MobaHUD.cpp) ---
	void DrawUnits();
	void DrawPlaces();
	void DrawTop();
	void DrawTarget();
	void DrawAllies();
	void DrawBottom();
	/** Domination : points restants et tours tenues, en haut au centre. */
	void DrawDomination();
	void DrawBanc();
	void DrawMinimap();
	/** Images par seconde et ping, sous le score ; et ou commence le journal des morts. */
	void DrawCadence(); float HautJournal() const; double CadT = 0; int32 CadN = 0; float Cadence = 0;
	/** Petit bouton a cote de la mini-carte : la camera suit le champion, ou reste libre. */
	void DrawBoutonCam();
	void DrawScores(float Y, float K = 1);
	// --- Battle royale (MobaHUDRoyale.cpp) ---
	void HautRoyale(); void CarteIle(float X, float Y, float C, bool bGrande); void MiniIle(); void GrandeIle(); void ChargeIle(); void ClassementIle(float Y); void TitreIle(float CX, float CY, float Z); void BoutonLobby(float X, float Y, float W, float H); void BoutonsIle(float CX, float Y); bool EnGroupe() const;
	void Butin(); void Equipement(float IX, float IY, int32& Survol); void BulleEquipement(int32 i, float CX, float Bas); void DrawEtal();
	// --- La Lice (MobaHUDArene.cpp) ---
	void HautArene(); void DuosArene(); void OffresArene(); void BrodArene(float& FX, float FY); void CorpsArene(); void MiniArene(); void ScoresArene(float Y, bool bGrand); void TitreArene(float CX, float CY, float Z); void ChargeArene(); bool ClicArene(EAct Act, int32 Arg); bool bOffreCache = false;
	// --- La Nuee (MobaHUDNuee.cpp) ---
	void HautNuee(); void FlecheNuee(const FVector2D& Ou, const TCHAR* Signe_, const FLinearColor& C); void CorpsNuee(); void CartesNuee(); void ArmesNuee(float IX, float IY, float TX, bool bDessus); void OutilsNuee(float& FX, float FY); void SignesNuee(TFunctionRef<FVector2D(const FVector2D&)> To, const FBox2D& Bord); void ScoresNuee(float Y); void ChargeNuee(); void SalonNuee(bool bCherche); void AtelierNuee(); bool ClicNuee(EAct Act, int32 Arg); bool bAtelier = false;
	// --- Mode survie (MobaHUDTerres.cpp, MobaHUDMondes.cpp) ---
	bool PeutInviter() const; void BoutonInvite(float CX, float Y, float W); void DrawMondes(); void RelisMondes(); bool ClicMondes(EAct Act, int32 Arg); void ChargeTerres(); TSharedPtr<TArray<FMobaFicheMonde>> FichesM; int32 MdSel = 0, MdDiff = 1; bool bMdGarde = false, bMdSuppr = false;
	void ObjetT(int32 O, int32 N, float X, float Y, float Z, float Lum = 1); void CaseT(int32 I, const FMobaPile& P, float X, float Y, float Z, int32 Fond = -1); void BulleTerre(int32 O, float CX, float Bas, const FString& Pied); void BullesTerres();
	void BarreTerres(float IX, float IY, float TX); void BonusTerres(float& FX, float FY); void HautTerres(); void TrouvaillesTerres(); void DrawSac(); void PageRecettes(float X, float Y, float W, float HH, const FMobaPiece* Poste); void PageMarchand(float X, float Y, float W, float HH); void PageBalise(float X, float Y, float W, float HH, const FMobaPiece& P); void PageFoyer(float X, float Y, float W, float HH, const FMobaPiece& P); void PageAutel(float X, float Y, float W, float HH);
	void DeposeT(int32 Vers, int32 N); void SuitTerres(); bool ClicTerres(EAct Act, int32 Arg, bool bRight); void PeintTroncon(const FIntPoint& C); void SuitCarte(); void SignesTerres(float X, float Y, float C, const FVector2D& O, float L, bool bGrande); void MiniTerres(); void GrandeTerre();
	/** Place tenue au bout de la souris, survolee ; bulle a montrer ; page de fabrication. */
	int32 MainT = -1, SurvolT = -1, BulleO = -1, BulleBout = -1, BulleI = -1, OuvertVu = 0, OngFab = 0, RecSel = -1, ChampT = -1; bool BulleFaim = false, bFabSi = false, bBoutT = false, bSacVu = false; FVector2D BulleP = FVector2D::ZeroVector; FString TitreB, TexteB;
	/** Cartes : tout pres (un point par case, qui tourne sur elle-meme), le monde entier, et ce que l'on a vu. */
	UPROPERTY() TObjectPtr<UTexture2D> TexPres; UPROPERTY() TObjectPtr<UTexture2D> TexMonde; UPROPERTY() TObjectPtr<UTexture2D> TexVu; TSharedPtr<FMobaCarteMonde, ESPMode::ThreadSafe> Monde; TMap<int32, TPair<FIntPoint, uint64>> PresDe; TMap<FIntPoint, uint64> VusSous; float VuT = 0, ZoomT = 5.5f; FVector2D CarteO[2]; float CarteL[2] = { 1, 1 };
	void Segment(const FVector2D& P, const FVector2D& Q, float E, const FLinearColor& C);
	void DrawMessages();
	FString Delai(float T) const;

	UPROPERTY() TMap<FString, TObjectPtr<UTexture2D>> Texs;
	UPROPERTY() TMap<FString, TObjectPtr<UMaterialInstanceDynamic>> Teintes;
	UPROPERTY() TObjectPtr<UFont> UIFont;
	UPROPERTY() TObjectPtr<AMobaGameMode> G;
	UPROPERTY() TObjectPtr<AMobaPlayerController> PC;

	float S = 1, S0 = 1, SW = 1920, SH = 1080;     // echelle en cours, echelle de base, taille virtuelle
	float Al = 1;                          // opacite generale de ce qui est dessine
	float Fade = 1;                        // noir qui se leve au changement d'ecran
	FVector2D Souris = FVector2D(-1, -1);  // en pixels ; negative : rien ne reagit
	FVector2D Mouse = FVector2D(-1, -1), TestMouse = FVector2D(-1, -1);
	bool bEnJeu = false;
	TArray<FHit> Hits;
	TMap<uint32, float> Eases;
	TMap<int32, FSlateFontInfo> Fonts;
	FString HitLog;

	// Saisie et listes
	static constexpr int32 NbTextes = 33; int32 Champ = 0; FString Textes[NbTextes];              // 1 champion, 2 nom de page, 3 objet, 4 pseudo, 5 collection, 6 adresse, 8 nom de la partie, 10 port, 11 salon, 12 discussion en partie, 13 nom du monde, 14 graine ; compte : 15 identifiant, 16 pseudo, 17 et 18 mot de passe, 19 code de secours, 20 ami a ajouter, 21 message, 22 ami cherche, 23 dossier, 24 discussion du groupe, 25 note, 26 statut, 27 discussion de la selection, 28 a 30 changer de mot de passe, 32 effacer le compte
	struct FZone { FBox2D Box; int32 Id; float Max, Pas; }; TArray<FZone> Zones; TMap<int32, FVector2D> Defils; int32 Ascenseur = -1; float AscPrise = 0;

	// Reglages
	bool bSettings = false; int32 RegPage = 0, Attente = -1, Traine = -1, ListeO = -1; FVector4f ListeP; TMap<int32, FVector2D> Curseurs;
	bool bAskLeave = false, bAskDefaut = false;

	// Boutique
	int32 ShopSel = -1, ShopOng = 0, ShopClasse = 0, ShopSac = -1; uint32 ShopFiltres = 0; double ShopClick = 0; bool bShopWas = false;

	// Client
	bool bWasLoading = false; FVector2D Drift = FVector2D::ZeroVector; float EcranT = 0, ChoixT = 60; EMobaScreen Avant = EMobaScreen::Accueil;
	bool bVerrou = false, bRunes = false, bPages = false, bCopie = false, bFin = false, bMien = false; int32 Allie[4] = { -1, -1, -1, -1 }; float AllieT[4] = { 5, 9, 7, 11 }; TArray<int32> Banc; int32 Relances = 2; int32 NbAllies() const; bool AlliesPrets() const;
	int32 FiltreRole = -1, MenuSort = -1, Ong[3] = { 0, 0, 0 }, VoirHero = -1, AchatH = -1, AchatC = -1, FiltreH = -1, RuneVue = -1, FicheTip = 0, Vedette = 0; float VedetteT = 0;

};
