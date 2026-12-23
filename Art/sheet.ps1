# Planche contact des apercus : .\sheet.ps1 sortie.png 4 460 SM_TreeA SM_TreeB ...
param([string]$Out, [int]$Cols = 4, [int]$Cell = 440, [Parameter(ValueFromRemainingArguments)][string[]]$Names)
Add-Type -AssemblyName System.Drawing
$dir = Join-Path (Split-Path $PSScriptRoot) 'Saved\Art\preview'
$rows = [math]::Ceiling($Names.Count / $Cols)
$b = New-Object System.Drawing.Bitmap ($Cols * $Cell), ($rows * $Cell)
$g = [System.Drawing.Graphics]::FromImage($b); $g.InterpolationMode = 'HighQualityBicubic'; $g.Clear([System.Drawing.Color]::FromArgb(60, 62, 70))
$f = New-Object System.Drawing.Font 'Segoe UI', 13
for ($i = 0; $i -lt $Names.Count; $i++) {
    $p = Join-Path $dir ($Names[$i] + '.png'); $x = ($i % $Cols) * $Cell; $y = [math]::Floor($i / $Cols) * $Cell
    if (Test-Path $p) { $im = [System.Drawing.Image]::FromFile($p); $s = [math]::Min($Cell / $im.Width, $Cell / $im.Height); $g.DrawImage($im, [int]$x, [int]$y, [int]($im.Width * $s), [int]($im.Height * $s)); $im.Dispose() }
    $g.DrawString($Names[$i], $f, [System.Drawing.Brushes]::White, $x + 6, $y + 4)
}
$b.Save((Join-Path $dir $Out)); $g.Dispose(); $b.Dispose(); Join-Path $dir $Out
