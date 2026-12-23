param([string]$Pre='eqA',[int]$N=20,[int]$Graine=1,[int]$Par=4,[int]$End=260)
$s=$PSScriptRoot; $py='D:\Programmes\Blender\5.3\python\bin\python.exe'; $equipes=@(& $py "$s\equilibrage.py" equipes $N $Graine); $j=@(); $i=0
foreach($e in $equipes){ while(@($j | Where-Object { $_.State -eq 'Running' }).Count -ge $Par){ Start-Sleep -Milliseconds 500 }; $nom='{0}{1:00}' -f $Pre,$i
  $j += Start-Job -ArgumentList "$s\simule.ps1",$nom,$e,$End -ScriptBlock { param($f,$n,$e,$d) & $f -Nom $n -Eq $e -End $d }; $i++ }
$j | Wait-Job | Receive-Job | Where-Object { $_ -match 'BLOQUE|Fatal|Assert|TIMEOUT' }; $j | Remove-Job; & $py "$s\equilibrage.py" bilan $Pre
