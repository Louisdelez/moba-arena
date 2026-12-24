# Les habitants d'un monde quand leur identite change, quand la liste des joueurs est tenue, quand une sauvegarde rate : personne ne doit etre perdu.
# .\Scripts\essai_identites.ps1 [-Port 7860]        Part du monde _essai, que laisse l'essai automatique de la survie (-MobaEssaiTerres).
param([int]$Port = 7860)
$Racine = Split-Path $PSScriptRoot -Parent; $Exe = 'D:\Programmes\UE_5.9\Engine\Binaries\Win64\UnrealEditor.exe'; $Mondes = "$Racine\Saved\Mondes"; $Bon = "$Mondes\_essai"; $script:Rate = 0; $script:Miens = @()
if (-not (Test-Path "$Bon\monde.bin")) { 'Il faut le monde _essai : lancez d''abord -MobaEssaiTerres'; exit 1 }
$d = "$Racine\Saved\Tests\identites"; New-Item -ItemType Directory -Force $d | Out-Null; Get-ChildItem $d -File | Remove-Item -Force -Confirm:$false
$c = "`"$Racine\MobaArena.uproject`" /Game/Moba/Maps/Terres -MobaLangue=fr -game -nullrhi -nosound -unattended -nosplash -nopause -RenderOffScreen -MobaOut=`"$d`""
function Copy-Monde([string]$Vers) { if (Test-Path $Vers) { [IO.Directory]::Delete($Vers, $true) }; Copy-Item $Bon $Vers -Recurse; Remove-Item "$Vers\verrou" -ErrorAction SilentlyContinue }
function Start-Jeu([string]$Nom, [string]$Args_) { $p = Start-Process $Exe "$c $Args_ -abslog=`"$d\$Nom.log`"" -PassThru -WindowStyle Hidden; $script:Miens += $p; $p }
function Read-Journal([string]$Nom) { if (-not (Test-Path "$d\$Nom.log")) { return @() }; $f = [IO.File]::Open("$d\$Nom.log", 'Open', 'Read', 'ReadWrite'); $x = (New-Object IO.StreamReader($f, [Text.Encoding]::UTF8)).ReadToEnd().Split("`n"); $f.Close(); $x }
function Wait-Ligne([string]$Nom, [string]$Quoi, [int]$S = 100, [int]$Deja = 0) { $t = Get-Date; while (((Get-Date) - $t).TotalSeconds -lt $S) { $v = @((Read-Journal $Nom) -match $Quoi); if ($v.Count -gt $Deja) { return $true }; Start-Sleep -Milliseconds 300 }; $false }
function Test-Bien([string]$Quoi, [bool]$Ok) { if (-not $Ok) { $script:Rate++ }; "$(if ($Ok) { 'bien ' } else { 'RATE ' }) $Quoi" }
function Stop-Jeu($P) { if (-not $P.HasExited) { Stop-Process -Id $P.Id -Force -Confirm:$false; $null = $P.WaitForExit(8000) } }
$vieux = (Get-ChildItem "$Bon\habitants" -Filter *.bin | Select-Object -First 1).BaseName
$tenu = $null
try
{
	'1. Seul, le jeu a oublie qui il etait'
	$w = "$Mondes\_t_seul"; Copy-Monde $w; $p = Start-Jeu 'seul1' '-MobaMonde=_t_seul -MobaId=aa01 -MobaCarte=5 -MobaHero=0 -MobaShots=999 -MobaEnd=300'
	Test-Bien 'le monde se lit' (Wait-Ligne 'seul1' 'MONDE relu'); Stop-Jeu $p; Test-Bien 'jeu tue aussitot : le personnage est toujours la' (Test-Path "$w\habitants\$vieux.bin")
	$p = Start-Jeu 'seul2' '-MobaMonde=_t_seul -MobaId=aa01 -MobaCarte=5 -MobaHero=0 -MobaShots=999 -MobaEnd=12'
	Test-Bien 'il se sauve sous son nouveau nom' (Wait-Ligne 'seul2' 'MONDE sauve'); Start-Sleep 1; Stop-Jeu $p
	Test-Bien 'un seul personnage, le nouveau' (((Get-ChildItem "$w\habitants" -Filter *.bin | ForEach-Object { $_.Name }) -join ' ') -eq '000000000000aa01.bin'); Test-Bien 'l''ancien fichier est garde' (Test-Path "$w\habitants\avant\$vieux.bin")

	'2. Sur un serveur, la liste des joueurs tenue par un autre programme'
	$w = "$Mondes\_t_serveur"; Copy-Monde $w; [IO.File]::WriteAllText("$w\comptes.txt", "00000000abcdef01`n"); $tenu = [IO.File]::Open("$w\comptes.txt", 'Open', 'Read', 'None')
	$s = Start-Jeu 'serveur' "-MobaServeur -MobaPort=$Port -MobaCarte=5 -MobaMonde=_t_serveur"; $j = Start-Jeu 'refuse' "-MobaRejoint=127.0.0.1:$Port -MobaAuto -MobaPartEtape=9 -MobaId=$vieux"
	Test-Bien 'le joueur est prie d''attendre' (Wait-Ligne 'refuse' 'dit au joueur.*liste de ses joueurs'); Stop-Jeu $j; $tenu.Close(); $tenu = $null
	Test-Bien 'le serveur la relit de lui-meme' (Wait-Ligne 'serveur' 'se lit de nouveau' 20); Test-Bien 'elle n''a pas ete refaite' ([IO.File]::ReadAllLines("$w\comptes.txt")[0] -eq '00000000abcdef01')

	'3. Un joueur d''avant les cles retrouve ses affaires'
	$j = Start-Jeu 'joueur' "-MobaRejoint=127.0.0.1:$Port -MobaAuto -MobaPartEtape=9 -MobaId=$vieux -ini:GameUserSettings:[/Script/MobaArena.EnLigne]:Anciens=127.0.0.1:$Port"
	Test-Bien 'il les retrouve' (Wait-Ligne 'serveur' 'retrouve ses affaires'); $null = Wait-Ligne 'serveur' 'MONDE sauve' 10; Start-Sleep 1
	$n = @(Get-ChildItem "$w\habitants" -Filter *.bin | ForEach-Object { $_.Name }); Test-Bien 'il est deja ecrit sous son nouveau nom, et lui seul' ($n.Count -eq 1 -and $n[0] -ne "$vieux.bin"); Test-Bien 'il entre en jeu' (Wait-Ligne 'joueur' 'MIROIR t=[1-9]')

	'4. La sauvegarde rate quand le dernier joueur s''en va'
	$h = "$w\habitants\$($n[0])"; $tenu = [IO.File]::Open($h, 'Open', 'Read', 'None'); $q = [IO.File]::GetLastWriteTime($h); Stop-Jeu $j
	Test-Bien 'elle rate' (Wait-Ligne 'serveur' 'MONDE non sauve' 90); $deja = @((Read-Journal 'serveur') -match 'MONDE sauve').Count; $tenu.Close(); $tenu = $null
	Test-Bien 'le serveur vide recommence de lui-meme' (Wait-Ligne 'serveur' 'MONDE sauve' 60 $deja); Test-Bien 'le personnage est ecrit' ([IO.File]::GetLastWriteTime($h) -gt $q)
}
finally { if ($tenu) { $tenu.Close() }; foreach ($p in $script:Miens) { Stop-Jeu $p } }
Get-ChildItem $d -Filter *.log | ForEach-Object { $x = @((Read-Journal $_.BaseName) -match 'Fatal error|Ensure condition|Assertion failed'); if ($x.Count) { "RATE  $($_.BaseName) : $($x[0])"; $script:Rate++ } }
if ($script:Rate) { "$($script:Rate) rates"; exit 1 } else { 'tout est bon' }