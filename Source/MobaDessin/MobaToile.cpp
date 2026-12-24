#include "MobaToile.h"
#include "CanvasRender.h"
#include "CanvasTypes.h"
#include "Containers/LockFreeList.h"
#include "EngineFontServices.h"
#include "Fonts/FontCache.h"
#include "Fonts/FontMeasure.h"
#include "GlobalShader.h"
#include "Math/Float16Color.h"
#include "Misc/App.h"
#include "Misc/Paths.h"
#include "Modules/ModuleManager.h"
#include "PipelineStateCache.h"
#include "RHIStaticStates.h"
#include "RenderResource.h"
#include "ShaderCore.h"
#include "ShaderParameterUtils.h"
#include "UnrealClient.h"

class FMobaDessin : public IModuleInterface
{
	virtual void StartupModule() override { AddShaderSourceDirectoryMapping(TEXT("/Moba"), FPaths::Combine(FPaths::ProjectDir(), TEXT("Shaders"))); }
};
IMPLEMENT_MODULE(FMobaDessin, MobaDessin)

// ================================================================= Programmes graphiques
class FMobaToileVS : public FGlobalShader
{
	DECLARE_GLOBAL_SHADER(FMobaToileVS);
public:
	FMobaToileVS() {}
	FMobaToileVS(const ShaderMetaType::CompiledShaderInitializerType& I) : FGlobalShader(I) { Passe.Bind(I.ParameterMap, TEXT("Passe"), SPF_Mandatory); }
	static bool ShouldCompilePermutation(const FGlobalShaderPermutationParameters& P) { return IsFeatureLevelSupported(P.Platform, ERHIFeatureLevel::SM5); }
	LAYOUT_FIELD(FShaderParameter, Passe);
};
class FMobaToilePS : public FGlobalShader
{
	DECLARE_GLOBAL_SHADER(FMobaToilePS);
public:
	FMobaToilePS() {}
	FMobaToilePS(const ShaderMetaType::CompiledShaderInitializerType& I) : FGlobalShader(I) { Image.Bind(I.ParameterMap, TEXT("Image")); ImageSampler.Bind(I.ParameterMap, TEXT("ImageSampler")); Courbe.Bind(I.ParameterMap, TEXT("Courbe")); }
	static bool ShouldCompilePermutation(const FGlobalShaderPermutationParameters& P) { return IsFeatureLevelSupported(P.Platform, ERHIFeatureLevel::SM5); }
	LAYOUT_FIELD(FShaderResourceParameter, Image);
	LAYOUT_FIELD(FShaderResourceParameter, ImageSampler);
	LAYOUT_FIELD(FShaderParameter, Courbe);
};
IMPLEMENT_GLOBAL_SHADER(FMobaToileVS, "/Moba/MobaToile.usf", "PointVS", SF_Vertex);
IMPLEMENT_GLOBAL_SHADER(FMobaToilePS, "/Moba/MobaToile.usf", "PointPS", SF_Pixel);

// ================================================================= Ce qui part vers la carte graphique
namespace
{
	struct FPoint { FVector2f P, UV; FFloat16Color C; float Genre; };
	struct FQuatre { FPoint P[4]; };
	/** L'ecran en 16 x 16 cases : un rectangle rejoint un envoi plus ancien de la meme image si rien n'a ete dessine entre-temps au meme endroit. */
	struct FEnvoi { const FTexture* Im = nullptr; int32 Nb = 0; uint16 Cases[16] = {}; };
	struct FDonnees { TArray<FQuatre> Q; TArray<uint16> De; TArray<FEnvoi> E; FMatrix44f Passe; };

	/** Les listes resservent d'une image a l'autre. */
	TLockFreePointerListUnordered<FDonnees, PLATFORM_CACHE_LINE_SIZE> Libres;
	TSharedPtr<FDonnees, ESPMode::ThreadSafe> Neuves()
	{
		FDonnees* D = Libres.Pop(); if (!D) { D = new FDonnees; }
		return TSharedPtr<FDonnees, ESPMode::ThreadSafe>(D, [](FDonnees* X) { X->Q.Reset(); X->De.Reset(); X->E.Reset(); Libres.Push(X); });
	}

