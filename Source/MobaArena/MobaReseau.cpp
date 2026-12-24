#include "MobaReseau.h"
#include "MobaArena.h"
#include "Async/Async.h"
#include "HAL/PlatformTime.h"
#include "IPAddress.h"
#include "Misc/Compression.h"
#include "Misc/SecureHash.h"
#include "SocketSubsystem.h"
#include "Sockets.h"

namespace
{
	constexpr int32 KPaquet = 1200, KFrag = 1040, KMorceau = 960, KFenetre = 48, KGarde = 128, KMaxImage = 1 << 20;
	uint32 Ms(double T) { return (uint32)(uint64)(T * 1000.0); }
	uint64 Hasard() { const FGuid G = FGuid::NewGuid(); const uint64 V = ((uint64)G.A << 32 | G.B) ^ ((uint64)G.D << 32 | G.C); return V ? V : 1; }
	TSharedPtr<FInternetAddr> Adresse(const FString& Ou)
	{
		FString H = Ou.TrimStartAndEnd(), Po; int32 Port = FMobaPrise::PortDefaut; if (H.Split(TEXT(":"), &H, &Po)) { Port = FCString::Atoi(*Po); }
		ISocketSubsystem* SS = ISocketSubsystem::Get(PLATFORM_SOCKETSUBSYSTEM); if (!SS || H.IsEmpty() || Port < 1 || Port > 65535) { return nullptr; }
		const FAddressInfoResult R = SS->GetAddressInfo(*H, nullptr, EAddressInfoFlags::Default, FNetworkProtocolTypes::IPv4, ESocketType::SOCKTYPE_Datagram);
		if (R.ReturnCode != SE_NO_ERROR || !R.Results.Num()) { return nullptr; }
		TSharedRef<FInternetAddr> A = R.Results[0].Address; A->SetPort(Port); return A;
	}
	// Un joueur venu par le relais a une adresse inventee, dans une plage qu'Internet n'emploie pas : son canal
	constexpr uint32 KPlage = 0xF0000000;
	enum ERelais : uint8 { RInscrit = 1, RInscritOk, RJoint, RJointOk, RInconnu, RDonnees };
	uint32 CanalDe(const FInternetAddr& A) { uint32 Ip = 0; A.GetIp(Ip); return (Ip & KPlage) == KPlage ? (Ip & 0xFFFF) << 16 | (uint32)(A.GetPort() & 0xFFFF) : 0; }
	bool Inventee(const FInternetAddr& A) { uint32 Ip = 0; A.GetIp(Ip); return (Ip & KPlage) == KPlage; }
	/** Difference de deux suites d'octets de meme longueur : tant d'octets pareils, tant de changes, et leurs valeurs. */
	void Ecart(const TArray<uint8>& Avant, const TArray<uint8>& Apres, FMobaPli& P)
	{
		const int32 N = Apres.Num(); int32 i = 0;
		while (i < N)
		{
			uint32 Z = 0; while (i < N && Avant[i] == Apres[i]) { ++i; ++Z; }
			int32 D = i; uint32 C = 0; int32 Pareils = 0;
			while (i < N) { if (Avant[i] == Apres[i]) { if (++Pareils > 2) { i -= 2; break; } } else { Pareils = 0; } ++i; }
			if (i >= N) { i = N; } C = i - D; while (C > 0 && Avant[D + C - 1] == Apres[D + C - 1]) { --C; } i = D + C;
			P.Var(Z); P.Var(C); if (C) { P.O.Append(Apres.GetData() + D, C); }
			if (!C) { break; }
		}
	}
	/** La meme chose pour les petites suites, ou seuls deux ou trois octets bougent (une unite qui marche) : quels paquets de huit octets, puis quels octets, puis leurs valeurs. Deux fois plus court. */
	constexpr int32 KPetit = 256;
	void EcartFin(const TArray<uint8>& Avant, const TArray<uint8>& Apres, FMobaPli& P)
	{
		const int32 N = Apres.Num(); uint8 M[KPetit / 8] = {}; uint32 G = 0; for (int32 i = 0; i < N; ++i) { if (Avant[i] != Apres[i]) { M[i >> 3] |= 1 << (i & 7); G |= 1u << (i >> 3); } } P.Var(G);
		for (int32 g = 0; g < KPetit / 8; ++g) { if (M[g]) { P.V(M[g]); for (int32 k = 0; k < 8; ++k) { if (M[g] >> k & 1) { P.O.Add(Apres[g * 8 + k]); } } } }
	}
	bool AppliqueFin(const TArray<uint8>& Avant, FMobaPli& P, TArray<uint8>& Apres)
	{
		Apres = Avant; const int32 N = Apres.Num(); uint32 G = 0; P.Var(G); if (P.bErr || N > KPetit) { return false; }
		for (int32 g = 0; g < KPetit / 8; ++g) { if (!(G >> g & 1)) { continue; } uint8 M = 0; P.V(M); for (int32 k = 0; k < 8; ++k) { if (M >> k & 1) { if (g * 8 + k >= N) { return false; } P.V(Apres[g * 8 + k]); } } if (P.bErr) { return false; } }
		return true;
	}
	bool Applique(const TArray<uint8>& Avant, FMobaPli& P, TArray<uint8>& Apres)
	{
		Apres = Avant; const int32 N = Apres.Num(); int32 i = 0;
		while (i < N)
		{
			uint32 Z = 0, C = 0; P.Var(Z); P.Var(C); if (P.bErr || Z > (uint32)(N - i) || C > (uint32)(N - i) - Z) { return false; }
			i += Z; if (C) { P.Brut(Apres.GetData() + i, C); i += C; } if (P.bErr) { return false; } if (!C) { break; }
		}
		return true;
	}
}

