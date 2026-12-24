# La liste des serveurs, sans image. Tout passe par le relais : aucun port n'est ouvert. Service d'essai du port 7791, comme essai_compte.ps1
# .\Scripts\essai_liste.ps1 -Partie hote     une personne ouvre une partie publique depuis le jeu ; une autre la choisit dans la liste, et la recherche automatique y amene une troisieme.
#                                            L'hote ne lance rien : la partie part toute seule, se termine, et compte pour les trois comptes
# .\Scripts\essai_liste.ps1 -Partie dedie    un serveur dedie se declare au service, et quelqu'un y entre par la liste
# .\Scripts\essai_liste.ps1 -Partie privee   la partie est privee : quelqu'un qui n'est pas un ami ne la voit pas, et n'entre pas non plus par son adresse
param([ValidateSet('hote', 'dedie', 'privee')][string]$Partie = 'hote', [int]$Timeout = 80, [string]$Name = "liste_$Partie")
$Racine = Split-Path $PSScriptRoot -Parent; $Exe = 'D:\Programmes\UE_5.9\Engine\Binaries\Win64\UnrealEditor.exe'; $utf8 = New-Object Text.UTF8Encoding($false)
$c = "$Racine\Saved\Tests\_central"; New-Item -ItemType Directory -Force $c | Out-Null
[IO.File]::WriteAllText("$c\central.json", '{"ecoute":"127.0.0.1:7791","relais":":7791","ordinateurs":4,"accepter":12,"niveau_classee":1}', $utf8)
if (-not (Test-Path "$c\mdp.txt")) { [IO.File]::WriteAllText("$c\mdp.txt", [guid]::NewGuid().ToString('N'), $utf8) }
$env:MOBA_ESSAI_MDP = [IO.File]::ReadAllText("$c\mdp.txt"); $env:CENTRAL_TEMPS = '90'; $env:MOBA_ESSAI_SERVEUR = $(if ($Partie -eq 'hote') { '-MobaAttente=5 -MobaEndAt=8' } else { '' }); $signe = $(if ($Partie -eq 'hote') { 'COMPTE bilan' } else { 'MIROIR t=' })
# Le service d'essai repart a neuf : une partie laissee par l'essai precedent retiendrait les memes comptes
Get-NetTCPConnection -LocalPort 7791 -State Listen -ErrorAction SilentlyContinue | ForEach-Object { Get-Process -Id $_.OwningProcess } | Where-Object { $_.Path -eq "$Racine\Central\central.exe" } | Stop-Process -Force -Confirm:$false; Start-Sleep -Milliseconds 500
Start-Process "$Racine\Central\central.exe" 'local -seul' -WorkingDirectory $c -WindowStyle Hidden
$t0 = Get-Date; $la = $false; while (-not $la -and ((Get-Date) - $t0).TotalSeconds -lt 40) { try { $null = Invoke-WebRequest -UseBasicParsing 'http://127.0.0.1:7791/sante' -TimeoutSec 2; $la = $true } catch { Start-Sleep -Milliseconds 300 } }
if (-not $la) { 'Le service ne demarre pas'; exit 9 }
$d = "$Racine\Saved\Tests\$Name"; New-Item -ItemType Directory -Force $d | Out-Null; Get-ChildItem $d -File | Remove-Item -Force -Confirm:$false
[IO.File]::WriteAllText("$d\serveur.json", '{ "nom": "Essai_dedie", "port": 7795, "cartes": ["BoisTordu"], "depart": "auto", "minimum": 1, "attente": 5, "mods": [], "central": "ws://127.0.0.1:7791" }', $utf8)
$Commun = "`"$Racine\MobaArena.uproject`" -MobaLangue=fr -game -nullrhi -nosound -unattended -nosplash -nopause -RenderOffScreen"
function Start-Un([string]$Nom, [string]$Suite) { Start-Process $Exe "$Commun $Suite -abslog=`"$d\$Nom.log`"" -PassThru -WindowStyle Hidden }
function Read-Journal([string]$f) { if (Test-Path $f) { $s = New-Object IO.FileStream($f, 'Open', 'Read', 'ReadWrite'); $r = New-Object IO.StreamReader($s, [Text.Encoding]::UTF8); $r.ReadToEnd(); $r.Close() } else { '' } }
$j = "-MobaCentral=`"ws://127.0.0.1:7791`" -MobaMods=`"aucun`" -MobaAuto -MobaOut=`"$d`""
$hote = "$j -MobaCompte=essai_b -MobaOuvre=Essai_hote -MobaCarte=2"; $P = @()
switch ($Partie)
{
	'dedie' { $P += Start-Un 'dedie' "-MobaServeur -MobaConfig=`"$d\serveur.json`""; $P += Start-Un 'par_la_liste' "$j -MobaCompte=essai_a -MobaListe=Essai_dedie"; $qui = @('par_la_liste') }
	'hote' { $P += Start-Un 'hote' "$hote -MobaSansLance"; $P += Start-Un 'par_la_liste' "$j -MobaCompte=essai_c -MobaListe=Essai_hote"; $P += Start-Un 'par_la_recherche' "$j -MobaCompte=essai_d -MobaFile=pont"; $qui = 'hote', 'par_la_liste', 'par_la_recherche' }
	'privee' { $P += Start-Un 'hote' "$hote -MobaPrivee"; $t0 = Get-Date; while (((Get-Date) - $t0).TotalSeconds -lt 40 -and (Read-Journal "$d\hote.log") -notmatch 'au salon') { Start-Sleep -Milliseconds 500 }; $P += Start-Un 'par_la_liste' "$j -MobaCompte=essai_c -MobaListe=Essai_hote"; $P += Start-Un 'par_adresse' "$j -MobaCompte=essai_d -MobaRejoint=127.0.0.1:7780"; $qui = 'hote', 'par_la_liste', 'par_adresse' }
}
$t0 = Get-Date; $n = 0; $but = $qui.Count; $prete = 0
while (((Get-Date) - $t0).TotalSeconds -lt $Timeout -and $n -lt $but) { Start-Sleep 1; $n = @($qui | Where-Object { (Read-Journal "$d\$_.log") -match $signe }).Count; if ($Partie -eq 'privee' -and (Read-Journal "$d\hote.log") -match 'au salon') { if (++$prete -ge 20) { break } } }      # vingt secondes pour laisser aux deux autres le temps d'essayer
$s = [int]((Get-Date) - $t0).TotalSeconds; $nes = @($P | ForEach-Object { $_.Id }); Get-CimInstance Win32_Process -Filter "Name='UnrealEditor.exe'" | Where-Object { $_.CommandLine -match '-MobaParent=(\d+)' -and $nes -contains [int]$Matches[1] } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force -Confirm:$false }      # la partie hebergee continuerait sans son hote
foreach ($x in $P) { if (-not $x.HasExited) { Stop-Process -Id $x.Id -Force -Confirm:$false } }
$seuls = @($qui | Where-Object { (Read-Journal "$d\$_.log") -match $signe }); $ok = if ($Partie -eq 'privee') { $prete -ge 20 -and (Read-Journal "$d\par_la_liste.log") -match 'COMPTE ouvert' -and (Read-Journal "$d\par_la_liste.log") -notmatch 'EN LIGNE|ESSAI rejoint' -and (Read-Journal "$d\par_adresse.log") -match 'seuls les amis' } else { $n -eq $but }
"$(if ($ok) { 'REUSSI' } else { 'RATE' }) en $s s : $n personnes sur $but vont au bout ($($seuls -join ', '))$(if ($Partie -eq 'privee') { ' : personne ne doit entrer' })"
foreach ($f in (Get-ChildItem $d -Filter '*.log').BaseName) { "--- $f"; (Read-Journal "$d\$f.log") -split "`r?`n" | Where-Object { $_ -match 'COMPTE|ESSAI|EN LIGNE|MIROIR|SERVEUR|Fatal|Ensure|Assert' } | ForEach-Object { $_ -replace '^\[[^\]]*\]\[[^\]]*\]', '' } | Select-Object -Last 14 | ForEach-Object { '   ' + $_.Substring(0, [Math]::Min(210, $_.Length)) } }
exit [int](-not $ok)
