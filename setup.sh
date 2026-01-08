#!/usr/bin/env bash
set -euo pipefail

echo "Installing Python requirements (if any)..."
python -m pip install --upgrade pip
if [ -f requirements.txt ]; then
  python -m pip install -r requirements.txt || true
fi

# Ensure runtime directories exist
mkdir -p uploads
mkdir -p logs

# Quick sanity: ensure all python files compile
python -m py_compile input.py input_backup.py auto_test.py || true

echo "Bootstrap complete."