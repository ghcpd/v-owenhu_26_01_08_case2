@echo off
setlocal enabledelayedexpansion
set PYTHON=python
IF EXIST "%~dp0.venv\Scripts\python.exe" (
  set PYTHON=%~dp0.venv\Scripts\python.exe
)
set FAILED=0

for %%F in (input_backup.py input.py) do (
  echo Running tests for %%F
  "%PYTHON%" "tests\run_tests_for_file.py" "%%F"
  if ERRORLEVEL 1 (
    echo Tests failed for %%F
    set FAILED=1
  )
)

if %FAILED%==1 (
  echo One or more tests failed
  exit /b 1
)

echo All tests passed
exit /b 0
