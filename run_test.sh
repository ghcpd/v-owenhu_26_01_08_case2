#!/usr/bin/env bash
set -euo pipefail
PY=${PY:-python3}
$PY tests/test_runner.py input_backup.py
$PY tests/test_runner.py input.py
