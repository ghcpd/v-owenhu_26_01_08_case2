#!/usr/bin/env bash
set -e
ROOT_DIR="$(cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd)"
PYTHON=${PYTHON:-python}
if [ -x "$(pwd)/.venv/bin/python" ]; then
  PYTHON="$(pwd)/.venv/bin/python"
fi
FAILED=0

for f in "${ROOT_DIR}/input_backup.py" "${ROOT_DIR}/input.py"; do
  echo "Running tests for $f"
  if ! "$PYTHON" "${ROOT_DIR}/tests/run_tests_for_file.py" "$f"; then
    echo "Tests failed for $f"
    FAILED=1
  fi
done

if [ "$FAILED" -ne 0 ]; then
  echo "One or more tests failed"
  exit 1
fi

echo "All tests passed"
exit 0
