import sqlite3
from pathlib import Path
from datetime import datetime, timezone

DB_PATH = Path(__file__).resolve().parent / "app.db"

def init_db():
    with sqlite3.connect(DB_PATH) as con:
        con.execute("""
        CREATE TABLE IF NOT EXISTS generations (
          id TEXT PRIMARY KEY,
          created_at TEXT NOT NULL,
          prompt TEXT NOT NULL,
          refs TEXT NOT NULL,
          status TEXT NOT NULL,
          image_path TEXT,
          clerk_id TEXT
        )
        """)
        try:
            con.execute("ALTER TABLE generations ADD COLUMN clerk_id TEXT")
        except sqlite3.OperationalError:
            pass  # колонка вже є
        con.commit()


def insert_generation(gen_id: str, prompt: str, refs_json: str, clerk_id: str):
    with sqlite3.connect(DB_PATH) as con:
        con.execute(
            "INSERT INTO generations (id, created_at, prompt, refs, status, clerk_id) VALUES (?, ?, ?, ?, ?, ?)",
            (gen_id, datetime.now(timezone.utc).isoformat(), prompt, refs_json, "in_progress", clerk_id),
        )
        con.commit()


def mark_ready(gen_id: str, image_path: str):
    with sqlite3.connect(DB_PATH) as con:
        con.execute(
            "UPDATE generations SET status=?, image_path=? WHERE id=?",
            ("ready", image_path, gen_id),
        )
        con.commit()

def list_generations(limit: int = 50): 
    with sqlite3.connect(DB_PATH) as con: 
        con.row_factory = sqlite3.Row 
        rows = con.execute( 
            "SELECT id, created_at, prompt, refs, status, image_path FROM generations ORDER BY created_at DESC LIMIT ?", 
            (limit,), 
            ).fetchall() 
        return [dict(r) for r in rows]


