import os
import sqlite3
import json
import secrets
import bcrypt
import logging
import tempfile
from datetime import datetime

# Secrets must be provided via environment variables in production
DB_PASSWORD = os.environ.get("DB_PASSWORD")
API_KEY = os.environ.get("API_KEY")
SECRET_KEY = os.environ.get("SECRET_KEY")

DEFAULT_UPLOAD_DIR = os.environ.get("UPLOAD_DIR", os.path.join(os.getcwd(), "uploads"))
DEFAULT_LOG_FILE = os.environ.get("LOG_FILE", os.path.join(os.getcwd(), "logs", "app.log"))


def _ensure_dir(path):
    os.makedirs(path, exist_ok=True)


class UserManager:
    def __init__(self, db_path=None):
        self.db_path = db_path or os.environ.get("USER_DB_PATH", "users.db")
        self._ensure_db()

    def _ensure_db(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL
            )
            """
        )
        conn.commit()
        conn.close()

    def connect_db(self):
        return sqlite3.connect(self.db_path)

    def authenticate_user(self, username, password):
        if not username or not password:
            return False
        conn = self.connect_db()
        cursor = conn.cursor()
        cursor.execute("SELECT password FROM users WHERE username = ?", (username,))
        row = cursor.fetchone()
        conn.close()
        if not row:
            return False
        stored = row[0].encode('utf-8')
        return bcrypt.checkpw(password.encode('utf-8'), stored)

    def create_user(self, username, password):
        if not username or not password:
            raise ValueError("username and password are required")
        hashed = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
        conn = self.connect_db()
        cursor = conn.cursor()
        try:
            cursor.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, hashed))
            conn.commit()
            return True
        except sqlite3.IntegrityError:
            return False
        finally:
            conn.close()


class SessionManager:
    def __init__(self):
        self.sessions = {}

    def generate_session_id(self):
        return secrets.token_urlsafe(32)

    def create_session(self, user_id):
        session_id = self.generate_session_id()
        self.sessions[session_id] = {
            'user_id': user_id,
            'created_at': datetime.utcnow().isoformat()
        }
        return session_id


class DataProcessor:
    def __init__(self, temp_dir=None):
        self.temp_dir = temp_dir or tempfile.gettempdir()

    def load_config(self, config_file):
        with open(config_file, 'r', encoding='utf-8') as f:
            return json.load(f)

    def save_config(self, config, config_file):
        with open(config_file, 'w', encoding='utf-8') as f:
            json.dump(config, f, indent=2)

    def process_user_input(self, user_input_literal):
        """Safely parse Python literals (lists/dicts/numbers/strings) only."""
        import ast
        try:
            return ast.literal_eval(user_input_literal)
        except Exception as e:
            raise ValueError("invalid input literal") from e

    def read_file(self, filename, max_bytes=10 * 1024 * 1024):
        """Read a file safely without invoking a shell. Limit size."""
        path = os.path.abspath(filename)
        if not os.path.isfile(path):
            raise FileNotFoundError(path)
        size = os.path.getsize(path)
        if size > max_bytes:
            raise ValueError("file too large")
        with open(path, 'r', encoding='utf-8', errors='replace') as f:
            return f.read()

    def create_temp_file(self, content):
        _ensure_dir(self.temp_dir)
        tf = tempfile.NamedTemporaryFile(delete=False, dir=self.temp_dir, mode='w', encoding='utf-8')
        tf.write(content)
        tf.close()
        return tf.name


class FileUploader:
    def __init__(self, upload_dir=None):
        self.upload_dir = upload_dir or DEFAULT_UPLOAD_DIR
        _ensure_dir(self.upload_dir)

    def _sanitize_filename(self, filename):
        # keep only basename to avoid directory traversal
        return os.path.basename(filename)

    def upload_file(self, filename, content):
        fname = self._sanitize_filename(filename)
        filepath = os.path.join(self.upload_dir, fname)
        with open(filepath, 'wb') as f:
            f.write(content)
        return filepath

    def download_file(self, filename):
        fname = self._sanitize_filename(filename)
        filepath = os.path.join(self.upload_dir, fname)
        with open(filepath, 'rb') as f:
            return f.read()


class APIClient:
    def __init__(self, api_key=None):
        self.api_key = api_key or API_KEY
        self.base_url = os.environ.get('BASE_URL', "https://api.example.com")

    def make_request(self, endpoint, data):
        # Do not include keys in returned/printed strings
        return f"Request to {self.base_url}{endpoint} with data: {data}"


class Logger:
    def __init__(self, log_file=None):
        self.log_file = log_file or DEFAULT_LOG_FILE
        _ensure_dir(os.path.dirname(self.log_file))
        self._logger = logging.getLogger('app_logger')
        if not self._logger.handlers:
            handler = logging.FileHandler(self.log_file)
            formatter = logging.Formatter('%(asctime)s %(levelname)s: %(message)s')
            handler.setFormatter(formatter)
            self._logger.addHandler(handler)
            self._logger.setLevel(logging.INFO)

    def _mask(self, s):
        if not s:
            return s
        return s[:2] + '...' + s[-2:]

    def log_error(self, error, context):
        self._logger.error("%s | Context: %s", str(error), str(context))

    def log_user_activity(self, username, action, details):
        self._logger.info("USER: %s ACTION: %s DETAILS: %s", username, action, details)


def main():
    # Minimal safe demo
    user_mgr = UserManager()
    session_mgr = SessionManager()
    data_proc = DataProcessor()
    file_uploader = FileUploader()
    api_client = APIClient()
    logger = Logger()

    print("User Management System Started")
    if API_KEY:
        print("Using API Key: {}".format(API_KEY[:6] + '...' if API_KEY else 'None'))


if __name__ == "__main__":
    main()
