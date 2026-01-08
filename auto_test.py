"""Automatic test executor
- Detects OS / Docker
- Runs platform-appropriate test script
- Executes checks for input_backup.py and input.py sequentially
- Writes detailed logs to logs/test_run.log
"""
from __future__ import annotations

import argparse
import datetime
import os
import platform
import shlex
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).parent
LOG_DIR = ROOT / "logs"
LOG_DIR.mkdir(exist_ok=True)
LOG_FILE = LOG_DIR / "test_run.log"


def is_docker() -> bool:
    if Path("/.dockerenv").exists():
        return True
    try:
        with open("/proc/1/cgroup", "r") as f:
            return "docker" in f.read() or "kubepods" in f.read()
    except Exception:
        return False


def _run_cmd(cmd, timeout: int = 60):
    """Run a command. Accepts either a string (runs via shell) or a list (avoids shell)."""
    if isinstance(cmd, (list, tuple)):
        proc = subprocess.run(list(cmd), capture_output=True, text=True, timeout=timeout)
    else:
        proc = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=timeout)
    return proc.returncode, proc.stdout + proc.stderr


def log_result(test_file: Path, output: str, rc: int):
    ts = datetime.datetime.utcnow().isoformat() + "Z"
    status = "TEST PASSED" if rc == 0 else "TEST FAILED"
    entry = f"[{ts}] File: {test_file.name}\nExitCode: {rc}\nStatus: {status}\n---OUTPUT---\n{output}\n---END---\n\n"
    LOG_FILE.open("a", encoding="utf-8").write(entry)


def run_platform_test_script():
    system = platform.system()
    if system == "Windows":
        script = ROOT / "run_test.bat"
        if not script.exists():
            return 0, "no run_test.bat"
        return _run_cmd(["cmd", "/c", str(script)])
    else:
        script = ROOT / "run_test.sh"
        if not script.exists():
            return 0, "no run_test.sh"
        return _run_cmd(["bash", str(script)])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--skip-platform-script", action="store_true", help="Don't run platform wrapper scripts")
    args = parser.parse_args()

    any_fail = False

    # 1) Run platform script (if present)
    if not args.skip_platform_script:
        rc, out = run_platform_test_script()
        LOG_FILE.open("a", encoding="utf-8").write(f"# Platform script result: rc={rc}\n{out}\n")

    # 2) Run checks for both files sequentially
    targets = [(ROOT / "input_backup.py", False), (ROOT / "input.py", True)]
    for path, should_pass in targets:
        cmd = [sys.executable, str(ROOT / "tests" / "check_hardening.py"), str(path), ("--should-pass" if should_pass else "--should-fail")]
        rc, out = _run_cmd(cmd, timeout=30)
        log_result(path, out, rc)
        if rc != 0:
            any_fail = True

    if any_fail:
        print("Some tests failed — see logs/test_run.log" , file=sys.stderr)
        return 2
    print("All tests passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
