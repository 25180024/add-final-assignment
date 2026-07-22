from __future__ import annotations

from typing import List
from fastapi import APIRouter, Request, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from services.scoring import score_tracks
from services.data import VALID_TAGS

router = APIRouter()


class SuggestRequest(BaseModel):
    moods: List[str]


@router.post("/api/suggest")
async def suggest_tracks(body: SuggestRequest, request: Request):
    """
    選択された気分タグに合う曲をスコアリングして返す。
    """
    if not body.moods:
        raise HTTPException(status_code=400, detail="気分タグを1つ以上選択してください")

    invalid = [m for m in body.moods if m not in VALID_TAGS]
    if invalid:
        raise HTTPException(status_code=400, detail=f"無効なタグ: {invalid}")

    user_id = request.session.get("user_id")
    results = score_tracks(body.moods, user_id)

    return JSONResponse({
        "moods": body.moods,
        "count": len(results),
        "tracks": results,
    })
