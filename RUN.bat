@echo off
echo ============================================================
echo Processador de Dados TalkGuest
echo ============================================================
echo Processando os seus dados... Por favor aguarde.
echo.

REM Check if config file exists
if not exist "config.yml" (
    echo ERRO: ficheiro config.yml não encontrado!
    echo Por favor certifica-te que o ficheiro config.yml está nesta pasta.
    echo.
    pause
    exit /b 1
)

REM Set up conda environment
set MINIFORGE_DIR=%USERPROFILE%\miniforge3

REM Check if miniforge3 is installed
if not exist "%MINIFORGE_DIR%" (
    echo ERRO: Miniforge3 não encontrado!
    echo Por favor executa SETUP.bat primeiro para instalar o software necessário.
    echo.
    pause
    exit /b 1
)

REM Initialize conda and activate environment
echo Ativando ambiente TalkGuest...
call "%MINIFORGE_DIR%\Scripts\activate.bat"
call conda activate talkguest_etl

if %errorlevel% neq 0 (
    echo ERRO: Falha ao ativar ambiente TalkGuest!
    echo Por favor executa SETUP.bat primeiro para criar o ambiente.
    echo.
    pause
    exit /b 1
)

echo A executar processador de dados TalkGuest...
echo.

REM Run the processor
python talkguest_etl.py

if %errorlevel% neq 0 (
    echo.
    echo ERRO: O processamento falhou!
    echo Verifica o ficheiro error.log para detalhes.
    echo.
) else (
    echo.
    echo ============================================================
    echo SUCESSO! Os dados foram processados.
    echo ============================================================
    echo Verifica a pasta 'output' para os resultados:
    echo - Relatório_Ocupação.xlsx (análise de ocupação por propriedade)
    echo - Relatório_Faturação.xlsx (análise de receitas com cálculos de IVA)
    echo.
)

pause
