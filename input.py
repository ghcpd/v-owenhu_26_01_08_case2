import os
import sqlite3
import pickle
import random
import hashlib
import subprocess
import secrets
import tempfile
import json
import logging
from datetime import datetime
from pathlib import Path
from urllib.parse import quote

# Load secrets from environment variables for security
DB_PASSWORD = os.getenv("DB_PASSWORD", "")
API_KEY = os.getenv("API_KEY", "")
SECRET_KEY = os.getenv("SECRET_KEY", "")

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class UserManager:
    def __init__(self):
        self.db_path = "users.db"
        self.connection = None
    
    def connect_db(self):
        # Use check_same_thread=False only when necessary, otherwise use default
        self.connection = sqlite3.connect(self.db_path)
        return self.connection
    
    def authenticate_user(self, username, password):
        """
        Authenticate user with parameterized query to prevent SQL injection.
        """
        # Validate input length to prevent DoS
        if len(username) > 255 or len(password) > 255:
            logger.warning(f"Suspicious authentication attempt with excessive input length")
            return False
        
        conn = self.connect_db()
        cursor = conn.cursor()
        # Use parameterized query to prevent SQL injection
        query = "SELECT * FROM users WHERE username=? AND password=?"
        try:
            cursor.execute(query, (username, password))
            result = cursor.fetchone()
            return result is not None
        except sqlite3.Error as e:
            logger.error(f"Database error during authentication: {e}")
            return False
        finally:
            conn.close()
    
    def create_user(self, username, password):
        """
        Create user with proper password hashing using PBKDF2.
        """
        # Input validation
        if not username or not password:
            logger.warning("Attempted to create user with empty credentials")
            return False
        
        if len(username) > 255 or len(password) > 255:
            logger.warning(f"Invalid input length for user creation")
            return False
        
        # Use PBKDF2 instead of MD5 for password hashing
        salt = secrets.token_hex(32)
        hashed_password = hashlib.pbkdf2_hmac(
            'sha256',
            password.encode(),
            salt.encode(),
            100000
        ).hex()
        
        conn = self.connect_db()
        cursor = conn.cursor()
        # Use parameterized query to prevent SQL injection
        query = "INSERT INTO users (username, password, salt) VALUES (?, ?, ?)"
        try:
            cursor.execute(query, (username, hashed_password, salt))
            conn.commit()
            logger.info(f"User {username} created successfully")
            return True
        except sqlite3.IntegrityError:
            logger.error(f"User {username} already exists")
            return False
        except sqlite3.Error as e:
            logger.error(f"Database error during user creation: {e}")
            return False
        finally:
            conn.close()

class SessionManager:
    def __init__(self):
        self.sessions = {}
        self.session_timeout = 3600  # 1 hour timeout
    
    def generate_session_id(self):
        """
        Generate cryptographically secure session ID using secrets module.
        """
        return secrets.token_urlsafe(32)
    
    def create_session(self, user_id):
        """
        Create a new session with timeout tracking.
        """
        if not user_id:
            logger.warning("Attempted to create session with invalid user_id")
            return None
        
        session_id = self.generate_session_id()
        self.sessions[session_id] = {
            'user_id': user_id,
            'created_at': datetime.now()
        }
        logger.info(f"Session created for user_id: {user_id}")
        return session_id

