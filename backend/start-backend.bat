@echo off
echo Activating virtual environment...
call venv\Scripts\activate.bat

echo.
echo Starting Pulse Backend Server...
echo Server will run on http://localhost:8000
echo Press Ctrl+C to stop the server
echo.

python run.py

pause

