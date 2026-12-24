# Fabrique le service central : central.exe pour ce PC, et un dossier pret a copier sur une machine Linux (Distribution\Central-Linux).
#   .\Scripts\central.ps1            |   -SansLinux : seulement central.exe   |   -Vers dossier : range aussi central.exe et sa base PostgreSQL allegee dans ce dossier
param([switch]$SansLinux, [string]$Vers = '')
$r = Split-Path $PSScriptRoot; $c = "$r\Central"
$go = (Get-Command go -ErrorAction SilentlyContinue).Source; if (-not $go) { $go = 'D:\Programmes\go\bin\go.exe' }
if (-not (Test-Path $go)) { 'Il faut Go (go.dev) pour fabriquer le service'; exit 1 }
if (-not $env:GOPATH -and (Test-Path 'D:\Programmes\go-paquets')) { $env:GOPATH = 'D:\Programmes\go-paquets' }
$env:CGO_ENABLED = '0'; $env:GOARCH = 'amd64'
Push-Location $c
try {
	$env:GOOS = 'windows'; & $go build -trimpath -ldflags '-s -w' -o central.neuf.exe .; if ($LASTEXITCODE) { exit 1 }
	try { Move-Item central.neuf.exe central.exe -Force -ErrorAction Stop; 'central.exe est pret' } catch { 'Le service tourne : fermez le jeu, attendez deux minutes, et recommencez'; Remove-Item central.neuf.exe -Force -Confirm:$false; exit 1 }
	if (-not $SansLinux) {
		$l = "$r\Distribution\Central-Linux"; New-Item -ItemType Directory -Force $l | Out-Null; $env:GOOS = 'linux'
		foreach ($a in 'amd64', 'arm64') { $env:GOARCH = $a; & $go build -trimpath -ldflags '-s -w' -o "$l\central-linux-$a" .; if ($LASTEXITCODE) { exit 1 } }
		Copy-Item "$c\deploiement\installe.sh", "$r\docs\CENTRAL.md" $l -Force; "$l est pret a copier sur la machine"
	}
} finally { Pop-Location; Remove-Item Env:GOOS, Env:GOARCH, Env:CGO_ENABLED -ErrorAction SilentlyContinue }
if ($Vers) {
	# La base voyage avec le jeu : seulement ce qu'il faut pour la preparer et la faire tourner
	$pg = @($env:MOBA_PG, 'D:\Programmes\PostgreSQL', 'D:\Programmes\PostgreSQL\pgsql') | Where-Object { $_ -and (Test-Path "$_\bin\initdb.exe") } | Select-Object -First 1
	if (-not $pg) { 'PostgreSQL est introuvable : indiquez son dossier dans MOBA_PG'; exit 1 }
	New-Item -ItemType Directory -Force "$Vers\pgsql\bin" | Out-Null; Copy-Item "$c\central.exe" $Vers -Force
	foreach ($p in 'initdb', 'pg_ctl', 'postgres', 'pg_dump', 'pg_restore', 'psql') { Copy-Item "$pg\bin\$p.exe" "$Vers\pgsql\bin" -Force }
	Get-ChildItem "$pg\bin\*.dll" | Where-Object { $_.Name -notmatch '^wx|^libcurl' } | Copy-Item -Destination "$Vers\pgsql\bin" -Force
	robocopy "$pg\lib" "$Vers\pgsql\lib" '*.dll' /NFL /NDL /NJH /NJS /NP /R:1 /W:1 | Out-Null
	robocopy "$pg\share" "$Vers\pgsql\share" /E /XD "$pg\share\locale" "$pg\share\doc" "$pg\share\man" /NFL /NDL /NJH /NJS /NP /R:1 /W:1 | Out-Null
	Copy-Item "$pg\server_license.txt" "$Vers\pgsql" -Force -ErrorAction SilentlyContinue
	"{0} : {1:N0} Mo" -f $Vers, ((Get-ChildItem $Vers -Recurse -File | Measure-Object Length -Sum).Sum / 1MB)
}
exit 0
