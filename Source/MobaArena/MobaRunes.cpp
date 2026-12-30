#include "MobaRunes.h"
#include "MobaCentral.h"
#include "MobaEpreuve.h"
#include "MobaSurvie.h"
#include "MobaArena.h"
#include "MobaCartes.h"
#include "MobaCompagnons.h"
#include "MobaCreatures.h"
#include "MobaFx.h"
#include "MobaGameMode.h"
#include "MobaHero.h"
#include "MobaParticules.h"
#include "MobaWorld.h"
#include "Components/CapsuleComponent.h"
#include "Engine/World.h"
#include "Misc/ConfigCacheIni.h"
#include "TimerManager.h"

using Moba::Ix;
namespace
{
	const TCHAR* Sect = TEXT("MobaArena.Runes");
	FLinearColor Hex(uint32 V) { return FLinearColor(FColor((V >> 16) & 255, (V >> 8) & 255, V & 255)); }
}

// =====================================================================================
//  Sorts d'invocateur
// =====================================================================================
const TArray<FMobaInvo>& Moba::Invocateurs()
{
	static const TArray<FMobaInvo> L = {
		{ TEXT("Soin"), TEXT("Rend 80 à 318 PV et accélère de 30 % pendant 1 seconde, pour vous et l'allié proche le plus blessé."), 240, 0, 0 },
		{ TEXT("Saut éclair"), TEXT("Vous téléporte sur une courte distance vers le curseur."), 300, 425, 2 },
		{ TEXT("Célérité"), TEXT("Vitesse de déplacement +24 à 48 % pendant 10 secondes, et vous traversez les unités. Une élimination prolonge l'effet."), 240, 0, 0 },
		{ TEXT("Égide"), TEXT("Un bouclier de 100 à 460 PV pendant 2,5 secondes."), 180, 0, 0 },
		{ TEXT("Fatigue"), TEXT("Ralentit un champion ennemi de 40 % et réduit ses dégâts de 35 % pendant 3 secondes."), 240, 650, 1 },
		{ TEXT("Brûlure"), TEXT("Enflamme un champion ennemi : 70 à 410 dégâts bruts en 5 secondes et soins reçus réduits de 40 %."), 180, 600, 1 },
		{ TEXT("Délivrance"), TEXT("Retire les contrôles (sauf projections et suppressions) et raccourcit les suivants de 65 % pendant 3 secondes."), 240, 0, 0 },
		{ TEXT("Foudre sauvage"), TEXT("600 dégâts bruts à un monstre ou un sbire, et vous soigne. Avec un compagnon de jungle : 900 puis 1200, et ralentit un champion. Deux charges."), 15, 550, 1 },
		{ TEXT("Passage"), TEXT("En 4 secondes, vous amène près d'une tour, d'un sbire ou d'une balise de votre équipe, même visés sur la mini-carte. Plus rapide dès 10 minutes."), 300, 20000, 3 },
		{ TEXT("Clarté"), TEXT("Rend 50 % du mana, et 25 % à vos alliés proches."), 240, 0, 0 },
		{ TEXT("Boule de neige"), TEXT("Lance une boule de neige. Si elle touche, relancez le sort dans les 3 secondes pour bondir sur la cible."), 80, 1600, 2 },
		{ TEXT("Clairvoyance"), TEXT("Éclaire une zone n'importe où sur la carte pendant 6 secondes."), 60, 30000, 2 },
		{ TEXT("Garnison"), TEXT("Près d'une tour alliée : elle se répare et tire deux fois plus vite. Près d'une tour ennemie : ses dégâts baissent de 80 %. Dure 8 secondes."), 210, 0, 0 },
		{ TEXT("Résurrection"), TEXT("Une fois à terre : vous revenez aussitôt à la base, très rapide pendant 12 secondes et plus robuste pendant 2 minutes."), 540, 0, 0 },
		{ TEXT("Ralliement"), TEXT("Plante un étendard pendant 15 secondes : vos alliés proches gagnent de l'attaque et de la puissance."), 360, 0, 0 },
		{ TEXT("Promotion"), TEXT("Le sbire allié le plus proche devient un champion de sa vague : plus grand, plus fort, plus résistant."), 180, 0, 0 },
		{ TEXT("Sursaut"), TEXT("Pendant 12 secondes : vitesse d'attaque +35 % et puissance augmentée."), 180, 0, 0 },
		{ TEXT("Fortification"), TEXT("Toutes les tours alliées deviennent invulnérables pendant 7 secondes."), 300, 0, 0 },
		{ TEXT("Étouffement"), TEXT("Un champion ennemi ne peut plus lancer de sorts pendant 2,25 secondes."), 240, 600, 1 },
		{ TEXT("Retour arrière"), TEXT("Vous ramène là où vous étiez 4 secondes plus tôt."), 240, 0, 0 },
	};
	return L;
}

