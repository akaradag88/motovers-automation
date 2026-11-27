# Motovers Automation

Independent automation project for producing and publishing automotive short-form videos to YouTube Shorts and Instagram Reels.

## Project principles

- Separate repository, credentials, and provider accounts from MinoMasal.
- Monthly automotive content calendar with a daily 19:00 (Europe/Istanbul) schedule check.
- Target cadence: one publication every 48 hours, measured from the last successful publication.
- Research-backed scripts and traceable image sources.
- Image usage rights must be verified; unknown rights block publication.
- Target video format: 60-80 seconds, vertical 9:16, 1080x1920.
- Automatic publishing is the intended final mode, enabled only after platform integrations and end-to-end tests are complete.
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

The initial healthcheck is local-only. It does not contact AI providers or social platforms and does not publish anything.

See [docs/architecture.md](docs/architecture.md) for the planned pipeline and safety rules.
