# Le parcours complet avec un compte, sans image : inscription, recherche, selection, partie tenue par un des joueurs et jointe par le relais, bilan.
# .\Scripts\essai_compte.ps1 [-File bois_rapide] [-Joueurs 2] [-Fin 60] [-Coupe]      -Coupe : le deuxieme joueur plante en pleine partie, revient, et doit la retrouver
# -Epicube : avec des comptes Epicube, contre un faux service de comptes et des cles jetables. Le premier joueur s'inscrit dans le jeu ; le second est lance comme par Epicube Hub.
# Son propre service, sur le port 7791, avec une base a part dans Saved\Tests\_central : les vrais comptes de cette machine ne sont pas touches.
param([string]$File = 'bois_rapide', [int]$Joueurs = 2, [int]$Fin = 60, [switch]$Coupe, [switch]$SansHote, [switch]$Epicube, [int]$Timeout = 200, [string]$Name = 'compte')
$Racine = Split-Path $PSScriptRoot -Parent; $Exe = 'D:\Programmes\UE_5.9\Engine\Binaries\Win64\UnrealEditor.exe'; $utf8 = New-Object Text.UTF8Encoding($false)
$c = "$Racine\Saved\Tests\_central"; New-Item -ItemType Directory -Force $c | Out-Null
[IO.File]::WriteAllText("$c\central.json", '{"ecoute":"127.0.0.1:7791","relais":":7791","ordinateurs":4,"accepter":12,"niveau_classee":1}', $utf8)
if (-not (Test-Path "$c\mdp.txt")) { [IO.File]::WriteAllText("$c\mdp.txt", [guid]::NewGuid().ToString('N'), $utf8) }
$env:MOBA_ESSAI_MDP = [IO.File]::ReadAllText("$c\mdp.txt"); $env:CENTRAL_RYTHME = '0.15'; $env:MOBA_ESSAI_SERVEUR = "-MobaEndAt=$Fin"
$Ep = @(); $Faux = "$c\faux_epicube.txt"
if ($Epicube)
{
	if (Test-Path $Faux) { Remove-Item $Faux -Force -Confirm:$false }; $env:FAUX_EPICUBE = $Faux; $env:GOPATH = 'D:\Programmes\go-paquets'
	Start-Process 'D:\Programmes\go\bin\go.exe' 'test -count=1 -timeout 5m -run TestFauxEpicube .' -WorkingDirectory "$Racine\Central" -WindowStyle Hidden; $env:FAUX_EPICUBE = $null
	$t0 = Get-Date; while (-not (Test-Path $Faux)) { if (((Get-Date) - $t0).TotalSeconds -gt 60) { 'Le faux Epicube ne demarre pas'; exit 9 }; Start-Sleep -Milliseconds 300 }
	$Ep = @(Get-Content $Faux); $env:CENTRAL_EPICUBE = $Ep[0]; $env:CENTRAL_EPICUBE_SERVICE = $Ep[1]
}
Start-Process "$Racine\Central\central.exe" 'local -seul' -WorkingDirectory $c -WindowStyle Hidden
$t0 = Get-Date; $la = $false; while (-not $la -and ((Get-Date) - $t0).TotalSeconds -lt 40) { try { $null = Invoke-WebRequest -UseBasicParsing 'http://127.0.0.1:7791/sante' -TimeoutSec 2; $la = $true } catch { Start-Sleep -Milliseconds 300 } }
if (-not $la) { 'Le service ne demarre pas'; Get-Content "$c\donnees\central.log" -Tail 5 -Encoding UTF8; exit 9 }
$d = "$Racine\Saved\Tests\$Name"; New-Item -ItemType Directory -Force $d | Out-Null; Get-ChildItem $d -File | Remove-Item -Force -Confirm:$false; Remove-Item "$Racine\Saved\Logs\serveur_partie*.log" -Force -Confirm:$false -ErrorAction SilentlyContinue
function Start-Joueur([int]$i, [string]$Suite = '')
{
	$env:EPICUBE_JETON = $env:EPICUBE_CLE_SESSION = $null; if ($Epicube -and $i % 2) { $env:EPICUBE_JETON, $env:EPICUBE_CLE_SESSION = $Ep[$i + 2] -split ' ' }
	$h = if ($i -eq 0 -and -not $SansHote) { '-MobaAccepte' } else { '' }
	Start-Process $Exe "`"$Racine\MobaArena.uproject`" -MobaLangue=fr -game -nullrhi -nosound -unattended -nosplash -nopause -RenderOffScreen -MobaCentral=`"ws://127.0.0.1:7791`" -MobaCompte=essai_$([char](97 + $i)) -MobaFile=$File $h -MobaAuto -MobaMods=`"aucun`" -MobaOut=`"$d`" -abslog=`"$d\joueur$i$Suite.log`"" -PassThru -WindowStyle Hidden
}
function Read-Journal([string]$f) { if (Test-Path $f) { $s = New-Object IO.FileStream($f, 'Open', 'Read', 'ReadWrite'); $r = New-Object IO.StreamReader($s, [Text.Encoding]::UTF8); $r.ReadToEnd(); $r.Close() } else { '' } }
$P = @(); for ($i = 0; $i -lt $Joueurs; $i++) { $P += Start-Joueur $i }
$t0 = Get-Date; $coupeA = $null; $revient = $false; $fini = $false
while (((Get-Date) - $t0).TotalSeconds -lt $Timeout)
{
	Start-Sleep 1; $f = 0; for ($i = 0; $i -lt $Joueurs; $i++) { $n = if ($i -eq 1 -and $revient) { "$d\joueur1_retour.log" } else { "$d\joueur$i.log" }; if ((Read-Journal $n) -match 'COMPTE bilan') { $f++ } }; if ($f -eq $Joueurs) { $fini = $true; break }
	if ($Coupe -and -not $coupeA -and $Joueurs -gt 1 -and ((Read-Journal "$d\joueur1.log") -match 'MIROIR t=')) { Stop-Process -Id $P[1].Id -Force -Confirm:$false; $coupeA = Get-Date }
	if ($coupeA -and -not $revient -and ((Get-Date) - $coupeA).TotalSeconds -gt 3) { $revient = $true; $P[1] = Start-Joueur 1 '_retour' }
}
foreach ($x in $P) { if (-not $x.HasExited) { Stop-Process -Id $x.Id -Force -Confirm:$false } }; if ($Epicube) { Remove-Item $Faux -Force -Confirm:$false }      # le faux Epicube s'arrete avec son fichier
"$(if ($fini) { 'REUSSI' } else { 'RATE' }) en $([int]((Get-Date) - $t0).TotalSeconds) s ($File, $Joueurs joueurs$(if ($Coupe) { ', une coupure' }))"
foreach ($f in (Get-ChildItem $d -Filter 'joueur*.log' | Sort-Object Name | ForEach-Object FullName) + "$Racine\Saved\Logs\serveur_partie.log") { "--- $(Split-Path $f -Leaf)"; (Read-Journal $f) -split "`r?`n" | Where-Object { $_ -match 'COMPTE|ESSAI|EN LIGNE|MIROIR|SERVEUR|Fatal|Ensure|Assert|FIN :' } | ForEach-Object { $_ -replace '^\[[^\]]*\]\[[^\]]*\]', '' } | Select-Object -Last 22 | ForEach-Object { '   ' + $_.Substring(0, [Math]::Min(200, $_.Length)) } }
exit [int](-not $fini)
