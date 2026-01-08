#!/bin/bash

# Test script for Linux/macOS

LOG_DIR="logs"
LOG_FILE="$LOG_DIR/test_run.log"
mkdir -p "$LOG_DIR"

echo "$(date '+%Y-%m-%d %H:%M:%S') - Testing input_backup.py" >> "$LOG_FILE"
python input_backup.py >> "$LOG_FILE" 2>&1
if [ $? -eq 0 ]; then
    echo "TEST PASSED for input_backup.py" >> "$LOG_FILE"
else
    echo "TEST FAILED for input_backup.py" >> "$LOG_FILE"
fi

echo "$(date '+%Y-%m-%d %H:%M:%S') - Testing input.py" >> "$LOG_FILE"
python input.py >> "$LOG_FILE" 2>&1
if [ $? -eq 0 ]; then
    echo "TEST PASSED for input.py" >> "$LOG_FILE"
else
    echo "TEST FAILED for input.py" >> "$LOG_FILE"
fi