@echo off
cd /d "%~dp0"
if exist "dist\SupercopaStrap.exe" (
  start "" "dist\SupercopaStrap.exe"
  exit /b 0
)
py -m pip install -r requirements.txt
if errorlevel 1 (
  echo Falha ao instalar dependencias.
  pause
  exit /b 1
)
py supercopastrap.py
