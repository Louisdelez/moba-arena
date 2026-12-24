# Refait toutes les images du dossier Captures. Un seul jeu affiche a la fois : deux depassent la memoire de la carte graphique (modeles noirs).
#   .\captures.ps1            tout      |  .\captures.ps1 -Seul menus,jeu1
param([string[]]$Seul = @(), [int]$Par = 1)
$root = Split-Path $PSScriptRoot
$S = [ordered]@{
  menus   = @{ a = @{ Hero = '-1'; UI = 'vedette13+mode+salon+trouvee+pick10+final13+profil+collection+voir6+voir14_1+voir24_2'; Shots = '14+16+18+20+22+24+26+28+30+32+34'; End = '36' }; n = '1 Accueil', '1 Mode de jeu', '1 Salon', '1 Partie trouvee', '3 Choix du champion', '3 Choix - verrouille', '2 Profil', '2 Collection - champions', '2 Champion - Odile', '2 Champion - capacites de Ravane', '2 Champion - histoire d Ossian' }
  menus2  = @{ a = @{ Hero = '-1'; UI = 'runes+colrunes+colsorts+apparences+magasin+load'; Shots = '14+16+18+20+22+27'; End = '29' }; n = '3 Runes', '2 Collection - runes', '2 Collection - sorts d invocateur', '2 Apparences', '2 Magasin', '4 Chargement 3 contre 3' }
  jeu     = @{ a = @{ Hero = '9'; UI = 'shop+shopall+score+settings1'; Shots = '16+18+20+22'; End = '24'; Extra = '-MobaEquipe=9+12+19+15+18+26' }; n = '6 Boutique', '6 Boutique - tous les objets', '6 Tableau Tab', '6 Reglages - camera' }
  sbires  = @{ a = @{ Hero = '0'; Focus = '0/2480'; Cam = '-38/1500/0'; Shots = '20+21'; End = '23'; Extra = '-MobaSbires' }; n = '7 Les sbires', '7 Les sbires 2' }
  betes   = @{ a = @{ Hero = '0'; Focus = '-10/2480'; Cam = '-28/1300/40'; Shots = '5.4+7+7.6'; End = '9'; Extra = '-MobaMatchClock -MobaBetes=C_Lynx+Wolf+C_Ours+C_Revenant+C_Rampant+Golem' }; n = '8 Creatures - marche', '8 Creatures - course', '8 Creatures - attaque' }
  invoc   = @{ a = @{ Hero = '24'; Focus = '-120/2460'; Cam = '-38/950/40'; Shots = '11+14'; End = '15'; Extra = '-MobaPose=0/-420/2470 -MobaPets=4+4+4+5 -MobaSbires' }; n = '8 Invocations en combat', '8 Invocations en combat 2' }
  arai    = @{ a = @{ Hero = '0'; Cam = '-38/2300/0'; Shots = '6.6+18'; End = '19'; Extra = '-MobaCamp=3 -MobaMatchClock' }; n = '8 Combat contre l araignee', '8 Combat contre l araignee 2' }
  back    = @{ a = @{ Hero = '0'; Focus = '0/2480'; Shots = '6'; End = '7'; Extra = '-MobaRappel -MobaPose=0/0/2480 -MobaMatchClock' }; n = @('8 Retour a la base') }
}
$eq = '13+22+21+24+7+18', '6+23+10+17+9+14', '8+25+29+28+20+27', '11+26+19+16+12+15'
foreach ($c in 0..3) { $S["combat$c"] = @{ a = @{ Hero = $eq[$c].Split('+')[0]; Play = $true; Speed = '4'; Shots = '40+46+52+58'; End = '60'; Extra = "-MobaEquipe=$($eq[$c])" }; n = 'a', 'b', 'c', 'd' | ForEach-Object { "5 En jeu $($c + 1)$_" } } }
# Les autres cartes et modes. Lice, Nuee et survie se jouent sur le niveau Terres.
$S['val']     = @{ a = @{ Hero = '30'; Carte = 'Val'; Play = $true; Speed = '4'; Shots = '40+58+76'; End = '78' }; n = '5v5 - 1', '5v5 - 2', '5v5 - 3' | ForEach-Object { "10 Val d Orsombre $_" } }
$S['pont']    = @{ a = @{ Hero = '32'; Carte = 'Pont'; Play = $true; Speed = '4'; Shots = '26+40'; End = '42' }; n = '10 Pont de Givrenuit 1', '10 Pont de Givrenuit 2' }
$S['cratere'] = @{ a = @{ Hero = '36'; Carte = 'Cratere'; Play = $true; Speed = '4'; Shots = '26+40'; End = '42' }; n = '10 Cratere de Verival 1', '10 Cratere de Verival 2' }
$S['ile']     = @{ a = @{ Hero = '40'; Carte = 'Ile'; Play = $true; Speed = '2'; Shots = '16+34+50'; End = '52' }; n = '10 Ile Recousue 1', '10 Ile Recousue 2', '10 Ile Recousue 3' }
$S['terres']  = @{ a = @{ Hero = '5'; Carte = 'Terres'; Shots = '9.7+19.7+29.7+39.7+49.7'; End = '52'; Extra = '-MobaMatchClock -MobaGraine=7 -MobaVisiteD=10 -MobaVisite=base:1@0.45+bio:0@0.5+lieu:1+grotte:1/2+base:1@0.95' }; n = '11 Survie - la base', '11 Survie - dehors', '11 Survie - un lieu', '11 Survie - une grotte', '11 Survie - la nuit' }
$S['lice']    = @{ a = @{ Hero = '0'; Carte = 'Terres'; Shots = '21+24+27'; End = '29'; Extra = '-MobaMatchClock -MobaChoix=jeu/lice -MobaVite -MobaAutoPlay' }; n = '12 Lice des Huit Fils 1', '12 Lice des Huit Fils 2', '12 Lice des Huit Fils 3' }
$S['nuee']    = @{ a = @{ Hero = '0'; Carte = 'Terres'; Shots = '16+24+32'; End = '34'; Extra = '-MobaMatchClock -MobaChoix=jeu/nuee -MobaAutoPlay -MobaNueeT=420 -MobaNueeN=24' }; n = '12 Nuee 1', '12 Nuee 2', '12 Nuee 3' }
$S['nuee2']   = @{ a = @{ Hero = '3'; Carte = 'Terres'; Shots = '14+22'; End = '24'; Extra = '-MobaMatchClock -MobaChoix=jeu/nuee -MobaNombre=3 -MobaTerre=1 -MobaAutoPlay -MobaNueeT=890 -MobaNueeN=45' }; n = '12 Nuee - le chef 1', '12 Nuee - le chef 2' }
$j = @()
foreach ($k in $S.Keys) {
  if ($Seul.Count -and $k -notin $Seul) { continue }
  while (@($j | Where-Object { $_.State -eq 'Running' }).Count -ge $Par) { Start-Sleep -Milliseconds 400 }
  $j += Start-Job -ArgumentList "$root\Scripts\test_game.ps1", "cap_$k", $S[$k].a -ScriptBlock { param($f, $n, $h) $a = @{}; foreach ($x in $h.Keys) { $a[$x] = $h[$x] }; & $f -Name $n -W 1920 -H 1080 -Timeout 240 @a }
}
$j | Wait-Job | Receive-Job; $j | Remove-Job
foreach ($k in $S.Keys) { if ($Seul.Count -and $k -notin $Seul) { continue }; $i = 0; foreach ($n in $S[$k].n) { $f = '{0}\Saved\Tests\cap_{1}\Shots\shot_{2:00}.png' -f $root, $k, $i++; if (Test-Path $f) { Copy-Item $f "$root\Captures\$n.png" -Force } else { "manque : $n" } } }