// ---------------------------------------------------------------- Pli
void FMobaPli::Var(uint32& X)
{
	if (!bLit) { uint32 U = X; while (U >= 128) { O.Add((uint8)(U | 128)); U >>= 7; } O.Add((uint8)U); return; }
	X = 0; for (int32 D = 0; D < 35; D += 7) { uint8 B0 = 0; V(B0); if (bErr) { X = 0; return; } X |= (uint32)(B0 & 127) << D; if (!(B0 & 128)) { return; } } bErr = true; X = 0;
}
void FMobaPli::Txt(FString& S, int32 Max)
{
	if (!bLit) { const FTCHARToUTF8 U(*S.Left(Max)); uint32 Nb = U.Length(); Var(Nb); O.Append((const uint8*)U.Get(), Nb); return; }
	uint32 Nb = 0; Var(Nb); S.Reset(); if (bErr || Nb > (uint32)Max * 4 || Nb > (uint32)(N - P)) { bErr = true; return; }
	const FUTF8ToTCHAR U((const ANSICHAR*)(L + P), Nb); S = FString(U.Length(), U.Get()); P += Nb; S.ReplaceCharInline(TEXT('\n'), TEXT(' ')); S.ReplaceCharInline(TEXT('\r'), TEXT(' ')); if (S.Len() > Max) { S.LeftInline(Max); }
}
void FMobaPli::Tab(TArray<uint8>& T, int32 Max)
{
	uint32 Nb = T.Num(); Var(Nb); if (!bLit) { O.Append(T); return; }
	T.Reset(); if (bErr || Nb > (uint32)Max || Nb > (uint32)(N - P)) { bErr = true; return; } T.Append(L + P, (int32)Nb); P += Nb;
}
void FMobaAffiche::Plie(FMobaPli& A) { A.V(Version); A.Txt(Nom, 48); A.V(Carte); A.V(Joueurs); A.V(Places); A.V(Phase); A.Txt(Mods, 120); }

// ---------------------------------------------------------------- Liaison
FString FMobaLien::Adresse() const { return A.IsValid() ? A->ToString(true) : FString(); }
uint32 FMobaLien::Canal() const { return A.IsValid() ? CanalDe(*A) : 0; }
void FMobaLien::Dis(const TArray<uint8>& M)
{
	int32 D = 0; do { FPart Q; Q.Id = ProchainId++; const int32 Nb = FMath::Min(KMorceau, M.Num() - D); Q.O.Append(M.GetData() + D, Nb); D += Nb; Q.bSuite = D < M.Num(); Partants.Add(MoveTemp(Q)); } while (D < M.Num());
}
void FMobaLien::Evenement(uint32 T, const TSharedPtr<TArray<uint8>>& O) { if (O.IsValid() && O->Num() < 700 && Evts.Num() < 400) { Evts.Add({ ++NoEvt, T, O }); } }
FMobaImage* FMobaLien::Cherche(uint32 Q) const { for (const TSharedPtr<FMobaImage>& I : Images) { if (I->Seq == Q) { return I.Get(); } } return nullptr; }

