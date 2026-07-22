from __future__ import annotations

import httpx
import os
from pathlib import Path
from dotenv import load_dotenv

# .env のパスを明示的に指定（moodtune/ 直下）
_env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(dotenv_path=_env_path)

SPOTIFY_API_BASE = "https://api.spotify.com/v1"
SPOTIFY_AUTH_BASE = "https://accounts.spotify.com"

CLIENT_ID = os.getenv("SPOTIFY_CLIENT_ID")
CLIENT_SECRET = os.getenv("SPOTIFY_CLIENT_SECRET")
REDIRECT_URI = os.getenv("SPOTIFY_REDIRECT_URI", "http://127.0.0.1:8000/callback")


def get_auth_url(state: str = "") -> str:
    """Spotify OAuth 認証URLを生成する。"""
    scopes = "user-library-read"
    params = (
        f"?response_type=code"
        f"&client_id={CLIENT_ID}"
        f"&scope={scopes}"
        f"&redirect_uri={REDIRECT_URI}"
        f"&state={state}"
    )
    return f"{SPOTIFY_AUTH_BASE}/authorize{params}"


async def exchange_code_for_token(code: str) -> dict:
    """認証コードをアクセストークンに交換する。"""
    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{SPOTIFY_AUTH_BASE}/api/token",
            data={
                "grant_type": "authorization_code",
                "code": code,
                "redirect_uri": REDIRECT_URI,
            },
            auth=(CLIENT_ID, CLIENT_SECRET),
        )
        response.raise_for_status()
        return response.json()


async def refresh_access_token(refresh_token: str) -> dict:
    """アクセストークンをリフレッシュする。"""
    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{SPOTIFY_AUTH_BASE}/api/token",
            data={
                "grant_type": "refresh_token",
                "refresh_token": refresh_token,
            },
            auth=(CLIENT_ID, CLIENT_SECRET),
        )
        response.raise_for_status()
        return response.json()


async def get_current_user(access_token: str) -> dict:
    """ログイン中のユーザー情報を取得する。"""
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{SPOTIFY_API_BASE}/me",
            headers={"Authorization": f"Bearer {access_token}"},
        )
        response.raise_for_status()
        return response.json()


async def get_saved_tracks(access_token: str, limit: int = 50) -> list[dict]:
    """ユーザーのお気に入り曲一覧を取得する（最大50件）。"""
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{SPOTIFY_API_BASE}/me/tracks",
            headers={"Authorization": f"Bearer {access_token}"},
            params={"limit": limit},
        )
        response.raise_for_status()
        data = response.json()
        return [
            {
                "spotify_id": item["track"]["id"],
                "title": item["track"]["name"],
                "artist": item["track"]["artists"][0]["name"],
                "album": item["track"]["album"]["name"],
                "duration_ms": item["track"]["duration_ms"],
                "jacket_url": (
                    item["track"]["album"]["images"][0]["url"]
                    if item["track"]["album"]["images"]
                    else ""
                ),
                "tags": [],
            }
            for item in data.get("items", [])
            if item.get("track")
        ]
