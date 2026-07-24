import sqlite3
import json
import os
from datetime import datetime, timezone

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "predictions.db")


def get_connection():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS predictions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            N REAL, P REAL, K REAL,
            temperature REAL, humidity REAL, ph REAL, rainfall REAL,
            recommended_crop TEXT,
            confidence REAL,
            top_3_json TEXT
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS feedback (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            prediction_id INTEGER,
            was_correct INTEGER,
            actual_crop TEXT,
            timestamp TEXT NOT NULL,
            FOREIGN KEY (prediction_id) REFERENCES predictions(id)
        )
    """)
    conn.commit()
    conn.close()


def save_prediction(N, P, K, temperature, humidity, ph, rainfall, recommended_crop, confidence, top_3):
    conn = get_connection()
    conn.execute(
        """INSERT INTO predictions 
           (timestamp, N, P, K, temperature, humidity, ph, rainfall, recommended_crop, confidence, top_3_json)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (datetime.now(timezone.utc).isoformat(), N, P, K, temperature, humidity, ph, rainfall,
         recommended_crop, confidence, json.dumps(top_3))
    )
    conn.commit()
    last_id = conn.execute("SELECT last_insert_rowid()").fetchone()[0]
    conn.close()
    return last_id


def get_history(limit=50):
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM predictions ORDER BY timestamp DESC LIMIT ?", (limit,)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_stats():
    conn = get_connection()
    total = conn.execute("SELECT COUNT(*) FROM predictions").fetchone()[0]
    crops = conn.execute(
        "SELECT recommended_crop, COUNT(*) as cnt FROM predictions GROUP BY recommended_crop ORDER BY cnt DESC"
    ).fetchall()
    avg_conf = conn.execute(
        "SELECT AVG(confidence) FROM predictions WHERE confidence IS NOT NULL"
    ).fetchone()[0]
    conn.close()
    return {
        "total_predictions": total,
        "crop_distribution": {r[0]: r[1] for r in crops},
        "average_confidence": round(avg_conf, 4) if avg_conf else None
    }


def save_feedback(prediction_id, was_correct, actual_crop=None):
    conn = get_connection()
    conn.execute(
        """INSERT INTO feedback (prediction_id, was_correct, actual_crop, timestamp)
           VALUES (?, ?, ?, ?)""",
        (prediction_id, int(was_correct), actual_crop, datetime.now(timezone.utc).isoformat())
    )
    conn.commit()
    conn.close()


init_db()
