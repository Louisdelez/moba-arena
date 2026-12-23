@echo off
rem A lancer apres une modification du C++ (editeur ferme)
call "D:\Programmes\UE_5.9\Engine\Build\BatchFiles\Build.bat" MobaArenaEditor Win64 Development -Project="%~dp0MobaArena.uproject" -WaitMutex
pause