	constexpr int32 MaxQ = 16383;
	class FMobaIndices : public FIndexBuffer
	{
		virtual void InitRHI(FRHICommandListBase& R) override
		{
			TArray<uint16> I; I.SetNumUninitialized(MaxQ * 6); for (int32 k = 0; k < MaxQ; ++k) { const uint16 V = uint16(k * 4); uint16* P = &I[k * 6]; P[0] = V; P[1] = V + 1; P[2] = V + 2; P[3] = V; P[4] = V + 2; P[5] = V + 3; }
			const FRHIBufferCreateDesc D = FRHIBufferCreateDesc::CreateIndex<uint16>(TEXT("MobaToile"), I.Num()).AddUsage(EBufferUsageFlags::Static).SetInitialState(ERHIAccess::VertexOrIndexBuffer).SetInitActionInitializer();
			TRHIBufferInitializer<uint16> X = R.CreateBufferInitializer(D); FMemory::Memcpy(X.GetWritableData(), I.GetData(), I.Num() * sizeof(uint16)); IndexBufferRHI = X.Finalize();
		}
	};
	TGlobalResource<FMobaIndices> GIndices;

	class FMobaPoints : public FRenderResource
	{
	public:
		FVertexDeclarationRHIRef D;
		virtual void InitRHI(FRHICommandListBase&) override
		{
			const uint16 L = sizeof(FPoint); FVertexDeclarationElementList E;
			E.Add(FVertexElement(0, STRUCT_OFFSET(FPoint, P), VET_Float2, 0, L)); E.Add(FVertexElement(0, STRUCT_OFFSET(FPoint, UV), VET_Float2, 1, L)); E.Add(FVertexElement(0, STRUCT_OFFSET(FPoint, C), VET_Half4, 2, L)); E.Add(FVertexElement(0, STRUCT_OFFSET(FPoint, Genre), VET_Float1, 3, L));
			D = PipelineStateCache::GetOrCreateVertexDeclaration(E);
		}
		virtual void ReleaseRHI() override { D.SafeRelease(); }
	};
	TGlobalResource<FMobaPoints> GPoints;

	void Envoie(FRHICommandList& R, const FDonnees& D, float Courbe)
	{
		const int32 N = D.Q.Num(); if (!N || !FApp::CanEverRender()) { return; }
		TArray<int32, TInlineAllocator<256>> Ou; int32 S = 0; for (const FEnvoi& E : D.E) { Ou.Add(S); S += E.Nb; }
		const FRHIBufferCreateDesc Desc = FRHIBufferCreateDesc::CreateVertex<FPoint>(TEXT("Interface"), N * 4).AddUsage(EBufferUsageFlags::Volatile).SetInitialState(ERHIAccess::VertexOrIndexBuffer).SetInitActionInitializer();
		TRHIBufferInitializer<FPoint> I = R.CreateBufferInitializer(Desc); FQuatre* V = reinterpret_cast<FQuatre*>(I.GetWritableData());
		{ TArray<int32, TInlineAllocator<256>> Va = Ou; for (int32 k = 0; k < N; ++k) { V[Va[D.De[k]]++] = D.Q[k]; } }
		const FBufferRHIRef B = I.Finalize();

		FGlobalShaderMap* M = GetGlobalShaderMap(GMaxRHIFeatureLevel); TShaderMapRef<FMobaToileVS> VS(M); TShaderMapRef<FMobaToilePS> PS(M);
		FGraphicsPipelineStateInitializer G; R.ApplyCachedRenderTargets(G); G.PrimitiveType = PT_TriangleList;
		G.BlendState = TStaticBlendState<CW_RGB, BO_Add, BF_SourceAlpha, BF_InverseSourceAlpha, BO_Add, BF_Zero, BF_One>::GetRHI(); G.RasterizerState = TStaticRasterizerState<FM_Solid, CM_None>::GetRHI(); G.DepthStencilState = TStaticDepthStencilState<false, CF_Always>::GetRHI();
		G.BoundShaderState.VertexDeclarationRHI = GPoints.D; G.BoundShaderState.VertexShaderRHI = VS.GetVertexShader(); G.BoundShaderState.PixelShaderRHI = PS.GetPixelShader(); SetGraphicsPipelineState(R, G, 0);
		{ FRHIBatchedShaderParameters& P = R.GetScratchShaderParameters(); SetShaderValue(P, VS->Passe, D.Passe); R.SetBatchedShaderParameters(VS.GetVertexShader(), P); }
		R.SetStreamSource(0, B, 0); bool bDebut = true;
		for (int32 e = 0; e < D.E.Num(); ++e)
		{
			const FEnvoi& E = D.E[e]; if (!E.Nb) { continue; }
			{ FRHIBatchedShaderParameters& P = R.GetScratchShaderParameters(); if (bDebut) { SetShaderValue(P, PS->Courbe, Courbe); bDebut = false; } SetTextureParameter(P, PS->Image, PS->ImageSampler, E.Im ? E.Im : GWhiteTexture); R.SetBatchedShaderParameters(PS.GetPixelShader(), P); }
			for (int32 k = 0; k < E.Nb; k += MaxQ) { const int32 Q = FMath::Min(MaxQ, E.Nb - k); R.DrawIndexedPrimitive(GIndices.IndexBufferRHI, (Ou[e] + k) * 4, 0, Q * 4, 0, Q * 2, 1); }
		}
	}
}