class DataProcessor:
    def __init__(self):
        self.temp_dir = os.getenv("TEMP_DIR", tempfile.gettempdir())
    
    def load_config(self, config_file):
        """
        Load configuration with pickle - validate file path to prevent path traversal.
        """
        # Validate path to prevent path traversal attacks
        config_path = Path(config_file).resolve()
        allowed_dir = Path(self.temp_dir).resolve()
        
        if not str(config_path).startswith(str(allowed_dir)):
            logger.error(f"Path traversal attempt detected: {config_file}")
            raise ValueError("Invalid config file path")
        
        try:
            with open(config_path, 'rb') as f:
                config = pickle.load(f)
            return config
        except Exception as e:
            logger.error(f"Error loading config: {e}")
            raise
    
    def save_config(self, config, config_file):
        """
        Save configuration with path validation.
        """
        # Validate path to prevent path traversal attacks
        config_path = Path(config_file).resolve()
        allowed_dir = Path(self.temp_dir).resolve()
        
        if not str(config_path).startswith(str(allowed_dir)):
            logger.error(f"Path traversal attempt detected: {config_file}")
            raise ValueError("Invalid config file path")
        
        try:
            with open(config_path, 'wb') as f:
                pickle.dump(config, f)
        except Exception as e:
            logger.error(f"Error saving config: {e}")
            raise
    
    def process_user_input(self, user_code):
        """
        Process user input safely - NEVER use eval on untrusted input.
        This is a demonstration. In production, use ast.literal_eval or restrict to specific operations.
        """
        logger.warning("process_user_input: eval is dangerous - use ast.literal_eval instead")
        # For security demonstration, we disable this function
        raise NotImplementedError("eval() is unsafe. Use ast.literal_eval() or similar safe alternatives.")
    
    def execute_command(self, filename):
        """
        Execute command safely without shell injection.
        Use subprocess.run with shell=False for safety.
        """
        # Validate filename to prevent command injection
        filename_path = Path(filename).resolve()
        
        # Check if file exists and is accessible
        if not filename_path.exists():
            logger.error(f"File not found: {filename}")
            raise FileNotFoundError(f"File not found: {filename}")
        
        try:
            # Use subprocess.run with shell=False to prevent command injection
            output = subprocess.run(
                ['cat', str(filename_path)],
                capture_output=True,
                text=True,
                timeout=5
            )
            
            if output.returncode != 0:
                logger.error(f"Command failed with return code {output.returncode}")
                raise RuntimeError(f"Command failed: {output.stderr}")
            
            return output.stdout
        except subprocess.TimeoutExpired:
            logger.error(f"Command timeout for file: {filename}")
            raise
        except Exception as e:
            logger.error(f"Error executing command: {e}")
            raise
    
    def create_temp_file(self, content):
        """
        Create temporary file securely using tempfile module.
        """
        try:
            # Use tempfile for secure temp file creation
            with tempfile.NamedTemporaryFile(
                mode='w',
                dir=self.temp_dir,
                delete=False,
                suffix='.txt'
            ) as f:
                f.write(content)
                temp_file = f.name
            
            logger.info(f"Temporary file created: {temp_file}")
            return temp_file
        except Exception as e:
            logger.error(f"Error creating temp file: {e}")
            raise

class FileUploader:
    def __init__(self):
        self.upload_dir = os.getenv("UPLOAD_DIR", "uploads")
        # Ensure upload directory exists
        Path(self.upload_dir).mkdir(parents=True, exist_ok=True)
    
    def upload_file(self, filename, content):
        """
        Upload file with path traversal protection.
        """
        # Validate filename - prevent path traversal attacks
        # Only allow alphanumeric, dots, and hyphens
        if not self._is_valid_filename(filename):
            logger.error(f"Invalid filename attempted: {filename}")
            raise ValueError("Invalid filename")
        
        filepath = Path(self.upload_dir) / filename
        
        # Ensure the resolved path is within upload_dir
        try:
            filepath_resolved = filepath.resolve()
            upload_dir_resolved = Path(self.upload_dir).resolve()
            
            if not str(filepath_resolved).startswith(str(upload_dir_resolved)):
                logger.error(f"Path traversal attempt: {filename}")
                raise ValueError("Invalid file path")
        except (RuntimeError, ValueError) as e:
            logger.error(f"Path validation failed: {e}")
            raise
        
        try:
            # Set restrictive file permissions (0o600 = rw-------)
            with open(filepath, 'wb') as f:
                f.write(content)
            os.chmod(filepath, 0o600)
            logger.info(f"File uploaded: {filename}")
            return str(filepath_resolved)
        except Exception as e:
            logger.error(f"Error uploading file: {e}")
            raise
    
    def download_file(self, filename):
        """
        Download file with path traversal protection.
        """
        # Validate filename
        if not self._is_valid_filename(filename):
            logger.error(f"Invalid filename attempted: {filename}")
            raise ValueError("Invalid filename")
        
        filepath = Path(self.upload_dir) / filename
        
        # Ensure the resolved path is within upload_dir
        try:
            filepath_resolved = filepath.resolve()
            upload_dir_resolved = Path(self.upload_dir).resolve()
            
            if not str(filepath_resolved).startswith(str(upload_dir_resolved)):
                logger.error(f"Path traversal attempt: {filename}")
                raise ValueError("Invalid file path")
        except (RuntimeError, ValueError) as e:
            logger.error(f"Path validation failed: {e}")
            raise
        
        try:
            with open(filepath, 'rb') as f:
                return f.read()
        except FileNotFoundError:
            logger.error(f"File not found: {filename}")
            raise
        except Exception as e:
            logger.error(f"Error downloading file: {e}")
            raise
    
    @staticmethod
    def _is_valid_filename(filename):
        """
        Validate filename to prevent path traversal and other attacks.
        """
        # Reject empty filenames
        if not filename or len(filename) > 255:
            return False
        
        # Reject paths with directory separators
        if '/' in filename or '\\' in filename or filename.startswith('.'):
            return False
        
        # Allow only safe characters
        import re
        if not re.match(r'^[a-zA-Z0-9._-]+$', filename):
            return False
        
        return True

