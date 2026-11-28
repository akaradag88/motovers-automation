# Motovers Automation

Independent automation project for producing and publishing automotive short-form videos to YouTube Shorts and Instagram Reels.

## Project principles

- Separate repository, credentials, and provider accounts from MinoMasal.
- Monthly automotive content calendar with a daily 19:00 (Europe/Istanbul) schedule check.
- Target cadence: one publication every 48 hours, measured from the last successful publication.
- Research-backed scripts and traceable image sources.
- Image usage rights must be verified; unknown rights block publication.
- Target video format: 60-80 seconds, vertical 9:16, 1080x1920.
- Publishing remains disabled until platform integrations and end-to-end tests are complete.
- Duplicate publication prevention and reconciliation of ambiguous platform responses are mandatory.

## Initial setup

Use Python 3.11 or newer.

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
$env:PYTHONPATH = "src"
python -m motovers.main healthcheck
```

## YouTube connection checks

The OAuth client JSON and token must remain in the local `secrets/` folder and must never be committed.

```powershell
python -m motovers.youtube_auth
python -m motovers.youtube_channel
```

## Local database and cadence check

```powershell
python -m motovers.scheduler
```

This command creates the local SQLite database if needed and reports whether the next 48-hour publication slot is due based on the most recent successful publication record. It does not publish anything.

Runtime data, including the SQLite database, stays local and is excluded from Git.

See [docs/architecture.md](docs/architecture.md) for the pipeline and safety rules.
