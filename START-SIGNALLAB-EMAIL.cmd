@echo off
setlocal
powershell.exe -NoLogo -NoProfile -ExecutionPolicy Bypass -File "%~dp0start.ps1" -Email %*
set "signalExit=%ERRORLEVEL%"
if not "%signalExit%"=="0" (
    echo.
    echo SignalLab stopped with an error. Read the message above for details.
    pause
)
exit /b %signalExit%

