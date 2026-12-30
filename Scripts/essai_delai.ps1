# En ligne : combien de temps entre l'ordre et le premier pas vu par le joueur, et tout ce qui marche avance-t-il d'un pas regulier ?
# Un serveur, un joueur sans image a 240 images par seconde et, si l'on veut, un relais qui retarde et perd des paquets.
# .\Scripts\essai_delai.ps1 [-Carte Val] [-Retard 20] [-Gigue 3] [-Perte 0] [-Port 7860] [-Nom delai] [-Ips 240]      Retard : en ms, dans chaque sens (20 = 40 de ping) ; -Joue : le joueur d'essai se bat et lance ses sorts, au lieu d'attendre les ordres du banc ; -Veut 12 : son champion
param([string]$Carte = 'Val', [float]$Retard = 0, [float]$Gigue = 0, [float]$Perte = 0, [int]$Port = 7860, [string]$Nom = 'delai', [int]$Ips = 240, [float]$T = 30, [float]$Duree = 14, [string[]]$Cas = @('clic | clic 1 ; suit 1', 'vue | suit 1'),
	[switch]$Joue, [switch]$Image, [int]$Veut = 0, [string]$ExtraServeur = '', [string]$ExtraJoueur = '', [string]$Exe = '', [string]$Python = 'D:\Programmes\Blender\5.3\python\bin\python.exe')
$Racine = Split-Path $PSScriptRoot -Parent; $n = [Array]::IndexOf(@('BoisTordu', 'Val', 'Pont', 'Cratere', 'Ile', 'Terres', 'Lice', 'Nuee'), $Carte); $Niveau = $Carte; if ($n -gt 5) { $Niveau = 'Terres' }
$d = "$Racine\Saved\Tests\$Nom"; New-Item -ItemType Directory -Force $d | Out-Null; Get-ChildItem $d -File | Remove-Item -Force -Confirm:$false; New-Item "$d\vide.txt" -ItemType File | Out-Null
$L = @("chauffe | t.MaxFPS $Ips"); foreach ($x in $Cas) { $sep = '|'; if ($x.Contains('|')) { $sep = ';' }; $L += "$x $sep t.MaxFPS $Ips" }; [IO.File]::WriteAllLines("$d\cas.txt", $L); $inv = [Globalization.CultureInfo]::InvariantCulture; $q = '"'
$c = "/Game/Moba/Maps/$Niveau -MobaLangue=fr -nullrhi -nosound -unattended -nosplash -nopause -RenderOffScreen -MobaOut=$q$d$q"
if (-not $Exe) { $Exe = 'D:\Programmes\UE_5.9\Engine\Binaries\Win64\UnrealEditor.exe'; $c = "$q$Racine\MobaArena.uproject$q $c -game" }
$k = $null; $Vers = $Port
if ($Retard -gt 0 -or $Perte -gt 0)
{
	$Vers = $Port + 1; $r = "$q$PSScriptRoot\essai_lien.py$q --port $Vers --vers $Port --retard $($Retard.ToString($inv)) --gigue $($Gigue.ToString($inv)) --perte $($Perte.ToString($inv)) --duree 400"
	$k = Start-Process $Python $r -PassThru -WindowStyle Hidden -RedirectStandardInput "$d\vide.txt" -RedirectStandardOutput "$d\relais.txt" -RedirectStandardError "$d\erreur.txt"
}
$s = Start-Process $Exe "$c -MobaServeur -MobaPort=$Port -MobaCarte=$n -MobaMods=aucun -MobaLanceA=1 -MobaMonde=_delai -abslog=$q$d\serveur.log$q $ExtraServeur" -PassThru -WindowStyle Hidden
$cj = if ($Image) { $c.Replace('-nullrhi ', '').Replace(' -RenderOffScreen', '') + ' -windowed -ResX=1600 -ResY=900' } else { $c }      # -Image : le joueur dessine vraiment, dans une fenetre, et prend la machine comme chez une vraie personne (-Ips 0 : sans limite). Hors ecran, le rendu se fige tout seul de 50 a 130 ms
$j = Start-Process $Exe "$cj -MobaRejoint=127.0.0.1:$Vers -MobaAuto $(if (-not $Joue) { '-MobaCalme' }) -MobaVeut=$Veut -MobaMonNom=Mesure -MobaId=7d4 -MobaBanc=$q$d\cas.txt$q -MobaBancVif -MobaBancT=$($T.ToString($inv)) -MobaBancPause=1.5 -MobaBancDuree=$($Duree.ToString($inv)) -abslog=$q$d\joueur.log$q $ExtraJoueur" -PassThru -WindowStyle Hidden; $t0 = Get-Date
$fini = $j.WaitForExit([int](1000 * (170 + $T + ($Cas.Count + 1) * ($Duree + 3)))); $cpu = ''; if (-not $s.HasExited) { $s.Refresh(); $cpu = ", serveur $([int]$s.TotalProcessorTime.TotalSeconds) s de calcul" }
foreach ($p in $j, $s, $k) { if ($p -and -not $p.HasExited) { Stop-Process -Id $p.Id -Force -Confirm:$false } }
"[$Carte, ping $($Retard * 2) ms, $Perte % de pertes, $Ips images/s] $([int]((Get-Date) - $t0).TotalSeconds) s$cpu$(if (-not $fini) { ', TEMPS DEPASSE' })"
function Montre([string]$f, [string]$oui, [string]$non, [int]$nb, [string]$tete) { Get-Content $f -Encoding UTF8 -ErrorAction SilentlyContinue | Where-Object { $_ -match $oui -and $_ -notmatch $non } | Select-Object -Last $nb | ForEach-Object { $a = [Math]::Min(30, $_.Length); $tete + $_.Substring($a, [Math]::Min(230, $_.Length - $a)).Trim() } }
Montre "$d\joueur.log" 'BANC|Fatal|Ensure|Assert|dit au joueur' 'chauffe|ommand|FCsv' 20 '   '
Montre "$d\serveur.log" 'SERVEUR t=|Fatal|Ensure|Assert' 'ommand' 2 '   serveur : '
if (-not $fini) { exit 1 }
