# Range la derniere fabrication (Scripts\fabrique.ps1) en deux dossiers prets a donner : le jeu, et le serveur.
param([string]$Vers = '')
$r = Split-Path $PSScriptRoot; $f = "$r\Saved\Fabrique\Windows"; if (-not $Vers) { $Vers = "$r\Distribution" }
if (-not (Test-Path "$f\MobaArena\Binaries\Win64\MobaArena.exe") -or -not (Test-Path "$f\MobaArena-Win64-Shipping.exe")) { 'Rien a ranger : lancer dabord Scripts\fabrique.ps1'; exit 1 }
foreach ($x in @(@('Jeu', 'jeu'), @('Serveur', 'serveur'))) {
	$d = "$Vers\$($x[0])"; $jeu = $x[1] -eq 'jeu'; New-Item -ItemType Directory -Force $d | Out-Null
	# Central : le service de ce PC et ses comptes, ranges la par central.ps1, ne s'effacent pas
	robocopy $f $d /MIR /XD "$f\MobaArena\Saved" "$d\MobaArena\Saved" "$f\Engine\Saved" "$d\Engine\Saved" "$d\Mods" "$d\Central" 'Saved__*' /XF 'Manifest_*' '*.pdb' 'serveur*.json' 'service.txt' $(if ($jeu) { 'MobaArena.exe' } else { 'MobaArena-Win64-Shipping.exe' }) /NFL /NDL /NJH /NJS /NP /R:1 /W:1 | Out-Null
	robocopy "$r\Mods" "$d\Mods" /E /NFL /NDL /NJH /NJS /NP /R:1 /W:1 | Out-Null
	Get-ChildItem "$r\Scripts\distribution\$($x[1])" -File | ForEach-Object { if (($_.Extension -ne '.json' -and $_.Name -ne 'service.txt') -or -not (Test-Path "$d\$($_.Name)")) { Copy-Item $_.FullName $d -Force } }
	if ($jeu) { Move-Item "$d\MobaArena-Win64-Shipping.exe" "$d\MobaArena.exe" -Force } else { Remove-Item "$d\MobaArena.exe" -Force -ErrorAction SilentlyContinue }
	"{0} : {1:N2} Go" -f $d, ((Get-ChildItem $d -Recurse -File | Measure-Object Length -Sum).Sum / 1GB)
}
exit 0