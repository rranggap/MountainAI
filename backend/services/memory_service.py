from ..database.database import get_db


class MemoryService:
    def __init__(self):
        self.db = next(get_db())

    def get_user_preferences(self, user_id: str):
        return {
            "gaya_bahasa": "santai",
            "hashtags": ["#pendaki", "#mountain"],
            "cta": "Follow untuk info pendakian lainnya!"
        }

    def get_context(self, query: str = "") -> str:
        return f"Context relevan untuk '{query}': Gaya bahasa santai, informatif, dan inspiratif."

    def save_interaction(self, user_id: str, interaction_data: dict):
        pass

def get_style_context():
    return "Gaya bahasa santai, informatif, dan inspiratif."

def update_memory(user_input: str):
    pass
