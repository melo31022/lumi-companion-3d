@echo off
setlocal
cd /d "%~dp0"
title Lumi - AI Companion 3D

echo ==========================================
echo              LUMI - AI COMPANION
echo ==========================================
echo.

where python >nul 2>nul
if errorlevel 1 (
    echo [ERRO] Python nao foi encontrado no PATH.
    echo Instale Python 3.11.9 ou superior e marque "Add Python to PATH".
    goto fail
)

python -c "import sys; raise SystemExit(0 if sys.version_info >= (3,11,9) else 1)" >nul 2>nul
if errorlevel 1 (
    echo [ERRO] A Lumi precisa do Python 3.11.9 ou superior.
    python --version
    goto fail
)

if not exist ".venv\Scripts\python.exe" (
    echo [1/3] Criando ambiente da Lumi...
    python -m venv .venv
    if errorlevel 1 goto fail
    echo Atualizando instalador de pacotes...
    ".venv\Scripts\python.exe" -m pip install --disable-pip-version-check --upgrade pip
    if errorlevel 1 goto fail
)

echo [2/3] Conferindo e instalando os componentes necessarios...
".venv\Scripts\python.exe" -m pip install --disable-pip-version-check -e .
if errorlevel 1 goto fail

echo.
echo [3/3] Abrindo a Lumi...
".venv\Scripts\python.exe" -m lumi
if errorlevel 1 goto fail

echo.
echo Lumi foi fechada.
goto end

:fail
echo.
echo [ERRO] Nao foi possivel iniciar a Lumi.
echo Confira a mensagem acima. Se necessario, envie uma foto desta janela.
pause
exit /b 1

:end
pause
exit /b 0
