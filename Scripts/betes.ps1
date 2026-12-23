param([string]$A, [int]$T = 110, [string]$N = "bt")
Set-Location 'E:\Moba Arena'; $t0 = Get-Date
$p = Start-Process 'D:\Programmes\Blender\blender.exe' -ArgumentList "-b --factory-startup -P `"E:\Moba Arena\Art\betes.py`" -- $A" -PassThru -WindowStyle Hidden -RedirectStandardInput Saved\Art\vide.txt -RedirectStandardOutput "Saved\Art\log_$N.txt" -RedirectStandardError "Saved\Art\err_$N.txt"
$p | Wait-Process -Timeout $T; "$([int]((Get-Date)-$t0).TotalSeconds) s fini $($p.HasExited)"
Get-Content "Saved\Art\log_$N.txt" | ? { $_ -match 'BETES|Error' }; Get-Content "Saved\Art\err_$N.txt" | Select -First 25
