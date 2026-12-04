@echo off
setlocal
cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
    echo Criando ambiente virtual...
    python -m venv .venv
    if errorlevel 1 (
        echo Falha ao criar o ambiente. Verifique se Python 3.11+ esta instalado.
        pause
        exit /b 1
    )
)

".venv\Scripts\python.exe" -c "import yt_dlp" >nul 2>&1
if errorlevel 1 (
    echo Instalando dependencias do projeto...
    ".venv\Scripts\python.exe" -m pip install -r requirements.txt
    if errorlevel 1 (
        echo Falha ao instalar dependencias. Confira a conexao e tente novamente.
        pause
        exit /b 1
    )
)

".venv\Scripts\python.exe" main.py
