@echo off
setlocal
cd /d "%~dp0"

echo ==========================================
echo Resume Intelligence Suite (Windows)
echo ==========================================
echo.
echo Ensure venv is activated and .env is configured.
echo Run: npm run dev
echo.
echo Services:
echo   Frontend          http://localhost:3000
echo   Doc Summarizer    http://localhost:8000
echo   Resume Optimizer  http://localhost:8080
echo   Chatbot           http://localhost:8083
echo   Skill Gap         http://localhost:8002
echo   Interview         http://localhost:8081
echo ==========================================
echo.

npm run dev
