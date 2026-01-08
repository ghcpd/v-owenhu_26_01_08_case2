#!/bin/bash

# run_test.sh - Test execution script for Linux/macOS

set -e  # Exit on error

echo "=== Security Hardening Test Suite (Linux/macOS) ==="
echo ""

# Check if virtual environment is activated
if [ -z "$VIRTUAL_ENV" ]; then
    echo "[!] Virtual environment not activated. Activating..."
    if [ -d "venv" ]; then
        source venv/bin/activate
    else
        echo "[ERROR] Virtual environment not found. Run setup.sh first."
        exit 1
    fi
fi

# Load environment variables from .env if it exists
if [ -f ".env" ]; then
    echo "[→] Loading environment variables from .env..."
    set -a
    source .env
    set +a
else
    echo "[!] .env file not found. Using system environment variables."
fi

# Run auto_test.py
echo "[→] Starting automated tests..."
python auto_test.py

exit $?
