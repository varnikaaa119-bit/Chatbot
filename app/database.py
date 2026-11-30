import os
import sqlite3
from pathlib import Path
from contextlib import contextmanager
from datetime import datetime, timezone

from app.config import DATABASE_PATH, BASE_DIR

# Resolve DB path relative to project root
if not os.path.isabs(DATABASE_PATH):
    DB_FILE = str(BASE_DIR / DATABASE_PATH)
else:
    DB_FILE = DATABASE_PATH

@contextmanager
def get_db():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

def init_db():
    with get_db() as db:
        db.execute("PRAGMA foreign_keys = ON")
        db.execute("""
            CREATE TABLE IF NOT EXISTS conversations (
                id TEXT PRIMARY KEY,
                owner_id TEXT NOT NULL,
                title TEXT NOT NULL DEFAULT 'New Chat',
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
        """)
        db.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                conversation_id TEXT NOT NULL,
                role TEXT NOT NULL CHECK(role IN ('user','assistant')),
                content TEXT NOT NULL,
                request_id TEXT UNIQUE,
                created_at TEXT NOT NULL,
                FOREIGN KEY(conversation_id) REFERENCES conversations(id) ON DELETE CASCADE
            )
        """)
        # MIGRATION: purani DB me request_id nahi hoga to add kar do
        cols = [r[1] for r in db.execute("PRAGMA table_info(messages)").fetchall()]
        if "request_id" not in cols:
            db.execute("ALTER TABLE messages ADD COLUMN request_id TEXT UNIQUE")

        db.execute("CREATE INDEX IF NOT EXISTS idx_messages_conv ON messages(conversation_id)")
        db.execute("CREATE INDEX IF NOT EXISTS idx_conv_owner ON conversations(owner_id)")
        db.execute("CREATE INDEX IF NOT EXISTS idx_messages_request ON messages(request_id)")

def _now():
    return datetime.now(timezone.utc).isoformat()

def create_conversation(conversation_id, owner_id, title="New Chat"):
    now = _now()
    with get_db() as db:
        db.execute(
            "INSERT INTO conversations (id, owner_id, title, created_at, updated_at) VALUES (?,?,?,?,?)",
            (conversation_id, owner_id, title, now, now),
        )

def get_conversation(conversation_id, owner_id):
    with get_db() as db:
        row = db.execute(
            "SELECT * FROM conversations WHERE id=? AND owner_id=?",
            (conversation_id, owner_id),
        ).fetchone()
        return dict(row) if row else None

def list_conversations(owner_id):
    with get_db() as db:
        rows = db.execute(
            "SELECT * FROM conversations WHERE owner_id=? ORDER BY updated_at DESC",
            (owner_id,),
        ).fetchall()
        return [dict(r) for r in rows]

def rename_conversation(conversation_id, owner_id, title):
    with get_db() as db:
        cur = db.execute(
            "UPDATE conversations SET title=?, updated_at=? WHERE id=? AND owner_id=?",
            (title, _now(), conversation_id, owner_id),
        )
        return cur.rowcount > 0

def delete_conversation(conversation_id, owner_id):
    with get_db() as db:
        db.execute("PRAGMA foreign_keys = ON")
        cur = db.execute(
            "DELETE FROM conversations WHERE id=? AND owner_id=?",
            (conversation_id, owner_id),
        )
        return cur.rowcount > 0

def delete_all_conversations(owner_id):
    with get_db() as db:
        db.execute("PRAGMA foreign_keys = ON")
        db.execute("DELETE FROM conversations WHERE owner_id=?", (owner_id,))

def save_message(conversation_id, role, content, request_id=None):
    now = _now()
    with get_db() as db:
        db.execute(
            "INSERT INTO messages (conversation_id, role, content, request_id, created_at) VALUES (?,?,?,?,?)",
            (conversation_id, role, content, request_id, now),
        )
        db.execute(
            "UPDATE conversations SET updated_at=? WHERE id=?", (now, conversation_id)
        )
        if role == "user":
            clean = " ".join(content.split())[:50]
            db.execute(
                "UPDATE conversations SET title=? WHERE id=? AND title='New Chat'",
                (clean, conversation_id),
            )

def get_message_by_request_id(request_id):
    if not request_id:
        return None
    with get_db() as db:
        row = db.execute(
            "SELECT m.* FROM messages m JOIN conversations c ON c.id = m.conversation_id WHERE m.request_id=?",
            (request_id,),
        ).fetchone()
        return dict(row) if row else None

def get_messages(conversation_id, limit=50):
    with get_db() as db:
        rows = db.execute(
            "SELECT id, role, content, created_at FROM messages WHERE conversation_id=? ORDER BY id DESC LIMIT ?",
            (conversation_id, limit),
        ).fetchall()
        return [dict(r) for r in reversed(rows)]

def delete_last_assistant_message(conversation_id):
    with get_db() as db:
        db.execute(
            """DELETE FROM messages WHERE id = (
                SELECT id FROM messages WHERE conversation_id=? AND role='assistant' ORDER BY id DESC LIMIT 1
            )""",
            (conversation_id,),
        )