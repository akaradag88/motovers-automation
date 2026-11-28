"""SQLite persistence for the Motovers content and publication ledger."""

from __future__ import annotations

import sqlite3
from pathlib import Path

from motovers.main import ROOT, load_settings

SCHEMA = """
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS content_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    content_key TEXT NOT NULL UNIQUE,
    topic TEXT NOT NULL,
    category TEXT,
    angle TEXT,
    priority TEXT,
    editorial_status TEXT,
    production_note TEXT,
    sources_json TEXT,
    status TEXT NOT NULL DEFAULT 'planned'
        CHECK (status IN ('planned', 'researching', 'ready', 'approved', 'published', 'blocked')),
    planned_for TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS publications (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    content_id INTEGER REFERENCES content_items(id),
    platform TEXT NOT NULL
        CHECK (platform IN ('youtube_shorts', 'instagram_reels')),
    idempotency_key TEXT NOT NULL UNIQUE,
    status TEXT NOT NULL DEFAULT 'pending'
        CHECK (status IN ('pending', 'uploading', 'published', 'failed', 'unknown')),
    platform_post_id TEXT,
    published_at TEXT,
    last_error TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    UNIQUE(platform, platform_post_id)
);

CREATE INDEX IF NOT EXISTS idx_publications_status_time
    ON publications(status, published_at);

CREATE TABLE IF NOT EXISTS media_assets (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    content_id INTEGER NOT NULL REFERENCES content_items(id) ON DELETE CASCADE,
    source_url TEXT NOT NULL,
    local_path TEXT,
    downloaded_at TEXT,
    width INTEGER,
    height INTEGER,
    checksum_sha256 TEXT,
    rights_holder TEXT,
    license_name TEXT,
    permission_evidence TEXT,
    rights_review_status TEXT NOT NULL DEFAULT 'pending'
        CHECK (rights_review_status IN ('pending', 'approved', 'rejected', 'unknown')),
    created_at TEXT NOT NULL
);
"""


def database_path() -> Path:
    settings = load_settings()
    return ROOT / settings.get("paths", {}).get("database", "data/motovers.db")


def initialize_database() -> Path:
    """Create the local SQLite database, tables, and additive column migrations."""
    path = database_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(path) as connection:
        connection.executescript(SCHEMA)
        existing_columns = {
            row[1] for row in connection.execute("PRAGMA table_info(content_items)")
        }
        migrations = {
            "category": "TEXT",
            "angle": "TEXT",
            "priority": "TEXT",
            "editorial_status": "TEXT",
            "production_note": "TEXT",
            "sources_json": "TEXT",
        }
        for column, column_type in migrations.items():
            if column not in existing_columns:
                connection.execute(
                    f"ALTER TABLE content_items ADD COLUMN {column} {column_type}"
                )
    return path
