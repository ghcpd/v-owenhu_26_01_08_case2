#!/bin/bash

# setup.sh - Environment setup script for Linux/macOS

set -e  # Exit on error

echo "=== Security Hardening Audit - Environment Setup ==="
echo "Platform: Linux/macOS"
echo ""

# Check Python version
PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
echo "[✓] Python version: $PYTHON_VERSION"

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "[→] Creating Python virtual environment..."
    python3 -m venv venv
    echo "[✓] Virtual environment created"
else
    echo "[✓] Virtual environment already exists"
fi

# Activate virtual environment
echo "[→] Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo "[→] Upgrading pip..."
pip install --upgrade pip setuptools wheel > /dev/null 2>&1

# Install requirements
echo "[→] Installing dependencies from requirements.txt..."
pip install -r requirements.txt > /dev/null 2>&1
echo "[✓] Dependencies installed"

# Create necessary directories
echo "[→] Creating necessary directories..."
mkdir -p logs uploads
chmod 755 logs uploads

# Create .env file for environment variables if it doesn't exist
if [ ! -f ".env" ]; then
    echo "[→] Creating .env file with default values..."
    cat > .env << 'EOF'
# Security Credentials (Set these in production)
DB_PASSWORD=your_database_password_here
API_KEY=your_api_key_here
SECRET_KEY=your_secret_key_here

# Configuration
API_BASE_URL=https://api.example.com
TEMP_DIR=./tmp/uploads
UPLOAD_DIR=./uploads
LOG_DIR=./logs
EOF
    echo "[✓] .env file created - Please configure credentials in .env before running"
else
    echo "[✓] .env file already exists"
fi

# Create tmp directory
mkdir -p tmp/uploads
chmod 755 tmp/uploads

echo ""
echo "=== Setup Complete ==="
echo ""
echo "Next steps:"
echo "1. Edit .env file and set your credentials:"
echo "   - DB_PASSWORD: Your database password"
echo "   - API_KEY: Your API key"
echo "   - SECRET_KEY: Your secret key"
echo ""
echo "2. Run tests with: ./run_test.sh"
echo "   or use: python auto_test.py"
echo ""
echo "Virtual environment is already activated."
echo "To deactivate: deactivate"
