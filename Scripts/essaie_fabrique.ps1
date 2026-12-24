# Essaie la version fabriquee : les huit cartes, jouees seules par un robot, sans image, et ce que dit leur journal.
# Une carte qui ne s'ouvre pas, une donnee absente du paquet ou un plantage arretent tout. Environ une minute.
# -Exe : un autre executable (la version rangee dans Distribution, par exemple). -Par : jeux a la fois.
param([string]$Exe='', [int]$Duree=30, [int]$Par=4, [int]$Timeout=110)
$root = Split-Path $PSScriptRoot; if (-not $Exe) { $Exe = "$root\Saved\Fabrique\Windows\MobaArena\Binaries\Win64\MobaArena.exe" }
if (-not (Test-Path $Exe)) { "Executable absent : $Exe"; exit 1 }
$ko = @()
# Les donnees lues par le code doivent etre dans le paquet, a l'identique
$paquet = Join-Path (Split-Path (Split-Path (Split-Path $Exe))) 'Content\Moba'
foreach ($d in 'Donnees', 'Donnees\langues', 'Polices', 'Curseurs') {
    foreach ($f in Get-ChildItem "$root\Content\Moba\$d" -File) {
        $q = "$paquet\$d\$($f.Name)"
        if (-not (Test-Path $q)) { $ko += "absent du paquet : $d\$($f.Name)" }
        elseif ((Get-Item $q).Length -ne $f.Length) { $ko += "different dans le paquet : $d\$($f.Name)" }
    }
}
$cartes = @(@('BoisTordu',''), @('Val',''), @('Pont',''), @('Cratere',''), @('Ile',''), @('Terres',''), @('Terres','lice'), @('Terres','nuee'))
$file = New-Object System.Collections.Queue; $cartes | ForEach-Object { $file.Enqueue($_) }; $cours = @(); $finis = @()
while ($file.Count -or $cours.Count) {
    while ($file.Count -and $cours.Count -lt $Par) {
        $c = $file.Dequeue(); $nom = if ($c[1]) { $c[1] } else { $c[0] }; $out = "$root\Saved\Tests\fabrique_$nom"; New-Item -ItemType Directory -Force $out | Out-Null; $log = "$out\game.log"; if (Test-Path $log) { Remove-Item $log -Force }
        $a = "/Game/Moba/Maps/$($c[0]) -nullrhi -nosound -unattended -nosplash -MobaHero=$(Get-Random -Maximum 90) -MobaAutoPlay -MobaShots=9999 -MobaEnd=$($Duree + 25) -MobaOut=`"$out`" -abslog=`"$log`" -saveddirsuffix=_essai$nom" + $(if ($c[1]) { " -MobaChoix=$($c[1])" })
        $cours += [pscustomobject]@{ Nom = $nom; P = (Start-Process $Exe $a -PassThru -WindowStyle Hidden); T = Get-Date; Log = $log }
    }
    Start-Sleep -Milliseconds 500
    foreach ($x in @($cours | Where-Object { $_.P.HasExited -or ((Get-Date) - $_.T).TotalSeconds -gt $Timeout })) {
        $trop = -not $x.P.HasExited; if ($trop) { Stop-Process -Id $x.P.Id -Force -Confirm:$false }
        $t = if (Test-Path $x.Log) { [IO.File]::ReadAllText($x.Log) } else { '' }; $f = @()
        if ($t -notmatch 'Partie lancee avec') { $f += 'la partie ne commence pas' }
        if ($trop) { $f += 'ne se termine pas' }
        foreach ($m in [regex]::Matches($t, '(?m)^.*(Fatal error|Unhandled Exception|Assertion failed|Ensure condition failed|LogMoba: Error).*$') | Select-Object -First 4) { $f += $m.Value.Trim().Substring(0, [Math]::Min(220, $m.Value.Trim().Length)) }
        foreach ($m in $f) { $ko += "$($x.Nom) : $m" }
        "{0,-10} {1,4:N0} s  {2}" -f $x.Nom, ((Get-Date) - $x.T).TotalSeconds, $(if ($f.Count) { 'ECHEC' } else { 'bon' })
        $finis += $x; $cours = @($cours | Where-Object { $_ -ne $x })
    }
}
# Les reglages laisses par ces essais n'ont rien a faire dans la version a donner
Get-ChildItem (Split-Path (Split-Path (Split-Path $Exe))) -Directory -Filter 'Saved__essai*' -ErrorAction SilentlyContinue | Remove-Item -Recurse -Force -Confirm:$false -ErrorAction SilentlyContinue
if ($ko.Count) { ''; $ko; exit 1 } else { 'Le paquet est complet et les huit cartes se jouent.'; exit 0 }
