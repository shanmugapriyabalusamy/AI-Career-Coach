"""Tiny SQLite persistence for profiles, interview scores and goals."""
from __future__ import annotations
import json
import sqlite3
from datetime import datetime
from typing import Dict, List

from config import DB_PATH


def _conn() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.executescript("""
    CREATE TABLE IF NOT EXISTS profiles(name TEXT PRIMARY KEY, data TEXT, updated TEXT);
    CREATE TABLE IF NOT EXISTS interviews(id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, career TEXT,
        question TEXT, score INTEGER, created TEXT);
    CREATE TABLE IF NOT EXISTS goals(id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, goal TEXT, done INTEGER DEFAULT 0, created TEXT);
    """)
    return conn


def now() -> str:
    return datetime.now().isoformat(timespec="seconds")


def save_profile(name: str, data: Dict) -> None:
    with _conn() as c:
        c.execute("INSERT OR REPLACE INTO profiles VALUES(?,?,?)", (name, json.dumps(data), now()))


def load_profile(name: str) -> Dict | None:
    with _conn() as c:
        row = c.execute("SELECT data FROM profiles WHERE name=?", (name,)).fetchone()
    return json.loads(row["data"]) if row else None


def log_interview(name: str, career: str, question: str, score: int) -> None:
    with _conn() as c:
        c.execute("INSERT INTO interviews(name,career,question,score,created) VALUES(?,?,?,?,?)",
                  (name, career, question, score, now()))


def interview_history(name: str) -> List[Dict]:
    with _conn() as c:
        rows = c.execute("SELECT career,question,score,created FROM interviews WHERE name=? ORDER BY id", (name,)).fetchall()
    return [dict(r) for r in rows]


def add_goal(name: str, goal: str) -> None:
    with _conn() as c:
        c.execute("INSERT INTO goals(name,goal,created) VALUES(?,?,?)", (name, goal, now()))


def list_goals(name: str) -> List[Dict]:
    with _conn() as c:
        rows = c.execute("SELECT id,goal,done FROM goals WHERE name=? ORDER BY id", (name,)).fetchall()
    return [dict(r) for r in rows]


def set_goal_done(goal_id: int, done: bool) -> None:
    with _conn() as c:
        c.execute("UPDATE goals SET done=? WHERE id=?", (1 if done else 0, goal_id))


def delete_goal(goal_id: int) -> None:
    with _conn() as c:
        c.execute("DELETE FROM goals WHERE id=?", (goal_id,))
