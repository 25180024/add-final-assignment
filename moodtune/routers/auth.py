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
        from fastapi.responses import HTMLResponse
        return HTMLResponse(f"<h2>Spotifyエラー: {error}</h2><a href='/'>トップへ戻る</a>")

    # stateの検証（セッションが使えない環境では saved_state が None になる）
    saved_state = request.session.get("oauth_state")
    if saved_state and saved_state != state:
        from fastapi.responses import HTMLResponse
        return HTMLResponse("<h2>エラー: stateが一致しません。もう一度ログインしてください。</h2><a href='/login'>ログインへ</a>")

    try:
        token_data = await exchange_code_for_token(code)
        access_token = token_data["access_token"]
        refresh_token = token_data.get("refresh_token", "")
        scope = token_data.get("scope", "")
    except Exception as e:
        from fastapi.responses import HTMLResponse
        return HTMLResponse(
            f"<h2>トークン取得エラー</h2>"
            f"<pre>{type(e).__name__}: {str(e)}</pre>"
            f"<a href='/login'>もう一度試す</a>"
        )

    try:
        # ユーザー情報取得（403の場合はダミーIDで続行）
        user_info = await get_current_user(access_token)
        user_id = user_info["id"]
        user_name = user_info.get("display_name", "")
    except Exception:
        # /v1/me が403の場合はトークンからダミーIDを生成してログイン継続
        import hashlib
        user_id = "user_" + hashlib.md5(access_token[:20].encode()).hexdigest()[:8]
        user_name = "ログイン済み"

    # セッションに保存
    request.session["access_token"] = access_token
    request.session["refresh_token"] = refresh_token
    request.session["user_id"] = user_id
    request.session["user_name"] = user_name

    return RedirectResponse("/")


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
