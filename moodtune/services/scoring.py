from __future__ import annotations

import random
from services.data import load_tracks, load_user_tags, get_tags_for_track


def score_tracks(selected_moods: list[str], user_id: str | None = None) -> list[dict]:
    """
    選択された気分タグに基づいてスコアリングし、曲リストを返す。
    - スコア0の曲は除外
    - 同スコアはランダム順
    - ログインユーザーはユーザータグを優先使用
    """
    tracks = load_tracks()
    scored = []

    for track in tracks:
        tags = get_tags_for_track(track["spotify_id"], user_id)
        score = sum(1 for mood in selected_moods if mood in tags)
        if score > 0:
            scored.append({**track, "_score": score})

    # 同スコアをシャッフルしてからスコア降順ソート
    random.shuffle(scored)
    scored.sort(key=lambda t: t["_score"], reverse=True)

    # _score キーを除いて返す
    return [{k: v for k, v in t.items() if k != "_score"} for t in scored]


def score_user_tracks(tracks: list[dict], selected_moods: list[str], user_id: str) -> list[dict]:
    """
    ログインユーザーのお気に入り曲に対してスコアリングする。
    ユーザータグがない曲はスコア0として除外。
    """
    user_tags_all = load_user_tags()
    user_tracks_tags = user_tags_all.get(user_id, {})

    scored = []
    for track in tracks:
        track_id = track["spotify_id"]
        tags = user_tracks_tags.get(track_id, track.get("tags", []))
        score = sum(1 for mood in selected_moods if mood in tags)
        if score > 0:
            scored.append({**track, "_score": score})

    random.shuffle(scored)
    scored.sort(key=lambda t: t["_score"], reverse=True)

    return [{k: v for k, v in t.items() if k != "_score"} for t in scored]
