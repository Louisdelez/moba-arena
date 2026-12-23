#include "MobaCartes.h"
#include "MobaMods.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "Engine/World.h"
#include "Kismet/GameplayStatics.h"

namespace
{
	int32 GCarte = 0, GChoix = -1;
	TArray<FMobaCarte> Origine;
	TArray<FMobaCarte>& Liste();
}

const TArray<FMobaCarte>& Moba::Cartes() { return Liste(); }
TArray<FMobaCarte>& Moba::CartesM() { return Liste(); }
void Moba::RetientTailles() { Origine = Liste(); if (!Origine.IsValidIndex(GCarte)) { GCarte = 0; } if (!Origine.IsValidIndex(GChoix)) { GChoix = -1; } }
int32 Moba::CarteDeNom(const FString& N)
{
	const TArray<FMobaCarte>& L = Liste(); for (int32 i = 0; i < L.Num(); ++i) { if ((L[i].Cle && N.Equals(L[i].Cle, ESearchCase::IgnoreCase)) || (!L[i].bMod && N.Equals(L[i].Niveau, ESearchCase::IgnoreCase)) || N.Equals(L[i].Nom, ESearchCase::IgnoreCase)) { return i; } }
	return N.IsNumeric() && L.IsValidIndex(FCString::Atoi(*N)) ? FCString::Atoi(*N) : -1;
}
void Moba::OuvreCarte(const UObject* Ctx, int32 i)
{
	GChoix = Liste().IsValidIndex(i) ? i : 0; UGameplayStatics::OpenLevel(Ctx, FName(*(FString(TEXT("/Game/Moba/Maps/")) + Liste()[GChoix].Niveau)));
}
void Moba::RegleMonde(int32 N) { for (FMobaCarte& C : Liste()) { if (C.Regle == EMobaRegle::Terres) { C.Total = FMath::Clamp(N, 1, 50); } } }
void Moba::RegleTaille(int32 C, int32 N)
{
	TArray<FMobaCarte>& L = Liste(); if (Origine.Num() != L.Num()) { Origine = L; }
	for (int32 i = 0; i < L.Num(); ++i) { if ((C >= 0 && i != C) || L[i].Total > 0) { continue; } const FMobaCarte& O = Origine[i]; L[i].Equipe = N > 0 ? FMath::Clamp(N, 1, O.Equipe) : O.Equipe; L[i].Postes = O.Postes; L[i].Postes.SetNum(L[i].Equipe);
		if (O.Regle == EMobaRegle::Melee && !O.bMod) { static const TCHAR* Fm[5] = { TEXT("Duel · 1 contre 1"), TEXT("Une voie · 2 contre 2"), TEXT("Une voie · 3 contre 3"), TEXT("Une voie · 4 contre 4"), TEXT("Mêlée générale · 5 contre 5") }; L[i].Format = Fm[L[i].Equipe - 1]; } }
}
namespace
{
TArray<FMobaCarte>& Liste()
{
	static TArray<FMobaCarte> L;
	if (!L.Num())
	{
		L.Reserve(8 + MobaMods::MaxCartes); FMobaCarte B; B.Niveau = TEXT("BoisTordu"); B.Suffixe = TEXT(""); B.Nom = TEXT("Le Bois-sans-Aube"); B.Accueil = TEXT("Bienvenue au Bois-sans-Aube"); B.Format = TEXT("3 contre 3");
		B.Texte = TEXT("Deux voies, une jungle, deux autels, et une araignée géante au-dessus de la voie du haut."); B.Equipe = 3; B.Min = FVector2D(-7600, -4800); B.Max = FVector2D(7600, 4800); B.Postes = { 1, 0, 2 }; B.VueMin = FVector2D(-7420, -4310); B.VueMax = FVector2D(7420, 4040); B.BandeY = 224.f / 1024; B.BandeH = 576.f / 1024; B.CamMin = FVector2D(-7000, -4000); B.CamMax = FVector2D(7000, 3700); L.Add(B);
		FMobaCarte V; V.Niveau = TEXT("Val"); V.Suffixe = TEXT("Val"); V.Nom = TEXT("Le Val d’Orsombre"); V.Accueil = TEXT("Bienvenue au Val d’Orsombre"); V.Format = TEXT("5 contre 5");
		V.Texte = TEXT("Trois voies, deux jungles, une rivière. La Vouivre au sud, le Silure au nord : celui qui tient l’eau tient la vallée."); V.Equipe = 5; V.Min = FVector2D(-7800, -7800); V.Max = FVector2D(7800, 7800); V.Axe = FVector2D(0.7071, -0.7071); V.Postes = { 0, 2, 3, 1, 4 }; L.Add(V);
		FMobaCarte P; P.Niveau = TEXT("Pont"); P.Suffixe = TEXT("Pont"); P.Nom = TEXT("Le Pont de Givrenuit"); P.Accueil = TEXT("Bienvenue sur le Pont de Givrenuit"); P.Format = TEXT("Mêlée générale · 5 contre 5"); P.Regle = EMobaRegle::Melee;
		P.Texte = TEXT("Une seule voie, un pont gelé, le vide des deux côtés. En duel, chacun choisit son champion ; à plusieurs, ils sont tirés au sort."); P.Equipe = 5; P.Min = FVector2D(-7200, -7200); P.Max = FVector2D(7200, 7200); P.Axe = FVector2D(0.7071, -0.7071); P.Postes = { 3, 3, 3, 3, 3 };
		P.NiveauDepart = 3; P.OrDepart = 900; P.OrPlus = 2.6f; P.XPPlus = 5.f; P.PremiereVague = 25; L.Add(P);
		FMobaCarte C; C.Niveau = TEXT("Cratere"); C.Suffixe = TEXT("Cratere"); C.Nom = TEXT("Le Cratère de Verival"); C.Accueil = TEXT("Bienvenue au Cratère de Verival"); C.Format = TEXT("Domination"); C.Regle = EMobaRegle::Domination;
		C.Texte = TEXT("Cinq tours autour d’une étoile tombée. Tenez-en plus que l’adversaire : c’est son Nexus qui se vide."); C.Equipe = 5; C.Min = FVector2D(-7700, -7700); C.Max = FVector2D(7700, 7700); C.Postes = { 0, 3, 1, 2, 4 };
		C.NiveauDepart = 3; C.OrDepart = 850; C.OrPlus = 3.4f; C.XPPlus = 7.f; C.PremiereVague = 20; L.Add(C);
		FMobaCarte I; I.Niveau = TEXT("Ile"); I.Suffixe = TEXT("Ile"); I.Nom = TEXT("L’Île Recousue"); I.Accueil = TEXT("Choisissez où descendre"); I.Format = TEXT("Battle royale · 50 combattants"); I.Regle = EMobaRegle::Royale;
		I.Texte = TEXT("Seize morceaux du monde cousus ensemble, cinquante champions, une toile qui se referme. Fouillez, combattez, soyez le dernier debout."); I.Equipe = 1; I.Total = 50; I.Min = FVector2D(-24000, -24000); I.Max = FVector2D(24000, 24000); I.Postes = { 3 }; I.PremiereVague = 1e9f; L.Add(I);
		for (int32 i = 1; i < L.Num(); ++i) { L[i].VueMin = L[i].Min; L[i].VueMax = L[i].Max; L[i].CamMin = L[i].Min + FVector2D(700, 700); L[i].CamMax = L[i].Max - FVector2D(700, 900); }
		FMobaCarte T; T.Niveau = TEXT("Terres"); T.Suffixe = TEXT("Terres"); T.Nom = TEXT("Les Terres Décousues"); T.Accueil = TEXT("Le monde est décousu. Vivez-y."); T.Format = TEXT("Survie · seul ou à plusieurs"); T.Regle = EMobaRegle::Terres;
		T.Texte = TEXT("Un monde né d’une graine, jamais deux fois le même. Récoltez, bâtissez, cultivez, élevez, descendez dans les grottes, et tenez jusqu’au matin."); T.Equipe = 1; T.Total = 1; T.Min = FVector2D(-6400, -6400); T.Max = FVector2D(6400, 6400); T.VueMin = T.Min; T.VueMax = T.Max; T.CamMin = FVector2D(-1e7, -1e7); T.CamMax = FVector2D(1e7, 1e7); T.Postes = { 3 }; T.PremiereVague = 1e9f; T.bSansSbires = true; L.Add(T);
		FMobaCarte A = T; A.Cle = TEXT("jeu/lice"); A.Suffixe = TEXT("6"); A.Nom = TEXT("La Lice des Huit Fils"); A.Accueil = TEXT("Huit duos, huit fils. Un seul restera entier."); A.Format = TEXT("Arène · 8 duos"); A.Regle = EMobaRegle::Arene;
		A.Texte = TEXT("Huit duos, des combats courts à deux contre deux, et un marché entre chaque manche. Cousez-vous des broderies, forgez, choisissez vos reliques : chaque défaite use votre fil."); A.Equipe = 2; A.Total = 16; A.Postes = { 3, 3 }; A.Min = FVector2D(-6400, -6400); A.Max = FVector2D(6400, 6400); L.Add(A);
		FMobaCarte N = T; N.Cle = TEXT("jeu/nuee"); N.Suffixe = TEXT("7"); N.Nom = TEXT("La Nuée"); N.Accueil = TEXT("Tenez quinze minutes. Après, il viendra."); N.Format = TEXT("Nuée · 1 à 4 joueurs"); N.Regle = EMobaRegle::Nuee;
		N.Texte = TEXT("Des centaines de monstres, une poignée de champions, et des armes qui frappent toutes seules. Ramassez, montez de niveau, faites évoluer vos armes, puis affrontez ce qui mène la nuée."); N.Equipe = 1; N.Total = 1; N.Postes = { 3 }; N.Min = FVector2D(-6400, -6400); N.Max = FVector2D(6400, 6400); L.Add(N);
	}
	return L;
}
}
int32 Moba::CarteIci() { return GCarte; }
const FMobaCarte& Moba::Carte() { return Cartes()[GCarte]; }
void Moba::FixeCarte(const UWorld* W)
{
	const FString N = UGameplayStatics::GetCurrentLevelName(W, true); GCarte = 0; FString C; if (GChoix < 0 && FParse::Value(FCommandLine::Get(), TEXT("MobaChoix="), C)) { GChoix = CarteDeNom(C); }
	if (Cartes().IsValidIndex(GChoix) && N == Cartes()[GChoix].Niveau) { GCarte = GChoix; return; }
	for (int32 i = 0; i < Cartes().Num(); ++i) { if (N == Cartes()[i].Niveau) { GCarte = i; return; } }
}
void Moba::RegleNuee(int32 N) { for (FMobaCarte& C : CartesM()) { if (C.Regle == EMobaRegle::Nuee) { C.Equipe = C.Total = FMath::Clamp(N, 1, 4); C.Postes.Init(3, C.Equipe); } } }
const TCHAR* Moba::NomPoste(int32 P)
{
	static const TCHAR* N[5] = { TEXT("Voie du haut"), TEXT("Voie du bas"), TEXT("Jungle"), TEXT("Voie du milieu"), TEXT("Soutien") }; return N[FMath::Clamp(P, 0, 4)];
}
