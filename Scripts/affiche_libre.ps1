# Peint une image unique avec imagegen de ChatGPT, en ligne de commande : ecran d'accueil, affiche... (les champions : affiches.ps1)
#   .\affiche_libre.ps1 -Fiche accueil_decor -Images "x.png","y.png" -Vers accueil_decor -Nombre 2
# Entrees : Art\affiches\prompts\<Fiche>.md et charte.md. Sorties : Art\affiches\apres\essais\<Vers>_1.png, _2.png... ; choisir la meilleure et la copier dans apres\<Vers>.png
#   -Note "..." : correction a ajouter    |   -Debut 3 : numero du premier essai
param([Parameter(Mandatory)][string]$Fiche, [string[]]$Images = @(), [Parameter(Mandatory)][string]$Vers, [int]$Nombre = 1, [int]$Debut = 1, [string]$Note = '', [int]$Timeout = 900)
$r = Split-Path $PSScriptRoot; $d = "$r\Art\affiches"; $tmp = "$r\Saved\Art\affiches"; $utf = New-Object Text.UTF8Encoding $false; New-Item -ItemType Directory -Force $tmp, "$d\apres\essais" | Out-Null
foreach ($i in $Images) { if (-not (Test-Path $i)) { throw "image absente : $i" } }
$ordre = "Utilise l'outil integre image_gen (imagegen) une seule fois pour peindre l'image demandee ci-dessous, a partir des images jointes. N'execute aucune commande, ne lis et n'ecris aucun fichier. Transmets a l'outil toute la fiche et toute la charte, sans les raccourcir. Quand l'image est faite, reponds seulement OK.`n`n"
$texte = $ordre + [IO.File]::ReadAllText("$d\prompts\$Fiche.md", $utf) + $(if ($Note) { "`n## A corriger absolument`n$Note`n" }) + "`n`n" + [IO.File]::ReadAllText("$d\charte.md", $utf)
$codex = Join-Path @(Get-AppxPackage OpenAI.Codex | Sort-Object { [version]$_.Version } -Descending)[0].InstallLocation 'app\resources\codex.exe'
$cours = foreach ($n in $Debut..($Debut + $Nombre - 1)) {
  $k = "$tmp\$($Vers)_$n"; [IO.File]::WriteAllText("$k.txt", $texte, $utf)
  $a = 'exec --json --skip-git-repo-check --ignore-user-config --sandbox read-only -C "' + $tmp + '"' + -join ($Images | ForEach-Object { ' -i "' + $_ + '"' }) + ' -'
  $p = Start-Process $codex -ErrorAction Stop -ArgumentList $a -PassThru -WindowStyle Hidden -RedirectStandardInput "$k.txt" -RedirectStandardOutput "$k.jsonl" -RedirectStandardError "$k.err"; [void]$p.Handle
  [pscustomobject]@{ N = $n; K = $k; P = $p; T0 = Get-Date }
}
foreach ($t in $cours) {
  if (-not $t.P.WaitForExit($Timeout * 1000)) { Stop-Process -Id $t.P.Id -Force; Start-Sleep 1 }
  $j = [IO.File]::ReadAllText("$($t.K).jsonl", $utf); $img = $null
  if ($j -match '"thread_id":"([^"]+)"') { $img = Get-ChildItem "$env:USERPROFILE\.codex\generated_images\$($Matches[1])" -Filter *.png -ErrorAction SilentlyContinue | Sort-Object LastWriteTime | Select-Object -Last 1 }
  if ($img) { Copy-Item $img.FullName "$d\apres\essais\$($Vers)_$($t.N).png" -Force; "fait : $($Vers)_$($t.N) en $([int]((Get-Date) - $t.T0).TotalSeconds) s" }
  else { "RATE : $($Vers)_$($t.N) : " + $j.Substring([Math]::Max(0, $j.Length - 500)) + ' ' + (Get-Content "$($t.K).err" -Tail 2 -ErrorAction SilentlyContinue) }
}
