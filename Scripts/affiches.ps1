# Repeint les affiches des champions avec imagegen de ChatGPT, en ligne de commande (codex.exe livre avec l'application, compte deja connecte).
#   .\affiches.ps1 -Qui 0            carte puis portrait de Kaldor      |  -Qui 0,3,7  |  -Tout : tous ceux qui manquent
#   -Quoi carte | portrait | les2 (carte et portrait) | paysage (illustration 16:9 des menus et du magasin, d'apres la carte et le portrait neufs)    -Par 3 : demandes en meme temps    |  -Refaire : meme si l'image existe (l'ancienne va dans apres\essais)
#   -Attendre : quand la limite du compte est atteinte, attend sa recharge (heure donnee par ChatGPT) et reprend ; sinon s'arrete
#   -Note "corrige la main gauche"   : consigne ajoutee a la demande
# Entrees : Art\affiches\charte.md, prompts\NN_nom.md, avant\NN_nom_{carte,portrait}.png. Sorties : Art\affiches\apres\NN_nom_{carte,portrait}.png
param([int[]]$Qui = @(), [switch]$Tout, [ValidateSet('carte', 'portrait', 'les2', 'paysage')][string]$Quoi = 'les2', [int]$Par = 3, [switch]$Refaire, [string]$Note = '', [int]$Timeout = 900, [switch]$Attendre)
$d = Join-Path (Split-Path $PSScriptRoot) 'Art\affiches'; $tmp = Join-Path (Split-Path $PSScriptRoot) 'Saved\Art\affiches'; New-Item -ItemType Directory -Force $tmp, "$d\apres\essais" | Out-Null
$gen = Join-Path $env:USERPROFILE '.codex\generated_images'; $utf = New-Object Text.UTF8Encoding $false
$charte = [IO.File]::ReadAllText("$d\charte.md", $utf)
$ordre = "Utilise l'outil integre image_gen (imagegen) une seule fois pour peindre l'image demandee ci-dessous, a partir des images jointes. N'execute aucune commande, ne lis et n'ecris aucun fichier. Transmets a l'outil toute la charte, la fiche et le cadrage, sans les raccourcir. Quand l'image est faite, reponds seulement OK.`n`n"
$cadre = @{
  carte = "# Image demandee : la carte (splash art vertical de l'ecran de chargement)`nImages jointes : image 1 = la carte actuelle, image 2 = le portrait actuel ; ce sont des references d'identite, pas de rendu.`n- Format vertical 2:3 (1024 x 1536), meilleure qualite.`n- Le personnage de la tete aux cuisses, en trois quarts, dans une vraie pose, celle de « La scene de la carte ».`n- Le visage est entre 18 % et 40 % de la hauteur, pres du milieu ; il reste de l'air au-dessus de la coiffe.`n- Rien d'important dans les 6 % du bord gauche et du bord droit : ils seront coupes.`n- Le quart du bas est plus calme et plus sombre : le jeu y ecrit le nom.`n- Un vrai decor peint derriere, avec de la profondeur (premier plan, lieu, lointain dans la brume), moins contraste que le personnage."
  portrait = "# Image demandee : le portrait (image de profil)`nImages jointes : image 1 = la nouvelle carte de ce champion, a suivre pour le visage, la tenue, la peinture et la lumiere : c'est la meme personne, le meme jour ; image 2 = l'ancien portrait, reference d'identite.`n- Format carre (1024 x 1024), meilleure qualite.`n- Tete et haut des epaules, en trois quarts ; la tete occupe a peu pres 65 % de la hauteur, bien au centre.`n- Tout ce qui fait reconnaitre le champion tient dans le cercle inscrit dans le carre : le jeu affiche souvent l'image dans un rond.`n- Regard fort, visage tres eclaire, fond simple et plus sombre dans les tons de la fiche : l'image doit rester lisible a 40 pixels.`n- Suivre « Le portrait » de la fiche."
  paysage = "# Image demandee : l'illustration en paysage (grand splash art des menus et de la boutique)`nImages jointes : image 1 = la nouvelle carte verticale de ce champion, image 2 = son nouveau portrait : a suivre pour le visage, la tenue, l'arme, la peinture et la lumiere, c'est la meme personne, le meme jour ; image 3 = l'illustration en paysage actuelle, a rendre bien plus belle : reference d'identite et de place dans le cadre, pas de rendu.`n- Format paysage 16:9 (1920 x 1080 ou le plus proche possible), meilleure qualite.`n- Le meme moment que « La scene de la carte », vu en plan large de cinema : meme lieu, meme lumiere, meme action, mais une composition pensee pour la largeur, pas la carte elargie. La pose s'ouvre ; le geste, l'arme, le tissu et la magie traversent l'image.`n- Le personnage est grand, de la tete aux cuisses ou aux genoux, dans la moitie droite : son visage est entre 58 % et 68 % de la largeur et entre 25 % et 40 % de la hauteur, tete en haut.`n- Le tiers gauche montre le lieu, profond, plus sombre et plus calme, sans detail important : le jeu y ecrit des textes. Le cinquieme du bas est aussi plus sombre.`n- Rien d'important (tete, coiffe, mains, bout d'arme) dans les 9 % du haut et du bas ni dans les 5 % de gauche et de droite : ces bords peuvent etre coupes.`n- Un vrai decor peint, riche et profond : premier plan flou ou en silhouette, lieu, lointain dans la brume ; le personnage reste le plus contraste."
}
# une image est prete a peindre quand celles qui lui servent de modele existent
$pret = { param($x) $x.Quoi -eq 'carte' -or ((Test-Path "$d\apres\$($x.Nom)_carte.png") -and ($x.Quoi -ne 'paysage' -or (Test-Path "$d\apres\$($x.Nom)_portrait.png"))) }
if ($Tout) { $Qui = 0..89 }
$file = New-Object Collections.Generic.List[object]; $cours = @(); $rates = 0; $reprise = Get-Date
foreach ($n in $Qui) {
  $f = Get-ChildItem "$d\prompts" -Filter ('{0:00}_*.md' -f $n) | Select-Object -First 1; if (-not $f) { "pas de fiche : $n"; continue }
  foreach ($q in $(if ($Quoi -eq 'les2') { 'carte', 'portrait' } else { $Quoi })) { if ($Refaire -or -not (Test-Path "$d\apres\$($f.BaseName)_$q.png")) { $file.Add([pscustomobject]@{ Nom = $f.BaseName; Quoi = $q; Fiche = $f.FullName; Essai = 0 }) } }
}
"$($file.Count) images a peindre"
while ($file.Count -or $cours.Count) {
  if ((Get-Date) -lt $reprise -and -not $cours.Count) { Start-Sleep -Seconds 20; continue }
  while ($cours.Count -lt $Par -and (Get-Date) -ge $reprise) {
    $t = $file | Where-Object { $x = $_; (& $pret $x) -and ($x.Quoi -eq 'carte' -or -not ($file.ToArray() + $cours | Where-Object { $_.Nom -eq $x.Nom -and $_.Quoi -eq 'carte' })) } | Select-Object -First 1
    if (-not $t) { break }; [void]$file.Remove($t); $k = "$tmp\$($t.Nom)_$($t.Quoi)"
    $im = if ($t.Quoi -eq 'carte') { "$d\avant\$($t.Nom)_carte.png", "$d\avant\$($t.Nom)_portrait.png" } elseif ($t.Quoi -eq 'paysage') { "$d\apres\$($t.Nom)_carte.png", "$d\apres\$($t.Nom)_portrait.png", "$d\avant\$($t.Nom)_paysage.png" } else { "$d\apres\$($t.Nom)_carte.png", "$d\avant\$($t.Nom)_portrait.png" }
    [IO.File]::WriteAllText("$k.txt", $ordre + $cadre[$t.Quoi] + $(if ($Note) { "`n- A corriger absolument : $Note" }) + "`n`n" + [IO.File]::ReadAllText($t.Fiche, $utf) + "`n`n" + $charte, $utf)
    $a = 'exec --json --skip-git-repo-check --ignore-user-config --sandbox read-only -C "' + $tmp + '"' + -join ($im | ForEach-Object { ' -i "' + $_ + '"' }) + ' -'
    # l'application se met a jour toute seule et change de dossier : on la cherche a chaque demande
    $codex = Join-Path @(Get-AppxPackage OpenAI.Codex | Sort-Object { [version]$_.Version } -Descending)[0].InstallLocation 'app\resources\codex.exe'; $p = $null
    try { $p = Start-Process $codex -ErrorAction Stop -ArgumentList $a -PassThru -WindowStyle Hidden -RedirectStandardInput "$k.txt" -RedirectStandardOutput "$k.jsonl" -RedirectStandardError "$k.err"; [void]$p.Handle }
    catch { "lancement impossible ($($t.Nom) $($t.Quoi)), nouvel essai dans 60 s : $_"; $file.Insert(0, $t); if (++$rates -ge 15) { 'arret : ChatGPT introuvable'; $file.Clear() }; Start-Sleep -Seconds 60; break }
    $t | Add-Member -Force P $p; $t | Add-Member -Force K $k; $t | Add-Member -Force T0 (Get-Date); $cours += $t
  }
  if (-not $cours.Count -and (Get-Date) -ge $reprise -and -not ($file | Where-Object { & $pret $_ })) { $file | ForEach-Object { "saute (modele absent) : $($_.Nom) $($_.Quoi)" }; break }
  Start-Sleep -Seconds 2
  foreach ($t in @($cours)) {
    if (-not $t.P.HasExited) { if (((Get-Date) - $t.T0).TotalSeconds -gt $Timeout) { Stop-Process -Id $t.P.Id -Force; Start-Sleep 1 } else { continue } }
    $cours = @($cours | Where-Object { $_ -ne $t }); $j = [IO.File]::ReadAllText("$($t.K).jsonl", $utf); $img = $null
    if ($j -match '"thread_id":"([^"]+)"') { $img = Get-ChildItem "$gen\$($Matches[1])" -Filter *.png -ErrorAction SilentlyContinue | Sort-Object LastWriteTime | Select-Object -Last 1 }
    $s = [int]((Get-Date) - $t.T0).TotalSeconds; $o = "$d\apres\$($t.Nom)_$($t.Quoi).png"
    if ($img) {
      if (Test-Path $o) { Move-Item $o ("$d\apres\essais\$($t.Nom)_$($t.Quoi)_{0:HHmmss}.png" -f (Get-Date)) -Force }
      Copy-Item $img.FullName $o -Force; "fait : $($t.Nom) $($t.Quoi) en $s s"
    } else {
      $e = ($j -split "`n" | Where-Object { $_ -match '"(error|turn.failed)"|limit|agent_message' } | Select-Object -Last 2) -join ' '; if ($e.Length -gt 500) { $e = $e.Substring(0, 500) }; "RATE : $($t.Nom) $($t.Quoi) en $s s : $e $(Get-Content "$($t.K).err" -Tail 2 -ErrorAction SilentlyContinue)"
      if ($j -match 'usage limit|rate.?limit|quota') {
        if (-not $Attendre) { "limite du compte ChatGPT atteinte : arret, relancer plus tard avec -Tout"; $file.Clear(); continue }
        $h = (Get-Date).AddMinutes(30); if ((Get-Content "$($t.K).err" -Raw) -match 'resets_in_seconds\\*":(\d+)') { $h = (Get-Date).AddSeconds([int]$Matches[1] + 60) } elseif ($j -match 'try again at (\w+ \d+)\w*, (\d{4} \d+:\d+ [AP]M)') { $h = [datetime]::Parse("$($Matches[1]), $($Matches[2])", [Globalization.CultureInfo]'en-US').AddMinutes(2) } elseif ($j -match 'try again at (\d+:\d+ [AP]M)') { $h = [datetime]::Parse($Matches[1], [Globalization.CultureInfo]'en-US').AddMinutes(2); if ($h -lt (Get-Date)) { $h = $h.AddDays(1) } }
        if ($h -gt $reprise) { $reprise = $h; "limite du compte ChatGPT atteinte : reprise vers {0:dd.MM HH:mm}" -f $h }; $file.Insert(0, $t)
      } elseif (++$t.Essai -lt 3) { $file.Add($t) }
    }
  }
}