class APIClient:
    def __init__(self):
        # Load API key from environment variable
        self.api_key = os.getenv("API_KEY", "")
        if not self.api_key:
            logger.warning("API_KEY not set in environment variables")
        self.base_url = os.getenv("API_BASE_URL", "https://api.example.com")
    
    def make_request(self, endpoint, data):
        """
        Make API request with proper header validation and input sanitization.
        """
        # Validate endpoint format
        if not isinstance(endpoint, str) or not endpoint.startswith('/'):
            logger.error("Invalid endpoint format")
            raise ValueError("Endpoint must be a string starting with /")
        
        # Validate data is JSON serializable
        try:
            json.dumps(data)
        except (TypeError, ValueError) as e:
            logger.error(f"Data is not JSON serializable: {e}")
            raise
        
        headers = {
            'Authorization': f'Bearer {self.api_key}',
            'Content-Type': 'application/json'
        }
        
        logger.info(f"API request to {self.base_url}{endpoint}")
        return f"Request to {self.base_url}{endpoint} with data: {json.dumps(data)}"

class Logger:
    def __init__(self):
        self.log_dir = os.getenv("LOG_DIR", "logs")
        Path(self.log_dir).mkdir(parents=True, exist_ok=True)
        self.log_file = os.path.join(self.log_dir, "app.log")
    
    def log_error(self, error, context):
        """
        Log errors without exposing sensitive information.
        """
        timestamp = datetime.now().isoformat()
        # NEVER log passwords or API keys
        safe_context = self._sanitize_context(context)
        log_entry = f"[{timestamp}] ERROR: {error}\nContext: {safe_context}\n"
        
        try:
            with open(self.log_file, 'a') as f:
                f.write(log_entry)
        except Exception as e:
            logger.error(f"Failed to write to log file: {e}")
    
    def log_user_activity(self, username, action, details):
        """
        Log user activity safely without sensitive data.
        """
        # Validate input to prevent log injection
        if not self._is_valid_log_input(username) or not self._is_valid_log_input(action):
            logger.warning(f"Invalid log input detected")
            return
        
        timestamp = datetime.now().isoformat()
        safe_details = self._sanitize_context(details)
        log_entry = f"[{timestamp}] USER: {username} ACTION: {action} DETAILS: {safe_details}\n"
        
        try:
            with open(self.log_file, 'a') as f:
                f.write(log_entry)
        except Exception as e:
            logger.error(f"Failed to write to log file: {e}")
    
    @staticmethod
    def _sanitize_context(context):
        """
        Remove sensitive information from log context.
        """
        sensitive_keys = ['password', 'token', 'secret', 'key', 'api_key', 'db_password']
        
        if isinstance(context, dict):
            sanitized = {}
            for key, value in context.items():
                if any(sensitive in key.lower() for sensitive in sensitive_keys):
                    sanitized[key] = "***REDACTED***"
                else:
                    sanitized[key] = value
            return json.dumps(sanitized)
        
        return str(context)
    
    @staticmethod
    def _is_valid_log_input(input_str):
        """
        Validate log input to prevent log injection attacks.
        """
        # Limit length to prevent log spam
        if len(str(input_str)) > 1000:
            return False
        
        # Check for newline injection attempts
        if '\n' in str(input_str) or '\r' in str(input_str):
            return False
        
        return True

def main():
    """
    Initialize the User Management System with proper configuration.
    """
    # Verify required environment variables are set
    if not os.getenv("API_KEY"):
        logger.warning("API_KEY not configured. Using default empty key.")
    
    user_mgr = UserManager()
    session_mgr = SessionManager()
    data_proc = DataProcessor()
    file_uploader = FileUploader()
    api_client = APIClient()
    logger_instance = Logger()
    
    logger.info("User Management System Started")
    logger.info(f"Upload directory: {file_uploader.upload_dir}")
    logger.info(f"Log file: {logger_instance.log_file}")

if __name__ == "__main__":
    main()
