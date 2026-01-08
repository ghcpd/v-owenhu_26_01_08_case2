"""Hardened version of the original `input.py` with preventive security improvements.

Security improvements summary (high-level):
- No hard-coded secrets: read from environment with safe defaults and warnings
- Parameterized SQL + secure password hashing (PBKDF2-HMAC with per-user salt)
- No unsafe dynamic-code evaluation or unsafe deserialization on untrusted input
- No shell=True subprocess usage; file reads are path-validated
- Cryptographically secure session IDs (secrets.token_urlsafe)
- Secure temporary file handling via tempfile
- Input validation for file uploads (filename normalization + allow-list)
- Proper logging (python logging, no secrets written)
- Defensive error handling and explicit exceptions
- Cross-platform paths using pathlib
"""
from __future__ import annotations

import os
import sqlite3
import json
import secrets
import hashlib
import hmac
import tempfile
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Optional
import logging
from logging.handlers import RotatingFileHandler

# Configuration via environment (no secrets in source)
DB_PATH = Path(os.getenv("APP_DB_PATH", "./users.db")).resolve()
UPLOAD_DIR = Path(os.getenv("APP_UPLOAD_DIR", tempfile.gettempdir()))
LOG_FILE = Path(os.getenv("APP_LOG_FILE", tempfile.gettempdir())) / "app.log"
SESSION_TOKEN_BYTES = int(os.getenv("APP_SESSION_TOKEN_BYTES", "32"))

# Security parameters for PBKDF2
_PBKDF2_ALG = "sha256"
_PBKDF2_ITERATIONS = 100_000
_SALT_BYTES = 16
_HASHED_PW_LEN = 32

# Initialize safe logger
_logger = logging.getLogger("hardened_app")
if not _logger.handlers:
    _logger.setLevel(logging.INFO)
    handler = RotatingFileHandler(LOG_FILE, maxBytes=1_000_000, backupCount=3)
    formatter = logging.Formatter("%(asctime)s %(levelname)s: %(message)s")
    handler.setFormatter(formatter)
    _logger.addHandler(handler)


def _ensure_dirs() -> None:
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
    if not DB_PATH.parent.exists():
        DB_PATH.parent.mkdir(parents=True, exist_ok=True)


