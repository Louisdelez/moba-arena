# « Quitter » en ligne, a chaque etape : le jeu doit revenir au menu, et le serveur heberge s'arreter seul.
# .\Scripts\essai_quitter.ps1 [-Etapes 0,1,2,3,4] [-Carte 0] [-Port 7830]      0 connexion, 1 salon, 2 choix, 3 chargement, 4 partie
param([int[]]$Etapes = @(0, 1, 2, 3, 4), [int]$Carte = 0, [int]$Port = 7830, [int]$Timeout = 110)
$Racine = Split-Path $PSScriptRoot -Parent; $Exe = 'D:\Programmes\UE_5.9\Engine\Binaries\Win64\UnrealEditor.exe'; $rate = 0
foreach ($e in $Etapes)
{
	$d = "$Racine\Saved\Tests\quitter_$e"; New-Item -ItemType Directory -Force $d | Out-Null; Get-ChildItem $d -File | Remove-Item -Force -Confirm:$false; $po = $Port + $e
	$q = "-MobaHeberge -MobaCarte=$Carte -MobaPort=$po"; if ($e -eq 0) { $q = "-MobaRejoint=127.0.0.1:$po" }; if ($Carte -eq 5) { $q += ' -MobaMonde=_quitter' }
	$a = "`"$Racine\MobaArena.uproject`" -MobaLangue=fr -game -nullrhi -nosound -unattended -nosplash -nopause -RenderOffScreen $q -MobaAuto -MobaSeul -MobaPartEtape=$e -MobaMonNom=Essai -MobaId=7d1 -MobaOut=`"$d`" -abslog=`"$d\joueur.log`""
	$p = Start-Process $Exe $a -PassThru -WindowStyle Hidden; $t0 = Get-Date; $null = $p.Handle; $p | Wait-Process -Timeout $Timeout -ErrorAction SilentlyContinue; $bFini = $p.HasExited; if (-not $bFini) { Stop-Process -Id $p.Id -Force -Confirm:$false }
	$l = @(Get-Content "$d\joueur.log" -Encoding UTF8 | Where-Object { $_ -match 'EN LIGNE|Fatal|Ensure|Assert' } | ForEach-Object { $_.Substring([Math]::Min(30, $_.Length)) }); $ok = [bool]($l -match 'REUSSI') -and $bFini
	# Le serveur heberge doit s'arreter seul, au plus dix secondes apres
	$reste = @(); if ($e -gt 0) { $t1 = Get-Date; do { $reste = @(Get-CimInstance Win32_Process -Filter "Name='UnrealEditor.exe'" | Where-Object { $_.CommandLine -match "-MobaServeur.*-MobaPort=$po " }); if ($reste.Count) { Start-Sleep 1 } } while ($reste.Count -and ((Get-Date) - $t1).TotalSeconds -lt 10); foreach ($x in $reste) { Stop-Process -Id $x.ProcessId -Force -Confirm:$false } }
	if (-not $ok -or $reste.Count) { $rate++ }; "[etape $e] $([int]((Get-Date) - $t0).TotalSeconds) s : $(if ($ok) { 'retour au menu' } else { 'RATE' })$(if ($reste.Count) { ', SERVEUR RESTE OUVERT' })"; $l | Select-Object -Last 5 | ForEach-Object { "   $($_.Substring(0, [Math]::Min(230, $_.Length)))" }
}
exit $rate