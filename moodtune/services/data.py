from __future__ import annotations

import json
import os
from typing import Any

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TRACKS_PATH = os.path.join(BASE_DIR, "data", "tracks.json")
USER_TAGS_PATH = os.path.join(BASE_DIR, "data", "user_tags.json")

VALID_TAGS = ["明るい", "エモい", "切ない", "アゲアゲ", "感動", "エネルギッシュ", "落ち着く", "センチメンタル"]


def load_tracks() -> list[dict]:
    with open(TRACKS_PATH, "r", encoding="utf-8") as f:
        return json.load(f)["tracks"]


def load_user_tags() -> dict:
    with open(USER_TAGS_PATH, "r", encoding="utf-8") as f:
        return json.load(f)["user_tags"]


def save_user_tags(user_tags: dict) -> None:
    with open(USER_TAGS_PATH, "w", encoding="utf-8") as f:
        json.dump({"user_tags": user_tags}, f, ensure_ascii=False, indent=2)


def get_tags_for_track(track_id: str, user_id: str | None = None) -> list[str]:
    """曲のタグを取得。ログインユーザーのタグがあればそれを優先。"""
    if user_id:
        user_tags = load_user_tags()
        if user_id in user_tags and track_id in user_tags[user_id]:
            return user_tags[user_id][track_id]

    # デフォルトタグ（tracks.jsonから）
    tracks = load_tracks()
    for track in tracks:
        if track["spotify_id"] == track_id:
            return track.get("tags", [])
    return []


def set_tags_for_track(track_id: str, user_id: str, tags: list[str]) -> None:
    """ユーザーの曲タグを保存。"""
    user_tags = load_user_tags()
    if user_id not in user_tags:
        user_tags[user_id] = {}
    user_tags[user_id][track_id] = tags
    save_user_tags(user_tags)
