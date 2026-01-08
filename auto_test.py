import os
import sys
import subprocess
from datetime import datetime
import platform

ROOT = os.path.dirname(os.path.abspath(__file__))
LOG_PATH = os.path.join(ROOT, 'logs', 'test_run.log')
os.makedirs(os.path.dirname(LOG_PATH), exist_ok=True)


def log_entry(tested_file, cmd, output, status):
    ts = datetime.utcnow().isoformat()
    with open(LOG_PATH, 'a', encoding='utf-8') as f:
        f.write(f"[{ts}] FILE: {tested_file}\n")
        f.write(f"COMMAND: {cmd}\n")
        f.write("OUTPUT:\n")
        f.write(output + "\n")
        f.write(f"STATUS: {status}\n")
        f.write("---\n")


def run_test_for_file(py_exec, path):
    cmd = [py_exec, os.path.join(ROOT, 'tests', 'run_tests_for_file.py'), path]
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        out = proc.stdout + proc.stderr
        status = 'TEST PASSED' if proc.returncode == 0 else 'TEST FAILED'
        log_entry(path, ' '.join(cmd), out.strip(), status)
        return proc.returncode
    except Exception as e:
        log_entry(path, ' '.join(cmd), str(e), 'TEST FAILED')
        return 2


def run_platform_test_script():
    system = platform.system()
    if system == 'Windows':
        script = os.path.join(ROOT, 'run_test.bat')
        cmd = [script]
    else:
        script = os.path.join(ROOT, 'run_test.sh')
        cmd = ['bash', script]
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
        out = proc.stdout + proc.stderr
        status = 'TEST PASSED' if proc.returncode == 0 else 'TEST FAILED'
        log_entry(script, ' '.join(cmd), out.strip(), status)
        return proc.returncode
    except Exception as e:
        log_entry(script, ' '.join(cmd), str(e), 'TEST FAILED')
        return 2


def detect_python_executable():
    return sys.executable or 'python'


def main():
    py = detect_python_executable()
    files = [os.path.join(ROOT, 'input_backup.py'), os.path.join(ROOT, 'input.py')]
    exit_codes = []
    for f in files:
        code = run_test_for_file(py, f)
        exit_codes.append(code)

    # Also run platform-level script for completeness
    exit_codes.append(run_platform_test_script())

    final_code = 0 if all(c == 0 for c in exit_codes) else 1
    if final_code == 0:
        print('ALL TESTS PASSED')
    else:
        print('SOME TESTS FAILED; check logs at', LOG_PATH)
    sys.exit(final_code)


if __name__ == '__main__':
    main()
