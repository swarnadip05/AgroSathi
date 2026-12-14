@echo off
echo ===============================
echo   Starting Farmer Market App
echo ===============================

REM Start FastAPI backend in a new terminal
start "" cmd /k "cd backend && uvicorn app:app --reload --port 8000"

REM Wait a few seconds to let backend start
timeout /t 5 >nul

REM Open frontend in default browser
start "" "frontend\index.html"

echo All services started!
pause
