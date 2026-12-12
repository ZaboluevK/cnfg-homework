@echo off
setlocal
cd /d "%~dp0"
set "PYTHONPATH=%~dp0src"
set "PYTHONUTF8=1"
set "project_python=python"
if exist "%~dp0.venv\Scripts\python.exe" set "project_python=%~dp0.venv\Scripts\python.exe"
if "%~1"=="test" goto tests
if "%~1"=="check" goto checks
"%project_python%" -m ucfg %*
exit /b %errorlevel%
:tests
"%project_python%" -m unittest discover -s tests -v
exit /b %errorlevel%
:checks
"%project_python%" tools\check_quality.py
exit /b %errorlevel%