void FMobaLien::Montre(uint32 T, TArray<FMobaEntite>&& E)
{
	TSharedPtr<FMobaImage> I = MakeShared<FMobaImage>(); I->Seq = ++Seq; I->T = T; I->E = MoveTemp(E);
	const FMobaImage* Base = Accuse && Seq - Accuse < (uint32)KGarde - 4 ? Cherche(Accuse) : nullptr;
	// Tete de chaque chose : son numero moins le precedent, et ce qui suit (0 octets changes, 1 suites d'octets changees, 2 tout, 3 disparue). Zero : fini
	FMobaPli P; uint32 Prec = 0; auto Tete = [&](uint32 Id, uint32 Op) { uint32 D = (Id - Prec) << 2 | Op; Prec = Id; P.Var(D); };
	static const TArray<FMobaEntite> Vide; const TArray<FMobaEntite>& X = Base ? Base->E : Vide; const TArray<FMobaEntite>& Y = I->E;
	for (int32 a = 0, b = 0; a < X.Num() || b < Y.Num(); )
	{
		if (b >= Y.Num() || (a < X.Num() && X[a].Id < Y[b].Id)) { Tete(X[a].Id, 3); ++a; continue; }
		if (a >= X.Num() || Y[b].Id < X[a].Id) { Tete(Y[b].Id, 2); P.Tab(*Y[b].O, 1 << 16); ++b; continue; }
		const TArray<uint8>& Av = *X[a].O; const TArray<uint8>& Ap = *Y[b].O;
		if (X[a].O != Y[b].O && Av != Ap) { if (Av.Num() == Ap.Num()) { const bool bFin = Ap.Num() <= KPetit; Tete(Y[b].Id, bFin ? 0 : 1); if (bFin) { EcartFin(Av, Ap, P); } else { Ecart(Av, Ap, P); } } else { Tete(Y[b].Id, 2); P.Tab(*Y[b].O, 1 << 16); } }
		++a; ++b;
	}
	uint32 Zero = 0; P.Var(Zero);
	// Effets : repetes tant qu'on ignore s'ils sont arrives, oublies s'ils sont trop vieux pour etre joues
	Evts.RemoveAll([T](const FMobaEvt& V) { return T - V.T > (uint32)(700 * Tics); });
	int32 Oct = 0; uint32 Nb = 0; for (const FMobaEvt& V : Evts) { Oct += V.O->Num() + 6; if (Oct > 24000) { break; } ++Nb; }
	P.Var(Nb); if (Nb) { uint32 N0 = Evts[0].No; P.Var(N0); }
	for (uint32 i = 0; i < Nb; ++i) { uint32 Dn = Evts[i].No - Evts[0].No, Dt = T - Evts[i].T; P.Var(Dn); P.Var(Dt); P.Tab(*Evts[i].O, 700); I->DernierEvt = Evts[i].No; }
	if (!Nb) { I->DernierEvt = NoEvt; }
	// Compression, puis decoupe
	TArray<uint8> C; bool bComp = false;
	if (P.O.Num() > 500) { int32 Tc = FCompression::CompressMemoryBound(NAME_Zlib, P.O.Num()); C.SetNumUninitialized(Tc + 4); const uint32 Brut = P.O.Num(); FMemory::Memcpy(C.GetData(), &Brut, 4); if (FCompression::CompressMemory(NAME_Zlib, C.GetData() + 4, Tc, P.O.GetData(), P.O.Num(), COMPRESS_BiasSpeed) && Tc + 4 < P.O.Num()) { C.SetNum(Tc + 4); bComp = true; } }
	const TArray<uint8>& Corps = bComp ? C : P.O; const int32 Mor = FMath::DivideAndRoundUp(FMath::Max(1, Corps.Num()), KFrag);
	Frags.Reset(); if (Mor <= 255) { for (int32 i = 0; i < Mor; ++i) { FFrag F; F.Seq = Seq; F.Base = Base ? Base->Seq : 0; F.T = T; F.I = i; F.Nb = Mor; F.bComp = bComp; F.O.Append(Corps.GetData() + i * KFrag, FMath::Min(KFrag, Corps.Num() - i * KFrag)); Frags.Add(MoveTemp(F)); } }
	Images.Add(I); while (Images.Num() > KGarde) { Images.RemoveAt(0); }
}

