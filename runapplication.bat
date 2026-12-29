@echo off
setlocal
cd /d "%~dp0"

if not exist "env\Scripts\activate.bat" (
    echo Virtual environment not found. Please run setupdev.bat first.
    exit /b 1
)

if not exist "frontend\node_modules" (
    echo Frontend dependencies not found. Please run setupdev.bat first.
    exit /b 1
)

call "env\Scripts\activate.bat"
if errorlevel 1 (
    echo Failed to activate Python virtual environment.
    exit /b 1
)

echo Starting backend API on http://localhost:8000 ...
start "Deep Work API" /D "%~dp0" "%ComSpec%" /k "python main.py"

echo Starting frontend UI on http://localhost:3000 ...
start "Deep Work UI" /D "%~dp0frontend" "%ComSpec%" /k "npm start"

echo.
echo Both services are starting in separate console windows:
echo   - Deep Work API: http://localhost:8000 (Swagger UI: http://localhost:8000/docs)
echo   - Deep Work UI:  http://localhost:3000
echo.
echo To stop the application, press Ctrl+C in each launched console window (or close both windows).
endlocal
exit /b 0
