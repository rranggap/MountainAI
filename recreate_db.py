from backend.database.database import engine
from sqlalchemy import text

sql = """
DROP TABLE IF EXISTS video_cache;
CREATE TABLE video_cache (
    hash TEXT PRIMARY KEY,
    result TEXT,
    duration REAL,
    hook_score INTEGER,
    fyp_score INTEGER,
    person_count INTEGER DEFAULT 0,
    tent_count INTEGER DEFAULT 0,
    backpack_count INTEGER DEFAULT 0,
    animal_count INTEGER DEFAULT 0,
    bicycle_count INTEGER DEFAULT 0,
    is_drone INTEGER DEFAULT 0,
    is_sunrise INTEGER DEFAULT 0,
    is_camping INTEGER DEFAULT 0,
    is_waterfall INTEGER DEFAULT 0,
    created_at DATE DEFAULT CURRENT_DATE
);
"""

with engine.connect() as conn:
    for statement in sql.split(';'):
        if statement.strip():
            conn.execute(text(statement))
    conn.commit()
print("Table recreated.")