void FMobaLien::Recoit(FMobaPli& P, double Now)
{
	uint32 T = 0, Echo = 0, Fiable = 0, Im = 0; uint16 Garde = 0; P.V(T); P.V(Echo); P.V(Garde); P.V(Fiable); P.V(Im); if (P.bErr) { return; }
	Vu = Now; LuT = T; LuQuand = Now;
	if (Echo) { const float R = (float)(int32)(Ms(Now) - Echo - Garde); if (R >= 0 && R < 5000) { Ping = Ping <= 0 ? R : FMath::Lerp(Ping, R, 0.1f); } }
	if (Fiable <= ProchainId) { Partants.RemoveAll([Fiable](const FPart& Q) { return Q.Id < Fiable; }); }
	if (Im > Accuse && Im <= Seq) { Accuse = Im; if (const FMobaImage* I = Cherche(Im)) { const uint32 D = I->DernierEvt; Evts.RemoveAll([D](const FMobaEvt& V) { return V.No <= D; }); } Images.RemoveAll([Im](const TSharedPtr<FMobaImage>& X) { return X->Seq < Im; }); }
	uint8 Nb = 0; P.V(Nb);
	for (int32 i = 0; i < Nb && !P.bErr; ++i)
	{
		FPart Q; P.V(Q.Id); P.B(Q.bSuite); P.Tab(Q.O, KMorceau); if (P.bErr) { return; } bAccuser = true;
		if (Q.Id >= Attendu && Q.Id < Attendu + 4 * KFenetre && !Avance.Contains(Q.Id)) { const uint32 Id = Q.Id; Avance.Add(Id, MoveTemp(Q)); }
	}
	Assemble();
	uint8 bF = 0; P.V(bF); if (!bF || P.bErr) { return; }
	FFrag F; P.V(F.Seq); P.V(F.Base); P.V(F.T); P.V(F.I); P.V(F.Nb); P.B(F.bComp); P.Tab(F.O, KFrag); if (P.bErr || !F.Nb || F.I >= F.Nb || F.Seq <= Decode) { return; }
	if (F.Seq > RecSeq) { RecSeq = F.Seq; Rec.Reset(); } if (F.Seq != RecSeq || (Rec.Num() && Rec[0].Nb != F.Nb)) { return; }
	for (const FFrag& G : Rec) { if (G.I == F.I) { return; } } Rec.Add(F); if (Rec.Num() < F.Nb) { return; }
	Rec.Sort([](const FFrag& X, const FFrag& Y) { return X.I < Y.I; }); TArray<uint8> Corps; for (const FFrag& G : Rec) { Corps.Append(G.O); } Rec.Reset();
	if (F.bComp)
	{
		uint32 Brut = 0; if (Corps.Num() < 5) { return; } FMemory::Memcpy(&Brut, Corps.GetData(), 4); if (!Brut || Brut > (uint32)KMaxImage) { return; }
		TArray<uint8> D; D.SetNumUninitialized(Brut); if (!FCompression::UncompressMemory(NAME_Zlib, D.GetData(), Brut, Corps.GetData() + 4, Corps.Num() - 4)) { return; } Corps = MoveTemp(D);
	}
	if (Lis(F, Corps)) { Decode = F.Seq; bAccuser = true; }
}
void FMobaLien::Assemble()
{
	while (FPart* Q = Avance.Find(Attendu))
	{
		Morceaux.Append(Q->O); const bool bS = Q->bSuite; Avance.Remove(Attendu++); if (Morceaux.Num() > 8 << 20) { Morceaux.Reset(); }
		if (!bS) { Arrives.Add(MoveTemp(Morceaux)); Morceaux.Reset(); }
	}
}
bool FMobaLien::Lis(const FFrag& F, const TArray<uint8>& Corps)
{
	const FMobaImage* Base = F.Base ? Cherche(F.Base) : nullptr; if (F.Base && !Base) { return false; }
	TSharedPtr<FMobaImage> I = MakeShared<FMobaImage>(); I->Seq = F.Seq; I->T = F.T; FMobaPli P(Corps); uint32 Id = 0; int32 a = 0; static const TArray<FMobaEntite> Vide; const TArray<FMobaEntite>& X = Base ? Base->E : Vide;
	while (true)
	{
		uint32 D = 0; P.Var(D); if (P.bErr) { return false; } if (!D) { break; } Id += D >> 2; const uint32 Op = D & 3;
		while (a < X.Num() && X[a].Id < Id) { I->E.Add(X[a++]); }
		const bool bLa = a < X.Num() && X[a].Id == Id; if (Op == 3) { if (bLa) { ++a; } continue; }
		FMobaEntite E; E.Id = Id; E.O = MakeShared<TArray<uint8>>();
		if (Op < 2) { if (!bLa || !(Op ? Applique(*X[a].O, P, *E.O) : AppliqueFin(*X[a].O, P, *E.O))) { return false; } } else { P.Tab(*E.O, 1 << 16); } if (P.bErr) { return false; }
		if (bLa) { ++a; } I->E.Add(MoveTemp(E)); if (I->E.Num() > 4000) { return false; }
	}
	while (a < X.Num()) { I->E.Add(X[a++]); }
	uint32 Nb = 0, N0 = 0; P.Var(Nb); if (Nb > 500) { return false; } if (Nb) { P.Var(N0); }
	for (uint32 i = 0; i < Nb && !P.bErr; ++i) { uint32 Dn = 0, Dt = 0; FMobaEvt V; V.O = MakeShared<TArray<uint8>>(); P.Var(Dn); P.Var(Dt); P.Tab(*V.O, 700); V.No = N0 + Dn; V.T = F.T - Dt; if (!P.bErr && V.No > EvtVu) { EvtVu = V.No; I->Evt.Add(V); } }
	if (P.bErr) { return false; }
	Images.Add(I); while (Images.Num() > KGarde) { Images.RemoveAt(0); } Neuves.Add(I); return true;
}

// ---------------------------------------------------------------- Prise
const TCHAR* FMobaPrise::Patiente = TEXT("patiente");
FMobaPrise::FMobaPrise() { for (int32 i = 0; i < 4; ++i) { const uint64 V = Hasard(); FMemory::Memcpy(Secret + i * 8, &V, 8); } }
FMobaPrise::~FMobaPrise() { Ferme(); }

