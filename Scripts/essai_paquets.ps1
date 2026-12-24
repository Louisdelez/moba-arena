# Le serveur reste-t-il debout quand on lui envoie n'importe quoi ? Un serveur sans image et un faux joueur (essai_paquets.py), sur cette machine.
# .\Scripts\essai_paquets.ps1 -Carte BoisTordu [-Port 7795] [-Duree 45] [-Graine 1]
param([string]$Carte = 'BoisTordu', [int]$Port = 7795, [int]$Duree = 45, [int]$Graine = 1, [int]$Timeout = 170, [string]$Python = 'D:\Programmes\Blender\5.3\python\bin\python.exe')
$Racine = Split-Path $PSScriptRoot -Parent; $Cartes = @('BoisTordu', 'Val', 'Pont', 'Cratere', 'Ile', 'Terres', 'Lice', 'Nuee'); $n = [Array]::IndexOf($Cartes, $Carte); $Niveau = $Carte; if ($n -gt 5) { $Niveau = 'Terres' }
$d = "$Racine\Saved\Tests\paquets_$Carte"; New-Item -ItemType Directory -Force $d | Out-Null; Get-ChildItem $d -File | Remove-Item -Force -Confirm:$false
$a = "`"$Racine\MobaArena.uproject`" /Game/Moba/Maps/$Niveau -MobaLangue=fr -game -nullrhi -nosound -unattended -nosplash -nopause -RenderOffScreen -MobaServeur -MobaPort=$Port -MobaCarte=$n -MobaMods=aucun -MobaLanceA=1 -MobaOut=`"$d`" -abslog=`"$d\serveur.log`""
if ($n -eq 5) { $a += ' -MobaMonde=_paquets' }
$s = Start-Process 'D:\Programmes\UE_5.9\Engine\Binaries\Win64\UnrealEditor.exe' $a -PassThru -WindowStyle Hidden; $t0 = Get-Date
$b = "`"$PSScriptRoot\essai_paquets.py`" --port $Port --duree $Duree --graine $Graine --nombres 90,214,8 --place 0 --attente $($Timeout - $Duree - 15)"; if ($n -ge 5) { $b += ' --terres' }
New-Item "$d\vide.txt" -ItemType File | Out-Null      # sans entree, Python se bloque dans un travail d'arriere-plan
$f = Start-Process $Python $b -PassThru -WindowStyle Hidden -RedirectStandardInput "$d\vide.txt" -RedirectStandardOutput "$d\joueur.txt" -RedirectStandardError "$d\erreur.txt"; $null = $f.Handle
while (-not $f.HasExited -and ((Get-Date) - $t0).TotalSeconds -lt $Timeout) { Start-Sleep -Milliseconds 700; if ($s.HasExited) { break } }
$bas = $s.HasExited; if (-not $bas) { Stop-Process -Id $s.Id -Force -Confirm:$false }; if (-not $f.HasExited) { Stop-Process -Id $f.Id -Force -Confirm:$false }
"[$Carte] $([int]((Get-Date) - $t0).TotalSeconds) s, serveur $(if ($bas) { 'TOMBE' } else { 'debout' })"; Get-Content "$d\joueur.txt", "$d\erreur.txt" -Encoding UTF8; Start-Sleep -Milliseconds 800
Get-Content "$d\serveur.log" -Encoding UTF8 | Where-Object { $_ -match 'SERVEUR|TERRES|Fatal|Ensure|Assert|\[Callstack\]|LogMoba: Warning|Error:' -and $_ -notmatch 'commandline|curs|MCP|HttpListener|ModelContext' } | ForEach-Object { $_.Substring([Math]::Min(30, $_.Length), [Math]::Min(230, $_.Length - [Math]::Min(30, $_.Length))) } | Select-Object -Last 14
if ($bas) { exit 1 }
