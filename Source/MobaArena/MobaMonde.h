#pragma once
#include "CoreMinimal.h"
#include "HAL/CriticalSection.h"
#include <atomic>
#include "MobaTerresDonnees.h"

/** Terres traversees ; Grotte vaut pour tout ce qui est sous terre. */
namespace EBio { enum Type : uint8 { Prairie, Foret, Marais, Lande, Givre, Sables, Cendres, Effiloche, Grotte, Nb }; }
/** Nature d'une case d'un metre. Roche se mine ; Paroi est une falaise ; Vide, le bord effiloche du monde. */
namespace ETui { enum Type : uint8 { Sol, Eau, Profond, Roche, Paroi, Vide }; }
/** Lieux poses par la graine. Les cinq derniers sont les antres des boss. */
namespace ELieu { enum Type : uint8 { Depart, Entree, Sortie, Descente, Ruine, Camp, Sanctuaire, Coffre, Colosse, Filandiere, Silure, Vouivre, Ravaudeur, Zone, Nb }; }

struct FMobaLieu
{
	uint8 Sorte = 0, Bio = 0; FIntPoint T = FIntPoint::ZeroValue; float R = 0, H = 0, Dan = 0;
	/** Grotte ou il mene, et case d'arrivee ; Prof : etage (0 au grand jour). */
	int32 Grotte = -1, Prof = 0; FIntPoint But = FIntPoint::ZeroValue; float Cap = 0;
	FVector2D P() const { return FVector2D(T.X * 100.0 + 50, T.Y * 100.0 + 50); }
};

/** Un arbre, un filon, un caillou : case dans le troncon, genre (EGise), et un hasard qui decide de son allure. */
struct FMobaNoeud { uint16 I = 0; uint8 G = 0, V = 0; };
/** Touffe de hautes herbes ou l'on se cache. */
struct FMobaTouffe { FVector2D P; float Ex = 0, Ey = 0, Cap = 0; int32 No = 0; };

/** Trente-deux cases de cote, nees de la graine, puis changees par ceux qui y passent. */
struct FMobaTroncon
{
	static constexpr int32 N = 32, NH = 65;
	FIntPoint C = FIntPoint::ZeroValue;
	uint8 T[N * N] = {}, B[N * N] = {};
	/** Ce que porte chaque case (voir EBloc) et le noeud qui s'y trouve. */
	uint8 F[N * N] = {}; int16 Ni[N * N];
	/** Hauteur du sol tous les cinquante centimetres. */
	float H[NH * NH] = {};
	TArray<FMobaNoeud> Noeuds; TArray<FMobaTouffe> Touffes; float Dan = 0;
	double Vu = 0;
};
namespace EBloc { enum : uint8 { Terrain = 1, Noeud = 2, Piece = 4, Porte = 8, Opaque = 16, Eau = 32, Plancher = 64, Champ = 128 }; }

/** Ce qui a ete change dans un troncon, et rien d'autre : c'est ce qui se sauve et ce qui part chez les joueurs. */
struct FMobaMarques
{
	/** Case minee : ce qu'elle est devenue. Noeud recolte : l'heure du monde ou il repousse. */
	TMap<uint16, uint8> Tuiles; TMap<uint16, double> Cueillis; TArray<int32> Pieces; uint32 Version = 1;
	/** Arbres et buissons plantes : case, gisement. */
	TMap<uint16, uint8> Plants;
	bool Vide() const { return !Tuiles.Num() && !Cueillis.Num() && !Pieces.Num() && !Plants.Num(); }
};

/** Une dalle prete a etre montree, faite hors du fil du jeu. */
struct FMobaDalle
{
	FIntPoint C = FIntPoint::ZeroValue; uint32 Version = 0; bool bGrotte = false;
	TArray<FVector> V, Nr; TArray<int32> Tr; TArray<FVector2D> Uv;
	static constexpr int32 Tx = 128; TArray<FColor> Tex[4];
	/** Decor sans usage : rang dans FMobaGraine::Decors, et ses places. */
	TMap<int32, TArray<FTransform>> Lots;
};

/** La graine : tout le monde en sort, toujours le meme. Rien ici ne change apres la naissance : utilisable de n'importe quel fil. */
class FMobaGraine
{
public:
	explicit FMobaGraine(int64 Graine, uint8 Genre = 0);
	static constexpr float Rayon = 200000.f;
	static constexpr int32 X0Grotte = 4096, PasPage = 128, Page = 96, Marge = 16;
	const int64 Graine; uint32 S = 0;
	/** 0 : les Terres sans fin. 1 : la Lice et ses huit arenes. 10 a 13 : un champ de bataille de la Nuee. */
	const uint8 Genre;

