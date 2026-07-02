from fastapi import APIRouter, Request
from fastapi.responses import RedirectResponse, JSONResponse
from services.spotify import get_auth_url, exchange_code_for_token, get_current_user
import secrets

router = APIRouter()


@router.get("/auth/login")
async def spotify_login(request: Request):
    """Spotify OAuth ログイン開始。"""
    state = secrets.token_hex(16)
    request.session["oauth_state"] = state
    return RedirectResponse(get_auth_url(state))


@router.get("/callback")
async def spotify_callback(request: Request, code: str = "", error: str = "", state: str = ""):
    """Spotify OAuth コールバック処理。"""
    if error:
        return RedirectResponse("/?error=spotify_auth_failed")

    # stateの検証
    saved_state = request.session.get("oauth_state")
    if not saved_state or saved_state != state:
        return RedirectResponse("/?error=invalid_state")

    try:
        token_data = await exchange_code_for_token(code)
        access_token = token_data["access_token"]
        refresh_token = token_data.get("refresh_token", "")

        # ユーザー情報取得
        user_info = await get_current_user(access_token)

        # セッションに保存
        request.session["access_token"] = access_token
        request.session["refresh_token"] = refresh_token
        request.session["user_id"] = user_info["id"]
        request.session["user_name"] = user_info.get("display_name", "")

        return RedirectResponse("/")
    except Exception as e:
        return RedirectResponse(f"/?error=token_exchange_failed")


@router.get("/auth/logout")
async def spotify_logout(request: Request):
    """ログアウト処理。"""
    request.session.clear()
    return RedirectResponse("/")


@router.get("/api/me")
async def get_me(request: Request):
    """ログイン状態とユーザー情報を返す。"""
    access_token = request.session.get("access_token")
    if not access_token:
        return JSONResponse({"logged_in": False})

    return JSONResponse({
        "logged_in": True,
        "user_id": request.session.get("user_id"),
        "user_name": request.session.get("user_name"),
    })
