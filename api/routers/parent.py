"""Parent Portal API router."""

from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field

from api.dependencies import require_roles
from services import parent_service

router = APIRouter(prefix="/api/parent", tags=["Parent"])


class ParentLeaveConsentRequest(BaseModel):
    leave_type: str = Field(..., description="Leave or Outpass type")
    start_date: str = Field(..., description="YYYY-MM-DD or timestamp")
    end_date: str = Field(..., description="YYYY-MM-DD or timestamp")
    reason: str = Field(..., min_length=3)
    destination: Optional[str] = "Home Address"


class ParentWelfareConcernRequest(BaseModel):
    category: str = Field(..., min_length=2)
    description: str = Field(..., min_length=3)
    priority: Optional[str] = "Medium"


@router.get("/child-overview")
def get_child_overview(actor: dict = Depends(require_roles("parent"))):
    """Retrieve child's profile, room, in/out status, and key metrics."""
    overview = parent_service.get_parent_child_overview(actor=actor)
    return {"status": "success", "data": overview}


@router.get("/child-attendance")
def get_child_attendance(
    limit: int = Query(20, ge=1, le=100),
    actor: dict = Depends(require_roles("parent")),
):
    """Retrieve child's attendance log history."""
    attendance = parent_service.get_child_attendance_records(actor=actor, limit=limit)
    return {"status": "success", "data": attendance}


@router.get("/child-fees")
def get_child_fees(actor: dict = Depends(require_roles("parent"))):
    """Retrieve child's fee statements, dues, and payment history."""
    fees = parent_service.get_child_fee_statements(actor=actor)
    return {"status": "success", "data": fees}


@router.get("/child-leaves")
def get_child_leaves(actor: dict = Depends(require_roles("parent"))):
    """Retrieve child's leave and gatepass applications."""
    leaves = parent_service.get_child_leaves(actor=actor)
    return {"status": "success", "data": leaves}


@router.post("/leave-consent")
def submit_leave_consent(
    payload: ParentLeaveConsentRequest,
    actor: dict = Depends(require_roles("parent")),
):
    """Submit parent approval / consent for a student leave request."""
    success, message = parent_service.submit_parent_leave_consent(
        actor=actor,
        leave_type=payload.leave_type,
        start_date=payload.start_date,
        end_date=payload.end_date,
        reason=payload.reason,
        destination=payload.destination or "Home Address",
    )
    if not success:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=message)
    return {"status": "success", "message": message}


@router.get("/welfare-concerns")
def get_welfare_concerns(actor: dict = Depends(require_roles("parent"))):
    """List welfare concerns and feedback submitted by parent."""
    concerns = parent_service.get_parent_welfare_concerns(actor=actor)
    return {"status": "success", "data": concerns}


@router.post("/welfare-concerns")
def submit_welfare_concern(
    payload: ParentWelfareConcernRequest,
    actor: dict = Depends(require_roles("parent")),
):
    """Submit a student welfare concern directly to warden and administration."""
    success, message = parent_service.submit_parent_welfare_concern(
        actor=actor,
        category=payload.category,
        description=payload.description,
        priority=payload.priority or "Medium",
    )
    if not success:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=message)
    return {"status": "success", "message": message}
