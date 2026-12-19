"""Fresh-database migration smoke test."""
import os
import sqlite3
import subprocess
import sys
from pathlib import Path


def test_fresh_database_upgrade_creates_schema(tmp_path: Path):
    db_path = tmp_path / "fresh.db"
    env = dict(os.environ, AIPM_DB_PATH=str(db_path))
    result = subprocess.run(
        [sys.executable, "-m", "ai_product_manager.tools.migrate", "upgrade", "head"],
        env=env,
        capture_output=True,
        text=True,
        timeout=60,
    )
    assert result.returncode == 0, result.stderr
    with sqlite3.connect(db_path) as conn:
        tables = {
            row[0]
            for row in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")
        }
        columns = {
            row[1] for row in conn.execute("PRAGMA table_info(researchitemmodel)")
        }
    assert {"productmodel", "researchitemmodel", "hypothesismodel"} <= tables
    assert {"tags", "note", "feature_id", "objective_id", "processed"} <= columns
