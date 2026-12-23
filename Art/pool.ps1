# Enchaine beaucoup de travaux en gardant toujours N Blender occupes. Exemple :
#   .\pool.ps1 -Max 5 'decor:nexus' 'decor:grotte0' 'nature:falaise0'
param([Parameter(Mandatory, ValueFromRemainingArguments)][string[]]$Jobs, [int]$Max = 5, [int]$Timeout = 900)
$art = $PSScriptRoot; $log = Join-Path (Split-Path $art) 'Saved\Art'; $vide = Join-Path $log 'vide.txt'
if (-not (Test-Path $vide)) { [IO.File]::WriteAllText($vide, '') }
# Plusieurs ateliers peuvent travailler en meme temps : quatre Blender au plus sur tout le PC, dont deux cuissons de champion.
$legers = 0..3 | ForEach-Object { [Threading.Mutex]::new($false, "Global\MobaBlender$_") }; $lourds = 0..1 | ForEach-Object { [Threading.Mutex]::new($false, "Global\MobaCuisson$_") }
# Le chef d'atelier filme le jeu : les cuissons lourdes attendent (fichier pose par test_game.ps1, ignore s'il a plus de dix minutes).
$pause = Join-Path $log 'pause_gpu.txt'
function Test-Pause { (Test-Path $pause) -and ((Get-Date) - (Get-Item $pause).LastWriteTime).TotalMinutes -lt 10 }
function Get-Place($L, $Pris) { for ($i = 0; $i -lt $L.Count; $i++) { if ($Pris -contains $i) { continue }; try { if ($L[$i].WaitOne(0)) { return $i } } catch [Threading.AbandonedMutexException] { return $i } }; return -1 }
$q = [Collections.Queue]::new($Jobs); $run = @(); $fin = @(); $t0 = Get-Date
while ($q.Count -or $run.Count) {
    while ($q.Count -and $run.Count -lt $Max) {
        $b = -1; if ($q.Peek() -match ':champion') { if (Test-Pause) { break }; $b = Get-Place $lourds @($run.b); if ($b -lt 0) { break } }
        $a = Get-Place $legers @($run.a); if ($a -lt 0) { if ($b -ge 0) { $lourds[$b].ReleaseMutex() }; break }
        $sc, $j = $q.Dequeue().Split(':', 2); $n = $sc + '_' + ($j.Split(' ')[0])
        $p = Start-Process 'D:\Programmes\Blender\blender.exe' -ArgumentList "-b --factory-startup -P `"$art\$sc.py`" -- $j" -PassThru -WindowStyle Hidden -RedirectStandardInput $vide -RedirectStandardOutput "$log\log_$n.txt" -RedirectStandardError "$log\err_$n.txt"
        $null = $p.Handle; $run += [pscustomobject]@{ n = $n; p = $p; t = Get-Date; a = $a; b = $b }
    }
    Start-Sleep -Milliseconds 400
    foreach ($x in @($run | Where-Object { $_.p.HasExited })) {
        $legers[$x.a].ReleaseMutex(); if ($x.b -ge 0) { $lourds[$x.b].ReleaseMutex() }
        $bad = Select-String -Path "$log\log_$($x.n).txt", "$log\err_$($x.n).txt" -Pattern 'Error|line \d+, in' | Where-Object { $_.Line -notmatch 'HIPEW' }
        $ex = (Select-String -Path "$log\log_$($x.n).txt" -Pattern 'export (\S+) (\d+) sommets (\d+)' | ForEach-Object { "$($_.Matches[0].Groups[1].Value) $($_.Matches[0].Groups[3].Value) tri" }) -join ', '
        "{0,4} s  {1,-22} {2,3} s  {3}" -f [int]((Get-Date) - $t0).TotalSeconds, $x.n, [int]((Get-Date) - $x.t).TotalSeconds, $(if ($bad) { 'ECHEC ' + (($bad | Select-Object -Last 2).Line -join ' | ') } else { $ex })
    }
    $run = @($run | Where-Object { -not $_.p.HasExited })
    if (((Get-Date) - $t0).TotalSeconds -gt $Timeout) { foreach ($x in $run) { "ARRETE (trop long) $($x.n)"; Stop-Process -Id $x.p.Id -Force }; "non lances : $($q -join ', ')"; break }
}
"TERMINE en $([int]((Get-Date) - $t0).TotalSeconds) s"
