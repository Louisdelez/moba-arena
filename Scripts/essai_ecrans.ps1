# Photographie les ecrans du compte avec un compte bien rempli : amis, historique, rangs, groupe, selection.
# .\Scripts\essai_ecrans.ps1 -Name e1 -UI 'title+profil+classement' -Shots '14+17+20' -End 22 [-Role amis|invite|groupe|bois_draft:5] [-File bois_draft] [-Extra '...'] [-Rythme 1] [-Porte]
# -Porte : sans compte, pour voir la porte d'entree. Meme service d'essai que essai_compte.ps1 (port 7791, Saved\Tests\_central).
param([string]$Name = 'ecrans', [string]$UI = '', [string]$Shots = '14', [string]$End = '16', [string]$Role = 'amis', [int]$Duree = 0, [string]$File = '', [string]$Extra = '', [string]$Rythme = '1', [string]$Calme = '1.5', [switch]$Porte, [switch]$Hote, [int]$W = 1600, [int]$H = 900, [int]$Timeout = 170, [string]$Langue = 'fr', [string]$Hero = '-1')
$Racine = Split-Path $PSScriptRoot -Parent; $utf8 = New-Object Text.UTF8Encoding($false); $c = "$Racine\Saved\Tests\_central"; New-Item -ItemType Directory -Force $c | Out-Null
[IO.File]::WriteAllText("$c\central.json", '{"ecoute":"127.0.0.1:7791","relais":":7791","ordinateurs":4,"accepter":12,"niveau_classee":1}', $utf8)
if (-not (Test-Path "$c\mdp.txt")) { [IO.File]::WriteAllText("$c\mdp.txt", [guid]::NewGuid().ToString('N'), $utf8) }
$env:MOBA_ESSAI_MDP = [IO.File]::ReadAllText("$c\mdp.txt"); $env:CENTRAL_RYTHME = $Rythme
Start-Process "$Racine\Central\central.exe" 'local -seul' -WorkingDirectory $c -WindowStyle Hidden
$t0 = Get-Date; $la = $false; while (-not $la -and ((Get-Date) - $t0).TotalSeconds -lt 40) { try { $null = Invoke-WebRequest -UseBasicParsing 'http://127.0.0.1:7791/sante' -TimeoutSec 2; $la = $true } catch { Start-Sleep -Milliseconds 300 } }
if (-not $la) { 'Le service ne demarre pas'; exit 9 }
$g = $null; $d = "$Racine\Saved\Tests\$Name"; New-Item -ItemType Directory -Force $d | Out-Null
if (-not $Porte)
{
	# Les figurants : un petit programme d'essai fabrique a partir du service
	$go = 'D:\Programmes\go\bin\go.exe'; $env:GOPATH = 'D:\Programmes\go-paquets'; $env:GOTOOLCHAIN = 'local'; $env:GOMAXPROCS = '3'; $fig = "$c\figurants.exe"
	if (-not (Test-Path $fig) -or (Get-ChildItem "$Racine\Central\*.go" | Sort-Object LastWriteTime | Select-Object -Last 1).LastWriteTime -gt (Get-Item $fig).LastWriteTime) { Push-Location "$Racine\Central"; & $go test -c -o $fig . ; Pop-Location }
	$env:FIGURANTS = 'ws://127.0.0.1:7791'; $env:FIGURANTS_BASE = "$c\donnees"; $env:FIGURANTS_ROLE = $Role; $env:FIGURANTS_CALME = $Calme; $env:FIGURANTS_DUREE = $(if ($Duree) { $Duree } else { [int][double]($End.Split('+')[-1]) + 120 })
	Remove-Item "$d\figurants.txt" -ErrorAction SilentlyContinue; $g = Start-Process $fig '-test.run TestFigurants -test.v' -WorkingDirectory "$Racine\Central" -WindowStyle Hidden -PassThru -RedirectStandardOutput "$d\figurants.txt" -RedirectStandardError "$d\figurants_err.txt"
	$t0 = Get-Date; while (((Get-Date) - $t0).TotalSeconds -lt 40 -and -not $g.HasExited -and -not (Select-String -Path "$d\figurants.txt" -Pattern 'FIGURANTS prets' -Quiet -ErrorAction SilentlyContinue)) { Start-Sleep -Milliseconds 200 }
	if ($g.HasExited) { 'Les figurants sont tombes :'; Get-Content "$d\figurants.txt" -Encoding UTF8 -Tail 12 }
}
$x = "-MobaLangue=$Langue -MobaCentral=`"ws://127.0.0.1:7791`" -MobaMods=`"aucun`" $Extra"; if (-not $Porte) { $x += ' -MobaCompte=essai_a' } else { $x += ' -MobaCompte='; $env:MOBA_ESSAI_MDP = '' }; if ($File) { $x += " -MobaFile=$File" }; if ($Hote) { $x += ' -MobaAccepte' }
& "$PSScriptRoot\test_game.ps1" -Name $Name -Hero $Hero -UI $UI -Shots $Shots -End $End -W $W -H $H -Timeout $Timeout -Extra $x
if ($g -and -not $g.HasExited) { Stop-Process -Id $g.Id -Force -Confirm:$false }
