"""Initial Motovers application entry point.

This bootstrap deliberately performs no external API calls and never publishes.
"""

from __future__ import annotations

import argparse
import logging
from pathlib import Path
from typing import Any

import yaml
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[2]
SETTINGS_PATH = ROOT / "config" / "settings.yaml"


def load_settings() -> dict[str, Any]:
    """Load application settings from the repository config file."""
    load_dotenv(ROOT / ".env")
    with SETTINGS_PATH.open("r", encoding="utf-8") as settings_file:
        settings = yaml.safe_load(settings_file) or {}
    if not isinstance(settings, dict):
        raise ValueError("The settings file must contain a YAML mapping.")
    return settings


def configure_logging(level: str = "INFO") -> None:
    """Configure console logging."""
    logging.basicConfig(
        level=getattr(logging, level.upper(), logging.INFO),
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    )


def prepare_runtime_directories(settings: dict[str, Any]) -> None:
    """Create local runtime folders; all are excluded from Git."""
    for relative_path in settings.get("paths", {}).values():
        (ROOT / relative_path).mkdir(parents=True, exist_ok=True)


def healthcheck() -> int:
    settings = load_settings()
    configure_logging(settings.get("app", {}).get("log_level", "INFO"))
    prepare_runtime_directories(settings)
    logging.getLogger("motovers").info(
        "Bootstrap OK | environment=%s | timezone=%s | publish_interval_days=%s",
        settings.get("app", {}).get("environment", "unknown"),
        settings.get("app", {}).get("timezone", "unknown"),
        settings.get("schedule", {}).get("publish_interval_days", "unset"),
    )
    logging.getLogger("motovers").info(
        "No external services were contacted; no content was generated or published."
    )
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Motovers automation")
    parser.add_argument("command", choices=["healthcheck"], help="Safe diagnostic command")
    args = parser.parse_args()
    if args.command == "healthcheck":
        return healthcheck()
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
