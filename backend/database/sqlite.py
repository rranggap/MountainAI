import sqlite3
from pathlib import Path
from contextlib import contextmanager
from backend.database.migrations.migration_manager import MigrationManager
from backend.database.migrations.v001_initial import Migration001

class SQLiteDatabase:
    def __init__(self, db_path: str = "mountain_ai.db"):
        self.db_path = Path(db_path)
        self._apply_migrations()

    def _apply_migrations(self):
        migrations = [
            Migration001,
            # Add new migrations here
        ]
        manager = MigrationManager(self.db_path, migrations)
        manager.apply_migrations()

    @contextmanager
    def get_connection(self):
        """Context manager untuk memastikan koneksi mentah tertutup otomatis."""
        conn = sqlite3.connect(self.db_path)
        try:
            # Paksa mode WAL pada koneksi mentah ini
            conn.execute("PRAGMA journal_mode=WAL")
            conn.execute("PRAGMA synchronous=NORMAL")
            conn.execute("PRAGMA busy_timeout=5000")
            yield conn
        finally:
            conn.close()