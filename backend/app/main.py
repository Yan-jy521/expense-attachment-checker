from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from starlette.middleware.sessions import SessionMiddleware

from app.config import settings
from app.routers import admin_checks, admin_config, auth, checks, portal, tickets

FRONTEND_DIST = Path(__file__).resolve().parents[2] / "frontend" / "dist"
FRONTEND_INDEX = FRONTEND_DIST / "index.html"

app = FastAPI(title="报销附件自查")

app.add_middleware(
    SessionMiddleware,
    secret_key=settings.secret_key,
    session_cookie="sid",
    same_site="lax",
    https_only=False,
)

app.include_router(auth.router)
app.include_router(admin_config.router)
app.include_router(portal.router)
app.include_router(checks.router)
app.include_router(tickets.router)
app.include_router(admin_checks.router)


@app.get("/api/health")
def health():
    return {"status": "ok"}


if (FRONTEND_DIST / "assets").is_dir():
    app.mount(
        "/assets",
        StaticFiles(directory=str(FRONTEND_DIST / "assets")),
        name="assets",
    )


def _index_response() -> FileResponse:
    # index.html 带 hash 引用，必须每次校验，避免手机缓存旧版本导致白屏
    resp = FileResponse(FRONTEND_INDEX)
    resp.headers["Cache-Control"] = "no-cache, must-revalidate"
    return resp


@app.get("/", include_in_schema=False)
def index():
    if FRONTEND_INDEX.is_file():
        return _index_response()
    return RedirectResponse("/docs")


@app.get("/{full_path:path}", include_in_schema=False)
def spa_fallback(full_path: str):
    if full_path.startswith("api/"):
        raise HTTPException(status_code=404)
    if not FRONTEND_INDEX.is_file():
        raise HTTPException(status_code=404, detail="前端尚未构建：在 frontend 目录执行 npm run build")
    target = FRONTEND_DIST / full_path
    if full_path and target.is_file():
        return FileResponse(target)
    return _index_response()
