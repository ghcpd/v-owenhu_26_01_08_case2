# input.py Security Hardening and Test Suite ✅

Overview
- `input_backup.py`: Full backup of the original (pre-hardened) `input.py`.
- `input.py`: Hardened version with preventive security improvements.
- `report.json`: Structured report of hardening issues, risks, recommendations, and changes.
- `requirements.txt`: Python requirements (bcrypt).
- `Dockerfile`: Image to build and run `auto_test.py` in a container.
- `setup.sh`: Install Python requirements.
- `run_test.sh` / `run_test.bat`: Platform-specific scripts to run smoke tests for both files.
- `auto_test.py`: Automatic test runner that detects the environment and runs the tests; writes logs to `logs/test_run.log`.
- `tests/run_tests_for_file.py`: Minimal smoke test script that imports a module from a filepath and runs basic checks.
- `logs/test_run.log`: Test run log (created when `auto_test.py` runs).

Quick start

Linux / macOS
1. Install dependencies:
   ```bash
   ./setup.sh
   ```
2. Run the shell test script:
   ```bash
   ./run_test.sh
   ```
3. Or run automatic detection and test runner:
   ```bash
   python auto_test.py
   ```

Windows
1. Install requirements:
   ```powershell
   python -m pip install -r requirements.txt
   ```
2. Run tests:
   ```powershell
   .\run_test.bat
   ```
3. Or run automatic detection and test runner:
   ```powershell
   python auto_test.py
   ```

Docker
1. Build image:
   ```bash
   docker build -t input-test .
   ```
2. Run container (executes `auto_test.py` inside container):
   ```bash
   docker run --rm input-test
   ```

Logs
- `logs/test_run.log` contains timestamped entries for each test execution with: tested file, command, full output, and final `STATUS: TEST PASSED` or `STATUS: TEST FAILED`.

Notes
- The hardened `input.py` emphasizes preventive best practices: environment-based secrets, bcrypt password hashing, parameterized SQL, removal of eval/shell=True/pickle usage, safe file handling, and proper logging.
