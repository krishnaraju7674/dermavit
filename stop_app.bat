@echo off
setlocal
cd /d "%~dp0" || exit /b 1
rem Match the listener and this project's virtual environment, including the Windows venv launcher.
powershell.exe -NoProfile -Command ^
    "$ErrorActionPreference = 'Stop';" ^
    "$python = (Resolve-Path 'backend\venv\Scripts\python.exe').Path;" ^
    "$listener = Get-NetTCPConnection -LocalAddress 127.0.0.1 -LocalPort 5000 -State Listen -ErrorAction SilentlyContinue;" ^
    "if (!$listener) { Write-Host 'No local server is listening on port 5000.'; exit 0 };" ^
    "$server = Get-CimInstance Win32_Process -Filter ('ProcessId=' + $listener.OwningProcess);" ^
    "$parent = Get-CimInstance Win32_Process -Filter ('ProcessId=' + $server.ParentProcessId);" ^
    "if (($server.ExecutablePath -ne $python -and $parent.ExecutablePath -ne $python) -or $server.CommandLine -notlike '*-m uvicorn app.main:app --host 127.0.0.1 --port 5000') { Write-Host 'Another application owns port 5000. Left it running.'; exit 1 };" ^
    "if ($env:CHECK_ONLY -eq '1') { Write-Host 'Found this project on port 5000.'; exit 0 };" ^
    "Stop-Process -Id $server.ProcessId -ErrorAction Stop; Write-Host 'Stopped the local application.'"
exit /b %errorlevel%
