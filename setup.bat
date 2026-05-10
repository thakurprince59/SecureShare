@echo off
REM SecureShare Quick Start Script for Windows

echo.
echo 🔐 SecureShare - Quick Start Setup
echo ====================================
echo.

REM Check prerequisites
echo Checking prerequisites...

python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python not found. Please install Python 3.8+
    exit /b 1
)

node --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Node.js not found. Please install Node.js 16+
    exit /b 1
)

echo ✅ Python and Node.js found
echo.

REM Setup Backend
echo Setting up backend...
cd backend

REM Create virtual environment
python -m venv venv
call venv\Scripts\activate.bat

REM Install dependencies
pip install -r requirements.txt

REM Copy environment file
if not exist .env (
    copy .env.example .env
    echo ✅ Backend environment file created
)

cd ..
echo ✅ Backend setup complete
echo.

REM Setup Frontend
echo Setting up frontend...
cd frontend

REM Install dependencies
call npm install

REM Copy environment file
if not exist .env.local (
    copy .env.example .env.local
    echo ✅ Frontend environment file created
)

cd ..
echo ✅ Frontend setup complete
echo.

echo 🎉 Setup complete!
echo.
echo To start the application:
echo.
echo Command Prompt 1 (Backend):
echo   cd backend
echo   venv\Scripts\activate.bat
echo   python main.py
echo.
echo Command Prompt 2 (Frontend):
echo   cd frontend
echo   npm run dev
echo.
echo Then open: http://localhost:5173
echo.
pause
