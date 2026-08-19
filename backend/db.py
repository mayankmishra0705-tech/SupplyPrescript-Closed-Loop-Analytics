from pathlib import Path
import sqlite3

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "supplyprescript.db"

def get_conn():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_conn()
    conn.executescript("""
    CREATE TABLE IF NOT EXISTS decisions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        shipment_id TEXT NOT NULL,
        action TEXT NOT NULL,
        predicted_delay_days REAL,
        predicted_cost REAL,
        actual_cost REAL,
        actual_delay_days REAL,
        outcome TEXT,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP,
        evaluated_at TEXT
    );

    CREATE TABLE IF NOT EXISTS retraining_events (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        mae REAL,
        threshold REAL,
        triggered INTEGER,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    );
    """)
    conn.commit()
    conn.close()
