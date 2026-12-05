
from urllib.parse import urlencode

import httpx

from app.core.config import settings


GITHUB_AUTHORIZE_URL = "https://github.com/login/oauth/authorize"
GITHUB_TOKEN_URL = "https://github.com/login/oauth/access_token"


def get_github_authorization_url(state: str) -> str:
    """Generate the GitHub authorization URL."""

    if not settings.GITHUB_CLIENT_ID:
        raise ValueError("GitHub Client ID is not configured")

    parameters = {
        "client_id": settings.GITHUB_CLIENT_ID,
        "redirect_uri": settings.GITHUB_REDIRECT_URI,
        "scope": "read:user user:email repo",
        "state": state,
    }

    return f"{GITHUB_AUTHORIZE_URL}?{urlencode(parameters)}"


async def exchange_github_code(code: str) -> dict:
    """Exchange an OAuth authorization code for a token and granted scopes."""

    if not settings.GITHUB_CLIENT_ID:
        raise ValueError("GitHub Client ID is not configured")

    if not settings.GITHUB_CLIENT_SECRET:
        raise ValueError("GitHub Client Secret is not configured")

    if not code:
        raise ValueError("Authorization code is required")

    payload = {
        "client_id": settings.GITHUB_CLIENT_ID,
        "client_secret": settings.GITHUB_CLIENT_SECRET,
        "code": code,
        "redirect_uri": settings.GITHUB_REDIRECT_URI,
    }

    headers = {
        "Accept": "application/json",
    }

    async with httpx.AsyncClient(timeout=20.0) as client:
        response = await client.post(
            GITHUB_TOKEN_URL,
            data=payload,
            headers=headers,
        )

        response.raise_for_status()
        token_data = response.json()

    if token_data.get("error"):
        raise ValueError("GitHub authorization failed")

    access_token = token_data.get("access_token")

    if not access_token:
        raise ValueError("GitHub authorization did not return an access token")

    granted_scopes = token_data.get("scope", "")

    return {
        "access_token": access_token,
        "scope": granted_scopes,
    }
