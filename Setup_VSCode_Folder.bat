@echo off
rem Creates the .vscode folder (tasks, debug, settings) from vscode_config\ - run once.
cd /d "%~dp0"
if not exist .vscode mkdir .vscode
copy /Y vscode_config\*.json .vscode\ >nul
echo .vscode folder is ready. Open Skin_Disease_Diagnosis.code-workspace in VS Code.
pause
