"""Read-only publication cadence checks for the 48-hour Motovers schedule."""

from __future__ import annotations

import sqlite3
from datetime import datetime, timedelta, timezone

from motovers.database import database_path, initialize_database
from motovers.main import load_settings


def get_schedule_status(now: datetime | None = None) -> dict[str, object]:
    """Return whether a new publication slot is due; never publishes content."""
    initialize_database()
    settings = load_settings()
    interval_days = int(settings.get("schedule", {}).get("publish_interval_days", 2))
    interval = timedelta(days=interval_days)
    current = now or datetime.now(timezone.utc)
    if current.tzinfo is None:
        raise ValueError("now must be timezone-aware")

    with sqlite3.connect(database_path()) as connection:
        row = connection.execute(
            """
            SELECT MAX(published_at)
            FROM publications
            WHERE status = 'published' AND published_at IS NOT NULL
            """
        ).fetchone()

    last_value = row[0] if row else None
    if not last_value:
        return {
            "due": True,
            "reason": "No successful publication is recorded yet.",
            "last_published_at": None,
            "next_eligible_at": None,
            "remaining_seconds": 0,
            "interval_hours": interval.total_seconds() / 3600,
        }

    last_published = datetime.fromisoformat(last_value.replace("Z", "+00:00"))
    if last_published.tzinfo is None:
        last_published = last_published.replace(tzinfo=timezone.utc)
    eligible_at = last_published + interval
    remaining = max(0, int((eligible_at - current).total_seconds()))

    return {
        "due": remaining == 0,
        "reason": "48-hour interval has elapsed." if remaining == 0 else "Waiting for the 48-hour interval.",
        "last_published_at": last_published.isoformat(),
        "next_eligible_at": eligible_at.isoformat(),
        "remaining_seconds": remaining,
        "interval_hours": interval.total_seconds() / 3600,
    }


def main() -> int:
    status = get_schedule_status()
    print("Yayın zamanı geldi mi:", "Evet" if status["due"] else "Hayır")
    print("Kontrol:", status["reason"])
    print("Aralık (saat):", status["interval_hours"])
    if status["last_published_at"]:
        print("Son başarılı yayın:", status["last_published_at"])
        print("Sonraki uygun zaman:", status["next_eligible_at"])
        remaining = int(status["remaining_seconds"])
        hours, seconds = divmod(remaining, 3600)
        minutes = seconds // 60
        print(f"Kalan süre: {hours} saat {minutes} dakika")
    else:
        print("Henüz başarılı yayın kaydı yok; ilk yayın slotu uygun.")
    print("Bu kontrol yalnızca veritabanını okur; hiçbir platformda yayın yapmaz.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
