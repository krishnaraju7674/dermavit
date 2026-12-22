@echo off
setlocal
cd /d "%~dp0backend" || exit /b 1
if not exist venv\Scripts\python.exe (
    echo Creating a local Python environment...
    py -3.13 -m venv venv || python -m venv venv || exit /b 1
)
if /i "%~1"=="setup" goto install
fc /b requirements.txt venv\installed-requirements.txt >nul 2>&1 && goto serve

:install
venv\Scripts\python.exe -m pip install -r requirements.txt || exit /b 1
copy /y requirements.txt venv\installed-requirements.txt >nul || exit /b 1
if /i "%~1"=="setup" exit /b 0

:serve
echo Loading the model. Open http://127.0.0.1:5000 after startup. Press Ctrl+C to stop.
set "NO_ALBUMENTATIONS_UPDATE=1"
venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 5000
exit /b %errorlevel%
