"""Security Guard Desk API router."""

from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field

from api.dependencies import require_roles
from services import guard_service

router = APIRouter(prefix="/api/guard", tags=["Security Guard Desk"])


class GateMovementRequest(BaseModel):
    student_code: str = Field(..., description="Student roll number or ID")
    action: str = Field(..., description="OUT or IN")
    remarks: Optional[str] = None


class VisitorEntryRequest(BaseModel):
    visitor_name: str = Field(..., min_length=2)
    visitor_phone: str = Field(..., min_length=5)
    purpose: str = Field(..., min_length=2)
    student_code: Optional[str] = None
    vehicle_number: Optional[str] = None
    id_proof_type: Optional[str] = "Aadhaar / ID"
    remarks: Optional[str] = None


class SecurityIncidentRequest(BaseModel):
    incident_type: str = Field(..., min_length=2)
    description: str = Field(..., min_length=3)
    student_code: Optional[str] = None
    severity: Optional[str] = "Medium"


class QuickDeliveryRequest(BaseModel):
    student_code: str
    courier_name: str
    package_type: str


class ShiftNoteRequest(BaseModel):
    note_text: str = Field(..., min_length=2)


@router.get("/stats")
def get_guard_stats(actor: dict = Depends(require_roles("guard", "admin", "owner"))):
    """Retrieve security gate statistics (inside, outside, active visitors)."""
    stats = guard_service.get_guard_dashboard_stats(actor=actor)
    return {"status": "success", "data": stats}


@router.get("/students-outside")
def get_students_outside(actor: dict = Depends(require_roles("guard", "admin", "owner"))):
    """List students currently checked out of the hostel."""
    students = guard_service.get_students_currently_outside(actor=actor)
    return {"status": "success", "data": students}


@router.get("/students-lookup")
def get_students_lookup(actor: dict = Depends(require_roles("guard", "admin", "owner"))):
    """Lookup student directory for gate verification."""
    students = guard_service.get_all_students_for_gate_lookup(actor=actor)
    return {"status": "success", "data": students}


@router.post("/gate-movement")
def record_gate_movement(
    payload: GateMovementRequest,
    actor: dict = Depends(require_roles("guard", "admin", "owner")),
):
    """Record student entry or exit through hostel gate."""
    success, message = guard_service.record_student_gate_movement(
        student_code=payload.student_code,
        action=payload.action,
        remarks=payload.remarks,
        actor=actor,
    )
    if not success:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=message)
    return {"status": "success", "message": message}


@router.get("/visitors")
def get_visitors(
    status_filter: str = Query("All", description="All, Active, or Checked Out"),
    actor: dict = Depends(require_roles("guard", "admin", "owner")),
):
    """List visitor logs and passes."""
    visitors = guard_service.get_visitor_logs(actor=actor, status_filter=status_filter)
    return {"status": "success", "data": visitors}


@router.post("/visitors")
def record_visitor(
    payload: VisitorEntryRequest,
    actor: dict = Depends(require_roles("guard", "admin", "owner")),
):
    """Register incoming guest/visitor entry."""
    success, message = guard_service.record_visitor_entry(
        visitor_name=payload.visitor_name,
        visitor_phone=payload.visitor_phone,
        purpose=payload.purpose,
        student_code=payload.student_code,
        vehicle_number=payload.vehicle_number,
        id_proof_type=payload.id_proof_type or "Aadhaar / ID",
        remarks=payload.remarks,
        actor=actor,
    )
    if not success:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=message)
    return {"status": "success", "message": message}


@router.post("/visitors/{visitor_id}/exit")
def mark_visitor_checkout(
    visitor_id: int,
    actor: dict = Depends(require_roles("guard", "admin", "owner")),
):
    """Mark visitor exit and close gate pass."""
    success, message = guard_service.mark_visitor_exit(visitor_id=visitor_id, actor=actor)
    if not success:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=message)
    return {"status": "success", "message": message}


@router.get("/incidents")
def get_incidents(actor: dict = Depends(require_roles("guard", "admin", "owner"))):
    """List logged security incidents."""
    incidents = guard_service.get_security_incidents(actor=actor)
    return {"status": "success", "data": incidents}


@router.post("/incidents")
def record_incident(
    payload: SecurityIncidentRequest,
    actor: dict = Depends(require_roles("guard", "admin", "owner")),
):
    """Log a gate incident or rule violation."""
    success, message = guard_service.record_security_incident(
        incident_type=payload.incident_type,
        description=payload.description,
        student_code=payload.student_code,
        severity=payload.severity or "Medium",
        actor=actor,
    )
    if not success:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=message)
    return {"status": "success", "message": message}


@router.post("/deliveries")
def record_delivery(
    payload: QuickDeliveryRequest,
    actor: dict = Depends(require_roles("guard", "admin", "owner")),
):
    """Record courier parcel receipt for student."""
    success, message = guard_service.record_quick_delivery(
        student_code=payload.student_code,
        courier_name=payload.courier_name,
        package_type=payload.package_type,
        actor=actor,
    )
    if not success:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=message)
    return {"status": "success", "message": message}


@router.get("/shift-notes")
def get_shift_notes(actor: dict = Depends(require_roles("guard", "admin", "owner"))):
    """Retrieve guard desk handover and shift notes."""
    notes = guard_service.get_guard_shift_notes(actor=actor)
    return {"status": "success", "data": notes}


@router.post("/shift-notes")
def add_shift_note(
    payload: ShiftNoteRequest,
    actor: dict = Depends(require_roles("guard", "admin", "owner")),
):
    """Save handover note for next security shift."""
    success, message = guard_service.save_guard_shift_note(
        note_text=payload.note_text,
        actor=actor,
    )
    if not success:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=message)
    return {"status": "success", "message": message}
