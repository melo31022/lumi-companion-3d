@echo off
setlocal
cd /d "%~dp0"
title Lumi - AI Companion 3D

echo ==========================================
echo              LUMI - AI COMPANION
echo ==========================================
echo.

python -c "import sys; raise SystemExit(0 if sys.version_info >= (3,11,9) else 1)" >nul 2>nul
if errorlevel 1 (
    echo [ERRO] Python nao foi encontrado ou a versao e antiga.
    echo.
    echo Instale Python 3.11.9 ou superior e habilite "Add Python to PATH".
    echo Depois feche e abra novamente esta pasta e execute este arquivo.
    goto fail
)

echo Python encontrado:
python --version
echo.

if not exist ".venv\Scripts\python.exe" (
    echo [1/3] Criando o ambiente da Lumi...
    python -m venv .venv
    if errorlevel 1 goto fail

    echo [2/3] Instalando os componentes necessarios...
    ".venv\Scripts\python.exe" -m pip install --disable-pip-version-check --upgrade pip
    if errorlevel 1 goto fail
) else (
    echo [1/3] Ambiente da Lumi encontrado.
    echo [2/3] Conferindo os componentes necessarios...
)

".venv\Scripts\python.exe" -m pip install --disable-pip-version-check -e .
if errorlevel 1 goto fail

echo.
echo [3/3] Abrindo a Lumi...
".venv\Scripts\python.exe" -m lumi
if errorlevel 1 goto fail

echo.
echo A Lumi foi fechada.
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
