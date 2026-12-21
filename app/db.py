import sqlite3
from pathlib import Path
from datetime import datetime, timezone

DB_PATH = Path(__file__).resolve().parent.parent / "agent_data.db"

def connect():
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    return con

def init_db():
    with connect() as con:
        con.executescript("""
        CREATE TABLE IF NOT EXISTS sales (
            month TEXT PRIMARY KEY,
            amount REAL NOT NULL
        );
        CREATE TABLE IF NOT EXISTS agent_steps (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            run_id TEXT NOT NULL,
            timestamp TEXT NOT NULL,
            step INTEGER NOT NULL,
            thought TEXT,
            action TEXT,
            action_input TEXT,
            observation TEXT,
            tokens INTEGER DEFAULT 0,
            status TEXT
        );
        CREATE TABLE IF NOT EXISTS pending_actions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            run_id TEXT NOT NULL,
            tool_name TEXT NOT NULL,
            arguments TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'PENDING',
            result TEXT
        );
        CREATE TABLE IF NOT EXISTS usage (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT NOT NULL,
            run_id TEXT NOT NULL,
            tokens INTEGER NOT NULL,
            created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS long_memory (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT NOT NULL,
            fact TEXT NOT NULL,
            embedding TEXT NOT NULL,
            created_at TEXT NOT NULL
        );
        """)
        con.execute("INSERT OR IGNORE INTO sales(month, amount) VALUES ('March', 482000)")
        con.execute("INSERT OR IGNORE INTO sales(month, amount) VALUES ('April', 510000)")
        con.execute("INSERT OR IGNORE INTO sales(month, amount) VALUES ('May', 495000)")

def utc_now():
    return datetime.now(timezone.utc).isoformat()
