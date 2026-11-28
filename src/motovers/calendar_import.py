"""Import an editorial YAML calendar into SQLite without publishing anything."""

from __future__ import annotations

import argparse
import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import yaml

from motovers.database import database_path, initialize_database
from motovers.main import ROOT

DEFAULT_CALENDAR = ROOT / "content" / "calendar" / "2026-12.yaml"


def load_calendar(path: Path) -> tuple[str, list[dict[str, Any]]]:
    with path.open("r", encoding="utf-8") as calendar_file:
        calendar = yaml.safe_load(calendar_file) or {}

    if not isinstance(calendar, dict):
        raise ValueError("Calendar root must be a YAML mapping.")

    month = calendar.get("month")
    entries = calendar.get("entries")
    if not isinstance(month, str) or not isinstance(entries, list):
        raise ValueError("Calendar must contain a string 'month' and an 'entries' list.")

    validated: list[dict[str, Any]] = []
    seen_keys: set[str] = set()
    for index, entry in enumerate(entries, start=1):
        if not isinstance(entry, dict):
            raise ValueError(f"Calendar entry {index} must be a mapping.")

        date_value = entry.get("date")
        title = entry.get("title")
        category = entry.get("category", "uncategorized")
        if not isinstance(date_value, str) or not isinstance(title, str) or not title.strip():
            raise ValueError(f"Calendar entry {index} needs a date and non-empty title.")

        try:
            parsed_date = datetime.strptime(date_value, "%Y-%m-%d").date()
        except ValueError as exc:
            raise ValueError(f"Invalid date in calendar entry {index}: {date_value}") from exc

        if not date_value.startswith(month):
            raise ValueError(f"Entry date {date_value} does not belong to calendar month {month}.")

        content_key = f"motovers:{date_value}:{category}"
        if content_key in seen_keys:
            raise ValueError(f"Duplicate calendar entry key: {content_key}")
        seen_keys.add(content_key)

        sources = entry.get("sources", [])
        if not isinstance(sources, list) or not all(isinstance(item, str) for item in sources):
            raise ValueError(f"Sources for entry {index} must be a list of strings.")

        validated.append({
            "content_key": content_key,
            "topic": title.strip(),
            "category": str(category),
            "angle": entry.get("angle"),
            "priority": entry.get("priority"),
            "editorial_status": entry.get("status"),
            "production_note": entry.get("production_note"),
            "sources_json": json.dumps(sources, ensure_ascii=False),
            "planned_for": parsed_date.isoformat(),
        })

    return month, validated


def import_calendar(path: Path, apply: bool = False) -> dict[str, int | str]:
    month, entries = load_calendar(path)
    initialize_database()
    now = datetime.now(timezone.utc).isoformat()

    with sqlite3.connect(database_path()) as connection:
        existing = {
            row[0]
            for row in connection.execute(
                "SELECT content_key FROM content_items WHERE content_key LIKE ?",
                (f"motovers:{month}-%",),
            )
        }
        new_entries = [entry for entry in entries if entry["content_key"] not in existing]
        already_imported = len(entries) - len(new_entries)

        if apply:
            connection.executemany(
                """
                INSERT INTO content_items (
                    content_key, topic, category, angle, priority,
                    editorial_status, production_note, sources_json,
                    status, planned_for, created_at, updated_at
                ) VALUES (
                    :content_key, :topic, :category, :angle, :priority,
                    :editorial_status, :production_note, :sources_json,
                    'planned', :planned_for, :created_at, :updated_at
                )
                ON CONFLICT(content_key) DO NOTHING
                """,
                [
                    {**entry, "created_at": now, "updated_at": now}
                    for entry in new_entries
                ],
            )

    return {
        "month": month,
        "total_entries": len(entries),
        "new_entries": len(new_entries),
        "already_imported": already_imported,
        "applied": apply,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Import a Motovers editorial calendar.")
    parser.add_argument("--calendar", type=Path, default=DEFAULT_CALENDAR)
    parser.add_argument(
        "--apply",
        action="store_true",
        help="Write new calendar entries to SQLite. Without this flag, only preview.",
    )
    args = parser.parse_args()

    result = import_calendar(args.calendar, apply=args.apply)
    print("Takvim ayı:", result["month"])
    print("Toplam içerik:", result["total_entries"])
    print("Yeni kayıt:", result["new_entries"])
    print("Önceden aktarılmış:", result["already_imported"])
    print("İşlem:", "VERİTABANINA AKTARILDI" if result["applied"] else "DRY-RUN; DEĞİŞİKLİK YAPILMADI")
    print("Bu işlem hiçbir platformda yayın yapmaz.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
