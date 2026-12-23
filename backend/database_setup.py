import sqlite3
import os

# database path
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "../database/attendance.db")

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

# -------------------------
# Attendance table
# -------------------------
cursor.execute("""
CREATE TABLE IF NOT EXISTS attendance (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    date TEXT,
    time TEXT
)
""")

# -------------------------
# Leave applications table
# -------------------------
cursor.execute("""
CREATE TABLE IF NOT EXISTS leave_applications (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    reason TEXT,
    date TEXT,
    status TEXT
)
""")

conn.commit()
conn.close()

print("Database tables created successfully.")