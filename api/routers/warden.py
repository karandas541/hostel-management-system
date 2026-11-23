"""Warden (Admin) Dashboard API router."""

from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field

from api.dependencies import require_roles
from services import (
    attendance_service,
    complaint_service,
    leave_service,
    room_service,
    student_service,
)

router = APIRouter(prefix="/api/warden", tags=["Warden"])


class AddRoomRequest(BaseModel):
    room_number: str
    floor: int
    capacity: int
    room_type: Optional[str] = "Standard"
    block: Optional[str] = "Block A"


class AllocateRoomRequest(BaseModel):
    student_id: str
    room_number: str
    bed_number: Optional[str] = None


class DeallocateRoomRequest(BaseModel):
    student_id: str


class AddStudentRequest(BaseModel):
    student_id: str
    name: str
    email: Optional[str] = None
    phone: Optional[str] = None
    course: Optional[str] = None
    year: Optional[str] = None
    gender: Optional[str] = None
    parent_name: Optional[str] = None
    parent_phone: Optional[str] = None
    date_of_birth: Optional[str] = None
    address: Optional[str] = None
    branch: Optional[str] = None
    admission_date: Optional[str] = None
    room_number: Optional[str] = None
    bed_number: Optional[str] = None
    status: Optional[str] = "Active"


class MarkAttendanceRequest(BaseModel):
    student_id: str
    remarks: Optional[str] = None


class AssignComplaintRequest(BaseModel):
    assigned_staff: str = Field(..., min_length=1)


class ResolveComplaintRequest(BaseModel):
    resolution_remarks: str = Field(..., min_length=1)


class UpdateLeaveStatusRequest(BaseModel):
    status: str = Field(..., description="Approved or Rejected")


@router.get("/rooms")
def get_rooms(actor: dict = Depends(require_roles("admin", "owner"))):
    """List all hostel rooms with capacity and current occupancy."""
    rooms = room_service.get_all_rooms(actor=actor)
    return {"status": "success", "data": rooms}


@router.post("/rooms")
def add_room(
    payload: AddRoomRequest,
    actor: dict = Depends(require_roles("admin", "owner")),
):
    """Add a new room to the hostel."""
    success, message = room_service.add_room(
        room_number=payload.room_number,
        floor=payload.floor,
        capacity=payload.capacity,
        actor=actor,
        room_type=payload.room_type,
        block=payload.block,
    )
    if not success:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=message)
    return {"status": "success", "message": message}


@router.get("/allocations")
def get_allocations(actor: dict = Depends(require_roles("admin", "owner"))):
    """List student room allocations."""
    allocations = room_service.get_allocations(actor=actor, include_roommates=True)
    return {"status": "success", "data": allocations}


@router.post("/allocate-room")
def allocate_room(
    payload: AllocateRoomRequest,
    actor: dict = Depends(require_roles("admin", "owner")),
):
    """Allocate a bed in a room to a student."""
    success, message = room_service.allocate_room(
        student_id=payload.student_id,
        room_number=payload.room_number,
        actor=actor,
        bed_number=payload.bed_number,
    )
    if not success:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=message)
    return {"status": "success", "message": message}


@router.post("/deallocate-room")
def deallocate_room(
    payload: DeallocateRoomRequest,
    actor: dict = Depends(require_roles("admin", "owner")),
):
    """Deallocate a student from their currently assigned room."""
    success, message = room_service.deallocate_room(
        student_id=payload.student_id,
        actor=actor,
    )
    if not success:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=message)
    return {"status": "success", "message": message}


@router.get("/students")
def get_students(actor: dict = Depends(require_roles("admin", "owner"))):
    """List all registered students."""
    students = student_service.get_all_students(actor=actor)
    return {"status": "success", "data": students}


