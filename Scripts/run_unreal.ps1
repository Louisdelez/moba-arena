# Lance build_world.py dans Unreal. Exemple : .\run_unreal.ps1 -Steps "materials,assign,level"
param([string]$Steps = "textures,audio,materials,meshes,level", [string]$Log = "world.log", [int]$Timeout = 300, [string]$Module = "build_world", [string]$Only = "", [switch]$SansImage)
$root = Split-Path $PSScriptRoot
$env:UE_PYTHONPATH = $PSScriptRoot; $env:PYTHONDONTWRITEBYTECODE = '1'; $env:MOBA_STEPS = $Steps; $env:MOBA_ONLY = $Only
$lp = "$root\Saved\$Log"
$a = '"' + $root + '\MobaArena.uproject" -run=pythonscript -script="import ' + $Module + '; ' + $Module + '.run()" -unattended -nosplash ' + $(if ($SansImage) { '-nullrhi' } else { '-AllowCommandletRendering' }) + ' -abslog="' + $lp + '"'
$p = Start-Process 'D:\Programmes\UE_5.9\Engine\Binaries\Win64\UnrealEditor-Cmd.exe' -ArgumentList $a -PassThru -WindowStyle Hidden
$p | Wait-Process -Timeout $Timeout -ErrorAction SilentlyContinue
"termine : $($p.HasExited)"
Select-String -Path $lp -Pattern '\[MOBA\]|^\s+File |Error:|error X|refuse' | Where-Object { $_.Line -notmatch 'triangles' } | Select-Object -First 70 | ForEach-Object { $_.Line -replace '^\[[^\]]*\]\[[^\]]*\]', '' }