# Security Hardening Project

This project demonstrates security hardening improvements on the `input.py` file according to preventive security best practices.

## Generated Files and Purposes

- `input_backup.py`: Full backup of the original `input.py` before hardening.
- `input.py`: The hardened version of the source code.
- `report.json`: Detailed JSON report of all security hardening improvements made.
- `requirements.txt`: Python dependencies (minimal, as most are built-in).
- `Dockerfile`: Docker container configuration for isolated testing.
- `setup.sh`: Environment setup script for Linux/macOS.
- `run_test.sh`: Test execution script for Linux/macOS.
- `run_test.bat`: Test execution script for Windows.
- `auto_test.py`: Automatic test script that detects the runtime environment and runs appropriate tests.
- `logs/test_run.log`: Log file containing test results with timestamps, command outputs, and pass/fail status.

## Step-by-Step Instructions to Set Up the Environment

### For Linux/macOS:
1. Ensure Python 3 is installed.
2. Run `./setup.sh` to install dependencies.
3. Alternatively, manually run `pip install -r requirements.txt`.

### For Windows:
1. Ensure Python 3 is installed.
2. Run `pip install -r requirements.txt`.

### For Docker:
1. Build the image: `docker build -t security-test .`
2. Run the container: `docker run security-test`

## How to Run the Test Scripts

### Manual Testing:
- **Linux/macOS**: Execute `./run_test.sh`
- **Windows**: Execute `run_test.bat`

### Automatic Testing:
Run `python auto_test.py`. This script:
- Detects the current environment (Windows/Linux/Docker).
- Runs the appropriate test script automatically.
- Tests `input_backup.py` and `input.py` sequentially.
- Logs results to `logs/test_run.log`.

## Checking Logs and Interpreting Status

Logs are stored in `logs/test_run.log`. Each test entry includes:
- Timestamp (ISO format)
- Tested file name
- Command output (stdout and stderr)
- Final status: `TEST PASSED` or `TEST FAILED`

Example log entry:
```
2026-01-08T15:03:31.730759 - Testing input_backup.py
User Management System Started
Using API Key: ...
Database Password: ...
TEST PASSED for input_backup.py
```

- `TEST PASSED`: The script executed without errors (exit code 0).
- `TEST FAILED`: The script encountered errors (non-zero exit code).

Review the command output for details on any failures.