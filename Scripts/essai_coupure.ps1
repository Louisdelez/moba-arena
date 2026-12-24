# Le serveur s'arrete net au milieu d'une partie : que voit le joueur, et combien de temps apres revient-il au menu ?
# .\Scripts\essai_coupure.ps1 [-Carte 0] [-Port 7850] [-Attente 70]
param([int]$Carte = 0, [int]$Port = 7850, [int]$Attente = 70)
$Racine = Split-Path $PSScriptRoot -Parent; $Exe = 'D:\Programmes\UE_5.9\Engine\Binaries\Win64\UnrealEditor.exe'; $d = "$Racine\Saved\Tests\coupure"; New-Item -ItemType Directory -Force $d | Out-Null; Get-ChildItem $d -File | Remove-Item -Force -Confirm:$false
$Niveau = @('BoisTordu', 'Val', 'Pont', 'Cratere', 'Ile', 'Terres', 'Terres', 'Terres')[$Carte]; $c = "`"$Racine\MobaArena.uproject`" /Game/Moba/Maps/$Niveau -MobaLangue=fr -game -nullrhi -nosound -unattended -nosplash -nopause -RenderOffScreen -MobaOut=`"$d`""
$s = Start-Process $Exe "$c -MobaServeur -MobaPort=$Port -MobaCarte=$Carte -MobaLanceA=1 -MobaMonde=_coupure -abslog=`"$d\serveur.log`"" -PassThru -WindowStyle Hidden
$j = Start-Process $Exe "$c -MobaRejoint=127.0.0.1:$Port -MobaAuto -MobaPartEtape=9 -MobaMonNom=Essai -MobaId=7d1 -abslog=`"$d\joueur.log`"" -PassThru -WindowStyle Hidden; $t0 = Get-Date
function Lit { if (-not (Test-Path "$d\joueur.log")) { return @() }; $f = [IO.File]::Open("$d\joueur.log", 'Open', 'Read', 'ReadWrite'); $x = (New-Object IO.StreamReader($f, [Text.Encoding]::UTF8)).ReadToEnd().Split("`n"); $f.Close(); $x }
while (((Get-Date) - $t0).TotalSeconds -lt 100 -and -not ((Lit) -match 'MIROIR t=[1-9]')) { Start-Sleep 1; if ($j.HasExited -or $s.HasExited) { break } }
if (-not $s.HasExited) { Stop-Process -Id $s.Id -Force -Confirm:$false }; $t1 = Get-Date; "serveur coupe a $([int]($t1 - $t0).TotalSeconds) s"
$vu = $null; while (((Get-Date) - $t1).TotalSeconds -lt $Attente -and -not $j.HasExited) { $vu = @((Lit) -match 'dit au joueur « [^»]')[0]; if ($vu) { break }; Start-Sleep 1 }
if ($vu) { "$([int]((Get-Date) - $t1).TotalSeconds) s apres : $($vu.Substring([Math]::Min(30, $vu.Length)).Trim())" } else { "RATE : le joueur n'est pas prevenu en $Attente s" }
Start-Sleep 6; $bien = -not $j.HasExited; "jeu du joueur : $(if ($bien) { 'toujours ouvert' } else { 'FERME' })"; if ($bien) { Stop-Process -Id $j.Id -Force -Confirm:$false }; (Lit) | Where-Object { $_ -match 'Fatal|Ensure|Assert|LoadMap: /Game' } | Select-Object -Last 3 | ForEach-Object { '   ' + $_.Trim() }
if (-not $vu -or -not $bien) { exit 1 }