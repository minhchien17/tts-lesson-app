"""Creates the SQLite database and talks to it."""

import sqlite3
from pathlib import Path

SCHEMA_FILE = Path(__file__).with_name("schema.sql")


def connect(database_path):
    connection = sqlite3.connect(database_path)
    connection.row_factory = sqlite3.Row  # lets us use row["text"] instead of row[1]
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def init_db(database_path):
    Path(database_path).parent.mkdir(parents=True, exist_ok=True)
    with connect(database_path) as connection:
        connection.executescript(SCHEMA_FILE.read_text(encoding="utf-8"))
        # Libraries made with an older version of the app: add new columns.
        columns = {row["name"] for row in connection.execute("PRAGMA table_info(speeches)")}
        if "effect" not in columns:
            connection.execute("ALTER TABLE speeches ADD COLUMN effect TEXT NOT NULL DEFAULT 'none'")


def clean_tags(raw):
    """Turn 'Unit 5, listening ,Unit 5' into ['Unit 5', 'listening']."""
    seen, tags = set(), []
    for part in (raw or "").split(","):
        tag = " ".join(part.split())
        if tag and tag.lower() not in seen:
            seen.add(tag.lower())
            tags.append(tag)
    return tags


def set_tags(connection, speech_id, tags):
    connection.execute("DELETE FROM speech_tags WHERE speech_id = ?", (speech_id,))
    for tag in tags:
        connection.execute("INSERT OR IGNORE INTO tags (name) VALUES (?)", (tag,))
        tag_id = connection.execute(
            "SELECT id FROM tags WHERE name = ?", (tag,)
        ).fetchone()["id"]
        connection.execute(
            "INSERT OR IGNORE INTO speech_tags (speech_id, tag_id) VALUES (?, ?)",
            (speech_id, tag_id),
        )
    # Remove tags no speech uses any more.
    connection.execute(
        "DELETE FROM tags WHERE id NOT IN (SELECT tag_id FROM speech_tags)"
    )
