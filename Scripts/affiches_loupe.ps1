# Consigne qui commence par « OBJET » : redessiner une arme ou un objet sans toucher a la main.
# Consigne qui commence par « RETIRE » : enlever un bras ou une main, repeindre le decor derriere.
# Consigne qui commence par « CACHE » : pouce derriere le manche, seuls quatre doigts se voient.
# Pour une main tenace : agrandit un carre de l'image, le fait corriger par ChatGPT, le recolle. affiches_loupe.ps1 -Csv taches.csv : nom;x;y;cote;consigne   -> corrige seulement ce carre de l'essai, puis le recolle (l'ancien essai est garde en _vieux_)
param([string]$Csv, [int]$Timeout = 300)
$r = Split-Path $PSScriptRoot; $m = "$r\Saved\Art\affiches"; $e = "$r\Art\affiches\apres\essais\mains"; $py = 'D:\Programmes\Blender\5.3\python\bin\python.exe'; $utf = New-Object Text.UTF8Encoding $false
$codex = Join-Path @(Get-AppxPackage OpenAI.Codex | Sort-Object { [version]$_.Version } -Descending)[0].InstallLocation 'app\resources\codex.exe'
$cours = foreach ($l in [IO.File]::ReadAllLines($Csv, $utf)) {
	if (-not $l) { continue }; $nom, $x, $y, $c, $note = $l -split ';', 5; $k = "$m\loupe_${nom}_${x}_$y"
	$place = 'Seule la main change, a la meme place et a la meme taille.'
	$regle = $(if ($note -cmatch '^RETIRE\s*') { $note = $note -creplace '^RETIRE\s*', ''; $place = 'Seul ce qui est cite plus bas disparait, le decor cache derriere est repeint.'; 'Le bras et la main cites ont entierement disparu : ni doigt, ni gant, ni manche, ni ombre, ni trace. N''en ajoute aucun autre ailleurs.' } elseif ($note -cmatch '^OBJET\s*') { $note = $note -creplace '^OBJET\s*', ''; $place = 'Seul l''objet cite plus bas change. La main, la peau, les vetements et le decor restent identiques.'; 'La main garde exactement ses doigts et son pouce tels qu''ils sont, a la meme place : n''en ajoute et n''en retire aucun. L''objet est solide et droit, d''un seul tenant, comme fabrique par un bon artisan : rien de tordu, de casse, de decale ni de fondu.' } elseif ($note -cmatch '^CACHE\s*') { $note = $note -creplace '^CACHE\s*', ''; 'On voit exactement quatre doigts, pas un de plus : index, majeur, annulaire, auriculaire. Le cinquieme, le pouce, est de l''autre cote du manche, cache par lui : aucun pouce, aucun ongle de pouce devant le manche ou par-dessus les doigts. Compte les doigts visibles un par un avant de rendre l''image : quatre.' } else { 'Une main a exactement cinq doigts : quatre doigts et un pouce, jamais quatre en tout, jamais six. Compte-les un par un avant de rendre l''image.' })
	& $py "$PSScriptRoot\affiches_loupe.py" coupe "$e\$nom.png" $x $y $c "${k}_avant.png" | Out-Null
	[IO.File]::WriteAllText("$k.txt", @"
Utilise l'outil integre image_gen (imagegen) une seule fois pour RETOUCHER l'image jointe. N'execute aucune commande, ne lis et n'ecris aucun fichier. Transmets a l'outil toute la consigne ci-dessous, sans la raccourcir. Quand l'image est faite, reponds seulement OK.

# Retouche de l'image jointe, un gros plan carre decoupe dans une illustration
Le resultat sera recolle a la meme place : garde exactement le meme cadrage carre, les memes bords, le meme decor, les memes couleurs, la meme lumiere, la meme peinture et la meme nettete. $place

## A corriger
$note

## Regle
$regle Proportions naturelles, separations nettes entre les doigts. Aucun texte, aucun symbole ajoute.
"@, $utf)
	$p = Start-Process $codex -ArgumentList ('exec --json --skip-git-repo-check --ignore-user-config --sandbox read-only -C "' + $m + '" -i "' + "${k}_avant.png" + '" -') -PassThru -WindowStyle Hidden -RedirectStandardInput "$k.txt" -RedirectStandardOutput "$k.jsonl" -RedirectStandardError "$k.err"; [void]$p.Handle
	[pscustomobject]@{ Nom = $nom; X = $x; Y = $y; C = $c; K = $k; P = $p }
}
foreach ($t in $cours) {
	if (-not $t.P.WaitForExit($Timeout * 1000)) { Stop-Process -Id $t.P.Id -Force; "trop long : $($t.Nom)"; continue }
	$j = [IO.File]::ReadAllText("$($t.K).jsonl", $utf); $img = $null
	if ($j -match '"thread_id":"([^"]+)"') { $img = Get-ChildItem "$env:USERPROFILE\.codex\generated_images\$($Matches[1])" -Filter *.png -ErrorAction SilentlyContinue | Sort-Object LastWriteTime | Select-Object -Last 1 }
	if (-not $img) { "RATE : $($t.Nom) " + $j.Substring([Math]::Max(0, $j.Length - 300)); continue }
	Copy-Item $img.FullName "$($t.K)_apres.png" -Force; $neuf = "$($t.K)_neuf.png"
	$r = & $py "$PSScriptRoot\affiches_loupe.py" colle "$e\$($t.Nom).png" $t.X $t.Y $t.C "$($t.K)_apres.png" $neuf
	if ($LASTEXITCODE -eq 0) { Move-Item "$e\$($t.Nom).png" ("$e\$($t.Nom)_vieux_{0:HHmmssfff}.png" -f (Get-Date)); Move-Item $neuf "$e\$($t.Nom).png"; "fait : $($t.Nom) ($r)" } else { "RATE collage : $($t.Nom)" }
}
