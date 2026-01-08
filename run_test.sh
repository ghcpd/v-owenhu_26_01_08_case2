#!/usr/bin/env bash
set -euo pipefail
PYTHON=${PYTHON:-python}
echo "Running hardening checks (Linux/macOS)"
$PYTHON tests/check_hardening.py input.py --should-pass
$PYTHON tests/check_hardening.py input_backup.py --should-fail
echo "Platform tests finished."