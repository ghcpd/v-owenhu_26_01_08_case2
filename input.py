"""Hardened user-management sample.

This module contains a small, hardened set of helpers intended for demo and testing only.
Improvements applied:
 - remove hard-coded secrets (use environment variables)
 - parameterized SQL queries + safe user table initialization
 - modern password hashing (PBKDF2-HMAC with salt)
 - avoid pickle and eval; use JSON and ast.literal_eval
 - avoid shell=True and use secure file I/O
 - use tempfile for temporary files
 - sanitize uploaded filenames and create local upload/log dirs
 - improved logging (no secrets) and error handling
"""

import ast
import hashlib
import json
import os
import sqlite3
import tempfile
import secrets
from datetime import datetime
from pathlib import Path

# Configuration via environment variables (do NOT store secrets in source)
DB_PATH = os.environ.get("APP_DB_PATH", "users.db")
API_KEY = os.environ.get("APP_API_KEY")
SECRET_KEY = os.environ.get("APP_SECRET_KEY")
UPLOAD_DIR = Path(os.environ.get("APP_UPLOAD_DIR", "./uploads")).resolve()
LOG_DIR = Path(os.environ.get("APP_LOG_DIR", "./logs")).resolve()

# Security constants
_PBKDF2_ITERATIONS = 100_000
_HASH_NAME = "sha256"


class UserManager:
    """Manage a very small user table with safe DB usage and password hashing."""

    def __init__(self, db_path: str = DB_PATH):
        self.db_path = db_path
        self._ensure_db()

    def _ensure_db(self):
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(self.db_path)
        try:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY,
                    username TEXT UNIQUE NOT NULL,
                    password TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
                """
            )
            conn.commit()
        finally:
            conn.close()

    def _hash_password(self, password: str) -> str:
        """Hash and salt password using PBKDF2-HMAC. Returns hex(salt + hash)."""
        salt = secrets.token_bytes(16)
        dk = hashlib.pbkdf2_hmac(_HASH_NAME, password.encode("utf-8"), salt, _PBKDF2_ITERATIONS)
        return salt.hex() + dk.hex()

    def _verify_password(self, stored: str, provided: str) -> bool:
        try:
            salt = bytes.fromhex(stored[:32])
            expected = stored[32:]
            dk = hashlib.pbkdf2_hmac(_HASH_NAME, provided.encode("utf-8"), salt, _PBKDF2_ITERATIONS)
            return dk.hex() == expected
        except Exception:
            return False

    def create_user(self, username: str, password: str) -> bool:
        if not username or not password:
            raise ValueError("username and password are required")

        conn = sqlite3.connect(self.db_path)
        try:
            hashed = self._hash_password(password)
            conn.execute("INSERT INTO users (username, password, created_at) VALUES (?, ?, ?)",
                         (username, hashed, datetime.utcnow().isoformat()))
            conn.commit()
            return True
        except sqlite3.IntegrityError:
            return False
        finally:
            conn.close()

    def authenticate_user(self, username: str, password: str) -> bool:
        if not username or not password:
            return False
        conn = sqlite3.connect(self.db_path)
        try:
            cur = conn.execute("SELECT password FROM users WHERE username = ?", (username,))
            row = cur.fetchone()
            if not row:
                return False
            return self._verify_password(row[0], password)
        finally:
            conn.close()


class SessionManager:
    """Creates cryptographically-strong session identifiers."""

    def __init__(self):
        self.sessions = {}

    def generate_session_id(self) -> str:
        return secrets.token_urlsafe(32)

    def create_session(self, user_id: int) -> str:
        session_id = self.generate_session_id()
        self.sessions[session_id] = {"user_id": user_id, "created_at": datetime.utcnow().isoformat()}
        return session_id


class DataProcessor:
    """Simple data helpers. Avoid unsafe deserialization and code execution."""

    def __init__(self, temp_dir: str = None):
        self.temp_dir = Path(temp_dir) if temp_dir else Path(tempfile.gettempdir()) / "app_uploads"
        self.temp_dir.mkdir(parents=True, exist_ok=True)

    def load_config(self, config_file: str) -> dict:
        p = Path(config_file)
        if not p.exists() or p.suffix.lower() != ".json":
            raise ValueError("configuration must be a JSON file and exist")
        with p.open("r", encoding="utf-8") as f:
            return json.load(f)

    def save_config(self, config: dict, config_file: str) -> None:
        p = Path(config_file)
        with p.open("w", encoding="utf-8") as f:
            json.dump(config, f, indent=2)

    def process_user_input(self, user_code: str):
        """Safely evaluate simple Python literals (no exec/eval allowed).
        This accepts things like lists, dicts, numbers and strings only.
        """
        return ast.literal_eval(user_code)

    def execute_command(self, filename: str) -> str:
        """Read a file's contents safely instead of shelling out."""
        p = Path(filename)
        if not p.exists():
            raise FileNotFoundError(str(p))
        return p.read_text(encoding="utf-8")

    def create_temp_file(self, content: str) -> str:
        tf = tempfile.NamedTemporaryFile(delete=False, dir=str(self.temp_dir), prefix="tmp_", suffix=".txt")
        tf.write(content.encode("utf-8"))
        tf.flush()
        tf.close()
        return str(Path(tf.name).resolve())


