@echo off
REM ============================================================
REM  Gera o executavel de "The Soul of the Forest" (Windows)
REM  Basta dar dois cliques. Resultado: dist\TheSoulOfTheForest.exe
REM ============================================================
setlocal
REM pushd (e nao "cd /d") funciona tambem a partir de \\wsl.localhost\...
pushd "%~dp0"

REM Testa executando de verdade: o "python.exe" da pasta WindowsApps e so um
REM atalho para a Microsoft Store e passaria num simples "where python".
set PY=
py -3 -c "import sys" >nul 2>nul && set PY=py -3
if not defined PY ( python -c "import sys" >nul 2>nul && set PY=python )
if not defined PY (
  echo [ERRO] Python nao encontrado. Instale em https://www.python.org/downloads/
  echo        ^(marque "Add python.exe to PATH"^) e rode este arquivo de novo.
  pause & exit /b 1
)

if not exist .venv-build\Scripts\python.exe (
  echo Criando ambiente virtual...
  %PY% -m venv .venv-build || (pause & exit /b 1)
)
set VPY=.venv-build\Scripts\python.exe

echo Instalando dependencias...
%VPY% -m pip install --upgrade pip >nul
%VPY% -m pip install "pygame>=2.5" pyinstaller pillow || (pause & exit /b 1)

echo Gerando icone...
%VPY% -c "from PIL import Image; Image.open('assets/ui/icone_telefone.png').convert('RGBA').save('icone.ico', sizes=[(256,256),(64,64),(32,32),(16,16)])"

echo Empacotando...
%VPY% -m PyInstaller --noconfirm --clean --onefile --windowed ^
  --name TheSoulOfTheForest --icon icone.ico ^
  --add-data "data;data" ^
  --add-data "assets\backgrounds;assets\backgrounds" ^
  --add-data "assets\sprites;assets\sprites" ^
  --add-data "assets\ui;assets\ui" ^
  --add-data "assets\music;assets\music" ^
  --add-data "assets\sfx;assets\sfx" ^
  main.py || (pause & exit /b 1)

echo.
echo ============================================================
echo  Pronto! Executavel em: %cd%\dist\TheSoulOfTheForest.exe
echo ============================================================
explorer dist
pause
