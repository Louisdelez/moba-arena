# Seul contre l'ordinateur, partir arrete la partie : personne n'y revient, et l'on peut en lancer une autre aussitot.
# .\Scripts\essai_robots.ps1 [-Cas quitte,ferme] [-File bois_rapide]
#   quitte : « Quitter la partie » en plein jeu      ferme : le jeu est tue net, puis relance
# Meme service d'essai que essai_compte.ps1 (port 7791, base a part dans Saved\Tests\_central).
param([string[]]$Cas = @('quitte', 'ferme'), [string]$File = 'bois_rapide', [int]$Timeout = 110)
$Racine = Split-Path $PSScriptRoot -Parent; $Exe = 'D:\Programmes\UE_5.9\Engine\Binaries\Win64\UnrealEditor.exe'; $utf8 = New-Object Text.UTF8Encoding($false)
$c = "$Racine\Saved\Tests\_central"; New-Item -ItemType Directory -Force $c | Out-Null
[IO.File]::WriteAllText("$c\central.json", '{"ecoute":"127.0.0.1:7791","relais":":7791","ordinateurs":4,"accepter":12,"niveau_classee":1}', $utf8)
if (-not (Test-Path "$c\mdp.txt")) { [IO.File]::WriteAllText("$c\mdp.txt", [guid]::NewGuid().ToString('N'), $utf8) }
$env:MOBA_ESSAI_MDP = [IO.File]::ReadAllText("$c\mdp.txt"); $env:CENTRAL_RYTHME = '0.15'; $env:MOBA_ESSAI_SERVEUR = '-MobaEndAt=300'
Start-Process "$Racine\Central\central.exe" 'local -seul' -WorkingDirectory $c -WindowStyle Hidden
$t0 = Get-Date; $la = $false; while (-not $la -and ((Get-Date) - $t0).TotalSeconds -lt 40) { try { $null = Invoke-WebRequest -UseBasicParsing 'http://127.0.0.1:7791/sante' -TimeoutSec 2; $la = $true } catch { Start-Sleep -Milliseconds 300 } }
if (-not $la) { 'Le service ne demarre pas'; exit 9 }
$d = "$Racine\Saved\Tests\robots"; New-Item -ItemType Directory -Force $d | Out-Null; Get-ChildItem $d -File | Remove-Item -Force -Confirm:$false
function Start-Joueur([string]$Compte, [string]$Journal, [string]$Plus = '')
{
	Start-Process $Exe "`"$Racine\MobaArena.uproject`" -MobaLangue=fr -game -nullrhi -nosound -unattended -nosplash -nopause -RenderOffScreen -MobaCentral=`"ws://127.0.0.1:7791`" -MobaCompte=$Compte -MobaFile=$File -MobaAccepte -MobaAuto -MobaMods=`"aucun`" -MobaOut=`"$d`" -abslog=`"$d\$Journal.log`" $Plus" -PassThru -WindowStyle Hidden
}
function Read-Journal([string]$f) { if (Test-Path $f) { $s = New-Object IO.FileStream($f, 'Open', 'Read', 'ReadWrite'); $r = New-Object IO.StreamReader($s, [Text.Encoding]::UTF8); $r.ReadToEnd(); $r.Close() } else { '' } }
function Get-Parties([string]$x) { @([regex]::Matches($x, "EN LIGNE : j'heberge la partie (\d+) ") | ForEach-Object { $_.Groups[1].Value }) }
$rate = 0
foreach ($k in $Cas)
{
	$P = @(); $t0 = Get-Date; $tue = $false; $av = $ap = ''
	if ($k -eq 'quitte') { $P += Start-Joueur 'essai_e' 'quitte' '-MobaPartEtape=4' } else { $P += Start-Joueur 'essai_f' 'ferme' }
	while (((Get-Date) - $t0).TotalSeconds -lt $Timeout)
	{
		Start-Sleep -Milliseconds 700; $av = Read-Journal "$d\$k.log"
		if ($k -eq 'quitte') { if ($P[0].HasExited -or ($av -match "partie \d+ quittee" -and (Get-Parties $av).Count -gt 1)) { break }; continue }
		if (-not $tue -and $av -match 'MIROIR t=') { Stop-Process -Id $P[0].Id -Force -Confirm:$false; $tue = $true; Start-Sleep 2; $P += Start-Joueur 'essai_f' 'ferme_retour' }
		if ($tue) { $ap = Read-Journal "$d\ferme_retour.log"; if ((Get-Parties $ap).Count) { break } }
	}
	foreach ($x in $P) { if (-not $x.HasExited) { Stop-Process -Id $x.Id -Force -Confirm:$false } }
	foreach ($x in $P) { Get-CimInstance Win32_Process -Filter "Name='UnrealEditor.exe' and ParentProcessId=$($x.Id)" | Where-Object { $_.CommandLine -match '-MobaServeur' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force -Confirm:$false } }      # les parties que ces joueurs hebergeaient
	$n = @(Get-Parties $av) + @(Get-Parties $ap); $tout = $av + $ap
	$bon = $tout -match "partie \d+ quittee : elle s'arrete" -and $tout -notmatch 'ESSAI reprend' -and $n.Count -gt 1 -and @($n | Select-Object -Unique).Count -eq $n.Count -and $tout -notmatch 'Fatal error|Ensure condition|Assertion failed'
	if (-not $bon) { $rate++ }; "[$k] $([int]((Get-Date) - $t0).TotalSeconds) s : $(if ($bon) { 'la partie s''arrete, une autre commence' } else { 'RATE' }) (parties $($n -join ', '))"
	$tout -split "`r?`n" | Where-Object { $_ -match "COMPTE partie|ESSAI reprend|joueur d'essai|EN LIGNE : (partie|j'heberge)|Fatal|Ensure|Assert" } | Select-Object -Last 8 | ForEach-Object { '   ' + ($_ -replace '^\[[^\]]*\]\[[^\]]*\]', '').Substring(0, [Math]::Min(170, ($_ -replace '^\[[^\]]*\]\[[^\]]*\]', '').Length)) }
}
exit $rate
