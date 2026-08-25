import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-key-change-me")
    DATABASE = os.environ.get("DATABASE_PATH", str(BASE_DIR / "inventory.db"))
    LOW_STOCK_DEFAULT = 5


class TestConfig(Config):
    TESTING = True
    SECRET_KEY = "test-key"
    # conftest overrides DATABASE with a tmp file
