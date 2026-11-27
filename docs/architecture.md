# Motovers Automation Architecture

## Core boundaries

- This repository is independent from MinoMasal.
- Motovers must use credentials and provider accounts created specifically for Motovers.
- Never copy, read, log, or reuse MinoMasal secrets or tokens.
- Never commit API keys, OAuth tokens, credentials, or generated private data.
- The initial bootstrap makes no external API calls and cannot publish content.

## Content pipeline

1. Build and maintain a monthly automotive content calendar.
2. Check the calendar daily at 19:00 Europe/Istanbul.
3. Research each topic and verify factual claims against reliable sources.
4. Discover and download 10-15 relevant original vehicle images.
5. Record each image's source URL, download date, dimensions, checksum, rights holder, and license/permission evidence.
6. Block publication when image usage rights are unknown or insufficient.
7. Write a 60-80 second script divided into scenes that match the selected images.
8. Generate Turkish narration, subtitles, and a 9:16 1080x1920 video.
9. Publish to YouTube Shorts and Instagram Reels.
10. Record platform IDs and final publication state in a durable ledger.

## Scheduling and publication safety

The two-day interval is measured from the last successful publication timestamp, not from odd/even calendar dates. A daily scheduler check must not create a new video until the interval is satisfied.

Publication must be idempotent. If a platform request returns an ambiguous result, reconcile the platform state before retrying. Never blindly retry an uncertain publish request.

Automatic publishing is the target operating mode. It must remain disabled operationally until each platform integration has been configured with Motovers-specific credentials and its end-to-end tests have passed.

## Planned implementation phases

- Phase 1: repository foundation, configuration, logging, and safe healthcheck.
- Phase 2: database schema, monthly calendar, and 48-hour scheduler.
- Phase 3: research, source verification, image discovery, and rights tracking.
- Phase 4: script generation, Gemini narration, subtitles, and MoneyPrinterTurbo rendering.
- Phase 5: YouTube Shorts and Instagram Reels integrations, publication ledger, and reconciliation.
- Phase 6: scheduled automation, monitoring, recovery, and operational documentation.
