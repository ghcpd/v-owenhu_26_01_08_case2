@echo off
REM Windows test runner
python tests\check_hardening.py input.py --should-pass
IF %ERRORLEVEL% NEQ 0 EXIT /B %ERRORLEVEL%
python tests\check_hardening.py input_backup.py --should-fail
EXIT /B %ERRORLEVEL%