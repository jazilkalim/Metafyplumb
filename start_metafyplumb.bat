@echo off
echo 🔧 MetafyPlumb AI Assistant - Windows Startup Script
echo ===================================================
echo.

REM Check if virtual environment exists
if not exist ".venv\Scripts\activate.bat" (
    echo ❌ Virtual environment not found!
    echo.
    echo Please run the setup first:
    echo python setup.py
    echo.
    pause
    exit /b 1
)

REM Activate virtual environment
echo 📦 Activating virtual environment...
call .venv\Scripts\activate.bat

REM Check if .env file exists
if not exist ".env" (
    echo ⚠️  .env file not found!
    echo.
    echo Please create .env file with your API keys:
    echo copy env_template.txt .env
    echo.
    echo Then edit .env with your API keys.
    pause
    exit /b 1
)

echo ✅ Environment ready!
echo.
echo 🚀 Starting MetafyPlumb AI Assistant...
echo 🌐 Web Interface will be available at: http://localhost:8000
echo.
echo Press Ctrl+C to stop the application
echo.

REM Start the Chainlit app
chainlit run src/ai_companion/interfaces/chainlit/app.py --port 8000

pause
