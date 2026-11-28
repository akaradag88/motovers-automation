"""Authorize Motovers to access and upload videos to the configured YouTube account.

This module only obtains and stores OAuth credentials. It does not upload videos.
"""

from __future__ import annotations

import logging
from pathlib import Path

from google.auth.exceptions import RefreshError
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow

ROOT = Path(__file__).resolve().parents[2]
CLIENT_FILE = ROOT / "secrets" / "youtube_oauth_client.json"
TOKEN_FILE = ROOT / "secrets" / "youtube_token.json"
SCOPES = [
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/youtube.readonly",
]

LOGGER = logging.getLogger("motovers.youtube_auth")


def authorize() -> Credentials:
    """Load, refresh, or interactively create YouTube OAuth credentials."""
    if not CLIENT_FILE.is_file():
        raise FileNotFoundError(
            f"OAuth client file not found: {CLIENT_FILE}. "
            "Place the downloaded Desktop app JSON in the secrets folder."
        )

    credentials = None
    if TOKEN_FILE.is_file():
        credentials = Credentials.from_authorized_user_file(
            str(TOKEN_FILE), SCOPES
        )

    granted_scopes = set(credentials.scopes or []) if credentials else set()
    missing_scopes = set(SCOPES) - granted_scopes

    if credentials and not missing_scopes and credentials.valid:
        LOGGER.info("Existing YouTube OAuth credentials are valid and include all required scopes.")
        return credentials

    # A refresh token cannot add newly requested scopes. Re-consent is required.
    if credentials and missing_scopes:
        LOGGER.info("Additional YouTube permission required; starting OAuth consent again.")

    elif credentials and credentials.expired and credentials.refresh_token:
        try:
            credentials.refresh(Request())
            refreshed_scopes = set(credentials.scopes or [])
            if set(SCOPES).issubset(refreshed_scopes):
                TOKEN_FILE.write_text(credentials.to_json(), encoding="utf-8")
                LOGGER.info("YouTube OAuth credentials refreshed successfully.")
                return credentials
            LOGGER.info("Refreshed credentials do not include all required scopes; re-consent required.")
        except RefreshError:
            LOGGER.warning("Stored refresh token could not be refreshed; reauthorization required.")

    flow = InstalledAppFlow.from_client_secrets_file(
        str(CLIENT_FILE), SCOPES
    )
    credentials = flow.run_local_server(
        host="localhost",
        port=0,
        access_type="offline",
        prompt="consent",
        authorization_prompt_message="Tarayıcıda Google hesabınızla oturum açıp Motovers erişimine izin verin.",
        success_message="Motovers YouTube yetkilendirmesi tamamlandı. Bu pencereyi kapatabilirsiniz.",
    )

    TOKEN_FILE.write_text(credentials.to_json(), encoding="utf-8")
    LOGGER.info("YouTube OAuth authorization completed.")
    LOGGER.info("Credential file saved locally at: %s", TOKEN_FILE)
    LOGGER.info("No video was uploaded.")
    return credentials


def main() -> int:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    )
    try:
        authorize()
    except Exception as exc:
        LOGGER.error("YouTube authorization failed: %s", exc)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
