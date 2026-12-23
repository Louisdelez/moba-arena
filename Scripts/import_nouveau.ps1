# Importe dans Unreal tout ce que les ateliers ont produit depuis le dernier import (fichier plus recent que son .uasset).
#   .\import_nouveau.ps1            |   .\import_nouveau.ps1 -Sauf 'H16','H17'   (pas encore finis)   |   -Liste : montre seulement
param([string[]]$Sauf = @(), [int]$Timeout = 560, [switch]$Liste, [string]$Log = "imp_nv.log")
$root = Split-Path $PSScriptRoot; $art = "$root\Saved\Art"; $c = "$root\Content\Moba"
function Test-Neuf($f, $u) { if (-not (Test-Path $u)) { return $true }; return $f.LastWriteTime -gt (Get-Item $u).LastWriteTime }
$pas = { param($n) foreach ($x in $Sauf) { if ($n -match "(^|_)$x(_|$)") { return $true } }; return $false }
$tex = @(Get-ChildItem $art -Filter 'T_*.png' | Where-Object { $_.Name -notmatch '_plat\.png$' -and (Test-Neuf $_ $(if ($_.Name -match '^T_(UI_|Minimap)') { "$c\Textures\$($_.BaseName).uasset" } else { "$c\Art\$($_.BaseName).uasset" })) } | ForEach-Object BaseName)
$msh = @(Get-ChildItem $art -Filter 'S*_*.mesh' | Where-Object { Test-Neuf $_ "$c\Meshes\$($_.BaseName).uasset" } | ForEach-Object BaseName)
$tex = @($tex | Where-Object { -not (& $pas $_) }); $msh = @($msh | Where-Object { -not (& $pas $_) })
# Les modeles de la carte (tours, Nexus...) ne sont jamais repris ici : ceux du jeu sont les bons, les fichiers d'essai sont plus recents.
$bon = '^(T|SM|SK)_(H\d|C_|P_|S_|E_|UI_|Minion)'; $tex = @($tex | Where-Object { $_ -match $bon }); $msh = @($msh | Where-Object { $_ -match $bon })
"$($tex.Count) images, $($msh.Count) maillages : $($msh -join ' ')"
if ($Liste) { $tex -join ' '; return }
if (-not ($tex.Count + $msh.Count)) { return }
$h = @($msh | Where-Object { $_ -match '^SK_' }); $m = @($msh | Where-Object { $_ -match '^SM_' }); $st = @(); if ($tex.Count) { $st += 'tex' }
if ($h.Count + $m.Count -or ($tex -match '^T_(H|C_|P_|S_|E_)').Count) { $st += 'mat' }; if ($m.Count) { $st += 'mesh' }; if ($h.Count) { $st += 'hero' }
$only = @($tex | ForEach-Object { "$_." }) + $m + @($h | ForEach-Object { $_ -replace '^SK_', '' })
& "$PSScriptRoot\run_unreal.ps1" -Module art_import -Steps ($st -join ',') -Only ($only -join ',') -Log $Log -Timeout $Timeout
