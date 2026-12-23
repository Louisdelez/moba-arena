# Petite carte d'une epreuve : assemble les vues du dessus prises par test_game.ps1 en une image de 256 m de cote.
# Ex. : .\minicarte_epreuve.ps1 -Vues m1 -Genre 1 -Centres "-8533/-8533+0/-8533+..." -Cote 8533
param([string]$Vues, [int]$Genre = 1, [string]$Centres, [double]$Cote = 8533, [int]$Taille = 2048, [double]$Gain = 1.7, [double]$Fond = 0.03)
Add-Type -AssemblyName System.Drawing
$racine = Split-Path $PSScriptRoot; $f = Get-ChildItem "$racine\Saved\Tests\$Vues\Shots" -Filter 'shot_*.png' | Sort-Object Name; $c = $Centres -split '\+'
$b = New-Object Drawing.Bitmap $Taille, $Taille; $g = [Drawing.Graphics]::FromImage($b); $g.InterpolationMode = 'HighQualityBicubic'; $g.PixelOffsetMode = 'HighQuality'; $g.Clear([Drawing.Color]::FromArgb(255, 6, 7, 11)); $k = $Taille / 25600.0
$m = New-Object Drawing.Imaging.ColorMatrix; $m.Matrix00 = $m.Matrix11 = $m.Matrix22 = $Gain; $m.Matrix40 = $m.Matrix41 = $m.Matrix42 = $Fond; $a = New-Object Drawing.Imaging.ImageAttributes; $a.SetColorMatrix($m); $a.SetWrapMode('TileFlipXY')
for ($i = 0; $i -lt $c.Count -and $i -lt $f.Count; $i++)
{
	$xy = $c[$i] -split '/' | ForEach-Object { [double]::Parse($_, [Globalization.CultureInfo]::InvariantCulture) }; $im = [Drawing.Image]::FromFile($f[$i].FullName)
	$x0 = [math]::Round(($xy[0] - $Cote / 2 + 12800) * $k); $y0 = [math]::Round(($xy[1] - $Cote / 2 + 12800) * $k); $x1 = [math]::Round(($xy[0] + $Cote / 2 + 12800) * $k); $y1 = [math]::Round(($xy[1] + $Cote / 2 + 12800) * $k)
	$g.DrawImage($im, (New-Object Drawing.Rectangle $x0, $y0, ($x1 - $x0), ($y1 - $y0)), 0, 0, $im.Width, $im.Height, 'Pixel', $a); $im.Dispose()
}
$g.Dispose(); $b.Save("$racine\Saved\Art\T_UI_MiniE$Genre.png"); $b.Dispose(); "T_UI_MiniE$Genre.png"