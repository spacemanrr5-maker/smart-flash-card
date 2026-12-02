import sqlite3, hashlib, os
from datetime import date,timedelta
DB="flashcards.db"
def connect():
    c=sqlite3.connect(DB); c.row_factory=sqlite3.Row; return c
def hashpw(p,s=None):
    s=s or os.urandom(16); return s.hex()+"$"+hashlib.pbkdf2_hmac("sha256",p.encode(),s,200000).hex()
def checkpw(p,h):
    try:
        s=bytes.fromhex(h.split("$")[0]); return hashpw(p,s)==h
    except Exception: return False
def init_db():
    with connect() as c:
        c.execute("CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY,username TEXT UNIQUE COLLATE NOCASE,password_hash TEXT NOT NULL)")
        c.execute("CREATE TABLE IF NOT EXISTS cards(id INTEGER PRIMARY KEY,question TEXT NOT NULL,answer TEXT NOT NULL)")
        cols=[r["name"] for r in c.execute("PRAGMA table_info(cards)")]
        if "user_id" not in cols: c.execute("ALTER TABLE cards ADD COLUMN user_id INTEGER")
        c.execute("CREATE TABLE IF NOT EXISTS study_logs(id INTEGER PRIMARY KEY,user_id INTEGER NOT NULL,card_id INTEGER NOT NULL,studied_at TEXT NOT NULL)")
def create_user(u,p):
    try:
        with connect() as c: c.execute("INSERT INTO users(username,password_hash) VALUES(?,?)",(u,hashpw(p)))
        return True
    except sqlite3.IntegrityError: return False
def verify_user(u,p):
    with connect() as c: r=c.execute("SELECT * FROM users WHERE username=? COLLATE NOCASE",(u,)).fetchone()
    return {"id":r["id"],"username":r["username"]} if r and checkpw(p,r["password_hash"]) else None
def get_cards(uid):
    with connect() as c: rows=c.execute("SELECT * FROM cards WHERE user_id=? ORDER BY id DESC",(uid,)).fetchall()
    return [dict(r) for r in rows]
def add_card(uid,q,a):
    with connect() as c: c.execute("INSERT INTO cards(question,answer,user_id) VALUES(?,?,?)",(q,a,uid))
def update_card(uid,cid,q,a):
    with connect() as c: c.execute("UPDATE cards SET question=?,answer=? WHERE id=? AND user_id=?",(q,a,cid,uid))
def delete_card(uid,cid):
    with connect() as c: c.execute("DELETE FROM cards WHERE id=? AND user_id=?",(cid,uid))
def record_study(uid,cid):
    with connect() as c: c.execute("INSERT INTO study_logs(user_id,card_id,studied_at) VALUES(?,?,?)",(uid,cid,date.today().isoformat()))
def get_progress(uid,days=7):
    start=date.today()-timedelta(days=days-1)
    with connect() as c: rows=c.execute("SELECT studied_at,COUNT(*) total FROM study_logs WHERE user_id=? AND studied_at>=? GROUP BY studied_at",(uid,start.isoformat())).fetchall()
    d={r["studied_at"]:r["total"] for r in rows}
    return [{"day":(start+timedelta(days=i)).isoformat(),"total":d.get((start+timedelta(days=i)).isoformat(),0)} for i in range(days)]
