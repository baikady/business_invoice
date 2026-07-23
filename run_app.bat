@echo off
echo ========================================
echo    Business Invoice Generator
echo ========================================
echo.
echo Starting the application...
echo.

cd /d "%~dp0"

::call .venv\Scripts\activate

::streamlit run app.py

".venv\Scripts\python.exe" -m streamlit run app.py

pause
