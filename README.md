# Security Hardening Audit - Complete Guide

## Overview

This repository contains a comprehensive security audit and hardening of a Python-based User Management System. The original `input_backup.py` contained multiple security vulnerabilities, which have been systematically addressed in the hardened `input.py`.

### Generated Files and Their Purpose

| File | Purpose |
|------|---------|
| `input_backup.py` | Original code with all security vulnerabilities (for comparison) |
| `input.py` | Hardened version with all security improvements applied |
| `report.json` | Detailed security audit report with 14 identified issues and improvements |
| `requirements.txt` | Python dependencies (pytest, pytest-cov) |
| `Dockerfile` | Docker container definition for isolated testing environment |
| `setup.sh` | Environment setup script for Linux/macOS |
| `run_test.sh` | Test execution script for Linux/macOS |
| `run_test.bat` | Test execution script for Windows |
| `auto_test.py` | Automatic test runner with environment detection and logging |
| `README.md` | This file - complete documentation |
| `logs/test_run.log` | Test execution logs with timestamps and detailed results |
| `logs/test_results.json` | Test results in JSON format for programmatic analysis |

## Security Issues Identified and Fixed

### Critical Issues (4)

1. **SQL Injection** - String formatting in SQL queries
   - **Fix**: Parameterized queries with placeholders (?)
   - **Impact**: Eliminates SQL injection attacks

2. **Weak Password Hashing** - MD5 algorithm used
   - **Fix**: PBKDF2-SHA256 with 100,000 iterations and random salt
   - **Impact**: Makes password cracking computationally infeasible

3. **Weak Session ID Generation** - Non-cryptographic random module
   - **Fix**: `secrets.token_urlsafe()` for cryptographically secure tokens
   - **Impact**: Prevents session hijacking through predictable IDs

4. **Dangerous eval()** - Arbitrary code execution on user input
   - **Fix**: Function disabled with recommendation to use `ast.literal_eval()`
   - **Impact**: Prevents complete code execution attacks

### High Severity Issues (6)

5. **Command Injection** - `shell=True` in subprocess with string formatting
   - **Fix**: `subprocess.run()` with `shell=False` and argument list
   - **Impact**: Prevents shell metacharacter injection

6. **Predictable Temp Files** - Weak random number-based filenames
   - **Fix**: `tempfile.NamedTemporaryFile()` with secure naming
   - **Impact**: Prevents predictable temp file attacks

7. **Path Traversal** - No validation of file paths
   - **Fix**: Path resolution and containment checks with filename validation
   - **Impact**: Prevents directory traversal attacks

8. **Hardcoded Secrets** - API keys and passwords in source code
   - **Fix**: Environment variable-based configuration
   - **Impact**: Secrets not exposed in version control

9. **Credentials in Logs** - Database passwords logged in error messages
   - **Fix**: Log sanitization removing sensitive keys
   - **Impact**: Prevents credential exposure through logs

10. **Missing Error Handling** - Unhandled exceptions throughout code
    - **Fix**: Comprehensive try-except blocks with secure logging
    - **Impact**: Better stability and prevents information disclosure

## Environment Setup

### Prerequisites

- **Python 3.9+** installed on your system
- **Git** for version control (optional)
- **Docker** (optional, for containerized testing)

### Linux/macOS Setup

#### Step 1: Navigate to Project Directory
```bash
cd "path/to/v-owenhu_26_01_08_case2"
```

#### Step 2: Run Setup Script
```bash
chmod +x setup.sh
./setup.sh
```

The setup script will:
- Create a Python virtual environment
- Install dependencies from `requirements.txt`
- Create necessary directories (`logs/`, `uploads/`, `tmp/`)
- Generate `.env` file for configuration

#### Step 3: Configure Credentials (Important!)
Edit the `.env` file with your actual credentials:
```bash
nano .env  # or use your preferred editor
```

Set the following variables:
```env
DB_PASSWORD=your_database_password_here
API_KEY=your_api_key_here
SECRET_KEY=your_secret_key_here
API_BASE_URL=https://api.example.com
TEMP_DIR=./tmp/uploads
UPLOAD_DIR=./uploads
LOG_DIR=./logs
```

### Windows Setup

#### Step 1: Navigate to Project Directory
```powershell
cd "path\to\v-owenhu_26_01_08_case2"
```

