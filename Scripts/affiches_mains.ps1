# Retouche les mains d'images deja peintes, avec imagegen de ChatGPT en ligne de commande : l'image actuelle est donnee, seul ce que dit la note change.
#   .\affiches_mains.ps1                 toutes les lignes de Art\affiches\retouches_mains.csv (image;note) qui n'ont pas encore de resultat
#   -Qui 'gorn|lior_carte'  filtre   |  -Par 5  demandes en meme temps  |  -Refaire  meme si le resultat existe  |  -Note "..."  consigne en plus  |  -Avec x.png  deuxieme image jointe, modele cite dans la note
#   -Suite  part de l'essai deja fait au lieu de l'original  |  -Seule "..."  remplace la note du fichier
#   -Fiche 50_pepin_lance_pierre  toute la consigne vient de Art\affiches\prompts\<Fiche>.md (pour changer autre chose que les mains)
# Sorties : Art\affiches\apres\essais\mains\<image>.png ; rien n'est remplace dans apres\, a faire apres controle.
param([string]$Qui = '.', [int]$Par = 5, [switch]$Refaire, [string]$Note = '', [string]$Avec = '', [string]$Seule = '', [switch]$Suite, [string]$Fiche = '', [int]$Timeout = 600)
$d = Join-Path (Split-Path $PSScriptRoot) 'Art\affiches'; $tmp = Join-Path (Split-Path $PSScriptRoot) 'Saved\Art\affiches'; $vers = "$d\apres\essais\mains"; New-Item -ItemType Directory -Force $tmp, $vers | Out-Null
$gen = Join-Path $env:USERPROFILE '.codex\generated_images'; $utf = New-Object Text.UTF8Encoding $false
$ordre = @'
Utilise l'outil integre image_gen (imagegen) une seule fois pour RETOUCHER l'image jointe. N'execute aucune commande, ne lis et n'ecris aucun fichier. Transmets a l'outil toute la consigne ci-dessous, sans la raccourcir. Quand l'image est faite, reponds seulement OK.

# Retouche de l'image jointe
C'est une retouche, pas une nouvelle image. Garde exactement la meme image : meme format et meme taille, meme cadrage, meme pose, meme visage et meme expression, meme tenue, memes armes, meme decor, memes couleurs, meme lumiere, meme peinture. Rien ne se deplace. Seules les mains citees changent, a la meme place, a la meme taille, avec la meme peau ou le meme gant.

## A corriger
'@
$regle = @'

## Regle d'anatomie, a verifier doigt par doigt avant de rendre l'image
- Chaque main a exactement cinq doigts : quatre doigts et un pouce. Jamais quatre, jamais six.
- Un poing ferme sur un manche montre quatre doigts distincts, ranges cote a cote le long du manche, separes par des ombres nettes ; le pouce passe de l'autre cote ou par-dessus.
- Une main ouverte montre quatre doigts et un pouce, tous visibles, chacun partant clairement de la paume, avec trois phalanges et des longueurs naturelles.
- Un doigt n'est cache que si un objet le couvre vraiment.
- Pouce du bon cote (main droite et main gauche correctes), poignet et avant-bras dans l'axe, aucune torsion.
- Chaque arme reste entiere et vraiment tenue.
- Aucun texte, aucune signature, aucun symbole ajoute.
'@
$file = New-Object Collections.Generic.List[object]; $cours = @()
foreach ($l in [IO.File]::ReadAllLines("$d\retouches_mains.csv", $utf)) { $n, $t = $l -split ';', 2; if ($t -and $n -match $Qui -and ($Refaire -or -not (Test-Path "$vers\$n.png"))) { $file.Add([pscustomobject]@{ Nom = $n; Texte = $t; Essai = 0 }) } }
"$($file.Count) images a retoucher"
while ($file.Count -or $cours.Count) {
	while ($file.Count -and $cours.Count -lt $Par) {
		$t = $file[0]; $file.RemoveAt(0); $k = "$tmp\mains_$($t.Nom)"
		[IO.File]::WriteAllText("$k.txt", $(if ($Fiche) { ($ordre -split "`r?`n")[0] + "`n`n" + [IO.File]::ReadAllText("$d\prompts\$Fiche.md", $utf) + "`n$Note" } else { $ordre + "`n" + $(if ($Seule) { $Seule } else { $t.Texte }) + $(if ($Note) { "`n$Note" }) + "`n" + $regle }), $utf)
		$a = 'exec --json --skip-git-repo-check --ignore-user-config --sandbox read-only -C "' + $tmp + '" -i "' + $(if ($Suite) { "$vers\$($t.Nom).png" } else { "$d\apres\$($t.Nom).png" }) + '"' + $(if ($Avec) { ' -i "' + $Avec + '"' }) + ' -'
		$codex = Join-Path @(Get-AppxPackage OpenAI.Codex | Sort-Object { [version]$_.Version } -Descending)[0].InstallLocation 'app\resources\codex.exe'
		$p = Start-Process $codex -ErrorAction Stop -ArgumentList $a -PassThru -WindowStyle Hidden -RedirectStandardInput "$k.txt" -RedirectStandardOutput "$k.jsonl" -RedirectStandardError "$k.err"; [void]$p.Handle
		$t | Add-Member -Force P $p; $t | Add-Member -Force K $k; $t | Add-Member -Force T0 (Get-Date); $cours += $t
	}
	Start-Sleep -Seconds 2
	foreach ($t in @($cours)) {
		if (-not $t.P.HasExited) { if (((Get-Date) - $t.T0).TotalSeconds -gt $Timeout) { Stop-Process -Id $t.P.Id -Force; Start-Sleep 1 } else { continue } }
		$cours = @($cours | Where-Object { $_ -ne $t }); $j = [IO.File]::ReadAllText("$($t.K).jsonl", $utf); $img = $null
		if ($j -match '"thread_id":"([^"]+)"') { $img = Get-ChildItem "$gen\$($Matches[1])" -Filter *.png -ErrorAction SilentlyContinue | Sort-Object LastWriteTime | Select-Object -Last 1 }
		$s = [int]((Get-Date) - $t.T0).TotalSeconds
		if ($img) { if (Test-Path "$vers\$($t.Nom).png") { Move-Item "$vers\$($t.Nom).png" ("$vers\$($t.Nom)_vieux_{0:HHmmss}.png" -f (Get-Date)) -Force }; Copy-Item $img.FullName "$vers\$($t.Nom).png" -Force; "{0:HH:mm:ss} fait : $($t.Nom) en $s s, reste $($file.Count + $cours.Count)" -f (Get-Date); continue }
		$e = ($j -split "`n" | Where-Object { $_ -match '"(error|turn.failed)"|limit|agent_message' } | Select-Object -Last 2) -join ' '; if ($e.Length -gt 400) { $e = $e.Substring(0, 400) }; "RATE : $($t.Nom) en $s s : $e"
		if ($j -match 'usage limit|rate.?limit|quota') { 'LIMITE du compte ChatGPT : arret, relancer la meme commande plus tard'; $file.Clear() } elseif (++$t.Essai -lt 3) { $file.Add($t) }
	}
}
'TERMINE'
