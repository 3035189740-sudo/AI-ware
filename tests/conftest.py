import os
from pathlib import Path

os.environ.setdefault("DATABASE_URL", "sqlite:///./data/test_warehouse.db")


def pytest_sessionstart(session):
    Path("data/test_warehouse.db").unlink(missing_ok=True)
