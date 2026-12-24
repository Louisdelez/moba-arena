@echo off
title Moba Arena server
cd /d "%~dp0"
echo The server is starting. Leave the server window open: closing it stops the game.
start "" /wait "MobaArena\Binaries\Win64\MobaArena.exe" /Game/Moba/Maps/BoisTordu -MobaServeur -MobaLangue=en -MobaConfig="%~dp0serveur-survie.json" -nullrhi -nosound -nosplash -unattended -nopause -RenderOffScreen -log -LogCmds="global none, LogMoba display"
echo The server has stopped.
pause
