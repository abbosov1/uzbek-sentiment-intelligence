from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from redis.exceptions import RedisError
from sqlalchemy import text

from backend.app import analysis, auth, datasets
from backend.app.database import ROOT, Session
from ml.src.inference import predictor


@asynccontextmanager
async def lifespan(app):
    predictor()
    yield


app = FastAPI(
    title="Uzbek Sentiment Intelligence",
    version="1.0",
    docs_url="/api/docs",
    lifespan=lifespan,
)
for router in (auth.router, datasets.router, analysis.router):
    app.include_router(router)


@app.middleware("http")
async def headers(request: Request, call_next):
    raw_size = request.headers.get("content-length", "0")
    if not raw_size.isascii() or not raw_size.isdecimal() or len(raw_size) > 20:
        return JSONResponse({"detail": "So‘rov hajmi noto‘g‘ri."}, status_code=400)
    if request.url.path.startswith("/api/") and int(raw_size) > 11 * 1024**2:
        return JSONResponse({"detail": "Fayl hajmi 10 MB dan oshdi."}, status_code=413)
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "same-origin"
    if request.url.path.startswith("/api/"):
        response.headers["Cache-Control"] = "no-store"
    return response


@app.exception_handler(RedisError)
async def redis_error(request, exc):
    return JSONResponse({"detail": "Navbat servisi vaqtincha band."}, status_code=503)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/ready")
def ready():
    try:
        with Session() as db:
            db.execute(text("SELECT 1"))
        auth.redis_conn.ping()
        if not auth.redis_conn.exists("usi:worker"):
            raise RuntimeError("Worker unavailable")
        return {"status": "ready", "model": predictor().meta["version"], "worker": True}
    except Exception:
        raise HTTPException(503, "Servis tayyorlanmoqda.")


@app.get("/docs/design/")
def old_preview():
    return RedirectResponse("/")


site = ROOT / "frontend/out"
if site.is_dir():
    app.mount("/", StaticFiles(directory=site, html=True), name="frontend")