// =====================================================================================
//  Les cinq voies
// =====================================================================================
const TArray<FMobaVoie>& Moba::Voies() { return VoiesM(); }
TArray<FMobaVoie>& Moba::VoiesM()
{
	static TArray<FMobaVoie> L = [] { TArray<FMobaVoie> V0 = {
		{ TEXT("Acier"), TEXT("Attaques et combats longs"), Hex(0xE0B25A), {
			{ TEXT("Trois coups"), TEXT("Trois attaques de suite sur un champion infligent 40 à 160 dégâts en plus. Il subit ensuite 8 % de dégâts supplémentaires de votre part pendant 5 secondes. Recharge : 6 s.") },
			{ TEXT("Souffle de bataille"), TEXT("Marcher et attaquer vous charge. À pleine charge, une attaque rend 10 à 130 PV et accélère de 20 % pendant 1 seconde.") },
			{ TEXT("Pas du bretteur"), TEXT("Chaque coup sur un champion donne de la force pendant 5 secondes, jusqu'à 12 fois. Au maximum, vous récupérez 8 % des dégâts infligés (5 % à distance).") },
			{ TEXT("Trophée"), TEXT("Une élimination ou une assistance rend 5 % des PV manquants et 2,5 % des PV maximum, et donne 20 or.") },
			{ TEXT("Second élan"), TEXT("Blesser un champion rend du mana. Une élimination ou une assistance rend 15 % du mana maximum.") },
			{ TEXT("Soif de fer"), TEXT("Achever un ennemi rend 1 à 23 PV.") },
			{ TEXT("Légende : ardeur"), TEXT("Vitesse d'attaque +3 %, puis +1,5 % par légende gagnée en tuant sbires, monstres et champions (10 au maximum).") },
			{ TEXT("Légende : lignée"), TEXT("Vol de vie +0,45 % par légende (15 au maximum). À la quinzième : +85 PV.") },
			{ TEXT("Légende : hâte"), TEXT("Hâte +1,5 par légende (10 au maximum).") },
			{ TEXT("Coup final"), TEXT("Dégâts +8 % contre les champions sous 40 % de leurs PV.") },
			{ TEXT("Tueur de colosses"), TEXT("Dégâts +8 % contre les champions au-dessus de 60 % de leurs PV.") },
			{ TEXT("Dernier carré"), TEXT("Dégâts +5 à 11 % contre les champions quand vous êtes sous 60 % de vos PV.") },
			{ TEXT("Frénésie"), TEXT("Attaquer un champion accélère vos attaques de 6 % (4 % à distance) pendant 6 secondes, jusqu'à 6 fois. Au maximum, chaque attaque inflige 9 à 30 dégâts en plus.") } } },
		{ TEXT("Traque"), TEXT("Dégâts brusques et mobilité"), Hex(0xC8443C), {
			{ TEXT("Décharge"), TEXT("Toucher un champion trois fois en 3 secondes lui inflige 70 à 240 dégâts en plus. Recharge : 20 s.") },
			{ TEXT("Récolte d'âmes"), TEXT("Blesser un champion sous la moitié de ses PV lui arrache une âme : 30 dégâts, +11 par âme déjà prise. Recharge : 35 s, presque annulée par une élimination.") },
			{ TEXT("Volée de lames"), TEXT("Vos trois premières attaques contre un champion sont bien plus rapides (+140 %, +80 % à distance). Recharge : 10 s.") },
			{ TEXT("Coup en traître"), TEXT("Blesser un champion ralenti ou immobilisé inflige 10 à 45 dégâts bruts en plus. Recharge : 4 s.") },
			{ TEXT("Sang frais"), TEXT("Blesser un champion vous rend 16 à 40 PV. Recharge : 20 s.") },
			{ TEXT("Choc d'entrée"), TEXT("Après une charge, une téléportation ou une sortie d'invisibilité, votre prochain coup sur un champion inflige 20 à 80 dégâts bruts en plus. Recharge : 10 s.") },
			{ TEXT("Nuque qui frissonne"), TEXT("Une balise ennemie proche et cachée vous apparaît d'elle-même. Au niveau 11, elle est aussi abîmée. Recharge : 2 minutes.") },
			{ TEXT("Reliques de chasse"), TEXT("Chaque élimination ou assistance donne un trophée : vos balises se rechargent plus vite, jusqu'à 25 trophées.") },
			{ TEXT("Balise enracinée"), TEXT("Vos balises posées dans la moitié ennemie sont plus solides et durent 45 secondes de plus.") },
			{ TEXT("Chasse au trésor"), TEXT("Votre première élimination ou assistance sur chaque adversaire donne 50 or, puis 20 de plus à chaque nouveau.") },
			{ TEXT("Chasse sans repos"), TEXT("Hors combat, vitesse +5, puis +10 par adversaire différent éliminé.") },
			{ TEXT("Chasse suprême"), TEXT("Hâte +6 pour votre ultime, puis +7 par adversaire différent éliminé.") } } },
		{ TEXT("Arcane"), TEXT("Sorts renforcés et ressources"), Hex(0x6F7BEF), {
			{ TEXT("Esprit gardien"), TEXT("Un esprit accompagne vos coups : 10 à 50 dégâts en plus sur un champion, ou un bouclier de 30 à 100 PV sur l'allié que vous soignez ou protégez. Recharge : 3 s.") },
			{ TEXT("Comète"), TEXT("Un sort qui touche un champion fait tomber une comète à ses pieds : 30 à 130 dégâts s'il ne bouge pas. Recharge : 20 à 8 s.") },
			{ TEXT("Ruée d'orage"), TEXT("Retirer un quart des PV d'un champion en 2,5 secondes vous accélère de 45 % pendant 2,5 secondes (30 % à distance) et réduit les ralentissements. Recharge : 30 à 20 s.") },
			{ TEXT("Axiome"), TEXT("Votre ultime fait 12 % de dégâts, de soins et de boucliers en plus. Une élimination lui rend 7 % de sa recharge.") },
			{ TEXT("Courant de mana"), TEXT("Toucher un champion avec un sort augmente votre mana maximum de 25, jusqu'à 250, puis améliore sa régénération.") },
			{ TEXT("Manteau de brume"), TEXT("Lancer un sort d'invocateur vous accélère pendant 2 secondes, davantage s'il est long à recharger.") },
			{ TEXT("Dépassement"), TEXT("Hâte +5 au niveau 5, puis +5 au niveau 8. Au niveau 11, une élimination raccourcit les recharges en cours de 20 %.") },
			{ TEXT("Célérité des vents"), TEXT("Tous vos bonus de vitesse sont 7 % plus forts, et vitesse +1 %.") },
			{ TEXT("Sang-froid"), TEXT("Au-dessus de 70 % de vos PV, vous gagnez 3 à 30 de force selon le niveau.") },
			{ TEXT("Roussi"), TEXT("Vos sorts brûlent les champions : 20 à 40 dégâts en 1 seconde. Recharge : 10 s.") },
			{ TEXT("Enfant des bois"), TEXT("Dans la jungle, vitesse +10 et 13 à 30 de force.") },
			{ TEXT("Orage qui monte"), TEXT("Toutes les 5 minutes, vous gagnez de la force : 8, puis 24, puis 48, et ainsi de suite.") },
			{ TEXT("Toucher de braise"), TEXT("Vos sorts consument les champions pendant 4 secondes. Si vous entretenez le feu, il devient 75 % plus fort au bout de 3 secondes.") } } },
		{ TEXT("Granit"), TEXT("Résistance et contrôle"), Hex(0x58A86B), {
			{ TEXT("Poigne des anciens"), TEXT("En combat, toutes les 4 secondes, votre attaque sur un champion inflige 3,5 % de vos PV en plus, vous en rend 1,3 % et vous donne 5 PV pour le reste de la partie. Moins de la moitié à distance.") },
			{ TEXT("Riposte"), TEXT("Immobiliser un champion vous donne 35 d'armure et de résistance, plus 80 % de vos bonus, pendant 2,5 secondes, puis une onde blesse les ennemis proches. Recharge : 20 s.") },
			{ TEXT("Garde du corps"), TEXT("Quand vous ou un allié tout proche recevez un gros coup, un bouclier de 45 à 120 PV vous protège tous les deux et vous accélère. Recharge : 90 à 40 s.") },
			{ TEXT("Casse-tour"), TEXT("Rester 3 secondes près d'une tour ennemie charge un coup qui l'abîme fortement. Recharge : 45 s.") },
			{ TEXT("Fontaine de vie"), TEXT("Ralentir ou immobiliser un champion le marque : vos alliés qui le frappent se soignent.") },
			{ TEXT("Coup de pavois"), TEXT("Sous un bouclier, votre attaque sur un champion inflige 5 à 30 dégâts en plus, selon vos PV et la taille du bouclier. Recharge : 4 s.") },
			{ TEXT("Endurcissement"), TEXT("Après 12 minutes : armure et résistance +8, puis +3 %.") },
			{ TEXT("Souffle retrouvé"), TEXT("Blessé par un champion, vous récupérez 3 PV et 4 % de vos PV manquants en 10 secondes.") },
			{ TEXT("Os de pierre"), TEXT("Les trois prochains coups d'un champion font 30 à 60 dégâts de moins. Recharge : 55 s.") },
			{ TEXT("Grande croissance"), TEXT("Les sbires et monstres qui meurent près de vous augmentent vos PV maximum : +3 tous les 8. Dès 120 : +3,5 %.") },
			{ TEXT("Regain"), TEXT("Vos soins et boucliers, donnés ou reçus, sont 5 % plus forts, et 10 % de plus sur un champion sous 40 % de ses PV.") },
			{ TEXT("Pied ferme"), TEXT("Ténacité et résistance aux ralentissements +5 %, jusqu'à +20 % quand vos PV sont bas.") } } },
		{ TEXT("Astuce"), TEXT("Outils et règles détournées"), Hex(0x49C2B8), {
			{ TEXT("Givre"), TEXT("Immobiliser un champion fait partir trois rayons de gel : les ennemis touchés sont ralentis de 20 % et infligent 15 % de dégâts en moins à vos alliés pendant 3 secondes. Recharge : 25 s.") },
			{ TEXT("Grimoire ouvert"), TEXT("Dès 3 minutes, remplacez un sort d'invocateur par un autre, pour un seul usage. Recharge : 5 minutes, 25 secondes de moins par sort différent.") },
			{ TEXT("Premier coup payant"), TEXT("Entamer le combat contre un champion donne 10 or et +7 % de dégâts pendant 3 secondes ; la moitié de ces dégâts devient de l'or. Recharge : 25 à 15 s.") },
			{ TEXT("Pas de brume"), TEXT("Tant que Saut éclair se recharge, il devient Saut de brume : 2 secondes d'incantation, puis un saut. Recharge : 20 s.") },
			{ TEXT("Bottes offertes"), TEXT("Des bottes gratuites à 12 minutes, 45 secondes plus tôt par élimination. Elles vont 10 points plus vite.") },
			{ TEXT("Crédit"), TEXT("Chaque objet majeur vous rend 6 % de son prix.") },
			{ TEXT("Potions triples"), TEXT("Niveau 3 : 40 or. Niveau 6 : 40 de force pendant 1 minute. Niveau 9 : un point de sort de plus.") },
			{ TEXT("Tonique du temps"), TEXT("Vos potions rendent aussitôt 30 % de leur effet et donnent +5 % de vitesse.") },
			{ TEXT("Biscuits"), TEXT("Un biscuit offert à 2, 4 et 6 minutes. Chacun donne aussi 30 PV pour le reste de la partie.") },
			{ TEXT("Savoir des astres"), TEXT("Hâte +18 pour les sorts d'invocateur et +10 pour les objets.") },
			{ TEXT("Pas de chasse"), TEXT("Vitesse +7,5 % quand un champion ennemi proche est ralenti ou immobilisé ; +15 % si c'est par vous.") },
			{ TEXT("Touche-à-tout"), TEXT("Chaque statistique différente donnée par vos objets donne 1 de hâte. Avec cinq, 10 de force ; avec dix, 25.") } } },
	}; V0.Reserve(NbVoies); return V0; }();
	return L;
}

const FMobaFragment& Moba::Fragment(int32 Rang, int32 Case)
{
	static const FMobaFragment F[3][3] = {
		{ { TEXT("+9 force adaptative"), 0 }, { TEXT("+10 % vitesse d'attaque"), 1 }, { TEXT("+8 hâte"), 2 } },
		{ { TEXT("+9 force adaptative"), 0 }, { TEXT("+2,5 % vitesse de déplacement"), 3 }, { TEXT("+10 à 180 PV selon le niveau"), 4 } },
		{ { TEXT("+65 PV"), 5 }, { TEXT("+15 % ténacité et résistance aux ralentissements"), 6 }, { TEXT("+10 à 180 PV selon le niveau"), 4 } } };
	return F[FMath::Clamp(Rang, 0, 2)][FMath::Clamp(Case, 0, 2)];
}

// =====================================================================================
//  Pages
// =====================================================================================
void FMobaPage::Remplit(bool (&M)[Moba::NbRunes]) const
{
	for (bool& b : M) { b = false; } for (int32 K : R1) { M[Ix(V1, K)] = true; } for (int32 K : R2) { M[Ix(V2, K)] = true; }
}
void FMobaPage::Voie(bool bSecond, int32 V)
{
	if (bSecond) { if (V == V1 || V == V2) { return; } V2 = V; R2[0] = 3; R2[1] = 6; return; }
	if (V == V1) { return; }
	if (V == V2) { V2 = V1; R2[0] = 3; R2[1] = 6; } V1 = V; for (int32 i = 0; i < 4; ++i) { R1[i] = i * 3; }
}
void FMobaPage::Prend(bool bSecond, int32 K)
{
	if (!bSecond) { R1[Moba::RangRune(K)] = K; return; }
	if (Moba::Majeure(K) || R2[0] == K || R2[1] == K) { return; }
	// Deux runes de rangs differents : la nouvelle remplace celle de son rang, sinon la plus ancienne.
	if (R2[1] / 3 == K / 3) { R2[1] = K; } else if (R2[0] / 3 == K / 3) { R2[0] = R2[1]; R2[1] = K; } else { R2[0] = R2[1]; R2[1] = K; }
}
FString FMobaPage::Ecrit() const
{
	return FString::Printf(TEXT("%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d|%s"), V1, V2, R1[0], R1[1], R1[2], R1[3], R2[0], R2[1], F[0], F[1], F[2], *Nom.Replace(TEXT("|"), TEXT(" ")));
}
bool FMobaPage::Lit(const FString& S)
{
	FString A, B; if (!S.Split(TEXT("|"), &A, &B)) { return false; }
	TArray<FString> P; A.ParseIntoArray(P, TEXT(",")); if (P.Num() != 11) { return false; }
	int32 N[11]; for (int32 i = 0; i < 11; ++i) { N[i] = FCString::Atoi(*P[i]); }
	FMobaPage Q; Q.Nom = B; Q.V1 = N[0]; Q.V2 = N[1]; for (int32 i = 0; i < 4; ++i) { Q.R1[i] = N[2 + i]; } Q.R2[0] = N[6]; Q.R2[1] = N[7]; for (int32 i = 0; i < 3; ++i) { Q.F[i] = N[8 + i]; }
	const int32 NV = Moba::Voies().Num(); bool b = Q.V1 >= 0 && Q.V1 < NV && Q.V2 >= 0 && Q.V2 < NV && Q.V1 != Q.V2 && Q.R2[0] / 3 != Q.R2[1] / 3;
	for (int32 i = 0; i < 4; ++i) { b = b && Q.R1[i] >= 0 && Q.R1[i] < 13 && Moba::RangRune(Q.R1[i]) == i && Moba::Voies()[Q.V1].R[Q.R1[i]].Nom; }
	for (int32 K : Q.R2) { b &= K >= 3 && K < 12; } for (int32 K : Q.F) { b &= K >= 0 && K < 3; }
	if (b) { *this = Q; } return b;
}

