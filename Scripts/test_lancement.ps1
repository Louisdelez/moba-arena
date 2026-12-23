# Lance le jeu de nombreuses fois, jusqu'aux premieres images de la carte, et compte les plantages.
# Un seul a la fois : un jeu prend pres de 7 Go de memoire video sur 12. Chaque lancement prend le champion suivant.
param([int]$Fois=30, [int]$Par=1, [string]$Extra="")
$root = Split-Path $PSScriptRoot; $s = "$PSScriptRoot\test_game.ps1"; $ko = 0; $ok = 0; $rate = 0; $t0 = Get-Date
for ($i = 0; $i -lt $Fois; $i += $Par) {
    $lot = Get-Date      # un journal plus ancien vient de la fournee precedente : il ne compte pas
    $jobs = 1..$Par | ForEach-Object { Start-Job { param($s,$n,$e,$h) & $s -Name "lance$n" -Hero $h -Shots '99' -End 16 -W 1280 -H 720 -Timeout 90 -Extra $e } -ArgumentList $s,$_,$Extra,(($i + $_ - 1) % 30) }
    $jobs | Wait-Job -Timeout 120 | Out-Null; $jobs | Remove-Job -Force
    foreach ($n in 1..$Par) {
        $log = "$root\Saved\Tests\lance$n\game.log"
        if (-not (Test-Path $log) -or (Get-Item $log).LastWriteTime -lt $lot) { $rate++; "lancement $($i + $n) : aucun journal ecrit"; continue }
        if (Select-String -Path $log -Pattern 'GPU crash detected|Fatal error' -Quiet) { $ko++; Copy-Item $log "$root\Saved\Tests\plantage_$($i + $n).log" -Force }
        elseif (Select-String -Path $log -Pattern 'Partie lancee avec' -Quiet) { $ok++ }
        else { $rate++; Copy-Item $log "$root\Saved\Tests\nonconcluant_$($i + $n).log" -Force; "lancement $($i + $n) : partie non commencee" }
    }
}
"lancements reussis $ok, plantages $ko, non concluants $rate, en {0:N0} s" -f ((Get-Date)-$t0).TotalSeconds
