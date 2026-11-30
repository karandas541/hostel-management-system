"""Development-only Quick Login credential loader.

Reads demo account cards from an external gitignored development config file.
Strictly disabled when running in production mode (IS_PRODUCTION == True).
"""

import json
import os
from pathlib import Path
import config


def is_quick_login_enabled() -> bool:
    """Return True only in non-production environments when demo config exists."""
    env = os.getenv("ENVIRONMENT", config.ENVIRONMENT).strip().lower()
    if env == "production" or config.IS_PRODUCTION:
        return False
    flag = os.getenv("HOSTEL_QUICK_LOGIN", "true" if config.QUICK_LOGIN_ENABLED else "false").strip().lower()
    if flag not in ("true", "1", "yes"):
        return False
    cred_path = Path(os.getenv("HOSTEL_DEMO_CREDENTIALS_FILE", str(config.DEMO_CREDENTIALS_PATH)))
    return cred_path.is_file()


def load_dev_quick_login_groups() -> list[dict]:
    """Load grouped Quick Login accounts if enabled in non-production mode."""
    if not is_quick_login_enabled():
        return []
    cred_path = Path(os.getenv("HOSTEL_DEMO_CREDENTIALS_FILE", str(config.DEMO_CREDENTIALS_PATH)))
    try:
        raw = json.loads(cred_path.read_text(encoding="utf-8"))
        groups = raw.get("groups", [])
        return groups if isinstance(groups, list) else []
    except Exception:
        return []
