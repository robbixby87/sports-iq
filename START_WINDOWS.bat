@echo off
cd /d "%~dp0"
py -m pip install -r requirements.txt
if errorlevel 1 (
  echo Could not install dependencies. Verify Python is installed.
  pause
  exit /b 1
)
py -m streamlit run app.py
pause