/** Brutes : pages dont une voie manque (son mod est eteint) ; elles reviendront avec lui. */
namespace { TArray<FMobaPage> Pages; TArray<FString> Brutes; int32 PageA = 0; bool bPages = false; }
TArray<FMobaPage>& MobaPages::Toutes()
{
	if (!bPages)
	{
		bPages = true; Pages.Add(Conseil(0)); if (Moba::Essai()) { return Pages; } int32 N = 0; GConfig->GetInt(Sect, TEXT("Nombre"), N, GGameUserSettingsIni);
		for (int32 i = 1; i <= FMath::Min(N, 24); ++i) { FString S; FMobaPage P; if (GConfig->GetString(Sect, *FString::Printf(TEXT("Page%d"), i), S, GGameUserSettingsIni)) { if (Pages.Num() < 13 && P.Lit(S)) { Pages.Add(P); } else if (!S.IsEmpty()) { Brutes.Add(S); } } }
		GConfig->GetInt(Sect, TEXT("Active"), PageA, GGameUserSettingsIni); PageA = FMath::Clamp(PageA, 0, Pages.Num() - 1);
	}
	return Pages;
}
int32& MobaPages::Active() { Toutes(); return PageA; }
void MobaPages::Pose(const TArray<FString>& L, int32 Choisie)
{
	bPages = true; Pages.Reset(); Brutes.Reset(); Pages.Add(Conseil(0)); for (const FString& S : L) { FMobaPage P; if (Pages.Num() < 13 && P.Lit(S)) { Pages.Add(P); } } PageA = FMath::Clamp(Choisie, 0, Pages.Num() - 1);
}
void MobaPages::Sauve()
{
	if (UMobaCentral* C = UMobaCentral::Moi()) { C->GardePrefs(); return; } if (Moba::Essai()) { return; }
	TArray<FMobaPage>& L = Toutes(); GConfig->SetInt(Sect, TEXT("Nombre"), L.Num() - 1 + Brutes.Num(), GGameUserSettingsIni); GConfig->SetInt(Sect, TEXT("Active"), PageA, GGameUserSettingsIni);
	for (int32 i = 1; i < L.Num(); ++i) { GConfig->SetString(Sect, *FString::Printf(TEXT("Page%d"), i), *L[i].Ecrit(), GGameUserSettingsIni); }
	for (int32 i = 0; i < Brutes.Num(); ++i) { GConfig->SetString(Sect, *FString::Printf(TEXT("Page%d"), L.Num() + i), *Brutes[i], GGameUserSettingsIni); }
	GConfig->Flush(false, GGameUserSettingsIni);
}
void MobaPages::Relis() { if (UMobaCentral::Moi()) { TArray<FString> L; for (int32 i = 1; i < Toutes().Num(); ++i) { L.Add(Toutes()[i].Ecrit()); } Pose(L, PageA); } else if (!Moba::Essai()) { bPages = false; Pages.Reset(); Brutes.Reset(); } }
/** Les champions 30 a 89 suivent les conseils de celui des trente premiers qui joue le plus comme eux. */
namespace { int32 Pareil(int32 H) { static const int32 T[60] = { 2, 9, 11, 11, 16, 28, 2, 2, 11, 6, 28, 28, 19, 1, 18, 20, 21, 20, 19, 18, 1, 14, 4, 14, 4, 4, 14, 28, 4, 10, 22, 0, 22, 15, 15, 26, 0, 0, 24, 23, 15, 25, 3, 3, 24, 3, 25, 26, 3, 25, 9, 5, 25, 5, 29, 29, 12, 12, 5, 25 }; if (Moba::Heroes().IsValidIndex(H) && Moba::Heroes()[H].Modele >= 0) { H = Moba::Heroes()[H].Modele; } return H < 30 ? FMath::Max(0, H) : T[FMath::Min(H - 30, 59)]; } }
FMobaPage MobaPages::Conseil(int32 Hero)
{
	static const int32 T[30][11] = {
		{ 0, 3, 2, 3, 8, 11, 8, 9, 0, 0, 2 }, { 0, 4, 1, 4, 6, 9, 8, 10, 1, 0, 2 }, { 2, 4, 1, 4, 6, 9, 8, 9, 0, 0, 2 }, { 3, 4, 1, 4, 7, 11, 3, 9, 2, 2, 1 }, { 1, 0, 0, 5, 7, 10, 3, 9, 0, 0, 2 }, { 2, 3, 0, 4, 6, 9, 4, 10, 2, 0, 2 },
		{ 1, 2, 0, 4, 7, 11, 4, 6, 0, 0, 2 }, { 2, 4, 1, 4, 6, 11, 8, 9, 0, 0, 2 }, { 2, 4, 12, 4, 6, 9, 8, 9, 0, 0, 2 }, { 2, 1, 12, 4, 6, 11, 4, 11, 2, 0, 2 }, { 0, 2, 0, 4, 8, 9, 6, 11, 0, 0, 2 }, { 2, 1, 0, 4, 6, 9, 4, 11, 0, 0, 2 },
		{ 3, 4, 1, 5, 8, 11, 3, 9, 2, 2, 0 }, { 1, 2, 1, 5, 7, 10, 6, 10, 0, 0, 2 }, { 1, 2, 0, 5, 7, 11, 6, 9, 0, 0, 2 }, { 0, 3, 12, 3, 6, 11, 7, 9, 1, 0, 2 }, { 0, 2, 12, 4, 6, 10, 6, 9, 1, 0, 2 }, { 2, 4, 0, 4, 6, 9, 8, 9, 0, 0, 2 },
		{ 0, 1, 12, 3, 6, 9, 4, 9, 1, 0, 2 }, { 0, 2, 0, 3, 6, 11, 8, 11, 1, 0, 2 }, { 0, 4, 1, 4, 7, 9, 8, 10, 1, 0, 2 }, { 1, 0, 2, 3, 7, 9, 4, 6, 1, 0, 2 }, { 0, 3, 2, 3, 8, 11, 6, 9, 0, 0, 2 }, { 0, 3, 2, 3, 6, 11, 7, 9, 1, 0, 2 },
		{ 0, 3, 2, 3, 8, 11, 8, 9, 2, 0, 2 }, { 3, 4, 2, 4, 8, 11, 8, 9, 2, 2, 0 }, { 3, 2, 0, 3, 7, 9, 5, 7, 2, 2, 1 }, { 1, 0, 0, 4, 7, 10, 3, 9, 0, 0, 2 }, { 1, 2, 0, 4, 7, 11, 4, 6, 0, 0, 2 }, { 2, 3, 0, 5, 7, 9, 4, 10, 2, 1, 2 } };
	Hero = FMath::Clamp(Hero, 0, Moba::Heroes().Num() - 1);
	const int32* N = T[Pareil(Hero)]; FMobaPage P; P.Nom = FString::Printf(TEXT("Conseillée : %s"), *Moba::Heroes()[Hero].Name);
	P.V1 = N[0]; P.V2 = N[1]; for (int32 i = 0; i < 4; ++i) { P.R1[i] = N[2 + i]; } P.R2[0] = N[6]; P.R2[1] = N[7]; for (int32 i = 0; i < 3; ++i) { P.F[i] = N[8 + i]; }
	return P;
}
void MobaPages::SortsConseil(int32 Hero, bool bJungle, int32 Out[2])
{
	static const int32 T[30] = { 5, 0, 5, 4, 5, 0,  5, 8, 8, 5, 0, 5,  4, 5, 5, 8, 8, 4,  0, 0, 0, 0, 2, 5,  2, 4, 8, 5, 5, 4 };
	Out[0] = bJungle ? Invo::Foudre : T[Pareil(Hero)]; Out[1] = Hero == 22 && !bJungle ? Invo::Eclair : Invo::Eclair;
}
FMobaPage MobaPages::Pour(int32 Hero) { return Active() == 0 ? Conseil(Hero) : Toutes()[Active()]; }

// =====================================================================================
//  Effets en jeu
// =====================================================================================
void AMobaHero::Equipe(const FMobaPage& P, int32 I0, int32 I1)
{
	Page = P; P.Remplit(Runes); bRunes = true; Invo[0] = InvoBase[0] = I0; Invo[1] = InvoBase[1] = I1;
	RecomputeStats(); HP = Stats.HP; Mana = Stats.Mana;
}
/** Le champion profite-t-il plus de la puissance que de l'attaque ? */
bool AMobaHero::Magique() const
{
	const float AP = Bonus.AP, AD = Bonus.AD * 1.67f; return FMath::Abs(AP - AD) < 1 ? Def().Abilities[0].bMagic : AP > AD;
}
bool AMobaHero::DansLaJungle() const { return FMath::Abs(GetActorLocation().X) < 4300 && FMath::Abs(FeetZ() - 120.f) < 45.f; }
int32 AMobaHero::RunePrete(int32 V, int32 K, float CD) { if (!A(V, K) || RCd[Ix(V, K)] > 0) { return 0; } RCd[Ix(V, K)] = CD; return 1; }

