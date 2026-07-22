from __future__ import annotations

import random
from typing import List
import httpx
from fastapi import APIRouter, Request, HTTPException
from fastapi.responses import JSONResponse, Response
from pydantic import BaseModel
from services.data import load_tracks, get_tags_for_track, set_tags_for_track, VALID_TAGS
from services.spotify import get_saved_tracks

router = APIRouter()


class TagsRequest(BaseModel):
    tags: List[str]


@router.get("/api/tracks")
async def get_tracks(request: Request):
    """固定楽曲一覧を返す。"""
    tracks = load_tracks()
    user_id = request.session.get("user_id")
    # ユーザータグをマージして返す
    result = []
    for track in tracks:
        tags = get_tags_for_track(track["spotify_id"], user_id)
        result.append({**track, "tags": tags})
    return JSONResponse(result)


@router.get("/api/tracks/favorites")
async def get_favorite_tracks(request: Request):
    """
    ログインユーザー: Spotifyお気に入り曲を返す（失敗時は固定50曲）。
    未ログイン: 固定50曲をシャッフルして返す。
    """
    access_token = request.session.get("access_token")
    user_id = request.session.get("user_id")

    if access_token and user_id:
        try:
            spotify_tracks = await get_saved_tracks(access_token)
            if spotify_tracks:
                # Spotifyお気に入り曲が取得できた場合
                from services.data import load_user_tags
                user_tags_all = load_user_tags()
                user_tracks_tags = user_tags_all.get(user_id, {})
                result = []
                for track in spotify_tracks:
                    track_id = track["spotify_id"]
                    tags = user_tracks_tags.get(track_id, [])
                    result.append({**track, "tags": tags})
                return JSONResponse(result)
        except Exception:
            pass

        # Spotify APIが403等で失敗した場合: 固定50曲にユーザータグをマージして返す
        from services.data import load_user_tags
        fixed_tracks = load_tracks()
        random.shuffle(fixed_tracks)
        user_tags_all = load_user_tags()
        user_tracks_tags = user_tags_all.get(user_id, {})
        result = []
        for track in fixed_tracks:
            track_id = track["spotify_id"]
            # 登録済みタグがあれば優先、なければデフォルトタグ
            tags = user_tracks_tags.get(track_id, track.get("tags", []))
            result.append({**track, "tags": tags})
        return JSONResponse(result)

    # 未ログイン: 固定曲をシャッフル
    tracks = load_tracks()
    random.shuffle(tracks)
    return JSONResponse(tracks)


@router.get("/api/tracks/{track_id}/tags")
async def get_track_tags(track_id: str, request: Request):
    """曲のタグを返す。"""
    user_id = request.session.get("user_id")
    tags = get_tags_for_track(track_id, user_id)
    return JSONResponse({"track_id": track_id, "tags": tags})


@router.post("/api/tracks/{track_id}/tags")
async def set_track_tags(track_id: str, body: TagsRequest, request: Request):
    """タグを登録する（ログインユーザーのみ）。"""
    user_id = request.session.get("user_id")
    if not user_id:
        raise HTTPException(status_code=401, detail="ログインが必要です")

    # バリデーション
    invalid_tags = [t for t in body.tags if t not in VALID_TAGS]
    if invalid_tags:
        raise HTTPException(status_code=400, detail=f"無効なタグ: {invalid_tags}")
    if len(body.tags) > 5:
        raise HTTPException(status_code=400, detail="タグは最大5つまでです")

    set_tags_for_track(track_id, user_id, body.tags)
    return JSONResponse({"track_id": track_id, "tags": body.tags, "status": "ok"})


# Spotifyのジャケット画像が配信され得るCDNドメインのホワイトリスト。
# i.scdn.co: Web APIやOGPメタデータで返される標準の画像ホスト
# image-cdn-*.spotifycdn.com: oEmbed API (thumbnail_url) が返す画像ホスト
ALLOWED_IMAGE_HOSTS = (
    "https://i.scdn.co/",
    "https://image-cdn-ak.spotifycdn.com/",
    "https://image-cdn-fa.spotifycdn.com/",
)


@router.get("/api/image-proxy")
async def image_proxy(url: str):
    """
    Spotify画像をプロキシ経由で返す（CORS・mixed content回避）。
    """
    if not url.startswith(ALLOWED_IMAGE_HOSTS):
        raise HTTPException(status_code=400, detail="許可されていないURL")
    try:
        async with httpx.AsyncClient(timeout=10) as client:
            resp = await client.get(url)
            resp.raise_for_status()
            return Response(
                content=resp.content,
                media_type=resp.headers.get("content-type", "image/jpeg"),
                headers={"Cache-Control": "public, max-age=86400"},
            )
    except Exception:
        raise HTTPException(status_code=502, detail="画像の取得に失敗しました")
