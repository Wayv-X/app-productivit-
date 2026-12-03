"""Préparation V1.3. Ce module n'est pas encore utilisé par main.py."""

import sqlite3
from contextlib import closing
from datetime import datetime
from pathlib import Path


class Database:
    def __init__(self):
        self.path = Path(__file__).resolve().parent / "focusapp.db"
        self.initialize()

    def connect(self):
        connection = sqlite3.connect(self.path)
        connection.execute("PRAGMA foreign_keys = ON")
        return connection

    def initialize(self):
        with closing(self.connect()) as conn, conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS work_sessions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    ended_at TEXT NOT NULL,
                    mode TEXT NOT NULL,
                    duration_seconds INTEGER NOT NULL
                        CHECK (duration_seconds >= 0)
                )
            """)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS idle_corrections (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id INTEGER NOT NULL,
                    created_at TEXT NOT NULL,
                    seconds REAL NOT NULL
                        CHECK (seconds >= 0),
                    reason TEXT NOT NULL,
                    FOREIGN KEY (session_id)
                        REFERENCES work_sessions(id)
                )
            """)

    def save_session(self, mode, duration, corrections):
        with closing(self.connect()) as conn, conn:
            cursor = conn.execute("""
                INSERT INTO work_sessions (
                    ended_at, mode, duration_seconds
                )
                VALUES (?, ?, ?)
            """, (datetime.now().isoformat(), mode, duration))
            session_id = cursor.lastrowid
            for correction in corrections:
                conn.execute("""
                    INSERT INTO idle_corrections (
                        session_id, created_at, seconds, reason
                    )
                    VALUES (?, ?, ?, ?)
                """, (
                    session_id,
                    correction["date"],
                    correction["seconds"],
                    correction["reason"],
                ))
        return session_id

    def get_total_work_seconds(self):
        with closing(self.connect()) as conn:
            result = conn.execute("""
                SELECT COALESCE(SUM(duration_seconds), 0)
                FROM work_sessions
            """).fetchone()
            return result[0]

    
    def get_daily_work_seconds(self, day):

        with closing(self.connect()) as conn:

            result = conn.execute("""
                SELECT COALESCE(
                    SUM(duration_seconds), 0
                )
                FROM work_sessions
                WHERE substr(ended_at, 1, 10) = ?
            """, (day.isoformat(),)).fetchone()

            return result[0]