void AMobaHero::StatsRunes(FMobaStats& S) const
{
	if (!bRunes) { return; }
	const AMobaGameMode* G = GM(); const float T = G ? G->MatchTime : 0, L = (Level - 1) / 17.f; float F = 0;
	auto N = [this](int32 V, int32 K) { return RN[Ix(V, K)]; };
	for (int32 r = 0; r < 3; ++r)
	{
		switch (Moba::Fragment(r, Page.F[r]).Image) { case 0: F += 9; break; case 1: S.AS += 0.10f; break; case 2: S.Hate += 8; break; case 3: S.MSPct += 0.025f; break; case 4: S.HP += 10 * Level; break; case 5: S.HP += 65; break; default: S.Tenacity += 0.15f; S.ResRal += 0.15f; break; }
	}
	const float Leg = FMath::FloorToFloat(Legende / 100.f), Leg10 = FMath::Min(10.f, Leg), Leg15 = FMath::Min(15.f, Leg);
	if (A(0, 2)) { F += N(0, 2) * FMath::Lerp(1.8f, 4.f, L); } if (A(0, 12)) { S.AS += N(0, 12) * (Def().bRanged ? 0.04f : 0.06f); }
	if (A(0, 6)) { S.AS += 0.03f + 0.015f * Leg10; } if (A(0, 7)) { S.LifeSteal += 0.0045f * Leg15; if (Leg15 >= 15) { S.HP += 85; } } if (A(0, 8)) { S.Hate += 1.5f * Leg10; }
	if (A(2, 4)) { S.Mana += 25 * N(2, 4); } if (A(2, 6)) { S.Hate += (Level >= 5 ? 5.f : 0.f) + (Level >= 8 ? 5.f : 0.f); }
	if (A(2, 7)) { S.MSPct = S.MSPct * 1.07f + 0.01f; }
	if (A(2, 8) && HP > Stats.HP * 0.7f) { F += FMath::Lerp(3.f, 30.f, L); } if (A(2, 10) && DansLaJungle()) { F += FMath::Lerp(13.f, 30.f, L); S.MS += 10; }
	if (A(2, 11)) { const int32 K = (int32)(T / 300); F += 4.f * K * (K + 1); }
	if (A(3, 0)) { S.HP += (Def().bRanged ? 2 : 5) * N(3, 0); }
	if (A(3, 1) && ContreT > 0) { S.Armor += FMath::Min(70.f + 5 * Level, 35 + S.Armor * 0.8f); S.MR += FMath::Min(70.f + 5 * Level, 35 + S.MR * 0.8f); }
	if (A(3, 6) && T > 720) { S.Armor = S.Armor + 8 + (S.Armor + Nu.Armor) * 0.03f; S.MR = S.MR + 8 + (S.MR + Nu.MR) * 0.03f; }
	if (A(3, 9)) { S.HP += 3 * FMath::FloorToFloat(N(3, 9) / 8); if (N(3, 9) >= 120) { S.HP += (S.HP + Nu.HP) * 0.035f; } }
	if (A(3, 11)) { const float V = FMath::GetMappedRangeValueClamped(FVector2f(0.3f, 1.f), FVector2f(0.20f, 0.05f), HP / FMath::Max(1.f, Stats.HP)); S.Tenacity += V; S.ResRal += V; }
	if (A(4, 4) && N(4, 4) > 0) { S.MS += 10; } if (A(4, 6) && TonicT > 0) { F += 40; } if (A(4, 8)) { S.HP += 30 * N(4, 8); }
	if (A(4, 11))
	{
		FMobaStats B; for (int32 I : Items) { B.Plus(Moba::Items()[I].Bonus); }
		int32 K = 0; for (float X : { B.HP, B.HPRegen, B.Mana, B.ManaRegen, B.AD, B.AP, B.Armor, B.MR, B.AS, B.MS + B.MSPct, B.LifeSteal, B.Omni, B.Hate, B.Tenacity, B.Crit, B.Letalite, B.PenArm, B.PenMag, B.PenMagPct, B.SoinP }) { K += X > 0; }
		S.Hate += K; F += K >= 10 ? 25 : (K >= 5 ? 10 : 0);
	}
	for (int32 v = 5; v < Moba::Voies().Num(); ++v) { for (int32 k = 0; k < Moba::RunesParVoie; ++k) { if (A(v, k)) { S.Plus(Moba::Voies()[v].R[k].Bonus); } } }      // runes de mods
	if (Magique()) { S.AP += F; } else { S.AD += F * 0.6f; }
}

/** Hate propre a l'ultime (runes et objets). */
float AMobaHero::HateUltime() const
{
	float H = A(1, 11) ? 6 + 7 * RN[Ix(1, 11)] : 0; if (Ef(EEff::Malveillance)) { H += 20; } if (Ef(EEff::Surtension)) { H += 30; } return H;
}

float AMobaHero::BonusMS() const
{
	float B = 0; const float Now = GetWorld()->GetTimeSeconds();
	if (A(1, 10) && Now - LastCombatTime > 4) { B += (5 + 10 * RN[Ix(1, 10)]) / 340.f; }
	if (A(4, 7) && PotionT > 0) { B += 0.05f; }
	if (A(4, 10))
	{
		if (const AMobaGameMode* G = GM())
		{
			float V = 0; for (const AMobaHero* H : G->Heroes) { if (H && !H->bDead && H->Team != Team && H->bVisibleToEnemy && (H->SlowT > 0 || H->Entrave()) && FVector::DistSquared2D(H->GetActorLocation(), GetActorLocation()) < 1e6f) { V = FMath::Max(V, H->Marque(this, 905) > 0 ? 0.15f : 0.075f); } } B += V;
		}
	}
	B += ObjetsMS() + PassifMS(); if (A(2, 7)) { B = B * 1.07f + (BuffMST > 0 ? BuffMS * 0.07f : 0.f); }      // Celerite des vents : tous les bonus, passagers compris
	return B;
}
float AMobaHero::BonusAS() const { return (A(1, 2) && LamesT > 0 && RN[Ix(1, 2)] > 0 ? (Def().bRanged ? 0.8f : 1.4f) : 0.f) + PassifAS(); }

/** Multiplicateur des degats infliges : runes. */
float AMobaHero::RunesFacteur(const AMobaUnit* T, const FMobaHit& H) const
{
	float F = 1; if (!bRunes) { return F; }
	if (T->IsHero())
	{
		const float P = T->HP / FMath::Max(1.f, T->Stats.HP), Moi = HP / FMath::Max(1.f, Stats.HP);
		if (A(0, 0) && ExposeT > 0 && Expose.Get() == T) { F += 0.08f; } if (A(0, 9) && P < 0.4f) { F += 0.08f; } if (A(0, 10) && P > 0.6f) { F += 0.08f; }
		if (A(0, 11) && Moi < 0.6f) { F += FMath::GetMappedRangeValueClamped(FVector2f(0.3f, 0.6f), FVector2f(0.11f, 0.05f), Moi); } if (A(4, 2) && FrappeT > 0) { F += 0.07f; }
	}
	if (A(2, 3) && H.Sort == 3) { F += 0.12f; }
	return F;
}

/** Soins et boucliers donnes a cette cible. */
float AMobaHero::FacteurSoin(const AMobaUnit* T) const
{
	float F = 1 + Stats.SoinP; const bool bBas = T && T->HP < T->Stats.HP * 0.4f; if (A(3, 10)) { F += bBas ? 0.15f : 0.05f; }
	if (const AMobaHero* H = Cast<AMobaHero>(T)) { if (H != this && H->A(3, 10)) { F += bBas ? 0.15f : 0.05f; } if (const float* P = H->Ef(EEff::SoinRecu)) { F += P[0] / 100; } }
	return F;
}

/** Degats recus d'un champion, avant bouclier : runes. */
float AMobaHero::RunesReduit(float Dmg, const AMobaUnit* Source, const FMobaHit& H)
{
	if (!A(3, 8) || !Source || !Source->IsHero() || H.bRune) { return Dmg; }
	if (RCd[Ix(3, 8)] <= 0) { RCd[Ix(3, 8)] = 55; RN[Ix(3, 8)] = 3; OsT = 1.5f; }
	if (RN[Ix(3, 8)] <= 0 || OsT <= 0) { return Dmg; }
	RN[Ix(3, 8)] -= 1; return FMath::Max(Dmg * 0.25f, Dmg - Par(30, 60));
}

void AMobaHero::FrappeRune(AMobaUnit* T, float D, bool bVrai)
{
	if (!T || T->bDead || D <= 0) { return; }
	FMobaHit R; R.Damage = D; R.bMagic = Magique(); R.bTrue = bVrai; R.bRune = true; R.bAbility = !T->IsStructure(); T->TakeHit(this, R);
}
/** Degats d'un effet d'objet ou de champion, sans en declencher d'autres. */
void AMobaHero::FrappePlus(AMobaUnit* T, float D, bool bMagie, bool bVrai)
{
	if (!T || T->bDead || D <= 0) { return; }
	FMobaHit R; R.Damage = D; R.bMagic = bMagie; R.bTrue = bVrai; R.bRune = true; R.bAbility = !T->IsStructure(); T->TakeHit(this, R);
}

