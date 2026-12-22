@echo off
setlocal
cd /d "%~dp0" || exit /b 1
call run_frontend.bat build || goto failed
call run_backend.bat || goto failed
exit /b 0

:failed
echo Could not start the app. Check the message above.
pause
exit /b 1