bool FMobaPrise::Prise(int32 Port)
{
	ISocketSubsystem* SS = ISocketSubsystem::Get(PLATFORM_SOCKETSUBSYSTEM); if (!SS) { return false; }
	S = SS->CreateSocket(NAME_DGram, TEXT("Moba"), FNetworkProtocolTypes::IPv4); if (!S) { return false; }
	int32 T = 0; S->SetReceiveBufferSize(4 << 20, T); S->SetSendBufferSize(2 << 20, T); S->SetNonBlocking(true); S->SetBroadcast(true); S->SetRecvErr(false);
	TSharedRef<FInternetAddr> A = SS->CreateInternetAddr(FNetworkProtocolTypes::IPv4); A->SetAnyAddress(); A->SetPort(Port);
	if (!S->Bind(*A)) { SS->DestroySocket(S); S = nullptr; return false; } MonPort = S->GetPortNo(); return true;
}
bool FMobaPrise::Ouvre(int32 Port) { Ferme(); bServeur = true; if (!Prise(Port)) { Motif = FString::Printf(TEXT("Le port %d est déjà pris"), Port); return false; } return true; }
void FMobaPrise::Rejoint(const FString& Ou, TFunction<TArray<uint8>(uint64, const FSHAHash&)> Entree, const TArray<uint8>& JetonRelais)
{
	Ferme(); bServeur = false; bRefus = false; JetonR = JetonRelais.Num() == 16 ? JetonRelais : TArray<uint8>(); Presente = MoveTemp(Entree); MonEntree.Reset(); MonNonce = Hasard(); bTemoin = false; Motif.Reset(); Depart = Relance = 0; Cible = nullptr;
	if (!Prise(0)) { Etat = 3; Motif = TEXT("Le réseau de cet ordinateur ne répond pas"); return; }
	Etat = 1; Resout = Async(EAsyncExecution::ThreadPool, [Ou]() { return Adresse(Ou); });
}
void FMobaPrise::Ferme(const FString& Adieu)
{
	if (S)
	{
		for (const TSharedPtr<FMobaLien>& L : Liens) { if (L->A.IsValid()) { for (int32 i = 0; i < 3; ++i) { Repond(Adieux, 0, *L->A, Adieu, L->Cle); } } }
		S->Close(); if (ISocketSubsystem* SS = ISocketSubsystem::Get(PLATFORM_SOCKETSUBSYSTEM)) { SS->DestroySocket(S); } S = nullptr;
	}
	Liens.Reset(); Etat = 0; Demandes.Reset(); AChercher.Reset(); Trouves.Reset(); JetonR.Reset(); Relais = nullptr; ResoutR.Reset(); bRelais = false; RelaisT = 0; Inconnus = 0;
}
void FMobaPrise::Envoie(const TArray<uint8>& O, const FInternetAddr& Vers)
{
	int32 Nb = 0; if (!S) { return; }
	if (Inventee(Vers)) { if (!Relais.IsValid()) { return; } FMobaPli P; uint32 Si = SigneRelais, C = CanalDe(Vers); uint8 G = RDonnees; P.O.Reserve(O.Num() + 9); P.V(Si); P.V(G); P.V(C); P.O.Append(O); S->SendTo(P.O.GetData(), P.O.Num(), Nb, *Relais); return; }
	S->SendTo(O.GetData(), O.Num(), Nb, Vers);
}

// ---------------------------------------------------------------- Relais
void FMobaPrise::Relaie(const FString& Ou, const TArray<uint8>& Jeton)
{
	if (!bServeur || !S || Jeton.Num() != 16) { return; } JetonR = Jeton; Relais = nullptr; bRelais = false; RelaisT = 0; Inconnus = 0; ResoutR = Async(EAsyncExecution::ThreadPool, [Ou]() { return Adresse(Ou); });
}
/** Se fait connaitre : souvent tant qu'il n'a pas repondu, puis de temps en temps, au cas ou la box aurait change de port. */
void FMobaPrise::Annonce(double Now)
{
	if (JetonR.Num() != 16) { return; } if (ResoutR.IsValid() && ResoutR.IsReady()) { Relais = ResoutR.Get(); ResoutR.Reset(); } if (!Relais.IsValid() || Now - RelaisT < (bRelais ? 5 : 0.4)) { return; }
	RelaisT = Now; FMobaPli P; uint32 Si = SigneRelais, T = Ms(Now), Z = 0; uint8 G = bServeur ? RInscrit : RJoint; P.V(Si); P.V(G); P.Brut(JetonR.GetData(), 16); P.V(T); P.V(Z); P.O.AddZeroed(FMath::Max(0, 64 - P.O.Num())); int32 Nb = 0; if (S) { S->SendTo(P.O.GetData(), P.O.Num(), Nb, *Relais); }
}
void FMobaPrise::DuRelais(const uint8* D, int32 N, double Now)
{
	const uint8 G = D[4]; if (G == (bServeur ? RInscritOk : RJointOk)) { if (!bRelais) { bRelais = true; Relance = 0; } Inconnus = 0; return; }
	if (G == RInconnu) { if (++Inconnus >= 6 && !bServeur && Etat == 1) { Etat = 3; Motif = TEXT("Cette partie n'est plus ouverte"); } else if (Inconnus >= 6) { bRelais = false; } return; }
	if (G != RDonnees || !bServeur || N < 14) { return; }
	uint32 C = 0; FMemory::Memcpy(&C, D + 5, 4); TSharedRef<FInternetAddr> De = ISocketSubsystem::Get(PLATFORM_SOCKETSUBSYSTEM)->CreateInternetAddr(FNetworkProtocolTypes::IPv4); De->SetIp(KPlage | C >> 16); De->SetPort((int32)(C & 0xFFFF)); Traite(D + 9, N - 9, De, Now);
}

