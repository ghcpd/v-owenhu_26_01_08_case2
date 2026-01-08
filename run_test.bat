@echo off

REM Test script for Windows

set LOG_DIR=logs
set LOG_FILE=%LOG_DIR%\test_run.log
if not exist %LOG_DIR% mkdir %LOG_DIR%

echo %DATE% %TIME% - Testing input_backup.py >> %LOG_FILE%
python input_backup.py >> %LOG_FILE% 2>&1
if %ERRORLEVEL% EQU 0 (
    echo TEST PASSED for input_backup.py >> %LOG_FILE%
) else (
    echo TEST FAILED for input_backup.py >> %LOG_FILE%
)

echo %DATE% %TIME% - Testing input.py >> %LOG_FILE%
python input.py >> %LOG_FILE% 2>&1
if %ERRORLEVEL% EQU 0 (
    echo TEST PASSED for input.py >> %LOG_FILE%
) else (
    echo TEST FAILED for input.py >> %LOG_FILE%
)