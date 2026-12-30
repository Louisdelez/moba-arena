# Joue avec de vrais clics et de vraies touches, envoyes uniquement a la fenetre du jeu lancee ici.
# La souris et le clavier de l'utilisateur ne sont pas touches.
param([string]$Name = "input", [int]$Timeout = 90, [switch]$Fin, [switch]$Ile, [switch]$Son)   # -Fin : deux parties courtes, Rejouer puis Menu principal ; -Ile : bataille royale, le joueur tombe, resultats puis retour au lobby ; -Son : note et enregistre les sons (son.wav), sans haut-parleur
$root = Split-Path $PSScriptRoot
$ud = "$root\Saved\Tests\$Name"
if (Test-Path "$ud\Shots") { Remove-Item "$ud\Shots" -Recurse -Force }
Add-Type @'
using System; using System.Runtime.InteropServices;
public static class W {
  delegate bool EnumProc(IntPtr h, IntPtr l);
  [DllImport("user32.dll")] static extern bool EnumWindows(EnumProc p, IntPtr l);
  [DllImport("user32.dll")] static extern uint GetWindowThreadProcessId(IntPtr h, out uint pid);
  [DllImport("user32.dll")] static extern bool IsWindowVisible(IntPtr h);
  [DllImport("user32.dll", CharSet = CharSet.Unicode)] static extern int GetClassName(IntPtr h, System.Text.StringBuilder s, int n);
  // Uniquement la fenetre Unreal du processus lance par ce script.
  public static IntPtr Find(uint pid) {
    IntPtr r = IntPtr.Zero;
    EnumWindows((h, l) => { uint q; GetWindowThreadProcessId(h, out q); if (q != pid || !IsWindowVisible(h)) return true;
      var s = new System.Text.StringBuilder(64); GetClassName(h, s, 64); if (s.ToString() == "UnrealWindow") { r = h; return false; } return true; }, IntPtr.Zero);
    return r;
  }
  [DllImport("user32.dll")] public static extern bool PostMessage(IntPtr h, uint m, IntPtr w, IntPtr l);
  [DllImport("user32.dll")] public static extern uint MapVirtualKey(uint c, uint t);
  public static void Move(IntPtr h, int x, int y) { PostMessage(h, 0x200u, IntPtr.Zero, (IntPtr)((y << 16) | (x & 0xffff))); }
  public static void Click(IntPtr h, int x, int y, bool right) {
    IntPtr l = (IntPtr)((y << 16) | (x & 0xffff));
    PostMessage(h, right ? 0x204u : 0x201u, (IntPtr)(right ? 2 : 1), l);
    System.Threading.Thread.Sleep(70);
    PostMessage(h, right ? 0x205u : 0x202u, IntPtr.Zero, l);
  }
  // Touche designee par sa position physique, comme dans le jeu (AZERTY, QWERTY, QWERTZ).
  public static void Key(IntPtr h, uint scan) {
    IntPtr vk = (IntPtr)MapVirtualKey(scan, 1);
    PostMessage(h, 0x100, vk, (IntPtr)(1 | (scan << 16)));
    System.Threading.Thread.Sleep(70);
    PostMessage(h, 0x101, vk, (IntPtr)unchecked((int)(1u | (scan << 16) | 0xC0000000u)));
  }
}
'@
# Les boutons sont retrouves dans le journal du jeu (-MobaUILog), par leur action (voir EAct dans MobaHUD.h).
function Read-Enum([string]$file, [string]$nom) { $k = 0; $r = @{}; ([regex]::Match([IO.File]::ReadAllText("$root\Source\MobaArena\$file"), "enum class $nom : uint8\s*\{([^}]*)\}").Groups[1].Value -replace '//[^\n]*', '').Split(',') | ForEach-Object { $r[$_.Trim()] = $k++ }; $r }
$opt = Read-Enum 'MobaReglages.h' 'EOpt'; $tou = Read-Enum 'MobaReglages.h' 'ETouche'; $ecr = Read-Enum 'MobaHUD.h' 'EMobaScreen'
$act = @{ Boutique = 950 }; $n = 0
[regex]::Match([IO.File]::ReadAllText("$root\Source\MobaArena\MobaHUD.h"), 'enum class EAct : uint8 \{([^}]*)\}').Groups[1].Value.Split(',') | ForEach-Object { $act[$_.Trim()] = $n++ }
$a = '"' + $root + '\MobaArena.uproject"' + $(if ($Ile) { ' /Game/Moba/Maps/Ile' }) + ' -game -windowed -ResX=1600 -ResY=900 -unattended -nosplash ' + $(if ($Son) { '-NonRealtimeAudio -MobaSonEssai="' + $ud + '\son.wav"' } else { '-nosound' }) + ' -MobaHero=-1 -MobaUILog -MobaMatchClock -MobaShots=' + $(if ($Ile) { '900 -MobaUI=carte4 -MobaMort=20 -MobaSpeed=6' } elseif ($Fin) { '2.5+4 -MobaEndAt=6' } else { '2.6+4.8+7.6+9.6+11.6+13.6' }) + ' -MobaEnd=110 -MobaOut="' + $ud + '" -abslog="' + $ud + '\game.log"'
New-Item -ItemType Directory -Force $ud | Out-Null
$reg = "$root\Saved\Config\WindowsEditor\GameUserSettings.ini"   # une copie par test, jamais le fichier du joueur
if (Test-Path $reg) { Copy-Item $reg "$ud\GameUserSettings.ini" -Force; $a += ' -GameUserSettingsINI="' + "$ud" + '\GameUserSettings.ini"' }
if (Test-Path "$ud\game.log") { Remove-Item "$ud\game.log" -Force }
$p = Start-Process 'D:\Programmes\UE_5.9\Engine\Binaries\Win64\UnrealEditor.exe' -ArgumentList $a -PassThru
$log = "$ud\game.log"; $t0 = Get-Date
function Read-Log { $s = [IO.File]::Open($log, 'Open', 'Read', 'ReadWrite'); $r = New-Object IO.StreamReader($s); $x = $r.ReadToEnd(); $r.Close(); $x }
function Wait-Log([string]$pat, [double]$max) { $z0 = Get-Date; while (((Get-Date) - $z0).TotalSeconds -lt $max) { if ((Test-Path $log) -and ((Read-Log) -match $pat)) { return $true }; Start-Sleep -Milliseconds 100 }; $false }
$script:ok = 0; $script:ko = @()
function Confirm-Step([string]$what, [bool]$r) { if ($r) { $script:ok++; "  ok    $what" } else { $script:ko += $what; "  ECHEC $what" } }
# Position actuelle d'un bouton : derniere ligne UI du journal
function Find-Hit([string]$name, [int]$arg = 0) { $l = [regex]::Matches((Read-Log), 'Display: UI([^\r\n]*)'); if (-not $l.Count) { return $null }; $m = [regex]::Match($l[$l.Count - 1].Groups[1].Value, ' ' + $act[$name] + '/' + $arg + '=(-?\d+),(-?\d+)'); if ($m.Success) { , @([int]$m.Groups[1].Value, [int]$m.Groups[2].Value) } else { $null } }
function Wait-Hit([string]$name, [int]$arg = 0, [double]$max = 6) { $z0 = Get-Date; while (((Get-Date) - $z0).TotalSeconds -lt $max) { $q = Find-Hit $name $arg; if ($q) { return , $q }; Start-Sleep -Milliseconds 80 }; $null }
function Push-Hit([string]$name, [int]$arg = 0, [bool]$right = $false) { $q = Wait-Hit $name $arg; if (-not $q) { Confirm-Step "bouton $name $arg visible" $false; return }; [W]::Click($h, $q[0], $q[1], $right); Start-Sleep -Milliseconds 250 }
if (-not (Wait-Log $(if ($Ile) { 'Display: UI' } else { 'Carte : 2 voies' }) 60)) { 'la carte ne se charge pas' }
$h = [IntPtr]::Zero; $z = Get-Date
while ($h -eq [IntPtr]::Zero -and ((Get-Date) - $z).TotalSeconds -lt 15) { $h = [W]::Find([uint32]$p.Id); Start-Sleep -Milliseconds 200 }
if ($h -eq [IntPtr]::Zero) { 'fenetre introuvable'; Stop-Process -Id $p.Id -Force; exit 1 }
$null = Wait-Log '\]\[\s*[1-9]\d*\]LogMoba: Display: UI|\]\[\s*[1-9]\d*\]Log' 30   # une image vraiment affichee, pas seulement preparee
function Wait-New([string]$pat, [double]$max = 5) { $z0 = Get-Date; while (((Get-Date) - $z0).TotalSeconds -lt $max) { $x = Read-Log; if ($x.Length -gt $script:lu -and $x.Substring($script:lu) -match $pat) { return $true }; Start-Sleep -Milliseconds 80 }; $false }
function Set-Mark { $script:lu = (Read-Log).Length }
# De l'accueil a la partie : mode, salon, recherche, partie trouvee, choix, verrou, pret
function Start-Match([int]$hero, [string]$nom, [bool]$tout) {
    Push-Hit 'Nav' $ecr['Mode']; if ($tout) { Push-Hit 'Diff' 0; Push-Hit 'Diff' 1 }; Push-Hit 'Valide'
    if ($tout) { Push-Hit 'Poste' 2; Push-Hit 'Poste' 0; Push-Hit 'Cherche'; Push-Hit 'Annule'; Confirm-Step 'recherche annulee' ($null -ne (Wait-Hit 'Cherche')) }
    Push-Hit 'Cherche'; Push-Hit 'Accepte'; Push-Hit 'PickHero' $hero
    if ($tout) {
        Push-Hit 'SortMenu' 1; Push-Hit 'SortPick' 2; Push-Hit 'PageEdit'; Push-Hit 'Rune' 1; Confirm-Step 'page de runes copiee puis modifiee' ($null -ne (Wait-Hit 'RuneSuppr')); Push-Hit 'RuneVoie' 2; Push-Hit 'RuneFrag' 1; Push-Hit 'RuneFerme'
        Push-Hit 'PickHero' 999; Push-Hit 'PickHero' $hero
    }
    Set-Mark; Push-Hit 'Verrou'; Confirm-Step 'champion verrouille, allies prets' (Wait-New "ECRAN $($ecr['Final'])" 8); Push-Hit 'Pret'
    Confirm-Step "partie lancee avec $nom" (Wait-New "Partie lancee avec $nom" 20)
}
$script:lu = 0
Confirm-Step 'accueil affiche' ($null -ne (Wait-Hit 'Nav' $ecr['Mode'] 20)); Start-Sleep 1
if ($Ile) {
    Push-Hit 'Nav' $ecr['Mode']; Push-Hit 'Valide'; Push-Hit 'Cherche'; Push-Hit 'Accepte'; Push-Hit 'PickHero' 0; $null = Wait-Hit 'Verrou'; Set-Mark; Push-Hit 'Verrou'; $null = Wait-Hit 'Pret' 0 8; Push-Hit 'Pret'; Confirm-Step 'partie lancee sur l ile' (Wait-New 'Partie lancee avec' 60)
    Confirm-Step 'le joueur tombe' (Wait-New 'ELIMINE' 60); Confirm-Step 'la partie s arrete pour lui' (Wait-New 'FIN : equipe rouge' 15)
    Confirm-Step 'ecran de fin : retour au lobby' ($null -ne (Wait-Hit 'Leave' 0 10)); Start-Sleep -Milliseconds 3500; Push-Hit 'Suite'; Confirm-Step 'resultats' ($null -ne (Wait-Hit 'Replay' 0 5)); Start-Sleep -Milliseconds 1500
    Set-Mark; Push-Hit 'Leave'; Confirm-Step 'lobby' ((Wait-New 'Display: UI' 30) -and ($null -ne (Wait-Hit 'Nav' $ecr['Mode'] 20))); Start-Sleep 1; Push-Hit 'Nav' $ecr['Profil']; Start-Sleep -Milliseconds 800; Push-Hit 'Quit'
} elseif ($Fin) {
    Start-Match 0 'Kaldor' $false
    Start-Sleep 1; [W]::Move($h, 652, 830)               # survol du premier sort : bulle d'aide
    Confirm-Step 'ecran de victoire' ($null -ne (Wait-Hit 'Suite' 0 15)); Start-Sleep -Milliseconds 1500
    Push-Hit 'Suite'; Confirm-Step 'bilan de la partie' ($null -ne (Wait-Hit 'Replay' 0 5)); Start-Sleep -Milliseconds 2500
    Push-Hit 'Replay'; Confirm-Step 'Rejouer mene au salon' ($null -ne (Wait-Hit 'Cherche' 0 20)); Start-Sleep -Milliseconds 1500
    Push-Hit 'Cherche'; Push-Hit 'Accepte'; Push-Hit 'PickHero' 2; Set-Mark; Push-Hit 'Verrou'; $null = Wait-Hit 'Pret' 0 8; Push-Hit 'Pret'; Confirm-Step 'deuxieme partie avec Ignara' (Wait-New 'Partie lancee avec Ignara' 20)
    Start-Sleep 1; [W]::Move($h, 1002, 886)              # survol de l'or
    Confirm-Step 'ecran de defaite' ($null -ne (Wait-Hit 'Suite' 0 15)); Start-Sleep -Milliseconds 1500; Push-Hit 'Suite'; $null = Wait-Hit 'Replay' 0 5; Start-Sleep -Milliseconds 2500
    Push-Hit 'Leave'; Confirm-Step 'Accueil' ($null -ne (Wait-Hit 'Nav' $ecr['Mode'] 20)); Start-Sleep 1; Push-Hit 'Nav' $ecr['Profil']; Start-Sleep -Milliseconds 800; Push-Hit 'Quit'
} else {
# --- Reglages
foreach ($k in 1..3) { Push-Hit 'Settings'; $o = $null -ne (Wait-Hit 'CloseSettings' 0 2); [W]::Key($h, 0x01); Start-Sleep -Milliseconds 250; Confirm-Step "reglages ouverts puis fermes ($k)" ($o -and ($null -eq (Find-Hit 'CloseSettings'))) }
Push-Hit 'Settings'; foreach ($k in 1, 2, 3, 4, 5, 0) { Push-Hit 'RegPage' $k }; Confirm-Step 'six pages de reglages' ($null -ne (Wait-Hit 'Touche' $tou['SortQ']))
Set-Mark; Push-Hit 'Opt' $opt['RapideE']; Confirm-Step 'lancement rapide du troisieme sort' (Wait-New "REGLAGE $($opt['RapideE']) 1")
Set-Mark; Push-Hit 'Touche' $tou['Rappel']; [W]::Key($h, 0x31); Confirm-Step 'touche du rappel changee (N)' (Wait-New "TOUCHE $($tou['Rappel']) N")
Push-Hit 'RegPage' 1; Set-Mark; Push-Hit 'Liste' $opt['CamMode']; Push-Hit 'ListePick' 2; Confirm-Step 'mode de camera choisi dans une liste' (Wait-New "REGLAGE $($opt['CamMode']) 2"); Push-Hit 'Liste' $opt['CamMode']; Push-Hit 'ListePick' 0
Push-Hit 'RegPage' 2; Set-Mark; Push-Hit 'Glisse' $opt['VolTout']; Confirm-Step 'volume regle a la souris' (Wait-New "REGLAGE $($opt['VolTout']) ")
Push-Hit 'CloseSettings' 1
# --- Pages du client
foreach ($e in 'Profil', 'Collection', 'Magasin') { Set-Mark; Push-Hit 'Nav' $ecr[$e]; Confirm-Step "page $e" (Wait-New "ECRAN $($ecr[$e])") }
Push-Hit 'Achat' 1; Push-Hit 'AchatOk'; Start-Sleep -Milliseconds 300; Confirm-Step 'tenue achetee' ($null -eq (Find-Hit 'Achat' 1)); Push-Hit 'Nav' $ecr['Collection']; foreach ($k in 1, 2, 3, 4, 0) { Push-Hit 'Onglet' $k }; Push-Hit 'Voir' 4; Push-Hit 'Voir' -1; Push-Hit 'Nav' $ecr['Accueil']
Start-Match 0 'Kaldor' $true
$z = Get-Date; function Wait-Until([double]$s) { $r = $s - ((Get-Date) - $z).TotalSeconds; if ($r -gt 0) { Start-Sleep -Milliseconds ([int]($r * 1000)) } }
Push-Hit 'RankUp' 2; Confirm-Step 'sort appris' ($null -eq (Find-Hit 'RankUp' 2))
[W]::Key($h, 0x19); Confirm-Step 'P ouvre la boutique' ($null -ne (Wait-Hit 'BuySelected'))
Wait-Until 2.9; Push-Hit 'SelectItem' 1; Push-Hit 'BuySelected'; Confirm-Step 'achat puis annulation possible' ($null -ne (Wait-Hit 'UndoBuy'))
Set-Mark; Push-Hit 'UndoBuy'; Confirm-Step 'achat annule' (Wait-New 'ANNULE \d+ or' 2)
Push-Hit 'SelectItem' 3 $true; Confirm-Step 'clic droit : achat direct' ($null -ne (Wait-Hit 'UndoBuy')); Push-Hit 'ShopTab' 1; Push-Hit 'ShopTab' 0
Wait-Until 5.3; [W]::Key($h, 0x19); Start-Sleep -Milliseconds 400; Confirm-Step 'P referme la boutique' ($null -eq (Find-Hit 'BuySelected'))
$q = Wait-Hit 'Boutique'; [W]::Move($h, $q[0], $q[1]); Start-Sleep -Milliseconds 200; [W]::Click($h, $q[0], $q[1], $false); Confirm-Step 'clic sur la boutique du decor' ($null -ne (Wait-Hit 'BuySelected' 0 2)); [W]::Key($h, 0x19); Start-Sleep -Milliseconds 350
Wait-Until 6; [W]::Move($h, 1000, 400); Set-Mark; [W]::Key($h, 0x12); Confirm-Step 'E en lancement rapide : le sort part tout de suite' (Wait-New 'SORT 2' 2)
[W]::Click($h, 1150, 330, $true)                     # clic droit : avancer
Wait-Until 9; $m = Wait-Hit 'Minimap'; if ($m) { [W]::Click($h, $m[0], $m[1], $false) }      # vue au centre de la carte
$al = if (Find-Hit 'Ally' 1) { 1 } else { 2 }; $q = Wait-Hit 'Ally' $al
foreach ($k in 1..5) { [W]::Click($h, $q[0], $q[1], $false); Start-Sleep -Milliseconds 30; [W]::Move($h, 800, 432); Start-Sleep -Milliseconds 40; [W]::Click($h, 800, 432, $false); Start-Sleep -Milliseconds 60; if ((Read-Log) -match 'Display: CIBLE ') { break } }      # l'allie marche : on recentre puis on clique aussitot
Confirm-Step 'portrait allie puis clic sur lui : fiche de la cible' (Wait-Log 'Display: CIBLE ' 2)
Set-Mark; [W]::Key($h, 0x39); Confirm-Step 'Espace : retour sur le champion' (Wait-New 'CENTRE 1' 2)
Wait-Until 10; Set-Mark; [W]::Key($h, 0x15); Confirm-Step 'Y : verrou de la camera' (Wait-New 'CAMERA verrou \d' 2)
Set-Mark; Push-Hit 'CamVerrou'; Confirm-Step 'bouton camera a cote de la mini-carte' (Wait-New 'CAMERA verrou \d' 2)
Wait-Until 11; [W]::Key($h, 0x01); Confirm-Step 'Echap : reglages et pause' ($null -ne (Wait-Hit 'CloseSettings'))
Push-Hit 'CloseSettings' 1; Start-Sleep -Milliseconds 300; Confirm-Step 'reprise' ($null -eq (Find-Hit 'CloseSettings'))
Push-Hit 'Recall'; Confirm-Step 'clic sur le rappel' (Wait-Log ("CLIC " + $act['Recall'] + '/0') 2)
Wait-Until 14.5; [W]::Key($h, 0x01); Push-Hit 'Leave'; Confirm-Step 'demande de confirmation' ($null -ne (Find-Hit 'Leave')); Push-Hit 'Leave'
Confirm-Step 'retour a l accueil' ($null -ne (Wait-Hit 'Nav' $ecr['Mode'] 20)); Start-Sleep 2
Start-Match 10 'Lior' $false
Push-Hit 'RankUp' 0; [W]::Move($h, 1000, 400); Start-Sleep -Milliseconds 200; Set-Mark; [W]::Key($h, 0x10); Confirm-Step 'Q en lancement normal : visee' (Wait-New 'VISEE 0' 2); Set-Mark; [W]::Click($h, 1000, 400, $false); Confirm-Step 'clic gauche : le sort part' (Wait-New 'SORT 0' 2)
Start-Sleep -Milliseconds 600; Set-Mark; [W]::Key($h, 0x1E); Confirm-Step 'touche d attaque : epee du mode attaque' (Wait-New 'CURSEUR mode' 2); Set-Mark; [W]::Click($h, 1000, 400, $true); Confirm-Step 'clic droit : la fleche revient' (Wait-New 'CURSEUR fleche' 2)
Start-Sleep 1; [W]::Key($h, 0x01); Push-Hit 'Leave'; Push-Hit 'Leave'; $null = Wait-Hit 'Nav' $ecr['Mode'] 20; Start-Sleep 1; Push-Hit 'Quit'
}
$p | Wait-Process -Timeout 20 -ErrorAction SilentlyContinue
Confirm-Step 'Quitter ferme le jeu' $p.HasExited
if (-not $p.HasExited) { Stop-Process -Id $p.Id -Force }
$x = Read-Log; "clics recus par le jeu : $([regex]::Matches($x, "Display: CLIC").Count)"; "saccades : $(([regex]::Matches($x, "\[\s*(\d+)\]LogMoba: Display: SACCADE ([\d.]+)") | ForEach-Object { $_.Groups[2].Value }) -join " ")"
"$($script:ok) verifications reussies, $($script:ko.Count) echec(s) $($script:ko -join ', ')"
"captures: $((Get-ChildItem "$ud\Shots" -Name -ErrorAction SilentlyContinue) -join ' ')"