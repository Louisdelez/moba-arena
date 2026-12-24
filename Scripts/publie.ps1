# Publie une version sur GitHub : le jeu, qu'Epicube Hub installe, et le serveur, avec le petit programme qui le telecharge. Tout est coupe en
# morceaux (Scripts\decoupe) : les joueurs reprennent apres une coupure, et une mise a jour ne telecharge que ce qui change.
#   .\Scripts\publie.ps1 -Version 0.1.0           prepare la version dans Saved\Publication\0.1.0, sans rien envoyer (apres Scripts\fabrique.ps1)
#   .\Scripts\publie.ps1 -Version 0.1.0 -Envoie   l'envoie dans un brouillon que personne ne voit ; interrompu, il se relance et continue
#   .\Scripts\publie.ps1 -Version 0.1.0 -Ouvre    rend le brouillon public : les joueurs le recoivent
# -Avant 0.1.0 : la version deja publiee, dont les morceaux resservent. Ne supprimez jamais une ancienne version de GitHub : les nouvelles s'en servent.
param([Parameter(Mandatory = $true)][ValidatePattern('^\d+\.\d+\.\d+$')][string]$Version, [string]$Avant = '', [switch]$Envoie, [switch]$Ouvre)
[Console]::OutputEncoding = [Text.Encoding]::UTF8
$r = Split-Path $PSScriptRoot; $depot = 'Louisdelez/moba-arena'; $p = "$r\Saved\Publication\$Version"; $s = "$p\sortie"; $lien = "https://github.com/$depot/releases/download"
function Find-Outil($nom, $ailleurs) { $o = (Get-Command $nom -ErrorAction SilentlyContinue).Source; if (-not $o) { $o = $ailleurs }; if (-not (Test-Path $o)) { "Il manque $nom"; exit 1 }; $o }
$gh = Find-Outil 'gh' 'D:\Programmes\gh\bin\gh.exe'

if ($Ouvre) {
	& $gh release edit "v$Version" -R $depot --draft=false --latest; exit $LASTEXITCODE
}

if (-not $Envoie) {
	$go = Find-Outil 'go' 'D:\Programmes\go\bin\go.exe'; if (-not $env:GOPATH -and (Test-Path 'D:\Programmes\go-paquets')) { $env:GOPATH = 'D:\Programmes\go-paquets' }
	if (Test-Path $s) { "$s existe deja : effacez-le pour refaire cette version"; exit 1 }
	New-Item -ItemType Directory -Force $s | Out-Null
	# Un dossier neuf, et non Distribution : ni les reglages ni les parties de ce PC ne doivent partir
	& "$PSScriptRoot\distribue.ps1" -Vers $p; if ($LASTEXITCODE) { exit 1 }
	Get-ChildItem "$p\Jeu", "$p\Serveur" -Recurse -Directory -Filter 'Saved*' | Where-Object { $_.FullName -notmatch '\\Content\\' } | ForEach-Object { "A regarder avant de publier : $($_.FullName)"; exit 1 }
	Push-Location "$PSScriptRoot\decoupe"; $env:CGO_ENABLED = '0'
	& $go build -trimpath -o "$p\decoupe.exe" .; $c = $LASTEXITCODE
	& $go build -trimpath -tags installeur -ldflags '-s -w' -o "$s\moba-arena-serveur.exe" .; $c += $LASTEXITCODE
	Pop-Location; if ($c) { exit 1 }

	# Ce que la version d'avant a deja mis en ligne
	$jeuAvant = @(); $serveurAvant = @()
	if ($Avant) {
		New-Item -ItemType Directory -Force "$p\avant" | Out-Null; & $gh release download "v$Avant" -R $depot -D "$p\avant" --clobber -p 'moba-arena-windows-x86_64.zip' -p 'moba-arena-serveur.json'; if ($LASTEXITCODE) { exit 1 }
		Expand-Archive "$p\avant\moba-arena-windows-x86_64.zip" "$p\avant" -Force
		$jeuAvant = @('-avant', "$p\avant\morceaux.json"); $serveurAvant = @('-avant', "$p\avant\moba-arena-serveur.json")
	}
	& "$p\decoupe.exe" -dossier "$p\Jeu" -version $Version -executable MobaArena.exe -adresse "$lien/v$Version" -nom moba-arena -sortie "$p\jeu-coupe" @jeuAvant; if ($LASTEXITCODE) { exit 1 }
	# Le serveur a les memes cartes que le jeu : seul son programme s'ajoute
	& "$p\decoupe.exe" -dossier "$p\Serveur" -version $Version -executable 'MobaArena/Binaries/Win64/MobaArena.exe' -adresse "$lien/v$Version" -nom moba-arena-serveur -sortie "$p\serveur-coupe" -avant "$p\jeu-coupe\morceaux.json" @serveurAvant; if ($LASTEXITCODE) { exit 1 }
	Move-Item "$p\jeu-coupe\*.morceaux", "$p\serveur-coupe\*.morceaux", "$p\jeu-coupe\moba-arena-windows-x86_64.zip" $s
	Copy-Item "$p\serveur-coupe\morceaux.json" "$s\moba-arena-serveur.json"
	if (-not $Avant) { # tout est la : on refait le jeu et le serveur depuis les morceaux, et on compare chaque empreinte
		foreach ($l in "$p\jeu-coupe\morceaux.json", "$p\serveur-coupe\morceaux.json") { & "$p\decoupe.exe" verifie -liste $l -paquets $s; if ($LASTEXITCODE) { exit 1 } }
	}
	'A envoyer :'; Get-ChildItem $s | ForEach-Object { '  {0,-40} {1,10:N1} Mo' -f $_.Name, ($_.Length / 1MB) }
	exit 0
}

if (-not (Test-Path "$s\moba-arena-serveur.json")) { "Rien a envoyer : lancer d'abord ce script sans -Envoie"; exit 1 }
$notes = "$r\Scripts\distribution\notes\$Version.md"; if (-not (Test-Path $notes)) { "Il manque les nouveautes de cette version : $notes"; exit 1 }
$v = & $gh release view "v$Version" -R $depot --json isDraft 2>$null | ConvertFrom-Json
if ($v -and -not $v.isDraft) { "La version $Version est deja publique"; exit 1 }
if (-not $v) { & $gh release create "v$Version" -R $depot --draft --title "Moba Arena $Version" --notes-file $notes; if ($LASTEXITCODE) { exit 1 } }
# L'archive que lit Epicube Hub part en dernier
$l = Get-ChildItem $s | Sort-Object { $_.Extension -eq '.zip' }, Name
for ($i = 1; $i -le 6; $i++) {
	$la = @{}; (& $gh release view "v$Version" -R $depot --json assets | ConvertFrom-Json).assets | Where-Object state -eq 'uploaded' | ForEach-Object { $la[$_.name] = $_.size }
	$reste = @($l | Where-Object { $la[$_.Name] -ne $_.Length }); if (-not $reste) { "Tout est en ligne, dans le brouillon v$Version ($($l.Count) fichiers)"; exit 0 }
	foreach ($f in $reste) { "{0:HH:mm} {1} ({2:N0} Mo)" -f (Get-Date), $f.Name, ($f.Length / 1MB); & $gh release upload "v$Version" $f.FullName -R $depot --clobber }
}
'Des fichiers manquent encore : relancer'; exit 1
