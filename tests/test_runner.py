import sys
import re
import subprocess
import json
from pathlib import Path

PATTERNS = {
    # detect direct assignment of a secret to a string literal (e.g., API_KEY = "...")
    'hardcoded_secret_assignment': [r"\b(DB_PASSWORD|API_KEY|SECRET_KEY)\b\s*=\s*['\"].+['\"],"],
    # detect printing of secret variables
    'secret_printing': [
        # direct printing of secret variable
        r"print\s*\(\s*(DB_PASSWORD|API_KEY|SECRET_KEY)\s*\)",
        # f-strings embedding secrets like f"...{API_KEY}..."
        r"f[\"'].*\\{\s*(DB_PASSWORD|API_KEY|SECRET_KEY)\s*\\}.*[\"']",
        # direct pass of secret into format() as an argument (not used in boolean expression)
        r"\.format\s*\(\s*(DB_PASSWORD|API_KEY|SECRET_KEY)\s*\)"
    ],
    'eval_usage': [r"\beval\s*\("],
    'pickle_load': [r"\bpickle\.load\s*\("],
    'shell_true': [r"shell\s*=\s*True"],
    'md5_hash': [r"hashlib\.md5\s*\("],
    'sql_string_format': [r"SELECT \* FROM users WHERE username=", r"INSERT INTO users \(username, password\) VALUES"],
}


def run_checks(path: Path):
    with path.open('r', encoding='utf-8') as f:
        content = f.read()

    findings = {}
    for name, patterns in PATTERNS.items():
        matches = []
        for pat in patterns:
            for m in re.finditer(pat, content):
                # Get line number
                line_no = content.count('\n', 0, m.start()) + 1
                matches.append({'pattern': pat, 'line': line_no})
        if matches:
            findings[name] = matches
    return findings


def run_script(path: Path):
    proc = subprocess.run([sys.executable, str(path)], capture_output=True, text=True, timeout=10)
    return proc.returncode, proc.stdout + proc.stderr


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print('Usage: python test_runner.py <file_to_test>')
        sys.exit(2)
    target = Path(sys.argv[1])
    if not target.exists():
        print('File not found:', target)
        sys.exit(2)

    findings = run_checks(target)
    rc, output = run_script(target)

    from datetime import datetime
    result = {
        'file': str(target),
        'timestamp': datetime.utcnow().isoformat(),
        'findings': findings,
        'script_returncode': rc,
        'script_output': output,
    }

    print(json.dumps(result, indent=2))

    # Consider test failed if checks found anything (hardening failures) or script returned non-zero
    if findings or rc != 0:
        sys.exit(1)
    sys.exit(0)
