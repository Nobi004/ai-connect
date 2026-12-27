"""SQLite store: run-once save of claim records."""

import datetime
import json
import sqlite3
from pathlib import Path

from . import config

_conn = None


def _connect():
    global _conn
    if _conn is None:
        _conn = sqlite3.connect(str(config.DB_PATH), check_same_thread=False)
        _conn.execute(
            """
            CREATE TABLE IF NOT EXISTS claim_records (
                form_id TEXT PRIMARY KEY,
                fields TEXT NOT NULL,
                saved_at TEXT NOT NULL
            )
            """
        )
        _conn.commit()
    return _conn


def save_claim_record(form_id: str, fields: dict):
    """Insert a claim record once.

    Returns (record, already_saved). A repeat insert returns the saved
    record with already_saved=True and writes nothing new.
    """
    conn = _connect()
    row = conn.execute(
        "SELECT fields FROM claim_records WHERE form_id = ?", (form_id,)
    ).fetchone()
    if row:
        return (
            {"form_id": form_id, "fields": json.loads(row[0]), "already_saved": True},
            True,
        )
    saved_at = datetime.datetime.utcnow().isoformat()
    conn.execute(
        "INSERT INTO claim_records (form_id, fields, saved_at) VALUES (?, ?, ?)",
        (form_id, json.dumps(fields), saved_at),
    )
    conn.commit()
    return (
        {"form_id": form_id, "fields": fields, "saved_at": saved_at, "already_saved": False},
        False,
    )


def get_claim_record(form_id: str):
    """Return the saved record for a form, or {"exists": false} if none exists."""
    conn = _connect()
    row = conn.execute(
        "SELECT fields, saved_at FROM claim_records WHERE form_id = ?", (form_id,)
    ).fetchone()
    if not row:
        return {"form_id": form_id, "exists": False}
    return {"form_id": form_id, "exists": True, "fields": json.loads(row[0]), "saved_at": row[1]}
