"""
Pytest configuration and session fixtures.
Ensures tests run in a sandboxed SQLite copy and never modify the production/development database.
"""

import shutil
import tempfile
from pathlib import Path
import pytest
import database


@pytest.fixture(scope="session", autouse=True)
def session_isolated_database():
    """Create a temporary sandbox copy of the database for the test session."""
    temp_dir = tempfile.mkdtemp(prefix="hostel_test_")
    test_db = Path(temp_dir) / "test_hostel.db"

    # Seed the test database from the existing database if available
    prod_db = Path(__file__).resolve().parents[1] / "database" / "hostel.db"
    if prod_db.exists():
        shutil.copy2(prod_db, test_db)
    else:
        database.DATABASE_PATH = test_db
        database.initialize_database()

    original_path = database.DATABASE_PATH
    database.DATABASE_PATH = test_db

    yield test_db

    database.DATABASE_PATH = original_path
    shutil.rmtree(temp_dir, ignore_errors=True)
