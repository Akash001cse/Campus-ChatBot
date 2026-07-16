@echo off
echo ==================================================
echo 🎓 Adhi College Smart Chatbot System
echo ==================================================
echo.

REM Check if virtual environment exists
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Install dependencies
echo Checking dependencies...
pip install -q -r requirements.txt

echo.
echo ==================================================
echo 🚀 Starting Application...
echo ==================================================
echo.
echo Access the application at:
echo   🏠 Home: http://localhost:8000
echo   🔐 Admin: http://localhost:8000/admin/login
echo   👨‍🎓 Student: http://localhost:8000/student/login
echo.
echo Demo Credentials:
echo   Admin - username: admin, password: admin123
echo   Student - roll: 21CS001, password: student123
echo.
echo Press Ctrl+C to stop the server
echo ==================================================
echo.

REM Run the application
python main.py

pause
