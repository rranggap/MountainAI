import json
import os

class MemoryService:
    def __init__(self, user_id="default_user"):
        self.user_id = user_id
        self.memory_file = f"memory_{user_id}.json"
        
    def save_preference(self, key, value):
        memory = self.load_memory()
        memory[key] = value
        with open(self.memory_file, 'w') as f:
            json.dump(memory, f)
            
    def load_memory(self):
        if os.path.exists(self.memory_file):
            with open(self.memory_file, 'r') as f:
                return json.load(f)
        return {}

    def get_style_profile(self):
        memory = self.load_memory()
        return {
            "tone": memory.get("tone", "santai"),
            "emoji_usage": memory.get("emoji_usage", "sedikit"),
            "preferred_topics": memory.get("preferred_topics", []),
            "video_length": memory.get("video_length", "30 detik")
        }