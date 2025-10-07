@echo off
echo ============================================================
echo Processador de Dados TalkGuest - CONFIGURAÇÃO
echo ============================================================
echo Isto vai instalar tudo o que precisas. Por favor aguarda...
echo.

REM Set paths
set MINIFORGE_DIR=%USERPROFILE%\miniforge3
set MINIFORGE_INSTALLER=%TEMP%\Miniforge3-Windows-x86_64.exe

REM Check if miniforge3 is already installed
if exist "%MINIFORGE_DIR%" (
    echo Miniforge3 já instalado, saltando o download...
    goto activate_env
)

echo Passo 1: A descarregar Miniforge3 (Python + Conda)...
echo Isto pode demorar alguns minutos dependendo da tua velocidade de internet...

REM Download Miniforge3
powershell -Command "& {Invoke-WebRequest -Uri 'https://github.com/conda-forge/miniforge/releases/latest/download/Miniforge3-Windows-x86_64.exe' -OutFile '%MINIFORGE_INSTALLER%'}"

if %errorlevel% neq 0 (
    echo ERRO: Falha no download do Miniforge3!
    echo Por favor verifica a tua ligação à internet e tenta novamente.
    pause
    exit /b 1
)

echo Passo 2: A instalar Miniforge3...
echo Por favor segue as instruções do instalador quando aparecerem.
echo IMPORTANTE: Quando perguntado, escolhe "Add Miniforge3 to PATH"

REM Run the installer silently
"%MINIFORGE_INSTALLER%" /InstallationType=JustMe /RegisterPython=1 /S /D=%MINIFORGE_DIR%

if %errorlevel% neq 0 (
    echo ERRO: Instalação do Miniforge3 falhou!
    pause
    exit /b 1
)

REM Clean up installer
del "%MINIFORGE_INSTALLER%" 2>nul

echo Miniforge3 instalado com sucesso!

:activate_env

echo Passo 3: A configurar ambiente Python...

REM Initialize conda for this session
call "%MINIFORGE_DIR%\Scripts\activate.bat"

REM Create dedicated environment for TalkGuest
echo A criar ambiente TalkGuest...
call conda create -n talkguest_etl python=3.11 -y

if %errorlevel% neq 0 (
    echo ERRO: Falha ao criar ambiente Python!
    pause
    exit /b 1
)

REM Activate the environment
call conda activate talkguest_etl

echo Passo 4: A instalar pacotes necessários...
echo A instalar pandas, openpyxl, pyyaml, xlsxwriter...

call conda install pandas openpyxl pyyaml xlsxwriter -y

if %errorlevel% neq 0 (
    echo ERRO: Falha na instalação de pacotes com conda!
    echo A tentar com pip e requirements.txt como alternativa...
    
    REM Check if requirements.txt exists
    if exist "requirements.txt" (
        call pip install -r requirements.txt
    ) else (
        call pip install pandas openpyxl pyyaml xlsxwriter
    )
    
    if %errorlevel% neq 0 (
        echo ERRO: Instalação de pacotes falhou completamente!
        echo Por favor verifica a tua ligação à internet e tenta novamente.
        pause
        exit /b 1
    )
)

echo.
echo ============================================================
echo CONFIGURAÇÃO COMPLETA!
echo ============================================================
echo.
echo ✓ Miniforge3 (Python + Conda) instalado
echo ✓ Ambiente TalkGuest criado  
echo ✓ Pacotes necessários instalados
echo.
echo Próximos passos:
echo 1. Coloca os teus ficheiros Excel na pasta 'data'
echo 2. Edita 'config.yml' com os nomes dos teus ficheiros  
echo 3. Faz duplo-clique em 'RUN.bat' para processar os teus dados
echo.
echo NOTA: Podes precisar de reiniciar o computador para as alterações de PATH funcionarem.
echo.
pause
