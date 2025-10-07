@echo off
echo ============================================================
echo TalkGuest - Interface Gráfica
echo ============================================================

REM Set paths
set MINIFORGE_DIR=%USERPROFILE%\miniforge3

REM Check if miniforge3 is installed
if not exist "%MINIFORGE_DIR%" (
    echo ERRO: Miniforge3 não encontrado!
    echo Por favor execute SETUP.bat primeiro para instalar o Miniforge3.
    echo.
    pause
    exit /b 1
)

REM Check if required files exist
if not exist "talkguest_etl.py" (
    echo ERRO: talkguest_etl.py não encontrado!
    echo Por favor execute este script na pasta do TalkGuest.
    echo.
    pause
    exit /b 1
)

if not exist "RUN_GUI.py" (
    echo ERRO: RUN_GUI.py não encontrado!
    echo Por favor certifique-se que todos os ficheiros estão presentes.
    echo.
    pause
    exit /b 1
)

echo Verificando ambiente conda...

REM Initialize conda and activate environment
call "%MINIFORGE_DIR%\Scripts\activate.bat"
call conda activate talkguest_etl

if %errorlevel% neq 0 (
    echo ERRO: Falha ao ativar ambiente TalkGuest!
    echo Por favor execute SETUP.bat primeiro para criar o ambiente.
    echo.
    pause
    exit /b 1
)

echo ✓ Ambiente talkguest_etl ativado

REM Check if required packages are available
python -c "import tkinter, yaml, pandas" 2>nul
if %errorlevel% neq 0 (
    echo ERRO: Pacotes Python necessários não encontrados!
    echo Por favor execute primeiro SETUP.bat para instalar as dependências.
    echo.
    pause
    exit /b 1
)

echo ✓ Dependências verificadas
echo Iniciando interface gráfica...
echo.

REM Run the GUI
python RUN_GUI.py

if %errorlevel% neq 0 (
    echo.
    echo ERRO: Interface gráfica encerrada com erro!
    echo Verifique o registo para detalhes.
    echo.
    pause
) else (
    echo.
    echo Interface gráfica encerrada normalmente.
)

pause
