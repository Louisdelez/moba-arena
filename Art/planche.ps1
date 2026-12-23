# Planche contact : planche.ps1 sortie.png colonnes largeur hauteur image1 image2 ... (chemins complets, fond gris bleu)
param([string]$Out, [int]$Cols, [int]$W, [int]$H, [Parameter(ValueFromRemainingArguments)][string[]]$Files)
Add-Type -AssemblyName System.Drawing
$o = New-Object Drawing.Bitmap ($Cols * $W), ([int][Math]::Ceiling($Files.Count / $Cols) * $H); $g = [Drawing.Graphics]::FromImage($o); $g.InterpolationMode = 'HighQualityBicubic'; $g.Clear([Drawing.Color]::FromArgb(255, 58, 66, 82))
$k = 0; foreach ($f in $Files) { if (Test-Path $f) { $b = [Drawing.Image]::FromFile($f); $s = [Math]::Min($W / $b.Width, $H / $b.Height); $g.DrawImage($b, (New-Object Drawing.Rectangle (($k % $Cols) * $W), ([int][Math]::Floor($k / $Cols) * $H), ([int]($b.Width * $s)), ([int]($b.Height * $s)))); $b.Dispose() } else { "manque $f" }; $k++ }
$o.Save($Out); $g.Dispose(); $o.Dispose()