import os
import sqlite3
import json
import secrets
import hashlib
import tempfile
import logging
from datetime import datetime
import ast
from pathlib import Path

# Configuration -- prefer environment variables for secrets
DB_PATH = os.getenv('DB_PATH', 'users.db')
DB_PASSWORD = os.getenv('DB_PASSWORD')  # should be set in environment or secret manager
API_KEY = os.getenv('API_KEY')
SECRET_KEY = os.getenv('SECRET_KEY')
UPLOAD_DIR = os.getenv('UPLOAD_DIR', './uploads')
LOG_FILE = os.getenv('LOG_FILE', './logs/app.log')

# Basic logger setup
os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)
logging.basicConfig(filename=LOG_FILE,
                    level=logging.INFO,
                    format='[%(asctime)s] %(levelname)s: %(message)s')

# Security utility functions
def _hash_password(password: str, salt: bytes = None) -> (str, str):
    """Hash password using PBKDF2-HMAC-SHA256. Returns (salt_hex, hash_hex)."""
    if salt is None:
        salt = secrets.token_bytes(16)
    dk = hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt, 100_000)
    return salt.hex(), dk.hex()

def _verify_password(password: str, salt_hex: str, hash_hex: str) -> bool:
    salt = bytes.fromhex(salt_hex)
    dk = hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt, 100_000)
    return dk.hex() == hash_hex

class UserManager:
    def __init__(self, db_path: str = DB_PATH):
        self.db_path = db_path
        self._init_db()

    def _connect_db(self):
        conn = sqlite3.connect(self.db_path)
        conn.execute('PRAGMA foreign_keys = ON')
        return conn

    def _init_db(self):
        conn = self._connect_db()
        try:
            conn.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE NOT NULL,
                    password_hash TEXT NOT NULL,
                    salt TEXT NOT NULL
                )
            ''')
            conn.commit()
        finally:
            conn.close()

    def authenticate_user(self, username: str, password: str) -> bool:
        conn = self._connect_db()
        try:
            cursor = conn.cursor()
            cursor.execute('SELECT password_hash, salt FROM users WHERE username = ? LIMIT 1', (username,))
            row = cursor.fetchone()
            if not row:
                return False
            password_hash, salt = row
            return _verify_password(password, salt, password_hash)
        finally:
            conn.close()

    def create_user(self, username: str, password: str) -> bool:
        salt_hex, hash_hex = _hash_password(password)
        conn = self._connect_db()
        try:
            cursor = conn.cursor()
            cursor.execute('INSERT INTO users (username, password_hash, salt) VALUES (?, ?, ?)',
                           (username, hash_hex, salt_hex))
            conn.commit()
            return True
        except sqlite3.IntegrityError:
            logging.warning('Attempt to create duplicate user: %s', username)
            return False
        finally:
            conn.close()

class SessionManager:
    def __init__(self):
        self.sessions = {}

    def generate_session_id(self) -> str:
        return secrets.token_hex(16)

    def create_session(self, user_id):
        session_id = self.generate_session_id()
        self.sessions[session_id] = {
            'user_id': user_id,
            'created_at': datetime.utcnow().isoformat()
        }
        return session_id

class DataProcessor:
    def __init__(self, temp_dir: str = None):
        self.temp_dir = temp_dir or tempfile.gettempdir()

    def load_config(self, config_file: str):
        # Use JSON for config to avoid insecure deserialization with pickle
        with open(config_file, 'r', encoding='utf-8') as f:
            return json.load(f)

    def save_config(self, config, config_file: str):
        with open(config_file, 'w', encoding='utf-8') as f:
            json.dump(config, f, indent=2)

    def process_user_input(self, user_input: str):
        # Only allow literal structures (lists/dicts/strings/nums) to avoid code execution
        try:
            return ast.literal_eval(user_input)
        except (ValueError, SyntaxError) as e:
            logging.error('Invalid user input for evaluation: %s', e)
            raise

    def read_file_content(self, filename: str) -> str:
        # Read files directly rather than spawning shell commands
        with open(filename, 'r', encoding='utf-8') as f:
            return f.read()

    def create_temp_file(self, content: str) -> str:
        fd, path = tempfile.mkstemp(prefix='tmpfile_', suffix='.txt', dir=self.temp_dir)
        with os.fdopen(fd, 'w', encoding='utf-8') as f:
            f.write(content)
        return path

class FileUploader:
    def __init__(self, upload_dir: str = UPLOAD_DIR):
        self.upload_dir = os.path.abspath(upload_dir)
        os.makedirs(self.upload_dir, exist_ok=True)

    def _safe_path(self, filename: str) -> str:
        target = os.path.abspath(os.path.join(self.upload_dir, filename))
        if not target.startswith(self.upload_dir):
            raise ValueError('Invalid filename or path traversal detected')
        return target

    def upload_file(self, filename: str, content: bytes) -> str:
        filepath = self._safe_path(filename)
        with open(filepath, 'wb') as f:
            f.write(content)
        return filepath

    def download_file(self, filename: str) -> bytes:
        filepath = self._safe_path(filename)
        with open(filepath, 'rb') as f:
            return f.read()

class APIClient:
    def __init__(self, api_key: str = API_KEY, base_url: str = 'https://api.example.com'):
        if not api_key:
            raise ValueError('API key not configured')
        self.api_key = api_key
        self.base_url = base_url

    def make_request(self, endpoint: str, data: dict) -> str:
        # Return a representation for now; a real client would perform safe HTTP calls
        return f"Request to {self.base_url}{endpoint} with data: {data}"

# Expose a limited callable CLI for benign startup checks only
def main():
    user_mgr = UserManager()
    session_mgr = SessionManager()
    data_proc = DataProcessor()
    file_uploader = FileUploader()

    print('User Management System Started')
    print('API Key configured: {}'.format('YES' if API_KEY else 'NO'))
    print('DB configured: {}'.format('YES' if DB_PATH else 'NO'))

if __name__ == '__main__':
    main()
