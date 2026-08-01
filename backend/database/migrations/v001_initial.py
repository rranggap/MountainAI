import sqlite3
from backend.database.migrations.migration_manager import Migration

class Migration001(Migration):
    version = 1
    name = "initial_schema"

    def apply(self, cursor: sqlite3.Cursor):
        cursor.execute("""
            CREATE TABLE analysis (
                id TEXT PRIMARY KEY,
                filename TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                hook_score INTEGER,
                engagement_score INTEGER,
                total_score REAL,
                data_json TEXT
            )
        """)

    def revert(self, cursor: sqlite3.Cursor):
        cursor.execute("DROP TABLE analysis")