@router.post("/students")
def add_student(
    payload: AddStudentRequest,
    actor: dict = Depends(require_roles("admin", "owner")),
):
    """Register a new student."""
    success, message = student_service.add_student(
        student_id=payload.student_id,
        name=payload.name,
        email=payload.email,
        phone=payload.phone,
        course=payload.course,
        year=payload.year,
        gender=payload.gender,
        actor=actor,
        parent_name=payload.parent_name,
        parent_phone=payload.parent_phone,
        date_of_birth=payload.date_of_birth,
        address=payload.address,
        branch=payload.branch,
        admission_date=payload.admission_date,
        room_number=payload.room_number,
        bed_number=payload.bed_number,
        status=payload.status or "Active",
    )
    if not success:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=message)
    return {"status": "success", "message": message}


@router.get("/attendance/today")
def get_today_attendance(actor: dict = Depends(require_roles("admin", "owner"))):
    """Get today's roll-call attendance entries."""
    attendance = attendance_service.get_today_attendance(actor=actor)
    return {"status": "success", "data": attendance}


@router.get("/attendance/all")
def get_all_attendance(actor: dict = Depends(require_roles("admin", "owner"))):
    """Get all attendance log entries."""
    attendance = attendance_service.get_all_attendance(actor=actor)
    return {"status": "success", "data": attendance}


@router.post("/attendance/entry")
def mark_attendance_entry(
    payload: MarkAttendanceRequest,
    actor: dict = Depends(require_roles("admin", "owner")),
):
    """Mark student check-in / entry attendance."""
    success, message = attendance_service.mark_entry(
        student_id=payload.student_id,
        actor=actor,
        remarks=payload.remarks,
    )
    if not success:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=message)
    return {"status": "success", "message": message}


@router.post("/attendance/exit")
def mark_attendance_exit(
    payload: MarkAttendanceRequest,
    actor: dict = Depends(require_roles("admin", "owner")),
):
    """Mark student exit / checkout attendance."""
    success, message = attendance_service.mark_exit(
        student_id=payload.student_id,
        actor=actor,
        remarks=payload.remarks,
    )
    if not success:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=message)
    return {"status": "success", "message": message}


@router.get("/complaints")
def get_complaints(actor: dict = Depends(require_roles("admin", "owner"))):
    """List all student complaints."""
    complaints = complaint_service.get_all_complaints(actor=actor, include_all=True)
    return {"status": "success", "data": complaints}


@router.patch("/complaints/{complaint_id}/assign")
def assign_complaint(
    complaint_id: int,
    payload: AssignComplaintRequest,
    actor: dict = Depends(require_roles("admin", "owner")),
):
    """Assign a student complaint to a staff member or technician."""
    success, message = complaint_service.assign_complaint(
        complaint_id=complaint_id,
        assigned_staff=payload.assigned_staff,
        actor=actor,
    )
    if not success:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=message)
    return {"status": "success", "message": message}


@router.patch("/complaints/{complaint_id}/resolve")
def resolve_complaint(
    complaint_id: int,
    payload: ResolveComplaintRequest,
    actor: dict = Depends(require_roles("admin", "owner")),
):
    """Resolve and close a student complaint."""
    success, message = complaint_service.resolve_complaint(
        complaint_id=complaint_id,
        resolution_remarks=payload.resolution_remarks,
        actor=actor,
    )
    if not success:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=message)
    return {"status": "success", "message": message}


@router.get("/leaves")
def get_leaves(
    status_filter: str = Query("All", description="Status filter"),
    student_code: Optional[str] = Query(None, description="Optional student code filter"),
    actor: dict = Depends(require_roles("admin", "owner")),
):
    """Get all student leave / outpass applications."""
    leaves = leave_service.get_all_leaves(
        actor=actor,
        status_filter=status_filter,
        student_code=student_code,
    )
    return {"status": "success", "data": leaves}


@router.patch("/leaves/{leave_id}/status")
def update_leave_status(
    leave_id: int,
    payload: UpdateLeaveStatusRequest,
    actor: dict = Depends(require_roles("admin", "owner")),
):
    """Approve or reject a student leave request."""
    success, message = leave_service.update_leave_status(
        leave_id=leave_id,
        new_status=payload.status,
        actor=actor,
    )
    if not success:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=message)
    return {"status": "success", "message": message}
