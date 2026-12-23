# Ecrit Art\affiches\prompts\NN_nom.md : identite (CHAMPIONS.md, CHAMPIONS_60.md), histoire (champions*.py), mise en scene (affiches\scenes_*.txt : « NN || scene || portrait »).
$r = Split-Path $PSScriptRoot; $d = "$r\Art\affiches"; $utf = New-Object Text.UTF8Encoding $false
$id = @{}
$id[1] = 'Sylve, l''Arbalétrière des Brumes — Tireuse — Les Marches', 'Elfe chasseuse de primes, longues oreilles, visage fin et dur, grand chapeau de cuir, poncho vert usé, cheveux bleu nuit avec une natte blanche. Un renard de brume vert pâle, translucide, vit sur son épaule. Arme : arbalète à barillet, ornée d''une tête de renard en laiton. Couleur : VERT BRUME.'
$id[2] = 'Ignara, la Dernière Braise — Mage — Sahr-Vey', 'Femme faite de verre fumé noir, fissuré d''orange, le feu visible sous la peau ; couronne de verre en fusion, drapé et bijoux d''or noirci. Tenue digne, corps couvert de plaques de verre comme une armure. Arme : sceptre d''obsidienne à trois flammes. Couleur : ORANGE DE BRAISE.'
$id[3] = 'Gorn, le Gardien de Granit — Tank — Les Carrières de Grom', 'Rhinocéros humanoïde massif dont la peau tourne au granit, corne immense cerclée de métal, anneau d''or à l''oreille, barbiche grise, écharpe jaune, harnais de carrier en cuir et corde. Armes : croc de grue forgé gravé de runes, bloc de pierre taillé fixé au bras comme un bouclier. Couleur : JAUNE AMBRE sur gris pierre.'
$id[4] = 'Vesper, l''Ombre de Minuit — Assassin — Noctaine', 'Chauve-souris humanoïde mince et élégante, grandes oreilles, fourrure sombre à reflets violets, ailes portées comme une cape, queue-de-pie violette à col haut, gilet, jabot clair. Arme : éventail de dagues. Couleur : VIOLET.'
$id[5] = 'Elwen, la Veilleuse de Lune — Soutien — Hoshira', 'Jeune femme de 25 ans, infirmière des quais, cheveux bleus, bandeau rouge et blanc noué en grand nœud, veste courte de travail blanche et bleue à revers rouges, chemise rayée, tatouage lumineux sur le bras. Un poisson-lanterne aux lueurs bleues flotte près d''elle. Pouvoir : un éclat de lune volé, sous forme de rubans de lumière. Couleur : BLEU LUNE.'
foreach ($f in 'CHAMPIONS.md', 'CHAMPIONS_60.md') {
  $n = -1; foreach ($l in [IO.File]::ReadAllLines("$r\Art\$f", $utf)) {
    if ($l -match '^### (\d+) - (.+)$') { $n = [int]$Matches[1]; $id[$n] = @($Matches[2], '') } elseif ($l -match '^## ') { $n = -1 }
    elseif ($n -ge 0 -and $l.Trim() -and -not $id[$n][1]) { $id[$n][1] = $l -replace '^(Squelette )?(Quinn|Manny)( \([^)]*\))?\. ', '' -replace '\s*Accent \([^)]*\)\.?', '' -replace '\s*\((modele a part|accessoire)[^)]*\)', '' -replace ' Deuxieme forme : [^.]*\.', '' }
  }
}
$hist = @{}
$t = [IO.File]::ReadAllText("$r\Scripts\champions.py", $utf); foreach ($m in [regex]::Matches($t, '(?s)dict\(id=(\d+),.*?histoire="([^"]+)"')) { $hist[[int]$m.Groups[1].Value] = $m.Groups[2].Value }
$t = [IO.File]::ReadAllText("$r\Scripts\champions_60.py", $utf); foreach ($m in [regex]::Matches($t, '(?m)^c\((\d+), .*\r?\n\s*"[^"]*",\r?\n\s*"([^"]+)"')) { $hist[[int]$m.Groups[1].Value] = $m.Groups[2].Value }
$hist[1] = 'Chasseuse de primes. Ne rate jamais, ne paie jamais. Le renard, lui, a des principes.'; $hist[2] = 'Née dans le dernier four de sa ville. Fière, théâtrale, terrifiée par la pluie.'; $hist[3] = 'Tailleur de pierre. Il a bâti les ponts de Hautegarde. Doux, lent, ramasse des cailloux qu''il trouve jolis.'
$hist[4] = 'Vedette le soir, tueur à minuit. Annonce toujours ses entrées.'; $hist[5] = 'Infirmière des quais. Elle a volé un éclat de lune pour soigner les pauvres. Vive et têtue.'
$k = 0
foreach ($s in Get-ChildItem $d -Filter 'scenes_*.txt') { foreach ($l in [IO.File]::ReadAllLines($s.FullName, $utf)) {
  $p = $l -split '\s*\|\|\s*'; if ($p.Count -ne 3) { if ($l.Trim()) { "ligne ignoree : $l" }; continue }
  $n = [int]$p[0]; $nom = (Get-ChildItem "$d\avant" -Filter ('{0:00}_*_carte.png' -f $n)).BaseName -replace '_carte$', ''; if (-not $nom -or -not $id[$n][1] -or -not $hist[$n]) { "incomplet : $n"; continue }
  [IO.File]::WriteAllText("$d\prompts\$nom.md", "# $($id[$n][0])`n`n**Qui c'est.** $($hist[$n])`n`n**À garder.** $($id[$n][1])`nPersonnage adulte. Le mot « Couleur » donne la couleur qui claque.`n`n**La scène de la carte.** $($p[1])`n`n**Le portrait.** $($p[2])`n", $utf); $k++
} }
"$k fiches ecrites"
