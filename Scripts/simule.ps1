param([string]$Nom,[string]$Eq,[int]$End=125,[string]$Carte="")
$h=$Eq.Split('+')[0]
& 'E:\Moba Arena\Scripts\test_game.ps1' -Name $Nom -Hero $h -Shots 200 -Speed 10 -End $End -Timeout ($End+40) -Play -NoRender -Carte $Carte -Extra "-MobaEquipe=$Eq"
$l="E:\Moba Arena\Saved\Tests\$Nom\game.log"
Select-String -Path $l -Pattern 'FIN :|BLOQUE|Fatal|Assert|ensure|Unhandled|Accessed None' -CaseSensitive | Select-Object -First 12 | ForEach-Object { "$Nom  $($_.Line)" }
Select-String -Path $l -Pattern 'LogMoba.*t=\d+ boss' -CaseSensitive | Select-Object -Last 1 | ForEach-Object { "$Nom  $($_.Line)" }
