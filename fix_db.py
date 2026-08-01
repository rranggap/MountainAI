from backend.database.database import engine
from sqlalchemy import text

with engine.begin() as conn:
    columns = [
        "caption TEXT",
        "fps REAL",
        "brightness REAL",
        "scene_count INTEGER",
        "recommendation TEXT"
    ]
    for col in columns:
        try:
            conn.execute(text(f"ALTER TABLE video_cache ADD COLUMN {col}"))
        except Exception as e:
            print(f"Skipping {col}: {e}")

print("Selesai")