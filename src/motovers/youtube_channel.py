"""Read-only verification of the connected Motovers YouTube channel."""

from __future__ import annotations

import logging

from googleapiclient.discovery import build

from motovers.youtube_auth import authorize


def verify_channel() -> int:
    credentials = authorize()
    youtube = build("youtube", "v3", credentials=credentials, cache_discovery=False)
    response = youtube.channels().list(
        part="snippet,statistics",
        mine=True,
        maxResults=5,
    ).execute()

    items = response.get("items", [])
    if not items:
        print("Bu Google hesabında erişilebilir bir YouTube kanalı bulunamadı.")
        return 1

    print(f"Erişilebilir kanal sayısı: {len(items)}")
    for channel in items:
        snippet = channel.get("snippet", {})
        statistics = channel.get("statistics", {})
        print(f"Kanal adı: {snippet.get('title', 'Bilinmiyor')}")
        print(f"Kanal ID: {channel.get('id', 'Bilinmiyor')}")
        print(f"Abone sayısı: {statistics.get('subscriberCount', 'Gizli')}")
        print("-" * 40)

    print("Salt okunur kanal kontrolü tamamlandı. Video yüklenmedi veya yayınlanmadı.")
    return 0


def main() -> int:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s | %(message)s")
    try:
        return verify_channel()
    except Exception as exc:
        logging.error("YouTube kanal kontrolü başarısız: %s", exc)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
