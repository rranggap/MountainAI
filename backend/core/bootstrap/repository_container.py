from backend.services.cache.cache_service import CacheService
from backend.database.sqlite import SQLiteDatabase
from backend.repositories.sqlite_analysis_repository import SQLiteAnalysisRepository

class RepositoryContainer:
    def __init__(self):
        self._cache = None
        self._db = None
        self._analysis_repository = None

    @property
    def cache(self):
        if self._cache is None:
            self._cache = CacheService()
        return self._cache

    @property
    def db(self):
        if self._db is None:
            self._db = SQLiteDatabase()
        return self._db

    @property
    def analysis_repository(self):
        if self._analysis_repository is None:
            self._analysis_repository = SQLiteAnalysisRepository(db=self.db)
        return self._analysis_repository

    def shutdown(self):
        if self._db:
            self._db.close()
