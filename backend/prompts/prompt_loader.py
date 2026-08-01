from pathlib import Path
import logging

logger = logging.getLogger(__name__)

class PromptLoader:
    PROMPT_DIR = Path(__file__).resolve().parents[1] / "prompts"

    def __init__(self):
        self._cache = {}

    def load(self, filename: str) -> str:
        if filename not in self._cache:
            path = self.PROMPT_DIR / filename
            try:
                with open(path, "r", encoding="utf-8") as f:
                    self._cache[filename] = f.read()
            except Exception as e:
                logger.error("Failed to load prompt %s: %s", filename, e)
                raise
        return self._cache[filename]

    def reload(self):
        self._cache.clear()