int32 FMobaToile::NbQuads = 0; int32 FMobaToile::NbLots = 0;

/** Ce que la toile du moteur garde jusqu'a la fin de l'image. */
class FMobaToileLot final : public FCanvasBaseRenderItem
{
public:
	TSharedPtr<FDonnees, ESPMode::ThreadSafe> D = Neuves(); float Kx = 1, Ky = 1;
	virtual bool Render_GameThread(const FCanvas* C, FCanvasRenderThreadScope& Portee) override
	{
		if (!D.IsValid() || !D->Q.Num()) { return false; } FMobaToile::NbQuads += D->Q.Num(); FMobaToile::NbLots += D->E.Num();
		Portee.AddPass(TEXT("Interface"), [X = MoveTemp(D), Courbe = 1.f / C->GetRenderTarget()->GetDisplayGamma()](FRHICommandList& R) { Envoie(R, *X, Courbe); }); return true;
	}
	virtual bool Render_RenderThread(FCanvasRenderContext& K, FMeshPassProcessorRenderState&, const FCanvas* C) override
	{
		if (!D.IsValid() || !D->Q.Num()) { return false; }
		K.AddPass(RDG_EVENT_NAME("Interface"), [X = MoveTemp(D), Courbe = 1.f / C->GetRenderTarget()->GetDisplayGamma()](FRHICommandList& R) { Envoie(R, *X, Courbe); }); return true;
	}
};

// ================================================================= Toile
void FMobaToile::Commence(FCanvas* C)
{
	Toile = C; Lot = nullptr; NbQuads = NbLots = 0; ++Image; if (C->GetDPIScale() != DPI) { DPI = C->GetDPIScale(); Mots.Reset(); }
	// Le moteur a vide ses planches de lettres : tout est a recomposer
	static uint32 Vidages = 0; static bool bSuit = false; if (!bSuit) { if (const TSharedPtr<FSlateFontCache> F = FEngineFontServices::Get().GetFontCache()) { F->OnReleaseResources().AddLambda([](const FSlateFontCache&) { ++Vidages; }); bSuit = true; } }
	if (Police != Vidages) { Police = Vidages; Mots.Reset(); }
	if (Image % 512 == 0) { for (auto It = Mots.CreateIterator(); It; ++It) { if (Image - It->Value.Vu > 1024) { It.RemoveCurrent(); } } }
}
void FMobaToile::Pose(const FTexture* Im, float Genre, const FVector2f* P, const FVector2f* UV, const FLinearColor& C)
{
	if (!Lot)
	{
		Lot = new FMobaToileLot; Toile->GetSortElement(Toile->TopDepthSortKey()).RenderBatchArray.Add(Lot);
		Lot->D->Passe = FMatrix44f(Toile->GetTransformStack().Top().GetMatrix()); const FIntPoint E = Toile->GetRenderTarget()->GetSizeXY(); Lot->Kx = 16.f * DPI / FMath::Max(1, E.X); Lot->Ky = 16.f * DPI / FMath::Max(1, E.Y);
	}
	FDonnees& D = *Lot->D; float X0 = P[0].X, X1 = X0, Y0 = P[0].Y, Y1 = Y0; for (int32 i = 1; i < 4; ++i) { X0 = FMath::Min(X0, P[i].X); X1 = FMath::Max(X1, P[i].X); Y0 = FMath::Min(Y0, P[i].Y); Y1 = FMath::Max(Y1, P[i].Y); }
	if (X1 * Lot->Kx < 0 || Y1 * Lot->Ky < 0 || X0 * Lot->Kx > 16 || Y0 * Lot->Ky > 16) { return; }      // hors de l'ecran
	const int32 A = FMath::Clamp((int32)(X0 * Lot->Kx), 0, 15), B = FMath::Clamp((int32)(X1 * Lot->Kx), 0, 15), Ya = FMath::Clamp((int32)(Y0 * Lot->Ky), 0, 15), Yb = FMath::Clamp((int32)(Y1 * Lot->Ky), 0, 15); const uint16 M = uint16((2u << B) - (1u << A));
	int32 k = D.E.Num() - 1;
	if (Im) { const int32 Fin = FMath::Max(0, k - 40); int32 Trouve = INDEX_NONE; for (; k >= Fin; --k) { const FEnvoi& E = D.E[k]; if (E.Im == Im || !E.Im) { Trouve = k; break; } bool bTouche = false; for (int32 y = Ya; y <= Yb && !bTouche; ++y) { bTouche = (E.Cases[y] & M) != 0; } if (bTouche) { break; } } k = Trouve; }
	if (k < 0) { k = D.E.AddDefaulted(); }
	FEnvoi& E = D.E[k]; if (Im) { E.Im = Im; } ++E.Nb; for (int32 y = Ya; y <= Yb; ++y) { E.Cases[y] |= M; }
	D.De.Add((uint16)k); FQuatre& Q = D.Q[D.Q.AddUninitialized()]; const FFloat16Color T(C); for (int32 i = 0; i < 4; ++i) { Q.P[i] = { P[i], UV[i], T, Genre }; }
}
void FMobaToile::Rect(const FTexture* Im, float X, float Y, float W, float H, float U0, float V0, float U1, float V1, const FLinearColor& C)
{
	const FVector2f P[4] = { { X, Y }, { X + W, Y }, { X + W, Y + H }, { X, Y + H } }, U[4] = { { U0, V0 }, { U1, V0 }, { U1, V1 }, { U0, V1 } }; Pose(Im, !Im ? 0 : Im->bGreyScaleFormat ? 3 : 1, P, U, C);
}
void FMobaToile::Quad(const FTexture* Im, const FVector2f* P, const FVector2f* UV, const FLinearColor& C, bool bOpaque) { Pose(Im, !Im ? 0 : bOpaque ? 4 : Im->bGreyScaleFormat ? 3 : 1, P, UV, C); }

