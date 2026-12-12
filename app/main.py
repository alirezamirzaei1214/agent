"""FastAPI entry point — Part 2 adds the full business API under /api."""
from fastapi import FastAPI
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from app.api.router import api_router
from app.config import get_settings
from app.core.logging import setup_logging
from app.db.session import create_all

setup_logging()


def build_app() -> FastAPI:
    app = FastAPI(title="Clinic Platform", version="0.2.0",
                  description="Beauty clinic booking and front-desk platform")
    create_all()
    app.include_router(api_router, prefix="/api")
    from app.api.demo import router as demo_router
    app.include_router(demo_router)  # mounts /demo and /api/public/* (own paths)
    import os
    static_dir = os.path.join(os.path.dirname(__file__), "static")
    os.makedirs(static_dir, exist_ok=True)
    app.mount("/static", StaticFiles(directory=static_dir), name="static")

    @app.get("/health")
    def health():
        return JSONResponse({"ok": True, "env": get_settings().ENV})

    @app.get("/")
    def root():
        return JSONResponse({"ok": True, "docs": "/docs", "api": "/api"})

    @app.exception_handler(Exception)
    async def unhandled(request, exc):
        return JSONResponse(
            status_code=500,
            content={"code": "internal_error", "message": "Internal server error"},
        )

    return app


app = build_app()
