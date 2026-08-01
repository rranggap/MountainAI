import sqlite3
import logging
from pathlib import Path
from typing import List, Type

logger = logging.getLogger(__name__)

class Migration:
    version: int
    name: str

    def apply(self, cursor: sqlite3.Cursor):
        raise NotImplementedError

    def revert(self, cursor: sqlite3.Cursor):
        raise NotImplementedError

class MigrationManager:
    def __init__(self, db_path: Path, migrations: List[Type[Migration]]):
        self.db_path = db_path
        self.migrations = sorted(migrations, key=lambda m: m.version)
        self._ensure_schema_version_table()

    def _ensure_schema_version_table(self):
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS schema_version (
                    version INTEGER PRIMARY KEY,
                    applied_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            conn.commit()

    def _get_current_version(self) -> int:
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT MAX(version) FROM schema_version")
            version = cursor.fetchone()[0]
            return version if version is not None else 0

    def apply_migrations(self):
        current_version = self._get_current_version()
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            for migration_cls in self.migrations:
                if migration_cls.version > current_version:
                    logger.info("Applying migration v%03d: %s", migration_cls.version, migration_cls.name)
                    migration_instance = migration_cls()
                    migration_instance.apply(cursor)
                    cursor.execute("INSERT INTO schema_version (version) VALUES (?)", (migration_cls.version,))
                    conn.commit()
            logger.info("Database schema is up to date (version %d)", self._get_current_version())