// ================================================================= Texte
const FMobaToile::FMot& FMobaToile::Mot(uint64 Cle, const FSlateFontInfo& F, TFunctionRef<FString()> Lit)
{
	if (FMot* M = Mots.Find(Cle)) { M->Vu = Image; return *M; }
	FMot& M = Mots.Add(Cle); M.Vu = Image; const FString T = Lit(); FEngineFontServices& S = FEngineFontServices::Get(); M.Taille = FVector2D(S.GetFontMeasure()->Measure(T, F));
	const TSharedPtr<FSlateFontCache> Cache = S.GetFontCache(); if (!Cache.IsValid()) { return M; }
	// Meme calcul que FCanvasTextItem : une lettre apres l'autre, avec le rapprochement de chaque couple
	FCharacterList& Lettres = Cache->GetCharacterList(F, DPI); const float Haut = Lettres.GetMaxHeight(); float X = 0, Y = 0; TCHAR Avant = 0;
	for (int32 i = 0; i < T.Len(); ++i)
	{
		const TCHAR C = T[i]; if (C == '\n') { Y += Haut; X = 0; continue; }
		const FCharacterEntry E = Lettres.GetCharacter(C, F.FontFallback); const bool bBlanc = !E.Valid || FChar::IsWhitespace(C);
		if (!bBlanc)
		{
			if (i > 0) { const FCharacterEntry Pr = Lettres.GetCharacter(Avant, F.FontFallback); X += Lettres.GetKerning(Pr, E); }
			ISlateFontTexture* Tx = Cache->GetFontTexture(E.TextureIndex); const FTexture* Im = Tx->GetEngineTexture(); const float IX = 1.f / Im->GetSizeX(), IY = 1.f / Im->GetSizeY(), K = E.BitmapRenderScale;
			M.L.Add({ FVector2f(X + E.HorizontalOffset, Y - E.VerticalOffset + (E.GlobalDescender + Haut) / K) / DPI, FVector2f(E.USize * K, E.VSize * K) / DPI, FVector2f(E.StartU * IX, E.StartV * IY), FVector2f((E.StartU + E.USize) * IX, (E.StartV + E.VSize) * IY), Im, Tx->GetContentType() == ESlateFontAtlasContentType::Color });
		}
		X += E.XAdvance; Avant = C;
	}
	return M;
}
void FMobaToile::Ecrit(const FMot& M, float X, float Y, const FLinearColor& C, const FLinearColor* Ombre, float Decale)
{
	for (const FMot::FLettre& L : M.L)
	{
		const float A = X + L.P.X, B = Y + L.P.Y; const FVector2f U[4] = { L.U0, { L.U1.X, L.U0.Y }, L.U1, { L.U0.X, L.U1.Y } };
		auto Une = [&](float D, const FLinearColor& T) { const FVector2f P[4] = { { A + D, B + D }, { A + D + L.T.X, B + D }, { A + D + L.T.X, B + D + L.T.Y }, { A + D, B + D + L.T.Y } }; Pose(L.Im, L.bCouleur ? 1 : 2, P, U, T); };
		if (Ombre) { Une(Decale, *Ombre); } Une(0, L.bCouleur ? FLinearColor(1, 1, 1, C.A) : C);
	}
}