/** Un coup de ce champion vient de porter : runes. */
void AMobaHero::RunesCoup(AMobaUnit* T, float Total, const FMobaHit& H)
{
	if (!bRunes) { return; }
	const float Now = GetWorld()->GetTimeSeconds(); const bool bH = T->IsHero(), bAtk = H.bAttaque;
	const FVector P = T->GetActorLocation(); const FLinearColor C = Moba::Voies()[Page.V1].C;
	auto Eclat = [&](float Z) { MobaFlux::Impact(this, 0, P + FVector(0, 0, 30), FVector(0, 0, 1), C, Z); };
	if (bAtk && A(0, 1)) { if (Souffle >= 100) { Souffle = 0; Heal(Par(10, 130) * (T->Kind == EMobaKind::Minion ? 0.15f : 1.f)); Accelere(0.20f, 1.f); } else { Souffle = FMath::Min(100.f, Souffle + 7); } }
	if (bAtk && T->Kind == EMobaKind::Turret && A(3, 3) && RN[Ix(3, 3)] >= 3 && RunePrete(3, 3, 45)) { RN[Ix(3, 3)] = 0; FrappeRune(T, 100 + 0.35f * Stats.HP); Eclat(1.6f); return; }
	if (!bH) { return; }
	if (H.Fige() || H.SlowDur > 0) { T->Marquer(this, 905, 3); }

	// Serie de coups sur le meme champion
	if (Serie.Get() != T || Now - SerieT > 3.f) { Serie = T; SerieN = 0; }
	if (Now - SerieT > 0.12f || SerieN == 0) { if (bAtk || !A(0, 0)) { ++SerieN; SerieT = Now; } }
	if (SerieN >= 3)
	{
		if (A(0, 0) && RunePrete(0, 0, 6)) { SerieN = 0; Expose = T; ExposeT = 5; FrappeRune(T, Par(40, 160)); Eclat(1.1f); }
		else if (A(1, 0) && RunePrete(1, 0, 20)) { SerieN = 0; MobaFlux::Foudre(this, P + FVector(0, 0, 420), P, C); FrappeRune(T, Par(70, 240) + 0.1f * Bonus.AD + 0.05f * Stats.AP); }
	}
	if (A(0, 2)) { float& N = RN[Ix(0, 2)]; if (N >= 12) { Heal(Total * (Def().bRanged ? 0.05f : 0.08f), false); } else { N = FMath::Min(12.f, N + (bAtk && Def().bRanged ? 1 : 2)); bStats = true; } BretteurT = 5; }
	if (A(0, 12) && bAtk) { float& N = RN[Ix(0, 12)]; if (N >= 6) { FrappeRune(T, Par(9, 30) * (Def().bRanged ? 0.8f : 1.f) * (1 + Bonus.AS * 0.5f)); } else { ++N; bStats = true; } FrenesieT = 6; }
	if (T->HP < T->Stats.HP * 0.5f && RunePrete(1, 1, 35)) { const float N = RN[Ix(1, 1)]++; Eclat(1.2f); FrappeRune(T, 30 + 11 * N + 0.1f * Bonus.AD + 0.05f * Stats.AP); }
	if (RunePrete(2, 0, 3)) { FrappeRune(T, Par(10, 50) + 0.1f * Bonus.AD + 0.05f * Stats.AP); }
	if (!bAtk && RunePrete(2, 1, Par(20, 8)))
	{
		AMobaFx::Ring(this, P, 150, C, 0.6f); TWeakObjectPtr<AMobaHero> Moi(this); FTimerHandle Tm; const float D = Par(30, 130) + 0.05f * Stats.AP + 0.1f * Bonus.AD;
		GetWorldTimerManager().SetTimer(Tm, [Moi, P, D, C]()
		{
			AMobaHero* Me = Moi.Get(); AMobaGameMode* G = Me ? Me->GM() : nullptr; if (!G || !G->IsPlaying()) { return; }
			MobaFlux::Impact(Me, 0, P, FVector(0, 0, 1), C, 1.5f); for (AMobaUnit* U : G->EnemiesInRadius(Me->Team, P, 130)) { if (U->IsHero()) { Me->FrappeRune(U, D); } }
		}, 0.6f, false);
	}
	if (A(2, 2)) { if (T->Marquer(this, 906, 2.5f, Total) >= T->Stats.HP * 0.25f && RunePrete(2, 2, Par(30, 20))) { T->Demarquer(this, 906); Accelere(Def().bRanged ? 0.30f : 0.45f, 2.5f); FMobaStats B; B.ResRal = 0.5f; Donne(906, B, 2.5f); Eclat(1.2f); } }
	if (!bAtk && A(2, 12))
	{
		const bool bAttise = T->Marque(this, 907) > 0 && Now - T->Marque(this, 908) > 3; if (T->Marque(this, 907) <= 0) { T->Demarquer(this, 908); T->Marquer(this, 908, 12, Now); } else { T->Marquer(this, 908, 12, 0); }
		T->Marquer(this, 907, 4); T->BruleId(this, 907, (Par(14, 56) + 0.08f * Stats.AP + 0.1f * Bonus.AD) * (bAttise ? 1.75f : 1.f) * (H.bZone ? 0.6f : 1.f), 4, false);
	}
	if (bAtk && Now - CombatT0 >= 4 && RunePrete(3, 0, 4)) { const float K = Def().bRanged ? 0.4f : 1.f; FrappeRune(T, Stats.HP * 0.035f * K); Heal(Stats.HP * 0.013f * K); RN[Ix(3, 0)]++; bStats = true; Eclat(1.f); }
	if (A(4, 2)) { if (FrappeT > 0) { GainGold(Total * 0.07f * (Def().bRanged ? 0.35f : 0.5f)); } else if (Now - DernierRecu > 3 && RunePrete(4, 2, Par(25, 15))) { FrappeT = 3; GainGold(10, true); } }

	if (RunePrete(0, 4, 1)) { Mana = FMath::Min(Stats.Mana, Mana + (Def().bRanged ? 4.8f : 6.f) + Stats.Mana * 0.005f); }
	if ((T->Entrave() || T->SlowT > 0) && RunePrete(1, 3, 4)) { FrappeRune(T, Par(10, 45), true); }
	if (RunePrete(1, 4, 20)) { Heal(Par(16, 40) + 0.1f * Bonus.AD + 0.05f * Stats.AP); }
	if (ElanRuneT > 0 && RunePrete(1, 5, 10)) { ElanRuneT = 0; FrappeRune(T, Par(20, 80), true); }
	if (!bAtk && RN[Ix(2, 4)] < 10 && RunePrete(2, 4, 15)) { RN[Ix(2, 4)]++; bStats = true; }
	if (!bAtk && RunePrete(2, 9, 10)) { T->Brule(this, Par(20, 40), 1, false); }
	if (bAtk && Shield > 0 && RunePrete(3, 5, 4)) { FrappeRune(T, Par(5, 30) + 0.015f * Bonus.HP + 0.085f * Shield); }

	// Source de vie : l'allie qui frappe la cible marquee se soigne.
	for (AMobaHero* Q : GM()->Heroes) { if (Q && Q != this && Q->Team == Team && Q->A(3, 4) && T->Marque(Q, 909) > 0) { Heal(Q->Par(8, 22) + 0.01f * Q->Stats.HP); T->Demarquer(Q, 909); } }
	const bool bFige = H.Fige();
	if ((bFige || H.SlowDur > 0) && A(3, 4)) { T->Marquer(this, 909, 4); }
	if (bFige && RunePrete(3, 1, 20)) { ContreT = 2.5f; bStats = true; }
	if (bFige && RunePrete(4, 0, 25))
	{
		const FLinearColor Gel(0.45f, 0.85f, 1); const FVector D0 = (P - GetActorLocation()).GetSafeNormal2D();
		for (int32 r = -1; r <= 1; ++r)
		{
			const FVector D = D0.RotateAngleAxis(r * 55.f, FVector::UpVector);
			for (int32 k = 1; k < 7; ++k) { MobaFlux::Impact(this, 6, FVector(P.X, P.Y, 0) + D * k * 65.f + FVector(0, 0, Moba::FloorZ(this, P + D * k * 65.f) + 25), D, Gel, 0.7f); }
			for (AMobaUnit* U : GM()->EnemiesInRadius(Team, P + D * 210, 230)) { if (U->IsStructure()) { continue; } U->Ralentit(0.20f + 0.0005f * Stats.AP, 3); U->FaibleT = 3; U->Faible = 0.15f; }
		}
	}
}

/** Ce champion vient d'etre blesse : runes. */
void AMobaHero::RunesRecu(AMobaUnit* Source, float Total, const FMobaHit& H)
{
	if (!Source || !Source->IsHero()) { return; }
	DernierRecu = GetWorld()->GetTimeSeconds();
	if (A(3, 7)) { RepriseT = 10; Reprise = 0.3f + (Stats.HP - HP) * 0.004f; }
	if ((Total < Stats.HP * 0.07f && HP > Stats.HP * 0.3f) || HP <= 0) { return; }
	for (AMobaHero* Q : GM()->Heroes)
	{
		if (!Q || Q->bDead || Q->Team != Team || FVector::Dist2D(Q->GetActorLocation(), GetActorLocation()) > 500 || !Q->RunePrete(3, 2, Q->Par(90, 40))) { continue; }
		const float B = Q->Par(45, 120) + 0.125f * Q->Stats.AP + 0.08f * Q->Bonus.HP; Q->AddShield(B, 1.5f); Q->Accelere(0.2f, 1.5f); if (Q != this) { AddShield(B, 1.5f); Accelere(0.2f, 1.5f); } break;
	}
}

