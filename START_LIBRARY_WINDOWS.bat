@echo off
title CFA Digital Library
cd /d "%~dp0"

echo ============================================
echo   CFA Digital Library
echo   Starting... please wait a moment.
echo ============================================
echo.

REM --- Step 1: check Python is installed ---
where python >nul 2>&1
if %errorlevel% neq 0 (
    echo [X] Python was not found on this computer.
    echo     Please install it from https://www.python.org/downloads
    echo     IMPORTANT: tick "Add Python to PATH" during install.
    echo     Then run this file again.
    pause
    exit /b
)
echo [OK] Found Python.

where tesseract >nul 2>&1
if %errorlevel% neq 0 (
    echo [!] Tesseract OCR not found - typed PDFs/Word docs still work fine.
    echo     Scanned/photographed pages need it. Optional install:
    echo     https://github.com/UB-Mannheim/tesseract/wiki
    echo.
) else (
    echo [OK] Found Tesseract OCR.
)

REM --- Step 2: install required packages (only really does anything the first time) ---
python -m pip install flask pypdf scikit-learn pymupdf pytesseract Pillow python-docx requests --quiet --disable-pip-version-check

REM --- Step 3: open the browser automatically, then start the server ---
echo.
echo Opening your browser shortly...
echo (If semantic search is enabled, this can take up to 30 seconds to start
echo  the first time each run - that is normal, not frozen. If the page shows
echo  an error, just wait a bit and refresh it.)
echo.
start "" cmd /c "timeout /t 6 >nul && start http://127.0.0.1:5000"
python app.py

pause
