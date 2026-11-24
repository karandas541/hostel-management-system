"""Centralized Configuration Module for Hostel Management System.

Loads environment variables with robust fallbacks, supporting local development,
automated testing, and cloud production environments (e.g., Render Web Service).
"""

import os
import sys
from pathlib import Path

# Attempt to load .env file if python-dotenv is present
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

# Base repository root directory
# In PyInstaller frozen bundle, sys.executable is the .exe location
if getattr(sys, "frozen", False):
    BASE_DIR = Path(sys.executable).resolve().parent
else:
    BASE_DIR = Path(__file__).resolve().parent

# Application Environment: 'development', 'testing', or 'production'
ENVIRONMENT = os.getenv("ENVIRONMENT", "development").strip().lower()
IS_PRODUCTION = ENVIRONMENT == "production"

# Development / Testing Quick Login Panel (strictly disabled in production mode)
QUICK_LOGIN_ENABLED = (
    not IS_PRODUCTION
    and os.getenv("HOSTEL_QUICK_LOGIN", "true").strip().lower() in ("true", "1", "yes")
)
DEMO_CREDENTIALS_PATH = Path(
    os.getenv("HOSTEL_DEMO_CREDENTIALS_FILE", str(BASE_DIR / "dev_credentials" / "demo_accounts.json"))
).resolve()

# Web Server Configuration
HOST = os.getenv("HOST", "0.0.0.0" if IS_PRODUCTION else "127.0.0.1")
PORT = int(os.getenv("PORT", "8000"))

# Database Configuration
# In production on Render with a Persistent Disk, set DATABASE_PATH=/var/data/hostel.db
DEFAULT_DB_PATH = BASE_DIR / "database" / "hostel.db"
DATABASE_PATH = Path(os.getenv("DATABASE_PATH", str(DEFAULT_DB_PATH))).resolve()

# Backup Storage Configuration
DEFAULT_BACKUP_DIR = DATABASE_PATH.parent / "backups"
BACKUP_DIR = Path(os.getenv("BACKUP_DIR", str(DEFAULT_BACKUP_DIR))).resolve()

# Cookie Security Configuration
# Defaults to True in production; False in development/testing
_cookie_secure_env = os.getenv("COOKIE_SECURE") or os.getenv("SECURE_COOKIES")
if _cookie_secure_env is not None:
    COOKIE_SECURE = _cookie_secure_env.strip().lower() in ("true", "1", "yes")
else:
    COOKIE_SECURE = IS_PRODUCTION

# Allowed Origins for CORS and CSRF Protection
DEFAULT_ORIGINS = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    "http://testserver",
    "testserver",
    "http://test",
    "test",
]

_custom_origins_env = os.getenv("ALLOWED_ORIGINS", "")
CUSTOM_ORIGINS = [
    origin.strip().rstrip("/")
    for origin in _custom_origins_env.split(",")
    if origin.strip()
]

# Combined unique set of allowed origins
ALLOWED_ORIGINS = sorted(list(set(DEFAULT_ORIGINS + CUSTOM_ORIGINS)))

# Secret Key for cryptographic operations / session tokens
SECRET_KEY = os.getenv("SECRET_KEY", "dev-insecure-secret-key-change-in-production")

# Logging Configuration
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").upper()

# Off-site Backup Configuration (e.g., AWS S3, Cloudflare R2, MinIO, or Backblaze B2)
OFFSITE_BACKUP_ENABLED = os.getenv("OFFSITE_BACKUP_ENABLED", "false").strip().lower() in ("true", "1", "yes")
S3_ENDPOINT_URL = os.getenv("S3_ENDPOINT_URL")  # Optional: For Cloudflare R2 / MinIO
S3_BUCKET_NAME = os.getenv("S3_BUCKET_NAME")
S3_ACCESS_KEY_ID = os.getenv("S3_ACCESS_KEY_ID")
S3_SECRET_ACCESS_KEY = os.getenv("S3_SECRET_ACCESS_KEY")
S3_REGION_NAME = os.getenv("S3_REGION_NAME", "auto")
