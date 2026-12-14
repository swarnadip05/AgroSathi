@echo off
echo ===============================
echo   Starting AgroSathi CropPred
echo ===============================

REM Start backend in a new command window
start "" cmd /k "cd backend && python app.py"

REM Wait a few seconds to let backend start
timeout /t 5 >nul

REM Start frontend server in a new command window
start "" cmd /k "cd frontend && python -m http.server 8000"

REM Wait a few seconds for server to start
timeout /t 2 >nul

REM Open frontend in default browser
start "" "http://127.0.0.1:8000"

echo All services started!
pause
