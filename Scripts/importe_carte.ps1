# Importe une carte complete dans Unreal, par parties independantes menees de front, puis assemble son niveau.
#   .\importe_carte.ps1 -Carte Val            tout ce qui est plus recent que dans Unreal, puis matiere du sol et niveau
#   .\importe_carte.ps1 -Carte Val -Niveau    seulement le niveau (apres Art\decor_carte.py)
param([Parameter(Mandatory)][ValidateSet('Val','Pont','Cratere','Ile')][string]$Carte, [switch]$Niveau, [switch]$SansSol, [int]$Timeout = 500)
$root = Split-Path $PSScriptRoot; $art = "$root\Saved\Art"; $c = "$root\Content\Moba"; $t0 = Get-Date
function Test-Neuf($f, $u) { (-not (Test-Path $u)) -or $f.LastWriteTime -gt (Get-Item $u).LastWriteTime }
$lance = { param($r, $m, $e, $o, $l, $t) & "$r\Scripts\run_unreal.ps1" -Module $m -Steps $e -Only $o -Log $l -Timeout $t }
$jobs = @()
if (-not $Niveau) {
    $tex = @(Get-ChildItem $art -Filter "T_*$Carte.png" | Where-Object { $_.BaseName -in "T_Sol$Carte", "T_Zone$Carte", "T_Biome$Carte", "T_Minimap$Carte" -and (Test-Neuf $_ $(if ($_.Name -match 'Minimap') { "$c\Textures\$($_.BaseName).uasset" } else { "$c\Art\$($_.BaseName).uasset" })) } | ForEach-Object BaseName)
    $tk = @(Get-ChildItem $art -Filter 'T_K_*.png' | Where-Object { Test-Neuf $_ "$c\Art\$($_.BaseName).uasset" } | ForEach-Object BaseName)
    $mk = @(Get-ChildItem $art -Filter 'SM_K_*.mesh' | Where-Object { Test-Neuf $_ "$c\Meshes\$($_.BaseName).uasset" } | ForEach-Object BaseName)
    if ($tex.Count + $tk.Count + $mk.Count) { $jobs += Start-Job $lance -ArgumentList $root, 'art_import', 'tex,mesh', ((@($tex) + $tk + $mk | ForEach-Object { "$_." }) -join ','), "carte_${Carte}_a.log", $Timeout }
    if (@(Get-ChildItem $art -Filter "SM_Terrain${Carte}*.mesh" | Where-Object { Test-Neuf $_ "$c\Meshes\$($_.BaseName).uasset" }).Count) {
        $jobs += Start-Job $lance -ArgumentList $root, 'art_import', 'mesh', "SM_Terrain${Carte}T,SM_Terrain${Carte}V", "carte_${Carte}_b.log", $Timeout
        $jobs += Start-Job $lance -ArgumentList $root, 'art_import', 'mesh', "SM_Terrain${Carte}I,SM_Terrain${Carte}E", "carte_${Carte}_c.log", $Timeout
    }
    $jobs | Wait-Job -Timeout ($Timeout + 20) | Out-Null
    $jobs | ForEach-Object { Receive-Job $_ | Where-Object { $_ -match 'maillages :|termine|ERREUR|Error|ECHEC|absent' } }
    "pieces : {0:n0} s ({1} images, {2} pieces)" -f ((Get-Date) - $t0).TotalSeconds, ($tex.Count + $tk.Count), $mk.Count
}
& "$PSScriptRoot\run_unreal.ps1" -Module cartes -Steps $(if ($Niveau -or $SansSol) { 'level' } else { 'sol,level' }) -Only $Carte -Log "carte_${Carte}_niveau.log" -Timeout $Timeout | Where-Object { $_ -match 'ERREUR|Error|ECHEC|absent|enregistre|termine|refuse' }
"total : {0:n0} s" -f ((Get-Date) - $t0).TotalSeconds