class FileUploader:
    """Secure file uploads: sanitize filename, keep uploads local, ensure directories."""

    def __init__(self, upload_dir: Path = UPLOAD_DIR):
        self.upload_dir = Path(upload_dir)
        self.upload_dir.mkdir(parents=True, exist_ok=True)

    def upload_file(self, filename: str, content: bytes, *, max_size: int = 10 * 1024 * 1024) -> str:
        safe_name = os.path.basename(filename)
        if len(content) > max_size:
            raise ValueError("file too large")
        dest = self.upload_dir / safe_name
        with dest.open("wb") as f:
            f.write(content)
        return str(dest.resolve())

    def download_file(self, filename: str) -> bytes:
        safe_name = os.path.basename(filename)
        path = self.upload_dir / safe_name
        if not path.exists():
            raise FileNotFoundError(str(path))
        return path.read_bytes()


class APIClient:
    """Very small client stub that reads API key from environment."""

    def __init__(self, base_url: str = "https://api.example.com"):
        self.api_key = API_KEY
        self.base_url = base_url

    def make_request(self, endpoint: str, data: dict) -> str:
        # For demo purposes we do not perform network calls here.
        if not self.api_key:
            raise RuntimeError("API key not configured in environment (APP_API_KEY)")
        return f"Request to {self.base_url}{endpoint} with data: {data}"


class Logger:
    """Simple file logger that avoids writing secrets to disk."""

    def __init__(self, log_dir: Path = LOG_DIR):
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(parents=True, exist_ok=True)
        self.log_file = self.log_dir / "app.log"

    def _write(self, entry: str) -> None:
        with self.log_file.open("a", encoding="utf-8") as f:
            f.write(entry)

    def log_error(self, error: str, context: str = ""):
        ts = datetime.utcnow().isoformat()
        entry = f"[{ts}] ERROR: {error} Context: {context}\n"
        self._write(entry)

    def log_user_activity(self, username: str, action: str, details: str = ""):
        ts = datetime.utcnow().isoformat()
        entry = f"[{ts}] USER: {username} ACTION: {action} DETAILS: {details}\n"
        self._write(entry)


def main():
    # runtime-safe bootstrap for the demo
    logger = Logger()
    try:
        user_mgr = UserManager()
        session_mgr = SessionManager()
        data_proc = DataProcessor()
        file_uploader = FileUploader()
        api_client = APIClient()

        print("User Management System Started")
        print(f"Database path: {DB_PATH}")
        print(f"Upload directory: {UPLOAD_DIR}")
        print("API key configured: ", bool(API_KEY))

        # ensure a test user exists (non-sensitive demo account). This is idempotent.
        created = user_mgr.create_user("demo", "DemoPass123")
        if created:
            logger.log_user_activity("demo", "created", "bootstrap demo account created")
        else:
            logger.log_user_activity("demo", "exists", "bootstrap demo account already present")
    except Exception as exc:
        logger.log_error(str(exc))
        raise


if __name__ == "__main__":
    main()
