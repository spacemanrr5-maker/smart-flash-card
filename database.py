import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "database" / "flashcard.db"

def get_connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys=ON")
    return conn

def init_db():
    with get_connection() as conn:
        conn.execute("""CREATE TABLE IF NOT EXISTS flashcards (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            question TEXT NOT NULL, answer TEXT NOT NULL,
            category TEXT NOT NULL DEFAULT 'Umum',
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)""")
        conn.execute("""CREATE TABLE IF NOT EXISTS study_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            card_id INTEGER NOT NULL, result TEXT NOT NULL,
            studied_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(card_id) REFERENCES flashcards(id) ON DELETE CASCADE)""")

def add_card(question, answer, category):
    with get_connection() as conn:
        conn.execute("INSERT INTO flashcards(question,answer,category) VALUES(?,?,?)",
                     (question.strip(), answer.strip(), category.strip() or "Umum"))

def update_card(card_id, question, answer, category):
    with get_connection() as conn:
        conn.execute("UPDATE flashcards SET question=?,answer=?,category=? WHERE id=?",
                     (question.strip(), answer.strip(), category.strip() or "Umum", card_id))

def delete_card(card_id):
    with get_connection() as conn:
        conn.execute("DELETE FROM study_log WHERE card_id=?", (card_id,))
        conn.execute("DELETE FROM flashcards WHERE id=?", (card_id,))

def get_cards(search=""):
    with get_connection() as conn:
        if search.strip():
            term = f"%{search.strip()}%"
            rows = conn.execute("""SELECT * FROM flashcards
                WHERE question LIKE ? OR answer LIKE ? OR category LIKE ?
                ORDER BY id DESC""", (term,term,term)).fetchall()
        else:
            rows = conn.execute("SELECT * FROM flashcards ORDER BY id DESC").fetchall()
        return [dict(row) for row in rows]

def get_stats():
    with get_connection() as conn:
        total = conn.execute("SELECT COUNT(*) FROM flashcards").fetchone()[0]
        categories = conn.execute("SELECT COUNT(DISTINCT category) FROM flashcards").fetchone()[0]
        studied = conn.execute("SELECT COUNT(DISTINCT card_id) FROM study_log").fetchone()[0]
        return total, categories, studied

def log_study(card_id, result):
    with get_connection() as conn:
        conn.execute("INSERT INTO study_log(card_id,result) VALUES(?,?)", (card_id,result))
