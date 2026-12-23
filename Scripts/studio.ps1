# Prend toutes les photos listees dans un fichier de prises de vue (voir MobaStudio.cpp).
param([string]$File = "$(Split-Path $PSScriptRoot)\Saved\Art\studio.txt", [int]$Timeout = 200, [string]$Carte = '')
$root = Split-Path $PSScriptRoot; $log = "$root\Saved\studio.log"
$a = '"' + $root + '\MobaArena.uproject"' + $(if ($Carte) { " /Game/Moba/Maps/$Carte" }) + ' -game -windowed -ResX=640 -ResY=360 -unattended -nosplash -nosound -MobaStudio="' + $File + '" -abslog="' + $log + '"'
$reg = "$root\Saved\Config\WindowsEditor\GameUserSettings.ini"   # une copie par test, jamais le fichier du joueur
if (Test-Path $reg) { Copy-Item $reg "$root\Saved\Art\GameUserSettings.ini" -Force; $a += ' -GameUserSettingsINI="' + "$root\Saved\Art" + '\GameUserSettings.ini"' }
$p = Start-Process 'D:\Programmes\UE_5.9\Engine\Binaries\Win64\UnrealEditor.exe' -ArgumentList $a -PassThru
$p | Wait-Process -Timeout $Timeout -ErrorAction SilentlyContinue
if (-not $p.HasExited) { "TIMEOUT"; Stop-Process -Id $p.Id -Force }
"studio : code $($p.ExitCode), $((Select-String -Path $log -Pattern 'STUDIO \S+ \d+x' | Measure-Object).Count) photos"
Select-String -Path $log -Pattern 'STUDIO animation|Fatal error|GPU crash' | Select-Object -First 5 | ForEach-Object { $_.Line }