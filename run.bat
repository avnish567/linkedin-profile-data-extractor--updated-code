@echo off
setlocal
cd /d "%~dp0"
if not exist "%~dp0.venv\Scripts\python.exe" (
    echo Missing project virtual environment. Follow Windows setup in README.md. 1>&2
    exit /b 1
)
set "PYTHONPATH=%~dp0src;%PYTHONPATH%"
"%~dp0.venv\Scripts\python.exe" -m profile_extractor %*
exit /b %errorlevel%
