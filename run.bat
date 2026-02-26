@echo off
echo Installing required packages...
python -m pip install -r requirements.txt

echo.
echo Starting Project Antigravity...
python main.py

pause