/** Champion adverse elimine, avec ou sans le dernier coup. */
void AMobaHero::Elimination(AMobaHero* V, bool bTue)
{
	Mods.Joue(this, EQuand::Elimination, V);
	if (!V) { return; }
	const bool bNeuf = !Uniques.Contains(V->HeroIdx); ++Eliminations;
	if (bRunes)
	{
		Legende += 100;
		if (bNeuf) { Uniques.Add(V->HeroIdx); for (int32 K = 9; K < 12; ++K) { RN[Ix(1, K)]++; } if (A(1, 9)) { GainGold(30 + 20 * RN[Ix(1, 9)], true); } }
		if (!bDead)
		{
			if (A(0, 3)) { Heal((Stats.HP - HP) * 0.05f + Stats.HP * 0.025f); GainGold(20); } if (A(0, 4)) { Mana = FMath::Min(Stats.Mana, Mana + Stats.Mana * 0.15f); }
			if (CeleriteT > 0) { CeleriteT = FMath::Max(CeleriteT, 7.f); BuffMST = CeleriteT; }
		}
		RN[Ix(1, 7)] = FMath::Min(25.f, RN[Ix(1, 7)] + 1); RCd[Ix(1, 1)] = FMath::Min(RCd[Ix(1, 1)], 1.5f);
		if (A(2, 6) && Level >= 11) { for (int32 i = 0; i < 3; ++i) { Cooldown[i] *= 0.8f; } }
		if (A(2, 3)) { Cooldown[3] -= AbilityCD(3) * 0.07f; }
	}
	ObjetsElimination(V, bTue); PassifElimination(V, bTue);
	RecomputeStats();
}
/** Sbire ou monstre acheve. */
void AMobaHero::Acheve(AMobaUnit* V)
{
	Mods.Joue(this, EQuand::Acheve, V);
	if (bRunes) { Legende += V->Kind == EMobaKind::Monster ? 20 : 5; if (A(0, 5) && !V->IsStructure()) { Heal(Par(1, 23), false); } }
	ObjetsAcheve(V); PassifAcheve(V);
}
void AMobaHero::MortProche(AMobaUnit* V) { if (A(3, 9)) { RN[Ix(3, 9)]++; } PassifMortProche(V); }

void AMobaHero::TickRunes(float Dt)
{
	for (float& C : InvoCD) { C = FMath::Max(0.f, C - Dt); }
	if (Foudres < 2 && (FoudreT -= Dt) <= 0) { ++Foudres; FoudreT = 90; }
	for (float* T : { &NeigeT, &CeleriteT }) { *T = FMath::Max(0.f, *T - Dt); } if (CeleriteT <= 0 && bFantomeInvo) { bFantomeInvo = false; bFantome = false; }
	// Trace des dernieres secondes, pour Retour arriere
	if ((TraceT -= Dt) <= 0) { TraceT = 0.25f; Trace.Add(Ground()); if (Trace.Num() > 17) { Trace.RemoveAt(0); } }
	if (PassageT > 0)
	{
		AMobaUnit* U = PassageVers.Get();
		if (!U || U->bDead || Fige() || Force() || Order != EMobaOrder::Idle) { PassageT = 0; }
		else if ((PassageT -= Dt) <= 0)
		{
			PassageT = 0; FVector P; const FVector Dir = (Home - U->GetActorLocation()).GetSafeNormal2D();
			if (Moba::ProjectToNav(this, U->Ground() + Dir * (U->Radius() + 130), P, 700)) { AMobaFx::Column(this, GetActorLocation(), 80, 480, FLinearColor(0.62f, 0.42f, 1), 0.7f); SetActorLocation(P + FVector(0, 0, 100)); AMobaFx::Column(this, P, 80, 480, FLinearColor(0.62f, 0.42f, 1), 0.8f); if (GM()->MatchTime > 600) { Accelere(0.5f, 3); } if (FMobaPour Pr(this); bPlayer) { GM()->FocusPlayerCamera(); } }
		}
	}
	if (BrumeT > 0)
	{
		if (Fige() || Force() || IsMovingNow() || Order == EMobaOrder::Attack) { BrumeT = 0; }
		else if ((BrumeT -= Dt) <= 0) { BrumeT = 0; SautEclair(BrumeVers, 400); }
	}
	if (!bRunes) { return; }
	for (float& C : RCd) { C = FMath::Max(0.f, C - Dt); }
	const float Now = GetWorld()->GetTimeSeconds();
	for (float* T : { &ExposeT, &LamesT, &FrappeT, &ElanRuneT, &TonicT, &RepriseT, &OsT }) { *T = FMath::Max(0.f, *T - Dt); }
	if (Now - LastCombatTime > 4) { CombatT0 = Now; }
	if (BretteurT > 0 && (BretteurT -= Dt) <= 0) { RN[Ix(0, 2)] = 0; bStats = true; }
	if (FrenesieT > 0 && (FrenesieT -= Dt) <= 0) { RN[Ix(0, 12)] = 0; bStats = true; }
	if (ContreT > 0 && (ContreT -= Dt) <= 0)
	{
		bStats = true; MobaFlux::Onde(this, 0, GetActorLocation(), 350, Moba::Voies()[3].C);
		for (AMobaUnit* U : GM()->EnemiesInRadius(Team, GetActorLocation(), 350)) { if (!U->IsStructure()) { FrappeRune(U, Par(25, 120) + 0.08f * Bonus.HP); } }
	}
	if (RepriseT > 0) { HP = FMath::Min(Stats.HP, HP + Reprise * Dt); }
	if (A(0, 1)) { Souffle = FMath::Min(100.f, Souffle + GetVelocity().Size2D() * Dt * 0.022f); }

	RuneT -= Dt; if (RuneT > 0) { return; } RuneT = 0.5f;
	AMobaGameMode* G = GM();
	if (A(3, 3)) { bool b = false; for (const AMobaUnit* U : G->Units) { if (IsValid(U) && U->Kind == EMobaKind::Turret && !U->bDead && !U->bInvulnerable && U->Team != Team && EdgeDist(U) < 600) { b = true; break; } } float& N = RN[Ix(3, 3)]; N = b ? FMath::Min(3.f, N + 0.5f) : FMath::Max(0.f, N - 1); }
	if (A(1, 6) && RCd[Ix(1, 6)] <= 0)
	{
		for (AMobaUnit* U : G->Units) { if (IsValid(U) && !U->bDead && U->Team != Team && U->Kind == EMobaKind::Ward && !U->bVisibleToEnemy && FVector::Dist2D(U->GetActorLocation(), GetActorLocation()) < 900) { RCd[Ix(1, 6)] = 120; U->VuT = 8; if (Level >= 11) { FMobaHit H; H.bAttaque = true; H.Damage = 1; U->TakeHit(this, H); } if (FMobaPour Pr(this); bPlayer) { G->AddFloatingText(this, TEXT("Balise repérée"), FLinearColor(1, 0.45f, 0.4f), 1.f); } break; } }
	}
	if (A(2, 4) && RN[Ix(2, 4)] >= 10) { Mana = FMath::Min(Stats.Mana, Mana + (Stats.Mana - Mana) * 0.001f + 0.5f); }
	if (A(4, 4) && RN[Ix(4, 4)] == 0 && G->MatchTime > 720 - 45 * Eliminations)
	{
		if (Items.ContainsByPredicate([](int32 I) { return Moba::Items()[I].Rang == 2; })) { RN[Ix(4, 4)] = 1; GainGold(200, true); } else if (Items.Num() < 6) { RN[Ix(4, 4)] = 1; Items.Add(3); }
	}
	if (A(4, 8) && RN[Ix(4, 8)] < 3 && G->MatchTime > 120 * (RN[Ix(4, 8)] + 1) && Recoit(45)) { RN[Ix(4, 8)]++; }
	if (A(4, 6)) { float& N = RN[Ix(4, 6)]; if (N == 0 && Level >= 3) { N = 1; GainGold(40, true); } else if (N == 1 && Level >= 6) { N = 2; TonicT = 60; } else if (N == 2 && Level >= 9) { N = 3; ++SkillPoints; } }
	bStats = true;
}

void AMobaHero::OnAttackLaunched(AMobaUnit* T)
{
	CancelRecall(); PassageT = 0; BrumeT = 0;
	PassifAttaque(T);
	// Ouragan de plumes : deux traits de plus sur les ennemis les plus proches. Ils ne derangent ni un camp ni une bete paisible que l'on n'attaque pas.
	if (const float* P = Ef(EEff::Multitir); P && T && bUsesProjectile() && CCt[ECC::Aveugle] <= 0)
	{
		FMobaHit H; H.Damage = Stats.AD * P[0] / 100; H.bRune = true; TArray<AMobaUnit*> L = GM()->EnemiesInRadius(Team, GetActorLocation(), Portee(nullptr) + UnitRadius);
		L.RemoveAll([this, T](const AMobaUnit* U) { return U == T || U->IsStructure() || (U->Kind == EMobaKind::Monster && T->Kind != EMobaKind::Monster) || (U->Paisible() && !T->Paisible()) || !U->CanBeTargetedBy(this); });
		L.Sort([this](const AMobaUnit& X, const AMobaUnit& Y) { return EdgeDist(&X) < EdgeDist(&Y); });
		for (int32 i = 0; i < FMath::Min(2, L.Num()); ++i) { if (AMobaProjectile* Q = GetWorld()->SpawnActor<AMobaProjectile>(MuzzleLocation(), GetActorRotation())) { Q->bAuto = true; Q->InitHoming(this, L[i], H, ProjectileSpeed(), ProjectileMesh(), ProjectileColor(), TailleTir() * 0.7f); } }
	}
	if (!A(1, 2) || !T || !T->IsHero()) { return; }
	float& N = RN[Ix(1, 2)]; if (LamesT <= 0) { N = 0; if (RCd[Ix(1, 2)] <= 0) { RCd[Ix(1, 2)] = 10; N = 3; LamesT = 4; AttackCD = 1.f / AttackSpeed(); } } else if (N > 0) { --N; }
}

