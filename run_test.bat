@echo off
REM run_test.bat - Test execution script for Windows

setlocal enabledelayedexpansion

echo === Security Hardening Test Suite (Windows) ===
echo.

REM Check if virtual environment exists
if not exist "venv" (
    echo [ERROR] Virtual environment not found. Run setup.bat or setup.ps1 first.
    exit /b 1
)

REM Activate virtual environment
echo [*] Activating virtual environment...
call venv\Scripts\activate.bat

REM Load environment variables from .env if it exists
if exist ".env" (
    echo [*] Loading environment variables from .env...
    for /f "delims== tokens=1,2" %%A in (.env) do (
        if not "%%A"=="" (
            if not "%%A:~0,1%%" == "#" (
                set %%A=%%B
            )
        )
    )
) else (
    echo [!] .env file not found. Using system environment variables.
)

REM Run auto_test.py
echo [*] Starting automated tests...
python auto_test.py

exit /b %ERRORLEVEL%
