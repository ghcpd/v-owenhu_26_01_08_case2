# Hardening, tests and environment scripts

Overview

- `input_backup.py` — exact backup of the original source (preserved for comparison and testing).
- `input.py` — hardened version with preventive security improvements (no hard-coded secrets, safe DB access, safer I/O, etc.).
- `report.json` — structured report listing each hardening issue, severity, recommendations, and what was changed.
- `requirements.txt` — runtime Python requirements (none beyond the standard library in this project).
- `Dockerfile` — container image that bootstraps the project and runs `auto_test.py` by default.
- `setup.sh` — bootstrap script for Linux/macOS: installs `requirements.txt`, ensures `uploads` and `logs` exist and performs quick sanity checks.
- `run_test.sh` / `run_test.bat` — platform test scripts that execute `input_backup.py` then `input.py` sequentially and return proper exit codes.
- `auto_test.py` — automatic test harness that detects the environment, runs the platform test script, then executes `input_backup.py` and `input.py` sequentially and writes timestamped logs to `logs/test_run.log`.

Setup (Linux / macOS)

1. (Optional) Create a virtual environment:
   python -m venv .venv
   source .venv/bin/activate

2. Bootstrap the workspace:
   chmod +x setup.sh
   ./setup.sh

3. (Optional) set environment variables to configure runtime behavior (do NOT put secrets in source):
   export APP_API_KEY="<your_api_key>"
   export APP_DB_PATH="./users.db"
   export APP_UPLOAD_DIR="./uploads"
   export APP_LOG_DIR="./logs"

Run tests (Linux / macOS)

- Run the platform script directly:
  ./run_test.sh

- Or use the automatic runner (detects platform and runs the proper script):
  python auto_test.py

Run tests (Windows)

- Set environment variables in your PowerShell or CMD session (do not store secrets in source):
  setx APP_API_KEY "<your_api_key>"

- Run the batch test script:
  run_test.bat

- Or run the automatic runner with:
  python auto_test.py

Docker

Build and run the container (example):

  docker build -t hardened-sample:latest .
  docker run --rm hardened-sample:latest

Logs

- All test runs append structured entries to `logs/test_run.log`.
- Each entry contains an ISO timestamp, the tested filename (or script), the combined STDOUT/STDERR output captured, and a final line: `TEST PASSED` or `TEST FAILED`.
- `auto_test.py` also prints a high-level summary to stdout and exits with a non-zero code if any test failed.

Notes

- This repository contains only demo code and a focused hardening pass; additional production hardening (secrets management, access controls, runtime policy, monitoring, etc.) is still required before using in production.
