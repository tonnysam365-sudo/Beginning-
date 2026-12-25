import sqlite3
from datetime import datetime

DATABASE = "study_planner.db"

def connect():
    return sqlite3.connect(DATABASE)

def initialize_database():
    with connect() as conn:
        cursor = conn.cursor()

        cursor.execute("""
CREATE TABLE IF NOT EXISTS assignments (
id INTEGER PRIMARY KEY AUTOINCREMENT,
subject TEXT NOT NULL,
title TEXT NOT NULL,
deadline TEXT NOT NULL,
priority TEXT DEFAULT 'Medium',
status TEXT DEFAULT 'Pending',
created_at TEXT
)
""")

        cursor.execute("""
CREATE TABLE IF NOT EXISTS sessions (
id INTEGER PRIMARY KEY AUTOINCREMENT,
subject TEXT NOT NULL,
topic TEXT NOT NULL,
session_date TEXT NOT NULL,
duration REAL NOT NULL
)
""")

        cursor.execute("""
CREATE TABLE IF NOT EXISTS subjects (
id INTEGER PRIMARY KEY AUTOINCREMENT,
name TEXT UNIQUE NOT NULL
)
""")

# ---------------------------
# ASSIGNMENTS
# ---------------------------

def add_assignment(subject, title, deadline, priority):
    with connect() as conn:
        conn.execute("""
INSERT INTO assignments 
(subject, title, deadline, priority, status, created_at)
VALUES (?, ?, ?, ?, 'Pending', ?)""",(
    subject,
    title,
    deadline,
    priority,

    datetime.now().isoformat()
))

def get_assignments():
    with connect() as conn:
        return conn.execute("""
SELECT * FROM assignments
ORDER BY deadline ASC
""").fetchall()

def update_assignment(task_id, subject, title, deadline, priority):
    with connect() as conn:
        conn.execute("""
UPDATE assignments
SET subject=?, title=?, deadline=?, priority=?
WHERE id=?
""", (subject, title, deadline, priority, task_id))

def complete_assignment(task_id):
    with connect() as conn:
        conn.execute("""
UPDATE assignments
SET status='Completed'
WHERE id=?
""", (task_id,))

def delete_assignment(task_id):
    with connect() as conn:
        conn.execute("DELETE FROM assignments WHERE id=?",
                     (task_id,)
                     )

# --------------------------
# STUDY SESSIONS
# --------------------------

def add_session(subject, topic, session_date, duration):
    with connect() as conn:
        conn.execute("""
INSERT INTO sessions (
subject, topic, session_date, duration)
VALUES (?, ?, ?, ?) """,
(subject, topic, session_date, duration))

def get_sessions():
    with connect() as conn:
        return conn.execute("""
SELECT * FROM sessions 
ORDER BY session_date DESC
""").fetchall()

# ----------------------
# SUBJECTS
# ----------------------

def add_subject(name):
    with connect() as conn:
        conn.execute("""
INSERT OR IGNORE INTO subjects (name)
VALUES (?) """,
(name,))

def get_subjects():
    with connect() as conn:
        return [
            row[0] for row in conn.execute(
                "SELECT name FROM subjects ORDER BY name"
            ).fetchall()
        ]

# ------------------------- 
# STATISTICS
# -------------------------                          

def get_statistics():
    with connect() as conn:
        cursor = conn.cursor()

        total = cursor.execute(
            "SELECT COUNT(*) FROM assignments"
        ).fetchone()[0]

        completed = cursor.execute("""
SELECT COUNT(*) FROM assignments
WHERE status='Completed'
""").fetchone()[0]

    pending = total - completed

    hours = cursor.execute("""
SELECT COALESCE(SUM(duration), 0)
FROM sessions
""").fetchone()[0]

    overdue = cursor.execute("""
SELECT COUNT(*) FROM assignments
WHERE status='Pending'
AND deadline < date('now', 'localtime')
""").fetchone()[0]

    return {
        "total": total,
        "completed": completed,
        "pending": pending,
        "hours": hours,
        "overdue": overdue
    }

      
        