# Lance un script de l'atelier dans plusieurs Blender a la fois.
# Exemple : .\run.ps1 nature "arbreA arbreB" "plantes" "falaise0 falaise1"
param([Parameter(Mandatory)][string]$Script, [Parameter(ValueFromRemainingArguments)][string[]]$Jobs, [int]$Timeout = 280)
$art = $PSScriptRoot; $log = Join-Path (Split-Path $art) 'Saved\Art'
New-Item -ItemType Directory -Force $log | Out-Null
$vide = Join-Path $log 'vide.txt'; if (-not (Test-Path $vide)) { [IO.File]::WriteAllText($vide, '') }      # entree vide : sinon Blender attend le clavier dans un Start-Job
$ps = foreach ($j in $Jobs) {
    $sc = $Script; if ($j -match '^(\w+):(.+)$') { $sc = $Matches[1]; $j = $Matches[2] }      # "autre_script:travaux" accepte
    $n = $sc + '_' + ($j.Split(' ')[0])
    $p = Start-Process 'D:\Programmes\Blender\blender.exe' -ArgumentList "-b --factory-startup -P `"$art\$sc.py`" -- $j" -PassThru -WindowStyle Hidden -RedirectStandardInput $vide -RedirectStandardOutput "$log\log_$n.txt" -RedirectStandardError "$log\err_$n.txt"
    [pscustomobject]@{ n = $n; p = $p }
}
$ps.p | Wait-Process -Timeout $Timeout -ErrorAction SilentlyContinue
foreach ($x in $ps) {
    if (-not $x.p.HasExited) { "== $($x.n) : TOUJOURS EN COURS (pid $($x.p.Id))" } else { "== $($x.n)" }
    Select-String -Path "$log\log_$($x.n).txt", "$log\err_$($x.n).txt" -Pattern '\[ART|Error|line \d+, in|assert' | Where-Object { $_.Line -notmatch 'HIPEW' } | Select-Object -Last 14 | ForEach-Object { '  ' + $_.Line.Trim() }
}