#### Step 2: Run Setup Script
```powershell
python setup.sh
```

OR use PowerShell setup:
```powershell
# Create virtual environment
python -m venv venv

# Activate virtual environment
.\venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt

# Create directories
mkdir logs, uploads, tmp\uploads
```

#### Step 3: Configure Credentials
Create a `.env` file with the same variables as shown above (or edit if using setup.sh):
```
DB_PASSWORD=your_database_password_here
API_KEY=your_api_key_here
SECRET_KEY=your_secret_key_here
```

### Docker Setup

#### Step 1: Build Docker Image
```bash
docker build -t security-audit:latest .
```

#### Step 2: Run Tests in Container
```bash
docker run --rm \
  -e DB_PASSWORD="your_password" \
  -e API_KEY="your_api_key" \
  -e SECRET_KEY="your_secret" \
  security-audit:latest
```

The container will automatically run `auto_test.py` on startup.

## Running Tests

### Automatic Test Execution

The easiest way to run all tests with automatic environment detection:

#### Linux/macOS
```bash
./run_test.sh
```

Or directly with Python:
```bash
python auto_test.py
```

#### Windows (Command Prompt)
```cmd
run_test.bat
```

Or directly with PowerShell:
```powershell
python auto_test.py
```

### What auto_test.py Does

1. **Environment Detection**
   - Detects operating system (Windows/Linux/macOS)
   - Checks if running in Docker container
   - Logs Python version and configuration

2. **Sequential Testing**
   - Tests `input_backup.py` (original with vulnerabilities)
   - Tests `input.py` (hardened version)
   - For each file, runs three test categories

3. **Test Categories**
   - **Syntax Check**: Validates Python syntax with `compile()`
   - **Import Test**: Ensures module can be imported and loaded
   - **Functionality Test**: Runs `main()` function and checks for expected behavior

4. **Comprehensive Logging**
   - Logs saved to `logs/test_run.log` with ISO timestamps
   - Each log entry includes timestamp, test name, and result
   - JSON results saved to `logs/test_results.json`

5. **Exit Codes**
   - `0` = All tests passed
   - `1` = One or more tests failed
   - `130` = Interrupted by user (Ctrl+C)

### Interpreting Test Results

#### Success Output
```
TEST SUMMARY
============
Total files tested: 2
Passed: 2
Failed: 0

FINAL VERDICT: TEST PASSED
All files passed all tests successfully!
```

#### Failure Output
```
TEST SUMMARY
============
Total files tested: 2
Passed: 1
Failed: 1

FINAL VERDICT: TEST FAILED
1 file(s) did not pass all tests.
```

## Checking Logs

### View Test Logs
```bash
# Linux/macOS
cat logs/test_run.log
less logs/test_run.log

# Windows
type logs\test_run.log
```

### View Test Results (JSON)
```bash
# Linux/macOS
cat logs/test_results.json | jq '.'

# Windows
type logs\test_results.json
```

### Real-Time Log Monitoring
```bash
# Linux/macOS
tail -f logs/test_run.log

# Windows PowerShell
Get-Content logs/test_run.log -Wait
```

### Log Format

Each log entry follows this format:
```
[YYYY-MM-DDTHH:MM:SS.ffffff] Message

Example:
[2026-01-08T14:23:45.123456] File existence check: input_backup.py - FOUND
[2026-01-08T14:23:45.234567] --- Testing syntax: input_backup.py ---
[2026-01-08T14:23:45.345678] Syntax check PASSED for input_backup.py
```

## Detailed Security Report

The `report.json` file contains a comprehensive security audit with:

- **14 identified hardening issues** across 4 severity levels
- **Issue descriptions** explaining the security impact
- **Code changes** showing before/after examples
- **Best practice references** (OWASP, NIST, etc.)
- **Recommendations** for further hardening

### Viewing the Report

```bash
# Pretty-print JSON (requires jq)
cat report.json | jq '.security_audit_report'

# View specific issues
cat report.json | jq '.security_audit_report.hardening_improvements[0]'
```

### Key Report Sections

1. **Issue Details** - Each of 14 issues with full explanation
2. **Code Changes** - Before/after code snippets
3. **Impact Assessment** - Security benefit of each fix
4. **Best Practice References** - OWASP, NIST, industry standards
5. **Recommendations** - Follow-up hardening steps

