@echo off
cd /d "%~dp0"
title Gerador de EXE - Now Playing Capsula

echo ========================================================
echo   Gerando NowPlayingCapsula.exe - Spotify e YouTube
echo ========================================================
echo.

set "PY_CMD="
where py >nul 2>nul && set "PY_CMD=py -3"
if "%PY_CMD%"=="" (
    where python >nul 2>nul && set "PY_CMD=python"
)

if "%PY_CMD%"=="" (
    echo [ERRO] Python 3 nao foi encontrado neste PC.
    echo Instale o Python 3 em https://www.python.org/downloads/
    echo Marque a opcao "Add Python to PATH" durante a instalacao.
    echo.
    pause
    exit /b 1
)

echo [1/4] Criando ambiente isolado .venv...
if not exist ".venv\Scripts\python.exe" (
    %PY_CMD% -m venv .venv
    if errorlevel 1 (
        echo [ERRO] Falha ao criar o ambiente virtual .venv.
        pause
        exit /b 1
    )
)

echo [2/4] Atualizando pip e instalando dependencias...
".venv\Scripts\python.exe" -m pip install --upgrade pip
".venv\Scripts\python.exe" -m pip install -r requirements.txt pyinstaller
if errorlevel 1 (
    echo [ERRO] Falha ao instalar dependencias. Verifique sua internet.
    pause
    exit /b 1
)

echo [3/4] Compilando executavel com PyInstaller...
".venv\Scripts\pyinstaller.exe" ^
    --clean ^
    --noconfirm ^
    --onefile ^
    --noconsole ^
    --name "NowPlayingCapsula" ^
    --icon="app_icon.ico" ^
    --add-data "widget.html;." ^
    --add-data "config.html;." ^
    --hidden-import=pystray._win32 ^
    --collect-all=winrt ^
    app.py

if errorlevel 1 (
    echo.
    echo [ERRO] Falha ao gerar o .exe.
    pause
    exit /b 1
)

echo [4/4] Finalizando...
if exist "dist\NowPlayingCapsula.exe" (
    copy /Y "dist\NowPlayingCapsula.exe" "NowPlayingCapsula.exe" >nul
    echo.
    echo ========================================================
    echo   PRONTO! NowPlayingCapsula.exe criado nesta pasta!
    echo ========================================================
    echo.
    echo De dois cliques em NowPlayingCapsula.exe para iniciar.
    echo Ele ficara perto do relogio do Windows na bandeja.
    echo No OBS, use Fonte de Navegador: http://127.0.0.1:8765/
    echo.
) else (
    echo [ERRO] O arquivo dist\NowPlayingCapsula.exe nao foi encontrado.
)
pause
