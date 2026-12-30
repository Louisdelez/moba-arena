# Fabrique tous les sons du jeu, les uns apres les autres (une seule carte graphique) : bruitages, voix, musiques.
# Chaque etape saute ce qui est deja fait : on peut arreter et reprendre. Ne pas lancer pendant qu'Unreal ou le jeu tourne.
#   powershell -File Scripts\sons_tout.ps1 [-Etapes bruitages,voix,musiques] [-Journal dossier]
# ACE-Step monte a 46 Go de memoire virtuelle : si autre chose de lourd tourne, il tombe (c10.dll, violation d'acces) et fait tomber le reste.
# L'etape est donc relancee tant qu'elle avance ; elle reprend au morceau suivant.
param([string[]]$Etapes = @("bruitages", "voix", "musiques"), [string]$Journal = "D:\Programmes\audio-outils\journaux")
$S = $PSScriptRoot
$O = 'D:\Programmes\audio-outils'
$null = New-Item -ItemType Directory -Force $Journal
$env:PYTHONIOENCODING = 'utf-8'
function Invoke-Etape($Nom, $Python, $Arguments) {
    "$(Get-Date -Format HH:mm:ss) $Nom" | Add-Content -Encoding utf8 "$Journal\etapes.txt"
    $p = Start-Process -FilePath $Python -ArgumentList (@('-u', '-W', 'ignore') + $Arguments) -NoNewWindow -PassThru -Wait -RedirectStandardOutput "$Journal\$Nom.txt" -RedirectStandardError "$Journal\$Nom-erreurs.txt"
    "$(Get-Date -Format HH:mm:ss) $Nom : code $($p.ExitCode)" | Add-Content -Encoding utf8 "$Journal\etapes.txt"
    $script:Code = $p.ExitCode
}
if ($Etapes -contains 'bruitages') { Invoke-Etape 'bruitages' "$O\venv-bruitages\Scripts\python.exe" @("`"$S\sons_bruits.py`"", '--mieux', '0.18') }
if ($Etapes -contains 'voix') { Invoke-Etape 'voix' "$O\venv-voix\Scripts\python.exe" @("`"$S\sons_paroles.py`"") }
if ($Etapes -contains 'musiques') {
    do {
        $Avant = @(Get-ChildItem "$O\brut-musique\*~*.wav" -ErrorAction SilentlyContinue).Count
        Invoke-Etape 'musiques' 'D:\Programmes\ACE-Step\.venv\Scripts\python.exe' @("`"$S\sons_musiques.py`"", 'compose')
        $Rates = if (@(Get-ChildItem "$O\brut-musique\*~*.wav" -ErrorAction SilentlyContinue).Count -gt $Avant) { 0 } else { $Rates + 1 }
    } while ($Code -ne 0 -and $Rates -lt 3)
    Invoke-Etape 'musiques-voix' 'D:\Programmes\video-outils\.venv\Scripts\python.exe' @("`"$S\sons_musiques.py`"", 'voix')
    Invoke-Etape 'musiques-choix' "$O\venv-bruitages\Scripts\python.exe" @("`"$S\sons_musiques.py`"", 'choisit')
}
"$(Get-Date -Format HH:mm:ss) TOUT EST FAIT" | Add-Content -Encoding utf8 "$Journal\etapes.txt"