class UserManager:
    """User management with secure password storage and parameterized SQL."""

    def __init__(self, db_path: Optional[Path] = None):
        self.db_path = (db_path or DB_PATH)
        _ensure_dirs()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(str(self.db_path))
        conn.execute(
            "PRAGMA foreign_keys = ON;"
        )
        return conn

    @staticmethod
    def _hash_password(password: str, salt: Optional[bytes] = None) -> str:
        """Return salt and derived key encoded as hex: salt$dk"""
        if salt is None:
            salt = secrets.token_bytes(_SALT_BYTES)
        dk = hashlib.pbkdf2_hmac(_PBKDF2_ALG, password.encode("utf-8"), salt, _PBKDF2_ITERATIONS, dklen=_HASHED_PW_LEN)
        return f"{salt.hex()}${dk.hex()}"

    @staticmethod
    def _verify_password(stored: str, provided: str) -> bool:
        try:
            salt_hex, dk_hex = stored.split("$")
            salt = bytes.fromhex(salt_hex)
            expected = bytes.fromhex(dk_hex)
            derived = hashlib.pbkdf2_hmac(_PBKDF2_ALG, provided.encode("utf-8"), salt, _PBKDF2_ITERATIONS, dklen=len(expected))
            return hmac.compare_digest(derived, expected)
        except Exception:
            return False

    def initialize_schema(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE NOT NULL,
                    password TEXT NOT NULL
                );"""
            )
            conn.commit()

    def create_user(self, username: str, password: str) -> bool:
        if not username or not password:
            raise ValueError("username and password are required")
        hashed = self._hash_password(password)
        try:
            with self._connect() as conn:
                conn.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, hashed))
                conn.commit()
            _logger.info("created user '%s'", username)
            return True
        except sqlite3.IntegrityError:
            _logger.warning("attempt to create existing user '%s'", username)
            return False

    def authenticate_user(self, username: str, password: str) -> bool:
        with self._connect() as conn:
            cur = conn.execute("SELECT password FROM users WHERE username = ?", (username,))
            row = cur.fetchone()
            if not row:
                return False
            return self._verify_password(row[0], password)


class SessionManager:
    """Cryptographically secure session tokens with in-memory store (example)."""

    def __init__(self):
        self.sessions: Dict[str, Dict[str, Any]] = {}

    def generate_session_id(self) -> str:
        return secrets.token_urlsafe(SESSION_TOKEN_BYTES)

    def create_session(self, user_id: int) -> str:
        sid = self.generate_session_id()
        self.sessions[sid] = {"user_id": user_id, "created_at": datetime.utcnow().isoformat()}
        return sid


class DataProcessor:
    """Safe configuration handling and restricted expression evaluation."""

    def __init__(self, temp_dir: Optional[Path] = None):
        self.temp_dir = Path(temp_dir or tempfile.gettempdir())

    def load_config(self, config_file: Path) -> Dict[str, Any]:
        """Load JSON configuration only. Reject non-JSON formats to avoid unsafe deserialization."""
        config_file = Path(config_file)
        if config_file.suffix.lower() not in {".json", ".conf", ".txt"}:
            raise ValueError("unsupported config format")
        with config_file.open("r", encoding="utf-8") as f:
            return json.load(f)

    def save_config(self, config: Dict[str, Any], config_file: Path) -> None:
        config_file = Path(config_file)
        with config_file.open("w", encoding="utf-8") as f:
            json.dump(config, f, indent=2)

    def process_user_input(self, user_input: str) -> Any:
        """Only allow literal structures (numbers, strings, lists, dicts) using ast.literal_eval."""
        import ast

        node = ast.literal_eval(user_input)
        return node

    def read_file(self, filename: str) -> str:
        """Read files only from allowed directories and without shelling out."""
        path = Path(filename).resolve()
        allowed_dirs = {self.temp_dir.resolve(), UPLOAD_DIR.resolve(), Path.cwd().resolve()}
        if not any(str(path).startswith(str(d)) for d in allowed_dirs):
            raise PermissionError("access to the specified path is not allowed")
        with path.open("r", encoding="utf-8", errors="replace") as f:
            return f.read()

    def create_temp_file(self, content: str) -> Path:
        tf = tempfile.NamedTemporaryFile(delete=False, prefix="hardened_", suffix=".txt")
        tf.write(content.encode("utf-8"))
        tf.flush()
        tf.close()
        p = Path(tf.name)
        # Restrict permissions on POSIX
        try:
            p.chmod(0o600)
        except Exception:
            pass
        return p


class FileUploader:
    """Safe filename handling and write-to-configured directory only."""

    ALLOWED_EXT = {".txt", ".png", ".jpg", ".jpeg", ".pdf"}

    def __init__(self, upload_dir: Optional[Path] = None):
        self.upload_dir = Path(upload_dir or UPLOAD_DIR)
        self.upload_dir.mkdir(parents=True, exist_ok=True)

    @staticmethod
    def _secure_filename(name: str) -> str:
        # Basic normalization: remove path separators and keep basename
        return Path(name).name

    def upload_file(self, filename: str, content: bytes) -> Path:
        name = self._secure_filename(filename)
        if Path(name).suffix.lower() not in self.ALLOWED_EXT:
            raise ValueError("file type not allowed")
        dest = (self.upload_dir / name).resolve()
        if not str(dest).startswith(str(self.upload_dir.resolve())):
            raise PermissionError("invalid upload path")
        # write atomically
        with tempfile.NamedTemporaryFile(delete=False, dir=str(self.upload_dir)) as tf:
            tf.write(content)
            tf.flush()
        final = Path(tf.name)
        final.rename(dest)
        try:
            dest.chmod(0o600)
        except Exception:
            pass
        return dest

    def download_file(self, filename: str) -> bytes:
        name = self._secure_filename(filename)
        path = (self.upload_dir / name).resolve()
        if not path.exists():
            raise FileNotFoundError("file not found")
        return path.read_bytes()


class APIClient:
    """Simple API client that requires the API key to be provided via environment."""

    def __init__(self, api_key: Optional[str] = None, base_url: str = "https://api.example.com"):
        self.api_key = api_key or os.getenv("APP_KEY")
        if not self.api_key:
            raise RuntimeError("API key is not configured (set APP_KEY)")
        self.base_url = base_url

    def make_request(self, endpoint: str, data: Dict[str, Any]) -> Dict[str, Any]:
        # This is a stub for unit-testable behavior (no network by default)
        _logger.info("mock request to %s (len(data)=%d)", endpoint, len(data))
        return {"url": f"{self.base_url}{endpoint}", "status": "mocked"}


def main() -> None:
    # Minimal startup that avoids leaking secrets
    _logger.info("User Management System started (hardened)")
    um = UserManager()
    um.initialize_schema()
    print("User Management System (hardened) started")


if __name__ == "__main__":
    main()