// =====================================================================================
//  Lancement des sorts d'invocateur
// =====================================================================================
int32 AMobaHero::SlotInvo(int32 Id) const { for (int32 i = 0; i < 2; ++i) { if (Invo[i] == Id && InvoCD[i] <= 0) { return i; } } return -1; }
float AMobaHero::DelaiInvo(int32 S) const
{
	if (Invo[S] == Invo::Foudre) { return Foudres > 0 ? 15 : FMath::Max(15.f, FoudreT); }
	float H = A(4, 9) ? 18 : 0; if (const float* P = Ef(EEff::HateInvo)) { H += P[0]; }
	const AMobaGameMode* G = GM(); return Moba::Invocateurs()[Invo[S]].CD * 100 / (100 + H) * (G && G->Epreuve ? G->Epreuve->KInvo(this) : 1.f);
}
/** Saut de brume : remplace Saut eclair tant qu'il se recharge. */
bool AMobaHero::Brume(int32 S) const { return A(4, 3) && Invo[S] == Invo::Eclair && InvoCD[S] > 0 && RCd[Ix(4, 3)] <= 0 && BrumeT <= 0; }
int32 AMobaHero::DegatsFoudre() const { const float N = JungleN; return Ef(EEff::Jungle) || JungleN >= 40 ? (N >= 40 ? 1200 : (N >= 20 ? 900 : 600)) : 600; }

bool AMobaHero::CanInvo(int32 S, FString* Why) const
{
	auto No = [Why](const TCHAR* T) { if (Why) { *Why = T; } return false; };
	const int32 I = Invo[S]; if (Vol > 0) { return No(TEXT("Impossible dans les airs")); }
	if (I == Invo::Neige && NeigeT > 0 && NeigeCible.IsValid()) { return CanAct() && RootT <= 0 && CCt[ECC::Cloue] <= 0 ? true : No(TEXT("Immobilisé")); }
	if (I == Invo::Resurrection) { if (Moba::Carte().Regle == EMobaRegle::Royale || Moba::Carte().bEpreuve()) { return No(TEXT("Sans effet ici")); } return InvoCD[S] > 0 ? No(TEXT("Sort en recharge")) : (bDead ? true : No(TEXT("À lancer une fois à terre"))); }
	if (bDead) { return No(TEXT("")); }
	if (InvoCD[S] > 0) { return Brume(S) && !Entrave() ? true : No(TEXT("Sort en recharge")); }
	if (I == Invo::Delivrance) { return CCt[ECC::Air] <= 0 && CCt[ECC::Supprime] <= 0 && StaseT <= 0 ? true : No(TEXT("Impossible pour le moment")); }      // sert justement quand on ne peut plus rien faire
	if ((Fige() || Force()) && I != Invo::Soin && I != Invo::Egide) { return No(TEXT("Impossible pour le moment")); }
	if ((I == Invo::Eclair || I == Invo::Passage || I == Invo::Retour) && (RootT > 0 || bDashing || CCt[ECC::Cloue] > 0)) { return No(TEXT("Immobilisé")); }
	return true;
}

/** Grimoire ouvert : prend un autre sort pour un seul usage. */
bool AMobaHero::EchangeInvo(int32 S, int32 Id, FString* Why)
{
	auto No = [Why](const TCHAR* T) { if (Why) { *Why = T; } return false; };
	if (!A(4, 1)) { return No(TEXT("Rune Grimoire ouvert non équipée")); } if (GM()->MatchTime < 180) { return No(TEXT("Disponible à 3 minutes")); } if (RCd[Ix(4, 1)] > 0) { return No(TEXT("Grimoire en recharge")); }
	if (GetWorld()->GetTimeSeconds() - LastCombatTime < 10) { return No(TEXT("Impossible en combat")); } if (Id == Invo[0] || Id == Invo[1] || Id < 0 || Id >= Invo::Nb) { return No(TEXT("Sort déjà équipé")); }
	if (FMobaOrdre::Part(EOrdre::Echange, S, nullptr, nullptr, Id)) { return true; }
	Invo[S] = Id; InvoGarde[S] = InvoCD[S]; InvoCD[S] = 0; Appris.Add(Id); RCd[Ix(4, 1)] = FMath::Max(60.f, 300.f - 25 * Appris.Num()); return true;
}

