# input.py — Security hardening bundle ✅

Overview
- `input_backup.py` — full byte-for-byte backup of the original (preserved for audit).
- `input.py` — **hardened** implementation (preventive-security improvements).
- `tests/check_hardening.py` — standalone hardening checker (static + small functional smoke tests).
- `auto_test.py` — automatic runner that detects OS/Docker, runs platform script, and tests both files sequentially; logs to `logs/test_run.log`.
- `run_test.sh` / `run_test.bat` — platform wrappers to run checks.
- `setup.sh` — quick environment setup (virtualenv + pip install).
- `requirements.txt` — test/runtime dependencies.
- `report.json` — structured explanation of every hardening change and verification steps.

Quick start (Linux / macOS)
1. Optional: create a virtualenv and install deps
   ./setup.sh

2. Run the tests:
   ./run_test.sh

3. Or run the automatic orchestrator (detects platform):
   python auto_test.py

Windows
1. Install dependencies: `python -m pip install -r requirements.txt`
2. Run: `run_test.bat` or `python auto_test.py`

What the tests do
- `tests/check_hardening.py` performs static pattern checks (no eval, no pickle.load, no shell=True, no md5, no hard-coded secrets, etc.).
- When the target is expected to be hardened (`--should-pass`), it also runs a small functional smoke-test for `UserManager` (create + authenticate).
- `auto_test.py` runs checks for `input_backup.py` (expected to fail) and `input.py` (expected to pass), then writes results to `logs/test_run.log`.

Interpreting logs
- Path: `logs/test_run.log`
- Each entry contains timestamp (UTC), tested filename, command output, exit code and a final status line: `TEST PASSED` or `TEST FAILED`.

Goals & limitations
- Focused on preventive security hardening (secure defaults, safe APIs, defensive coding).
- NOT an exploitability audit; the backup preserves original behavior for comparison.

Contact
- If you want additional checks (dynamic analysis, fuzzing, CI integration), tell me which tools / runner you'd prefer (GitHub Actions, Azure Pipelines, etc.).
