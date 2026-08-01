import json
import os
import logging
from backend.models.history import History

logger = logging.getLogger(__name__)

HISTORY_FILE = "backend/database/history.json"

def save_history(history: History):
    os.makedirs(os.path.dirname(HISTORY_FILE), exist_ok=True)
    histories = get_all_history()
    histories.append(history.dict())
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(histories, f, indent=2, default=str)

def get_all_history():
    if not os.path.exists(HISTORY_FILE):
        return []
    with open(HISTORY_FILE, "r", encoding="utf-8") as f:
        try:
            return json.load(f)
        except Exception as e:
            logger.exception(e)
            return []
