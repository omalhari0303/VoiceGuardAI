"""Small SQLite persistence layer; connections are opened per operation."""
import os
import sqlite3
from pathlib import Path
from typing import Dict, Iterable, List


def db_path() -> str:
    path = os.getenv("VOICEGUARD_DB", "data/voiceguard.db")
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    return path


def connect():
    conn = sqlite3.connect(db_path(), timeout=30)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with connect() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS calls (
                call_id TEXT PRIMARY KEY,
                agent_id TEXT NOT NULL,
                transcript TEXT NOT NULL,
                violation_detected INTEGER NOT NULL,
                risk_score INTEGER NOT NULL,
                risk_level TEXT NOT NULL,
                violations_json TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.execute("CREATE INDEX IF NOT EXISTS idx_calls_created ON calls(created_at)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_calls_risk ON calls(risk_level)")


def save_call(record: Dict) -> None:
    import json
    with connect() as conn:
        conn.execute("""
            INSERT OR REPLACE INTO calls
            (call_id, agent_id, transcript, violation_detected, risk_score, risk_level, violations_json)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            record["call_id"], record["agent_id"], record["transcript"],
            int(record["violation_detected"]), record["risk_score"],
            record["risk_level"], json.dumps(record["violations"]),
        ))


def get_metrics() -> Dict:
    with connect() as conn:
        total = conn.execute("SELECT COUNT(*) FROM calls").fetchone()[0]
        flagged = conn.execute("SELECT COUNT(*) FROM calls WHERE violation_detected=1").fetchone()[0]
        rows = conn.execute(
            "SELECT risk_level, COUNT(*) AS count FROM calls GROUP BY risk_level"
        ).fetchall()
    return {
        "total_calls": total,
        "flagged_calls": flagged,
        "clean_calls": total - flagged,
        "flag_rate": round((flagged / total) * 100, 2) if total else 0.0,
        "risk_breakdown": {row["risk_level"]: row["count"] for row in rows},
    }


def recent_calls(limit: int = 100) -> List[Dict]:
    import json
    with connect() as conn:
        rows = conn.execute(
            "SELECT * FROM calls ORDER BY created_at DESC LIMIT ?", (limit,)
        ).fetchall()
    results = []
    for row in rows:
        item = dict(row)
        item["violation_detected"] = bool(item["violation_detected"])
        item["violations"] = json.loads(item.pop("violations_json"))
        results.append(item)
    return results