FSHAHash FMobaPrise::Marque(const FInternetAddr& De, uint64 Nonce, int64 Tranche) const
{
	FMobaPli P; FString A = De.ToString(true); P.Txt(A, 80); P.V(Nonce); P.V(Tranche); FSHAHash H; FSHA1::HMACBuffer(Secret, sizeof(Secret), P.O.GetData(), P.O.Num(), H.Hash); return H;
}

void FMobaPrise::Repond(EGenre G, uint64 Nonce, const FInternetAddr& Vers, const FString& Texte, uint64 Cle)
{
	FMobaPli P; uint32 Si = Signe; uint8 Ge = G; FString T = Texte; P.V(Si); P.V(Ge); if (G == Adieux) { P.V(Cle); } else { P.V(Nonce); if (G == Admis) { P.V(Cle); } } P.Txt(T, 200); Envoie(P.O, Vers);
}
void FMobaPrise::Chasse(FMobaLien& L, const FString& Pourquoi)
{
	if (L.A.IsValid()) { for (int32 i = 0; i < 3; ++i) { Repond(Adieux, 0, *L.A, Pourquoi, L.Cle); } } if (Parti) { Parti(L, Pourquoi); }
	Liens.RemoveAll([&L](const TSharedPtr<FMobaLien>& X) { return X.Get() == &L; });
}

void FMobaPrise::Traite(const uint8* D, int32 N, const TSharedRef<FInternetAddr>& De, double Now)
{
	FMobaPli P(D, N); uint32 Si = 0; uint8 G = 0; P.V(Si); P.V(G); if (P.bErr || Si != Signe) { return; }
	if (G == Donnees)
	{
		uint64 C = 0; P.V(C); if (!C) { return; }
		for (const TSharedPtr<FMobaLien>& L : Liens) { if (L->Cle == C) { if (bServeur && !(*L->A == *De)) { L->A = De->Clone(); } const TSharedPtr<FMobaLien> K = L; K->Recus += N; K->Recoit(P, Now); return; } }
		return;
	}
	if (G == Adieux)
	{
		uint64 C = 0; FString T; P.V(C); P.Txt(T, 200); if (!C) { return; } const TSharedPtr<FMobaLien>* Q = Liens.FindByPredicate([C](const TSharedPtr<FMobaLien>& X) { return X->Cle == C; }); if (!Q) { return; }
		// Ses derniers messages d'abord : « ferme le monde » arrive juste avant l'adieu
		const TSharedPtr<FMobaLien> L = *Q; Livre(L); if (!Liens.Contains(L)) { return; } Liens.Remove(L); if (!bServeur) { Etat = 3; Motif = T.IsEmpty() ? FString(TEXT("Le serveur a fermé la partie")) : T; } if (Parti) { Parti(*L, T); } return;
	}
	uint64 No = 0;
	if (bServeur)
	{
		// Au plus 200 demandes d'inconnus par seconde : au-dela, on se tait
		if (Now - SeauT > 1) { SeauT = Now; Seau = 0; } if (++Seau > 200) { return; }
		if (G == QuiVive) { P.V(No); if (P.bErr || N < 120 || !Affiche) { return; } FMobaAffiche A; A.Version = Version; Affiche(A); FMobaPli Q; uint32 S2 = Signe; uint8 V = Voici; Q.V(S2); Q.V(V); Q.V(No); A.Plie(Q); Envoie(Q.O, *De); return; }
		const int64 Tr = (int64)(Now / 30);
		if (G == Bonjour) { uint16 Ve = 0; P.V(Ve); P.V(No); if (P.bErr || N < 60) { return; } if (Ve != Version) { Repond(Refus, No, *De, TEXT("Ce serveur utilise une autre version du jeu")); return; } FMobaPli Q; uint32 S2 = Signe; uint8 V = Temoin; Q.V(S2); Q.V(V); Q.V(No); FSHAHash H = Marque(*De, No, Tr); Q.Brut(H.Hash, 20); Q.V(Identite); Envoie(Q.O, *De); return; }
		if (G == Entre)
		{
			FSHAHash T; TArray<uint8> E; P.V(No); P.Brut(T.Hash, 20); P.Tab(E, 1000); if (P.bErr || !(T == Marque(*De, No, Tr) || T == Marque(*De, No, Tr - 1))) { return; }
			for (const TSharedPtr<FMobaLien>& L : Liens) { if (L->Nonce == No && *L->A == *De) { Repond(Admis, No, *De, FString(), L->Cle); return; } }
			TSharedPtr<FMobaLien> L = MakeShared<FMobaLien>(); L->A = De->Clone(); L->Nonce = No; L->Cle = Hasard(); L->Vu = Now; L->Temoin = T; FMobaPli Q(E); const FString Non = Accueille ? Accueille(*L, Q) : FString(); if (Non == Patiente) { return; }
			if (!Non.IsEmpty()) { Repond(Refus, No, *De, Non); return; } Liens.Add(L); Repond(Admis, No, *De, FString(), L->Cle);
		}
		return;
	}
	P.V(No); if (P.bErr) { return; }
	if (G == Voici) { if (No != DemandeN) { return; } FMobaAffiche A; A.Plie(P); if (P.bErr) { return; } A.Adresse = De->ToString(true); const double* Q = Demandes.Find(A.Adresse); A.Ping = (float)((Now - (Q ? *Q : DemandeT)) * 1000); A.Vu = Now; A.Tour = No; if (const FMobaAffiche* Av = Trouves.Find(A.Adresse); Av && Av->Tour == No) { A.Ping = FMath::Min(A.Ping, Av->Ping); } if (Trouves.Num() < 200) { Trouves.Add(A.Adresse, A); } return; }
	if (Etat != 1 || No != MonNonce || !Cible.IsValid() || !(*Cible == *De)) { return; }
	if (G == Temoin && !bTemoin) { uint64 Srv = 0; P.Brut(MonTemoin.Hash, 20); P.V(Srv); if (!P.bErr) { bTemoin = true; Relance = 0; if (Presente) { MonEntree = Presente(Srv, MonTemoin); } } }
	else if (G == Refus) { P.Txt(Motif, 200); Etat = 3; bRefus = true; }
	else if (G == Admis) { uint64 C = 0; P.V(C); if (!P.bErr && C) { TSharedPtr<FMobaLien> L = MakeShared<FMobaLien>(); L->A = De->Clone(); L->Cle = C; L->Vu = Now; L->bAccuser = true; Liens = { L }; Etat = 2; } }
}

