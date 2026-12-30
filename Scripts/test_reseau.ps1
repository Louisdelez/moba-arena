# Essai du jeu en ligne sur cette machine : un serveur sans image, et des joueurs automatiques sans image.
# .\Scripts\test_reseau.ps1 -Name r1 -Carte BoisTordu -Joueurs 2 -Duree 60 [-Taille 1] [-Equipe 0+1+2+3+4+5] [-Port 7790] [-Vitesse 1]
param([string]$Name = 'reseau', [string]$Carte = 'BoisTordu', [int]$Joueurs = 2, [int]$Duree = 60, [int]$Taille = 0, [string]$Equipe = '', [int]$Port = 7790, [string]$ExtraServeur = '', [string]$ExtraJoueur = '', [int]$Timeout = 170, [switch]$Garde, [string]$Config = '', [switch]$Fabrique, [switch]$Son)      # Config : un serveur.json, qui choisit alors la carte ; Son : le journal du joueur 1 note chaque son, sans passer par les haut-parleurs

$Racine = Split-Path $PSScriptRoot -Parent; $Exe = 'D:\Programmes\UE_5.9\Engine\Binaries\Win64\UnrealEditor.exe'; $Proj = "$Racine\MobaArena.uproject"; $P = "`"$Proj`" "; if ($Fabrique) { $Exe = "$Racine\Saved\Fabrique\Windows\MobaArena\Binaries\Win64\MobaArena.exe"; $P = '' }
$Out = "$Racine\Saved\Tests\$Name"; New-Item -ItemType Directory -Force $Out | Out-Null; Get-ChildItem $Out -Filter *.log -ErrorAction SilentlyContinue | Remove-Item -Force -Confirm:$false
$Cartes = @('BoisTordu', 'Val', 'Pont', 'Cratere', 'Ile', 'Terres', 'Lice', 'Nuee'); $n = [Array]::IndexOf($Cartes, $Carte); if ($n -gt 5) { $Carte = 'Terres' }      # la Lice et la Nuee se jouent sur le niveau des Terres
$Commun = '-MobaLangue=fr -game -nullrhi -nosound -unattended -nosplash -nopause -RenderOffScreen'
$Quoi = "-MobaCarte=$n"; if ($Config) { $Quoi = "-MobaConfig=`"$Config`"" }
$a = "$P/Game/Moba/Maps/$Carte $Commun -MobaServeur -MobaPort=$Port $Quoi -MobaLanceA=$Joueurs -MobaOut=`"$Out`" -abslog=`"$Out\serveur.log`" $ExtraServeur"
if ($Taille) { $a += " -MobaTaille=$Taille" }; if ($Equipe) { $a += " -MobaEquipe=$Equipe" }
$procs = @(Start-Process $Exe $a -PassThru -WindowStyle Hidden); $t0 = Get-Date
for ($i = 1; $i -le $Joueurs; $i++)
{
	$b = "$P/Game/Moba/Maps/$Carte $Commun -MobaRejoint=127.0.0.1:$Port -MobaAuto -MobaMonNom=Essai$i -MobaId=$('{0:x}' -f (1000 + $i)) -MobaOut=`"$Out`" -abslog=`"$Out\joueur$i.log`" $ExtraJoueur"
	if ($Son -and $i -eq 1) { $b = $b.Replace('-nosound', "-NonRealtimeAudio -MobaSonEssai=`"$Out\son.wav`"") }
	$procs += Start-Process $Exe $b -PassThru -WindowStyle Hidden
}
# Fin : la duree de jeu demandee, ou le delai
$fin = $false; while (-not $fin -and ((Get-Date) - $t0).TotalSeconds -lt $Timeout)
{
	Start-Sleep -Milliseconds 1500; if (-not ($procs | Where-Object { -not $_.HasExited })) { break }
	if (-not (Test-Path "$Out\joueur1.log")) { continue }
	$l = Select-String -Path "$Out\joueur1.log" -Pattern 'MIROIR t=(\d+)' -ErrorAction SilentlyContinue | Select-Object -Last 1; if ($l -and [int]$l.Matches[0].Groups[1].Value -ge $Duree) { $fin = $true }
	if (Select-String -Path "$Out\*.log" -Pattern 'Fatal error|appError|Unhandled Exception' -Quiet -ErrorAction SilentlyContinue) { break }
}
if (-not $Garde) { foreach ($p in $procs) { if (-not $p.HasExited) { Stop-Process -Id $p.Id -Force -Confirm:$false } } }
"[$Name] $([int]((Get-Date) - $t0).TotalSeconds) s, code de fin : $(($procs | ForEach-Object { if ($_.HasExited) { $_.ExitCode } else { 'en marche' } }) -join ' ')"
foreach ($f in Get-ChildItem $Out -Filter *.log) { "== $($f.Name)"; Get-Content $f.FullName -Encoding UTF8 | Where-Object { $_ -match 'SERVEUR|EN LIGNE|MIROIR|Fatal|Ensure|Error: |Assert|\[Callstack\]|ELIMINE|FIN :' -and $_ -notmatch 'LogStreaming|LogAudio' } | ForEach-Object { $s = $_ -replace '^\[[^\]]*\]\[[^\]]*\]', '' -replace 'LogMoba: Display: ', ''; $s.Substring(0, [Math]::Min(330, $s.Length)) } | Select-Object -Last 26 }
