@echo off
rem Saves a checkpoint of the code and stops the file sync. It never force-closes Studio or Blender.
echo Before going on:
echo   1. In Claude, type /exit
echo   2. In Studio, stop any playtest, then press Ctrl+S
echo   3. In Blender, press Ctrl+S
echo.
pause
wsl.exe --cd "%~dp0." -- bash -c "git add -A && { git diff --cached --quiet || git commit -qm 'wip: checkpoint'; } && git log --oneline -1"
if errorlevel 1 echo The checkpoint FAILED. Your files are still on disk; ask Claude to look.
taskkill /IM rojo.exe /F >nul 2>&1
echo.
echo Done. You can close Studio and Blender.
pause