void FMobaPrise::Lit(double Now)
{
	if (!S) { return; } ISocketSubsystem* SS = ISocketSubsystem::Get(PLATFORM_SOCKETSUBSYSTEM); uint8 T[2048]; int32 Nb = 0; TSharedRef<FInternetAddr> De = SS->CreateInternetAddr(FNetworkProtocolTypes::IPv4);
	for (int32 i = 0; i < 6000; ++i) { uint32 En = 0; if (!S->HasPendingData(En)) { break; } if (S->RecvFrom(T, sizeof(T), Nb, *De) && Nb > 0) { uint32 Si = 0; if (Nb >= 5) { FMemory::Memcpy(&Si, T, 4); } if (Si == SigneRelais) { if (Relais.IsValid() && *Relais == *De) { DuRelais(T, Nb, Now); } } else if (!Inventee(*De)) { Traite(T, Nb, De, Now); } } if (!S) { return; } }
}

void FMobaPrise::Ecoule(FMobaLien& L, double Now)
{
	const double Renvoi = FMath::Clamp(L.Ping * 0.0015, 0.06, 0.6); int32 iF = 0, iM = 0; bool bUn = L.bAccuser || Now - L.Envoi > (bServeur ? 0.1 : 0.033);
	for (int32 Tour = 0; Tour < 300; ++Tour)
	{
		const FMobaLien::FFrag* F = L.Frags.IsValidIndex(iF) ? &L.Frags[iF++] : nullptr; int32 Place = KPaquet - 48 - (F ? F->O.Num() + 24 : 0);
		TArray<FMobaLien::FPart*, TInlineAllocator<16>> M;
		// Un ordre tient en quelques octets : il part trois fois a 25 ms d'ecart, qu'on le sache arrive ou non. Un paquet perdu ne retarde alors presque rien
		for (; iM < FMath::Min(L.Partants.Num(), KFenetre) && M.Num() < 200; ++iM) { FMobaLien::FPart& Q = L.Partants[iM]; if (Q.T > 0 && Now - Q.T < (!bServeur && Q.Fois < 3 && Q.O.Num() < 64 ? FMath::Min(Renvoi, 0.025) : Renvoi)) { continue; } if (Q.O.Num() + 8 > Place) { break; } Place -= Q.O.Num() + 8; Q.T = Now; ++Q.Fois; M.Add(&Q); }
		if (!F && !M.Num() && !bUn) { if (iM < FMath::Min(L.Partants.Num(), KFenetre)) { bUn = false; } break; }
		FMobaPli P; uint32 Si = Signe, T = FMath::Max(1u, Ms(Now)), Im = L.Decode; uint8 G = Donnees, Nb = M.Num(), bF = F ? 1 : 0; uint16 Garde = (uint16)FMath::Clamp((Now - L.LuQuand) * 1000, 0.0, 60000.0); uint64 C = L.Cle;
		P.V(Si); P.V(G); P.V(C); P.V(T); P.V(L.LuT); P.V(Garde); P.V(L.Attendu); P.V(Im); P.V(Nb);
		for (FMobaLien::FPart* Q : M) { P.V(Q->Id); P.B(Q->bSuite); P.Tab(Q->O, KMorceau); }
		P.V(bF); if (F) { FMobaLien::FFrag X = *F; P.V(X.Seq); P.V(X.Base); P.V(X.T); P.V(X.I); P.V(X.Nb); P.B(X.bComp); P.Tab(X.O, KFrag); }
		Envoie(P.O, *L.A); L.Envoyes += P.O.Num(); L.Envoi = Now; bUn = L.bAccuser = false;
	}
	L.Frags.Reset();
}

