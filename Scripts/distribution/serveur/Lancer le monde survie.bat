@echo off
title Serveur Moba Arena
cd /d "%~dp0"
echo Le serveur demarre. Laissez la fenetre du serveur ouverte : la fermer arrete la partie.
start "" /wait "MobaArena\Binaries\Win64\MobaArena.exe" /Game/Moba/Maps/BoisTordu -MobaServeur -MobaConfig="%~dp0serveur-survie.json" -nullrhi -nosound -nosplash -unattended -nopause -RenderOffScreen -log -LogCmds="global none, LogMoba display"
echo Le serveur est arrete.
pause