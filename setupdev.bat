@echo off
setlocal
cd /d "%~dp0"

echo Setting up backend...
if not exist "env\Scripts\python.exe" (
    python -m venv "env"
    if errorlevel 1 (
        echo Failed to create Python virtual environment.
        exit /b 1
    )
)

call "env\Scripts\activate.bat"
if errorlevel 1 (
    echo Failed to activate Python virtual environment.
    exit /b 1
)

python -m pip install -r requirements.txt
if errorlevel 1 (
    echo Failed to install Python dependencies.
    exit /b 1
)

echo Installing Deep Work Python SDK...
python -m pip install "./deepwork_sdk"
if errorlevel 1 (
    echo Failed to install Deep Work Python SDK.
    exit /b 1
)

alembic upgrade head
if errorlevel 1 (
    echo Failed to apply Alembic database migrations.
    exit /b 1
)

echo Setting up frontend...
cd /d "%~dp0frontend"
if errorlevel 1 (
    echo Failed to locate frontend directory.
    exit /b 1
)

call npm install
if errorlevel 1 (
    echo Failed to install frontend dependencies.
    exit /b 1
)

cd /d "%~dp0"
echo Setup complete.
endlocal
exit /b 0
