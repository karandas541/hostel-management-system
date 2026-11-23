"""Student Portal API router."""

from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field

from api.dependencies import require_roles
from services import (
    attendance_service,
    complaint_service,
    fee_service,
    leave_service,
    mess_service,
    student_service,
)
from utils.authorization import resolve_student

router = APIRouter(prefix="/api/student", tags=["Student"])


class ApplyLeaveRequest(BaseModel):
    leave_type: str = Field(..., description="Leave or Outpass type")
    start_date: str = Field(..., description="YYYY-MM-DD or datetime string")
    end_date: str = Field(..., description="YYYY-MM-DD or datetime string")
    reason: str = Field(..., min_length=3)
    destination_address: Optional[str] = "Home"
    parent_contact: Optional[str] = None


class LodgeComplaintRequest(BaseModel):
    category: str = Field(..., min_length=2)
    description: str = Field(..., min_length=3)
    priority: Optional[str] = "Medium"


@router.get("/dashboard")
def get_student_dashboard(actor: dict = Depends(require_roles("student"))):
    """Retrieve personal student dashboard data (room, dues, complaints, attendance)."""
    data = student_service.get_student_dashboard_data(actor=actor)
    return {"status": "success", "data": data}


@router.get("/profile")
def get_student_profile(actor: dict = Depends(require_roles("student"))):
    """Retrieve detailed student profile."""
    try:
        pk, student_code = resolve_student(actor)
        student_data = student_service.get_student(student_code, actor=actor)
        if not student_data:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Student profile not found")
        return {"status": "success", "data": student_data}
    except Exception as err:
        if isinstance(err, HTTPException):
            raise
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(err))


@router.get("/fees")
def get_student_fees(actor: dict = Depends(require_roles("student"))):
    """Retrieve fee ledger, payment history, and pending balances."""
    fees = fee_service.get_all_fees(actor=actor)
    return {"status": "success", "data": fees}


@router.get("/attendance")
def get_student_attendance(actor: dict = Depends(require_roles("student"))):
    """Retrieve personal attendance records."""
    attendance = attendance_service.get_all_attendance(actor=actor)
    return {"status": "success", "data": attendance}


@router.get("/complaints")
def get_student_complaints(actor: dict = Depends(require_roles("student"))):
    """Retrieve complaints lodged by the student."""
    complaints = complaint_service.get_all_complaints(actor=actor)
    return {"status": "success", "data": complaints}


@router.post("/complaints")
def lodge_complaint(
    payload: LodgeComplaintRequest,
    actor: dict = Depends(require_roles("student")),
):
    """Lodge a new grievance or maintenance complaint."""
    try:
        pk, student_code = resolve_student(actor)
        success, message = complaint_service.add_complaint(
            student_id=student_code,
            category=payload.category,
            description=payload.description,
            priority=payload.priority or "Medium",
            actor=actor,
        )
        if not success:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=message)
        return {"status": "success", "message": message}
    except Exception as err:
        if isinstance(err, HTTPException):
            raise
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(err))


@router.get("/leaves")
def get_student_leaves(actor: dict = Depends(require_roles("student"))):
    """Retrieve history of student leave and outpass requests."""
    leaves = leave_service.get_all_leaves(actor=actor)
    return {"status": "success", "data": leaves}


@router.post("/leaves")
def apply_leave(
    payload: ApplyLeaveRequest,
    actor: dict = Depends(require_roles("student")),
):
    """Submit a new leave or outpass application."""
    try:
        pk, student_code = resolve_student(actor)
        success, message = leave_service.apply_leave(
            student_id=student_code,
            leave_type=payload.leave_type,
            start_date=payload.start_date,
            end_date=payload.end_date,
            reason=payload.reason,
            destination_address=payload.destination_address,
            parent_contact=payload.parent_contact,
            actor=actor,
        )
        if not success:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=message)
        return {"status": "success", "message": message}
    except Exception as err:
        if isinstance(err, HTTPException):
            raise
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(err))


@router.get("/mess-menu")
def get_student_mess_menu(actor: dict = Depends(require_roles("student"))):
    """Retrieve the weekly mess menu."""
    menu = mess_service.get_weekly_mess_menu(actor=actor)
    return {"status": "success", "data": menu}
