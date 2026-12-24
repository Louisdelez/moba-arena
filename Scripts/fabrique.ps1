# Fabrique la version autonome (jeu et serveur) dans Saved\Fabrique, puis essaie ses huit cartes. Deux executables : le jeu final (Shipping), et celui du serveur (Development), qui garde sa fenetre et son journal. A lancer quand aucun jeu ni Unreal ne tourne.
param([string]$Config='Shipping+Development',[switch]$SansCuisson,[switch]$SansEssai)
Set-Location (Split-Path $PSScriptRoot)
$ue='D:\Programmes\UE_5.9\Engine\Build\BatchFiles\RunUAT.bat'
$a=@('BuildCookRun',"-project=$pwd\MobaArena.uproject",'-noP4','-utf8output','-platform=Win64',"-clientconfig=$Config",'-installed','-nocompileeditor','-build','-stage','-pak','-iostore','-compressed','-prereqs','-nodebuginfo','-archive',"-archivedirectory=$pwd\Saved\Fabrique",'-unattended')
if($SansCuisson){ $a+='-skipcook' } else { $a+='-cook' }
$t=Get-Date; & $ue @a *> Saved\fabrique.log; $c=$LASTEXITCODE
"code $c, $([int]((Get-Date)-$t).TotalSeconds) s"
Select-String -Path Saved\fabrique.log -Pattern ' error|Error:|BUILD FAILED|BUILD SUCCESSFUL' | Select-Object -Last 25 | ForEach-Object { $_.Line.Substring(0,[Math]::Min(320,$_.Line.Length)) }
if($c -eq 0 -and -not $SansEssai){ & "$PSScriptRoot\essaie_fabrique.ps1"; $c=$LASTEXITCODE }
exit $c
