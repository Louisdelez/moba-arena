# Prépare la bande-annonce pour le site : site/videos (hors du dépôt, trop lourd) et l'image d'attente.
#   film.ps1 [-Source D:\Film\bande-annonce.mp4] [-Attente 163]
param([string]$Source = 'D:\Film\bande-annonce.mp4', [double]$Attente = 163)
$ff = (Get-Command ffmpeg -ErrorAction SilentlyContinue).Source; if (-not $ff) { $ff = 'D:\Programmes\ffmpeg\ffmpeg-9.1-full_build\bin\ffmpeg.exe' }
$site = Split-Path $PSScriptRoot; $v = Join-Path $site 'videos'; New-Item -ItemType Directory -Force $v | Out-Null
$couleur = '-pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709'
$p = foreach ($t in @(1080, 23, 6), @(720, 24, 2.6)) {
    $debit = ([string]$t[2]).Replace(',', '.'); $reserve = ([string]($t[2] * 2)).Replace(',', '.')
    Start-Process $ff -NoNewWindow -PassThru -ArgumentList "-y -v error -i `"$Source`" -map 0:v -map 0:a -map_metadata -1 -vf scale=-2:$($t[0]):flags=lanczos -c:v libx264 -preset medium -profile:v high -g 120 -crf $($t[1]) -maxrate ${debit}M -bufsize ${reserve}M $couleur -c:a aac -b:a 160k -movflags +faststart `"$v\bande-annonce-$($t[0]).mp4`""
}
& $ff -y -v error -ss $Attente.ToString([Globalization.CultureInfo]::InvariantCulture) -i $Source -frames:v 1 -vf scale=1600:-2:flags=lanczos -c:v libwebp -quality 82 "$site\images\bande-annonce.webp"
$p | ForEach-Object { $_.WaitForExit() }
Get-ChildItem $v, "$site\images\bande-annonce.webp" | ForEach-Object { '{0}  {1:N1} Mo' -f $_.Name, ($_.Length / 1MB) }