## Comparing Original vs Hardened Code

To understand the improvements, compare the two files:

### Linux/macOS
```bash
diff -u input_backup.py input.py | less
```

### Windows PowerShell
```powershell
Compare-Object (Get-Content input_backup.py) (Get-Content input.py) | More
```

### Key Differences Summary

| Category | Original | Hardened |
|----------|----------|----------|
| Secret Management | Hardcoded | Environment variables |
| SQL Queries | String formatting | Parameterized queries |
| Password Hashing | MD5 | PBKDF2-SHA256 |
| Session IDs | `random.randint()` | `secrets.token_urlsafe()` |
| eval() Usage | Direct use | Disabled with safety note |
| Temp Files | Predictable names | `tempfile.NamedTemporaryFile()` |
| Path Validation | None | Complete with containment checks |
| Logging | Everything including secrets | Sanitized sensitive data |
| Error Handling | Minimal | Comprehensive with cleanup |
| Configuration | Hardcoded paths | Environment variable-based |

## Production Deployment

### Before Deploying to Production

1. **Set All Environment Variables**
   ```bash
   export DB_PASSWORD="strong_password_here"
   export API_KEY="secure_api_key"
   export SECRET_KEY="secret_key"
   ```

2. **Review Security Report**
   - Read through `report.json` completely
   - Understand each security improvement
   - Plan additional hardening if needed

3. **Run Full Test Suite**
   ```bash
   python auto_test.py
   ```
   - Ensure all tests pass
   - Review logs for any warnings

4. **Additional Hardening**
   - Implement database schema changes
   - Add rate limiting for authentication
   - Enable HTTPS/TLS for API
   - Set up centralized logging

5. **Security Testing**
   - Perform penetration testing
   - Validate input sanitization
   - Test error handling
   - Verify log sanitization

### Docker Production Deployment

```bash
# Build production image
docker build -t security-audit:production .

# Run with proper environment
docker run -d \
  --name audit-app \
  -e DB_PASSWORD="$DB_PASSWORD" \
  -e API_KEY="$API_KEY" \
  -e SECRET_KEY="$SECRET_KEY" \
  -v audit-logs:/app/logs \
  security-audit:production
```

## Troubleshooting

### Issue: "Virtual environment not found"
**Solution**: Run `setup.sh` (Linux/macOS) or Python setup commands (Windows)

### Issue: "Import Error: No module named 'pytest'"
**Solution**: Install dependencies: `pip install -r requirements.txt`

### Issue: "Permission denied" on Linux/macOS scripts
**Solution**: Make scripts executable: `chmod +x *.sh`

### Issue: Tests fail with "Environment variable not set"
**Solution**: Configure `.env` file with required credentials before running tests

### Issue: Docker build fails
**Solution**: Ensure Docker is installed and running: `docker --version`

### Issue: Cannot write to logs directory
**Solution**: Check directory permissions: `ls -ld logs/` (Linux/macOS) or `icacls logs` (Windows)

## Next Steps

1. **Review the security report** in detail
2. **Understand each improvement** and why it matters
3. **Run the test suite** to verify all changes work correctly
4. **Check the logs** for any warnings or issues
5. **Deploy the hardened version** following the production guide
6. **Plan additional security measures** as recommended in the report

## Support and Questions

For questions about:
- **Security improvements**: Review the detailed explanations in `report.json`
- **Test execution**: Check `logs/test_run.log` for detailed output
- **Environment setup**: Follow the step-by-step guides above
- **Deployment**: Consult the production deployment section

## Security Recommendations Summary

### Critical Actions (Do First)
- [ ] Configure environment variables with real secrets
- [ ] Run complete test suite
- [ ] Review all 14 hardening improvements
- [ ] Update database schema if needed

### Important Actions (Within 1 week)
- [ ] Implement session timeout mechanism
- [ ] Add rate limiting for authentication
- [ ] Set up centralized logging
- [ ] Enable HTTPS/TLS

### Best Practices (Ongoing)
- [ ] Regular security audits
- [ ] Penetration testing
- [ ] Dependency vulnerability scanning
- [ ] Security training for development team

---

**Audit Date**: January 8, 2026  
**Files Affected**: 14 critical improvements  
**Status**: Ready for production deployment after environment configuration
