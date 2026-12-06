
import sqlite3
import json

from pathlib import Path
from datetime import datetime, timezone


# Database location: project root
BASE_DIR = Path(__file__).resolve().parents[2]
DATABASE_PATH = BASE_DIR / "audit_history.db"


def get_connection():
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_db():
    connection = get_connection()

    try:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS audit_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                filename TEXT NOT NULL,
                total_calls INTEGER NOT NULL,
                results_json TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)

        connection.commit()

    finally:
        connection.close()


def save_audit(filename, results):
    connection = get_connection()

    try:
        cursor = connection.execute(
            """
            INSERT INTO audit_history
            (filename, total_calls, results_json, created_at)
            VALUES (?, ?, ?, ?)
            """,
            (
                filename,
                len(results),
                json.dumps(results),
                datetime.now(timezone.utc).isoformat()
            )
        )

        connection.commit()
        return cursor.lastrowid

    finally:
        connection.close()


def get_audit_history():
    connection = get_connection()

    try:
        rows = connection.execute("""
            SELECT id, filename, total_calls, created_at
            FROM audit_history
            ORDER BY id DESC
        """).fetchall()

        return [dict(row) for row in rows]

    finally:
        connection.close()


def get_audit_by_id(audit_id):
    connection = get_connection()

    try:
        row = connection.execute(
            """
            SELECT *
            FROM audit_history
            WHERE id = ?
            """,
            (audit_id,)
        ).fetchone()

        if row is None:
            return None

        result = dict(row)
        result["results"] = json.loads(result.pop("results_json"))

        return result

    finally:
        connection.close()
def get_dashboard_metrics():
    connection = get_connection()

    try:
        rows = connection.execute("""
            SELECT id, results_json
            FROM audit_history
            ORDER BY id DESC
        """).fetchall()

        total_calls = 0
        safe_calls = 0
        violation_calls = 0
        review_calls = 0
        recent_results = []

        for row in rows:
            audit_results = json.loads(row["results_json"])

            for result in audit_results:
                total_calls += 1

                status = result.get("status")

                if status == "SAFE":
                    safe_calls += 1
                elif status == "VIOLATION":
                    violation_calls += 1
                elif status == "REVIEW_REQUIRED":
                    review_calls += 1

                # Keep the latest 10 call results
                if len(recent_results) < 10:
                    recent_results.append({
                        "call_id": result.get("call_id", "Unknown"),
                        "status": status,
                        "violations": result.get("violations", []),
                        "review_items": result.get("review_items", []),
                        "audit_id": row["id"]
                    })

        return {
            "total_calls": total_calls,
            "safe_calls": safe_calls,
            "violation_calls": violation_calls,
            "review_calls": review_calls,
            "results": recent_results
        }

    finally:
        connection.close()