	struct FPoint { float H = 0, Massif = 0, Eau = 0, Lac = 0, Dan = 0, Neige = 0, Sable = 0, Violet = 0, Marais = 0, Cendre = 0, Lande = 0, Bois = 0, Pave = 0; uint8 Bio = 0, Tui = 255; bool bVide = false; };
	/** Tout ce que la terre est en un point (cm) ; Pres : lieux dont il faut tenir compte. */
	void Point(double X, double Y, const TArray<int32>& Pres, FPoint& O) const;
	float Danger(double X, double Y) const;

	TArray<FMobaLieu> Lieux; TMap<FIntPoint, TArray<int32>> LieuxDe;
	const TArray<int32>& LieuxPres(FIntPoint Troncon) const { static const TArray<int32> R; const TArray<int32>* L = LieuxDe.Find(Troncon); return L ? *L : R; }

	static bool SousTerre(const FIntPoint& T) { return T.X >= X0Grotte - 64; }
	static int32 EtageDe(const FIntPoint& T) { return SousTerre(T) ? 1 + ((T.Y / PasPage) & 3) : 0; }
	/** Troncon vierge. */
	void Genere(FIntPoint C, FMobaTroncon& O) const;
	/** Dalle a montrer ; Tuiles : cases changees de ce troncon et de ses voisins. */
	void Dalle(FIntPoint C, const TMap<FIntPoint, uint8>& Tuiles, FMobaDalle& O) const;
	/** Ce qui meuble un lieu : modele, place, sens, taille (negative : echelle), et cases qu'il bouche (B exclue). */
	struct FMeuble { const TCHAR* Modele; FVector2D P; float Cap = 0, Large = -1; FIntPoint A = FIntPoint(0, 0), B = FIntPoint(0, 0); float Haut = 0; bool bVue = false; };
	void Meubles(int32 Lieu, TArray<FMeuble>& Out) const;
	// --- Epreuves (MobaEpreuvesSol.cpp) : des terrains places a la main ---
	/** Trace rond ou allonge : bassin, trou, butte, pave. */
	struct FRond { FVector2D A, B; float R = 0, K = 0; uint8 Q = 0; };
	struct FFeu { FVector2D P; float Z = 100, R = 700, F = 1; FLinearColor C = FLinearColor::White; bool bFlamme = false; };
	/** Une arene, le marche, ou un champ de bataille entier. Les places sont en coordonnees du monde. */
	struct FZone
	{
		FVector2D C = FVector2D::ZeroVector; float R = 1900; uint8 Forme = 0, Bio = 0, Meca = 0, Sol = 0; int32 Rang = 0; bool bSauvage = false; float Jour = 0.7f, Pave = 0, Neige = 0, Sable = 0, Violet = 0, Marais = 0, Cendre = 0, Lande = 0, Bois = 0;
		TArray<FRond> Ronds; TArray<FMobaTouffe> Herbes; TArray<FMeuble> Meubles; TArray<FFeu> Feux; TArray<FVector2D> Fleurs, Cardons, Piliers, Laves, Passes; FVector2D Portes[2] = { FVector2D::ZeroVector, FVector2D::ZeroVector };
	};
	TArray<FZone> Zones; int32 ZoneDe(const FVector2D& P) const;
	/** Distance au bord d'une zone, positive dedans. */
	float BordDe(int32 Zone, const FVector2D& P) const;
	/** Nature d'une case d'apres son milieu et sa pente. */
	uint8 CaseSol(const FPoint& P, float Pente) const;
	FLinearColor Teinte(const FPoint& P, float Pente) const;
	static float Bruit(uint32 S, double X, double Y); static float Fbm(uint32 S, double X, double Y, int32 N);
	static uint32 Mele(int32 X, int32 Y, uint32 S); static float Hasard(int32 X, int32 Y, uint32 S) { return (Mele(X, Y, S) >> 8) / 16777216.f; }
	static float Lisse(float A, float B, float X) { const float T = FMath::Clamp((X - A) / (B - A), 0.f, 1.f); return T * T * (3 - 2 * T); }

	struct FDecor { const TCHAR* Nom; bool bOmbre; };
	static const TArray<FDecor>& Decors();

