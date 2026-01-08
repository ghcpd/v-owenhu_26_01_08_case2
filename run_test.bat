@echo off
setlocal
set PY=python
%PY% tests\test_runner.py input_backup.py
if errorlevel 1 exit /b 1
%PY% tests\test_runner.py input.py
if errorlevel 1 exit /b 1
endlocal
