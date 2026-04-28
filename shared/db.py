"""SQLite registry for kids learning cards.

Each generated card is registered here with metadata + paths to its
HTML / image / audio assets. The DB lives at
`<project_root>/cards.db` and is auto-created on first use.

Usage:
    from db import register, list_cards, get_card

    register(
        type="english", subject="apple", age_band="5-7",
        html_path="english-card/output/apple.html",
        image_path="english-card/output/apple.png",
        audio_dir="english-card/output/audio",
        metadata={"ipa": "/ˈæpəl/", "zh": "苹果", "phonics": ["a", "pp", "le"]},
    )

    for c in list_cards(type="english"):
        print(c["subject"], c["html_path"])
"""
from __future__ import annotations

import json
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Any

DB_PATH = Path(__file__).resolve().parent.parent / "cards.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS cards (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    type        TEXT NOT NULL,
    subject     TEXT NOT NULL,
    age_band    TEXT,
    html_path   TEXT NOT NULL,
    image_path  TEXT,
    audio_dir   TEXT,
    metadata    TEXT,
    created_at  TIMESTAMP NOT NULL,
    updated_at  TIMESTAMP NOT NULL,
    UNIQUE(type, subject)
);
CREATE INDEX IF NOT EXISTS idx_cards_type ON cards(type);
CREATE INDEX IF NOT EXISTS idx_cards_subject ON cards(subject);
"""


def _connect() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.executescript(SCHEMA)
    return conn


def _row_to_dict(row: sqlite3.Row) -> dict[str, Any]:
    d = dict(row)
    if d.get("metadata"):
        try:
            d["metadata"] = json.loads(d["metadata"])
        except json.JSONDecodeError:
            pass
    return d


def register(
    *,
    type: str,
    subject: str,
    age_band: str | None,
    html_path: str | Path,
    image_path: str | Path | None = None,
    audio_dir: str | Path | None = None,
    metadata: dict | None = None,
) -> int:
    """Register or update a card. Returns card id.

    Paths stored as project-root-relative when possible, for portability.
    """
    project_root = DB_PATH.parent

    def _rel(p: str | Path | None) -> str | None:
        if p is None:
            return None
        p = Path(p)
        try:
            return str(p.resolve().relative_to(project_root))
        except ValueError:
            return str(p)

    html_rel = _rel(html_path)
    image_rel = _rel(image_path)
    audio_rel = _rel(audio_dir)
    meta_json = json.dumps(metadata or {}, ensure_ascii=False)
    now = datetime.now().isoformat(timespec="seconds")

    with _connect() as conn:
        cur = conn.execute(
            "SELECT id FROM cards WHERE type=? AND subject=?", (type, subject)
        )
        row = cur.fetchone()
        if row:
            conn.execute(
                """UPDATE cards SET age_band=?, html_path=?, image_path=?,
                    audio_dir=?, metadata=?, updated_at=? WHERE id=?""",
                (age_band, html_rel, image_rel, audio_rel, meta_json, now, row["id"]),
            )
            return row["id"]
        cur = conn.execute(
            """INSERT INTO cards (type, subject, age_band, html_path, image_path,
                audio_dir, metadata, created_at, updated_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (type, subject, age_band, html_rel, image_rel, audio_rel, meta_json, now, now),
        )
        return cur.lastrowid


def list_cards(type: str | None = None) -> list[dict[str, Any]]:
    with _connect() as conn:
        if type:
            rows = conn.execute(
                "SELECT * FROM cards WHERE type=? ORDER BY created_at DESC", (type,)
            ).fetchall()
        else:
            rows = conn.execute(
                "SELECT * FROM cards ORDER BY type, created_at DESC"
            ).fetchall()
    return [_row_to_dict(r) for r in rows]


def get_card(type: str, subject: str) -> dict[str, Any] | None:
    with _connect() as conn:
        row = conn.execute(
            "SELECT * FROM cards WHERE type=? AND subject=?", (type, subject)
        ).fetchone()
    return _row_to_dict(row) if row else None


def delete_card(type: str, subject: str) -> bool:
    """Delete a card from the registry. Does NOT delete files on disk."""
    with _connect() as conn:
        cur = conn.execute(
            "DELETE FROM cards WHERE type=? AND subject=?", (type, subject)
        )
        return cur.rowcount > 0


if __name__ == "__main__":
    cards = list_cards()
    print(f"Total cards: {len(cards)}")
    for c in cards:
        print(f"  [{c['type']}] {c['subject']} → {c['html_path']}")