	/** Une salle souterraine : 96 cases de cote dans la pierre. */
	struct FPage { TArray<uint8> T; TArray<FMobaNoeud> Noeuds; TArray<int32> NoeudT; FIntPoint Entree, Descente; TArray<FIntPoint> Coffres; bool bArene = false; };
	TSharedPtr<const FPage> LaPage(int32 Grotte, int32 Prof) const;
	/** Case du monde d'une case d'une page. */
	static FIntPoint DansPage(int32 Grotte, int32 Prof, const FIntPoint& L) { return FIntPoint(X0Grotte + (Grotte % 32) * PasPage + Marge + L.X, ((Grotte / 32) * 4 + Prof - 1) * PasPage + Marge + L.Y); }
	static bool PageDe(const FIntPoint& T, int32& Grotte, int32& Prof) { if (T.X < X0Grotte || T.Y < 0) { return false; } const int32 Px = (T.X - X0Grotte) / PasPage, Py = T.Y / PasPage; if (Px >= 32) { return false; } Grotte = (Py / 4) * 32 + Px; Prof = 1 + Py % 4; return true; }
	int32 NbGrottes = 0; TArray<int32> EntreeDe;

private:
	void PoseLieux(); void PoseEpreuve(); void PointEpreuve(double X, double Y, FPoint& O) const; static bool H2(const FVector2D& P) { return (FMath::RoundToInt(P.X + P.Y) / 10) & 1; }
	void Cases(FIntPoint C, int32 M, TArray<FPoint>& Pts, TArray<uint8>& T) const;
	mutable FCriticalSection Verrou; mutable TMap<int32, TSharedPtr<const FPage>> Pages;
};

/** Une case labouree. Pousse : 0 rien ne pousse, puis avance d'un etat a l'autre jusqu'a 4 (mur). */
struct FMobaSillon { int8 Culture = -1; float Pousse = 0, Eau = 0; bool bEngrais = false; };

/** Une chose posee : mur, porte, etabli, coffre, tour... T : case du coin nord-ouest. */
struct FMobaPiece
{
	int32 Id = 0; uint8 Genre = 0, Cap = 1; FIntPoint T = FIntPoint::ZeroValue; float PV = 1; bool bOuvert = false; uint64 Qui = 0; FString Texte;
	/** Contenu d'un coffre, ou ce qu'un poste vient de finir. */
	TArray<FMobaPile> Cases;
	struct FOuvrage { int16 Recette = 0, N = 0; float Reste = 0; }; TArray<FOuvrage> File;
	float Tir = 0, Secoue = 0; double Frappe = -100;
	const FMobaTerrePose& Def() const { return GTerrePoses[Genre]; }
	FIntPoint Taille() const { const FMobaTerrePose& D = Def(); return Cap & 1 ? FIntPoint(D.Tx, D.Ty) : FIntPoint(D.Ty, D.Tx); }
	FVector2D Centre() const { const FIntPoint S = Taille(); return FVector2D((T.X + S.X * 0.5) * 100, (T.Y + S.Y * 0.5) * 100); }
	bool Plancher() const { const int32 G = Def().Genre; return G == EPose::Sol || G == EPose::Eau; }
};

/** Le monde vivant : la graine, et tout ce qui en a ete change. */
class FMobaMonde
{
public:
	explicit FMobaMonde(int64 Graine, uint8 Genre = 0) : G(MakeShared<const FMobaGraine, ESPMode::ThreadSafe>(Genre >= 10 ? Graine + 31 * (Genre - 10) : Graine, Genre)) {}      // chaque champ de la Nuee a ses propres rochers
	const TSharedRef<const FMobaGraine, ESPMode::ThreadSafe> G;
	/** Heure du monde, en secondes depuis sa naissance. */
	double Heure = 0;

	TMap<FIntPoint, TUniquePtr<FMobaTroncon>> Troncons; TMap<FIntPoint, FMobaMarques> Marques;
	TMap<int32, FMobaPiece> Pieces; TMap<FIntPoint, int32> Bloc, Planche; TMap<FIntPoint, FMobaSillon> Sillons; int32 ProchainePiece = 1;
	/** Troncons a redessiner (relief, puis objets) ; a renvoyer aux joueurs. */
	TSet<FIntPoint> SaleSol, SaleObjets, SaleReseau;

	static FIntPoint Case(const FVector& P) { return FIntPoint(FMath::FloorToInt32(P.X / 100), FMath::FloorToInt32(P.Y / 100)); }
	static FIntPoint De(const FIntPoint& T) { return FIntPoint(T.X >> 5, T.Y >> 5); }
	static uint16 Dans(const FIntPoint& T) { return (uint16)((T.Y & 31) * 32 + (T.X & 31)); }
	static FIntPoint Hors(const FIntPoint& C, int32 I) { return FIntPoint(C.X * 32 + (I & 31), C.Y * 32 + (I >> 5)); }
	static FVector Milieu(const FIntPoint& T) { return FVector(T.X * 100.0 + 50, T.Y * 100.0 + 50, 0); }

