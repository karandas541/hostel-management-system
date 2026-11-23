"""FastAPI Application Entry Point for Hostel Management System REST API."""

import os
import sqlite3
from pathlib import Path
from fastapi import FastAPI, HTTPException, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

import config
from api.routers import (
    accountant,
    auth,
    guard,
    mess,
    owner,
    parent,
    student,
    warden,
)
from utils.authorization import AuthorizationError


def create_app() -> FastAPI:
    app = FastAPI(
        title="Hostel Management System API",
        version="2.0.0",
        description="RESTful API backend for Hostel Management System powering React.js SPA",
    )

    # Configure secure CORS from centralized configuration
    app.add_middleware(
        CORSMiddleware,
        allow_origins=config.ALLOWED_ORIGINS,
        allow_origin_regex=r"^https://.*\.trycloudflare\.com$" if not config.IS_PRODUCTION else None,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
        allow_headers=[
            "Content-Type",
            "Authorization",
            "X-Requested-With",
            "Accept",
            "Origin",
        ],
    )

    # Global Exception Handlers ensuring consistent JSON errors
    @app.exception_handler(AuthorizationError)
    async def authorization_exception_handler(request: Request, exc: AuthorizationError):
        return JSONResponse(
            status_code=status.HTTP_403_FORBIDDEN,
            content={"status": "error", "detail": str(exc)},
        )

    @app.exception_handler(ValueError)
    async def value_error_handler(request: Request, exc: ValueError):
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"status": "error", "detail": str(exc)},
        )

    @app.exception_handler(sqlite3.IntegrityError)
    async def integrity_error_handler(request: Request, exc: sqlite3.IntegrityError):
        return JSONResponse(
            status_code=status.HTTP_409_CONFLICT,
            content={"status": "error", "detail": "Data conflict or duplicate entry."},
        )

    # Health Check with database connectivity verification
    @app.get("/api/health", tags=["System"])
    def health_check():
        db_healthy = False
        try:
            import database
            conn = database.get_connection()
            conn.execute("SELECT 1;").fetchone()
            conn.close()
            db_healthy = True
        except Exception:
            db_healthy = False

        status_str = "healthy" if db_healthy else "degraded"
        return {
            "status": status_str,
            "database": "connected" if db_healthy else "disconnected",
            "environment": config.ENVIRONMENT,
            "service": "Hostel Management System REST API",
            "version": "2.0.0",
        }

    # Mount all domain REST routers
    app.include_router(auth.router)
    app.include_router(owner.router)
    app.include_router(warden.router)
    app.include_router(student.router)
    app.include_router(accountant.router)
    app.include_router(guard.router)
    app.include_router(mess.router)
    app.include_router(parent.router)

    # Mount compiled React SPA static assets and handle client-side routing fallback
    dist_dir = config.BASE_DIR / "frontend" / "dist"
    assets_dir = dist_dir / "assets"

    if assets_dir.exists():
        app.mount("/assets", StaticFiles(directory=str(assets_dir)), name="static_assets")

    @app.get("/{full_path:path}", include_in_schema=False)
    async def serve_spa_fallback(request: Request, full_path: str):
        # 1. Reject non-existent /api routes with 404 JSON (do NOT return index.html)
        if full_path.startswith("api/") or full_path == "api":
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"API endpoint '/{full_path}' does not exist.",
            )

        # 2. Reject missing static asset requests with 404 JSON (do NOT return index.html)
        static_extensions = (
            ".js", ".css", ".map", ".png", ".jpg", ".jpeg", ".gif",
            ".svg", ".ico", ".woff", ".woff2", ".ttf", ".eot",
        )
        if full_path.startswith("assets/") or full_path.endswith(static_extensions):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Static asset '/{full_path}' was not found.",
            )

        # 3. Serve root-level files from dist if present (e.g. favicon.ico, vite.svg)
        direct_file = dist_dir / full_path
        if full_path and direct_file.is_file():
            return FileResponse(str(direct_file))

        # 4. Return React index.html for all client-side SPA navigation routes
        index_file = dist_dir / "index.html"
        if index_file.exists():
            return FileResponse(str(index_file))

        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resource not found.",
        )

    return app


app = create_app()

if __name__ == "__main__":
    import uvicorn

    uvicorn.run("api.main:app", host=config.HOST, port=config.PORT, reload=not config.IS_PRODUCTION)
