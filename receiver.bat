@echo off
setlocal ENABLEDELAYEDEXPANSION

REM Simple receiver that continuously looks for shutdown.flag and shuts down
REM Place this BAT alongside simple_app.py so it watches the same folder

set SCRIPT_DIR=%~dp0
set FLAG_FILE=%SCRIPT_DIR%shutdown.flag

echo Receiver started. Watching for %FLAG_FILE%
REM Check write permissions to folder
echo. > "%SCRIPT_DIR%.__perm_test" 2>nul
if errorlevel 1 (
  echo Warning: No write permission in %SCRIPT_DIR%. Shutdown flag may not be created.
) else (
  del /f /q "%SCRIPT_DIR%.__perm_test" >nul 2>&1
)

REM Check admin rights (shutdown may require elevated privileges depending on policy)
net session >nul 2>&1
if not %errorlevel%==0 (
  echo Note: Not running as Administrator. If shutdown fails, run this as admin.
)

:loop
if exist "%FLAG_FILE%" (
  echo shutdown.flag detected. Initiating shutdown...
  del /f /q "%FLAG_FILE%" >nul 2>&1
  shutdown /s /t 1
  goto :eof
)

REM Sleep ~1 second without external tools
ping -n 2 127.0.0.1 > nul
goto :loop

endlocal

