import os
import platform
import subprocess
import sys
from datetime import datetime
from pathlib import Path

LOG_PATH = Path('logs') / 'test_run.log'
LOG_PATH.parent.mkdir(parents=True, exist_ok=True)

def log_entry(tested_file, output, passed):
    ts = datetime.utcnow().isoformat()
    status = 'TEST PASSED' if passed else 'TEST FAILED'
    with LOG_PATH.open('a', encoding='utf-8') as f:
        f.write(f'[{ts}] File: {tested_file}\n')
        f.write(output)
        f.write(f'FINAL STATUS: {status}\n')
        f.write('-' * 80 + '\n')


def run_script(cmd, shell=False):
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, shell=shell, timeout=30)
        out = proc.stdout + proc.stderr
        return proc.returncode, out
    except Exception as e:
        return 1, str(e)


def detect_environment():
    system = platform.system()
    # crude docker detection
    in_docker = False
    try:
        if Path('/.dockerenv').exists():
            in_docker = True
        else:
            with open('/proc/1/cgroup', 'r') as f:
                if 'docker' in f.read() or 'kubepods' in f.read():
                    in_docker = True
    except Exception:
        pass
    return system, in_docker


def main():
    system, in_docker = detect_environment()
    print(f'Detected environment: {system}, in_docker={in_docker}')

    # Run platform-appropriate test script
    if system == 'Windows':
        cmd = ['cmd', '/c', 'run_test.bat']
    else:
        cmd = ['bash', 'run_test.sh']

    print('Running platform test script:', ' '.join(cmd))
    rc, out = run_script(cmd)
    # Log the full script output as a single entry
    log_entry('run_test_script', out, rc == 0)

    # Now run file-level tests sequentially using the test runner directly
    overall_success = True
    for target in ['input_backup.py', 'input.py']:
        rc2, out2 = run_script([sys.executable, 'tests/test_runner.py', target])
        passed = (rc2 == 0)
        log_entry(target, out2, passed)
        print(f'{target}:', 'PASS' if passed else 'FAIL')
        if not passed:
            overall_success = False

    if overall_success:
        print('All tests passed')
        sys.exit(0)
    else:
        print('Some tests failed')
        sys.exit(1)

if __name__ == '__main__':
    main()
