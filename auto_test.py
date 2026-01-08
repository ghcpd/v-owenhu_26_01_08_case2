import os
import sys
import subprocess
from datetime import datetime

def detect_environment():
    if os.path.exists('/.dockerenv'):
        return 'docker'
    elif sys.platform.startswith('win'):
        return 'windows'
    else:
        return 'linux'

def run_test():
    log_dir = 'logs'
    os.makedirs(log_dir, exist_ok=True)
    log_file = os.path.join(log_dir, 'test_run.log')
    
    files = ['input_backup.py', 'input.py']
    
    for file in files:
        with open(log_file, 'a') as log:
            log.write(f"{datetime.now().isoformat()} - Testing {file}\n")
        
        result = subprocess.run([sys.executable, file], capture_output=True, text=True)
        
        with open(log_file, 'a') as log:
            log.write(result.stdout)
            log.write(result.stderr)
            if result.returncode == 0:
                log.write(f"TEST PASSED for {file}\n")
            else:
                log.write(f"TEST FAILED for {file}\n")

if __name__ == "__main__":
    run_test()