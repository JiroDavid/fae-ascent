@echo off
rem Opens everything for Fae Ascent. Safe to run twice: anything already open is left alone.
set "ROOT=%~dp0"

tasklist /FI "IMAGENAME eq rojo.exe" | find /I "rojo.exe" >nul || start "Rojo sync - leave open" /MIN /D "%ROOT%." "%ROOT%..\tools\rojo-7.7.1\rojo.exe" serve

tasklist /FI "IMAGENAME eq RobloxStudioBeta.exe" | find /I "RobloxStudioBeta.exe" >nul || start "" "roblox-studio:1+launchmode:edit+task:EditPlace+placeId:76221032336433+universeId:10787599625"

tasklist /FI "IMAGENAME eq blender.exe" | find /I "blender.exe" >nul && goto claude
if exist "%ROOT%art\kit.blend" (
    start "" "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" "%ROOT%art\kit.blend"
) else (
    start "" "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
)

:claude
rem "start.bat apps" opens the programs only, for when Claude runs this itself
if /I "%~1"=="apps" exit /b 0
echo.
echo In Studio: open the Rojo plugin and press Connect if it is not connected.
echo.
wsl.exe --cd /home/jirod -- bash -ic "claude -c"