bool AMobaHero::CastInvo(int32 S, const FVector& Where, AMobaUnit* Vise, FString* Why)
{
	if (!CanInvo(S, Why)) { return false; } if (FMobaOrdre::Part(EOrdre::Invo, S, &Where, Vise)) { return true; }
	auto No = [Why](const TCHAR* T) { if (Why) { *Why = T; } return false; };
	AMobaGameMode* G = GM(); const int32 I = Invo[S]; const FMobaInvo& D = Moba::Invocateurs()[I]; const FVector Ici = GetActorLocation(); AMobaUnit* T = nullptr;
	const FVector Vers = (FVector(Where.X, Where.Y, 0) - FVector(Ici.X, Ici.Y, 0)).GetSafeNormal2D();
	if (InvoCD[S] > 0 && Brume(S)) { BrumeT = 2; BrumeVers = Where; RCd[Ix(4, 3)] = 20; OrderStop(); AMobaFx::Ring(this, Ici, 90, FLinearColor(0.4f, 0.9f, 1), 2.f); return true; }
	if (I == Invo::Neige && NeigeT > 0)
	{
		AMobaUnit* C = NeigeCible.Get(); NeigeT = 0; if (!C || C->bDead) { return false; }
		FVector P; if (!Moba::ProjectToNav(this, C->Ground() + (Ici - C->GetActorLocation()).GetSafeNormal2D() * (C->Radius() + UnitRadius + 20), P, 300)) { return false; }
		TWeakObjectPtr<AMobaHero> Moi(this); TWeakObjectPtr<AMobaUnit> Cb(C); DashTo(P, 2600, [Moi, Cb]() { if (Moi.IsValid() && Cb.IsValid()) { Moi->FrappePlus(Cb.Get(), 20 + 5 * Moi->Level, false, true); MobaFlux::Onde(Moi.Get(), 6, Moi->GetActorLocation(), 150, FLinearColor(0.6f, 0.9f, 1)); Moi->OrderAttack(Cb.Get()); } }); ElanRuneT = 4; return true;
	}
	if (I == Invo::Celerite && G->Epreuve && RootT <= 0 && !bDashing && G->Epreuve->Bondit(this, Where)) { InvoCD[S] = DelaiInvo(S); return true; }
	const bool bAdulte = DegatsFoudre() >= 1200;
	if (I == Invo::Fatigue || I == Invo::Brulure || I == Invo::Foudre || I == Invo::Etouffement)
	{
		auto Bon = [&](const AMobaUnit* U) { return IsValid(U) && U->Team != Team && U->CanBeTargetedBy(this) && (I == Invo::Foudre ? U->Kind == EMobaKind::Monster || U->Kind == EMobaKind::Minion || U->Kind == EMobaKind::Pet || (bAdulte && U->IsHero()) : U->IsHero()); };
		if (Bon(Vise)) { T = Vise; }
		else { float BD = 260; for (AMobaUnit* U : G->Units) { if (!Bon(U)) { continue; } const float Q = FVector::Dist2D(U->GetActorLocation(), Where) - U->Radius(); if (Q < BD) { BD = Q; T = U; } } }
		if (!T) { return No(I == Invo::Foudre ? TEXT("Visez un monstre ou un sbire") : TEXT("Visez un champion ennemi")); }
		if (EdgeDist(T) > D.Portee) { return No(TEXT("Trop loin")); }
	}
	auto Proche = [&](EMobaKind K, float R, int32 Camp) { AMobaUnit* B = nullptr; float BD = R; for (AMobaUnit* U : G->Units) { if (!IsValid(U) || U->bDead || U->Kind != K || (Camp == 0 ? U->Team != Team : (Camp == 1 ? U->Team == Team : false))) { continue; } const float Q = FVector::Dist2D(U->GetActorLocation(), Ici); if (Q < BD) { BD = Q; B = U; } } return B; };
	if (I == Invo::Passage)
	{
		float BD = 900; for (AMobaUnit* U : G->Units) { if (!IsValid(U) || U->bDead || U->Team != Team || (U->Kind != EMobaKind::Turret && U->Kind != EMobaKind::Minion && U->Kind != EMobaKind::Ward)) { continue; } const float Q = FVector::Dist2D(U->GetActorLocation(), Where); if (Q < BD) { BD = Q; T = U; } }
		if (!T) { return No(TEXT("Visez une tour, un sbire ou une balise alliée")); }
	}
	if (I == Invo::Garnison && !(T = Proche(EMobaKind::Turret, 1300, 2))) { return No(TEXT("Aucune tour assez proche")); }
	if (I == Invo::Promotion)
	{
		float BS = 1e9f; for (AMobaUnit* U : G->Units) { AMobaMinion* M = Cast<AMobaMinion>(U); if (!IsValid(M) || M->bDead || M->Team != Team || M->bPromu || FVector::Dist2D(M->GetActorLocation(), Ici) > 1000) { continue; } const float Q = (float)FVector::Dist2D(M->GetActorLocation(), Ici) - (M->Type == EMobaMinionType::Siege || M->Type == EMobaMinionType::Super ? 2000 : 0); if (Q < BS) { BS = Q; T = M; } }
		if (!T) { return No(TEXT("Aucun sbire allié assez proche")); }
	}
	const FLinearColor Or(1, 0.82f, 0.4f);
	switch (I)
	{
	case Invo::Soin:
	{
		AMobaHero* Al = nullptr; float BF = 0.95f; for (AMobaHero* H : G->Heroes) { if (H && H != this && !H->bDead && H->Team == Team && FVector::Dist2D(H->GetActorLocation(), Ici) < 850 && H->HP / H->Stats.HP < BF) { BF = H->HP / H->Stats.HP; Al = H; } }
		for (AMobaHero* H : { this, Al }) { if (H) { H->Heal((66 + Level * 14) * FacteurSoin(H)); H->Accelere(0.30f, 1.f); AMobaFx::Column(this, H->GetActorLocation(), 60, 280, FLinearColor(0.3f, 1, 0.45f), 0.7f); } }
		Moba::Sound(this, TEXT("J_soigne"), Ici, 0.7f); break;
	}
	case Invo::Eclair: if (!SautEclair(Where, D.Portee)) { return false; } break;
	case Invo::Celerite: CeleriteT = 10; Accelere(Par(0.24f, 0.48f), 10.f); bFantome = bFantomeInvo = true; MobaFlux::Depart(this, 0, Ici, FVector(0, 0, 1), FLinearColor(0.4f, 0.8f, 1)); Moba::Sound(this, TEXT("J_fantome"), Ici, 0.7f); break;
	case Invo::Egide: AddShield((80 + 20 * Level) * FacteurSoin(this), 2.5f); AMobaFx::Sphere(this, Ici, 90, FLinearColor(1, 0.85f, 0.45f), 0.5f); Moba::Sound(this, TEXT("J_barriere"), Ici, 0.7f); break;
	case Invo::Fatigue: T->Ralentit(0.40f, 3); T->FaibleT = 3; T->Faible = 0.35f; AMobaFx::Ring(this, T->GetActorLocation(), 120, FLinearColor(0.8f, 0.7f, 0.35f), 0.8f); Moba::Sound(this, TEXT("J_epuise"), T->GetActorLocation(), 0.6f); break;
	case Invo::Brulure: T->Brule(this, 50 + 20 * Level, 5, true); T->SoinT = FMath::Max(T->SoinT, 5.f); T->VuT = 5; MobaFlux::Impact(this, 3, T->GetActorLocation(), FVector(0, 0, 1), FLinearColor(1, 0.35f, 0.08f), 1.1f); if (AMobaHero* Hv = Cast<AMobaHero>(T)) { Hv->RecentAttackers.Add(this, GetWorld()->GetTimeSeconds()); } Moba::Sound(this, TEXT("J_embrase"), T->GetActorLocation(), 0.7f); break;
	case Invo::Delivrance: Purifie(false); DelivreT = 3; AMobaFx::Ring(this, Ici, 110, FLinearColor(0.85f, 0.95f, 1), 0.6f); Moba::Sound(this, TEXT("J_purge"), Ici, 0.7f); break;
	case Invo::Foudre:
	{
		MobaFlux::Foudre(this, T->GetActorLocation() + FVector(0, 0, 600), T->GetActorLocation(), FLinearColor(1, 0.85f, 0.5f)); FMobaHit H; H.Damage = T->IsHero() ? 80 + 8 * Level : DegatsFoudre(); H.bTrue = H.bAbility = H.bRune = true;
		if (Foudres == 2) { FoudreT = 90; } --Foudres; if (T->IsHero()) { T->Ralentit(0.2f, 2); } T->TakeHit(this, H); Heal(60 + Stats.HP * 0.05f); Moba::Sound(this, TEXT("J_chatie"), Ici, 0.6f); break;
	}
	case Invo::Passage: OrderStop(); CancelRecall(); PassageT = G->MatchTime > 600 ? 3 : 4; PassageVers = T; AMobaFx::Ring(this, T->GetActorLocation(), 110, FLinearColor(0.40f, 0.27f, 0.68f), PassageT, 0.5f); AMobaFx::Ring(this, Ici, 72, FLinearColor(0.40f, 0.27f, 0.68f), PassageT, 0.45f); Moba::Sound(this, TEXT("S_Recall"), Ici, 0.6f); break;
	case Invo::Clarte:
		for (AMobaHero* H : G->Heroes) { if (H && !H->bDead && H->Team == Team && FVector::Dist2D(H->GetActorLocation(), Ici) < 650) { H->Mana = FMath::Min(H->Stats.Mana, H->Mana + H->Stats.Mana * (H == this ? 0.5f : 0.25f)); AMobaFx::Column(this, H->GetActorLocation(), 60, 260, FLinearColor(0.25f, 0.5f, 1.4f), 0.7f); } }
		Moba::Sound(this, TEXT("J_soigne"), Ici, 0.7f); break;
	case Invo::Neige:
	{
		FMobaAbility Ab; Ab.Range = D.Portee; Ab.Radius = 60; Ab.Speed = 1500; Ab.Color = FLinearColor(0.6f, 0.9f, 1.2f); Ab.Style = 6; TWeakObjectPtr<AMobaHero> Moi(this); FMobaHit H; H.Damage = 20 + 5 * Level; H.bTrue = true; H.bAbility = true; H.bRune = true;
		H.Suite = [Moi, S](AMobaUnit* U) { if (Moi.IsValid() && U && !U->bDead) { Moi->NeigeT = 3; Moi->NeigeCible = U; U->VuT = 3; } };
		if (AMobaProjectile* P = GetWorld()->SpawnActor<AMobaProjectile>(Ici + Vers * 60 + FVector(0, 0, 10), Vers.Rotation())) { P->InitLine(this, Vers, H, Ab); } FaceTo(Where, 0); Moba::Sound(this, TEXT("J_marque"), Ici, 0.6f); break;
	}
	case Invo::Clairvoyance: G->Regarde(Team, Where, 1000, 6, false); AMobaFx::Column(this, Where, 120, 600, Or, 1.2f); AMobaFx::Ring(this, Where, 900, Or, 1.4f); { FMobaPour Pr(this); Moba::Sound2D(this, TEXT("J_autel"), bPlayer ? 0.5f : 0.f); } break;
	case Invo::Garnison:
		if (T->Team == Team) { T->HP = FMath::Min(T->Stats.HP, T->HP + T->Stats.HP * 0.15f); FMobaStats B; B.AS = 1; T->Donne(912, B, 8); } else { T->FaibleT = 8; T->Faible = 0.8f; }
		AMobaFx::Ring(this, T->GetActorLocation(), 260, T->Team == Team ? Or : FLinearColor(0.6f, 0.3f, 0.9f), 1.4f); AMobaFx::Column(this, T->GetActorLocation(), 120, 700, T->Team == Team ? Or : FLinearColor(0.6f, 0.3f, 0.9f), 1.f); Moba::Sound(this, TEXT("J_bouclier"), Ici, 0.7f); break;
	case Invo::Resurrection: { Respawn(); FMobaStats B; B.HP = 200 + 20 * Level; Donne(913, B, 120); RecomputeStats(); HP = Stats.HP; Accelere(1.25f, 12); AMobaFx::Column(this, GetActorLocation(), 90, 620, Or, 1.2f); if (FMobaPour Pr(this); bPlayer) { G->FocusPlayerCamera(); } break; }
	case Invo::Ralliement:
	{
		const float V = 10 + 1.5f * Level; AMobaZone* Z = AMobaZone::Pose(this, Ici + FVector(-60, -105, 0), 800, 15, FLinearColor(1, 0.35f, 0.22f), TEXT("SM_P_Etendard"), 1, 72);      // la toile fait face a la camera
		if (Z) { Z->Allie = [V](AMobaZone* Me, AMobaUnit* U) { FMobaStats B; B.AD = V; B.AP = V * 1.6f; U->Donne(914, B, 1.1f); }; }
		MobaFlux::Onde(this, 1, Ici, 420, Or); Moba::Sound(this, TEXT("J_cor"), Ici, 0.5f); break;
	}
	case Invo::Promotion: Cast<AMobaMinion>(T)->Promeut(); Moba::Sound(this, TEXT("S_LevelUp"), T->GetActorLocation(), 0.6f); break;
	case Invo::Sursaut: { FMobaStats B; B.AS = 0.35f; B.AP = 10 + 4 * Level; Donne(916, B, 12); RecomputeStats(); MobaFlux::Onde(this, 5, Ici, 150, FLinearColor(0.8f, 0.4f, 1.2f)); Moba::Sound(this, TEXT("J_objet"), Ici, 0.7f); break; }
	case Invo::Fortification: for (AMobaUnit* U : G->Units) { if (IsValid(U) && !U->bDead && U->Team == Team && U->Kind == EMobaKind::Turret) { U->ProtegeT = 7; AMobaFx::Ring(this, U->GetActorLocation(), 220, Or, 1.6f); } } Moba::Sound2D(this, TEXT("J_bouclier"), 0.5f); break;
	case Invo::Etouffement: { FMobaHit H; H.bAbility = true; H.CC[ECC::Silence] = 2.25f; T->TakeHit(this, H); AMobaFx::Ring(this, T->GetActorLocation(), 120, FLinearColor(0.4f, 0.8f, 0.3f), 0.8f); Moba::Sound(this, TEXT("J_epuise"), T->GetActorLocation(), 0.6f); break; }
	case Invo::Retour: { if (Trace.Num() < 2) { return false; } const FVector P = Trace[0]; AMobaFx::Burst(this, Ici, 110, Or); HaltMove(); PendingSlot = -1; SetActorLocation(P + FVector(0, 0, GetCapsuleComponent()->GetScaledCapsuleHalfHeight() + 4)); AMobaFx::Burst(this, P, 110, Or); if (Order == EMobaOrder::Move) { OrderStop(); } Moba::Sound(this, TEXT("J_eclair"), P, 0.8f); break; }
	default: return false;
	}
	InvoCD[S] = DelaiInvo(S); if (I != Invo::Passage) { CancelRecall(); }
	if (Invo[S] != InvoBase[S]) { Invo[S] = InvoBase[S]; InvoCD[S] = InvoGarde[S]; }                 // Grimoire ouvert : un seul usage
	if (A(2, 5)) { Accelere(FMath::GetMappedRangeValueClamped(FVector2f(60, 300), FVector2f(0.14f, 0.35f), D.CD), 2.f); }
	if (const float* P = Ef(EEff::PasInvo)) { Accelere(P[0] / 100, 4); }
	if (FMobaPour Pr(this); bPlayer) { UE_LOG(LogMoba, Display, TEXT("INVOCATEUR %s"), D.Nom); }
	return true;
}
