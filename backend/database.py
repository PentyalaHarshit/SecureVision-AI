import sqlite3
import os
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "events.db")


def init_db():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            person TEXT,
            event_type TEXT,
            object_name TEXT,
            confidence REAL,
            timestamp TEXT,
            description TEXT
        )
    """)

    conn.commit()
    conn.close()


def save_event(person, event_type, object_name, confidence, description):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    cur.execute("""
        INSERT INTO events 
        (person, event_type, object_name, confidence, timestamp, description)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        person,
        event_type,
        object_name,
        confidence,
        datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        description
    ))

    conn.commit()
    conn.close()


def get_events(limit=50):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    cur.execute("""
        SELECT id, person, event_type, object_name, confidence, timestamp, description
        FROM events
        ORDER BY id DESC
        LIMIT ?
    """, (limit,))

    rows = cur.fetchall()
    conn.close()

    return [
        {
            "id": r[0],
            "person": r[1],
            "event_type": r[2],
            "object_name": r[3],
            "confidence": r[4],
            "timestamp": r[5],
            "description": r[6]
        }
        for r in rows
    ]


def get_stats():
    events = get_events(1000)

    total = len(events)
    authorized = sum(1 for e in events if e["event_type"] == "Authorized")
    unauthorized = sum(1 for e in events if e["event_type"] == "Unauthorized")
    suspicious = sum(1 for e in events if "Suspicious" in e["event_type"] or "CRITICAL" in e["event_type"])

    return {
        "total": total,
        "authorized": authorized,
        "unauthorized": unauthorized,
        "suspicious": suspicious
    }