	FMobaTroncon& Troncon(const FIntPoint& C); FMobaTroncon* Charge(const FIntPoint& C) const { const TUniquePtr<FMobaTroncon>* X = Troncons.Find(C); return X ? X->Get() : nullptr; }
	void Recoit(TUniquePtr<FMobaTroncon>&& X);
	/** Le troncon s'il est la ; sinon rien, et il se prepare hors du fil du jeu : redemander plus tard. Pour ce qui peut attendre (carte, vue). */
	FMobaTroncon* Attend(const FIntPoint& C);
	uint8 Flags(const FIntPoint& T); uint8 Tuile(const FIntPoint& T);
	/** Touffe de hautes herbes sous un point ; -1 : aucune. */
	int32 Touffe(const FVector& P); static int32 IdTouffe(const FIntPoint& C, int32 k) { return ((C.X & 0x3FFF) << 16) | ((C.Y & 0x3FFF) << 2) | k; } static constexpr int32 MaxTouffes = 4;
	/** bAmi : ouvre les portes. */
	bool Passe(const FIntPoint& T, bool bAmi) { const uint8 F = Flags(T); return !(F & (EBloc::Terrain | EBloc::Noeud | EBloc::Piece)) && (bAmi || !(F & EBloc::Porte)); }
	float Sol(double X, double Y); float Sol(const FVector& P) { return Sol(P.X, P.Y); }
	bool Vue(const FVector& A, const FVector& B);
	/** Ou le regard touche le sol. */
	bool Rayon(const FVector& O, const FVector& D, FVector& Out);
	/** Droite que l'on peut suivre sans rien heurter. */
	bool Libre(const FVector2D& A, const FVector2D& B, float R, bool bAmi);
	/** Chemin jusqu'au plus pres du but. Faux : il n'y arrive pas tout a fait. */
	bool Chemin(const FVector2D& A, const FVector2D& B, float R, bool bAmi, TArray<FVector2D>& Out);
	bool Proche(const FVector& P, float R, bool bAmi, FVector& Out);

	// --- Changer le monde ---
	const FMobaNoeud* Noeud(const FIntPoint& T); bool Cueilli(const FIntPoint& T) const;
	void Mine(const FIntPoint& T, uint8 Devient); void Cueille(const FIntPoint& T, double Jusqua); void Repousse(const FIntPoint& C); void Plante(const FIntPoint& T, uint8 Gise, double Jusqua);
	bool PeutPoser(int32 Genre, const FIntPoint& T, int32 Cap, FString* Pourquoi = nullptr);
	FMobaPiece* Pose(int32 Genre, const FIntPoint& T, int32 Cap, uint64 Qui, int32 Id = 0); void Retire(int32 Id);
	FMobaPiece* PieceEn(const FIntPoint& T, bool bSol = false) { const int32* I = Bloc.Find(T); if (!I && bSol) { I = Planche.Find(T); } return I ? Pieces.Find(*I) : nullptr; }
	/** Epreuves : une case bouchee puis rendue pendant un combat (pilier debout ou tombe) ; F : 0 la rend. */
	void Bouche(const FIntPoint& T, uint8 F); TMap<FIntPoint, uint8> Plus;
	void Laboure(const FIntPoint& T, bool bOui); void Touche(const FIntPoint& T, bool bSol, bool bReseau = true);
	void Recalcule(FMobaTroncon& X);
	/** Cases changees autour d'un troncon, pour redessiner sa dalle. */
	TMap<FIntPoint, uint8> Autour(const FIntPoint& C) const;
	/** Oublie les troncons que personne n'a regardes depuis un moment. */
	void Oublie(double Maintenant);
	double Maintenant = 0;
private:
	struct FNaissance { TUniquePtr<FMobaTroncon> T; std::atomic<bool> bFini{ false }; }; TMap<FIntPoint, TSharedPtr<FNaissance, ESPMode::ThreadSafe>> Naissances;
	mutable FIntPoint DC = FIntPoint(INT32_MAX, 0); mutable FMobaTroncon* DT = nullptr;
};
namespace Moba { extern FMobaMonde* GMonde; inline FMobaMonde* Monde() { return GMonde; } }