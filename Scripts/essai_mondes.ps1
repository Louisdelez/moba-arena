# Ouvre des mondes de survie abimes, incomplets, anciens ou tenus par un autre programme : rien ne doit etre perdu ni ecrase.
# .\Scripts\essai_mondes.ps1 [-Ancien <dossier d'un monde de l'ancien format>] [-Cas v1,abime,mort,absent,tenu] [-Par 2]
# Part du monde _essai, que laisse l'essai automatique de la survie (-MobaEssaiTerres).
param([string]$Ancien = '', [string]$Cas = 'v1,abime,mort,absent,tenu', [int]$Par = 2, [int]$Timeout = 110)
$Racine = Split-Path $PSScriptRoot -Parent; $Mondes = "$Racine\Saved\Mondes"; $Bon = "$Mondes\_essai"
if (-not (Test-Path "$Bon\monde.bin")) { 'Il faut le monde _essai : lancez d''abord -MobaEssaiTerres'; exit 1 }
function Copy-Monde([string]$De, [string]$Vers) { if (Test-Path $Vers) { [IO.Directory]::Delete($Vers, $true) }; Copy-Item $De $Vers -Recurse; Remove-Item "$Vers\verrou" -ErrorAction SilentlyContinue }
function Break-Fichier([string]$F) { $o = [IO.File]::ReadAllBytes($F); for ($i = 40; $i -lt $o.Length; $i += 97) { $o[$i] = $o[$i] -bxor 0x5A }; [IO.File]::WriteAllBytes($F, $o) }
function Get-Empreinte([string]$F) { if (Test-Path $F) { (Get-FileHash $F -Algorithm SHA1).Hash } else { 'aucun' } }
$tenu = $null; $avant = @{}; $liste = @($Cas.Split(',') | Where-Object { $_ -ne 'v1' -or $Ancien })
foreach ($c in $liste)
{
	$d = "$Mondes\_t_$c"; Copy-Monde $(if ($c -eq 'v1') { $Ancien } else { $Bon }) $d
	if ($c -eq 'abime') { Copy-Item "$d\monde.bin" "$d\monde_avant.bin" -Force; Break-Fichier "$d\monde.bin" }
	if ($c -eq 'mort') { Get-ChildItem $d -Filter 'monde*.bin' | ForEach-Object { Break-Fichier $_.FullName } }
	if ($c -eq 'absent') { Get-ChildItem $d -Filter 'monde*' | Remove-Item -Confirm:$false }
	$avant[$c] = Get-Empreinte "$d\monde.bin"
	if ($c -eq 'tenu') { $tenu = [IO.File]::Open("$d\monde.bin", 'Open', 'ReadWrite', 'None') }
}
try
{
	$j = @(); foreach ($c in $liste)
	{
		while (@($j | Where-Object { $_.State -eq 'Running' }).Count -ge $Par) { Start-Sleep -Milliseconds 400 }
		$j += Start-Job -ArgumentList $PSScriptRoot, $c, $Timeout -ScriptBlock { param($s, $c, $t) & "$s\test_game.ps1" -Name "monde_$c" -Hero 0 -Shots 999 -End 12 -Timeout $t -NoRender -Carte Terres -Extra "-MobaMonde=_t_$c" }
	}
	$j | Wait-Job | Receive-Job; $j | Remove-Job
}
finally { if ($tenu) { $tenu.Close() } }
foreach ($c in $liste)
{
	$d = "$Mondes\_t_$c"; $ap = Get-Empreinte "$d\monde.bin"; "== $c : monde.bin $(if ($ap -eq $avant[$c]) { 'inchange' } else { 'change' }) ; $((Get-ChildItem $d -File | ForEach-Object { $_.Name }) -join ' ')"
	Get-Content "$Racine\Saved\Tests\monde_$c\game.log" -Encoding UTF8 | Where-Object { $_ -match 'MONDE|HABITANT|Fatal|Assert' -and $_ -notmatch 'commandline' } | ForEach-Object { '   ' + $_.Substring([Math]::Min(30, $_.Length), [Math]::Min(200, $_.Length - [Math]::Min(30, $_.Length))) }
}
