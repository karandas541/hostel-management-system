"""Authentication API router."""

import os
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Response, status
from pydantic import BaseModel, Field

import config
from api.dependencies import get_current_actor, get_session_token, verify_csrf
from services import auth_service
from utils.authorization import revoke_session

router = APIRouter(prefix="/api/auth", tags=["Authentication"])


class LoginRequest(BaseModel):
    username: str = Field(..., description="Login username")
    password: str = Field(..., description="Login password")


class CreateStudentCredentialsRequest(BaseModel):
    student_id: str
    username: str
    password: str
    is_active: bool = True


@router.post("/login")
def login(payload: LoginRequest, response: Response):
    """Authenticate user, issue session, and set HttpOnly session cookie."""
    success, result = auth_service.login_user(payload.username, payload.password)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=result if isinstance(result, str) else "Invalid credentials",
        )

    user_info = result
    token = user_info.get("session_token")

    secure_cookie = config.COOKIE_SECURE
    # Set secure HttpOnly session cookie
    response.set_cookie(
        key="session_token",
        value=token,
        httponly=True,
        samesite="lax",
        secure=secure_cookie,
        max_age=86400,  # 24 hours
        path="/",
    )

    return {
        "status": "success",
        "message": "Signed in successfully",
        "user": {
            "id": user_info["id"],
            "username": user_info["username"],
            "email": user_info["email"],
            "role": user_info["role"],
            "full_name": user_info.get("full_name"),
            "phone": user_info.get("phone"),
            "student_id": user_info.get("student_id"),
        },
        "token": token,  # Expose token for non-browser/testing clients
    }


@router.post("/logout")
def logout(
    response: Response,
    token: str = Depends(get_session_token),
    _csrf: None = Depends(verify_csrf),
):
    """Revoke session and clear session cookie."""
    revoke_session(token)
    response.delete_cookie(
        key="session_token",
        path="/",
        httponly=True,
        samesite="lax",
        secure=config.COOKIE_SECURE,
    )
    return {"status": "success", "message": "Signed out successfully"}


@router.get("/me")
def get_me(actor: dict = Depends(get_current_actor)):
    """Return currently authenticated actor details."""
    return {
        "status": "success",
        "user": {
            "id": actor["id"],
            "username": actor["username"],
            "email": actor["email"],
            "role": actor["role"],
            "full_name": actor.get("full_name"),
            "phone": actor.get("phone"),
            "student_id": actor.get("student_id"),
        },
    }


@router.post("/student-credentials")
def create_student_credentials(
    payload: CreateStudentCredentialsRequest,
    actor: dict = Depends(get_current_actor),
):
    """Admin-only endpoint to create/update student portal credentials."""
    try:
        success, message = auth_service.create_or_update_student_credentials(
            payload.student_id,
            payload.username,
            payload.password,
            actor=actor,
            is_active=payload.is_active,
        )
        if not success:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=message)
        return {"status": "success", "message": message}
    except Exception as err:
        if isinstance(err, HTTPException):
            raise
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(err))
