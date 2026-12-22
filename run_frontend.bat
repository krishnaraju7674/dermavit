@echo off
setlocal
cd /d "%~dp0frontend" || exit /b 1
if not exist node_modules\.bin\vite.cmd (
    call npm ci --no-fund --no-audit || exit /b 1
)
if /i "%~1"=="build" (
    call npm run build || exit /b 1
    exit /b 0
)
echo Live editing on http://127.0.0.1:5174 requires the API on port 5000.
call npm run dev
exit /b %errorlevel%

