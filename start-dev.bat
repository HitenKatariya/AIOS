@echo off
echo ==========================================
echo   AI OS — Development Starter
echo ==========================================
echo.

:: Find an available port starting from 8000
set PORT=8000
netstat -ano | findstr /C":%PORT% " >nul 2>&1
if %errorlevel% equ 0 (
  set PORT=8001
)
echo [1/2] Starting backend on port %PORT%...
set BACKEND_PORT=%PORT%
start "AI OS Backend" cmd /c "cd /d %~dp0 && python -m uvicorn backend.main:app --host 0.0.0.0 --port %PORT% --reload"

:: Wait for backend to start
echo Waiting for backend to start (this may take ~30s for model loading)...
timeout /t 10 /nobreak >nul

:: Start frontend (Next.js) in current window
echo [2/2] Starting frontend on port 3000...
cd /d %~dp0frontend
set BACKEND_PORT=%PORT%
npm run dev -- -p 3000

echo.
echo Backend: http://localhost:%PORT%
echo Frontend: http://localhost:3000
echo.
pause
