"""Automatic test runner that detects the environment and runs the platform test script.

It also executes `input_backup.py` and `input.py` sequentially and writes structured logs to `logs/test_run.log`.
"""
import os
import platform
import subprocess
from datetime import datetime
from pathlib import Path

LOG_PATH = Path("logs")
LOG_PATH.mkdir(parents=True, exist_ok=True)
LOG_FILE = LOG_PATH / "test_run.log"


def _now():
    return datetime.utcnow().isoformat()


def log_result(tested_file: str, output: str, passed: bool) -> None:
    status = "TEST PASSED" if passed else "TEST FAILED"
    entry = f"[{_now()}] FILE: {tested_file}\nOUTPUT:\n{output}\nRESULT: {status}\n---\n"
    with LOG_FILE.open("a", encoding="utf-8") as f:
        f.write(entry)


def run_command(cmd, shell=False):
    proc = subprocess.Popen(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        shell=shell,
        universal_newlines=True,
    )
    out, _ = proc.communicate()
    return proc.returncode, out


def detect_environment():
    sys = platform.system().lower()
    # rough Docker detection
    in_docker = False
    if Path("/.dockerenv").exists():
        in_docker = True
    else:
        cgroup = Path("/proc/1/cgroup")
        if cgroup.exists():
            try:
                if "docker" in cgroup.read_text() or "kubepods" in cgroup.read_text():
                    in_docker = True
            except Exception:
                pass
    return sys, in_docker


def run_platform_test_script():
    sys_name, in_docker = detect_environment()
    if sys_name.startswith("win"):
        script = ["cmd.exe", "/c", "run_test.bat"]
    else:
        script = ["/bin/bash", "./run_test.sh"]
    rc, out = run_command(script)
    log_result("platform_test_script", out, rc == 0)
    return rc == 0


def run_python_tests_sequentially():
    files = ["input_backup.py", "input.py"]
    all_passed = True
    for f in files:
        rc, out = run_command(["python", f])
        passed = rc == 0
        log_result(f, out, passed)
        all_passed = all_passed and passed
    return all_passed


def main():
    overall_ok = True

    # Step 1: run the platform script
    try:
        ok = run_platform_test_script()
        overall_ok = overall_ok and ok
    except Exception as exc:
        log_result("platform_test_script", str(exc), False)
        overall_ok = False

    # Step 2: run the two python files directly (sequentially)
    try:
        ok2 = run_python_tests_sequentially()
        overall_ok = overall_ok and ok2
    except Exception as exc:
        log_result("direct_python_tests", str(exc), False)
        overall_ok = False

    if overall_ok:
        print("ALL TESTS PASSED")
        raise SystemExit(0)
    else:
        print("ONE OR MORE TESTS FAILED -- see logs/test_run.log")
        raise SystemExit(2)


if __name__ == "__main__":
    main()