@echo off
REM Run tests sequentially: input_backup.py then input.py
python input_backup.py
if errorlevel 1 (
  echo input_backup.py failed with exit code %ERRORLEVEL%
)

python input.py
if errorlevel 1 (
  echo input.py failed with exit code %ERRORLEVEL%
)

if errorlevel 1 (
  echo One or more tests failed
  exit /b 1
)

echo All tests completed successfully
exit /b 0