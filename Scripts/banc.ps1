# Banc d'essai : une partie, une scene figee, et une liste de reglages mesures l'un apres l'autre (voir Source\MobaArena\MobaBanc.cpp).
#   Scripts\banc.ps1 -Carte Val -Nom ombres -Cas @('base', 'courtes | r.Shadow.DistanceScale 0.5 | photo') [-Qualite 4] [-Vif]
param([string]$Carte = 'Val', [string]$Nom = 'banc', [string[]]$Cas = @('base'), [int]$Qualite = 4, [float]$T = 12, [float]$Duree = 1.4, [float]$Pause = 0.8, [switch]$Vif, [string]$Extra = '', [string]$Vers = '',
	[string]$exe = '', [int]$Large = 1920, [int]$Haut = 1080, [string]$Hero = '0', [switch]$Editeur)
$r = Split-Path $PSScriptRoot; if (-not $exe) { $exe = "$r\Saved\Fabrique\Windows\MobaArena\Binaries\Win64\MobaArena.exe" }; if (-not $Vers) { $Vers = "$r\Saved\Banc" }
$d = "$Vers\$Nom"; New-Item -ItemType Directory -Force "$d\Shots" | Out-Null; Get-ChildItem $d -Recurse -File -Include banc*.csv, *.png, game.log -ErrorAction SilentlyContinue | Remove-Item -Force
[IO.File]::WriteAllLines("$d\cas.txt", $Cas); $inv = [Globalization.CultureInfo]::InvariantCulture; $long = 60 + $T + $Cas.Count * ($Pause + $Duree + 1.5)
$a = "/Game/Moba/Maps/$Carte -windowed -ResX=$Large -ResY=$Haut -unattended -nosplash -nosound -userdir=`"$d`" -abslog=`"$d\game.log`" -MobaHero=$Hero -MobaAutoPlay -MobaQualite=$Qualite -MobaOut=`"$d`" -csvGpuStats -MobaBanc=`"$d\cas.txt`" -MobaBancT=$($T.ToString($inv)) -MobaBancPause=$($Pause.ToString($inv)) -MobaBancDuree=$($Duree.ToString($inv))$(if ($Vif) { ' -MobaBancVif' }) $Extra"
if ($Editeur) { $exe = 'D:\Programmes\UE_5.9\Engine\Binaries\Win64\UnrealEditor.exe'; $a = "`"$r\MobaArena.uproject`" $a -game"; $long += 240 }      # graphismes non cuits : pour essayer une matiere sans refabriquer le jeu
$t0 = Get-Date; $p = Start-Process $exe -ArgumentList $a -PassThru; try { $p.PriorityClass = 'High' } catch {}
if (-not $p.WaitForExit([int]($long * 1000))) { "$Nom : temps depasse"; Stop-Process -Id $p.Id -Force }
"$Nom : $([int]((Get-Date) - $t0).TotalSeconds) s"; Select-String -Path "$d\game.log" -Pattern 'BANC FINI|Fatal|Assertion' -ErrorAction SilentlyContinue | Select-Object -First 3 | ForEach-Object { $_.Line.Trim() }
