from collections import defaultdict

class PerformanceCounter:
    def __init__(self):
        self._counts = defaultdict(int)

    def increment(self, key: str):
        self._counts[key] += 1

    def get_count(self, key: str) -> int:
        return self._counts[key]

    def get_status(self):
        return {"active": True, "counts": dict(self._counts)}
