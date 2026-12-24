# Met les affiches peintes (Art\affiches\apres) au format du jeu : Saved\Art\T_UI_K<n>.png (540 x 880) et T_UI_P<n>.png (384 x 384), T_UI_F<n>.png (paysage, 1920 x 1080). Importer ensuite avec import_nouveau.ps1.
#   .\affiches_jeu.ps1            toutes    |   -Qui 0,3   |   -Planche carte -Vers x.png : feuille de controle (avec -Qui), sans rien ecrire pour le jeu
# Les cartes sont en 2:3 et le jeu les veut un peu plus etroites : on coupe les cotes. $dec deplace la coupe (-1 garde le bord gauche, 1 le bord droit).
# Paysages : on coupe le haut et le bas ; une ligne « F12 -0.5 » de decalages.txt garde plutot le haut, « F12 0.5 » plutot le bas.
param([int[]]$Qui = (0..89), [ValidateSet('', 'carte', 'portrait', 'paysage')][string]$Planche = '', [string]$Vers = '', [int]$Large = 300, [int]$Col = 5)
Add-Type -AssemblyName System.Drawing
$r = Split-Path $PSScriptRoot; $d = "$r\Art\affiches\apres"; $dec = @{}; $inv = [Globalization.CultureInfo]::InvariantCulture
if (Test-Path "$r\Art\affiches\decalages.txt") { Get-Content "$r\Art\affiches\decalages.txt" | ForEach-Object { if ($_ -match '^(F?\d+)\s+(-?[\d.]+)') { $dec[$Matches[1]] = [double]::Parse($Matches[2], $inv) } } }
function Get-Dec($x, $quoi) { $c = $(if ($quoi -eq 'paysage') { "F$x" } elseif ($quoi -eq 'carte') { "$x" } else { '' }); if ($c -and $dec.ContainsKey($c)) { $dec[$c] } else { 0 } }
function New-Vue($f, [int]$w, [int]$h, [double]$q) {
  $i = [Drawing.Image]::FromFile($f); $k = [Math]::Min($i.Width / $w, $i.Height / $h); $lw = $w * $k; $lh = $h * $k
  $b = New-Object Drawing.Bitmap $w, $h, ([Drawing.Imaging.PixelFormat]::Format24bppRgb); $g = [Drawing.Graphics]::FromImage($b); $g.InterpolationMode = 'HighQualityBicubic'; $g.PixelOffsetMode = 'HighQuality'
  $a = New-Object Drawing.Imaging.ImageAttributes; $a.SetWrapMode('TileFlipXY')
  $g.DrawImage($i, (New-Object Drawing.Rectangle 0, 0, $w, $h), [single](($i.Width - $lw) / 2 * (1 + $q)), [single](($i.Height - $lh) / 2 * (1 + $q)), [single]$lw, [single]$lh, [Drawing.GraphicsUnit]::Pixel, $a)
  $g.Dispose(); $i.Dispose(); return $b
}
if ($Planche) {
  $h = $(if ($Planche -eq 'carte') { [int]($Large * 880 / 540) } elseif ($Planche -eq 'paysage') { [int]($Large * 9 / 16) } else { $Large }); $n = $Qui.Count; $li = [Math]::Ceiling($n / $Col)
  $P = New-Object Drawing.Bitmap ($Col * $Large), ([int]$li * $h); $g = [Drawing.Graphics]::FromImage($P); $f = New-Object Drawing.Font('Arial', [single]14, [Drawing.FontStyle]::Bold); $c = 0
  foreach ($x in $Qui) { $s = Get-ChildItem $d -Filter ('{0:00}_*_{1}.png' -f $x, $Planche) | Select-Object -First 1; $X0 = ($c % $Col) * $Large; $Y0 = [Math]::Floor($c / $Col) * $h; $c++
    if ($s) { $v = New-Vue $s.FullName $Large $h (Get-Dec $x $Planche); $g.DrawImage($v, $X0, $Y0, $Large, $h); $v.Dispose() }; $g.FillRectangle([Drawing.Brushes]::Black, $X0, $Y0, 34, 24); $g.DrawString("$x", $f, [Drawing.Brushes]::White, $X0, $Y0) }
  $P.Save($Vers); $g.Dispose(); $P.Dispose(); return "planche : $Vers"
}
$n = 0; foreach ($x in $Qui) { foreach ($t in @('carte', 'K', 540, 880), @('portrait', 'P', 384, 384), @('paysage', 'F', 1920, 1080)) {
  $s = Get-ChildItem $d -Filter ('{0:00}_*_{1}.png' -f $x, $t[0]) | Select-Object -First 1; if (-not $s) { "manque : $x $($t[0])"; continue }
  $v = New-Vue $s.FullName $t[2] $t[3] (Get-Dec $x $t[0]); $v.Save("$r\Saved\Art\T_UI_$($t[1])$x.png", [Drawing.Imaging.ImageFormat]::Png); $v.Dispose(); $n++
} }
"$n images au format du jeu"
