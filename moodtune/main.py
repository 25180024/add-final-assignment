from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from starlette.middleware.sessions import SessionMiddleware
from dotenv import load_dotenv
import os

from routers import auth, tracks, suggest

load_dotenv()

app = FastAPI(title="MoodTune")

# セッションミドルウェア
app.add_middleware(
    SessionMiddleware,
    secret_key=os.getenv("SECRET_KEY", "dev-secret-key-change-in-production"),
)

# ルーター登録
app.include_router(auth.router)
app.include_router(tracks.router)
app.include_router(suggest.router)

# 静的ファイル配信
app.mount("/static", StaticFiles(directory="static"), name="static")


@app.get("/")
async def root():
    return FileResponse("static/index.html")


@app.get("/suggest")
async def suggest_page():
    return FileResponse("static/suggest.html")


@app.get("/register")
async def register_page():
    return FileResponse("static/register.html")


@app.get("/login")
async def login_page():
    return FileResponse("static/login.html")
