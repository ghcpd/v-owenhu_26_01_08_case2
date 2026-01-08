#!/usr/bin/env bash
set -euo pipefail

echo "Running tests: input_backup.py then input.py"

python input_backup.py
rc1=$?
if [ $rc1 -ne 0 ]; then
  echo "input_backup.py failed with exit code $rc1"
fi

python input.py
rc2=$?
if [ $rc2 -ne 0 ]; then
  echo "input.py failed with exit code $rc2"
fi

if [ $rc1 -ne 0 ] || [ $rc2 -ne 0 ]; then
  echo "One or more tests failed"
  exit 1
fi

echo "All tests completed successfully"
exit 0