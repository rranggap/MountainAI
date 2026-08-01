from backend.services.recommendation.engine import RecommendationEngine
from backend.services.trend_hunter_service import TrendHunterService

class BusinessContainer:
    def __init__(self):
        self._services = {}

    def _get(self, key, factory):
        if key not in self._services:
            self._services[key] = factory()
        return self._services[key]

    @property
    def recommendation(self):
        return self._get("recommendation", RecommendationEngine)

    @property
    def trend(self):
        return self._get("trend", TrendHunterService)
