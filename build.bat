@echo off
cd /d "%~dp0"
py -m pip install -r requirements.txt
if errorlevel 1 (
  echo Falha ao instalar dependencias.
  pause
  exit /b 1
)
py -m PyInstaller --noconfirm --clean --onefile --windowed --name SupercopaStrap --collect-all customtkinter --hidden-import=darkdetect --icon=assets\supercopastrap.ico supercopastrap.py
if errorlevel 1 (
  echo Falha ao gerar o EXE.
  pause
  exit /b 1
)
echo.
echo EXE criado em: dist\SupercopaStrap.exe
pause

