@echo off
setlocal
cd /d "%~dp0"
if not exist "%~dp0.venv\Scripts\pythonw.exe" (
    echo Missing project virtual environment. Follow Windows setup in README.md. 1>&2
    exit /b 1
)
set "PYTHONPATH=%~dp0src;%PYTHONPATH%"
start "" "%~dp0.venv\Scripts\pythonw.exe" -m profile_extractor gui %*
exit /b %errorlevel%