/** Remet les messages arrives, dans l'ordre. */
void FMobaPrise::Livre(const TSharedPtr<FMobaLien>& L) { for (int32 m = 0; m < L->Arrives.Num() && Liens.Contains(L); ++m) { const TArray<uint8> O = MoveTemp(L->Arrives[m]); FMobaPli P(O); if (Message) { Message(*L, P); } } L->Arrives.Reset(); }
void FMobaPrise::Pousse() { if (S) { const double Now = FPlatformTime::Seconds(); for (const TSharedPtr<FMobaLien>& L : Liens) { Ecoule(*L, Now); } } }
double FMobaPrise::Silence(double Now) const { return Etat == 2 && Liens.Num() ? FMath::Max(0.0, Now - Liens[0]->Vu) : 0; }

void FMobaPrise::Passe(double Now, bool bEnvoie)
{
	Lit(Now);
	for (int32 i = 0; i < Liens.Num(); ++i)
	{
		const TSharedPtr<FMobaLien> L = Liens[i];
		Livre(L);
		if (L->Neuves.Num()) { TArray<TSharedPtr<FMobaImage>> Ne = MoveTemp(L->Neuves); L->Neuves.Reset(); if (Image) { for (const TSharedPtr<FMobaImage>& I : Ne) { Image(I); } } }
	}
	for (int32 i = Liens.Num() - 1; i >= 0; --i)
	{
		if (!Liens.IsValidIndex(i) || Now - Liens[i]->Vu < Patience) { continue; }
		const TSharedPtr<FMobaLien> L = Liens[i]; Liens.RemoveAt(i); if (!bServeur) { Etat = 3; Motif = TEXT("La liaison avec le serveur est perdue"); } if (Parti) { Parti(*L, TEXT("silence")); }
	}
	if (!S) { return; } if (!bServeur && JetonR.Num() && !Relais.IsValid() && Cible.IsValid()) { Relais = Cible; } Annonce(Now); const bool bVia = JetonR.Num() == 16;
	if (Etat == 1)
	{
		if (Depart <= 0) { Depart = Now; } if (Now - Depart > (bVia ? 25 : 10)) { Etat = 3; Motif = TEXT("Le serveur ne répond pas"); }
		if (!Cible.IsValid() && Resout.IsValid() && Resout.IsReady()) { Cible = Resout.Get(); Resout.Reset(); if (!Cible.IsValid()) { Etat = 3; Motif = TEXT("Cette adresse n'existe pas"); } }
		if (Etat == 1 && Cible.IsValid() && (!bVia || bRelais) && Now - Relance > 0.4)
		{
			Relance = Now; FMobaPli P; uint32 Si = Signe; uint8 G = bTemoin ? Entre : Bonjour; P.V(Si); P.V(G);
			if (bTemoin) { P.V(MonNonce); P.Brut(MonTemoin.Hash, 20); P.Tab(MonEntree, 1000); }
			else { uint16 V = Version; P.V(V); P.V(MonNonce); P.O.AddZeroed(FMath::Max(0, 64 - P.O.Num())); }
			Envoie(P.O, *Cible);
		}
	}
	for (int32 i = AChercher.Num() - 1; i >= 0; --i) { if (AChercher[i].IsReady()) { if (const TSharedPtr<FInternetAddr> A = AChercher[i].Get()) { Demandes.Add(A->ToString(true), Now); FMobaPli P; uint32 Si = Signe; uint8 G = QuiVive; P.V(Si); P.V(G); P.V(DemandeN); P.O.AddZeroed(130 - P.O.Num()); Envoie(P.O, *A); } AChercher.RemoveAt(i); } }
	if (bEnvoie) { for (const TSharedPtr<FMobaLien>& L : Liens) { Ecoule(*L, Now); } }
}

void FMobaPrise::Cherche(const TArray<FString>& Adresses)
{
	if (bServeur) { return; } if (!S && !Prise(0)) { return; }
	DemandeN = Hasard(); DemandeT = FPlatformTime::Seconds(); Demandes.Reset(); for (auto It = Trouves.CreateIterator(); It; ++It) { if (DemandeT - It->Value.Vu > 6) { It.RemoveCurrent(); } } AChercher.Reset();
	for (const FString& A : Adresses) { AChercher.Add(Async(EAsyncExecution::ThreadPool, [A]() { return Adresse(A); })); }
}
