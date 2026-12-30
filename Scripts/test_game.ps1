# Lance le jeu tout seul, prend des captures et quitte. Les temps sont en secondes reelles.
param([string]$Name="t", [string]$Hero="0", [string]$Shots="20+30", [string]$Focus="", [string]$UI="", [string]$Cam="", [string]$Speed="1", [string]$End="40", [int]$Timeout=150, [switch]$Play, [int]$W=1600, [int]$H=900, [switch]$NoRender, [switch]$Son, [string]$Extra="", [ValidateSet("","BoisTordu","Val","Pont","Cratere","Ile","Terres","Atelier")][string]$Carte="")      # Carte : niveau a ouvrir, sinon le Bois-sans-Aube ; Son : enregistre ce que le jeu joue dans son.wav, sans passer par les haut-parleurs
$root = Split-Path $PSScriptRoot
$ud = "$root\Saved\Tests\$Name"
if (Test-Path "$ud\Shots") { Remove-Item "$ud\Shots" -Recurse -Force }
$a = '"' + $root + '\MobaArena.uproject"' + $(if ($Carte) { " /Game/Moba/Maps/$Carte" }) + ' -game -windowed -ResX=' + $W + ' -ResY=' + $H + ' -unattended -nosplash ' + $(if ($Son) { '-NonRealtimeAudio -MobaSonEssai="' + $ud + '\son.wav"' } else { '-nosound' }) + ' -MobaHero=' + $Hero + ' -MobaShots=' + $Shots + ' -MobaSpeed=' + $Speed + ' -MobaEnd=' + $End + ' -MobaOut="' + $ud + '" -abslog="' + $ud + '\game.log"'
# Reglages : une copie par test, jamais le fichier du joueur (un sg.* passe en -ExecCmds y serait enregistre a la sortie)
$reg = "$root\Saved\Config\WindowsEditor\GameUserSettings.ini"
New-Item -ItemType Directory -Force $ud | Out-Null
if (Test-Path $reg) { Copy-Item $reg "$ud\GameUserSettings.ini" -Force; $a += ' -GameUserSettingsINI="' + $ud + '\GameUserSettings.ini"' }
if ($Focus) { $a += ' -MobaFocus=' + $Focus }
if ($Cam) { $a += ' -MobaCam=' + $Cam }
if ($UI) { $a += ' -MobaUI=' + $UI }
if ($Play) { $a += ' -MobaAutoPlay' }
if ($NoRender) { $a += ' -nullrhi' }
if ($Extra) { $a += ' ' + $Extra }
$pause = "$root\Saved\Art\pause_gpu.txt"; if (-not $NoRender) { [IO.File]::WriteAllText($pause, $Name) }      # les ateliers Blender laissent la carte graphique au jeu
$p = Start-Process 'D:\Programmes\UE_5.9\Engine\Binaries\Win64\UnrealEditor.exe' -ArgumentList $a -PassThru
$p | Wait-Process -Timeout $Timeout -ErrorAction SilentlyContinue
if (-not $p.HasExited) { "TIMEOUT"; Stop-Process -Id $p.Id -Force }
if (-not $NoRender) { Remove-Item $pause -ErrorAction SilentlyContinue }
"[$Name] code $($p.ExitCode) captures: $((Get-ChildItem "$ud\Shots" -Name -ErrorAction SilentlyContinue) -join ' ')"