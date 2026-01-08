#!/bin/bash

# Setup script for Linux/macOS

echo "Setting up environment..."

# Install Python if not present (assuming it's installed)
# For Ubuntu/Debian: sudo apt-get update && sudo apt-get install python3 python3-pip
# For macOS: brew install python

pip install -r requirements.txt

echo "Setup complete."