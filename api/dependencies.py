"""Authentication, RBAC and CSRF protection dependencies for FastAPI routes."""

import os
from typing import Optional
from fastapi import Cookie, Depends, Header, HTTPException, Request, status
import config
from utils.authorization import (
    AuthorizationError,
    _active_sessions,
    load_actor,
    require_role,
)

# Permitted frontend origins for CORS and CSRF validation (dynamically loaded from config)
ALLOWED_ORIGINS = set(config.ALLOWED_ORIGINS)


def is_origin_allowed(origin: str) -> bool:
    """Validate origin against configured origins and temporary quick tunnels in development."""
    clean = origin.rstrip("/")
    if clean in ALLOWED_ORIGINS:
        return True
    # In development mode, allow temporary Cloudflare Quick Tunnels (*.trycloudflare.com)
    if not config.IS_PRODUCTION and clean.endswith(".trycloudflare.com"):
        return True
    return False


def verify_csrf(
    request: Request,
    session_token: Optional[str] = Cookie(None),
    authorization: Optional[str] = Header(None),
):
    """CSRF defense-in-depth: Validate Origin/Referer for state-changing cookie requests."""
    # Safe methods do not mutate state
    if request.method in ("GET", "HEAD", "OPTIONS"):
        return
    # Requests using Authorization Bearer header without cookies cannot be forged via browser forms
    if authorization and not session_token:
        return
    # For cookie-based state mutations, validate Origin or Referer header
    origin = request.headers.get("origin")
    if origin:
        if not is_origin_allowed(origin):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="CSRF validation failed: Request origin is not permitted.",
            )
        return

    referer = request.headers.get("referer")
    if referer:
        from urllib.parse import urlsplit
        parts = urlsplit(referer)
        ref_origin = f"{parts.scheme}://{parts.netloc}".rstrip("/")
        if not is_origin_allowed(ref_origin):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="CSRF validation failed: Request referer is not permitted.",
            )
        return

    # Reject state-changing cookie requests missing both Origin and Referer
    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="CSRF validation failed: Missing Origin or Referer header on cookie-authenticated request.",
    )


def get_session_token(
    session_token: Optional[str] = Cookie(None),
    authorization: Optional[str] = Header(None),
) -> str:
    """Extract session token from HttpOnly cookie or Authorization: Bearer header."""
    if session_token:
        return session_token.strip()
    if authorization:
        parts = authorization.strip().split()
        if len(parts) == 2 and parts[0].lower() == "bearer":
            return parts[1].strip()
        if len(parts) == 1:
            return parts[0].strip()
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Authentication required. Please sign in.",
        headers={"WWW-Authenticate": "Bearer"},
    )


def get_current_actor(
    token: str = Depends(get_session_token),
    _csrf: None = Depends(verify_csrf),
) -> dict:
    """Validate session token, check CSRF, and return authoritative, database-verified actor dict."""
    user_id = _active_sessions.get(token)
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Session has expired or is invalid. Please sign in again.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    try:
        actor = load_actor({"id": user_id, "session_token": token})
        return actor
    except AuthorizationError as err:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(err),
            headers={"WWW-Authenticate": "Bearer"},
        )


def require_roles(*allowed_roles: str):
    """Factory dependency to enforce strict RBAC on endpoints."""
    def role_dependency(actor: dict = Depends(get_current_actor)) -> dict:
        try:
            return require_role(actor, *allowed_roles)
        except AuthorizationError as err:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=str(err),
            )
    return role_dependency
